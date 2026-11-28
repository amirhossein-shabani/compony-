"""pages.py — one function per page of the document."""

from __future__ import annotations

import math

import pymupdf

import content as C
import engine as E
from engine import (
    CW, ML, MR, MT, MB, PW, PH, X_L, X_R,
    WHITE, TEXT, HEAD, MUTED, FAINT, LINE, LINE_2, SURF, SURF_2,
    CYAN, CYAN_L, MINT, SKY, INDIGO, VIOLET, AMBER, ROSE, INK,
    PHASE_COLOR, PHASE_TINT, TRACK_COLOR, to_fa,
    arc, block, bullets, card, chip, chips, dot, footer, header, height_of,
    hline, icon, line, poly, put, ring, rrect, title_block, vline, width_of,
)

# --------------------------------------------------------------------------- #
# shared components
# --------------------------------------------------------------------------- #
def phase_strip(page, y, size_scale=1.0):
    """Five RTL nodes, months under each, hairline connector behind."""
    labels = ["مبانی", "ویندوز و پایتون", "ابزار و SOC", "تخصص", "شغل"]
    spans = ["ماه ۱ و ۲", "ماه ۳ و ۴", "ماه ۵ و ۶", "ماه ۷ تا ۹", "ماه ۱۰ تا ۱۲"]
    n = 5
    seg = CW / n
    centers = [X_R - seg * (i + 0.5) for i in range(n)]
    hline(page, X_R - seg * 4.55, X_R - seg * 0.45, y, "#2A4568", 0.9)
    for i, cx in enumerate(centers):
        col = PHASE_COLOR[i + 1]
        dot(page, cx, y, 9.5, "#0A1524")
        ring(page, cx, y, 8.0, col, 1.4)
        dot(page, cx, y, 3.4, col)
        line(page, cx, y - 20, labels[i], size=8.6, color="#C7D6E6", w="m", align="center")
        line(page, cx, y + 19, spans[i], size=7.0, color="#6E86A4", w="mono", align="center")


# --------------------------------------------------------------------------- #
# 01 — cover
# --------------------------------------------------------------------------- #
def light_page(doc, eyebrow, title, deck=None, num=3, total=22, accent=CYAN, tint=None):
    page = doc.new_page(width=PW, height=PH)
    E.light_bg(page, tint=tint)
    header(page, eyebrow)
    y = title_block(page, title, deck, accent=accent, y=70)
    footer(page, num, total)
    return page, y


def label(page, x_right, y, text, *, color=CYAN, size=7.0, w="mono", opacity=1):
    """Small all-caps-ish section label with a leading tick."""
    rrect(page, pymupdf.Rect(x_right - 3, y - 2.2, x_right, y + 3.4), r=1,
          fill=color, stroke=None, fill_opacity=opacity)
    line(page, x_right - 8, y, text, size=size, color=color, w=w)


def kv_row(page, x_right, y, width, k, v, *, k_color=MUTED, v_color=TEXT, size=8.6,
           k_w=86, gap=8):
    line(page, x_right, y, k, size=size, color=k_color, w="m")
    h = height_of(v, width - k_w - gap, size=size, lh=1.8, color=v_color)
    put(page, pymupdf.Rect(x_right - width, y - 0.62 * size,
                           x_right - k_w - gap, y - 0.62 * size + h + 2),
        v, size=size, color=v_color, lh=1.8)
    return max(h + 2, size * 1.9)


def check_item(page, x_right, y, width, text, *, size=8.8, box=9, color=CYAN,
               opacity=1, bold_prefix=None):
    """Checkbox + text; returns the height used."""
    tw = width - box - 7
    h = height_of(text, tw, size=size, lh=1.75)
    rrect(page, pymupdf.Rect(x_right - box, y + 1.4, x_right, y + 1.4 + box), r=2.4,
          fill=WHITE, stroke=color, width=0.9, stroke_opacity=opacity)
    put(page, pymupdf.Rect(x_right - tw, y, x_right - box - 7, y + h + 1), text,
        size=size, color=TEXT, lh=1.75)
    return h + 2


def num_step(page, cx, cy, n, color, size=8.4, r=8.6, filled=True):
    if filled:
        dot(page, cx, cy, r, color)
        line(page, cx, cy, to_fa(n), size=size, color=WHITE, w="sb", align="center")
    else:
        ring(page, cx, cy, r, color, 1.0)
        line(page, cx, cy, to_fa(n), size=size, color=color, w="sb", align="center")


# --------------------------------------------------------------------------- #
# 02 — before you start
# --------------------------------------------------------------------------- #
def page_start(doc):
    page, y = light_page(doc, "۰۲ · پیش از شروع", "پیش از شروع",
                         "این نقشه یک «برنامهٔ مطالعه» نیست؛ یک مسیر خروجی‌محور است. "
                         "هر مرحله با یک چیز ساخته‌شده تمام می‌شود، نه با تماشای یک دوره.",
                         num=2, accent=CYAN)

    # left column: rules card (dark)
    lx1, lx0 = 246.0, X_L
    ry0 = y + 4
    rules = [
        ("قدم‌به‌قدم", "مرحله‌ها را به ترتیب برو؛ ترتیب، خودش بخشی از آموزش است."),
        ("خروجی‌محور", "تا خروجی مرحله ساخته نشده، وارد مرحلهٔ بعد نشو."),
        ("زمان‌بندی شخصی", "اگر مرحله‌ای طول کشید، برنامه را با واقعیت خودت تنظیم کن."),
        ("مرز قانونی", "هر تمرین فقط در آزمایشگاه شخصی یا با مجوز کتبی."),
    ]
    h_card = 246
    rrect(page, pymupdf.Rect(lx0, ry0, lx1, ry0 + h_card), r=12, fill=INK, stroke=None)
    put(page, pymupdf.Rect(lx0 + 14, ry0 + 14, lx1 - 14, ry0 + 40),
        "قواعد ثابت مسیر", size=10.5, color=WHITE, lh=1.5, w="b")
    yy = ry0 + 46
    for t, d in rules:
        icon(page, "check", lx1 - 20, yy + 5, 8, CYAN_L, 1.2, 0.95)
        line(page, lx1 - 32, yy + 5, t, size=8.8, color="#DDE8F3", w="sb")
        yy = block(page, lx1 - 14, yy + 16, lx1 - lx0 - 34, d, size=7.9,
                   color="#8CA3BC", lh=1.7) + 9

    y2 = ry0 + h_card + 16
    # who is it for
    rrect(page, pymupdf.Rect(lx0, y2, lx1, y2 + 118), r=12, fill=SURF, stroke=LINE, width=0.7)
    put(page, pymupdf.Rect(lx0 + 14, y2 + 12, lx1 - 14, y2 + 34), "این نقشه برای کیست؟",
        size=9.6, color=HEAD, lh=1.5, w="sb")
    block(page, lx1 - 14, y2 + 40, lx1 - lx0 - 28,
          "برای کسی که از صفر شروع می‌کند، وقت محدودی دارد و می‌خواهد بداند هر ماه "
          "دقیقاً چه چیزی باید بسازد. اگر تجربهٔ قبلی داری، مرحله‌های ۱ و ۲ را سریع‌تر رد کن "
          "— اما رد نکن.", size=8.2, color=MUTED, lh=1.85)

    # right column: TOC
    tx1, tx0 = X_R, 262.0
    line(page, tx1, y + 6, "فهرست مطالب", size=10.5, color=HEAD, w="b")
    hline(page, tx0, tx1, y + 16, LINE_2, 0.7)
    yy = y + 30
    for i, (t, p) in enumerate(C.TOC):
        if i % 2 == 0 and i > 0:
            hline(page, tx0, tx1, yy - 8, "#EFF3F9", 0.6)
        line(page, tx1, yy, t, size=8.3, color=TEXT, w="m")
        tw = width_of(t, 8.3, "m")
        hline(page, tx0 + 26, tx1 - tw - 6, yy + 2, "#DCE4EF", 0.8, 0.9, dashes="[0.8 2.6] 0")
        rrect(page, pymupdf.Rect(tx0, yy - 6.4, tx0 + 18, yy + 6.4), r=4,
              fill=SURF_2, stroke=None)
        line(page, tx0 + 9, yy, to_fa(p), size=7.4, color=MUTED, w="m", align="center")
        yy += 18.2

    # three steps to start
    sy = 590
    line(page, X_R, sy, "سه قدم برای شروع", size=10.2, color=HEAD, w="b")
    sy += 14
    w = (CW - 2 * 10) / 3
    steps = [("همین امروز", "یک مرحله را انتخاب کن و ۳۰ دقیقه روی آن وقت بگذار."),
             ("همین هفته", "یک ساعت ثابت روزانه در تقویم بگذار و اولین یادداشت را بنویس."),
             ("همین ماه", "اولین پروژهٔ کوچک را بساز و مستند کن.")]
    for i, (t, d) in enumerate(steps):
        x1 = X_R - i * (w + 10)
        r = pymupdf.Rect(x1 - w, sy, x1, sy + 66)
        rrect(page, r, r=9, fill=SURF, stroke=None)
        num_step(page, r.x1 - 15, r.y0 + 16, i + 1, CYAN, size=7.4, r=7.6)
        line(page, r.x1 - 27, r.y0 + 16, t, size=8.6, color=HEAD, w="sb")
        block(page, r.x1 - 13, r.y0 + 30, w - 26, d, size=7.5, color=MUTED, lh=1.65)
    return page


# --------------------------------------------------------------------------- #
# 03 / 04 — overview
# --------------------------------------------------------------------------- #
def phase_card(page, rect, ph, h=None):
    col = PHASE_COLOR[ph["n"]]
    tint = PHASE_TINT[ph["n"]]
    card(page, rect, r=11)

    # badge + title
    cx, cy = rect.x1 - 30, rect.y0 + 30
    dot(page, cx, cy, 15.5, col)
    line(page, cx, cy, to_fa(ph["n"]), size=14, color=WHITE, w="b", align="center")

    tx1 = cx - 27
    line(page, tx1, rect.y0 + 22, ph["title"], size=11.2, color=HEAD, w="sb")
    sub_y = rect.y0 + 41
    line(page, tx1, sub_y, ph["latin"], size=6.4, color=col, w="mono", rtl=False)
    mw = width_of(ph["months"], 6.9, "m") + 14
    chip(page, rect.x0 + 16, sub_y, ph["months"], size=6.9, color=MUTED, fill=SURF_2,
         w="m", h=13.5, padx=7, align="left")

    hline(page, rect.x0 + 16, rect.x1 - 16, rect.y0 + 54, "#EEF2F8", 0.7)

    # two columns
    learn_x1 = tx1
    learn_w = 268
    out_x1 = learn_x1 - learn_w - 26
    out_w = out_x1 - rect.x0 - 16

    line(page, learn_x1, rect.y0 + 68, "چه یاد می‌گیری", size=7.2, color=MUTED, w="m")
    yy = rect.y0 + 86
    for it in ph["learn"][:3]:
        hh = height_of(it, learn_w - 10, size=8.0, lh=1.7)
        dot(page, learn_x1 - 3, yy + 4.4, 1.6, col)
        put(page, pymupdf.Rect(learn_x1 - learn_w, yy, learn_x1 - 11, yy + hh + 1), it,
            size=8.0, color=TEXT, lh=1.7)
        yy += hh + 3

    vline(page, out_x1 + 13, rect.y0 + 64, rect.y1 - 14, "#EEF2F8", 0.7)
    line(page, out_x1, rect.y0 + 68, "خروجی مورد انتظار", size=7.2, color=MUTED, w="m")
    yy = rect.y0 + 86
    for it in ph["output"]:
        hh = height_of(it, out_w - 10, size=7.9, lh=1.7)
        dot(page, out_x1 - 3, yy + 4.4, 1.6, col)
        put(page, pymupdf.Rect(rect.x0 + 16, yy, out_x1 - 11, yy + hh + 1), it,
            size=7.9, color=TEXT, lh=1.7)
        yy += hh + 3


