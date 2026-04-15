"""
poster_engine.py  –  SafeVoice AI
Bold awareness poster  800 × 1120 px
Design: full-canvas, large readable text, zero wasted space
"""

from PIL import Image, ImageDraw, ImageFont
import textwrap, os, re

# ── Font paths ────────────────────────────────────────────────────────────────
_FONT_PATHS = {
    "bold": [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    ],
    "regular": [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    ],
}

def load_font(bold: bool, size: int) -> ImageFont.FreeTypeFont:
    for path in _FONT_PATHS["bold" if bold else "regular"]:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()

# ── Palettes ──────────────────────────────────────────────────────────────────
PALETTES = {
    "dark":  {
        "bg":      "#0A1628",
        "accent":  "#00D4AA",
        "accent2": "#FFD166",
        "hero":    "#142040",
        "card":    "#0F1E38",
        "card2":   "#162848",
        "white":   "#FFFFFF",
        "light":   "#BDD4F0",
        "tag_bg":  "#FFD166",
        "tag_fg":  "#0A1628",
        "stat_bg": "#00D4AA",
        "stat_fg": "#0A1628",
    },
    "vibrant": {
        "bg":      "#12003A",
        "accent":  "#FF4D8B",
        "accent2": "#FFE45E",
        "hero":    "#1E0055",
        "card":    "#1A0047",
        "card2":   "#22005A",
        "white":   "#FFFFFF",
        "light":   "#EED8FF",
        "tag_bg":  "#FF4D8B",
        "tag_fg":  "#FFFFFF",
        "stat_bg": "#FF4D8B",
        "stat_fg": "#FFFFFF",
    },
    "warm": {
        "bg":      "#180800",
        "accent":  "#FF8C00",
        "accent2": "#FFD700",
        "hero":    "#281000",
        "card":    "#1F0A00",
        "card2":   "#2A1000",
        "white":   "#FFFFFF",
        "light":   "#FFE0B0",
        "tag_bg":  "#FF8C00",
        "tag_fg":  "#180800",
        "stat_bg": "#FF8C00",
        "stat_fg": "#180800",
    },
    "neon": {
        "bg":      "#040412",
        "accent":  "#00FFD1",
        "accent2": "#FF00E5",
        "hero":    "#080820",
        "card":    "#06061A",
        "card2":   "#0A0A22",
        "white":   "#FFFFFF",
        "light":   "#B8FFF5",
        "tag_bg":  "#00FFD1",
        "tag_fg":  "#040412",
        "stat_bg": "#00FFD1",
        "stat_fg": "#040412",
    },
    "monochrome": {
        "bg":      "#0C0C0C",
        "accent":  "#FFFFFF",
        "accent2": "#CCCCCC",
        "hero":    "#181818",
        "card":    "#141414",
        "card2":   "#1C1C1C",
        "white":   "#FFFFFF",
        "light":   "#AAAAAA",
        "tag_bg":  "#FFFFFF",
        "tag_fg":  "#0C0C0C",
        "stat_bg": "#FFFFFF",
        "stat_fg": "#0C0C0C",
    },
}

def hex2rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

# ── Drawing helpers ───────────────────────────────────────────────────────────

