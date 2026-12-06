import re

from app.brain.providers.ollama_provider import OllamaProvider
from app.brain.memory_manager import MemoryManager
from app.brain.tool_prompt import build_tool_prompt
from app.core.config import (
    VYRON_PROVIDER,
    VYRON_MAX_TOOL_CALLS
)
from app.tools.registry import ToolRegistry
from app.tools.executor import ToolExecutor
from app.tools.status_tool import StatusTool
from app.tools.calculator_tool import CalculatorTool
from app.tools.system_info_tool import SystemInfoTool
from app.tools.tool_call_parser import ToolCallParser
from app.tools.storage_tool import StorageTool
from app.tools.battery_tool import BatteryTool
from app.tools.translator_tool import TranslatorTool
from lingua import Language, LanguageDetectorBuilder
from app.brain.conversation_history import (
    ConversationHistory
)


TRANSLATION_TARGET_ALIASES = {
    "english": "English",
    "en": "English",
    "french": "French",
    "fr": "French",
    "spanish": "Spanish",
    "es": "Spanish",
    "german": "German",
    "de": "German",
    "portuguese": "Portuguese",
    "pt": "Portuguese",
    "italian": "Italian",
    "it": "Italian",
    "japanese": "Japanese",
    "ja": "Japanese",
    "arabic": "Arabic",
    "ar": "Arabic",
    "chinese": "Chinese",
    "zh": "Chinese",
    "hausa": "Hausa",
    "yoruba": "Yoruba",
}

