"""The nightly stats pipeline: rebuild the community stats behind Social > Stats.

GitHub Actions runs this every night (.github/workflows/nightly-stats.yml). It can also be
run by hand from the repo root:

    SUPABASE_URL=... SUPABASE_SECRET_KEY=... python scripts/nightly_stats.py

Three steps (the classic extract, transform, load):
1. Extract: read every sighting, who shares, and members' birth years from Supabase.
   This needs the project's *secret* key, which can read past row-level security, so it
   lives only in GitHub's encrypted Actions secrets and never in the app.
2. Transform: `cerberus.stats.build_stats` counts them, applying the privacy rules.
3. Load: one call to the `load_stats()` database function replaces last night's numbers
   in a single transaction (supabase/schema.sql).

It prints counts only, never anyone's data, because GitHub keeps the job's log.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cerberus import logic, stats  # noqa: E402

PAGE = 1000  # rows per request (Supabase sends at most 1,000 at a time)
USERS_PAGE = 500
ORDER = {"sightings": "id", "profiles": "user_id"}  # a steady order so pages don't overlap


def fetch_all(client, table: str, columns: str) -> list[dict]:
    """Every row of a table, a page at a time."""
    rows, start = [], 0
    while True:
        page = (client.table(table).select(columns).order(ORDER[table])
                .range(start, start + PAGE - 1).execute().data)
        rows += page
        if len(page) < PAGE:
            return rows
        start += PAGE


def under_18_ids(client) -> set[str]:
    """Ids of members who may be under 18. Birth years live in each account's private
    metadata (never on profiles), which only the secret key can read."""
    ids, page = set(), 1
    while True:
        users = client.auth.admin.list_users(page=page, per_page=USERS_PAGE)
        for user in users:
            if logic.is_under_18((user.user_metadata or {}).get("birth_year")):
                ids.add(user.id)
        if len(users) < USERS_PAGE:
            return ids
        page += 1


def extract(client) -> tuple[list[dict], set[str], set[str]]:
    sightings = fetch_all(client, "sightings", "id, user_id, breed, seen_on, location")
    sharing = {p["user_id"] for p in fetch_all(client, "profiles", "user_id, share_sightings")
               if p["share_sightings"]}
    return sightings, sharing, under_18_ids(client)


def load(client, tables: stats.StatsTables) -> None:
    client.rpc("load_stats", {
        "breed_days": tables.breed_days, "area_breeds": tables.area_breeds,
        "total_sightings": tables.sightings, "total_members": tables.members,
    }).execute()


def run(client) -> stats.StatsTables:
    sightings, sharing, under_18 = extract(client)
    listed = set(logic.load_breeds()["breed"])
    tables = stats.build_stats(sightings, sharing, under_18, listed)
    load(client, tables)
    return tables


def main() -> int:
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SECRET_KEY")
    if not url or not key:
        print("Set SUPABASE_URL and SUPABASE_SECRET_KEY (see docs/stats-pipeline.md).")
        return 1
    from supabase import create_client
    tables = run(create_client(url, key))
    print(f"Counted {tables.sightings} shared sightings from {tables.members} members: "
          f"{len(tables.breed_days)} breed-day rows, "
          f"{len({r['area'] for r in tables.area_breeds})} areas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
