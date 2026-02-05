import logging

from .build import build_from_arguments, get_argument_parser
from .pdf import build_pdf


if __name__ == "__main__":
    parser = get_argument_parser()

    args = parser.parse_args()

    logging.basicConfig(
        format="[%(levelname)s] %(name)s:%(lineno)s -- %(message)s",
        level=getattr(logging, args.log_level)
    )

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
