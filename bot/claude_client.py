import anthropic

DEFAULT_MODEL = "claude-haiku-4-5-20251001"
DEFAULT_SYSTEM = "You are a helpful assistant. Respond concisely."


class ClaudeClient:
    def __init__(self, api_key: str, model: str = DEFAULT_MODEL, system_prompt: str = DEFAULT_SYSTEM):
        self._client = anthropic.AsyncAnthropic(api_key=api_key)
        self._model = model
        self._system = system_prompt

    async def chat(self, messages: list[dict]) -> str:
        response = await self._client.messages.create(
            model=self._model,
            max_tokens=2048,
            system=self._system,
            messages=messages,
        )
        return response.content[0].text
