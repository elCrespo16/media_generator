import sys
import os
from image_config import ImageGenerationConfig, MediaConfig
from image_drawer import ImageDrawer
from text_generator import ManualTextGenerator
from telegram import TelegramNotifier
from project_config import ProjectConfig
from image_path import ImagePathResolver
from cli import CLI
from pathlib import Path


def generate_image(project: ProjectConfig) -> None:
    """
    Generate an image for the given project.

    Args:
        project: ProjectConfig containing all project settings and paths
    """
    notifier = TelegramNotifier()

    # Load configurations from project-specific paths
    text_gen = ManualTextGenerator(project.text_generator_config_path)
    text, caption = text_gen.generate_text_and_caption()
    image_config = ImageGenerationConfig.load(project.image_config_path)

    result_path = ImagePathResolver(image_config).configure_path()

    # Generate and draw image
    image_drawer = ImageDrawer(image_config)

    image_path = image_drawer.create_image(text, result_path=result_path)

    # Save media configuration
    media_config: MediaConfig = MediaConfig.load(project.media_config_path)
    media_config.caption = caption
    for i, path in enumerate(media_config.media_source_paths):
        if str(path) == "placeholder":
            media_config.media_source_paths[i] = image_path
            break

    media_config.save(result_path / project.media_config_path.name)

    notifier.notify(f"Image created successfully for project: {project.name}")


def main():
    """Main entry point - orchestrates CLI and image generation."""
    cli = CLI(Path("projects.yaml"))

    # Check for PROJECT_NAME env var (for Docker support)
    project_name_env = os.getenv("PROJECT_NAME")
    args = ["generate", "-p", project_name_env] if project_name_env else None

    try:
        project = cli.run(args)
        if project:  # generate command returns a project
            generate_image(project)
        # else: list command returns None, already handled by CLI
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()