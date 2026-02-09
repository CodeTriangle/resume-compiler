import argparse
import typing

from .config_types import PageConfig, ResumeConfig, SectionConfig, TemplateConfig
from .util import config_exists, default_page_config, default_section_config, entry_exists, section_exists, template_exists


def create_resume_config_from_args(args: argparse.Namespace) -> ResumeConfig:
    pages: list[PageConfig] = [default_page_config() for _ in range(args.pages)]

    if args.check and args.template != "" and not template_exists(args.template):
        raise RuntimeError(f"Template {args.template} does not exist")

    if config_exists(args.name):
        raise RuntimeError(f"Config {args.name} already exists")

    for section, *entries in args.add:
        parts = section.split("/", maxsplit=2)
        page_num = 0
        real_section = parts[0]
        if len(parts) > 1:
            page_num = int(parts[0]) - 1
            real_section = parts[1]

        if page_num < 0:
            raise RuntimeError(f"Sadly, page numbers are not zero-indexed")
        if page_num >= len(pages):
            raise RuntimeError(f"Not enough pages to place section {real_section} on page {page_num + 1}")

        if args.check:
            if not section_exists(real_section):
                raise RuntimeError(f"Error adding {real_section}: nonexistent section")
            if not all(entry_exists(real_section, e) for e in entries):
                raise RuntimeError(f"Error adding {real_section}: nonexistent entries {[e for e in entries if not entry_exists(real_section, e)]}")

        pages[page_num]["sections"] \
            .setdefault(real_section, default_section_config())["entries"] \
            .extend(entries)

    return {
        "template": args.template,
        "pages": pages
    }


def create_template_from_args(args: argparse.Namespace) -> TemplateConfig:
    return {
        "page_joiner": args.page_joiner,
        "section_joiner": args.section_joiner,
        "entry_joiner": args.entry_joiner,
    }


def create_section_from_args(args: argparse.Namespace) -> dict[str, typing.Any]:
    result = {}
    if args.template:
        result["template"] = args.template
    if args.entry_template:
        result["entry_template"] = args.entry_template
    if args.joiner:
        result["joiner"] = args.joiner

    return result


def create_entry_from_args(args: argparse.Namespace) -> dict[str, typing.Any]:
    result = {}
    if args.template:
        result["template"] = args.template

    return result
