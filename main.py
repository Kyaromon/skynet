import sys
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from functions.call_function import call_function, available_functions
from functions.get_file_contents import *

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

def main():
    load_dotenv()

    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I fix the calculator?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}\n")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    generate_content(client, messages, verbose)

def generate_content(client, messages, verbose):
    MAX_ITERATIONS = 20
    iteration = 0

    if not any(m.role == "user" for m in messages):
        system_content = types.Content(
            role="user",
            parts=[types.Part(text=system_prompt)]
        )
        messages = [system_content] + messages

    while iteration < MAX_ITERATIONS:
        iteration += 1
        if verbose:
            print(f"\n--- Iteration {iteration} ---")

        try:

            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                ),
            )

            if verbose:
                print("Prompt tokens:", response.usage_metadata.prompt_token_count)
                print("Response tokens:", response.usage_metadata.candidates_token_count)

            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

            if not response.function_calls:

                if response.text.strip():
                    print(response.text)
                    return response.text
                else:
                    if verbose:
                        print("No function calls and no text response. Waiting for next step.")
                    continue
            else:
                if verbose:
                    print(f"Function calls detected: {len(response.function_calls)}")

            function_responses = []
            for function_call in response.function_calls:
                try:
                    result = call_function(function_call, verbose)
                    if result and result.parts and result.parts[0].function_response:
                        function_responses.append(result.parts[0])
                        if verbose:
                            print(f"-> {result.parts[0].function_response.response}")
                except Exception as e:
                    if verbose:
                        print(f"Error executing function: {e}")
                    error_response = types.Part(
                        function_response=types.FunctionResponse(
                            name=function_call.name,
                            response={"error": str(e)}
                        )
                    )
                    function_responses.append(error_response)

            if not function_responses:
                raise Exception("No valid function responses generated.")

            tool_response_content = types.Content(
                role="user",
                parts=function_responses
            )
            messages.append(tool_response_content)

        except Exception as e:
            print(f"Error during generate_content iteration {iteration}: {e}")
            if iteration >= MAX_ITERATIONS:
                print("Maximum iterations reached. Ending conversation.")
            continue

    print("Agent reached maximum iterations without producing a final answer.")

if __name__ == "__main__":
    main()