def page_overview_1(doc):
    page, y = light_page(doc, "۰۳ · بخش اول · نمای کلی", "مسیر کلی: پنج مرحله، یک تصویر بزرگ",
                         "هر مرحله روی مرحلهٔ قبل بنا می‌شود و با یک «خروجی قابل نمایش» تمام می‌شود؛ "
                         "نه با صرفاً تماشای دوره. چهار پرسش هر مرحله اینجا پاسخ داده شده است.",
                         num=3)
    y += 4
    for i in range(3):
        ph = C.PHASES[i]
        phase_card(page, pymupdf.Rect(X_L, y, X_R, y + 152), ph)
        y += 166
    # note
    rrect(page, pymupdf.Rect(X_L, y + 2, X_R, y + 34), r=8, fill=SURF, stroke=LINE, width=0.6)
    icon(page, "arrow-left", X_R - 18, y + 18, 10, CYAN, 1.1)
    put(page, pymupdf.Rect(X_L + 16, y + 8, X_R - 34, y + 30),
        "دور چهارم همین مسیر در صفحهٔ بعد آمده است: مراحل ۴ و ۵ و سه اصلی که در همهٔ مراحل ثابت می‌مانند.",
        size=8.0, color=MUTED, lh=1.6)

    # golden rule
    gy = y + 44
    rrect(page, pymupdf.Rect(X_L, gy, X_R, gy + 84), r=12, fill=INK, stroke=None)
    rrect(page, pymupdf.Rect(X_R - 4, gy + 16, X_R - 2, gy + 68), r=1, fill=CYAN_L, stroke=None)
    icon(page, "target", X_R - 32, gy + 26, 11, CYAN_L, 1.15)
    line(page, X_R - 46, gy + 26, "قانون طلایی این نقشه", size=8.4, color=CYAN_L, w="sb")
    line(page, X_R - 24, gy + 47, "مرحله را با خروجی‌اش بسنج، نه با ساعت‌های تماشا.", size=11.8,
         color=WHITE, w="b")
    put(page, pymupdf.Rect(X_L + 22, gy + 56, X_R - 24, gy + 78),
        "اگر خروجی یک مرحله را نمی‌توانی بسازی، آن مرحله تمام نشده است — حتی اگر صد درصد دوره را دیده باشی.",
        size=7.9, color="#A9BDD2", lh=1.7)
    return page


def page_overview_2(doc):
    page, y = light_page(doc, "۰۴ · بخش اول · نمای کلی",
                         "عمق، انتخاب و اتصال به بازار کار",
                         "دو مرحلهٔ آخر مسیر، جایی است که مهارت به نمونه‌کار و نمونه‌کار به فرصت شغلی تبدیل می‌شود.",
                         num=4)
    y += 2
    for i in range(3, 5):
        phase_card(page, pymupdf.Rect(X_L, y, X_R, y + 152), C.PHASES[i])
        y += 166

    # principles
    line(page, X_R, y + 10, "سه اصل ثابت در تمام مراحل", size=11.0, color=HEAD, w="b")
    hline(page, X_L, X_R, y + 22, LINE_2, 0.7)
    y += 40
    w = (CW - 2 * 10) / 3
    for i, p in enumerate(C.PRINCIPLES):
        x1 = X_R - i * (w + 10)
        r = pymupdf.Rect(x1 - w, y, x1, y + 104)
        rrect(page, r, r=10, fill=WHITE, stroke=LINE, width=0.7)
        col = [SKY, INDIGO, MINT][i]
        rrect(page, pymupdf.Rect(r.x1 - 36, r.y0 + 12, r.x1 - 12, r.y0 + 36), r=7,
              fill=col, stroke=None, fill_opacity=0.12)
        icon(page, p["icon"], r.x1 - 24, r.y0 + 24, 13, col, 1.15)
        line(page, r.x1 - 44, r.y0 + 24, p["title"], size=9.6, color=HEAD, w="sb")
        block(page, r.x1 - 14, r.y0 + 48, w - 26, p["body"], size=8.0, color=MUTED, lh=1.8)

    # pull quote
    y += 118
    rrect(page, pymupdf.Rect(X_L, y, X_R, y + 96), r=12, fill=INK, stroke=None)
    rrect(page, pymupdf.Rect(X_R - 4, y + 18, X_R - 2, y + 78), r=1, fill=CYAN_L, stroke=None)
    line(page, X_R - 24, y + 26, "هدف سال اول «متخصص شدن» نیست؛", size=12.5, color=WHITE, w="b")
    line(page, X_R - 24, y + 48, "«استخدام‌شدنی شدن» است.", size=12.5, color=CYAN_L, w="b")
    put(page, pymupdf.Rect(X_L + 22, y + 64, X_R - 24, y + 88),
        "قدم‌به‌قدم و پروژه‌محور حرکت کن؛ از سال دوم به سمت Advanced و Senior برو.",
        size=8.2, color="#A9BDD2", lh=1.7)
    return page


# --------------------------------------------------------------------------- #
# 05 — timeline
# --------------------------------------------------------------------------- #
def _month_range(phase):
    return {1: (1, 2), 2: (3, 4), 3: (5, 6), 4: (7, 9), 5: (10, 12)}[phase]


def page_timeline(doc):
    page, y = light_page(doc, "۰۵ · بخش اول · تایم‌لاین",
                         "تایم‌لاین دوازده‌ماهه",
                         "ماه‌ها را از راست به چپ بخوان. هر پیکان یعنی «با خروجی مرحلهٔ قبل وارد مرحلهٔ بعد شو».",
                         num=5)

    gx0, gx1 = X_L, X_R
    lx = 112.0                      # label column width
    grid0, grid1 = gx0, gx1 - lx    # month grid
    mw = (grid1 - grid0) / 12
    top = y + 6

    # month header
    for m in range(1, 13):
        cx = grid1 - (m - 0.5) * mw
        line(page, cx, top + 4, to_fa(m), size=7.0, color=FAINT, w="m", align="center")
        vline(page, grid1 - m * mw, top + 14, top + 300, "#EDF2F8", 0.6)
    line(page, grid1, top + 4, "ماه", size=7.0, color=FAINT, w="m")
    hline(page, gx0, grid1, top + 14, LINE_2, 0.8)

    y = top + 24
    row_h = 58
    for i, tl in enumerate(C.TIMELINE):
        col = PHASE_COLOR[tl["phase"]]
        ph = C.PHASES[tl["phase"] - 1]
        if i % 2 == 0:
            rrect(page, pymupdf.Rect(gx0, y - 6, gx1, y + row_h - 10), r=7, fill="#F8FAFD",
                  stroke=None)
        # label column
        line(page, X_R, y + 2, f"مرحلهٔ {to_fa(tl['phase'])}", size=8.8, color=HEAD, w="sb")
        line(page, X_R, y + 16, ph["months"], size=7.0, color=MUTED, w="m")
        # bar
        m_start, m_end = _month_range(tl["phase"])
        bx1 = grid1 - (m_start - 1) * mw - 2.5
        bx0 = grid1 - m_end * mw + 2.5
        rrect(page, pymupdf.Rect(bx0, y - 4, bx1, y + 14), r=6, fill=col, stroke=None)
        tw = width_of(tl["short"], 7.6, "sb")
        if tw + 14 <= (bx1 - bx0):
            line(page, bx1 - 7, y + 5, tl["short"], size=7.6, color=WHITE, w="sb")
        else:
            line(page, bx0 - 6, y + 5, tl["short"], size=7.6, color=col, w="sb", align="left")
        # bullets under bar, two columns
        yy = y + 18
        bw = (grid1 - gx0) / 2 - 10
        for j, b in enumerate(tl["bullets"]):
            colx = grid1 - j * (bw + 10)
            dot(page, colx - 3, yy + 3.4, 1.4, col)
            put(page, pymupdf.Rect(colx - bw - 4, yy - 2.4, colx - 9, yy + 12), b,
                size=7.9, color=MUTED, lh=1.4)
        y += row_h

    # checkpoint cards
    y += 14
    line(page, X_R, y, "نقاط کنترل مسیر", size=10.0, color=HEAD, w="b")
    y += 12
    w = (CW - 4 * 8) / 5
    for i, (t, d) in enumerate(C.MILESTONES):
        x1 = X_R - i * (w + 8)
        col = PHASE_COLOR[i + 1]
        r = pymupdf.Rect(x1 - w, y, x1, y + 92)
        rrect(page, r, r=9, fill=PHASE_TINT[i + 1], stroke=None)
        rrect(page, pymupdf.Rect(r.x1 - 3.6, r.y0 + 10, r.x1 - 1.4, r.y1 - 10), r=1,
              fill=col, stroke=None)
        icon(page, "check", r.x1 - 15, r.y0 + 14, 8, col, 1.1)
        line(page, r.x1 - 24, r.y0 + 14, t, size=7.8, color=col, w="sb")
        block(page, r.x1 - 12, r.y0 + 28, w - 24, d, size=7.6, color=TEXT, lh=1.7)

    # footer note
    y += 104
    icon(page, "arrow-left", X_R - 16, y + 12, 11, CYAN, 1.1)
    put(page, pymupdf.Rect(X_L + 16, y + 2, X_R - 32, y + 30),
        "اگر مرحله‌ای طول کشید، برنامه را با واقعیت خودت تنظیم کن؛ لازم نیست منتظر پایان ماه باشی. "
        "خروجی هر مرحله، کلید ورود به مرحلهٔ بعد است.", size=8.2, color=MUTED, lh=1.8)
    return page


