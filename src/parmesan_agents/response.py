from dataclasses import dataclass, field


@dataclass
class Response:
    """Normalized result of a single LLM call."""

    content: str = ""  # the text answer
    reasoning: str | None = None  # model's thinking, if it exposed any
    tool_calls: list[dict] = field(default_factory=list)  # requested tools: [{"id", "name", "arguments"}]
    metadata: dict | None = None  # extras such as model name, finish reason, token usage
