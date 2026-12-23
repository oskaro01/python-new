(function () {
    "use strict";
    const dialog = document.getElementById("contact-dialog");
    if (!dialog) return;
    let opener = null;
    document.querySelectorAll("[data-open-contact]").forEach((button) => {
        button.addEventListener("click", () => {
            opener = button;
            if (!dialog.open) dialog.showModal();
        });
    });
    document.getElementById("close-contact").addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => opener?.focus({ preventScroll: true }));
    dialog.addEventListener("click", (event) => {
        const bounds = dialog.getBoundingClientRect();
        if (event.target === dialog && (event.clientX < bounds.left || event.clientX > bounds.right
            || event.clientY < bounds.top || event.clientY > bounds.bottom)) dialog.close();
    });

    const toggle = document.getElementById("menu-toggle");
    const nav = document.getElementById("site-nav");
    function closeMenu() {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.setAttribute("aria-label", "Open navigation");
    }
    toggle.addEventListener("click", () => {
        const open = nav.classList.toggle("is-open");
        toggle.setAttribute("aria-expanded", String(open));
        toggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
    });
    nav.addEventListener("click", (event) => {
        if (event.target.closest("a, button")) closeMenu();
    });
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
            closeMenu();
            toggle.focus();
        }
    });

    const expertise = document.getElementById("expertise");
    const list = expertise.querySelector(".expertise-list");
    const items = Array.from(list.children);
    if (items.length < 3) return;
    function copyItem(item) {
        const copy = item.cloneNode(true);
        copy.classList.remove("is-active");
        copy.setAttribute("aria-hidden", "true");
        return copy;
    }
    // Offscreen copies let the final label roll into the first without a jump.
    list.prepend(...items.slice(-2).map(copyItem));
    list.append(...items.slice(0, 3).map(copyItem));
    const rows = Array.from(list.children);
    expertise.classList.add("is-ready");
    const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let step = 0;
    let timer = null;
    function showStep(next) {
        step = next;
        expertise.style.setProperty("--focus-step", String(step));
        rows.forEach((row, index) => row.classList.toggle("is-active", index === step + 2));
    }
    function resetPosition() {
        expertise.classList.remove("is-rotating");
        showStep(0);
        void list.offsetHeight;
    }
    list.addEventListener("transitionend", (event) => {
        if (event.target === list && event.propertyName === "transform" && step === items.length) {
            resetPosition();
            expertise.classList.add("is-rotating");
        }
    });
    function updateMotion() {
        window.clearInterval(timer);
        timer = null;
        resetPosition();
        if (!motion.matches && !document.hidden) {
            expertise.classList.add("is-rotating");
            timer = window.setInterval(() => showStep(step + 1), 2800);
        }
    }
    motion.addEventListener("change", updateMotion);
    document.addEventListener("visibilitychange", updateMotion);
    updateMotion();
})();
