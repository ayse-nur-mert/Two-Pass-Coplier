from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Symbol:
    name: str
    type_name: str  # "int" | "float"
    scope: str
    line: int
    memory_offset: int


@dataclass
class SymbolTable:
    """Global kapsam sembol tablosu (basit tek kapsam)."""

    symbols: dict[str, Symbol] = field(default_factory=dict)
    _next_offset: int = 0

    def declare(self, name: str, type_name: str, line: int, scope: str = "global") -> Optional[str]:
        if name in self.symbols:
            return f"'{name}' bu kapsamda zaten bildirilmiş (satır {self.symbols[name].line})"
        offset = self._next_offset
        self._next_offset += 4
        self.symbols[name] = Symbol(
            name=name,
            type_name=type_name,
            scope=scope,
            line=line,
            memory_offset=offset,
        )
        return None

    def lookup(self, name: str) -> Optional[Symbol]:
        return self.symbols.get(name)

    def rows(self) -> list[tuple[str, str, str, str, str]]:
        return [
            (s.name, s.type_name, s.scope, str(s.memory_offset), str(s.line))
            for s in sorted(self.symbols.values(), key=lambda x: x.line)
        ]
