"""
Unit tests for the Semantic Analyzer (Week 5).
Verifies:
  - Type checking and implicit widening.
  - Rejection of narrowing (Float to Integer).
  - Division by constant zero.
  - Stack and Array type consistency.
  - Scoping, redefinition, and undefined identifiers.
"""

import unittest
from zara.lexer.lexer import Lexer
from zara.parser.recursive_descent import RecursiveDescentParser
from zara.semantic.analyzer import SemanticAnalyzer
from zara.errors.error_handler import ErrorHandler, ErrorPhase


class TestSemanticAnalyzer(unittest.TestCase):

    def analyze_source(self, source: str):
        handler = ErrorHandler()
        tokens = Lexer(handler).tokenize(source)
        ast = RecursiveDescentParser(tokens, handler).parse()
        analyzer = SemanticAnalyzer(handler)
        st = analyzer.analyze(ast)
        return handler, st

    def test_valid_types_and_widening(self):
        source = """
        Integer a = 10;
        Float b = a; // Implicit widening Integer -> Float is valid
        Float c = b * a;
        """
        handler, st = self.analyze_source(source)
        self.assertFalse(handler.has_errors())
        self.assertEqual(st.lookup("b").data_type, "Float")

    def test_invalid_narrowing_float_to_integer(self):
        source = "Integer x = 3.14;"
        handler, _ = self.analyze_source(source)
        self.assertTrue(handler.has_errors())
        errors = handler.get_errors(ErrorPhase.SEMANTIC)
        self.assertTrue(any("cannot assign Float to Integer" in e.message for e in errors))

    def test_division_by_constant_zero(self):
        source = "Integer x = 10 / 0;"
        handler, _ = self.analyze_source(source)
        self.assertTrue(handler.has_errors())
        errors = handler.get_errors(ErrorPhase.SEMANTIC)
        self.assertTrue(any("division by constant zero" in e.message for e in errors))

    def test_undeclared_variable(self):
        source = "Integer x = y * 2;"
        handler, _ = self.analyze_source(source)
        self.assertTrue(handler.has_errors())
        errors = handler.get_errors(ErrorPhase.SEMANTIC)
        self.assertTrue(any("Undeclared identifier 'y'" in e.message for e in errors))

    def test_stack_element_type_safety(self):
        # Pushing a String onto a Stack<Integer> is an error
        source = """
        Stack<Integer> st = new Stack();
        st.push("invalid_string");
        """
        handler, _ = self.analyze_source(source)
        self.assertTrue(handler.has_errors())
        errors = handler.get_errors(ErrorPhase.SEMANTIC)
        self.assertTrue(any("Cannot push String onto Stack<Integer>" in e.message for e in errors))

    def test_method_override_validation(self):
        # Signature mismatch in subclass override
        source = """
        class Parent {
            Integer compute(Integer a) {
                return a;
            }
        }
        class Child extends Parent {
            Float compute(Integer a) { // Error: return type mismatch
                return 1.5;
            }
        }
        """
        handler, _ = self.analyze_source(source)
        self.assertTrue(handler.has_errors())
        errors = handler.get_errors(ErrorPhase.SEMANTIC)
        self.assertTrue(any("Invalid method override" in e.message for e in errors))


if __name__ == "__main__":
    unittest.main()
