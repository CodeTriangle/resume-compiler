import argparse

from resume_compiler.pdf import build_pdf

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


if __name__ == "__main__":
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

    args = parser.parse_args()

    match args.command:
        case "build":
            _, content = build_from_arguments(args)
            if args.output is None:
                print(content)
            else:
                with open(args.output, "w") as f:
                    f.write(content)
        case "pdf":
            ctx, content = build_from_arguments(args)
            build_pdf(args.filename, ctx.config, content)
