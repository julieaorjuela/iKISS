#!/usr/bin/env python3
"""The references page of the report as a table, written from references.bib.

Each line carries the anchor `ref-<key>` citeproc used to write, so the links of the report
(`references.qmd#ref-<key>`) still land on their entry. Only the standard library: the bib file is
small and written by hand.
"""
import argparse
import re
import unicodedata
from pathlib import Path

# the LaTeX accents found in a bib file, and what they write
ACCENTS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303", "c": "\u0327"}


def entries(text):
    """{key: {field: value}} of every @type{key, ...} of the bib text"""
    found = {}
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        start, depth, position = match.end(), 1, match.end()
        while depth and position < len(text):
            depth += {"{": 1, "}": -1}.get(text[position], 0)
            position += 1
        fields = {"type": match.group(1).lower()}
        body = text[start:position - 1]
        for field in re.finditer(r"(\w+)\s*=\s*", body):
            value_start = field.end()
            if value_start >= len(body):
                continue
            opening = body[value_start]
            if opening == "{":
                depth, end = 1, value_start + 1
                while depth and end < len(body):
                    depth += {"{": 1, "}": -1}.get(body[end], 0)
                    end += 1
                value = body[value_start + 1:end - 1]
            elif opening == '"':
                end = body.index('"', value_start + 1)
                value = body[value_start + 1:end]
            else:
                value = re.match(r"[^,\n]*", body[value_start:]).group(0)
            fields.setdefault(field.group(1).lower(), value)
        found[match.group(2)] = fields
    return found


def plain(value):
    """a bib value as plain text: accents resolved, braces and commands dropped"""
    value = re.sub(r"\\url\{([^}]*)\}", r"\1", value)
    value = re.sub(r"\\(['`^\"~c])\s*\{?(\w)\}?",
                   lambda accent: accent.group(2) + ACCENTS[accent.group(1)], value)
    value = value.replace("--", "–").replace("{", "").replace("}", "").replace("\\", "")
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", value)).strip()


def authors(value):
    """'Kokot', 'Kokot & Deorowicz' or 'Kokot et al.', from the family names"""
    names = [name.strip() for name in re.split(r"\s+and\s+", value, flags=re.IGNORECASE) if name.strip()]
    # "Family, Given", "Given Family", or "{R Core Team}" for an institution
    family = [plain(name) if name.startswith("{") else
              plain(name.split(",")[0] if "," in name else name.split()[-1]) for name in names]
    if len(family) > 2:
        return f"{family[0]} et al."
    return " & ".join(family)


def address(fields):
    """where the reference is read: its doi, else its url"""
    if fields.get("doi"):
        doi = plain(fields["doi"])
        return doi if doi.startswith("http") else f"https://doi.org/{doi}"
    for field in ("url", "howpublished"):
        found = re.search(r"https?://\S+", plain(fields.get(field, "")))
        if found:
            return found.group(0)
    return ""


def table(bib):
    """the markdown of the page"""
    rows = []
    for key, fields in entries(bib).items():
        who = authors(fields.get("author", ""))
        # bibtex writes year and journal, biblatex date and journaltitle
        year = plain(fields.get("year") or fields.get("date", "")[:4])
        where = plain(fields.get("journal") or fields.get("journaltitle") or fields.get("booktitle") or "software")
        title = plain(fields.get("title", "")).replace("|", "/")
        # the title is the link, so no column is spent on it
        target = address(fields)
        title = f"[{title}]({target})" if target else title
        rows.append((who.lower(), f"| []{{#ref-{key}}}{who} ({year or 'n.d.'}) | {title} | {where} |"))
    lines = [row for _, row in sorted(rows)]
    return "\n".join(["# References {.unnumbered}", "",
                      "| reference | title | in |", "|---|---|---|"] + lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-b", "--bib", required=True, help="references.bib")
    parser.add_argument("-o", "--output", required=True, help="references.qmd to write")
    args = parser.parse_args()
    Path(args.output).write_text(table(Path(args.bib).read_text(encoding="utf-8")), encoding="utf-8")


if __name__ == "__main__":
    main()
