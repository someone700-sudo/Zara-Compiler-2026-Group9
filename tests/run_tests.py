#!/usr/bin/env python3
"""
Comprehensive Test Runner for the Zara Programming Language Compiler.
Course: CCS 3207 Compiler Construction - 2026
"""

import sys
import os
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")
TESTS_DIR = os.path.join(BASE_DIR, "tests")
SAMPLES_DIR = os.path.join(BASE_DIR, "samples")
EXPECTED_DIR = os.path.join(TESTS_DIR, "expected")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from zara.errors.error_handler import ErrorHandler, ErrorPhase
from zara.lexer.lexer import Lexer
from zara.parser.recursive_descent import RecursiveDescentParser
from zara.semantic.analyzer import SemanticAnalyzer
from zara.translation.translator import SDTTranslator
from zara.ir.tac_generator import TACGenerator
from zara.optimizer.optimizer import TACOptimizer
from zara.codegen.generator import CodeGenerator
from zara.codegen.vm import ZaraVM


def run_unit_tests() -> bool:
    print("\n" + "=" * 70)
    print("  STAGE 1: RUNNING MODULAR UNIT TESTS (WEEKS 1 - 10)")
    print("=" * 70)
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=TESTS_DIR, pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


def run_e2e_samples() -> bool:
    import subprocess
    print("\n" + "=" * 70)
    print("  STAGE 2: END-TO-END VALID SAMPLES COMPILATION & VM VERIFICATION")
    print("=" * 70)

    samples = [
        ("sample1_basics.zara", "sample1_expected.txt"),
        ("sample2_collections_loops.zara", "sample2_expected.txt"),
        ("sample3_oop_inheritance.zara", "sample3_expected.txt")
    ]

    all_passed = True

    for sample_file, expected_file in samples:
        sample_path = os.path.join(SAMPLES_DIR, sample_file)
        expected_path = os.path.join(EXPECTED_DIR, expected_file)

        print(f"\n[E2E TEST] Executing 'main.py {sample_file} --run'...")

        with open(expected_path, "r", encoding="utf-8") as f:
            expected_output = f.read().strip()

        # Run real CLI process to ensure 100% fidelity with user CLI execution
        main_py = os.path.join(BASE_DIR, "main.py")
        res = subprocess.run(
            [sys.executable, main_py, sample_path, "--run"],
            capture_output=True,
            text=True
        )

        if res.returncode != 0:
            print(f"  FAILED: Process exited with code {res.returncode}")
            print(res.stderr)
            all_passed = False
            continue

        raw_stdout = res.stdout.strip()
        # Extract the section between the headers in --run output
        lines = [line.strip() for line in raw_stdout.splitlines() if line.strip() and not line.strip().startswith("=")]
        # Filter out banner lines
        filtered_lines = [l for l in lines if "PROGRAM EXECUTION OUTPUT" not in l]
        actual_output = "\n".join(filtered_lines)

        if actual_output == expected_output:
            print(f"  PASSED! Output matches '{expected_file}' exactly.")
            print("  --- VM Real Terminal Output ---")
            for line in actual_output.split("\n"):
                print(f"    {line}")
        else:
            print(f"  FAILED: Output mismatch in '{sample_file}'!")
            print(f"  Expected:\n{expected_output}")
            print(f"  Actual:\n{actual_output}")
            all_passed = False

    return all_passed


def run_invalid_samples() -> bool:
    print("\n" + "=" * 70)
    print("  STAGE 3: ERROR DETECTION AND MULTI-PHASE RECOVERY VERIFICATION")
    print("=" * 70)

    invalid_dir = os.path.join(SAMPLES_DIR, "invalid")
    invalid_files = [
        ("lexical_error.zara", [ErrorPhase.LEXER]),
        ("syntax_error.zara", [ErrorPhase.PARSER]),
        ("semantic_error.zara", [ErrorPhase.SEMANTIC]),
        ("multi_error_recovery.zara", [ErrorPhase.LEXER, ErrorPhase.PARSER, ErrorPhase.SEMANTIC]),
    ]

    all_passed = True

    for filename, expected_phases in invalid_files:
        path = os.path.join(invalid_dir, filename)
        print(f"\n[ERROR RECOVERY TEST] Testing '{filename}'...")
        with open(path, "r", encoding="utf-8") as f:
            src = f.read()

        handler = ErrorHandler()
        tokens = Lexer(handler).tokenize(src)
        ast = RecursiveDescentParser(tokens, handler).parse()
        analyzer = SemanticAnalyzer(handler)
        analyzer.analyze(ast)

        detected_phases = {err.phase for err in handler.errors}
        print(f"  Reported {handler.error_count()} errors across phases: {[p.value for p in detected_phases]}")

        missing = [p for p in expected_phases if p not in detected_phases]
        if not missing and handler.has_errors():
            print(f"  PASSED! All expected error categories were caught and recovered from.")
        else:
            print(f"  FAILED: Missing expected error phases: {[m.value for m in missing]}")
            all_passed = False

    return all_passed


def main():
    print("=" * 70)
    print("  ZARA COMPILER FULL VERIFICATION SUITE")
    print("=" * 70)

    u_ok = run_unit_tests()
    e_ok = run_e2e_samples()
    i_ok = run_invalid_samples()

    print("\n" + "=" * 70)
    print("  FINAL TEST SUMMARY")
    print("=" * 70)
    print(f"  Modular Unit Tests:      {'PASSED' if u_ok else 'FAILED'}")
    print(f"  End-to-End Valid Samples: {'PASSED' if e_ok else 'FAILED'}")
    print(f"  Error Recovery Samples:   {'PASSED' if i_ok else 'FAILED'}")
    print("=" * 70)

    if u_ok and e_ok and i_ok:
        print("\nALL TEST SUITES PASSED (100% SUCCESS)\n")
        return 0
    else:
        print("\nSOME TESTS FAILED\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
