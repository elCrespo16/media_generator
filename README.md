# Media Factory

Media Factory is a small Python tool for generating social-media images from project-specific content and configuration.

It is built around a project registry in `projects.yaml`. Each project points to its own folder under `data/`, where the repository keeps:

- an image template and layout settings
- a text source for the content and caption
- media metadata used by downstream publishing workflows
- generated output files in a timestamped `results/` folder

## What it does

For a selected project, the app:

1. loads the project definition from `projects.yaml`
2. reads the project text and caption from `text_generator_config.yaml`
3. loads the image template and drawing settings from `image_config.yaml`
4. renders the text onto the base image
5. updates the media configuration with the generated image path and caption
6. optionally sends a Telegram notification when the image is ready

It also includes a scaffold command that creates a new project folder with starter config files and placeholder assets.

## Repository layout

- `main.py` — application entry point
- `cli.py` — command-line interface for listing, generating, and scaffolding projects
- `project_manager.py` — loads and resolves project definitions
- `project_scaffolder.py` — creates new project folders and config files
- `image_drawer.py` — writes text onto the base image using Pillow
- `image_config.py` — image, media, and text configuration models
- `text_generator.py` — manual text/caption generator
- `telegram.py` — optional Telegram notifications
- `projects.yaml` — central registry of available projects
- `data/` — per-project configuration and generated outputs

## Requirements

- Python 3.13+
- Dependencies in `requirements.txt`
- A `fonts/` directory containing at least one Poppins font file if you want to use `scaffold`

## Installation

Install dependencies with pip:

```bash
pip install -r requirements.txt
```

## Usage

List available projects:

```bash
python main.py list
```

Generate an image interactively:

```bash
python main.py generate
```

Generate for a specific project:

```bash
python main.py generate -p sabias_alfa_omega
```

Create a new project scaffold:

```bash
python main.py scaffold my_project -d "My project description"
```

You can also set `PROJECT_NAME` to make generation non-interactive:

```bash
PROJECT_NAME=sabias_alfa_omega python main.py
```

## Docker

The repository includes a Docker setup for running generation inside a container.

Build and run with Docker Compose:

```bash
docker compose up --build
```

By default, `docker-compose.yaml` uses the `sabias_alfa_omega` project. You can override it with:

```bash
PROJECT_NAME=my_project docker compose up --build
```

## Project configuration

Each project is described in `projects.yaml` and points to a folder such as `data/sabias_alfa_omega`.

Typical project files are:

- `image_config.yaml` — base image path, text box coordinates, font, and output settings
- `text_generator_config.yaml` — the text/caption pairs used by the manual generator
- `media_config.yaml` — media metadata that gets updated after generation

The scaffold command creates these files automatically, along with placeholder images and a copied font file.

## Telegram notifications

If `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are set, the app sends a notification after successful image generation. Set `DEBUG=true` to suppress sending messages while still logging them locally.

## Notes

- Generated outputs are written under the project’s `results/` directory.
- The manual text generator advances through the configured text entries one by one.
- If no project is passed on the command line, the app prompts you to choose one interactively.