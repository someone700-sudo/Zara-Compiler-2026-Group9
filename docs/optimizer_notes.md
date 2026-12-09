# Zara Code Optimizer Documentation

**Course:** CCS 3207 Compiler Construction  
**Milestone:** Week 8  

---

## 1. Overview
The Zara Code Optimizer operates on the Three-Address Code (TAC) intermediate representation. It applies three core machine-independent optimization techniques:
1. **Constant Folding & Constant Propagation**
2. **Loop-Invariant Code Motion (LICM)**
3. **Dead Code Elimination (DCE)**

The optimizations preserve semantic behavior: programs produce identical output before and after optimization, verified via the TAC Interpreter.

---

## 2. Optimization Techniques

### 2.1 Constant Folding & Constant Propagation
- **Concept:** Expressions with operands known at compile time are evaluated immediately, replacing the operation with a single literal value.
- **Example:**
  ```
  Before:
    t0 = 5 * 2
    t1 = t0 - 3
  After:
    t0 = 10
    t1 = 7
  ```
- **Benefit:** Eliminates runtime arithmetic computations and simplifies expressions for downstream passes.

### 2.2 Loop-Invariant Code Motion (LICM)
- **Concept:** Computations inside a loop body whose operands never change across iterations (i.e. invariants) are hoisted outside the loop header.
- **Example:**
  ```
  Before:
    L_start:
      t0 = x * 2      // x is not modified inside the loop
      y = y - t0
      goto L_start
  After:
    t0 = x * 2        // Hoisted before loop!
    L_start:
      y = y - t0
      goto L_start
  ```
- **Benefit:** Replaces $N$ evaluations per loop with a single evaluation before entering the loop.

### 2.3 Dead Code Elimination (DCE)
- **Concept:**
  1. Identifies and removes instructions writing to compiler temporaries (`t0`, `t1`, ...) that are never subsequently read.
  2. Identifies and removes unreachable instructions following unconditional jumps (`goto`) or `return` statements before the next label.
- **Example:**
  ```
  Before:
    goto L_end
    t5 = 42           // Unreachable dead code
    print t5
    L_end:
  After:
    goto L_end
    L_end:
  ```
- **Benefit:** Reduces code size and improves instruction cache locality.
