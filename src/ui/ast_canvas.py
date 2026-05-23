"""Graphical AST renderer using Tkinter Canvas."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from dataclasses import dataclass, field
from tkinter import font as tkfont, ttk

from src.parser.ast import ASTNode
from src.ui.theme import COLORS, FONTS

NODE_H = 34
V_GAP = 40
H_GAP = 28
MARGIN = 28
RADIUS = 8

NO_AST_MESSAGE = "No AST available. Run Parser first."


@dataclass
class _LayoutNode:
    ast: ASTNode
    label: str
    width: float
    children: list[_LayoutNode] = field(default_factory=list)
    x: float = 0.0
    y: float = 0.0

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def bottom_y(self) -> float:
        return self.y + NODE_H


class AstGraphView(tk.Frame):
    """Scrollable canvas that draws an AST as boxes and connecting lines."""

    def __init__(self, parent: tk.Misc, **kwargs) -> None:
        super().__init__(parent, bg=COLORS["surface"], **kwargs)

        self._label_font = tkfont.Font(font=FONTS["code_sm"])
        self._message_font = tkfont.Font(font=FONTS["ui"])

        container = tk.Frame(self, bg=COLORS["surface"])
        container.pack(fill=tk.BOTH, expand=True)

        self._vscroll = ttk.Scrollbar(container, orient=tk.VERTICAL)
        self._vscroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._hscroll = ttk.Scrollbar(container, orient=tk.HORIZONTAL)
        self._hscroll.pack(side=tk.BOTTOM, fill=tk.X)

        self.canvas = tk.Canvas(
            container,
            bg=COLORS["surface"],
            highlightthickness=0,
            borderwidth=0,
            xscrollcommand=self._hscroll.set,
            yscrollcommand=self._vscroll.set,
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._vscroll.configure(command=self.canvas.yview)
        self._hscroll.configure(command=self.canvas.xview)

        self.canvas.bind("<Enter>", self._bind_wheel)
        self.canvas.bind("<Leave>", self._unbind_wheel)

    def _bind_wheel(self, _event: tk.Event) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_wheel(self, _event: tk.Event) -> None:
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event: tk.Event) -> None:
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def render(self, root: ASTNode | None) -> None:
        self.canvas.delete("all")
        if root is None:
            self._draw_message(NO_AST_MESSAGE)
            self.canvas.configure(scrollregion=(0, 0, 400, 200))
            return

        layout = _build_layout(root, self._label_font.measure)
        _assign_positions(layout, depth=0, x_start=MARGIN)
        nodes = _collect(layout)

        max_x = max(n.x + n.width for n in nodes) + MARGIN
        max_y = max(n.bottom_y for n in nodes) + MARGIN

        for parent in nodes:
            for child in parent.children:
                self.canvas.create_line(
                    parent.center_x,
                    parent.bottom_y,
                    child.center_x,
                    child.y,
                    fill=COLORS["muted"],
                    width=1,
                    tags="edge",
                )

        for ln in nodes:
            self._draw_node(ln)

        self.canvas.configure(scrollregion=(0, 0, max(max_x, 400), max(max_y, 300)))

    def show_message(self, message: str) -> None:
        self.canvas.delete("all")
        self._draw_message(message)
        self.canvas.configure(scrollregion=(0, 0, 400, 200))

    def _draw_message(self, message: str) -> None:
        self.canvas.create_text(
            200,
            80,
            text=message,
            fill=COLORS["muted"],
            font=self._message_font,
            width=360,
            justify=tk.CENTER,
            tags="message",
        )

    def _draw_node(self, ln: _LayoutNode) -> None:
        x1, y1 = ln.x, ln.y
        x2, y2 = ln.x + ln.width, ln.y + NODE_H
        self._round_rect(
            x1,
            y1,
            x2,
            y2,
            RADIUS,
            fill=COLORS["elevated"],
            outline=COLORS["border"],
            width=1,
        )
        self.canvas.create_text(
            ln.center_x,
            ln.y + NODE_H / 2,
            text=ln.label,
            fill=COLORS["text"],
            font=self._label_font,
            tags="node",
        )

    def _round_rect(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        r: float,
        **kwargs,
    ) -> None:
        r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
        kw = {k: v for k, v in kwargs.items() if k != "outline"}
        outline = kwargs.get("outline", COLORS["border"])
        width = kwargs.get("width", 1)

        self.canvas.create_arc(
            x1, y1, x1 + 2 * r, y1 + 2 * r, start=90, extent=90, style=tk.PIESLICE, **kw
        )
        self.canvas.create_arc(
            x2 - 2 * r, y1, x2, y1 + 2 * r, start=0, extent=90, style=tk.PIESLICE, **kw
        )
        self.canvas.create_arc(
            x2 - 2 * r, y2 - 2 * r, x2, y2, start=270, extent=90, style=tk.PIESLICE, **kw
        )
        self.canvas.create_arc(
            x1, y2 - 2 * r, x1 + 2 * r, y2, start=180, extent=90, style=tk.PIESLICE, **kw
        )
        self.canvas.create_rectangle(x1 + r, y1, x2 - r, y2, **kw)
        self.canvas.create_rectangle(x1, y1 + r, x2, y2 - r, **kw)
        self.canvas.create_rectangle(
            x1, y1, x2, y2, outline=outline, width=width, fill="", tags="node"
        )


def _ast_children(node: ASTNode) -> list[ASTNode]:
    return [c for c in node.children() if isinstance(c, ASTNode)]


def _build_layout(node: ASTNode, measure: Callable[[str], int]) -> _LayoutNode:
    label = node.node_type()
    width = float(max(72, measure(label) + 24))
    children = [_build_layout(c, measure) for c in _ast_children(node)]
    return _LayoutNode(ast=node, label=label, width=width, children=children)


def _assign_positions(ln: _LayoutNode, depth: int, x_start: float) -> float:
    ln.y = depth * (NODE_H + V_GAP)

    if not ln.children:
        ln.x = x_start
        return ln.width

    x = x_start
    for child in ln.children:
        child_w = _assign_positions(child, depth + 1, x)
        x += child_w + H_GAP

    total_w = x - x_start - H_GAP
    ln.x = x_start + total_w / 2 - ln.width / 2
    return max(ln.width, total_w)


def _collect(ln: _LayoutNode) -> list[_LayoutNode]:
    nodes = [ln]
    for child in ln.children:
        nodes.extend(_collect(child))
    return nodes
