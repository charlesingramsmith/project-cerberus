-- Derlin database schema (the code and repo are still called project-cerberus).
-- Apply with the Supabase CLI (see docs/supabase-cli.md):
--   supabase db query --remote --yes -f supabase/schema.sql
-- or paste it into Supabase: Dashboard > SQL Editor > New query > Run.
-- Safe to re-run: keep every statement idempotent.

create table if not exists public.sightings (
    id          bigint generated always as identity primary key,
    user_id     uuid not null default auth.uid() references auth.users (id) on delete cascade,
    breed       text not null check (char_length(breed) between 1 and 100),
    seen_on     date not null check (seen_on <= current_date + 1),
    location    text check (char_length(location) <= 200),
    dog_name    text check (char_length(dog_name) <= 100),
    notes       text check (char_length(notes) <= 2000),
    created_at  timestamptz not null default now()
);

create index if not exists sightings_user_breed_idx on public.sightings (user_id, breed);

-- Row level security: signed-in users can only see and change their own sightings.
alter table public.sightings enable row level security;

-- Reading (your own sightings, and shared ones) is one policy, "Members can read shared
-- sightings", further down: it needs the profiles table. It replaced this older one, as
-- two read policies made Postgres check both for every row.
drop policy if exists "Users can read their own sightings" on public.sightings;

drop policy if exists "Users can add their own sightings" on public.sightings;
create policy "Users can add their own sightings"
    on public.sightings for insert
    to authenticated
    with check ((select auth.uid()) = user_id);

drop policy if exists "Users can update their own sightings" on public.sightings;
create policy "Users can update their own sightings"
    on public.sightings for update
    to authenticated
    using ((select auth.uid()) = user_id)
    with check ((select auth.uid()) = user_id);

drop policy if exists "Users can delete their own sightings" on public.sightings;
create policy "Users can delete their own sightings"
    on public.sightings for delete
    to authenticated
    using ((select auth.uid()) = user_id);


