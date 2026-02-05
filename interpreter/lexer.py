"""Lexer for the Decaf programming language."""

import re
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional, Any


class TokenType(Enum):
    # Keywords
    VOID = auto()
    INT = auto()
    DOUBLE = auto()
    BOOL = auto()
    STRING = auto()
    CLASS = auto()
    INTERFACE = auto()
    NULL = auto()
    THIS = auto()
    EXTENDS = auto()
    IMPLEMENTS = auto()
    FOR = auto()
    WHILE = auto()
    IF = auto()
    ELSE = auto()
    RETURN = auto()
    BREAK = auto()
    NEW = auto()
    NEWARRAY = auto()
    PRINT = auto()
    READINTEGER = auto()
    READLINE = auto()
    
    # Literals
    INT_LITERAL = auto()
    DOUBLE_LITERAL = auto()
    BOOL_LITERAL = auto()
    STRING_LITERAL = auto()
    
    # Identifiers
    IDENTIFIER = auto()
    
    # Operators
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    MODULO = auto()
    LESS = auto()
    LESS_EQUAL = auto()
    GREATER = auto()
    GREATER_EQUAL = auto()
    EQUAL = auto()
    NOT_EQUAL = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    ASSIGN = auto()
    
    # Delimiters
    SEMICOLON = auto()
    COMMA = auto()
    DOT = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    LBRACE = auto()
    RBRACE = auto()
    
    # Special
    EOF = auto()


@dataclass
class Token:
    type: TokenType
    value: Any
    line: int
    column: int


