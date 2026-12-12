-- GreenSwap database schema for Supabase (PostgreSQL).
-- Run this file in Supabase Dashboard -> SQL Editor on a new/empty project.
-- The application uses the Supabase anon/publishable key only. Never put a service
-- role key in Streamlit secrets or a local .env file.

create extension if not exists pgcrypto;
create schema if not exists private;
revoke all on schema private from public;
grant usage on schema private to authenticated;

-- -----------------------------------------------------------------------------
-- USER PROFILES
-- Supabase Auth stores passwords in auth.users. This table stores app profile data.
-- The role is intentionally NOT copied from user metadata, which users can edit.
-- -----------------------------------------------------------------------------

create table if not exists public.users (
    id uuid primary key default gen_random_uuid(),
    auth_user_id uuid not null unique references auth.users(id) on delete cascade,
    name varchar(120) not null,
    email varchar(255) not null unique,
    phone varchar(30) not null default '',
    role varchar(20) not null default 'user' check (role in ('user', 'admin')),
    status varchar(20) not null default 'active' check (status in ('active', 'suspended')),
    created_at timestamptz not null default now(),
    constraint users_name_length check (char_length(trim(name)) >= 2)
);

create index if not exists idx_users_auth_user_id on public.users(auth_user_id);

create or replace function private.current_profile_id()
returns uuid
language sql
stable
security definer
set search_path = ''
as $$
    select u.id
    from public.users as u
    where u.auth_user_id = (select auth.uid())
      and u.status = 'active'
    limit 1;
$$;

create or replace function private.is_admin()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
    select exists (
        select 1
        from public.users as u
        where u.auth_user_id = (select auth.uid())
          and u.status = 'active'
          and u.role = 'admin'
    );
$$;

revoke all on function private.current_profile_id() from public;
revoke all on function private.is_admin() from public;
grant execute on function private.current_profile_id() to authenticated;
grant execute on function private.is_admin() to authenticated;

create or replace function public.handle_new_auth_user()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
    insert into public.users (auth_user_id, name, email, phone)
    values (
        new.id,
        coalesce(nullif(trim(new.raw_user_meta_data ->> 'name'), ''), 'GreenSwap User'),
        lower(new.email),
        coalesce(new.raw_user_meta_data ->> 'phone', '')
    )
    on conflict (auth_user_id) do update
       set email = excluded.email;

    return new;
end;
$$;

-- Recreate the trigger so re-running this schema does not add duplicates.
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
after insert on auth.users
for each row execute function public.handle_new_auth_user();
revoke all on function public.handle_new_auth_user() from public, anon, authenticated;

-- Backfill profiles for Auth accounts that existed before this trigger was installed.
insert into public.users (auth_user_id, name, email, phone)
select
    a.id,
    coalesce(nullif(trim(a.raw_user_meta_data ->> 'name'), ''), 'GreenSwap User'),
    lower(a.email),
    coalesce(a.raw_user_meta_data ->> 'phone', '')
from auth.users as a
where a.email is not null
on conflict (auth_user_id) do nothing;

-- Only public display names are exposed to other authenticated users.
-- The view intentionally omits email, phone, role and account status.
create or replace view public.public_profiles as
select id, name
from public.users;

-- -----------------------------------------------------------------------------
-- MARKETPLACE LISTINGS
-- -----------------------------------------------------------------------------

create table if not exists public.listings (
    id uuid primary key default gen_random_uuid(),
    owner_id uuid not null references public.users(id) on delete cascade,
    title varchar(180) not null,
    category varchar(80) not null,
    description text not null,
    item_condition varchar(40) not null check (item_condition in ('New', 'Like new', 'Good', 'Fair')),
    listing_type varchar(20) not null check (listing_type in ('Donation', 'Exchange', 'Sale')),
    price numeric(10, 2) not null default 0 check (price >= 0),
    image_path varchar(500),
    status varchar(20) not null default 'available'
        check (status in ('available', 'reserved', 'completed', 'removed')),
    created_at timestamptz not null default now(),
    constraint listings_title_length check (char_length(trim(title)) >= 3),
    constraint listings_description_length check (char_length(trim(description)) >= 10),
    constraint listings_price_rule check (
        (listing_type = 'Sale' and price > 0)
        or (listing_type <> 'Sale' and price = 0)
    )
);

