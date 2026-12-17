"""First LLM call: checks that the Gemini API key and library work."""

from dotenv import load_dotenv
from google import genai

# Put GEMINI_API_KEY from the .env file into the environment.
# The Gemini client reads it from there automatically.
load_dotenv()

# Fallback list: if a model hits its rate limit or fails, try the next one.
MODELS = [
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
]

QUESTION = (
    "In two sentences, explain what a settlement failure is "
    "in securities trading."
)


def main():
    # Use 1 retry attempt so a 429 fails fast and falls back to the next model
    # instead of sleeping for minutes on Retry-After.
    client = genai.Client(
        http_options={"timeout": 30000, "retry_options": {"attempts": 1}}
    )
    for model_name in MODELS:
        try:
            interaction = client.interactions.create(
                model=model_name,
                input=QUESTION,
            )
            print("Model:", model_name)
            print("Question:", QUESTION)
            print("Answer:", interaction.output_text)
            return
        except Exception as error:
            print(f"{model_name} failed: {error}")

    print("All models failed.")


if __name__ == "__main__":
    main()