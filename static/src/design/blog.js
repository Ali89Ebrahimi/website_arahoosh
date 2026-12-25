import { registry } from "@web/core/registry";
import { ArhInteraction } from "@website_arahoosh/design/base";

/** Keeps the current heading of the table of contents in view. */
export class ArhTocFollow extends ArhInteraction {
    static selector = "#o_wblog_post_main";

    start() {
        let frame = 0;
        const follow = () => {
            frame = 0;
            const box = this.el.querySelector("#o_wblog_post_sidebar");
            if (!box || box.matches(":hover") || box.scrollHeight <= box.clientHeight) {
                return;
            }
            const active = box.querySelector(".o_wblog_toc_link.active");
            let top = null;
            if (this.el.getBoundingClientRect().bottom <= window.innerHeight + 40) {
                top = box.scrollHeight;
            } else if (active) {
                const offset = active.getBoundingClientRect().top - box.getBoundingClientRect().top;
                top = box.scrollTop + offset - box.clientHeight / 2;
            }
            if (top !== null) {
                box.scrollTo({ top, behavior: "smooth" });
            }
        };
        const onScroll = (ev) => {
            // Ignore the sidebar's own scrolling.
            if (ev.target === document || ev.target.id === "wrapwrap") {
                clearTimeout(frame);
                frame = setTimeout(follow, 120);
            }
        };
        document.addEventListener("scroll", onScroll, { capture: true, passive: true });
        this.registerCleanup(() => {
            clearTimeout(frame);
            document.removeEventListener("scroll", onScroll, { capture: true });
        });
    }
}

registry.category("public.interactions").add("website_arahoosh.toc_follow", ArhTocFollow);
