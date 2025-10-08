import argparse
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from typing import cast

from call_function import available_functions, call_function
from config import MAX_ITER
from prompts import system_prompt


def main() -> None:
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Claude-like Chatbot but with Gemini because I'm broke"
    )

    parser.add_argument('user_prompt', help='Your prompt. Ensure it\'s enclosed in quotes.')
    parser.add_argument('-v', '--verbose', action='store_true', help='Enable verbose output')
    args = parser.parse_args()
    user_prompt: str = cast(str, args.user_prompt)
    verbose: bool = cast(bool, args.verbose)

    client = genai.Client(api_key=api_key)

    messages: list[types.Content] = []
    messages.append(types.Content(role="user", parts=[types.Part(text=user_prompt)]))

    if verbose:
        print(f"User prompt: {user_prompt}")

    iterations: int = 0

    while (iterations < MAX_ITER):
        try:
            response = generate_content(client, messages, verbose)
            if response:
                print(f"Final response:\n{response}")
                break
            iterations += 1
        except Exception as e:
            print(f"Error while generating content: {e}")
            break

def generate_content(client: genai.Client, messages: list[types.Content], verbose: bool) -> str | None:
    config = types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=system_prompt
    )
    response: types.GenerateContentResponse = client.models.generate_content(  # pyright: ignore[reportUnknownMemberType]
        model = "gemini-2.0-flash-001",
        contents = messages,
        config = config
    )

    usage_metadata: types.UsageMetadata | None = response.usage_metadata  # pyright: ignore[reportAssignmentType]

    if usage_metadata is not None:
        if verbose:
            print(f"Prompt tokens: {usage_metadata.prompt_token_count}")
            print(f"Response tokens: {usage_metadata.candidates_token_count}")  # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]

    candidates: list[types.Candidate] | None = response.candidates
    function_calls: list[types.FunctionCall] | None = response.function_calls

    if candidates:
        for candidate in candidates:
            if candidate.content:
                messages.append(candidate.content)

    if not function_calls:
        if verbose:
            print(f"Model response: {response.text}")
        return response.text

    function_responses: list[types.Part] = []

    for function_call in function_calls:
        try:
            function_call_result: types.Content = call_function(function_call, verbose)
            if function_call_result.parts:
                function_responses.append(function_call_result.parts[0])
            if verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")  # pyright: ignore[reportOptionalSubscript, reportUnknownMemberType, reportOptionalMemberAccess]
        except Exception as e:
            print(f"Error: while calling {function_call}\n{e}")

    messages.append(types.Content(role="user", parts=function_responses))
    
    return None

if __name__ == "__main__":
    main()
