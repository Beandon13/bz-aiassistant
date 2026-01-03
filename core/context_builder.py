from typing import List, Dict, Optional

class ContextBuilder:
    def __init__(self, memory_manager, sql_store):
        self.memory = memory_manager
        self.sql = sql_store

    def build_context(
        self,
        user_message: str,
        conversation_history: List[Dict],
        max_memories: int = 10
    ) -> tuple[str, List[Dict]]:
        """Build system prompt with relevant memories and return updated history."""

        # Search relevant memories
        relevant_memories = self.memory.search(
            user_message,
            n_results=max_memories
        )

        # Format memories
        memory_text = self._format_memories(relevant_memories)

        # Build system prompt
        system_prompt = f"""You are an advanced personal AI assistant specializing in brainstorming and app development.

Key characteristics:
- Concise and conversational in tone
- Expert in software development, especially mobile apps
- Proactive in suggesting ideas and solutions
- Remember and reference past conversations and stored memories
- Ask clarifying questions when needed
- Focus on actionable insights

=== RELEVANT MEMORIES ===
{memory_text}

When responding:
- Reference relevant memories naturally (don't say "according to your memories")
- Build on previous discussions about projects
- Be specific and practical
- Keep brainstorming sessions focused and productive
"""

        return system_prompt, conversation_history

    def _format_memories(self, memories: List[Dict]) -> str:
        """Format memories for inclusion in prompt."""
        if not memories:
            return "No relevant memories found."

        formatted = []
        for mem in memories:
            folder = mem.get('folder', 'general').upper()
            content = mem.get('content', '')
            importance = mem.get('importance', 3)
            title = mem.get('title', '')
            formatted.append(f"[{folder}] (importance: {importance})\n  Title: {title}\n  {content}")

        return "\n\n".join(formatted)

    async def extract_memories_from_conversation(
        self,
        conversation: List[Dict],
        llm_client
    ) -> List[Dict]:
        """Use LLM to extract memories from conversation."""
        from core.llm_client import GLMClient

        conversation_text = self._format_conversation_for_extraction(conversation)

        extraction_prompt = f"""Analyze the following conversation and extract important facts, decisions, and information that should be remembered for future reference.

For each piece of information, determine:
1. Which folder it belongs to: personal, saige, projects, people, or general
2. A concise title (max 50 characters)
3. The detailed content
4. Relevant tags (3-5 keywords)
5. Importance level (1-5, where 5 is most important)

Return ONLY valid JSON with no markdown formatting:

{{
  "memories": [
    {{
      "title": "Descriptive title",
      "content": "Detailed content of the memory",
      "folder": "saige",
      "tags": ["tag1", "tag2", "tag3"],
      "importance": 4
    }}
  ]
}}

CONVERSATION:
{conversation_text}"""

        messages = [{"role": "user", "content": extraction_prompt}]

        import json
        import re
        response = await llm_client.chat(messages)

        # Parse JSON response
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                data = json.loads(json_match.group())
                return data.get("memories", [])
        except json.JSONDecodeError as e:
            print(f"Failed to parse extracted memories: {e}")

        return []

    def _format_conversation_for_extraction(self, conversation: List[Dict]) -> str:
        """Format conversation for memory extraction."""
        lines = []
        for msg in conversation:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            lines.append(f"{role.upper()}: {content}")
        return "\n\n".join(lines)
