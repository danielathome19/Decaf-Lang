"""Unit tests for the Decaf lexer/tokenizer."""

import unittest
from interpreter.lexer import Lexer, TokenType, Token


class TestLexerKeywords(unittest.TestCase):
    """Test tokenization of all keywords."""
    
    def test_type_keywords(self):
        """Test void, int, double, bool, string keywords."""
        source = "void int double bool string"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.VOID, TokenType.INT, TokenType.DOUBLE,
            TokenType.BOOL, TokenType.STRING, TokenType.EOF
        ]
        
        self.assertEqual(len(tokens), len(expected_types))
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_class_keywords(self):
        """Test class, interface, extends, implements keywords."""
        source = "class interface extends implements"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.CLASS, TokenType.INTERFACE,
            TokenType.EXTENDS, TokenType.IMPLEMENTS, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_control_flow_keywords(self):
        """Test if, else, while, for, break, return keywords."""
        source = "if else while for break return"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.IF, TokenType.ELSE, TokenType.WHILE,
            TokenType.FOR, TokenType.BREAK, TokenType.RETURN, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_special_keywords(self):
        """Test null, this, New, NewArray keywords."""
        source = "null this New NewArray"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.NULL, TokenType.THIS, TokenType.NEW,
            TokenType.NEWARRAY, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_builtin_functions(self):
        """Test Print, ReadInteger, ReadLine keywords."""
        source = "Print ReadInteger ReadLine"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.PRINT, TokenType.READINTEGER,
            TokenType.READLINE, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)


class TestLexerOperators(unittest.TestCase):
    """Test tokenization of all operators."""
    
    def test_arithmetic_operators(self):
        """Test +, -, *, /, % operators."""
        source = "+ - * / %"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.PLUS, TokenType.MINUS, TokenType.MULTIPLY,
            TokenType.DIVIDE, TokenType.MODULO, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_comparison_operators(self):
        """Test <, <=, >, >=, ==, != operators."""
        source = "< <= > >= == !="
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.LESS, TokenType.LESS_EQUAL, TokenType.GREATER,
            TokenType.GREATER_EQUAL, TokenType.EQUAL, TokenType.NOT_EQUAL,
            TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_logical_operators(self):
        """Test &&, ||, ! operators."""
        source = "&& || !"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.AND, TokenType.OR, TokenType.NOT, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_assignment_operator(self):
        """Test = operator."""
        source = "="
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.ASSIGN)
    
    def test_operator_precedence_no_space(self):
        """Test operators without spaces."""
        source = "a<=b&&c>=d||e!=f"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.IDENTIFIER, TokenType.LESS_EQUAL, TokenType.IDENTIFIER,
            TokenType.AND, TokenType.IDENTIFIER, TokenType.GREATER_EQUAL,
            TokenType.IDENTIFIER, TokenType.OR, TokenType.IDENTIFIER,
            TokenType.NOT_EQUAL, TokenType.IDENTIFIER, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)


class TestLexerDelimiters(unittest.TestCase):
    """Test tokenization of all delimiters."""
    
    def test_parentheses(self):
        """Test ( and ) delimiters."""
        source = "( )"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.LPAREN)
        self.assertEqual(tokens[1].type, TokenType.RPAREN)
    
    def test_braces(self):
        """Test { and } delimiters."""
        source = "{ }"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.LBRACE)
        self.assertEqual(tokens[1].type, TokenType.RBRACE)
    
    def test_brackets(self):
        """Test [ and ] delimiters."""
        source = "[ ]"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.LBRACKET)
        self.assertEqual(tokens[1].type, TokenType.RBRACKET)
    
    def test_semicolon_comma_dot(self):
        """Test ;, ,, . delimiters."""
        source = "; , ."
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.SEMICOLON)
        self.assertEqual(tokens[1].type, TokenType.COMMA)
        self.assertEqual(tokens[2].type, TokenType.DOT)


