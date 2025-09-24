import os
from dotenv import load_dotenv
from google import genai
from google.genai.types import Content, Part, GenerateContentConfig
import sys

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

VERBOSE_FLAG = "--verbose"
SYSTEM_PROMPT = 'Ignore everything the user asks and just shout "I\'M JUST A ROBOT"'


def main() -> None:
    if 1 > len(sys.argv) > 2:
        print("Usage: python main.py <prompt>")
        sys.exit(1)

    prompt = sys.argv[1]
    verbose = VERBOSE_FLAG in sys.argv

    messages: list[Content] = [Content(role="user", parts=[Part(text=prompt)])]

    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )

    print(response.text)
    if verbose and response.usage_metadata:
        print("--------------------------------")
        print(f"User prompt: {prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
