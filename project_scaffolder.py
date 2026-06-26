from __future__ import annotations

from pathlib import Path
import shutil

import yaml
from PIL import Image

from image_config import ImageGenerationConfig, MediaConfig
from project_config import ProjectConfig
from text_generator import FillerTextCaption, TextGeneratorConfig


class ProjectScaffolder:
    """Create a new project scaffold with starter assets and configs."""

    def __init__(self, projects_config_path: Path = Path("projects.yaml")) -> None:
        self.projects_config_path = projects_config_path

    def scaffold(
        self,
        project_name: str,
        description: str | None = None,
        project_dir: Path | None = None,
    ) -> Path:
        """Create the folder structure and register the project."""
        project_name = project_name.strip()
        if not project_name:
            raise ValueError("Project name cannot be empty")

        target_dir = Path(project_dir or Path("data") / project_name)

        if target_dir.exists() and any(target_dir.iterdir()):
            raise ValueError(f"Project directory already exists and is not empty: {target_dir}")

        self._ensure_projects_file()
        if project_name in self._load_project_names():
            raise ValueError(f"Project '{project_name}' already exists in {self.projects_config_path}")

        target_dir.mkdir(parents=True, exist_ok=True)
        media_source_dir = target_dir / "media_source"
        results_dir = target_dir / "results"
        media_source_dir.mkdir(exist_ok=True)
        results_dir.mkdir(exist_ok=True)

        image_path = target_dir / "cover.png"
        self._create_placeholder_image(image_path)
        self._create_placeholder_image(media_source_dir / "intro.png")
        self._create_placeholder_image(media_source_dir / "contacto.png")

        font_path = self._copy_default_font(target_dir)

        project_config = ProjectConfig(
            name=project_name,
            description=description or f"{project_name} project",
            project_dir=target_dir,
        )
        self._append_project_entry(project_config)

        image_config = ImageGenerationConfig(
            image_path=image_path,
            image_result_path=results_dir,
            width=1080,
            height=1350,
            initial_point=(110, 603),
            final_point=(971, 847),
            color=(0, 0, 0),
            font_path=font_path,
            font_size=40,
        )
        image_config.save(target_dir / "image_config.yaml")

        media_config = MediaConfig(
            caption="",
            last_used=None,
            media_source_paths=[
                media_source_dir / "intro.png",
                Path("placeholder"),
                media_source_dir / "contacto.png",
            ],
            thumbnail_path=None,
            to_feed=True,
            to_story=False,
        )
        media_config.save(target_dir / "media_config.yaml")

        text_config = TextGeneratorConfig(
            last_used=-1,
            texts=[
                FillerTextCaption(
                    text="Your project text goes here.",
                    caption="Update this caption before generating posts.",
                )
            ],
        )
        text_config.save(target_dir / "text_generator_config.yaml")

        return target_dir

    def _ensure_projects_file(self) -> None:
        if not self.projects_config_path.exists():
            with open(self.projects_config_path, "w") as file:
                yaml.safe_dump({"projects": []}, file, sort_keys=False)

    def _load_project_names(self) -> set[str]:
        with open(self.projects_config_path) as file:
            config = yaml.load(file.read(), Loader=yaml.FullLoader) or {}

        projects = config.get("projects", [])
        return {project.get("name") for project in projects if project.get("name")}

    def _append_project_entry(self, project_config: ProjectConfig) -> None:
        with open(self.projects_config_path) as file:
            config = yaml.load(file.read(), Loader=yaml.FullLoader) or {}

        projects = config.setdefault("projects", [])
        projects.append(project_config.model_dump(mode="json"))

        with open(self.projects_config_path, "w") as file:
            yaml.safe_dump(config, file, sort_keys=False, allow_unicode=True)

    def _copy_default_font(self, target_dir: Path) -> Path:
        font_candidates = [
            Path("Poppins") / "Poppins-ExtraBold.ttf",
            Path("Poppins") / "Poppins-Bold.ttf",
            Path("Poppins") / "Poppins-Regular.ttf",
        ]

        for source_font in font_candidates:
            if source_font.exists():
                destination = target_dir / source_font.name
                shutil.copy2(source_font, destination)
                return destination

        raise FileNotFoundError("No Poppins font was found to seed the new project")

    def _create_placeholder_image(self, image_path: Path) -> None:
        image = Image.new("RGB", (1080, 1350), color="white")
        image.save(image_path)