"""
Code Generator for ZSVM (Week 10).
"""

from typing import List, Dict, Optional, Any
from zara.ir.tac import TACProgram, TACInstruction
from zara.codegen.isa import Instruction


class CodeGenerator:
    """Emits stack-based virtual machine instructions from TAC."""

    def __init__(self):
        self.instructions: List[Instruction] = []
        self.class_parents: dict = {}

    def generate(self, tac_prog: TACProgram) -> List[Instruction]:
        self.instructions.clear()
        self.class_parents = dict(tac_prog.class_parents)

        # Emit class hierarchy metadata instructions first
        for child, parent in self.class_parents.items():
            if parent:
                self.instructions.append(Instruction("CLASS_DEF", child, parent))

        for instr in tac_prog.instructions:
            op = instr.op

            if op == "LABEL":
                self.instructions.append(Instruction("LABEL", instr.result))

            elif op == "ASSIGN":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("STORE", instr.result))

            elif op in ("ADD", "SUB", "MUL", "DIV", "GT", "EQ"):
                self._push_value(instr.arg1)
                self._push_value(instr.arg2)
                self.instructions.append(Instruction(op))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "PRINT":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("PRINT"))

            elif op == "JMP":
                self.instructions.append(Instruction("JMP", instr.result))

            elif op == "JZ":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("JZ", instr.result))

            elif op == "JNZ":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("JNZ", instr.result))

            elif op == "PARAM":
                self._push_value(instr.arg1)

            elif op == "POP_PARAM":
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "CALL":
                self.instructions.append(Instruction("CALL", instr.arg1, instr.arg2))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "RETURN":
                if instr.arg1 is not None:
                    self._push_value(instr.arg1)
                self.instructions.append(Instruction("RET"))

            elif op == "NEW_ARRAY":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("NEW_ARR"))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "ARR_LOAD":
                self._push_value(instr.arg1)
                self._push_value(instr.arg2)
                self.instructions.append(Instruction("ARR_LOAD"))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "ARR_STORE":
                self._push_value(instr.result)  # array ref
                self._push_value(instr.arg1)    # index
                self._push_value(instr.arg2)    # value
                self.instructions.append(Instruction("ARR_STORE"))

            elif op == "ARR_LEN":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("ARR_LEN"))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "NEW_STACK":
                self.instructions.append(Instruction("NEW_STACK"))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "STK_PUSH":
                self._push_value(instr.arg1)  # stack ref
                self._push_value(instr.arg2)  # value
                self.instructions.append(Instruction("STK_PUSH"))

            elif op == "STK_POP":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("STK_POP"))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "STK_PEEK":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("STK_PEEK"))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "STK_EMPTY":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("STK_EMPTY"))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "NEW_OBJ":
                self.instructions.append(Instruction("NEW_OBJ", instr.arg1))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "GET_FIELD":
                self._push_value(instr.arg1)
                self.instructions.append(Instruction("GET_FIELD", instr.arg2))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "SET_FIELD":
                self._push_value(instr.result)  # obj ref
                self._push_value(instr.arg2)    # val
                self.instructions.append(Instruction("SET_FIELD", instr.arg1))

            elif op == "CALL_METHOD":
                self._push_value(instr.arg1)    # obj ref
                self.instructions.append(Instruction("CALL_METHOD", instr.arg2))
                self.instructions.append(Instruction("STORE", instr.result))

            elif op == "FUNC_START":
                self.instructions.append(Instruction("LABEL", instr.result))

            elif op == "FUNC_END":
                self.instructions.append(Instruction("RET"))

        self.instructions.append(Instruction("HALT"))
        return self.instructions

    def _push_value(self, val: Any) -> None:
        if val is None:
            self.instructions.append(Instruction("PUSH_INT", 0))
        elif isinstance(val, int):
            self.instructions.append(Instruction("PUSH_INT", val))
        elif isinstance(val, float):
            self.instructions.append(Instruction("PUSH_FLOAT", val))
        elif isinstance(val, str):
            if val.startswith('"') and val.endswith('"') and len(val) >= 2:
                self.instructions.append(Instruction("PUSH_STR", val[1:-1]))
            else:
                try:
                    if "." in val:
                        self.instructions.append(Instruction("PUSH_FLOAT", float(val)))
                    else:
                        self.instructions.append(Instruction("PUSH_INT", int(val)))
                except ValueError:
                    self.instructions.append(Instruction("LOAD", val))

    def format_target_code(self) -> str:
        sep = "-" * 60
        lines = ["\n" + sep, "  TARGET ASSEMBLY CODE (ZSVM BYTECODE)", sep]
        for i, instr in enumerate(self.instructions):
            if instr.op == "LABEL":
                lines.append(f"{instr.operand}:")
            else:
                lines.append(f"  {i:<4} {str(instr)}")
        lines.append(sep)
        return "\n".join(lines)
