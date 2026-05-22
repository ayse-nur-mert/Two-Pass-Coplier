# Aşama 4 — Pass 2: Syntax ve Semantic Analysis

## Dosyalar

- `src/parser/ast.py` — AST düğümleri
- `src/parser/parser.py` — Recursive descent parser
- `src/parser/semantic.py` — Anlamsal denetim

## Parser görevleri

1. Lexer token akışını okur
2. BNF kurallarına göre doğrular
3. AST oluşturur
4. Semantik analiz çalıştırır

## Semantic kontroller

| Kontrol | Mesaj örneği |
|---------|----------------|
| Kullanılmadan önce bildirim | `'x' kullanılmadan önce bildirilmemiş` |
| Tip uyumsuzluğu | `float bekleniyor, int ifade` |
| Çift bildirim | `'x' bu kapsamda zaten bildirilmiş` |

## Hata türleri (ödev: en az 3)

1. **Lexical** — geçersiz token / karakter
2. **Syntax** — gramer ihlali
3. **Semantic** — tip / bildirim hataları

## Sonraki aşama

Arayüz: `asamalar/05_arayuz.md`
