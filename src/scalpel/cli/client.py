"""Azure AI Foundry model client for Scalpel CLI."""

from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from azure.identity import DefaultAzureCredential

from scalpel.cli import logger
from scalpel.cli.config import Config


class ModelError(Exception):
    """Error calling the model API."""

    pass


class ModelClient:
    """
    Azure AI Foundry model client.

    Uses DefaultAzureCredential for RBAC auth.
    """

    def __init__(self, config: Config) -> None:
        """Initialize client with configuration."""
        self.config = config
        self._credential = DefaultAzureCredential()
        self._client = ChatCompletionsClient(
            endpoint=config.endpoint,
            credential=self._credential,
            credential_scopes=["https://cognitiveservices.azure.com/.default"],
            api_version=config.api_version,
        )

    def complete(self, messages: list[dict]) -> str:
        """
        Send messages to model, return response text.

        Args:
            messages: List of message dicts with role/content

        Returns:
            Model response content as string

        Raises:
            ModelError: On auth, network, or API failure
        """
        try:
            # Convert dict messages to SDK message types
            sdk_messages = []
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")

                if role == "system":
                    sdk_messages.append(SystemMessage(content=content))
                else:
                    sdk_messages.append(UserMessage(content=content))

            logger.debug(f"Calling model at: {self.config.endpoint}")

            response = self._client.complete(
                messages=sdk_messages,
            )

            if not response.choices:
                raise ModelError("Model returned no choices")

            content = response.choices[0].message.content
            if content is None:
                raise ModelError("Model returned empty content")

            return content

        except Exception as e:
            if isinstance(e, ModelError):
                raise
            raise ModelError(f"Model call failed: {e}") from e
