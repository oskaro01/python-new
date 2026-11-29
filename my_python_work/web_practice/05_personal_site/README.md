# Personal Website Mini Project

A standalone mini project for Sabit Al Hasan, not a side quest and not an
official Ecommerized website. Version 1 is an intentionally small static site:
communication, the established About information, email/LinkedIn contact links
and a privacy page. There is no portfolio/Selected Work section.

## Open Locally

Open [index.html](index.html). No installation, Python server, database, API
key or mailbox password is required. HTML, CSS, JavaScript and the portrait
are local assets. No CDN, analytics or embedded social widgets. Direct form
submission uses Formspree after the one-time setup below; it needs internet access.

The portrait was extracted from the supplied/current CV PDF, not generated.
Bio and social links are grounded in that CV; phone number, personal Gmail,
full CV, home address, GPA and employer branding are not published here.
The owner explicitly selected `sabit@ecommerized.com` as the public contact.
Confirm continued employer permission before using it as a long-term public address.

## Communication UI

The latest layout follows the reference's composition: an almost-black background,
a vertically offset two-line personal introduction, three red dash-marked rows and
a narrow black form with a subtle red-to-silver border. Inputs and Send are plain
dark gray, not pink/red surfaces. There is no header/navigation bar.
The portrait stays inside **More about me**, together with the full bio and
social links. It is 144px on desktop and 120px on smaller screens; clicking it
opens the original full-size image. The name and role stay outside the dropdown.
On phones the introduction and form stack. The actual Message field is retained,
so the form is not a pixel-identical copy of the reference's two-field example.
The reference's fictional company, promotional claims and trial offers are not copied.
Only Sabit's established LinkedIn and GitHub profiles are linked.

The current theme uses system fonts and locally bundled Lucide 0.468.0 icons.
They need no runtime CDN connection. The icon images also work when opening
`index.html` directly. Lucide's ISC license is included, with its inherited
Feather notice. Bebas Neue and its license remain in `assets/` from the earlier
theme, but the current theme does not load that font.

The form asks only for a name, reply email and message (up to 1,200 characters).
**Send** submits directly to Formspree using an ordinary HTTPS POST.
Formspree handles its confirmation, errors and any CAPTCHA on its own page.
The form does not open a draft or require a visitor account/Gmail connection.
The separate email-address link is still a manual-email fallback.

## Direct Sending

