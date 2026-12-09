"""
Unit tests for Three-Address Code (TAC) and TAC Interpreter (Week 7).
"""

import unittest
from zara.lexer.lexer import Lexer
from zara.parser.recursive_descent import RecursiveDescentParser
from zara.ir.tac_generator import TACGenerator
from zara.ir.tac_interpreter import TACInterpreter
from zara.errors.error_handler import ErrorHandler


class TestTAC(unittest.TestCase):

    def run_source_tac(self, source: str) -> str:
        handler = ErrorHandler()
        tokens = Lexer(handler).tokenize(source)
        ast = RecursiveDescentParser(tokens, handler).parse()
        generator = TACGenerator()
        tac = generator.generate(ast)
        interpreter = TACInterpreter(tac)
        return interpreter.run()

    def test_arithmetic_and_assignment(self):
        source = """
        Integer a = 10;
        Integer b = 2;
        Integer c = a * b - 5;
        print(c);
        """
        output = self.run_source_tac(source)
        self.assertEqual(output.strip(), "15")

    def test_control_flow_if_else(self):
        source = """
        Integer x = 5;
        if (x > 3) {
            print(100);
        } else {
            print(200);
        }
        """
        output = self.run_source_tac(source)
        self.assertEqual(output.strip(), "100")

    def test_for_loop_countdown(self):
        source = """
        for (Integer i = 3; i > 0; i = i - 1) {
            print(i);
        }
        """
        output = self.run_source_tac(source)
        self.assertEqual(output.strip().split("\n"), ["3", "2", "1"])

    def test_arrays_and_stacks(self):
        source = """
        Array<Integer> arr = [10, 20];
        print(arr[1]);

        Stack<Integer> st = new Stack();
        st.push(42);
        st.push(99);
        print(st.pop());
        print(st.peek());
        """
        output = self.run_source_tac(source)
        lines = output.strip().split("\n")
        self.assertEqual(lines, ["20", "99", "42"])


if __name__ == "__main__":
    unittest.main()
