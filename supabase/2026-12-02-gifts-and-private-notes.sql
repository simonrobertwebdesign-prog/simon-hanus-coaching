-- 2 Dec 2026: gift codes for friends, and the coach's private notes moved to their own table.
-- Applied to project azoywyvjgxnwohiihegs on 2 Dec 2026, 15:21 (Simon: "yes, run the 2 Dec SQL").

-- 1. Private notes. clients.coach_notes sat on the client's own row, which the client can read,
--    so the coach's private notes could be seen by the client through the database API.
create table if not exists public.client_notes (
  client_id uuid primary key references public.clients(id) on delete cascade,
  notes text not null default '',
  updated_at timestamptz not null default now()
);
alter table public.client_notes enable row level security;
drop policy if exists "coach only notes" on public.client_notes;
create policy "coach only notes" on public.client_notes for all using (public.is_coach()) with check (public.is_coach());
insert into public.client_notes (client_id, notes)
  select id, coach_notes from public.clients where coach_notes <> ''
  on conflict (client_id) do nothing;
update public.clients set coach_notes = '' where coach_notes <> '';

-- 2. Gift codes. Simon makes one-use codes in Stripe (coupon "Gift from a friend", 30% off the first
--    payment, new customers only) and they wait here until the coach gives one to a client who has
--    been with us 3 months. The client then sees their code in their client area.
create table if not exists public.gift_codes (
  code text primary key,
  client_id uuid unique references public.clients(id) on delete set null,
  given_at timestamptz,
  created_at timestamptz not null default now()
);
alter table public.gift_codes enable row level security;
drop policy if exists "coach manages gift codes" on public.gift_codes;
create policy "coach manages gift codes" on public.gift_codes for all using (public.is_coach()) with check (public.is_coach());
drop policy if exists "client sees own gift code" on public.gift_codes;
create policy "client sees own gift code" on public.gift_codes for select using (client_id = (select auth.uid()));

insert into public.gift_codes (code) values
  ('GIFT-3HFFE'), ('GIFT-BPNH4'), ('GIFT-DAGNC'), ('GIFT-6V9LV'), ('GIFT-HN3JD')
on conflict (code) do nothing;

-- Give the next unused code to a client (coach only). Gives back the same code if they already have one.
create or replace function public.give_gift(p_client uuid) returns text
language plpgsql security definer set search_path = public as $$
declare c text;
begin
  if not is_coach() then raise exception 'Coach only'; end if;
  select code into c from gift_codes where client_id = p_client;
  if c is not null then return c; end if;
  select code into c from gift_codes where client_id is null and given_at is null
    order by created_at, code limit 1 for update skip locked;
  if c is null then raise exception 'No gift codes left. Make more in Stripe, then add them in the coach area.'; end if;
  update gift_codes set client_id = p_client, given_at = now() where code = c;
  return c;
end $$;
revoke execute on function public.give_gift(uuid) from public, anon;
grant execute on function public.give_gift(uuid) to authenticated;

-- 3. Faster look-ups by client as the client list grows (Supabase performance advisor).
create index if not exists plans_client_id_idx on public.plans (client_id);
create index if not exists workouts_client_id_idx on public.workouts (client_id);
create index if not exists checkins_client_id_idx on public.checkins (client_id);
create index if not exists messages_client_id_idx on public.messages (client_id);
create index if not exists photos_client_id_idx on public.photos (client_id);
create index if not exists questionnaires_client_id_idx on public.questionnaires (client_id);
