import json
import os
import subprocess

from .config_types import PageConfig, SectionConfig


def get_config_from_file(filename: str):
    with open(filename) as f:
        return json.load(f)


def config_exists(config: str):
    return os.path.isfile(f"configs/{config}.json")


def template_exists(template: str):
    return os.path.isdir(f"templates/{template}")


def section_exists(section: str):
    return os.path.isdir(f"sections/{section}")


def entry_exists(section: str, entry: str):
    return os.path.isdir(f"sections/{section}/{entry}")


def default_page_config() -> PageConfig:
    return { "sections": {} }


def default_section_config() -> SectionConfig:
    return { "entries": [] }


def edit_files(files: list[str]):
    subprocess.run([os.environ.get("EDITOR", "vi"), *files])
