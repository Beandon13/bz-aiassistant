from textual.widget import Widget
from textual.reactive import reactive
from rich.text import Text
from rich.style import Style
import math
import time

class PurpleOrb(Widget):
    """Animated purple orb visualization for the AI assistant.

    States:
    - idle: Slowly pulsing orb
    - listening: Reacts to audio amplitude
    - thinking: Rotating/spinning animation
    - speaking: Fast pulsing with streaming tokens
    """

    DEFAULT_CSS = """
    PurpleOrb {
        height: 20%;
        content-align: center middle;
    }
    """

    state = reactive("idle")  # idle, listening, thinking, speaking
    amplitude = reactive(0.0)  # Audio reactivity (0-1000+)

    def __init__(self):
        super().__init__()
        self._frame = 0
        self._start_time = time.time()

    def on_mount(self):
        """Set up 60 FPS animation loop."""
        self.set_interval(1/60, self.animate)

    def animate(self):
        """Update animation state each frame."""
        self._frame += 1
        self.refresh()

    def _get_color(self) -> str:
        """Get color based on current state."""
        colors = {
            "idle": "#9D4EDD",
            "listening": "#C77DFF",
            "thinking": "#7B2CBF",
            "speaking": "#E0AAFF"
        }
        return colors.get(self.state, "#9D4EDD")

    def _render_idle_orb(self, width: int, height: int) -> Text:
        """Render pulsing idle orb."""
        elapsed = time.time() - self._start_time
        pulse = 0.8 + 0.2 * math.sin(elapsed * 2)  # 0.8-1.2 scale

        cx, cy = width // 2, height // 2
        max_radius = min(width, height) // 3 * pulse

        orb_chars = ["●", "◉", "○", "◌"]
        char_idx = int(elapsed * 4) % len(orb_chars)
        main_char = orb_chars[char_idx]

        lines = []
        for y in range(height):
            line = ""
            for x in range(width):
                dist = math.sqrt((x - cx)**2 + (y - cy)**2)
                if dist < max_radius:
                    line += main_char
                else:
                    line += " "
            lines.append(line)

        text = Text("\n".join(lines))
        text.style = Style(color=self._get_color(), bold=True)
        return text

    def _render_listening_orb(self, width: int, height: int) -> Text:
        """Render orb that reacts to audio amplitude."""
        base_radius = min(width, height) // 3
        pulse = 1.0 + min(self.amplitude / 1000.0, 0.5)

        elapsed = time.time() - self._start_time
        ripple_offset = int((elapsed * 20) % 10)

        cx, cy = width // 2, height // 2

        lines = []
        for y in range(height):
            line = ""
            for x in range(width):
                dist = math.sqrt((x - cx)**2 + (y - cy)**2)
                ring_dist = (dist + ripple_offset) % 20

                if dist < base_radius * pulse:
                    line += "●"
                elif ring_dist < 2:
                    line += "○"
                else:
                    line += " "
            lines.append(line)

        text = Text("\n".join(lines))
        text.style = Style(color=self._get_color(), bold=True)
        return text

    def _render_thinking_orb(self, width: int, height: int) -> Text:
        """Render spinning/rotating thinking orb."""
        elapsed = time.time() - self._start_time
        rotation = int(elapsed * 180) % 360

        cx, cy = width // 2, height // 2
        max_radius = min(width, height) // 3

        lines = []
        for y in range(height):
            line = ""
            for x in range(width):
                dist = math.sqrt((x - cx)**2 + (y - cy)**2)
                if dist < max_radius:
                    angle = math.atan2(y - cy, x - cx)
                    deg = math.degrees(angle) + rotation
                    char_idx = int((deg % 45) / 45 * 4) % 4
                    chars = ["●", "◉", "○", "◌"]
                    line += chars[char_idx]
                else:
                    line += " "
            lines.append(line)

        text = Text("\n".join(lines))
        text.style = Style(color=self._get_color(), bold=True)
        return text

    def _render_speaking_orb(self, width: int, height: int) -> Text:
        """Render orb that pulses with each token (fast pulse)."""
        elapsed = time.time() - self._start_time
        pulse = 0.9 + 0.1 * math.sin(elapsed * 10)  # Fast pulse

        cx, cy = width // 2, height // 2
        max_radius = min(width, height) // 3 * pulse

        lines = []
        for y in range(height):
            line = ""
            for x in range(width):
                dist = math.sqrt((x - cx)**2 + (y - cy)**2)
                if dist < max_radius:
                    line += "●"
                else:
                    line += " "
            lines.append(line)

        text = Text("\n".join(lines))
        text.style = Style(color=self._get_color(), bold=True)
        return text

    def render(self):
        """Main render method - delegates based on state."""
        size = self.size
        width, height = size.width, size.height

        renderers = {
            "idle": self._render_idle_orb,
            "listening": self._render_listening_orb,
            "thinking": self._render_thinking_orb,
            "speaking": self._render_speaking_orb
        }

        renderer = renderers.get(self.state, self._render_idle_orb)
        return renderer(width, height)
