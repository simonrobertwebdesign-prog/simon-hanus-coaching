import { BRAND } from "../config";
import { Nav, Footer } from "./Home";

// Written to UK rules (Consumer Contracts Regulations, UK GDPR) but not checked by a lawyer yet.
const contact = BRAND.contactEmail ? `email ${BRAND.contactEmail}` : "send your coach a message from your client area";
const UPDATED = "14 December 2026";

const pages = {
  terms: {
    title: "Terms",
    body: [
      ["Who we are", `${BRAND.name} is run by ${BRAND.coach}, a sole trader based at ${BRAND.address}, England. "We" and "us" mean ${BRAND.coach}. To get in touch, ${contact}.`],
      ["What you're buying", "A training plan and a food plan built for you from your questionnaire, and access to your client area. Each plan has its own questionnaire: One-off asks the essentials, Monthly asks more, and Premium asks everything. On Monthly and Premium, check-ins every 2 weeks or every week, where your plans are reviewed and updated. Premium also includes a weekly shopping list for the shops you use. On the One-off plan, a guide to adjusting the plan yourself."],
      ["Who can join", "Anyone aged 14 or over can join. If you're under 18, a parent or guardian must agree in the questionnaire, and we may contact them about your coaching. Answer the questionnaire honestly, including the health questions. We may refuse or pause coaching if it isn't safe, and refund any unused payment."],
      ["Payments", "Payments are taken by Stripe. The prices shown are the full prices: we're not VAT-registered, so there's nothing extra to add. The One-off plan is a single payment. Monthly and Premium are charged every month on the day you joined until you cancel. Stripe emails you a receipt each time."],
      ["Discount codes", "A discount code takes off what the payment page shows, and only one code works per payment. Clients on Monthly or Premium get one friend code after 2 months with us. It works for up to 3 friends who are new to us, each getting 15% off their first payment (the first month on Monthly or Premium); after that the normal price applies. For each friend who pays with it, the client who gave it gets 10% off their next monthly payment, up to 30% in total for 3 friends. Several rewards due at once are added together on the next payment. You need to still be on Monthly or Premium when the reward is due, and you can't use your own code. Codes and rewards have no cash value and can't be swapped or sold. Refunds are of what you actually paid."],
      ["Cancelling", `Under UK consumer law you have 14 days after paying to change your mind and get a full refund. Before you pay, you ask us to start straight away, so once your plans are in your client area that right ends for that payment. To cancel in the first 14 days, ${contact}. Monthly and Premium: cancel any time with "Manage payments" in your client area, or ${contact}. You won't be charged again, and your coaching carries on to the end of the month you've paid for.`],
      ["Your part", "Follow the plan sensibly, use good technique, stop if something hurts, and tell us about any change in your health. Results depend on many things we don't control, so we can't promise a particular result."],
      ["Problems", `If something isn't right, ${contact} and we'll put it right.`],
      ["Changes", "We may update these terms; we'll tell you by email or in your client area before changes affect a payment."],
      ["Law", "These terms are under the law of England and Wales."],
    ],
  },
  privacy: {
    title: "Privacy policy",
    body: [
      ["Who we are", `${BRAND.coach}, trading as ${BRAND.name}, decides how your information is used (the "controller"). Address: ${BRAND.address}. To get in touch, ${contact}.`],
      ["What we collect", "Your name, email and questionnaire answers, including health information you choose to give (health questions, medicines, eating history, what you eat now and whether you use performance-enhancing drugs). If you're under 18, your parent or guardian's name and email. Your training and bodyweight logs, check-in answers, messages and progress photos. If you came to the site from one of our adverts, the link says which one, and we keep that with your answers so we know which adverts work. Stripe handles your card details; we never see them."],
      ["Why, and what makes it lawful", "To build and update your plans, run check-ins and keep your account working: we need this to give you the coaching you paid for. We use your health information and photos only with your clear consent, which you give in the questionnaire. If you're under 18, your parent or guardian gives consent too, and we don't collect progress photos. We keep payment records because tax law says we must."],
      ["Who can see it", `Only you and ${BRAND.coach}. We use an AI assistant (Claude, made by Anthropic) to help draft plans and check-ins from your data. Nothing is decided by a computer alone: every plan and message is checked by ${BRAND.coach} before you see it. Your account and photos are stored with Supabase in Ireland (EU), payments go through Stripe, emails like "confirm your email" and password resets are sent by Brevo (in France, EU), and the website itself is hosted by GitHub Pages. Some of these companies, like Anthropic, are in the US; they're bound by data protection terms with safeguards for that. We never sell your data or use it for adverts. Reviews: only if you tick the optional box in the questionnaire, your coach can show your progress and photos (without your name or face) in reviews on the website. To take that back, message your coach and they'll be taken down.`],
      ["How long", "While you're a client, and up to 12 months after you leave so you can come back to your history. Ask and we'll delete it sooner. Payment records are kept for 6 years, because tax law requires it."],
      ["Your rights", `You can ask to see, correct, download or delete your data, or withdraw consent, at any time: ${contact}. You can also complain to the Information Commissioner's Office (ico.org.uk).`],
      ["Cookies and storage", "We only store what's needed on your device to keep you logged in, to save your questionnaire answers as you go, and to keep a discount code from a link you opened until you pay. No advertising or tracking cookies."],
    ],
  },
  health: {
    title: "Health disclaimer",
    body: [
      ["Not medical advice", `${BRAND.name} gives training and nutrition coaching. It is not medical advice and doesn't replace your doctor, a registered dietitian or a physiotherapist.`],
      ["Check with your GP", "If you have a health condition, an injury, take medication, are pregnant or have had an eating disorder, speak to your GP before starting. We'll ask about these in the questionnaire."],
      ["Supplements", "Any supplements in your plan are listed separately, with doses within official safe limits. If you take medicine, have a health condition, are pregnant or are under 18, check with your GP or pharmacist before taking any supplement."],
      ["Stop if it hurts", "Stop exercising and get medical help if you feel chest pain, faintness, severe breathlessness or sharp pain."],
      ["Your responsibility", "You take part at your own risk and are responsible for using good technique and safe equipment."],
    ],
  },
};

export function Legal({ which, session }) {
  const p = pages[which];
  return (
    <>
      <Nav session={session} />
      <main className="wrap legal">
        <h1>{p.title}</h1>
        <p className="muted">Last updated {UPDATED}.</p>
        {p.body.map(([h, t]) => (
          <section key={h}>
            <h2>{h}</h2>
            <p>{t}</p>
          </section>
        ))}
      </main>
      <Footer />
    </>
  );
}