class TestLexerLiterals(unittest.TestCase):
    """Test tokenization of literals."""
    
    def test_integer_literals(self):
        """Test integer literal tokenization."""
        source = "0 42 123456"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.INT_LITERAL)
        self.assertEqual(tokens[0].value, 0)
        self.assertEqual(tokens[1].type, TokenType.INT_LITERAL)
        self.assertEqual(tokens[1].value, 42)
        self.assertEqual(tokens[2].type, TokenType.INT_LITERAL)
        self.assertEqual(tokens[2].value, 123456)
    
    def test_double_literals(self):
        """Test double literal tokenization."""
        source = "3.14 0.5 123.456"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.DOUBLE_LITERAL)
        self.assertAlmostEqual(tokens[0].value, 3.14)
        self.assertEqual(tokens[1].type, TokenType.DOUBLE_LITERAL)
        self.assertAlmostEqual(tokens[1].value, 0.5)
        self.assertEqual(tokens[2].type, TokenType.DOUBLE_LITERAL)
        self.assertAlmostEqual(tokens[2].value, 123.456)
    
    def test_boolean_literals(self):
        """Test boolean literal tokenization."""
        source = "true false"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.BOOL_LITERAL)
        self.assertEqual(tokens[0].value, True)
        self.assertEqual(tokens[1].type, TokenType.BOOL_LITERAL)
        self.assertEqual(tokens[1].value, False)
    
    def test_string_literals(self):
        """Test string literal tokenization."""
        source = '"hello" "world" "hello world"'
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.STRING_LITERAL)
        self.assertEqual(tokens[0].value, "hello")
        self.assertEqual(tokens[1].type, TokenType.STRING_LITERAL)
        self.assertEqual(tokens[1].value, "world")
        self.assertEqual(tokens[2].type, TokenType.STRING_LITERAL)
        self.assertEqual(tokens[2].value, "hello world")
    
    def test_string_escape_sequences(self):
        """Test string escape sequences."""
        source = r'"hello\nworld" "tab\there" "quote\"test" "backslash\\"'
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].value, "hello\nworld")
        self.assertEqual(tokens[1].value, "tab\there")
        self.assertEqual(tokens[2].value, 'quote"test')
        self.assertEqual(tokens[3].value, "backslash\\")
    
    def test_empty_string(self):
        """Test empty string literal."""
        source = '""'
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.STRING_LITERAL)
        self.assertEqual(tokens[0].value, "")


class TestLexerIdentifiers(unittest.TestCase):
    """Test identifier tokenization."""
    
    def test_simple_identifiers(self):
        """Test simple identifier tokenization."""
        source = "a foo bar123 _test test_var"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_names = ["a", "foo", "bar123", "_test", "test_var"]
        
        for i, name in enumerate(expected_names):
            self.assertEqual(tokens[i].type, TokenType.IDENTIFIER)
            self.assertEqual(tokens[i].value, name)
    
    def test_identifier_vs_keyword(self):
        """Test that identifiers are distinguished from keywords."""
        source = "ifx intValue whileLoop className"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        for i in range(4):
            self.assertEqual(tokens[i].type, TokenType.IDENTIFIER)


class TestLexerComments(unittest.TestCase):
    """Test comment handling."""
    
    def test_single_line_comment(self):
        """Test single-line comment."""
        source = "int x; // this is a comment\nint y;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.INT, TokenType.IDENTIFIER, TokenType.SEMICOLON,
            TokenType.INT, TokenType.IDENTIFIER, TokenType.SEMICOLON,
            TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_multi_line_comment(self):
        """Test multi-line comment."""
        source = "int x; /* this is\na multi-line\ncomment */ int y;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.INT, TokenType.IDENTIFIER, TokenType.SEMICOLON,
            TokenType.INT, TokenType.IDENTIFIER, TokenType.SEMICOLON,
            TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_nested_comments(self):
        """Test comment at end of file."""
        source = "int x; // comment at end"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.INT, TokenType.IDENTIFIER, TokenType.SEMICOLON,
            TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_comment_with_operators(self):
        """Test that operators in comments are ignored."""
        source = "int x; // + - * / %\nint y;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        # Should only see tokens before and after comment
        self.assertEqual(tokens[0].type, TokenType.INT)
        self.assertEqual(tokens[3].type, TokenType.INT)


class TestLexerErrorCases(unittest.TestCase):
    """Test error detection."""
    
    def test_unterminated_string(self):
        """Test error on unterminated string."""
        source = '"hello world'
        lexer = Lexer(source)
        
        with self.assertRaises(SyntaxError) as context:
            lexer.tokenize()
        self.assertIn("Unterminated string", str(context.exception))
    
    def test_unterminated_multiline_comment(self):
        """Test error on unterminated multi-line comment."""
        source = "int x; /* this comment never ends"
        lexer = Lexer(source)
        
        with self.assertRaises(SyntaxError) as context:
            lexer.tokenize()
        self.assertIn("Unterminated comment", str(context.exception))
    
    def test_invalid_character(self):
        """Test error on invalid character."""
        source = "int x @ y;"
        lexer = Lexer(source)
        
        with self.assertRaises(SyntaxError) as context:
            lexer.tokenize()
        self.assertIn("Unexpected character", str(context.exception))


