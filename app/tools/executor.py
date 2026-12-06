from app.tools.registry import ToolRegistry


class ToolExecutor:

    def __init__(
        self,
        registry: ToolRegistry
    ):

        self.registry = registry

    def execute(
        self,
        tool_name: str,
        **kwargs
    ):

        tool = self.registry.get(
            tool_name
        )

        if tool is None:

            return {
                "success": False,
                "tool": tool_name,
                "error": (
                    f"Tool '{tool_name}' "
                    "does not exist."
                )
            }

        try:

            result = tool.execute(
                **kwargs
            )

            return {
                "success": True,
                "tool": tool_name,
                "arguments": kwargs,
                "result": result
            }

        except Exception as error:

            return {
                "success": False,
                "tool": tool_name,
                "arguments": kwargs,
                "error": str(error)
            }