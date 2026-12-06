import ast
import operator

from app.tools.tool import Tool


class CalculatorTool(Tool):

    @property
    def name(self):

        return "calculator"

    @property
    def description(self):

        return "Performs basic mathematical calculations."

    def execute(self, expression: str):

        try:

            tree = ast.parse(
                expression,
                mode="eval"
            )

            result = self._evaluate(
                tree.body
            )

            return str(result)

        except Exception:

            return (
                "I couldn't calculate that "
                "expression."
            )

    def _evaluate(self, node):

        if isinstance(
            node,
            ast.Constant
        ):

            if isinstance(
                node.value,
                (int, float)
            ):

                return node.value

            raise ValueError(
                "Invalid value."
            )

        if isinstance(
            node,
            ast.BinOp
        ):

            left = self._evaluate(
                node.left
            )

            right = self._evaluate(
                node.right
            )

            operations = {

                ast.Add: operator.add,

                ast.Sub: operator.sub,

                ast.Mult: operator.mul,

                ast.Div: operator.truediv,

                ast.Pow: operator.pow,

                ast.Mod: operator.mod,

                ast.FloorDiv: operator.floordiv
            }

            operation = operations.get(
                type(node.op)
            )

            if operation is None:

                raise ValueError(
                    "Unsupported operation."
                )

            return operation(
                left,
                right
            )

        if isinstance(
            node,
            ast.UnaryOp
        ):

            value = self._evaluate(
                node.operand
            )

            if isinstance(
                node.op,
                ast.USub
            ):

                return -value

            if isinstance(
                node.op,
                ast.UAdd
            ):

                return +value

            raise ValueError(
                "Unsupported operation."
            )

        raise ValueError(
            "Invalid expression."
        )