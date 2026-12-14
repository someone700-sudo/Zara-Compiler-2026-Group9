# Target Instruction Set Architecture (ISA) & Virtual Machine

**Course:** CCS 3207 Compiler Construction  
**Milestone:** Week 10  
**Target:** Zara Stack Virtual Machine (ZSVM)

---

## 1. Architectural Model
The Zara Stack Virtual Machine (ZSVM) is a high-performance stack-based virtual machine designed specifically for executing compiled Zara programs.

```
┌──────────────────────────────────────────────┐
│           Zara Stack Virtual Machine         │
│                                              │
│  ┌──────────────┐     ┌───────────────────┐  │
│  │ Program      │     │ Operand Stack     │  │
│  │ Counter (PC) │     │ (Evaluation)      │  │
│  └──────┬───────┘     └─────────┬─────────┘  │
│         ▼                       ▼            │
│  ┌──────────────┐     ┌───────────────────┐  │
│  │ Instructions │     │ Call Stack &      │  │
│  │ Memory       │     │ Activation Frames │  │
│  └──────────────┘     └───────────────────┘  │
│                               ▲              │
│                       ┌───────┴───────────┐  │
│                       │ Heap (Objects,    │  │
│                       │ Arrays, Stacks)   │  │
│                       └───────────────────┘  │
└──────────────────────────────────────────────┘
```

## 2. Memory & Storage Model
1. **Operand Stack:** Used for evaluating expressions. Operations pop arguments and push results.
2. **Environment Frames:** Local variable storage per function/method activation record.
3. **Heap Storage:** Dynamically allocated memory for class objects, arrays, and stacks.

## 3. Instruction Set Summary

| Opcode | Operands | Description |
|--------|----------|-------------|
| `PUSH_INT` | `val: int` | Push integer literal onto operand stack |
| `PUSH_FLOAT` | `val: float` | Push float literal onto operand stack |
| `PUSH_STR` | `val: str` | Push string literal onto operand stack |
| `LOAD` | `var_name` | Push variable value from current frame onto stack |
| `STORE` | `var_name` | Pop value from stack and store into variable |
| `ADD` | None | Pop 2 values, compute `v1 + v2`, push result |
| `SUB` | None | Pop 2 values, compute `v1 - v2`, push result |
| `MUL` | None | Pop 2 values, compute `v1 * v2`, push result |
| `DIV` | None | Pop 2 values, compute `v1 / v2`, push result |
| `GT` | None | Pop 2 values, push `1` if `v1 > v2` else `0` |
| `EQ` | None | Pop 2 values, push `1` if `v1 == v2` else `0` |
| `PRINT` | None | Pop top value from stack and print to stdout |
| `JMP` | `label` | Unconditional jump to target label |
| `JZ` | `label` | Pop value; jump to label if zero (false) |
| `JNZ` | `label` | Pop value; jump to label if non-zero (true) |
| `CALL` | `func_name, nargs` | Push activation frame, jump to function label |
| `RET` | None | Pop return value, restore caller frame, resume PC |
| `HALT` | None | Terminate virtual machine execution |
| `NEW_ARR` | None | Pop size, allocate array on heap, push reference |
| `ARR_LOAD` | None | Pop index, pop array ref, push element |
| `ARR_STORE` | None | Pop value, pop index, pop array ref, store element |
| `NEW_STACK` | None | Allocate new stack structure, push reference |
| `STK_PUSH` | None | Pop value, pop stack ref, push value onto stack |
| `STK_POP` | None | Pop stack ref, pop and push top stack item |
| `STK_PEEK` | None | Pop stack ref, push top item without removing |
| `STK_EMPTY` | None | Pop stack ref, push `1` if empty else `0` |
| `NEW_OBJ` | `class_name` | Allocate class instance, push object reference |
| `GET_FIELD` | `field_name` | Pop object ref, push field value |
| `SET_FIELD` | `field_name` | Pop value, pop object ref, store field |
| `CALL_METHOD` | `method_name` | Dynamic dispatch based on object's class |

## 4. Object Layout & Calling Convention
- Objects are dictionaries containing class metadata tag `__class__` and instance field mappings.
- Method calls pass the object reference as the implicit `this` parameter bound in the method's local environment.
- Method overriding resolves through dynamic dispatch looking up `ClassName_MethodName` via the runtime object's class tag.
