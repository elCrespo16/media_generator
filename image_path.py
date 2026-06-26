from datetime import datetime
from image_config import ImageGenerationConfig, MediaConfig

class ImagePathResolver:
    """Class to resolve image paths based on media configuration."""
    def __init__(self, image_config: ImageGenerationConfig) -> None:
        self.image_config = image_config

    def configure_path(self, create_dir=True):
        self.image_config.image_result_path.mkdir(exist_ok=True)
        result_dir = self.image_config.image_result_path
        if create_dir:
            result_dir = self.image_config.image_result_path / datetime.now().strftime("%Y-%m-%dZ%H:%M:%S")
            result_dir.mkdir()
        return result_dir




