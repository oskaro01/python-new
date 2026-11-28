# Personal Website Mini Project

A standalone mini project for Sabit Al Hasan, not a side quest and not an
official Ecommerized website. Version 1 is an intentionally small static site:
communication, the established About information, email/LinkedIn contact links
and a privacy page. There is no portfolio/Selected Work section.

## Open Locally

Open [index.html](index.html). No installation, Python server, database, API
key or mailbox password is required. HTML, CSS, JavaScript and the portrait
are local assets. No CDN, analytics, embedded social widgets or form service.

The portrait was extracted from the supplied/current CV PDF, not generated.
Bio and social links are grounded in that CV; phone number, personal Gmail,
full CV, home address, GPA and employer branding are not published here.
The owner explicitly selected `sabit@ecommerized.com` as the public contact.
Confirm continued employer permission before using it as a long-term public address.

## Communication UI

The supplied dark account-form screenshot is a visual reference only: near-black
background, compact rounded navigation, narrow centered content, dark inputs and
a light primary button. No sign-up, passwords, movie navigation or accounts were
copied from it. Contact is the first screen; the existing About paragraphs remain.

The enquiry composer asks for a name, reply email, topic and short message. Its
button is **Open email draft**, not Send: it creates a `mailto:` draft in the
visitor's configured mail app. The visitor still sends it there. JavaScript
handles validation and URL encoding; no website server receives the fields.
Topics preserve the `Website enquiry - Sabit Al Hasan` subject prefix for inbox
rules. Fields stay in place after preparing a draft or reporting an error.

Messages are limited to 1,200 characters, with an additional 8,000-character
encoded-URI limit. Actual mail-client limits vary; these checks do not guarantee
every client supports every draft. The plain email link remains available.
If JavaScript is unavailable, the composer button stays disabled and the direct
email address still works. A mail app/protocol handler must be configured.

## What Works Now

- Responsive dark contact-first layout, About information and anchor navigation.
- Local email draft composer, direct email and LinkedIn contact options.
- The email link requests a draft with a website-enquiry subject. The visitor
  must send it through their own email app; no message is sent by this site.
- Copy email displays success only after the clipboard write completes; a
  denied/unavailable clipboard reports an error. The visible address remains usable.
- Contact feedback uses an accessible live status region. It does not pretend
  that opening an email app means a message was delivered.
- A privacy page explains the employer-provided mailbox and external services.

## Notifications: Roundcube Webmail

The owner reads the business mailbox in **Roundcube Webmail 1.6.20**.
Alert configuration and a real delivery test are still pending. A `mailto:`
website cannot observe inbox arrivals; configuring this site does not configure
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

## Deploy to Render Later

Create a **Static Site** from this repository, separate from existing services:

| Setting | Value |
| --- | --- |
| Branch | `main` |
| Root Directory | `my_python_work/web_practice/05_personal_site` |
| Build Command | `echo "No build required"` |
| Publish Directory | `.` |
| Environment variables | None |

Render assigns an `onrender.com` address. Copy the actual URL after deployment;
no particular service name or URL has been reserved. A custom domain is a later,
separate decision. Nothing has been published or email-account-connected by
creating these source files. Keep using the existing business mailbox as-is.

## Code Map and Checks

| File | Responsibility |
| --- | --- |
| `index.html` | Public facts, navigation, local draft composer and contact links |
| `styles.css` | Responsive layout and shared page styling |
| `app.js` | Validated mailto draft construction, copy email and truthful feedback |
| `privacy.html` | Privacy and business-mailbox disclosures |
| `assets/profile.png` | Portrait from the CV |
| `tests/check_site.py` | Offline checks for IDs, anchors and local assets |
| `tests/contact.test.cjs` | Draft recipient/encoding, validation and length-limit checks |

From the repository root:

```powershell
node --check my_python_work/web_practice/05_personal_site/app.js
node --test my_python_work/web_practice/05_personal_site/tests/contact.test.cjs
.\.venv\Scripts\python.exe -B my_python_work/web_practice/05_personal_site/tests/check_site.py
```

These checks do not launch a browser/server or send messages. Review content
and mobile/desktop appearance before publishing. Changing the email address
means updating the visible address, `mailto:` links and form action in `index.html`,
the approved-recipient check in `tests/check_site.py`, the test fixture in
`tests/contact.test.cjs`, and the contact reference in this README.
No hidden destination is configured.

## Mini Project Path

1. **Profile and direct contact:** implemented in this version.
2. **Real inbox notifications:** Roundcube 1.6.20 confirmed; plugin availability,
   browser/OS permissions, and actual alert test still pending.
3. **Render deployment:** pending owner content review and deployment.
4. **Optional server-sent contact form:** later, only with an authorized sending domain,
   server-side credentials, abuse protection and clear delivery/error handling.

Suggested commit: `Add personal profile and contact website mini project`.
