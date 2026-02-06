import argparse
from collections import defaultdict
import re

from .config_types import PageConfig, ResumeConfig, SectionConfig
from .context import Context
from .render import render_resume
from .util import config_exists, default_page_config, default_section_config, entry_exists, get_config_from_file, section_exists, template_exists


def add_build_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("filename", help="The name of the config to build")
    parser.add_argument("--template", help="Override the template specified in the config")


def build_from_arguments(args: argparse.Namespace) -> tuple[Context, str]:
    cfg = get_config_from_file(f"configs/{args.filename}.json")
    if args.template is not None:
        cfg["template"] = args.template
    ctx = Context(cfg)
    return ctx, render_resume(ctx)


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


def get_argument_parser():
    parser = argparse.ArgumentParser(
        prog="resume_compiler",
        description="Create infinite résumés from a collection of templates",
    )

    parser.add_argument("--log-level", "-l", choices=("DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"), default="INFO")

    subparsers = parser.add_subparsers(description="Type of action to perform", dest="command", required=True)

    build_parser = subparsers.add_parser("build", aliases="b", help="Build a config")
    add_build_options(build_parser)
    build_parser.add_argument("--output", help="Write to a file instead of standard output")

    pdfbuild_parser = subparsers.add_parser("pdf", aliases="p", help="Build a config and render it to a PDF using pdflatex")
    add_build_options(pdfbuild_parser)
    pdfbuild_parser.add_argument("--pdflatex", help="Location of pdflatex executable (default is `pdflatex`)")

    create_parser = subparsers.add_parser("create", aliases="c", help="Quickly create new files within the tree")
    create_subparsers = create_parser.add_subparsers(description="Type of document to create", dest="create_type", required=True)

    create_config_parser = create_subparsers.add_parser("config", help="Create a new configuration file")
    create_config_parser.add_argument("name", help="The name of the new config")
    create_config_parser.add_argument("--template", "-t", help="The template to use to generate the config", default="")
    create_config_parser.add_argument("--pages", "-p", type=int, help="Number of pages", default=1)
    create_config_parser.add_argument("--add", "-a", metavar=("[PAGE/]SECTION", "ENTRY"),  nargs='+', action="append", help="List entries to include in the résumé by section and entry and optional page number", default=[])
    create_config_parser.add_argument("--check", action=argparse.BooleanOptionalAction, help="Whether or not to check for existing templates and entries (default: check)", default=True)
    create_config_parser.add_argument("--stdout", action="store_true", help="Print to stdout instead of writing to a file")
    create_config_parser.add_argument("--spaces", type=int, metavar="N", help="Indent with N spaces instead of tabs")

    return parser
