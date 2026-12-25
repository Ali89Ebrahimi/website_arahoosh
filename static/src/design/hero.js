import { registry } from "@web/core/registry";
import { ArhInteraction, reducedMotion } from "@website_arahoosh/design/base";

const BURST = ["#2F6DB5", "#FBBF24", "#E5372F"];

/** Home hero: visitor tabs, pointer drift and the three small sample tools. */
export class ArhHero extends ArhInteraction {
    static selector = ".s_arh_hero";

    start() {
        this.who = "parent";
        this.listen(".o_arh_who [data-who]", "click", (button) => this.pickAudience(button.dataset.who));
        this.listen(".o_arh_report [data-note]", "click", (button) => this.pickLesson(button));
        this.listen(".o_arh_report_run", "click", () => this.jump());
        this.listen(".o_arh_greet_name", "input", () => this.greet(false));
        this.listen(".o_arh_greet_name", "keydown", (input, ev) => {
            if (ev.key === "Enter") {
                ev.preventDefault();
                this.greet(true);
            }
        });
        this.listen(".o_arh_greet_run", "click", () => this.greet(true));
        this.listen(".o_arh_cv_chips [data-skill]", "click", (button) => this.toggleSkill(button));
        this.pickAudience(this.who);
        this.followPointer();
    }

    listen(selector, type, handler) {
        for (const node of this.el.querySelectorAll(selector)) {
            this.addListener(node, type, (ev) => handler(node, ev));
        }
    }

    pickAudience(who) {
        this.who = who;
        for (const button of this.el.querySelectorAll(".o_arh_who [data-who]")) {
            const active = button.dataset.who === who;
            this.setAttr(button, "aria-pressed", String(active));
            if (active) {
                this.setText(this.el.querySelector(".o_arh_file"), button.dataset.file);
            }
        }
        const panels = [
            ...this.el.querySelectorAll("[data-who-panel]"),
            ...this.el.querySelectorAll("[data-panel]"),
        ];
        for (const panel of panels) {
            const active = (panel.dataset.whoPanel || panel.dataset.panel) === who;
            this.setAttr(panel, "data-on", String(active));
            this.setAttr(panel, "inert", !active);
        }
    }

    pickLesson(picked) {
        for (const button of this.el.querySelectorAll(".o_arh_report [data-note]")) {
            this.setAttr(button, "aria-pressed", String(button === picked));
        }
        this.setText(this.el.querySelector(".o_arh_note_text"), picked.dataset.note);
    }

    /** Replay the robot's jump by restarting its CSS animation. */
    jump() {
        const robot = this.el.querySelector(".o_arh_report .arh-scene g[class]:has(.arh-bot)");
        if (!robot) {
            return;
        }
        this.setAttr(robot, "class", "arh-ready");
        robot.getBoundingClientRect();
        this.setAttr(robot, "class", "arh-cross");
    }

    greet(run) {
        const input = this.el.querySelector(".o_arh_greet_name");
        const output = this.el.querySelector(".o_arh_greet");
        const greeting = `سلام ${input.value.trim() || "…"}! خوش آمدی`;
        this.setText(output, greeting);
        if (!run) {
            return;
        }
        this.setAttr(output, "data-pop", "false");
        output.getBoundingClientRect();
        this.setAttr(output, "data-pop", "true");
        this.setText(output.parentElement.querySelector('[role="status"]'), greeting);
        this.confetti(output.parentElement);
    }

    confetti(parent) {
        this.burst?.remove();
        if (reducedMotion()) {
            return;
        }
        const burst = document.createElement("span");
        burst.className = "o_arh_confetti";
        burst.setAttribute("aria-hidden", "true");
        for (let i = 0; i < 18; i++) {
            const piece = document.createElement("i");
            piece.style.setProperty("--a", `${i * 20}deg`);
            piece.style.setProperty("--r", `${80 + (i % 3) * 40}px`);
            piece.style.setProperty("--c", BURST[i % 3]);
            burst.appendChild(piece);
        }
        parent.appendChild(burst);
        this.burst = burst;
        this.registerCleanup(() => burst.remove());
    }

    toggleSkill(button) {
        const on = button.getAttribute("aria-pressed") !== "true";
        this.setAttr(button, "aria-pressed", String(on));
        const picked = [...this.el.querySelectorAll('.o_arh_cv_chips [aria-pressed="true"]')];
        const skills = new Set(picked.map((chip) => chip.dataset.skill));
        const courses = new Set(picked.map((chip) => chip.dataset.course));
        for (const item of this.el.querySelectorAll(".o_arh_cv li[data-skill]")) {
            this.setHidden(item, !skills.has(item.dataset.skill));
        }
        for (const link of this.el.querySelectorAll(".o_arh_cv_courses [data-course]")) {
            this.setHidden(link, !courses.has(link.dataset.course));
        }
        this.setHidden(this.el.querySelector(".o_arh_cv_empty"), skills.size > 0);
        this.setHidden(this.el.querySelector(".o_arh_cv_courses"), skills.size === 0);
    }

    /** The floating badges drift with the pointer, eased every frame. */
    followPointer() {
        if (reducedMotion() || !window.matchMedia("(pointer: fine)").matches) {
            return;
        }
        const to = { x: 0, y: 0, mx: 0, my: 0 };
        const now = { ...to };
        let frame = 0;
        const tick = () => {
            let moving = false;
            for (const key of Object.keys(to)) {
                now[key] += (to[key] - now[key]) * 0.09;
                moving ||= Math.abs(to[key] - now[key]) > 0.002;
            }
            this.setVar(this.el, "--px", now.x.toFixed(3));
            this.setVar(this.el, "--py", now.y.toFixed(3));
            this.setVar(this.el, "--mx", `${now.mx.toFixed(1)}px`);
            this.setVar(this.el, "--my", `${now.my.toFixed(1)}px`);
            frame = moving ? requestAnimationFrame(tick) : 0;
        };
        const run = () => {
            frame ||= requestAnimationFrame(tick);
        };
        this.addListener(this.el, "pointermove", (ev) => {
            const box = this.el.getBoundingClientRect();
            to.mx = ev.clientX - box.left;
            to.my = ev.clientY - box.top;
            to.x = to.mx / box.width - 0.5;
            to.y = to.my / box.height - 0.5;
            run();
        });
        this.addListener(this.el, "pointerleave", () => {
            to.x = 0;
            to.y = 0;
            run();
        });
        this.registerCleanup(() => cancelAnimationFrame(frame));
    }
}

registry.category("public.interactions").add("website_arahoosh.hero", ArhHero);
