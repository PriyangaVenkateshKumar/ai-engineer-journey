"""AskCLI core: ask one question, print the answer plus tokens and cost.

Run:  python -m askcli.ask "Explain Kubernetes to a 5 year old"
"""

import argparse  # built-in CLI argument parser (like commander/yargs in Node)
import os
import sys
import time
from dataclasses import dataclass  # @dataclass ≈ a TS interface that also writes the constructor

from dotenv import load_dotenv

from askcli.pricing import cost_usd

DEFAULT_MODEL = "gpt-4o-mini"
SYSTEM_PROMPT = "You are a concise, friendly assistant. Answer in at most 5 sentences."
MAX_INPUT_TOKENS = 2_000  # a guardrail: refuse giant questions before paying for them


@dataclass
class Answer:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    cost: float
    latency_s: float


def ask(question: str, client, model: str = DEFAULT_MODEL) -> Answer:
    """Send one question to the model and return an Answer.

    `client` is passed in (dependency injection) so tests can hand in a fake
    instead of calling the real, paid API. Same trick as mocking fetch in Jest.
    """
    start = time.perf_counter()  # high-resolution timer, like performance.now()

    # The actual network call. Under the hood: POST https://api.openai.com/v1/responses
    response = client.responses.create(
        model=model,
        instructions=SYSTEM_PROMPT,  # the "system" message: rules for the model
        input=question,              # the user's message
        max_output_tokens=300,       # hard cap on what we pay for output
    )

    latency = time.perf_counter() - start
    usage = response.usage  # the server tells us exactly how many tokens it billed
    return Answer(
        text=response.output_text,
        model=model,
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        cost=cost_usd(model, usage.input_tokens, usage.output_tokens),
        latency_s=latency,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ask an LLM one question and see the cost.")
    parser.add_argument("question", help="your question, in quotes")
    parser.add_argument("--model", default=None, help="override the model name")
    args = parser.parse_args(argv)

    load_dotenv()  # reads .env into os.environ
    model = args.model or os.getenv("OPENAI_MODEL", DEFAULT_MODEL)

    if not os.getenv("OPENAI_API_KEY"):
        print("Missing OPENAI_API_KEY. Copy .env.example to .env and add your key.", file=sys.stderr)
        return 1

    # Count tokens locally first: cheap, offline, and lets us refuse big inputs.
    from askcli.tokens import count_tokens, get_encoder

    estimated = count_tokens(question := args.question, get_encoder(model))
    if estimated > MAX_INPUT_TOKENS:
        print(f"Question is ~{estimated} tokens; limit is {MAX_INPUT_TOKENS}.", file=sys.stderr)
        return 2

    from openai import OpenAI  # imported here so tests never need a key

    client = OpenAI()  # reads OPENAI_API_KEY from the environment automatically
    answer = ask(question, client, model)

    print(answer.text)
    print("-" * 60)
    # f-string ≈ JS template literal. :.6f = 6 decimal places, :.2f = 2.
    print(
        f"model={answer.model}  in={answer.input_tokens} tok (local estimate {estimated})  "
        f"out={answer.output_tokens} tok  cost=${answer.cost:.6f}  latency={answer.latency_s:.2f}s"
    )
    return 0


# Only runs when executed directly, not when imported (like `if (require.main === module)`).
if __name__ == "__main__":
    sys.exit(main())
