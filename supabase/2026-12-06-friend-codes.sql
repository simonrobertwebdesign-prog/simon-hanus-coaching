-- Friend codes, version 2 (Simon, 6 Dec 2026). Stripe side done 6 Dec 19:35 (coupon OZOl4b3w + 10 codes, rewards uo3HWcup/cFNNEk9q/Wc4Lhbi4, old GIFT codes archived).
-- After 2 months on Monthly or Premium a client gets one code. A new person gets 15% off their first
-- payment; each code works for 3 friends at most; for every friend who pays with it, the client gets
-- 10% off their next month (up to 30%). Safe to run twice.

-- Which friend used which code, and whether the giver's 10% has been added in Stripe yet.
create table if not exists public.gift_uses (
  id uuid primary key default gen_random_uuid(),
  code text not null references public.gift_codes(code) on update cascade on delete cascade,
  friend_id uuid unique references public.clients(id) on delete set null,
  used_at timestamptz not null default now(),
  reward_given_at timestamptz
);
create index if not exists gift_uses_code_idx on public.gift_uses (code);
alter table public.gift_uses enable row level security;
drop policy if exists "coach manages gift uses" on public.gift_uses;
create policy "coach manages gift uses" on public.gift_uses for all using (public.is_coach()) with check (public.is_coach());
drop policy if exists "client sees uses of own code" on public.gift_uses;
create policy "client sees uses of own code" on public.gift_uses for select
  using (exists (select 1 from public.gift_codes g where g.code = gift_uses.code and g.client_id = (select auth.uid())));

-- The coach (or the daily run, after checking Stripe) records that a friend paid with a code.
create or replace function public.record_gift_use(p_code text, p_friend uuid) returns int
language plpgsql security definer set search_path = public as $$
declare giver uuid; n int;
begin
  if not is_coach() then raise exception 'Coach only'; end if;
  select client_id into giver from gift_codes where code = p_code for update; -- one at a time per code
  if giver is null then raise exception 'That code has not been given to anyone.'; end if;
  if giver = p_friend then raise exception 'A client cannot use their own code.'; end if;
  select count(*) into n from gift_uses where code = p_code;
  if exists (select 1 from gift_uses where friend_id = p_friend) then return n; end if;
  if n >= 3 then raise exception 'This code has already been used by 3 friends.'; end if;
  insert into gift_uses (code, friend_id) values (p_code, p_friend);
  return n + 1;
end $$;
revoke execute on function public.record_gift_use(text, uuid) from public, anon;
grant execute on function public.record_gift_use(text, uuid) to authenticated;

-- Swap the 5 unused 30% codes for 15% ones (same rows, new codes), and add 5 more.
update public.gift_codes set code = 'FRIEND-MTQZ3' where code = 'GIFT-3HFFE' and client_id is null;
update public.gift_codes set code = 'FRIEND-ZMGVQ' where code = 'GIFT-BPNH4' and client_id is null;
update public.gift_codes set code = 'FRIEND-GKEAQ' where code = 'GIFT-DAGNC' and client_id is null;
update public.gift_codes set code = 'FRIEND-RM77P' where code = 'GIFT-6V9LV' and client_id is null;
update public.gift_codes set code = 'FRIEND-J4C3T' where code = 'GIFT-HN3JD' and client_id is null;
insert into public.gift_codes (code) values
  ('FRIEND-WT4GH'), ('FRIEND-QAWDE'), ('FRIEND-EFV48'), ('FRIEND-EPT7E'), ('FRIEND-7KBTM')
on conflict (code) do nothing;
