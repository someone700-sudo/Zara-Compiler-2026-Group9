# Zara Syntax-Directed Translation (SDT) & Attribute Grammar

**Course:** CCS 3207 Compiler Construction  
**Milestone:** Week 6  

---

## 1. Overview
The Zara compiler uses a synthesized attribute grammar evaluated bottom-up over the Abstract Syntax Tree (AST). The computed attributes feed directly into Three-Address Code (TAC) generation (Week 7) and code optimization (Week 8).

## 2. Synthesized Attributes Defined

| Attribute | Type | Description |
|-----------|------|-------------|
| `.place` | `str` | Address, identifier, literal, or compiler temporary (`t0`, `t1`, ...) storing value. |
| `.code` | `list[str]` | Sequence of intermediate 3-address instructions generated for this node. |
| `.type` | `str` | Evaluated data type of the expression (`Integer`, `Float`, etc.). |
| `.truelabel` | `str` | Target jump label when boolean comparison evaluates to true (`1`). |
| `.falselabel` | `str` | Target jump label when boolean comparison evaluates to false (`0`). |

---

## 3. Syntax-Directed Definition (SDD) Rules

### 3.1 Arithmetic Expressions

```
E -> E1 * E2
  E.place = new_temp()
  E.code  = E1.code || E2.code || [ E.place = E1.place * E2.place ]
  E.type  = (E1.type == 'Float' || E2.type == 'Float') ? 'Float' : 'Integer'

E -> E1 / E2
  E.place = new_temp()
  E.code  = E1.code || E2.code || [ E.place = E1.place / E2.place ]
  E.type  = (E1.type == 'Float' || E2.type == 'Float') ? 'Float' : 'Integer'

E -> E1 - E2
  E.place = new_temp()
  E.code  = E1.code || E2.code || [ E.place = E1.place - E2.place ]
  E.type  = (E1.type == 'Float' || E2.type == 'Float') ? 'Float' : 'Integer'
```

### 3.2 Relational & Equality Comparisons

```
E -> E1 > E2
  E.place = new_temp()
  E.code  = E1.code || E2.code || [ E.place = E1.place > E2.place ]
  E.type  = 'Integer'

E -> E1 == E2
  E.place = new_temp()
  E.code  = E1.code || E2.code || [ E.place = E1.place == E2.place ]
  E.type  = 'Integer'
```

### 3.3 Variable Declarations & Assignments

```
D -> Type id = E ;
  D.code = E.code || [ id = E.place ]

S -> id = E ;
  S.code = E.code || [ id = E.place ]

S -> id[E1] = E2 ;
  S.code = E1.code || E2.code || [ id[E1.place] = E2.place ]
```

### 3.4 Control Flow Statements

```
S -> if ( E ) B
  L_end = new_label()
  S.code = E.code ||
           [ if_false E.place goto L_end ] ||
           B.code ||
           [ label L_end ]

S -> if ( E ) B1 else B2
  L_else = new_label()
  L_end  = new_label()
  S.code = E.code ||
           [ if_false E.place goto L_else ] ||
           B1.code ||
           [ goto L_end ] ||
           [ label L_else ] ||
           B2.code ||
           [ label L_end ]

S -> do B while ( E ) ;
  L_start = new_label()
  S.code  = [ label L_start ] ||
            B.code ||
            E.code ||
            [ if_true E.place goto L_start ]

S -> for ( Init ; Cond ; Update ) B
  L_start = new_label()
  L_exit  = new_label()
  S.code  = Init.code ||
            [ label L_start ] ||
            Cond.code ||
            [ if_false Cond.place goto L_exit ] ||
            B.code ||
            Update.code ||
            [ goto L_start ] ||
            [ label L_exit ]
```

### 3.5 Subprograms & Collections

```
S -> print( E ) ;
  S.code = E.code || [ print E.place ]

E -> f( A1, A2, ... )
  E.place = new_temp()
  E.code  = A1.code || [ param A1.place ] ||
            A2.code || [ param A2.place ] ||
            [ E.place = call f, N ]

E -> [ E1, E2, ... ]
  E.place = new_temp()
  E.code  = [ E.place = new_array N ] ||
            E1.code || [ E.place[0] = E1.place ] ||
            E2.code || [ E.place[1] = E2.place ]
```
