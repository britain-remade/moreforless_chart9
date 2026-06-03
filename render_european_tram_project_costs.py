from __future__ import annotations

import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SCRIPT_DIR = Path(__file__).resolve().parent
ENERGY_DIR = SCRIPT_DIR.parent.parent

DATA_PATH = SCRIPT_DIR / "data-EjRcw.csv"
OUTPUT_PNG_WITH_LOGOS = SCRIPT_DIR / "european-tram-project-costs-britain-remade.png"
OUTPUT_PNG_NO_LOGOS = SCRIPT_DIR / "european-tram-project-costs-britain-remade-no-logos.png"
LOGO_PNG_PATH = SCRIPT_DIR / "assets" / "brm-logo.png"
CBP_LOGO_PATH = SCRIPT_DIR / "assets" / "cbp-logo-compact.png"
FONT_DIR = ENERGY_DIR / "brand-assets" / "fonts"

CANVAS_W = 1800
CANVAS_H = 980

BR_BLUE = "#2161FF"
BR_NAVY = "#000032"
BR_BLACK = "#111111"
BR_WHITE = "#FFFFFF"
TEXT_GREY = "#5B5F69"
GRID_GREY = "#D9DDE6"
MUTED_BAR = "#DCE7FF"

FONT_FILES = {
    "heavy": FONT_DIR / "FSElliot-Heavy.otf",
    "bold": FONT_DIR / "FSElliot-Bold.otf",
    "regular": FONT_DIR / "FSElliot.otf",
    "italic": FONT_DIR / "FSElliot-Italic.otf",
}


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_FILES[weight]), size)


def text_bbox(font_obj: ImageFont.FreeTypeFont, text: str) -> tuple[int, int, int, int]:
    return font_obj.getbbox(text)


def text_size(font_obj: ImageFont.FreeTypeFont, text: str) -> tuple[int, int]:
    bbox = text_bbox(font_obj, text)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_text_from_top(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    font_obj: ImageFont.FreeTypeFont,
    fill: str,
    anchor: str = "la",
) -> None:
    bbox = text_bbox(font_obj, text)
    width = bbox[2] - bbox[0]
    if anchor == "ra":
        x -= width
    elif anchor == "ca":
        x -= width / 2
    draw.text((x - bbox[0], y - bbox[1]), text, font=font_obj, fill=fill)


