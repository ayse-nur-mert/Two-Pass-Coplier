# Proje Raporu — İki Geçişli Basit Derleyici

**Öğrenci / Grup:** _Ad Soyad(lar)_  
**Ders:** System Programming  
**Tarih:** _Teslim tarihi_

---

## 1. Sistem Tasarımı ve Mimari

```
Kaynak (.txt) → [Pass 1 Lexer] → Token akışı + Sembol tablosu
                      ↓
              [Pass 2 Parser] → AST
                      ↓
         [Semantic Analyzer] → Hata listesi + AST doğrulama
                      ↓
              [Tkinter UI] → Görselleştirme
```

Modüller: `src/lexer/`, `src/parser/`, `src/ui/`, `src/compiler.py`

---

## 2. BNF Gramer Tanımı

Tam metin: `grammar/grammar.bnf` dosyasına bakınız.

---

## 3. Lexer (Pass 1)

- Elle yazılmış finite-state tarzı tarama
- Yorum desteği: `//` ve `/* */`
- Sembol tablosuna bildirim satırlarında kayıt
- Lexical hata örnekleri: geçersiz karakter, bozuk float, açık string

_Ekran görüntüsü: Token akışı sekmesi_

---

## 4. Parser ve Semantic Analyzer (Pass 2)

- **Recursive descent** parser
- AST düğümleri: Program, Decl, Assign, If, While, Print, Block, Binary, Unary, Literal, Var
- Semantic: bildirim kontrolü, çift bildirim, tip uyumu

_Ekran görüntüsü: AST ve Hatalar sekmeleri_

---

## 5. Sembol Tablosu

| Alan | Açıklama |
|------|----------|
| name | Tanımlayıcı |
| type_name | int / float |
| scope | global (genişletilebilir) |
| memory_offset | Sanal bellek adresi |
| line | Bildirim satırı |

---

## 6. Hata Yönetimi

| Tür | Örnek |
|-----|--------|
| Lexical | `Geçersiz karakter: '@'` |
| Syntax | `';' bekleniyor` |
| Semantic | `'x' kullanılmadan önce bildirilmemiş` |

Tüm mesajlar satır numarası içerir.

---

## 7. Arayüz

Tkinter; kaynak editörü, dosya aç/kaydet, Derle düğmesi, 5 çıktı sekmesi.

_Buraya ekran görüntülerini ekleyin (`docs/screenshots/`)._

---

## 8. Zorluklar ve Çözümler

| Zorluk | Çözüm |
|--------|--------|
| _Örnek: operatör önceliği_ | _Katmanlı recursive descent_ |
| | |

---

## 9. Grup Üyeleri ve Sorumluluklar

| Üye | Görev |
|-----|--------|
| | Lexer |
| | Parser |
| | UI |
| | Rapor |

---

## Ek: Örnek Çıktı (PDF örneği)

```
Satır | Token | Tür
    1 | int   | KEYWORD
    1 | x     | IDENTIFIER
    1 | ;     | DELIMITER
```
