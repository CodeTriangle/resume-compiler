# CodeTriangle's Résumé Compiler

It is conventional wisdom
that when you are applying for a job,
you should tailor your résumé
to each application
based on specific qualifications
the posting is looking for.

I thought that sounded boring.
So I wrote a program to do it for me.
After all,
why spend 6 minutes doing a task
when you could spend 6 hours automating it?

## Dependencies

* `python`
* `sh`
* `jinja2`
* `pdflatex`

## Structure

The basic layout is depicted as follows:

```
resume-compiler
├── build.sh
├── configs
│   └── basic.json
├── generate.py
├── sections
│   ├── education
│   │   ├── config.json
│   │   ├── school1
│   │   │   ├── config.json
│   │   │   └── index.tex
│   │   ├── config.json
│   │   └── school2
│   │       ├── config.json
│   │       └── index.tex
│   └── work
│       ├── job1
│       │   ├── config.json
│       │   └── index.tex
│       └── config.json
└── templates
    └── frehers
        ├── config.json
        ├── document.tex
        ├── entry.tex
        ├── page.tex
        └── section.tex
```

`config/*.json`
is structured as follows:

```json
{
  "template": "frehers",
  "pages": [
    {
      "sections": {
        "education": {
          "entries": [
            "school1",
            "school2"
          ]
        },
        "work": {
          "entries": [
            "job1"
          ]
        }
      }
    },
    {
      "sections": {
        "references": {
          "entries": {
            ...
          }
        }
      }
    }
  ]
}
```

A **résumé** is split
into one or more **pages**,
each of which contains
one or more **sections**,
each of which contains
one or more **entries**.

The **template** option
selects a subdirectory of `./templates`
containing `jinja2` templates
for the document, pages, sections, and entries
as well as a `config.json`
containing `page_joiners`,
`section_joiners`, and `entry_joiners`
(which are, predictably,
inserted between each page,
section, and entry, respectively).

The form of the `config.json` files
for each section and entry
are ultimately up to you.
The JSON dict inside the file
will be deserialized
and passed as parameters
to the `jinja2` template
for the section or entry,
enabling basically whatever kind of rendering
you want.

## Building

`build.sh` generates the python as above,
searching in `./configs` for the JSON file
corresponding to the program's sole argument,
writes it to a file,
and then compiles it
with `pdflatex`.
Technically there is nothing
forcing you to use LaTeX
for your resume,
but the build script
does facilitate this
(and the `jinja2` tags
have been modified
to be more kind to LaTeX specifically).
