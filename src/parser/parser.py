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
        self._open_braces: list[int] = []

    def parse(self) -> Program | None:
        self.pos = 0
        self.errors.clear()
        self._open_braces.clear()
        try:
            self.ast = self._program()
            if not self._is_at_end():
                t = self._peek()
                self._syntax(t.line, f"Unexpected token '{t.lexeme}'.")
            while self._open_braces:
                open_line = self._open_braces.pop()
                self._syntax(open_line, "Missing closing brace '}'.")
        except _ParseAbort:
            while self._open_braces:
                open_line = self._open_braces.pop()
                self._syntax(open_line, "Missing closing brace '}'.")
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
            self._syntax(t.line, f"Invalid statement start '{t.lexeme}'.")
            self._sync()
        return None

    def _declaration(self, type_name: str) -> Decl | None:
        decl_line = self._previous().line
        name_tok = self._consume(
            TokenCategory.IDENTIFIER,
            "Expected identifier after declaration.",
            at_line=decl_line,
        )
        if not name_tok:
            return None
        if not self._expect_delim(";", at_line=name_tok.line):
            return None
        return Decl(type_name, name_tok.lexeme, decl_line)

    def _assignment(self) -> Assign | None:
        name_tok = self._advance()
        line = name_tok.line
        if not self._match_op("="):
            self._syntax(line, "Expected '=' in assignment.")
            return None
        expr = self._expression()
        if not expr:
            return None
        if not self._expect_delim(";", at_line=line):
            return None
        return Assign(name_tok.lexeme, expr, line)

    def _if_statement(self) -> If | None:
        line = self._previous().line
        if not self._expect_delim("(", at_line=line):
            return None
        cond = self._expression()
        if not cond:
            return None
        if not self._expect_delim(")", at_line=line):
            return None
        then_b = self._block()
        if not then_b:
            return None
        if not self._match_keyword("else"):
            self._syntax(line, "Expected 'else'.")
            return None
        else_b = self._block()
        if not else_b:
            return None
        return If(cond, then_b, else_b, line)

    def _while_statement(self) -> While | None:
        line = self._previous().line
        if not self._expect_delim("(", at_line=line):
            return None
        cond = self._expression()
        if not cond:
            return None
        if not self._expect_delim(")", at_line=line):
            return None
        body = self._block()
        if not body:
            return None
        return While(cond, body, line)

    def _print_statement(self) -> Print | None:
        line = self._previous().line
        if not self._expect_delim("(", at_line=line):
            return None
        if not self._check_category(TokenCategory.STRING_LITERAL):
            t = self._peek()
            self._syntax(t.line, "Expected string literal in print statement.")
            return None
        s = self._advance()
        val = s.lexeme[1:-1] if len(s.lexeme) >= 2 else s.lexeme
        if not self._expect_delim(")", at_line=line):
            return None
        if not self._expect_delim(";", at_line=line):
            return None
        return Print(val, line)

    def _block(self) -> Block | None:
        if self._check_delim("{"):
            self._advance()
            self._open_braces.append(self._previous().line)
            stmts = []
            while not self._check_delim("}") and not self._is_at_end():
                st = self._statement()
                if st:
                    stmts.append(st)
            if self._match_delim("}"):
                if self._open_braces:
                    self._open_braces.pop()
                return Block(stmts)
            return None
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
            paren_line = self._previous().line
            expr = self._expression()
            self._expect_delim(")", at_line=paren_line)
            return expr
        if self._is_at_end():
            self._syntax(self._last_line(), "Unexpected end of input.")
        else:
            t = self._peek()
            self._syntax(t.line, f"Expected expression, found '{t.lexeme}'.")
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

    def _last_line(self) -> int:
        if self.pos > 0:
            return self.tokens[self.pos - 1].line
        if self.tokens:
            return self.tokens[-1].line
        return 1

    def _consume(self, cat: TokenCategory, msg: str, *, at_line: int | None = None) -> Token | None:
        if self._check_category(cat):
            return self._advance()
        line = at_line if at_line is not None else (self._peek().line if not self._is_at_end() else self._last_line())
        if self._is_at_end():
            self._syntax(line, "Unexpected end of input.")
        else:
            self._syntax(line, msg)
        return None

    def _expect_delim(self, d: str, *, at_line: int | None = None) -> bool:
        if self._match_delim(d):
            if d == "}" and self._open_braces:
                self._open_braces.pop()
            return True

        line = at_line if at_line is not None else (self._peek().line if not self._is_at_end() else self._last_line())
        if self._is_at_end():
            if d == ";":
                self._syntax(line, "Missing semicolon ';'.")
            elif d == ")":
                self._syntax(line, "Missing closing parenthesis ')'.")
            elif d == "}":
                return False
            else:
                self._syntax(line, "Unexpected end of input.")
            return False

        if d == ";":
            self._syntax(line, "Missing semicolon ';'.")
        elif d == ")":
            self._syntax(line, "Missing closing parenthesis ')'.")
        elif d == "}":
            self._syntax(line, "Missing closing brace '}'.")
        elif d == "(":
            self._syntax(line, "Missing opening parenthesis '('.")
        else:
            self._syntax(line, f"Expected '{d}'.")
        return False

    def _syntax(self, line: int, msg: str) -> None:
        if not self.errors or self.errors[-1].line != line or self.errors[-1].message != msg:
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
