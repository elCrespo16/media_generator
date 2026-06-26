from typing import Optional, List
from pydantic import BaseModel
import yaml
from datetime import datetime
from pathlib import Path


class ImageGenerationConfig(BaseModel):
    """Configuration for image creation."""
    image_path: Path
    image_result_path: Optional[Path] = None
    width: Optional[int] = None
    height: Optional[int] = None
    initial_point: tuple[int, int]
    final_point: tuple[int, int]
    color: Optional[tuple[int, int, int]] = (0, 0, 0)  # Default to black
    font_path: Optional[Path] = None
    font_size: Optional[int] = 24

    @classmethod
    def load(cls, config_file) -> 'ImageGenerationConfig':
        """
        Load config from file
        """
        with open(config_file) as f:
            config = yaml.load(f.read(), Loader=yaml.FullLoader)
        new_config =  cls.model_validate(config)
        return new_config

    def save(self, config_file) -> None:
        """Save config to file."""
        with open(config_file, "w") as f:
            yaml.safe_dump(self.model_dump(mode="json"), f, default_flow_style=False, sort_keys=False)

DEFAULT_CAPTION = """
    Follow for more content like this!
    """

class MediaConfig(BaseModel):
    """
    Config file for media
    """
    media_source_paths: List[Path] = []
    thumbnail_path: Optional[Path] = None
    to_story: bool = False
    to_feed: bool = True
    created_at: Optional[datetime] = None
    caption: str = ""
    last_used: Optional[datetime] = None

    @classmethod
    def load(cls, config_file) -> 'MediaConfig':
        """
        Load config from file
        """
        with open(config_file) as f:
            config = yaml.load(f.read(), Loader=yaml.FullLoader)
        new_config =  cls.model_validate(config)
        new_config.caption = DEFAULT_CAPTION if new_config.caption == "" else new_config.caption
        return new_config

    def save(self, config_file):
        """
        Save config to file
        """
        if self.created_at is None:
            self.created_at = datetime.now()
        with open(config_file, "w") as f:
            yaml.safe_dump(self.model_dump(mode="json"), f, default_flow_style=False, sort_keys=False)