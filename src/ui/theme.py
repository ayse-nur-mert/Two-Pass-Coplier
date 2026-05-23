"""Dark theme constants and ttk styling for the compiler UI."""

from tkinter import ttk

COLORS = {
    "bg": "#1e1e1e",
    "surface": "#252526",
    "elevated": "#2d2d30",
    "border": "#3c3c3c",
    "focus": "#007acc",
    "text": "#d4d4d4",
    "muted": "#858585",
    "accent": "#0e639c",
    "accent_hover": "#1177bb",
    "success": "#4ec9b0",
    "error": "#f14c4c",
    "error_bg": "#3a1f1f",
    "shadow": "#181818",
    "editor_bg": "#1e1e1e",
    "selection": "#094771",
    "keyword": "#569cd6",
    "string": "#ce9178",
    "number": "#b5cea8",
    "operator": "#d4d4d4",
    "table_zebra": "#2a2d2e",
}

FONTS = {
    "ui": ("Segoe UI", 10),
    "ui_bold": ("Segoe UI", 10, "bold"),
    "heading": ("Segoe UI", 9, "bold"),
    "code": ("Consolas", 12),
    "code_sm": ("Consolas", 11),
    "gutter": ("Consolas", 12),
}


def apply_root_theme(root) -> None:
    root.configure(bg=COLORS["bg"])


def configure_ttk_styles() -> ttk.Style:
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(".", background=COLORS["bg"], foreground=COLORS["text"], font=FONTS["ui"])
    style.configure("TFrame", background=COLORS["bg"])
    style.configure("Card.TFrame", background=COLORS["surface"])

    style.configure(
        "TPanedwindow",
        background=COLORS["bg"],
    )
    style.configure(
        "Sash",
        background=COLORS["border"],
        sashthickness=6,
    )

    style.configure(
        "TNotebook",
        background=COLORS["surface"],
        borderwidth=0,
        tabmargins=[2, 4, 2, 0],
    )
    style.configure(
        "TNotebook.Tab",
        background=COLORS["elevated"],
        foreground=COLORS["muted"],
        padding=[14, 8],
        font=FONTS["ui"],
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", COLORS["surface"])],
        foreground=[("selected", COLORS["text"])],
    )

    style.configure(
        "Treeview",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        fieldbackground=COLORS["surface"],
        borderwidth=0,
        rowheight=28,
        font=FONTS["code_sm"],
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["elevated"],
        foreground=COLORS["muted"],
        relief="flat",
        font=FONTS["ui_bold"],
    )
    style.map(
        "Treeview",
        background=[("selected", COLORS["selection"])],
        foreground=[("selected", COLORS["text"])],
    )

    style.configure(
        "Vertical.TScrollbar",
        background=COLORS["elevated"],
        troughcolor=COLORS["surface"],
        borderwidth=0,
        arrowsize=12,
    )

    return style
