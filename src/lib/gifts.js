// Discount codes (Simon, 2 Dec 2026).
// - Gift for a friend: after 3 months on Monthly or Premium, a client gets one code to give away:
//   30% off a new person's first payment, any plan. Codes are made in Stripe (coupon "Gift from a friend")
//   and wait in the gift_codes table until the coach presses "Give gift code".
// - Family and friends: 100% off forever, one code per person, made in Stripe when Simon asks.
// Any code arrives on the site as ?code=XXXX and is passed to Stripe's payment page.
import { planById } from "../config";
import { store } from "./util";

export const GIFT_MONTHS = 3;
const KEY = "shc-code";

// Whole months between the start date and today (1 Jan → 1 Apr = 3).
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

// A code in the address (?code=GIFT-XXXXX) is kept until the payment page, so it survives the questionnaire.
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
