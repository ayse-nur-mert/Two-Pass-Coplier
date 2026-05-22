# Aşama 3 — Pass 1: Lexical Analysis (Lexer)

## Dosyalar

- `src/lexer/token.py` — Token türleri ve veri yapısı
- `src/lexer/symbol_table.py` — Sembol tablosu
- `src/lexer/lexer.py` — Tarayıcı

## Lexer görevleri

1. Kaynak dosyayı satır satır okur
2. Boşluk ve yorumları atlar
3. Tokenları sınıflandırır
4. Tanımlayıcıları sembol tablosuna ekler (bildirim satırlarında tip bilgisi)
5. Lexical hataları satır numarası ile raporlar
6. Token akışını dosyaya / arayüze yazar

## Lexical hata örnekleri

- Geçersiz karakter: `@`
- Bozuk sayı: `12.34.56`
- Kapatılmamış string: `"merhaba`

## Çıktı formatı

```
Satır | Token        | Tür
1     | int          | KEYWORD
1     | x            | IDENTIFIER
```

## Sonraki aşama

Pass 2 Parser: `asamalar/04_parser.md`
