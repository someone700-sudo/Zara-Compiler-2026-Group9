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

