"""Entry point for the AI-powered multilingual voice assistant."""

from command_handler import CommandHandler
from gui import AssistantGUI
from memory import MemoryManager
from voice_module import VoiceEngine


def main():
    """Create the project modules and start the GUI."""
    memory_manager = MemoryManager()
    voice_engine = VoiceEngine()
    command_handler = CommandHandler(memory_manager)

    app = AssistantGUI(
        voice_engine=voice_engine,
        command_handler=command_handler,
        memory_manager=memory_manager,
    )
    app.run()


if __name__ == "__main__":
    main()
