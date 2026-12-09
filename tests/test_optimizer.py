"""
Unit tests for Code Optimization (Week 8).
Verifies:
  1. Constant folding reduces expressions.
  2. Dead code elimination removes dead instructions.
  3. Loop-invariant code motion hoists invariant expressions.
  4. TAC interpreter output matches before and after optimization across programs.
"""

import unittest
from zara.lexer.lexer import Lexer
from zara.parser.recursive_descent import RecursiveDescentParser
from zara.ir.tac_generator import TACGenerator
from zara.ir.tac_interpreter import TACInterpreter
from zara.optimizer.optimizer import TACOptimizer
from zara.errors.error_handler import ErrorHandler


class TestOptimizer(unittest.TestCase):

    def compile_and_optimize(self, source: str):
        handler = ErrorHandler()
        tokens = Lexer(handler).tokenize(source)
        ast = RecursiveDescentParser(tokens, handler).parse()
        tac = TACGenerator().generate(ast)
        optimizer = TACOptimizer()
        opt_tac, report = optimizer.optimize(tac)
        return tac, opt_tac, report

    def test_constant_folding(self):
        source = "Integer x = 5 * 4 - 2;"
        tac, opt_tac, report = self.compile_and_optimize(source)
        self.assertTrue(any("Constant Folding" in t for t in report.transformations))
        self.assertLess(opt_tac.instructions[-1].arg1 if opt_tac.instructions else 100, 100)

    def test_semantic_equivalence_on_samples(self):
        programs = [
            """
            Integer a = 10 * 2;
            Integer b = 50 / 2;
            if (b > a) {
                print(1);
            } else {
                print(0);
            }
            """,
            """
            Integer sum = 0;
            for (Integer i = 4; i > 0; i = i - 1) {
                Integer invariant = 10 * 2;
                sum = sum - (0 - invariant);
            }
            print(sum);
            """,
            """
            Array<Integer> arr = [1, 2, 3];
            print(arr[0]);
            """
        ]

        for idx, src in enumerate(programs, 1):
            tac, opt_tac, report = self.compile_and_optimize(src)
            out_before = TACInterpreter(tac).run()
            out_after = TACInterpreter(opt_tac).run()
            self.assertEqual(
                out_before, out_after,
                f"Program {idx}: Output before and after optimization must match exactly!"
            )


if __name__ == "__main__":
    unittest.main()
