"""Offline layout and interaction checks; never submits an email."""

from pathlib import Path
import tempfile

from playwright.sync_api import sync_playwright


SITE = Path(__file__).resolve().parents[1]


def main():
    screenshots = Path(tempfile.mkdtemp(prefix="sabit-magnific-preview-"))
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True, timeout=15000)
        try:
            context = browser.new_context(offline=True, reduced_motion="reduce")
            for width, height in ((1440, 900), (390, 844), (375, 667), (1920, 1080)):
                page = context.new_page()
                page.set_viewport_size({"width": width, "height": height})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto((SITE / "index.html").as_uri(), wait_until="load", timeout=15000)
                page.evaluate("document.fonts.ready")
                layout = page.evaluate("""() => ({
                    width: document.documentElement.scrollWidth,
                    heroBottom: document.querySelector('.hero').getBoundingClientRect().bottom,
                    imageLoaded: document.querySelector('.hero-backdrop').naturalWidth > 0,
                    fontLoaded: document.fonts.check('16px Manrope')
                })""")
                print(f"{width}x{height}: {layout}", flush=True)
                assert layout["width"] <= width, "Page has horizontal overflow"
                assert layout["imageLoaded"] and layout["fontLoaded"], "Missing hero image or font"
                assert layout["heroBottom"] <= height - 10, "No next-section hint in first viewport"
                assert not page.locator(".header-contact").count(), "Duplicate header message button remains"
                assert page.locator(".brand-initials").inner_text() == "$"
                assert page.locator(".brand-name").inner_text() == "SABIT AL HASAN"
                assert page.locator(".brand").get_attribute("aria-label") == "Sabit Al Hasan home"
                assert page.locator(".focus-marker").count() == 1, "Arrow must be stationary, not repeated per row"
                assert not page.locator(".expertise.is-rotating").count(), "Reduced motion must stay still"
                assert page.locator(".expertise-list li:not([aria-hidden])").count() == 6
                links = page.locator(".employer-links a")
                assert links.count() == 2
                assert links.nth(0).get_attribute("href") == "https://www.ecommerized.com/"
                assert links.nth(1).get_attribute("href") == "https://abudhabistore.ae/"
                for link in links.all():
                    assert link.get_attribute("target") == "_blank"
                    assert "noopener" in link.get_attribute("rel")
                    assert link.locator("img").evaluate("img => img.complete && img.naturalWidth > 0"), "Brand logo did not load"
                page.screenshot(path=str(screenshots / f"home-{width}.png"))
                if width < 760:
                    page.locator("#menu-toggle").click()
                    assert page.locator("#menu-toggle").get_attribute("aria-expanded") == "true"
                    page.keyboard.press("Escape")
                    assert page.locator("#menu-toggle").get_attribute("aria-expanded") == "false"
                opener = page.locator(".hero-actions [data-open-contact]")
                opener.click()
                assert page.locator("#contact-dialog").is_visible()
                assert page.locator("#contact-dialog").evaluate("el => getComputedStyle(el).colorScheme") == "light"
                assert page.locator("#contact-dialog").evaluate("el => getComputedStyle(el).backgroundColor") == "rgb(255, 255, 255)"
                assert page.locator(".close-contact img").evaluate("el => getComputedStyle(el).filter") == "none"
                assert page.locator("#contact-dialog").evaluate("el => el.scrollWidth <= el.clientWidth"), "Contact panel overflows horizontally"
                sidebar = page.locator(".contact-sidebar").bounding_box()
                main = page.locator(".contact-main").bounding_box()
                if width >= 760:
                    assert sidebar["x"] + sidebar["width"] < main["x"], "Contact columns overlap"
                else:
                    assert main["y"] < sidebar["y"], "Form should come first on phones"
                assert page.locator("#send-button").is_enabled()
                page.locator("#close-contact").focus()
                page.keyboard.press("Tab")
                assert page.locator("#sender-name").evaluate("el => el === document.activeElement"), "Form must precede sidebar links in keyboard order"
                page.locator("#sender-name").fill("Layout Test")
                page.locator("#sender-email").fill("layout@example.invalid")
                page.locator("#message").fill("Offline form wiring check only.")
                page.keyboard.press("Tab")
                assert page.locator("#send-button").evaluate("el => el === document.activeElement"), "Send must follow the message field"
                form_ok = page.evaluate("""() => {
                    const form = document.getElementById('contact-form');
                    form.addEventListener('submit', event => event.preventDefault(), {once: true});
                    const event = new Event('submit', {bubbles: true, cancelable: true});
                    form.dispatchEvent(event);
                    return event.defaultPrevented && form.action === 'https://formspree.io/f/xljbkvvq';
                }""")
                assert form_ok, "Contact wiring failed"
                page.screenshot(path=str(screenshots / f"contact-{width}.png"))
                page.keyboard.press("Escape")
                assert not page.locator("#contact-dialog").is_visible()
                assert opener.evaluate("element => element === document.activeElement"), "Focus not restored"
                if width >= 760:
                    page.locator(".nav-contact").click()
                    assert page.locator("#contact-dialog").is_visible()
                    page.locator("#close-contact").click()
                    assert not page.locator("#contact-dialog").is_visible()
                assert not page.locator(".portrait").is_visible(), "Portrait must stay inside the disclosure"
                assert page.locator(".about-facts dd").count() == 3
                if width in (1440, 390):
                    page.locator("#about").screenshot(path=str(screenshots / f"about-closed-{width}.png"))
                page.locator(".more-about summary").click()
                assert page.locator(".portrait").is_visible()
                assert page.locator(".portrait").evaluate("img => img.complete && img.naturalWidth > 0")
                assert page.evaluate("document.documentElement.scrollWidth") <= width
                if width in (1440, 390):
                    page.locator("#about").screenshot(path=str(screenshots / f"about-open-{width}.png"))
                page.locator(".about-actions button").click()
                assert page.locator("#contact-dialog").is_visible()
                page.keyboard.press("Escape")
                assert not page.locator("#contact-dialog").is_visible()
                page.locator(".more-about summary").focus()
                page.keyboard.press("Enter")
                assert not page.locator(".portrait").is_visible(), "Disclosure must close with the keyboard"
                assert not errors, errors
                page.close()
            page = context.new_page()
            page.set_viewport_size({"width": 1440, "height": 900})
            page.emulate_media(reduced_motion="no-preference")
            page.add_init_script("""const nativeInterval = window.setInterval;
                window.setInterval = (callback, delay, ...args) => {
                    if (delay === 2800) { window.focusTick = callback; return 0; }
                    return nativeInterval(callback, delay, ...args);
                };""")
            page.goto((SITE / "index.html").as_uri(), wait_until="load")
            page.evaluate("document.fonts.ready")
            arrow = page.locator(".focus-marker")
            initial_arrow = arrow.bounding_box()
            first = page.locator(".expertise-list li").nth(2)
            initial_y = first.bounding_box()["y"]
            page.evaluate("window.focusTick()")
            page.wait_for_function("document.querySelector('.expertise-list').getBoundingClientRect().y < document.querySelector('.expertise-window').getBoundingClientRect().y - 5")
            assert first.bounding_box()["y"] < initial_y, "Subjects must move upward"
            assert arrow.bounding_box() == initial_arrow, "Arrow moved with the subjects"
            for step in range(1, 7):
                if step > 1:
                    page.evaluate("window.focusTick()")
                page.wait_for_function("""step => {
                    const list = document.querySelector('.expertise-list');
                    const offset = new DOMMatrix(getComputedStyle(list).transform).m42;
                    return Math.abs(offset - (step === 6 ? 0 : -55 * step)) < .1;
                }""", arg=step)
            assert page.locator(".expertise-list .is-active").inner_text() == "Product research"
            assert arrow.bounding_box() == initial_arrow, "Arrow shifted on wraparound"
            page.emulate_media(reduced_motion="reduce")
            page.wait_for_function("!document.querySelector('.expertise.is-rotating')")
            page.close()
            print("PASS: upward motion, fixed arrow, seamless wrap, reduced motion, and brand links", flush=True)
            context.close()
        finally:
            browser.close()
    print(f"PASS. Screenshots: {screenshots}", flush=True)


if __name__ == "__main__":
    main()
