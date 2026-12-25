import { registry } from "@web/core/registry";
import { ArhInteraction, faDigits } from "@website_arahoosh/design/base";

export class ArhHeader extends ArhInteraction {
    static selector = "header.o_arh_header";

    start() {
        const mark = this.el.querySelector(".o_arh_nav_mark");
        const list = this.el.querySelector(".o_arh_nav ul");
        const show = (link) => {
            this.setVar(mark, "opacity", link ? "1" : "0");
            if (link) {
                this.setVar(mark, "transform", `translateX(${link.getBoundingClientRect().left - list.getBoundingClientRect().left}px) scaleX(${link.offsetWidth / 100})`);
            }
        };
        const active = () => show(list.querySelector('[aria-current="page"]'));
        const bar = this.el.querySelector(".o_arh_header_bar");
        const parts = [".o_arh_brand", ".o_arh_header_actions"].map((s) => bar.querySelector(s));
        const fit = () => {
            this.el.classList.remove("o_arh_compact");
            if (!list.getClientRects().length) {
                return; // narrow screen: CSS already shows the menu button
            }
            const needed = parts.reduce((sum, part) => sum + part.offsetWidth, list.scrollWidth + 56);
            this.el.classList.toggle("o_arh_compact", needed > bar.clientWidth);
        };
        this.addListener(window, "resize", fit);
        document.fonts.ready.then(() => {
            if (!this.isDestroyed) {
                fit();
                active();
            }
        });
        this.registerCleanup(() => this.el.classList.remove("o_arh_compact"));
        for (const link of list.querySelectorAll(":scope > li > a")) {
            this.addListener(link, "pointerenter", () => show(link));
        }
        this.addListener(list, "pointerleave", active);
        this.addListener(window, "resize", active);
        document.fonts.ready.then(() => !this.isDestroyed && active());

        // The page may scroll inside #wrapwrap, so listen in the capture phase.
        let last = 0;
        const onScroll = (ev) => {
            const node = ev.target === document ? document.documentElement : ev.target;
            if (node !== document.documentElement && node.id !== "wrapwrap") {
                return;
            }
            const y = node.scrollTop;
            if (Math.abs(y - last) > 6) {
                this.setAttr(this.el, "data-hidden", String(y > last && y > 320));
                last = y;
            }
        };
        document.addEventListener("scroll", onScroll, { capture: true, passive: true });
        this.registerCleanup(() => document.removeEventListener("scroll", onScroll, { capture: true }));
    }
}

export class ArhShop extends ArhInteraction {
    static selector = ".o_arh_shop_page";

    start() {
        const input = this.el.querySelector(".o_arh_search input");
        const chips = [...this.el.querySelectorAll(".o_arh_chips button")];
        const fold = (text) => text.replace(/[۰-۹]/g, (d) => "۰۱۲۳۴۵۶۷۸۹".indexOf(d))
            .replace(/ي/g, "ی").replace(/ك/g, "ک").replace(/[\u200c\s-]+/g, "").toLowerCase();
        let category = "all";
        const apply = () => {
            const words = input.value.trim().split(/\s+/).map(fold);
            let shown = 0;
            for (const card of this.el.querySelectorAll(".o_arh_flip")) {
                const text = fold(card.dataset.search || "");
                const match = (category === "all" || card.dataset.category === category)
                    && words.every((word) => text.includes(word));
                this.setHidden(card, !match);
                shown += match ? 1 : 0;
            }
            this.setText(this.el.querySelector(".o_arh_count"), `${faDigits(shown)} دوره`);
            this.setHidden(this.el.querySelector(".o_arh_empty"), shown > 0);
        };
        this.addListener(input, "input", apply);
        for (const chip of chips) {
            this.addListener(chip, "click", () => {
                category = chip.dataset.category;
                chips.forEach((c) => this.setAttr(c, "aria-pressed", String(c === chip)));
                apply();
            });
        }
    }
}

registry.category("public.interactions").add("website_arahoosh.header", ArhHeader);
registry.category("public.interactions").add("website_arahoosh.shop", ArhShop);
