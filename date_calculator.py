#!/usr/bin/env python3
"""
Date Calculator — Linux desktop app (GTK4)
Calculates the difference between two dates, showing:
  - Years, months, and days breakdown
  - Total number of days
Supports dates from 1 Jan 1800 to today.
"""

import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk
from datetime import date, timedelta
import calendar


# ── Date arithmetic ───────────────────────────────────────────────────────────

def days_between(d1: date, d2: date) -> int:
    """Return absolute number of days between two dates."""
    return abs((d2 - d1).days)


def ymd_between(d1: date, d2: date) -> tuple[int, int, int]:
    """
    Return (years, months, days) between two dates.
    Always returns a non-negative breakdown with the earlier date first.
    """
    start, end = (d1, d2) if d1 <= d2 else (d2, d1)

    years = end.year - start.year
    months = end.month - start.month
    days = end.day - start.day

    if days < 0:
        months -= 1
        # days in the previous month relative to end
        prev_month = end.month - 1 if end.month > 1 else 12
        prev_year  = end.year if end.month > 1 else end.year - 1
        days += calendar.monthrange(prev_year, prev_month)[1]

    if months < 0:
        years -= 1
        months += 12

    return years, months, days


# ── GTK4 Application ──────────────────────────────────────────────────────────

CSS = b"""
window {
    background-color: #f6f5f4;
}
.title-label {
    font-size: 20px;
    font-weight: bold;
    color: #3d3846;
}
.section-label {
    font-size: 12px;
    font-weight: bold;
    color: #77767b;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.result-box {
    background-color: white;
    border-radius: 12px;
    border: 1px solid #deddda;
    padding: 16px;
}
.result-main {
    font-size: 28px;
    font-weight: bold;
    color: #1c71d8;
}
.result-sub {
    font-size: 15px;
    color: #5e5c64;
}
.result-total {
    font-size: 13px;
    color: #9a9996;
}
.calc-button {
    font-size: 14px;
    font-weight: bold;
    padding: 10px 32px;
    border-radius: 8px;
}
.swap-button {
    color: #3584e4;
}
spinbutton {
    min-width: 70px;
}
"""

class DateEntry(Gtk.Box):
    """A compact date entry widget: day / month / year spinners."""

    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun",
              "Jul","Aug","Sep","Oct","Nov","Dec"]

    def __init__(self, label_text: str, initial: date):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6)

        lbl = Gtk.Label(label=label_text, xalign=0)
        lbl.add_css_class("section-label")
        self.append(lbl)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.append(row)

        # Day
        self._day = Gtk.SpinButton()
        self._day.set_range(1, 31)
        self._day.set_increments(1, 7)
        self._day.set_value(initial.day)
        self._day.set_tooltip_text("Day")
        row.append(self._day)

        row.append(Gtk.Label(label="/"))

        # Month (DropDown)
        self._month = Gtk.DropDown.new_from_strings(self.MONTHS)
        self._month.set_selected(initial.month - 1)
        self._month.set_tooltip_text("Month")
        row.append(self._month)

        row.append(Gtk.Label(label="/"))

        # Year
        self._year = Gtk.SpinButton()
        self._year.set_range(1800, 2100)
        self._year.set_increments(1, 10)
        self._year.set_value(initial.year)
        self._year.set_tooltip_text("Year (1800–2100)")
        row.append(self._year)

        # Clamp day when month/year changes
        self._month.connect("notify::selected", self._clamp_day)
        self._year.connect("value-changed",     self._clamp_day)

    def _clamp_day(self, *_):
        month = self._month.get_selected() + 1
        year  = int(self._year.get_value())
        max_day = calendar.monthrange(year, month)[1]
        self._day.set_range(1, max_day)
        if self._day.get_value() > max_day:
            self._day.set_value(max_day)

    def get_date(self) -> date:
        day   = int(self._day.get_value())
        month = self._month.get_selected() + 1
        year  = int(self._year.get_value())
        return date(year, month, day)

    def set_date(self, d: date):
        self._year.set_value(d.year)
        self._month.set_selected(d.month - 1)
        self._day.set_value(d.day)


class DateCalculatorWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Date Calculator")
        self.set_default_size(420, -1)
        self.set_resizable(False)

        today = date.today()
        last_year = date(today.year - 1, today.month, today.day)

        # ── Root layout ──────────────────────────────────────────────────────
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        root.set_margin_top(24)
        root.set_margin_bottom(24)
        root.set_margin_start(24)
        root.set_margin_end(24)
        self.set_child(root)

        # Title
        title = Gtk.Label(label="Date Calculator")
        title.add_css_class("title-label")
        title.set_xalign(0)
        root.append(title)

        # Date entries
        self._start = DateEntry("Start date", last_year)
        self._end   = DateEntry("End date",   today)
        root.append(self._start)

        # Swap button
        swap_btn = Gtk.Button(label="⇅  Swap dates")
        swap_btn.add_css_class("swap-button")
        swap_btn.add_css_class("flat")
        swap_btn.set_halign(Gtk.Align.CENTER)
        swap_btn.connect("clicked", self._on_swap)
        root.append(swap_btn)

        root.append(self._end)

        # Separator
        root.append(Gtk.Separator())

        # Calculate button
        calc_btn = Gtk.Button(label="Calculate")
        calc_btn.add_css_class("suggested-action")
        calc_btn.add_css_class("calc-button")
        calc_btn.set_halign(Gtk.Align.CENTER)
        calc_btn.connect("clicked", self._on_calculate)
        root.append(calc_btn)

        # Result area (hidden until first calculation)
        self._result_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self._result_box.add_css_class("result-box")
        self._result_box.set_visible(False)
        root.append(self._result_box)

        self._lbl_main  = Gtk.Label()
        self._lbl_main.add_css_class("result-main")
        self._lbl_main.set_wrap(True)
        self._result_box.append(self._lbl_main)

        self._lbl_sub   = Gtk.Label()
        self._lbl_sub.add_css_class("result-sub")
        self._result_box.append(self._lbl_sub)

        self._lbl_total = Gtk.Label()
        self._lbl_total.add_css_class("result-total")
        self._result_box.append(self._lbl_total)

        # Today shortcut buttons
        today_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        today_row.set_halign(Gtk.Align.CENTER)
        root.append(today_row)

        btn_today_start = Gtk.Button(label="Set start → today")
        btn_today_start.add_css_class("flat")
        btn_today_start.connect("clicked", lambda _: self._start.set_date(date.today()))
        today_row.append(btn_today_start)

        btn_today_end = Gtk.Button(label="Set end → today")
        btn_today_end.add_css_class("flat")
        btn_today_end.connect("clicked", lambda _: self._end.set_date(date.today()))
        today_row.append(btn_today_end)

    def _on_swap(self, _):
        s, e = self._start.get_date(), self._end.get_date()
        self._start.set_date(e)
        self._end.set_date(s)

    def _on_calculate(self, _):
        try:
            d1 = self._start.get_date()
            d2 = self._end.get_date()
        except ValueError as exc:
            self._show_error(str(exc))
            return

        years, months, days = ymd_between(d1, d2)
        total = days_between(d1, d2)

        # Direction label
        if d1 < d2:
            direction = f"{d1.strftime('%d %b %Y')}  →  {d2.strftime('%d %b %Y')}"
        elif d1 > d2:
            direction = f"{d2.strftime('%d %b %Y')}  →  {d1.strftime('%d %b %Y')}"
        else:
            direction = "Same date"

        # Build main breakdown string
        parts = []
        if years:  parts.append(f"{years} year{'s' if years != 1 else ''}")
        if months: parts.append(f"{months} month{'s' if months != 1 else ''}")
        if days:   parts.append(f"{days} day{'s' if days != 1 else ''}")
        main_text = ",  ".join(parts) if parts else "0 days"

        self._lbl_main.set_text(main_text)
        self._lbl_sub.set_text(direction)
        self._lbl_total.set_text(f"Total: {total:,} day{'s' if total != 1 else ''}")
        self._result_box.set_visible(True)

    def _show_error(self, msg: str):
        self._lbl_main.set_text("Invalid date")
        self._lbl_sub.set_text(msg)
        self._lbl_total.set_text("")
        self._result_box.set_visible(True)


class DateCalculatorApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="io.github.uer9create.DateCalculator")

    def do_activate(self):
        win = DateCalculatorWindow(self)
        win.present()

    def do_startup(self):
        Gtk.Application.do_startup(self)
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )


if __name__ == "__main__":
    import sys
    app = DateCalculatorApp()
    sys.exit(app.run(sys.argv))
