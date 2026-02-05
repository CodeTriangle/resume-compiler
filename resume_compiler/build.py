import argparse

from .util import get_config_from_file
from .context import Context
from .render import render_resume


def add_build_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("filename", help="The name of the config to build")
    parser.add_argument("--template", help="Override the template specified in the config")


def build_from_arguments(args: argparse.Namespace) -> tuple[Context, str]:
    cfg = get_config_from_file(f"configs/{args.filename}.json")
    if args.template is not None:
        cfg["template"] = args.template
    ctx = Context(cfg)
    return ctx, render_resume(ctx)


def get_argument_parser():
    parser = argparse.ArgumentParser(
        prog="resume_compiler",
        description="Create infinite résumés from a collection of templates",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser = subparsers.add_parser("build", help="Build a config")
    add_build_options(build_parser)
    build_parser.add_argument("--output", help="Write to a file instead of standard output")

    pdfbuild_parser = subparsers.add_parser("pdf", help="Build a config and render it to a PDF using pdflatex")
    add_build_options(pdfbuild_parser)
    pdfbuild_parser.add_argument("--pdflatex", help="Location of pdflatex executable (default is `pdflatex`)")

    return parser
