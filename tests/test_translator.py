
from app.tools.translator_tool import TranslatorTool


translator = TranslatorTool()

print("\n=== Vyron Translator Test ===")

# Test 1: English to Spanish
result = translator.execute(
    text="Good morning, how are you?",
    target_language="Spanish"
)

print("\nTest 1: English to Spanish")
print(result)


# Test 2: Spanish to English
result = translator.execute(
    text="Hola, ¿cómo estás?",
    target_language="English"
)

print("\nTest 2: Spanish to English")
print(result)


# Test 3: English to French
result = translator.execute(
    text="I am learning programming with Vyron.",
    target_language="French"
)

print("\nTest 3: English to French")
print(result)


# Test 4: English to German
result = translator.execute(
    text="Thank you very much for your help.",
    target_language="German"
)

print("\nTest 4: English to German")
print(result)