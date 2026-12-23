# Week 11 Progress Report: Error Handling, Recovery, and Pipeline Integration

## 1. What Was Built
- Unified Error Reporting & Recovery module in `src/zara/errors/error_handler.py`.
- Formatted diagnostics across all four compiler phases: Lexical, Syntax, Semantic, and Runtime.
- Detailed error messages recording: Phase, Line, Column, Description, and Actionable Suggested Fix.
- Robust error recovery mechanisms:
  - **Lexer Recovery:** Skips illegal characters and resumes tokenizing subsequent input.
  - **Parser Recovery:** Panic-mode synchronization at statement boundaries (`;`), block boundaries (`}`), and major declaration keywords (`class`, `function`, `if`, `for`, `do`, `return`, `print`, and type keywords).
  - **Semantic Recovery:** Accumulates all type, scope, arity, and collection consistency errors without halting on the first error.
- Comprehensive CLI Driver in `main.py` integrating all 11 weeks of development with flags:
  `--tokens`, `--ast`, `--parse-trace`, `--symbols`, `--semantic`, `--attributes`, `--tac`, `--optimized`, `--target`, `--run`, `--all`, `--demo-symbols`.
- Test suite and end-to-end regression runner `tests/run_tests.py`.

## 2. Design Choices
- **Multi-Phase Accumulation:** Instead of raising fatal exceptions, the compiler buffers all diagnostic messages in the `ErrorHandler` instance. This allows students and developers to see all lexical, syntactic, and semantic flaws in a single compilation run.
- **Panic-Mode Synchronization:** Restores parser stability upon reaching reliable phrase terminators, preventing cascading syntax error storms.

## 3. Test Results
- Suite: `tests/run_tests.py` (Stage 3: Error Detection & Multi-Phase Recovery)
- Tested with:
  - `samples/invalid/lexical_error.zara`: Successfully detected illegal characters (`@`, `$`) and unterminated strings with recovery.
  - `samples/invalid/syntax_error.zara`: Successfully caught missing semicolons and synchronized across statement boundaries.
  - `samples/invalid/semantic_error.zara`: Successfully caught constant zero division, narrowing float assignments, undeclared variables, and stack type violations in one pass.
  - `samples/invalid/multi_error_recovery.zara`: Successfully caught and reported Lexical, Syntax, and Semantic errors simultaneously.
- 100% pass rate.

## 4. Limitations
- Automatic error repair is limited to panic-mode phrase skipping; synthesizing missing tokens or guessing intent could mask structural programmer errors.

## 5. How to Explain This (Viva Preparation)

### Talking Points
1. Error handling separates a production compiler from a toy prototype: it must provide actionable feedback rather than crashing.
2. Every error diagnostic records the compiler phase, line number, column number, explanatory message, and concrete suggested fix.
3. Lexical recovery skips unauthorized characters to continue scanning the token stream.
4. Syntactic recovery uses panic-mode synchronization: when an unexpected token occurs, the parser logs the error and discards tokens until finding a synchronization token (`;` or `}`).
5. Semantic recovery continues AST traversal after logging type or scope mismatches, uncovering all semantic bugs in a single run.
6. The CLI driver provides flags for every individual phase, demonstrating modular compiler construction.

### Key Algorithm: Panic-Mode Synchronization
```
Algorithm Synchronize():
  enter_panic_mode()
  While current_token != EOF:
      If current_token == ';' or current_token == '}':
          advance()
          exit_panic_mode()
          Return
      If current_token in StatementKeywords (class, function, if, for, do, print, types):
          exit_panic_mode()
          Return
      advance()
  exit_panic_mode()
```

### Likely Examiner Questions & Model Answers
**Q1: What is panic-mode error recovery and why did you choose it for the parser?**  
*Answer:* Panic-mode is a syntax error recovery technique where the parser discards incoming tokens until a designated synchronizing token (such as a semicolon or closing brace) is reached. We chose it because it is simple, guaranteed not to enter an infinite loop, and quickly re-synchronizes the parser to continue checking downstream statements.

**Q2: Why is it important not to stop compilation at the very first error?**  
*Answer:* If a compiler stops on the first error, the programmer is forced into a tedious cycle of fixing one error, recompiling, discovering a second error, and repeating. Reporting all lexical, syntactic, and semantic errors in one compilation run dramatically improves developer productivity.

**Q3: How does your compiler ensure that cascading errors do not overwhelm the user?**  
*Answer:* While in panic mode, the parser suppresses duplicate error reporting for skipped tokens until it successfully synchronizes on a clean statement boundary, ensuring that only genuine root-cause syntax errors are reported.
