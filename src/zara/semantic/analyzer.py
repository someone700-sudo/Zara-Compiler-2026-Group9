"""
Semantic Analyzer for the Zara Language (Week 5).

Responsibilities:
  - Scope management using SymbolTable (Week 1).
  - Type checking across all 6 operators and assignments.
  - Implicit widening (Integer -> Float) and rejection of narrowing (Float -> Integer).
  - Division by constant zero detection.
  - Subprogram validation: arity, parameter types, return type verification.
  - Generic collection type safety:
      * Array<T> element consistency and integer indexing.
      * Stack<T> operations type checking (pushing wrong type is a semantic error).
  - OOP validation: class hierarchy, method overriding compatibility, member lookup, 'this' context.
  - Collects and reports ALL semantic errors without stopping at the first.
"""

from typing import Optional, List, Dict, Any, Tuple
from zara.ast.nodes import (
    ASTNode, Program, VarDecl, FunctionDecl, ClassDecl, FieldDecl,
    MethodDecl, Param, Block, Assignment, IfStmt, ForStmt, DoWhileStmt,
    ReturnStmt, PrintStmt, ExprStmt, BinaryOp, IntLiteral, FloatLiteral,
    StringLiteral, Identifier, ArrayLiteral, ArrayAccess, MemberAccess,
    FunctionCall, MethodCall, NewObject, NewStack, ThisExpr, TypeNode
)
from zara.symboltable.symbol_table import SymbolTable, SymbolInfo
from zara.errors.error_handler import ErrorHandler, ErrorPhase


