"""MIPS assembly code generator for the Decaf programming language.

This module generates MIPS assembly code from the Decaf AST that can be
executed in SPIM or MARS simulators. It handles:
- Function calls with MIPS calling conventions
- Object-oriented features (classes, inheritance, vtables)
- Arrays and dynamic memory allocation
- Control flow (if, while, for, break)
- Expressions (arithmetic, logical, comparisons)
- Built-in functions (Print, ReadInteger, ReadLine)
"""

from typing import List, Dict, Optional, Set
from interpreter.ast_nodes import *
from compiler.symbol_table import CompilerSymbolTable, VarInfo, FunctionInfo, ClassInfo


class MIPSGenerator:
    """Generates MIPS assembly code from Decaf AST."""
    
    # MIPS registers
    ZERO = "$zero"  # Always 0
    V0 = "$v0"      # Return value
    V1 = "$v1"      # Return value 2
    A0 = "$a0"      # Argument 1
    A1 = "$a1"      # Argument 2
    A2 = "$a2"      # Argument 3
    A3 = "$a3"      # Argument 4
    T0 = "$t0"      # Temporary
    T1 = "$t1"      # Temporary
    T2 = "$t2"      # Temporary
    T3 = "$t3"      # Temporary
    T4 = "$t4"      # Temporary
    T5 = "$t5"      # Temporary
    T6 = "$t6"      # Temporary
    T7 = "$t7"      # Temporary
    S0 = "$s0"      # Saved
    S1 = "$s1"      # Saved
    S2 = "$s2"      # Saved
    S3 = "$s3"      # Saved
    S4 = "$s4"      # Saved
    S5 = "$s5"      # Saved
    S6 = "$s6"      # Saved
    S7 = "$s7"      # Saved
    T8 = "$t8"      # Temporary
    T9 = "$t9"      # Temporary
    SP = "$sp"      # Stack pointer
    FP = "$fp"      # Frame pointer
    RA = "$ra"      # Return address
    
    def __init__(self, program: Program, symbol_table: CompilerSymbolTable):
        """Initialize the MIPS code generator.
        
        Args:
            program: The Decaf program AST
            symbol_table: The compiler symbol table with type and layout info
        """
        self.program = program
        self.symtab = symbol_table
        self.code: List[str] = []
        self.data: List[str] = []
        
        # Code generation state
        self.label_counter = 0
        self.current_function: Optional[FunctionInfo] = None
        self.current_class: Optional[ClassInfo] = None
        self.stack_offset = 0  # Current offset from $fp
        self.temp_regs = [self.T0, self.T1, self.T2, self.T3, self.T4, 
                         self.T5, self.T6, self.T7, self.T8, self.T9]
        self.reg_stack: List[str] = []
        
        # Break statement support
        self.break_labels: List[str] = []
        
    def generate(self) -> str:
        """Generate complete MIPS assembly program.
        
        Returns:
            String containing the complete MIPS assembly program
        """
        # First pass: collect all string literals from the AST
        self.collect_strings(self.program)
        self.generate_data_section()
        self.generate_text_section()
        
        # Combine sections
        result = []
        result.append("# Generated MIPS assembly for Decaf program")
        result.append("")
        result.append(".data")
        result.extend(self.data)
        result.append("")
        result.append(".text")
        result.extend(self.code)
        
        return "\n".join(result)
    
    def collect_strings(self, node):
        """Traverse the AST to collect all string literals.
        
        Args:
            node: The AST node to traverse
        """
        if node is None:
            return
        
        # Handle StringConstant nodes
        if isinstance(node, StringConstant):
            self.symtab.add_string_literal(node.value)
        
        # Handle lists
        elif isinstance(node, list):
            for item in node:
                self.collect_strings(item)
        
        # Recursively traverse AST node attributes
        elif isinstance(node, ASTNode):
            for attr_value in node.__dict__.values():
                if attr_value is not None and not isinstance(attr_value, (str, int, float, bool)):
                    self.collect_strings(attr_value)
    
    def generate_data_section(self):
        """Generate the .data section with globals, strings, and vtables."""
        self.data.append("# Built-in strings")
        self.data.append("_newline:    .asciiz \"\\n\"")
        self.data.append("_space:      .asciiz \" \"")
        self.data.append("_true_str:   .asciiz \"true\"")
        self.data.append("_false_str:  .asciiz \"false\"")
        self.data.append("")
        
        if self.symtab.strings:
            self.data.append("# String literals")
            # Reverse lookup: label -> string
            label_to_string = {label: string for string, label in self.symtab.strings.items()}
            for i in range(self.symtab.string_counter):
                label = f"_string{i}"
                if label in label_to_string:
                    string_value = label_to_string[label]
                    # Escape special characters
                    escaped = string_value.replace("\\", "\\\\").replace("\"", "\\\"")
                    escaped = escaped.replace("\n", "\\n").replace("\t", "\\t")
                    self.data.append(f"{label}: .asciiz \"{escaped}\"")
            self.data.append("")
        
        if self.symtab.globals:
            self.data.append("# Global variables")
            for name, var_info in self.symtab.globals.items():
                self.data.append(f"_global_{name}: .word 0")
            self.data.append("")
        
        if self.symtab.classes:
            self.data.append("# Virtual tables")
            for class_name, class_info in self.symtab.classes.items():
                if class_info.vtable:
                    self.data.append(f"{class_info.vtable_label}:")
                    for method_label in class_info.vtable:
                        self.data.append(f"    .word {method_label}")
            self.data.append("")
    
    def generate_text_section(self):
        """Generate the .text section with all functions and methods."""
        # Declare main as global entry point (SPIM expects this)
        self.code.append("# Program entry point")
        self.code.append(".globl main")
        self.code.append("")
        
        self.generate_builtin_functions()
        
        # Generate user-defined functions and methods
        for decl in self.program.declarations:
            if isinstance(decl, FunctionDecl):
                self.generate_function(decl)
            elif isinstance(decl, ClassDecl):
                self.generate_class(decl)
    
    def generate_builtin_functions(self):
        """Generate built-in runtime functions."""
        # _PrintInt: Print an integer
        self.code.append("# Built-in: Print integer")
        self.code.append("_PrintInt:")
        self.code.append("    li $v0, 1")
        self.code.append("    syscall")
        self.code.append("    jr $ra")
        self.code.append("")
        
        # _PrintString: Print a string
        self.code.append("# Built-in: Print string")
        self.code.append("_PrintString:")
        self.code.append("    li $v0, 4")
        self.code.append("    syscall")
        self.code.append("    jr $ra")
        self.code.append("")
        
        # _PrintBool: Print a boolean
        self.code.append("# Built-in: Print boolean")
        self.code.append("_PrintBool:")
        self.code.append("    beq $a0, $zero, _print_false")
        self.code.append("    la $a0, _true_str")
        self.code.append("    li $v0, 4")
        self.code.append("    syscall")
        self.code.append("    jr $ra")
        self.code.append("_print_false:")
        self.code.append("    la $a0, _false_str")
        self.code.append("    li $v0, 4")
        self.code.append("    syscall")
        self.code.append("    jr $ra")
        self.code.append("")
        
        # _ReadInteger: Read an integer
        self.code.append("# Built-in: Read integer")
        self.code.append("_ReadInteger:")
        self.code.append("    li $v0, 5")
        self.code.append("    syscall")
        self.code.append("    jr $ra")
        self.code.append("")
        
        # _ReadLine: Read a line of text
        self.code.append("# Built-in: Read line")
        self.code.append("_ReadLine:")
        self.code.append("    # Allocate 256 bytes for string")
        self.code.append("    li $a0, 256")
        self.code.append("    li $v0, 9")
        self.code.append("    syscall")
        self.code.append("    move $a0, $v0")
        self.code.append("    li $a1, 256")
        self.code.append("    li $v0, 8")
        self.code.append("    syscall")
        self.code.append("    move $v0, $a0")
        self.code.append("    jr $ra")
        self.code.append("")
        
        # _Alloc: Allocate heap memory
        self.code.append("# Built-in: Allocate memory")
        self.code.append("_Alloc:")
        self.code.append("    li $v0, 9")
        self.code.append("    syscall")
        self.code.append("    jr $ra")
        self.code.append("")
        
        # _StringEqual: Compare two strings
        self.code.append("# Built-in: String comparison")
        self.code.append("_StringEqual:")
        self.code.append("    move $t0, $a0")
        self.code.append("    move $t1, $a1")
        self.code.append("_strcmp_loop:")
        self.code.append("    lb $t2, 0($t0)")
        self.code.append("    lb $t3, 0($t1)")
        self.code.append("    bne $t2, $t3, _strcmp_false")
        self.code.append("    beq $t2, $zero, _strcmp_true")
        self.code.append("    addi $t0, $t0, 1")
        self.code.append("    addi $t1, $t1, 1")
        self.code.append("    j _strcmp_loop")
        self.code.append("_strcmp_true:")
        self.code.append("    li $v0, 1")
        self.code.append("    jr $ra")
        self.code.append("_strcmp_false:")
        self.code.append("    li $v0, 0")
        self.code.append("    jr $ra")
        self.code.append("")
        
        # _Halt: Halt program
        self.code.append("# Built-in: Halt program")
        self.code.append("_Halt:")
        self.code.append("    li $v0, 10")
        self.code.append("    syscall")
        self.code.append("")
    
    def collect_local_vars(self, stmt: Stmt, local_vars: List[VarInfo]):
        """Recursively collect all local variable declarations from a statement tree.
        
        Args:
            stmt: The statement to process
            local_vars: List to append VarInfo objects to
        """
        if isinstance(stmt, StmtBlock):
            # Add all variable declarations from this block
            if hasattr(stmt, 'var_decls'):
                for var_decl in stmt.var_decls:
                    # Check if variable already exists (avoid duplicates)
                    if not any(v.name == var_decl.name for v in local_vars):
                        local_var = VarInfo(
                            name=var_decl.name,
                            type=var_decl.type,
                            scope='local',
                            offset=0  # Will be set in prologue
                        )
                        local_vars.append(local_var)
            
            # Recursively process nested statements
            if hasattr(stmt, 'stmts'):
                for sub_stmt in stmt.stmts:
                    self.collect_local_vars(sub_stmt, local_vars)
        
        elif isinstance(stmt, IfStmt):
            self.collect_local_vars(stmt.then_stmt, local_vars)
            if stmt.else_stmt:
                self.collect_local_vars(stmt.else_stmt, local_vars)
        
        elif isinstance(stmt, WhileStmt):
            self.collect_local_vars(stmt.body, local_vars)
        
        elif isinstance(stmt, ForStmt):
            self.collect_local_vars(stmt.body, local_vars)
    
    def generate_function(self, func: FunctionDecl, class_name: Optional[str] = None):
        """Generate code for a function or method.
        
        Args:
            func: The function declaration
            class_name: The class name if this is a method
        """
        # Get function info from symbol table
        # For methods, look in the class's methods dict
        if class_name:
            class_info = self.symtab.classes.get(class_name)
            if class_info:
                func_info = class_info.methods.get(func.name)
            else:
                func_info = None
        else:
            func_info = self.symtab.functions.get(func.name)
        
        if not func_info:
            return
        
        # Set current function in both generator and symbol table
        self.current_function = func_info
        self.symtab.current_function = func_info
        self.stack_offset = 0
        
        # Collect all local variables from function body (including nested blocks)
        if func.body:
            # Initialize local_vars if not already set
            if not func_info.local_vars:
                func_info.local_vars = []
            
            # Only populate if empty (don't overwrite existing)
            if not func_info.local_vars:
                self.collect_local_vars(func.body, func_info.local_vars)
        
        # Function label
        label = func_info.label
        self.code.append(f"# Function: {func.name}")
        self.code.append(f"{label}:")
        
        # Function prologue
        self.generate_prologue(func_info)
        
        # Generate function body
        if func.body:
            self.generate_stmt(func.body)
        
        # Function epilogue (if no explicit return)
        epilogue_label = self.new_label("func_epilogue")
        self.code.append(f"{epilogue_label}:")
        self.generate_epilogue(func_info)
        
        self.code.append("")
        self.current_function = None
        self.symtab.current_function = None
    
    def generate_prologue(self, func_info: FunctionInfo):
        """Generate function prologue.
        
        Saves $ra, $fp, and any saved registers.
        Sets up new frame pointer.
        Allocates space for local variables and saved parameters.
        """
        # Calculate stack frame size
        # We need space for: $ra, $fp, first 4 params (saved from regs), locals
        num_params_to_save = min(len(func_info.parameters), 4)
        saved_params_size = num_params_to_save * 4
        local_size = len(func_info.local_vars) * 4
        saved_regs_size = 8  # $ra and $fp
        frame_size = saved_regs_size + saved_params_size + local_size
        
        # Align to 8 bytes
        if frame_size % 8 != 0:
            frame_size += 4
        
        func_info.stack_frame_size = frame_size
        
        # Save $ra and $fp
        self.code.append("    # Prologue")
        self.code.append(f"    subu $sp, $sp, {frame_size}")
        self.code.append(f"    sw $ra, {frame_size - 4}($sp)")
        self.code.append(f"    sw $fp, {frame_size - 8}($sp)")
        self.code.append(f"    addu $fp, $sp, {frame_size}")
        
        # Save first 4 parameters from registers to stack (below $fp)
        # Stack layout from $fp downward:
        #   $fp + 0: (points to location where old $fp is saved, at $sp + frame_size - 8)
        #   $fp - 4: <reserved/padding>
        #   $fp - 8: <reserved/padding>  
        #   $fp - 12: first parameter (saved from $a0)
        #   $fp - 16: second parameter (saved from $a1)
        #   etc.
        offset = -12  # First parameter slot
        param_regs = [self.A0, self.A1, self.A2, self.A3]
        for i, param in enumerate(func_info.parameters[:4]):
            param.offset = offset
            self.code.append(f"    sw {param_regs[i]}, {offset}($fp)")
            offset -= 4
        
        # Additional parameters (5+) are already on stack above $fp
        for i, param in enumerate(func_info.parameters[4:]):
            param.offset = 4 + (i * 4)  # Start at 4($fp), 8($fp), etc.
        
        # Assign offsets to local variables (below parameters)
        for local_var in func_info.local_vars:
            local_var.offset = offset
            offset -= 4
    
    def generate_epilogue(self, func_info: FunctionInfo):
        """Generate function epilogue.
        
        Restores $ra, $fp, and deallocates stack frame.
        """
        frame_size = func_info.stack_frame_size
        
        self.code.append("    # Epilogue")
        self.code.append(f"    lw $ra, {frame_size - 4}($sp)")
        self.code.append(f"    lw $fp, {frame_size - 8}($sp)")
        self.code.append(f"    addu $sp, $sp, {frame_size}")
        
        # For main function, exit program explicitly
        if func_info.name == "main":
            self.code.append("    li $v0, 10")
            self.code.append("    syscall")
        else:
            self.code.append("    jr $ra")
    
    def generate_class(self, cls: ClassDecl):
        """Generate code for a class (methods only, vtable in data section).
        
        Args:
            cls: The class declaration
        """
        class_info = self.symtab.classes.get(cls.name)
        if not class_info:
            return
        
        # Set current class in both generator and symbol table
        self.current_class = class_info
        self.symtab.current_class = class_info
        
        # Generate all methods
        for method in cls.methods:
            self.generate_function(method, cls.name)
        
        self.current_class = None
        self.symtab.current_class = None
    
    def generate_stmt(self, stmt: Stmt):
        """Generate code for a statement."""
        if isinstance(stmt, StmtBlock):
            self.generate_stmt_block(stmt)
        elif isinstance(stmt, IfStmt):
            self.generate_if_stmt(stmt)
        elif isinstance(stmt, WhileStmt):
            self.generate_while_stmt(stmt)
        elif isinstance(stmt, ForStmt):
            self.generate_for_stmt(stmt)
        elif isinstance(stmt, BreakStmt):
            self.generate_break_stmt(stmt)
        elif isinstance(stmt, ReturnStmt):
            self.generate_return_stmt(stmt)
        elif isinstance(stmt, PrintStmt):
            self.generate_print_stmt(stmt)
        elif isinstance(stmt, ExprStmt):
            self.generate_expr(stmt.expr, self.T0)
    
    def generate_stmt_block(self, block: StmtBlock):
        """Generate code for a statement block."""
        # Local variables are already allocated in the function prologue
        # Just generate code for statements
        for stmt in block.stmts:
            self.generate_stmt(stmt)
    
    def generate_if_stmt(self, stmt: IfStmt):
        """Generate code for an if statement."""
        else_label = self.new_label("else")
        end_label = self.new_label("endif")
        
        # Evaluate condition
        self.generate_expr(stmt.test, self.T0)
        
        # Branch if false
        if stmt.else_stmt:
            self.code.append(f"    beq {self.T0}, {self.ZERO}, {else_label}")
        else:
            self.code.append(f"    beq {self.T0}, {self.ZERO}, {end_label}")
        
        # Then branch
        self.generate_stmt(stmt.then_stmt)
        
        if stmt.else_stmt:
            self.code.append(f"    j {end_label}")
            self.code.append(f"{else_label}:")
            self.generate_stmt(stmt.else_stmt)
        
        self.code.append(f"{end_label}:")
    
    def generate_while_stmt(self, stmt: WhileStmt):
        """Generate code for a while loop."""
        test_label = self.new_label("while_test")
        body_label = self.new_label("while_body")
        end_label = self.new_label("while_end")
        
        # Track break label
        self.break_labels.append(end_label)
        
        # Test condition
        self.code.append(f"{test_label}:")
        self.generate_expr(stmt.test, self.T0)
        self.code.append(f"    beq {self.T0}, {self.ZERO}, {end_label}")
        
        # Body
        self.code.append(f"{body_label}:")
        self.generate_stmt(stmt.body)
        self.code.append(f"    j {test_label}")
        
        self.code.append(f"{end_label}:")
        
        # Pop break label
        self.break_labels.pop()
    
    def generate_for_stmt(self, stmt: ForStmt):
        """Generate code for a for loop."""
        test_label = self.new_label("for_test")
        body_label = self.new_label("for_body")
        update_label = self.new_label("for_update")
        end_label = self.new_label("for_end")
        
        # Track break label
        self.break_labels.append(end_label)
        
        # Initialization
        if stmt.init:
            self.generate_expr(stmt.init, self.T0)
        
        # Test condition
        self.code.append(f"{test_label}:")
        if stmt.test:
            self.generate_expr(stmt.test, self.T0)
            self.code.append(f"    beq {self.T0}, {self.ZERO}, {end_label}")
        
        # Body
        self.code.append(f"{body_label}:")
        self.generate_stmt(stmt.body)
        
        # Update
        self.code.append(f"{update_label}:")
        if stmt.update:
            self.generate_expr(stmt.update, self.T0)
        
        self.code.append(f"    j {test_label}")
        self.code.append(f"{end_label}:")
        
        # Pop break label
        self.break_labels.pop()
    
    def generate_break_stmt(self, stmt: BreakStmt):
        """Generate code for a break statement."""
        if self.break_labels:
            self.code.append(f"    j {self.break_labels[-1]}")
    
    def generate_return_stmt(self, stmt: ReturnStmt):
        """Generate code for a return statement."""
        if stmt.expr:
            # Evaluate return value into $v0
            self.generate_expr(stmt.expr, self.V0)
        
        # Jump to epilogue
        self.generate_epilogue(self.current_function)
    
    def generate_print_stmt(self, stmt: PrintStmt):
        """Generate code for a Print statement."""
        for expr in stmt.exprs:
            # Determine type and call appropriate print function
            self.generate_expr(expr, self.A0)
            
            # Determine expression type
            expr_type = self.get_expression_type(expr)
            
            if expr_type == 'int':
                self.code.append("    jal _PrintInt")
            elif expr_type == 'bool':
                self.code.append("    jal _PrintBool")
            elif expr_type == 'string':
                self.code.append("    jal _PrintString")
            elif expr_type == 'double':
                self.code.append("    jal _PrintDouble")
            else:
                # Default to integer for objects/unknown types
                self.code.append("    jal _PrintInt")
        
        # Print newline
        self.code.append("    la $a0, _newline")
        self.code.append("    jal _PrintString")
    
    def generate_expr(self, expr: Expr, dest_reg: str) -> str:
        """Generate code for an expression.
        
        Args:
            expr: The expression to generate
            dest_reg: The destination register for the result
            
        Returns:
            The register containing the result (usually dest_reg)
        """
        if isinstance(expr, IntConstant):
            self.code.append(f"    li {dest_reg}, {expr.value}")
        elif isinstance(expr, DoubleConstant):
            # For simplicity, treat as integer
            self.code.append(f"    li {dest_reg}, {int(expr.value)}")
        elif isinstance(expr, BoolConstant):
            value = 1 if expr.value else 0
            self.code.append(f"    li {dest_reg}, {value}")
        elif isinstance(expr, StringConstant):
            label = self.symtab.add_string_literal(expr.value)
            self.code.append(f"    la {dest_reg}, {label}")
        elif isinstance(expr, NullConstant):
            self.code.append(f"    li {dest_reg}, 0")
        elif isinstance(expr, VarExpr):
            self.generate_var_load(expr, dest_reg)
        elif isinstance(expr, ThisExpr):
            # 'this' is always the first parameter (in $a0 or 4($fp))
            if self.current_function and self.current_function.parameters:
                param = self.current_function.parameters[0]
                self.code.append(f"    lw {dest_reg}, {param.offset}($fp)")
        elif isinstance(expr, AssignExpr):
            return self.generate_assign_expr(expr, dest_reg)
        elif isinstance(expr, BinaryExpr):
            return self.generate_binary_expr(expr, dest_reg)
        elif isinstance(expr, UnaryExpr):
            return self.generate_unary_expr(expr, dest_reg)
        elif isinstance(expr, CallExpr):
            return self.generate_call_expr(expr, dest_reg)
        elif isinstance(expr, NewExpr):
            return self.generate_new_expr(expr, dest_reg)
        elif isinstance(expr, NewArrayExpr):
            return self.generate_new_array_expr(expr, dest_reg)
        elif isinstance(expr, ArrayAccessExpr):
            return self.generate_array_access(expr, dest_reg)
        elif isinstance(expr, FieldAccessExpr):
            return self.generate_field_access(expr, dest_reg)
        elif isinstance(expr, ReadIntegerExpr):
            self.code.append("    jal _ReadInteger")
            if dest_reg != self.V0:
                self.code.append(f"    move {dest_reg}, {self.V0}")
        elif isinstance(expr, ReadLineExpr):
            self.code.append("    jal _ReadLine")
            if dest_reg != self.V0:
                self.code.append(f"    move {dest_reg}, {self.V0}")
        
        return dest_reg
    
    def generate_var_load(self, expr: VarExpr, dest_reg: str):
        """Load a variable into a register."""
        var_info = self.symtab.lookup_var(expr.name)
        if not var_info:
            # Unknown variable, load 0
            self.code.append(f"    li {dest_reg}, 0")
            return
        
        if var_info.scope == 'global':
            # Load global variable: la + lw
            self.code.append(f"    la {self.T9}, _global_{expr.name}")
            self.code.append(f"    lw {dest_reg}, 0({self.T9})")
        elif var_info.scope == 'parameter' or var_info.scope == 'local':
            self.code.append(f"    lw {dest_reg}, {var_info.offset}($fp)")
        elif var_info.scope == 'field':
            # Load from object (this)
            if self.current_function and self.current_function.parameters:
                this_param = self.current_function.parameters[0]
                self.code.append(f"    lw {self.T9}, {this_param.offset}($fp)")
                self.code.append(f"    lw {dest_reg}, {var_info.offset}({self.T9})")
    
    def generate_assign_expr(self, expr: AssignExpr, dest_reg: str) -> str:
        """Generate code for assignment expression."""
        # Store to lvalue
        if isinstance(expr.lvalue, VarExpr):
            # Evaluate rvalue
            self.generate_expr(expr.rvalue, self.T0)
            
            var_info = self.symtab.lookup_var(expr.lvalue.name)
            if var_info:
                if var_info.scope == 'global':
                    # Store global variable: la + sw
                    self.code.append(f"    la {self.T9}, _global_{expr.lvalue.name}")
                    self.code.append(f"    sw {self.T0}, 0({self.T9})")
                elif var_info.scope == 'parameter' or var_info.scope == 'local':
                    self.code.append(f"    sw {self.T0}, {var_info.offset}($fp)")
                elif var_info.scope == 'field':
                    # Store to object field
                    if self.current_function and self.current_function.parameters:
                        this_param = self.current_function.parameters[0]
                        self.code.append(f"    lw {self.T9}, {this_param.offset}($fp)")
                        self.code.append(f"    sw {self.T0}, {var_info.offset}({self.T9})")
        
        elif isinstance(expr.lvalue, ArrayAccessExpr):
            # Array assignment: arr[idx] = value
            # Handle both single and multi-dimensional arrays
            # IMPORTANT: Evaluate array and index BEFORE rvalue to avoid register conflicts
            
            if isinstance(expr.lvalue.array, ArrayAccessExpr):
                # Multi-dimensional: mat[i][j] = value
                # First get mat[i] which returns a pointer to inner array
                self.generate_expr(expr.lvalue.array, self.T1)  # Inner array pointer
                self.generate_expr(expr.lvalue.index, self.T2)  # Index j
            else:
                # Single-dimensional: arr[i] = value
                self.generate_expr(expr.lvalue.array, self.T1)  # Array base
                self.generate_expr(expr.lvalue.index, self.T2)  # Index
            
            # Save T1 and T2 to stack before evaluating rvalue
            self.code.append("    subu $sp, $sp, 8")
            self.code.append(f"    sw {self.T1}, 0($sp)")
            self.code.append(f"    sw {self.T2}, 4($sp)")
            
            # Now evaluate rvalue
            self.generate_expr(expr.rvalue, self.T0)
            
            # Restore T1 and T2
            self.code.append(f"    lw {self.T2}, 4($sp)")
            self.code.append(f"    lw {self.T1}, 0($sp)")
            self.code.append("    addu $sp, $sp, 8")
            
            # Calculate address: base + 4 + index * 4
            self.code.append(f"    sll {self.T2}, {self.T2}, 2")  # index * 4
            self.code.append(f"    add {self.T1}, {self.T1}, {self.T2}")
            self.code.append(f"    sw {self.T0}, 4({self.T1})")  # +4 for array length
        
        elif isinstance(expr.lvalue, FieldAccessExpr):
            # Field assignment: obj.field = value
            self.generate_expr(expr.lvalue.base, self.T1)  # Object base
            
            # Get field offset
            if self.current_class:
                field_offset = self.current_class.field_offsets.get(expr.lvalue.field_name, 0)
                self.code.append(f"    sw {self.T0}, {field_offset}({self.T1})")
        
        # Assignment expression returns the assigned value
        if dest_reg != self.T0:
            self.code.append(f"    move {dest_reg}, {self.T0}")
        
        return dest_reg
    
    def generate_binary_expr(self, expr: BinaryExpr, dest_reg: str) -> str:
        """Generate code for binary expression."""
        # Evaluate left operand
        self.generate_expr(expr.left, self.T0)
        
        # Save left operand
        self.code.append("    subu $sp, $sp, 4")
        self.code.append(f"    sw {self.T0}, 0($sp)")
        
        # Evaluate right operand
        self.generate_expr(expr.right, self.T1)
        
        # Restore left operand
        self.code.append(f"    lw {self.T0}, 0($sp)")
        self.code.append("    addu $sp, $sp, 4")
        
        # Perform operation
        if expr.op == '+':
            self.code.append(f"    add {dest_reg}, {self.T0}, {self.T1}")
        elif expr.op == '-':
            self.code.append(f"    sub {dest_reg}, {self.T0}, {self.T1}")
        elif expr.op == '*':
            self.code.append(f"    mul {dest_reg}, {self.T0}, {self.T1}")
        elif expr.op == '/':
            self.code.append(f"    div {self.T0}, {self.T1}")
            self.code.append(f"    mflo {dest_reg}")
        elif expr.op == '%':
            self.code.append(f"    div {self.T0}, {self.T1}")
            self.code.append(f"    mfhi {dest_reg}")
        elif expr.op == '<':
            self.code.append(f"    slt {dest_reg}, {self.T0}, {self.T1}")
        elif expr.op == '<=':
            self.code.append(f"    slt {dest_reg}, {self.T1}, {self.T0}")
            self.code.append(f"    xori {dest_reg}, {dest_reg}, 1")
        elif expr.op == '>':
            self.code.append(f"    slt {dest_reg}, {self.T1}, {self.T0}")
        elif expr.op == '>=':
            self.code.append(f"    slt {dest_reg}, {self.T0}, {self.T1}")
            self.code.append(f"    xori {dest_reg}, {dest_reg}, 1")
        elif expr.op == '==':
            self.code.append(f"    seq {dest_reg}, {self.T0}, {self.T1}")
        elif expr.op == '!=':
            self.code.append(f"    sne {dest_reg}, {self.T0}, {self.T1}")
        elif expr.op == '&&':
            # Logical AND
            label = self.new_label("and")
            self.code.append(f"    beq {self.T0}, {self.ZERO}, {label}")
            self.code.append(f"    beq {self.T1}, {self.ZERO}, {label}")
            self.code.append(f"    li {dest_reg}, 1")
            self.code.append(f"    j {label}_end")
            self.code.append(f"{label}:")
            self.code.append(f"    li {dest_reg}, 0")
            self.code.append(f"{label}_end:")
        elif expr.op == '||':
            # Logical OR
            label = self.new_label("or")
            self.code.append(f"    bne {self.T0}, {self.ZERO}, {label}_true")
            self.code.append(f"    bne {self.T1}, {self.ZERO}, {label}_true")
            self.code.append(f"    li {dest_reg}, 0")
            self.code.append(f"    j {label}_end")
            self.code.append(f"{label}_true:")
            self.code.append(f"    li {dest_reg}, 1")
            self.code.append(f"{label}_end:")
        
        return dest_reg
    
    def generate_unary_expr(self, expr: UnaryExpr, dest_reg: str) -> str:
        """Generate code for unary expression."""
        self.generate_expr(expr.operand, self.T0)
        
        if expr.op == '-':
            self.code.append(f"    neg {dest_reg}, {self.T0}")
        elif expr.op == '!':
            self.code.append(f"    seq {dest_reg}, {self.T0}, {self.ZERO}")
        
        return dest_reg
    
    def generate_call_expr(self, expr: CallExpr, dest_reg: str) -> str:
        """Generate code for function/method call."""
        # Special case: array.length()
        if expr.base and expr.fn_name == "length" and len(expr.actuals) == 0:
            # This is array.length() - just load the length from the array header
            self.generate_expr(expr.base, self.T0)  # Array base
            self.code.append(f"    lw {dest_reg}, 0({self.T0})")  # Length is at offset 0
            return dest_reg
        
        # Evaluate arguments and push to stack (right to left for stack)
        num_args = len(expr.actuals)
        
        # Save arguments to stack
        for i in range(num_args - 1, -1, -1):
            self.generate_expr(expr.actuals[i], self.T0)
            self.code.append("    subu $sp, $sp, 4")
            self.code.append(f"    sw {self.T0}, 0($sp)")
        
        # Pop first 4 arguments into $a0-$a3
        for i in range(min(4, num_args)):
            arg_reg = [self.A0, self.A1, self.A2, self.A3][i]
            self.code.append(f"    lw {arg_reg}, 0($sp)")
            self.code.append("    addu $sp, $sp, 4")
        
        # Determine function label
        if expr.base:
            # Method call
            self.generate_expr(expr.base, self.T0)  # Object
            
            # Load vtable
            self.code.append(f"    lw {self.T1}, 0({self.T0})")  # vtable pointer
            
            # Find method index in vtable
            # This requires type information; simplified here
            method_idx = 0  # Placeholder
            self.code.append(f"    lw {self.T2}, {method_idx * 4}({self.T1})")
            
            # Pass object as first argument (this)
            self.code.append(f"    move {self.A0}, {self.T0}")
            
            # Call through vtable
            self.code.append(f"    jalr {self.T2}")
        else:
            # Regular function call
            func_label = f"_{expr.fn_name}"
            self.code.append(f"    jal {func_label}")
        
        # Clean up remaining arguments from stack
        if num_args > 4:
            extra_args = (num_args - 4) * 4
            self.code.append(f"    addu $sp, $sp, {extra_args}")
        
        # Move result to destination register
        if dest_reg != self.V0:
            self.code.append(f"    move {dest_reg}, {self.V0}")
        
        return dest_reg
    
    def generate_new_expr(self, expr: NewExpr, dest_reg: str) -> str:
        """Generate code for object allocation (new ClassName)."""
        class_info = self.symtab.classes.get(expr.class_name)
        if not class_info:
            self.code.append(f"    li {dest_reg}, 0")
            return dest_reg
        
        # Allocate memory for object
        self.code.append(f"    li {self.A0}, {class_info.object_size}")
        self.code.append("    jal _Alloc")
        
        # Initialize vtable pointer
        self.code.append(f"    la {self.T0}, {class_info.vtable_label}")
        self.code.append(f"    sw {self.T0}, 0({self.V0})")
        
        # Initialize fields to 0
        for offset in range(4, class_info.object_size, 4):
            self.code.append(f"    sw {self.ZERO}, {offset}({self.V0})")
        
        # Move result to destination
        if dest_reg != self.V0:
            self.code.append(f"    move {dest_reg}, {self.V0}")
        
        return dest_reg
    
    def generate_new_array_expr(self, expr: NewArrayExpr, dest_reg: str) -> str:
        """Generate code for array allocation (new type[size])."""
        # Evaluate size
        self.generate_expr(expr.size, self.T0)
        
        # Calculate total size: 4 + size * 4 (4 bytes for length)
        self.code.append(f"    sll {self.T1}, {self.T0}, 2")  # size * 4
        self.code.append(f"    addi {self.A0}, {self.T1}, 4")  # +4 for length
        
        # Allocate memory
        self.code.append(f"    sw {self.T0}, -4($sp)")  # Save size
        self.code.append("    jal _Alloc")
        self.code.append(f"    lw {self.T0}, -4($sp)")  # Restore size
        
        # Store array length at offset 0
        self.code.append(f"    sw {self.T0}, 0({self.V0})")
        
        # Initialize array elements to 0
        # Skip for efficiency; can add if needed
        
        # Move result to destination
        if dest_reg != self.V0:
            self.code.append(f"    move {dest_reg}, {self.V0}")
        
        return dest_reg
    
    def generate_array_access(self, expr: ArrayAccessExpr, dest_reg: str) -> str:
        """Generate code for array access (arr[idx])."""
        # Check if this is a multi-dimensional array access
        # If expr.array is also an ArrayAccessExpr, this is multi-dimensional
        
        if isinstance(expr.array, ArrayAccessExpr):
            # Multi-dimensional: mat[i][j]
            # First get mat[i] which returns a pointer to inner array
            # Use T3 for inner array pointer to avoid conflicts
            self.generate_expr(expr.array, self.T3)  # This returns pointer to inner array
            
            # Now access inner_array[j]
            self.generate_expr(expr.index, self.T4)  # Index j
            
            # Calculate address: base + 4 + index * 4
            self.code.append(f"    sll {self.T4}, {self.T4}, 2")  # index * 4
            self.code.append(f"    add {self.T3}, {self.T3}, {self.T4}")
            self.code.append(f"    lw {dest_reg}, 4({self.T3})")  # +4 for array length
        else:
            # Single-dimensional array access
            # Evaluate array base
            self.generate_expr(expr.array, self.T0)
            
            # Evaluate index
            self.generate_expr(expr.index, self.T1)
            
            # Calculate address: base + 4 + index * 4
            self.code.append(f"    sll {self.T1}, {self.T1}, 2")  # index * 4
            self.code.append(f"    add {self.T0}, {self.T0}, {self.T1}")
            self.code.append(f"    lw {dest_reg}, 4({self.T0})")  # +4 for array length
        
        return dest_reg
    
    def generate_field_access(self, expr: FieldAccessExpr, dest_reg: str) -> str:
        """Generate code for field access (obj.field)."""
        # Evaluate base object
        self.generate_expr(expr.base, self.T0)
        
        # Get field offset
        # This requires type information from semantic analysis
        # Simplified: assume field offset is known
        field_offset = 4  # Placeholder
        
        if self.current_class:
            field_offset = self.current_class.field_offsets.get(expr.field_name, 4)
        
        # Load field
        self.code.append(f"    lw {dest_reg}, {field_offset}({self.T0})")
        
        return dest_reg
    
    def get_expression_type(self, expr: Expr) -> str:
        """Determine the type of an expression.
        
        Args:
            expr: The expression to analyze
            
        Returns:
            Type as string: 'int', 'bool', 'string', 'double', or 'object'
        """
        if isinstance(expr, IntConstant):
            return 'int'
        elif isinstance(expr, BoolConstant):
            return 'bool'
        elif isinstance(expr, StringConstant):
            return 'string'
        elif isinstance(expr, DoubleConstant):
            return 'double'
        elif isinstance(expr, NullConstant):
            return 'object'
        elif isinstance(expr, VarExpr):
            # Look up variable type in symbol table
            var_info = self.symtab.lookup_var(expr.name)
            if var_info and var_info.type:
                if isinstance(var_info.type, NamedType):
                    type_name = var_info.type.name
                    if type_name == 'int':
                        return 'int'
                    elif type_name == 'bool':
                        return 'bool'
                    elif type_name == 'string':
                        return 'string'
                    elif type_name == 'double':
                        return 'double'
                    else:
                        return 'object'
                elif isinstance(var_info.type, ArrayType):
                    return 'object'  # Array reference
            return 'int'  # Default
        elif isinstance(expr, ReadLineExpr):
            return 'string'
        elif isinstance(expr, ReadIntegerExpr):
            return 'int'
        elif isinstance(expr, ArrayAccessExpr):
            # Array access returns element type
            # Try to determine array element type from the array variable
            if isinstance(expr.array, VarExpr):
                var_info = self.symtab.lookup_var(expr.array.name)
                if var_info and isinstance(var_info.type, ArrayType):
                    elem_type = var_info.type.element_type
                    if isinstance(elem_type, NamedType):
                        type_name = elem_type.name
                        if type_name == 'int':
                            return 'int'
                        elif type_name == 'bool':
                            return 'bool'
                        elif type_name == 'string':
                            return 'string'
                        elif type_name == 'double':
                            return 'double'
                        else:
                            return 'object'
                    elif isinstance(elem_type, ArrayType):
                        return 'object'  # Array of arrays
            # Default to int if we can't determine type
            return 'int'
        elif isinstance(expr, CallExpr):
            # Function call - look up function signature
            func_info = None
            if expr.base:
                # Method call - would need object type to determine
                # Default to int for now
                pass
            else:
                # Regular function call
                func_info = self.symtab.functions.get(expr.fn_name)
            
            if func_info and func_info.return_type:
                if isinstance(func_info.return_type, NamedType):
                    type_name = func_info.return_type.name
                    if type_name == 'void':
                        return 'int'  # Should not be printed but default to int
                    elif type_name == 'int':
                        return 'int'
                    elif type_name == 'bool':
                        return 'bool'
                    elif type_name == 'string':
                        return 'string'
                    elif type_name == 'double':
                        return 'double'
                    else:
                        return 'object'
            # Default to int
            return 'int'
        elif isinstance(expr, AssignExpr):
            # Assignment returns the assigned value type
            return self.get_expression_type(expr.rvalue)
        elif isinstance(expr, BinaryExpr):
            # Most binary ops return int or bool
            if expr.op in ['==', '!=', '<', '>', '<=', '>=', '&&', '||']:
                return 'bool'
            return 'int'
        elif isinstance(expr, UnaryExpr):
            if expr.op == '!':
                return 'bool'
            return 'int'
        else:
            return 'int'  # Default
    
    def new_label(self, prefix: str = "L") -> str:
        """Generate a unique label.
        
        Args:
            prefix: Label prefix
            
        Returns:
            A unique label string
        """
        label = f"_{prefix}_{self.label_counter}"
        self.label_counter += 1
        return label


def generate_mips(program: Program, symbol_table: CompilerSymbolTable) -> str:
    """Convenience function to generate MIPS assembly code.
    
    Args:
        program: The Decaf program AST
        symbol_table: The compiler symbol table
        
    Returns:
        String containing the complete MIPS assembly program
    """
    generator = MIPSGenerator(program, symbol_table)
    return generator.generate()
