(function () {
    "use strict";
    function createDraft(destination, values) {
        const draft = new URL(destination);
        if (draft.protocol !== "mailto:" || !draft.pathname) throw new Error("Email destination unavailable.");
        const name = String(values.name || "").trim();
        const email = String(values.email || "").trim();
        const message = String(values.message || "").trim();
        const topics = ["General enquiry", "Supplier enquiry", "Product research", "Professional conversation"];
        if (!name || !message || !email.includes("@") || /\s/.test(email) || !topics.includes(values.topic)) {
            throw new Error("Please complete the enquiry fields.");
        }
        if (name.length > 80 || email.length > 254 || message.length > 1200) throw new Error("The enquiry is too long.");
        draft.search = "";
        draft.searchParams.set("subject", `Website enquiry - Sabit Al Hasan | ${values.topic}`);
        draft.searchParams.set("body", `Name: ${name}\r\nReply email: ${email}\r\n\r\n${message}`);
        // Mailto uses percent-encoded spaces, not form-style '+' spaces.
        draft.search = draft.search.replace(/\+/g, "%20");
        if (draft.href.length > 8000) throw new Error("The email draft is too long for an email link.");
        return draft.href;
    }
    if (typeof module !== "undefined" && module.exports) module.exports = { createDraft };
    if (typeof document === "undefined") return;
    const emailLink = document.getElementById("email-link");
    const copyButton = document.getElementById("copy-email");
    const status = document.getElementById("contact-status");
    if (!emailLink || !copyButton || !status) return;

    function report(message, error = false) {
        status.textContent = message;
        status.dataset.state = error ? "error" : "success";
    }
    // A mailto click requests a draft; it cannot confirm delivery or inbox receipt.
    emailLink.addEventListener("click", () => report("Email draft requested."));
    const form = document.getElementById("contact-form");
    if (form) {
        form.addEventListener("submit", (event) => {
            event.preventDefault();
            if (!form.reportValidity()) return;
            try {
                const draft = createDraft(emailLink.href, Object.fromEntries(new FormData(form)));
                window.location.href = draft;
                report("Email draft requested. Delivery not confirmed.");
            } catch (error) { report(error.message, true); }
        });
        document.getElementById("draft-button").disabled = false;
    }
    copyButton.hidden = false;
    copyButton.addEventListener("click", async () => {
        copyButton.disabled = true;
        try {
            const email = decodeURIComponent(new URL(emailLink.href).pathname);
            if (!navigator.clipboard?.writeText) throw new Error("Clipboard unavailable.");
            await navigator.clipboard.writeText(email);
            report("Email address copied.");
        } catch {
            report("Clipboard access unavailable.", true);
        } finally {
            copyButton.disabled = false;
        }
    });
})();
