"""build.py — assembles the redesigned Persian cybersecurity roadmap."""

from __future__ import annotations

import pymupdf

from engine import *  # noqa: F401,F403
import engine as E
import content as C
import pages as P
from pages import phase_strip

TOTAL = 22


# --------------------------------------------------------------------------- #
# helpers shared by pages
# --------------------------------------------------------------------------- #
def stat_tile(page, rect, value, label, color=CYAN_L, sub=None):
    rrect(page, rect, r=9, fill="#0F2340", stroke="#1D3A5C", width=0.7, fill_opacity=0.72)
    line(page, rect.x1 - 13, rect.y0 + 22, value, size=24, color=color, w="bl")
    line(page, rect.x1 - 13, rect.y0 + 47, label, size=8.4, color="#9FB2C8", w="m")
    if sub:
        line(page, rect.x1 - 13, rect.y0 + 60, sub, size=6.9, color="#63799A", w="mono")


def page_cover(doc):
    page = doc.new_page(width=PW, height=PH)
    E.dark_bg(page, glows=[(0.88, 0.06, 0.5, hex_rgb("#0B7C93"), 0.5),
                           (0.12, 0.52, 0.62, hex_rgb("#123A72"), 0.3),
                           (0.5, 1.02, 0.55, hex_rgb("#0F5F6B"), 0.22)], grid=True)

    # top row
    line(page, X_R, 58, "ویرایش دوم · بازطراحی‌شده", size=8.2, color="#A9BDD2", w="m")
    line(page, X_L + 2, 58, "C\u00a0Y\u00a0B\u00a0E\u00a0R\u00a0S\u00a0E\u00a0C\u00a0U\u00a0R\u00a0I\u00a0T\u00a0Y"
         "\u00a0\u00a0R\u00a0O\u00a0A\u00a0D\u00a0M\u00a0A\u00a0P",
         size=7.2, color="#5E7FA0", w="mono", align="left", rtl=False)
    hline(page, X_L, X_R, 74, "#1D3A5C", 0.7)

    # emblem: phase wheel + shield, top-left
    cx, cy = 128, 200
    for r, op in ((110, 0.13), (87, 0.18), (64, 0.24)):
        arc(page, cx, cy, r, 116, 322, CYAN_L, 0.8, op)
    # five phase segments on the outer ring
    total_deg = 206.0
    gap = 4.0
    seg = (total_deg - 4 * gap) / 5
    a = 116.0
    for i in range(5):
        arc(page, cx, cy, 110, a, a + seg, PHASE_COLOR[i + 1], 2.6, 0.8)
        a += seg + gap
    for ang, rr, c in ((-38, 87, CYAN_L), (16, 64, "#5FD7E6"), (60, 87, CYAN_L)):
        aa = math.radians(ang)
        dot(page, cx + rr * math.cos(aa), cy + rr * math.sin(aa), 2.1, c, 0.8)
    icon(page, "shield", cx, cy - 1, 42, "#8FE7F1", 1.3, 0.95)
    icon(page, "lock", cx, cy + 3, 13, "#8FE7F1", 1.0, 0.9)

    # title
    line(page, X_R, 300, "از صفر تا آمادگی شغلی · ۱۲ ماه · ۵ مرحله", size=9.4, color="#6FD3E2", w="m")
    y = 342
    for t_ in ("نقشهٔ راه جامع", "ورود به امنیت سایبری"):
        line(page, X_R, y, t_, size=33, color=WHITE, w="bl")
        y += 52
    rrect(page, pymupdf.Rect(X_R - 74, y - 8, X_R, y - 4), r=2, fill=CYAN_L, stroke=None)
    y += 26
    deck = ("راهنمای مرحله‌به‌مرحله برای کسی که از سطح کاملاً مبتدی شروع می‌کند و می‌خواهد در ۱۲ ماه "
            "به سطحی قابل‌رقابت برای موقعیت‌های کارآموزی و <b>Junior</b> برسد — با تمرین عملی، "
            "پروژهٔ واقعی و مستندسازی از همان هفتهٔ اول.")
    E.block(page, X_R, y, 386, deck, size=9.8, color="#9DB1C7", lh=1.95)

    phase_strip(page, 590)

    # stats
    tw = (CW - 3 * 9) / 4
    stats = [("۱۲", "ماه برنامه", "MONTHS"), ("۵", "مرحله", "PHASES"),
             ("۳", "مسیر تخصصی", "TRACKS"), ("۱۳", "معیار آمادگی", "CHECKS")]
    for i, (v, l, s) in enumerate(stats):
        x1 = X_R - i * (tw + 9)
        stat_tile(page, pymupdf.Rect(x1 - tw, 632, x1, 712), v, l, sub=s)

    # footer
    hline(page, X_L, X_R, 752, "#1D3A5C", 0.7)
    E.put(page, pymupdf.Rect(X_R - 430, 762, X_R, 792),
          "این برنامه تضمین استخدام نیست؛ زمان‌بندی را بر اساس پیشرفت واقعی خودت تنظیم کن. "
          "همهٔ تمرین‌ها فقط در آزمایشگاه شخصی یا با مجوز صریح.", size=7.2, color="#6D829C", lh=1.75)
    line(page, X_L + 2, 776, "شروع از صفحهٔ ۰۳", size=8.0, color="#7FE3EE", w="m", align="left")
    return page


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
OUTLINE = [
    (1, "جلد", 1),
    (1, "پیش از شروع: راهنمای استفاده و فهرست", 2),
    (1, "بخش اول — نمای کلی و برنامه", 3),
    (2, "نمای کلی: پنج مرحله", 3),
    (2, "تایم‌لاین دوازده‌ماهه", 5),
    (2, "برنامهٔ مطالعهٔ روزانه و هفتگی", 6),
    (1, "بخش دوم — مراحل اجرایی", 7),
    (2, "مرحلهٔ ۱ — مبانی رایانه، شبکه و لینوکس", 8),
    (2, "مرحلهٔ ۲ — ویندوز، Active Directory، پایتون", 9),
    (2, "مرحلهٔ ۳ — ابزارها، تیم آبی و SOC", 10),
    (2, "آزمایشگاه شخصی: معماری و قواعد", 11),
    (1, "بخش سوم — انتخاب تخصص", 12),
    (2, "مقایسهٔ سه مسیر و نمونه‌گیری", 12),
    (2, "مسیر تیم آبی (Blue Team / SOC)", 13),
    (2, "مسیر تیم سرخ (Red Team / Pentest)", 14),
    (2, "مسیر امنیت نرم‌افزار (AppSec)", 15),
    (1, "بخش چهارم — پروژه، منابع و آمادگی", 16),
    (2, "مرحلهٔ ۵ — پروژه و آمادگی شغلی", 16),
    (2, "چهار پروژهٔ پورتفولیو", 17),
    (2, "منابع یادگیری", 18),
    (2, "چک‌لیست آمادگی استخدام", 19),
    (2, "بعد از سال اول", 20),
    (2, "واژه‌نامه و مرز قانونی", 21),
    (1, "پایان: از امروز شروع کن", 22),
]


