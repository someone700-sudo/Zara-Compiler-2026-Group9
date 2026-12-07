"""
Syntax-Directed Translation (SDT) for the Zara Language (Week 6).

Responsibilities:
  - Traverses the AST in a bottom-up synthesized attribute evaluation pass.
  - Computes synthesized attributes:
      * .place: Address/variable/temporary holding result (e.g. t0, x, 5).
      * .code: List of intermediate 3-address instructions generated for the node.
      * .type: Type of the resulting expression.
      * .truelabel: Target jump label when boolean condition is true (1).
      * .falselabel: Target jump label when boolean condition is false (0).
  - Formats attribute evaluation trace for inspection via the CLI (--attributes).
"""

from typing import List, Optional, Tuple, Any
from zara.ast.nodes import (
    ASTNode, Program, VarDecl, FunctionDecl, ClassDecl, FieldDecl,
    MethodDecl, Param, Block, Assignment, IfStmt, ForStmt, DoWhileStmt,
    ReturnStmt, PrintStmt, ExprStmt, BinaryOp, IntLiteral, FloatLiteral,
    StringLiteral, Identifier, ArrayLiteral, ArrayAccess, MemberAccess,
    FunctionCall, MethodCall, NewObject, NewStack, ThisExpr
)


class SDTTranslator:
    """
    Bottom-up synthesized attribute evaluator.
    Computes .place, .code, .type, .truelabel, and .falselabel for each AST node.
    """

    def __init__(self):
        self._temp_counter = 0
        self._label_counter = 0
        self.attribute_trace: List[str] = []

    def new_temp(self) -> str:
        t = f"t{self._temp_counter}"
        self._temp_counter += 1
        return t

    def new_label(self) -> str:
        lbl = f"L{self._label_counter}"
        self._label_counter += 1
        return lbl

    def translate(self, ast: Program) -> Program:
        """Annotate AST with synthesized attributes."""
        self._translate_node(ast)
        return ast

    def _log_attribute(self, node: ASTNode, desc: str) -> None:
        attrs = []
        if node.sdt_place:
            attrs.append(f"place={node.sdt_place}")
        if node.sdt_type:
            attrs.append(f"type={node.sdt_type}")
        if node.sdt_truelabel:
            attrs.append(f"true={node.sdt_truelabel}")
        if node.sdt_falselabel:
            attrs.append(f"false={node.sdt_falselabel}")
        if node.sdt_code:
            attrs.append(f"code=[{len(node.sdt_code)} instrs]")

        attr_str = ", ".join(attrs) if attrs else "(none)"
        self.attribute_trace.append(f"{node.node_name():<16} | {desc:<30} | {attr_str}")

    def format_attribute_trace(self) -> str:
        sep = "-" * 85
        header = f"{'AST Node':<16} | {'Context':<30} | {'Synthesized Attributes'}"
        lines = ["\n" + sep, "  SYNTAX-DIRECTED TRANSLATION ATTRIBUTE EVALUATION (BOTTOM-UP)", sep, header, sep]
        lines.extend(self.attribute_trace)
        lines.append(sep)
        return "\n".join(lines)

    def _translate_node(self, node: ASTNode) -> None:
        if node is None:
            return

        if isinstance(node, Program):
            code = []
            for d in node.declarations:
                self._translate_node(d)
                if d.sdt_code:
                    code.extend(d.sdt_code)
            node.sdt_code = code
            self._log_attribute(node, "Root Program")

        elif isinstance(node, IntLiteral):
            node.sdt_place = str(node.value)
            node.sdt_type = "Integer"
            node.sdt_code = []
            self._log_attribute(node, f"Literal {node.value}")

        elif isinstance(node, FloatLiteral):
            node.sdt_place = str(node.value)
            node.sdt_type = "Float"
            node.sdt_code = []
            self._log_attribute(node, f"Literal {node.value}")

        elif isinstance(node, StringLiteral):
            node.sdt_place = f'"{node.value}"'
            node.sdt_type = "String"
            node.sdt_code = []
            self._log_attribute(node, f'Literal "{node.value}"')

        elif isinstance(node, Identifier):
            node.sdt_place = node.name
            node.sdt_code = []
            self._log_attribute(node, f"Identifier '{node.name}'")

        elif isinstance(node, ThisExpr):
            node.sdt_place = "this"
            node.sdt_code = []
            self._log_attribute(node, "Keyword 'this'")

        elif isinstance(node, BinaryOp):
            self._translate_node(node.left)
            self._translate_node(node.right)
            t = self.new_temp()
            node.sdt_place = t
            node.sdt_code = list(node.left.sdt_code or []) + list(node.right.sdt_code or [])

            if node.op in ("*", "/", "-"):
                node.sdt_code.append(f"{t} = {node.left.sdt_place} {node.op} {node.right.sdt_place}")
            elif node.op == ">":
                node.sdt_code.append(f"{t} = {node.left.sdt_place} > {node.right.sdt_place}")
            elif node.op == "==":
                node.sdt_code.append(f"{t} = {node.left.sdt_place} == {node.right.sdt_place}")

            self._log_attribute(node, f"BinaryOp '{node.op}'")

        elif isinstance(node, VarDecl):
            self._translate_node(node.initializer)
            node.sdt_code = list(node.initializer.sdt_code or [])
            node.sdt_code.append(f"{node.name} = {node.initializer.sdt_place}")
            self._log_attribute(node, f"VarDecl '{node.name}'")

        elif isinstance(node, Assignment):
            self._translate_node(node.target)
            self._translate_node(node.value)
            code = list(node.target.sdt_code or []) + list(node.value.sdt_code or [])
            if isinstance(node.target, ArrayAccess):
                code.append(f"{node.target.array.sdt_place}[{node.target.index.sdt_place}] = {node.value.sdt_place}")
            elif isinstance(node.target, MemberAccess):
                code.append(f"{node.target.object.sdt_place}.{node.target.member} = {node.value.sdt_place}")
            else:
                code.append(f"{node.target.sdt_place} = {node.value.sdt_place}")
            node.sdt_code = code
            self._log_attribute(node, "Assignment")

        elif isinstance(node, PrintStmt):
            self._translate_node(node.value)
            node.sdt_code = list(node.value.sdt_code or []) + [f"print {node.value.sdt_place}"]
            self._log_attribute(node, "PrintStmt")

        elif isinstance(node, ReturnStmt):
            self._translate_node(node.value)
            node.sdt_code = list(node.value.sdt_code or []) + [f"return {node.value.sdt_place}"]
            self._log_attribute(node, "ReturnStmt")

        elif isinstance(node, Block):
            code = []
            for s in node.statements:
                self._translate_node(s)
                if s.sdt_code:
                    code.extend(s.sdt_code)
            node.sdt_code = code
            self._log_attribute(node, "Block")

        elif isinstance(node, IfStmt):
            self._translate_node(node.condition)
            l_then = self.new_label()
            l_else = self.new_label()
            l_end = self.new_label()
            node.sdt_truelabel = l_then
            node.sdt_falselabel = l_else if node.else_block else l_end

            self._translate_node(node.then_block)
            code = list(node.condition.sdt_code or [])
            code.append(f"if_false {node.condition.sdt_place} goto {node.sdt_falselabel}")
            code.extend(node.then_block.sdt_code or [])

            if node.else_block:
                self._translate_node(node.else_block)
                code.append(f"goto {l_end}")
                code.append(f"label {l_else}")
                code.extend(node.else_block.sdt_code or [])
                code.append(f"label {l_end}")
            else:
                code.append(f"label {l_end}")

            node.sdt_code = code
            self._log_attribute(node, "IfStmt")

        elif isinstance(node, ForStmt):
            self._translate_node(node.init)
            self._translate_node(node.condition)
            self._translate_node(node.update)
            self._translate_node(node.body)

            l_start = self.new_label()
            l_exit = self.new_label()

            code = list(node.init.sdt_code or [])
            code.append(f"label {l_start}")
            code.extend(node.condition.sdt_code or [])
            code.append(f"if_false {node.condition.sdt_place} goto {l_exit}")
            code.extend(node.body.sdt_code or [])
            code.extend(node.update.sdt_code or [])
            code.append(f"goto {l_start}")
            code.append(f"label {l_exit}")

            node.sdt_code = code
            self._log_attribute(node, "ForStmt")

        elif isinstance(node, DoWhileStmt):
            self._translate_node(node.body)
            self._translate_node(node.condition)

            l_start = self.new_label()
            code = [f"label {l_start}"]
            code.extend(node.body.sdt_code or [])
            code.extend(node.condition.sdt_code or [])
            code.append(f"if_true {node.condition.sdt_place} goto {l_start}")

            node.sdt_code = code
            self._log_attribute(node, "DoWhileStmt")

        elif isinstance(node, ArrayLiteral):
            t = self.new_temp()
            node.sdt_place = t
            code = [f"{t} = new_array {len(node.elements)}"]
            for i, elem in enumerate(node.elements):
                self._translate_node(elem)
                code.extend(elem.sdt_code or [])
                code.append(f"{t}[{i}] = {elem.sdt_place}")
            node.sdt_code = code
            self._log_attribute(node, f"ArrayLiteral ({len(node.elements)} items)")

        elif isinstance(node, ArrayAccess):
            self._translate_node(node.array)
            self._translate_node(node.index)
            t = self.new_temp()
            node.sdt_place = t
            code = list(node.array.sdt_code or []) + list(node.index.sdt_code or [])
            code.append(f"{t} = {node.array.sdt_place}[{node.index.sdt_place}]")
            node.sdt_code = code
            self._log_attribute(node, "ArrayAccess")

        elif isinstance(node, MemberAccess):
            self._translate_node(node.object)
            t = self.new_temp()
            node.sdt_place = t
            code = list(node.object.sdt_code or [])
            code.append(f"{t} = {node.object.sdt_place}.{node.member}")
            node.sdt_code = code
            self._log_attribute(node, f"MemberAccess '{node.member}'")

        elif isinstance(node, MethodCall):
            self._translate_node(node.object)
            code = list(node.object.sdt_code or [])
            for arg in node.args:
                self._translate_node(arg)
                code.extend(arg.sdt_code or [])
                code.append(f"param {arg.sdt_place}")
            t = self.new_temp()
            node.sdt_place = t
            code.append(f"{t} = call_method {node.object.sdt_place}.{node.method} {len(node.args)}")
            node.sdt_code = code
            self._log_attribute(node, f"MethodCall '{node.method}'")

        elif isinstance(node, FunctionCall):
            code = []
            for arg in node.args:
                self._translate_node(arg)
                code.extend(arg.sdt_code or [])
                code.append(f"param {arg.sdt_place}")
            t = self.new_temp()
            node.sdt_place = t
            fn_name = node.callee.name if isinstance(node.callee, Identifier) else "fn"
            code.append(f"{t} = call {fn_name} {len(node.args)}")
            node.sdt_code = code
            self._log_attribute(node, f"FunctionCall '{fn_name}'")

        elif isinstance(node, NewObject):
            t = self.new_temp()
            node.sdt_place = t
            node.sdt_code = [f"{t} = new {node.class_name}"]
            self._log_attribute(node, f"NewObject '{node.class_name}'")

        elif isinstance(node, NewStack):
            t = self.new_temp()
            node.sdt_place = t
            node.sdt_code = [f"{t} = new_stack"]
            self._log_attribute(node, "NewStack")

        elif isinstance(node, FunctionDecl):
            code = [f"func_entry {node.name}"]
            self._translate_node(node.body)
            code.extend(node.body.sdt_code or [])
            code.append(f"func_end {node.name}")
            node.sdt_code = code
            self._log_attribute(node, f"FunctionDecl '{node.name}'")

        elif isinstance(node, ClassDecl):
            code = [f"class_entry {node.name}"]
            for m in node.members:
                self._translate_node(m)
                if m.sdt_code:
                    code.extend(m.sdt_code)
            code.append(f"class_end {node.name}")
            node.sdt_code = code
            self._log_attribute(node, f"ClassDecl '{node.name}'")

        elif isinstance(node, MethodDecl):
            code = [f"method_entry {node.name}"]
            self._translate_node(node.body)
            code.extend(node.body.sdt_code or [])
            code.append(f"method_end {node.name}")
            node.sdt_code = code
            self._log_attribute(node, f"MethodDecl '{node.name}'")
