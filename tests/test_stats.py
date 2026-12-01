"""The nightly stats pipeline: the transform step and its privacy rules (cerberus/stats.py),
plus the script's extract and load steps against a fake Supabase client."""
import datetime as dt
import importlib.util
from pathlib import Path
from types import SimpleNamespace

from cerberus import stats

LISTED = {"Beagle", "Pug", "Whippet", "Poodle"}
EVERYONE = {f"u{i}" for i in range(1, 10)}


def sighting(user, breed="Beagle", seen_on="2026-11-30", location=None):
    return {"user_id": user, "breed": breed, "seen_on": seen_on, "location": location}


def build(rows, sharing=EVERYONE, under_18=frozenset()):
    return stats.build_stats(rows, set(sharing), set(under_18), LISTED)


# --- Transform: what gets counted -------------------------------------------------------

def test_counts_sightings_per_day_and_breed():
    tables = build([sighting("u1"), sighting("u2"), sighting("u1", "Pug", "2026-11-29")])
    assert tables.breed_days == [
        {"day": "2026-11-29", "breed": "Pug", "sightings": 1},
        {"day": "2026-11-30", "breed": "Beagle", "sightings": 2},
    ]
    assert (tables.sightings, tables.members) == (3, 2)


def test_only_shared_sightings_count():
    tables = build([sighting("u1"), sighting("private")], sharing={"u1"})
    assert tables.sightings == 1 and tables.members == 1


def test_nothing_shared_gives_empty_tables():
    assert build([sighting("u1")], sharing=set()) == stats.StatsTables()


def test_unverified_breeds_are_never_named():
    tables = build([sighting("u1", "Space Wolf"), sighting("u1", "Beagle x Pug"),
                    sighting("u1", "Beagle x Space Wolf")])
    counts = {r["breed"]: r["sightings"] for r in tables.breed_days}
    assert counts == {"Beagle x Pug": 1, stats.OTHER_BREEDS: 2}


def test_area_is_the_town_part_of_where():
    assert stats.area_of("Hyde Park, London") == "London"
    assert stats.area_of("  Brighton ") == "Brighton"
    assert stats.area_of("12 Elm Street") is None  # house numbers are too exact
    assert stats.area_of("London SW1A 1AA") is None  # so are postcodes
    assert stats.area_of("") is None and stats.area_of(None) is None


def test_an_area_needs_three_different_members():
    rows = [sighting("u1", location="Park, Leeds"), sighting("u1", location="Leeds"),
            sighting("u2", location="Leeds")]
    assert build(rows).area_breeds == []  # two members: not enough
    rows.append(sighting("u3", "Pug", location="leeds"))
    assert build(rows).area_breeds == [
        {"area": "Leeds", "breed": "Beagle", "sightings": 3},
        {"area": "Leeds", "breed": "Pug", "sightings": 1},
    ]  # "leeds" counts as Leeds, shown the way most people wrote it


def test_sightings_without_a_where_still_count():
    rows = [sighting(u, location="Leeds") for u in ("u1", "u2", "u3")] + [sighting("u4")]
    tables = build(rows)
    assert tables.sightings == 4
    assert tables.area_breeds == [{"area": "Leeds", "breed": "Beagle", "sightings": 3}]


def test_under_18s_are_never_counted_in_areas():
    rows = [sighting(u, location="Leeds") for u in ("u1", "u2", "u3")]
    tables = build(rows, under_18={"u3"})
    assert tables.area_breeds == []  # only two adults: Leeds isn't listed
    assert tables.sightings == 3  # but their breeds still count


def test_unverified_breeds_are_left_out_of_areas():
    rows = [sighting(u, "Space Wolf", location="Leeds") for u in ("u1", "u2", "u3")]
    assert build(rows).area_breeds == []


def test_tables_hold_no_member_ids():
    rows = [sighting(u, location="Leeds") for u in ("u1", "u2", "u3")]
    tables = build(rows)
    for row in tables.breed_days + tables.area_breeds:
        assert set(row) <= {"day", "breed", "area", "sightings"}
        assert isinstance(row["sightings"], int)  # plain ints, ready for JSON


# --- Shaping for the page ---------------------------------------------------------------

