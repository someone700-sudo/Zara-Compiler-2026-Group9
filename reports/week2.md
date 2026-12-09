# Week 2 Progress Report: Lexical Analysis

## 1. What Was Built
- Hand-crafted regex-based Lexical Analyzer in `src/zara/lexer/lexer.py`.
- Token specifications in `src/zara/lexer/tokens.py` implementing all token categories:
  - Literals: `INT_LIT`, `FLOAT_LIT`, `STRING_LIT`
  - Identifiers: `IDENT`
  - Type keywords: `Integer`, `Float`, `String`, `Array`, `Stack`
  - Control keywords: `if`, `else`, `do`, `while`, `for`
  - Subprograms & OOP: `function`, `return`, `class`, `extends`, `new`, `this`
  - Built-in I/O: `print`
  - The strict set of **six operators only**: `=`, `*`, `/`, `-`, `>`, `==`
  - Delimiters: `(`, `)`, `{`, `}`, `[`, `]`, `;`, `,`, `.`, `<`
- Comments handling: Single-line (`//...`) and multi-line (`/* ... */`).
- Error reporting & recovery in `src/zara/errors/error_handler.py`: illegal characters, unterminated strings, and unterminated block comments report exact line and column numbers.
- CLI formatting utility `--tokens` to print a formatted token stream table.

## 2. Design Choices
- **Precedence in Regex Matching:** Longest-match rule enforced: `==` before `=`, `Float` literal before `Int` literal followed by `.`.
- **Comment Handling:** Multi-line comments are intercepted before regex matching to accurately count embedded newlines and detect unterminated comments spanning files.
- **Error Recovery:** When an illegal character is encountered, a `CompilerError` is recorded, the bad character is skipped, and scanning continues to find further errors.

## 3. Test Results
- Suite: `tests/test_lexer.py`
- Executed 5 unit tests verifying: keyword and type tokenization, operator uniqueness (only the six allowed operators), integer/float/string literals, comment stripping, and error recovery on illegal characters and unterminated strings.
- All 5 tests passed cleanly.

## 4. Limitations
- Zara strictly permits only six operators. Unary minus is deliberately not tokenized as a separate operator; negative values must be parsed or written as expressions such as `0 - x`.
