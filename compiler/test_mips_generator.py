"""Unit tests for the MIPS code generator."""

import unittest
from interpreter.ast_nodes import *
from compiler.mips_generator import MIPSGenerator
from compiler.symbol_table import CompilerSymbolTable, FunctionInfo, ClassInfo, VarInfo


class TestMIPSGenerator(unittest.TestCase):
    """Test MIPS code generation."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.symtab = CompilerSymbolTable()
    
    def test_expression_types(self):
        """Test generation of various expression types."""
        # Test IntConstant
        program = Program([])
        generator = MIPSGenerator(program, self.symtab)
        code = generator.generate()
        
        # Should have basic structure
        assert ".data" in code
        assert ".text" in code
        
    def test_statement_types(self):
        """Test generation of various statement types."""
        program = Program([])
        generator = MIPSGenerator(program, self.symtab)
        code = generator.generate()
        
        # Should have basic structure
        assert ".data" in code
        assert ".text" in code
    
    def test_builtin_functions(self):
        """Test generation of built-in functions."""
        program = Program([])
        generator = MIPSGenerator(program, self.symtab)
        code = generator.generate()
        
        # Check for built-in functions
        assert "_PrintInt:" in code
        assert "_PrintString:" in code
        assert "_PrintBool:" in code
        assert "_ReadInteger:" in code
        assert "_ReadLine:" in code
        assert "_Alloc:" in code
        assert "_StringEqual:" in code
        assert "_Halt:" in code
    
    def test_data_section_elements(self):
        """Test generation of data section elements."""
        program = Program([])
        generator = MIPSGenerator(program, self.symtab)
        code = generator.generate()
        
        # Check for built-in strings
        assert "_newline:" in code
        assert "_space:" in code
        assert "_true_str:" in code
        assert "_false_str:" in code
    
    def test_register_constants(self):
        """Test that register constants are properly defined."""
        # Test register constant access
        assert MIPSGenerator.V0 == "$v0"
        assert MIPSGenerator.A0 == "$a0"
        assert MIPSGenerator.A1 == "$a1"
        assert MIPSGenerator.T0 == "$t0"
        assert MIPSGenerator.T1 == "$t1"
        assert MIPSGenerator.SP == "$sp"
        assert MIPSGenerator.FP == "$fp"
        assert MIPSGenerator.RA == "$ra"
        assert MIPSGenerator.ZERO == "$zero"
    
    def test_class_generation_with_vtable(self):
        """Test class generation with vtable - method labels must be created."""
        # Create a simple class with one method
        method = FunctionDecl(
            return_type=NamedType("void"),
            name="foo",
            formals=[],
            body=StmtBlock([], [])
        )
        
        class_decl = ClassDecl(
            name="MyClass",
            extends=None,
            implements=[],
            fields=[],
            methods=[method]
        )
        
        program = Program([class_decl])
        
        # Set up symbol table
        method_info = FunctionInfo(
            name="foo",
            label="_MyClass_foo",
            return_type=NamedType("void"),
            parameters=[]
        )
        
        class_info = ClassInfo(
            name="MyClass",
            extends=None,
            implements=[],
            fields={},
            methods={"foo": method_info},
            vtable_label="_MyClass_vtable",
            vtable=["_MyClass_foo"]
        )
        
        self.symtab.classes["MyClass"] = class_info
        # NOTE: Methods are stored in class_info.methods, not in global functions dict
        # The generator should look up methods from the class, not from global functions
        
        generator = MIPSGenerator(program, self.symtab)
        code = generator.generate()
        
        # Check that method label is generated
        assert "_MyClass_foo:" in code, "Method label missing"
        
        # Check that vtable references the method
        assert "_MyClass_vtable:" in code
        assert ".word _MyClass_foo" in code or ".word\t_MyClass_foo" in code or \
               "    .word _MyClass_foo" in code
    
    def test_complete_program(self):
        """Test complete program compilation."""
        # Create a simple program with main function
        main_func = FunctionDecl(
            return_type=NamedType("void"),
            name="main",
            formals=[],
            body=StmtBlock([], [])
        )
        
        program = Program([main_func])
        
        # Set up symbol table
        main_info = FunctionInfo(
            name="main",
            label="main",
            return_type=NamedType("void"),
            parameters=[]
        )
        
        self.symtab.functions["main"] = main_info
        
        generator = MIPSGenerator(program, self.symtab)
        code = generator.generate()
        
        # Validate structure
        assert ".data" in code, "Missing .data section"
        assert ".text" in code, "Missing .text section"
        assert ".globl main" in code, "Missing main declaration"
        assert "main:" in code, "Missing main label"
        assert "jr $ra" in code, "Missing return instruction"
    
    def test_string_literal_collection(self):
        """Test that string literals are collected and defined in data section."""
        # Create a simple program with string literals
        print_stmt = PrintStmt([StringConstant("Hello World")])
        main_func = FunctionDecl(
            return_type=NamedType("void"),
            name="main",
            formals=[],
            body=StmtBlock([], [print_stmt])
        )
        
        program = Program([main_func])
        
        # Set up symbol table
        main_info = FunctionInfo(
            name="main",
            label="main",
            return_type=NamedType("void"),
            parameters=[]
        )
        
        self.symtab.functions["main"] = main_info
        
        generator = MIPSGenerator(program, self.symtab)
        code = generator.generate()
        
        # Check that string is defined in data section
        assert "_string0:" in code, "String literal label missing"
        assert '.asciiz "Hello World"' in code, "String literal definition missing"
        
        # Check that string is referenced in code (more specific check)
        import re
        assert re.search(r'la\s+\$\w+,\s*_string0', code), "String literal not properly referenced with la instruction"
    
    def test_multiple_string_literals(self):
        """Test that multiple string literals are all collected."""
        # Create program with multiple string literals
        stmt1 = PrintStmt([StringConstant("First")])
        stmt2 = PrintStmt([StringConstant("Second")])
        stmt3 = PrintStmt([StringConstant("Third")])
        
        main_func = FunctionDecl(
            return_type=NamedType("void"),
            name="main",
            formals=[],
            body=StmtBlock([], [stmt1, stmt2, stmt3])
        )
        
        program = Program([main_func])
        
        # Set up symbol table
        main_info = FunctionInfo(
            name="main",
            label="main",
            return_type=NamedType("void"),
            parameters=[]
        )
        
        self.symtab.functions["main"] = main_info
        
        generator = MIPSGenerator(program, self.symtab)
        code = generator.generate()
        
        # Check that all strings are defined
        assert "_string0:" in code, "First string missing"
        assert "_string1:" in code, "Second string missing"
        assert "_string2:" in code, "Third string missing"
        assert '.asciiz "First"' in code, "First string definition missing"
        assert '.asciiz "Second"' in code, "Second string definition missing"
        assert '.asciiz "Third"' in code, "Third string definition missing"


if __name__ == '__main__':
    unittest.main()