class Lexer:
    KEYWORDS = {
        'void': TokenType.VOID,
        'int': TokenType.INT,
        'double': TokenType.DOUBLE,
        'bool': TokenType.BOOL,
        'string': TokenType.STRING,
        'class': TokenType.CLASS,
        'interface': TokenType.INTERFACE,
        'null': TokenType.NULL,
        'this': TokenType.THIS,
        'extends': TokenType.EXTENDS,
        'implements': TokenType.IMPLEMENTS,
        'for': TokenType.FOR,
        'while': TokenType.WHILE,
        'if': TokenType.IF,
        'else': TokenType.ELSE,
        'return': TokenType.RETURN,
        'break': TokenType.BREAK,
        'New': TokenType.NEW,
        'NewArray': TokenType.NEWARRAY,
        'Print': TokenType.PRINT,
        'ReadInteger': TokenType.READINTEGER,
        'ReadLine': TokenType.READLINE,
        'true': TokenType.BOOL_LITERAL,
        'false': TokenType.BOOL_LITERAL,
    }
    
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
    
    def error(self, msg: str):
        raise SyntaxError(f"Lexer error at line {self.line}, column {self.column}: {msg}")
    
    def peek(self, offset: int = 0) -> Optional[str]:
        pos = self.pos + offset
        if pos < len(self.source):
            return self.source[pos]
        return None
    
    def advance(self) -> Optional[str]:
        if self.pos >= len(self.source):
            return None
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch
    
    def skip_whitespace(self):
        while self.peek() and self.peek() in ' \t\n\r':
            self.advance()
    
    def skip_comment(self):
        if self.peek() == '/' and self.peek(1) == '/':
            # Single-line comment
            while self.peek() and self.peek() != '\n':
                self.advance()
            if self.peek() == '\n':
                self.advance()
            return True
        elif self.peek() == '/' and self.peek(1) == '*':
            # Multi-line comment
            self.advance()  # /
            self.advance()  # *
            while True:
                if self.peek() is None:
                    self.error("Unterminated comment")
                if self.peek() == '*' and self.peek(1) == '/':
                    self.advance()  # *
                    self.advance()  # /
                    break
                self.advance()
            return True
        return False
    
    def read_string_literal(self) -> str:
        result = []
        self.advance()  # Opening quote
        
        while True:
            ch = self.peek()
            if ch is None:
                self.error("Unterminated string literal")
            if ch == '"':
                self.advance()
                break
            if ch == '\\':
                self.advance()
                next_ch = self.peek()
                if next_ch == 'n':
                    result.append('\n')
                    self.advance()
                elif next_ch == 't':
                    result.append('\t')
                    self.advance()
                elif next_ch == '"':
                    result.append('"')
                    self.advance()
                elif next_ch == '\\':
                    result.append('\\')
                    self.advance()
                else:
                    result.append(next_ch if next_ch else '')
                    if next_ch:
                        self.advance()
            else:
                result.append(ch)
                self.advance()
        
        return ''.join(result)
    
    def read_number(self) -> Token:
        start_line = self.line
        start_column = self.column
        num_str = []
        
        while self.peek() and (self.peek().isdigit() or self.peek() == '.'):
            num_str.append(self.peek())
            self.advance()
        
        num_text = ''.join(num_str)
        
        if '.' in num_text:
            return Token(TokenType.DOUBLE_LITERAL, float(num_text), start_line, start_column)
        else:
            return Token(TokenType.INT_LITERAL, int(num_text), start_line, start_column)
    
    def read_identifier(self) -> Token:
        start_line = self.line
        start_column = self.column
        ident = []
        
        while self.peek() and (self.peek().isalnum() or self.peek() == '_'):
            ident.append(self.peek())
            self.advance()
        
        ident_str = ''.join(ident)
        
        # Check if it's a keyword
        if ident_str in self.KEYWORDS:
            token_type = self.KEYWORDS[ident_str]
            value = ident_str
            if token_type == TokenType.BOOL_LITERAL:
                value = (ident_str == 'true')
            return Token(token_type, value, start_line, start_column)
        
        return Token(TokenType.IDENTIFIER, ident_str, start_line, start_column)
    
    def tokenize(self) -> List[Token]:
        while self.pos < len(self.source):
            self.skip_whitespace()
            
            if self.pos >= len(self.source):
                break
            
            # Skip comments
            if self.skip_comment():
                continue
            
            start_line = self.line
            start_column = self.column
            ch = self.peek()
            
            # String literals
            if ch == '"':
                string_val = self.read_string_literal()
                self.tokens.append(Token(TokenType.STRING_LITERAL, string_val, start_line, start_column))
                continue
            
            # Numbers
            if ch.isdigit():
                self.tokens.append(self.read_number())
                continue
            
            # Identifiers and keywords
            if ch.isalpha() or ch == '_':
                self.tokens.append(self.read_identifier())
                continue
            
            # Two-character operators
            if ch == '=' and self.peek(1) == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.EQUAL, '==', start_line, start_column))
                continue
            
            if ch == '!' and self.peek(1) == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.NOT_EQUAL, '!=', start_line, start_column))
                continue
            
            if ch == '<' and self.peek(1) == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.LESS_EQUAL, '<=', start_line, start_column))
                continue
            
            if ch == '>' and self.peek(1) == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.GREATER_EQUAL, '>=', start_line, start_column))
                continue
            
            if ch == '&' and self.peek(1) == '&':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.AND, '&&', start_line, start_column))
                continue
            
            if ch == '|' and self.peek(1) == '|':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.OR, '||', start_line, start_column))
                continue
            
            # Single-character operators and delimiters
            single_char_tokens = {
                '+': TokenType.PLUS,
                '-': TokenType.MINUS,
                '*': TokenType.MULTIPLY,
                '/': TokenType.DIVIDE,
                '%': TokenType.MODULO,
                '<': TokenType.LESS,
                '>': TokenType.GREATER,
                '!': TokenType.NOT,
                '=': TokenType.ASSIGN,
                ';': TokenType.SEMICOLON,
                ',': TokenType.COMMA,
                '.': TokenType.DOT,
                '(': TokenType.LPAREN,
                ')': TokenType.RPAREN,
                '[': TokenType.LBRACKET,
                ']': TokenType.RBRACKET,
                '{': TokenType.LBRACE,
                '}': TokenType.RBRACE,
            }
            
            if ch in single_char_tokens:
                self.advance()
                self.tokens.append(Token(single_char_tokens[ch], ch, start_line, start_column))
                continue
            
            self.error(f"Unexpected character: '{ch}'")
        
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens
