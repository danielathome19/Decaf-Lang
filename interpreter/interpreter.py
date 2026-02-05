"""Runtime interpreter for the Decaf programming language."""

import sys
from typing import Dict, List, Optional, Any
from .ast_nodes import *


class BreakException(Exception):
    pass


class ReturnException(Exception):
    def __init__(self, value):
        self.value = value


class Environment:
    def __init__(self, parent: Optional['Environment'] = None):
        self.parent = parent
        self.values: Dict[str, Any] = {}
    
    def define(self, name: str, value: Any):
        self.values[name] = value
    
    def get(self, name: str) -> Any:
        if name in self.values:
            return self.values[name]
        if self.parent:
            return self.parent.get(name)
        raise RuntimeError(f"Undefined variable: {name}")
    
    def set(self, name: str, value: Any):
        if name in self.values:
            self.values[name] = value
            return
        if self.parent:
            self.parent.set(name, value)
            return
        raise RuntimeError(f"Undefined variable: {name}")
    
    def exists(self, name: str) -> bool:
        if name in self.values:
            return True
        if self.parent:
            return self.parent.exists(name)
        return False


class DecafObject:
    def __init__(self, class_name: str, class_decl: ClassDecl, vtable: Dict[str, FunctionDecl], 
                 all_fields: List[VarDecl]):
        self.class_name = class_name
        self.class_decl = class_decl
        self.fields: Dict[str, Any] = {}
        self.vtable = vtable  # Virtual method table for dynamic dispatch
        
        # Initialize all fields (including inherited) to default values
        for field in all_fields:
            self.fields[field.name] = self._default_value(field.type)
    
    def _default_value(self, type_: Type) -> Any:
        if isinstance(type_, NamedType):
            if type_.name == 'int':
                return 0
            elif type_.name == 'double':
                return 0.0
            elif type_.name == 'bool':
                return False
            elif type_.name == 'string':
                return ""
            else:
                return None  # Object types default to null
        elif isinstance(type_, ArrayType):
            return None
        return None


class DecafArray:
    def __init__(self, size: int, element_type: Type):
        self.size = size
        self.element_type = element_type
        self.elements: List[Any] = [self._default_value(element_type) for _ in range(size)]
    
    def _default_value(self, type_: Type) -> Any:
        if isinstance(type_, NamedType):
            if type_.name == 'int':
                return 0
            elif type_.name == 'double':
                return 0.0
            elif type_.name == 'bool':
                return False
            elif type_.name == 'string':
                return ""
            else:
                return None
        elif isinstance(type_, ArrayType):
            return None
        return None
    
    def length(self) -> int:
        return self.size