def text_width(font, text: str) -> int:
    try:
        return int(font.getlength(text))
    except Exception:
        return len(text) * (font.size // 2)

def text_height(font, text: str = "Ag") -> int:
    try:
        bb = font.getbbox(text)
        return bb[3] - bb[1]
    except Exception:
        return font.size + 4

def draw_text_wrapped(draw, text: str, x: int, y: int,
                      font, fill, max_w: int, line_gap: int = 10) -> int:
    """Left-align wrapped text. Returns y after last line."""
    try:
        char_w = max(1, font.getlength("W"))
        chars = max(6, int(max_w / char_w))
    except Exception:
        chars = 28
    for line in textwrap.wrap(str(text), width=chars):
        draw.text((x, y), line, font=font, fill=fill)
        y += text_height(font, line) + line_gap
    return y

def draw_text_centered(draw, text: str, cx: int, y: int,
                       font, fill, max_w: int, line_gap: int = 10) -> int:
    """Center wrapped text around cx. Returns y after last line."""
    try:
        char_w = max(1, font.getlength("W"))
        chars = max(6, int(max_w / char_w))
    except Exception:
        chars = 28
    for line in textwrap.wrap(str(text), width=chars):
        w = text_width(font, line)
        draw.text((cx - w // 2, y), line, font=font, fill=fill)
        y += text_height(font, line) + line_gap
    return y

def pill(draw, x: int, y: int, label: str, font, bg, fg,
         px: int = 20, py: int = 10):
    w = text_width(font, label) + px * 2
    h = text_height(font, label) + py * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    draw.text((x + px, y + py), label, font=font, fill=fg)
    return w, h

# ── Main poster function ───────────────────────────────────────────────────────

def create_poster(data: dict, output_path: str = "poster.png") -> str:
    W, H = 800, 1120
    M = 44          # margin
    GW = W - M * 2  # grid width = 712

    mood = data.get("color_mood", "dark").lower()
    pal  = PALETTES.get(mood, PALETTES["dark"])

    BG      = hex2rgb(pal["bg"])
    ACC     = hex2rgb(pal["accent"])
    ACC2    = hex2rgb(pal["accent2"])
    HERO    = hex2rgb(pal["hero"])
    CARD    = hex2rgb(pal["card"])
    CARD2   = hex2rgb(pal["card2"])
    WHITE   = hex2rgb(pal["white"])
    LIGHT   = hex2rgb(pal["light"])
    TAGBG   = hex2rgb(pal["tag_bg"])
    TAGFG   = hex2rgb(pal["tag_fg"])
    STATBG  = hex2rgb(pal["stat_bg"])
    STATFG  = hex2rgb(pal["stat_fg"])

    # ── Content ──────────────────────────────────────────────────────────────
    title   = data.get("title",   "Awareness Matters").upper()
    tagline = data.get("tagline", "Facts you need to know")
    message = data.get("message", "This issue affects people everywhere.")
    impact  = data.get("impact",  "Millions are affected every year.")
    cta     = data.get("cta",     "Take Action Now").upper()

    # Extract stat from impact
    m_stat  = re.search(r'(\d[\d,\.]*\s*(?:million|billion|thousand|%|in\s+\d+)?)', impact, re.I)
    stat_val  = m_stat.group(1).strip() if m_stat else "1 IN 5"
    stat_rest = impact[m_stat.end():].strip(" .,–-") if m_stat else impact

    # ── Fonts  (sizes tuned for 800 px canvas) ────────────────────────────────
    f_label  = load_font(True,  24)   # section labels / pill text
    f_title  = load_font(True,  88)   # hero title
    f_body   = load_font(False, 32)   # body paragraphs   ← LARGE
    f_body_b = load_font(True,  32)   # bold body
    f_stat   = load_font(True, 112)   # huge number       ← HUGE
    f_stat_s = load_font(True,  28)   # stat sub-label
    f_cta    = load_font(True,  50)   # CTA button
    f_footer = load_font(True,  22)   # footer

    img  = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    y    = 0

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 1 – TOP BAR  (accent line + awareness label)
    # ════════════════════════════════════════════════════════════════════════
    draw.rectangle([0, 0, W, 8], fill=ACC)
    BAR_H = 60
    draw.rectangle([0, 8, W, 8 + BAR_H], fill=HERO)

    # Left: "⚠ AWARENESS" in accent
    aw_text = "⚠  AWARENESS"
    draw.text((M, 8 + (BAR_H - text_height(f_label, aw_text)) // 2),
              aw_text, font=f_label, fill=ACC)

    # Right: tagline pill
    pill_label = tagline.upper()[:46]
    pw, ph = pill(draw, 0, 0, pill_label, f_label, TAGBG, TAGFG, px=18, py=8)
    pill_x = W - M - pw
    pill_y = 8 + (BAR_H - ph) // 2
    pill(draw, pill_x, pill_y, pill_label, f_label, TAGBG, TAGFG, px=18, py=8)

    y = 8 + BAR_H

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 2 – HERO TITLE BLOCK
    # ════════════════════════════════════════════════════════════════════════
    HERO_PAD_TOP = 32
    y += HERO_PAD_TOP

    # Split title into ≤2 lines
    words = title.split()
    # Try to split roughly in half by word count
    mid = max(1, len(words) // 2)
    # But if first chunk would overflow, reduce mid
    while mid > 1 and text_width(f_title, " ".join(words[:mid])) > GW:
        mid -= 1
    l1 = " ".join(words[:mid])
    l2 = " ".join(words[mid:]) if len(words) > 1 else ""

    # Accent left bar spanning title
    bar_start = y
    draw.text((M, y), l1, font=f_title, fill=WHITE)
    y += text_height(f_title, l1) + 6
    if l2:
        draw.text((M, y), l2, font=f_title, fill=ACC)
        y += text_height(f_title, l2) + 6
    bar_end = y
    draw.rounded_rectangle([M - 14, bar_start, M - 8, bar_end], radius=3, fill=ACC2)

    y += 18

    # Divider
    draw.rectangle([M, y, W - M, y + 4], fill=ACC2)
    y += 4 + 28

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 3 – MESSAGE  "WHAT YOU NEED TO KNOW"
    # ════════════════════════════════════════════════════════════════════════
    draw.text((M, y), "WHAT YOU NEED TO KNOW", font=f_label, fill=ACC)
    y += text_height(f_label) + 14

    # Measure text lines to size card dynamically
    PAD = 26
    try:
        cw = max(1, f_body.getlength("W"))
        chars = max(8, int((GW - PAD * 2) / cw))
    except Exception:
        chars = 32
    msg_lines = textwrap.wrap(message, width=chars)
    card_h = len(msg_lines) * (text_height(f_body) + 10) + PAD * 2

    draw.rounded_rectangle([M, y, W - M, y + card_h], radius=18, fill=CARD)
    draw.rounded_rectangle([M, y, M + 8, y + card_h], radius=4, fill=ACC)
    draw_text_wrapped(draw, message, M + PAD, y + PAD, f_body, WHITE, GW - PAD * 2 - 12, line_gap=10)
    y += card_h + 28

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 4 – STAT + IMPACT  "THE IMPACT"
    # ════════════════════════════════════════════════════════════════════════
    draw.text((M, y), "THE IMPACT", font=f_label, fill=ACC2)
    y += text_height(f_label) + 14

    HALF   = (GW - 16) // 2
    STAT_H = 220

    # Left card – BIG STAT on accent bg
    sx0, sx1 = M, M + HALF
    draw.rounded_rectangle([sx0, y, sx1, y + STAT_H], radius=18, fill=STATBG)

    # Stat number – center it
    sv_w = text_width(f_stat, stat_val)
    sv_h = text_height(f_stat, stat_val)
    # Scale down if too wide
    stat_font = f_stat
    if sv_w > HALF - 20:
        stat_font = load_font(True, 72)
        sv_w = text_width(stat_font, stat_val)
        sv_h = text_height(stat_font, stat_val)

    draw.text((sx0 + (HALF - sv_w) // 2, y + 24), stat_val, font=stat_font, fill=STATFG)

    sub_label = "PEOPLE AFFECTED"
    sl_w = text_width(f_stat_s, sub_label)
    draw.text((sx0 + (HALF - sl_w) // 2, y + 24 + sv_h + 10), sub_label, font=f_stat_s, fill=STATFG)

    # Right card – impact description on dark card
    rx0 = M + HALF + 16
    rw  = GW - HALF - 16
    draw.rounded_rectangle([rx0, y, rx0 + rw, y + STAT_H], radius=18, fill=CARD2)
    draw.rounded_rectangle([rx0, y, rx0 + 8, y + STAT_H], radius=4, fill=ACC2)
    draw_text_wrapped(draw, stat_rest or impact, rx0 + 22, y + 22,
                      f_body_b, WHITE, rw - 34, line_gap=10)
    y += STAT_H + 28

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 5 – FULL IMPACT LINE  "WHY IT MATTERS"
    # ════════════════════════════════════════════════════════════════════════
    draw.text((M, y), "WHY IT MATTERS", font=f_label, fill=ACC)
    y += text_height(f_label) + 14

    try:
        cw2 = max(1, f_body.getlength("W"))
        ch2 = max(8, int(GW / cw2))
    except Exception:
        ch2 = 38
    why_lines = textwrap.wrap(impact, width=ch2)
    why_h = len(why_lines) * (text_height(f_body) + 10) + PAD * 2
    draw.rounded_rectangle([M, y, W - M, y + why_h], radius=18, fill=CARD)
    draw_text_wrapped(draw, impact, M + PAD, y + PAD, f_body, WHITE, GW - PAD * 2, line_gap=10)
    y += why_h + 28

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 6 – QUOTE STRIPE
    # ════════════════════════════════════════════════════════════════════════
    quote      = f'"{tagline}"'
    q_font     = f_body_b
    try:
        q_cw   = max(1, q_font.getlength("W"))
        q_chars = max(8, int(GW / q_cw))
    except Exception:
        q_chars = 38
    q_lines = textwrap.wrap(quote, width=q_chars)
    q_h = len(q_lines) * (text_height(q_font) + 10) + 32
    draw.rectangle([0, y, W, y + q_h], fill=ACC2)
    draw_text_centered(draw, quote, W // 2, y + 16, q_font, BG, GW, line_gap=10)
    y += q_h + 24

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 7 – CTA BUTTON
    # ════════════════════════════════════════════════════════════════════════
    CTA_H = 96
    draw.rounded_rectangle([M, y, W - M, y + CTA_H], radius=22, fill=ACC)
    cw_btn = text_width(f_cta, cta)
    ch_btn = text_height(f_cta, cta)
    draw.text((M + (GW - cw_btn) // 2, y + (CTA_H - ch_btn) // 2),
              cta, font=f_cta, fill=BG)
    y += CTA_H + 16

    # ════════════════════════════════════════════════════════════════════════
    # FOOTER  (pinned to bottom)
    # ════════════════════════════════════════════════════════════════════════
    FY = H - 56
    draw.rectangle([0, FY, W, H], fill=CARD)
    draw.rectangle([0, FY, W, FY + 4], fill=ACC)
    draw.text((M, FY + 16),
              "SAFEVOICE AI  ·  Powered by Groq + LLaMA 3.3",
              font=f_footer, fill=LIGHT)
    spread = "SPREAD AWARENESS"
    draw.text((W - M - text_width(f_footer, spread), FY + 16),
              spread, font=f_footer, fill=ACC)

    img.save(output_path, quality=96)
    return output_path


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    sample = {
        "title":      "Mental Health Awareness",
        "tagline":    "You are not alone",
        "message":    "Mental health affects how we think, feel, and act. One in five people will experience a mental health condition this year. Open conversations save lives.",
        "impact":     "1 in 5 people live with a mental health condition. Yet 75% receive no treatment at all.",
        "cta":        "Start the Conversation",
        "color_mood": "dark",
    }
    out = create_poster(sample, "/tmp/test_poster.png")
    print(f"Saved → {out}")