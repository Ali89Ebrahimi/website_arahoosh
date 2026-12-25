import { registry } from "@web/core/registry";
import { ArhInteraction, faDigits, reducedMotion } from "@website_arahoosh/design/base";

/**
 * A demo that plays numbered steps. The markup shows the finished state; it
 * replays from the start once, when scrolled into view, and on each click.
 */
class ArhSteps extends ArhInteraction {
    pace = 650;

    start() {
        this.run = 0;
        this.total = this.count();
        const button = this.el.querySelector(".o_arh_run_btn");
        if (button) {
            this.addListener(button, "click", () => this.play());
        }
        this.bind();
        this.whenSeen(this.el, 0.45, () => this.play());
    }

    bind() {}

    play() {
        const run = ++this.run;
        const tick = (step) => {
            if (run !== this.run) {
                return;
            }
            this.render(step);
            this.setAttr(this.el.querySelector(".o_arh_run_btn"), "data-running", String(step < this.total));
            if (step < this.total) {
                this.waitForTimeout(() => tick(step + 1), this.pace);
            }
        };
        tick(reducedMotion() ? this.total : 0);
    }

    all(selector) {
        return this.el.querySelectorAll(selector);
    }

    one(selector) {
        return this.el.querySelector(selector);
    }
}

export class ArhScratch extends ArhSteps {
    static selector = ".o_arh_demo_scratch";
    pace = 700;

    // 0 ready, 1 flag, 2..4 three moves, 5 says hello
    count() {
        return 5;
    }

    render(step) {
        const running = step < this.total;
        const moves = Math.max(0, Math.min(3, step - 1));
        const active = !running ? "" : step === 0 ? "flag" : step <= 3 ? "move" : "say";
        this.setAttr(this.one(".o_arh_star"), "data-got", String(moves === 3));
        this.setVar(this.one(".o_arh_sprite"), "--m", String(moves));
        this.setAttr(this.one(".o_arh_sprite b"), "data-show", String(step >= 5));
        this.setAttr(this.one(".o_arh_blk_event"), "data-on", String(active === "flag"));
        this.setAttr(this.one(".o_arh_blk_motion"), "data-on", String(active === "move"));
        this.setAttr(this.one(".o_arh_blk_looks"), "data-on", String(active === "say"));
        this.setText(this.one(".o_arh_blk_motion em"), running && moves > 0 ? faDigits(moves) : "");
    }
}

export class ArhPython extends ArhSteps {
    static selector = ".o_arh_demo_python";
    pace = 460;

    count() {
        this.loops = this.loops || 3;
        return this.loops * 2 + 2;
    }

    bind() {
        for (const button of this.all("[data-delta]")) {
            this.addListener(button, "click", () => {
                this.loops = Math.max(1, Math.min(5, this.loops + Number(button.dataset.delta)));
                this.total = this.count();
                this.setText(this.one("[data-count]"), String(this.loops));
                this.setText(this.one("output"), `${faDigits(this.loops)} تکرار`);
                this.play();
            });
        }
    }

    render(step) {
        const count = this.loops;
        const done = step >= count * 2 + 2;
        const inLoop = step >= 1 && step <= count * 2;
        const line = done ? -1 : step === 0 ? 0 : inLoop ? (step % 2 ? 1 : 2) : 3;
        const pass = inLoop ? Math.floor((step - 1) / 2) : null;
        const stars = done ? count : Math.min(count, Math.floor(step / 2));
        this.all("pre code").forEach((code, index) => {
            this.setAttr(code, "data-on", String(line === index));
            this.setText(code.querySelector(".o_arh_gutter"), line === index ? "▶" : String(index + 1));
            this.setText(code.querySelector("em"), line === index && pass !== null ? `i = ${pass}` : "");
        });
        const rows = [...this.all(".o_arh_console p")];
        const greet = rows.pop();
        rows.forEach((row, index) => {
            this.setAttr(row, "data-extra", String(index >= count));
            this.setAttr(row, "data-show", String(stars > index));
        });
        this.setAttr(greet, "data-show", String(step >= count * 2 + 1));
    }
}

export class ArhOffice extends ArhSteps {
    static selector = ".o_arh_demo_office";
    pace = 620;

    count() {
        return 4;
    }

    bind() {
        this.extra = 0;
        for (const tab of this.all("[data-app]")) {
            this.addListener(tab, "click", () => {
                this.setAttr(this.el, "data-app", tab.dataset.app);
                for (const other of this.all("button[data-app]")) {
                    this.setAttr(other, "aria-pressed", String(other === tab));
                }
                this.play();
            });
        }
        const add = this.one(".o_arh_add_row");
        if (add) {
            this.addListener(add, "click", () => {
                this.extra = (this.extra + 1) % 6;
                this.sum();
            });
        }
    }

    sum() {
        let total = 0;
        this.all(".o_arh_sheetx tbody tr").forEach((row, index) => {
            const quantity = Number(row.dataset.qty) + (index === 0 ? this.extra : 0);
            const amount = quantity * Number(row.dataset.price);
            const cells = row.querySelectorAll("td");
            this.setText(cells[0], faDigits(quantity));
            this.setText(cells[2], faDigits(amount));
            total += amount;
        });
        this.setText(this.one(".o_arh_total"), faDigits(total));
    }

    render(step) {
        const flag = (selector, name, value) => this.setAttr(this.one(selector), name, String(value));
        flag(".o_arh_ribbon b", "data-on", step >= 2);
        flag(".o_arh_ribbon span:nth-of-type(1)", "data-on", step >= 3);
        flag(".o_arh_ribbon span:nth-of-type(2)", "data-on", step >= 4);
        flag(".o_arh_doc_title", "data-bold", step >= 2);
        flag(".o_arh_doc_title", "data-center", step >= 3);
        for (const line of this.all(".o_arh_doc p[data-show]")) {
            this.setAttr(line, "data-show", String(step >= 1));
        }
        flag(".o_arh_doc mark", "data-on", step >= 4);
        this.setText(this.one(".o_arh_formula b"), step >= 4 ? "=SUM(D2:D4)" : "");
        this.all(".o_arh_sheetx tbody tr").forEach((row, index) => this.setAttr(row, "data-show", String(step > index)));
        flag(".o_arh_sheetx tfoot tr", "data-show", step >= 4);
        this.all(".o_arh_bars i").forEach((bar, index) => this.setAttr(bar, "data-show", String(step > index)));
    }
}

registry.category("public.interactions").add("website_arahoosh.scratch_demo", ArhScratch);
registry.category("public.interactions").add("website_arahoosh.python_demo", ArhPython);
registry.category("public.interactions").add("website_arahoosh.office_demo", ArhOffice);
