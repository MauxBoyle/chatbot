

def main():
    import os
    from dotenv import load_dotenv
    import argparse
    from functions.prompts import system_prompt
    from functions.call_function import available_functions, call_function, function_map

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`

    # print("DEBUG GEMINI_API_KEY:", os.environ.get("GEMINI_API_KEY"))
    # print(f"args is {args.user_prompt}")

    if api_key is None:
        raise RuntimeError("RuntimeError: no API key")

    from google import genai

    client = genai.Client(api_key=api_key)

    from google.genai import types

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]  

    for _ in range(20):
        response = client.models.generate_content(
        model='gemini-2.5-flash', 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt),
        )
        if response.usage_metadata is None:
            raise RuntimeError("RuntimeError: failed API request")

        if response.candidates:
            for item in response.candidates:
                messages.append(item.content)

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
        

        if response.function_calls:
            list_of_function_results = []
            for call in response.function_calls:
                #print(f"Calling function: {call.name}({call.args})")
                function_call_result = call_function(call, verbose=True)
                if function_call_result.parts is None:
                    raise Exception("no parts")
                elif function_call_result.parts[0].function_response is None:
                    raise Exception("parts but no response")
                else:
                    list_of_function_results.append(function_call_result.parts[0])
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=list_of_function_results))

        else:
            print("Final response:")
            print(response.text)
            return

    print("Agent did not finish after 20 iterations.")
    sys.exit(1)

if __name__ == "__main__":
    main()