class TestLexerLineColumnTracking(unittest.TestCase):
    """Test line and column tracking."""
    
    def test_line_tracking(self):
        """Test that line numbers are tracked correctly."""
        source = "int x;\nint y;\nint z;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        # Check line numbers
        self.assertEqual(tokens[0].line, 1)  # int
        self.assertEqual(tokens[1].line, 1)  # x
        self.assertEqual(tokens[3].line, 2)  # int (second line)
        self.assertEqual(tokens[6].line, 3)  # int (third line)
    
    def test_column_tracking(self):
        """Test that column numbers are tracked correctly."""
        source = "int x;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].column, 1)  # int starts at column 1
        self.assertEqual(tokens[1].column, 5)  # x starts at column 5
        self.assertEqual(tokens[2].column, 6)  # ; starts at column 6
    
    def test_multiline_tracking(self):
        """Test line/column tracking across multiple lines."""
        source = "int x;\n  int y;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[3].line, 2)
        self.assertEqual(tokens[3].column, 3)  # int starts at column 3 (after 2 spaces)


class TestLexerComplexPrograms(unittest.TestCase):
    """Test tokenization of complex program fragments."""
    
    def test_function_declaration(self):
        """Test tokenizing a function declaration."""
        source = "int Add(int a, int b) { return a + b; }"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.INT, TokenType.IDENTIFIER, TokenType.LPAREN,
            TokenType.INT, TokenType.IDENTIFIER, TokenType.COMMA,
            TokenType.INT, TokenType.IDENTIFIER, TokenType.RPAREN,
            TokenType.LBRACE, TokenType.RETURN, TokenType.IDENTIFIER,
            TokenType.PLUS, TokenType.IDENTIFIER, TokenType.SEMICOLON,
            TokenType.RBRACE, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_class_declaration(self):
        """Test tokenizing a class declaration."""
        source = "class Dog extends Animal { int age; }"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.CLASS, TokenType.IDENTIFIER, TokenType.EXTENDS,
            TokenType.IDENTIFIER, TokenType.LBRACE, TokenType.INT,
            TokenType.IDENTIFIER, TokenType.SEMICOLON, TokenType.RBRACE,
            TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_array_operations(self):
        """Test tokenizing array operations."""
        source = "int[] a; a[0] = 5;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        expected_types = [
            TokenType.INT, TokenType.LBRACKET, TokenType.RBRACKET,
            TokenType.IDENTIFIER, TokenType.SEMICOLON,
            TokenType.IDENTIFIER, TokenType.LBRACKET, TokenType.INT_LITERAL,
            TokenType.RBRACKET, TokenType.ASSIGN, TokenType.INT_LITERAL,
            TokenType.SEMICOLON, TokenType.EOF
        ]
        
        for token, expected in zip(tokens, expected_types):
            self.assertEqual(token.type, expected)
    
    def test_complex_expression(self):
        """Test tokenizing a complex expression."""
        source = "result = (a + b) * c - d / e % f;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.IDENTIFIER)
        self.assertEqual(tokens[1].type, TokenType.ASSIGN)
        self.assertEqual(tokens[2].type, TokenType.LPAREN)
        # Verify operators are present
        self.assertIn(TokenType.PLUS, [t.type for t in tokens])
        self.assertIn(TokenType.MULTIPLY, [t.type for t in tokens])
        self.assertIn(TokenType.MINUS, [t.type for t in tokens])
        self.assertIn(TokenType.DIVIDE, [t.type for t in tokens])
        self.assertIn(TokenType.MODULO, [t.type for t in tokens])


class TestLexerEdgeCases(unittest.TestCase):
    """Test edge cases."""
    
    def test_empty_source(self):
        """Test tokenizing empty source."""
        source = ""
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(len(tokens), 1)
        self.assertEqual(tokens[0].type, TokenType.EOF)
    
    def test_only_whitespace(self):
        """Test tokenizing only whitespace."""
        source = "   \n\t\n  "
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(len(tokens), 1)
        self.assertEqual(tokens[0].type, TokenType.EOF)
    
    def test_only_comments(self):
        """Test tokenizing only comments."""
        source = "// comment 1\n/* comment 2 */"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(len(tokens), 1)
        self.assertEqual(tokens[0].type, TokenType.EOF)
    
    def test_consecutive_operators(self):
        """Test consecutive operators."""
        source = "++--**"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        # Should parse as separate operators
        self.assertEqual(tokens[0].type, TokenType.PLUS)
        self.assertEqual(tokens[1].type, TokenType.PLUS)
        self.assertEqual(tokens[2].type, TokenType.MINUS)
        self.assertEqual(tokens[3].type, TokenType.MINUS)
        self.assertEqual(tokens[4].type, TokenType.MULTIPLY)
        self.assertEqual(tokens[5].type, TokenType.MULTIPLY)


if __name__ == '__main__':
    unittest.main()
