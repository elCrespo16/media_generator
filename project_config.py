from typing import Optional
from pydantic import BaseModel
from pathlib import Path
import yaml


class ProjectConfig(BaseModel):
    """Configuration for a project that generates images."""
    name: str
    description: Optional[str] = None
    project_dir: Path

    @property
    def image_config_path(self) -> Path:
        """Path to image configuration file."""
        return self.project_dir / "image_config.yaml"

    @property
    def text_generator_config_path(self) -> Path:
        """Path to text generator configuration file."""
        return self.project_dir / "text_generator_config.yaml"

    @property
    def media_config_path(self) -> Path:
        """Path to media configuration file."""
        return self.project_dir / "media_config.yaml"

    @classmethod
    def load(cls, config_file: Path) -> 'ProjectConfig':
        """Load project config from YAML file."""
        with open(config_file) as f:
            config = yaml.load(f.read(), Loader=yaml.FullLoader)
        return cls.model_validate(config)

    def save(self, config_file: Path) -> None:
        """Save project config to YAML file."""
        with open(config_file, "w") as f:
            yaml.safe_dump(self.model_dump(mode="json"), f, default_flow_style=False, sort_keys=False)
