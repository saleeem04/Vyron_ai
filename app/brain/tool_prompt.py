
def build_tool_prompt(tool_descriptions):

    if not tool_descriptions:
        return ""

    prompt = """
You have access to the following tools.

Available tools:
"""

    for tool in tool_descriptions:

        prompt += (
            f"- {tool['name']}: "
            f"{tool['description']}\n"
        )

    prompt += """
TOOL USAGE RULES:

1. Use a tool when the user's request clearly
   requires information or an action that the tool
   can provide.

2. For a tool that requires arguments, use this format:

TOOL_CALL tool_name argument=value

3. For a tool that requires no arguments, use:

TOOL_CALL tool_name

4. Use only tools listed above.
5. Never invent tools.
6. Do not calculate values yourself when the calculator
   tool is available.
7. Do not claim a tool was executed unless the application
   actually executed it.
8. After receiving a tool result, provide the final answer.
9. Never include TOOL_CALL instructions in the final
   answer to the user.
10. Only produce a TOOL_CALL when a tool is actually needed.

TRANSLATOR TOOL RULES:

When the user asks you to translate text:

1. You MUST use the translator tool.
2. Detect the source language automatically.
3. Identify the target language specified by the user.
4. Pass the complete original text as the text argument.
5. Pass the requested language as target_language.
6. Preserve punctuation, meaning, context, and tone.
7. Do not summarize or explain the translation.
8. Do not invent or omit parts of the original text.

Translator call format:

TOOL_CALL translator text="TEXT TO TRANSLATE" target_language=LANGUAGE

Example:

User: Translate "Good morning, how are you?" into Spanish.

TOOL_CALL translator text="Good morning, how are you?" target_language=Spanish

Example:

User: Translate "Je suis heureux" into English.

TOOL_CALL translator text="Je suis heureux" target_language=English

Example:

User: How do you say "Thank you for your help" in French?

TOOL_CALL translator text="Thank you for your help" target_language=French

IMPORTANT:

When calling the translator, include both required arguments:
text and target_language.

Keep the text inside double quotes.
Do not put additional commentary before or after the TOOL_CALL.
Do not translate the text yourself when the translator tool
is available.
"""

    return prompt