"""Community stats: the nightly pipeline's "transform" step, and what the Stats page shows.

The pipeline runs every night (scripts/nightly_stats.py, started by
.github/workflows/nightly-stats.yml) in three steps:

1. Extract: read every sighting, who shares their sightings, and who may be under 18.
2. Transform: `build_stats` (below) turns them into small tables of counts. All the
   privacy rules live here, in one place, with tests (tests/test_stats.py).
3. Load: one call to the `load_stats()` database function swaps the new tables in.

The Stats page (Social > Stats in app.py) then reads those small tables and the helpers at
the bottom of this file shape them into charts. Nothing here talks to the network.

Privacy rules (also in legal/privacy.md):
- Only sightings from members who share them count, the same ones Social shows.
- Only counts leave the pipeline: no member ids, no names, notes or photos.
- Places are cut down to their area (the town part of "Where": "Hyde Park, London" counts
  for "London"), anything with a number in it (house numbers, postcodes) is dropped, and
  an area is only listed once at least MIN_AREA_SPOTTERS different members spotted there.
- Members who may be under 18 are never counted in areas (the UK Children's Code says
  location data about children should be off by default).
- Typed-in breeds nobody has verified are counted only as OTHER_BREEDS, never by name.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field

import pandas as pd

from cerberus import logic

OTHER_BREEDS = "Other breeds"  # unverified breeds, counted together and never named
MIN_AREA_SPOTTERS = 3  # different members who must have spotted in an area to list it
MAX_AREA_LENGTH = 60
TOP_N = 5  # rows in each ranking on the page
RECENT_DAYS = 30  # "Most spotted" looks back this many days
WEEKS_SHOWN = 12  # the "Sightings over time" chart


@dataclass
class StatsTables:
    """What one nightly run writes to the database."""
    breed_days: list[dict] = field(default_factory=list)  # {day, breed, sightings}
    area_breeds: list[dict] = field(default_factory=list)  # {area, breed, sightings}
    sightings: int = 0  # shared sightings counted
    members: int = 0  # members who logged them


# --- Transform (the nightly job) --------------------------------------------------------

def stats_breed(breed: str | None, listed: set[str]) -> str:
    """The name a sighting is counted under: a verified breed, a cross of two verified
    breeds, or OTHER_BREEDS for anything typed in that nobody has checked yet."""
    breed = (breed or "").strip()
    parents = logic.cross_parents(breed)
    if breed in listed or (parents and all(p.strip() in listed for p in parents)):
        return breed
    return OTHER_BREEDS


def area_of(location: str | None) -> str | None:
    """The area part of a sighting's "Where": its last comma-separated part ("Hyde Park,
    London" gives "London"), tidied up. None if there's nothing usable, or if it holds a
    number (a house number or postcode is too exact to show anyone)."""
    if not isinstance(location, str):  # no "Where" (pandas turns a missing one into NaN)
        return None
    area = " ".join(location.split(",")[-1].split())
    if not area or len(area) > MAX_AREA_LENGTH or re.search(r"\d", area):
        return None
    return area


def build_stats(sightings: list[dict], sharing: set[str], under_18: set[str],
                listed: set[str]) -> StatsTables:
    """Turn raw sightings ({user_id, breed, seen_on, location}) into the stats tables.

    `sharing` is the ids of members who share their sightings, `under_18` the ids of
    members who may be under 18, `listed` the verified breed names."""
    rows = pd.DataFrame(sightings, columns=["user_id", "breed", "seen_on", "location"])
    rows = rows[rows["user_id"].isin(sharing)].copy()
    if rows.empty:
        return StatsTables()
    rows["breed"] = rows["breed"].map(lambda b: stats_breed(b, listed))
    rows["day"] = rows["seen_on"].astype(str).str[:10]

    breed_days = (rows.groupby(["day", "breed"]).size().reset_index(name="sightings")
                  .sort_values(["day", "breed"]))
    return StatsTables(
        breed_days=_records(breed_days),
        area_breeds=_area_breeds(rows[~rows["user_id"].isin(under_18)]),
        sightings=len(rows),
        members=rows["user_id"].nunique(),
    )


def _area_breeds(rows: pd.DataFrame) -> list[dict]:
    """Breed counts per area, for areas with enough different members (see module notes)."""
    rows = rows.assign(area=rows["location"].map(area_of)).dropna(subset=["area"])
    rows = rows[rows["breed"] != OTHER_BREEDS]
    if rows.empty:
        return []
    # "london" and "London" are the same area: group ignoring capitals, and show the
    # spelling most people used (A to Z if it's a tie).
    rows = rows.assign(key=rows["area"].str.casefold())
    spelling = (rows.groupby(["key", "area"]).size().reset_index(name="n")
                .sort_values(["key", "n", "area"], ascending=[True, False, True])
                .drop_duplicates("key").set_index("key")["area"])
    spotters = rows.groupby("key")["user_id"].nunique()
    busy = spotters[spotters >= MIN_AREA_SPOTTERS].index
    counts = (rows[rows["key"].isin(busy)].groupby(["key", "breed"]).size()
              .reset_index(name="sightings"))
    counts["area"] = counts["key"].map(spelling)
    return _records(counts.sort_values(["area", "breed"])[["area", "breed", "sightings"]])


def _records(frame: pd.DataFrame) -> list[dict]:
    """Plain JSON-ready rows (Python ints, not numpy ones)."""
    return [{k: (int(v) if k == "sightings" else v) for k, v in row.items()}
            for row in frame.to_dict("records")]


# --- Shaping for the Stats page -------------------------------------------------------

def _days(breed_days: list[dict]) -> pd.DataFrame:
    frame = pd.DataFrame(breed_days, columns=["day", "breed", "sightings"])
    frame["day"] = pd.to_datetime(frame["day"]).dt.date
    return frame


def total_sightings(breed_days: list[dict]) -> int:
    return int(sum(r["sightings"] for r in breed_days))


def breeds_spotted(breed_days: list[dict]) -> int:
    """How many different breeds and crosses members have spotted."""
    return len({r["breed"] for r in breed_days if r["breed"] != OTHER_BREEDS})


def top_breeds(breed_days: list[dict], since: dt.date | None = None,
               n: int = TOP_N) -> list[tuple[str, int]]:
    """The most spotted breeds (and crosses) seen on or after `since`, most first, ties A
    to Z. OTHER_BREEDS is left out: it isn't one breed."""
    frame = _days(breed_days)
    frame = frame[frame["breed"] != OTHER_BREEDS]
    if since:
        frame = frame[frame["day"] >= since]
    totals = frame.groupby("breed")["sightings"].sum().reset_index()
    totals = totals.sort_values(["sightings", "breed"], ascending=[False, True]).head(n)
    return [(r.breed, int(r.sightings)) for r in totals.itertuples()]


