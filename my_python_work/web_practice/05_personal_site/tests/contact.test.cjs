const { test } = require("node:test");
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { runInNewContext } = require("node:vm");
const { getFormEndpoint, validateEnquiry } = require("../app.js");
const values = { name: "A visitor", email: "visitor+business@example.com", message: "Quote for 10 items & shipping?" };

test("only a public HTTPS Formspree endpoint enables native submission", () => {
    assert.equal(getFormEndpoint("https://formspree.io/f/abcdefgh"), "https://formspree.io/f/abcdefgh");
    for (const endpoint of [undefined, "", "https://formspree.io/f/YOUR_FORM_ID", "mailto:sabit@ecommerized.com",
        "http://formspree.io/f/abcdefgh", "https://formspree.io.evil.example/f/abcdefgh",
        "https://evil.example/f/abcdefgh", "https://formspree.io/f/abcdefgh?email=elsewhere@example.com",
        "https://user:password@formspree.io/f/abcdefgh", "https://formspree.io/f/abcdefgh#fragment"]) {
        assert.throws(() => getFormEndpoint(endpoint));
    }
});
test("valid messages accept plus addresses, Unicode and text without building mailto links", () => {
    const original = { ...values };
    assert.doesNotThrow(() => validateEnquiry(values));
    assert.doesNotThrow(() => validateEnquiry({ ...values, message: "<script>text only</script>\n\u09ac".repeat(20) }));
    assert.doesNotThrow(() => validateEnquiry({ ...values, message: "\u09ac".repeat(1200) }));
    assert.deepEqual(values, original);
});
test("empty, invalid and oversized enquiries fail before submission", () => {
    for (const patch of [{ name: " " }, { email: "no-email" }, { message: " " },
        { email: "a@example.com\nBcc: b@example.com" }, { message: "x".repeat(1201) },
        { name: "x".repeat(81) }, { email: "x".repeat(250) + "@example.com" }]) {
        assert.throws(() => validateEnquiry({ ...values, ...patch }));
    }
});

// Exercise browser event wiring without a browser, network or email submission.
function mountForm(endpoint) {
    let submitHandler;
    const form = { dataset: { endpoint }, reportValidity: () => true,
        addEventListener: (name, handler) => { if (name === "submit") submitHandler = handler; } };
    const button = { disabled: true };
    const status = { hidden: true, textContent: "", dataset: {} };
    const nodes = { "contact-form": form, "send-button": button, "contact-status": status,
        "email-link": { href: "mailto:sabit@ecommerized.com" },
        "copy-email": { hidden: true, addEventListener() {} } };
    class TestFormData extends Map { constructor() { super(Object.entries(values)); } }
    runInNewContext(readFileSync(require.resolve("../app.js"), "utf8"), {
        document: { getElementById: id => nodes[id] }, URL, FormData: TestFormData,
    });
    return { form, button, status, submit() {
        let prevented = false;
        submitHandler({ preventDefault() { prevented = true; } });
        return prevented;
    } };
}

test("Send is interactive without a startup warning, but missing setup cannot POST or claim success", () => {
    const page = mountForm("");
    assert.equal(page.button.disabled, false);
    assert.equal(page.status.hidden, true);
    assert.equal(page.status.textContent, "");
    assert.equal(page.submit(), true);
    assert.equal(page.form.action, undefined);
    assert.equal(page.status.dataset.state, "error");
    assert.match(page.status.textContent, /has not been sent/);
});

test("configured Send permits the native POST and leaves confirmation to the provider", () => {
    const endpoint = "https://formspree.io/f/xljbkvvq";
    const page = mountForm(endpoint);
    assert.equal(page.submit(), false);
    assert.equal(page.form.action, endpoint);
    assert.equal(page.status.textContent, "");
});
