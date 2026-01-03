# AI Personal Assistant

An intelligent personal assistant with voice interaction, memory system, and semantic search capabilities.

## Features

- Voice input/output using Whisper
- Semantic memory retrieval with vector embeddings
- Context-aware conversations
- Beautiful terminal UI with Textual
- Local-first architecture with ChromaDB

## Prerequisites

### macOS

Before installing dependencies, you need to install PortAudio:

```bash
brew install portaudio
```

## Installation

1. Clone the repository and navigate to the project directory

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure your environment:
```bash
cp .env.example .env
```

Edit `.env` and add your GLM API key:
```
GLM_API_KEY=your-actual-api-key-here
```

## Usage

Run the assistant:
```bash
python main.py
```

## Project Structure

- `core/` - Core AI assistant logic
- `memory/` - Memory management and vector storage
- `voice/` - Speech recognition and synthesis
- `ui/` - Terminal user interface
- `utils/` - Utility functions
- `data/` - Local data storage (gitignored)

## Configuration

Edit `config.py` to customize:
- Memory categories
- UI colors and refresh rates
- Model parameters
- Audio settings
