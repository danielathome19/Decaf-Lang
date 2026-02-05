# Decaf Interpreter

A complete, fully-functional interpreter for the Decaf programming language, implemented in Python 3.

## Overview

This interpreter supports all features of the Decaf language including:

- **Primitive types**: int, double, bool, string, void
- **Arrays**: Single and multi-dimensional arrays with `.length()` method
- **Object-oriented programming**:
  - Classes with inheritance (`extends`)
  - Interfaces (`implements`)
  - Dynamic dispatch
  - Virtual method tables
  - The `this` keyword
- **Global variables and functions**
- **Built-in functions**: `Print()`, `ReadInteger()`, `ReadLine()`
- **Operators**: All arithmetic, logical, and relational operators
  - Note: `&&` and `||` do NOT short-circuit (per Decaf spec)
- **Control flow**: if/else, while, for, break, return
- **Reference semantics** for objects and arrays
- **Null support** with null checking
- **Proper scoping** and variable shadowing

## Architecture

The interpreter consists of several components:

1. **lexer.py** - Tokenizes Decaf source code
2. **ast_nodes.py** - Defines AST node classes for all language constructs
3. **parser.py** - Builds an Abstract Syntax Tree from tokens
4. **semantic_analyzer.py** - Performs semantic analysis and type checking
5. **interpreter.py** - Executes the program using tree-walking interpretation
6. **main.py** - CLI entry point

## Usage

Run a Decaf program:

```bash
python -m interpreter.main <filename.dcaf>
```

Example:

```bash
python -m interpreter.main demo.dcaf
```

## Language Features

### Entry Point

Every Decaf program must have a `void main()` function with no parameters:

```decaf
void main() {
    Print("Hello, World!");
}
```

### Classes and Inheritance

```decaf
class Animal {
    string name;
    int age;
    
    void Init(string n, int a) {
        name = n;
        age = a;
    }
}

class Dog extends Animal {
    void Speak() {
        Print("Woof");
    }
}
```

### Interfaces

```decaf
interface Describable {
    string Describe();
}

class Cat implements Describable {
    string Describe() {
        return "Cat";
    }
}
```

### Arrays

```decaf
int[] arr;
arr = NewArray(10, int);
arr[0] = 42;
Print(arr.length());  // Outputs: 10
```

### Built-in Functions

- `Print(expr)` - Print a value to stdout
- `ReadInteger()` - Read an integer from stdin
- `ReadLine()` - Read a line of text from stdin

## Implementation Details

- Uses Python 3 standard library only (no external dependencies)
- Tree-walking interpreter
- Dynamic dispatch through virtual method tables
- Proper inheritance of fields and methods
- Reference semantics for objects and arrays
- Comprehensive error reporting with line numbers

## Testing

The interpreter has been tested with `demo.dcaf`, which exercises all language features including:
- Global declarations
- Class inheritance
- Interface implementation
- Dynamic dispatch
- Array operations (including multi-dimensional)
- Method calls with `this`
- Upcasting to parent classes and interfaces
- Null handling
- All control flow constructs
- Boolean operations (without short-circuiting)
- Scope shadowing

## Requirements

- Python 3.6 or higher

No external dependencies required.
