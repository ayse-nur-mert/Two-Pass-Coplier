# İki Geçişli Basit Derleyici

**Ders:** System Programming — Compiler Design Final Project  
**Üniversite:** İstanbul Sağlık ve Teknoloji Üniversitesi

Kaynak kodu satır satır okuyan, tokenlara ayıran ve sözdizim ağacı (AST) kuran iki geçişli bir derleyici ön uç (front-end). Lex/Yacc/ANTLR kullanılmaz; lexer ve parser elle yazılmıştır. Üretilen çıktı makine kodu değil; token listesi, sembol tablosu ve AST’dir.

---

## Gereksinimler

- Python **3.10** veya üzeri
- **Tkinter** — arayüz için (Windows/macOS’ta Python ile gelir; Linux: `sudo apt install python3-tk`)
- **Pillow** — PNG dışa aktarma için (`requirements.txt`)

---

## Kurulum

Proje klasöründe:

```bash
pip install -r requirements.txt
```

---

## Çalıştırma

```bash
python -m src.main
```

Alternatif:

```bash
python src/main.py
```

Açılan pencerede kaynak kodu yazabilir, dosya yükleyebilir ve derleme adımlarını sırayla çalıştırabilirsiniz.

---

## Nasıl çalışır?

Derleme iki ayrı geçişten (pass) oluşur. Her geçiş arayüzde ayrı bir düğme ile tetiklenir; önce lexer, sonra parser çalıştırılmalıdır.

```mermaid
flowchart LR
    A[Kaynak kod] --> B[Pass 1: Lexer]
    B --> C[Token akışı]
    B --> D[Sembol tablosu]
    C --> E[Pass 2: Parser]
    E --> F[AST]
    E --> G[Semantic analiz]
    G --> H[Hata listesi]
```

### Pass 1 — Lexical analysis (Lexer)

- Kaynak metni baştan sona tarar.
- Boşlukları ve yorumları (`//`, `/* */`) atlar.
- Anahtar kelimeler, tanımlayıcılar, sayılar, stringler, operatörler ve ayraçları **token**’lara böler.
- `int` / `float` bildirim satırlarındaki değişkenleri **sembol tablosuna** ekler.
- Geçersiz karakter veya bozuk sayı gibi durumlarda **lexical** hata üretir.

**Run Lexer** sonrası sağ panelde:

| Sekme | İçerik |
|-------|--------|
| Token Stream | Satır, sütun, tür ve lexeme |
| Symbol Table | Değişken adı, tip, kapsam, bellek ofseti, satır |
| Errors | Yalnızca lexical hatalar (varsa) |

### Pass 2 — Syntax + semantic analysis (Parser)

- Lexer’ın ürettiği token listesini okur.
- `grammar/grammar.bnf` dosyasındaki kurallara göre **recursive-descent** parser ile programı doğrular.
- Geçerli program için **AST** (soyut sözdizim ağacı) oluşturur.
- Ardından semantic analiz çalışır:
  - Kullanılmadan önce bildirilmemiş değişken
  - Aynı kapsamda çift bildirim
  - `int` değişkene `float` atama gibi tip uyumsuzlukları

**Run Parser** sonrası:

| Sekme | İçerik |
|-------|--------|
| AST | Üstte grafik ağaç, altta metin görünümü |
| Errors | Lexical + syntax + semantic hatalar (gruplu) |

Syntax hatası varken AST tam kurulmayabilir; önce lexical ve syntax hatalarını düzeltin.

---

## Arayüz kullanımı

1. Uygulamayı başlatın (`python -m src.main`).
2. Sol panelde kaynak kodu yazın veya **Open File** ile `ornekler/` altındaki bir `.txt` dosyasını açın.
3. **Run Lexer** — Pass 1. Üst çubukta “Pass 1” yeşile döner; hata yoksa token ve sembol tablosu dolar.
4. **Run Parser** — Pass 2. Lexer çalışmadan parser uyarı verir. Başarılıysa AST sekmesi açılır.
5. İsteğe bağlı: **Export AST Graph** veya **Export Token Stream** ile PNG kaydedin (rapor ekran görüntüsü).
6. **Clear** — editör ve tüm çıktıları sıfırlar.

Durum çubuğu (sağ üst): Pass 1 / Pass 2 göstergeleri ve özet mesaj (`Lexer OK`, `Compile successful`, hata sayısı).

---

## Desteklenen dil (özet)

| Yapı | Örnek |
|------|--------|
| Bildirim | `int x;` `float y;` |
| Atama | `x = 10;` `y = a + b * 2;` |
| Koşul | `if (x > 0) { ... } else { ... }` |
| Döngü | `while (x > 0) { ... }` |
| Çıktı | `print("merhaba");` |
| İfadeler | `+ - * /`, karşılaştırma (`==`, `!=`, `<`, …), `&&`, `\|\|` |
| Literal | `42`, `3.14`, `"metin"` (string yalnızca `print` içinde) |

Tam gramer: `grammar/grammar.bnf`

---

## Hata türleri

| Tür | Ne zaman? | Örnek |
|-----|-----------|--------|
| **Lexical** | Geçersiz karakter, bozuk sayı | `@`, `12.34.56` |
| **Syntax** | Gramer ihlali | Eksik `;`, `)`, `}` |
| **Semantic** | Tip / bildirim | Tanımsız değişken, `int`’e float atama |

---

## Demo dosyaları

`ornekler/` klasöründeki dosyaları sırayla açıp **Run Lexer** → **Run Parser** deneyin:

| Dosya | Beklenen sonuç |
|-------|----------------|
| `ornek_gecerli.txt` | Hata yok, AST oluşur |
| `ornek_lexical_hata.txt` | Lexical hatalar (ve zincir syntax) |
| `ornek_syntax_hata.txt` | Syntax hatalar |
| `ornek_semantic_hata.txt` | Yalnızca semantic hatalar (3 adet) |

---

## Proje yapısı

```
nazli/
├── grammar/grammar.bnf    # BNF gramer tanımı
├── ornekler/              # Demo kaynak dosyaları
├── asamalar/              # Geliştirme notları (referans)
└── src/
    ├── main.py            # Giriş noktası
    ├── compiler.py        # Pass 1 + 2 birleşimi
    ├── lexer/             # Pass 1
    ├── parser/            # Pass 2 + semantic
    └── ui/                # Tkinter arayüz
```

Programatik kullanım (test / script):

```python
from src.compiler import compile_source

result = compile_source(open("ornekler/ornek_gecerli.txt", encoding="utf-8").read())
print(result.success)
print(result.ast_text)
```
