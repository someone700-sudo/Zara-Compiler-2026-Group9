# Week 8 Progress Report: Code Optimization

## 1. What Was Built
- Three-Address Code Optimizer in `src/zara/optimizer/optimizer.py`.
- Implemented three classic machine-independent optimization techniques:
  1. **Constant Folding & Constant Propagation:** Evaluates constant expressions at compile time (e.g. `5 * 4 - 2` $\to$ `18`) and forwards known constant values into downstream instructions.
  2. **Dead Code Elimination (DCE):** Eliminates unused compiler temporaries and strips unreachable code blocks following unconditional jumps or returns.
  3. **Loop-Invariant Code Motion (LICM):** Identifies loop bodies and hoists invariant calculations outside the loop header.
- Detailed `OptimizationReport` reporting before/after instruction counts, percentage reductions, and per-transformation logs.
- Documented optimizer architecture in `docs/optimizer_notes.md`.
- CLI `--optimized` displaying before-and-after TAC code with highlighted transformations.

## 2. Design Choices
- **Safe Transformation Invariants:** Only compiler temporaries (`t0`, `t1`, ...) without external side effects are eliminated; user variables and I/O operations are strictly preserved.
- **Equivalence Verification:** Every optimization pass is checked against the TAC Interpreter to guarantee that runtime output remains 100% identical.

## 3. Test Results
- Suite: `tests/test_optimizer.py`
- Executed unit tests validating constant folding, instruction count reduction, and semantic output equivalence across arithmetic, loops, and array manipulation.
- All tests passed.

## 4. Limitations
- LICM operates on single-entry loops. Deeply nested non-reducible control flow graphs would require dominator tree analysis, which is not required for the standard Zara loop constructs.

