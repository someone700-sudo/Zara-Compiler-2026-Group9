"""
Three-Address Code (TAC) data structures for the Zara compiler (Week 7).
"""

from typing import Optional, List, Any


class TACInstruction:
    """
    Represents a single Three-Address Code instruction.
    """

    def __init__(self, op: str, arg1: Optional[Any] = None,
                 arg2: Optional[Any] = None, result: Optional[Any] = None):
        self.op = op
        self.arg1 = arg1
        self.arg2 = arg2
        self.result = result

    def __str__(self) -> str:
        op = self.op
        if op == "LABEL":
            return f"{self.result}:"
        elif op == "ASSIGN":
            return f"{self.result} = {self.arg1}"
        elif op in ("ADD", "SUB", "MUL", "DIV", "GT", "EQ"):
            op_sym = {"ADD": "+", "SUB": "-", "MUL": "*", "DIV": "/", "GT": ">", "EQ": "=="}[op]
            return f"{self.result} = {self.arg1} {op_sym} {self.arg2}"
        elif op == "JMP":
            return f"goto {self.result}"
        elif op == "JZ":
            return f"if_false {self.arg1} goto {self.result}"
        elif op == "JNZ":
            return f"if_true {self.arg1} goto {self.result}"
        elif op == "PRINT":
            return f"print {self.arg1}"
        elif op == "PARAM":
            return f"param {self.arg1}"
        elif op == "POP_PARAM":
            return f"pop_param {self.result}"
        elif op == "CALL":
            return f"{self.result} = call {self.arg1}, {self.arg2}"
        elif op == "RETURN":
            return f"return {self.arg1}" if self.arg1 is not None else "return"
        elif op == "NEW_ARRAY":
            return f"{self.result} = new_array({self.arg1})"
        elif op == "ARR_LOAD":
            return f"{self.result} = {self.arg1}[{self.arg2}]"
        elif op == "ARR_STORE":
            return f"{self.result}[{self.arg1}] = {self.arg2}"
        elif op == "ARR_LEN":
            return f"{self.result} = len({self.arg1})"
        elif op == "NEW_STACK":
            return f"{self.result} = new_stack()"
        elif op == "STK_PUSH":
            return f"stack_push {self.arg1}, {self.arg2}"
        elif op == "STK_POP":
            return f"{self.result} = stack_pop {self.arg1}"
        elif op == "STK_PEEK":
            return f"{self.result} = stack_peek {self.arg1}"
        elif op == "STK_EMPTY":
            return f"{self.result} = stack_empty {self.arg1}"
        elif op == "NEW_OBJ":
            return f"{self.result} = new {self.arg1}()"
        elif op == "GET_FIELD":
            return f"{self.result} = {self.arg1}.{self.arg2}"
        elif op == "SET_FIELD":
            return f"{self.result}.{self.arg1} = {self.arg2}"
        elif op == "CALL_METHOD":
            return f"{self.result} = call_method {self.arg1}.{self.arg2}"
        elif op == "FUNC_START":
            return f"\nfunc {self.result}:"
        elif op == "FUNC_END":
            return f"end_func {self.result}\n"
        return f"{self.op} {self.arg1} {self.arg2} {self.result}"

    def __repr__(self) -> str:
        return f"TACInstruction({self.op!r}, {self.arg1!r}, {self.arg2!r}, {self.result!r})"


class TACProgram:
    """Holds a sequence of TAC instructions with utility formatting."""

    def __init__(self, instructions: Optional[List[TACInstruction]] = None):
        self.instructions: List[TACInstruction] = instructions if instructions is not None else []
        self.class_parents: dict = {}

    def add(self, instr: TACInstruction) -> None:
        self.instructions.append(instr)

    def emit(self, op: str, arg1: Optional[Any] = None,
             arg2: Optional[Any] = None, result: Optional[Any] = None) -> TACInstruction:
        instr = TACInstruction(op, arg1, arg2, result)
        self.instructions.append(instr)
        return instr

    def format_code(self) -> str:
        sep = "-" * 60
        lines = ["\n" + sep, "  THREE-ADDRESS CODE (TAC)", sep]
        for i, instr in enumerate(self.instructions):
            if instr.op == "LABEL":
                lines.append(f"{str(instr)}")
            else:
                lines.append(f"  {i:<4} {str(instr)}")
        lines.append(sep)
        return "\n".join(lines)
