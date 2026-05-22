from src.errors import CompilerError, ErrorKind
from src.lexer.token import Token, TokenCategory
from src.parser.ast import (
    Assign,
    Binary,
    Block,
    Decl,
    If,
    Literal,
    Print,
    Program,
    Unary,
    Var,
    While,
)


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0
        self.errors: list[CompilerError] = []
        self.ast: Program | None = None

    def parse(self) -> Program | None:
        self.pos = 0
        self.errors.clear()
        try:
            self.ast = self._program()
            if not self._is_at_end():
                t = self._peek()
                self._syntax(t.line, f"Beklenmeyen token: '{t.lexeme}'")
        except _ParseAbort:
            pass
        return self.ast

    # --- Grammar rules ---

    def _program(self) -> Program:
        stmts = []
        while not self._is_at_end():
            stmt = self._statement()
            if stmt:
                stmts.append(stmt)
        return Program(stmts)

    def _statement(self):
        if self._match_keyword("int"):
            return self._declaration("int")
        if self._match_keyword("float"):
            return self._declaration("float")
        if self._match_keyword("if"):
            return self._if_statement()
        if self._match_keyword("while"):
            return self._while_statement()
        if self._match_keyword("print"):
            return self._print_statement()
        if self._check_category(TokenCategory.IDENTIFIER):
            return self._assignment()
        if self._match_delim("{"):
            return self._block()
        if not self._is_at_end():
            t = self._peek()
            self._syntax(t.line, f"Geçersiz ifade başlangıcı: '{t.lexeme}'")
            self._sync()
        return None

    def _declaration(self, type_name: str) -> Decl | None:
        line = self._previous().line
        name_tok = self._consume(TokenCategory.IDENTIFIER, "Bildirimden sonra tanımlayıcı bekleniyor")
        if not name_tok:
            return None
        if not self._consume_delim(";"):
            return None
        return Decl(type_name, name_tok.lexeme, line)

    def _assignment(self) -> Assign | None:
        name_tok = self._advance()
        line = name_tok.line
        if not self._match_op("="):
            self._syntax(line, "Atamada '=' bekleniyor")
            return None
        expr = self._expression()
        if not expr:
            return None
        if not self._consume_delim(";"):
            return None
        return Assign(name_tok.lexeme, expr, line)

    def _if_statement(self) -> If | None:
        line = self._previous().line
        if not self._consume_delim("("):
            return None
        cond = self._expression()
        if not cond:
            return None
        if not self._consume_delim(")"):
            return None
        then_b = self._block()
        if not then_b:
            return None
        if not self._match_keyword("else"):
            self._syntax(line, "'else' bekleniyor")
            return None
        else_b = self._block()
        if not else_b:
            return None
        return If(cond, then_b, else_b, line)

    def _while_statement(self) -> While | None:
        line = self._previous().line
        if not self._consume_delim("("):
            return None
        cond = self._expression()
        if not cond:
            return None
        if not self._consume_delim(")"):
            return None
        body = self._block()
        if not body:
            return None
        return While(cond, body, line)

    def _print_statement(self) -> Print | None:
        line = self._previous().line
        if not self._consume_delim("("):
            return None
        if not self._check_category(TokenCategory.STRING_LITERAL):
            t = self._peek()
            self._syntax(t.line, "print için string literal bekleniyor")
            return None
        s = self._advance()
        val = s.lexeme[1:-1] if len(s.lexeme) >= 2 else s.lexeme
        if not self._consume_delim(")"):
            return None
        if not self._consume_delim(";"):
            return None
        return Print(val, line)

    def _block(self) -> Block | None:
        if self._check_delim("{"):
            self._advance()
            stmts = []
            while not self._check_delim("}") and not self._is_at_end():
                st = self._statement()
                if st:
                    stmts.append(st)
            if not self._consume_delim("}"):
                t = self._peek()
                self._syntax(t.line, "Blok kapatılmadı, '}' bekleniyor")
                return None
            return Block(stmts)
        # Tek ifadeyi blok gibi sar
        st = self._statement()
        if st:
            return Block([st])
        return None

    def _expression(self):
        return self._logical_or()

    def _logical_or(self):
        left = self._logical_and()
        if not left:
            return None
        while self._match_op("||"):
            right = self._logical_and()
            if not right:
                return left
            left = Binary("||", left, right)
        return left

    def _logical_and(self):
        left = self._equality()
        if not left:
            return None
        while self._match_op("&&"):
            right = self._equality()
            if not right:
                return left
            left = Binary("&&", left, right)
        return left

    def _equality(self):
        left = self._relational()
        if not left:
            return None
        while True:
            if self._match_op("=="):
                op = "=="
            elif self._match_op("!="):
                op = "!="
            else:
                break
            right = self._relational()
            if not right:
                return left
            left = Binary(op, left, right)
        return left

    def _relational(self):
        left = self._additive()
        if not left:
            return None
        while True:
            for op in ("<=", ">=", "<", ">"):
                if self._match_op(op):
                    right = self._additive()
                    if not right:
                        return left
                    left = Binary(op, left, right)
                    break
            else:
                break
        return left

    def _additive(self):
        left = self._multiplicative()
        if not left:
            return None
        while self._match_op("+") or self._match_op("-"):
            op = self._previous().lexeme
            right = self._multiplicative()
            if not right:
                return left
            left = Binary(op, left, right)
        return left

    def _multiplicative(self):
        left = self._unary()
        if not left:
            return None
        while self._match_op("*") or self._match_op("/"):
            op = self._previous().lexeme
            right = self._unary()
            if not right:
                return left
            left = Binary(op, left, right)
        return left

    def _unary(self):
        if self._match_op("-") or self._match_op("+"):
            op = self._previous().lexeme
            operand = self._unary()
            if operand:
                return Unary(op, operand)
            return None
        return self._primary()

    def _primary(self):
        if self._match_category(TokenCategory.INTEGER_LITERAL):
            return Literal(int(self._previous().lexeme), "int")
        if self._match_category(TokenCategory.FLOAT_LITERAL):
            return Literal(float(self._previous().lexeme), "float")
        if self._match_category(TokenCategory.IDENTIFIER):
            t = self._previous()
            return Var(t.lexeme, t.line)
        if self._match_delim("("):
            expr = self._expression()
            if not self._consume_delim(")"):
                t = self._peek()
                self._syntax(t.line, "Parantez kapatılmadı, ')' bekleniyor")
            return expr
        if not self._is_at_end():
            t = self._peek()
            self._syntax(t.line, f"İfade bekleniyor, bulunan: '{t.lexeme}'")
        return None

    # --- Token helpers ---

    def _is_at_end(self) -> bool:
        return self.pos >= len(self.tokens)

    def _peek(self) -> Token:
        return self.tokens[self.pos]

    def _previous(self) -> Token:
        return self.tokens[self.pos - 1]

    def _advance(self) -> Token:
        if not self._is_at_end():
            self.pos += 1
        return self.tokens[self.pos - 1]

    def _check_category(self, cat: TokenCategory) -> bool:
        return not self._is_at_end() and self._peek().category == cat

    def _check_delim(self, d: str) -> bool:
        return not self._is_at_end() and self._peek().category == TokenCategory.DELIMITER and self._peek().lexeme == d

    def _match_category(self, cat: TokenCategory) -> bool:
        if self._check_category(cat):
            self._advance()
            return True
        return False

    def _match_keyword(self, kw: str) -> bool:
        if not self._is_at_end():
            t = self._peek()
            if t.category == TokenCategory.KEYWORD and t.lexeme == kw:
                self._advance()
                return True
        return False

    def _match_delim(self, d: str) -> bool:
        if self._check_delim(d):
            self._advance()
            return True
        return False

    def _match_op(self, op: str) -> bool:
        if not self._is_at_end():
            t = self._peek()
            if t.category == TokenCategory.OPERATOR and t.lexeme == op:
                self._advance()
                return True
        return False

    def _consume(self, cat: TokenCategory, msg: str) -> Token | None:
        if self._check_category(cat):
            return self._advance()
        if not self._is_at_end():
            self._syntax(self._peek().line, msg)
        return None

    def _consume_delim(self, d: str) -> bool:
        if self._match_delim(d):
            return True
        if not self._is_at_end():
            self._syntax(self._peek().line, f"'{d}' bekleniyor")
        return False

    def _syntax(self, line: int, msg: str) -> None:
        self.errors.append(CompilerError(ErrorKind.SYNTAX, line, msg))

    def _sync(self) -> None:
        while not self._is_at_end():
            if self._peek().lexeme == ";":
                self._advance()
                return
            if self._peek().category == TokenCategory.KEYWORD:
                return
            self._advance()


class _ParseAbort(Exception):
    pass
