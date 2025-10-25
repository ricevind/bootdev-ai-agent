from ast import Dict
from collections.abc import Callable
import os
from typing import Any, Protocol
from dotenv import load_dotenv
from google import genai
import google.genai.types as types
import sys

from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

VERBOSE_FLAG = "--verbose"
SYSTEM_PROMPT = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""


available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)


class AgentFuncTool(Protocol):
    def __call__(self, working_directory: str, *args: Any, **kwds: Any) -> str: ...


func_repository: dict[str | None, AgentFuncTool] = {
    schema_get_files_info.name: get_files_info,
    schema_get_file_content.name: get_file_content,
    schema_run_python_file.name: run_python_file,
    schema_write_file.name: write_file,
}


def call_function(function_call_part: types.FunctionCall, verbose: bool = False):
    print(
        f"Calling function: {function_call_part.name}({function_call_part.args})"
        if verbose
        else f"- Calling function: {function_call_part.name}"
    )

    working_directory = "./calculator"

    func = func_repository[function_call_part.name]

    if not func:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name or "",
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )

    result = func(working_directory, **(function_call_part.args or {}))

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name or "",
                response={"result": result},
            )
        ],
    )


def main() -> None:
    if 1 > len(sys.argv) > 2:
        print("Usage: python main.py <prompt>")
        sys.exit(1)

    prompt = sys.argv[1]
    # prompt = "How many files are in the current directory?"
    verbose = VERBOSE_FLAG in sys.argv

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=prompt)])
    ]

    iteration_count = 0

    while True:
        iteration_count += 1

        if iteration_count > 20:
            raise Exception("Reached iteration limit")

        response = client.models.generate_content(
            model="gemini-2.0-flash-001",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT, tools=[available_functions]
            ),
        )

        if response.function_calls:

            for index, function_call in enumerate(response.function_calls):
                if response.candidates:
                    function_call_request = response.candidates[index]
                    function_call_request_content = function_call_request.content
                    if function_call_request_content:
                        messages.append(function_call_request_content)

                function_call_result = call_function(function_call, verbose)
                if not function_call_result.parts:
                    raise Exception("Fatal tool call")

                match function_call_result.parts[0].function_response:
                    case None:
                        raise Exception("Fatal tool response")
                    case _:
                        messages.append(function_call_result)

            continue

        if response.text:
            break

    print(response.text)
    if verbose and response.usage_metadata:
        print("--------------------------------")
        print(f"User prompt: {prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