# --------------------------------------------------------------------------- #
# 06 — study plan
# --------------------------------------------------------------------------- #
def page_study(doc):
    page, y = light_page(doc, "۰۶ · بخش اول · برنامهٔ مطالعه",
                         "برنامهٔ مطالعهٔ روزانه و هفتگی",
                         "ثبات روزانه از مارتن‌های پراکنده مؤثرتر است: هر روز همین الگو را تکرار کن و "
                         "نیمی از زمان را به تمرین عملی بده.",
                         num=6)

    # stacked bar
    y += 6
    total = sum(d["minutes"] for d in C.DAILY)
    x = X_R
    bar_top, bar_h = y, 44
    for i, d in enumerate(C.DAILY):
        w = CW * d["minutes"] / total
        r = pymupdf.Rect(x - w, bar_top, x, bar_top + bar_h)
        rad = 9 if i in (0, len(C.DAILY) - 1) else 0
        rrect(page, r, r=rad, fill=d["color"], stroke=None)
        line(page, x - w / 2, bar_top + 17, f"{to_fa(d['minutes'])} دقیقه", size=11.0,
             color=WHITE, w="b", align="center")
        line(page, x - w / 2, bar_top + 32, d["title"], size=7.2, color=WHITE, w="m",
             align="center", opacity=0.92)
        x -= w
    y = bar_top + bar_h + 10
    line(page, X_R, y, "جمع: ۳ ساعت در روز · نسخهٔ سبک‌تر: ۲ ساعت", size=7.2, color=FAINT, w="m")

    # four blocks (2x2)
    y += 20
    w2 = (CW - 12) / 2
    for i, d in enumerate(C.DAILY):
        col_i, row_i = i % 2, i // 2
        x1 = X_R - col_i * (w2 + 12)
        r = pymupdf.Rect(x1 - w2, y + row_i * 84, x1, y + row_i * 84 + 76)
        rrect(page, r, r=10, fill=WHITE, stroke=LINE, width=0.7)
        dot(page, r.x1 - 15, r.y0 + 17, 4.4, d["color"])
        line(page, r.x1 - 26, r.y0 + 17, d["title"], size=9.6, color=HEAD, w="sb")
        chip(page, r.x0 + 12, r.y0 + 17, f"{to_fa(d['minutes'])} دقیقه", size=6.6,
             color=MUTED, fill=SURF_2, w="m", h=13, padx=6, align="left")
        block(page, r.x1 - 14, r.y0 + 32, w2 - 28, d["body"], size=8.0, color=MUTED, lh=1.75)

    # weekly rhythm (right) + golden rule (left)
    y += 2 * 84 + 6
    wx1 = X_R
    wx0 = X_R - 288
    line(page, wx1, y + 8, "هفتهٔ پیشنهادی", size=10.2, color=HEAD, w="b")
    y += 20
    for i, (d, t, s_) in enumerate(C.WEEK):
        r = pymupdf.Rect(wx0, y, wx1, y + 25)
        if i % 2 == 0:
            rrect(page, r, r=6, fill=SURF, stroke=None)
        line(page, wx1 - 8, y + 12.5, d, size=8.2, color=PHASE_COLOR[min(i + 1, 5)], w="sb")
        line(page, wx1 - 66, y + 12.5, t, size=8.2, color=TEXT, w="m")
        line(page, wx0 + 8, y + 12.5, s_, size=7.5, color=FAINT, w="m", align="left")
        y += 26

    gx1 = wx0 - 14
    gy0 = y - 5 * 26 - 22
    rrect(page, pymupdf.Rect(X_L, gy0, gx1, gy0 + 150), r=12, fill=INK, stroke=None)
    icon(page, "flag", gx1 - 22, gy0 + 22, 14, CYAN_L, 1.2)
    line(page, gx1 - 36, gy0 + 22, "قانون طلایی", size=9.2, color=CYAN_L, w="sb")
    block(page, gx1 - 14, gy0 + 40, gx1 - X_L - 28,
          "هر چیزی که یاد می‌گیری باید در همان روز یک «اثر» داشته باشد: یک خط یادداشت، "
          "یک اسکرین‌شات یا یک اسکریپت کوچک. اگر اثری نداشت، احتمالاً فقط دیده‌ای — "
          "یاد نگرفته‌ای.", size=8.0, color="#A9BDD2", lh=1.85)
    put(page, pymupdf.Rect(X_L + 14, gy0 + 118, gx1 - 14, gy0 + 140),
        "نسخهٔ ۲ ساعته: ۴۵ دقیقه یادگیری + ۴۵ دقیقه تمرین + ۳۰ دقیقه مرور.",
        size=7.4, color="#7E93AC", lh=1.7)

    # why practice
    y += 16
    line(page, X_R, y + 6, "چرا تمرین عملی به اندازهٔ تئوری مهم است؟", size=10.2,
         color=HEAD, w="b")
    y += 20
    w3 = (CW - 2 * 10) / 3
    for i, (t, d) in enumerate(C.WHY_PRACTICE):
        x1 = X_R - i * (w3 + 10)
        r = pymupdf.Rect(x1 - w3, y, x1, y + 92)
        rrect(page, r, r=9, fill=SURF, stroke=None)
        num_step(page, r.x1 - 16, r.y0 + 16, i + 1, [SKY, INDIGO, MINT][i], size=7.6, r=8)
        block(page, r.x1 - 30, r.y0 + 10, w3 - 46, t, size=8.4, color=HEAD, lh=1.6, w="sb")
        block(page, r.x1 - 14, r.y0 + 46, w3 - 28, d, size=7.6, color=MUTED, lh=1.65)
    return page



def section_divider(page, num, eyebrow, title, items, accent=CYAN_L):
    E.dark_bg(page, glows=[(0.86, 0.10, 0.55, E.hex_rgb("#0E7C90"), 0.42),
                           (0.08, 0.95, 0.6, E.hex_rgb("#1B2E6B"), 0.34)], grid=True)
    line(page, X_R, 96, num, size=7.2, color=accent, w="mono", rtl=False)
    line(page, X_R, 152, title, size=30, color=WHITE, w="bl")
    rrect(page, pymupdf.Rect(X_R - 64, 178, X_R, 182), r=2, fill=accent, stroke=None)
    line(page, X_R, 204, eyebrow, size=9.5, color="#8FA6BF", w="m")
    y = 300
    for i, (t, d) in enumerate(items, start=1):
        line(page, X_R - 4, y + 8, to_fa(i), size=8.0, color=accent, w="mono", rtl=False)
        line(page, X_R - 26, y + 8, t, size=12.5, color="#DCE8F4", w="sb")
        y = block(page, X_R - 26, y + 24, CW - 60, d, size=9.0, color="#7E93AC", lh=1.8) + 30
    return y


# --------------------------------------------------------------------------- #
# 07 — section divider
# --------------------------------------------------------------------------- #
def page_divider(doc, num=7, total=22):
    page = doc.new_page(width=PW, height=PH)
    items = [
        ("مرحلهٔ ۱ — مبانی رایانه، شبکه و لینوکس", "پایه‌ای که همهٔ مهارت‌های بعدی روی آن سوار می‌شود."),
        ("مرحلهٔ ۲ — ویندوز، AD، پایتون و امنیت", "زبان محیط سازمانی و اولین ابزار خودکارسازی."),
        ("مرحلهٔ ۳ — ابزارها، تیم آبی و SOC", "اولین تجربهٔ عملی شبیه کار واقعی، در آزمایشگاه خودت."),
        ("آزمایشگاه شخصی — معماری و قواعد", "جایی که تمرین‌ها انجام می‌شوند و مرز قانونی مشخص است."),
    ]
    section_divider(page, "S E C T I O N   0 2", "بخش دوم · مراحل اجرایی",
                    "از پایه تا نمونه‌کار", items, accent=CYAN_L)
    footer(page, num, total, dark=True)
    return page


# --------------------------------------------------------------------------- #
# phase detail helpers
# --------------------------------------------------------------------------- #
def phase_header(page, rect, ph):
    """Dark banner: badge, title, latin name, months and the phase goal."""
    col = PHASE_COLOR[ph["n"]]
    rrect(page, rect, r=13, fill=INK, stroke=None)
    cx, cy = rect.x1 - 42, rect.y0 + 32
    ring(page, cx, cy, 24, col, 1.5, 0.9)
    dot(page, cx, cy, 19, col, 0.16)
    line(page, cx, cy, to_fa(ph["n"]), size=18, color=WHITE, w="bl", align="center")

    line(page, cx - 40, rect.y0 + 22, ph["title"], size=13.6, color=WHITE, w="b")
    line(page, cx - 40, rect.y0 + 41, ph["latin"], size=6.8, color="#7FB6C6", w="mono", rtl=False)
    chip(page, rect.x0 + 20, rect.y0 + 24, ph["months"], size=7.2, color=WHITE,
         fill=col, w="m", h=16, padx=8, align="left")
    hline(page, rect.x0 + 20, rect.x1 - 20, rect.y0 + 56, "#1D3A5C", 0.7)
    line(page, rect.x1 - 20, rect.y0 + 74, "هدف این مرحله:", size=7.0, color=col, w="m")
    put(page, pymupdf.Rect(rect.x0 + 20, rect.y0 + 64, rect.x1 - 82, rect.y0 + 96),
        ph["goal"], size=7.8, color="#A9BDD2", lh=1.65)


def chips_need(items, maxw, *, size=7.2, padx=6.2, h=14.0, gap=5, row_gap=4):
    """Height a chip flow needs inside `maxw`."""
    rows, x = 1, 0.0
    for it in items:
        w = width_of(it, size, "mono") + 2 * padx
        if x + w > maxw and x > 0:
            rows += 1
            x = w + gap
        else:
            x += w + gap
    return rows * h + (rows - 1) * row_gap


def topic_h(g, width, *, size=7.2):
    sub_h = height_of(g["sub"], width - 28, size=7.6, lh=1.6)
    return 40 + sub_h + 6 + chips_need(g["chips"], width - 28, size=size) + 14


def topic_card(page, rect, g, *, size=7.2):
    col = g["color"]
    rrect(page, rect, r=10, fill="#FAFCFE", stroke=LINE, width=0.7)
    rrect(page, pymupdf.Rect(rect.x1 - 34, rect.y0 + 12, rect.x1 - 12, rect.y0 + 34), r=7,
          fill=col, stroke=None, fill_opacity=0.12)
    icon(page, g["icon"], rect.x1 - 23, rect.y0 + 23, 12, col, 1.15)
    line(page, rect.x1 - 42, rect.y0 + 23, g["title"], size=9.8, color=HEAD, w="sb")
    yy = block(page, rect.x1 - 14, rect.y0 + 38, rect.width - 28, g["sub"], size=7.6,
               color=MUTED, lh=1.6)
    chips(page, rect.x1 - 14, yy + 6, g["chips"], size=size, color="#33445C",
          fill=WHITE, w="mono", h=14.0, padx=6.2, maxw=rect.width - 28, row_gap=4)


def hands_need(items, width, *, size=8.2, box=9):
    h = 36
    for it in items:
        tw = width - 26 - box - 7
        h += height_of(it, tw, size=size, lh=1.75) + 2 + 3
    return h + 4


def output_need(ph, width, *, size=7.9):
    h = 30
    for it in ph["output"]:
        h += height_of(it, width - 26 - 11, size=size, lh=1.8) + 2 + 6
    h += 8 + 14 + height_of(ph["ready"], width - 26, size=7.5, lh=1.65) + 6
    return h


