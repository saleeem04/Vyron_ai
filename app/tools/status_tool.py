from app.tools.tool import Tool


class StatusTool(Tool):

    @property
    def name(self):

        return "status"

    @property
    def description(self):

        return "Returns Vyron's current system status."

    def execute(self, **kwargs):

        return "Vyron is online and operational."