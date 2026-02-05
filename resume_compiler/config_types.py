import typing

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

