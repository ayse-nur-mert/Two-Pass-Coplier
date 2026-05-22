from dataclasses import dataclass
from enum import Enum


class TokenCategory(Enum):
    KEYWORD = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    INTEGER_LITERAL = "INTEGER_LITERAL"
    FLOAT_LITERAL = "FLOAT_LITERAL"
    STRING_LITERAL = "STRING_LITERAL"
    OPERATOR = "OPERATOR"
    DELIMITER = "DELIMITER"


KEYWORDS = frozenset({"int", "float", "if", "else", "while", "print"})


@dataclass(frozen=True)
class Token:
    line: int
    column: int
    lexeme: str
    category: TokenCategory

    def display_type(self) -> str:
        return self.category.value

    def __str__(self) -> str:
        return f"{self.lexeme} ({self.display_type()})"