create index if not exists idx_listings_status_created on public.listings(status, created_at desc);
create index if not exists idx_listings_owner_created on public.listings(owner_id, created_at desc);

-- -----------------------------------------------------------------------------
-- FOOD SHARING
-- -----------------------------------------------------------------------------

create table if not exists public.food_listings (
    id uuid primary key default gen_random_uuid(),
    owner_id uuid not null references public.users(id) on delete cascade,
    title varchar(180) not null,
    description text not null default '',
    quantity varchar(100) not null,
    pickup_location varchar(255) not null,
    available_until date not null,
    status varchar(20) not null default 'available'
        check (status in ('available', 'reserved', 'completed', 'removed')),
    created_at timestamptz not null default now(),
    constraint food_title_length check (char_length(trim(title)) >= 2),
    constraint food_quantity_length check (char_length(trim(quantity)) >= 1),
    constraint food_pickup_length check (char_length(trim(pickup_location)) >= 2)
);

create index if not exists idx_food_status_expiry on public.food_listings(status, available_until);
create index if not exists idx_food_owner_created on public.food_listings(owner_id, created_at desc);

-- -----------------------------------------------------------------------------
-- REQUESTS
-- A request points to exactly one product listing OR one food listing.
-- State transitions are performed through the database RPC functions below.
-- -----------------------------------------------------------------------------

create table if not exists public.requests (
    id uuid primary key default gen_random_uuid(),
    listing_id uuid references public.listings(id) on delete restrict,
    food_listing_id uuid references public.food_listings(id) on delete restrict,
    requester_id uuid not null references public.users(id) on delete cascade,
    owner_id uuid not null references public.users(id) on delete cascade,
    message varchar(1000) not null default '',
    status varchar(20) not null default 'pending'
        check (status in ('pending', 'accepted', 'declined', 'completed', 'cancelled')),
    created_at timestamptz not null default now(),
    constraint requests_exactly_one_target check (
        (listing_id is not null and food_listing_id is null)
        or (listing_id is null and food_listing_id is not null)
    ),
    constraint requests_different_users check (requester_id <> owner_id)
);

create unique index if not exists uq_active_product_request
    on public.requests(listing_id, requester_id)
    where listing_id is not null and status in ('pending', 'accepted', 'completed');
create unique index if not exists uq_active_food_request
    on public.requests(food_listing_id, requester_id)
    where food_listing_id is not null and status in ('pending', 'accepted', 'completed');
create index if not exists idx_requests_owner_status on public.requests(owner_id, status, created_at desc);
create index if not exists idx_requests_requester on public.requests(requester_id, created_at desc);

-- -----------------------------------------------------------------------------
-- NOTIFICATIONS AND IMPACT EVENTS
-- -----------------------------------------------------------------------------

create table if not exists public.notifications (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references public.users(id) on delete cascade,
    title varchar(150) not null,
    message varchar(1000) not null,
    is_read boolean not null default false,
    created_at timestamptz not null default now()
);

create index if not exists idx_notifications_user_created
    on public.notifications(user_id, created_at desc);

create table if not exists public.impact_events (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references public.users(id) on delete cascade,
    event_type varchar(20) not null check (event_type in ('shared', 'received')),
    item_type varchar(20) not null check (item_type in ('product', 'food')),
    item_id uuid not null,
    notes varchar(500) not null default '',
    created_at timestamptz not null default now(),
    constraint impact_event_unique unique(user_id, event_type, item_type, item_id)
);

create index if not exists idx_impact_user_created on public.impact_events(user_id, created_at desc);

-- -----------------------------------------------------------------------------
-- RLS HELPERS AND POLICIES
-- -----------------------------------------------------------------------------

-- Status changes that reserve or complete an item must go through the RPC
-- functions below. Signed-in owners may only remove an available item directly.
create or replace function private.guard_item_status_change()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
    if new.status is distinct from old.status
       and current_setting('greenswap.workflow_transition', true) is distinct from 'on' then
        if not (old.status = 'available' and new.status = 'removed'
                and new.owner_id = old.owner_id) then
            raise exception 'Item status can only be changed through the request workflow.';
        end if;
    end if;
    return new;
