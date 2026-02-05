"""Unit tests for the Decaf runtime interpreter."""

import unittest
import sys
from io import StringIO
from interpreter.lexer import Lexer
from interpreter.parser import Parser
from interpreter.semantic_analyzer import SemanticAnalyzer
from interpreter.interpreter import Interpreter


class TestInterpreterArithmetic(unittest.TestCase):
    """Test arithmetic operations with different types."""
    
    def test_integer_addition(self):
        """Test integer addition."""
        source = """
        void main() {
            int x;
            int y;
            x = 5;
            y = 3;
            Print(x + y);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "8")
    
    def test_integer_subtraction(self):
        """Test integer subtraction."""
        source = """
        void main() {
            Print(10 - 3);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "7")
    
    def test_integer_multiplication(self):
        """Test integer multiplication."""
        source = """
        void main() {
            Print(6 * 7);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "42")
    
    def test_integer_division(self):
        """Test integer division."""
        source = """
        void main() {
            Print(15 / 3);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "5")
    
    def test_integer_modulo(self):
        """Test integer modulo."""
        source = """
        void main() {
            Print(17 % 5);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "2")
    
    def test_double_arithmetic(self):
        """Test double arithmetic."""
        source = """
        void main() {
            double x;
            x = 3.5 + 2.5;
            Print(x);
        }
        """
        output = self._run_program(source)
        self.assertIn("6", output.strip())
    
    def test_unary_minus(self):
        """Test unary minus operator."""
        source = """
        void main() {
            int x;
            x = 5;
            Print(-x);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "-5")
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterLogicalOperations(unittest.TestCase):
    """Test logical operations."""
    
    def test_and_operation(self):
        """Test && operation (no short-circuit)."""
        source = """
        void main() {
            Print(true && true);
            Print(true && false);
            Print(false && false);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "true")
        self.assertEqual(lines[1], "false")
        self.assertEqual(lines[2], "false")
    
    def test_or_operation(self):
        """Test || operation (no short-circuit)."""
        source = """
        void main() {
            Print(true || false);
            Print(false || false);
            Print(true || true);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "true")
        self.assertEqual(lines[1], "false")
        self.assertEqual(lines[2], "true")
    
    def test_not_operation(self):
        """Test ! operation."""
        source = """
        void main() {
            Print(!true);
            Print(!false);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "false")
        self.assertEqual(lines[1], "true")
    
    def test_no_short_circuit(self):
        """Test that && and || do not short-circuit."""
        source = """
        int counter;
        
        int IncrementAndReturn(int val) {
            counter = counter + 1;
            return val;
        }
        
        void main() {
            counter = 0;
            Print(false && (IncrementAndReturn(1) > 0));
            Print(counter);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        # counter should be 1, proving right side was evaluated
        self.assertEqual(lines[1], "1")
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterRelationalOperations(unittest.TestCase):
    """Test relational operations."""
    
    def test_less_than(self):
        """Test < operator."""
        source = """
        void main() {
            Print(5 < 10);
            Print(10 < 5);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "true")
        self.assertEqual(lines[1], "false")
    
    def test_less_equal(self):
        """Test <= operator."""
        source = """
        void main() {
            Print(5 <= 5);
            Print(5 <= 10);
            Print(10 <= 5);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "true")
        self.assertEqual(lines[1], "true")
        self.assertEqual(lines[2], "false")
    
    def test_greater_than(self):
        """Test > operator."""
        source = """
        void main() {
            Print(10 > 5);
            Print(5 > 10);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "true")
        self.assertEqual(lines[1], "false")
    
    def test_equality(self):
        """Test == operator."""
        source = """
        void main() {
            Print(5 == 5);
            Print(5 == 10);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "true")
        self.assertEqual(lines[1], "false")
    
    def test_inequality(self):
        """Test != operator."""
        source = """
        void main() {
            Print(5 != 10);
            Print(5 != 5);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "true")
        self.assertEqual(lines[1], "false")
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterControlFlow(unittest.TestCase):
    """Test control flow statements."""
    
    def test_if_statement_true(self):
        """Test if statement with true condition."""
        source = """
        void main() {
            if (true) Print(1);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "1")
    
    def test_if_statement_false(self):
        """Test if statement with false condition."""
        source = """
        void main() {
            if (false) Print(1);
            Print(2);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "2")
    
    def test_if_else_statement(self):
        """Test if-else statement."""
        source = """
        void main() {
            int x;
            x = 5;
            if (x > 10) Print(1);
            else Print(2);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "2")
    
    def test_while_loop(self):
        """Test while loop."""
        source = """
        void main() {
            int i;
            i = 0;
            while (i < 3) {
                Print(i);
                i = i + 1;
            }
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["0", "1", "2"])
    
    def test_for_loop(self):
        """Test for loop."""
        source = """
        void main() {
            int i;
            for (i = 0; i < 3; i = i + 1) {
                Print(i);
            }
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["0", "1", "2"])
    
    def test_break_statement(self):
        """Test break statement."""
        source = """
        void main() {
            int i;
            i = 0;
            while (true) {
                if (i >= 3) break;
                Print(i);
                i = i + 1;
            }
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["0", "1", "2"])
    
    def test_return_statement(self):
        """Test return statement."""
        source = """
        int GetValue() {
            return 42;
        }
        void main() {
            Print(GetValue());
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "42")
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterFunctions(unittest.TestCase):
    """Test function calls and recursion."""
    
    def test_simple_function_call(self):
        """Test simple function call."""
        source = """
        void PrintValue() {
            Print(42);
        }
        void main() {
            PrintValue();
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "42")
    
    def test_function_with_parameters(self):
        """Test function with parameters."""
        source = """
        int Add(int a, int b) {
            return a + b;
        }
        void main() {
            Print(Add(5, 3));
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "8")
    
    def test_recursive_function(self):
        """Test recursive function."""
        source = """
        int Factorial(int n) {
            int result;
            if (n <= 1) {
                result = 1;
            } else {
                result = n * Factorial(n - 1);
            }
            return result;
        }
        void main() {
            Print(Factorial(5));
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "120")
    
    def test_nested_function_calls(self):
        """Test nested function calls."""
        source = """
        int Double(int x) {
            return x * 2;
        }
        int Triple(int x) {
            return x * 3;
        }
        void main() {
            Print(Double(Triple(5)));
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "30")
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterClasses(unittest.TestCase):
    """Test class instantiation and method dispatch."""
    
    def test_class_instantiation(self):
        """Test New expression."""
        source = """
        class Point { int x; }
        void main() {
            Point p;
            p = New(Point);
            Print(p.x);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "0")  # Default value
    
    def test_field_access(self):
        """Test field access and assignment."""
        source = """
        class Point {
            int x;
            int y;
        }
        void main() {
            Point p;
            p = New(Point);
            p.x = 5;
            p.y = 10;
            Print(p.x);
            Print(p.y);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["5", "10"])
    
    def test_method_call(self):
        """Test method call."""
        source = """
        class Counter {
            int value;
            void Increment() {
                value = value + 1;
            }
            int GetValue() {
                return value;
            }
        }
        void main() {
            Counter c;
            c = New(Counter);
            c.Increment();
            c.Increment();
            Print(c.GetValue());
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "2")
    
    def test_this_keyword(self):
        """Test this keyword in methods."""
        source = """
        class Point {
            int x;
            void SetX(int newX) {
                this.x = newX;
            }
        }
        void main() {
            Point p;
            p = New(Point);
            p.SetX(42);
            Print(p.x);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "42")
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterInheritance(unittest.TestCase):
    """Test inheritance and method overriding."""
    
    def test_inherited_fields(self):
        """Test access to inherited fields."""
        source = """
        class Animal {
            int age;
        }
        class Dog extends Animal {
            void Birthday() {
                age = age + 1;
            }
        }
        void main() {
            Dog d;
            d = New(Dog);
            d.age = 5;
            d.Birthday();
            Print(d.age);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "6")
    
    def test_method_override(self):
        """Test method overriding."""
        source = """
        class Animal {
            void Speak() {
                Print("Animal");
            }
        }
        class Dog extends Animal {
            void Speak() {
                Print("Woof");
            }
        }
        void main() {
            Dog d;
            d = New(Dog);
            d.Speak();
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "Woof")
    
    def test_dynamic_dispatch(self):
        """Test dynamic dispatch with upcasting."""
        source = """
        class Animal {
            void Speak() {
                Print("Animal");
            }
        }
        class Dog extends Animal {
            void Speak() {
                Print("Woof");
            }
        }
        void main() {
            Animal a;
            Dog d;
            d = New(Dog);
            a = d;
            a.Speak();
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "Woof")  # Dynamic dispatch
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterArrays(unittest.TestCase):
    """Test array operations."""
    
    def test_array_creation(self):
        """Test NewArray expression."""
        source = """
        void main() {
            int[] arr;
            arr = NewArray(5, int);
            Print(arr.length());
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "5")
    
    def test_array_access(self):
        """Test array indexing."""
        source = """
        void main() {
            int[] arr;
            arr = NewArray(3, int);
            arr[0] = 10;
            arr[1] = 20;
            arr[2] = 30;
            Print(arr[0]);
            Print(arr[1]);
            Print(arr[2]);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["10", "20", "30"])
    
    def test_array_default_values(self):
        """Test array default initialization."""
        source = """
        void main() {
            int[] arr;
            arr = NewArray(3, int);
            Print(arr[0]);
            Print(arr[1]);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["0", "0"])
    
    def test_multidimensional_array(self):
        """Test 2D arrays."""
        source = """
        void main() {
            int[][] matrix;
            int i;
            matrix = NewArray(2, int[]);
            for (i = 0; i < 2; i = i + 1) {
                matrix[i] = NewArray(2, int);
            }
            matrix[0][0] = 1;
            matrix[0][1] = 2;
            matrix[1][0] = 3;
            matrix[1][1] = 4;
            Print(matrix[1][1]);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "4")
    
    def test_array_length_method(self):
        """Test array.length() method."""
        source = """
        void main() {
            int[] arr;
            int i;
            arr = NewArray(10, int);
            for (i = 0; i < arr.length(); i = i + 1) {
                arr[i] = i;
            }
            Print(arr[9]);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "9")
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterNullHandling(unittest.TestCase):
    """Test null value handling."""
    
    def test_null_assignment(self):
        """Test null assignment."""
        source = """
        class Animal { }
        void main() {
            Animal a;
            a = null;
            Print(a == null);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "true")
    
    def test_null_comparison(self):
        """Test null comparison."""
        source = """
        class Animal { }
        void main() {
            Animal a;
            Animal b;
            a = null;
            b = New(Animal);
            Print(a == null);
            Print(b != null);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["true", "true"])
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterScoping(unittest.TestCase):
    """Test variable scoping and shadowing."""
    
    def test_global_variable_access(self):
        """Test access to global variables."""
        source = """
        int gValue;
        void main() {
            gValue = 42;
            Print(gValue);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "42")
    
    def test_variable_shadowing(self):
        """Test variable shadowing in nested scopes."""
        source = """
        void main() {
            int x;
            x = 10;
            {
                int x;
                x = 20;
                Print(x);
            }
            Print(x);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["20", "10"])
    
    def test_parameter_scope(self):
        """Test parameter scoping."""
        source = """
        void SetValue(int x) {
            x = 100;
            Print(x);
        }
        void main() {
            int x;
            x = 50;
            SetValue(x);
            Print(x);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines, ["100", "50"])
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


class TestInterpreterBuiltins(unittest.TestCase):
    """Test built-in functions."""
    
    def test_print_int(self):
        """Test Print with integer."""
        source = """
        void main() {
            Print(42);
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "42")
    
    def test_print_string(self):
        """Test Print with string."""
        source = """
        void main() {
            Print("Hello");
        }
        """
        output = self._run_program(source)
        self.assertEqual(output.strip(), "Hello")
    
    def test_print_bool(self):
        """Test Print with boolean."""
        source = """
        void main() {
            Print(true);
            Print(false);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(lines[0], "true")
        self.assertEqual(lines[1], "false")
    
    def test_print_multiple(self):
        """Test Print with multiple arguments."""
        source = """
        void main() {
            Print(1, 2, 3);
        }
        """
        output = self._run_program(source)
        lines = output.strip().split('\n')
        self.assertEqual(len(lines), 3)
    
    def test_readinteger(self):
        """Test ReadInteger function."""
        source = """
        void main() {
            int x;
            x = ReadInteger();
            Print(x);
        }
        """
        output = self._run_program(source, input_data="42\n")
        self.assertEqual(output.strip(), "42")
    
    def test_readline(self):
        """Test ReadLine function."""
        source = """
        void main() {
            string line;
            line = ReadLine();
            Print(line);
        }
        """
        output = self._run_program(source, input_data="Hello World\n")
        self.assertEqual(output.strip(), "Hello World")
    
    def _run_program(self, source, input_data=""):
        """Helper to run a program and capture output."""
        old_stdout = sys.stdout
        old_stdin = sys.stdin
        sys.stdout = StringIO()
        sys.stdin = StringIO(input_data)
        
        try:
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            analyzer = SemanticAnalyzer(program)
            analyzer.analyze()
            interpreter = Interpreter(program)
            interpreter.run()
            output = sys.stdout.getvalue()
            return output
        finally:
            sys.stdout = old_stdout
            sys.stdin = old_stdin


if __name__ == '__main__':
    unittest.main()
