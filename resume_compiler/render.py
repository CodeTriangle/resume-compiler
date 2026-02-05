import logging


from .context import Context
from .util import get_config_from_file

logger = logging.getLogger(__name__)

def render_entry(ctx: Context, page: int, section: str, entry: str) -> str:
    logger.info("Rendering page %s, section %s, entry %s", page, section, entry)

    config = get_config_from_file(f"sections/{section}/{entry}/config.json")
    section_config = get_config_from_file(f"sections/{section}/config.json")

    entry_template = config.get(
        "entry_template",
        section_config.get("entry_template", ctx.entry_template)
    )

    logger.debug("Entry template: %s", entry_template)

    entryfile = f"sections/{section}/{entry}/index.tex"

    logger.debug("Entry file: %s", entryfile)

    with open(entryfile) as ifile:
        content = ifile.read()

    if entry_template is None:
        return content
    else:
        return ctx.env.get_template(entry_template).render(content=content, **config)

def render_section(ctx: Context, page: int, section: str) -> str:
    logger.debug("Rendering page %s, section %s", page, section)

    config = get_config_from_file(f"sections/{section}/config.json")

    entry_joiner: str = config.get("entry_joiner", ctx.template_config["entry_joiner"])

    section_template = config.get(
        "template",
        config.get("section_template", ctx.section_template)
    )

    logger.debug("Section template: %s", section_template)

    content = entry_joiner.join([
        render_entry(ctx, page, section, entry)
        for entry in ctx.get_section_config(page, section)["entries"]
    ])

    if section_template is None:
        return content
    else:
        return ctx.env.get_template(section_template).render(content=content, **config)

def render_page(ctx: Context, page: int):
    logger.debug("Rendering page %s", page)

    content = ctx.template_config["section_joiner"].join([
        render_section(ctx, page, section)
        for section in ctx.get_page_config(page)["sections"]
    ])

    return ctx.env.get_template(ctx.page_template).render(content=content)

def render_resume(ctx: Context):
    logger.info("Rendering résumé")

    content = ctx.template_config["page_joiner"].join([
        render_page(ctx, page)
        for page in range(len(ctx.config["pages"]))
    ])

    return ctx.env.get_template(ctx.document_template).render(content=content)
