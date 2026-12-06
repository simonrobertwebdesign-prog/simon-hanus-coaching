// Discount codes (Simon, 6 Dec 2026; replaces the 2 Dec version).
// - Friend codes: after 2 months on Monthly or Premium, a client gets one code (coach presses "Give code").
//   A new person gets 15% off their first payment, any plan. Each code works for 3 friends at most.
//   For every friend who pays with it, the client gets 10% off their next monthly payment, stacking to
//   30% at most (3 friends). Simon adds that in Stripe (coupons "Friend reward 10% / 20% / 30%");
//   the coach area says when and presses "Done" afterwards.
//   Codes are made in Stripe (coupon "Friend's code 15%") and wait in the gift_codes table.
// - Family and friends: 100% off forever, one code per person, made in Stripe when Simon asks.
// Any code arrives on the site as ?code=XXXX, is passed to Stripe's payment page, and is saved
// with the new client's answers (gift_code) so the coach can see whose code it was.
import { isOwnAccount, planById } from "../config";
import { store } from "./util";

export const GIFT_MONTHS = 2;
export const FRIEND_OFF = 15; // % off the friend's first payment
export const REWARD_OFF = 10; // % off the client's next month, per friend
export const MAX_FRIENDS = 3;
const KEY = "shc-code";

// Whole months between the start date and today (1 Jan → 1 Mar = 2).
export function monthsWithUs(client, now = new Date()) {
  if (!client?.start_date) return 0;
  const s = new Date(client.start_date + "T12:00:00");
  let m = (now.getFullYear() - s.getFullYear()) * 12 + (now.getMonth() - s.getMonth());
  if (now.getDate() < s.getDate()) m -= 1;
  return Math.max(0, m);
}

// Only clients who pay every month earn a gift.
export const earnsGift = (client) => !!planById(client?.plan).checkinDays;
export const giftDue = (client, now) => earnsGift(client) && client.status === "active" && monthsWithUs(client, now) >= GIFT_MONTHS;

export const giftLink = (code) => `${location.origin}${import.meta.env.BASE_URL}?code=${encodeURIComponent(code)}#plans`;

// A code in the address (?code=FRIEND-XXXXX) is kept until the payment page, so it survives the questionnaire.
const clean = (c) => (/^[A-Za-z0-9-]{3,30}$/.test(c || "") ? c.toUpperCase() : "");
export function keepCodeFromUrl(search = location.search) {
  const c = clean(new URLSearchParams(search).get("code"));
  if (c) store(KEY, c);
}
export const savedCode = () => clean(store(KEY));
export const forgetCode = () => store(KEY, null);

// Clients who've earned a gift but haven't been given a code yet, and how many codes are left.
export function giftsWaiting(clients = [], codes = [], now) {
  const given = new Set(codes.filter((c) => c.client_id).map((c) => c.client_id));
  return {
    due: clients.filter((c) => giftDue(c, now) && !given.has(c.id)),
    left: codes.filter((c) => !c.client_id && !c.given_at).length,
  };
}

// Rewards waiting: friends who paid with a client's code but whose 10% hasn't been added yet.
// uses: [{ code, friend_id, used_at, reward_given_at }]. One entry per giver, percent capped at 30.
export function rewardsDue(codes = [], uses = [], clients = []) {
  const byId = new Map(clients.map((c) => [c.id, c]));
  return codes
    .filter((c) => c.client_id)
    .map((c) => {
      const mine = uses.filter((u) => u.code === c.code);
      const waiting = mine.filter((u) => !u.reward_given_at);
      return { code: c.code, client: byId.get(c.client_id), clientId: c.client_id, friends: mine.length, waiting: waiting.length };
    })
    .filter((r) => r.waiting > 0)
    .map((r) => ({ ...r, percent: Math.min(r.waiting * REWARD_OFF, MAX_FRIENDS * REWARD_OFF) }));
}

// New clients who came with a given code that isn't recorded as used yet (the coach checks Stripe, then confirms).
export function codeUsesToConfirm(clients = [], codes = [], uses = []) {
  const given = new Map(codes.filter((c) => c.client_id).map((c) => [c.code, c]));
  const recorded = new Set(uses.map((u) => u.friend_id));
  return clients
    .filter((c) => c.gift_code && given.has(c.gift_code) && given.get(c.gift_code).client_id !== c.id && !recorded.has(c.id) && ["active", "paid"].includes(c.status))
    .map((c) => ({ friend: c, code: c.gift_code, giverId: given.get(c.gift_code).client_id }));
}

// Everything the coach area and the daily run need in one go.
// came: [{ client_id, gift_code }] from the questionnaires (codes that arrived through a link).
export function giftWork(clients = [], codes = [], uses = [], came = [], now) {
  clients = clients.filter((c) => !isOwnAccount(c)); // Simon's own account earns no codes
  const withCode = clients.map((c) => ({ ...c, gift_code: came.find((x) => x.client_id === c.id)?.gift_code }));
  return { ...giftsWaiting(clients, codes, now), rewards: rewardsDue(codes, uses, clients), confirm: codeUsesToConfirm(withCode, codes, uses) };
}
export const giftCount = (w) => w.due.length + w.rewards.length + w.confirm.length;
