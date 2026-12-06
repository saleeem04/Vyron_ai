from app.tools.tool import Tool
from app.tools.registry import ToolRegistry
from app.tools.executor import ToolExecutor


class HelloTool(Tool):

    @property
    def name(self):

        return "hello"

    @property
    def description(self):

        return "Says hello."

    def execute(self, **kwargs):

        return "Hello from Vyron's tool system!"


registry = ToolRegistry()

hello_tool = HelloTool()

registry.register(hello_tool)

executor = ToolExecutor(
    registry
)

print(
    executor.execute("hello")
)

print(
    executor.execute("does_not_exist")
)
