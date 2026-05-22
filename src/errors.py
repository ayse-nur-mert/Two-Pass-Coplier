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
        return f"[{self.kind.value.upper()}] Satır {self.line}: {self.message}"