def hands_on_card(page, rect, items, title="تمرین‌های عملی", color=CYAN):
    rrect(page, rect, r=10, fill=WHITE, stroke=LINE, width=0.7)
    icon(page, "terminal", rect.x1 - 20, rect.y0 + 17, 12, color, 1.1)
    line(page, rect.x1 - 32, rect.y0 + 17, title, size=9.4, color=HEAD, w="sb")
    hline(page, rect.x0 + 12, rect.x1 - 12, rect.y0 + 28, "#EEF2F8", 0.7)
    yy = rect.y0 + 36
    for it in items:
        h = check_item(page, rect.x1 - 14, yy, rect.width - 26, it, size=8.2, color=color)
        yy += h + 3


def output_card(page, rect, ph):
    col = PHASE_COLOR[ph["n"]]
    rrect(page, rect, r=10, fill=PHASE_TINT[ph["n"]], stroke=None)
    icon(page, "flag", rect.x1 - 18, rect.y0 + 16, 12, col, 1.15)
    line(page, rect.x1 - 30, rect.y0 + 16, "خروجی مرحله", size=8.6, color=col, w="sb")
    yy = rect.y0 + 30
    for it in ph["output"]:
        yy = bullets(page, rect.x1 - 14, yy, rect.width - 26, [it], size=7.9,
                     marker_color=col, marker="square", gap=4) + 6
    # ready
    yy += 2
    hline(page, rect.x0 + 12, rect.x1 - 12, yy, "#DCE7EC", 0.6)
    line(page, rect.x1 - 14, yy + 12, "کِی آماده‌ام؟", size=7.0, color=col, w="m")
    block(page, rect.x1 - 14, yy + 22, rect.width - 26, ph["ready"], size=7.5,
          color=TEXT, lh=1.65)


def tip_card(page, rect, text, color=CYAN, title="نکته"):
    rrect(page, rect, r=9, fill=SURF, stroke=None)
    rrect(page, pymupdf.Rect(rect.x1 - 3.6, rect.y0 + 8, rect.x1 - 1.4, rect.y1 - 8), r=1,
          fill=color, stroke=None)
    icon(page, "check", rect.x1 - 18, rect.y0 + 15, 9, color, 1.1)
    line(page, rect.x1 - 28, rect.y0 + 15, title, size=7.8, color=color, w="sb")
    block(page, rect.x1 - 12, rect.y0 + 25, rect.width - 26, text, size=7.8, color=TEXT, lh=1.7)


# --------------------------------------------------------------------------- #
# 08 — phase 1
# --------------------------------------------------------------------------- #
def page_phase1(doc):
    page, y = light_page(doc, "۰۸ · بخش دوم · مرحلهٔ ۱",
                         "مبانی رایانه، شبکه و لینوکس",
                         "اگر بخشی از این مرحله را عمیق نمی‌فهمی، همین‌جا بمان؛ سرمایه‌گذاری روی پایه، "
                         "تمام مسیر را برمی‌گرداند.", num=8, accent=PHASE_COLOR[1])
    ph = C.PHASES[0]
    t1 = C.TOPICS[1]
    w = (CW - 12) / 2
    top = y + 2
    phase_header(page, pymupdf.Rect(X_L, top, X_R, top + 100), ph)
    top += 112

    h_net = topic_h(t1[1], CW)
    topic_card(page, pymupdf.Rect(X_L, top, X_R, top + h_net), t1[1])
    top += h_net + 10

    h_side = max(topic_h(t1[0], w), topic_h(t1[2], w))
    topic_card(page, pymupdf.Rect(X_R - w, top, X_R, top + h_side), t1[0])
    topic_card(page, pymupdf.Rect(X_L, top, X_L + w, top + h_side), t1[2])
    top += h_side + 12

    hands = ["نصب Ubuntu روی ماشین مجازی",
             "اجرای دستورات پایهٔ لینوکس",
             "بررسی IP و ارتباط شبکه",
             "تمرین Ping و DNS Lookup",
             "ساخت یک شبکهٔ آزمایشگاهی ساده",
             "توضیح Subnetting بدون نگاه کردن"]
    hb = max(hands_need(hands, 286), output_need(ph, CW - 298))
    hands_on_card(page, pymupdf.Rect(X_R - 286, top, X_R, top + hb), hands, color=PHASE_COLOR[1])
    output_card(page, pymupdf.Rect(X_L, top, X_R - 298, top + hb), ph)
    top += hb + 12
    tip_card(page, pymupdf.Rect(X_L, top, X_R, top + 42),
             "Subnetting را با تمرین روزانه یاد بگیر، نه با حفظ کردن؛ ابزار می‌تواند جواب را چک کند، "
             "اما باید خودت حساب کنی.", color=PHASE_COLOR[1])
    return page


# --------------------------------------------------------------------------- #
# 09 — phase 2
# --------------------------------------------------------------------------- #
def page_phase2(doc):
    page, y = light_page(doc, "۰۹ · بخش دوم · مرحلهٔ ۲",
                         "ویندوز، AD، پایتون و مبانی امنیت",
                         "محیط سازمانی را می‌شناسی و اولین ابزار خودکارسازی — پایتون — را می‌سازی.",
                         num=9, accent=PHASE_COLOR[2])
    ph = C.PHASES[1]
    gr = C.TOPICS[2]
    w = (CW - 12) / 2
    top = y + 2
    phase_header(page, pymupdf.Rect(X_L, top, X_R, top + 100), ph)
    top += 112

    h = max(topic_h(gr[0], w), topic_h(gr[1], w))
    topic_card(page, pymupdf.Rect(X_R - w, top, X_R, top + h), gr[0])
    topic_card(page, pymupdf.Rect(X_L, top, X_L + w, top + h), gr[1])
    top += h + 10

    h2 = max(topic_h(gr[2], w), topic_h(gr[3], w))
    topic_card(page, pymupdf.Rect(X_R - w, top, X_R, top + h2), gr[2])
    topic_card(page, pymupdf.Rect(X_L, top, X_L + w, top + h2), gr[3])
    top += h2 + 12

    hands = ["ساخت ماشین مجازی ویندوز",
             "ایجاد کاربران و گروه‌ها",
             "تغییر مجوزهای فایل و پوشه",
             "مشاهدهٔ Windows Logs در Event Viewer",
             "اسکریپت خواندن و فیلتر لاگ‌ها",
             "محاسبهٔ هش یک فایل در خط فرمان"]
    hb = max(hands_need(hands, 286), output_need(ph, CW - 298))
    hands_on_card(page, pymupdf.Rect(X_R - 286, top, X_R, top + hb), hands, color=PHASE_COLOR[2])
    output_card(page, pymupdf.Rect(X_L, top, X_R - 298, top + hb), ph)
    top += hb + 12
    tip_card(page, pymupdf.Rect(X_L, top, X_R, top + 42),
             "پایتون را با یک مسئلهٔ واقعی یاد بگیر: فایل لاگ را بخوان، ورودهای ناموفق هر کاربر را "
             "بشمار و خروجی را در CSV بنویس.", color=PHASE_COLOR[2])
    return page


# --------------------------------------------------------------------------- #
# 10 — phase 3
# --------------------------------------------------------------------------- #
def page_phase3(doc):
    page, y = light_page(doc, "۱۰ · بخش دوم · مرحلهٔ ۳",
                         "ابزارها، تیم آبی و آزمایشگاه عملی",
                         "اولین تجربهٔ عملی شبیه کار واقعی — همهٔ تمرین‌ها فقط در آزمایشگاه شخصی و "
                         "ایزولهٔ خودت.", num=10, accent=PHASE_COLOR[3])
    ph = C.PHASES[2]
    t3 = C.TOPICS[3]
    w = (CW - 12) / 2
    top = y + 2
    phase_header(page, pymupdf.Rect(X_L, top, X_R, top + 100), ph)
    top += 112

    h = max(topic_h(t3[0], w), topic_h(t3[1], w))
    topic_card(page, pymupdf.Rect(X_R - w, top, X_R, top + h), t3[0])
    topic_card(page, pymupdf.Rect(X_L, top, X_L + w, top + h), t3[1])
    top += h + 14

    line(page, X_R, top + 6, "سه پروژهٔ این مرحله", size=9.8, color=HEAD, w="sb")
    top += 18
    pw = (CW - 2 * 10) / 3
    items = [("تحلیل ترافیک با Wireshark", "بسته‌ها، DNS و HTTP", "net"),
             ("تحلیل Windows Event Logs", "تریاژ و فیلتر لاگ", "layers"),
             ("ساخت آزمایشگاه امنیتی شخصی", "ایزوله، snapshot و شبکه", "cpu")]
    for i, (t, d, ic) in enumerate(items):
        x1 = X_R - i * (pw + 10)
        r = pymupdf.Rect(x1 - pw, top, x1, top + 84)
        rrect(page, r, r=9, fill=WHITE, stroke=LINE, width=0.7)
        num_step(page, r.x1 - 17, r.y0 + 18, i + 1, PHASE_COLOR[3], size=7.4, r=7.8)
        th = block(page, r.x1 - 30, r.y0 + 11, pw - 48, t, size=8.6, color=HEAD, lh=1.5, w="sb")
        block(page, r.x1 - 14, th + 4, pw - 28, d, size=7.4, color=MUTED, lh=1.5)
    top += 96

    tip_card(page, pymupdf.Rect(X_L, top, X_R, top + 44),
             "Nmap و Burp Suite را فقط روی آزمایشگاه شخصی خودت یا سیستمی که برای آن مجوز صریح "
             "داری به کار ببر. تست بدون مجوز، جرم است — نه مهارت.", color=ROSE, title="هشدار قانونی")
    top += 54

    hands = ["نصب Wireshark و گرفتن ترافیک در VM",
             "اسکن شبکهٔ آزمایشگاهی با Nmap",
             "نصب Sysmon و مشاهدهٔ رویدادها",
             "تریاژ یک هشدار و نوشتن سه خط تحلیل",
             "راه‌اندازی Wazuh و دریافت اولین لاگ"]
    hb = max(hands_need(hands, 300), 116)
    hands_on_card(page, pymupdf.Rect(X_R - 300, top, X_R, top + hb), hands, color=PHASE_COLOR[3])
    rrect(page, pymupdf.Rect(X_L, top, X_R - 312, top + hb), r=10, fill=PHASE_TINT[3], stroke=None)
    line(page, X_R - 322, top + 16, "خروجی مرحله", size=8.6, color=PHASE_COLOR[3], w="sb")
    yy = top + 28
    for it in ph["output"]:
        yy = bullets(page, X_R - 322, yy, 174, [it], size=7.7, marker_color=PHASE_COLOR[3],
                     marker="square", gap=3) + 5
    line(page, X_R - 322, yy + 2, "کِی آماده‌ام؟", size=7.0, color=PHASE_COLOR[3], w="m")
    block(page, X_R - 322, yy + 12, 174, ph["ready"], size=7.3, color=TEXT, lh=1.6)
    return page


