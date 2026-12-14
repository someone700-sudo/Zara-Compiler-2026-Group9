"""
Unit tests for Object-Oriented Programming (Week 9) and Target Code Generation + VM (Week 10).
"""

import unittest
from zara.lexer.lexer import Lexer
from zara.parser.recursive_descent import RecursiveDescentParser
from zara.ir.tac_generator import TACGenerator
from zara.codegen.generator import CodeGenerator
from zara.codegen.vm import ZaraVM
from zara.errors.error_handler import ErrorHandler


class TestCodegenAndOOP(unittest.TestCase):

    def run_source_vm(self, source: str) -> str:
        handler = ErrorHandler()
        tokens = Lexer(handler).tokenize(source)
        ast = RecursiveDescentParser(tokens, handler).parse()
        tac = TACGenerator().generate(ast)
        codegen = CodeGenerator()
        target_code = codegen.generate(tac)
        vm = ZaraVM(target_code, class_parents=codegen.class_parents)
        return vm.execute()

    def test_arithmetic_vm(self):
        source = """
        Integer a = 100;
        Integer b = 25;
        Integer c = a / b - 1;
        print(c);
        """
        out = self.run_source_vm(source)
        self.assertEqual(out.strip(), "3")

    def test_loops_and_conditionals_vm(self):
        source = """
        Integer count = 0;
        for (Integer i = 3; i > 0; i = i - 1) {
            count = count - (0 - i);
        }
        print(count);
        """
        out = self.run_source_vm(source)
        self.assertEqual(out.strip(), "6")

    def test_oop_inheritance_and_methods_vm(self):
        source = """
        class Animal {
            Integer age;
            Integer speak() {
                print(10);
                return 10;
            }
        }

        class Dog extends Animal {
            Integer speak() {
                print(20);
                return 20;
            }
        }

        Dog d = new Dog();
        d.age = 3;
        print(d.age);
        d.speak();
        """
        out = self.run_source_vm(source)
        lines = out.strip().split("\n")
        self.assertEqual(lines, ["3", "20"])


if __name__ == "__main__":
    unittest.main()
