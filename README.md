# İki Geçişli Basit Derleyici (Final Project)

**Ders:** System Programming — Compiler Design Final Project  
**Üniversite:** İstanbul Sağlık ve Teknoloji Üniversitesi  
**Teslim:** 02.06.2026 | **Demo:** 05.06.2026

Bu proje, küçük bir kaynak dilini **elle yazılmış** lexer ve parser ile işleyen iki geçişli (two-pass) bir derleyicidir. Lex/Yacc/ANTLR kullanılmaz.

## Proje Aşamaları

| Aşama | Klasör / Dosya | Açıklama |
|-------|----------------|----------|
| 1 | `asamalar/01_dil_tanimi.md` | Kaynak dil, token seti |
| 2 | `grammar/grammar.bnf` | BNF gramer tanımı |
| 3 | `src/lexer/` | Pass 1 — Lexical Analysis |
| 4 | `src/parser/` | Pass 2 — Syntax + Semantic |
| 5 | `src/ui/` | Tkinter arayüzü |
| 6 | `docs/PROJECT_REPORT.md` | Rapor şablonu |
| 7 | `ornekler/` | Örnek kaynak programlar |

## Çalıştırma

```bash
cd /home/ayse/Desktop/<dosya_adi>
python3 -m src.main
```

veya:

```bash
python3 src/main.py
```

## Gereksinimler

- Python 3.10+
- Tkinter (çoğu Linux dağıtımında `python3-tk` paketi ile gelir)

## Özellikler (Ödev Kapsamı)

- `int` / `float` bildirimleri, atama, aritmetik (`+ - * /`), karşılaştırma ve mantıksal operatörler
- `if` / `else`, `while`, `print`
- Tam sayı, ondalık ve string literal
- Sembol tablosu, token akışı, AST (metin tabanlı)
- Lexical, syntax ve semantic hata raporlama (satır numaralı)

## Grup / Sorumluluk

Rapor bölümünde `docs/PROJECT_REPORT.md` içindeki tabloyu doldurun.
