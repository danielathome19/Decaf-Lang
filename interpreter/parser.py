"""Parser for the Decaf programming language."""

from typing import List, Optional
from .lexer import Token, TokenType, Lexer
from .ast_nodes import *


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def error(self, msg: str):
        token = self.current()
        raise SyntaxError(f"Parse error at line {token.line}: {msg}")
    
    def current(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]
    
    def peek(self, offset: int = 0) -> Token:
        pos = self.pos + offset
        if pos < len(self.tokens):
            return self.tokens[pos]
        return self.tokens[-1]
    
    def advance(self) -> Token:
        token = self.current()
        if token.type != TokenType.EOF:
            self.pos += 1
        return token
    
    def match(self, *types: TokenType) -> bool:
        return self.current().type in types
    
    def expect(self, token_type: TokenType) -> Token:
        if not self.match(token_type):
            self.error(f"Expected {token_type}, got {self.current().type}")
        return self.advance()
    
    def parse(self) -> Program:
        declarations = []
        while not self.match(TokenType.EOF):
            declarations.append(self.parse_declaration())
        return Program(declarations=declarations, line=1)
    
    def parse_declaration(self) -> Decl:
        if self.match(TokenType.CLASS):
            return self.parse_class_decl()
        elif self.match(TokenType.INTERFACE):
            return self.parse_interface_decl()
        else:
            # Variable or function declaration
            return self.parse_var_or_function_decl()
    
    def parse_class_decl(self) -> ClassDecl:
        line = self.current().line
        self.expect(TokenType.CLASS)
        name = self.expect(TokenType.IDENTIFIER).value
        
        extends = None
        if self.match(TokenType.EXTENDS):
            self.advance()
            extends = self.expect(TokenType.IDENTIFIER).value
        
        implements = []
        if self.match(TokenType.IMPLEMENTS):
            self.advance()
            implements.append(self.expect(TokenType.IDENTIFIER).value)
            while self.match(TokenType.COMMA):
                self.advance()
                implements.append(self.expect(TokenType.IDENTIFIER).value)
        
        self.expect(TokenType.LBRACE)
        
        fields = []
        methods = []
        
        while not self.match(TokenType.RBRACE):
            member = self.parse_var_or_function_decl()
            if isinstance(member, VarDecl):
                fields.append(member)
            else:
                methods.append(member)
        
        self.expect(TokenType.RBRACE)
        
        return ClassDecl(name=name, extends=extends, implements=implements,
                        fields=fields, methods=methods, line=line)
    
    def parse_interface_decl(self) -> InterfaceDecl:
        line = self.current().line
        self.expect(TokenType.INTERFACE)
        name = self.expect(TokenType.IDENTIFIER).value
        
        self.expect(TokenType.LBRACE)
        
        methods = []
        while not self.match(TokenType.RBRACE):
            methods.append(self.parse_function_prototype())
        
        self.expect(TokenType.RBRACE)
        
        return InterfaceDecl(name=name, methods=methods, line=line)
    
    def parse_function_prototype(self) -> FunctionDecl:
        line = self.current().line
        return_type = self.parse_type()
        name = self.expect(TokenType.IDENTIFIER).value
        
        self.expect(TokenType.LPAREN)
        formals = self.parse_formals()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.SEMICOLON)
        
        return FunctionDecl(return_type=return_type, name=name,
                          formals=formals, body=None, line=line)
    
    def parse_var_or_function_decl(self) -> Decl:
        line = self.current().line
        decl_type = self.parse_type()
        name = self.expect(TokenType.IDENTIFIER).value
        
        if self.match(TokenType.LPAREN):
            # Function declaration
            self.advance()
            formals = self.parse_formals()
            self.expect(TokenType.RPAREN)
            body = self.parse_stmt_block()
            return FunctionDecl(return_type=decl_type, name=name,
                              formals=formals, body=body, line=line)
        else:
            # Variable declaration
            self.expect(TokenType.SEMICOLON)
            return VarDecl(type=decl_type, name=name, line=line)
    
    def parse_formals(self) -> List[VarDecl]:
        formals = []
        if not self.match(TokenType.RPAREN):
            formals.append(self.parse_formal())
            while self.match(TokenType.COMMA):
                self.advance()
                formals.append(self.parse_formal())
        return formals
    
    def parse_formal(self) -> VarDecl:
        line = self.current().line
        param_type = self.parse_type()
        name = self.expect(TokenType.IDENTIFIER).value
        return VarDecl(type=param_type, name=name, line=line)
    
    def parse_type(self) -> Type:
        line = self.current().line
        
        if self.match(TokenType.INT, TokenType.DOUBLE, TokenType.BOOL,
                     TokenType.STRING, TokenType.VOID):
            type_name = self.advance().value
            base_type = NamedType(name=type_name, line=line)
        elif self.match(TokenType.IDENTIFIER):
            type_name = self.advance().value
            base_type = NamedType(name=type_name, line=line)
        else:
            self.error(f"Expected type, got {self.current().type}")
        
        # Handle array types
        while self.match(TokenType.LBRACKET):
            self.advance()
            self.expect(TokenType.RBRACKET)
            base_type = ArrayType(element_type=base_type, line=line)
        
        return base_type
    
    def parse_stmt_block(self) -> StmtBlock:
        line = self.current().line
        self.expect(TokenType.LBRACE)
        
        var_decls = []
        stmts = []
        
        while not self.match(TokenType.RBRACE):
            if self.is_type_start():
                var_decls.append(self.parse_var_decl())
            else:
                stmts.append(self.parse_stmt())
        
        self.expect(TokenType.RBRACE)
        
        return StmtBlock(var_decls=var_decls, stmts=stmts, line=line)
    
    def is_type_start(self) -> bool:
        if self.match(TokenType.INT, TokenType.DOUBLE, TokenType.BOOL,
                     TokenType.STRING, TokenType.VOID):
            return True
        if self.match(TokenType.IDENTIFIER):
            # Look ahead to see if it's a type or expression
            # Type would be followed by identifier
            return self.peek(1).type == TokenType.IDENTIFIER
        return False
    
    def parse_var_decl(self) -> VarDecl:
        line = self.current().line
        var_type = self.parse_type()
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.SEMICOLON)
        return VarDecl(type=var_type, name=name, line=line)
    
    def parse_stmt(self) -> Stmt:
        line = self.current().line
        
        if self.match(TokenType.LBRACE):
            return self.parse_stmt_block()
        elif self.match(TokenType.IF):
            return self.parse_if_stmt()
        elif self.match(TokenType.WHILE):
            return self.parse_while_stmt()
        elif self.match(TokenType.FOR):
            return self.parse_for_stmt()
        elif self.match(TokenType.BREAK):
            self.advance()
            self.expect(TokenType.SEMICOLON)
            return BreakStmt(line=line)
        elif self.match(TokenType.RETURN):
            return self.parse_return_stmt()
        elif self.match(TokenType.PRINT):
            return self.parse_print_stmt()
        elif self.match(TokenType.SEMICOLON):
            self.advance()
            return ExprStmt(expr=None, line=line)
        else:
            # Expression statement
            expr = self.parse_expr()
            self.expect(TokenType.SEMICOLON)
            return ExprStmt(expr=expr, line=line)
    
    def parse_if_stmt(self) -> IfStmt:
        line = self.current().line
        self.expect(TokenType.IF)
        self.expect(TokenType.LPAREN)
        test = self.parse_expr()
        self.expect(TokenType.RPAREN)
        then_stmt = self.parse_stmt()
        
        else_stmt = None
        if self.match(TokenType.ELSE):
            self.advance()
            else_stmt = self.parse_stmt()
        
        return IfStmt(test=test, then_stmt=then_stmt, else_stmt=else_stmt, line=line)
    
    def parse_while_stmt(self) -> WhileStmt:
        line = self.current().line
        self.expect(TokenType.WHILE)
        self.expect(TokenType.LPAREN)
        test = self.parse_expr()
        self.expect(TokenType.RPAREN)
        body = self.parse_stmt()
        return WhileStmt(test=test, body=body, line=line)
    
    def parse_for_stmt(self) -> ForStmt:
        line = self.current().line
        self.expect(TokenType.FOR)
        self.expect(TokenType.LPAREN)
        
        init = None
        if not self.match(TokenType.SEMICOLON):
            init = self.parse_expr()
        self.expect(TokenType.SEMICOLON)
        
        test = None
        if not self.match(TokenType.SEMICOLON):
            test = self.parse_expr()
        self.expect(TokenType.SEMICOLON)
        
        update = None
        if not self.match(TokenType.RPAREN):
            update = self.parse_expr()
        self.expect(TokenType.RPAREN)
        
        body = self.parse_stmt()
        
        return ForStmt(init=init, test=test, update=update, body=body, line=line)
    
    def parse_return_stmt(self) -> ReturnStmt:
        line = self.current().line
        self.expect(TokenType.RETURN)
        
        expr = None
        if not self.match(TokenType.SEMICOLON):
            expr = self.parse_expr()
        
        self.expect(TokenType.SEMICOLON)
        return ReturnStmt(expr=expr, line=line)
    
    def parse_print_stmt(self) -> PrintStmt:
        line = self.current().line
        self.expect(TokenType.PRINT)
        self.expect(TokenType.LPAREN)
        
        exprs = []
        exprs.append(self.parse_expr())
        while self.match(TokenType.COMMA):
            self.advance()
            exprs.append(self.parse_expr())
        
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.SEMICOLON)
        
        return PrintStmt(exprs=exprs, line=line)
    
    def parse_expr(self) -> Expr:
        return self.parse_assignment()
    
    def parse_assignment(self) -> Expr:
        line = self.current().line
        expr = self.parse_or()
        
        if self.match(TokenType.ASSIGN):
            self.advance()
            rvalue = self.parse_assignment()
            return AssignExpr(lvalue=expr, rvalue=rvalue, line=line)
        
        return expr
    
    def parse_or(self) -> Expr:
        line = self.current().line
        left = self.parse_and()
        
        while self.match(TokenType.OR):
            op = self.advance().value
            right = self.parse_and()
            left = BinaryExpr(left=left, op=op, right=right, line=line)
        
        return left
    
    def parse_and(self) -> Expr:
        line = self.current().line
        left = self.parse_equality()
        
        while self.match(TokenType.AND):
            op = self.advance().value
            right = self.parse_equality()
            left = BinaryExpr(left=left, op=op, right=right, line=line)
        
        return left
    
    def parse_equality(self) -> Expr:
        line = self.current().line
        left = self.parse_relational()
        
        while self.match(TokenType.EQUAL, TokenType.NOT_EQUAL):
            op = self.advance().value
            right = self.parse_relational()
            left = BinaryExpr(left=left, op=op, right=right, line=line)
        
        return left
    
    def parse_relational(self) -> Expr:
        line = self.current().line
        left = self.parse_additive()
        
        while self.match(TokenType.LESS, TokenType.LESS_EQUAL,
                         TokenType.GREATER, TokenType.GREATER_EQUAL):
            op = self.advance().value
            right = self.parse_additive()
            left = BinaryExpr(left=left, op=op, right=right, line=line)
        
        return left
    
    def parse_additive(self) -> Expr:
        line = self.current().line
        left = self.parse_multiplicative()
        
        while self.match(TokenType.PLUS, TokenType.MINUS):
            op = self.advance().value
            right = self.parse_multiplicative()
            left = BinaryExpr(left=left, op=op, right=right, line=line)
        
        return left
    
    def parse_multiplicative(self) -> Expr:
        line = self.current().line
        left = self.parse_unary()
        
        while self.match(TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            op = self.advance().value
            right = self.parse_unary()
            left = BinaryExpr(left=left, op=op, right=right, line=line)
        
        return left
    
    def parse_unary(self) -> Expr:
        line = self.current().line
        
        if self.match(TokenType.MINUS, TokenType.NOT):
            op = self.advance().value
            operand = self.parse_unary()
            return UnaryExpr(op=op, operand=operand, line=line)
        
        return self.parse_postfix()
    
    def parse_postfix(self) -> Expr:
        line = self.current().line
        expr = self.parse_primary()
        
        while True:
            if self.match(TokenType.LBRACKET):
                self.advance()
                index = self.parse_expr()
                self.expect(TokenType.RBRACKET)
                expr = ArrayAccessExpr(array=expr, index=index, line=line)
            elif self.match(TokenType.DOT):
                self.advance()
                if self.match(TokenType.IDENTIFIER):
                    field_name = self.advance().value
                    if self.match(TokenType.LPAREN):
                        # Method call
                        self.advance()
                        actuals = self.parse_actuals()
                        self.expect(TokenType.RPAREN)
                        expr = CallExpr(base=expr, fn_name=field_name,
                                      actuals=actuals, line=line)
                    else:
                        # Field access
                        expr = FieldAccessExpr(base=expr, field_name=field_name, line=line)
                else:
                    self.error("Expected identifier after '.'")
            else:
                break
        
        return expr
    
    def parse_primary(self) -> Expr:
        line = self.current().line
        
        # Literals
        if self.match(TokenType.INT_LITERAL):
            value = self.advance().value
            return IntConstant(value=value, line=line)
        
        if self.match(TokenType.DOUBLE_LITERAL):
            value = self.advance().value
            return DoubleConstant(value=value, line=line)
        
        if self.match(TokenType.BOOL_LITERAL):
            value = self.advance().value
            return BoolConstant(value=value, line=line)
        
        if self.match(TokenType.STRING_LITERAL):
            value = self.advance().value
            return StringConstant(value=value, line=line)
        
        if self.match(TokenType.NULL):
            self.advance()
            return NullConstant(line=line)
        
        if self.match(TokenType.THIS):
            self.advance()
            return ThisExpr(line=line)
        
        # ReadInteger
        if self.match(TokenType.READINTEGER):
            self.advance()
            self.expect(TokenType.LPAREN)
            self.expect(TokenType.RPAREN)
            return ReadIntegerExpr(line=line)
        
        # ReadLine
        if self.match(TokenType.READLINE):
            self.advance()
            self.expect(TokenType.LPAREN)
            self.expect(TokenType.RPAREN)
            return ReadLineExpr(line=line)
        
        # New
        if self.match(TokenType.NEW):
            self.advance()
            self.expect(TokenType.LPAREN)
            class_name = self.expect(TokenType.IDENTIFIER).value
            self.expect(TokenType.RPAREN)
            return NewExpr(class_name=class_name, line=line)
        
        # NewArray
        if self.match(TokenType.NEWARRAY):
            self.advance()
            self.expect(TokenType.LPAREN)
            size = self.parse_expr()
            self.expect(TokenType.COMMA)
            element_type = self.parse_type()
            self.expect(TokenType.RPAREN)
            return NewArrayExpr(size=size, element_type=element_type, line=line)
        
        # Identifier (variable or function call)
        if self.match(TokenType.IDENTIFIER):
            name = self.advance().value
            if self.match(TokenType.LPAREN):
                # Function call
                self.advance()
                actuals = self.parse_actuals()
                self.expect(TokenType.RPAREN)
                return CallExpr(base=None, fn_name=name, actuals=actuals, line=line)
            else:
                # Variable
                return VarExpr(name=name, line=line)
        
        # Parenthesized expression
        if self.match(TokenType.LPAREN):
            self.advance()
            expr = self.parse_expr()
            self.expect(TokenType.RPAREN)
            return expr
        
        self.error(f"Unexpected token in expression: {self.current().type}")
    
    def parse_actuals(self) -> List[Expr]:
        actuals = []
        if not self.match(TokenType.RPAREN):
            actuals.append(self.parse_expr())
            while self.match(TokenType.COMMA):
                self.advance()
                actuals.append(self.parse_expr())
        return actuals


def parse(source: str) -> Program:
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    return parser.parse()
