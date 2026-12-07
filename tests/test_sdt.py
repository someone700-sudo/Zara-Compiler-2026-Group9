"""
Unit tests for Syntax-Directed Translation (Week 6).
"""

import unittest
from zara.lexer.lexer import Lexer
from zara.parser.recursive_descent import RecursiveDescentParser
from zara.translation.translator import SDTTranslator
from zara.errors.error_handler import ErrorHandler


class TestSDTTranslator(unittest.TestCase):

    def test_expression_translation(self):
        source = "Integer x = 10 - 2 * 3;"
        handler = ErrorHandler()
        tokens = Lexer(handler).tokenize(source)
        ast = RecursiveDescentParser(tokens, handler).parse()
        translator = SDTTranslator()
        translated_ast = translator.translate(ast)

        # Confirm code generation on root node
        self.assertIsNotNone(translated_ast.sdt_code)
        code_str = "\n".join(translated_ast.sdt_code)
        self.assertIn("*", code_str)
        self.assertIn("-", code_str)
        self.assertIn("x =", code_str)

        # Confirm attribute trace
        trace = translator.format_attribute_trace()
        self.assertIn("BinaryOp", trace)
        self.assertIn("VarDecl", trace)


if __name__ == "__main__":
    unittest.main()
