/** Eases mouse-wheel scrolling. Touch, keyboard and trackpads stay native. */
const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
let target = 0;
let frame = 0;
let box = null;

function scroller() {
    const wrap = document.getElementById("wrapwrap");
    if (wrap && wrap.scrollHeight > wrap.clientHeight
            && /auto|scroll/.test(getComputedStyle(wrap).overflowY)) {
        return wrap;
    }
    return document.scrollingElement;
}

/** True when an element under the pointer scrolls by itself. */
function innerScroll(node, stop) {
    for (; node && node !== stop && node !== document.body; node = node.parentElement) {
        if (node.scrollHeight > node.clientHeight + 1
                && /auto|scroll/.test(getComputedStyle(node).overflowY)) {
            return true;
        }
    }
    return false;
}

function step() {
    const gap = target - box.scrollTop;
    const move = Math.abs(gap) < 2 ? gap : gap * 0.14 + Math.sign(gap);
    const before = box.scrollTop;
    box.scrollTo({ top: before + move, behavior: "instant" });
    frame = Math.abs(gap) < 2 || box.scrollTop === before ? 0 : requestAnimationFrame(step);
}

window.addEventListener("wheel", (ev) => {
    // Small pixel deltas come from trackpads, which are already smooth.
    const trackpad = ev.deltaMode === 0 && Math.abs(ev.deltaY) < 50;
    if (reduced.matches || trackpad || ev.ctrlKey || ev.shiftKey || ev.defaultPrevented
            || document.body.classList.contains("editor_enable")
            || document.body.classList.contains("modal-open")) {
        return;
    }
    const next = scroller();
    if (innerScroll(ev.target, next)) {
        return;
    }
    ev.preventDefault();
    if (!frame || box !== next) {
        box = next;
        target = box.scrollTop;
    }
    const delta = ev.deltaMode === 1 ? ev.deltaY * 40 : ev.deltaY;
    target = Math.max(0, Math.min(target + delta, box.scrollHeight - box.clientHeight));
    frame = frame || requestAnimationFrame(step);
}, { passive: false });

for (const type of ["mousedown", "keydown", "touchstart"]) {
    window.addEventListener(type, () => {
        cancelAnimationFrame(frame);
        frame = 0;
    }, { passive: true });
}
