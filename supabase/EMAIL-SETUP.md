# Sign-up and password emails (Brevo)

**Done 29 Nov 2026.** Custom SMTP is on (Brevo login c5c954001@smtp-brevo.com, key named in Brevo,
stored only in Supabase). The 3 branded templates and subjects below are saved. A test password
reset to hsimonrobert26@gmail.com showed "Delivered" in Brevo > Transactional > Logs at 23:04.
"Confirm email" is back on. Brevo's free plan sends 300 emails a day.

Because the sender is a Gmail address, Brevo sends from hsimonrobert26@12962132.brevosend.com
with the name "Simon Hanus Coaching". That's normal for free addresses. A custom domain later
would fix it and help keep emails out of spam.

To check an email went out: Brevo > Transactional > Logs (app.brevo.com/transactional/email/logs).
If the key ever stops working: make a new SMTP key in Brevo and paste it into Supabase's
SMTP Password box (Simon pastes it, Claude doesn't type keys).

Supabase's built-in email only sends to members of the Supabase team, so real clients never get
their confirm or password-reset emails. Brevo (free plan) sends them instead.

## Simon (about 5 minutes)
1. Make a free account at brevo.com with hsimonrobert26@gmail.com and confirm it.
2. In Brevo: Settings (gear) > SMTP & API > SMTP tab. Click "Generate a new SMTP key", name it
   "Supabase", and copy the key. Note the "Login" shown on that page too.
3. In Supabase: Authentication > Emails > SMTP Settings. Turn on "Enable custom SMTP" and paste
   the key into Password yourself (Claude isn't allowed to type keys). Claude fills in the rest.

## Claude fills in
- Sender email: hsimonrobert26@gmail.com (Brevo may ask to verify it as a sender: Settings > Senders)
- Sender name: Simon Hanus Coaching
- Host: smtp-relay.brevo.com
- Port: 587
- Username: the "Login" from Brevo's SMTP page (not smtp-relay.brevo.com)
- Minimum interval between emails: leave as is

## Then
- Templates (Authentication > Emails > Templates): paste the files in `email-templates/`
  - Confirm sign up: subject "Confirm your email for Simon Hanus Coaching", body `confirm-signup.html`
  - Reset password: subject "Reset your Simon Hanus Coaching password", body `reset-password.html`
  - Change email address: subject "Confirm your new email", body `change-email.html`
- Test: sign up with a spare email, check the email arrives and the button logs you in at the
  GitHub Pages address. Then request a password reset.
- Switch "Confirm email" back on (Authentication > Sign In / Providers) if it was turned off.
