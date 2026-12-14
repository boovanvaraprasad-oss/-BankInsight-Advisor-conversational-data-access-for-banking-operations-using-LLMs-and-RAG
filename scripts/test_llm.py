"""First LLM call: checks that the Gemini API key and library work."""

from dotenv import load_dotenv
from google import genai

# Put GEMINI_API_KEY from the .env file into the environment.
# The Gemini client reads it from there automatically.
load_dotenv()

# Kept in one place so it is easy to change if Google renames the model.
MODEL_NAME = "gemini-3.8-flash"

QUESTION = (
    "In two sentences, explain what a settlement failure is "
    "in securities trading."
)


def main():
    try:
        client = genai.Client()
        interaction = client.interactions.create(
            model=MODEL_NAME,
            input=QUESTION,
        )
        print("Model:", MODEL_NAME)
        print("Question:", QUESTION)
        print("Answer:", interaction.output_text)
    except Exception as error:
        print("LLM call failed.")
        print("Reason:", error)


if __name__ == "__main__":
    main()