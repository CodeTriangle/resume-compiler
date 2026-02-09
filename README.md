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

## Using

The CLI provides most of the features
that you are likely to need.
I spent a lot of time on this,
so you'd better appreciate it.

All of the commands have a detailed help page,
accessed with `-h` or `--help`.
Check it out.

Example commands:

```sh
python -m resume_compiler create template my_template # create template to store files
python -m resume_compiler create section work # create section
python -m resume_compiler create entry work job1 # create entry in work section
python -m resume_compiler create section skills --template "section-multicol" # create section with overridden template
python -m resume_compiler create entry skills embedded # create entry in skills section
python -m resume_compiler create entry skills systems-programming # create entry in skills section

# create a config with 2 pages. on page 1, add the work experience section; on page 2, add the skills
# multiple sections can be added per page, of course
python -m resume_compiler create config basic \
	--template my_template \
	--pages 2 \
	--add work job1 \
	--add 2/skills embedded systems-programming

python -m resume_compiler pdf basic # compile "basic" config and
```

By default, your files are opened after creation
in your editor of choice,
specified by the environment variable `$EDITOR`.
This can be overridden by specifying `--no-edit`.

The command line flags are convenience features only,
meant to simplify the creation
of large amounts of files with similar contents.
The main way to change these parameters
is after the fact,
through the `config.json` file for each
template, section, and entry.
