/* ------------------------------------------------------------------ *
 *  Portfolio pointer
 *
 *  A crisp dot that tracks the mouse exactly, plus a gradient ring
 *  that trails behind and leans towards links and buttons. Falls back
 *  to the native cursor whenever the script or markup is unavailable.
 * ------------------------------------------------------------------ */

const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

const dot = document.getElementById("cursorDot");
const ring = document.getElementById("cursorRing");
const backdrop = document.querySelector(".bg-3d");

const MAGNET_TARGETS =
    "a, button, [role='button'], .btn, .theme-toggle, .nav-toggle, .filter-chip, .social-btn, label[for]";
const TEXT_FIELDS = "input, textarea, select, [contenteditable='true']";

if (dot && ring && finePointer.matches) {
    const body = document.body;
    body.classList.add("cursor-ready");

    let pointerX = window.innerWidth / 2;
    let pointerY = window.innerHeight / 2;
    let ringX = pointerX;
    let ringY = pointerY;
    let magnet = null;
    let visible = false;

    const place = (element, x, y) => {
        element.style.transform =
            `translate3d(${x}px, ${y}px, 0) translate(-50%, -50%)`;
    };

    place(dot, pointerX, pointerY);
    place(ring, pointerX, pointerY);

    const follow = () => {
        const ease = reducedMotion.matches ? 1 : 0.2;

        let targetX = pointerX;
        let targetY = pointerY;

        // Magnetic pull: the ring leans up to 12px towards the
        // centre of the link or button under the pointer.
        if (magnet && !reducedMotion.matches) {
            const box = magnet.getBoundingClientRect();
            const centreX = box.left + box.width / 2;
            const centreY = box.top + box.height / 2;
            const dx = centreX - pointerX;
            const dy = centreY - pointerY;
            const distance = Math.hypot(dx, dy) || 1;
            const pull = Math.min(distance * 0.16, 12);

            targetX += (dx / distance) * pull;
            targetY += (dy / distance) * pull;
        }

        ringX += (targetX - ringX) * ease;
        ringY += (targetY - ringY) * ease;
        place(ring, ringX, ringY);

        requestAnimationFrame(follow);
    };
    requestAnimationFrame(follow);

    const updateTarget = (target) => {
        if (!(target instanceof Element)) {
            magnet = null;
            body.classList.remove("cursor-hovering");
            body.classList.remove("cursor-text");
            return;
        }

        if (target.closest(TEXT_FIELDS)) {
            magnet = null;
            body.classList.add("cursor-text");
            body.classList.remove("cursor-hovering");
            return;
        }

        body.classList.remove("cursor-text");
        magnet = target.closest(MAGNET_TARGETS);
        body.classList.toggle("cursor-hovering", Boolean(magnet));
    };

    const spawnRipple = (x, y) => {
        if (reducedMotion.matches) return;

        const ripple = document.createElement("span");
        ripple.className = "cursor-ripple";
        ripple.style.left = `${x}px`;
        ripple.style.top = `${y}px`;
        document.body.appendChild(ripple);
        ripple.addEventListener("animationend", () => ripple.remove(), { once: true });
    };

    const moveBackdrop = (event) => {
        if (!backdrop) return;
        const nx = event.clientX / window.innerWidth - 0.5;
        const ny = event.clientY / window.innerHeight - 0.5;
        backdrop.style.setProperty("--bg3d-x", nx.toFixed(3));
        backdrop.style.setProperty("--bg3d-y", ny.toFixed(3));
    };

    window.addEventListener("pointermove", (event) => {
        if (event.pointerType === "touch") return;

        pointerX = event.clientX;
        pointerY = event.clientY;
        place(dot, pointerX, pointerY);

        if (!visible) {
            visible = true;
            body.classList.add("cursor-active");
        }

        updateTarget(event.target);
        moveBackdrop(event);
    }, { passive: true });

    window.addEventListener("pointerdown", (event) => {
        if (event.pointerType === "touch") return;

        if (!visible) {
            pointerX = event.clientX;
            pointerY = event.clientY;
            ringX = pointerX;
            ringY = pointerY;
            place(dot, pointerX, pointerY);
            place(ring, pointerX, pointerY);
            visible = true;
            body.classList.add("cursor-active");
        }

        body.classList.add("cursor-down");
        spawnRipple(event.clientX, event.clientY);
    });

    window.addEventListener("pointerup", () => body.classList.remove("cursor-down"));
    window.addEventListener("pointercancel", () => body.classList.remove("cursor-down"));

    document.addEventListener("mouseleave", () => {
        body.classList.add("cursor-out");
        body.classList.remove("cursor-down");
    });
    document.addEventListener("mouseenter", () => body.classList.remove("cursor-out"));

    window.addEventListener("blur", () => {
        body.classList.add("cursor-out");
        body.classList.remove("cursor-down");
    });
    window.addEventListener("focus", () => body.classList.remove("cursor-out"));
}
