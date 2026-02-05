"""Integration test for demo.dcaf file."""

import unittest
import sys
import os
from io import StringIO
from interpreter.lexer import Lexer
from interpreter.parser import Parser
from interpreter.semantic_analyzer import SemanticAnalyzer
from interpreter.interpreter import Interpreter


class TestDemoIntegration(unittest.TestCase):
    """Integration test with demo.dcaf."""
    
    def setUp(self):
        """Load demo.dcaf file."""
        demo_path = os.path.join(os.path.dirname(__file__), '..', 'demo.dcaf')
        with open(demo_path, 'r') as f:
            self.demo_source = f.read()
    
    def test_demo_parses_successfully(self):
        """Test that demo.dcaf parses without errors."""
        lexer = Lexer(self.demo_source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        
        # Should not raise an exception
        self.assertIsNotNone(program)
        self.assertGreater(len(program.declarations), 0)
    
    def test_demo_semantic_analysis(self):
        """Test that demo.dcaf passes semantic analysis."""
        lexer = Lexer(self.demo_source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        
        analyzer = SemanticAnalyzer(program)
        # Should not raise an exception
        analyzer.analyze()
    
    def test_demo_runs_successfully(self):
        """Test that demo.dcaf runs without runtime errors."""
        # Provide mock input for ReadInteger and ReadLine
        input_data = "5\ntest input\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Verify that output was produced
            self.assertGreater(len(output), 0)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_global_variables(self):
        """Test that demo.dcaf properly uses global variables."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Check that gDebug and gBanner are used
            self.assertIn("Decaf demo", output)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_class_instantiation(self):
        """Test that demo.dcaf creates and uses class instances."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Check for Dog class method calls
            self.assertIn("Woof", output)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_inheritance(self):
        """Test that demo.dcaf demonstrates inheritance properly."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Dog extends Animal, so Dog.Speak() should be called
            # and produce "Woof" instead of "Animal noise"
            output_lines = output.strip().split('\n')
            woof_count = sum(1 for line in output_lines if 'Woof' in line)
            self.assertGreaterEqual(woof_count, 1)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_interface_implementation(self):
        """Test that demo.dcaf demonstrates interface implementation."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Check that interface method calls work
            # DescribeTwice should call Describe() twice
            self.assertIn("Dog", output)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_arrays(self):
        """Test that demo.dcaf uses arrays correctly."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Check for array-related output
            # Sum of squares of 0..4 is 0+1+4+9+16 = 30
            self.assertIn("Sum of squares", output)
            self.assertIn("30", output)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_control_flow(self):
        """Test that demo.dcaf uses control flow correctly."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Check for loop output (loop i: 0, 1, 2)
            self.assertIn("loop i:", output)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_break_statement(self):
        """Test that demo.dcaf uses break statement correctly."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Break statement should limit loop to i: 0, 1, 2
            lines = output.strip().split('\n')
            loop_lines = [line for line in lines if 'loop i:' in line]
            # Should have exactly 3 loop iterations
            self.assertEqual(len(loop_lines), 3)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_null_handling(self):
        """Test that demo.dcaf handles null correctly."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Check for null comparison output (should print True)
            self.assertIn("true", output)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_scoping(self):
        """Test that demo.dcaf demonstrates scoping correctly."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # ScopeDemo(10) should print 999 (inner scope) and 11 (outer scope)
            lines = output.strip().split('\n')
            # Find the scope demo output
            scope_outputs = []
            for i, line in enumerate(lines):
                if line == "999":
                    if i + 1 < len(lines) and lines[i + 1] == "11":
                        scope_outputs = [lines[i], lines[i + 1]]
                        break
            self.assertEqual(scope_outputs, ["999", "11"])
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_boolean_operations(self):
        """Test that demo.dcaf uses boolean operations correctly."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # PrintBoolTable(true, false) should output specific boolean results
            self.assertIn("Bool table", output)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_user_input(self):
        """Test that demo.dcaf reads user input correctly."""
        input_data = "5\ntest input line\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Check that user input is echoed back
            self.assertIn("You typed:", output)
            self.assertIn("test input line", output)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_2d_arrays(self):
        """Test that demo.dcaf uses 2D arrays correctly."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Check for triangular matrix output
            # mat[3][0] should be 1, mat[3][3] should be 1 (c <= r)
            lines = output.strip().split('\n')
            # Find the matrix output section
            for i, line in enumerate(lines):
                if 'mat[3][0], mat[3][3]' in line:
                    if i + 2 < len(lines):
                        self.assertEqual(lines[i + 1], "1")
                        self.assertEqual(lines[i + 2], "1")
                        break
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_method_override(self):
        """Test that demo.dcaf demonstrates method override with dynamic dispatch."""
        input_data = "5\ntest\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # When Dog is upcast to Animal and Speak() is called,
            # it should still call Dog.Speak() (dynamic dispatch)
            lines = output.strip().split('\n')
            woof_count = sum(1 for line in lines if 'Woof' in line)
            # Should have at least 2 "Woof" (one direct, one via baseRef)
            self.assertGreaterEqual(woof_count, 2)
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin
    
    def test_demo_all_features(self):
        """Integration test verifying all major features work together."""
        input_data = "3\nHello from test\n"
        
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(self.demo_source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            
            # Verify key features are demonstrated
            feature_indicators = [
                "Decaf demo",           # Global variables
                "Sum of squares",       # Arrays and functions
                "Woof",                 # Classes and inheritance
                "Dog",                  # Interface implementation
                "loop i:",              # Control flow
                "true",                 # Boolean operations and null
                "You typed:",           # User input
                "999",                  # Scoping
            ]
            
            for indicator in feature_indicators:
                self.assertIn(indicator, output, 
                            f"Feature indicator '{indicator}' not found in output")
            
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


if __name__ == '__main__':
    unittest.main()
