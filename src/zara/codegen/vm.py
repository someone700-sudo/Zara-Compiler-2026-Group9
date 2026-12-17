"""
Virtual Machine / Simulator for ZSVM (Week 10).
"""

from typing import List, Dict, Any, Optional
from zara.codegen.isa import Instruction


class ZaraVM:
    """Stack-based Virtual Machine simulator executing ZSVM instructions."""

    def __init__(self, instructions: List[Instruction], class_parents: Optional[Dict[str, str]] = None):
        self.instructions = instructions
        self.class_parents = class_parents if class_parents is not None else {}
        self.stack: List[Any] = []
        self.globals: Dict[str, Any] = {}
        self.output: List[str] = []
        self.labels: Dict[str, int] = {}
        self._index_labels()

    def _index_labels(self) -> None:
        for idx, instr in enumerate(self.instructions):
            if instr.op == "LABEL":
                self.labels[instr.operand] = idx

    def execute(self) -> str:
        pc = 0
        call_stack: List[tuple] = []  # (return_pc, local_env)
        env: Dict[str, Any] = self.globals
        max_cycles = 1000000
        cycles = 0

        while pc < len(self.instructions) and cycles < max_cycles:
            cycles += 1
            instr = self.instructions[pc]
            op = instr.op

            if op == "HALT":
                break

            elif op == "CLASS_DEF":
                self.class_parents[str(instr.operand)] = str(instr.operand2)

            elif op == "LABEL":
                pass

            elif op == "PUSH_INT":
                self.stack.append(int(instr.operand))

            elif op == "PUSH_FLOAT":
                self.stack.append(float(instr.operand))

            elif op == "PUSH_STR":
                self.stack.append(str(instr.operand))

            elif op == "LOAD":
                var_name = str(instr.operand)
                val = env.get(var_name, self.globals.get(var_name, 0))
                self.stack.append(val)

            elif op == "STORE":
                var_name = str(instr.operand)
                val = self.stack.pop() if self.stack else 0
                env[var_name] = val
                if not call_stack:
                    self.globals[var_name] = val

            elif op in ("ADD", "SUB", "MUL", "DIV", "GT", "EQ"):
                v2 = self.stack.pop()
                v1 = self.stack.pop()
                if op == "ADD":
                    res = v1 + v2
                elif op == "SUB":
                    res = v1 - v2
                elif op == "MUL":
                    res = v1 * v2
                elif op == "DIV":
                    res = v1 / v2 if v2 != 0 else 0
                    if isinstance(v1, int) and isinstance(v2, int) and v2 != 0 and v1 % v2 == 0:
                        res = int(res)
                elif op == "GT":
                    res = 1 if v1 > v2 else 0
                elif op == "EQ":
                    res = 1 if v1 == v2 else 0
                self.stack.append(res)

            elif op == "PRINT":
                val = self.stack.pop() if self.stack else ""
                self.output.append(str(val))

            elif op == "JMP":
                pc = self.labels.get(instr.operand, pc)
                continue

            elif op == "JZ":
                cond = self.stack.pop() if self.stack else 0
                if cond == 0:
                    pc = self.labels.get(instr.operand, pc)
                    continue

            elif op == "JNZ":
                cond = self.stack.pop() if self.stack else 0
                if cond != 0:
                    pc = self.labels.get(instr.operand, pc)
                    continue

            elif op == "CALL":
                fn_name = str(instr.operand)
                target_pc = self.labels.get(fn_name)
                if target_pc is not None:
                    new_env = {"__parent__": env}
                    call_stack.append((pc + 1, env))
                    env = new_env
                    pc = target_pc + 1
                    continue

            elif op == "RET":
                ret_val = self.stack.pop() if self.stack else 0
                if call_stack:
                    ret_pc, prev_env = call_stack.pop()
                    env = prev_env
                    self.stack.append(ret_val)
                    pc = ret_pc
                    continue
                else:
                    break

            elif op == "NEW_ARR":
                size = int(self.stack.pop())
                self.stack.append([0] * size)

            elif op == "ARR_LOAD":
                idx = int(self.stack.pop())
                arr = self.stack.pop()
                val = arr[idx] if isinstance(arr, list) and 0 <= idx < len(arr) else 0
                self.stack.append(val)

            elif op == "ARR_STORE":
                val = self.stack.pop()
                idx = int(self.stack.pop())
                arr = self.stack.pop()
                if isinstance(arr, list) and 0 <= idx < len(arr):
                    arr[idx] = val

            elif op == "ARR_LEN":
                arr = self.stack.pop()
                self.stack.append(len(arr) if isinstance(arr, list) else 0)

            elif op == "NEW_STACK":
                self.stack.append([])

            elif op == "STK_PUSH":
                val = self.stack.pop()
                stk = self.stack.pop()
                if isinstance(stk, list):
                    stk.append(val)

            elif op == "STK_POP":
                stk = self.stack.pop()
                val = stk.pop() if isinstance(stk, list) and stk else 0
                self.stack.append(val)

            elif op == "STK_PEEK":
                stk = self.stack.pop()
                val = stk[-1] if isinstance(stk, list) and stk else 0
                self.stack.append(val)

            elif op == "STK_EMPTY":
                stk = self.stack.pop()
                self.stack.append(1 if (isinstance(stk, list) and len(stk) == 0) else 0)

            elif op == "NEW_OBJ":
                cls_name = str(instr.operand)
                self.stack.append({"__class__": cls_name})

            elif op == "GET_FIELD":
                field = str(instr.operand)
                obj = self.stack.pop()
                val = obj.get(field, 0) if isinstance(obj, dict) else 0
                self.stack.append(val)

            elif op == "SET_FIELD":
                field = str(instr.operand)
                val = self.stack.pop()
                obj = self.stack.pop()
                if isinstance(obj, dict):
                    obj[field] = val

            elif op == "CALL_METHOD":
                method = str(instr.operand)
                obj = self.stack.pop()
                curr_cls: Optional[str] = obj.get("__class__", "") if isinstance(obj, dict) else ""
                target_func: Optional[str] = None
                while curr_cls:
                    candidate = f"{curr_cls}_{method}"
                    if candidate in self.labels:
                        target_func = candidate
                        break
                    curr_cls = self.class_parents.get(curr_cls)

                if target_func is not None:
                    new_env = {"this": obj, "__parent__": env}
                    call_stack.append((pc + 1, env))
                    env = new_env
                    pc = self.labels[target_func] + 1
                    continue

            pc += 1

        return "\n".join(self.output)
