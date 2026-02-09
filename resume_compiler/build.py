import argparse
from collections import defaultdict
import json
import logging
import os
import re
import typing

from .config_types import PageConfig, ResumeConfig, SectionConfig
from .context import Context
from .render import render_resume
from .util import config_exists, default_page_config, default_section_config, entry_exists, get_config_from_file, section_exists, template_exists


logger = logging.getLogger(__name__)


def add_build_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("filename", help="The name of the config to build")
    parser.add_argument("--template", help="Override the template specified in the config")


def add_json_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--spaces", type=int, metavar="N", help="Indent with N spaces instead of tabs")


def add_edit_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--edit", action=argparse.BooleanOptionalAction, help="Edit the created files after running with your EDITOR (default: edit)", default=True)


def build_from_arguments(args: argparse.Namespace) -> tuple[Context, str]:
    cfg = get_config_from_file(f"configs/{args.filename}.json")
    if args.template is not None:
        cfg["template"] = args.template
    ctx = Context(cfg)
    return ctx, render_resume(ctx)


def json_dump_from_args(args: argparse.Namespace, obj: typing.Any) -> str:
    return json.dumps(obj, indent='\t' if args.spaces is None else args.spaces)


def create_directory_with_config(dn: str, content: str, extra_files: list[str]) -> list[str]:
    try:
        os.makedirs(dn)
    except Exception as e:
        logger.error("Could not create directory. Does it exist already?")
        raise e

    fn = f"{dn}/config.json"
    with open(fn, "w") as f:
        f.write(content)

    logger.info("Wrote to %s", fn)

    for s in extra_files:
        tn = f"{dn}/{s}"
        open(tn, "a").close()
        logger.info("Created %s", tn)

    return [fn, *extra_files]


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
    add_json_options(create_config_parser)
    add_edit_options(create_config_parser)

    create_template_parser = create_subparsers.add_parser("template", help="Create a new template")
    create_template_parser.add_argument("name", help="The name of the new template")
    create_template_parser.add_argument("--page-joiner", "-p", metavar="JOIN", help="The string to insert between pages", default="")
    create_template_parser.add_argument("--section-joiner", "-s", metavar="JOIN", help="The string to insert between sections", default="")
    create_template_parser.add_argument("--entry-joiner", "-e", metavar="JOIN", help="The string to insert between entries", default="")
    create_template_parser.add_argument("--extension", "-x", help="The file extension to use for contained files", default="tex")
    add_json_options(create_template_parser)
    add_edit_options(create_template_parser)

    create_section_parser = create_subparsers.add_parser("section", help="Create a new section")
    create_section_parser.add_argument("name", help="The name of the new section")
    create_section_parser.add_argument("--template", "-t", help="Override the project-defined section template")
    create_section_parser.add_argument("--entry-template", "-e", help="Override the project-defined entry template for entries in this section")
    create_section_parser.add_argument("--joiner", "-j", help="Override the project-defined string to join entries")
    add_json_options(create_section_parser)
    add_edit_options(create_section_parser)

    create_entry_parser = create_subparsers.add_parser("entry", help="Create a new entry")
    create_entry_parser.add_argument("section", help="The name of the section to add the entry to")
    create_entry_parser.add_argument("entry", help="The name of the new entry")
    create_entry_parser.add_argument("--template", "-t", help="Override the project-defined entry template")
    create_entry_parser.add_argument("--extension", "-x", help="The file extension to use for the entry content file", default="tex")
    add_json_options(create_entry_parser)
    add_edit_options(create_entry_parser)
    return parser
