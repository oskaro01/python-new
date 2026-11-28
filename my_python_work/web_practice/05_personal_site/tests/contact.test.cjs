const { test } = require("node:test");
const assert = require("node:assert/strict");
const { createDraft } = require("../app.js");
const destination = "mailto:sabit@ecommerized.com?subject=Old";
const values = { name: "A visitor", email: "visitor+business@example.com", topic: "Supplier enquiry", message: "Quote for 10 items & shipping?" };

test("composer keeps the approved recipient and encodes a draft without sending", () => {
    const draft = createDraft(destination, values), url = new URL(draft);
    assert.equal(url.protocol, "mailto:");
    assert.equal(url.pathname, "sabit@ecommerized.com");
    assert.equal(url.searchParams.get("subject"), "Website enquiry - Sabit Al Hasan | Supplier enquiry");
    assert.ok(url.searchParams.get("body").includes(values.email));
    assert.ok(url.searchParams.get("body").endsWith(values.message));
    assert.ok(!draft.includes("+"));
});
test("message markup and header-looking text stay in the draft body", () => {
    const message = "<script>text only</script>\r\nBcc: not-a-real-header@example.com\n\u09ac\u09be\u0982\u09b2\u09be";
    const draft = new URL(createDraft(destination, { ...values, message }));
    assert.equal(draft.searchParams.get("bcc"), null);
    assert.ok(draft.searchParams.get("body").endsWith(message));
    assert.equal(draft.hash, "");
});
test("empty, invalid and oversized drafts fail without navigation or data loss", () => {
    for (const patch of [{ name: " " }, { email: "no-email" }, { message: " " }, { topic: "Unknown" },
        { email: "a@example.com\nBcc: b@example.com" }, { message: "x".repeat(1201) }, { message: "\u09ac".repeat(1200) }]) {
        assert.throws(() => createDraft(destination, { ...values, ...patch }));
    }
    assert.throws(() => createDraft("https://example.com", values));
    const original = { ...values };
    createDraft(destination, values);
    assert.deepEqual(values, original);
});
