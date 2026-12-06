
from app.tools.tool_call_parser import ToolCallParser


parser = ToolCallParser()

print("\n=== Vyron Tool Parser Tests ===")


# Test 1: Translator with quoted text
result = parser.parse(
    'TOOL_CALL translator '
    'text="Good morning, how are you?" '
    'target_language=Spanish'
)

print("\nTest 1: Translator")
print(result)

assert result["tool"] == "translator"
assert result["arguments"]["text"] == (
    "Good morning, how are you?"
)
assert result["arguments"]["target_language"] == "Spanish"


# Test 2: Calculator with named argument
result = parser.parse(
    "TOOL_CALL calculator expression=37*91"
)

print("\nTest 2: Calculator")
print(result)

assert result["tool"] == "calculator"
assert result["arguments"]["expression"] == "37*91"


# Test 3: Calculator with positional argument
result = parser.parse(
    "TOOL_CALL calculator 25*17"
)

print("\nTest 3: Positional calculator")
print(result)

assert result["arguments"]["expression"] == "25*17"


# Test 4: System info with no arguments
result = parser.parse(
    "TOOL_CALL system_info"
)

print("\nTest 4: System info")
print(result)

assert result["tool"] == "system_info"
assert result["arguments"] == {}


print("\nAll parser tests passed!")