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
    blurb: "Your training plan and food plan, built from your answers. Yours to keep.",
    includes: [
      "Training plan built for you",
      "Food plan and shopping list for your shop",
      "Client area to log every set",
      "Progress charts and photos",
      "Guide to adjusting it yourself",
    ],
    missing: ["Check-ins with your coach", "Plan changes by your coach"],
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
    popular: true,
    blurb: "Your plans, plus a check-in every 2 weeks that moves them forward with you.",
    includes: [
      "Training plan built for you",
      "Food plan and shopping list for your shop",
      "Client area to log every set",
      "Progress charts and photos",
      "Check-in every 2 weeks",
      "Plan changes as you progress",
    ],
    missing: [],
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
    blurb: "Weekly check-ins for faster changes and closer support.",
    includes: [
      "Training plan built for you",
      "Food plan and shopping list for your shop",
      "Client area to log every set",
      "Progress charts and photos",
      "Check-in every week",
      "Plan changes as you progress",
      "Replies to your messages first",
    ],
    missing: [],
    paymentLink: "https://buy.stripe.com/14A9AS2LG9LS6Zk8I42B200",
  },
];

export const planById = (id) => PLANS.find((p) => p.id === id) || PLANS[1];

// Stripe's page where clients manage or cancel a subscription.
export const STRIPE_CUSTOMER_PORTAL = "https://billing.stripe.com/p/login/14A9AS2LG9LS6Zk8I42B200";

// Advert test (30 Nov 2026): each advert's link ends in ?utm_source=meta&utm_campaign=test1&utm_content=adN.
// The questionnaire keeps which advert someone came from, and the coach area shows it as "Came from".
export const ADS = {
  ad1: "Advert 1: Load the bar",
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
