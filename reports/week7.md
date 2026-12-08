# Week 7 Progress Report: Intermediate Representation – Three-Address Code

## 1. What Was Built
- Three-Address Code (TAC) data structures in `src/zara/ir/tac.py`.
- TAC Generator in `src/zara/ir/tac_generator.py` converting AST to standardized three-address instructions.
- Full instruction set covering:
  - Arithmetic and logic: `ASSIGN`, `ADD`, `SUB`, `MUL`, `DIV`, `GT`, `EQ`.
  - Control flow: `LABEL`, `JMP` (unconditional jump), `JZ` (jump if zero / false), `JNZ` (jump if non-zero / true).
  - Subprograms: `PARAM`, `CALL`, `RETURN`, `FUNC_START`, `FUNC_END`.
  - Data structures: `NEW_ARRAY`, `ARR_LOAD`, `ARR_STORE`, `NEW_STACK`, `STK_PUSH`, `STK_POP`, `STK_PEEK`, `STK_EMPTY`.
  - Object-Oriented: `NEW_OBJ`, `GET_FIELD`, `SET_FIELD`, `CALL_METHOD`.
  - Built-in I/O: `PRINT`.
- Working **TAC Interpreter** in `src/zara/ir/tac_interpreter.py` that executes TAC instructions to produce concrete output.
- CLI inspection: `--tac` prints formatted three-address instructions.

## 2. Design Choices
- **Quadruple Representation:** Modeled as `(op, arg1, arg2, result)` tuples within `TACInstruction`, providing a clean, uniform interface for analysis and optimization.
- **TAC Interpreter:** Built directly into the codebase to enable automated semantic equivalence testing before and after compiler optimization.

## 3. Test Results
- Suite: `tests/test_tac.py`
- Executed 4 unit tests verifying arithmetic evaluation, conditional execution, loop countdowns, and array/stack manipulation in the TAC interpreter.
- All tests passed with 100% agreement between source intent and TAC execution.

## 4. Limitations
- TAC uses unbounded symbolic registers (`t0`, `t1`, ...). Mapping to physical registers or stack operands occurs in the Week 10 Code Generation phase.

## 5. How to Explain This (Viva Preparation)

### Talking Points
1. Three-Address Code (TAC) is a linearized intermediate representation where each instruction has at most one operator and at most three operand addresses.
2. TAC decouples machine-independent language features from target hardware specifics.
3. Complex nested expressions are linearized into sequences of simple operations storing partial results in compiler temporaries.
4. Structured control flow (`if`, `for`, `do-while`) is converted into conditional and unconditional jumps over symbolic labels.
5. High-level collection and OOP operations are modeled as primitive operations (`NEW_OBJ`, `GET_FIELD`, `STK_PUSH`).
6. We built an embedded TAC interpreter to prove correctness and verify optimization transformations.

### Key Algorithm: Linearization of Binary Expression
```
Algorithm GenBinary(left, op, right):
  1. p1 = Gen(left)
  2. p2 = Gen(right)
  3. t  = new_temp()
  4. Emit(TACInstruction(op, p1, p2, t))
  5. Return t
```

### Likely Examiner Questions & Model Answers
**Q1: Why translate an AST into Three-Address Code rather than compiling directly to machine code?**  
*Answer:* Direct compilation tightly couples the frontend parser to the target machine architecture. TAC provides a clean, machine-independent representation where optimizations (such as constant folding and dead code elimination) can be implemented once and reused across different hardware backends.

**Q2: What is the maximum number of memory addresses or operands in a single TAC instruction?**  
*Answer:* At most three: two source operands (`arg1`, `arg2`) and one destination (`result`). For example, `t1 = a - b`. Unary operations or assignments use two addresses (e.g. `x = t1`), and jumps use one (e.g. `goto L1`).

**Q3: How does your TAC interpreter assist in compiler verification?**  
*Answer:* The TAC interpreter executes the emitted TAC stream directly. By running sample programs in the interpreter, we prove that the generated intermediate code preserves the exact runtime semantics of the original Zara source code.
