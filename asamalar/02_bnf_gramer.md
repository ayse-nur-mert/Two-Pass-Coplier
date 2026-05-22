# Aşama 2 — BNF Gramer

Tam gramer `grammar/grammar.bnf` dosyasında tanımlıdır. Rapor için aynı içeriği `docs/PROJECT_REPORT.md` bölüm 3'e kopyalayın.

## Parser stratejisi

**Recursive descent (üstten aşağı)** — her BNF kuralı için bir parse fonksiyonu (`src/parser/parser.py`).

## Operatör önceliği (düşükten yükseğe)

1. `||`
2. `&&`
3. `==` `!=`
4. `<` `>` `<=` `>=`
5. `+` `-`
6. `*` `/`
7. Birincil ifadeler ve parantez

## Sonraki aşama

Pass 1 Lexer: `asamalar/03_lexer.md`
