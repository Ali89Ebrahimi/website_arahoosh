import { registry } from "@web/core/registry";
import { ArhInteraction, reducedMotion } from "@website_arahoosh/design/base";

/**
 * Entrance animation for blocks below the fold. Content is visible by default:
 * it is only held back once the script runs, never without JavaScript.
 */
export class ArhReveal extends ArhInteraction {
    static selector = ".o_arh_ui [data-reveal]";

    start() {
        if (reducedMotion() || !window.IntersectionObserver) {
            return;
        }
        if (this.el.getBoundingClientRect().top < window.innerHeight * 0.92) {
            return;
        }
        this.setAttr(this.el, "data-state", "wait");
        this.whenSeen(this.el, 0.08, () => this.setAttr(this.el, "data-state", "in"));
    }
}

registry.category("public.interactions").add("website_arahoosh.reveal", ArhReveal);
