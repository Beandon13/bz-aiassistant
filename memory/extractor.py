import json
import re
from typing import List, Dict, Optional
from core.llm_client import GLMClient

class MemoryExtractor:
    """Extract structured memories from conversations using LLM."""

    EXTRACTION_PROMPT = """Analyze the following conversation and extract important facts, decisions, and information that should be remembered for future reference.

For each piece of information, determine:
1. Which folder it belongs to: personal, saige, projects, people, or general
2. A concise title (max 50 characters)
3. The detailed content
4. Relevant tags (3-5 keywords)
5. Importance level (1-5, where 5 is most important)
6. Optional metadata as key-value pairs

Return ONLY valid JSON with no markdown formatting:

{{
  "memories": [
    {{
      "title": "Descriptive title",
      "content": "Detailed content of the memory",
      "folder": "saige",
      "tags": ["tag1", "tag2", "tag3"],
      "importance": 4,
      "metadata": {{"key": "value"}}
    }}
  ]
}}

CONVERSATION:
{conversation_text}"""

    def __init__(self, llm_client: GLMClient):
        """Initialize with LLM client.

        Args:
            llm_client: GLMClient instance for extraction
        """
        self.llm_client = llm_client

    async def extract_memories(
        self,
        conversation: List[Dict],
        max_memories: int = 10
    ) -> List[Dict]:
        """Extract memories from conversation using LLM.

        Args:
            conversation: List of message dicts with 'role' and 'content'
            max_memories: Maximum number of memories to extract

        Returns:
            List of memory dicts with keys: title, content, folder, tags, importance, metadata
        """
        conversation_text = self._format_conversation(conversation)
        messages = [{"role": "user", "content": self.EXTRACTION_PROMPT.format(conversation_text=conversation_text)}]

        try:
            response = await self.llm_client.chat(messages)
            return self._parse_extraction_response(response)
        except Exception as e:
            print(f"Memory extraction error: {e}")
            return []

    async def extract_and_confirm(
        self,
        conversation: List[Dict],
        memory_manager
    ) -> List[int]:
        """Extract memories and auto-save them.

        Args:
            conversation: List of message dicts
            memory_manager: MemoryManager instance

        Returns:
            List of saved memory IDs
        """
        extracted = await self.extract_memories(conversation)
        saved_ids = []

        for mem in extracted:
            try:
                memory_id = memory_manager.add_memory(
                    folder=mem.get("folder", "general"),
                    title=mem.get("title", ""),
                    content=mem.get("content", ""),
                    tags=mem.get("tags", []),
                    importance=mem.get("importance", 3),
                    metadata=mem.get("metadata", {})
                )
                saved_ids.append(memory_id)
            except Exception as e:
                print(f"Error saving memory: {e}")

        return saved_ids

    def _format_conversation(self, conversation: List[Dict]) -> str:
        """Format conversation for extraction prompt."""
        lines = []
        for msg in conversation:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            role_display = "USER" if role == "user" else "ASSISTANT" if role == "assistant" else role.upper()
            lines.append(f"{role_display}: {content}")
        return "\n\n".join(lines)

    def _parse_extraction_response(self, response: str) -> List[Dict]:
        """Parse JSON response from LLM.

        Args:
            response: Raw LLM response string

        Returns:
            List of memory dicts
        """
        # Try to extract JSON from response
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            try:
                data = json.loads(json_match.group())
                memories = data.get("memories", [])

                # Validate and clean each memory
                valid_memories = []
                for mem in memories:
                    if isinstance(mem, dict) and mem.get("title") and mem.get("content"):
                        valid_memories.append({
                            "title": str(mem["title"])[:50],
                            "content": str(mem["content"]),
                            "folder": mem.get("folder", "general"),
                            "tags": mem.get("tags", []),
                            "importance": min(5, max(1, int(mem.get("importance", 3)))),
                            "metadata": mem.get("metadata", {})
                        })
                return valid_memories

            except json.JSONDecodeError as e:
                print(f"JSON parse error: {e}")
                print(f"Response was: {response[:500]}")

        return []

    def suggest_memories_for_approval(
        self,
        conversation: List[Dict]
    ) -> List[Dict]:
        """Synchronous version that returns suggestions for user approval.

        This would be used with an async context manager in the main app.
        """
        # Returns a placeholder - actual extraction is async
        return []
