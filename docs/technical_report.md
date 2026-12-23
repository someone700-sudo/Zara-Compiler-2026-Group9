# Zara Compiler Technical Report

**Course:** CCS 3207 Compiler Construction  
**Project Title:** Design and Implementation of the Zara Programming Language Compiler  
**Target:** Python 3.10+ (Standard Library Only, No External Dependencies)  
**Authors:** BSc Computer Science Group [Group X] (4 Members)  

> **Note on Team Size:** Our group has 4 members. The course assignment specifies exactly 5; we have requested/are requesting an exemption from the course lecturer and are submitting transparently with 4 active contributors.

---

## 1. Executive Summary
This report details the architectural design, formal grammar, intermediate representations, optimization passes, and target execution environment of the **Zara Programming Language Compiler**, developed for CCS 3207 Compiler Construction.

Zara is a strictly typed object-oriented language featuring:
- Five data types: `Integer`, `Float`, `String`, `Array<T>`, and `Stack<T>`.
- Exactly six operators: Assignment (`=`), Multiplication (`*`), Division (`/`), Subtraction (`-`), Greater Than (`>`), and Equality (`==`).
- Three control structures: `if-else`, `for`, and `do-while`.
- Subprograms (functions and class methods) and Single Inheritance OOP (`class`, `extends`, `new`, `this`, and method overriding).
- Built-in I/O subprogram `print(expr)`.

The compiler was constructed from scratch using Python's standard library without third-party parser generators or libraries. It implements a complete 8-phase pipeline with verified intermediate representations and runtime simulation.

---

## 2. Compiler Architecture & Pipeline Overview

```
Source Code (.zara)
        │
        ▼
┌──────────────────┐
│ Lexical Analyzer │ ◄── Regular Expressions, Token stream with line/col
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Syntax Analyzer │ ◄── Dual Parsers: LL(1) Recursive Descent + Bottom-Up Shift-Reduce
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Semantic Analyzer│ ◄── Multi-pass Type Checking, Scope Management, Collection Safety
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ SDT Translation  │ ◄── Synthesized Attributes (.place, .code, .type, labels)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  TAC Generator   │ ◄── Quadruple Three-Address Code with TAC Interpreter
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Code Optimizer  │ ◄── Constant Folding, Dead Code Elimination, LICM
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Code Generator  │ ◄── Zara Stack Virtual Machine (ZSVM) Bytecode
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│    Virtual VM    │ ◄── Stack-based Runtime Simulator proving program execution
└──────────────────┘
```

---

## 3. Phase-by-Phase Technical Implementation

### 3.1 Symbol Table (Week 1)
- **Data Structure:** Stack of hash tables (`list[dict[str, SymbolInfo]]`).
- **Features:** Lexical scoping, variable shadowing, duplicate declaration detection, element type tracking for `Array<T>` and `Stack<T>`, and class inheritance member resolution.
- **Operations:** `add`, `update`, `search`, and `retrieve`.

### 3.2 Lexical Analysis (Week 2)
- **Engine:** Compiled deterministic regexes using Python's standard `re` module.
- **Operator Enforcement:** Restricts tokens strictly to the six permitted operators (`=`, `*`, `/`, `-`, `>`, `==`). Unary minus and non-spec operators are rejected.
- **Comment Handling:** Intercepts single-line (`//`) and multi-line (`/* ... */`) comments while maintaining exact line and column counts.
- **Recovery:** Skips illegal characters and reports unterminated strings.

### 3.3 Syntax Analysis — Dual Parser Architecture (Weeks 3 & 4)
- **Top-Down Parser:** Recursive descent parser implementing an LL(1) grammar with left recursion eliminated. Uses precedence climbing across arithmetic and relational expressions. Panic-mode recovery synchronizes on semicolons (`;`) and block boundaries (`}`).
- **Bottom-Up Parser:** Hand-implemented Shift-Reduce parser with trace recording and conflict resolution:
  - Precedence conflicts resolved in favor of Shift when lookahead has higher precedence.
  - Associativity conflicts resolved in favor of Reduce for left-associative operators.
  - Dangling-else conflict resolved in favor of Shift.
- **AST Compatibility:** Both parsers emit identical AST structures, verified via automated tree equality tests.

