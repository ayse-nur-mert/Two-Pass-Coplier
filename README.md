# İki Geçişli Basit Derleyici (Final Project)

**Ders:** System Programming — Compiler Design Final Project  
**Üniversite:** İstanbul Sağlık ve Teknoloji Üniversitesi

Elle yazılmış lexer ve recursive-descent parser ile iki geçişli (two-pass) derleyici. Lex/Yacc/ANTLR kullanılmaz.

## Proje yapısı

```
nazli/
├── .gitignore
├── README.md
├── requirements.txt
├── grammar/
│   └── grammar.bnf          # BNF gramer
├── ornekler/                # Demo kaynak dosyaları
│   ├── ornek_gecerli.txt
│   ├── ornek_lexical_hata.txt
│   ├── ornek_syntax_hata.txt
│   └── ornek_semantic_hata.txt
├── asamalar/                # Geliştirme aşama notları (opsiyonel referans)
└── src/
    ├── main.py              # Uygulama giriş noktası
    ├── compiler.py          # Pass 1 + Pass 2 orkestrasyonu
    ├── errors.py
    ├── lexer/               # Pass 1 — lexical analysis
    │   ├── lexer.py
    │   ├── token.py
    │   └── symbol_table.py
    ├── parser/              # Pass 2 — syntax + semantic
    │   ├── parser.py
    │   ├── ast.py
    │   └── semantic.py
    └── ui/                  # Tkinter arayüz
        ├── app.py
        └── theme.py
```

## Çalıştırma

```bash
python -m src.main
```

veya:

```bash
python src/main.py
```

## Gereksinimler

- Python 3.10+
- Tkinter (Windows/macOS ile gelir; Linux: `python3-tk`)

Harici Python paketi gerekmez (`requirements.txt` yalnızca not içerir).

## Özellikler

- `int` / `float` bildirimleri, atama, aritmetik ve karşılaştırma operatörleri
- `if` / `else`, `while`, `print`
- Tam sayı, ondalık ve string literal
- Sembol tablosu, token akışı, metin tabanlı AST
- Lexical, syntax ve semantic hata raporlama (satır numaralı)
- Tkinter arayüz: kaynak editörü, **Run Lexer** / **Run Parser**, çıktı sekmeleri

## Demo örnekleri

| Dosya | Amaç |
|-------|------|
| `ornekler/ornek_gecerli.txt` | Başarılı derleme |
| `ornekler/ornek_lexical_hata.txt` | Lexical hatalar |
| `ornekler/ornek_syntax_hata.txt` | Syntax hatalar |
| `ornekler/ornek_semantic_hata.txt` | Semantic hatalar |

Arayüzde **Open File** ile yükleyin veya varsayılan örnekle **Run Lexer** → **Run Parser** çalıştırın.
