from .context import Context
from .util import get_config_from_file

def render_entry(ctx: Context, page: int, section: str, entry: str) -> str:
    config = get_config_from_file(f"sections/{section}/{entry}/config.json")
    section_config = get_config_from_file(f"sections/{section}/config.json")

    entry_template = config.get(
        "entry_template",
        section_config.get("entry_template", ctx.entry_template)
    )

    with open(f"sections/{section}/{entry}/index.tex") as ifile:
        content = ifile.read()

    if entry_template is None:
        return content
    else:
        return ctx.env.get_template(entry_template).render(content=content, **config)

def render_section(ctx: Context, page: int, section: str) -> str:
    config = get_config_from_file(f"sections/{section}/config.json")

    entry_joiner = config.get("entry_joiner", ctx.template_config["entry_joiner"])

    section_template = config.get(
        "template",
        config.get("section_template", ctx.section_template)
    )

    content = entry_joiner.join([
        render_entry(ctx, page, section, entry)
        for entry in ctx.get_section_config(page, section)["entries"]
    ])

    if section_template is None:
        return content
    else:
        return ctx.env.get_template(section_template).render(content=content, **config)

def render_page(ctx: Context, page: int):
    content = ctx.template_config["section_joiner"].join([
        render_section(ctx, page, section)
        for section in ctx.get_page_config(page)["sections"]
    ])

    return ctx.env.get_template(ctx.page_template).render(content=content)

def render_resume(ctx: Context):
    content = ctx.template_config["page_joiner"].join([
        render_page(ctx, page)
        for page in range(len(ctx.config["pages"]))
    ])

    return ctx.env.get_template(ctx.document_template).render(content=content)