def rarest_breeds(breed_days: list[dict], n: int = TOP_N) -> list[tuple[str, int]]:
    """Verified breeds members have spotted the fewest times (at least once), fewest
    first, ties A to Z. Crosses are left out: almost every cross is rare."""
    frame = _days(breed_days)
    frame = frame[(frame["breed"] != OTHER_BREEDS) & ~frame["breed"].map(logic.is_cross)]
    totals = frame.groupby("breed")["sightings"].sum().reset_index()
    totals = totals.sort_values(["sightings", "breed"]).head(n)
    return [(r.breed, int(r.sightings)) for r in totals.itertuples()]


def week_start(day: dt.date) -> dt.date:
    return day - dt.timedelta(days=day.weekday())  # the Monday


def weekly_sightings(breed_days: list[dict], today: dt.date,
                     weeks: int = WEEKS_SHOWN) -> pd.DataFrame:
    """Sightings per week (Monday to Sunday) for the last `weeks` weeks up to `today`,
    oldest first, with 0 for quiet weeks. Columns: week (its Monday), sightings."""
    first = week_start(today) - dt.timedelta(weeks=weeks - 1)
    all_weeks = pd.DataFrame({"week": [first + dt.timedelta(weeks=i) for i in range(weeks)]})
    frame = _days(breed_days)
    frame["week"] = frame["day"].map(week_start)
    counts = frame.groupby("week")["sightings"].sum().reset_index()
    out = all_weeks.merge(counts, on="week", how="left").fillna({"sightings": 0})
    out["sightings"] = out["sightings"].astype(int)
    return out


def areas(area_breeds: list[dict]) -> list[str]:
    """The listed areas, busiest first (ties A to Z)."""
    totals: dict[str, int] = {}
    for r in area_breeds:
        totals[r["area"]] = totals.get(r["area"], 0) + r["sightings"]
    return sorted(totals, key=lambda a: (-totals[a], a))


def area_top_breeds(area_breeds: list[dict], area: str, n: int = TOP_N) -> list[tuple[str, int]]:
    """The most spotted breeds in one area, most first, ties A to Z."""
    rows = [(r["breed"], int(r["sightings"])) for r in area_breeds if r["area"] == area]
    return sorted(rows, key=lambda r: (-r[1], r[0]))[:n]
