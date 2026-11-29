(function () {
    "use strict";
    function getFormEndpoint(value) {
        const unavailable = "Your message has not been sent. Please email sabit@ecommerized.com while online sending is being connected.";
        if (!/^https:\/\/formspree\.io\/f\/[a-z0-9]+$/i.test(value || "")) {
            throw new Error(unavailable);
        }
        return new URL(value).href;
    }

    function validateEnquiry(values) {
        const name = String(values.name || "").trim();
        const email = String(values.email || "").trim();
        const message = String(values.message || "").trim();
        if (!name || !message || !/^[^\s@]+@[^\s@]+$/.test(email)) {
            throw new Error("Please complete your name, email and message.");
        }
        if (name.length > 80 || email.length > 254 || message.length > 1200) throw new Error("The enquiry is too long.");
    }
    if (typeof module !== "undefined" && module.exports) module.exports = { getFormEndpoint, validateEnquiry };
    if (typeof document === "undefined") return;
    const emailLink = document.getElementById("email-link");
    const copyButton = document.getElementById("copy-email");
    const status = document.getElementById("contact-status");
    if (!emailLink || !copyButton || !status) return;

    function report(message, error = false) {
        status.hidden = false;
        status.textContent = message;
        status.dataset.state = error ? "error" : "success";
    }
    const form = document.getElementById("contact-form");
    const sendButton = document.getElementById("send-button");
    if (form && sendButton) {
        form.addEventListener("submit", (event) => {
            try {
                validateEnquiry(Object.fromEntries(new FormData(form)));
                if (!form.reportValidity()) { event.preventDefault(); return; }
                form.action = getFormEndpoint(form.dataset.endpoint);
                // Native POST lets Formspree handle CAPTCHA, errors and confirmation.
            } catch (error) {
                event.preventDefault();
                report(error.message, true);
            }
        });
        // Enable only after the handler can prevent an unconfigured POST.
        sendButton.disabled = false;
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
