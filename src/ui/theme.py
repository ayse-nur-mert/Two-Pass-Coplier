"""Light theme constants and ttk styling for the compiler UI."""

from tkinter import ttk

COLORS = {
    "bg": "#f3f3f3",
    "surface": "#ffffff",
    "elevated": "#f0f0f0",
    "border": "#d4d4d4",
    "focus": "#0078d4",
    "text": "#1e1e1e",
    "muted": "#6e6e6e",
    "accent": "#0078d4",
    "accent_hover": "#106ebe",
    "success": "#107c10",
    "error": "#c42b1c",
    "error_bg": "#fde7e9",
    "shadow": "#e0e0e0",
    "editor_bg": "#ffffff",
    "selection": "#cce8ff",
    "keyword": "#0000ff",
    "string": "#a31515",
    "number": "#098658",
    "operator": "#1e1e1e",
    "table_zebra": "#f7f7f7",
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

    style.configure("TPanedwindow", background=COLORS["bg"])
    style.configure("Sash", background=COLORS["border"], sashthickness=6)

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
        foreground=COLORS["text"],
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
    style.configure(
        "Horizontal.TScrollbar",
        background=COLORS["elevated"],
        troughcolor=COLORS["surface"],
        borderwidth=0,
        arrowsize=12,
    )

    return style
