import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";

/**
 * Hero "I am a parent / I am a teen" switch: swaps the lead sentence and the
 * main call to action. Texts live in data attributes so they stay editable
 * in the website builder.
 */
export class AudienceSwitch extends Interaction {
    static selector = ".o_arh_root .o_arh_hero";
    dynamicContent = {
        ".o_arh_who_btn": { "t-on-click": (ev) => this.onWhoClick(ev) },
    };

    onWhoClick(ev) {
        const button = ev.currentTarget;
        for (const other of this.el.querySelectorAll(".o_arh_who_btn")) {
            other.setAttribute("aria-pressed", String(other === button));
        }
        const lead = this.el.querySelector(".o_arh_hero-lead");
        const cta = this.el.querySelector(".o_arh_hero-main");
        if (lead && button.dataset.lead) {
            lead.textContent = button.dataset.lead;
        }
        if (cta && button.dataset.cta) {
            cta.textContent = button.dataset.cta;
            cta.setAttribute("href", button.dataset.href || "/contact");
        }
    }
}

registry.category("public.interactions").add("website_arahoosh.audience_switch", AudienceSwitch);
