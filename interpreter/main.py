"""Main entry point for the Decaf interpreter."""

import sys
from .lexer import Lexer
from .parser import Parser
from .semantic_analyzer import SemanticAnalyzer
from .interpreter import Interpreter


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m interpreter.main <filename.dcaf>")
        sys.exit(1)
    
    filename = sys.argv[1]
    
    try:
        # Read source file -> Lex -> Parse -> Semantic Analysis -> Interpret
        with open(filename, 'r') as f:
            source = f.read()
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        parser = Parser(tokens)
        program = parser.parse()
        
        analyzer = SemanticAnalyzer(program)
        analyzer.analyze()
        
        interpreter = Interpreter(program)
        interpreter.run()
    
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
        sys.exit(1)
    except SyntaxError as e:
        print(f"Syntax error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
