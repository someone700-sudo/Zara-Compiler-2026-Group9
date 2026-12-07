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

## 5. How to Explain This (Viva Preparation)

### Talking Points
1. Semantic analysis decorates the AST with type information and verifies static contextual constraints that context-free grammars cannot capture.
2. We implemented a two-pass architecture to support forward referencing of classes and functions.
3. Zara permits implicit widening from `Integer` to `Float`, but strictly prohibits narrowing from `Float` to `Integer`.
4. Division by constant zero is caught at compile-time as a semantic error.
5. Generic data structures (`Array<T>`, `Stack<T>`) enforce element type invariants during assignments and method invocations.
6. The analyzer does not halt on the first error; it logs all semantic violations to provide comprehensive feedback.

### Key Algorithm: Type Compatibility & Widening
```
Algorithm TypesCompatible(targetType, sourceType):
  1. If targetType == sourceType: Return True
  2. If targetType == 'Float' and sourceType == 'Integer': Return True (Widening)
  3. If targetType and sourceType are Classes:
       Traverse inheritance chain of sourceType:
         If ancestor == targetType: Return True (Subtyping)
  4. Return False
```

### Likely Examiner Questions & Model Answers
**Q1: Why is semantic analysis necessary if a program is already syntactically valid?**  
*Answer:* Syntax analysis only validates program structure against context-free grammar rules (e.g., matching parentheses, statement layout). It cannot detect context-sensitive errors such as using an undeclared variable, adding a string to an integer, or pushing the wrong data type onto a typed stack.

**Q2: How does your semantic analyzer handle forward references to classes or functions?**  
*Answer:* We implemented a two-pass algorithm. In the first pass, all class structures and function signatures are registered in the global symbol table without inspecting function bodies. In the second pass, bodies and expressions are analyzed with all types and subprograms already visible.

**Q3: How does your compiler catch pushing an invalid type onto a Stack at compile time?**  
*Answer:* When inspecting `st.push(item)`, the analyzer extracts the generic element type $T$ from `st`'s declared type `Stack<T>`. It then analyzes the expression `item` to determine its type and calls `types_compatible(T, item_type)`. If incompatible, a semantic error is logged.
