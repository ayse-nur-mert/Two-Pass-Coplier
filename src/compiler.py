from dataclasses import dataclass

from src.errors import CompilerError
from src.lexer.lexer import Lexer
from src.parser.ast import indent_tree
from src.parser.parser import Parser
from src.parser.semantic import SemanticAnalyzer


@dataclass
class CompileResult:
    tokens_text: str
    line_map_text: str
    symbol_table_text: str
    ast_text: str
    errors: list[CompilerError]
    success: bool


def compile_source(source: str) -> CompileResult:
    lexer = Lexer(source)
    lexer.tokenize()

    parser = Parser(lexer.tokens)
    ast = parser.parse()

    semantic = SemanticAnalyzer(lexer.symbol_table)
    sem_errors = semantic.analyze(ast)

    all_errors = lexer.errors + parser.errors + sem_errors
    ast_text = indent_tree(ast) if ast and not parser.errors else "(AST oluşturulamadı — sözdizimi hatalarını düzeltin)"

    sym_lines = ["İsim | Tip | Kapsam | Bellek | Satır", "-----|-----|--------|--------|-----"]
    for row in lexer.symbol_table.rows():
        sym_lines.append(" | ".join(row))

    return CompileResult(
        tokens_text=lexer.token_stream_text(),
        line_map_text=lexer.line_mapping_text(),
        symbol_table_text="\n".join(sym_lines),
        ast_text=ast_text,
        errors=all_errors,
        success=len(all_errors) == 0 and ast is not None,
    )
