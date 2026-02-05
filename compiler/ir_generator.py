"""Intermediate Representation (IR) generator for Decaf compiler.

Generates three-address code as an intermediate step before MIPS generation.
This simplifies code generation and makes optimizations easier.
"""

from typing import List, Optional, Dict
from dataclasses import dataclass
from interpreter.ast_nodes import *
from .symbol_table import CompilerSymbolTable, VarInfo, FunctionInfo, ClassInfo


@dataclass
class IRInstruction:
    """Base class for IR instructions."""
    pass


@dataclass
class IRLabel(IRInstruction):
    """Label for branching."""
    label: str


@dataclass
class IRAssign(IRInstruction):
    """dest = src"""
    dest: str
    src: str


@dataclass
class IRBinary(IRInstruction):
    """dest = left op right"""
    dest: str
    left: str
    right: str
    op: str  # +, -, *, /, %, <, <=, >, >=, ==, !=, &&, ||


@dataclass
class IRUnary(IRInstruction):
    """dest = op src"""
    dest: str
    src: str
    op: str  # -, !


@dataclass
class IRGoto(IRInstruction):
    """Unconditional jump."""
    label: str


@dataclass
class IRIfGoto(IRInstruction):
    """Conditional jump: if condition goto label"""
    condition: str
    label: str


@dataclass
class IRIfFalseGoto(IRInstruction):
    """Conditional jump: if !condition goto label"""
    condition: str
    label: str


@dataclass
class IRParam(IRInstruction):
    """Push parameter for function call."""
    arg: str


@dataclass
class IRCall(IRInstruction):
    """dest = call func(params) or call func(params)"""
    func: str
    dest: Optional[str] = None
    num_args: int = 0


@dataclass
class IRReturn(IRInstruction):
    """Return from function."""
    value: Optional[str] = None


@dataclass
class IRArrayAccess(IRInstruction):
    """dest = array[index]"""
    dest: str
    array: str
    index: str


@dataclass
class IRArrayAssign(IRInstruction):
    """array[index] = src"""
    array: str
    index: str
    src: str


@dataclass
class IRFieldAccess(IRInstruction):
    """dest = object.field"""
    dest: str
    object: str
    field: str


@dataclass
class IRFieldAssign(IRInstruction):
    """object.field = src"""
    object: str
    field: str
    src: str


@dataclass
class IRNewArray(IRInstruction):
    """dest = NewArray(size, type)"""
    dest: str
    size: str
    element_type: str


@dataclass
class IRNewObject(IRInstruction):
    """dest = New(className)"""
    dest: str
    class_name: str


@dataclass
class IRVTableCall(IRInstruction):
    """dest = vtable_call(object, method_offset)"""
    dest: Optional[str]
    object: str
    method_offset: int
    num_args: int = 0


