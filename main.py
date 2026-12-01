from pathlib import Path

from lexer import tokenize
from parser import Parser
from interpreter import Interpreter


def main():
    file_path = Path(__file__).resolve().parent / "examples" / "salamu.sw"

    source_code = file_path.read_text(encoding="utf-8")

    tokens = tokenize(source_code)

    parser = Parser(tokens)
    ast = parser.parse()

    interpreter = Interpreter()
    interpreter.execute(ast)


if __name__ == "__main__":
    main()