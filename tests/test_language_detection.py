from lingua import Language, LanguageDetectorBuilder

# Languages Vyron should recognize
languages = [
    Language.ENGLISH,
    Language.SPANISH,
    Language.FRENCH,
    Language.PORTUGUESE,
    Language.GERMAN,
    Language.ITALIAN,
]

# Build the detector
detector = (
    LanguageDetectorBuilder
    .from_languages(*languages)
    .build()
)

tests = [
    ("Bonjour Vyron, que peux-tu faire pour moi?", "FRENCH"),
    ("¿Puedes explicarme qué es Python?", "SPANISH"),
    ("Was ist künstliche Intelligenz?", "GERMAN"),
    ("What is machine learning?", "ENGLISH"),
    ("O que é inteligência artificial?", "PORTUGUESE"),
    ("Che cos'è l'intelligenza artificiale?", "ITALIAN"),
]

for text, expected in tests:
    detected = detector.detect_language_of(text)

    result = detected.name if detected else "UNKNOWN"

    print(f"Text: {text}")
    print(f"Detected: {result}")
    print(f"Expected: {expected}")
    print()

    assert result == expected, (
        f"Expected {expected}, got {result}"
    )

print("All language detection tests passed!")