Formspree's free plan currently allows **50 submissions per month**; it is not
unlimited. File uploads require a paid plan. Check [current plan limits](https://formspree.io/plans)
before changing usage or features. No paid subscription was purchased here.

The owner-provided public endpoint is configured:
`https://formspree.io/f/xljbkvvq`. Send submits to that form, not an email draft.
Confirm its receiving email is verified and set to `sabit@ecommerized.com` in
Formspree; inbox delivery and replying still need a real test after deployment.
There is no automatic red setup warning. Send becomes interactive after its
JavaScript handler is attached. Clicking it validates the fields; without an
endpoint, the handler prevents submission and shows a neutral explanation that
the message was not sent, with the email fallback. This UI fix does not supply
a missing delivery service. Without JavaScript, Send remains disabled safely.

1. Open your form in [Formspree](https://formspree.io/).
2. Verify `sabit@ecommerized.com` and select it as the receiving/target email.
   Verification happens in that inbox; never share mailbox passwords here.
3. Under your form's **Integration** tab, copy its public endpoint:
   `https://formspree.io/f/YOUR_FORM_ID` (replace with the actual ID).
4. `index.html` already has the supplied URL in `data-endpoint` on `contact-form`.
   Update that attribute only if changing to a different form.
   This is a public form address, not a secret API key. No environment variable
   or sending-domain DNS change is needed for this integration.
5. Keep Formspree's spam protection enabled. The form also submits a hidden
   `_gotcha` honeypot. This is not a substitute for provider-side abuse controls;
   client-side length/validation checks alone cannot stop bots.
6. Push the change and redeploy the existing Render Static Site. Submit one real
   test from the deployed website, check both Formspree and Roundcube (including
   spam), then press Reply and confirm the reply reaches the visitor's address.

The `email` field sets Reply-To; it does not log into the visitor's mailbox or
verify their identity. Replies happen in Roundcube, not inside this website.
The hidden `subject` field sets `Website enquiry - Sabit Al Hasan` for inbox rules.
Formspree acceptance is not proof of inbox delivery or that a message was read.
Submissions also live in the Formspree account; review its retention settings,
plan limits and privacy policy. The reference's attachment box is not enabled:
Formspree file uploads require a paid plan. No non-working upload control or
paid subscription has been added. See [file upload requirements](https://help.formspree.io/articles/building-your-form/file-uploads).

The owner chose to keep Formspree. No FormSubmit integration is enabled.

Sources: [HTML form setup](https://help.formspree.io/articles/building-your-form/building-an-html-form),
[Reply-To](https://help.formspree.io/articles/building-your-form/email-reply-to-address),
[honeypot](https://help.formspree.io/articles/building-your-form/honeypot-spam-filtering),
[subject line](https://help.formspree.io/articles/building-your-form/email-subject-line).

## What Works Now

- Near-black reference-style introduction and narrow form, with no header bar.
- Direct-submit form connected to the owner-provided Formspree endpoint.
- Interactive Send with native field validation and no startup warning or fake success.
- Manual email and LinkedIn links remain separate alternatives.
- Copy email displays success only after the clipboard write completes; a
  denied/unavailable clipboard reports an error. The visible address remains usable.
- Contact validation/configuration feedback uses an accessible live status region.
- Formspree handles confirmation after submission; no fake local success message.
- A privacy page explains the employer-provided mailbox and external services.

## Notifications: Roundcube Webmail

The owner reads the business mailbox in **Roundcube Webmail 1.6.20**.
Alert configuration and a real delivery test are still pending. This static
website cannot observe inbox arrivals; configuring the form does not configure
Roundcube or the employer's mail server.

Roundcube's bundled `newmail_notifier` plugin supports basic browser alerts,
sound and desktop notifications. The company's host must enable the plugin;
administrators can also restrict which options users can change.

1. In Roundcube, open **Settings > Preferences > Mailbox View**. If available,
   find the new-message section and enable desktop notifications and sound.
2. Use the **Test** controls, allow notifications for the webmail domain in the
   browser, and save preferences. Check that operating-system notification
   settings or Do Not Disturb are not suppressing the browser's alerts.
3. Keep the webmail tab open and logged in. These are page-based alerts, not
   an always-on push service when Roundcube is closed or the computer is asleep.
4. If the options are absent, ask the company's mail administrator whether
   `newmail_notifier` can be enabled. Do not change server configuration yourself
   without authorization.
5. Send a test from another account with subject
   `Website enquiry - Sabit Al Hasan`, switch to another browser tab, and verify
   both inbox delivery and the alert. A notification Test button alone does not
   prove real incoming-mail detection works.

For phone alerts or alerts after closing webmail, ask IT about connecting a
company-approved mail app to the underlying mailbox, with its supported secure
settings and notification options. Do not guess server names or send passwords
in chat. Subject-based rules, if supported, should keep website enquiries visible
rather than silently archiving them. Do not assume every enquiry keeps the
prefilled subject: the sender can edit it.

Sources: [Roundcube 1.6.20 notifier implementation](https://github.com/roundcube/roundcubemail/blob/1.6.20/plugins/newmail_notifier/newmail_notifier.php)
and [plugin activation requirements](https://github.com/roundcube/roundcubemail/wiki/Plugin-API#installing-and-activating-plugins).

Do not grant this public site broad Gmail access or store mailbox credentials
in JavaScript. No inbox connection or new-mail alerts have been configured yet.
No notification permissions or service-worker push subscriptions are requested.
Forwarding company mail to a personal inbox requires employer permission.

## Render Deployment

Keep the existing **Static Site**. Its settings remain:

| Setting | Value |
| --- | --- |
| Branch | `main` |
| Root Directory | `my_python_work/web_practice/05_personal_site` |
| Build Command | `echo "No build required"` |
| Publish Directory | `.` |
| Environment variables | None |

Render assigns an `onrender.com` address. Copy the actual URL after deployment;
no particular service name or URL is hard-coded here. A custom domain is a later,
separate decision. The owner reports deployment is complete; these source edits
still need pushing/redeployment. Keep using the existing business mailbox as-is.

## Code Map and Checks

| File | Responsibility |
| --- | --- |
| `index.html` | Public facts, direct-submit form, public endpoint setting and contact links |
| `styles.css` | Responsive layout and shared page styling |
| `app.js` | Endpoint/field checks, native POST setup, copy email and error feedback |
| `privacy.html` | Privacy and business-mailbox disclosures |
| `assets/profile.png` | Portrait from the CV |
| `assets/*.svg`, `assets/BebasNeue-Regular.ttf` | Locally served Lucide icons and condensed display font |
| `tests/check_site.py` | Offline checks for IDs, anchors and local assets |
| `tests/contact.test.cjs` | Endpoint/field checks and simulated submit-handler tests without network access |

From the repository root:

```powershell
node --check my_python_work/web_practice/05_personal_site/app.js
node --test my_python_work/web_practice/05_personal_site/tests/contact.test.cjs
.\.venv\Scripts\python.exe -B my_python_work/web_practice/05_personal_site/tests/check_site.py
```

These checks do not launch a browser/server or send messages. Review content
and mobile/desktop appearance before publishing. Changing the email address
means updating the visible address and `mailto:` links in `index.html`,
the email fallback text in `app.js`,
the approved-recipient check in `tests/check_site.py`, the test fixture in
`tests/contact.test.cjs`, and the contact reference in this README.
Also change and verify the receiving email in Formspree: its dashboard controls
the notification destination, not the visible address or form subject.
The real endpoint, CAPTCHA, mailbox delivery and reply flow need a live test.

## Mini Project Path

1. **Profile and direct contact:** reference-style layout and supplied Formspree
   endpoint connected; receiving-mailbox verification and real delivery test
   still need owner confirmation.
2. **Real inbox notifications:** Roundcube 1.6.20 confirmed; plugin availability,
   browser/OS permissions, and actual alert test still pending.
3. **Render deployment:** owner reports the site is live; redeploy these changes.
4. **Optional attachments:** later, after choosing upload limits, access and retention.

Suggested commit: `Match contact reference theme and repair Send interaction`.
