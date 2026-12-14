// Tools for Claude's daily coaching run. They only work in the coach area,
// logged in as Simon, so the database rules still apply.
// In the browser console: await SHC.todo()
import { api } from "./api";
import { giftWork, giftCount, monthsWithUs } from "./gifts";
import { checkinState, checkinSummary, startingCalories } from "./insights";
import { isOwnAccount, planById } from "../config";
import { today } from "./util";

export function installAgent() {
  if (window.SHC) return;
  window.SHC = {
    version: 1,
    help() {
      return {
        "todo()": "Everything that needs doing today, grouped. payingMonthly lists Monthly/Premium clients whose Stripe subscription should still be active. giftsDue lists clients who have earned a friend code (Simon gives it in Approvals); giftCodesLeft is how many unused codes are left. codeUsesToConfirm: new clients who came through a friend's link; check their Stripe payment shows the 15% off, then recordGiftUse. rewardsDue: clients whose friends joined; Simon adds that % off their next payment in Stripe himself. Items marked own: true are no-payment accounts (Simon's own and his family's: mum, brother, dad): no Stripe checks, no plans unless he asks (runbook section 2).",
        "recordGiftUse(code, friendClientId)": "After seeing in Stripe that a new client paid with a friend code (also when they typed the code in themselves). Max 3 friends per code.",
        "client(id)": "All data for one client, plus a summary for check-ins and a starting point (maintenance guess, tracked numbers, protein) for new plans.",
        "confirmPayment(id, stripeSessionId)": "After checking the payment in Stripe.",
        "draftPlan(clientId, 'training'|'nutrition', content, why[])": "New plan draft for Simon to approve.",
        "redoPlan(planId, content, why[])": "Replace a plan Simon sent back.",
        "draftCheckin(clientId, {message, changes[], report, big_change, checkin_id?})": "Check-in for Simon to approve.",
      };
    },
    async todo() {
      const [clients, appr, codes, uses, came] = await Promise.all([api.clients(), api.approvals(), api.giftCodes().catch(() => []), api.giftUses().catch(() => []), api.codesCameWith().catch(() => [])]);
      const gifts = giftWork(clients, codes, uses, came);
      const out = {
        date: today(), checkPayments: [], plansToMake: [], plansToRedo: [], checkinsDue: [], checkinsToRedo: [], payingMonthly: [],
        // Friend codes (6 Dec rules): Simon gives codes and adds rewards in Stripe; the run only reports and records uses.
        giftsDue: gifts.due.map((c) => ({ id: c.id, name: c.full_name, plan: c.plan, months: monthsWithUs(c) })),
        giftCodesLeft: gifts.left,
        codeUsesToConfirm: gifts.confirm.map((u) => ({ friendId: u.friend.id, friend: u.friend.full_name, email: u.friend.email, code: u.code })),
        rewardsDue: gifts.rewards.map((r) => ({ id: r.clientId, name: r.client?.full_name, code: r.code, friendsWaiting: r.waiting, percentOff: r.percent })),
        waitingForSimon: appr.plans.length + appr.checkins.length + giftCount(gifts),
      };
      for (const c of clients) {
        const own = isOwnAccount(c);
        const short = { id: c.id, name: c.full_name, email: c.email, plan: c.plan, flags: c.flags, ...(own ? { own: true } : {}) };
        // No-payment accounts (Simon's own and his family's: mum, brother, dad): no Stripe checks and no plans drafted unless he asks.
        // Check-ins (once both plans are live) and sent-back plans still count.
        if (own) {
          const b = await api.bundle(c.id);
          if (c.status === "active" && planById(c.plan).checkinDays) {
            const ck = checkinState(c);
            const open = b.checkins.find((k) => k.status !== "sent");
            if (open?.status === "changes_requested") out.checkinsToRedo.push({ ...short, checkin_id: open.id, feedback: open.feedback });
            else if (ck?.due && (!open || open.status === "submitted")) out.checkinsDue.push({ ...short, due: ck.date, checkin_id: open?.id || null, form_sent: !!open?.form });
          }
          for (const p of b.plans.filter((p) => p.status === "changes_requested"))
            out.plansToRedo.push({ ...short, kind: p.kind, plan_id: p.id, feedback: p.feedback });
          continue;
        }
        // Monthly and Premium clients pay every month: the daily run checks their Stripe subscription is still going.
        if (c.payment_confirmed && planById(c.plan).checkinDays && (c.status === "paid" || c.status === "active")) out.payingMonthly.push({ ...short, status: c.status, stripe_session_id: c.stripe_session_id });
        if (c.status === "paid" && !c.payment_confirmed) out.checkPayments.push({ ...short, stripe_session_id: c.stripe_session_id });
        if (c.status === "paid" && c.payment_confirmed) {
          const b = await api.bundle(c.id);
          const kinds = ["training", "nutrition"];
          for (const k of kinds) {
            const ps = b.plans.filter((p) => p.kind === k);
            const redo = ps.find((p) => p.status === "changes_requested");
            if (redo) out.plansToRedo.push({ ...short, kind: k, plan_id: redo.id, feedback: redo.feedback });
            else if (!ps.some((p) => p.status === "draft" || p.status === "live")) out.plansToMake.push({ ...short, kind: k });
          }
        }
        if (c.status === "active" && planById(c.plan).checkinDays) {
          const ck = checkinState(c);
          const b = await api.bundle(c.id);
          const open = b.checkins.find((k) => k.status !== "sent");
          if (open?.status === "changes_requested") out.checkinsToRedo.push({ ...short, checkin_id: open.id, feedback: open.feedback });
          else if (ck?.due && (!open || open.status === "submitted")) out.checkinsDue.push({ ...short, due: ck.date, checkin_id: open?.id || null, form_sent: !!open?.form });
        }
        // Active clients whose plans were sent back.
        if (c.status === "active") {
          const b = await api.bundle(c.id);
          for (const p of b.plans.filter((p) => p.status === "changes_requested"))
            out.plansToRedo.push({ ...short, kind: p.kind, plan_id: p.id, feedback: p.feedback });
        }
      }
      return out;
    },
    async client(id) {
      const b = await api.bundle(id);
      return { ...b, photos: b.photos.map((p) => ({ date: p.date, angle: p.angle, url: p.url })), summary: checkinSummary(b), start: startingCalories(b.answers) };
    },
    async recordGiftUse(code, friendId) {
      return api.recordGiftUse(code, friendId);
    },
    async confirmPayment(id, sessionId) {
      await api.confirmPayment(id, sessionId);
      return "ok";
    },
    async draftPlan(clientId, kind, content, why = []) {
      const p = await api.savePlan({ client_id: clientId, kind, content, why, status: "draft", created_by: "claude" });
      return p.id;
    },
    async redoPlan(planId, content, why = []) {
      await api.savePlan({ id: planId, content, why, status: "draft", created_by: "claude" });
      return "ok";
    },
    async draftCheckin(clientId, { message, changes = [], report = "", big_change = false, checkin_id = null, due_date = null }) {
      const k = await api.saveCheckinDraft({ id: checkin_id, client_id: clientId, due_date, message, changes, report, big_change });
      return k.id;
    },
  };
}
