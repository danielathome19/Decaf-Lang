"""Semantic analyzer for the Decaf programming language."""

from typing import Dict, List, Optional, Set
from .ast_nodes import *


class SymbolTable:
    def __init__(self, parent: Optional['SymbolTable'] = None):
        self.parent = parent
        self.symbols: Dict[str, Any] = {}
    
    def define(self, name: str, value: Any):
        self.symbols[name] = value
    
    def lookup(self, name: str) -> Optional[Any]:
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.lookup(name)
        return None
    
    def lookup_local(self, name: str) -> Optional[Any]:
        return self.symbols.get(name)


class ClassInfo:
    def __init__(self, name: str, extends: Optional[str], implements: List[str],
                 fields: Dict[str, Type], methods: Dict[str, FunctionDecl]):
        self.name = name
        self.extends = extends
        self.implements = implements
        self.fields = fields
        self.methods = methods


class InterfaceInfo:
    def __init__(self, name: str, methods: Dict[str, FunctionDecl]):
        self.name = name
        self.methods = methods


class SemanticAnalyzer:
    def __init__(self, program: Program):
        self.program = program
        self.global_scope = SymbolTable()
        self.current_scope = self.global_scope
        self.classes: Dict[str, ClassInfo] = {}
        self.interfaces: Dict[str, InterfaceInfo] = {}
        self.current_class: Optional[str] = None
        self.in_loop = False
        self.current_function_return_type: Optional[Type] = None
    
    def error(self, msg: str, line: int = 0):
        raise Exception(f"Semantic error at line {line}: {msg}")
    
    def analyze(self):
        # First pass: collect class and interface declarations
        for decl in self.program.declarations:
            if isinstance(decl, ClassDecl):
                self.collect_class(decl)
            elif isinstance(decl, InterfaceDecl):
                self.collect_interface(decl)
        
        # Second pass: analyze all declarations
        for decl in self.program.declarations:
            if isinstance(decl, VarDecl):
                self.analyze_var_decl(decl, self.global_scope)
            elif isinstance(decl, FunctionDecl):
                self.analyze_function_decl(decl)
            elif isinstance(decl, ClassDecl):
                self.analyze_class_decl(decl)
        
        # Check that main exists
        main_func = self.global_scope.lookup('main')
        if not main_func or not isinstance(main_func, FunctionDecl):
            self.error("No main function found", 0)
        if not isinstance(main_func.return_type, NamedType) or main_func.return_type.name != 'void':
            self.error("main must return void", main_func.line)
        if len(main_func.formals) != 0:
            self.error("main must take no arguments", main_func.line)
    
    def collect_class(self, decl: ClassDecl):
        if decl.name in self.classes:
            self.error(f"Class {decl.name} already defined", decl.line)
        
        fields = {}
        for field in decl.fields:
            fields[field.name] = field.type
        
        methods = {}
        for method in decl.methods:
            methods[method.name] = method
        
        self.classes[decl.name] = ClassInfo(
            name=decl.name,
            extends=decl.extends,
            implements=decl.implements,
            fields=fields,
            methods=methods
        )
    
    def collect_interface(self, decl: InterfaceDecl):
        if decl.name in self.interfaces:
            self.error(f"Interface {decl.name} already defined", decl.line)
        
        methods = {}
        for method in decl.methods:
            methods[method.name] = method
        
        self.interfaces[decl.name] = InterfaceInfo(
            name=decl.name,
            methods=methods
        )
    
    def analyze_var_decl(self, decl: VarDecl, scope: SymbolTable):
        if scope.lookup_local(decl.name):
            self.error(f"Variable {decl.name} already defined in this scope", decl.line)
        scope.define(decl.name, decl)
    
    def analyze_function_decl(self, decl: FunctionDecl):
        if self.global_scope.lookup_local(decl.name):
            self.error(f"Function {decl.name} already defined", decl.line)
        
        self.global_scope.define(decl.name, decl)
        
        if decl.body:
            func_scope = SymbolTable(self.global_scope)
            
            # Add parameters to function scope
            for param in decl.formals:
                self.analyze_var_decl(param, func_scope)
            
            prev_scope = self.current_scope
            prev_return_type = self.current_function_return_type
            self.current_scope = func_scope
            self.current_function_return_type = decl.return_type
            
            self.analyze_stmt(decl.body)
            
            self.current_scope = prev_scope
            self.current_function_return_type = prev_return_type
    
    def analyze_class_decl(self, decl: ClassDecl):
        prev_class = self.current_class
        self.current_class = decl.name
        
        # Analyze methods
        for method in decl.methods:
            if method.body:
                method_scope = SymbolTable(self.global_scope)
                
                # Add 'this' to method scope
                method_scope.define('this', decl)
                
                # Add parameters
                for param in method.formals:
                    self.analyze_var_decl(param, method_scope)
                
                prev_scope = self.current_scope
                prev_return_type = self.current_function_return_type
                self.current_scope = method_scope
                self.current_function_return_type = method.return_type
                
                self.analyze_stmt(method.body)
                
                self.current_scope = prev_scope
                self.current_function_return_type = prev_return_type
        
        self.current_class = prev_class
    
    def analyze_stmt(self, stmt: Stmt):
        if isinstance(stmt, StmtBlock):
            block_scope = SymbolTable(self.current_scope)
            
            # Add variable declarations
            for var_decl in stmt.var_decls:
                self.analyze_var_decl(var_decl, block_scope)
            
            prev_scope = self.current_scope
            self.current_scope = block_scope
            
            for s in stmt.stmts:
                self.analyze_stmt(s)
            
            self.current_scope = prev_scope
        
        elif isinstance(stmt, IfStmt):
            self.analyze_expr(stmt.test)
            self.analyze_stmt(stmt.then_stmt)
            if stmt.else_stmt:
                self.analyze_stmt(stmt.else_stmt)
        
        elif isinstance(stmt, WhileStmt):
            self.analyze_expr(stmt.test)
            prev_in_loop = self.in_loop
            self.in_loop = True
            self.analyze_stmt(stmt.body)
            self.in_loop = prev_in_loop
        
        elif isinstance(stmt, ForStmt):
            if stmt.init:
                self.analyze_expr(stmt.init)
            if stmt.test:
                self.analyze_expr(stmt.test)
            if stmt.update:
                self.analyze_expr(stmt.update)
            
            prev_in_loop = self.in_loop
            self.in_loop = True
            self.analyze_stmt(stmt.body)
            self.in_loop = prev_in_loop
        
        elif isinstance(stmt, BreakStmt):
            if not self.in_loop:
                self.error("break statement outside of loop", stmt.line)
        
        elif isinstance(stmt, ReturnStmt):
            if stmt.expr:
                self.analyze_expr(stmt.expr)
        
        elif isinstance(stmt, PrintStmt):
            for expr in stmt.exprs:
                self.analyze_expr(expr)
        
        elif isinstance(stmt, ExprStmt):
            if stmt.expr:
                self.analyze_expr(stmt.expr)
    
    def analyze_expr(self, expr: Expr):
        if isinstance(expr, VarExpr):
            var = self.current_scope.lookup(expr.name)
            if not var:
                # Check if it's a field in the current class
                if self.current_class and self.current_class in self.classes:
                    class_info = self.classes[self.current_class]
                    if expr.name not in class_info.fields:
                        # Also check parent class fields
                        parent_class = class_info.extends
                        found = False
                        while parent_class:
                            if parent_class in self.classes:
                                parent_info = self.classes[parent_class]
                                if expr.name in parent_info.fields:
                                    found = True
                                    break
                                parent_class = parent_info.extends
                            else:
                                break
                        if not found:
                            self.error(f"Undefined variable: {expr.name}", expr.line)
                else:
                    self.error(f"Undefined variable: {expr.name}", expr.line)
        
        elif isinstance(expr, ThisExpr):
            if not self.current_class:
                self.error("'this' can only be used in class context", expr.line)
        
        elif isinstance(expr, ArrayAccessExpr):
            self.analyze_expr(expr.array)
            self.analyze_expr(expr.index)
        
        elif isinstance(expr, FieldAccessExpr):
            self.analyze_expr(expr.base)
        
        elif isinstance(expr, CallExpr):
            if expr.base:
                self.analyze_expr(expr.base)
            else:
                # Function call
                func = self.current_scope.lookup(expr.fn_name)
                if not func:
                    self.error(f"Undefined function: {expr.fn_name}", expr.line)
            
            for actual in expr.actuals:
                self.analyze_expr(actual)
        
        elif isinstance(expr, NewArrayExpr):
            self.analyze_expr(expr.size)
        
        elif isinstance(expr, AssignExpr):
            self.analyze_expr(expr.lvalue)
            self.analyze_expr(expr.rvalue)
        
        elif isinstance(expr, UnaryExpr):
            self.analyze_expr(expr.operand)
        
        elif isinstance(expr, BinaryExpr):
            self.analyze_expr(expr.left)
            self.analyze_expr(expr.right)
