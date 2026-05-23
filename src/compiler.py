from dataclasses import dataclass

from src.errors import CompilerError
from src.lexer.lexer import Lexer
from src.parser.ast import Program, indent_tree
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


def run_lexer(source: str) -> Lexer:
    lexer = Lexer(source)
    lexer.tokenize()
    return lexer


@dataclass
class ParserResult:
    ast_text: str
    errors: list[CompilerError]
    success: bool
    ast: Program | None = None


def run_parser(lexer: Lexer) -> ParserResult:
    parser = Parser(lexer.tokens)
    ast = parser.parse()

    sem_errors: list[CompilerError] = []
    if ast and not parser.errors:
        semantic = SemanticAnalyzer(lexer.symbol_table)
        sem_errors = semantic.analyze(ast)

    errors = parser.errors + sem_errors
    ast_text = (
        indent_tree(ast)
        if ast and not parser.errors
        else "(AST could not be built — fix syntax errors first)"
    )
    return ParserResult(
        ast_text=ast_text,
        errors=errors,
        success=len(errors) == 0 and ast is not None,
        ast=ast if ast and not parser.errors else None,
    )


def _symbol_table_text(lexer: Lexer) -> str:
    sym_lines = ["İsim | Tip | Kapsam | Bellek | Satır", "-----|-----|--------|--------|-----"]
    for row in lexer.symbol_table.rows():
        sym_lines.append(" | ".join(row))
    return "\n".join(sym_lines)


def compile_source(source: str) -> CompileResult:
    lexer = run_lexer(source)
    parser_out = run_parser(lexer)

    all_errors = lexer.errors + parser_out.errors
    return CompileResult(
        tokens_text=lexer.token_stream_text(),
        line_map_text=lexer.line_mapping_text(),
        symbol_table_text=_symbol_table_text(lexer),
        ast_text=parser_out.ast_text,
        errors=all_errors,
        success=len(all_errors) == 0 and parser_out.success,
    )
