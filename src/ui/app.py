import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from src.compiler import compile_source


class CompilerApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("İki Geçişli Derleyici — Final Project")
        self.root.geometry("1000x700")
        self._build_ui()

    def _build_ui(self) -> None:
        toolbar = ttk.Frame(self.root, padding=4)
        toolbar.pack(fill=tk.X)

        ttk.Button(toolbar, text="Dosya Aç", command=self._open_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Kaydet", command=self._save_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Derle (Pass 1 + 2)", command=self._compile).pack(side=tk.LEFT, padx=8)
        self.status = ttk.Label(toolbar, text="Hazır")
        self.status.pack(side=tk.RIGHT, padx=8)

        paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        left = ttk.LabelFrame(paned, text="Kaynak Kod", padding=4)
        paned.add(left, weight=1)
        self.source = scrolledtext.ScrolledText(left, wrap=tk.NONE, font=("Consolas", 11), undo=True)
        self.source.pack(fill=tk.BOTH, expand=True)
        self._insert_default_sample()

        right = ttk.Notebook(paned)
        paned.add(right, weight=2)

        self.out_tokens = self._tab(right, "Token Akışı (Pass 1)")
        self.out_lines = self._tab(right, "Satır–Token Eşlemesi")
        self.out_symbols = self._tab(right, "Sembol Tablosu")
        self.out_ast = self._tab(right, "AST")
        self.out_errors = self._tab(right, "Hatalar")

    def _tab(self, notebook: ttk.Notebook, title: str) -> scrolledtext.ScrolledText:
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=title)
        txt = scrolledtext.ScrolledText(frame, wrap=tk.WORD, font=("Consolas", 10), state=tk.DISABLED)
        txt.pack(fill=tk.BOTH, expand=True)
        return txt

    def _insert_default_sample(self) -> None:
        sample = """int x;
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
        self.source.insert("1.0", sample)

    def _set_text(self, widget: scrolledtext.ScrolledText, content: str) -> None:
        widget.configure(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert("1.0", content)
        widget.configure(state=tk.DISABLED)

    def _compile(self) -> None:
        source = self.source.get("1.0", tk.END)
        result = compile_source(source)

        self._set_text(self.out_tokens, result.tokens_text)
        self._set_text(self.out_lines, result.line_map_text)
        self._set_text(self.out_symbols, result.symbol_table_text)
        self._set_text(self.out_ast, result.ast_text)

        if result.errors:
            err_text = "\n".join(e.format() for e in result.errors)
            self._set_text(self.out_errors, err_text)
            self.status.configure(text=f"{len(result.errors)} hata")
        else:
            self._set_text(self.out_errors, "Hata yok — derleme başarılı.")
            self.status.configure(text="Başarılı")

    def _open_file(self) -> None:
        path = filedialog.askopenfilename(
            filetypes=[("Kaynak", "*.txt"), ("Tüm dosyalar", "*.*")]
        )
        if path:
            with open(path, encoding="utf-8") as f:
                self.source.delete("1.0", tk.END)
                self.source.insert("1.0", f.read())

    def _save_file(self) -> None:
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Kaynak", "*.txt")],
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.source.get("1.0", tk.END))

    def run(self) -> None:
        self.root.mainloop()