class SemanticAnalyzer:
    """
    Traverses the AST, validates all semantic rules, and populates the SymbolTable.
    """

    def __init__(self, error_handler: ErrorHandler):
        self.errors = error_handler
        self.symbols = SymbolTable()
        self.current_function: Optional[SymbolInfo] = None
        self.current_class: Optional[SymbolInfo] = None
        self.classes: Dict[str, SymbolInfo] = {}

    # ----------------------------------------------------------------------
    # Helper type checking methods
    # ----------------------------------------------------------------------

    def is_numeric(self, typ: Optional[str]) -> bool:
        return typ in ("Integer", "Float")

    def types_compatible(self, target_type: str, source_type: str) -> bool:
        """
        Check if source_type can be assigned or passed to target_type.
        Allows Integer -> Float widening.
        Disallows Float -> Integer narrowing.
        """
        if target_type == source_type:
            return True
        if target_type == "Float" and source_type == "Integer":
            return True  # Implicit widening
        # Class inheritance compatibility: subclass assigned to superclass
        if target_type in self.classes and source_type in self.classes:
            curr = self.classes.get(source_type)
            while curr and curr.parent_class:
                if curr.parent_class == target_type:
                    return True
                curr = self.classes.get(curr.parent_class)
        return False

    def get_element_type(self, container_type: str) -> Optional[str]:
        """Extract T from Array<T> or Stack<T>."""
        if "<" in container_type and container_type.endswith(">"):
            start = container_type.index("<") + 1
            return container_type[start:-1].strip()
        return None

    # ----------------------------------------------------------------------
    # Entry Point
    # ----------------------------------------------------------------------

    def analyze(self, ast: Program) -> SymbolTable:
        """Perform semantic analysis over the entire program AST."""
        # Pass 1: Collect class declarations and function signatures
        self._collect_signatures(ast)
        # Pass 2: Analyze full bodies and statements
        self._analyze_program(ast)
        return self.symbols

    def _collect_signatures(self, ast: Program) -> None:
        """First pass to register class and function names for forward referencing."""
        for decl in ast.declarations:
            if isinstance(decl, ClassDecl):
                cls_info = SymbolInfo(
                    decl.name, "class", decl.name, line=decl.line, col=decl.col,
                    parent_class=decl.parent_name
                )
                if not self.symbols.add(decl.name, cls_info):
                    self.errors.report(
                        ErrorPhase.SEMANTIC, decl.line, decl.col,
                        f"Redefinition of class '{decl.name}'",
                        "Choose a unique name for this class"
                    )
                self.classes[decl.name] = cls_info

                # Register members
                for member in decl.members:
                    if isinstance(member, FieldDecl):
                        f_info = SymbolInfo(
                            member.name, "field", member.field_type.type_str(),
                            line=member.line, col=member.col
                        )
                        cls_info.members[member.name] = f_info
                    elif isinstance(member, MethodDecl):
                        params = [(p.name, p.param_type.type_str()) for p in member.params]
                        m_info = SymbolInfo(
                            member.name, "method", "method",
                            return_type=member.return_type.type_str(),
                            params=params, line=member.line, col=member.col
                        )
                        cls_info.members[member.name] = m_info

            elif isinstance(decl, FunctionDecl):
                params = [(p.name, p.param_type.type_str()) for p in decl.params]
                fn_info = SymbolInfo(
                    decl.name, "function", "function",
                    return_type=decl.return_type.type_str(),
                    params=params, line=decl.line, col=decl.col
                )
                if not self.symbols.add(decl.name, fn_info):
                    self.errors.report(
                        ErrorPhase.SEMANTIC, decl.line, decl.col,
                        f"Redefinition of function '{decl.name}'",
                        "Functions must have unique names"
                    )

    def _analyze_program(self, ast: Program) -> None:
        for decl in ast.declarations:
            self._analyze_node(decl)

    def _analyze_node(self, node: ASTNode) -> Optional[str]:
        """Dispatch analysis based on node type. Returns expression type string if applicable."""
        if node is None:
            return None

        if isinstance(node, VarDecl):
            return self._analyze_var_decl(node)
        elif isinstance(node, FunctionDecl):
            return self._analyze_function_decl(node)
        elif isinstance(node, ClassDecl):
            return self._analyze_class_decl(node)
        elif isinstance(node, Block):
            return self._analyze_block(node)
        elif isinstance(node, Assignment):
            return self._analyze_assignment(node)
        elif isinstance(node, IfStmt):
            return self._analyze_if(node)
        elif isinstance(node, ForStmt):
            return self._analyze_for(node)
        elif isinstance(node, DoWhileStmt):
            return self._analyze_do_while(node)
        elif isinstance(node, ReturnStmt):
            return self._analyze_return(node)
        elif isinstance(node, PrintStmt):
            return self._analyze_print(node)
        elif isinstance(node, ExprStmt):
            return self._analyze_node(node.expr)
        elif isinstance(node, BinaryOp):
            return self._analyze_binary_op(node)
        elif isinstance(node, IntLiteral):
            return "Integer"
        elif isinstance(node, FloatLiteral):
            return "Float"
        elif isinstance(node, StringLiteral):
            return "String"
        elif isinstance(node, Identifier):
            return self._analyze_identifier(node)
        elif isinstance(node, ThisExpr):
            return self._analyze_this(node)
        elif isinstance(node, ArrayLiteral):
            return self._analyze_array_literal(node)
        elif isinstance(node, ArrayAccess):
            return self._analyze_array_access(node)
        elif isinstance(node, MemberAccess):
            return self._analyze_member_access(node)
        elif isinstance(node, MethodCall):
            return self._analyze_method_call(node)
        elif isinstance(node, FunctionCall):
            return self._analyze_function_call(node)
        elif isinstance(node, NewObject):
            return self._analyze_new_object(node)
        elif isinstance(node, NewStack):
            return "Stack"  # Generic placeholder, contextualized by declaration
        return None

    # ----------------------------------------------------------------------
    # Declarations Analysis
    # ----------------------------------------------------------------------

    def _analyze_var_decl(self, node: VarDecl) -> None:
        declared_type = node.var_type.type_str()
        init_type = self._analyze_node(node.initializer)

        # Special case: new Stack() initialization inherits declared generic type
        if isinstance(node.initializer, NewStack):
            init_type = declared_type

        if init_type is not None:
            if not self.types_compatible(declared_type, init_type):
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Type mismatch in declaration of '{node.name}': cannot assign {init_type} to {declared_type}",
                    f"Ensure the initializer matches '{declared_type}'"
                )

        elem_type = self.get_element_type(declared_type)
        sym = SymbolInfo(
            node.name, "variable", declared_type,
            line=node.line, col=node.col, element_type=elem_type
        )
        if not self.symbols.add(node.name, sym):
            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                f"Redeclaration of variable '{node.name}' in the same scope",
                "Use a distinct variable name"
            )

    def _analyze_function_decl(self, node: FunctionDecl) -> None:
        fn_info = self.symbols.lookup(node.name)
        self.current_function = fn_info
        self.symbols.enter_scope()

        # Add parameters to function scope
        for param in node.params:
            p_type = param.param_type.type_str()
            sym = SymbolInfo(param.name, "parameter", p_type, line=param.line, col=param.col)
            if not self.symbols.add(param.name, sym):
                self.errors.report(
                    ErrorPhase.SEMANTIC, param.line, param.col,
                    f"Duplicate parameter name '{param.name}' in function '{node.name}'"
                )

        # Analyze body
        self._analyze_block(node.body, create_scope=False)

        self.symbols.exit_scope()
        self.current_function = None

    def _analyze_class_decl(self, node: ClassDecl) -> None:
        cls_info = self.classes.get(node.name)
        self.current_class = cls_info

        # Check superclass existence
        if node.parent_name:
            if node.parent_name not in self.classes:
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Class '{node.name}' extends undefined class '{node.parent_name}'"
                )
            elif node.parent_name == node.name:
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Circular inheritance: class '{node.name}' cannot extend itself"
                )

        self.symbols.enter_scope()
        # Add fields and methods to class scope
        if cls_info:
            for m_name, m_info in cls_info.members.items():
                self.symbols.add(m_name, m_info)

        # Analyze methods
        for member in node.members:
            if isinstance(member, MethodDecl):
                self._analyze_method_decl(member)

        self.symbols.exit_scope()
        self.current_class = None

    def _analyze_method_decl(self, node: MethodDecl) -> None:
        # Check method overriding in parent class
        if self.current_class and self.current_class.parent_class:
            parent = self.classes.get(self.current_class.parent_class)
            if parent and node.name in parent.members:
                parent_m = parent.members[node.name]
                curr_params = [p.param_type.type_str() for p in node.params]
                parent_params = [p[1] for p in parent_m.params]
                if node.return_type.type_str() != parent_m.return_type or curr_params != parent_params:
                    self.errors.report(
                        ErrorPhase.SEMANTIC, node.line, node.col,
                        f"Invalid method override of '{node.name}': signature does not match parent class",
                        f"Expected return type '{parent_m.return_type}' and parameters {parent_params}"
                    )

        fn_info = SymbolInfo(
            node.name, "method", "method", return_type=node.return_type.type_str(),
            params=[(p.name, p.param_type.type_str()) for p in node.params],
            line=node.line, col=node.col
        )
        self.current_function = fn_info
        self.symbols.enter_scope()

        # Add parameters
        for param in node.params:
            p_type = param.param_type.type_str()
            self.symbols.add(param.name, SymbolInfo(param.name, "parameter", p_type, line=param.line, col=param.col))

        self._analyze_block(node.body, create_scope=False)

        self.symbols.exit_scope()
        self.current_function = None

    # ----------------------------------------------------------------------
    # Statements Analysis
    # ----------------------------------------------------------------------

    def _analyze_block(self, node: Block, create_scope: bool = True) -> None:
        if create_scope:
            self.symbols.enter_scope()
        for stmt in node.statements:
            self._analyze_node(stmt)
        if create_scope:
            self.symbols.exit_scope()

    def _analyze_assignment(self, node: Assignment) -> None:
        target_type = self._analyze_node(node.target)
        val_type = self._analyze_node(node.value)

        # Target must be an l-value (Identifier, ArrayAccess, MemberAccess)
        if not isinstance(node.target, (Identifier, ArrayAccess, MemberAccess)):
            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                "Invalid assignment target: left side must be a variable, array element, or field"
            )

        if target_type and val_type:
            if not self.types_compatible(target_type, val_type):
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Cannot assign {val_type} to {target_type}",
                    "Float narrowing to Integer is forbidden; verify variable types"
                )

    def _analyze_if(self, node: IfStmt) -> None:
        cond_type = self._analyze_node(node.condition)
        if cond_type != "Integer":
            self.errors.report(
                ErrorPhase.SEMANTIC, node.condition.line, node.condition.col,
                f"Condition in 'if' must be a comparison returning Integer (0 or 1), found {cond_type}"
            )
        self._analyze_block(node.then_block)
        if node.else_block:
            self._analyze_block(node.else_block)

    def _analyze_for(self, node: ForStmt) -> None:
        self.symbols.enter_scope()
        self._analyze_node(node.init)
        cond_type = self._analyze_node(node.condition)
        if cond_type != "Integer":
            self.errors.report(
                ErrorPhase.SEMANTIC, node.condition.line, node.condition.col,
                f"Condition in 'for' loop must be a comparison returning Integer, found {cond_type}"
            )
        self._analyze_node(node.update)
        self._analyze_block(node.body, create_scope=False)
        self.symbols.exit_scope()

    def _analyze_do_while(self, node: DoWhileStmt) -> None:
        self._analyze_block(node.body)
        cond_type = self._analyze_node(node.condition)
        if cond_type != "Integer":
            self.errors.report(
                ErrorPhase.SEMANTIC, node.condition.line, node.condition.col,
                f"Condition in 'do-while' must be a comparison returning Integer, found {cond_type}"
            )

    def _analyze_return(self, node: ReturnStmt) -> None:
        val_type = self._analyze_node(node.value)
        if not self.current_function:
            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                "'return' statement outside of function or method body"
            )
            return

        expected = self.current_function.return_type
        if expected and val_type:
            if not self.types_compatible(expected, val_type):
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Function '{self.current_function.name}' expects return type '{expected}', but returned '{val_type}'"
                )

    def _analyze_print(self, node: PrintStmt) -> None:
        self._analyze_node(node.value)

    # ----------------------------------------------------------------------
    # Expressions Analysis
    # ----------------------------------------------------------------------

    def _analyze_binary_op(self, node: BinaryOp) -> Optional[str]:
        left_type = self._analyze_node(node.left)
        right_type = self._analyze_node(node.right)

        if not left_type or not right_type:
            return None

        # Check for division by constant zero
        if node.op == "/":
            if (isinstance(node.right, IntLiteral) and node.right.value == 0) or \
               (isinstance(node.right, FloatLiteral) and node.right.value == 0.0):
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    "Compile-time division by constant zero detected",
                    "Denominator cannot be zero"
                )

        if node.op in ("*", "/", "-"):
            if not (self.is_numeric(left_type) and self.is_numeric(right_type)):
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Operator '{node.op}' requires numeric operands, got {left_type} and {right_type}"
                )
                return "Integer"
            # If either operand is Float, result widens to Float
            if left_type == "Float" or right_type == "Float":
                return "Float"
            return "Integer"

        elif node.op == ">":
            if not (self.is_numeric(left_type) and self.is_numeric(right_type)):
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Operator '>' requires numeric operands, got {left_type} and {right_type}"
                )
            return "Integer"  # Comparison always returns Integer 1 or 0

        elif node.op == "==":
            # Equality requires operands of same type (Integer/Float can mix)
            if not (self.types_compatible(left_type, right_type) or self.types_compatible(right_type, left_type)):
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Operator '==' requires operands of compatible types, got {left_type} and {right_type}"
                )
            return "Integer"  # Equality always returns Integer 1 or 0

        return None

    def _analyze_identifier(self, node: Identifier) -> Optional[str]:
        sym = self.symbols.lookup(node.name)
        if not sym:
            # Check if it's a field in current class
            if self.current_class and node.name in self.current_class.members:
                return self.current_class.members[node.name].data_type

            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                f"Undeclared identifier '{node.name}'",
                f"Declare '{node.name}' before use"
            )
            return None
        return sym.data_type

    def _analyze_this(self, node: ThisExpr) -> Optional[str]:
        if not self.current_class:
            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                "'this' is only valid inside class methods"
            )
            return None
        return self.current_class.name

    def _analyze_array_literal(self, node: ArrayLiteral) -> str:
        if not node.elements:
            return "Array<Integer>"
        elem_types = [self._analyze_node(e) for e in node.elements]
        first_type = elem_types[0] or "Integer"
        for t in elem_types:
            if t != first_type:
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Inconsistent element types in array literal: found {t} and {first_type}",
                    "All elements in an array literal must share the same type"
                )
        return f"Array<{first_type}>"

    def _analyze_array_access(self, node: ArrayAccess) -> Optional[str]:
        arr_type = self._analyze_node(node.array)
        idx_type = self._analyze_node(node.index)

        if idx_type != "Integer":
            self.errors.report(
                ErrorPhase.SEMANTIC, node.index.line, node.index.col,
                f"Array index must be Integer, found {idx_type}"
            )

        if arr_type and arr_type.startswith("Array<"):
            return self.get_element_type(arr_type)
        elif arr_type:
            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                f"Cannot index non-array type '{arr_type}'"
            )
        return None

    def _analyze_member_access(self, node: MemberAccess) -> Optional[str]:
        obj_type = self._analyze_node(node.object)
        if not obj_type:
            return None

        # Array built-in length
        if obj_type.startswith("Array<") and node.member == "length":
            return "Integer"

        # Class field access
        if obj_type in self.classes:
            cls_info = self.classes[obj_type]
            curr: Optional[SymbolInfo] = cls_info
            while curr:
                if node.member in curr.members:
                    return curr.members[node.member].data_type
                curr = self.classes.get(curr.parent_class) if curr.parent_class else None

            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                f"Field '{node.member}' not found in class '{obj_type}'"
            )
        return None

    def _analyze_method_call(self, node: MethodCall) -> Optional[str]:
        obj_type = self._analyze_node(node.object)
        arg_types = [self._analyze_node(a) for a in node.args]

        if not obj_type:
            return None

        # Stack built-in operations
        if obj_type.startswith("Stack<"):
            elem_type = self.get_element_type(obj_type)
            if node.method == "push":
                if len(arg_types) != 1:
                    self.errors.report(
                        ErrorPhase.SEMANTIC, node.line, node.col,
                        f"Stack push() expects 1 argument, got {len(arg_types)}"
                    )
                elif arg_types[0] and elem_type:
                    if not self.types_compatible(elem_type, arg_types[0]):
                        self.errors.report(
                            ErrorPhase.SEMANTIC, node.line, node.col,
                            f"Cannot push {arg_types[0]} onto {obj_type}; expected {elem_type}",
                            f"Ensure pushed item matches stack element type {elem_type}"
                        )
                return "Integer"  # Push statement/expression
            elif node.method == "pop":
                if len(arg_types) != 0:
                    self.errors.report(ErrorPhase.SEMANTIC, node.line, node.col, "Stack pop() takes no arguments")
                return elem_type
            elif node.method == "peek":
                if len(arg_types) != 0:
                    self.errors.report(ErrorPhase.SEMANTIC, node.line, node.col, "Stack peek() takes no arguments")
                return elem_type
            elif node.method == "isEmpty":
                if len(arg_types) != 0:
                    self.errors.report(ErrorPhase.SEMANTIC, node.line, node.col, "Stack isEmpty() takes no arguments")
                return "Integer"
            else:
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Unknown Stack method '{node.method}'. Available: push, pop, peek, isEmpty"
                )
                return None

        # Class method call
        if obj_type in self.classes:
            cls_info = self.classes[obj_type]
            curr: Optional[SymbolInfo] = cls_info
            method_sym: Optional[SymbolInfo] = None
            while curr:
                if node.method in curr.members and curr.members[node.method].kind == "method":
                    method_sym = curr.members[node.method]
                    break
                curr = self.classes.get(curr.parent_class) if curr.parent_class else None

            if not method_sym:
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Method '{node.method}' not found in class '{obj_type}' or its ancestors"
                )
                return None

            # Check arity and parameter types
            if len(arg_types) != len(method_sym.params):
                self.errors.report(
                    ErrorPhase.SEMANTIC, node.line, node.col,
                    f"Method '{node.method}' expects {len(method_sym.params)} arguments, got {len(arg_types)}"
                )
            else:
                for i, (param_name, param_type) in enumerate(method_sym.params):
                    if arg_types[i] and not self.types_compatible(param_type, arg_types[i]):
                        self.errors.report(
                            ErrorPhase.SEMANTIC, node.args[i].line, node.args[i].col,
                            f"Argument {i+1} to '{node.method}': expected {param_type}, got {arg_types[i]}"
                        )
            return method_sym.return_type

        return None

    def _analyze_function_call(self, node: FunctionCall) -> Optional[str]:
        if not isinstance(node.callee, Identifier):
            self.errors.report(ErrorPhase.SEMANTIC, node.line, node.col, "Expression is not a callable function")
            return None

        fn_name = node.callee.name
        fn_sym = self.symbols.lookup(fn_name)
        arg_types = [self._analyze_node(a) for a in node.args]

        if not fn_sym or fn_sym.kind != "function":
            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                f"Call to undeclared function '{fn_name}'"
            )
            return None

        if len(arg_types) != len(fn_sym.params):
            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                f"Function '{fn_name}' expects {len(fn_sym.params)} arguments, got {len(arg_types)}"
            )
        else:
            for i, (param_name, param_type) in enumerate(fn_sym.params):
                if arg_types[i] and not self.types_compatible(param_type, arg_types[i]):
                    self.errors.report(
                        ErrorPhase.SEMANTIC, node.args[i].line, node.args[i].col,
                        f"Argument {i+1} to '{fn_name}': expected {param_type}, got {arg_types[i]}"
                    )

        return fn_sym.return_type

    def _analyze_new_object(self, node: NewObject) -> Optional[str]:
        if node.class_name not in self.classes:
            self.errors.report(
                ErrorPhase.SEMANTIC, node.line, node.col,
                f"Cannot instantiate undefined class '{node.class_name}'"
            )
            return None
        return node.class_name
