import { Interaction } from "@web/public/interaction";

export const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
export const faDigits = (value) => String(value).replace(/\d/g, (digit) => "۰۱۲۳۴۵۶۷۸۹"[digit]);

/**
 * Base class for the Arahoosh interactions.
 *
 * The website builder saves whatever is in the DOM. Every change made through
 * these helpers is undone when the interaction stops (which happens before the
 * builder starts editing), so visitor state never ends up in the page.
 */
export class ArhInteraction extends Interaction {
    remember(node, key, undo) {
        if (!this.arhUndo) {
            this.arhUndo = new Map();
            this.registerCleanup(() => {
                for (const keys of this.arhUndo.values()) {
                    for (const restore of keys.values()) {
                        restore();
                    }
                }
                this.arhUndo = null;
            });
        }
        if (!this.arhUndo.has(node)) {
            this.arhUndo.set(node, new Map());
        }
        const keys = this.arhUndo.get(node);
        if (!keys.has(key)) {
            keys.set(key, undo);
        }
    }

    /** Set an attribute; `null` or `false` removes it, `true` sets it empty. */
    setAttr(node, name, value) {
        if (!node) {
            return;
        }
        const before = node.getAttribute(name);
        this.remember(node, `attr:${name}`, () => {
            if (before === null) {
                node.removeAttribute(name);
            } else {
                node.setAttribute(name, before);
            }
        });
        if (value === null || value === false) {
            node.removeAttribute(name);
        } else {
            node.setAttribute(name, value === true ? "" : String(value));
        }
    }

    setHidden(node, hidden) {
        this.setAttr(node, "hidden", hidden ? true : null);
    }

    /** Replace the text of an element (or text node) that holds only text. */
    setText(node, value) {
        if (!node) {
            return;
        }
        const before = node.textContent;
        this.remember(node, "text", () => {
            node.textContent = before;
        });
        if (node.textContent !== value) {
            node.textContent = value;
        }
    }

    setVar(node, name, value) {
        if (!node) {
            return;
        }
        const before = node.style.getPropertyValue(name);
        const hadStyle = node.hasAttribute("style");
        this.remember(node, `var:${name}`, () => {
            if (before) {
                node.style.setProperty(name, before);
            } else {
                node.style.removeProperty(name);
                if (!hadStyle && !node.getAttribute("style")) {
                    node.removeAttribute("style");
                }
            }
        });
        node.style.setProperty(name, value);
    }

    /** Run `callback` once, when `ratio` of `node` is on screen. */
    whenSeen(node, ratio, callback) {
        if (!node || !window.IntersectionObserver) {
            return;
        }
        const observer = new IntersectionObserver(
            (entries) => {
                if (entries.some((entry) => entry.isIntersecting)) {
                    observer.disconnect();
                    callback();
                }
            },
            { threshold: ratio }
        );
        observer.observe(node);
        this.registerCleanup(() => observer.disconnect());
    }
}
