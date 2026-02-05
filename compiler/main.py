"""Main entry point for the Decaf compiler to MIPS assembly."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import argparse

# Add parent directory to path for imports when running as a script
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic_analyzer import SemanticAnalyzer
from compiler.symbol_table import CompilerSymbolTable, FunctionInfo, ClassInfo, VarInfo
from compiler.mips_generator import MIPSGenerator
from interpreter.ast_nodes import Program, FunctionDecl, ClassDecl, VarDecl, Type


def populate_symbol_table(program: Program, symtab: CompilerSymbolTable):
    """Populate the compiler symbol table from the AST.
    
    Args:
        program: The parsed Decaf program AST
        symtab: The compiler symbol table to populate
    """
    for decl in program.declarations:
        if isinstance(decl, FunctionDecl):
            # Add function to symbol table
            # None indicates this is a standalone function, not a method
            label = symtab.get_function_label(class_name=None, func_name=decl.name)
            params = []
            for param in decl.formals:
                param_info = VarInfo(
                    name=param.name,
                    type=param.type,
                    scope='parameter',
                    offset=0  # Will be computed during prologue generation
                )
                params.append(param_info)
            
            func_info = FunctionInfo(
                name=decl.name,
                label=label,
                return_type=decl.return_type,
                parameters=params
            )
            symtab.functions[decl.name] = func_info
            
        elif isinstance(decl, ClassDecl):
            # Add class to symbol table
            methods_dict = {}
            for method in decl.methods:
                method_label = symtab.get_function_label(decl.name, method.name)
                method_params = []
                
                # Add implicit 'this' parameter for methods
                this_param = VarInfo(
                    name='this',
                    type=Type(decl.name),  # Type is the class name
                    scope='parameter',
                    offset=0
                )
                method_params.append(this_param)
                
                # Add explicit parameters
                for param in method.formals:
                    param_info = VarInfo(
                        name=param.name,
                        type=param.type,
                        scope='parameter',
                        offset=0
                    )
                    method_params.append(param_info)
                
                method_info = FunctionInfo(
                    name=method.name,
                    label=method_label,
                    return_type=method.return_type,
                    parameters=method_params
                )
                methods_dict[method.name] = method_info
            
            fields_dict = {}
            for field in decl.fields:
                field_info = VarInfo(
                    name=field.name,
                    type=field.type,
                    scope='field',
                    offset=0  # Will be computed by compute_class_layout
                )
                fields_dict[field.name] = field_info
            
            class_info = ClassInfo(
                name=decl.name,
                extends=decl.extends,
                implements=decl.implements,
                fields=fields_dict,
                methods=methods_dict,
                vtable_label=symtab.get_vtable_label(decl.name)
            )
            symtab.classes[decl.name] = class_info
            
        elif isinstance(decl, VarDecl):
            # Add global variable to symbol table
            var_info = VarInfo(
                name=decl.name,
                type=decl.type,
                scope='global',
                offset=0
            )
            symtab.globals[decl.name] = var_info
    
    # Compute class layouts and vtables
    for class_name in symtab.classes:
        symtab.compute_class_layout(class_name)


def main():
    """Compile Decaf source file to MIPS assembly."""
    parser = argparse.ArgumentParser(
        description='Compile Decaf source code to MIPS assembly'
    )
    parser.add_argument(
        'input',
        help='Input Decaf source file (.dcaf)'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output MIPS assembly file (default: stdout)',
        default=None
    )
    
    args = parser.parse_args()
    
    try:
        # Read source file -> Lex -> Parse -> Semantic Analysis -> Symbol Table -> Code Gen
        with open(args.input, 'r') as f:
            source = f.read()
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        decaf_parser = Parser(tokens)
        program = decaf_parser.parse()
        
        analyzer = SemanticAnalyzer(program)
        analyzer.analyze()
        
        symtab = CompilerSymbolTable()
        populate_symbol_table(program, symtab)
        
        generator = MIPSGenerator(program, symtab)
        assembly = generator.generate()
        
        if args.output:
            with open(args.output, 'w') as f:
                f.write(assembly)
            print(f"Compilation successful: {args.output}", file=sys.stderr)
        else:
            print(assembly)
    
    except FileNotFoundError:
        print(f"Error: File '{args.input}' not found", file=sys.stderr)
        sys.exit(1)
    except SyntaxError as e:
        print(f"Syntax error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Compilation error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
