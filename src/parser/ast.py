from dataclasses import dataclass, field
from typing import Optional, Union


def indent_tree(node: "ASTNode", level: int = 0) -> str:
    prefix = "  " * level
    lines = [f"{prefix}{node.node_type()}"]
    for child in node.children():
        if isinstance(child, ASTNode):
            lines.append(indent_tree(child, level + 1))
        elif child is not None:
            lines.append(f"{prefix}  @{child}")
    return "\n".join(lines)


class ASTNode:
    def node_type(self) -> str:
        raise NotImplementedError

    def children(self) -> list:
        raise NotImplementedError


@dataclass
class Program(ASTNode):
    statements: list[ASTNode] = field(default_factory=list)

    def node_type(self) -> str:
        return "Program"

    def children(self) -> list:
        return self.statements


@dataclass
class Block(ASTNode):
    statements: list[ASTNode]

    def node_type(self) -> str:
        return "Block"

    def children(self) -> list:
        return self.statements


@dataclass
class Decl(ASTNode):
    type_name: str
    name: str
    line: int

    def node_type(self) -> str:
        return f"Decl({self.type_name} {self.name})"

    def children(self) -> list:
        return []


@dataclass
class Assign(ASTNode):
    name: str
    expr: ASTNode
    line: int

    def node_type(self) -> str:
        return f"Assign({self.name})"

    def children(self) -> list:
        return [self.expr]


@dataclass
class If(ASTNode):
    condition: ASTNode
    then_block: Block
    else_block: Block
    line: int

    def node_type(self) -> str:
        return "If"

    def children(self) -> list:
        return [self.condition, self.then_block, self.else_block]


@dataclass
class While(ASTNode):
    condition: ASTNode
    body: Block
    line: int

    def node_type(self) -> str:
        return "While"

    def children(self) -> list:
        return [self.condition, self.body]


@dataclass
class Print(ASTNode):
    value: str
    line: int

    def node_type(self) -> str:
        return f'Print("{self.value}")'

    def children(self) -> list:
        return []


@dataclass
class Binary(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode

    def node_type(self) -> str:
        return f"Binary({self.op})"

    def children(self) -> list:
        return [self.left, self.right]


@dataclass
class Unary(ASTNode):
    op: str
    operand: ASTNode

    def node_type(self) -> str:
        return f"Unary({self.op})"

    def children(self) -> list:
        return [self.operand]


@dataclass
class Literal(ASTNode):
    value: Union[int, float, str]
    type_name: str  # int | float | string

    def node_type(self) -> str:
        return f"Literal({self.value}:{self.type_name})"

    def children(self) -> list:
        return []


@dataclass
class Var(ASTNode):
    name: str
    line: int

    def node_type(self) -> str:
        return f"Var({self.name})"

    def children(self) -> list:
        return []


Expr = Union[Binary, Unary, Literal, Var]
