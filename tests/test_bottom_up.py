"""
Unit tests for the Bottom-Up Parser (Week 4).
Proves:
  1. AST equivalence between Recursive Descent and Bottom-Up Parsers.
  2. Parse trace generation.
  3. Conflict detection and resolution documentation.
"""

import unittest
from zara.lexer.lexer import Lexer
from zara.parser.recursive_descent import RecursiveDescentParser
from zara.parser.bottom_up import BottomUpParser
from zara.errors.error_handler import ErrorHandler
from zara.ast.nodes import format_ast


class TestBottomUpParser(unittest.TestCase):

    def test_ast_equivalence_on_sample_programs(self):
        samples = [
            "Integer x = 10 - 2 * 3;",
            """
            Integer a = 5;
            Integer b = 10;
            if (b > a) {
                print(b);
            } else {
                print(a);
            }
            """,
            """
            for (Integer i = 10; i > 0; i = i - 1) {
                print(i);
            }
            do {
                x = x - 1;
            } while (x > 0);
            """
        ]

        for idx, src in enumerate(samples, 1):
            h1 = ErrorHandler()
            toks1 = Lexer(h1).tokenize(src)
            ast_rd = RecursiveDescentParser(toks1, h1).parse()

            h2 = ErrorHandler()
            toks2 = Lexer(h2).tokenize(src)
            ast_bu = BottomUpParser(toks2, h2).parse()

            rd_str = format_ast(ast_rd)
            bu_str = format_ast(ast_bu)
            self.assertEqual(
                rd_str, bu_str,
                f"Sample {idx}: Recursive Descent and Bottom-Up ASTs must match exactly!"
            )

    def test_parse_trace_and_conflicts(self):
        src = "Integer x = 5 * 2;"
        h = ErrorHandler()
        toks = Lexer(h).tokenize(src)
        bu = BottomUpParser(toks, h)
        bu.parse()

        trace_text = bu.format_trace()
        conflicts_text = bu.format_conflicts()

        self.assertIn("SHIFT-REDUCE PARSE TRACE", trace_text)
        self.assertIn("Shift", trace_text)
        self.assertIn("BOTTOM-UP PARSER GRAMMAR CONFLICT", conflicts_text)
        self.assertIn("CONFLICT 1 [Shift/Reduce - Operator Precedence]", conflicts_text)
        self.assertIn("CONFLICT 3 [Shift/Reduce - Dangling Else]", conflicts_text)


if __name__ == "__main__":
    unittest.main()
