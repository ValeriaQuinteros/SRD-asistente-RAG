"""Constructores de modelos para ejecución local o AWS Bedrock."""

from .settings import Settings


def build_chat_model(settings: Settings):
    provider = settings.llm_provider.strip().lower()

    if provider == "bedrock":
        from langchain_aws import ChatBedrockConverse

        return ChatBedrockConverse(
            model=settings.bedrock_model_id,
            region_name=settings.aws_region,
            temperature=0,
        )

    if provider != "ollama":
        raise ValueError("LLM_PROVIDER debe ser 'ollama' o 'bedrock'.")

    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0,
    )


def build_embeddings(settings: Settings):
    provider = settings.embedding_provider.strip().lower()

    if provider == "bedrock":
        from langchain_aws import BedrockEmbeddings

        return BedrockEmbeddings(
            model_id=settings.bedrock_embedding_model_id,
            region_name=settings.aws_region,
        )

    if provider != "ollama":
        raise ValueError(
            "EMBEDDING_PROVIDER debe ser 'ollama' o 'bedrock'."
        )

    from langchain_ollama import OllamaEmbeddings

    return OllamaEmbeddings(
        model=settings.embedding_model,
        base_url=settings.ollama_base_url,
    )
