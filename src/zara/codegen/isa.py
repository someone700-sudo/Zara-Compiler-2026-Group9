"""
Instruction Set Architecture (ISA) for the Zara Stack Virtual Machine (ZSVM).
Week 10: Target Machine Code Generation.
"""

from typing import Optional, Any


class Instruction:
    """A single instruction for the Zara Stack Virtual Machine."""

    def __init__(self, op: str, operand: Optional[Any] = None, operand2: Optional[Any] = None):
        self.op = op
        self.operand = operand
        self.operand2 = operand2

    def __str__(self) -> str:
        if self.operand2 is not None:
            return f"{self.op:<14} {self.operand}, {self.operand2}"
        elif self.operand is not None:
            return f"{self.op:<14} {self.operand}"
        return self.op

    def __repr__(self) -> str:
        return f"Instruction({self.op!r}, {self.operand!r}, {self.operand2!r})"
