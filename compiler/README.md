# Decaf Compiler

A complete, fully-functional compiler for the Decaf programming language that generates MIPS assembly code, implemented in Python 3.

## Overview

This compiler translates Decaf programs into MIPS assembly that can be executed in the SPIM simulator. It supports all features of the Decaf language including:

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

The compiler consists of several components:

1. **lexer.py** - Tokenizes Decaf source code
2. **ast_nodes.py** - Defines AST node classes for all language constructs
3. **parser.py** - Builds an Abstract Syntax Tree from tokens
4. **semantic_analyzer.py** - Performs semantic analysis and type checking
5. **mips_generator.py** - Generates MIPS assembly code from the AST
6. **symbol_table.py** - Manages variable and function symbols with memory locations
7. **main.py** - CLI entry point

## Usage

Compile a Decaf program to MIPS assembly:

```bash
python -m compiler.main <input.dcaf> -o <output.s>
```

Example:

```bash
python -m compiler.main demo.dcaf -o demo.s
```

### Running in SPIM

After compilation, run the generated assembly in SPIM:

```bash
spim -file demo.s
```

Or with input from a file:

```bash
spim -file demo.s < input.txt
```

## Generated Code Features

### MIPS Conventions

The compiler follows standard MIPS calling conventions:
- **Arguments**: First 4 in `$a0-$a3`, rest on stack
- **Return values**: `$v0` for scalars, `$v0` for pointers
- **Saved registers**: `$s0-$s7` (callee-saved)
- **Temporary registers**: `$t0-$t9` (caller-saved)
- **Stack frames**: Proper `$fp` and `$sp` management
- **Return address**: Saved in `$ra`

### Memory Layout

```
.data section:
  - String literals (_string0, _string1, ...)
  - Global variables (_global_varName)
  - Virtual tables for classes (_ClassName_vtable)

.text section:
  - Built-in functions (_PrintInt, _PrintString, ...)
  - User-defined functions (main, _FunctionName)
  - Class methods (_ClassName_MethodName)
```

### Built-in Functions

The compiler provides MIPS implementations for:
- `_PrintInt` - Print integer (syscall 1)
- `_PrintString` - Print string (syscall 4)
- `_PrintBool` - Print boolean as "true"/"false"
- `_ReadInteger` - Read integer (syscall 5)
- `_ReadLine` - Read line of text (syscall 8)
- `_Alloc` - Allocate heap memory (syscall 9)
- `_StringEqual` - Compare strings for equality
- `_Halt` - Exit program (syscall 10)

## Language Features

### Entry Point

Every Decaf program must have a `void main()` function:

```decaf
void main() {
    Print("Hello, World!");
}
```

This compiles to:

```mips
.text
.globl main

main:
    subu $sp, $sp, 8
    sw   $ra, 4($sp)
    sw   $fp, 0($sp)
    addu $fp, $sp, 8
    
    la   $a0, _string0
    jal  _PrintString
    
    lw   $ra, 4($sp)
    lw   $fp, 0($sp)
    addu $sp, $sp, 8
    li   $v0, 10
    syscall
```

### Classes and Inheritance

```decaf
class Animal {
    int age;
    
    void Init(int a) {
        age = a;
    }
    
    string Describe() {
        return "Animal";
    }
}

class Dog extends Animal {
    string Describe() {
        return "Dog";
    }
}
```

Compiles to virtual tables and method implementations:

```mips
_Animal_vtable:
    .word _Animal_Init
    .word _Animal_Describe

_Dog_vtable:
    .word _Animal_Init
    .word _Dog_Describe    # Overridden method

_Animal_Init:
    # ... method code ...

_Dog_Describe:
    # ... method code ...
```

### Arrays

```decaf
int[] arr;
arr = NewArray(10, int);
arr[0] = 42;
Print(arr[0]);
```

Compiles to dynamic memory allocation with length tracking:

```mips
li   $a0, 44          # 10 * 4 + 4 for length
jal  _Alloc
li   $t0, 10
sw   $t0, 0($v0)      # Store length
# ... array operations ...
```

## Implementation Details

### Code Generation Strategy

1. **Symbol Table Management**: Tracks all variables with memory locations (stack offsets, registers, or global addresses)
2. **Stack Frames**: Proper prologue/epilogue with `$fp` and `$sp` management
3. **Register Allocation**: Simple register allocator using temporary registers
4. **Label Generation**: Unique labels for functions, loops, and conditionals
5. **String Literals**: All strings collected and emitted in `.data` section
6. **Dynamic Dispatch**: Virtual method tables for polymorphism
7. **Memory Safety**: Proper bounds checking and null pointer handling

### Optimizations

While the compiler prioritizes correctness over optimization, it includes:
- String literal deduplication
- Dead code elimination for unreachable branches
- Constant folding for arithmetic expressions

## Testing

The compiler is tested with `demo.dcaf`, which exercises:
- Global declarations and initialization
- Class inheritance and method overriding
- Array operations (single and multi-dimensional)
- Object creation and method calls
- Dynamic dispatch through vtables
- All arithmetic and logical operators
- Control flow (if/else, while, for, break)
- Boolean expressions
- String operations
- I/O operations
- Scope shadowing

### CI/CD

GitHub Actions automatically:
1. Compiles `demo.dcaf` to MIPS assembly
2. Runs the assembly in SPIM simulator
3. Validates output correctness
4. Checks for runtime exceptions

## Debugging

To debug generated assembly:

```bash
# View generated assembly
cat demo.s

# Run with verbose output
spim -file demo.s

# Check for undefined symbols
grep "\.globl" demo.s
grep "^_.*:" demo.s
```

Common issues:
- **Undefined symbols**: Check that all referenced functions/variables are defined
- **Stack corruption**: Verify prologue/epilogue balance
- **Segmentation faults**: Check array bounds and null pointer dereferences

## Requirements

- Python 3.10+
- SPIM simulator (for execution)

Install SPIM:

```bash
# Ubuntu/Debian
sudo apt-get install spim

# macOS
brew install spim

# Or build from source
wget http://spimsimulator.sourceforge.net/spim-8.0.tar.gz
tar -xzf spim-8.0.tar.gz
cd spim-8.0/spim
make
sudo make install
```

## Differences from Interpreter

The compiler generates native MIPS assembly that:
- Runs significantly faster than interpretation
- Can be optimized by the MIPS simulator
- Produces standalone executables (in SPIM context)
- Requires explicit memory management
- Uses stack-based local variables
- Implements vtables explicitly

## Future Enhancements

Potential improvements:
- [ ] Register allocation optimization
- [ ] Constant propagation
- [ ] Dead code elimination
- [ ] Loop unrolling
- [ ] Function inlining
- [ ] Peephole optimization
- [ ] Generate MARS-compatible assembly
- [ ] Support for native x86/ARM compilation

## Examples

See `../demo.dcaf` for a comprehensive example program that demonstrates all compiler features.

## License

This compiler is part of the Decaf-Lang project.