def wrap_text(text: str, font_obj: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if text_size(font_obj, trial)[0] <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def load_rows() -> list[dict[str, float | str | bool]]:
    rows: list[dict[str, float | str | bool]] = []
    with DATA_PATH.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append(
                {
                    "project": row["Project"].strip(),
                    "country": row["Country"].strip(),
                    "value": float(row["Cost per mile (£m)"]),
                    "is_uk": row["In UK?"].strip().lower() == "yes",
                }
            )
    return sorted(rows, key=lambda item: float(item["value"]), reverse=True)


def non_white_bbox(image: Image.Image) -> tuple[int, int, int, int] | None:
    pixels = image.convert("RGBA")
    xs: list[int] = []
    ys: list[int] = []
    for y in range(pixels.height):
        for x in range(pixels.width):
            r, g, b, alpha = pixels.getpixel((x, y))
            if alpha > 0 and min(r, g, b) < 245:
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def paste_logo(canvas: Image.Image) -> None:
    cbp_logo = Image.open(CBP_LOGO_PATH).convert("RGBA")
    brm_logo = Image.open(LOGO_PNG_PATH).convert("RGBA")

    cbp_bbox = non_white_bbox(cbp_logo)
    if cbp_bbox:
        cbp_logo = cbp_logo.crop(cbp_bbox)

    cbp_target_w = 230
    cbp_scale = cbp_target_w / cbp_logo.width
    cbp_target_h = int(cbp_logo.height * cbp_scale)
    cbp_resized = cbp_logo.resize((cbp_target_w, cbp_target_h), Image.LANCZOS)

    brm_target_w = 205
    brm_scale = brm_target_w / brm_logo.width
    brm_target_h = int(brm_logo.height * brm_scale)
    brm_resized = brm_logo.resize((brm_target_w, brm_target_h), Image.LANCZOS)

    logo_center_y = CANVAS_H - 62
    brm_x = CANVAS_W - brm_target_w - 72
    brm_y = int(logo_center_y - (brm_target_h / 2))
    cbp_x = brm_x - cbp_target_w - 56
    cbp_y = int(logo_center_y - (cbp_target_h / 2))
    canvas.alpha_composite(cbp_resized, (cbp_x, cbp_y))
    canvas.alpha_composite(brm_resized, (brm_x, brm_y))


def render(include_logos: bool = True) -> None:
    rows = load_rows()
    canvas_h = CANVAS_H if include_logos else 870
    canvas = Image.new("RGBA", (CANVAS_W, canvas_h), BR_WHITE)
    draw = ImageDraw.Draw(canvas)

    fonts = {
        "title": font("heavy", 47),
        "subtitle": font("regular", 24),
        "legend": font("bold", 18),
        "label": font("regular", 20),
        "label_bold": font("bold", 20),
        "value": font("bold", 18),
        "tick": font("regular", 17),
        "note": font("italic", 17),
        "source": font("regular", 16),
    }

    title = "Five of the fifteen most expensive European tram projects are British"
    subtitle = "Top 15 tram and light-rail projects in Western Europe by cost per mile of new track."
    note = "Excludes extensions shorter than 5 km, whose per-mile metric is distorted by fixed costs."
    source = "Source: Britain Remade Infrastructure Cost Database; CBP analysis."

    draw_text_from_top(draw, 72, 54, title, fonts["title"], BR_BLACK)
    draw_text_from_top(draw, 72, 114, subtitle, fonts["subtitle"], BR_BLACK)

    legend_y = 158
    draw.rectangle((72, legend_y + 1, 90, legend_y + 19), fill=MUTED_BAR)
    draw_text_from_top(draw, 98, legend_y, "Other country", fonts["legend"], BR_NAVY)
    draw.rectangle((222, legend_y + 1, 240, legend_y + 19), fill=BR_BLUE)
    draw_text_from_top(draw, 248, legend_y, "UK", fonts["legend"], BR_NAVY)

    plot_left = 430
    plot_right = 1710
    plot_top = 205
    bar_h = 28
    row_gap = 10
    plot_w = plot_right - plot_left
    x_max = 150
    ticks = list(range(0, 151, 10))

    def map_x(value: float) -> float:
        return plot_left + (value / x_max) * plot_w

    chart_bottom = plot_top + (len(rows) * (bar_h + row_gap)) - row_gap
    for tick in ticks:
        x = map_x(tick)
        draw.line((x, plot_top - 10, x, chart_bottom + 6), fill=GRID_GREY, width=1)
        draw_text_from_top(draw, x, plot_top - 36, f"£{tick}m", fonts["tick"], TEXT_GREY, anchor="ca")

    for index, row in enumerate(rows):
        project = str(row["project"])
        value = float(row["value"])
        is_uk = bool(row["is_uk"])
        y = plot_top + (index * (bar_h + row_gap))
        bar_w = map_x(value) - plot_left
        bar_color = BR_BLUE if is_uk else MUTED_BAR
        label_font = fonts["label_bold"] if is_uk else fonts["label"]
        label_color = BR_BLUE if is_uk else BR_NAVY
        value_color = BR_WHITE if is_uk else BR_NAVY

        label_y = y + ((bar_h - text_size(label_font, project)[1]) / 2)
        draw_text_from_top(draw, plot_left - 20, label_y, project, label_font, label_color, anchor="ra")

        draw.rectangle((plot_left, y, plot_left + bar_w, y + bar_h), fill=bar_color)

        value_label = f"£{value:.1f}m"
        value_w, value_h = text_size(fonts["value"], value_label)
        if bar_w > value_w + 24:
            value_x = plot_left + bar_w - 10
            anchor = "ra"
        else:
            value_x = plot_left + bar_w + 8
            anchor = "la"
            value_color = BR_NAVY

        draw_text_from_top(
            draw,
            value_x,
            y + ((bar_h - value_h) / 2),
            value_label,
            fonts["value"],
            value_color,
            anchor=anchor,
        )

    footer_top = chart_bottom + 30
    for offset, line in enumerate(wrap_text(note, fonts["note"], 1030)):
        draw_text_from_top(draw, 72, footer_top + (offset * 21), line, fonts["note"], TEXT_GREY)

    source_y = footer_top + 28
    for offset, line in enumerate(wrap_text(source, fonts["source"], 1030)):
        draw_text_from_top(draw, 72, source_y + (offset * 20), line, fonts["source"], TEXT_GREY)

    output_path = OUTPUT_PNG_WITH_LOGOS if include_logos else OUTPUT_PNG_NO_LOGOS
    if include_logos:
        paste_logo(canvas)
    canvas.save(output_path)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    render(include_logos=True)
    render(include_logos=False)
