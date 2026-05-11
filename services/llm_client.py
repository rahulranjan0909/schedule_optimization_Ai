import json
import re
from typing import Any

from openai import AzureOpenAI, OpenAI

from app import config


class LLMClient:
    def __init__(self):
        self.provider = config.AI_PROVIDER
        self.model = config.OPEN_SOURCE_MODEL
        self.client = None
        self.available = True
        self.last_error = None

        if self.provider == "open_source":
            self.client = OpenAI(
                api_key=config.OPEN_SOURCE_API_KEY,
                base_url=config.OPEN_SOURCE_API_BASE,
                timeout=10,
            )
        elif self.provider == "azure":
            self.client = AzureOpenAI(
                api_key=config.AZURE_OPENAI_API_KEY,
                azure_endpoint=config.AZURE_OPENAI_ENDPOINT,
                api_version=config.AZURE_OPENAI_API_VERSION,
                timeout=10,
            )
            self.model = config.AZURE_OPENAI_DEPLOYMENT

    def is_enabled(self):
        return (
            self.available
            and self.provider in {"open_source", "azure"}
            and self.client is not None
        )

    def chat_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any] | None:
        if not self.is_enabled() or not self.model:
            return None

        try:
            return self._chat_json(system_prompt, user_prompt, use_response_format=True)
        except Exception as exc:
            self.last_error = str(exc)

            if self.provider == "open_source":
                try:
                    return self._chat_json(
                        system_prompt,
                        user_prompt,
                        use_response_format=False,
                    )
                except Exception as retry_exc:
                    self.last_error = str(retry_exc)

            self.available = False
            return None

    def _chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        use_response_format: bool,
    ) -> dict[str, Any] | None:
        request = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.1,
        }

        if use_response_format:
            request["response_format"] = {"type": "json_object"}

        response = self.client.chat.completions.create(**request)
        content = response.choices[0].message.content
        if not content:
            return None

        return self._parse_json(content)

    def _parse_json(self, content: str) -> dict[str, Any] | None:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if not match:
                return None
            return json.loads(match.group(0))
