"""Factory de adaptadores descifrando credenciales solo en memoria."""

from __future__ import annotations

from app.core.security import EncryptedSecret, KeyVault
from app.models.provider import ModelProvider, ProviderKind
from app.modules.providers.adapters.anthropic import AnthropicAdapter
from app.modules.providers.adapters.base import BaseModelAdapter
from app.modules.providers.adapters.gemini import GeminiAdapter
from app.modules.providers.adapters.ollama import OllamaAdapter
from app.modules.providers.adapters.openai_compat import OpenAICompatibleAdapter


def build_adapter(provider: ModelProvider, vault: KeyVault) -> BaseModelAdapter:
    api_key: str | None = None
    if provider.api_key_encrypted is not None:
        enc = EncryptedSecret(
            key_id=provider.api_key_encrypted["key_id"],
            nonce_b64=provider.api_key_encrypted["nonce_b64"],
            ciphertext_b64=provider.api_key_encrypted["ciphertext_b64"],
        )
        api_key = vault.decrypt(enc)

    kind = ProviderKind(provider.kind)
    if kind == ProviderKind.OLLAMA:
        return OllamaAdapter(base_url=provider.base_url, api_key=api_key)
    if kind == ProviderKind.OPENAI_COMPATIBLE:
        return OpenAICompatibleAdapter(base_url=provider.base_url, api_key=api_key)
    if kind == ProviderKind.ANTHROPIC:
        return AnthropicAdapter(base_url=provider.base_url, api_key=api_key)
    return GeminiAdapter(base_url=provider.base_url, api_key=api_key)
