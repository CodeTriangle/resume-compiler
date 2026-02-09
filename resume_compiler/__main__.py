import json
import logging
import os

from resume_compiler.create import create_entry_from_args, create_section_from_args, create_template_from_args
from resume_compiler.util import edit_files

from .build import build_from_arguments, create_directory_with_config, get_argument_parser, json_dump_from_args
from .create import create_resume_config_from_args
from .pdf import build_pdf


logger = logging.getLogger(__name__)


if __name__ == "__main__":
    parser = get_argument_parser()

    args = parser.parse_args()

    logging.basicConfig(
        format="[%(levelname)s] %(name)s:%(lineno)s -- %(message)s",
        level=getattr(logging, args.log_level)
    )

    match args.command:
        case "build" | "b":
            _, content = build_from_arguments(args)
            if args.output is None:
                print(content)
            else:
                with open(args.output, "w") as f:
                    f.write(content)
        case "pdf" | "p":
            ctx, content = build_from_arguments(args)
            build_pdf(args.filename, ctx.config, content)
        case "create" | "c":
            files = []

            match args.create_type:
                case "config":
                    cfg = create_resume_config_from_args(args)
                    cfgstr = json_dump_from_args(args, cfg)
                    if args.stdout:
                        print(cfgstr)
                    else:
                        fn = f"configs/{args.name}.json"
                        with open(fn, "w") as f:
                            f.write(cfgstr)

                        files.append(fn)

                        logger.info("Wrote to %s", fn)
                case "template":
                    temp = create_template_from_args(args)
                    tmpstr = json_dump_from_args(args, temp)
                    files.extend(create_directory_with_config(
                        f"templates/{args.name}",
                        tmpstr,
                        [f"{s}.{args.extension}" for s in ("document", "page", "section", "entry")]
                    ))
                case "section":
                    sect = create_section_from_args(args)
                    secstr = json_dump_from_args(args, sect)
                    files.extend(create_directory_with_config(
                        f"sections/{args.name}",
                        secstr,
                        []
                    ))
                case "entry":
                    if not os.path.exists(f"sections/{args.section}"):
                        raise RuntimeError(f"Section {args.section} does not exist; create it first")
                    ent = create_entry_from_args(args)
                    entstr = json_dump_from_args(args, ent)
                    files.extend(create_directory_with_config(
                        f"sections/{args.section}/{args.entry}",
                        entstr,
                        [f"index.{args.extension}"]
                    ))

            if args.edit and len(files) > 0:
                logger.info("Opening files in EDITOR")
                edit_files(files)
