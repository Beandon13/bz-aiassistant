import httpx
import json
import asyncio
from typing import AsyncIterator, List, Dict, Optional

class GLMClient:
    def __init__(self, api_key: str, base_url: str, model: str):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.client = httpx.AsyncClient(timeout=60.0)

    async def stream_chat(
        self,
        messages: List[Dict],
        system_prompt: Optional[str] = None
    ) -> AsyncIterator[str]:
        """Stream chat responses from GLM API.

        Yields individual content tokens as they arrive.
        """
        all_messages = []
        if system_prompt:
            all_messages.append({"role": "system", "content": system_prompt})
        all_messages.extend(messages)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": all_messages,
            "stream": True
        }

        try:
            async with self.client.stream(
                "POST",
                self.base_url,
                headers=headers,
                json=payload
            ) as response:
                if response.status_code != 200:
                    error_text = await response.aread()
                    raise Exception(f"API Error {response.status_code}: {error_text}")

                async for line in response.aiter_lines():
                    if not line.strip():
                        continue

                    if line.startswith("data: "):
                        data = line[6:].strip()
                        if data == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data)
                            if "choices" in chunk and len(chunk["choices"]) > 0:
                                delta = chunk["choices"][0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    yield content
                        except json.JSONDecodeError:
                            continue
        except httpx.TimeoutError:
            raise Exception("Request timed out")
        except Exception as e:
            raise Exception(f"Streaming error: {e}")

    async def chat(self, messages: List[Dict], system_prompt: Optional[str] = None) -> str:
        """Non-streaming chat - returns complete response."""
        response_parts = []
        async for token in self.stream_chat(messages, system_prompt):
            response_parts.append(token)
        return "".join(response_parts)

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
