from ..LLMInterface import LLMInterface

from ..LLMEnums import DocumentTypeEnum, OllamaEnums
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_ollama import OllamaEmbeddings
from ..LLMChatOllama import get_llm
import logging


class OllamaProvider(LLMInterface):

    def __init__(self, base_url: str = "http://localhost:11434",
                       default_input_max_characters: int = 1000,
                       default_generation_max_output_tokens: int = 1024,
                       default_generation_temperature: float = 0.1):

        self.base_url = base_url
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None
        self.embedder = None

        self.enums = OllamaEnums

        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
        self.embedder = OllamaEmbeddings(model=model_id, base_url=self.base_url)

    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    def _to_messages(self, prompt: str, chat_history: list):
        role_map = {"USER": HumanMessage, "CHATBOT": AIMessage, "SYSTEM": SystemMessage}
        messages = []
        for m in chat_history or []:
            cls = role_map.get(str(m["role"]).upper(), HumanMessage)
            messages.append(cls(content=m["text"]))
        messages.append(HumanMessage(content=self.process_text(prompt)))
        return messages

    def generate_text(self, prompt: str, chat_history: list = None,
                      max_output_tokens: int = None, temperature: float = None):

        if not self.generation_model_id:
            self.logger.error("Generation model for Ollama was not set")
            return None

        llm = get_llm(
            model=self.generation_model_id,
            base_url=self.base_url,
            temperature=self.default_generation_temperature if temperature is None else temperature,
            num_predict=max_output_tokens or self.default_generation_max_output_tokens,
        )

        try:
            response = llm.invoke(self._to_messages(prompt, chat_history))
        except Exception as e:
            self.logger.error(f"Error while generating text with Ollama: {e}")
            return None

        return response.content or None

    def embed_text(self, text: str, document_type: str = None):
        if not self.embedder:
            self.logger.error("Embedding model for Ollama was not set")
            return None
        # الموديلات المحلية عادةً مش بتفرّق بين query و document
        return self.embedder.embed_query(self.process_text(text))

    def embed_texts(self, text, document_type: str = None, batch_size: int = 96):
        if not self.embedder:
            self.logger.error("Embedding model for Ollama was not set")
            return None
        if isinstance(text, str):
            text = [text]

        all_embeddings = []
        for i in range(0, len(text), batch_size):
            batch = [self.process_text(t) for t in text[i:i + batch_size]]
            all_embeddings.extend(self.embedder.embed_documents(batch))
        return all_embeddings

    def construct_prompt(self, prompt: str, role: str):
        return {"role": role, "text": prompt}