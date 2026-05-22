from src.errors import CompilerError, ErrorKind
from src.lexer.symbol_table import SymbolTable
from src.parser.ast import (
    ASTNode,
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


class SemanticAnalyzer:
    def __init__(self, symbol_table: SymbolTable):
        self.symbol_table = symbol_table
        self.errors: list[CompilerError] = []
        self._declared: set[str] = set()

    def analyze(self, ast: Program | None) -> list[CompilerError]:
        self.errors.clear()
        self._declared: set[str] = set()
        if ast:
            for stmt in ast.statements:
                self._check_stmt(stmt)
        return self.errors

    def _check_stmt(self, node: ASTNode) -> None:
        if isinstance(node, Decl):
            if node.name in self._declared:
                self._sem(node.line, f"'{node.name}' bu kapsamda zaten bildirilmiş")
            else:
                self._declared.add(node.name)
        elif isinstance(node, Assign):
            self._require_var(node.name, node.line)
            t = self._check_expr(node.expr)
            # Tip uyumu: float değişkene int atanabilir
            sym = self.symbol_table.lookup(node.name)
            if sym and t:
                if sym.type_name == "int" and t == "float":
                    self._sem(node.line, f"'{node.name}' int tipinde; float ifade atanamaz")
        elif isinstance(node, If):
            self._check_expr(node.condition, expect_boolish=True)
            for s in node.then_block.statements:
                self._check_stmt(s)
            for s in node.else_block.statements:
                self._check_stmt(s)
        elif isinstance(node, While):
            self._check_expr(node.condition, expect_boolish=True)
            for s in node.body.statements:
                self._check_stmt(s)
        elif isinstance(node, Print):
            pass
        elif isinstance(node, Block):
            for s in node.statements:
                self._check_stmt(s)

    def _check_expr(self, node: ASTNode, expect_boolish: bool = False) -> str | None:
        if isinstance(node, Literal):
            return node.type_name
        if isinstance(node, Var):
            sym = self._require_var(node.name, node.line)
            return sym.type_name if sym else None
        if isinstance(node, Unary):
            return self._check_expr(node.operand)
        if isinstance(node, Binary):
            lt = self._check_expr(node.left)
            rt = self._check_expr(node.right)
            if node.op in ("&&", "||", "==", "!=", "<", ">", "<=", ">="):
                return "int"  # koşul sonucu sayısal kabul
            if lt and rt:
                if lt == "string" or rt == "string":
                    self._sem(node.line, "Aritmetik işlemde string kullanılamaz")
                    return None
                if lt == "float" or rt == "float":
                    return "float"
                return "int"
        return None

    def _require_var(self, name: str, line: int):
        if name not in self._declared:
            self._sem(line, f"'{name}' kullanılmadan önce bildirilmemiş")
            return None
        return self.symbol_table.lookup(name)

    def _sem(self, line: int, msg: str) -> None:
        self.errors.append(CompilerError(ErrorKind.SEMANTIC, line, msg))
