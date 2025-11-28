import sys
import os
import argparse

# Add the current directory to sys.path to ensure we can import backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend import chat_with_ollama, chat_with_openai

def main():
    parser = argparse.ArgumentParser(description="AI Chaos Observability Client")
    parser.add_argument("prompt", nargs="?", default="Check the request rate of the podinfo application.", help="The prompt to send to the AI")
    parser.add_argument("--provider", choices=["ollama", "openai"], default="ollama", help="The AI provider to use (default: ollama)")
    parser.add_argument("--model", help="The model to use (default: mistral-nemo for ollama, gpt-4o for openai)")
    
    args = parser.parse_args()
    
    print(f"User: {args.prompt}")
    print(f"Provider: {args.provider}")

    response = ""
    tool_logs = []

    if args.provider == "ollama":
        model = args.model if args.model else "mistral-nemo"
        print(f"Model: {model}")
        response, tool_logs = chat_with_ollama(args.prompt, model=model)
    elif args.provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("Error: OPENAI_API_KEY environment variable is not set.")
            sys.exit(1)
        model = args.model if args.model else "gpt-4o"
        print(f"Model: {model}")
        response, tool_logs = chat_with_openai(args.prompt, api_key, model=model)

    # Print tool execution logs
    for log in tool_logs:
        if "name" in log:
            print(f"AI is calling tool: {log['name']} with args: {log['args']}")
        if "result" in log:
            # Truncate result for display if too long
            result_str = str(log['result'])
            display_result = (result_str[:200] + '...') if len(result_str) > 200 else result_str
            print(f"Tool Result: {display_result}")

    print(f"\nAI: {response}")

if __name__ == "__main__":
    main()
