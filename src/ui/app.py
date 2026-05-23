import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from src.compiler import run_lexer, run_parser
from src.errors import CompilerError, ErrorKind
from src.lexer.token import KEYWORDS, Token
from src.parser.ast import ASTNode
from src.ui.ast_canvas import NO_AST_MESSAGE, AstGraphView
from src.ui.export_png import PillowRequiredError, export_ast_png, export_token_stream_png
from src.ui.theme import COLORS, FONTS, apply_root_theme, configure_ttk_styles

_DEFAULT_SOURCE = """int x;
int y;
float result;
x = 10;
y = 3;
result = x + y * 2;
if (result > 15) {
print("Result is large");
} else {
print("Result is small");
}
while (x > 0) {
x = x - 1;
}
"""

_ERROR_KIND_LABEL = {
    ErrorKind.LEXICAL: "Lexical Error",
    ErrorKind.SYNTAX: "Syntax Error",
    ErrorKind.SEMANTIC: "Semantic Error",
}


class Card(tk.Frame):
    """Surface panel with border and optional title."""

    def __init__(self, parent: tk.Misc, title: str | None = None, **kwargs) -> None:
        super().__init__(parent, bg=COLORS["bg"], **kwargs)
        shadow = tk.Frame(self, bg=COLORS["shadow"])
        shadow.pack(fill=tk.BOTH, expand=True)

        border_wrap = tk.Frame(shadow, bg=COLORS["border"])
        border_wrap.pack(fill=tk.BOTH, expand=True, padx=0, pady=(0, 2))

        self._inner = tk.Frame(border_wrap, bg=COLORS["surface"])
        self._inner.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        if title:
            tk.Label(
                self._inner,
                text=title.upper(),
                bg=COLORS["surface"],
                fg=COLORS["muted"],
                font=FONTS["heading"],
            ).pack(anchor=tk.W, padx=12, pady=(10, 4))

        self.body = tk.Frame(self._inner, bg=COLORS["surface"])
        self.body.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))


