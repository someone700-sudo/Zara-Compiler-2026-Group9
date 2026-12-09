"""
TAC Generator for the Zara Compiler (Week 7).

Separates top-level statements from subprograms and methods using jump vectors,
and emits parameter bindings and array lengths properly.
"""

from typing import Optional, List, Any, Dict
from zara.ast.nodes import (
    ASTNode, Program, VarDecl, FunctionDecl, ClassDecl, FieldDecl,
    MethodDecl, Param, Block, Assignment, IfStmt, ForStmt, DoWhileStmt,
    ReturnStmt, PrintStmt, ExprStmt, BinaryOp, IntLiteral, FloatLiteral,
    StringLiteral, Identifier, ArrayLiteral, ArrayAccess, MemberAccess,
    FunctionCall, MethodCall, NewObject, NewStack, ThisExpr
)
from zara.ir.tac import TACInstruction, TACProgram


class TACGenerator:
    """Generates Three-Address Code from an AST."""

    def __init__(self):
        self.program = TACProgram()
        self._temp_counter = 0
        self._label_counter = 0

    def new_temp(self) -> str:
        t = f"t{self._temp_counter}"
        self._temp_counter += 1
        return t

    def new_label(self) -> str:
        lbl = f"L{self._label_counter}"
        self._label_counter += 1
        return lbl

    def generate(self, ast: Program) -> TACProgram:
        # Step 1: Collect class parent mapping
        for decl in ast.declarations:
            if isinstance(decl, ClassDecl):
                self.program.class_parents[decl.name] = decl.parent_name

        # Step 2: Separate subprograms from top-level script statements
        subprograms = [d for d in ast.declarations if isinstance(d, (FunctionDecl, ClassDecl))]
        top_statements = [d for d in ast.declarations if not isinstance(d, (FunctionDecl, ClassDecl))]

        if subprograms:
            # Emit jump over function bodies to main code entry
            l_main = "__main__"
            self.program.emit("JMP", None, None, l_main)

            # Emit functions and methods
            for sub in subprograms:
                self._gen_node(sub)

            self.program.emit("LABEL", None, None, l_main)

        # Emit top-level statements
        for stmt in top_statements:
            self._gen_node(stmt)

        return self.program

    def _gen_node(self, node: ASTNode) -> Optional[str]:
        if node is None:
            return None

        if isinstance(node, VarDecl):
            val_place = self._gen_node(node.initializer)
            self.program.emit("ASSIGN", val_place, None, node.name)
            return node.name

        elif isinstance(node, Assignment):
            val_place = self._gen_node(node.value)
            if isinstance(node.target, Identifier):
                self.program.emit("ASSIGN", val_place, None, node.target.name)
            elif isinstance(node.target, ArrayAccess):
                arr_place = self._gen_node(node.target.array)
                idx_place = self._gen_node(node.target.index)
                self.program.emit("ARR_STORE", idx_place, val_place, arr_place)
            elif isinstance(node.target, MemberAccess):
                obj_place = self._gen_node(node.target.object)
                self.program.emit("SET_FIELD", node.target.member, val_place, obj_place)
            return val_place

        elif isinstance(node, PrintStmt):
            val_place = self._gen_node(node.value)
            self.program.emit("PRINT", val_place)
            return None

        elif isinstance(node, ReturnStmt):
            val_place = self._gen_node(node.value)
            self.program.emit("RETURN", val_place)
            return None

        elif isinstance(node, ExprStmt):
            return self._gen_node(node.expr)

        elif isinstance(node, Block):
            for s in node.statements:
                self._gen_node(s)
            return None

        elif isinstance(node, IfStmt):
            l_else = self.new_label()
            l_end = self.new_label()
            cond_place = self._gen_node(node.condition)
            self.program.emit("JZ", cond_place, None, l_else if node.else_block else l_end)
            self._gen_node(node.then_block)
            if node.else_block:
                self.program.emit("JMP", None, None, l_end)
                self.program.emit("LABEL", None, None, l_else)
                self._gen_node(node.else_block)
                self.program.emit("LABEL", None, None, l_end)
            else:
                self.program.emit("LABEL", None, None, l_end)
            return None

        elif isinstance(node, ForStmt):
            l_start = self.new_label()
            l_exit = self.new_label()
            self._gen_node(node.init)
            self.program.emit("LABEL", None, None, l_start)
            cond_place = self._gen_node(node.condition)
            self.program.emit("JZ", cond_place, None, l_exit)
            self._gen_node(node.body)
            self._gen_node(node.update)
            self.program.emit("JMP", None, None, l_start)
            self.program.emit("LABEL", None, None, l_exit)
            return None

        elif isinstance(node, DoWhileStmt):
            l_start = self.new_label()
            self.program.emit("LABEL", None, None, l_start)
            self._gen_node(node.body)
            cond_place = self._gen_node(node.condition)
            self.program.emit("JNZ", cond_place, None, l_start)
            return None

        elif isinstance(node, BinaryOp):
            left_place = self._gen_node(node.left)
            right_place = self._gen_node(node.right)
            t = self.new_temp()
            op_map = {"*": "MUL", "/": "DIV", "-": "SUB", ">": "GT", "==": "EQ"}
            tac_op = op_map.get(node.op, "ADD")
            self.program.emit(tac_op, left_place, right_place, t)
            return t

        elif isinstance(node, IntLiteral):
            t = self.new_temp()
            self.program.emit("ASSIGN", node.value, None, t)
            return t

        elif isinstance(node, FloatLiteral):
            t = self.new_temp()
            self.program.emit("ASSIGN", node.value, None, t)
            return t

        elif isinstance(node, StringLiteral):
            t = self.new_temp()
            self.program.emit("ASSIGN", f'"{node.value}"', None, t)
            return t

        elif isinstance(node, Identifier):
            return node.name

        elif isinstance(node, ThisExpr):
            return "this"

        elif isinstance(node, ArrayLiteral):
            t = self.new_temp()
            self.program.emit("NEW_ARRAY", len(node.elements), None, t)
            for i, elem in enumerate(node.elements):
                elem_place = self._gen_node(elem)
                self.program.emit("ARR_STORE", i, elem_place, t)
            return t

        elif isinstance(node, ArrayAccess):
            arr_place = self._gen_node(node.array)
            idx_place = self._gen_node(node.index)
            t = self.new_temp()
            self.program.emit("ARR_LOAD", arr_place, idx_place, t)
            return t

        elif isinstance(node, MemberAccess):
            obj_place = self._gen_node(node.object)
            t = self.new_temp()
            if node.member == "length":
                self.program.emit("ARR_LEN", obj_place, None, t)
            else:
                self.program.emit("GET_FIELD", obj_place, node.member, t)
            return t

        elif isinstance(node, NewStack):
            t = self.new_temp()
            self.program.emit("NEW_STACK", None, None, t)
            return t

        elif isinstance(node, NewObject):
            t = self.new_temp()
            self.program.emit("NEW_OBJ", node.class_name, None, t)
            return t

        elif isinstance(node, MethodCall):
            obj_place = self._gen_node(node.object)
            if node.method == "push":
                arg_place = self._gen_node(node.args[0])
                self.program.emit("STK_PUSH", obj_place, arg_place, None)
                return None
            elif node.method == "pop":
                t = self.new_temp()
                self.program.emit("STK_POP", obj_place, None, t)
                return t
            elif node.method == "peek":
                t = self.new_temp()
                self.program.emit("STK_PEEK", obj_place, None, t)
                return t
            elif node.method == "isEmpty":
                t = self.new_temp()
                self.program.emit("STK_EMPTY", obj_place, None, t)
                return t

            # General OOP method call
            for arg in node.args:
                arg_p = self._gen_node(arg)
                self.program.emit("PARAM", arg_p)
            t = self.new_temp()
            self.program.emit("CALL_METHOD", obj_place, node.method, t)
            return t

        elif isinstance(node, FunctionCall):
            for arg in node.args:
                arg_p = self._gen_node(arg)
                self.program.emit("PARAM", arg_p)
            t = self.new_temp()
            fn_name = node.callee.name if isinstance(node.callee, Identifier) else "func"
            self.program.emit("CALL", fn_name, len(node.args), t)
            return t

        elif isinstance(node, FunctionDecl):
            self.program.emit("FUNC_START", None, None, node.name)
            # Bind parameters: in reverse order of popping
            for p in reversed(node.params):
                self.program.emit("POP_PARAM", None, None, p.name)
            self._gen_node(node.body)
            self.program.emit("FUNC_END", None, None, node.name)
            return None

        elif isinstance(node, ClassDecl):
            for m in node.members:
                if isinstance(m, MethodDecl):
                    method_mangled = f"{node.name}_{m.name}"
                    self.program.emit("FUNC_START", None, None, method_mangled)
                    for p in reversed(m.params):
                        self.program.emit("POP_PARAM", None, None, p.name)
                    self._gen_node(m.body)
                    self.program.emit("FUNC_END", None, None, method_mangled)
            return None

        return None
