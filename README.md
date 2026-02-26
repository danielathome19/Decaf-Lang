# Decaf-Lang

[![Test Interpreter](https://github.com/danielathome19/Decaf-Lang/actions/workflows/test_interpreter.yml/badge.svg)](https://github.com/danielathome19/Decaf-Lang/actions/workflows/test_interpreter.yml)
[![Test Compiler](https://github.com/danielathome19/Decaf-Lang/actions/workflows/test_compiler.yml/badge.svg)](https://github.com/danielathome19/Decaf-Lang/actions/workflows/test_compiler.yml)

A simple interpreter and compiler [to MIPS] for Decaf (following UMich EECS 483 specs; see `decafOverview.pdf`) written in Python.

## Installation

```bash
# Clone the repository
git clone https://github.com/danielathome19/Decaf-Lang.git
cd Decaf-Lang

# Install dependencies
pip install -r requirements.txt
```

## Compiler Usage

### Compile Decaf to MIPS Assembly

The compiler can be invoked in multiple ways:

```bash
# Option 1: Using the convenience wrapper (recommended)
python compile_decaf.py input.dcaf -o output.s

# Option 2: Direct script execution
python compiler/main.py input.dcaf -o output.s

# Option 3: As a Python module
python -m compiler input.dcaf -o output.s

# Option 4: Alternate module invocation
python -m compiler.main input.dcaf -o output.s
```

### Command-Line Options

```bash
# Compile with custom output file
python compile_decaf.py demo.dcaf -o demo.s

# Output defaults to stdout if -o not specified
python compile_decaf.py demo.dcaf

# Get help
python compile_decaf.py --help
```

### Run in SPIM Simulator

After compilation, you can run the generated MIPS assembly in the SPIM simulator:

```bash
# Compile the Decaf program
python compile_decaf.py demo.dcaf -o demo.s

# Run in SPIM
spim -file demo.s

# Or with input redirection
spim -file demo.s < test_input.txt
```

### Examples

```bash
# Compile and run the demo program
python compile_decaf.py demo.dcaf -o demo.s
spim -file demo.s

# Compile a custom Decaf program
python compile_decaf.py my_program.dcaf -o my_program.s
spim -file my_program.s
```

## Interpreter Usage

The interpreter can also be used to execute Decaf programs directly:

```bash
python interpreter/main.py input.dcaf
```

## Running Tests

```bash
# Run all tests
python -m pytest

# Run compiler tests specifically
cd compiler
python -m pytest test_mips_generator.py -v

# Run interpreter tests
cd interpreter
python -m pytest -v
```

## Project Structure

```
Decaf-Lang/
├── compiler/                 # MIPS compiler
│   ├── main.py               # Compiler entry point
│   ├── lexer.py              # Lexical analyzer
│   ├── parser.py             # Parser
│   ├── semantic_analyzer.py  
│   ├── mips_generator.py
│   └── ...
├── interpreter/              # Decaf interpreter
│   ├── main.py               # Interpreter entry point
│   └── ...
├── compile_decaf.py          # Convenience wrapper for compiler
├── demo.dcaf                 # Example Decaf program
└── README.md
```

## Features

- Full Decaf language support (following UMich EECS 483 specs)
- Lexical analysis, parsing, and semantic analysis
- MIPS assembly code generation
- Support for:
  - Global variables
  - Functions and classes
  - Inheritance and interfaces
  - Arrays (including multi-dimensional)
  - Dynamic allocation (New/NewArray)
  - Control flow (if/else, while, for, break, return)
  - Built-in functions (ReadInteger, ReadLine, etc.)

## License

See `LICENSE.md` for license information.

