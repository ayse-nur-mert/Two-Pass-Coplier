from dataclasses import dataclass
from enum import Enum


class ErrorKind(Enum):
    LEXICAL = "lexical"
    SYNTAX = "syntax"
    SEMANTIC = "semantic"


@dataclass
class CompilerError:
    kind: ErrorKind
    line: int
    message: str

    def format(self) -> str:
        kind_label = {
            ErrorKind.LEXICAL: "Lexical Error",
            ErrorKind.SYNTAX: "Syntax Error",
            ErrorKind.SEMANTIC: "Semantic Error",
        }[self.kind]
        return f"Line {self.line}: {kind_label}: {self.message}"