end;
$$;
revoke all on function private.guard_item_status_change() from public;

drop trigger if exists listings_status_guard on public.listings;
create trigger listings_status_guard
before update on public.listings
for each row execute function private.guard_item_status_change();

drop trigger if exists food_status_guard on public.food_listings;
create trigger food_status_guard
before update on public.food_listings
for each row execute function private.guard_item_status_change();

alter table public.users enable row level security;
alter table public.listings enable row level security;
alter table public.food_listings enable row level security;
alter table public.requests enable row level security;
alter table public.notifications enable row level security;
alter table public.impact_events enable row level security;

-- Users may read their own private profile; admins may read all profiles.
drop policy if exists users_select_self_or_admin on public.users;
create policy users_select_self_or_admin
on public.users for select to authenticated
using (auth_user_id = (select auth.uid()) or (select private.is_admin()));

-- Listings visible to signed-in users unless removed; owners/admins can see removed ones.
drop policy if exists listings_select_visible on public.listings;
create policy listings_select_visible
on public.listings for select to authenticated
using (status <> 'removed' or owner_id = (select private.current_profile_id()) or (select private.is_admin()));

drop policy if exists listings_insert_owner on public.listings;
create policy listings_insert_owner
on public.listings for insert to authenticated
with check (owner_id = (select private.current_profile_id()));

drop policy if exists listings_update_owner_or_admin on public.listings;
create policy listings_update_owner_or_admin
on public.listings for update to authenticated
using (owner_id = (select private.current_profile_id()) or (select private.is_admin()))
with check (owner_id = (select private.current_profile_id()) or (select private.is_admin()));

-- Food offers follow the same visibility and ownership rules.
drop policy if exists food_select_visible on public.food_listings;
create policy food_select_visible
on public.food_listings for select to authenticated
using (status <> 'removed' or owner_id = (select private.current_profile_id()) or (select private.is_admin()));

drop policy if exists food_insert_owner on public.food_listings;
create policy food_insert_owner
on public.food_listings for insert to authenticated
with check (owner_id = (select private.current_profile_id()));

drop policy if exists food_update_owner_or_admin on public.food_listings;
create policy food_update_owner_or_admin
on public.food_listings for update to authenticated
using (owner_id = (select private.current_profile_id()) or (select private.is_admin()))
with check (owner_id = (select private.current_profile_id()) or (select private.is_admin()));

-- Only request participants and admins can read a request.
drop policy if exists requests_select_participants on public.requests;
create policy requests_select_participants
on public.requests for select to authenticated
using (
    requester_id = (select private.current_profile_id())
    or owner_id = (select private.current_profile_id())
    or (select private.is_admin())
);

-- Users may request only another user's currently available listing.
drop policy if exists requests_insert_valid_requester on public.requests;
create policy requests_insert_valid_requester
on public.requests for insert to authenticated
with check (
    requester_id = (select private.current_profile_id())
    and requester_id <> owner_id
    and (
        (
            listing_id is not null and food_listing_id is null
            and exists (
                select 1 from public.listings as l
                where l.id = requests.listing_id
                  and l.owner_id = requests.owner_id
                  and l.status = 'available'
            )
        )
        or
        (
            food_listing_id is not null and listing_id is null
            and exists (
                select 1 from public.food_listings as f
                where f.id = requests.food_listing_id
                  and f.owner_id = requests.owner_id
                  and f.status = 'available'
                  and f.available_until >= current_date
            )
        )
    )
);

-- Notifications are private to their recipient.
drop policy if exists notifications_select_owner on public.notifications;
create policy notifications_select_owner
on public.notifications for select to authenticated
using (user_id = (select private.current_profile_id()));

drop policy if exists notifications_update_owner on public.notifications;
create policy notifications_update_owner
on public.notifications for update to authenticated
using (user_id = (select private.current_profile_id()))
with check (user_id = (select private.current_profile_id()));

