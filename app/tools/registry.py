class ToolRegistry:

    def __init__(self):

        self.tools = {}

    def register(self, tool):

        self.tools[tool.name] = tool

    def get(self, name):

        return self.tools.get(name)

    def list_tools(self):

        return list(
            self.tools.values()
        )

    def get_descriptions(self):

        descriptions = []

        for tool in self.tools.values():

            descriptions.append({
                "name": tool.name,
                "description": tool.description
            })

        return descriptions

    def execute(
        self,
        name,
        **kwargs
    ):

        tool = self.get(name)

        if tool is None:

            raise ValueError(
                f"Tool not found: {name}"
            )

        return tool.execute(
            **kwargs
        )