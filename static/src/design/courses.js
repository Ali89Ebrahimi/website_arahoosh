import { registry } from "@web/core/registry";
import { ArhInteraction, faDigits } from "@website_arahoosh/design/base";

/** Course cards on the home page: turn a card to see what it teaches. */
export class ArhFlipCard extends ArhInteraction {
    static selector = ".o_arh_flip";

    start() {
        this.front = this.el.querySelector(".o_arh_face_front");
        this.back = this.el.querySelector(".o_arh_face_back");
        const turn = this.el.querySelector(".o_arh_turn");
        const turnBack = this.el.querySelector(".o_arh_turn_back");
        this.setAttr(this.back, "inert", true);
        this.addListener(this.el, "click", (ev) => {
            if (ev.target.closest("a, button")) {
                return;
            }
            if (this.el.dataset.flipped !== "true") {
                this.flip(true);
                return;
            }
            const link = this.back.querySelector("a[href]:not([href^='tel:'])");
            if (link) {
                window.location.assign(link.href);
            }
        });
        // Mouse: turn on hover. Touch and keyboard use the buttons.
        this.addListener(this.el, "pointerenter", (ev) => ev.pointerType === "mouse" && this.flip(true));
        this.addListener(this.el, "pointerleave", (ev) => ev.pointerType === "mouse" && this.flip(false));
        this.addListener(turn, "click", () => this.flip(true, turnBack));
        this.addListener(turnBack, "click", () => this.flip(false, turn));
        this.addListener(this.el, "keydown", (ev) => {
            if (ev.key === "Escape" && this.el.dataset.flipped === "true") {
                this.flip(false, turn);
            }
        });
    }

    flip(flipped, focusTarget) {
        this.setAttr(this.el, "data-flipped", String(flipped));
        this.setAttr(this.front, "inert", flipped);
        this.setAttr(this.back, "inert", !flipped);
        focusTarget?.focus({ preventScroll: true });
    }
}

/** /courses: filter the list by audience (also from ?for=kid|teen|adult). */
export class ArhCatalog extends ArhInteraction {
    static selector = ".s_arh_catalog";

    start() {
        const chips = [...this.el.querySelectorAll("[data-filter]")];
        for (const chip of chips) {
            this.addListener(chip, "click", () => this.filter(chip.dataset.filter));
        }
        const wanted = new URLSearchParams(window.location.search).get("for");
        if (chips.some((chip) => chip.dataset.filter === wanted)) {
            this.filter(wanted);
        }
    }

    filter(audience) {
        for (const chip of this.el.querySelectorAll("[data-filter]")) {
            this.setAttr(chip, "aria-pressed", String(chip.dataset.filter === audience));
        }
        let shown = 0;
        for (const module of this.el.querySelectorAll(".o_arh_module")) {
            const match = audience === "all" || (module.dataset.groups || "").split(" ").includes(audience);
            this.setHidden(module, !match);
            shown += match ? 1 : 0;
        }
        this.setText(this.el.querySelector(".o_arh_filter_count"), `${faDigits(shown)} دوره`);
        this.setHidden(this.el.querySelector(".o_arh_filter_empty"), shown > 0);
    }
}

registry.category("public.interactions").add("website_arahoosh.flip_card", ArhFlipCard);
registry.category("public.interactions").add("website_arahoosh.catalog", ArhCatalog);
