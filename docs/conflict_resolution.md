# Shift-Reduce Parser Grammar Conflicts

The bottom-up shift-reduce parser for Zara encounters four shift-reduce conflicts. These are resolved using precedence and associativity rules.

### 1. Operator Precedence (`-` vs `*`)
- **Condition:** Stack has `Expr - Expr`, lookahead is `*`.
- **Resolution:** **SHIFT**. `*` has higher precedence than `-`, so we must evaluate the multiplication first.

### 2. Operator Associativity (`-` vs `-`)
- **Condition:** Stack has `Expr - Expr`, lookahead is `-`.
- **Resolution:** **REDUCE**. Subtraction is left-associative, so `a - b - c` evaluates as `(a - b) - c`.

### 3. Dangling Else
- **Condition:** Stack has `if (Expr) Block`, lookahead is `else`.
- **Resolution:** **SHIFT**. The `else` is shifted to bind it to the nearest preceding `if`.

### 4. Relational vs Equality (`==` vs `>`)
- **Condition:** Stack has `Expr == Expr`, lookahead is `>`.
- **Resolution:** **SHIFT**. `>` has higher precedence than `==`, so we must evaluate the greater-than first.
