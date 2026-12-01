
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current_token(self):
        return self.tokens[self.position]

    def consume(self, expected_type):
        token = self.current_token()

        if token[0] != expected_type:
            raise SyntaxError(
                f"Kosa: Nilitarajia {expected_type}, "
                f"lakini nimepata {token[0]} ('{token[1]}')"
            )

        self.position += 1
        return token

    def parse(self):
        statements = []

        self.consume("ANZA")

        while self.current_token()[0] not in ("MALIZA", "EOF"):
            statements.append(self.parse_statement())

        self.consume("MALIZA")
        self.consume("EOF")

        return {
            "type": "Program",
            "statements": statements
        }

    
    def parse_statement(self):
        token_type = self.current_token()[0]

        if token_type == "WEKA":
            return self.parse_variable_declaration()

        if token_type == "CHAPISHA":
            return self.parse_print_statement()

        if token_type == "IKIWA":
            return self.parse_if_statement()

        if token_type == "WAKATI":
            return self.parse_while_statement()

        if token_type == "KITENDO":
            return self.parse_function_declaration()

        if token_type == "IDENTIFIER":
            next_token_type = self.tokens[self.position + 1][0]

            if next_token_type == "LPAREN":
                expression = self.parse_expression()

                if expression["type"] != "FunctionCall":
                    raise SyntaxError(
                        "Kosa: Nilitarajia mwito wa kitendo."
                    )

                self.consume("SEMICOLON")

                return {
                    "type": "CallStatement",
                    "expression": expression
                }

            return self.parse_assignment()

        raise SyntaxError(
            f"Kosa: Agizo halitambuliki: "
            f"{self.current_token()[1]}"
        )

    
    def parse_function_declaration(self):
        self.consume("KITENDO")

        name = self.consume("IDENTIFIER")[1]

        self.consume("LPAREN")

        parameters = []

        if self.current_token()[0] != "RPAREN":
            parameters.append(
                self.consume("IDENTIFIER")[1]
            )

            while self.current_token()[0] == "COMMA":
                self.consume("COMMA")

                parameters.append(
                    self.consume("IDENTIFIER")[1]
                )

        self.consume("RPAREN")

        if len(parameters) != len(set(parameters)):
            raise SyntaxError(
                "Kosa: Majina ya vigezo vya kitendo yanajirudia."
            )

        body = self.parse_block()

        return {
            "type": "FunctionDeclaration",
            "name": name,
            "parameters": parameters,
            "body": body
        }


    def parse_variable_declaration(self):
        self.consume("WEKA")

        name = self.consume("IDENTIFIER")[1]

        self.consume("EQUAL")

        value = self.parse_expression()

        self.consume("SEMICOLON")

        return {
            "type": "VariableDeclaration",
            "name": name,
            "value": value
        }

    def parse_print_statement(self):
        self.consume("CHAPISHA")
        self.consume("LPAREN")

        expression = self.parse_expression()

        self.consume("RPAREN")
        self.consume("SEMICOLON")

        return {
            "type": "PrintStatement",
            "expression": expression
        }

    
    
    def parse_expression(self):
        return self.parse_comparison()

    def parse_comparison(self):
        left = self.parse_addition()

        comparison_operators = (
            "GREATER",
            "LESS",
            "GREATER_EQUAL",
            "LESS_EQUAL",
            "EQUAL_EQUAL"
        )

        while self.current_token()[0] in comparison_operators:
            operator = self.current_token()[0]
            self.consume(operator)

            right = self.parse_addition()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    
    def parse_if_statement(self):
        self.consume("IKIWA")
        self.consume("LPAREN")

        condition = self.parse_expression()

        self.consume("RPAREN")

        if_body = self.parse_block()
        else_body = []

        if self.current_token()[0] == "VINGINEVYO":
            self.consume("VINGINEVYO")
            else_body = self.parse_block()

        return {
            "type": "IfStatement",
            "condition": condition,
            "if_body": if_body,
            "else_body": else_body
        }

    def parse_block(self):
        self.consume("LBRACE")

        statements = []

        while self.current_token()[0] not in ("RBRACE", "EOF"):
            statements.append(self.parse_statement())

        self.consume("RBRACE")

        return statements



    def parse_addition(self):
        left = self.parse_multiplication()

        while self.current_token()[0] in ("PLUS", "MINUS"):
            operator = self.current_token()[0]
            self.consume(operator)

            right = self.parse_multiplication()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    def parse_multiplication(self):
        left = self.parse_unary()

        while self.current_token()[0] in ("MULTIPLY", "DIVIDE"):
            operator = self.current_token()[0]
            self.consume(operator)

            right = self.parse_unary()

            left = {
                "type": "BinaryExpression",
                "operator": operator,
                "left": left,
                "right": right
            }

        return left

    def parse_unary(self):
        if self.current_token()[0] == "MINUS":
            self.consume("MINUS")

            return {
                "type": "UnaryExpression",
                "operator": "MINUS",
                "operand": self.parse_unary()
            }

        return self.parse_primary()

    def parse_primary(self):
        token = self.current_token()

        if token[0] == "NUMBER":
            self.consume("NUMBER")
            return {
                "type": "NumberLiteral",
                "value": int(token[1])
            }

        if token[0] == "STRING":
            self.consume("STRING")
            return {
                "type": "StringLiteral",
                "value": token[1][1:-1]
            }

        
        if token[0] == "IDENTIFIER":
            name = self.consume("IDENTIFIER")[1]

            if self.current_token()[0] == "LPAREN":
                self.consume("LPAREN")

                arguments = []

                if self.current_token()[0] != "RPAREN":
                    arguments.append(self.parse_expression())

                    while self.current_token()[0] == "COMMA":
                        self.consume("COMMA")
                        arguments.append(self.parse_expression())

                self.consume("RPAREN")

                return {
                    "type": "FunctionCall",
                    "name": name,
                    "arguments": arguments
                }

            return {
                "type": "Identifier",
                "name": name
            }

            

        if token[0] == "LPAREN":
            self.consume("LPAREN")
            expression = self.parse_expression()
            self.consume("RPAREN")
            return expression

        raise SyntaxError(
            f"Kosa: Thamani isiyotambulika: {token[1]}"
        )

