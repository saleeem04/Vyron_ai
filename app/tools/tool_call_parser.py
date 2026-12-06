
import shlex


class ToolCallParser:

    def parse(self, response: str):

        if not response:
            return None

        response = response.strip()

        # Find the TOOL_CALL instruction.
        if response.upper().startswith("TOOL_CALL "):

            command = response[len("TOOL_CALL "):].strip()

            try:
                parts = shlex.split(command)
            except ValueError:
                return None

            if not parts:
                return None

            tool_name = parts[0].lower()
            arguments = {}

            # Support tools without arguments.
            if len(parts) == 1:
                return {
                    "tool": tool_name,
                    "arguments": {}
                }

            # Support calculator's simple positional format.
            if (
                tool_name == "calculator"
                and "=" not in parts[1]
            ):
                return {
                    "tool": "calculator",
                    "arguments": {
                        "expression": " ".join(parts[1:])
                    }
                }

            # Parse named arguments.
            for part in parts[1:]:

                if "=" not in part:
                    return None

                key, value = part.split("=", 1)

                if not key or not value:
                    return None

                arguments[key] = value

            return {
                "tool": tool_name,
                "arguments": arguments
            }

        # Backward compatibility:
        # CALCULATOR expression=37*91
        if response.upper().startswith("CALCULATOR "):

            command = response[len("CALCULATOR "):].strip()

            try:
                parts = shlex.split(command)
            except ValueError:
                return None

            if not parts:
                return None

            if "=" in parts[0]:

                arguments = {}

                for part in parts:

                    if "=" not in part:
                        return None

                    key, value = part.split("=", 1)

                    if not key or not value:
                        return None

                    arguments[key] = value

                return {
                    "tool": "calculator",
                    "arguments": arguments
                }

            return {
                "tool": "calculator",
                "arguments": {
                    "expression": " ".join(parts)
                }
            }

        return None