class Vyron:

    def __init__(self):

        self.name = "Vyron"
        self.messages = []

        self.memory = MemoryManager()

        self.tools = ToolRegistry()

        self.tool_executor = ToolExecutor(
            self.tools
        )

        self.history = ConversationHistory()

        self.session_id = self.history.session_id

        self.load_conversation_history()

        self.tool_call_parser = ToolCallParser()

        self.tools.register(
            StatusTool()
        )

        self.tools.register(
            CalculatorTool()
        )

        self.tools.register(
            SystemInfoTool()
        )
        self.tools.register(
            StorageTool()
        )
        self.tools.register(
            BatteryTool()
        )
        self.tools.register(
            TranslatorTool()
        )
        if VYRON_PROVIDER == "ollama":

            self.ai = OllamaProvider()

        else:

            raise ValueError(
                f"Unknown AI provider: {VYRON_PROVIDER}"
            )

        self.language_detector = (
            LanguageDetectorBuilder
            .from_languages(
                Language.ENGLISH,
                Language.SPANISH,
                Language.FRENCH,
                Language.PORTUGUESE,
                Language.GERMAN,
                Language.ITALIAN,
                Language.JAPANESE,
                Language.ARABIC,
                Language.CHINESE,
            )
            .build()
        )

    
    
    
    def build_previous_conversation_context(
        self,
        message: str,
        limit: int = 12,
    ) -> str:
        """Build focused context for previous-conversation questions."""

        lower_message = message.lower()
        previous_messages = []

        # Retrieve the latest historical discussion.
        if any(
            phrase in lower_message
            for phrase in [
                "historical figure",
                "history figure",
                "historical person",
            ]
        ):
            previous_messages = (
                self.history.get_latest_historical_discussion()
            )

        # Preserve the existing BCE keyword search.
        elif "bce" in lower_message:
            previous_messages = self.history.search_previous_messages(
                ["BCE"],
                limit=limit,
            )

        # General previous-conversation keyword search.
        else:
            stop_words = {
                "what", "which", "when", "where", "who",
                "about", "there", "their", "would", "could",
                "should", "did", "does", "have", "that",
                "this", "with", "from", "your", "were",
                "previous", "previously", "conversation",
                "conversations", "discuss", "discussed",
                "discussion", "session", "sessions",
                "last", "time", "tell", "briefly",
            }

            keywords = [
                word.strip(".,?!'\"").lower()
                for word in lower_message.split()
                if (
                    len(word.strip(".,?!'\"")) >= 5
                    and word.strip(".,?!'\"").lower() not in stop_words
                )
            ]

            if keywords:
                previous_messages = self.history.search_previous_messages(
                    keywords,
                    limit=limit,
                )

        if not previous_messages:
            return (
                "\n\nPREVIOUS CONVERSATION CONTEXT:\n"
                "No relevant messages were found in older sessions. "
                "Do not guess what was discussed."
            )

        conversation_text = "\n".join(
            f"{'User' if role == 'user' else 'Vyron'}: {content}"
            for role, content, timestamp in previous_messages
        )

        return (
            "\n\nRELEVANT PREVIOUS CONVERSATION:\n"
            "Use these retrieved messages as evidence when answering. "
            "Prioritize the original discussion and do not invent details.\n\n"
            + conversation_text
        )




    
    def handle_memory_command(self, message: str):

        lower_message = message.lower().strip()

        # 2. Recall saved personal memories
        if lower_message in [
            "what do you remember about me?",
            "what do you remember?",
            "show my memories",
            "show me your memory"
        ]:

            memories = self.memory.get_all()

            if not memories:
                return (
                    "I don't have any "
                    "memories about you yet."
                )

            response = (
                "Here is what I remember about you:\n"
            )

            for category, key, value in memories:
                response += f"• {key}: {value}\n"

            return response.strip()

        # 3. Recall name
        if lower_message in [
            "what is my name?",
            "what's my name?",
            "do you know my name?",
            "who am i?"
        ]:

            name = self.memory.recall("name")

            if name:
                return f"Your name is {name}."

            return "I don't know your name yet."

        # 4. Forget name
        if lower_message in [
            "forget my name",
            "forget my name."
        ]:

            name = self.memory.recall("name")

            if not name:
                return (
                    "I don't currently "
                    "have your name stored."
                )

            self.memory.forget("name")

            return "I've forgotten your name."

        # 5. Clear all personal memories
        if lower_message in [
            "clear all memories",
            "clear all my memories",
            "forget everything you know about me",
            "forget everything about me"
        ]:

            self.memory.clear_all()

            return (
                "I've cleared all stored "
                "memories about you."
            )

        return None


    def handle_battery_command(self, message: str):

        lower_message = message.lower().strip()

        battery_keywords = [
            "battery",
            "plugged in",
            "plugged",
            "charging",
            "charging status",
            "power status",
            "remaining battery",
            "battery time",
            "battery life",
            "check again"
        ]

        if not any(
            keyword in lower_message
            for keyword in battery_keywords
        ):
            return None

        result = self.tool_executor.execute(
            "battery"
        )

        if not result["success"]:
            return (
                "I couldn't retrieve the "
                "latest battery information."
            )

        battery = result["result"]

        if not battery.get("available"):
            return battery.get(
                "message",
                "Battery information is unavailable."
            )

        percentage = battery.get(
            "battery_percentage"
        )

        plugged_in = battery.get(
            "plugged_in"
        )

        charging_status = battery.get(
            "charging_status"
        )

        remaining_time = battery.get(
            "remaining_time"
        )

        response = (
            f"Your battery is at {percentage}%."
        )

        if plugged_in is True:
            response += (
                " Your laptop is plugged in."
            )

        elif plugged_in is False:
            response += (
                " Your laptop is running on battery."
            )

        if remaining_time == "Unknown":
            response += (
                " The estimated remaining battery "
                "time is currently unavailable."
            )

        elif remaining_time == "Unlimited":
            response += (
                " The system reports unlimited "
                "remaining battery time."
            )

        elif remaining_time:
            response += (
                f" Estimated remaining time: "
                f"{remaining_time}."
            )

        return response

    def extract_expression(
        self,
        message: str
    ):

        message = message.strip()

        match = re.search(
            r"\d+(?:\s*[\+\-\*\/\%\^]\s*\d+)+",
            message
        )

        if match:

            expression = match.group()

            expression = expression.replace(
                "^",
                "**"
            )

            return expression

        match = re.search(
            r"calculate\s+(.+)",
            message,
            re.IGNORECASE
        )

        if match:

            return match.group(1).strip()

        return None

    def execute_tool_call(
        self,
        tool_call
    ):

        if not tool_call:

            return None

        tool_name = tool_call["tool"]

        arguments = tool_call["arguments"]

        if self.tools.get(
            tool_name
        ) is None:

            return (
                "I cannot use that tool "
                "because it is not available."
            )

        print(f"\n[DEBUG] Executing tool: {tool_name}")
        print(f"[DEBUG] Arguments: {arguments}")

        result = self.tool_executor.execute(
            tool_name,
            **arguments
        )

        if not result["success"]:

            return (
                "The tool failed: "
                + result["error"]
            )

        return result["result"]

    def request_ai_response(self):

        tool_descriptions = (
            self.tools.get_descriptions()
        )

        tool_prompt = build_tool_prompt(
            tool_descriptions
        )

        return self.ai.generate_response(
            self.messages,
            tool_prompt
        )

    def handle_tool_list_command(self, message: str):

        lower_message = message.lower().strip()

        if lower_message in [
            "what tools do you have?",
            "what tools do you have available?",
            "what tools are available?",
            "what tools are available to you?",
            "what tools are available to you right now?",
            "list your tools",
            "list every tool",
            "show me your tools"
        ]:

            tools = self.tools.get_descriptions()

            if not tools:
                return "I currently have no tools available."

            response = "I currently have these tools available:\n"

            for tool in tools:
                response += (
                    f"- {tool['name']}: "
                    f"{tool['description']}\n"
                )

            return response.strip()

        return None

    
    def detect_translation_target(self, message: str):

        aliases = sorted(
            TRANSLATION_TARGET_ALIASES,
            key=len,
            reverse=True,
        )
        target_pattern = "|".join(
            re.escape(alias)
            for alias in aliases
        )
        match = re.search(
            r"\btranslate\b[^.!?\n]*?\b(?:to|into)\s+"
            + r"(?P<target>"
            + target_pattern
            + r")(?=$|[\s:,.!?;])",
            message,
            re.IGNORECASE,
        )

        if not match:
            return None

        return TRANSLATION_TARGET_ALIASES[
            match.group("target").casefold()
        ]

    def detect_response_language(self, message: str):

        confidences = (
            self.language_detector
            .compute_language_confidence_values(message)
        )

        if confidences:
            best = confidences[0]
            runner_up = (
                confidences[1].value
                if len(confidences) > 1
                else 0.0
            )

            if best.value >= 0.55 and best.value - runner_up >= 0.15:
                return best.language.name.capitalize()

        # Only use the local model when Lingua has no clear supported match.
        try:
            return self.ai.detect_language(message)
        except Exception:
            # Keep the conversation usable if the fallback model is unavailable.
            return "English"
    
    def load_conversation_history(self):

        previous_messages = (
            self.history.get_recent_messages(
                limit=20,
                session_id=self.session_id,
            )
        )

        for role, content, timestamp in previous_messages:

            self.messages.append({
                "role": role,
                "content": content
            })

    def respond(
        self,
        message: str
    ):

        # Save the user's original message
        self.history.save_message(
            "user",
            message,
            session_id=self.session_id,
        )

        battery_response = self.handle_battery_command(
            message
        )

        if battery_response:
            return battery_response

        # Temporary direct test
        if message.lower().strip() == "test tool":

            tool_result = (
                self.tool_executor.execute(
                    "status"
                )
            )

            return tool_result["result"]

        
        # Mission 8.7 manual tool test
        if message.lower().startswith(
            "tool test"
        ):

            fake_response = (
                "TOOL_CALL "
                "calculator "
                "expression=25*17"
            )

            tool_call = (
                self.tool_call_parser.parse(
                    fake_response
                )
            )

            return self.execute_tool_call(
                tool_call
            )

        tool_list_response = self.handle_tool_list_command(message)

        if tool_list_response:
            return tool_list_response

        # Handle direct memory commands
        memory_response = (
            self.handle_memory_command(
                message
            )
        )

        if memory_response:

            self.messages.append({
                "role": "user",
                "content": message
            })

            self.messages.append({
                "role": "assistant",
                "content": memory_response
            })

            return memory_response

        # Extract new memories
        self.memory.process_message(
            message
        )

        
        # Build memory context
        memory_context = self.memory.build_context()

        # Build previous conversation context when needed
        previous_conversation_context = ""

        lower_message = message.lower().strip()

        if any(phrase in lower_message for phrase in [
            "previous session",
            "previous conversation",
            "last conversation",
            "last session",
            "last time",
            "yesterday",
            "previously",
            "before",
            "recall our previous conversation",
        ]):
            previous_conversation_context = (
                self.build_previous_conversation_context(message)
            )

            print("\n========== RECALL DEBUG ==========")
            print(previous_conversation_context)
            print("========== END RECALL DEBUG ==========\n")

        # Detect the language of the latest user message
        translation_target = self.detect_translation_target(message)
        response_language = translation_target or self.detect_response_language(message)

        # Tell Vyron which language to use
        if translation_target:
            language_instruction = (
                f"\n\nIMPORTANT LANGUAGE INSTRUCTION: "
                f"The user explicitly requested a translation into "
                f"{response_language}. Translate the supplied text and "
                f"write your response entirely in {response_language}. "
                f"Do not answer in the source text's language."
            )
        else:
            language_instruction = (
                f"\n\nIMPORTANT LANGUAGE INSTRUCTION: "
                f"The user's latest message is in "
                f"{response_language}. "
                f"You MUST answer entirely in "
                f"{response_language}. "
                f"Ignore the language of previous assistant "
                f"responses when choosing your response language. "
                f"Do not translate the user's message unless "
                f"the user explicitly requests translation."
            )

        message_with_memory = (
            message
            + language_instruction
            + memory_context
            + previous_conversation_context
        )

        self.messages.append({
            "role": "user",
            "content": message_with_memory
        })

        # Mission 8.10 agent loop
        tool_calls_used = 0

        while (
            tool_calls_used
            < VYRON_MAX_TOOL_CALLS
        ):

            response = (
                self.request_ai_response()
            )

            tool_call = (
                self.tool_call_parser.parse(
                    response
                )
            )

            # AI gave a normal response
            if not tool_call:

                self.messages.append({
                    "role": "assistant",
                    "content": response
                })

                # Save Vyron's response
                self.history.save_message(
                    "assistant",
                    response,
                    session_id=self.session_id,
                )

                return response

            # AI requested a tool
            tool_calls_used += 1

            self.messages.append({
                "role": "assistant",
                "content": response
            })

            # Execute the tool
            tool_result = (
                self.execute_tool_call(
                    tool_call
                )
            )

            # Give the result back to the AI
            self.messages.append({
                "role": "user",
                "content": (
                    "Tool result:\n"
                    + str(tool_result)
                    + "\n\n"
                    "Now provide the final answer "
                    "to the user."
                )
            })

        # Safety limit reached
        return (
            "I stopped the tool process because "
            "the maximum number of tool calls "
            "was reached."
        )
