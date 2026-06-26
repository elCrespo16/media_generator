from typing import List, Optional
from pathlib import Path
import yaml
from project_config import ProjectConfig


class ProjectManager:
    """Manages multiple projects and their configurations."""

    def __init__(self, projects_config_path: Path = Path("projects.yaml")) -> None:
        """
        Initialize ProjectManager with a projects configuration file.

        Args:
            projects_config_path: Path to the central projects.yaml file
        """
        self.projects_config_path = projects_config_path
        self.projects: dict[str, ProjectConfig] = {}
        self._load_projects()

    def _load_projects(self) -> None:
        """Load all projects from the central configuration file."""
        if not self.projects_config_path.exists():
            raise FileNotFoundError(
                f"Projects configuration file not found at {self.projects_config_path}"
            )

        with open(self.projects_config_path) as f:
            config = yaml.load(f.read(), Loader=yaml.FullLoader)

        if not config or "projects" not in config:
            raise ValueError("Invalid projects.yaml: missing 'projects' key")

        for project_data in config["projects"]:
            project = ProjectConfig.model_validate(project_data)
            self.projects[project.name] = project

    def get_project(self, name: str) -> Optional[ProjectConfig]:
        """
        Get a project by name.

        Args:
            name: Name of the project

        Returns:
            ProjectConfig if found, None otherwise
        """
        return self.projects.get(name)

    def list_projects(self) -> List[str]:
        """
        Get list of all available project names.

        Returns:
            List of project names
        """
        return list(self.projects.keys())

    def get_all_projects(self) -> List[ProjectConfig]:
        """
        Get all project configurations.

        Returns:
            List of all ProjectConfig objects
        """
        return list(self.projects.values())