-- Impact history is private to each account.
drop policy if exists impact_select_owner on public.impact_events;
create policy impact_select_owner
on public.impact_events for select to authenticated
using (user_id = (select private.current_profile_id()));

-- Remove any default anonymous/public table privileges, then grant the app's
-- authenticated role only the operations it uses. RLS still decides row access.
revoke all on public.users, public.listings, public.food_listings, public.requests,
    public.notifications, public.impact_events from public, anon;

grant select on public.users to authenticated;
grant select, insert, update on public.listings to authenticated;
grant select, insert, update on public.food_listings to authenticated;
grant select, insert on public.requests to authenticated;
grant select on public.notifications to authenticated;
grant update (is_read) on public.notifications to authenticated;
grant select on public.impact_events to authenticated;
revoke all on public.public_profiles from public, anon;
grant select on public.public_profiles to authenticated;

-- -----------------------------------------------------------------------------
-- DATABASE-SIDE WORKFLOWS
-- Transitions happen in a single transaction to avoid double-claiming an item.
-- -----------------------------------------------------------------------------

create or replace function public.accept_request(p_request_id uuid)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
    v_profile_id uuid;
    v_request public.requests%rowtype;
    v_updated_id uuid;
begin
    v_profile_id := private.current_profile_id();
    if v_profile_id is null then
        raise exception 'Your session is not active.';
    end if;

    select * into v_request
    from public.requests
    where id = p_request_id
    for update;

    if not found or v_request.owner_id <> v_profile_id then
        raise exception 'Request not found or you are not its owner.';
    end if;
    if v_request.status <> 'pending' then
        raise exception 'This request is no longer pending.';
    end if;

    perform set_config('greenswap.workflow_transition', 'on', true);

    if v_request.listing_id is not null then
        update public.listings
        set status = 'reserved'
        where id = v_request.listing_id
          and owner_id = v_profile_id
          and status = 'available'
        returning id into v_updated_id;
    else
        update public.food_listings
        set status = 'reserved'
        where id = v_request.food_listing_id
          and owner_id = v_profile_id
          and status = 'available'
          and available_until >= current_date
        returning id into v_updated_id;
    end if;

    if v_updated_id is null then
        raise exception 'This item is no longer available.';
    end if;

    update public.requests
    set status = 'accepted'
    where id = p_request_id;

    return true;
end;
$$;

create or replace function public.decline_request(p_request_id uuid)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
    v_profile_id uuid;
    v_request public.requests%rowtype;
begin
    v_profile_id := private.current_profile_id();
    if v_profile_id is null then
        raise exception 'Your session is not active.';
    end if;

    select * into v_request
    from public.requests
    where id = p_request_id
    for update;

    if not found or v_request.owner_id <> v_profile_id then
        raise exception 'Request not found or you are not its owner.';
    end if;
    if v_request.status <> 'pending' then
        raise exception 'This request is no longer pending.';
    end if;

    update public.requests set status = 'declined' where id = p_request_id;
    return true;
end;
$$;

create or replace function public.complete_request(p_request_id uuid)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
    v_profile_id uuid;
    v_request public.requests%rowtype;
    v_updated_id uuid;
begin
    v_profile_id := private.current_profile_id();
    if v_profile_id is null then
        raise exception 'Your session is not active.';
    end if;

    select * into v_request
    from public.requests
    where id = p_request_id
    for update;

    if not found or v_request.owner_id <> v_profile_id then
        raise exception 'Request not found or you are not its owner.';
    end if;
    if v_request.status <> 'accepted' then
        raise exception 'Only accepted requests can be completed.';
    end if;

    perform set_config('greenswap.workflow_transition', 'on', true);

    if v_request.listing_id is not null then
        update public.listings
        set status = 'completed'
        where id = v_request.listing_id
          and owner_id = v_profile_id
          and status = 'reserved'
        returning id into v_updated_id;
    else
        update public.food_listings
        set status = 'completed'
        where id = v_request.food_listing_id
          and owner_id = v_profile_id
          and status = 'reserved'
        returning id into v_updated_id;
    end if;

    if v_updated_id is null then
        raise exception 'The reserved item could not be completed.';
    end if;

    update public.requests set status = 'completed' where id = p_request_id;
    return true;