DAYS = [
    {"day": "2026-11-30", "breed": "Beagle", "sightings": 3},
    {"day": "2026-11-30", "breed": "Pug", "sightings": 3},
    {"day": "2026-10-01", "breed": "Whippet", "sightings": 9},
    {"day": "2026-11-29", "breed": "Beagle x Pug", "sightings": 1},
    {"day": "2026-11-29", "breed": stats.OTHER_BREEDS, "sightings": 20},
]


def test_totals():
    assert stats.total_sightings(DAYS) == 36
    assert stats.breeds_spotted(DAYS) == 4  # Other breeds isn't a breed


def test_top_breeds_since_a_day():
    assert stats.top_breeds(DAYS) == [("Whippet", 9), ("Beagle", 3), ("Pug", 3),
                                      ("Beagle x Pug", 1)]
    assert stats.top_breeds(DAYS, since=dt.date(2026, 11, 1), n=2) == [("Beagle", 3), ("Pug", 3)]


def test_rarest_breeds_leave_out_crosses():
    assert stats.rarest_breeds(DAYS) == [("Beagle", 3), ("Pug", 3), ("Whippet", 9)]


def test_weekly_sightings_fill_quiet_weeks():
    weeks = stats.weekly_sightings(DAYS, today=dt.date(2026, 12, 1), weeks=3)
    assert list(weeks["week"]) == [dt.date(2026, 11, 16), dt.date(2026, 11, 23),
                                   dt.date(2026, 11, 30)]
    assert list(weeks["sightings"]) == [0, 21, 6]


def test_areas_busiest_first():
    rows = [{"area": "Leeds", "breed": "Pug", "sightings": 2},
            {"area": "Bath", "breed": "Pug", "sightings": 1},
            {"area": "Bath", "breed": "Beagle", "sightings": 4}]
    assert stats.areas(rows) == ["Bath", "Leeds"]
    assert stats.area_top_breeds(rows, "Bath") == [("Beagle", 4), ("Pug", 1)]


# --- The script: extract and load -------------------------------------------------------

def load_script():
    path = Path(__file__).resolve().parent.parent / "scripts" / "nightly_stats.py"
    spec = importlib.util.spec_from_file_location("nightly_stats", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeQuery:
    def __init__(self, rows):
        self.rows, self.start, self.end = rows, 0, None

    def select(self, *_):
        return self

    def order(self, *_):
        return self

    def range(self, start, end):
        self.start, self.end = start, end
        return self

    def execute(self):
        return SimpleNamespace(data=self.rows[self.start:self.end + 1])


class FakeClient:
    def __init__(self, data, users):
        self.data, self.calls = data, []
        self.auth = SimpleNamespace(admin=SimpleNamespace(list_users=self.list_users))
        self.users = users

    def table(self, name):
        return FakeQuery(self.data[name])

    def list_users(self, page, per_page):
        return self.users[(page - 1) * per_page:page * per_page]

    def rpc(self, name, params):
        self.calls.append((name, params))
        return SimpleNamespace(execute=lambda: None)


def test_script_reads_every_page_and_loads_in_one_call(monkeypatch):
    script = load_script()
    monkeypatch.setattr(script, "PAGE", 2)  # small pages, to check paging
    monkeypatch.setattr(script, "USERS_PAGE", 1)
    this_year = dt.date.today().year
    client = FakeClient(
        {"sightings": [sighting(u, location="Leeds") | {"id": i}
                       for i, u in enumerate(["u1", "u2", "u3", "u4", "kid"])],
         "profiles": [{"user_id": u, "share_sightings": True}
                      for u in ("u1", "u2", "kid", "u4")]
         + [{"user_id": "u3", "share_sightings": False}]},
        users=[SimpleNamespace(id="kid", user_metadata={"birth_year": this_year - 14}),
               SimpleNamespace(id="u1", user_metadata={})])
    tables = script.run(client)
    assert tables.sightings == 4  # u3 doesn't share
    # Leeds counts u1, u2 and u4: u3 doesn't share and "kid" is under 18.
    assert tables.area_breeds == [{"area": "Leeds", "breed": "Beagle", "sightings": 3}]
    [(name, params)] = client.calls
    assert name == "load_stats"
    assert params["total_sightings"] == 4 and params["total_members"] == 4


def test_script_needs_its_settings(monkeypatch, capsys):
    script = load_script()
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SECRET_KEY", raising=False)
    assert script.main() == 1
    assert "SUPABASE_SECRET_KEY" in capsys.readouterr().out