def add_meta(doc):
    doc.set_metadata({
        "title": "نقشهٔ راه امنیت سایبری — از صفر تا آمادگی شغلی (ویرایش دوم)",
        "author": "بازطراحی و ویرایش محتوا",
        "subject": "نقشهٔ راه دوازده‌ماههٔ ورود به امنیت سایبری؛ فارسی، راست‌چین",
        "keywords": "امنیت سایبری، نقشه راه، SOC، Blue Team, Red Team, AppSec, "
                    "cybersecurity roadmap, Persian",
        "creator": "roadmap/build.py (PyMuPDF + HarfBuzz)",
        "producer": "PyMuPDF",
    })
    doc.set_language("fa-IR")
    doc.set_toc(OUTLINE)


def main():
    doc = pymupdf.open()
    page_cover(doc)
    P.page_start(doc)
    P.page_overview_1(doc)
    P.page_overview_2(doc)
    P.page_timeline(doc)
    P.page_study(doc)
    P.page_divider(doc)
    P.page_phase1(doc)
    P.page_phase2(doc)
    P.page_phase3(doc)
    P.page_lab(doc)
    P.page_specialise(doc)
    for i, tr in enumerate(C.TRACKS):
        P.page_track(doc, tr, 13 + i)
    P.page_phase5(doc)
    P.page_projects(doc)
    P.page_resources(doc)
    P.page_checklist(doc)
    P.page_after(doc)
    P.page_glossary(doc)
    P.page_closing(doc)
    out = "../cybersecurity-roadmap-v2.pdf"
    add_meta(doc)
    doc.subset_fonts()
    doc.save(out, garbage=4, deflate=True, clean=True)
    doc.close()

    # MuPDF guesses wrong /ToUnicode entries for the GSUB-only Persian glyphs;
    # rewrite the text layer so the PDF stays searchable and copyable.
    import fix_tounicode
    fix_tounicode.repair(out)

    final = pymupdf.open(out)
    print("saved", out, final.page_count, "pages", fix_tounicode.audit(out))
    for i, p in enumerate(final):
        p.get_pixmap(dpi=110).save(f"/tmp/prev/p{i+1:02d}.png")


if __name__ == "__main__":
    import os
    os.makedirs("/tmp/prev", exist_ok=True)
    main()
