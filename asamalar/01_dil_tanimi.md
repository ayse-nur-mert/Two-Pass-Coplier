# Aşama 1 — Kaynak Dil Tanımı

## Desteklenen yapılar

| Yapı | Örnek |
|------|--------|
| Bildirim | `int x;` `float result;` |
| Atama | `x = 10;` `result = x + y * 2;` |
| Aritmetik | `+ - * /` (öncelik: `* /` sonra `+ -`) |
| Karşılaştırma | `== != < > <= >=` |
| Mantıksal | `&& \|\|` |
| Seçim | `if (expr) { ... } else { ... }` |
| Döngü | `while (expr) { ... }` |
| Çıktı | `print("metin");` |
| Literal | `42`, `3.14`, `"metin"` |

## Yorumlar

- Tek satır: `// yorum`
- Çok satır: `/* yorum */`

## Anahtar kelimeler

`int`, `float`, `if`, `else`, `while`, `print`

## Token kategorileri

KEYWORD, IDENTIFIER, INTEGER_LITERAL, FLOAT_LITERAL, STRING_LITERAL, OPERATOR, DELIMITER

## Sonraki aşama

BNF gramer: `grammar/grammar.bnf` ve `asamalar/02_bnf_gramer.md`
