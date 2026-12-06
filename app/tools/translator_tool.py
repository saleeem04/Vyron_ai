
import ollama

from app.tools.tool import Tool
from app.core.config import VYRON_MODEL


class TranslatorTool(Tool):

    @property
    def name(self):
        return "translator"

    @property
    def description(self):
        return (
            "Translates text from any detected source language "
            "into a specified target language. Supports English, "
            "Spanish, French, Portuguese, German, Italian, Arabic, "
            "Japanese, and Chinese. Requires text and target_language."
        )

    def execute(self, **kwargs):

        # Get the text and target language from the tool arguments.
        text = kwargs.get("text", "").strip()
        target_language = kwargs.get(
            "target_language", ""
        ).strip()

        # Check that the user supplied the required information.
        if not text:
            return {
                "success": False,
                "error": "Please provide text to translate."
            }

        if not target_language:
            return {
                "success": False,
                "error": "Please specify a target language."
            }

        # List of languages currently supported by Vyron.
        supported_languages = [
            "english",
            "spanish",
            "french",
            "portuguese",
            "german",
            "italian",
            "arabic",
            "japanese",
            "chinese"
        ]

        # Check whether the requested language is supported.
        if target_language.lower() not in supported_languages:
            return {
                "success": False,
                "error": (
                    f"'{target_language}' is not currently in "
                    "Vyron's supported target languages."
                ),
                "supported_languages": supported_languages
            }

        # Give the model clear translation instructions.
        translation_prompt = f"""
You are a professional language translator.

Your task is to translate the supplied text into
{target_language}.

Instructions:
1. Detect the source language automatically.
2. Translate the text into {target_language}.
3. Preserve the original meaning and context.
4. Preserve the tone and style of the original text.
5. Do not summarize or explain the text.
6. Do not add information that is not in the original.
7. Return only the translated text.
8. If the text is already in {target_language},
   return it unchanged.

Text to translate:
{text}
"""

        try:
            # Send the translation request to the local model.
            response = ollama.chat(
                model=VYRON_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are Vyron's dedicated translation "
                            "engine. Follow the translation "
                            "instructions precisely."
                        )
                    },
                    {
                        "role": "user",
                        "content": translation_prompt
                    }
                ],
                options={
                    "temperature": 0.1
                }
            )

            # Extract the translated text.
            translated_text = (
                response["message"]["content"].strip()
            )

            if not translated_text:
                return {
                    "success": False,
                    "error": "The model returned an empty translation."
                }

            return {
                "success": True,
                "source_language": "auto-detected",
                "target_language": target_language,
                "original_text": text,
                "translated_text": translated_text
            }

        except Exception as error:
            return {
                "success": False,
                "error": f"Translation failed: {str(error)}"
            }