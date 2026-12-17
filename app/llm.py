from dotenv import load_dotenv
from google import genai

# Puts GEMINI_API_KEY from the .env file into the environment.
load_dotenv()

# Kept in one place so it is easy to change.
MODEL_NAME = "gemini-3.5-flash-lite"

_client = None


def _get_client():
    """Create the Gemini client once and reuse it."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def ask_llm(prompt):
    """Send one prompt to the LLM and return its answer as plain text."""
    interaction = _get_client().interactions.create(
        model=MODEL_NAME,
        input=prompt,
    )
    return interaction.output_text