# Community stats: the nightly pipeline

**Social > Stats** shows community numbers: sightings per week, the most spotted breeds in
the last 30 days, the top breeds in each town and the rarest breeds spotted. The numbers
are worked out once a night by a small data pipeline, so the page only ever reads a few
small, ready-made tables.

## How it fits together

```
  Supabase (live data)                GitHub Actions, 02:17 UTC every night
  ┌────────────────────┐   extract   ┌──────────────────────────────────────┐
  │ sightings          │ ──────────▶ │ scripts/nightly_stats.py             │
  │ profiles (sharing) │             │   1. extract: read rows (secret key) │
  │ auth users (ages)  │             │   2. transform: cerberus/stats.py    │
  └────────────────────┘             │      build_stats() + privacy rules   │
                                     │   3. load: rpc("load_stats", ...)    │
  ┌────────────────────┐    load     └──────────────────────────────────────┘
  │ stats_breed_days   │ ◀────────── one transaction: old numbers out, new in
  │ stats_area_breeds  │
  │ stats_runs         │ ──────────▶ app.py, Social > Stats (publishable key, read only)
  └────────────────────┘
```

| Piece | What it does |
|---|---|
| `.github/workflows/nightly-stats.yml` | The schedule. GitHub starts a fresh Linux machine each night, installs `requirements.txt` and runs the script. It also has a **Run workflow** button for running it now. |
| `scripts/nightly_stats.py` | **Extract** and **load**: reads every sighting, who shares, and who may be under 18; calls `load_stats()`. Prints counts only, because GitHub keeps the log. |
| `cerberus/stats.py` | **Transform**: `build_stats()` turns raw rows into the summary tables with pandas, and holds every privacy rule in one place. Also the helpers the page uses (top breeds, weekly totals, areas). |
| `supabase/schema.sql` | The three `stats_*` tables (members can read, nobody can write) and `load_stats()`, which only the secret key may call. |
| `tests/test_stats.py` | The privacy rules and the script, against a fake Supabase client. |

**Why a nightly batch?** The numbers don't need to be up to the second, and reading every
sighting each time someone opens the page would get slower as Derlin grows. A batch job
also keeps the secret key off the app server: the app keeps using only the publishable key.

**Why one database function for the load?** Deleting the old rows and inserting the new ones
happen in one transaction, so the page never sees half-written stats, and a failed run
leaves last night's numbers in place.

## Privacy rules

All in `cerberus/stats.py` (and explained in `legal/privacy.md`):

- Only sightings from members who share them count: the same ones Social shows.
- The tables hold counts only: no member ids, names, notes or photos.
- "Where" is cut down to the town (its last comma-separated part). Anything with a number
  in it (a house number or postcode) is dropped, and a town is only listed once
  **3 different members** have spotted there (`MIN_AREA_SPOTTERS`).
- Members who may be under 18 are never counted in towns (the UK Children's Code expects
  children's location data to be off by default).
- Breeds nobody has verified are counted together as "Other breeds", never by name.

## One-time setup (Charlie)

The job needs two **repository secrets** in GitHub. Secrets are encrypted: GitHub hides
them in logs and nobody can read them back, not even you.

1. **Make a secret key for the job** in Supabase: Dashboard > **Project Settings** >
   **API Keys** > **Secret keys** > **New secret key**, name it something like `nightlystats` (no dashes allowed), and copy it
   (it starts `sb_secret_`). A separate key means you can revoke it without touching
   anything else. **Never put it in the app or in a chat.**
2. In GitHub, open the repo > **Settings** > **Secrets and variables** > **Actions** >
   **New repository secret**, and add:
   - `SUPABASE_URL`: the project URL (Dashboard > Project Settings > Data API), like
     `https://abcd1234.supabase.co`.
   - `SUPABASE_SECRET_KEY`: the key from step 1.
3. Run it once now: repo > **Actions** > **Nightly stats** > **Run workflow**. After a
   minute or so it shows a green tick, and Social > Stats has numbers.

If a run fails, GitHub emails you and the page keeps showing the last good numbers. Open
the run on the Actions tab to see the error.

## Running it by hand

From the repo root, with the same two values set as environment variables:

```bash
SUPABASE_URL=https://... SUPABASE_SECRET_KEY=sb_secret_... python scripts/nightly_stats.py
```