# --------------------------------------------------------------------------- #
# 11 — home lab
# --------------------------------------------------------------------------- #
def lab_diagram(page, rect):
    rrect(page, rect, r=12, fill="#FBFDFF", stroke=LINE, width=0.7)
    icon(page, "net", rect.x1 - 22, rect.y0 + 18, 13, CYAN, 1.15)
    line(page, rect.x1 - 34, rect.y0 + 18, "شبکهٔ آزمایشگاهی ایزوله (Host-only)", size=9.4,
         color=HEAD, w="sb")

    # host bar
    hb = pymupdf.Rect(rect.x0 + 24, rect.y0 + 36, rect.x1 - 24, rect.y0 + 62)
    rrect(page, hb, r=8, fill=SURF_2, stroke=None)
    icon(page, "cpu", hb.x1 - 18, hb.y0 + 13, 12, MUTED, 1.05)
    line(page, hb.x1 - 30, hb.y0 + 13, "میزبان — VirtualBox یا VMware", size=8.2, color=TEXT, w="m")
    line(page, hb.x0 + 16, hb.y0 + 13, "بدون ابزار امنیتی روی سیستم اصلی", size=7.0,
         color=FAINT, w="m", align="left")

    # switch line
    sw_y = rect.y0 + 96
    vline(page, (hb.x0 + hb.x1) / 2, hb.y1, sw_y, LINE_2, 1.0)
    hline(page, rect.x0 + 60, rect.x1 - 60, sw_y, LINE_2, 1.0)
    pill_w = 150
    pr = pymupdf.Rect((PW / 2) - pill_w / 2, sw_y - 9, (PW / 2) + pill_w / 2, sw_y + 9)
    rrect(page, pr, r=9, fill=WHITE, stroke=LINE_2, width=0.8)
    line(page, PW / 2, sw_y, "192.168.56.0/24", size=7.2, color=MUTED, w="mono",
         align="center", rtl=False)

    # three VMs
    vms = [("Ubuntu Server", "SIEM / هدف", "layers", CYAN),
           ("Windows 10 / 11", "قربانی و تحلیل لاگ", "layers", SKY),
           ("Kali Linux", "ابزار تهاجمی (مجاز)", "terminal", ROSE)]
    bw, bh = 132, 46
    gap = ((rect.x1 - 40) - (rect.x0 + 40) - 3 * bw) / 2
    for i, (name, sub, ic, col) in enumerate(vms):
        x1 = rect.x1 - 40 - i * (bw + gap)
        r = pymupdf.Rect(x1 - bw, sw_y + 20, x1, sw_y + 20 + bh)
        rrect(page, r, r=8, fill=WHITE, stroke=LINE_2, width=0.8)
        dot(page, r.x1 - 12, r.y0 + 13, 3.2, col)
        line(page, r.x1 - 21, r.y0 + 13, name, size=7.8, color=HEAD, w="sb")
        line(page, r.x1 - 12, r.y0 + 29, sub, size=6.9, color=MUTED, w="m")
        vline(page, (r.x0 + r.x1) / 2, sw_y, r.y0, LINE_2, 0.9, dashes="[2 2] 0")
        dot(page, (r.x0 + r.x1) / 2, sw_y, 1.8, LINE_2)

    # bottom note
    line(page, rect.x1 - 24, rect.y1 - 16, "شبکهٔ Internal/Host-only · snapshot پایه قبل از هر تمرین",
         size=6.9, color=FAINT, w="m")


def page_lab(doc):
    page, y = light_page(doc, "۱۱ · بخش دوم · آزمایشگاه",
                         "آزمایشگاه شخصی: معماری و قواعد",
                         "جایی که تمرین‌ها انجام می‌شوند. یک‌بار درست بساز، بعد از آن هر مرحله فقط "
                         "روی همین بستر تمرین کن.", num=11, accent=CYAN)
    top = y + 2
    w = (CW - 12) / 2
    for i, g in enumerate(C.LAB):
        col_i, row_i = i % 2, i // 2
        x1 = X_R - col_i * (w + 12)
        r = pymupdf.Rect(x1 - w, top + row_i * 96, x1, top + row_i * 96 + 86)
        rrect(page, r, r=10, fill=WHITE, stroke=LINE, width=0.7)
        rrect(page, pymupdf.Rect(r.x1 - 34, r.y0 + 12, r.x1 - 12, r.y0 + 34), r=7,
              fill=g["color"], stroke=None, fill_opacity=0.12)
        icon(page, g["icon"], r.x1 - 23, r.y0 + 23, 12, g["color"], 1.15)
        line(page, r.x1 - 42, r.y0 + 23, g["title"], size=9.6, color=HEAD, w="sb")
        yy = r.y0 + 40
        for ln in g["lines"]:
            dot(page, r.x1 - 15, yy + 3.6, 1.3, g["color"])
            h = height_of(ln, w - 46, size=7.5, lh=1.6)
            put(page, pymupdf.Rect(r.x0 + 12, yy - 1, r.x1 - 24, yy + h + 1), ln,
                size=7.5, color=MUTED, lh=1.6)
            yy += h + 2.5
    top += 200

    lab_diagram(page, pymupdf.Rect(X_L, top, X_R, top + 214))
    top += 226

    line(page, X_R, top + 6, "هفت قدم ساخت آزمایشگاه", size=9.6, color=HEAD, w="sb")
    top += 16
    sw = (CW - 6 * 6) / 7
    for i, st in enumerate(C.LAB_STEPS):
        x1 = X_R - i * (sw + 6)
        r = pymupdf.Rect(x1 - sw, top, x1, top + 64)
        rrect(page, r, r=8, fill=SURF, stroke=None)
        num_step(page, (r.x0 + r.x1) / 2, r.y0 + 15, i + 1, CYAN, size=7.0, r=7)
        block(page, r.x1 - 7, r.y0 + 27, sw - 14, st, size=6.8, color=TEXT, lh=1.45)
    top += 76

    # four lab rules
    line(page, X_R, top + 6, "چهار قاعدهٔ آزمایشگاه", size=9.6, color=HEAD, w="sb")
    top += 18
    w2 = (CW - 3 * 8) / 4
    for i, (t, d) in enumerate(C.LAB_RULES):
        x1 = X_R - i * (w2 + 8)
        r = pymupdf.Rect(x1 - w2, top, x1, top + 78)
        rrect(page, r, r=9, fill=WHITE, stroke=LINE, width=0.7)
        icon(page, "shield", r.x1 - 16, r.y0 + 15, 10, CYAN, 1.1)
        block(page, r.x1 - 26, r.y0 + 9, w2 - 40, t, size=7.6, color=HEAD, lh=1.4, w="sb")
        block(page, r.x1 - 12, r.y0 + 38, w2 - 24, d, size=7.0, color=MUTED, lh=1.55)
    return page


# --------------------------------------------------------------------------- #
# 12 — specialisation
# --------------------------------------------------------------------------- #
def page_specialise(doc):
    page, y = light_page(doc, "۱۲ · بخش سوم · مرحلهٔ ۴",
                         "انتخاب تخصص: سه مسیر، یک تصمیم آگاهانه",
                         "انتخاب را به حس لحظه‌ای واگذار نکن. تا اینجا پایهٔ مشترکی ساخته‌ای؛ "
                         "حالا باید عمق بگیری — اما در یک مسیر.", num=12, accent=PHASE_COLOR[4])
    top = y + 2
    w = (CW - 2 * 10) / 3
    for i, c in enumerate(C.CRITERIA):
        x1 = X_R - i * (w + 10)
        r = pymupdf.Rect(x1 - w, top, x1, top + 92)
        rrect(page, r, r=10, fill=WHITE, stroke=LINE, width=0.7)
        num_step(page, r.x1 - 16, r.y0 + 17, i + 1, PHASE_COLOR[4], size=7.4, r=7.6)
        line(page, r.x1 - 28, r.y0 + 17, c["title"], size=9.4, color=HEAD, w="sb")
        block(page, r.x1 - 14, r.y0 + 32, w - 28, c["body"], size=7.5, color=MUTED, lh=1.65)
    top += 104

    # comparison table
    line(page, X_R, top + 6, "نگاه یک‌نگاهی به سه مسیر", size=9.8, color=HEAD, w="sb")
    top += 18
    label_w = 96
    col_w = (CW - label_w) / 3
    heads = [("تیم آبی · SOC", "blue"), ("تیم سرخ · Pentest", "red"),
             ("امنیت نرم‌افزار", "appsec")]
    hr = pymupdf.Rect(X_L, top, X_R, top + 26)
    rrect(page, hr, r=8, fill=INK, stroke=None)
    for i, (h, key) in enumerate(heads):
        x1 = X_R - col_w * (i + 1)
        dot(page, x1 - 5, top + 13, 2.6, TRACK_COLOR[key])
        line(page, x1 - 14, top + 13, h, size=8.0, color=WHITE, w="sb", align="left")
    top += 26
    rh = 40
    for j, (label_, cells) in enumerate(C.TRACK_TABLE):
        r = pymupdf.Rect(X_L, top, X_R, top + rh)
        if j % 2 == 0:
            rrect(page, r, r=4, fill="#F8FAFD", stroke=None)
        line(page, X_R - 10, top + rh / 2, label_, size=7.6, color=MUTED, w="m")
        for i, cell in enumerate(cells):
            x1 = X_R - label_w - col_w * i
            block(page, x1 - 6, top + 7, col_w - 14, cell, size=7.3, color=TEXT, lh=1.55)
        top += rh
        hline(page, X_L, X_R, top, "#EDF2F8", 0.6)
    top += 10

    # 4-week sampling
    line(page, X_R, top + 6, "چهار هفتهٔ نمونه‌گیری (ماه ۷)", size=9.8, color=HEAD, w="sb")
    top += 18
    sw = (CW - 3 * 8) / 4
    for i, (wk, txt) in enumerate(C.SAMPLING):
        x1 = X_R - i * (sw + 8)
        r = pymupdf.Rect(x1 - sw, top, x1, top + 62)
        rrect(page, r, r=8, fill=PHASE_TINT[4], stroke=None)
        line(page, r.x1 - 10, r.y0 + 15, wk, size=7.6, color=PHASE_COLOR[4], w="sb")
        block(page, r.x1 - 10, r.y0 + 26, sw - 20, txt, size=7.2, color=TEXT, lh=1.55)
    top += 74

    rrect(page, pymupdf.Rect(X_L, top, X_R, top + 62), r=10, fill=INK, stroke=None)
    icon(page, "target", X_R - 20, top + 16, 12, CYAN_L, 1.1)
    line(page, X_R - 32, top + 16, "انتخاب نهایی برگشت‌پذیر است", size=8.6, color=WHITE, w="sb")
    put(page, pymupdf.Rect(X_L + 18, top + 26, X_R - 30, top + 56),
        "هر ۲ تا ۳ ماه تصمیم را دوباره بررسی کن؛ تعویض مسیر در سال اول طبیعی است.",
        size=7.6, color="#A9BDD2", lh=1.6)
    top += 74

    # how to read the job ads
    line(page, X_R, top + 6, "روش بررسی آگهی‌های واقعی", size=9.6, color=HEAD, w="sb")
    top += 18
    w3 = (CW - 2 * 10) / 3
    for i, (t, d) in enumerate(C.AD_METHOD):
        x1 = X_R - i * (w3 + 10)
        r = pymupdf.Rect(x1 - w3, top, x1, top + 64)
        rrect(page, r, r=9, fill=WHITE, stroke=LINE, width=0.7)
        num_step(page, r.x1 - 15, r.y0 + 15, i + 1, PHASE_COLOR[4], size=7.0, r=7.4)
        line(page, r.x1 - 26, r.y0 + 15, t, size=8.2, color=HEAD, w="sb")
        block(page, r.x1 - 12, r.y0 + 28, w3 - 24, d, size=7.3, color=MUTED, lh=1.6)
    return page


