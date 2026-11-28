(function () {
    "use strict";
    function getFormEndpoint(value) {
        const unavailable = "Online contact is not available yet. Please use the email address below.";
        if (!/^https:\/\/formspree\.io\/f\/[a-z0-9]+$/i.test(value || "")) {
            throw new Error(unavailable);
        }
        return new URL(value).href;
    }

    function validateEnquiry(values) {
        const name = String(values.name || "").trim();
        const email = String(values.email || "").trim();
        const message = String(values.message || "").trim();
        const topics = ["General enquiry", "Supplier enquiry", "Product research", "Professional conversation"];
        if (!name || !message || !/^[^\s@]+@[^\s@]+$/.test(email) || !topics.includes(values.topic)) {
            throw new Error("Please complete your name, email, topic and message.");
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
        status.textContent = message;
        status.dataset.state = error ? "error" : "success";
    }
    const form = document.getElementById("contact-form");
    const sendButton = document.getElementById("send-button");
    if (form && sendButton) {
        // Keep submission disabled until a real public endpoint is configured.
        try {
            form.action = getFormEndpoint(form.dataset.endpoint);
            sendButton.disabled = false;
        } catch (error) { report(error.message, true); }

        form.addEventListener("submit", (event) => {
            try {
                form.action = getFormEndpoint(form.dataset.endpoint);
                validateEnquiry(Object.fromEntries(new FormData(form)));
                if (!form.reportValidity()) event.preventDefault();
                // Native POST lets Formspree handle CAPTCHA, errors and confirmation.
            } catch (error) {
                event.preventDefault();
                report(error.message, true);
            }
        });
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
