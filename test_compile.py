#!/usr/bin/env python3
"""GUI olmadan derleyiciyi test eder."""

from pathlib import Path

from src.compiler import compile_source

ROOT = Path(__file__).parent
SAMPLES = [
    ("gecerli", ROOT / "ornekler" / "ornek_gecerli.txt"),
    ("lexical", ROOT / "ornekler" / "ornek_lexical_hata.txt"),
    ("syntax", ROOT / "ornekler" / "ornek_syntax_hata.txt"),
    ("semantic", ROOT / "ornekler" / "ornek_semantic_hata.txt"),
]


def main() -> None:
    for name, path in SAMPLES:
        source = path.read_text(encoding="utf-8")
        r = compile_source(source)
        print(f"\n=== {name} ({path.name}) ===")
        print(f"Başarı: {r.success}, Hata sayısı: {len(r.errors)}")
        for e in r.errors[:5]:
            print(" ", e.format())
        if r.success:
            print(r.ast_text[:400], "..." if len(r.ast_text) > 400 else "")


if __name__ == "__main__":
    main()
