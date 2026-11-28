const { test } = require("node:test");
const assert = require("node:assert/strict");
const { getFormEndpoint, validateEnquiry } = require("../app.js");
const values = { name: "A visitor", email: "visitor+business@example.com", topic: "Supplier enquiry", message: "Quote for 10 items & shipping?" };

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
    for (const patch of [{ name: " " }, { email: "no-email" }, { message: " " }, { topic: "Unknown" },
        { email: "a@example.com\nBcc: b@example.com" }, { message: "x".repeat(1201) },
        { name: "x".repeat(81) }, { email: "x".repeat(250) + "@example.com" }]) {
        assert.throws(() => validateEnquiry({ ...values, ...patch }));
    }
});
