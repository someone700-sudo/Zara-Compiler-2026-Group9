# Week 3 Progress Report: Syntax Analysis – Top-Down Parsing

## 1. What Was Built
- Hand-written Recursive Descent Parser in `src/zara/parser/recursive_descent.py`.
- Complete AST class hierarchy in `src/zara/ast/nodes.py` (Program, VarDecl, FunctionDecl, ClassDecl, FieldDecl, MethodDecl, Block, Assignment, IfStmt, ForStmt, DoWhileStmt, ReturnStmt, PrintStmt, BinaryOp, Literals, Calls, Indexing, MemberAccess).
- Parsing support for:
  - Variable declarations with mandatory initialization.
  - Subprograms (functions and class methods).
  - Classes with single inheritance (`extends`).
  - Control structures (`if-else`, `for`, `do-while`).
  - Expressions with strict precedence climbing:
    - Multiplicative (`*`, `/`) > Subtractive (`-`) > Relational (`>`) > Equality (`==`).
  - Built-in `print` statement.
  - Collection expressions (array indexing `a[i]`, array literals `[1, 2, 3]`, object instantiation `new Class()`, stack instantiation `new Stack()`).
- Panic-mode error recovery synchronizing on semicolons (`;`) and block delimiters (`}`).
- AST pretty-printer function `format_ast()` for CLI inspection via `--ast`.

## 2. Design Choices
- **Precedence Climbing Architecture:** Expressions are parsed through layered helper methods (`parse_equality` calls `parse_comparison` calls `parse_subtraction` calls `parse_multiplication` calls `parse_primary`). This eliminates left recursion while maintaining left-associativity and correct operator precedence.
- **AST Decoupling:** The AST nodes are completely independent of parser implementation, allowing Week 4's Bottom-Up parser to produce identical AST structures.

## 3. Test Results
- Suite: `tests/test_parser.py`
- Executed 5 comprehensive unit tests:
  - Declarations across all Zara data types.
  - Operator precedence verification (e.g. `10 - 2 * 3` correctly structures `*` beneath `-`).
  - Control flow statements (`if-else`, `for`, `do-while`).
  - Class declarations with inheritance and functions.
  - Panic-mode recovery upon encountering syntax errors.
- All tests passed with 100% success.

## 4. Limitations
- Expressions only permit the six spec-defined operators. Expressions containing unauthorized operators like `+` trigger syntax/lexical error reporting.


