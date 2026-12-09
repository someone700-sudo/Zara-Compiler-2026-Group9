# Week 5 Progress Report: Semantic Analysis

## 1. What Was Built
- Multi-pass Semantic Analyzer in `src/zara/semantic/analyzer.py`.
- Comprehensive type checking:
  - Numeric operands enforcement for `*`, `/`, `-`, `>`.
  - Implicit widening of `Integer` to `Float` in mixed expressions and assignments.
  - Strict rejection of implicit narrowing from `Float` to `Integer`.
  - Comparison operator typing (`>` and `==` yield `Integer` 1 or 0).
  - Compile-time detection of division by constant zero (`0` or `0.0`).
- Scope management & symbol validation using the Week 1 `SymbolTable`:
  - Enforces declaration before use.
  - Prevents redefinition within the same scope.
  - Supports variable shadowing in nested scopes.
- Subprogram and OOP validation:
  - Function and method arity and parameter type consistency.
  - Return type checking against declared function signatures.
  - Method overriding compatibility (subclasses must maintain identical signatures).
  - Class field existence checks and validation of `this`.
- Generic container type safety:
  - `Array<T>` integer indexing and element homogeneity.
  - `Stack<T>` built-ins type checking (e.g. flagging a string pushed onto `Stack<Integer>`).
- Full non-stopping error reporting: Collects all semantic errors in one pass.

## 2. Design Choices
- **Two-Pass Architecture:** Pass 1 gathers top-level class schemas and function signatures, enabling forward referencing of types and functions. Pass 2 performs full type propagation and statement checking.
- **Strict Adherence to Zara Spec:** Prohibits implicit conversions outside the allowed `Integer -> Float` widening rule.

## 3. Test Results
- Suite: `tests/test_semantic.py`
- Executed 6 unit tests covering:
  - Implicit widening (`Integer -> Float`).
  - Rejection of `Float -> Integer` narrowing.
  - Division by constant zero compile-time error.
  - Undeclared identifier detection.
  - Stack generic type safety (`push` type violation).
  - Method overriding signature mismatch.
- All 6 tests passed.

## 4. Limitations
- Generics are specialized for `Array<T>` and `Stack<T>` as required by the assignment; arbitrary user-defined generic classes are outside the language specification.

