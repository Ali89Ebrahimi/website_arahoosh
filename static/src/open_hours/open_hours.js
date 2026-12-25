import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";

// Opening hours in Iran time: list of [opens, closes] shifts per weekday,
// empty when closed. Morning 9-12 and afternoon 16-18, Saturday to Wednesday.
const SHIFTS = [
    [9, 12],
    [16, 18],
];
const OPENING_HOURS = {
    Sat: SHIFTS,
    Sun: SHIFTS,
    Mon: SHIFTS,
    Tue: SHIFTS,
    Wed: SHIFTS,
    Thu: [],
    Fri: [],
};

function isOpenNow() {
    const parts = new Intl.DateTimeFormat("en-US", {
        timeZone: "Asia/Tehran",
        weekday: "short",
        hour: "numeric",
        minute: "numeric",
        hour12: false,
    }).formatToParts(new Date());
    const values = Object.fromEntries(parts.map((part) => [part.type, part.value]));
    const shifts = OPENING_HOURS[values.weekday] || [];
    const now = (Number(values.hour) % 24) + Number(values.minute) / 60;
    return shifts.some(([opens, closes]) => now >= opens && now < closes);
}

/**
 * "Open now" badge, computed in the visitor's browser against Tehran time.
 */
export class OpenHours extends Interaction {
    static selector = ".o_arh_root .o_arh_open-now";

    start() {
        const open = isOpenNow();
        const text = open ? this.el.dataset.openText : this.el.dataset.closedText;
        if (text) {
            this.el.textContent = text;
        }
        this.el.classList.toggle("o_arh_closed", !open);
    }
}

registry.category("public.interactions").add("website_arahoosh.open_hours", OpenHours);