class IRGenerator:
    """Generate intermediate representation from AST."""
    
    def __init__(self, program: Program, symbol_table: CompilerSymbolTable):
        self.program = program
        self.symtab = symbol_table
        self.instructions: List[IRInstruction] = []
        self.temp_counter = 0
        self.label_counter = 0
        self.current_function: Optional[FunctionInfo] = None
        self.loop_stack: List[tuple] = []  # Stack of (break_label, continue_label)
    
    def new_temp(self) -> str:
        """Generate a new temporary variable name."""
        temp = f"_t{self.temp_counter}"
        self.temp_counter += 1
        return temp
    
    def new_label(self, prefix: str = "L") -> str:
        """Generate a new label."""
        label = f"{prefix}{self.label_counter}"
        self.label_counter += 1
        return label
    
    def emit(self, instr: IRInstruction):
        """Emit an IR instruction."""
        self.instructions.append(instr)
    
    def generate(self) -> List[IRInstruction]:
        """Generate IR for the entire program."""
        self.instructions = []
        
        # Generate code for all global functions and class methods
        for decl in self.program.declarations:
            if isinstance(decl, FunctionDecl):
                self.generate_function(decl)
            elif isinstance(decl, ClassDecl):
                self.generate_class(decl)
        
        return self.instructions
    
    def generate_function(self, func: FunctionDecl):
        """Generate IR for a function."""
        func_info = self.symtab.functions.get(func.name)
        if not func_info:
            return
        
        self.current_function = func_info
        self.symtab.enter_function(func_info)
        
        # Emit function label
        self.emit(IRLabel(func_info.label))
        
        # Generate function body
        if func.body:
            self.generate_stmt_block(func.body)
        
        # Implicit return for void functions
        if isinstance(func.return_type, NamedType) and func.return_type.name == 'void':
            self.emit(IRReturn())
        
        self.symtab.exit_function()
        self.current_function = None
    
    def generate_class(self, cls: ClassDecl):
        """Generate IR for class methods."""
        class_info = self.symtab.classes.get(cls.name)
        if not class_info:
            return
        
        self.symtab.current_class = class_info
        
        for method in cls.methods:
            self.generate_function(method)
        
        self.symtab.current_class = None
    
    def generate_stmt(self, stmt: Stmt) -> None:
        """Generate IR for a statement."""
        if isinstance(stmt, StmtBlock):
            self.generate_stmt_block(stmt)
        elif isinstance(stmt, IfStmt):
            self.generate_if_stmt(stmt)
        elif isinstance(stmt, WhileStmt):
            self.generate_while_stmt(stmt)
        elif isinstance(stmt, ForStmt):
            self.generate_for_stmt(stmt)
        elif isinstance(stmt, ReturnStmt):
            self.generate_return_stmt(stmt)
        elif isinstance(stmt, BreakStmt):
            self.generate_break_stmt(stmt)
        elif isinstance(stmt, PrintStmt):
            self.generate_print_stmt(stmt)
        elif isinstance(stmt, ExprStmt):
            if stmt.expr:
                self.generate_expr(stmt.expr)
    
    def generate_stmt_block(self, block: StmtBlock):
        """Generate IR for a statement block."""
        self.symtab.enter_scope()
        
        for stmt in block.stmts:
            self.generate_stmt(stmt)
        
        self.symtab.exit_scope()
    
    def generate_if_stmt(self, stmt: IfStmt):
        """Generate IR for if statement."""
        else_label = self.new_label("else")
        end_label = self.new_label("endif")
        
        # Evaluate condition
        cond_temp = self.generate_expr(stmt.test)
        
        # Branch to else if condition is false
        if stmt.else_stmt:
            self.emit(IRIfFalseGoto(cond_temp, else_label))
        else:
            self.emit(IRIfFalseGoto(cond_temp, end_label))
        
        # Then branch
        self.generate_stmt(stmt.then_stmt)
        
        if stmt.else_stmt:
            self.emit(IRGoto(end_label))
            self.emit(IRLabel(else_label))
            self.generate_stmt(stmt.else_stmt)
        
        self.emit(IRLabel(end_label))
    
    def generate_while_stmt(self, stmt: WhileStmt):
        """Generate IR for while loop."""
        start_label = self.new_label("while_start")
        end_label = self.new_label("while_end")
        
        self.loop_stack.append((end_label, start_label))
        
        self.emit(IRLabel(start_label))
        
        # Evaluate condition
        cond_temp = self.generate_expr(stmt.test)
        self.emit(IRIfFalseGoto(cond_temp, end_label))
        
        # Body
        self.generate_stmt(stmt.body)
        
        # Loop back
        self.emit(IRGoto(start_label))
        self.emit(IRLabel(end_label))
        
        self.loop_stack.pop()
    
    def generate_for_stmt(self, stmt: ForStmt):
        """Generate IR for for loop."""
        start_label = self.new_label("for_start")
        end_label = self.new_label("for_end")
        continue_label = self.new_label("for_continue")
        
        self.loop_stack.append((end_label, continue_label))
        
        # Init
        if stmt.init:
            self.generate_expr(stmt.init)
        
        self.emit(IRLabel(start_label))
        
        # Condition
        if stmt.test:
            cond_temp = self.generate_expr(stmt.test)
            self.emit(IRIfFalseGoto(cond_temp, end_label))
        
        # Body
        self.generate_stmt(stmt.body)
        
        # Step
        self.emit(IRLabel(continue_label))
        if stmt.step:
            self.generate_expr(stmt.step)
        
        # Loop back
        self.emit(IRGoto(start_label))
        self.emit(IRLabel(end_label))
        
        self.loop_stack.pop()
    
    def generate_return_stmt(self, stmt: ReturnStmt):
        """Generate IR for return statement."""
        if stmt.expr:
            result = self.generate_expr(stmt.expr)
            self.emit(IRReturn(result))
        else:
            self.emit(IRReturn())
    
    def generate_break_stmt(self, stmt: BreakStmt):
        """Generate IR for break statement."""
        if self.loop_stack:
            break_label, _ = self.loop_stack[-1]
            self.emit(IRGoto(break_label))
    
    def generate_print_stmt(self, stmt: PrintStmt):
        """Generate IR for print statement."""
        arg = self.generate_expr(stmt.expr)
        self.emit(IRParam(arg))
        self.emit(IRCall("_Print", num_args=1))
    
    def generate_expr(self, expr: Expr) -> str:
        """Generate IR for an expression and return the temp holding the result."""
        if isinstance(expr, IntLiteral):
            temp = self.new_temp()
            self.emit(IRAssign(temp, str(expr.value)))
            return temp
        elif isinstance(expr, DoubleLiteral):
            temp = self.new_temp()
            self.emit(IRAssign(temp, str(expr.value)))
            return temp
        elif isinstance(expr, BoolLiteral):
            temp = self.new_temp()
            self.emit(IRAssign(temp, "1" if expr.value else "0"))
            return temp
        elif isinstance(expr, StringLiteral):
            # Add string to symbol table and get label
            label = self.symtab.add_string_literal(expr.value)
            temp = self.new_temp()
            self.emit(IRAssign(temp, label))
            return temp
        elif isinstance(expr, NullLiteral):
            temp = self.new_temp()
            self.emit(IRAssign(temp, "0"))
            return temp
        elif isinstance(expr, VarExpr):
            return self.generate_var_expr(expr)
        elif isinstance(expr, AssignExpr):
            return self.generate_assign_expr(expr)
        elif isinstance(expr, BinaryExpr):
            return self.generate_binary_expr(expr)
        elif isinstance(expr, UnaryExpr):
            return self.generate_unary_expr(expr)
        elif isinstance(expr, CallExpr):
            return self.generate_call_expr(expr)
        elif isinstance(expr, ArrayAccessExpr):
            return self.generate_array_access_expr(expr)
        elif isinstance(expr, FieldAccessExpr):
            return self.generate_field_access_expr(expr)
        elif isinstance(expr, NewExpr):
            return self.generate_new_expr(expr)
        elif isinstance(expr, NewArrayExpr):
            return self.generate_new_array_expr(expr)
        elif isinstance(expr, ReadIntegerExpr):
            temp = self.new_temp()
            self.emit(IRCall("_ReadInteger", temp))
            return temp
        elif isinstance(expr, ReadLineExpr):
            temp = self.new_temp()
            self.emit(IRCall("_ReadLine", temp))
            return temp
        else:
            # Default: return a zero temp
            temp = self.new_temp()
            self.emit(IRAssign(temp, "0"))
            return temp
    
    def generate_var_expr(self, expr: VarExpr) -> str:
        """Generate IR for variable reference."""
        # For now, just return the variable name
        # The MIPS generator will handle loading from memory
        return expr.name
    
    def generate_assign_expr(self, expr: AssignExpr) -> str:
        """Generate IR for assignment."""
        rhs = self.generate_expr(expr.rhs)
        
        if isinstance(expr.lhs, VarExpr):
            self.emit(IRAssign(expr.lhs.name, rhs))
            return expr.lhs.name
        elif isinstance(expr.lhs, ArrayAccessExpr):
            array = self.generate_expr(expr.lhs.array)
            index = self.generate_expr(expr.lhs.index)
            self.emit(IRArrayAssign(array, index, rhs))
            return rhs
        elif isinstance(expr.lhs, FieldAccessExpr):
            obj = self.generate_expr(expr.lhs.object)
            self.emit(IRFieldAssign(obj, expr.lhs.field, rhs))
            return rhs
        
        return rhs
    
    def generate_binary_expr(self, expr: BinaryExpr) -> str:
        """Generate IR for binary expression."""
        left = self.generate_expr(expr.left)
        right = self.generate_expr(expr.right)
        temp = self.new_temp()
        self.emit(IRBinary(temp, left, right, expr.op))
        return temp
    
    def generate_unary_expr(self, expr: UnaryExpr) -> str:
        """Generate IR for unary expression."""
        operand = self.generate_expr(expr.operand)
        temp = self.new_temp()
        self.emit(IRUnary(temp, operand, expr.op))
        return temp
    
    def generate_call_expr(self, expr: CallExpr) -> str:
        """Generate IR for function call."""
        # Evaluate arguments
        arg_temps = []
        for arg in expr.actuals:
            arg_temps.append(self.generate_expr(arg))
        
        # Push arguments
        for arg_temp in arg_temps:
            self.emit(IRParam(arg_temp))
        
        # Make call
        if isinstance(expr.func, FieldAccessExpr):
            # Method call - might need dynamic dispatch
            obj = self.generate_expr(expr.func.object)
            method_name = expr.func.field
            
            # For now, assume static dispatch
            # TODO: Implement dynamic dispatch via vtable
            func_label = f"{obj}_{method_name}"  # Simplified
            temp = self.new_temp()
            self.emit(IRCall(func_label, temp, len(arg_temps)))
            return temp
        else:
            # Regular function call
            func_name = expr.func.name if isinstance(expr.func, VarExpr) else str(expr.func)
            temp = self.new_temp()
            func_label = self.symtab.get_function_label(None, func_name)
            self.emit(IRCall(func_label, temp, len(arg_temps)))
            return temp
    
    def generate_array_access_expr(self, expr: ArrayAccessExpr) -> str:
        """Generate IR for array access."""
        array = self.generate_expr(expr.array)
        index = self.generate_expr(expr.index)
        temp = self.new_temp()
        self.emit(IRArrayAccess(temp, array, index))
        return temp
    
    def generate_field_access_expr(self, expr: FieldAccessExpr) -> str:
        """Generate IR for field access."""
        obj = self.generate_expr(expr.object)
        temp = self.new_temp()
        self.emit(IRFieldAccess(temp, obj, expr.field))
        return temp
    
    def generate_new_expr(self, expr: NewExpr) -> str:
        """Generate IR for object creation."""
        temp = self.new_temp()
        self.emit(IRNewObject(temp, expr.class_name))
        return temp
    
    def generate_new_array_expr(self, expr: NewArrayExpr) -> str:
        """Generate IR for array creation."""
        size = self.generate_expr(expr.size)
        temp = self.new_temp()
        element_type = self.type_to_string(expr.element_type)
        self.emit(IRNewArray(temp, size, element_type))
        return temp
    
    def type_to_string(self, t: Type) -> str:
        """Convert a type to a string representation."""
        if isinstance(t, NamedType):
            return t.name
        elif isinstance(t, ArrayType):
            return f"{self.type_to_string(t.element_type)}[]"
        return "unknown"
