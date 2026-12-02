import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";

const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
const ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩";

function normalizePhone(value) {
    return (value || "")
        .replace(/[۰-۹]/g, (digit) => String(PERSIAN_DIGITS.indexOf(digit)))
        .replace(/[٠-٩]/g, (digit) => String(ARABIC_DIGITS.indexOf(digit)))
        .replace(/\D/g, "")
        .replace(/^98(?=9\d{9}$)/, "0");
}

/**
 * Chat-style contact form: validates in the browser, sends the answers to
 * /arahoosh/lead (which creates a CRM lead) and shows the success state.
 * Without JavaScript the form still posts to /arahoosh/lead/submit.
 */
export class LeadForm extends Interaction {
    static selector = ".o_arh_lead_form";
    dynamicContent = {
        _root: { "t-on-submit": (ev) => this.onSubmit(ev) },
        "input[name='phone']": { "t-on-input": () => this.showError("") },
    };

    start() {
        const params = new URLSearchParams(window.location.search);
        this.check("who", params.get("who"));
        this.check("course", params.get("course"));
        const error = params.get("error");
        if (error) {
            this.showError(this.messageFor(error));
        }
    }

    check(name, value) {
        if (!value) {
            return;
        }
        for (const input of this.el.querySelectorAll(`input[name='${name}']`)) {
            if (input.value === value) {
                input.checked = true;
            }
        }
    }

    messageFor(code) {
        const messages = {
            name: this.el.dataset.errorName,
            phone: this.el.dataset.errorPhone,
        };
        return messages[code] || this.el.dataset.errorGeneric || "";
    }

    showError(message) {
        const box = this.el.querySelector(".o_arh_form_error");
        if (box) {
            box.textContent = message;
            box.hidden = !message;
        }
    }

    async onSubmit(ev) {
        ev.preventDefault();
        if (this.el.classList.contains("o_arh_sending")) {
            return;
        }
        const data = new FormData(this.el);
        const name = (data.get("name") || "").trim();
        const phone = normalizePhone(data.get("phone"));
        if (!name) {
            this.showError(this.messageFor("name"));
            this.el.querySelector("input[name='name']")?.focus();
            return;
        }
        if (!/^09\d{9}$/.test(phone)) {
            this.showError(this.messageFor("phone"));
            this.el.querySelector("input[name='phone']")?.focus();
            return;
        }
        this.showError("");
        this.el.classList.add("o_arh_sending");
        let result;
        try {
            result = await this.waitFor(
                rpc("/arahoosh/lead", {
                    name,
                    phone,
                    who: data.get("who") || "",
                    courses: data.getAll("course"),
                    mode: data.get("mode") || "",
                    time: data.get("time") || "",
                    message: data.get("message") || "",
                    website_hp: data.get("website_hp") || "",
                })
            );
        } catch {
            result = { ok: false, error: "server" };
        }
        this.el.classList.remove("o_arh_sending");
        if (!result?.ok) {
            this.showError(this.messageFor(result?.error));
            return;
        }
        const nameSlot = this.el.querySelector(".o_arh_done-name");
        if (nameSlot) {
            nameSlot.textContent = name || this.el.dataset.fallbackName || "";
        }
        this.el.classList.add("o_arh_sent");
        this.el.scrollIntoView({ behavior: "smooth", block: "center" });
    }
}

registry.category("public.interactions").add("website_arahoosh.lead_form", LeadForm);
