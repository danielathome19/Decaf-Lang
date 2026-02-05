"""AST node definitions for the Decaf programming language."""

from dataclasses import dataclass, field
from typing import List, Optional, Any


class ASTNode:
    def __init__(self, line: int = 0):
        self.line = line


# Types
class Type(ASTNode):
    pass


class NamedType(Type):
    def __init__(self, name: str, line: int = 0):
        super().__init__(line)
        self.name = name


class ArrayType(Type):
    def __init__(self, element_type: Type, line: int = 0):
        super().__init__(line)
        self.element_type = element_type


# Program structure
class Program(ASTNode):
    def __init__(self, declarations: List['Decl'], line: int = 0):
        super().__init__(line)
        self.declarations = declarations


class Decl(ASTNode):
    pass


class VarDecl(Decl):
    def __init__(self, type: Type, name: str, line: int = 0):
        super().__init__(line)
        self.type = type
        self.name = name


class FunctionDecl(Decl):
    def __init__(self, return_type: Type, name: str, formals: List[VarDecl], 
                 body: Optional['StmtBlock'], line: int = 0):
        super().__init__(line)
        self.return_type = return_type
        self.name = name
        self.formals = formals
        self.body = body


class ClassDecl(Decl):
    def __init__(self, name: str, extends: Optional[str], implements: List[str],
                 fields: List[VarDecl], methods: List[FunctionDecl], line: int = 0):
        super().__init__(line)
        self.name = name
        self.extends = extends
        self.implements = implements
        self.fields = fields
        self.methods = methods


class InterfaceDecl(Decl):
    def __init__(self, name: str, methods: List[FunctionDecl], line: int = 0):
        super().__init__(line)
        self.name = name
        self.methods = methods


# Statements
class Stmt(ASTNode):
    pass


class StmtBlock(Stmt):
    def __init__(self, var_decls: List[VarDecl], stmts: List[Stmt], line: int = 0):
        super().__init__(line)
        self.var_decls = var_decls
        self.stmts = stmts


class IfStmt(Stmt):
    def __init__(self, test: 'Expr', then_stmt: Stmt, else_stmt: Optional[Stmt], line: int = 0):
        super().__init__(line)
        self.test = test
        self.then_stmt = then_stmt
        self.else_stmt = else_stmt


class WhileStmt(Stmt):
    def __init__(self, test: 'Expr', body: Stmt, line: int = 0):
        super().__init__(line)
        self.test = test
        self.body = body


class ForStmt(Stmt):
    def __init__(self, init: Optional['Expr'], test: Optional['Expr'], 
                 update: Optional['Expr'], body: Stmt, line: int = 0):
        super().__init__(line)
        self.init = init
        self.test = test
        self.update = update
        self.body = body


class BreakStmt(Stmt):
    pass


class ReturnStmt(Stmt):
    def __init__(self, expr: Optional['Expr'], line: int = 0):
        super().__init__(line)
        self.expr = expr


class PrintStmt(Stmt):
    def __init__(self, exprs: List['Expr'], line: int = 0):
        super().__init__(line)
        self.exprs = exprs


class ExprStmt(Stmt):
    def __init__(self, expr: 'Expr', line: int = 0):
        super().__init__(line)
        self.expr = expr


# Expressions
class Expr(ASTNode):
    pass


class IntConstant(Expr):
    def __init__(self, value: int, line: int = 0):
        super().__init__(line)
        self.value = value


class DoubleConstant(Expr):
    def __init__(self, value: float, line: int = 0):
        super().__init__(line)
        self.value = value


class BoolConstant(Expr):
    def __init__(self, value: bool, line: int = 0):
        super().__init__(line)
        self.value = value


class StringConstant(Expr):
    def __init__(self, value: str, line: int = 0):
        super().__init__(line)
        self.value = value


class NullConstant(Expr):
    pass


class VarExpr(Expr):
    def __init__(self, name: str, line: int = 0):
        super().__init__(line)
        self.name = name


class ThisExpr(Expr):
    pass


class ArrayAccessExpr(Expr):
    def __init__(self, array: Expr, index: Expr, line: int = 0):
        super().__init__(line)
        self.array = array
        self.index = index


class FieldAccessExpr(Expr):
    def __init__(self, base: Expr, field_name: str, line: int = 0):
        super().__init__(line)
        self.base = base
        self.field_name = field_name


class CallExpr(Expr):
    def __init__(self, base: Optional[Expr], fn_name: str, actuals: List[Expr], line: int = 0):
        super().__init__(line)
        self.base = base
        self.fn_name = fn_name
        self.actuals = actuals


class NewExpr(Expr):
    def __init__(self, class_name: str, line: int = 0):
        super().__init__(line)
        self.class_name = class_name


class NewArrayExpr(Expr):
    def __init__(self, size: Expr, element_type: Type, line: int = 0):
        super().__init__(line)
        self.size = size
        self.element_type = element_type


class ReadIntegerExpr(Expr):
    pass


class ReadLineExpr(Expr):
    pass


class AssignExpr(Expr):
    def __init__(self, lvalue: Expr, rvalue: Expr, line: int = 0):
        super().__init__(line)
        self.lvalue = lvalue
        self.rvalue = rvalue


class UnaryExpr(Expr):
    def __init__(self, op: str, operand: Expr, line: int = 0):
        super().__init__(line)
        self.op = op
        self.operand = operand


class BinaryExpr(Expr):
    def __init__(self, left: Expr, op: str, right: Expr, line: int = 0):
        super().__init__(line)
        self.left = left
        self.op = op
        self.right = right
