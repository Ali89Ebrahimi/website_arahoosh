import { registry } from "@web/core/registry";
import { ArhInteraction, reducedMotion } from "@website_arahoosh/design/base";

/** The pointer travels down the certificate path as the visitor scrolls. */
export class ArhJourney extends ArhInteraction {
    static selector = ".o_arh_journey";

    start() {
        // Without this attribute (no script, reduced motion) every step is lit.
        if (reducedMotion()) {
            return;
        }
        this.setAttr(this.el, "data-live", "true");
        let frame = 0;
        const update = () => {
            frame = 0;
            const box = this.el.getBoundingClientRect();
            const reach = window.innerHeight * 0.62 - box.top;
            this.setVar(this.el, "--p", Math.max(0, Math.min(1, reach / box.height)).toFixed(4));
            for (const item of this.el.querySelectorAll("li")) {
                this.setAttr(item, "data-on", String(item.offsetTop + item.offsetHeight * 0.35 < reach));
            }
        };
        const queue = () => {
            frame ||= requestAnimationFrame(update);
        };
        update();
        const scroller = document.querySelector("#wrapwrap") || window;
        this.addListener(window, "scroll", queue, { passive: true });
        if (scroller !== window) {
            this.addListener(scroller, "scroll", queue, { passive: true });
        }
        this.addListener(window, "resize", queue);
        this.registerCleanup(() => cancelAnimationFrame(frame));
    }
}

/** Shows the typed name on the sample certificate. It never leaves the page. */
export class ArhCertificateName extends ArhInteraction {
    static selector = ".o_arh_award";

    start() {
        const input = this.el.querySelector(".o_arh_cert_name");
        const preview = this.el.querySelector(".o_arh_cert_preview");
        const seal = this.el.querySelector(".o_arh_award_seal");
        if (!input || !preview) {
            return;
        }
        const empty = preview.textContent;
        this.addListener(input, "input", () => {
            const name = input.value.trim();
            this.setText(preview, name || empty);
            this.setAttr(preview, "data-named", String(Boolean(name)));
            this.setAttr(seal, "data-named", String(Boolean(name)));
        });
    }
}

registry.category("public.interactions").add("website_arahoosh.journey", ArhJourney);
registry.category("public.interactions").add("website_arahoosh.certificate_name", ArhCertificateName);