# --------------------------------------------------------------------------- #
# 13/14/15 — tracks
# --------------------------------------------------------------------------- #
def page_track(doc, tr, num):
    page, y = light_page(doc, f"{to_fa(num)} · بخش سوم · مسیرها", tr["title"],
                         tr["entry"], num=num, accent=tr["color"])
    top = y + 2
    # banner
    rrect(page, pymupdf.Rect(X_L, top, X_R, top + 118), r=13, fill=INK, stroke=None)
    ring(page, X_R - 44, top + 34, 25, tr["color"], 1.5, 0.9)
    dot(page, X_R - 44, top + 34, 20, tr["color"], 0.16)
    icon(page, tr["icon"], X_R - 44, top + 34, 21, WHITE, 1.2, 0.95)
    line(page, X_R - 82, top + 24, tr["title"], size=15.0, color=WHITE, w="b")
    line(page, X_R - 82, top + 45, tr["latin"], size=7.2, color="#7FB6C6", w="mono", rtl=False)
    chip(page, X_L + 20, top + 26, tr["tagline"], size=7.0, color=WHITE, fill=tr["color"],
         w="m", h=16, padx=9, align="left")
    hline(page, X_L + 20, X_R - 20, top + 60, "#1D3A5C", 0.7)
    put(page, pymupdf.Rect(X_L + 20, top + 70, X_R - 20, top + 108), tr["nature"],
        size=8.0, color="#A9BDD2", lh=1.75)
    top += 130

    w = (CW - 14) / 2
    # right column: daily work + roles
    line(page, X_R, top + 6, "کار روزانه در این نقش", size=9.4, color=HEAD, w="sb")
    yy = top + 20
    yy = bullets(page, X_R, yy, w, tr["daily"], size=8.2, marker_color=tr["color"],
                 marker="chevron", gap=6) + 14
    line(page, X_R, yy + 6, "عنوان‌های Junior", size=9.4, color=HEAD, w="sb")
    yy += 20
    for role in tr["roles"]:
        r = pymupdf.Rect(X_R - w + 10, yy, X_R, yy + 22)
        rrect(page, r, r=6, fill=SURF, stroke=None)
        dot(page, layer_dot_x := r.x1 - 10, yy + 11, 2.4, tr["color"])
        line(page, r.x1 - 18, yy + 11, role, size=7.9, color=TEXT, w="m",
             rtl=False if role.isascii() else True)
        yy += 26

    # left column: skills, tools, projects
    lx1 = X_L + w
    line(page, lx1, top + 6, "مهارت‌های لازم", size=9.4, color=HEAD, w="sb")
    yy2 = top + 20
    for sk in tr["skills"]:
        yy2 = bullets(page, lx1, yy2, w, [sk], size=8.0, marker_color=tr["color"], gap=3) + 5
    yy2 += 8
    line(page, lx1, yy2 + 6, "ابزارهای رایج", size=9.4, color=HEAD, w="sb")
    yy2 = chips(page, lx1, yy2 + 18, tr["tools"], size=6.9, color=TEXT, fill=SURF_2,
                w="mono", h=14, padx=6, maxw=w) + 14
    line(page, lx1, yy2 + 6, "پروژه‌های پیشنهادی", size=9.4, color=HEAD, w="sb")
    yy2 += 20
    for pj in tr["projects"]:
        yy2 = bullets(page, lx1, yy2, w, [pj], size=7.8, marker_color=tr["color"],
                      marker="square", gap=3) + 5

    # 9-month plan
    top = max(yy, yy2) + 16
    line(page, X_R, top + 6, "مسیر ۹۰ روزهٔ این تخصص", size=9.4, color=HEAD, w="sb")
    top += 18
    sw = (CW - 2 * 10) / 3
    for i, (m, items) in enumerate(C.TRACK_PLAN[tr["key"]]):
        x1 = X_R - i * (sw + 10)
        r = pymupdf.Rect(x1 - sw, top, x1, top + 74)
        rrect(page, r, r=9, fill=PHASE_TINT[4] if False else "#F8FAFD", stroke=None)
        line(page, r.x1 - 10, r.y0 + 15, m, size=7.8, color=tr["color"], w="sb")
        y3 = r.y0 + 27
        for it in items:
            dot(page, r.x1 - 12, y3 + 3.4, 1.2, tr["color"])
            h = height_of(it, sw - 26, size=7.0, lh=1.5)
            put(page, pymupdf.Rect(r.x0 + 10, y3 - 1, r.x1 - 18, y3 + h + 1), it, size=7.0,
                color=TEXT, lh=1.5)
            y3 += h + 3
    top += 86

    # bottom note
    rrect(page, pymupdf.Rect(X_L, top, X_R, top + 50), r=9, fill=INK, stroke=None)
    icon(page, "check", X_R - 18, top + 17, 9, tr["color"], 1.1)
    line(page, X_R - 28, top + 17, "خروجی هدف", size=7.6, color=tr["color"], w="sb")
    put(page, pymupdf.Rect(X_L + 18, top + 26, X_R - 30, top + 46), C.TRACK_OUTPUT[tr["key"]],
        size=7.6, color="#A9BDD2", lh=1.6)
    return page


