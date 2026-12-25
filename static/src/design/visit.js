import { registry } from "@web/core/registry";
import { ArhInteraction, faDigits } from "@website_arahoosh/design/base";

const WEEK = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const DAY_NAMES = ["یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنج‌شنبه", "جمعه", "شنبه"];

/** Day and minutes in Tehran, whatever the visitor's own time zone is. */
function tehranNow() {
    const parts = Object.fromEntries(
        new Intl.DateTimeFormat("en-US", {
            timeZone: "Asia/Tehran",
            weekday: "short",
            hour: "2-digit",
            minute: "2-digit",
            hourCycle: "h23",
        })
            .formatToParts(new Date())
            .map((part) => [part.type, part.value])
    );
    return { day: WEEK.indexOf(parts.weekday), minutes: Number(parts.hour) * 60 + Number(parts.minute) };
}

const clock = (minutes) =>
    faDigits(`${Math.floor(minutes / 60)}${minutes % 60 ? `:${String(minutes % 60).padStart(2, "0")}` : ""}`);

/** Official holidays are not known here. */
function openLabel({ day, minutes }, days, ranges) {
    if (days.includes(day)) {
        const current = ranges.find(([from, to]) => minutes >= from && minutes < to);
        if (current) {
            return [true, `الان باز هستیم، تا ساعت ${clock(current[1])}`];
        }
        const later = ranges.find(([from]) => minutes < from);
        if (later) {
            return [false, `الان بسته‌ایم؛ امروز ساعت ${clock(later[0])} باز می‌کنیم`];
        }
    }
    for (let ahead = 1; ahead <= 7; ahead++) {
        const next = (day + ahead) % 7;
        if (days.includes(next)) {
            const when = ahead === 1 ? "فردا" : DAY_NAMES[next];
            return [false, `الان بسته‌ایم؛ ${when} ساعت ${clock(ranges[0][0])} باز می‌کنیم`];
        }
    }
    return [false, "الان بسته‌ایم"];
}

/**
 * "Open now" badge. The days and hours come from data attributes on the badge
 * (data-days="6,0,1,2,3", data-ranges="540-720,960-1080"; Sunday is 0).
 */
export class ArhOpenBadge extends ArhInteraction {
    static selector = ".o_arh_open[data-days]";

    start() {
        const days = this.el.dataset.days.split(",").map(Number);
        const ranges = (this.el.dataset.ranges || "")
            .split(",")
            .map((range) => range.split("-").map(Number))
            .filter((range) => range.length === 2);
        const label = [...this.el.childNodes].reverse().find((node) => node.nodeType === Node.TEXT_NODE);
        if (!label || !ranges.length) {
            return;
        }
        const update = () => {
            const [open, text] = openLabel(tehranNow(), days, ranges);
            this.setAttr(this.el, "data-open", String(open));
            this.setText(label, text);
            this.waitForTimeout(update, 60000);
        };
        update();
    }
}

export class ArhCopyAddress extends ArhInteraction {
    static selector = ".o_arh_copy[data-copy]";

    start() {
        const label = this.el.querySelector("span");
        const original = label?.textContent;
        this.addListener(this.el, "click", async () => {
            const address = this.el.dataset.copy;
            try {
                await navigator.clipboard.writeText(address);
            } catch {
                window.prompt("نشانی را کپی کنید:", address);
                return;
            }
            this.setText(label, "نشانی کپی شد");
            this.waitForTimeout(() => this.setText(label, original), 2000);
        });
    }
}

registry.category("public.interactions").add("website_arahoosh.open_badge", ArhOpenBadge);
registry.category("public.interactions").add("website_arahoosh.copy_address", ArhCopyAddress);
