# Personal Site: Magnific-Inspired Version

A separate, buildless design experiment based on your annotated Magnific
reference. The original `05_personal_site` is unchanged.

Open `index.html` directly in Edge. No Python server or npm install is needed.

## What Is Here

- Full-width photographic hero, pink accents, name and introduction on the left.
- Areas of focus scroll upward past a fixed pink arrow, with a seamless loop and
  a still version for reduced-motion settings. Animation pauses in hidden tabs.
- About me section with a full-width heading, short biography and at-a-glance
  details. The portrait and labeled social links remain inside More about me.
- Flat white contact panel with a contact sidebar, compact form, keyboard
  dismissal and return focus. The form comes first on phones. A black/white
  circular `>` badge beside a full-name capsule in the header, with Get in touch
  as the header contact action.
- The same approved Formspree endpoint, validation, email, and privacy information
  as the original site. Native submission sends to Formspree, not an email draft.
- Ecommerized and Abu Dhabi Store appear as clickable logos in the employer strip.
  Their websites open in new tabs.
- Mobile dropdown navigation with large tap targets and no header/content jump.
  Close it with the button, Escape, an outside click or by choosing a link.
  Responsive layouts. No accounts, analytics, or backend.

This version is local and has not replaced or deployed over the existing site.
Real message delivery is controlled by the existing Formspree account and has
not been tested by sending an email during development.

## Assets

- `assets/hero.webp`: Magnific's publicly served reference image, from
  https://media.magnific.com/home/relaunch/media/hero/images/magnific-hero-01-2x.webp
  Used only for this local visual study. No reuse license is asserted: replace
  it with your own or appropriately licensed media before publishing this version.
- `assets/profile.png`: the existing personal-site portrait, copied unchanged.
- Employer logos are local copies of the official assets below, displayed in white
  for contrast. Brand ownership remains with the respective companies.
  - `assets/ecommerized-logo.png`: https://ecommerized.com/assets/images/logo-white.png
  - `assets/abu-dhabi-store-logo.png`: https://abudhabistore.ae/logo.png
- Manrope: Google Fonts, SIL Open Font License; see `assets/Manrope-OFL.txt`.
- Icons: Lucide 0.468.0, ISC license; see `assets/Lucide-LICENSE.txt`.
- `app.js`, the privacy page, and contact tests reuse the original site's code.

## Checks

```powershell
node --test my_python_work/web_practice/06_personal_site_magnific/tests/contact.test.cjs
node --check my_python_work/web_practice/06_personal_site_magnific/theme.js
.\.venv\Scripts\python.exe my_python_work/web_practice/06_personal_site_magnific/tests/check_browser.py
```

The browser check uses installed Edge, stays offline, and saves temporary
desktop/mobile screenshots. It tests the menu, contact dialog, form wiring,
portrait expansion, image/font loading, and horizontal overflow without
submitting a message.
