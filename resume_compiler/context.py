import jinja2
import logging

from .config_types import PageConfig, ResumeConfig, SectionConfig, TemplateConfig
from .util import get_config_from_file


logger = logging.getLogger(__name__)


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

        logger.debug("Created jinja environment: %s",  self.env)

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
