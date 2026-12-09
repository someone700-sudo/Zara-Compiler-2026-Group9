"""
Three-Address Code (TAC) Optimizer for the Zara Compiler (Week 8).
"""

from typing import List, Tuple, Dict, Set, Optional, Any
from zara.ir.tac import TACInstruction, TACProgram


class OptimizationReport:
    """Stores before/after statistics and transformation logs."""

    def __init__(self, before_count: int, after_count: int, transformations: List[str]):
        self.before_count = before_count
        self.after_count = after_count
        self.transformations = transformations

    def format_report(self, before_tac: TACProgram, after_tac: TACProgram) -> str:
        sep = "=" * 70
        sub_sep = "-" * 70
        delta = self.before_count - self.after_count
        pct = (delta / self.before_count * 100.0) if self.before_count > 0 else 0.0

        lines = [
            "\n" + sep,
            "  ZARA CODE OPTIMIZATION REPORT (WEEK 8)",
            sep,
            f"  Instruction Count Before Optimization: {self.before_count}",
            f"  Instruction Count After Optimization:  {self.after_count}",
            f"  Reduction: {delta} instructions eliminated ({pct:.1f}% reduction)",
            sub_sep,
            "  TRANSFORMATIONS APPLIED:"
        ]
        if self.transformations:
            for t in self.transformations:
                lines.append(f"   * {t}")
        else:
            lines.append("   (Code is already optimal; no safe transformations needed)")

        lines.extend([
            sub_sep,
            "  TAC BEFORE OPTIMIZATION:",
            before_tac.format_code(),
            sub_sep,
            "  TAC AFTER OPTIMIZATION:",
            after_tac.format_code(),
            sep
        ])
        return "\n".join(lines)


