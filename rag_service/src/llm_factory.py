"""Constructores de modelos de chat y embeddings para SRD Assist."""

from langchain_core.embeddings import Embeddings

from .settings import Settings


class LocalHashEmbeddings(Embeddings):
    """Convierte texto en vectores locales sin descargar un modelo."""

    def __init__(self) -> None:
        from sklearn.feature_extraction.text import HashingVectorizer

        self._vectorizer = HashingVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            n_features=2048,
            lowercase=True,
            strip_accents="unicode",
            alternate_sign=False,
            norm="l2",
        )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        return self._vectorizer.transform(texts).toarray().tolist()

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


def _gemini_api_key(settings: Settings) -> str:
    key = settings.gemini_api_key.get_secret_value().strip()
    if not key:
        raise ValueError("Configura GEMINI_API_KEY en el backend para usar Gemini.")
    return key


def build_chat_model(settings: Settings):
    provider = settings.llm_provider.strip().lower()

    if provider == "groq":
        from langchain_groq import ChatGroq

        key = settings.groq_api_key.get_secret_value().strip()
        if not key:
            raise ValueError("Configura GROQ_API_KEY en el backend para usar Groq.")

        return ChatGroq(
            model=settings.groq_model,
            api_key=key,
            temperature=0,
        )

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.gemini_chat_model,
            google_api_key=_gemini_api_key(settings),
            vertexai=False,
            temperature=0,
        )

    if provider == "bedrock":
        from langchain_aws import ChatBedrockConverse

        return ChatBedrockConverse(
            model=settings.bedrock_model_id,
            region_name=settings.aws_region,
            temperature=0,
        )

    if provider != "ollama":
        raise ValueError(
            "LLM_PROVIDER debe ser 'ollama', 'bedrock', 'gemini' o 'groq'."
        )

    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0,
    )


def build_embeddings(settings: Settings):
    provider = settings.embedding_provider.strip().lower()

    if provider == "local":
        return LocalHashEmbeddings()

    if provider == "gemini":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(
            model=settings.gemini_embedding_model,
            google_api_key=_gemini_api_key(settings),
            vertexai=False,
        )

    if provider == "bedrock":
        from langchain_aws import BedrockEmbeddings

        return BedrockEmbeddings(
            model_id=settings.bedrock_embedding_model_id,
            region_name=settings.aws_region,
        )

    if provider != "ollama":
        raise ValueError(
            "EMBEDDING_PROVIDER debe ser 'ollama', 'bedrock', 'gemini' o 'local'."
        )

    from langchain_ollama import OllamaEmbeddings

    return OllamaEmbeddings(
        model=settings.embedding_model,
        base_url=settings.ollama_base_url,
    )