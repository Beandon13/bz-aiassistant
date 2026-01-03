from textual.widgets import ScrollView
from rich.text import Text
from rich.panel import Panel
from rich import box

class ChatWidget(ScrollView):
    """Scrollable chat display widget."""

    DEFAULT_CSS = """
    ChatWidget {
        height: 1fr;
    }
    """

    def __init__(self):
        super().__init__()
        self.messages = []

    def add_message(self, role: str, content: str):
        """Add a message to the chat.

        Args:
            role: 'user', 'assistant', or 'system'
            content: Message content
        """
        self.messages.append({"role": role, "content": content})
        self._render_all_messages()

    def add_streaming_token(self, token: str):
        """Add a token to the current assistant message (streaming).

        Args:
            token: Text token to append
        """
        if not self.messages or self.messages[-1]["role"] != "assistant":
            self.messages.append({"role": "assistant", "content": ""})
        self.messages[-1]["content"] += token
        self._render_all_messages()
        self.scroll_end(animate=False)

    def end_streaming(self):
        """Mark the end of a streaming response."""
        # Ensure final render is complete
        self._render_all_messages()

    def clear(self):
        """Clear all messages."""
        self.messages = []
        self.remove_children()

    def _render_all_messages(self):
        """Render all messages."""
        self.remove_children()

        for msg in self.messages:
            role = msg["role"]
            content = msg["content"]

            if role == "user":
                text = Text(f"You: {content}", style="bold cyan")
                title = "[bold cyan]You[/bold cyan]"
            elif role == "assistant":
                text = Text(f"Assistant: {content}", style="bold purple")
                title = "[bold purple]Assistant[/bold purple]"
            else:  # system
                text = Text(f"System: {content}", style="dim yellow")
                title = "[bold dim yellow]System[/bold dim yellow]"

            panel = Panel(
                text,
                title=title,
                title_align="left",
                border_style="bright_black" if role == "system" else "purple" if role == "assistant" else "cyan",
                box=box.ROUNDED,
                padding=(0, 1)
            )
            self.mount(panel)

        self.scroll_end(animate=False)

    def get_history(self) -> list[dict]:
        """Get conversation history for LLM context."""
        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in self.messages
            if msg["role"] in ["user", "assistant"]
        ]

    def reset_history(self):
        """Start a new conversation."""
        self.clear()
        self.add_message("system", "New conversation started.")
