from textual.widgets import Input
from textual import events
from textual.message import Message

class CommandInput(Input):
    """Input widget with command parsing and push-to-talk support."""

    class Command(Message):
        """Command message raised when user enters a slash command."""
        def __init__(self, command: str, args: list[str]):
            super().__init__()
            self.command = command
            self.args = args

    class PushToTalkStart(Message):
        """Raised when spacebar is pressed (push-to-talk start)."""
        pass

    class PushToTalkEnd(Message):
        """Raised when spacebar is released (push-to-talk end)."""
        pass

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._space_held = False

    def on_key(self, event: events.Key):
        """Handle keyboard input including spacebar for push-to-talk."""
        # Handle spacebar for push-to-talk
        if event.key == "space":
            if not event.is_pressed and not self._space_held:
                # Spacebar typed normally (toggle voice mode)
                self.value += " "
            else:
                # Push-to-talk
                if event.is_pressed:
                    self._space_held = True
                    self.post_message(self.PushToTalkStart())
                else:
                    self._space_held = False
                    self.post_message(self.PushToTalkEnd())
            return

        # Enter key - submit or command
        if event.key == "enter":
            value = self.value.strip()
            if value.startswith("/"):
                parts = value[1:].split()
                if parts:
                    self.post_message(self.Command(parts[0], parts[1:]))
                    self.value = ""
            else:
                # Regular input submission
                if value:
                    self.post_message(self.Submitted(self))
            return

        super().on_key(event)

    def clear_input(self):
        """Clear the input field."""
        self.value = ""
