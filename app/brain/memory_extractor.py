import re


class MemoryExtractor:

    def extract(self, message: str):

        memories = []

        # -----------------------------------------
        # NAME
        # -----------------------------------------

        match = re.match(
            r"^\s*my name is (.+?)\s*[.!]?\s*$",
            message,
            re.IGNORECASE
        )

        if match:

            name = match.group(1).strip()

            memories.append({
                "category": "identity",
                "key": "name",
                "value": name
            })

            return memories

        # -----------------------------------------
        # "I am ..."
        # -----------------------------------------

        match = re.match(
            r"^\s*i am (.+?)\s*[.!]?\s*$",
            message,
            re.IGNORECASE
        )

        if match:

            value = match.group(1).strip()

            memories.append({
                "category": "identity",
                "key": "identity",
                "value": value
            })

            return memories

        # -----------------------------------------
        # FAVORITE PROGRAMMING LANGUAGE
        # -----------------------------------------

        match = re.search(
            r"my favorite programming language is (.+)",
            message,
            re.IGNORECASE
        )

        if match:

            language = match.group(1).strip(
                " .!?"
            )

            memories.append({
                "category": "preference",
                "key": "programming_language",
                "value": language
            })

        # -----------------------------------------
        # LEARNING A PROGRAMMING LANGUAGE
        # -----------------------------------------

        match = re.search(
            r"(?:i am learning|i'm learning|i am studying|i'm studying)\s+(.+)",
            message,
            re.IGNORECASE
        )

        if match:

            subject = match.group(1).strip(
                " .!?"
            )

            memories.append({
                "category": "education",
                "key": "current_learning",
                "value": subject
            })

        # -----------------------------------------
        # BUILDING A PROJECT
        # -----------------------------------------

        match = re.search(
            r"(?:i am building|i'm building|i am working on|i'm working on)\s+(.+)",
            message,
            re.IGNORECASE
        )

        if match:

            project = match.group(1).strip(
                " .!?"
            )

            memories.append({
                "category": "project",
                "key": "current_project",
                "value": project
            })

        # -----------------------------------------
        # GOALS
        # -----------------------------------------

        match = re.search(
            r"(?:my goal is|i want to|i'd like to)\s+(.+)",
            message,
            re.IGNORECASE
        )

        if match:

            goal = match.group(1).strip(
                " .!?"
            )

            memories.append({
                "category": "goal",
                "key": "goal",
                "value": goal
            })

        return memories