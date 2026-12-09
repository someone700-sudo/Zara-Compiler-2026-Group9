# Week 9 Progress Report: Object-Oriented Code

## 1. What Was Built
- End-to-end Object-Oriented Programming (OOP) support:
  - Class declarations with fields and methods.
  - Single inheritance via the `extends` keyword.
  - Dynamic object instantiation using `new ClassName()`.
  - Field access and assignment (`obj.field = val`, `val = obj.field`).
  - Dynamic method invocation (`obj.method(args)`).
  - Explicit and implicit `this` reference within methods.
  - Method overriding in subclass hierarchies with signature validation.
- Symbol table updates: Hierarchical class scopes, member symbol indexing, and inheritance chain traversal.
- Semantic validation: Prevents undefined class extension, detects circular inheritance, and enforces exact signature matching for overridden methods.
- Full pipeline integration: Classes flow from AST through TAC to target VM bytecode.

## 2. Design Choices
- **Dynamic Method Dispatch:** Methods are indexed using name mangling (`ClassName_MethodName`) in TAC and bytecode, with method lookup resolved dynamically using the object's runtime class tag.
- **Single Inheritance Simplicity:** Mirrors Java/C# single class inheritance model, avoiding multiple inheritance ambiguities.

## 3. Test Results
- Suite: `tests/test_codegen.py`
- Executed unit tests validating class declaration, subclass inheritance, method overriding, and field manipulation running end-to-end on the virtual machine.
- All tests passed.

## 4. Limitations
- Single inheritance only, as mandated by the language specification. Interfaces and multiple inheritance are outside Zara's design.

## 5. How to Explain This (Viva Preparation)

### Talking Points
1. Object-Oriented Programming in Zara bundles state (fields) and behavior (methods) into cohesive class abstractions.
2. Single inheritance allows a subclass to inherit fields and methods from a superclass using the `extends` keyword.
3. Method overriding enables a subclass to provide a specialized implementation of a method defined in its ancestor class.
4. Overriding methods are verified at compile time to ensure identical parameter count, types, and return types.
5. The `this` keyword references the active instance during method execution.
6. The runtime represents objects on the heap as records tagged with their concrete class type for dynamic dispatch.

### Key Algorithm: Method Dispatch Resolution
```
Algorithm ResolveMethod(object, methodName):
  currentClass = object.__class__
  While currentClass is not None:
      If (currentClass + "_" + methodName) is in MethodTable:
          Return MethodTable[currentClass + "_" + methodName]
      currentClass = currentClass.parentClass
  Signal Runtime Error: Method Not Found
```

### Likely Examiner Questions & Model Answers
**Q1: How does your compiler implement method overriding?**  
*Answer:* When a subclass declares a method with the same name as a superclass method, the semantic analyzer verifies that both signatures match. During code generation, each method is compiled under a class-mangled label (e.g. `Dog_speak`). At runtime, dispatch looks up the method matching the concrete object's class tag.

**Q2: How is the `this` reference managed in compiled code?**  
*Answer:* Inside method bodies, `this` is treated as an implicit first parameter. When a method is invoked (`obj.speak()`), the object reference is pushed and bound to `this` in the callee's activation frame.

**Q3: What checks are performed when a class extends another?**  
*Answer:* The semantic analyzer verifies that: (1) the superclass has been declared, (2) the class does not extend itself, and (3) all overridden methods preserve identical parameter and return type signatures.