class Interpreter:
    def __init__(self, program: Program):
        self.program = program
        self.global_env = Environment()
        self.classes: Dict[str, ClassDecl] = {}
        self.interfaces: Dict[str, InterfaceDecl] = {}
        self.global_functions: Dict[str, FunctionDecl] = {}
        
        # Collect declarations
        for decl in program.declarations:
            if isinstance(decl, ClassDecl):
                self.classes[decl.name] = decl
            elif isinstance(decl, InterfaceDecl):
                self.interfaces[decl.name] = decl
            elif isinstance(decl, FunctionDecl):
                self.global_functions[decl.name] = decl
            elif isinstance(decl, VarDecl):
                # Initialize global variables
                self.global_env.define(decl.name, self._default_value(decl.type))
    
    def _default_value(self, type_: Type) -> Any:
        if isinstance(type_, NamedType):
            if type_.name == 'int':
                return 0
            elif type_.name == 'double':
                return 0.0
            elif type_.name == 'bool':
                return False
            elif type_.name == 'string':
                return ""
            else:
                return None
        elif isinstance(type_, ArrayType):
            return None
        return None
    
    def run(self):
        # Find and execute main function
        if 'main' not in self.global_functions:
            raise RuntimeError("No main function found")
        
        main_func = self.global_functions['main']
        self.call_function(main_func, [], self.global_env)
    
    def eval_expr(self, expr: Expr, env: Environment) -> Any:
        if isinstance(expr, IntConstant):
            return expr.value
        
        elif isinstance(expr, DoubleConstant):
            return expr.value
        
        elif isinstance(expr, BoolConstant):
            return expr.value
        
        elif isinstance(expr, StringConstant):
            return expr.value
        
        elif isinstance(expr, NullConstant):
            return None
        
        elif isinstance(expr, VarExpr):
            # Try to get from environment
            if env.exists(expr.name):
                return env.get(expr.name)
            
            # If not in environment, check if we're in a method and it's a field
            if env.exists('this'):
                this_obj = env.get('this')
                if isinstance(this_obj, DecafObject) and expr.name in this_obj.fields:
                    return this_obj.fields[expr.name]
            
            raise RuntimeError(f"Undefined variable: {expr.name} at line {expr.line}")
        
        elif isinstance(expr, ThisExpr):
            return env.get('this')
        
        elif isinstance(expr, ArrayAccessExpr):
            array = self.eval_expr(expr.array, env)
            if array is None:
                raise RuntimeError(f"Null pointer exception at line {expr.line}")
            if not isinstance(array, DecafArray):
                raise RuntimeError(f"Not an array at line {expr.line}")
            
            index = self.eval_expr(expr.index, env)
            if not isinstance(index, int):
                raise RuntimeError(f"Array index must be int at line {expr.line}")
            if index < 0 or index >= array.size:
                raise RuntimeError(f"Array index out of bounds at line {expr.line}")
            
            return array.elements[index]
        
        elif isinstance(expr, FieldAccessExpr):
            obj = self.eval_expr(expr.base, env)
            if obj is None:
                raise RuntimeError(f"Null pointer exception at line {expr.line}")
            if not isinstance(obj, DecafObject):
                raise RuntimeError(f"Not an object at line {expr.line}")
            
            if expr.field_name not in obj.fields:
                raise RuntimeError(f"Unknown field: {expr.field_name} at line {expr.line}")
            
            return obj.fields[expr.field_name]
        
        elif isinstance(expr, CallExpr):
            if expr.base is None:
                # Function call
                if expr.fn_name not in self.global_functions:
                    raise RuntimeError(f"Unknown function: {expr.fn_name} at line {expr.line}")
                
                func = self.global_functions[expr.fn_name]
                actuals = [self.eval_expr(arg, env) for arg in expr.actuals]
                return self.call_function(func, actuals, env)
            else:
                # Method call
                obj = self.eval_expr(expr.base, env)
                
                # Handle array.length()
                if isinstance(obj, DecafArray) and expr.fn_name == 'length':
                    if len(expr.actuals) != 0:
                        raise RuntimeError(f"length() takes no arguments at line {expr.line}")
                    return obj.length()
                
                if obj is None:
                    raise RuntimeError(f"Null pointer exception at line {expr.line}")
                if not isinstance(obj, DecafObject):
                    raise RuntimeError(f"Not an object at line {expr.line}")
                
                # Use vtable for dynamic dispatch
                if expr.fn_name not in obj.vtable:
                    raise RuntimeError(f"Unknown method: {expr.fn_name} at line {expr.line}")
                
                method = obj.vtable[expr.fn_name]
                actuals = [self.eval_expr(arg, env) for arg in expr.actuals]
                
                # Create method environment with 'this' bound to the object
                method_env = Environment(self.global_env)
                method_env.define('this', obj)
                
                return self.call_function(method, actuals, method_env)
        
        elif isinstance(expr, NewExpr):
            if expr.class_name not in self.classes:
                raise RuntimeError(f"Unknown class: {expr.class_name} at line {expr.line}")
            
            class_decl = self.classes[expr.class_name]
            vtable = self._build_vtable(expr.class_name)
            all_fields = self._collect_all_fields(expr.class_name)
            return DecafObject(expr.class_name, class_decl, vtable, all_fields)
        
        elif isinstance(expr, NewArrayExpr):
            size = self.eval_expr(expr.size, env)
            if not isinstance(size, int):
                raise RuntimeError(f"Array size must be int at line {expr.line}")
            if size <= 0:
                raise RuntimeError(f"Array size must be greater than zero at line {expr.line}")
            
            return DecafArray(size, expr.element_type)
        
        elif isinstance(expr, ReadIntegerExpr):
            try:
                line = input()
                return int(line)
            except ValueError:
                return 0
        
        elif isinstance(expr, ReadLineExpr):
            return input()
        
        elif isinstance(expr, AssignExpr):
            value = self.eval_expr(expr.rvalue, env)
            
            if isinstance(expr.lvalue, VarExpr):
                # Check if it's a simple variable
                if env.exists(expr.lvalue.name):
                    env.set(expr.lvalue.name, value)
                # Check if it's a field of 'this'
                elif env.exists('this'):
                    this_obj = env.get('this')
                    if isinstance(this_obj, DecafObject) and expr.lvalue.name in this_obj.fields:
                        this_obj.fields[expr.lvalue.name] = value
                    else:
                        raise RuntimeError(f"Undefined variable: {expr.lvalue.name} at line {expr.line}")
                else:
                    raise RuntimeError(f"Undefined variable: {expr.lvalue.name} at line {expr.line}")
            elif isinstance(expr.lvalue, ArrayAccessExpr):
                array = self.eval_expr(expr.lvalue.array, env)
                if array is None:
                    raise RuntimeError(f"Null pointer exception at line {expr.line}")
                if not isinstance(array, DecafArray):
                    raise RuntimeError(f"Not an array at line {expr.line}")
                
                index = self.eval_expr(expr.lvalue.index, env)
                if not isinstance(index, int):
                    raise RuntimeError(f"Array index must be int at line {expr.line}")
                if index < 0 or index >= array.size:
                    raise RuntimeError(f"Array index out of bounds at line {expr.line}")
                
                array.elements[index] = value
            elif isinstance(expr.lvalue, FieldAccessExpr):
                obj = self.eval_expr(expr.lvalue.base, env)
                if obj is None:
                    raise RuntimeError(f"Null pointer exception at line {expr.line}")
                if not isinstance(obj, DecafObject):
                    raise RuntimeError(f"Not an object at line {expr.line}")
                
                if expr.lvalue.field_name not in obj.fields:
                    raise RuntimeError(f"Unknown field: {expr.lvalue.field_name} at line {expr.line}")
                
                obj.fields[expr.lvalue.field_name] = value
            else:
                raise RuntimeError(f"Invalid lvalue at line {expr.line}")
            
            return value
        
        elif isinstance(expr, UnaryExpr):
            operand = self.eval_expr(expr.operand, env)
            
            if expr.op == '-':
                if isinstance(operand, int):
                    return -operand
                elif isinstance(operand, float):
                    return -operand
                else:
                    raise RuntimeError(f"Invalid operand for unary - at line {expr.line}")
            elif expr.op == '!':
                if isinstance(operand, bool):
                    return not operand
                else:
                    raise RuntimeError(f"Invalid operand for ! at line {expr.line}")
            else:
                raise RuntimeError(f"Unknown unary operator: {expr.op} at line {expr.line}")
        
        elif isinstance(expr, BinaryExpr):
            # Note: && and || do NOT short-circuit in Decaf
            left = self.eval_expr(expr.left, env)
            right = self.eval_expr(expr.right, env)
            
            if expr.op == '+':
                if isinstance(left, str) or isinstance(right, str):
                    return str(left) + str(right)
                return left + right
            elif expr.op == '-':
                return left - right
            elif expr.op == '*':
                return left * right
            elif expr.op == '/':
                if right == 0:
                    raise RuntimeError(f"Division by zero at line {expr.line}")
                if isinstance(left, int) and isinstance(right, int):
                    return left // right
                return left / right
            elif expr.op == '%':
                if right == 0:
                    raise RuntimeError(f"Modulo by zero at line {expr.line}")
                return left % right
            elif expr.op == '<':
                return left < right
            elif expr.op == '<=':
                return left <= right
            elif expr.op == '>':
                return left > right
            elif expr.op == '>=':
                return left >= right
            elif expr.op == '==':
                return left == right
            elif expr.op == '!=':
                return left != right
            elif expr.op == '&&':
                return bool(left) and bool(right)
            elif expr.op == '||':
                return bool(left) or bool(right)
            else:
                raise RuntimeError(f"Unknown binary operator: {expr.op} at line {expr.line}")
        
        else:
            raise RuntimeError(f"Unknown expression type: {type(expr)}")
    
    def _build_vtable(self, class_name: str) -> Dict[str, FunctionDecl]:
        """Build virtual method table for a class, including inherited methods."""
        vtable = {}
        
        # Get the class
        if class_name not in self.classes:
            return vtable
        
        class_decl = self.classes[class_name]
        
        # If there's a parent, start with parent's vtable
        if class_decl.extends:
            vtable = self._build_vtable(class_decl.extends)
        
        # Override/add methods from this class
        for method in class_decl.methods:
            vtable[method.name] = method
        
        return vtable
    
    def _collect_all_fields(self, class_name: str) -> List[VarDecl]:
        """Collect all fields for a class, including inherited fields."""
        fields = []
        
        # Get the class
        if class_name not in self.classes:
            return fields
        
        class_decl = self.classes[class_name]
        
        # If there's a parent, get parent fields first
        if class_decl.extends:
            fields.extend(self._collect_all_fields(class_decl.extends))
        
        # Add fields from this class
        fields.extend(class_decl.fields)
        
        return fields
    
    def call_function(self, func: FunctionDecl, actuals: List[Any], parent_env: Environment) -> Any:
        # Create new environment for function
        func_env = Environment(parent_env)
        
        # Bind parameters
        if len(actuals) != len(func.formals):
            raise RuntimeError(f"Wrong number of arguments for {func.name}")
        
        for param, actual in zip(func.formals, actuals):
            func_env.define(param.name, actual)
        
        # Execute function body
        if func.body is None:
            return None
        
        try:
            self.exec_stmt(func.body, func_env)
        except ReturnException as e:
            return e.value
        
        # If no return statement, return default value
        return None
    
    def exec_stmt(self, stmt: Stmt, env: Environment):
        if isinstance(stmt, StmtBlock):
            block_env = Environment(env)
            
            # Define local variables
            for var_decl in stmt.var_decls:
                block_env.define(var_decl.name, self._default_value(var_decl.type))
            
            # Execute statements
            for s in stmt.stmts:
                self.exec_stmt(s, block_env)
        
        elif isinstance(stmt, IfStmt):
            test = self.eval_expr(stmt.test, env)
            if test:
                self.exec_stmt(stmt.then_stmt, env)
            elif stmt.else_stmt:
                self.exec_stmt(stmt.else_stmt, env)
        
        elif isinstance(stmt, WhileStmt):
            while True:
                test = self.eval_expr(stmt.test, env)
                if not test:
                    break
                try:
                    self.exec_stmt(stmt.body, env)
                except BreakException:
                    break
        
        elif isinstance(stmt, ForStmt):
            if stmt.init:
                self.eval_expr(stmt.init, env)
            
            while True:
                if stmt.test:
                    test = self.eval_expr(stmt.test, env)
                    if not test:
                        break
                
                try:
                    self.exec_stmt(stmt.body, env)
                except BreakException:
                    break
                
                if stmt.update:
                    self.eval_expr(stmt.update, env)
        
        elif isinstance(stmt, BreakStmt):
            raise BreakException()
        
        elif isinstance(stmt, ReturnStmt):
            value = None
            if stmt.expr:
                value = self.eval_expr(stmt.expr, env)
            raise ReturnException(value)
        
        elif isinstance(stmt, PrintStmt):
            for expr in stmt.exprs:
                value = self.eval_expr(expr, env)
                self._print_value(value)
        
        elif isinstance(stmt, ExprStmt):
            if stmt.expr:
                self.eval_expr(stmt.expr, env)
    
    def _print_value(self, value: Any):
        if isinstance(value, bool):
            print('true' if value else 'false')
        elif value is None:
            print('null')
        else:
            print(value)
