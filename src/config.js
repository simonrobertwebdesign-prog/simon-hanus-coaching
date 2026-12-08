// Everything Simon might want to change lives here.

export const BRAND = {
  name: "Simon Hanus Coaching",
  coach: "Simon Hanus",
  // The email clients can write to (the same support email Stripe shows on receipts).
  contactEmail: "hsimonrobert26@gmail.com",
  // Postal address on the terms and privacy pages (UK law for selling online). Simon, 30 Nov 2026.
  address: "6 Westfield View, Combe, Oxfordshire OX29 8FA",
  // TODO(Simon): Instagram / TikTok handles, if you want them on the site.
  socials: [],
};

// Supabase (logins, database, private photos). The URL and the "publishable"
// key are safe to be public: the database rules decide who sees what.
// Leave empty to run the site in demo mode.
export const SUPABASE_URL = import.meta.env.VITE_SUPABASE_URL || "https://azoywyvjgxnwohiihegs.supabase.co";
export const SUPABASE_KEY = import.meta.env.VITE_SUPABASE_KEY || "sb_publishable_ji_2gRGACS85xH-ReKGedA_ow44PaX8";

// The clickable preview is built in "preview" mode and always uses demo data.
export const DEMO = import.meta.env.MODE === "preview" || !SUPABASE_URL || !SUPABASE_KEY;

// Plates: a heavier plate means more coaching. Each level has its own accent ring:
// steel (one-off), crimson (monthly), purple (premium).
export const PLANS = [
  {
    id: "oneoff",
    name: "One-off plan",
    price: 80,
    period: "once",
    plate: 15,
    colour: "steel",
    checkinDays: null,
    blurb: "The essentials questionnaire, then a training plan and a food plan built from it. Yours to keep.",
    // The cards only list what differs; every plan also gets the client area (see ALL_PLANS).
    includes: [
      "Essentials questionnaire",
      "Training plan built for you",
      "Food plan built for you",
      "Guide to adjusting it yourself",
    ],
    missing: ["Check-ins with your coach", "Shopping list for your supermarket"],
    // Stripe payment links: REAL payments (live Stripe account "Simon Hanus Coaching", since 29 Nov 2026).
    // Test links, for trying things without money: oneoff test_eVq4gybnn04kaLnbw60RG00, monthly test_9B68wOajj7wM6v7bw60RG01, premium test_aFa00i6333gw8DffMm0RG02.
    paymentLink: "https://buy.stripe.com/5kQ6oG2LGbU0dnI5vS2B202",
  },
  {
    id: "monthly",
    name: "Monthly coaching",
    price: 60,
    period: "month",
    plate: 20,
    colour: "crimson",
    checkinDays: 14,
    // No "Recommended" badge on any plan: people pick for themselves (Simon, 30 Nov: "no recommended badge let them decide").
    blurb: "A fuller questionnaire for a more detailed plan, and a check-in every 2 weeks that moves it forward with you.",
    includes: [
      "Fuller questionnaire: your day, history and habits",
      "Training plan built for you",
      "Food plan built around how you eat now",
      "Check-in every 2 weeks",
      "Plan changes as you progress",
    ],
    missing: ["Shopping list for your supermarket"],
    paymentLink: "https://buy.stripe.com/aFa00i3PK2jqgzUf6s2B201",
  },
  {
    id: "premium",
    name: "Premium coaching",
    price: 100,
    period: "month",
    plate: 25,
    colour: "purple",
    checkinDays: 7,
    blurb: "The full questionnaire for the most tailored plans, a weekly shopping list for your supermarket, and a check-in every week.",
    shoppingList: true,
    includes: [
      "Full questionnaire: everything, shops and budget too",
      "Training plan built for you",
      "Food plan from your own supermarket, in your budget",
      "Weekly shopping list with amounts and prices",
      "Check-in every week",
      "Plan changes as you progress",
      "Replies to your messages first",
    ],
    missing: [],
    paymentLink: "https://buy.stripe.com/14A9AS2LG9LS6Zk8I42B200",
  },
];

export const planById = (id) => PLANS.find((p) => p.id === id) || PLANS[1];

// What every plan gets, whichever plate.
export const ALL_PLANS = "Every plan includes your client area: log every set, see your progress charts, and keep private progress photos.";

// The compare table under the plan cards. One row per difference, in plain words.
export const COMPARE = [
  ["Questionnaire", "Essentials", "Fuller: your day, history and habits", "Everything, shops and budget too"],
  ["Training plan", "Built from your answers", "Built from more detail", "Built from everything you tell us"],
  ["Food plan", "Built for you", "Built around how you eat now", "From your supermarket, in your budget"],
  ["Shopping list", null, null, "Every week, with amounts and prices"],
  ["Check-ins", null, "Every 2 weeks", "Every week"],
  ["Plan changes", "You adjust it with the guide", "As you progress", "As you progress, small tweaks weekly"],
  ["Messages to your coach", "Yes", "Yes", "Answered first"],
  ["Client area, charts and photos", true, true, true],
];

// Simon's own client account (6 Dec 2026: "i still also want to use my own website ... so i can be like my own client"),
// and his mum's and brother's (8 Dec 2026: "no payments just like me just straight in", training only for now).
// Marked paid with this in place of a Stripe session, so the daily run never looks for a payment,
// never drafts plans by itself and gives no friend codes. Check-ins happen once both plans are live.
export const OWN_ACCOUNT = "own-account";
export const isOwnAccount = (c) => c?.stripe_session_id === OWN_ACCOUNT;

// Stripe's page where clients manage or cancel a subscription.
export const STRIPE_CUSTOMER_PORTAL = "https://billing.stripe.com/p/login/14A9AS2LG9LS6Zk8I42B200";

// Advert test (30 Nov 2026): each advert's link ends in ?utm_source=meta&utm_campaign=test1&utm_content=adN.
// The questionnaire keeps which advert someone came from, and the coach area shows it as "Came from".
export const ADS = {
  ad1: "Advert 1: Stronger by design",
  ad2: "Advert 2: Your shopping list",
  ad3: "Advert 3: Checked by your coach",
};
export function adFromUrl(search = typeof location !== "undefined" ? location.search : "") {
  const q = new URLSearchParams(search);
  const content = q.get("utm_content"), source = q.get("utm_source"), campaign = q.get("utm_campaign");
  if (!content && !source) return "";
  const name = ADS[content] || content || "An advert or link";
  const where = [source, campaign].filter(Boolean).join(", ");
  return (where ? `${name} (${where})` : name).slice(0, 120);
}
