"""Command definitions and handlers for the AI Assistant."""

COMMANDS = {
    "help": {
        "description": "Show all available commands",
        "usage": "/help",
        "args": []
    },
    "remember": {
        "description": "Create a new memory",
        "usage": "/remember [folder] [title] [content]",
        "args": ["folder", "title", "content?"]
    },
    "search": {
        "description": "Search memories by semantic similarity",
        "usage": "/search [query]",
        "args": ["query"]
    },
    "list": {
        "description": "List all memories (optionally in a folder)",
        "usage": "/list [folder]",
        "args": ["folder?"]
    },
    "voice": {
        "description": "Toggle voice input mode",
        "usage": "/voice [on|off]",
        "args": ["state?"]
    },
    "extract": {
        "description": "Extract memories from current conversation",
        "usage": "/extract",
        "args": []
    },
    "new": {
        "description": "Start a new conversation",
        "usage": "/new",
        "args": []
    },
    "delete": {
        "description": "Delete a memory by ID",
        "usage": "/delete [id]",
        "args": ["id"]
    },
    "stats": {
        "description": "Show memory statistics",
        "usage": "/stats",
        "args": []
    },
    "quit": {
        "description": "Exit the application",
        "usage": "/quit",
        "args": []
    }
}

VALID_FOLDERS = ["personal", "saige", "projects", "people", "general"]


def get_command_info(command_name: str) -> dict | None:
    """Get information about a command."""
    return COMMANDS.get(command_name)


def list_all_commands() -> list[str]:
    """Get list of all command names."""
    return list(COMMANDS.keys())