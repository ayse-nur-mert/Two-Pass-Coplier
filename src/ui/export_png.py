"""PNG export for AST graph and token stream (requires Pillow)."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from tkinter import ttk

from src.parser.ast import ASTNode
from src.ui.ast_canvas import (
    MARGIN,
    NODE_H,
    RADIUS,
    _LayoutNode,
    _assign_positions,
    _build_layout,
    _collect,
)
from src.ui.theme import COLORS

EXPORT_SCALE = 2
_CELL_PAD_X = 14
_CELL_PAD_Y = 10
_HEADER_H = 36
_ROW_H = 30
_TITLE_H = 44


class PillowRequiredError(ImportError):
    pass


def _pillow():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise PillowRequiredError(
            "PNG export requires Pillow. Install with: pip install Pillow"
        ) from exc
    return Image, ImageDraw, ImageFont


def _font(size: int, bold: bool = False):
    Image, _, ImageFont = _pillow()
    paths = [
        Path("C:/Windows/Fonts/consola.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf") if bold else Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if bold else Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in paths:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _layout_size(root: ASTNode, measure: Callable[[str], int]) -> tuple[list[_LayoutNode], int, int]:
    layout = _build_layout(root, measure)
    _assign_positions(layout, depth=0, x_start=MARGIN)
    nodes = _collect(layout)
    width = int(max(n.x + n.width for n in nodes) + MARGIN)
    height = int(max(n.bottom_y for n in nodes) + MARGIN)
    return nodes, max(width, 200), max(height, 120)


def export_ast_png(root: ASTNode, filepath: str, *, scale: int = EXPORT_SCALE) -> None:
    """Render the full AST to a high-resolution PNG file."""
    Image, ImageDraw, _ = _pillow()
    label_font = _font(11)
    nodes, width, height = _layout_size(root, lambda s: _text_width_pil(s, label_font))

    img_w = width * scale
    img_h = height * scale
    img = Image.new("RGB", (img_w, img_h), COLORS["surface"])
    draw = ImageDraw.Draw(img)

    draw_font = _font(11 * scale)
    edge_color = COLORS["border"]

    for parent in nodes:
        for child in parent.children:
            draw.line(
                (
                    parent.center_x * scale,
                    parent.bottom_y * scale,
                    child.center_x * scale,
                    child.y * scale,
                ),
                fill=edge_color,
                width=max(1, scale),
            )

    for ln in nodes:
        x1 = ln.x * scale
        y1 = ln.y * scale
        x2 = (ln.x + ln.width) * scale
        y2 = (ln.y + NODE_H) * scale
        r = RADIUS * scale
        draw.rounded_rectangle(
            (x1, y1, x2, y2),
            radius=r,
            fill=COLORS["elevated"],
            outline=COLORS["border"],
            width=max(1, scale),
        )
        text = ln.label
        bbox = draw.textbbox((0, 0), text, font=draw_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (x1 + x2 - tw) / 2
        ty = (y1 + y2 - th) / 2
        draw.text((tx, ty), text, fill=COLORS["text"], font=draw_font)

    img.save(filepath, format="PNG", optimize=True)


def export_token_stream_png(tree: ttk.Treeview, filepath: str, *, scale: int = EXPORT_SCALE) -> None:
    """Render all token rows from a Treeview to a PNG table."""
    Image, ImageDraw, _ = _pillow()

    columns = list(tree["columns"])
    headers = [tree.heading(c)["text"] for c in columns]
    rows = [list(tree.item(item, "values")) for item in tree.get_children()]
    if not rows:
        raise ValueError("Token stream is empty. Run Lexer first.")

    body_font = _font(11 * scale)
    header_font = _font(11 * scale, bold=True)
    title_font = _font(13 * scale, bold=True)

    col_widths: list[int] = []
    for col_idx, header in enumerate(headers):
        texts = [header] + [str(row[col_idx]) if col_idx < len(row) else "" for row in rows]
        max_w = max(_text_width_pil(t, header_font if i == 0 else body_font) for i, t in enumerate(texts))
        col_widths.append(max_w + _CELL_PAD_X * 2 * scale)

    table_w = sum(col_widths) + scale
    table_h = _TITLE_H * scale + _HEADER_H * scale + len(rows) * _ROW_H * scale + scale * 2

    img = Image.new("RGB", (table_w + scale * 4, table_h + scale * 4), COLORS["surface"])
    draw = ImageDraw.Draw(img)
    ox, oy = scale * 2, scale * 2

    draw.text((ox, oy), "Token Stream", fill=COLORS["text"], font=title_font)
    y = oy + _TITLE_H * scale

    x = ox
    for i, header in enumerate(headers):
        w = col_widths[i]
        draw.rectangle((x, y, x + w, y + _HEADER_H * scale), fill=COLORS["elevated"], outline=COLORS["border"])
        _draw_centered_text(draw, header, x, y, w, _HEADER_H * scale, header_font, COLORS["text"])
        x += w

    y += _HEADER_H * scale
    for row_idx, row in enumerate(rows):
        fill = COLORS["table_zebra"] if row_idx % 2 else COLORS["surface"]
        x = ox
        for col_idx, header in enumerate(headers):
            w = col_widths[col_idx]
            draw.rectangle((x, y, x + w, y + _ROW_H * scale), fill=fill, outline=COLORS["border"])
            cell = str(row[col_idx]) if col_idx < len(row) else ""
            _draw_centered_text(draw, cell, x, y, w, _ROW_H * scale, body_font, COLORS["text"])
            x += w
        y += _ROW_H * scale

    draw.rectangle((ox, oy + _TITLE_H * scale, ox + table_w, y), outline=COLORS["border"], width=max(1, scale))
    img.save(filepath, format="PNG", optimize=True)


def _text_width_pil(text: str, font) -> int:
    Image, ImageDraw, _ = _pillow()
    draw = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def _draw_centered_text(draw, text: str, x: int, y: int, w: int, h: int, font, fill: str) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((x + (w - tw) / 2, y + (h - th) / 2), text, fill=fill, font=font)
