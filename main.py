#!/usr/bin/env python3
"""
AI Personal Assistant with Memory & Voice

A terminal-based AI assistant featuring:
- Persistent memory with semantic search (RAG)
- Voice input with speech-to-text
- Animated purple orb visualization
- Streaming LLM responses
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from ui.app import AIAssistantApp
from config import Config


def main():
    """Main entry point for the AI Assistant application."""
    # Check API key
    if not Config.GLM_API_KEY:
        print("Error: GLM_API_KEY not set!")
        print("Please create a .env file with your GLM API key:")
        print("  GLM_API_KEY=your-api-key-here")
        sys.exit(1)

    # Initialize directories
    Config.init_directories()

    # Run the app
    app = AIAssistantApp()
    app.run()


if __name__ == "__main__":
    main()