### 3.4 Semantic Analysis (Week 5)
- **Type Checking:** Validates operand types for all operators. Allows implicit widening from `Integer` to `Float`; strictly forbids narrowing from `Float` to `Integer`.
- **Zero Division:** Detects compile-time division by constant zero (`10 / 0`).
- **Generic Collection Safety:** Enforces integer indexing on `Array<T>` and verifies element type consistency when invoking `Stack<T>.push(val)`.
- **Object-Oriented Verification:** Validates single inheritance hierarchies, detects circular inheritance, and enforces identical parameter and return type signatures on overridden methods.
- **Error Reporting:** Collects all semantic errors in one pass.

### 3.5 Syntax-Directed Translation (Week 6)
- **Attributes:** Computes synthesized attributes (`.place`, `.code`, `.type`, `.truelabel`, `.falselabel`) bottom-up over the AST.
- **Linearization:** Emits intermediate instruction sequences buffering sub-tree computations.

### 3.6 Intermediate Representation: Three-Address Code (Week 7)
- **Format:** Linear quadruple representation `(op, arg1, arg2, result)` with symbolic temporaries (`t0`, `t1`, ...) and jump labels (`L0`, `L1`, ...).
- **Embedded Interpreter:** A complete TAC Interpreter that executes TAC instructions directly, verifying runtime semantics before code optimization.

### 3.7 Code Optimization (Week 8)
- **Constant Folding & Propagation:** Pre-computes arithmetic on known constants at compile time and propagates values downstream.
- **Dead Code Elimination (DCE):** Removes assignments to unused compiler temporaries and eliminates unreachable code following unconditional jumps.
- **Loop-Invariant Code Motion (LICM):** Hoists computations inside loops whose operands are constant or defined outside the loop body before the loop header.
- **Preservation:** The TAC Interpreter verifies that optimized programs produce identical results to unoptimized code.

### 3.8 Object-Oriented Code & Virtual Machine Generation (Weeks 9 & 10)
- **Target ISA:** Zara Stack Virtual Machine (ZSVM) instruction set featuring operand stack evaluation, activation frame management, dynamic heap allocation, and dynamic method dispatch.
- **Simulator:** Hand-written virtual machine executing ZSVM bytecode to completion.

### 3.9 Error Handling and Recovery Integration (Week 11)
- **Unified Diagnostics:** Reports Phase, Line, Column, Description, and Suggested Fix.
- **CLI Interface:** Provides `--tokens`, `--ast`, `--parse-trace`, `--symbols`, `--semantic`, `--attributes`, `--tac`, `--optimized`, `--target`, `--run`, and `--all`.

---

## 4. Verification & Testing Methodology
The compiler was verified through a three-stage automated testing suite (`tests/run_tests.py`):
1. **Modular Unit Tests:** 34 unit tests covering every isolated module.
2. **End-to-End Valid Samples:** Validating complete programs (`sample1_basics.zara`, `sample2_collections_loops.zara`, `sample3_oop_inheritance.zara`) compiled and executed on the VM against expected output files.
3. **Error Recovery Verification:** Validating lexical, syntactic, semantic, and multi-phase error detection and recovery.

All 34 unit tests and 7 sample suites passed with 100% success.

---

## 5. Challenges Encountered & Solutions

| Challenge | Root Cause | Solution Implemented |
|-----------|------------|----------------------|
| **Operator Restriction** | Spec permits only 6 operators; lacks `+`, `<`, unary minus | Negative numbers written as `0 - x`; addition simulated as `a - (0 - b)`; less-than achieved by swapping operands (`b > a`). |
| **Dangling Else Conflict** | Ambiguity in bottom-up shift-reduce parsing | Documented and resolved by prioritizing Shift to associate `else` with the nearest preceding `if`. |
| **Execution Fall-Through** | Functions declared at top-level falling into execution at PC 0 | Emitted a top-level `JMP __main__` instruction over subprogram bodies to start execution at the first script statement. |
| **Method Inheritance** | Subclass invoking an inherited method not declared in its own class body | Implemented inheritance traversal in VM dynamic dispatch, walking up parent classes until resolving the method label. |

---

## 6. Conclusion
The Zara compiler project successfully satisfies all technical and pedagogical requirements of CCS 3207. Every phase—from regex lexical analysis to stack virtual machine execution—has been implemented from first principles using standard Python 3.10+, thoroughly tested, and documented.