class TACOptimizer:
    """Applies constant folding, dead code elimination, and loop-invariant code motion."""

    def __init__(self):
        self.transformations: List[str] = []

    def optimize(self, tac_prog: TACProgram) -> Tuple[TACProgram, OptimizationReport]:
        original_instrs = list(tac_prog.instructions)
        before_count = len(original_instrs)
        self.transformations.clear()

        # Pass 1: Constant Folding & Propagation
        instrs = self._constant_folding(original_instrs)

        # Pass 2: Loop-Invariant Code Motion (LICM)
        instrs = self._loop_invariant_code_motion(instrs)

        # Pass 3: Dead Code Elimination (DCE)
        instrs = self._dead_code_elimination(instrs)

        after_prog = TACProgram(instrs)
        after_prog.class_parents = dict(tac_prog.class_parents)
        report = OptimizationReport(before_count, len(instrs), list(self.transformations))
        return after_prog, report

    def _constant_folding(self, instrs: List[TACInstruction]) -> List[TACInstruction]:
        constants: Dict[str, Any] = {}
        result: List[TACInstruction] = []

        for instr in instrs:
            op = instr.op

            arg1 = constants.get(instr.arg1, instr.arg1) if isinstance(instr.arg1, str) else instr.arg1
            arg2 = constants.get(instr.arg2, instr.arg2) if isinstance(instr.arg2, str) else instr.arg2

            if op in ("ADD", "SUB", "MUL", "DIV", "GT", "EQ") and \
               isinstance(arg1, (int, float)) and isinstance(arg2, (int, float)):
                if op == "ADD":
                    val = arg1 + arg2
                elif op == "SUB":
                    val = arg1 - arg2
                elif op == "MUL":
                    val = arg1 * arg2
                elif op == "DIV":
                    val = (arg1 / arg2) if arg2 != 0 else 0
                    if isinstance(arg1, int) and isinstance(arg2, int) and arg2 != 0 and arg1 % arg2 == 0:
                        val = int(val)
                elif op == "GT":
                    val = 1 if arg1 > arg2 else 0
                elif op == "EQ":
                    val = 1 if arg1 == arg2 else 0

                constants[instr.result] = val
                self.transformations.append(
                    f"Constant Folding: folded {instr.result} = {arg1} {op} {arg2} -> {val}"
                )
                result.append(TACInstruction("ASSIGN", val, None, instr.result))
                continue

            elif op == "ASSIGN":
                if isinstance(arg1, (int, float)):
                    constants[instr.result] = arg1
                elif instr.result in constants:
                    del constants[instr.result]
                result.append(TACInstruction("ASSIGN", arg1, None, instr.result))
                continue

            if op in ("LABEL", "CALL", "CALL_METHOD", "JMP", "JZ", "JNZ", "FUNC_START", "FUNC_END"):
                constants.clear()

            result.append(TACInstruction(op, arg1, arg2, instr.result))

        return result

    def _loop_invariant_code_motion(self, instrs: List[TACInstruction]) -> List[TACInstruction]:
        label_positions: Dict[str, int] = {}
        for idx, instr in enumerate(instrs):
            if instr.op == "LABEL":
                label_positions[instr.result] = idx

        loop_regions: List[Tuple[int, int]] = []
        for idx, instr in enumerate(instrs):
            if instr.op in ("JMP", "JZ", "JNZ"):
                target = instr.result
                if target in label_positions and label_positions[target] < idx:
                    loop_regions.append((label_positions[target], idx))

        if not loop_regions:
            return instrs

        modified_instrs = list(instrs)
        for start_idx, end_idx in loop_regions:
            defined_in_loop: Set[str] = set()
            for i in range(start_idx, end_idx + 1):
                cur = modified_instrs[i]
                if cur.result and cur.op not in ("LABEL", "JMP", "JZ", "JNZ", "FUNC_START", "FUNC_END"):
                    defined_in_loop.add(cur.result)

            hoistable: List[int] = []
            for i in range(start_idx + 1, end_idx):
                cur = modified_instrs[i]
                if cur.op in ("ADD", "SUB", "MUL", "DIV", "GT", "EQ", "ASSIGN"):
                    op1_invariant = (cur.arg1 not in defined_in_loop)
                    op2_invariant = (cur.arg2 is None or cur.arg2 not in defined_in_loop)
                    if op1_invariant and op2_invariant and not str(cur.result).startswith("i"):
                        hoistable.append(i)

            if hoistable:
                hoisted_items = [modified_instrs[i] for i in hoistable]
                for h in hoisted_items:
                    self.transformations.append(
                        f"Loop-Invariant Code Motion: hoisted '{h.result} = {h.arg1} {h.op} {h.arg2}' before loop"
                    )
                new_list = [inst for idx, inst in enumerate(modified_instrs) if idx not in hoistable]
                for h in reversed(hoisted_items):
                    new_list.insert(start_idx, h)
                modified_instrs = new_list
                break

        return modified_instrs

    def _dead_code_elimination(self, instrs: List[TACInstruction]) -> List[TACInstruction]:
        used: Set[str] = set()
        for instr in instrs:
            if instr.arg1 and isinstance(instr.arg1, str) and not instr.arg1.startswith('"'):
                used.add(instr.arg1)
            if instr.arg2 and isinstance(instr.arg2, str) and not instr.arg2.startswith('"'):
                used.add(instr.arg2)
            if instr.op in ("PRINT", "PARAM", "STK_PUSH", "RETURN") and instr.arg1:
                used.add(str(instr.arg1))
            if instr.op in ("ARR_LOAD", "GET_FIELD", "ARR_LEN") and instr.arg1:
                used.add(str(instr.arg1))
            if instr.op in ("ARR_STORE", "SET_FIELD") and instr.result:
                used.add(str(instr.result))

        active_instrs: List[TACInstruction] = []
        for instr in instrs:
            res = instr.result
            if res and str(res).startswith("t") and instr.op in ("ASSIGN", "ADD", "SUB", "MUL", "DIV", "GT", "EQ"):
                if str(res) not in used:
                    self.transformations.append(
                        f"Dead Code Elimination: eliminated unused temporary assignment '{res} = ...'"
                    )
                    continue
            active_instrs.append(instr)

        reachable: List[TACInstruction] = []
        is_reachable = True
        for instr in active_instrs:
            if not is_reachable:
                if instr.op in ("LABEL", "FUNC_START", "FUNC_END"):
                    is_reachable = True
                else:
                    self.transformations.append(
                        f"Dead Code Elimination: removed unreachable instruction '{instr}'"
                    )
                    continue

            reachable.append(instr)
            if instr.op in ("JMP", "RETURN"):
                is_reachable = False

        return reachable
