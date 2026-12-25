"""Call Claude through the project's LLM class.

Usage:
    put ANTHROPIC_API_KEY=sk-ant-... in .env
    uv run --env-file .env call_claude.py "Why is the sky blue?"
"""
import os
import sys

from parmesan_agents.llm import LLM

# Anthropic's OpenAI-compatible endpoint, so the existing LLM class works as is.
llm = LLM(
    model="claude-sonnet-5-5",
    base_url="https://api.anthropic.com/v1",
    api_key=os.environ["ANTHROPIC_API_KEY"],
)

prompt = " ".join(sys.argv[1:]) or "Say hello in one sentence."
response = llm.generate([{"role": "user", "content": prompt}])

print(response.content)
print(f"\n[{response.metadata['model']}, usage: {response.metadata['usage']}]")
