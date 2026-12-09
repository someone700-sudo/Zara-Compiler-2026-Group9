# Week 6 Progress Report: Syntax-Directed Translation

## 1. What Was Built
- Syntax-Directed Translation engine in `src/zara/translation/translator.py`.
- Formulated and documented complete Attribute Grammar in `docs/attribute_grammar.md`.
- Evaluates synthesized attributes bottom-up over the AST:
  - `.place`: Variable or compiler temporary (`t0`, `t1`, ...) storing intermediate result.
  - `.code`: Emitted sequence of Three-Address Code instructions.
  - `.type`: Resulting expression type.
  - `.truelabel` / `.falselabel`: Control flow target labels for boolean conditions.
- CLI inspection utility `--attributes` to display attribute flow across nodes.

## 2. Design Choices
- **Synthesized Attribute Flow:** Purely synthesized attributes propagate information from child nodes to parent nodes, directly mirroring bottom-up translation and AST construction.
- **Intermediate Code Buffering:** Each AST node accumulates `.code` as a list of three-address instructions, which directly feeds into the Week 7 TAC generator.

## 3. Test Results
- Suite: `tests/test_sdt.py`
- Executed unit test validating attribute evaluation across arithmetic expressions, temporary generation, and formatted trace printing.
- Passed without errors.

## 4. Limitations
- At Week 6, SDT focuses on synthesized attribute evaluation and intermediate instruction buffering. Week 7 materializes these into executable TAC instructions with full operand typing and TAC interpreter execution.

## 5. How to Explain This (Viva Preparation)

### Talking Points
1. Syntax-Directed Translation (SDT) associates semantic rules with grammar productions to guide code generation.
2. We utilized synthesized attributes, where an attribute of a parent node is computed solely from attributes of its child nodes.
3. The `.place` attribute represents the runtime location or compiler-generated temporary holding an expression's value.
4. The `.code` attribute buffers the linear sequence of three-address instructions generated for each sub-tree.
5. The `.truelabel` and `.falselabel` attributes implement short-circuit and relational jumping logic.
6. The `--attributes` CLI flag allows examiners to inspect the bottom-up attribute evaluation process directly.
