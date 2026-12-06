from app.brain.orchestrator import Vyron


vyron = Vyron()

print("Vyron is online.")
print("Type 'exit' to shut down Vyron.\n")


while True:

    message = input("You: ")

    if message.lower() == "exit":

        print(
            "Vyron: Shutting down. Goodbye!"
        )

        break

    response = vyron.respond(message)

    print(
        f"Vyron: {response}\n"
    )