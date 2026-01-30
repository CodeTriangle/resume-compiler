import json
import typing

import jinja2

class SectionConfig(typing.TypedDict):
    entries: list[str]

class PageConfig(typing.TypedDict):
    sections: dict[str, SectionConfig]

class ResumeConfig(typing.TypedDict):
    template: str
    pages: list[PageConfig]

class TemplateConfig(typing.TypedDict):
    page_joiner: str
    section_joiner: str
    entry_joiner: str

class Context():
    env: jinja2.Environment
    config: ResumeConfig
    template_config: TemplateConfig

    document_template: str
    page_template: str
    section_template: str
    entry_template: str

    def __init__(self, config: ResumeConfig):
        self.env = jinja2.Environment(
            block_start_string="[:",
            block_end_string=":]",
            variable_start_string="[[",
            variable_end_string="]]",
            comment_start_string="[#",
            comment_end_string="#]",
            loader=jinja2.FileSystemLoader(f"templates/{config['template']}")
        )

        self.config = config
        self.template_config = get_config_from_file(f"templates/{config['template']}/config.json")

        self.document_template = f"document.tex"
        self.page_template = f"page.tex"
        self.section_template = f"section.tex"
        self.entry_template = f"entry.tex"

    def get_page_config(self, page: int) -> PageConfig:
        return self.config["pages"][page]

    def get_section_config(self, page: int, section: str) -> SectionConfig:
        return self.get_page_config(page)["sections"][section]

def get_config_from_file(filename: str):
    with open(filename) as f:
        return json.load(f)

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

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("not enough args", file=sys.stderr)
        sys.exit(1)

    config = get_config_from_file(sys.argv[1])
    ctx = Context(config)

    print(render_resume(ctx))
