import re
from typing import Optional

from src.errors import CompilerError, ErrorKind
from src.lexer.symbol_table import SymbolTable
from src.lexer.token import KEYWORDS, Token, TokenCategory

# Çok karakterli operatörler uzun olandan önce eşleşmeli
OPERATORS = [
    "==", "!=", "<=", ">=", "&&", "||",
    "=", "+", "-", "*", "/", "<", ">",
]

DELIMITERS = {";", ",", "(", ")", "{", "}"}

IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
INT_RE = re.compile(r"\d+")
FLOAT_RE = re.compile(r"\d+\.\d+")
MALFORMED_NUMBER_RE = re.compile(r"\d+(\.\d+)+\.(\d+)?")


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.lines = source.splitlines()
        self.tokens: list[Token] = []
        self.errors: list[CompilerError] = []
        self.symbol_table = SymbolTable()
        self.line_token_map: dict[int, list[Token]] = {}

    def tokenize(self) -> list[Token]:
        self.tokens.clear()
        self.errors.clear()
        self.line_token_map.clear()
        self.symbol_table = SymbolTable()

        line_no = 1
        col = 1
        i = 0
        n = len(self.source)
        pending_type: Optional[str] = None  # int/float sonrası identifier

        while i < n:
            ch = self.source[i]

            # Satır sonu
            if ch == "\n":
                line_no += 1
                col = 1
                i += 1
                pending_type = None
                continue

            # Boşluk
            if ch in " \t\r":
                i += 1
                col += 1
                continue

            # Tek satır yorum
            if ch == "/" and i + 1 < n and self.source[i + 1] == "/":
                while i < n and self.source[i] != "\n":
                    i += 1
                continue

            # Blok yorum
            if ch == "/" and i + 1 < n and self.source[i + 1] == "*":
                i += 2
                col += 2
                while i < n - 1 and not (self.source[i] == "*" and self.source[i + 1] == "/"):
                    if self.source[i] == "\n":
                        line_no += 1
                        col = 1
                    else:
                        col += 1
                    i += 1
                if i < n - 1:
                    i += 2
                    col += 2
                else:
                    self._err(line_no, "Unclosed block comment '/*'.")
                continue

            # String
            if ch == '"':
                start_line, start_col = line_no, col
                i += 1
                col += 1
                buf = []
                while i < n and self.source[i] != '"':
                    if self.source[i] == "\n":
                        self._err(start_line, "Unclosed string literal.")
                        break
                    if self.source[i] == "\\" and i + 1 < n:
                        buf.append(self.source[i + 1])
                        i += 2
                        col += 2
                        continue
                    buf.append(self.source[i])
                    i += 1
                    col += 1
                else:
                    if i < n and self.source[i] == '"':
                        i += 1
                        col += 1
                        tok = Token(start_line, start_col, '"' + "".join(buf) + '"', TokenCategory.STRING_LITERAL)
                        self._add(tok)
                pending_type = None
                continue

            # Operatörler
            matched_op = None
            for op in OPERATORS:
                if self.source.startswith(op, i):
                    matched_op = op
                    break
            if matched_op:
                tok = Token(line_no, col, matched_op, TokenCategory.OPERATOR)
                self._add(tok)
                i += len(matched_op)
                col += len(matched_op)
                pending_type = None
                continue

            # Ayraçlar
            if ch in DELIMITERS:
                tok = Token(line_no, col, ch, TokenCategory.DELIMITER)
                self._add(tok)
                if ch == ";":
                    pending_type = None
                i += 1
                col += 1
                continue

            # Numeric literals
            if ch.isdigit():
                start_line, start_col = line_no, col
                rest = self.source[i:]
                bad = MALFORMED_NUMBER_RE.match(rest)
                if bad:
                    lex = bad.group(0)
                    self._err(start_line, "Malformed number.")
                    i += len(lex)
                    col += len(lex)
                    pending_type = None
                    continue
                fm = FLOAT_RE.match(rest)
                if fm:
                    lex = fm.group(0)
                    after = rest[len(lex) :]
                    if after.startswith("."):
                        extra = re.match(r"\.\d+", after)
                        skip = len(lex) + (len(extra.group(0)) if extra else 1)
                        self._err(start_line, "Malformed number.")
                        i += skip
                        col += skip
                    else:
                        self._add(Token(start_line, start_col, lex, TokenCategory.FLOAT_LITERAL))
                        i += len(lex)
                        col += len(lex)
                    pending_type = None
                    continue
                im = INT_RE.match(rest)
                if im:
                    lex = im.group(0)
                    self._add(Token(start_line, start_col, lex, TokenCategory.INTEGER_LITERAL))
                    i += len(lex)
                    col += len(lex)
                    pending_type = None
                    continue

            # Identifier / keyword
            if ch.isalpha() or ch == "_":
                start_line, start_col = line_no, col
                im = IDENT_RE.match(self.source, i)
                lex = im.group(0)
                if lex in KEYWORDS:
                    cat = TokenCategory.KEYWORD
                    if lex in ("int", "float"):
                        pending_type = lex
                else:
                    cat = TokenCategory.IDENTIFIER
                    if pending_type:
                        self.symbol_table.declare(lex, pending_type, start_line)
                        pending_type = None
                self._add(Token(start_line, start_col, lex, cat))
                i += len(lex)
                col += len(lex)
                continue

            # Invalid character
            self._err(line_no, f"Invalid character '{ch}'.")
            i += 1
            col += 1
            pending_type = None

        return self.tokens

    def _add(self, token: Token) -> None:
        self.tokens.append(token)
        self.line_token_map.setdefault(token.line, []).append(token)

    def _err(self, line: int, msg: str) -> None:
        self.errors.append(CompilerError(ErrorKind.LEXICAL, line, msg))

    def token_stream_text(self) -> str:
        lines = ["Satır | Token | Tür", "------|-------|----"]
        for t in self.tokens:
            lines.append(f"{t.line:5} | {t.lexeme:15} | {t.display_type()}")
        return "\n".join(lines)

    def line_mapping_text(self) -> str:
        out = []
        for ln in sorted(self.line_token_map.keys()):
            toks = " ".join(f"{t.lexeme}<{t.display_type()}>" for t in self.line_token_map[ln])
            src = self.lines[ln - 1] if 0 < ln <= len(self.lines) else ""
            out.append(f"Satır {ln}: {src}")
            out.append(f"  → {toks}\n")
        return "\n".join(out)
