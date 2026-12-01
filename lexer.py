
import re

KEYWORDS = {
    "weka": "WEKA",
    "chapisha": "CHAPISHA",
    "ikiwa": "IKIWA",
    "vinginevyo": "VINGINEVYO",
    "wakati": "WAKATI",
    "anza": "ANZA",
    "maliza": "MALIZA",
    "ikiwa": "IKIWA",
    "vinginevyo": "VINGINEVYO",
    "kitendo": "KITENDO",

}

TOKEN_PATTERNS = [
    ("NUMBER", r"\d+"),
    ("STRING", r'"(?:\\.|[^"\\])*"'),
    ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("EQUAL_EQUAL", r"=="),
    ("GREATER_EQUAL", r">="),
    ("LESS_EQUAL", r"<="),
    ("EQUAL", r"="),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("MULTIPLY", r"\*"),
    ("DIVIDE", r"/"),
    ("GREATER", r">"),
    ("LESS", r"<"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("COMMA", r","),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),
    ("SEMICOLON", r";"),
    ("WHITESPACE", r"\s+"),
    
]

def tokenize(source_code):
    tokens = []
    position = 0

    while position < len(source_code):
        for token_type, pattern in TOKEN_PATTERNS:
            match = re.match(pattern, source_code[position:])

            if match:
                value = match.group()

                if token_type == "IDENTIFIER":
                    token_type = KEYWORDS.get(value, "IDENTIFIER")

                if token_type != "WHITESPACE":
                    tokens.append((token_type, value))

                position += len(value)
                break
        else:
            raise SyntaxError(
                f"Kosa: Alama isiyotambulika '{source_code[position]}' "
                f"katika nafasi ya {position}"
            )

    tokens.append(("EOF", ""))
    return tokens
