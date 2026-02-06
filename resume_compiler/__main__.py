import json
import logging

from .build import build_from_arguments, create_resume_config_from_args, get_argument_parser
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
            match args.create_type:
                case "config":
                    cfg = create_resume_config_from_args(args)
                    cfgstr = json.dumps(cfg, indent='\t' if args.spaces is None else args.spaces)
                    if args.stdout:
                        print(cfgstr)
                    else:
                        with open(f"configs/{args.name}.json", "w") as f:
                            f.write(cfgstr)

                        logger.info("Wrote to configs/%s.json", args.name)
