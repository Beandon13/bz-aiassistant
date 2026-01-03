from textual.app import App, ComposeResult
from textual.containers import Container, Vertical
from textual.widgets import Header, Footer, Static
from textual import events

from ui.widgets.orb import PurpleOrb
from ui.widgets.chat import ChatWidget
from ui.widgets.input import CommandInput, CommandInput

from core.llm_client import GLMClient
from core.context_builder import ContextBuilder
from config import Config

from memory.sql_store import SQLStore
from memory.vector_store import VectorStore
from memory.memory_manager import MemoryManager
from memory.extractor import MemoryExtractor

from voice.audio_capture import AudioCapture
from voice.stt import SpeechToText

class AIAssistantApp(App):
    """Main AI Assistant application with voice, memory, and visualization."""

    TITLE = "AI Personal Assistant"
    SUB_TITLE = "Press Space to speak, /help for commands"
    CSS_PATH = "styles.tcss"

    BINDINGS = [
        ("ctrl+c", "quit", "Quit"),
        ("ctrl+l", "clear_screen", "Clear"),
        ("ctrl+m", "toggle_voice", "Toggle Voice"),
    ]

    def __init__(self):
        super().__init__()

        # Initialize directories
        Config.init_directories()

        # Initialize components
        self.sql_store = SQLStore(Config.DB_PATH)
        self.vector_store = VectorStore(str(Config.CHROMA_DIR), Config.EMBEDDING_MODEL, Config.EMBEDDING_DEVICE)
        self.memory_manager = MemoryManager(self.sql_store, self.vector_store)
        self.context_builder = ContextBuilder(self.memory_manager, self.sql_store)

        self.llm_client = GLMClient(
            Config.GLM_API_KEY,
            Config.GLM_API_URL,
            Config.GLM_MODEL
        )
        self.memory_extractor = MemoryExtractor(self.llm_client)

        self.audio_capture = AudioCapture(Config.AUDIO_SAMPLE_RATE, Config.AUDIO_CHUNK_SIZE)
        self.stt = SpeechToText(Config.WHISPER_MODEL)

        self.voice_enabled = True
        self.current_conversation = []

    def compose(self) -> ComposeResult:
        """Compose the UI layout."""
        yield Header()
        yield Container(
            PurpleOrb(id="orb"),
            ChatWidget(id="chat"),
            CommandInput(id="input", placeholder="Type a message or /help for commands...")
        )
        yield Footer()

    def on_mount(self):
        """Initialize app on mount."""
        self.orb = self.query_one("#orb", PurpleOrb)
        self.chat = self.query_one("#chat", ChatWidget)
        self.input = self.query_one("#input", CommandInput)

        # Welcome message
        self.chat.add_message("system", "AI Assistant initialized. Type /help for commands.")

    async def on_command_input_submitted(self, event):
        """Handle regular text input (not commands)."""
        message = event.value.strip()
        if message:
            await self._process_user_message(message)
            self.input.clear_input()

    async def on_command_input_command(self, event):
        """Handle slash commands."""
        await self._handle_command(event.command, event.args)
        self.input.clear_input()

    async def on_command_input_push_to_talk_start(self, event):
        """Handle push-to-talk start (spacebar pressed)."""
        if not self.voice_enabled:
            return

        self.orb.state = "listening"
        self.orb.amplitude = 0.0

        def amplitude_callback(amp: float):
            self.orb.amplitude = amp

        self.audio_capture.start_recording(amplitude_callback)

    async def on_command_input_push_to_talk_end(self, event):
        """Handle push-to-talk end (spacebar released)."""
        if not self.voice_enabled or not self.audio_capture.is_active():
            return

        audio_data = self.audio_capture.stop_recording()
        self.orb.state = "thinking"

        # Transcribe
        text = self.stt.transcribe(audio_data)
        if text:
            self.chat.add_message("user", f"[Voice: {text}]")
            await self._process_user_message(text)
        else:
            self.orb.state = "idle"
            self.chat.add_message("system", "No speech detected. Please try again.")

    async def _process_user_message(self, message: str):
        """Process user message and stream response."""
        # Add to conversation
        self.current_conversation.append({"role": "user", "content": message})

        # Build context with memories
        system_prompt, history = self.context_builder.build_context(
            message,
            self.chat.get_history()
        )

        # Prepare messages
        messages = history + [{"role": "user", "content": message}]

        # Stream response
        self.orb.state = "thinking"
        full_response = ""

        try:
            self.orb.state = "speaking"
            async for token in self.llm_client.stream_chat(messages, system_prompt):
                self.chat.add_streaming_token(token)
                full_response += token

            self.chat.end_streaming()
            self.current_conversation.append({"role": "assistant", "content": full_response})
            self.orb.state = "idle"

        except Exception as e:
            self.chat.add_message("system", f"Error: {str(e)}")
            self.orb.state = "idle"

    async def _handle_command(self, command: str, args: list):
        """Handle slash commands."""
        if command == "help":
            self._show_help()
        elif command == "remember":
            await self._cmd_remember(args)
        elif command == "search":
            await self._cmd_search(args)
        elif command == "list":
            await self._cmd_list(args)
        elif command == "voice":
            await self._cmd_voice(args)
        elif command == "extract":
            await self._cmd_extract()
        elif command == "new":
            await self._cmd_new()
        elif command == "delete":
            await self._cmd_delete(args)
        elif command == "stats":
            await self._cmd_stats()
        elif command in ["quit", "exit"]:
            self.exit()
        else:
            self.chat.add_message("system", f"Unknown command: /{command}. Type /help for available commands.")

    def _show_help(self):
        """Display help message."""
        help_text = """Available Commands:
  /help              - Show this help message
  /remember [folder] [title] - Create a new memory (interactive)
  /search [query]    - Search memories by semantic similarity
  /list [folder]     - List all memories (optionally in a folder)
  /voice on|off      - Toggle voice input mode
  /extract           - Extract memories from current conversation
  /new               - Start a new conversation
  /delete [id]       - Delete a memory by ID
  /stats             - Show memory statistics
  /quit, /exit       - Exit the application

Memory Folders: personal, saige, projects, people, general

Keyboard Shortcuts:
  Space (hold)       - Push-to-talk voice input
  Ctrl+L             - Clear screen
  Ctrl+M             - Toggle voice mode"""
        self.chat.add_message("system", help_text)

    async def _cmd_remember(self, args: list):
        """Create a new memory."""
        if len(args) < 2:
            self.chat.add_message("system", "Usage: /remember [folder] [title] [content]")
            return

        folder = args[0]
        title = args[1]
        content = " ".join(args[2:]) if len(args) > 2 else title

        try:
            memory_id = self.memory_manager.add_memory(
                folder=folder,
                title=title,
                content=content,
                tags=[]
            )
            self.chat.add_message("system", f"Memory saved (ID: {memory_id})")
        except Exception as e:
            self.chat.add_message("system", f"Error saving memory: {e}")

    async def _cmd_search(self, args: list):
        """Search memories."""
        if not args:
            self.chat.add_message("system", "Usage: /search [query]")
            return

        query = " ".join(args)
        results = self.memory_manager.search(query, n_results=5)

        if results:
            self.chat.add_message("system", f"Found {len(results)} relevant memories:")
            for mem in results[:5]:
                self.chat.add_message("system", f"  [{mem['folder']}] {mem['title']}: {mem['content'][:100]}...")
        else:
            self.chat.add_message("system", "No relevant memories found.")

    async def _cmd_list(self, args: list):
        """List memories."""
        folder = args[0] if args else None
        memories = self.memory_manager.list_memories(folder)

        self.chat.add_message("system", f"Found {len(memories)} memories:")
        for mem in memories[:10]:
            self.chat.add_message("system", f"  [{mem['id']}] [{mem['folder']}] {mem['title']}")

    async def _cmd_voice(self, args: list):
        """Toggle voice mode."""
        if args and args[0] == "off":
            self.voice_enabled = False
            self.chat.add_message("system", "Voice input disabled.")
        elif args and args[0] == "on":
            self.voice_enabled = True
            self.chat.add_message("system", "Voice input enabled.")
        else:
            self.voice_enabled = not self.voice_enabled
            status = "enabled" if self.voice_enabled else "disabled"
            self.chat.add_message("system", f"Voice input {status}.")

    async def _cmd_extract(self):
        """Extract memories from current conversation."""
        if not self.current_conversation:
            self.chat.add_message("system", "No conversation to extract from.")
            return

        self.chat.add_message("system", "Extracting memories from conversation...")
        memory_ids = await self.memory_extractor.extract_and_confirm(
            self.current_conversation,
            self.memory_manager
        )
        self.chat.add_message("system", f"Extracted and saved {len(memory_ids)} memories.")

    async def _cmd_new(self):
        """Start new conversation."""
        self.current_conversation = []
        self.chat.reset_history()

    async def _cmd_delete(self, args: list):
        """Delete a memory."""
        if not args:
            self.chat.add_message("system", "Usage: /delete [memory_id]")
            return

        try:
            memory_id = int(args[0])
            self.memory_manager.delete_memory(memory_id)
            self.chat.add_message("system", f"Memory {memory_id} deleted.")
        except ValueError:
            self.chat.add_message("system", "Invalid memory ID.")
        except Exception as e:
            self.chat.add_message("system", f"Error deleting memory: {e}")

    async def _cmd_stats(self):
        """Show memory statistics."""
        from config import Config
        stats = {}
        for folder in Config.MEMORY_FOLDERS:
            stats[folder] = len(self.memory_manager.list_memories(folder))

        total = sum(stats.values())
        stats_text = f"Memory Statistics:\n  Total: {total}\n"
        for folder, count in stats.items():
            stats_text += f"  {folder}: {count}\n"

        self.chat.add_message("system", stats_text)

    def action_clear_screen(self):
        """Clear the chat screen."""
        self.chat.clear()

    def action_toggle_voice(self):
        """Toggle voice input mode."""
        self.voice_enabled = not self.voice_enabled
        status = "enabled" if self.voice_enabled else "disabled"
        self.chat.add_message("system", f"Voice input {status}.")

    async def on_unmount(self):
        """Cleanup on app exit."""
        await self.llm_client.close()
        self.audio_capture.cleanup()
