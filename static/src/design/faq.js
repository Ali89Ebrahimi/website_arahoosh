import { registry } from "@web/core/registry";
import { ArhInteraction, faDigits } from "@website_arahoosh/design/base";

/** Make Persian and Arabic spellings compare equal. */
const fold = (text) =>
    (text || "")
        .replace(/ي/g, "ی")
        .replace(/ك/g, "ک")
        .replace(/[\u200c\u064b-\u065f]/g, "")
        .replace(/\s+/g, " ")
        .trim()
        .toLowerCase();

export class ArhFaqSearch extends ArhInteraction {
    static selector = ".o_arh_page_faq";

    start() {
        const input = this.el.querySelector(".o_arh_faq_q");
        this.filter("");
        if (input) {
            this.addListener(input, "input", () => this.filter(input.value));
        }
    }

    filter(term) {
        const needle = fold(term);
        let shown = 0;
        for (const item of this.el.querySelectorAll(".o_arh_faq details")) {
            const match = !needle || fold(item.textContent).includes(needle);
            this.setHidden(item, !match);
            shown += match ? 1 : 0;
        }
        this.setText(this.el.querySelector(".o_arh_count"), `${faDigits(shown)} سؤال`);
        this.setHidden(this.el.querySelector(".o_arh_faq_empty"), shown > 0);
    }
}

registry.category("public.interactions").add("website_arahoosh.faq_search", ArhFaqSearch);