end;
$$;

create or replace function public.admin_set_user_status(p_user_id uuid, p_status text)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
    v_admin_id uuid;
begin
    v_admin_id := private.current_profile_id();
    if v_admin_id is null or not private.is_admin() then
        raise exception 'Administrator access required.';
    end if;
    if p_status not in ('active', 'suspended') then
        raise exception 'Invalid account status.';
    end if;
    if p_user_id = v_admin_id then
        raise exception 'You cannot change your own account status.';
    end if;

    update public.users
    set status = p_status
    where id = p_user_id and role <> 'admin';

    if not found then
        raise exception 'User not found or administrator accounts cannot be modified.';
    end if;
    return true;
end;
$$;

revoke all on function public.accept_request(uuid) from public;
revoke all on function public.decline_request(uuid) from public;
revoke all on function public.complete_request(uuid) from public;
revoke all on function public.admin_set_user_status(uuid, text) from public;
grant execute on function public.accept_request(uuid) to authenticated;
grant execute on function public.decline_request(uuid) to authenticated;
grant execute on function public.complete_request(uuid) to authenticated;
grant execute on function public.admin_set_user_status(uuid, text) to authenticated;

-- Notify participants and record impact when a request is created or changes state.
create or replace function public.handle_request_activity()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
    v_item_title text;
    v_requester_name text;
    v_item_type text;
    v_item_id uuid;
begin
    if new.listing_id is not null then
        select title into v_item_title from public.listings where id = new.listing_id;
        v_item_type := 'product';
        v_item_id := new.listing_id;
    else
        select title into v_item_title from public.food_listings where id = new.food_listing_id;
        v_item_type := 'food';
        v_item_id := new.food_listing_id;
    end if;

    select name into v_requester_name from public.users where id = new.requester_id;

    if tg_op = 'INSERT' then
        insert into public.notifications(user_id, title, message)
        values (
            new.owner_id,
            case when v_item_type = 'food' then 'New food request' else 'New product request' end,
            coalesce(v_requester_name, 'A GreenSwap user') || ' requested ' || coalesce(v_item_title, 'your listing') || '.'
        );
        return new;
    end if;

    if old.status is distinct from new.status then
        if new.status = 'accepted' then
            insert into public.notifications(user_id, title, message)
            values (new.requester_id, 'Request accepted', 'Your request for ' || coalesce(v_item_title, 'the item') || ' was accepted.');
        elsif new.status = 'declined' then
            insert into public.notifications(user_id, title, message)
            values (new.requester_id, 'Request declined', 'Your request for ' || coalesce(v_item_title, 'the item') || ' was declined.');
        elsif new.status = 'completed' then
            insert into public.notifications(user_id, title, message)
            values (new.requester_id, 'Exchange completed', coalesce(v_item_title, 'The item') || ' was marked completed.');

            insert into public.impact_events(user_id, event_type, item_type, item_id, notes)
            values
                (new.owner_id, 'shared', v_item_type, v_item_id, 'Completed GreenSwap request'),
                (new.requester_id, 'received', v_item_type, v_item_id, 'Completed GreenSwap request')
            on conflict (user_id, event_type, item_type, item_id) do nothing;
        end if;
    end if;

    return new;
end;
$$;

revoke all on function public.handle_request_activity() from public, anon, authenticated;
drop trigger if exists request_activity_trigger on public.requests;
drop trigger if exists request_activity_insert_trigger on public.requests;
create trigger request_activity_insert_trigger
after insert on public.requests
for each row execute function public.handle_request_activity();

drop trigger if exists request_activity_update_trigger on public.requests;
create trigger request_activity_update_trigger
after update of status on public.requests
for each row execute function public.handle_request_activity();

-- -----------------------------------------------------------------------------
-- INITIAL ADMIN SETUP
-- 1. Register normally in the app and confirm your email.
-- 2. Run the following SQL manually, replacing the email address:
--    update public.users set role = 'admin' where email = 'you@example.com';
-- 3. Log out and log back in.
-- -----------------------------------------------------------------------------