class CodeEditor(tk.Frame):
    """Source editor with line-number gutter and syntax highlighting."""

    def __init__(self, parent: tk.Misc, **kwargs) -> None:
        super().__init__(parent, bg=COLORS["surface"], **kwargs)

        row = tk.Frame(self, bg=COLORS["surface"])
        row.pack(fill=tk.BOTH, expand=True)

        self.gutter = tk.Text(
            row,
            width=4,
            padx=6,
            pady=8,
            takefocus=False,
            borderwidth=0,
            highlightthickness=0,
            bg=COLORS["elevated"],
            fg=COLORS["muted"],
            font=FONTS["gutter"],
            state=tk.DISABLED,
            cursor="arrow",
        )
        self.gutter.pack(side=tk.LEFT, fill=tk.Y)

        editor_frame = tk.Frame(row, bg=COLORS["editor_bg"])
        editor_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.scrollbar = ttk.Scrollbar(editor_frame, orient=tk.VERTICAL)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.text = tk.Text(
            editor_frame,
            wrap=tk.NONE,
            undo=True,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["focus"],
            bg=COLORS["editor_bg"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            selectbackground=COLORS["selection"],
            font=FONTS["code"],
            padx=8,
            pady=8,
            yscrollcommand=self._on_scroll,
        )
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.configure(command=self.text.yview)

        self._configure_tags()
        self.text.bind("<KeyRelease>", self._on_change)
        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<Button-1>", lambda _e: self.text.after_idle(self._sync_gutter_scroll))

    def _configure_tags(self) -> None:
        self.text.tag_configure("keyword", foreground=COLORS["keyword"])
        self.text.tag_configure("string", foreground=COLORS["string"])
        self.text.tag_configure("number", foreground=COLORS["number"])
        self.text.tag_configure("operator", foreground=COLORS["operator"])

    def _on_scroll(self, first: str, last: str) -> None:
        self.scrollbar.set(first, last)
        self.gutter.yview_moveto(first)

    def _sync_gutter_scroll(self) -> None:
        self.gutter.yview_moveto(self.text.yview()[0])

    def _on_modified(self, _event=None) -> None:
        if self.text.edit_modified():
            self.text.edit_modified(False)
            self._on_change()

    def _on_change(self, _event=None) -> None:
        self._update_gutter()
        self._apply_syntax_highlight()

    def _update_gutter(self) -> None:
        end_index = self.text.index("end-1c")
        line_count = int(end_index.split(".")[0])
        numbers = "\n".join(str(i) for i in range(1, max(line_count, 1) + 1))
        self.gutter.configure(state=tk.NORMAL)
        self.gutter.delete("1.0", tk.END)
        self.gutter.insert("1.0", numbers)
        self.gutter.configure(state=tk.DISABLED)
        self._sync_gutter_scroll()

    def _apply_syntax_highlight(self) -> None:
        for tag in ("keyword", "string", "number", "operator"):
            self.text.tag_remove(tag, "1.0", tk.END)

        content = self.text.get("1.0", "end-1c")
        if not content:
            return

        for match in re.finditer(r'"[^"\n]*"', content):
            self._tag_range(match.start(), match.end(), "string")

        for match in re.finditer(r"\b\d+\.\d+\b", content):
            self._tag_range(match.start(), match.end(), "number")

        for match in re.finditer(r"\b\d+\b", content):
            self._tag_range(match.start(), match.end(), "number")

        for kw in KEYWORDS:
            for match in re.finditer(rf"\b{re.escape(kw)}\b", content):
                self._tag_range(match.start(), match.end(), "keyword")

        for match in re.finditer(r"(==|!=|<=|>=|&&|\|\||[=+\-*/<>])", content):
            self._tag_range(match.start(), match.end(), "operator")

    def _tag_range(self, start: int, end: int, tag: str) -> None:
        start_idx = self._offset_to_index(start)
        end_idx = self._offset_to_index(end)
        self.text.tag_add(tag, start_idx, end_idx)

    def _offset_to_index(self, offset: int) -> str:
        content = self.text.get("1.0", "end-1c")
        if offset <= 0:
            return "1.0"
        before = content[:offset]
        line = before.count("\n") + 1
        last_nl = before.rfind("\n")
        col = offset if last_nl < 0 else offset - last_nl - 1
        return f"{line}.{col}"

    def get_source(self) -> str:
        return self.text.get("1.0", tk.END)

    def set_source(self, source: str) -> None:
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", source)
        self._on_change()

    def clear(self) -> None:
        self.text.delete("1.0", tk.END)
        self._on_change()


class CompilerApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Two-Pass Compiler Studio")
        self.root.geometry("1200x760")
        self.root.minsize(900, 560)

        apply_root_theme(self.root)
        configure_ttk_styles()

        self._lexer = None
        self._ast_root: ASTNode | None = None
        self._lexer_errors: list[CompilerError] = []
        self._parser_errors: list[CompilerError] = []

        self._build_ui()
        self._editor.set_source(_DEFAULT_SOURCE)

    def _build_ui(self) -> None:
        self._build_toolbar()

        paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        left_card = Card(paned, title="Source")
        paned.add(left_card, weight=42)
        self._editor = CodeEditor(left_card.body)
        self._editor.pack(fill=tk.BOTH, expand=True)

        right_card = Card(paned, title="Analysis")
        paned.add(right_card, weight=58)

        self._notebook = ttk.Notebook(right_card.body)
        self._notebook.pack(fill=tk.BOTH, expand=True)

        self._tab_tokens = self._make_tree_tab(
            "Token Stream",
            columns=("#", "line", "col", "type", "lexeme"),
            headings=("#", "Line", "Col", "Type", "Lexeme"),
            widths=(40, 50, 50, 140, 200),
        )
        self._tab_symbols = self._make_tree_tab(
            "Symbol Table",
            columns=("name", "type", "scope", "memory", "line"),
            headings=("Name", "Type", "Scope", "Memory", "Line"),
            widths=(120, 80, 80, 80, 50),
        )
        self._ast_tab_frame, self._ast_text = self._make_ast_tab()
        self._tab_errors_frame = ttk.Frame(self._notebook)
        self._notebook.add(self._tab_errors_frame, text="Errors")
        self._build_error_panel(self._tab_errors_frame)

    def _build_toolbar(self) -> None:
        bar = tk.Frame(self.root, bg=COLORS["elevated"], height=52)
        bar.pack(fill=tk.X, padx=12, pady=(12, 8))
        bar.pack_propagate(False)

        btn_frame = tk.Frame(bar, bg=COLORS["elevated"])
        btn_frame.pack(side=tk.LEFT, padx=8, pady=8)

        self._btn_open = self._toolbar_button(btn_frame, "Open File", self._open_file, primary=False)
        self._btn_open.pack(side=tk.LEFT, padx=(0, 6))

        self._btn_lexer = self._toolbar_button(btn_frame, "Run Lexer", self._run_lexer, primary=True)
        self._btn_lexer.pack(side=tk.LEFT, padx=4)

        self._btn_parser = self._toolbar_button(btn_frame, "Run Parser", self._run_parser, primary=True)
        self._btn_parser.pack(side=tk.LEFT, padx=4)

        self._btn_clear = self._toolbar_button(btn_frame, "Clear", self._clear_all, primary=False)
        self._btn_clear.pack(side=tk.LEFT, padx=(12, 0))

        export_frame = tk.Frame(bar, bg=COLORS["elevated"])
        export_frame.pack(side=tk.LEFT, padx=(16, 0))

        self._btn_export_ast = self._toolbar_button(
            export_frame, "Export AST Graph", self._export_ast_graph, primary=False
        )
        self._btn_export_ast.pack(side=tk.LEFT, padx=4)

        self._btn_export_tokens = self._toolbar_button(
            export_frame, "Export Token Stream", self._export_token_stream, primary=False
        )
        self._btn_export_tokens.pack(side=tk.LEFT, padx=4)

        status_frame = tk.Frame(bar, bg=COLORS["elevated"])
        status_frame.pack(side=tk.RIGHT, padx=12)

        self._pass1_dot = tk.Label(status_frame, text="●", fg=COLORS["muted"], bg=COLORS["elevated"], font=FONTS["ui"])
        self._pass1_dot.pack(side=tk.LEFT)
        tk.Label(status_frame, text="Pass 1", bg=COLORS["elevated"], fg=COLORS["muted"], font=FONTS["ui"]).pack(
            side=tk.LEFT, padx=(2, 12)
        )

        self._pass2_dot = tk.Label(status_frame, text="●", fg=COLORS["muted"], bg=COLORS["elevated"], font=FONTS["ui"])
        self._pass2_dot.pack(side=tk.LEFT)
        tk.Label(status_frame, text="Pass 2", bg=COLORS["elevated"], fg=COLORS["muted"], font=FONTS["ui"]).pack(
            side=tk.LEFT, padx=(2, 12)
        )

        self._status = tk.Label(
            status_frame,
            text="Ready",
            bg=COLORS["elevated"],
            fg=COLORS["success"],
            font=FONTS["ui_bold"],
        )
        self._status.pack(side=tk.LEFT, padx=(8, 0))

    def _toolbar_button(
        self, parent: tk.Misc, text: str, command, *, primary: bool
    ) -> tk.Button:
        if primary:
            return tk.Button(
                parent,
                text=text,
                command=command,
                bg=COLORS["accent"],
                fg="#ffffff",
                activebackground=COLORS["accent_hover"],
                activeforeground="#ffffff",
                relief=tk.FLAT,
                padx=14,
                pady=6,
                font=FONTS["ui"],
                cursor="hand2",
                borderwidth=0,
            )
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=COLORS["elevated"],
            fg=COLORS["text"],
            activebackground=COLORS["border"],
            activeforeground=COLORS["text"],
            relief=tk.FLAT,
            padx=14,
            pady=6,
            font=FONTS["ui"],
            cursor="hand2",
            borderwidth=1,
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )

    def _make_tree_tab(
        self,
        title: str,
        *,
        columns: tuple[str, ...],
        headings: tuple[str, ...],
        widths: tuple[int, ...],
    ) -> ttk.Treeview:
        frame = ttk.Frame(self._notebook)
        self._notebook.add(frame, text=title)

        tree_frame = ttk.Frame(frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        yscroll = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)

        tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            yscrollcommand=yscroll.set,
        )
        yscroll.configure(command=tree.yview)
        tree.pack(fill=tk.BOTH, expand=True)

        for col, heading, width in zip(columns, headings, widths, strict=True):
            tree.heading(col, text=heading)
            tree.column(col, width=width, minwidth=40, stretch=True)

        tree.tag_configure("odd", background=COLORS["surface"])
        tree.tag_configure("even", background=COLORS["table_zebra"])
        return tree

    def _make_ast_tab(self) -> tuple[ttk.Frame, tk.Text]:
        frame = ttk.Frame(self._notebook)
        self._notebook.add(frame, text="AST")

        self._ast_graph = AstGraphView(frame)
        self._ast_graph.pack(fill=tk.BOTH, expand=True)
        self._ast_graph.show_message(NO_AST_MESSAGE)

        tk.Frame(frame, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=8, pady=(4, 0))

        tk.Label(
            frame,
            text="TEXT VIEW",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=FONTS["heading"],
        ).pack(anchor=tk.W, padx=10, pady=(6, 2))

        text_row = tk.Frame(frame, bg=COLORS["surface"], height=130)
        text_row.pack(fill=tk.X, padx=8, pady=(0, 8))
        text_row.pack_propagate(False)

        yscroll = ttk.Scrollbar(text_row, orient=tk.VERTICAL)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)

        txt = tk.Text(
            text_row,
            wrap=tk.NONE,
            height=6,
            state=tk.DISABLED,
            borderwidth=0,
            bg=COLORS["editor_bg"],
            fg=COLORS["text"],
            font=FONTS["code_sm"],
            padx=8,
            pady=6,
            yscrollcommand=yscroll.set,
        )
        yscroll.configure(command=txt.yview)
        txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        return frame, txt

    def _update_ast_tab(self, ast: ASTNode | None, ast_text: str) -> None:
        self._set_text_widget(self._ast_text, ast_text)
        if ast is not None:
            self._ast_graph.render(ast)
        else:
            self._ast_graph.show_message(NO_AST_MESSAGE)

    def _make_text_tab(self, title: str) -> tk.Text:
        frame = ttk.Frame(self._notebook)
        self._notebook.add(frame, text=title)

        yscroll = ttk.Scrollbar(frame, orient=tk.VERTICAL)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)

        txt = tk.Text(
            frame,
            wrap=tk.NONE,
            state=tk.DISABLED,
            borderwidth=0,
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=FONTS["code_sm"],
            padx=8,
            pady=8,
            yscrollcommand=yscroll.set,
        )
        yscroll.configure(command=txt.yview)
        txt.pack(fill=tk.BOTH, expand=True)
        return txt

    def _build_error_panel(self, parent: ttk.Frame) -> None:
        self._errors_canvas = tk.Canvas(parent, bg=COLORS["surface"], highlightthickness=0, borderwidth=0)
        canvas = self._errors_canvas
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=canvas.yview)
        self._errors_inner = tk.Frame(canvas, bg=COLORS["surface"])

        self._errors_inner.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=self._errors_inner, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        def _on_mousewheel(event: tk.Event) -> None:
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _bind_wheel(_event: tk.Event) -> None:
            canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind_wheel(_event: tk.Event) -> None:
            canvas.unbind_all("<MouseWheel>")

        canvas.bind("<Enter>", _bind_wheel)
        canvas.bind("<Leave>", _unbind_wheel)

    def _set_text_widget(self, widget: tk.Text, content: str) -> None:
        widget.configure(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert("1.0", content)
        widget.configure(state=tk.DISABLED)

    def _clear_tree(self, tree: ttk.Treeview) -> None:
        tree.delete(*tree.get_children())

    def _fill_tokens(self, tokens: list[Token]) -> None:
        self._clear_tree(self._tab_tokens)
        for i, token in enumerate(tokens, start=1):
            tag = "even" if i % 2 == 0 else "odd"
            self._tab_tokens.insert(
                "",
                tk.END,
                values=(i, token.line, token.column, token.display_type(), token.lexeme),
                tags=(tag,),
            )

    def _fill_symbols(self, rows: list[tuple[str, str, str, str, str]]) -> None:
        self._clear_tree(self._tab_symbols)
        for i, row in enumerate(rows, start=1):
            tag = "even" if i % 2 == 0 else "odd"
            self._tab_symbols.insert("", tk.END, values=row, tags=(tag,))

    def _show_errors(self, errors: list[CompilerError]) -> None:
        for child in self._errors_inner.winfo_children():
            child.destroy()

        if not errors:
            empty = tk.Label(
                self._errors_inner,
                text="No errors found.",
                bg=COLORS["surface"],
                fg=COLORS["success"],
                font=FONTS["ui"],
                anchor=tk.W,
                padx=4,
                pady=8,
            )
            empty.pack(fill=tk.X, pady=4)
        else:
            groups: list[tuple[str, list[CompilerError]]] = [
                ("Lexical Errors", [e for e in errors if e.kind == ErrorKind.LEXICAL]),
                ("Syntax Errors", [e for e in errors if e.kind == ErrorKind.SYNTAX]),
                ("Semantic Errors", [e for e in errors if e.kind == ErrorKind.SEMANTIC]),
            ]
            for title, group in groups:
                if not group:
                    continue
                tk.Label(
                    self._errors_inner,
                    text=title,
                    bg=COLORS["surface"],
                    fg=COLORS["muted"],
                    font=FONTS["heading"],
                    anchor=tk.W,
                    padx=4,
                ).pack(fill=tk.X, pady=(8, 4))
                for err in group:
                    self._add_error_card(err)

        label = "Errors" if not errors else f"Errors ({len(errors)})"
        self._notebook.tab(self._tab_errors_frame, text=label)
        self._refresh_errors_scroll()

    def _refresh_errors_scroll(self) -> None:
        self._errors_inner.update_idletasks()
        self._errors_canvas.configure(scrollregion=self._errors_canvas.bbox("all"))

    def _add_error_card(self, err: CompilerError) -> None:
        card = tk.Frame(
            self._errors_inner,
            bg=COLORS["error_bg"],
            highlightbackground=COLORS["error"],
            highlightthickness=1,
        )
        card.pack(fill=tk.X, pady=6, padx=4)

        header = tk.Frame(card, bg=COLORS["error_bg"])
        header.pack(fill=tk.X, padx=12, pady=(10, 4))

        tk.Label(
            header,
            text=_ERROR_KIND_LABEL.get(err.kind, err.kind.value),
            bg=COLORS["error_bg"],
            fg=COLORS["error"],
            font=FONTS["ui_bold"],
        ).pack(side=tk.LEFT)

        tk.Label(
            header,
            text=f"Line {err.line}",
            bg=COLORS["error_bg"],
            fg=COLORS["muted"],
            font=FONTS["ui"],
        ).pack(side=tk.RIGHT)

        tk.Label(
            card,
            text=err.message,
            bg=COLORS["error_bg"],
            fg=COLORS["text"],
            font=FONTS["ui"],
            wraplength=520,
            justify=tk.LEFT,
            anchor=tk.W,
        ).pack(fill=tk.X, padx=12, pady=(0, 10))

    def _set_pass_status(self, pass1: bool | None = None, pass2: bool | None = None) -> None:
        if pass1 is not None:
            self._pass1_dot.configure(fg=COLORS["success"] if pass1 else COLORS["error"])
        if pass2 is not None:
            self._pass2_dot.configure(fg=COLORS["success"] if pass2 else COLORS["error"])

    def _set_status(self, text: str, *, ok: bool = True) -> None:
        self._status.configure(text=text, fg=COLORS["success"] if ok else COLORS["error"])

    def _all_errors(self) -> list[CompilerError]:
        return self._lexer_errors + self._parser_errors

    def _export_ast_graph(self) -> None:
        if self._ast_root is None:
            messagebox.showwarning("Export AST", NO_AST_MESSAGE)
            return
        path = filedialog.asksaveasfilename(
            title="Export AST Graph",
            defaultextension=".png",
            initialfile="ast_graph.png",
            filetypes=[("PNG image", "*.png")],
        )
        if not path:
            return
        try:
            export_ast_png(self._ast_root, path)
            self._set_status(f"AST exported: {path}")
        except PillowRequiredError as exc:
            messagebox.showerror("Export AST", str(exc))
        except OSError as exc:
            messagebox.showerror("Export AST", f"Could not save file:\n{exc}")

    def _export_token_stream(self) -> None:
        if not self._tab_tokens.get_children():
            messagebox.showwarning("Export Tokens", "Token stream is empty. Run Lexer first.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Token Stream",
            defaultextension=".png",
            initialfile="token_stream.png",
            filetypes=[("PNG image", "*.png")],
        )
        if not path:
            return
        try:
            export_token_stream_png(self._tab_tokens, path)
            self._set_status(f"Tokens exported: {path}")
        except PillowRequiredError as exc:
            messagebox.showerror("Export Tokens", str(exc))
        except (OSError, ValueError) as exc:
            messagebox.showerror("Export Tokens", str(exc))

    def _run_lexer(self) -> None:
        source = self._editor.get_source()
        lexer = run_lexer(source)
        self._lexer = lexer
        self._ast_root = None
        self._lexer_errors = list(lexer.errors)
        self._parser_errors = []

        self._fill_tokens(lexer.tokens)
        self._fill_symbols(lexer.symbol_table.rows())
        self._update_ast_tab(None, "Run Parser to build the AST.")
        self._show_errors(self._lexer_errors)

        ok = not self._lexer_errors
        self._set_pass_status(pass1=ok, pass2=None)
        self._pass2_dot.configure(fg=COLORS["muted"])
        if ok:
            self._set_status(f"Lexer OK — {len(lexer.tokens)} tokens")
        else:
            self._set_status(f"{len(self._lexer_errors)} lexical error(s)", ok=False)
        self._notebook.select(self._tab_errors_frame if self._lexer_errors else self._tab_tokens)

    def _run_parser(self) -> None:
        if self._lexer is None:
            messagebox.showinfo("Parser", "Run Lexer first (Pass 1).")
            return

        result = run_parser(self._lexer)
        self._ast_root = result.ast
        self._parser_errors = list(result.errors)
        self._update_ast_tab(result.ast, result.ast_text)
        self._show_errors(self._all_errors())

        self._set_pass_status(pass2=result.success)
        if self._all_errors():
            self._set_status(f"{len(self._all_errors())} error(s) total", ok=False)
            self._notebook.select(self._tab_errors_frame)
        elif result.success:
            self._set_status("Compile successful")
            self._notebook.select(self._ast_tab_frame)
        else:
            self._set_status("Parser finished with issues", ok=False)

    def _clear_all(self) -> None:
        self._lexer = None
        self._ast_root = None
        self._lexer_errors = []
        self._parser_errors = []
        self._editor.clear()
        self._clear_tree(self._tab_tokens)
        self._clear_tree(self._tab_symbols)
        self._update_ast_tab(None, "")
        self._show_errors([])
        self._set_pass_status(pass1=None, pass2=None)
        self._pass1_dot.configure(fg=COLORS["muted"])
        self._pass2_dot.configure(fg=COLORS["muted"])
        self._set_status("Ready")
        self._notebook.tab(self._tab_errors_frame, text="Errors")

    def _open_file(self) -> None:
        path = filedialog.askopenfilename(
            filetypes=[("Source", "*.txt"), ("All files", "*.*")]
        )
        if path:
            with open(path, encoding="utf-8") as f:
                self._editor.set_source(f.read())
            self._lexer = None
            self._ast_root = None
            self._lexer_errors = []
            self._parser_errors = []
            self._set_pass_status(pass1=None, pass2=None)
            self._pass1_dot.configure(fg=COLORS["muted"])
            self._pass2_dot.configure(fg=COLORS["muted"])
            self._set_status("File loaded")

    def run(self) -> None:
        self.root.mainloop()
