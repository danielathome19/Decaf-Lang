# Decaf Interpreter Unit Tests

This directory contains comprehensive unit tests for all components of the Decaf interpreter.

## Test Files

1. **test_lexer.py** - Tests for the lexer/tokenizer
   - Keyword tokenization (void, int, double, bool, string, class, interface, etc.)
   - Operator tokenization (+, -, *, /, %, <, <=, >, >=, ==, !=, &&, ||, !, =)
   - Delimiter tokenization (parentheses, braces, brackets, semicolons, etc.)
   - Literal tokenization (integers, doubles, strings, booleans)
   - Comment handling (single-line and multi-line)
   - Error detection (unterminated strings, invalid characters)
   - Line and column tracking

2. **test_parser.py** - Tests for the parser
   - Variable declarations
   - Function declarations
   - Class declarations (with/without extends/implements)
   - Interface declarations
   - Statement parsing (if, while, for, break, return, print, etc.)
   - Expression parsing (binary, unary, assignment, calls, array access, etc.)
   - Error detection and recovery
   - AST structure correctness

3. **test_semantic.py** - Tests for semantic analysis
   - Symbol table operations and scope resolution
   - Type checking for expressions
   - Variable declaration checking (no duplicates in same scope)
   - Function signature matching
   - Class inheritance validation
   - Interface implementation validation
   - `this` keyword usage (only in class methods)
   - `break` keyword usage (only in loops)
   - Method override validation

4. **test_interpreter.py** - Tests for runtime interpreter
   - Arithmetic operations with different types
   - Logical operations (including no short-circuit for && and ||)
   - Relational operations
   - Control flow (if/else, loops, break, return)
   - Function calls and recursion
   - Class instantiation and method dispatch
   - Inheritance and method overriding
   - Interface implementation and upcasting
   - Arrays (creation, access, length, multi-dimensional)
   - Null handling
   - Variable scoping and shadowing
   - Built-in functions (Print, ReadInteger, ReadLine)

5. **test_demo.py** - Integration tests with demo.dcaf
   - Complete program execution
   - All features demonstrated in demo.dcaf work correctly
   - Global variables, classes, inheritance, interfaces
   - Arrays, control flow, scoping, user input

## Running Tests

**Important:** Tests must be run from the project root directory (parent of `interpreter/`), not from the `interpreter/` directory itself.

### Run All Tests

```bash
cd /path/to/Decaf-Lang
python -m unittest discover -s interpreter -p "test_*.py"
```

### Run Specific Test File

```bash
cd /path/to/Decaf-Lang
python -m unittest interpreter.test_lexer -v
python -m unittest interpreter.test_parser -v
python -m unittest interpreter.test_semantic -v
python -m unittest interpreter.test_interpreter -v
python -m unittest interpreter.test_demo -v
```

### Run Specific Test Class

```bash
cd /path/to/Decaf-Lang
python -m unittest interpreter.test_lexer.TestLexerKeywords -v
python -m unittest interpreter.test_parser.TestParserVariableDeclarations -v
python -m unittest interpreter.test_semantic.TestSemanticSymbolTable -v
python -m unittest interpreter.test_interpreter.TestInterpreterArithmetic -v
```

### Run Specific Test Method

```bash
cd /path/to/Decaf-Lang
python -m unittest interpreter.test_lexer.TestLexerKeywords.test_type_keywords -v
python -m unittest interpreter.test_parser.TestParserVariableDeclarations.test_simple_var_decl -v
```

## Test Organization

Each test file is organized into multiple test classes, grouping related tests:

### test_lexer.py Classes
- `TestLexerKeywords` - Keyword tokenization
- `TestLexerOperators` - Operator tokenization
- `TestLexerDelimiters` - Delimiter tokenization
- `TestLexerLiterals` - Literal value tokenization
- `TestLexerIdentifiers` - Identifier tokenization
- `TestLexerComments` - Comment handling
- `TestLexerErrorCases` - Error detection
- `TestLexerLineColumnTracking` - Position tracking
- `TestLexerComplexPrograms` - Complex program fragments
- `TestLexerEdgeCases` - Edge cases

### test_parser.py Classes
- `TestParserVariableDeclarations` - Variable declaration parsing
- `TestParserFunctionDeclarations` - Function declaration parsing
- `TestParserClassDeclarations` - Class declaration parsing
- `TestParserInterfaceDeclarations` - Interface declaration parsing
- `TestParserStatements` - Statement parsing
- `TestParserExpressions` - Expression parsing
- `TestParserPrecedence` - Operator precedence
- `TestParserErrorDetection` - Error detection
- `TestParserComplexPrograms` - Complex program structures

### test_semantic.py Classes
- `TestSemanticSymbolTable` - Symbol table and scope resolution
- `TestSemanticFunctions` - Function-related checks
- `TestSemanticClasses` - Class-related checks
- `TestSemanticInheritance` - Inheritance validation
- `TestSemanticInterfaces` - Interface implementation validation
- `TestSemanticControlFlow` - Control flow validation
- `TestSemanticTypeChecking` - Basic type checking
- `TestSemanticVariableDeclarations` - Variable declaration checking
- `TestSemanticComplexPrograms` - Complex program semantic analysis

### test_interpreter.py Classes
- `TestInterpreterArithmetic` - Arithmetic operations
- `TestInterpreterLogicalOperations` - Logical operations
- `TestInterpreterRelationalOperations` - Relational operations
- `TestInterpreterControlFlow` - Control flow execution
- `TestInterpreterFunctions` - Function calls and recursion
- `TestInterpreterClasses` - Class instantiation and methods
- `TestInterpreterInheritance` - Inheritance and dynamic dispatch
- `TestInterpreterArrays` - Array operations
- `TestInterpreterNullHandling` - Null value handling
- `TestInterpreterScoping` - Variable scoping and shadowing
- `TestInterpreterBuiltins` - Built-in functions

### test_demo.py Classes
- `TestDemoIntegration` - Integration tests with demo.dcaf

## Test Coverage

The tests provide comprehensive coverage of:

- [X] All language keywords and built-in functions  
- [X] All operators and delimiters  
- [X] All data types (int, double, bool, string, arrays, objects)  
- [X] All statement types (if, while, for, break, return, print)  
- [X] All expression types (binary, unary, assignment, calls, etc.)  
- [X] Class inheritance and method overriding  
- [X] Interface implementation  
- [X] Dynamic dispatch  
- [X] Array operations including multi-dimensional arrays  
- [X] Variable scoping and shadowing  
- [X] Error detection and handling  
- [X] Edge cases and boundary conditions  

## Notes

- Tests use Python's `unittest` framework
- Each test is independent and can run in any order
- Tests mock stdin/stdout as needed for I/O operations
- Positive and negative test cases are included
- Tests validate both correct behavior and proper error handling