# --------------------------------------------------------------------------- #
# 16 — phase 5
# --------------------------------------------------------------------------- #
def page_phase5(doc):
    page, y = light_page(doc, "۱۶ · بخش چهارم · مرحلهٔ ۵",
                         "پروژه‌های پیشرفته و آمادگی شغلی",
                         "در این سه ماه، مهارت را به شواهد قابل نمایش تبدیل کن: پورتفولیو، رزومه، "
                         "مصاحبه و درخواست.", num=16, accent=PHASE_COLOR[5])
    ph = C.PHASES[4]
    top = y + 2
    phase_header(page, pymupdf.Rect(X_L, top, X_R, top + 100), ph)
    top += 112

    # three month cards
    w = (CW - 2 * 10) / 3
    for i, (m, d) in enumerate(C.MONTHS_3):
        x1 = X_R - i * (w + 10)
        r = pymupdf.Rect(x1 - w, top, x1, top + 64)
        rrect(page, r, r=9, fill=PHASE_TINT[5], stroke=None)
        line(page, r.x1 - 12, r.y0 + 16, m, size=9.0, color=PHASE_COLOR[5], w="sb")
        block(page, r.x1 - 12, r.y0 + 28, w - 24, d, size=7.5, color=TEXT, lh=1.6)
    top += 78

    # four job-prep cards
    line(page, X_R, top + 6, "چهار چیز که باید آماده باشد", size=9.6, color=HEAD, w="sb")
    top += 18
    w2 = (CW - 12) / 2
    for i, j in enumerate(C.JOB_PREP):
        col_i, row_i = i % 2, i // 2
        x1 = X_R - col_i * (w2 + 12)
        r = pymupdf.Rect(x1 - w2, top + row_i * 78, x1, top + row_i * 78 + 70)
        rrect(page, r, r=9, fill=WHITE, stroke=LINE, width=0.7)
        rrect(page, pymupdf.Rect(r.x1 - 32, r.y0 + 11, r.x1 - 12, r.y0 + 31), r=6,
              fill=PHASE_COLOR[5], stroke=None, fill_opacity=0.12)
        icon(page, j["icon"], r.x1 - 22, r.y0 + 21, 11, PHASE_COLOR[5], 1.1)
        line(page, r.x1 - 40, r.y0 + 21, j["title"], size=9.2, color=HEAD, w="sb")
        block(page, r.x1 - 13, r.y0 + 36, w2 - 26, j["body"], size=7.6, color=MUTED, lh=1.65)
    top += 2 * 78

    # rubric
    top += 2
    rrect(page, pymupdf.Rect(X_L, top, X_R, top + 88), r=10, fill=SURF, stroke=None)
    icon(page, "check", X_R - 18, top + 16, 9, MINT, 1.1)
    line(page, X_R - 30, top + 16, "معیار کیفیت پروژه", size=8.6, color=HEAD, w="sb")
    yy = top + 30
    w3 = (CW - 30) / 2
    for i, it in enumerate(C.RUBRIC):
        x1 = X_R - 15 - (i % 2) * w3
        yy2 = top + 30 + (i // 2) * 26
        check_item(page, x1, yy2, w3 - 8, it, size=7.4, color=MINT)
    top += 100

    # 12-week plan
    line(page, X_R, top + 6, "برنامهٔ دوازده هفتهٔ پایانی", size=9.6, color=HEAD, w="sb")
    top += 18
    for i, (wk, task) in enumerate(C.WEEK12):
        r = pymupdf.Rect(X_L, top, X_R, top + 23)
        if i % 2 == 0:
            rrect(page, r, r=5, fill=SURF, stroke=None)
        line(page, X_R - 10, top + 11.5, wk, size=7.5, color=PHASE_COLOR[5], w="sb")
        line(page, X_R - 82, top + 11.5, task, size=7.5, color=TEXT, w="m")
        top += 24
    return page


# --------------------------------------------------------------------------- #
# 17 — portfolio projects
# --------------------------------------------------------------------------- #
def project_h(pj, width, *, size=6.9):
    """Height needed by a project card."""
    h = 16                                     # top padding
    h += height_of(pj["title"], width - 74, size=9.0, lh=1.5, w="sb") + 4
    h += height_of(pj["goal"], width - 26, size=size, lh=1.6) + 8
    h += chips_need(pj["tools"], width - 26, size=6.3, padx=5, h=12.5, gap=4, row_gap=3) + 10
    h += 11                                    # "مراحل" label
    for st in pj["steps"]:
        h += height_of(st, width - 40, size=size, lh=1.5) + 2.4
    h += 8
    for o in pj["outputs"]:
        h += height_of(o, width - 46, size=size, lh=1.5) + 2
    return h + 12


def project_card(page, rect, pj, *, size=6.9):
    rrect(page, rect, r=10, fill=WHITE, stroke=LINE, width=0.7)
    w = rect.width
    dot(page, rect.x1 - 24, rect.y0 + 21, 12.5, pj["color"])
    line(page, rect.x1 - 24, rect.y0 + 21, to_fa(pj["n"]), size=10.0, color=WHITE, w="b",
         align="center")
    yy = block(page, rect.x1 - 44, rect.y0 + 11, w - 72, pj["title"], size=9.0, color=HEAD,
               lh=1.5, w="sb")
    yy = block(page, rect.x1 - 13, max(yy, rect.y0 + 34) + 3, w - 26, pj["goal"],
               size=size, color=MUTED, lh=1.6) + 6
    yy = chips(page, rect.x1 - 13, yy, pj["tools"], size=6.3, color=TEXT, fill=SURF_2,
               w="mono", h=12.5, padx=5, maxw=w - 26, row_gap=3) + 6
    line(page, rect.x1 - 13, yy, "مراحل", size=7.2, color=pj["color"], w="m")
    yy += 12
    for k, st in enumerate(pj["steps"]):
        h = height_of(st, w - 40, size=size, lh=1.5)
        num_step(page, rect.x1 - 18, yy + 4.6, k + 1, pj["color"], size=5.6, r=5.2)
        put(page, pymupdf.Rect(rect.x0 + 13, yy - 1, rect.x1 - 26, yy + h + 1), st,
            size=size, color=TEXT, lh=1.5)
        yy += h + 2.4
    yy += 6
    hline(page, rect.x0 + 13, rect.x1 - 13, yy - 4, "#EEF2F8", 0.6)
    for o in pj["outputs"]:
        h = height_of(o, w - 46, size=size, lh=1.5)
        icon(page, "check", rect.x1 - 16, yy + 4.4, 7.4, MINT, 1.1)
        put(page, pymupdf.Rect(rect.x0 + 13, yy - 1, rect.x1 - 24, yy + h + 1), o,
            size=size, color=MUTED, lh=1.5)
        yy += h + 2


def page_projects(doc):
    page, y = light_page(doc, "۱۷ · بخش چهارم · پروژه‌ها",
                         "چهار پروژهٔ پورتفولیو",
                         "چهار پروژهٔ مسیر تیم آبی؛ برای مسیرهای دیگر هم همان قالب «هدف، ابزار، "
                         "مراحل، خروجی» را به کار ببر.",
                         num=17, accent=MINT)
    top = y + 2
    w = (CW - 12) / 2
    for row in range(2):
        a, b = C.PROJECTS[row * 2], C.PROJECTS[row * 2 + 1]
        h = max(project_h(a, w), project_h(b, w))
        project_card(page, pymupdf.Rect(X_R - w, top, X_R, top + h), a)
        project_card(page, pymupdf.Rect(X_L, top, X_L + w, top + h), b)
        top += h + 12

    # ideas for the other two tracks
    if top + 52 < PH - 52:
        line(page, X_R, top + 6, "اگر مسیر دیگری را انتخاب کردی", size=9.4, color=HEAD, w="sb")
        top += 18
        w3 = (CW - 12) / 2
        for i, (name, idea, col) in enumerate(C.OTHER_IDEAS):
            x1 = X_R - i * (w3 + 12)
            r = pymupdf.Rect(x1 - w3, top, x1, top + 44)
            rrect(page, r, r=9, fill=SURF, stroke=None)
            dot(page, r.x1 - 14, r.y0 + 15, 3.0, col)
            line(page, r.x1 - 24, r.y0 + 15, name, size=8.0, color=col, w="sb", rtl=False)
            block(page, r.x1 - 14, r.y0 + 24, w3 - 28, idea, size=7.4, color=TEXT, lh=1.55)
    return page


# --------------------------------------------------------------------------- #
# 18 — resources
# --------------------------------------------------------------------------- #
def page_resources(doc):
    page, y = light_page(doc, "۱۸ · بخش چهارم · منابع",
                         "منابع یادگیری",
                         "به‌جای جمع کردن منابع، در هر مرحله یکی دو منبع را عمیق دنبال کن. "
                         "همهٔ این منابع رایگان یا دارای نسخهٔ رایگان هستند.", num=18, accent=SKY)
    top = y + 2
    w = (CW - 12) / 2
    ch = 116
    for i, r_ in enumerate(C.RESOURCES):
        col_i, row_i = i % 2, i // 2
        x1 = X_R - col_i * (w + 12)
        r = pymupdf.Rect(x1 - w, top + row_i * (ch + 10), x1, top + row_i * (ch + 10) + ch)
        rrect(page, r, r=10, fill=WHITE, stroke=LINE, width=0.7)
        rrect(page, pymupdf.Rect(r.x1 - 32, r.y0 + 12, r.x1 - 12, r.y0 + 32), r=6,
              fill=r_["color"], stroke=None, fill_opacity=0.12)
        icon(page, r_["icon"], r.x1 - 22, r.y0 + 22, 11, r_["color"], 1.1)
        line(page, r.x1 - 40, r.y0 + 22, r_["name"], size=8.6, color=HEAD, w="sb", rtl=False)
        chip(page, r.x0 + 12, r.y0 + 22, r_["stage"], size=6.6, color=r_["color"],
             fill=SURF, w="m", h=13, padx=6, align="left")
        line(page, r.x1 - 12, r.y0 + 40, r_["url"], size=6.8, color=FAINT, w="mono", rtl=False)
        block(page, r.x1 - 12, r.y0 + 52, w - 24, r_["body"], size=7.6, color=MUTED, lh=1.7)
    top += 4 * (ch + 10) + 4

    rrect(page, pymupdf.Rect(X_L, top, X_R, top + 92), r=11, fill=INK, stroke=None)
    icon(page, "book", X_R - 20, top + 18, 12, CYAN_L, 1.1)
    line(page, X_R - 34, top + 18, "سه قاعده برای استفاده از منابع", size=8.8, color=WHITE,
         w="sb")
    rules = [("یک منبع را عمیق دنبال کن", "ده منبع سطحی، مهارت نمی‌سازد."),
             ("هر منبع را با تمرین تمام کن", "بدون خروجی، فقط تماشا کرده‌ای."),
             ("جایگزین رایگان را بررسی کن", "مدرک گران، شرط ورود نیست.")]
    w3 = (CW - 40) / 3
    for i, (t, d) in enumerate(rules):
        x1 = X_R - 18 - i * w3
        icon(page, "check", x1 - 6, top + 42, 8, CYAN_L, 1.05)
        h = height_of(t, w3 - 24, size=7.6, lh=1.4)
        put(page, pymupdf.Rect(x1 - w3 + 6, top + 34, x1 - 18, top + 34 + h + 1), t,
            size=7.6, color=WHITE, lh=1.4)
        block(page, x1 - 6, top + 34 + h + 2, w3 - 18, d, size=7.2, color="#8FA6BF", lh=1.5)
    return page


# --------------------------------------------------------------------------- #
# 19 — checklist
# --------------------------------------------------------------------------- #
def page_checklist(doc):
    page, y = light_page(doc, "۱۹ · بخش چهارم · آمادگی",
                         "چک‌لیست آمادگی استخدام",
                         "هر مورد را فقط وقتی علامت بزن که بتوانی آن را به شخص دیگری نشان بدهی یا "
                         "توضیح بدهی.", num=19, accent=MINT)
    top = y + 4
    w = (CW - 16) / 2
    items = C.CHECKLIST
    per_col = 7
    for i, (t, d) in enumerate(items):
        col_i, row_i = i // per_col, i % per_col
        x1 = X_R - col_i * (w + 16)
        r = pymupdf.Rect(x1 - w, top + row_i * 66, x1, top + row_i * 66 + 60)
        if row_i % 2 == 0:
            rrect(page, r, r=8, fill=SURF, stroke=None)
        num_step(page, r.x1 - 13, r.y0 + 15, i + 1, MINT, size=7.0, r=7.2)
        line(page, r.x1 - 26, r.y0 + 15, t, size=8.6, color=HEAD, w="sb")
        block(page, r.x1 - 12, r.y0 + 27, w - 24, d, size=7.4, color=MUTED, lh=1.6)
    top += per_col * 66 + 4

    # interpretation guide
    rrect(page, pymupdf.Rect(X_L, top, X_R, top + 92), r=10, fill=WHITE, stroke=LINE, width=0.7)
    icon(page, "chart", X_R - 20, top + 16, 11, MINT, 1.1)
    line(page, X_R - 32, top + 16, "راهنمای تفسیر", size=8.8, color=HEAD, w="sb")
    yy = top + 28
    for k, v, col in C.CHECK_GUIDE:
        dot(page, X_R - 16, yy + 6.5, 3.0, col)
        line(page, X_R - 26, yy + 6.5, k, size=8.2, color=col, w="sb")
        line(page, X_R - 78, yy + 6.5, "مورد", size=6.8, color=FAINT, w="m")
        h = height_of(v, CW - 130, size=7.4, lh=1.5)
        put(page, pymupdf.Rect(X_L + 14, yy - 1, X_R - 86, yy + h + 1), v, size=7.4,
            color=MUTED, lh=1.5)
        yy += max(h, 12) + 6
    rrect(page, pymupdf.Rect(X_L, top + 104, X_R, top + 152), r=9, fill=INK, stroke=None)
    icon(page, "flag", X_R - 18, top + 118, 11, CYAN_L, 1.1)
    put(page, pymupdf.Rect(X_R - 30, top + 110, X_L + 16, top + 146),
        "برای شروع ارسال درخواست لازم نیست همهٔ موارد کامل شود. استخدام به بازار، رقابت، "
        "ارتباطات و مصاحبه هم بستگی دارد — این چک‌لیست معیار آمادگی است، نه تضمین.",
        size=7.6, color="#A9BDD2", lh=1.7)
    return page


# --------------------------------------------------------------------------- #
# 20 — after year one
# --------------------------------------------------------------------------- #
def page_after(doc):
    page, y = light_page(doc, "۲۰ · بخش چهارم · رشد",
                         "بعد از سال اول",
                         "یادگیری با پیدا کردن اولین شغل تمام نمی‌شود؛ تازه شروع می‌شود. "
                         "بازه‌های زمانی زیر فقط برآورد کلی است و برای هر فرد متفاوت است.",
                         num=20, accent=VIOLET)
    top = y + 2

    # ladder
    line(page, X_R, top + 4, "مسیر رشد", size=9.6, color=HEAD, w="sb")
    top += 16
    w = (CW - 3 * 10) / 4
    for i, lv in enumerate(C.LADDER):
        x1 = X_R - i * (w + 10)
        r = pymupdf.Rect(x1 - w, top, x1, top + 92)
        rrect(page, r, r=9, fill=WHITE, stroke=LINE, width=0.7)
        rrect(page, pymupdf.Rect(r.x0 + 12, r.y0 + 10, r.x0 + 15.6, r.y1 - 10), r=1,
              fill=lv["color"], stroke=None)
        line(page, r.x1 - 12, r.y0 + 18, lv["level"], size=8.4, color=HEAD, w="sb", rtl=False)
        line(page, r.x1 - 12, r.y0 + 32, lv["time"], size=6.8, color=lv["color"], w="m")
        yy = r.y0 + 44
        for it in lv["items"]:
            dot(page, r.x1 - 14, yy + 3.4, 1.2, lv["color"])
            block(page, r.x1 - 22, yy - 1, w - 34, it, size=6.9, color=MUTED, lh=1.5)
            yy += 12
        if i < 3:
            icon(page, "arrow-left", r.x0 - 5, top + 46, 8, FAINT, 1.0)
    top += 104

    # branches
    line(page, X_R, top + 4, "شاخه‌های تخصصی", size=9.6, color=HEAD, w="sb")
    top += 16
    bw = (CW - 3 * 10) / 4
    for i, (name, roles, col) in enumerate(C.BRANCHES):
        x1 = X_R - i * (bw + 10)
        r = pymupdf.Rect(x1 - bw, top, x1, top + 104)
        rrect(page, r, r=9, fill=PHASE_TINT[1] if False else "#F8FAFD", stroke=None)
        line(page, r.x1 - 10, r.y0 + 16, name, size=8.4, color=col, w="sb")
        yy = r.y0 + 30
        for role in roles:
            dot(page, r.x1 - 12, yy + 3.4, 1.2, col)
            block(page, r.x1 - 20, yy - 1, bw - 30, role, size=6.9, color=TEXT, lh=1.5,
                  w="mono" if role.isascii() else "r")
            yy += 15
    top += 116

    # certs + habits
    habits_w = 176
    card_x0 = X_L + habits_w + 16
    rrect(page, pymupdf.Rect(card_x0, top, X_R, top + 104), r=10, fill=INK, stroke=None)
    icon(page, "flag", X_R - 34, top + 18, 12, CYAN_L, 1.1)
    line(page, X_R - 46, top + 18, "گواهی‌نامه (اختیاری)", size=8.8, color=WHITE, w="sb")
    block(page, X_R - 16, top + 32, CW - habits_w - 50, C.CERTS, size=7.3, color="#A9BDD2",
          lh=1.75)
    line(page, X_R - 16, top + 84, "نمونه‌ها: Security+ · Network+ · CySA+ · eJPT · OSCP · GCIH",
         size=6.8, color="#7E93AC", w="m")

    line(page, X_L + habits_w, top + 4, "عادت‌های رشد", size=9.0, color=HEAD, w="sb")
    yy = top + 16
    for b in C.HABITS:
        icon(page, "check", X_L + habits_w, yy + 3.6, 7.4, MINT, 1.05)
        h = height_of(b, habits_w - 12, size=7.2, lh=1.4)
        put(page, pymupdf.Rect(X_L, yy - 1, X_L + habits_w - 10, yy + h + 1), b, size=7.2,
            color=MUTED, lh=1.4)
        yy += h + 2.4
    top += 116

    # yearly review questions
    line(page, X_R, top + 6, "سه پرسشی که هر سال از خودت بپرس", size=9.6, color=HEAD, w="sb")
    top += 18
    qs = [("چه چیزی را می‌توانم به دیگری آموزش بدهم؟", "اگر نتوانی توضیح بدهی، هنوز یاد نگرفته‌ای."),
          ("آخرین پروژه‌ام چه مشکلی را حل کرد؟", "پروژه‌ای که مسئله ندارد، نمونه‌کار نیست."),
          ("قدم بعدی شغلی‌ام چیست؟", "عنوان بعدی، مهارت‌های بعدی و شکاف‌های بعدی را بنویس.")]
    w3 = (CW - 2 * 10) / 3
    for i, (q, d) in enumerate(qs):
        x1 = X_R - i * (w3 + 10)
        r = pymupdf.Rect(x1 - w3, top, x1, top + 72)
        rrect(page, r, r=9, fill=SURF, stroke=None)
        line(page, r.x1 - 12, r.y0 + 16, to_fa(i + 1), size=9.0, color=PHASE_COLOR[5], w="b")
        block(page, r.x1 - 26, r.y0 + 10, w3 - 40, q, size=7.8, color=HEAD, lh=1.5, w="sb")
        block(page, r.x1 - 12, r.y0 + 44, w3 - 24, d, size=7.2, color=MUTED, lh=1.55)
    return page


# --------------------------------------------------------------------------- #
# 21 — glossary
# --------------------------------------------------------------------------- #
def page_glossary(doc):
    page, y = light_page(doc, "۲۱ · بخش چهارم · مرجع",
                         "واژه‌نامهٔ فارسی و انگلیسی",
                         "اصطلاحات را در همان زبان اصلی به کار ببر و معنی فارسی را کنارش نگه دار؛ "
                         "در مصاحبه و گزارش، همین واژه‌ها را می‌شنوی.", num=21, accent=INDIGO)
    top = y + 6
    cols = 3
    cw = (CW - (cols - 1) * 14) / cols
    per_col = (len(C.GLOSSARY) + cols - 1) // cols
    for ci in range(cols):
        x1 = X_R - ci * (cw + 14)
        yy = top
        for term, fa, meaning in C.GLOSSARY[ci * per_col:(ci + 1) * per_col]:
            if yy > top + 4:
                hline(page, x1 - cw, x1, yy - 5, "#EFF3F9", 0.6)
            line(page, x1, yy + 6, term, size=7.8, color=INDIGO, w="monob", rtl=False)
            line(page, x1, yy + 18, fa, size=7.4, color=TEXT, w="m")
            h = height_of(meaning, cw, size=6.9, lh=1.5)
            put(page, pymupdf.Rect(x1 - cw, yy + 26, x1, yy + 26 + h + 1), meaning, size=6.9,
                color=FAINT, lh=1.5)
            yy += 36 + h + 12
        col_end = max(globals().get("_ge", 0), yy)
        globals()["_ge"] = col_end
    # ethics panel
    pan = pymupdf.Rect(X_L, col_end + 12, X_R, col_end + 118)
    rrect(page, pan, r=11, fill=INK, stroke=None)
    icon(page, "shield", X_R - 20, pan.y0 + 20, 13, CYAN_L, 1.15)
    line(page, X_R - 33, pan.y0 + 20, "مرز قانونی و اخلاقی", size=9.2, color=WHITE, w="sb")
    rules = ["هر تست امنیتی فقط با مجوز کتبی و صریح یا در محیط شخصی خودت.",
             "پلتفرم‌های تمرینی، قوانین خاص خودشان را دارند؛ همان‌ها را رعایت کن.",
             "یافته‌ها را مسئولانه گزارش کن؛ افشای عمومی بدون هماهنگی، آسیب است نه مهارت."]
    yy = pan.y0 + 36
    for r_ in rules:
        icon(page, "check", X_R - 20, yy + 4, 8, CYAN_L, 1.05)
        h = height_of(r_, CW - 50, size=7.6, lh=1.65)
        put(page, pymupdf.Rect(X_L + 16, yy - 1, X_R - 30, yy + h + 1), r_, size=7.6,
            color="#A9BDD2", lh=1.65)
        yy += h + 4
    return page


# --------------------------------------------------------------------------- #
# 22 — closing
# --------------------------------------------------------------------------- #
def page_closing(doc, num=22, total=22):
    page = doc.new_page(width=PW, height=PH)
    E.dark_bg(page, glows=[(0.85, 0.08, 0.5, E.hex_rgb("#0E7C90"), 0.45),
                           (0.12, 0.92, 0.6, E.hex_rgb("#1B2E6B"), 0.32)], grid=True)
    line(page, X_R, 96, "S\u00a0T\u00a0A\u00a0R\u00a0T\u00a0\u00a0\u00a0T\u00a0O\u00a0D\u00a0A\u00a0Y",
         size=7.2, color=CYAN_L, w="mono", rtl=False)
    line(page, X_R, 142, "از امروز شروع کن", size=30, color=WHITE, w="bl")
    rrect(page, pymupdf.Rect(X_R - 64, 166, X_R, 170), r=2, fill=CYAN_L, stroke=None)

    steps = [
        ("همین امروز", "یک ماشین مجازی Ubuntu بساز و اولین دستورها را اجرا کن."),
        ("همین هفته", "برنامهٔ روزانه را در تقویم بگذار و اولین یادداشت را بنویس."),
        ("همین ماه", "اولین پروژهٔ کوچک را مستند کن؛ حتی اگر ساده باشد."),
    ]
    y = 220
    for i, (t, d) in enumerate(steps, start=1):
        num_step(page, X_R - 14, y + 8, i, CYAN, size=8.0, r=9.5, filled=False)
        line(page, X_R - 34, y + 8, t, size=11.0, color=WHITE, w="sb")
        y = block(page, X_R - 34, y + 26, 330, d, size=9.0, color="#8FA6BF", lh=1.8) + 30

    # left emblem
    ex, ey = 128, 300
    for r_, op in ((112, 0.12), (86, 0.17), (60, 0.22)):
        arc(page, ex, ey, r_, 116, 322, CYAN_L, 0.8, op)
    total_deg, gap = 206.0, 4.0
    seg = (total_deg - 4 * gap) / 5
    a = 116.0
    for i in range(5):
        arc(page, ex, ey, 112, a, a + seg, PHASE_COLOR[i + 1], 2.6, 0.8)
        a += seg + gap
    icon(page, "shield", ex, ey - 1, 42, "#8FE7F1", 1.3, 0.9)
    icon(page, "lock", ex, ey + 3, 13, "#8FE7F1", 1.0, 0.9)
    for ang, rr in ((-38, 86), (16, 60), (60, 86)):
        aa = math.radians(ang)
        dot(page, ex + rr * math.cos(aa), ey + rr * math.sin(aa), 2.1, CYAN_L, 0.75)

    # final quote
    rrect(page, pymupdf.Rect(X_L, 470, X_R, 560), r=12, fill="#0F2340", stroke="#1D3A5C", width=0.7)
    line(page, X_R - 20, 492, "یادت باشد", size=8.0, color=CYAN_L, w="m")
    put(page, pymupdf.Rect(X_R - 20, 504, X_L + 20, 548),
        "هدف سال اول «متخصص شدن» نیست؛ «استخدام‌شدنی شدن» است. قدم‌به‌قدم، "
        "قانونی و پروژه‌محور حرکت کن — و مسیر را هر سال دوباره مرور کن.",
        size=9.4, color="#C7D6E6", lh=1.9)

    phase_strip(page, 636, )

    hline(page, X_L, X_R, 720, "#1D3A5C", 0.7)
    put(page, pymupdf.Rect(X_R - 430, 730, X_R, 762),
        "نقشهٔ راه امنیت سایبری · ویرایش دوم · بازطراحی‌شده برای خوانایی فارسی، "
        "راست‌چینی و ترکیب درست فارسی و انگلیسی.", size=7.2, color="#6D829C", lh=1.75)
    line(page, X_L + 2, 743, "هر روز یک قدم کوچک؛ ۱۲ ماه بعد تفاوت را می‌بینی.", size=8.0,
         color="#7FE3EE", w="m", align="left")
    footer(page, num, total, dark=True)
    return page
