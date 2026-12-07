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

### Key Algorithm: Synthesized Binary Translation
```
Algorithm TranslateBinaryOp(node):
  1. Translate(node.left)
  2. Translate(node.right)
  3. node.place = new_temp()
  4. node.code  = node.left.code + node.right.code +
                  [ node.place + " = " + node.left.place + " " + node.op + " " + node.right.place ]
```

### Likely Examiner Questions & Model Answers
**Q1: What is the difference between synthesized and inherited attributes?**  
*Answer:* A synthesized attribute on a parse tree node is computed from the values of attributes at the children of that node. An inherited attribute is computed from the values of attributes at the siblings and parent of that node. Our SDT primarily uses synthesized attributes because information flows naturally bottom-up from atomic literals and variables to statements.

**Q2: What is the purpose of the `.place` attribute?**  
*Answer:* The `.place` attribute tracks the name of the memory location, variable, or compiler temporary register that will hold the evaluated result of an expression at runtime, enabling parent expressions to reference their operands by name.

**Q3: How does SDT bridge the front-end parser and the intermediate representation?**  
*Answer:* The parser produces the hierarchical AST. SDT annotates the AST nodes with translation rules that linearize hierarchical expressions and control structures into sequential intermediate instructions (`.code`), bridging the tree structure to linear Three-Address Code.
