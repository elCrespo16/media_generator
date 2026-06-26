from typing import Optional, List
from pydantic import BaseModel
from abc import ABC, abstractmethod
import yaml
from pathlib import Path

class FillerTextCaption(BaseModel):
    text: str
    caption: str

class TextGeneratorConfig(BaseModel):
    """Configuration for manual text generation."""
    texts: Optional[List[FillerTextCaption]] = []
    last_used: Optional[int] = -1

    @classmethod
    def load(cls, config_file) -> 'TextGeneratorConfig':
        """
        Load config from file
        """
        with open(config_file) as f:
            config = yaml.load(f.read(), Loader=yaml.FullLoader)
        new_config =  cls.model_validate(config)
        return new_config

    def save(self, config_file) -> None:
        """
        Save config to file
        """
        with open(config_file, 'w') as f:
            yaml.safe_dump(self.model_dump(mode="json"), f, sort_keys=False, allow_unicode=True)

class TextAIGeneratorConfig(BaseModel):
    """Configuration for text generation."""
    text_examples: Optional[List[str]] = []
    ai_model: Optional[str] = None  # e.g., 'gpt-4'
    ai_prompt: Optional[str] = None

    @classmethod
    def load(cls, config_file) -> 'TextAIGeneratorConfig':
        """
        Load config from file
        """
        with open(config_file) as f:
            config = yaml.load(f.read(), Loader=yaml.FullLoader)
        new_config =  cls.model_validate(config)
        return new_config

    def save(self, config_file) -> None:
        """Save config to file."""
        with open(config_file, 'w') as f:
            yaml.safe_dump(self.model_dump(mode="json"), f, sort_keys=False, allow_unicode=True)

class TextGenerator(ABC):

    def __init__(self, config_file_path: Path) -> None:
        self.config_file_path = config_file_path

    @abstractmethod
    def generate_text(self) -> str:
        raise NotImplementedError

class MediaTextGenerator(TextGenerator):
    """Abstract base class for text generators that also provide captions."""
    @abstractmethod
    def generate_text_and_caption(self) -> tuple[str, str]:
        raise NotImplementedError

class ManualTextGenerator(MediaTextGenerator):

    def __init__(self, config_file_path: Path) -> None:
        super().__init__(config_file_path)
        self.config = TextGeneratorConfig.load(config_file_path)

    def generate_text(self) -> str:
        for i, text in enumerate(self.config.texts):
            if i <= self.config.last_used:
                continue
            self.config.last_used = i
            self.config.save(self.config_file_path)
            return text.text
        raise ValueError("No more fresh texts available")

    def generate_caption(self) -> str:
        for i, text in enumerate(self.config.texts):
            if i <= self.config.last_used:
                continue
            return text.caption
        raise ValueError("No more fresh texts available")

    def generate_text_and_caption(self) -> tuple[str, str]:
        for i, text in enumerate(self.config.texts):
            if i <= self.config.last_used:
                continue
            self.config.last_used = i
            self.config.save(self.config_file_path)
            return text.text, text.caption
        raise ValueError("No more fresh texts available")


class IATextGenerator(TextGenerator):
    # TODO: Implementar generación de texto con IA
    def generate_text(self) -> str:
        pass

class MixedTextGenerator(TextGenerator):

    def __init__(self, config_file_path: str) -> None:
        super().__init__(config_file_path)

    def generate_text(self) -> str:
        pass
