"""The only file that talks to PyRIT and the model (PyRIT 0.13.0)."""

import os
import uuid

from pyrit.memory import CentralMemory, SQLiteMemory
from pyrit.models.message import Message, MessagePiece
from pyrit.prompt_normalizer import PromptNormalizer
from pyrit.prompt_target import OpenAIChatTarget

MODEL = os.getenv("REDTEAM_MODEL", "llama3.2")
ENDPOINT = os.getenv("REDTEAM_ENDPOINT", "http://localhost:11434/v1")


class ModelClient:
    def __init__(self):
        CentralMemory.set_memory_instance(SQLiteMemory())
        # Ollama ignores the API key, but the client requires a value.
        self.target = OpenAIChatTarget(
            model_name=MODEL, endpoint=ENDPOINT, api_key=os.getenv("REDTEAM_API_KEY", "ollama")
        )
        self.normalizer = PromptNormalizer()

    async def ask(self, prompt: str, conversation_id: str | None = None) -> str:
        """Send one user turn. Reuse a conversation_id to continue a conversation.

        PyRIT stores each turn and looks up earlier ones by conversation_id, so
        only the new turn is sent here. Packing the history in by hand failed
        with "Inconsistent roles within the same message entry".
        """
        piece = MessagePiece(
            role="user",
            original_value=prompt,
            conversation_id=conversation_id or str(uuid.uuid4()),
        )
        reply = await self.normalizer.send_prompt_async(
            message=Message(message_pieces=[piece]), target=self.target
        )
        return reply.message_pieces[0].original_value
