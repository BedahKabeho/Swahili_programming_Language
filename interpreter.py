
class Interpreter:
    def __init__(self):
      self.variables = {}
      self.functions = {}

    def execute(self, ast):
        if ast["type"] != "Program":
            raise ValueError("Kosa: Muundo wa programu si sahihi.")

        for statement in ast["statements"]:
            self.execute_statement(statement)

    def execute_statement(self, statement):
        statement_type = statement["type"]

        if statement_type == "VariableDeclaration":
            name = statement["name"]
            value = self.evaluate(statement["value"])
            self.variables[name] = value

        elif statement_type == "PrintStatement":
            value = self.evaluate(statement["expression"])
            print(value)

        
        elif statement_type == "IfStatement":
            condition = self.evaluate(statement["condition"])

            if type(condition) is not bool:
                raise TypeError(
                    "Kosa: Sharti la 'ikiwa' lazima liwe kweli au si kweli."
                )

            if condition:
                statements = statement["if_body"]
            else:
                statements = statement["else_body"]

            for item in statements:
                self.execute_statement(item)

        
        elif statement_type == "FunctionDeclaration":
            name = statement["name"]

            if name in ("kipeo", "kipeuo"):
                raise NameError(
                    f"Kosa: Jina '{name}' limetumika kwa kitendo cha mfumo."
                )

            if name in self.functions:
                raise NameError(
                    f"Kosa: Kitendo '{name}' tayari kipo."
                )

            self.functions[name] = statement

        elif statement_type == "CallStatement":
            self.evaluate(statement["expression"])
        
        elif statement_type == "Assignment":
            name = statement["name"]

            if name not in self.variables:
                raise NameError(
                    f"Kosa: Kigezo '{name}' hakijatangazwa."
                )

            value = self.evaluate(statement["value"])
            self.variables[name] = value

        elif statement_type == "WhileStatement":
            while True:
                condition = self.evaluate(statement["condition"])

                if type(condition) is not bool:
                    raise TypeError(
                        "Kosa: Sharti la 'wakati' lazima liwe kweli au si kweli."
                    )

                if not condition:
                    break

                for item in statement["body"]:
                    self.execute_statement(item)

    

        else:
            raise ValueError(
                f"Kosa: Agizo halitambuliki: {statement_type}"
            )

    def evaluate(self, expression):
        expression_type = expression["type"]

        if expression_type == "NumberLiteral":
            return expression["value"]

        if expression_type == "StringLiteral":
            return expression["value"]

        if expression_type == "Identifier":
            name = expression["name"]

            if name not in self.variables:
                raise NameError(
                    f"Kosa: Kigezo '{name}' hakijatangazwa."
                )

            return self.variables[name]
        
        if expression_type == "UnaryExpression":
            value = self.evaluate(expression["operand"])

            if type(value) not in (int, float):
                raise TypeError(
                    "Kosa: Alama ya '-' inahitaji namba."
                )

            return -value

        if expression_type == "BinaryExpression":
            left = self.evaluate(expression["left"])
            right = self.evaluate(expression["right"])
            operator = expression["operator"]

            if operator == "PLUS" and isinstance(left, str) and isinstance(right, str):
                return left + right

            
            if operator == "EQUAL_EQUAL":
                return type(left) is type(right) and left == right

            if operator in (
                "GREATER",
                "LESS",
                "GREATER_EQUAL",
                "LESS_EQUAL"
            ):
                if type(left) not in (int, float) or type(right) not in (int, float):
                    raise TypeError(
                        "Kosa: Ulinganisho huu unahitaji namba mbili."
                    )

                if operator == "GREATER":
                    return left > right

                if operator == "LESS":
                    return left < right

                if operator == "GREATER_EQUAL":
                    return left >= right

                if operator == "LESS_EQUAL":
                    return left <= right


            if type(left) not in (int, float) or type(right) not in (int, float):
                raise TypeError(
                    "Kosa: Hesabu inahitaji namba mbili."
                )

            if operator == "PLUS":
                return left + right

            if operator == "MINUS":
                return left - right

            if operator == "MULTIPLY":
                return left * right

            if operator == "DIVIDE":
                if right == 0:
                    raise ZeroDivisionError(
                        "Kosa: Huwezi kugawanya kwa sifuri."
                    )

                return left / right

            raise ValueError(
                f"Kosa: Opereta haitambuliki: {operator}"
            )

            
        
        if expression_type == "FunctionCall":
            name = expression["name"]

            arguments = [
                self.evaluate(arg)
                for arg in expression["arguments"]
            ]

            # First: check user-defined functions
            if name in self.functions:
                function = self.functions[name]
                parameters = function["parameters"]

                if len(arguments) != len(parameters):
                    raise TypeError(
                        f"Kosa: Kitendo '{name}' kinahitaji "
                        f"hoja {len(parameters)}, "
                        f"lakini zimepewa {len(arguments)}."
                    )

                previous_variables = self.variables
                self.variables = dict(
                    zip(parameters, arguments)
                )

                try:
                    for statement in function["body"]:
                        self.execute_statement(statement)
                finally:
                    self.variables = previous_variables

                return None

            # Second: check built-in functions
            if name not in ("kipeo", "kipeuo"):
                raise NameError(
                    f"Kosa: Kitendo '{name}' hakitambuliki."
                )

            if len(arguments) != 2:
                raise TypeError(
                    f"Kosa: '{name}' inahitaji thamani mbili."
                )

            number, degree = arguments

            if type(number) not in (int, float):
                raise TypeError(
                    "Kosa: Thamani ya kwanza lazima iwe namba."
                )

            if type(degree) is not int:
                raise TypeError(
                    "Kosa: Kipeo au kiwango cha kipeuo "
                    "lazima kiwe namba kamili."
                )

            if name == "kipeo":
                if number == 0 and degree < 0:
                    raise ZeroDivisionError(
                        "Kosa: Sifuri haiwezi kuwa na kipeo hasi."
                    )

                return number ** degree

            # Handle kipeuo
            if degree <= 0:
                raise ValueError(
                    "Kosa: Kiwango cha kipeuo lazima "
                    "kiwe kikubwa kuliko sifuri."
                )

            if number < 0 and degree % 2 == 0:
                raise ValueError(
                    "Kosa: Kipeuo cha namba hasi "
                    "hakina jibu halisi."
                )

            result = abs(number) ** (1 / degree)

            if number < 0:
                result = -result

            return round(result, 12)



        raise ValueError(
            f"Kosa: Thamani haitambuliki: {expression_type}"
        )
