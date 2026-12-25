import json
import urllib.error
import urllib.request

from parmesan_agents.response import Response


class LLM:
    """Minimal client for any OpenAI-compatible chat completions endpoint
    (OpenAI, Ollama, vLLM, LM Studio, ...), using only the standard library."""

    def __init__(
        self,
        model: str,
        base_url: str,
        api_key: str,
        think: bool = False,
        timeout: float = 120,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.think = think  # ask the model to emit its reasoning, if supported
        self.timeout = timeout  # seconds

    def generate(self, messages: list[dict], tools: list | None = None) -> Response:
        """Send `messages` (and optional tool schemas) and return a `Response`."""
        payload: dict = {"model": self.model, "messages": messages}
        if tools:
            payload["tools"] = tools
        if self.think:
            # Non-standard flag; only sent when enabled since strict servers may reject it.
            payload["think"] = True

        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as http_response:
                body = json.load(http_response)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"LLM request failed ({e.code}): {detail}") from e
        except urllib.error.URLError as e:
            raise RuntimeError(f"Could not reach LLM at {self.base_url}: {e.reason}") from e

        choice = body["choices"][0]
        message = choice["message"]

        # Servers expose reasoning under different field names.
        reasoning = message.get("reasoning") or message.get("reasoning_content")

        # The model may request several tools in one turn; keep them all, in order.
        tool_calls = [
            {
                "id": call.get("id"),
                "name": call["function"]["name"],
                "arguments": json.loads(call["function"].get("arguments") or "{}"),
            }
            for call in message.get("tool_calls") or []
        ]

        return Response(
            content=message.get("content") or "",
            reasoning=reasoning,
            tool_calls=tool_calls,
            metadata={
                "model": body.get("model"),
                "finish_reason": choice.get("finish_reason"),
                "usage": body.get("usage"),
            },
        )
