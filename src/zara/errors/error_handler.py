"""
Unified error handling and reporting for the Zara compiler.

WHY: All compiler phases (lexer, parser, semantic analyzer) report errors through
this central module so that multiple errors can be collected and displayed in one
run, rather than stopping at the first error. This also enables panic-mode
recovery in the parser — once an error is detected, the parser can skip tokens
to a synchronization point and continue.
"""

from enum import Enum
from typing import List, Optional


class ErrorPhase(Enum):
    """Compiler phase where the error was detected."""
    LEXER = "Lexical"
    PARSER = "Syntax"
    SEMANTIC = "Semantic"
    RUNTIME = "Runtime"


class CompilerError:
    """
    Represents a single compiler error with location and context.
    Each error records the phase that caught it, the source location (line/col),
    a human-readable message, and an optional suggestion for how to fix it.
    """

    def __init__(self, phase: ErrorPhase, line: int, col: int,
                 message: str, suggestion: Optional[str] = None):
        self.phase = phase
        self.line = line
        self.col = col
        self.message = message
        self.suggestion = suggestion

    def __str__(self) -> str:
        result = f"[{self.phase.value} Error] Line {self.line}, Col {self.col}: {self.message}"
        if self.suggestion:
            result += f"\n  Suggestion: {self.suggestion}"
        return result

    def __repr__(self) -> str:
        return (f"CompilerError({self.phase.value}, L{self.line}:C{self.col}, "
                f"{self.message!r})")


class ErrorHandler:
    """
    Central error collector for the Zara compiler.

    WHY: Instead of raising exceptions on the first error, we accumulate all
    errors so the user sees everything wrong with their program in one shot.
    The parser uses panic-mode recovery (skip to ';' or '}') to continue after
    a syntax error. The semantic analyzer continues checking after type errors.
    """

    def __init__(self):
        self.errors: List[CompilerError] = []
        self._panic_mode: bool = False

    # ---- Reporting ----

    def report(self, phase: ErrorPhase, line: int, col: int,
               message: str, suggestion: Optional[str] = None) -> None:
        """Report an error from any compiler phase."""
        error = CompilerError(phase, line, col, message, suggestion)
        self.errors.append(error)

    # ---- Queries ----

    def has_errors(self) -> bool:
        return len(self.errors) > 0

    def error_count(self) -> int:
        return len(self.errors)

    def get_errors(self, phase: Optional[ErrorPhase] = None) -> List[CompilerError]:
        """Get all errors, optionally filtered by phase."""
        if phase is None:
            return list(self.errors)
        return [e for e in self.errors if e.phase == phase]

    def clear(self) -> None:
        self.errors.clear()
        self._panic_mode = False

    # ---- Panic-mode recovery (used by the parser) ----

    def enter_panic_mode(self) -> None:
        self._panic_mode = True

    def exit_panic_mode(self) -> None:
        self._panic_mode = False

    def in_panic_mode(self) -> bool:
        return self._panic_mode

    # ---- Formatting ----

    def format_errors(self) -> str:
        """Format all errors for display, grouped and numbered."""
        if not self.errors:
            return "No errors found."
        lines = [
            "",
            "=" * 60,
            f"  COMPILATION ERRORS ({len(self.errors)} found)",
            "=" * 60,
        ]
        for i, error in enumerate(self.errors, 1):
            lines.append(f"\n  {i}. {error}")
        lines.append("\n" + "=" * 60)
        return "\n".join(lines)

    def format_summary(self) -> str:
        """One-line summary of error counts by phase."""
        if not self.errors:
            return "Compilation successful. No errors."
        by_phase: dict = {}
        for e in self.errors:
            name = e.phase.value
            by_phase[name] = by_phase.get(name, 0) + 1
        parts = [f"{count} {phase}" for phase, count in by_phase.items()]
        return f"Compilation failed: {', '.join(parts)} error(s)."
