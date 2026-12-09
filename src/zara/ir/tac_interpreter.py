"""
TAC Interpreter for the Zara compiler (Week 7).

Executes Three-Address Code with parameter stacks and inheritance dispatch.
"""

from typing import Dict, Any, List, Optional
from zara.ir.tac import TACProgram, TACInstruction


class TACInterpreter:
    """Executes Three-Address Code instructions."""

    def __init__(self, tac_program: TACProgram):
        self.instructions = tac_program.instructions
        self.class_parents = tac_program.class_parents
        self.globals: Dict[str, Any] = {}
        self.output: List[str] = []
        self.labels: Dict[str, int] = {}
        self._index_labels()

    def _index_labels(self) -> None:
        for idx, instr in enumerate(self.instructions):
            if instr.op in ("LABEL", "FUNC_START"):
                self.labels[instr.result] = idx

    def _resolve(self, val: Any, env: Dict[str, Any]) -> Any:
        if val is None:
            return None
        if isinstance(val, (int, float)):
            return val
        if isinstance(val, str):
            if val.startswith('"') and val.endswith('"') and len(val) >= 2:
                return val[1:-1]
            try:
                if "." in val:
                    return float(val)
                return int(val)
            except ValueError:
                pass
            if val in env:
                return env[val]
            if val in self.globals:
                return self.globals[val]
        return val

    def run(self) -> str:
        pc = 0
        call_stack: List[tuple] = []  # (return_pc, return_dest, env)
        current_env: Dict[str, Any] = {}
        param_stack: List[Any] = []
        max_cycles = 1000000
        cycles = 0

        while pc < len(self.instructions) and cycles < max_cycles:
            cycles += 1
            instr = self.instructions[pc]
            op = instr.op

            if op == "ASSIGN":
                val = self._resolve(instr.arg1, current_env)
                current_env[instr.result] = val
                if not call_stack:
                    self.globals[instr.result] = val

            elif op in ("ADD", "SUB", "MUL", "DIV", "GT", "EQ"):
                v1 = self._resolve(instr.arg1, current_env)
                v2 = self._resolve(instr.arg2, current_env)
                if v1 is None or v2 is None:
                    res = 0
                elif op == "ADD":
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
                current_env[instr.result] = res
                if not call_stack:
                    self.globals[instr.result] = res

            elif op == "PRINT":
                val = self._resolve(instr.arg1, current_env)
                self.output.append(str(val))

            elif op == "JMP":
                pc = self.labels.get(instr.result, pc)
                continue

            elif op == "JZ":
                cond = self._resolve(instr.arg1, current_env)
                if cond == 0 or not cond:
                    pc = self.labels.get(instr.result, pc)
                    continue

            elif op == "JNZ":
                cond = self._resolve(instr.arg1, current_env)
                if cond != 0 and bool(cond):
                    pc = self.labels.get(instr.result, pc)
                    continue

            elif op == "PARAM":
                val = self._resolve(instr.arg1, current_env)
                param_stack.append(val)

            elif op == "POP_PARAM":
                param_name = instr.result
                val = param_stack.pop() if param_stack else 0
                current_env[param_name] = val

            elif op == "CALL":
                fn_name = instr.arg1
                ret_dest = instr.result
                target_pc = self.labels.get(fn_name)
                if target_pc is not None:
                    call_stack.append((pc + 1, ret_dest, current_env))
                    current_env = {}
                    pc = target_pc + 1
                    continue

            elif op == "RETURN":
                val = self._resolve(instr.arg1, current_env)
                if call_stack:
                    ret_pc, ret_dest, prev_env = call_stack.pop()
                    if ret_dest:
                        prev_env[ret_dest] = val
                    current_env = prev_env
                    pc = ret_pc
                    continue
                else:
                    break

            elif op == "FUNC_END":
                if call_stack:
                    ret_pc, ret_dest, prev_env = call_stack.pop()
                    current_env = prev_env
                    pc = ret_pc
                    continue
                else:
                    break

            elif op == "NEW_ARRAY":
                size = int(self._resolve(instr.arg1, current_env) or 0)
                current_env[instr.result] = [0] * size

            elif op == "ARR_LOAD":
                arr = self._resolve(instr.arg1, current_env)
                idx = int(self._resolve(instr.arg2, current_env) or 0)
                current_env[instr.result] = arr[idx] if isinstance(arr, list) and 0 <= idx < len(arr) else 0

            elif op == "ARR_STORE":
                arr = self._resolve(instr.result, current_env)
                idx = int(self._resolve(instr.arg1, current_env) or 0)
                val = self._resolve(instr.arg2, current_env)
                if isinstance(arr, list) and 0 <= idx < len(arr):
                    arr[idx] = val

            elif op == "ARR_LEN":
                arr = self._resolve(instr.arg1, current_env)
                current_env[instr.result] = len(arr) if isinstance(arr, list) else 0

            elif op == "NEW_STACK":
                current_env[instr.result] = []

            elif op == "STK_PUSH":
                stk = self._resolve(instr.arg1, current_env)
                val = self._resolve(instr.arg2, current_env)
                if isinstance(stk, list):
                    stk.append(val)

            elif op == "STK_POP":
                stk = self._resolve(instr.arg1, current_env)
                val = stk.pop() if isinstance(stk, list) and stk else 0
                current_env[instr.result] = val

            elif op == "STK_PEEK":
                stk = self._resolve(instr.arg1, current_env)
                val = stk[-1] if isinstance(stk, list) and stk else 0
                current_env[instr.result] = val

            elif op == "STK_EMPTY":
                stk = self._resolve(instr.arg1, current_env)
                current_env[instr.result] = 1 if (isinstance(stk, list) and len(stk) == 0) else 0

            elif op == "NEW_OBJ":
                cls_name = instr.arg1
                obj = {"__class__": cls_name}
                current_env[instr.result] = obj

            elif op == "GET_FIELD":
                obj = self._resolve(instr.arg1, current_env)
                field = instr.arg2
                val = obj.get(field, 0) if isinstance(obj, dict) else 0
                current_env[instr.result] = val

            elif op == "SET_FIELD":
                obj = self._resolve(instr.result, current_env)
                field = instr.arg1
                val = self._resolve(instr.arg2, current_env)
                if isinstance(obj, dict):
                    obj[field] = val

            elif op == "CALL_METHOD":
                obj = self._resolve(instr.arg1, current_env)
                method = instr.arg2
                # Dispatch lookup through inheritance chain
                curr_cls: Optional[str] = obj.get("__class__", "") if isinstance(obj, dict) else ""
                target_func: Optional[str] = None
                while curr_cls:
                    candidate = f"{curr_cls}_{method}"
                    if candidate in self.labels:
                        target_func = candidate
                        break
                    curr_cls = self.class_parents.get(curr_cls)

                if target_func is not None:
                    call_stack.append((pc + 1, instr.result, current_env))
                    current_env = {"this": obj}
                    pc = self.labels[target_func] + 1
                    continue

            pc += 1

        return "\n".join(self.output)
