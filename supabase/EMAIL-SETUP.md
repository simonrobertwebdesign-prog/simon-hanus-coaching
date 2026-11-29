# Sign-up and password emails (Brevo)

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