-- Profiles: the public face of each member (Profile tab, and names in the Social feed).
-- The app creates a member's profile the first time they sign in. Never holds emails.
create table if not exists public.profiles (
    user_id          uuid primary key default auth.uid() references auth.users (id) on delete cascade,
    username         text not null check (char_length(username) between 3 and 30),
    -- A breed name (shown as that breed's photo), or an emoji from before photos.
    avatar           text not null default '🐶',
    favourite_breed  text check (char_length(favourite_breed) <= 100),
    -- The member's own dogs: a list of {"name": ..., "breed": ...}, at most 5.
    dogs             jsonb not null default '[]'::jsonb check (
                         case when jsonb_typeof(dogs) = 'array'
                              then jsonb_array_length(dogs) <= 5 else false end),
    -- On by default: sightings appear in everyone's Social feed unless switched off.
    share_sightings  boolean not null default true,
    created_at       timestamptz not null default now()
);

-- Picture names can be breed names, up to 100 characters. (Done as a separate step so it
-- also updates tables created when the limit was 16, for emojis only.)
alter table public.profiles drop constraint if exists profiles_avatar_check;
alter table public.profiles
    add constraint profiles_avatar_check check (char_length(avatar) between 1 and 100);

-- Usernames are unique, ignoring capitals: "Charlie" and "charlie" can't both exist.
create unique index if not exists profiles_username_unique on public.profiles (lower(username));

alter table public.profiles enable row level security;

drop policy if exists "Members can read profiles" on public.profiles;
create policy "Members can read profiles"
    on public.profiles for select
    to authenticated
    using (true);

drop policy if exists "Users can create their own profile" on public.profiles;
create policy "Users can create their own profile"
    on public.profiles for insert
    to authenticated
    with check ((select auth.uid()) = user_id);

drop policy if exists "Users can update their own profile" on public.profiles;
create policy "Users can update their own profile"
    on public.profiles for update
    to authenticated
    using ((select auth.uid()) = user_id)
    with check ((select auth.uid()) = user_id);

-- Who can read a sighting: its owner, and (for the Social feed) every member if its owner
-- shares. Nobody can change anyone else's sightings (the policies above).
drop policy if exists "Members can read shared sightings" on public.sightings;
create policy "Members can read shared sightings"
    on public.sightings for select
    to authenticated
    using ((select auth.uid()) = user_id or exists (
        select 1 from public.profiles p
        where p.user_id = sightings.user_id and p.share_sightings
    ));


-- +1 votes on upcoming features (Settings > What's new). `feature` is the id the app
-- makes from a roadmap item's title, e.g. "photo-upload". One vote per user per feature.
create table if not exists public.feature_votes (
    user_id     uuid not null default auth.uid() references auth.users (id) on delete cascade,
    feature     text not null check (char_length(feature) between 1 and 100),
    created_at  timestamptz not null default now(),
    primary key (user_id, feature)
);

alter table public.feature_votes enable row level security;

drop policy if exists "Users can read their own votes" on public.feature_votes;
create policy "Users can read their own votes"
    on public.feature_votes for select
    to authenticated
    using ((select auth.uid()) = user_id);

drop policy if exists "Users can add their own votes" on public.feature_votes;
create policy "Users can add their own votes"
    on public.feature_votes for insert
    to authenticated
    with check ((select auth.uid()) = user_id);

drop policy if exists "Users can remove their own votes" on public.feature_votes;
create policy "Users can remove their own votes"
    on public.feature_votes for delete
    to authenticated
    using ((select auth.uid()) = user_id);

-- Vote totals for everyone, without revealing who voted: RLS above hides other people's
-- rows, so this function runs as its owner ("security definer") and returns only counts.
create or replace function public.feature_vote_counts()
returns table (feature text, votes bigint)
language sql
stable
security definer
set search_path = ''
as $$
    select v.feature, count(*) from public.feature_votes v group by v.feature;
$$;

revoke execute on function public.feature_vote_counts() from public, anon;
grant execute on function public.feature_vote_counts() to authenticated;


-- Feature ideas sent from Settings > What's new. Users can only see their own; the owner
-- reads them all in the Supabase dashboard (Table Editor > feature_suggestions).
create table if not exists public.feature_suggestions (
    id          bigint generated always as identity primary key,
    user_id     uuid not null default auth.uid() references auth.users (id) on delete cascade,
    suggestion  text not null check (char_length(suggestion) between 1 and 500),
    created_at  timestamptz not null default now()
);

alter table public.feature_suggestions enable row level security;

drop policy if exists "Users can read their own suggestions" on public.feature_suggestions;
create policy "Users can read their own suggestions"
    on public.feature_suggestions for select
    to authenticated
    using ((select auth.uid()) = user_id);

drop policy if exists "Users can add their own suggestions" on public.feature_suggestions;
create policy "Users can add their own suggestions"
    on public.feature_suggestions for insert
    to authenticated
    with check ((select auth.uid()) = user_id);


-- Sighting photos (optional). The picture itself lives in the private Storage bucket
-- below; the sighting keeps its path, "<user id>/<photo id>.jpg".
alter table public.sightings add column if not exists photo_path text
    check (char_length(photo_path) <= 200);

-- A private bucket: photos are only reachable through short-lived signed links, never a
-- public URL. The app sends small JPEGs (about 300 KB); the limit is a safety net.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('sighting-photos', 'sighting-photos', false, 5242880, array['image/jpeg'])
on conflict (id) do update
    set public = excluded.public,
        file_size_limit = excluded.file_size_limit,
        allowed_mime_types = excluded.allowed_mime_types;

-- Storage access rules: each member has a folder named after their user id and can only
-- add, see and delete files in it. Who else can see them is set further down, under dog
-- profiles ("Members can see dog and shared sighting photos").
drop policy if exists "Users can add their own sighting photos" on storage.objects;
create policy "Users can add their own sighting photos"
    on storage.objects for insert
    to authenticated
    with check (bucket_id = 'sighting-photos'
                and (storage.foldername(name))[1] = (select auth.uid())::text);

drop policy if exists "Users can see their own sighting photos" on storage.objects;
create policy "Users can see their own sighting photos"
    on storage.objects for select
    to authenticated
    using (bucket_id = 'sighting-photos'
           and (storage.foldername(name))[1] = (select auth.uid())::text);

drop policy if exists "Users can delete their own sighting photos" on storage.objects;
create policy "Users can delete their own sighting photos"
    on storage.objects for delete
    to authenticated
    using (bucket_id = 'sighting-photos'
           and (storage.foldername(name))[1] = (select auth.uid())::text);


-- Dog profiles: members' own dogs, each with a unique @username so it can be tagged in
-- posts. Every member can see every dog; only the owner can add, change or delete one.
-- (profiles.dogs above is the older list of names; the app moves those into here.)
create table if not exists public.dogs (
    id          bigint generated always as identity primary key,
    owner_id    uuid not null default auth.uid() references auth.users (id) on delete cascade,
    username    text not null check (username ~ '^[A-Za-z0-9_.]{3,30}$'),
    name        text not null check (char_length(name) between 1 and 40),
    breed       text check (char_length(breed) <= 100),
    bio         text check (char_length(bio) <= 300),
    -- "<owner id>/dogs/<photo id>.jpg" in the sighting-photos bucket, or null.
    photo_path  text check (char_length(photo_path) <= 200),
    created_at  timestamptz not null default now()
);

-- Dog usernames are unique, ignoring capitals.
create unique index if not exists dogs_username_unique on public.dogs (lower(username));
create index if not exists dogs_owner_idx on public.dogs (owner_id);

alter table public.dogs enable row level security;

drop policy if exists "Members can read dogs" on public.dogs;
create policy "Members can read dogs"
    on public.dogs for select
    to authenticated
    using (true);

drop policy if exists "Users can add their own dogs" on public.dogs;
create policy "Users can add their own dogs"
    on public.dogs for insert
    to authenticated
    with check ((select auth.uid()) = owner_id);

drop policy if exists "Users can update their own dogs" on public.dogs;
create policy "Users can update their own dogs"
    on public.dogs for update
    to authenticated
    using ((select auth.uid()) = owner_id)
    with check ((select auth.uid()) = owner_id);

drop policy if exists "Users can delete their own dogs" on public.dogs;
create policy "Users can delete their own dogs"
    on public.dogs for delete
    to authenticated
    using ((select auth.uid()) = owner_id);


-- Tags: which dogs appear in which sighting. Anyone can tag any dog in their own
-- sighting; a tag can be removed by whoever posted it or by the dog's owner.
create table if not exists public.sighting_dogs (
    sighting_id  bigint not null references public.sightings (id) on delete cascade,
    dog_id       bigint not null references public.dogs (id) on delete cascade,
    created_at   timestamptz not null default now(),
    primary key (sighting_id, dog_id)
);

create index if not exists sighting_dogs_dog_idx on public.sighting_dogs (dog_id);

alter table public.sighting_dogs enable row level security;

-- You can see a tag when you can see its sighting (yours, or a shared one: the sightings
-- policies above apply inside this check too).
drop policy if exists "Members can read tags on sightings they can see" on public.sighting_dogs;
create policy "Members can read tags on sightings they can see"
    on public.sighting_dogs for select
    to authenticated
    using (exists (select 1 from public.sightings s where s.id = sighting_id));

drop policy if exists "Users can tag dogs in their own sightings" on public.sighting_dogs;
create policy "Users can tag dogs in their own sightings"
    on public.sighting_dogs for insert
    to authenticated
    with check (exists (select 1 from public.sightings s
                        where s.id = sighting_id and s.user_id = (select auth.uid())));

drop policy if exists "Posters and dog owners can remove tags" on public.sighting_dogs;
create policy "Posters and dog owners can remove tags"
    on public.sighting_dogs for delete
    to authenticated
    using (exists (select 1 from public.sightings s
                   where s.id = sighting_id and s.user_id = (select auth.uid()))
           or exists (select 1 from public.dogs d
                      where d.id = dog_id and d.owner_id = (select auth.uid())));


-- Who else can see photos. Dog profile photos: every member. Sighting photos: anyone who
-- can see the sighting, which means members who share have their photos in Social, and
-- switching sharing off makes them private again. (Uploading and deleting stay owner-only,
-- see the policies further up.)
drop policy if exists "Members can see dog and shared sighting photos" on storage.objects;
create policy "Members can see dog and shared sighting photos"
    on storage.objects for select
    to authenticated
    using (bucket_id = 'sighting-photos'
           -- "objects.name" is the file's path; plain "name" would mean the dog's name.
           and (exists (select 1 from public.dogs d where d.photo_path = objects.name)
                or exists (select 1 from public.sightings s
                           where s.photo_path = objects.name)));


-- Breeds members have added. Every breed in data/breeds.csv is verified; a member can
-- also type in a breed that isn't listed when they log a sighting. It's logged as an
-- "Unverified breed", and its name lands here so other members can pick it too and the
-- owner can review the list (Table Editor > user_breeds, or the query in
-- docs/reviewing-breeds.md). To verify one, add it to data/breeds.csv (and the other
-- breed files). To hide one from everyone's breed picker, tick "rejected".
create table if not exists public.user_breeds (
    id          bigint generated always as identity primary key,
    name        text not null check (char_length(name) between 1 and 100),
    added_by    uuid default auth.uid() references auth.users (id) on delete set null,
    rejected    boolean not null default false,
    created_at  timestamptz not null default now()
);

-- One row per breed, ignoring capitals ("Cavapoo" and "cavapoo" are the same breed).
create unique index if not exists user_breeds_name_unique on public.user_breeds (lower(name));

alter table public.user_breeds enable row level security;

drop policy if exists "Members can read added breeds" on public.user_breeds;
create policy "Members can read added breeds"
    on public.user_breeds for select
    to authenticated
    using (not rejected);

drop policy if exists "Members can add breeds" on public.user_breeds;
create policy "Members can add breeds"
    on public.user_breeds for insert
    to authenticated
    with check ((select auth.uid()) = added_by and not rejected);


-- Reports: a member flags a post (sighting) or a dog profile they think shouldn't be
-- there. Each report names exactly one of the two. The app hides it from the reporter
-- straight away; everyone else still sees it until the owner reviews it (Table Editor >
-- reports, or the queries in docs/reviewing-reports.md) and ticks "reviewed". Members can
-- only see their own reports, never who reported them.
create table if not exists public.reports (
    id           bigint generated always as identity primary key,
    user_id      uuid not null default auth.uid() references auth.users (id) on delete cascade,
    sighting_id  bigint references public.sightings (id) on delete cascade,
    dog_id       bigint references public.dogs (id) on delete cascade,
    reason       text not null check (reason in ('photo', 'not_a_dog', 'spam', 'other')),
    reviewed     boolean not null default false,
    created_at   timestamptz not null default now(),
    check (num_nonnulls(sighting_id, dog_id) = 1)
);

-- One report per member per post or dog (reporting again is harmless: the app skips it).
create unique index if not exists reports_sighting_unique
    on public.reports (user_id, sighting_id) where sighting_id is not null;
create unique index if not exists reports_dog_unique
    on public.reports (user_id, dog_id) where dog_id is not null;
create index if not exists reports_new_idx on public.reports (created_at) where not reviewed;

alter table public.reports enable row level security;

drop policy if exists "Users can read their own reports" on public.reports;
create policy "Users can read their own reports"
    on public.reports for select
    to authenticated
    using ((select auth.uid()) = user_id);

drop policy if exists "Users can add their own reports" on public.reports;
create policy "Users can add their own reports"
    on public.reports for insert
    to authenticated
    with check ((select auth.uid()) = user_id and not reviewed);


-- Blocks: a member hides another member from themselves. Their posts, their dogs and
-- those dogs' tags disappear for the blocker (the app filters them out); the blocked
-- member isn't told. Members can only see, add and remove their own blocks.
create table if not exists public.blocks (
    user_id     uuid not null default auth.uid() references auth.users (id) on delete cascade,
    blocked_id  uuid not null references auth.users (id) on delete cascade,
    created_at  timestamptz not null default now(),
    primary key (user_id, blocked_id),
    check (user_id <> blocked_id)
);

alter table public.blocks enable row level security;

drop policy if exists "Users can read their own blocks" on public.blocks;
create policy "Users can read their own blocks"
    on public.blocks for select
    to authenticated
    using ((select auth.uid()) = user_id);

drop policy if exists "Users can add their own blocks" on public.blocks;
create policy "Users can add their own blocks"
    on public.blocks for insert
    to authenticated
    with check ((select auth.uid()) = user_id);

drop policy if exists "Users can remove their own blocks" on public.blocks;
create policy "Users can remove their own blocks"
    on public.blocks for delete
    to authenticated
    using ((select auth.uid()) = user_id);


-- Likes and comments on Social posts. Both follow the post: you can only see or add them on
-- a sighting you can read (your own, or one from a member who shares), so a member who
-- stops sharing, or an under-18 who starts private, takes their post's likes and comments
-- out of view with it. Comments are public writing, so only members who share their own
-- sightings can write them, and a member who stops sharing hides their comments from
-- others. The post's owner can remove any comment on their post. Likes are only ever shown
-- as a count.
create table if not exists public.post_likes (
    user_id      uuid not null default auth.uid() references auth.users (id) on delete cascade,
    sighting_id  bigint not null references public.sightings (id) on delete cascade,
    created_at   timestamptz not null default now(),
    primary key (user_id, sighting_id)
);
create index if not exists post_likes_sighting_idx on public.post_likes (sighting_id);

alter table public.post_likes enable row level security;

drop policy if exists "Members can read likes on posts they can see" on public.post_likes;
create policy "Members can read likes on posts they can see"
    on public.post_likes for select
    to authenticated
    using (exists (select 1 from public.sightings s where s.id = post_likes.sighting_id));

drop policy if exists "Members can like posts they can see" on public.post_likes;
create policy "Members can like posts they can see"
    on public.post_likes for insert
    to authenticated
    with check ((select auth.uid()) = user_id
                and exists (select 1 from public.sightings s where s.id = post_likes.sighting_id));

drop policy if exists "Members can remove their own likes" on public.post_likes;
create policy "Members can remove their own likes"
    on public.post_likes for delete
    to authenticated
    using ((select auth.uid()) = user_id);


create table if not exists public.post_comments (
    id           bigint generated always as identity primary key,
    sighting_id  bigint not null references public.sightings (id) on delete cascade,
    user_id      uuid not null default auth.uid() references auth.users (id) on delete cascade,
    body         text not null check (char_length(body) between 1 and 300),
    created_at   timestamptz not null default now()
);
create index if not exists post_comments_sighting_idx
    on public.post_comments (sighting_id, created_at);

alter table public.post_comments enable row level security;

drop policy if exists "Members can read comments on posts they can see" on public.post_comments;
create policy "Members can read comments on posts they can see"
    on public.post_comments for select
    to authenticated
    using (
        exists (select 1 from public.sightings s where s.id = post_comments.sighting_id)
        and ((select auth.uid()) = user_id
             or exists (select 1 from public.profiles p
                        where p.user_id = post_comments.user_id and p.share_sightings))
    );

drop policy if exists "Sharing members can comment on posts they can see" on public.post_comments;
create policy "Sharing members can comment on posts they can see"
    on public.post_comments for insert
    to authenticated
    with check (
        (select auth.uid()) = user_id
        and exists (select 1 from public.sightings s where s.id = post_comments.sighting_id)
        and exists (select 1 from public.profiles p
                    where p.user_id = (select auth.uid()) and p.share_sightings)
    );

drop policy if exists "Authors and post owners can remove comments" on public.post_comments;
create policy "Authors and post owners can remove comments"
    on public.post_comments for delete
    to authenticated
    using (
        (select auth.uid()) = user_id
        or exists (select 1 from public.sightings s
                   where s.id = post_comments.sighting_id and s.user_id = (select auth.uid()))
    );

-- A comment can be reported like a post or a dog: each report names exactly one of the three.
alter table public.reports
    add column if not exists comment_id bigint references public.post_comments (id) on delete cascade;
do $$
declare old_check record;
begin
    -- Replace the old "one of sighting or dog" check (whatever it was named).
    for old_check in
        select conname from pg_constraint
        where conrelid = 'public.reports'::regclass and contype = 'c'
          and pg_get_constraintdef(oid) like '%num_nonnulls%'
          and conname <> 'reports_one_target'
    loop
        execute format('alter table public.reports drop constraint %I', old_check.conname);
    end loop;
    if not exists (select 1 from pg_constraint
                   where conrelid = 'public.reports'::regclass and conname = 'reports_one_target') then
        alter table public.reports add constraint reports_one_target
            check (num_nonnulls(sighting_id, dog_id, comment_id) = 1);
    end if;
end $$;
create unique index if not exists reports_comment_unique
    on public.reports (user_id, comment_id) where comment_id is not null;


-- Delete my account (Settings > Account). The app only has the public key, which can't
-- remove sign-in accounts, so this function runs as its owner ("security definer") and
-- deletes exactly one account: the caller's own. Everything that belongs to it goes with
-- it ("on delete cascade" above): profile, sightings, tags, dogs, votes, ideas, reports
-- and blocks. Breeds they added stay, no longer linked to them ("on delete set null").
-- Photos are files, which the database can't delete, so the app removes them first
-- through Storage (SupabaseBackend.delete_account).
create or replace function public.delete_my_account()
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
    if auth.uid() is null then
        raise exception 'Not signed in';
    end if;
    delete from auth.users where id = auth.uid();
end;
$$;

revoke execute on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;


-- Community stats (Social > Stats), rebuilt every night by scripts/nightly_stats.py
-- (.github/workflows/nightly-stats.yml). They hold counts only: no member ids, no exact
-- places, and only sightings from members who share them (see cerberus/stats.py for the
-- privacy rules). Members can read them; only the nightly job writes them, through
-- load_stats() below with the project's secret key (never the app's publishable key).

-- How many shared sightings of each breed were seen on each day. Breeds nobody has
-- verified yet are counted together under "Other breeds".
create table if not exists public.stats_breed_days (
    day        date not null,
    breed      text not null check (char_length(breed) between 1 and 210),
    sightings  integer not null check (sightings > 0),
    primary key (day, breed)
);

-- Breeds spotted in each area (the town part of "Where", like "London"). An area is only
-- listed once at least 3 different members have spotted dogs there.
create table if not exists public.stats_area_breeds (
    area       text not null check (char_length(area) between 1 and 200),
    breed      text not null check (char_length(breed) between 1 and 210),
    sightings  integer not null check (sightings > 0),
    primary key (area, breed)
);

-- One row per nightly run: when it ran and what it counted (the page shows the latest).
create table if not exists public.stats_runs (
    id         bigint generated always as identity primary key,
    ran_at     timestamptz not null default now(),
    sightings  integer not null,
    members    integer not null,
    areas      integer not null
);

alter table public.stats_breed_days enable row level security;
alter table public.stats_area_breeds enable row level security;
alter table public.stats_runs enable row level security;

drop policy if exists "Members can read breed stats" on public.stats_breed_days;
create policy "Members can read breed stats"
    on public.stats_breed_days for select to authenticated using (true);

drop policy if exists "Members can read area stats" on public.stats_area_breeds;
create policy "Members can read area stats"
    on public.stats_area_breeds for select to authenticated using (true);

drop policy if exists "Members can read stats runs" on public.stats_runs;
create policy "Members can read stats runs"
    on public.stats_runs for select to authenticated using (true);

-- The nightly job's "load" step: swap in the new numbers in one transaction, so the page
-- never sees half-written stats. Each argument is a JSON list of rows. Only the secret
-- key (the service_role) may call it.
create or replace function public.load_stats(breed_days jsonb, area_breeds jsonb,
                                             total_sightings integer, total_members integer)
returns void
language plpgsql
set search_path = ''
as $$
begin
    delete from public.stats_breed_days where true;
    insert into public.stats_breed_days (day, breed, sightings)
        select r.day, r.breed, r.sightings
        from jsonb_to_recordset(breed_days) as r(day date, breed text, sightings integer);

    delete from public.stats_area_breeds where true;
    insert into public.stats_area_breeds (area, breed, sightings)
        select r.area, r.breed, r.sightings
        from jsonb_to_recordset(area_breeds) as r(area text, breed text, sightings integer);

    insert into public.stats_runs (sightings, members, areas)
        values (total_sightings, total_members,
                (select count(distinct area) from public.stats_area_breeds));
end;
$$;

revoke execute on function public.load_stats(jsonb, jsonb, integer, integer)
    from public, anon, authenticated;
grant execute on function public.load_stats(jsonb, jsonb, integer, integer) to service_role;


-- Indexes on linking columns that had none (Supabase's performance advisor, Dec 2026).
-- They keep deleting an account, a dog, a post or a comment quick as the tables grow,
-- because Postgres can find the rows that point at it without reading the whole table.
create index if not exists blocks_blocked_idx on public.blocks (blocked_id);
create index if not exists feature_suggestions_user_idx on public.feature_suggestions (user_id);
create index if not exists post_comments_user_idx on public.post_comments (user_id);
create index if not exists reports_sighting_idx on public.reports (sighting_id);
create index if not exists reports_dog_idx on public.reports (dog_id);
create index if not exists reports_comment_idx on public.reports (comment_id);
create index if not exists user_breeds_added_by_idx on public.user_breeds (added_by);


-- The Social feed in one trip (the app used to make 8 separate requests per look).
-- Returns {posts, profiles, tags, likes, comments, history} as JSON; the app puts them
-- together (backends._assemble_feed). "security invoker" means it runs as the member
-- asking, so every table's row-level security applies exactly as for separate queries:
-- it can't show anyone anything they couldn't already read.
-- history = the posters' earlier sightings, for which posts earned a badge.
create or replace function public.social_feed_page(feed_limit integer default 50)
returns jsonb
language sql
stable
security invoker
set search_path = ''
as $$
    with posts as (
        select s.id, s.user_id, s.breed, s.seen_on, s.location, s.dog_name, s.notes,
               s.photo_path, s.created_at
        from public.sightings s
        order by s.created_at desc, s.id desc
        limit least(greatest(feed_limit, 0), 200)
    ),
    comments as (
        select c.id, c.sighting_id, c.user_id, c.body, c.created_at
        from public.post_comments c
        where c.sighting_id in (select id from posts)
    )
    select jsonb_build_object(
        'posts', coalesce((select jsonb_agg(to_jsonb(p) order by p.created_at desc, p.id desc)
                           from posts p), '[]'::jsonb),
        'profiles', coalesce((select jsonb_agg(jsonb_build_object(
                                  'user_id', pr.user_id, 'username', pr.username,
                                  'avatar', pr.avatar, 'share_sightings', pr.share_sightings))
                              from public.profiles pr
                              where pr.user_id in (select user_id from posts
                                                   union select user_id from comments)),
                             '[]'::jsonb),
        'tags', coalesce((select jsonb_agg(jsonb_build_object(
                              'sighting_id', t.sighting_id, 'dog_id', t.dog_id)
                              order by t.sighting_id, t.dog_id)
                          from public.sighting_dogs t
                          where t.sighting_id in (select id from posts)), '[]'::jsonb),
        'likes', coalesce((select jsonb_agg(jsonb_build_object(
                               'sighting_id', l.sighting_id, 'user_id', l.user_id))
                           from public.post_likes l
                           where l.sighting_id in (select id from posts)), '[]'::jsonb),
        'comments', coalesce((select jsonb_agg(to_jsonb(c) order by c.created_at, c.id)
                              from comments c), '[]'::jsonb),
        'history', coalesce((select jsonb_agg(jsonb_build_object(
                                 'id', s.id, 'user_id', s.user_id, 'breed', s.breed,
                                 'seen_on', s.seen_on) order by s.seen_on, s.id)
                             from public.sightings s
                             where s.user_id in (select user_id from posts)), '[]'::jsonb)
    );
$$;

revoke execute on function public.social_feed_page(integer) from public, anon;
grant execute on function public.social_feed_page(integer) to authenticated;
