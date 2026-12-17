# Week 10 Progress Report: Machine Code Generation

## 1. What Was Built
- Target Code Generator in `src/zara/codegen/generator.py`.
- Formulated and documented Target Instruction Set Architecture (ISA) in `docs/target_isa.md`.
- Stack-based Virtual Machine Simulator (ZSVM) in `src/zara/codegen/vm.py`.
- Complete bytecode instruction set implemented:
  - Stack management: `PUSH_INT`, `PUSH_FLOAT`, `PUSH_STR`, `LOAD`, `STORE`.
  - Arithmetic & Comparisons: `ADD`, `SUB`, `MUL`, `DIV`, `GT`, `EQ`.
  - Control flow: `JMP`, `JZ`, `JNZ`, `LABEL`, `HALT`.
  - Functions & Calls: `CALL`, `RET`.
  - Heap & Collections: `NEW_ARR`, `ARR_LOAD`, `ARR_STORE`, `NEW_STACK`, `STK_PUSH`, `STK_POP`, `STK_PEEK`, `STK_EMPTY`.
  - Object-Oriented: `NEW_OBJ`, `GET_FIELD`, `SET_FIELD`, `CALL_METHOD`.
  - Built-in I/O: `PRINT`.
- CLI integration: `--target` prints target assembly; `--run` executes code on the simulator and prints program output.

## 2. Design Choices
- **Stack Architecture Choice:** A stack machine architecture was selected over register-based assembly because it maps directly to post-order expression evaluation, minimizes complex register allocation algorithms, and enables clean, verifiable simulation.
- **Pure Python Virtual Machine:** Hand-crafted simulator with zero external dependencies, running anywhere Python 3.10+ is available.

## 3. Test Results
- Suite: `tests/test_codegen.py`
- Executed unit tests covering arithmetic execution, loop-based countdown sums, and complete object-oriented inheritance on the virtual machine.
- 100% agreement between expected mathematical results and simulator output.

## 4. Limitations
- Emits symbolic bytecode for the documented ZSVM stack architecture rather than host-specific binary machine code (e.g. x86_64 ELF/PE), ensuring cross-platform reproducibility on any OS.

## 5. How to Explain This (Viva Preparation)

### Talking Points
1. Code generation is the back-end compiler phase translating intermediate representation into executable target instructions.
2. We designed the Zara Stack Virtual Machine (ZSVM), a clean stack-based target architecture.
3. In a stack machine, operations pop their operands from the operand stack and push the result, eliminating the need for general-purpose registers.
4. Function and method calls establish stack frames to isolate local variables and save return addresses.
5. Control flow converts symbolic jump instructions (`JZ`, `JNZ`, `JMP`) into instruction address targets.
6. The simulator executes target bytecode directly, proving end-to-end correctness of the compilation pipeline.

### Key Algorithm: VM Instruction Execution Cycle
```
Algorithm VMCycle():
  While PC < InstructionCount and Opcode != HALT:
      Fetch instruction at PC
      Decode opcode
      Execute:
          PUSH_CONST: stack.push(operand)
          LOAD: stack.push(environment[var])
          STORE: environment[var] = stack.pop()
          ADD: stack.push(stack.pop() + stack.pop())
          JZ label: if stack.pop() == 0: PC = label_address; continue
          CALL func: push frame; PC = func_address; continue
          RET: pop frame; PC = return_address; continue
      PC = PC + 1
```

