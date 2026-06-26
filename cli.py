import sys
import argparse
from pathlib import Path
from project_manager import ProjectManager
from project_config import ProjectConfig
from project_scaffolder import ProjectScaffolder


class CLI:
    """Command-line interface for project selection and image generation."""

    def __init__(self, projects_config_path: Path = Path("projects.yaml")) -> None:
        """
        Initialize CLI with project manager.

        Args:
            projects_config_path: Path to the central projects.yaml file
        """
        self.projects_config_path = projects_config_path
        self.project_manager = None
        if projects_config_path.exists():
            self.project_manager = ProjectManager(projects_config_path)
        self.project_scaffolder = ProjectScaffolder(projects_config_path)
        self.parser = self._setup_parser()

    def _get_project_manager(self) -> ProjectManager:
        if self.project_manager is None:
            self.project_manager = ProjectManager(self.projects_config_path)
        return self.project_manager

    def _setup_parser(self) -> argparse.ArgumentParser:
        """Set up and return the argument parser with subcommands."""
        parser = argparse.ArgumentParser(
            prog="main",
            description="Generate images for media projects"
        )

        subparsers = parser.add_subparsers(
            dest="command",
            help="Available commands"
        )

        # 'generate' subcommand
        generate_parser = subparsers.add_parser(
            "generate",
            help="Generate image for a project"
        )
        generate_parser.add_argument(
            "-p", "--project",
            type=str,
            help="Project name (if not provided, you'll be prompted)"
        )

        # 'list' subcommand
        subparsers.add_parser(
            "list",
            help="List all available projects"
        )

        # 'scaffold' subcommand
        scaffold_parser = subparsers.add_parser(
            "scaffold",
            help="Create a new project scaffold"
        )
        scaffold_parser.add_argument(
            "name",
            type=str,
            help="New project name"
        )
        scaffold_parser.add_argument(
            "-d", "--description",
            type=str,
            default=None,
            help="Project description"
        )
        scaffold_parser.add_argument(
            "--project-dir",
            type=Path,
            default=None,
            help="Custom project directory (defaults to data/<name>)"
        )

        return parser

    def prompt_project_selection(self) -> ProjectConfig:
        """
        Prompt user to select a project from available options.

        Returns:
            Selected ProjectConfig
        """
        projects = self._get_project_manager().get_all_projects()

        if not projects:
            print("No projects available.")
            sys.exit(1)

        print("\n" + "=" * 50)
        print("Available Projects")
        print("=" * 50)

        for i, project in enumerate(projects, 1):
            print(f"{i}. {project.name}")
            if project.description:
                print(f"   {project.description}")

        print("=" * 50)

        while True:
            try:
                choice = input(f"\nSelect a project (1-{len(projects)}): ").strip()
                index = int(choice) - 1

                if 0 <= index < len(projects):
                    selected = projects[index]
                    print(f"\n✓ Selected project: {selected.name}\n")
                    return selected
                else:
                    print(f"Invalid selection. Please enter a number between 1 and {len(projects)}.")
            except ValueError:
                print("Invalid input. Please enter a valid number.")

    def list_projects(self) -> None:
        """Display all available projects."""
        projects = self._get_project_manager().get_all_projects()

        if not projects:
            print("No projects available.")
            return

        print("\n" + "=" * 70)
        print("Available Projects")
        print("=" * 70)

        for project in projects:
            print(f"\n• {project.name}")
            if project.description:
                print(f"  Description: {project.description}")
            print(f"  Project Dir: {project.project_dir}")

        print("\n" + "=" * 70 + "\n")

    def get_project(self, project_name: str = None) -> ProjectConfig:
        """
        Get a project by name or prompt user to select one.

        Args:
            project_name: Optional project name. If None, prompts user interactively.

        Returns:
            Selected ProjectConfig

        Raises:
            ValueError: If project_name is provided but not found
        """
        if project_name:
            project = self._get_project_manager().get_project(project_name)
            if not project:
                available = self._get_project_manager().list_projects()
                raise ValueError(
                    f"Project '{project_name}' not found.\nAvailable projects: {', '.join(available)}"
                )
            print(f"✓ Using project: {project.name}\n")
            return project
        else:
            return self.prompt_project_selection()

    def run(self, args=None) -> ProjectConfig | None:
        """
        Parse arguments and execute the appropriate command.

        Args:
            args: Command line arguments (if None, uses sys.argv)

        Returns:
            ProjectConfig if generate command, None if list command

        Raises:
            ValueError: If invalid project specified
        """
        parsed_args = self.parser.parse_args(args)

        # If no command provided, default to interactive generate
        if not parsed_args.command:
            print("Usage: main [command] [options]")
            print("Run 'main --help' for more information.\n")
            return self.get_project()

        # Handle 'list' command
        if parsed_args.command == "list":
            self.list_projects()
            return None

        # Handle 'scaffold' command
        if parsed_args.command == "scaffold":
            project_dir = self.project_scaffolder.scaffold(
                parsed_args.name,
                parsed_args.description,
                parsed_args.project_dir,
            )
            print(f"✓ Created project scaffold at {project_dir}")
            print(f"✓ Registered project '{parsed_args.name}' in {self.projects_config_path}")
            return None

        # Handle 'generate' command
        if parsed_args.command == "generate":
            project_name = getattr(parsed_args, "project", None)
            return self.get_project(project_name)
