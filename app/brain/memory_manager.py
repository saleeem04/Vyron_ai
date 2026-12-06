from app.brain.memory import Memory
from app.brain.memory_extractor import MemoryExtractor


class MemoryManager:

    def __init__(self):

        self.memory = Memory()
        self.extractor = MemoryExtractor()

    def remember(
        self,
        category: str,
        key: str,
        value: str
    ):

        self.memory.remember(
            category,
            key,
            value
        )

        print(
            f"[Memory] Saved: "
            f"{category} → {key} = {value}"
        )

    def process_message(
        self,
        message: str
    ):

        memories = self.extractor.extract(
            message
        )

        for memory in memories:

            self.remember(
                memory["category"],
                memory["key"],
                memory["value"]
            )

        return memories

    def recall(self, key: str):

        return self.memory.recall(key)

    def recall_category(
        self,
        category: str
    ):

        return self.memory.recall_category(
            category
        )

    def get_all(self):

        return self.memory.get_all()

    def forget(self, key: str):

        self.memory.forget(key)

        print(
            f"[Memory] Forgotten: {key}"
        )

    def clear_all(self):

        self.memory.clear_all()

        print(
            "[Memory] All memories cleared."
        )

    def build_context(self):

        memories = self.get_all()

        if not memories:
            return ""

        context = (
            "\n\n"
            "Important information I remember "
            "about the user:\n"
        )

        for category, key, value in memories:

            context += (
                f"- {category}: "
                f"{key} = {value}\n"
            )

        return context