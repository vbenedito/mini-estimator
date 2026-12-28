"""S01: send one "hello" LLM call through Ollama and trace it in Langfuse.

Needs LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_BASE_URL in .env.

Run: uv run python scripts/hello_trace.py
"""

import os
import sys

import ollama
from dotenv import load_dotenv
from langfuse import get_client

REQUIRED_ENV = ("LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_BASE_URL")


def main() -> None:
    load_dotenv()
    missing = [name for name in REQUIRED_ENV if not os.getenv(name)]
    if missing:
        sys.exit(f"Missing in .env: {', '.join(missing)}")

    langfuse = get_client()
    if not langfuse.auth_check():
        sys.exit("Langfuse auth failed: check the keys and LANGFUSE_BASE_URL in .env")

    model = os.getenv("LLM_MODEL", "qwen3.5:9b")
    client = ollama.Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
    messages = [{"role": "user", "content": "Say hello to the Mini Estimator project in one sentence."}]

    # Outer span = the trace's root. Inner generation = the LLM call itself.
    with langfuse.start_as_current_observation(name="hello-trace", as_type="span", input=messages) as root:
        with langfuse.start_as_current_observation(
            name="ollama-chat", as_type="generation", model=model, input=messages
        ) as generation:
            response = client.chat(model=model, messages=messages, think=False)
            answer = response.message.content
            generation.update(
                output=answer,
                usage_details={
                    "input": response.prompt_eval_count or 0,
                    "output": response.eval_count or 0,
                },
            )
        root.update(output=answer)
        trace_id = langfuse.get_current_trace_id()

    langfuse.flush()  # send buffered events before the script exits
    print(f"answer: {answer}")
    print(f"trace:  {langfuse.get_trace_url(trace_id=trace_id)}")


if __name__ == "__main__":
    main()
