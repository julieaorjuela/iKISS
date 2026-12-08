#!/usr/bin/env python3

import nbformat as nbf
import pandas as pd
import shutil
import yaml
from pathlib import Path, PurePosixPath
from datetime import datetime

nb = nbf.v4.new_notebook()

date_time = datetime.now()
# methods
outliers_pcadapt_position = ""
outliers_lfmm_position = ""
# mapping and outliers
stats_pcadapt = ""
stats_lfmm = ""
# intersect after kmers mapping
stats_outliers_pcadapt = ""
stats_outliers_lfmm = ""
# kmers assembly 
contigs_pcadapt_csv = ""
contigs_lfmm_csv = ""
# intersect from contigs 
stats_contigs_pcadapt = ""
stats_contigs_lfmm = ""
# matrix global
kmers_matrix_intersect_stats = ""
kmers_matrix_mapping_stats = ""
kmers_table = ""

# to _quarto.yml
options=[]


jupyter = snakemake.output[0]
jupyter = f"{Path(jupyter).resolve()}"
name_jupyter = PurePosixPath(jupyter).stem
dir_jupyter = PurePosixPath(jupyter).parent

# cp _quarto.yml to QMD rep before to changes inside
quarto_yml = snakemake.params["yml"]
book_dir = snakemake.params["book_dir"]
new_quarto_yml = f"{book_dir}_quarto.yml"
# the templates go next to the book, not in it: what the user renders there stays there
manipulation_dir = Path(snakemake.params["manipulation_dir"])
manipulation_dir.mkdir(parents=True, exist_ok=True)

#print(snakemake.params['workflow_steps'])
#print(snakemake.input.keys())
#print(snakemake.params.keys())
##### variables from input

#if config['WORKFLOW']['SNMF']
if "method_diversity" in snakemake.input.keys():
    for ele in list(snakemake.input["method_diversity"]):
        if 'SNMF' in ele:
            out_snmf = ele

## if config['WORKFLOW']['PCADAPT'] or config['WORKFLOW']['LFMM']
if "method_kmers" in snakemake.input.keys():
    for ele in list(snakemake.input["method_kmers"]): 
        if 'PCADAPT' in ele:
            outliers_pcadapt = ele
        elif 'LFMM' in ele:
            outliers_lfmm = ele

##  if config['WORKFLOW']['MAPPING_KMERS']:
if "outliers_and_mapping" in snakemake.input.keys():
    for ele in list(snakemake.input["outliers_and_mapping"]):
        if 'PCADAPT' in ele:
            outliers_pcadapt_position = ele
        elif 'LFMM' in ele:
            outliers_lfmm_position = ele

if "stats" in snakemake.input.keys():
    for ele in list(snakemake.input["stats"]):
        if 'PCADAPT' in ele:
            stats_pcadapt = ele
        elif 'LFMM' in ele:
            stats_lfmm = ele

# if config['WORKFLOW']['ASSEMBLY_KMERS']:
if "outliers_csv" in snakemake.input.keys():
    for ele in list(snakemake.input["outliers_csv"]): 
        if 'PCADAPT' in ele:
            contigs_pcadapt_csv = ele
        elif 'LFMM' in ele:
            contigs_lfmm_csv = ele

# if config['WORKFLOW']['INTERSECT']
# the key is the one of output_final: "stats_outliers" never existed, and the intersection
# section of the report was reading an empty path
if "stats_by_method" in snakemake.input.keys():
    for ele in list(snakemake.input["stats_by_method"]): 
        if 'PCADAPT' in ele:
            stats_outliers_pcadapt = ele
        elif 'LFMM' in ele:
            stats_outliers_lfmm = ele

if "stats_contigs" in snakemake.input.keys():
    for ele in list(snakemake.input["stats_contigs"]): 
        if 'PCADAPT' in ele:
            stats_contigs_pcadapt = ele
        elif 'LFMM' in ele:
            stats_contigs_lfmm = ele

def copy_plots(images, plots_dir, columns=2, lead=None, lead_width="55%"):
    """Copy plots next to the qmd files and return the markdown showing them side by side.

    Copying keeps everything quarto renders inside REPORT/QMD (it does not follow resources
    outside the project directory) and makes the report self-contained. The layout div puts
    `columns` plots per row, which is also what keeps them small enough to read the page.

    `lead` is for a pair where one plot is the result and the other only supports it: the image
    whose name holds that word is shown **alone and full width** and the others follow under it at
    `lead_width`. Two plots of equal size side by side give the reading weight to both."""
    destination = Path(book_dir) / "plots" / plots_dir.name
    destination.mkdir(parents=True, exist_ok=True)

    copied = []
    for image in images:
        # the plots of a segment can be in a sub directory (snmf) and share their name with the
        # ones of another segment: the copy keeps the directory in its name
        name = "_".join(image.relative_to(plots_dir).parts)
        shutil.copy(image, destination / name)
        copied.append(name)

    def show(name, width=""):
        return f"![{Path(name).stem}](plots/{plots_dir.name}/{name}){width}\n\n"

    if lead and any(lead in name for name in copied):
        first = [name for name in copied if lead in name]
        rest = [name for name in copied if lead not in name]
        markdown = "".join(show(name) for name in first)
        return markdown + "".join(show(name, f"{{width={lead_width}}}") for name in rest)

    markdown = f"::: {{layout-ncol={columns}}}\n\n"
    markdown += "".join(show(name) for name in copied)
    return markdown + ":::\n\n"


def embed_plots(plots_dir, pattern="*.png", columns=2):
    """all the plots of a directory, in one layout"""
    plots_dir = Path(plots_dir)
    images = sorted(plots_dir.glob(pattern)) if plots_dir.is_dir() else []
    if not images:
        return "No plot was generated for this step (see NB_PLOTS in the config file).\n"
    return copy_plots(images, plots_dir, columns)


def embed_plots_by_segment(plots_dir, method, level="###", lead=None):
    """The plots of PCADAPT, LFMM and SNMF are named {bed}_{segment}_{METHOD}_*.png. One section
    per segment, so the page menu says which segment is being looked at."""
    plots_dir = Path(plots_dir)
    images = sorted(plots_dir.glob(f"*_{method}*.png")) + sorted(plots_dir.glob(f"*_{method}/*.png"))
    if not images:
        return "No plot was generated for this step (see NB_PLOTS in the config file).\n"
    segments = {}
    for image in images:
        # the directory is the segment for snmf (one project per segment), the file name for the others
        name = image.parent.name if image.parent != plots_dir else image.name
        segments.setdefault(name.split(f"_{method}")[0], []).append(image)
    markdown = ""
    for segment, segment_images in segments.items():
        bed, _, number = segment.rpartition("_")
        markdown += f"{level} Segment {number} of {bed}\n\n"
        markdown += copy_plots(segment_images, plots_dir, lead=lead)
    return markdown


def manipulation_link(name):
    """how a chapter of the book reaches a page of REPORT/MANIPULATION: the chapter is rendered in
    BOOK/ikiss_report/, the page is two levels up"""
    return f"../../{manipulation_dir.name}/{name}"


def fill_template(template, parameters, destination, into=None):
    """Write a template of report_template/ (a `*_template.qmd`) with the paths of the run in
    place of its IKISS_PARAMETERS line, and return the link a chapter of the book uses to reach it.

    `into` is REPORT/MANIPULATION by default; manhattan is written in the book instead, because it
    is a chapter of it. A chapter is rendered in BOOK/ikiss_report/, hence the two levels up."""
    directory = Path(into) if into else manipulation_dir
    with open(template) as handle:
        txt = handle.read()
    with open(directory / destination, "w") as out:
        out.write(txt.replace("IKISS_PARAMETERS", parameters))
    return destination if into else manipulation_link(destination)


# a bar chart with one group of bars per sample does not fit in a fixed figure: with 264 samples
# the 11 inches of a two-panel figure leave 20 pixels per sample. The code below is written in the
# pages that draw one, so the figure follows the number of samples instead of the other way round
SIZED_BARS = """
def sized_bars(panels, samples):
    \"\"\"a figure of `panels` bar charts: side by side while they fit, one under the other when
    the samples are many, and as wide as the samples need\"\"\"
    many = samples > 40
    width = min(18, max(11, 0.18 * samples)) if many else 11
    rows, columns = (panels, 1) if many else (1, panels)
    figure, axes = plt.subplots(rows, columns, figsize=(width, 3.4 * rows), squeeze=False)
    return figure, axes.ravel()


def thin_labels(axis, samples):
    \"\"\"one label in two, or in five, when they no longer fit under the bars\"\"\"
    step = 1 if samples <= 60 else (2 if samples <= 150 else 5)
    axis.tick_params(labelsize=7 if samples <= 60 else 5)
    for position, label in enumerate(axis.get_xticklabels()):
        label.set_visible(position % step == 0)
"""

def spaced(number):
    """a big number with a space between the thousands, an empty cell when it is not known"""
    return "" if pd.isna(number) else f"{number:,}".replace(",", " ")


# written by module.py: on how many samples each module ran
with open(snakemake.input["samples_summary"]) as summary_open:
    samples_summary = yaml.safe_load(summary_open) or {}


def folded(title, body):
    """a callout the reader opens: the method and the detail, out of the way of the results"""
    return f"""
::: {{.callout-note collapse="true"}}
## {title}

{body.strip()}
:::
"""


def count_outliers(outliers_file):
    """the outlier kmers of a merged table: its lines, minus the header"""
    with open(outliers_file) as outliers:
        return sum(1 for _ in outliers) - 1


def outliers_mapping_text(ref):
    """the opening of the Outliers section of PCADAPT and LFMM"""
    return f"""
## Outliers

### Outliers and Mapping

The outlier kmers mapped on `{ref}`.
{folded("How to read the percentages", """
A kmer line is a percentage of all the kmers, an outlier line a percentage of all the outliers,
except `outliers_total`, the share of the kmers that are outliers.
""")}
"""


def contigs_cells(method, contigs_csv, contig_size):
    """the Assembly section of PCADAPT and LFMM: a sentence and the length of the contigs"""
    texte = f"""
## Assembly

### Contigs and Mapping

The length of the contigs [mergeTags](references.qmd#ref-mergetags) assembled from the {method}
outliers (`{Path(contigs_csv).name}`).
"""
    code = f"""
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from IPython.display import display, Markdown

df = pd.read_csv("{contigs_csv}", delimiter='\\t')
df['len_contig'] = df['contig'].apply(len)
nb_contigs_user = len(df[df['len_contig'] >= {contig_size}])
spaced = lambda number: f"{{number:,}}".replace(",", " ")
display(Markdown(f"**{{spaced(len(df))}}** contigs, **{{spaced(nb_contigs_user)}}** of at least {contig_size} bp "
                 "(`PARAMS/ASSEMBLY_KMERS/FILTER_CONTIG_SIZE`)."))

# all the contigs, then only the ones longer than FILTER_CONTIG_SIZE
figure, axes = plt.subplots(1, 2, figsize=(11, 3.4))
sns.histplot(data=df, x="len_contig", bins=100, stat="count", ax=axes[0])
axes[0].set_title("all the contigs", fontsize=10)
sns.histplot(data=df[df["len_contig"] >= {contig_size}], x="len_contig", bins=20, stat="count", ax=axes[1])
axes[1].set_title(f"contigs of at least {contig_size} bp", fontsize=10)
for axis in axes:
    axis.set_xlabel("contig length (bp)")
    axis.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""
    return texte, code


def samples_note(entry, what, extra=""):
    """the samples a module ran on in one sentence, the ones it left out in a folded box"""
    total = samples_summary.get("samples")
    left_out = entry.get("left_out") or {}
    text = f"{what} ran on **{entry['samples']}** of the {total} samples of the run{extra}.\n"
    if not left_out:
        return text
    return text + folded(f"{len(left_out)} sample(s) left out", "\n".join(
        f"- `{sample}`: {reason}" for sample, reason in left_out.items()))


def offset_samples_note(models, offset_dir):
    """one sentence for the samples of the genome offset, the detail per scenario in a folded box.
    The counts come from genome_offset.R, which also drops the samples with no future climate: the
    summary only knows the reference climate."""
    total = samples_summary.get("samples")
    summary = samples_summary.get("GENOME_OFFSET", {})
    rows, counts = [], []
    for model in models:
        kept_file = Path(offset_dir) / model / "accessions_kept.tsv"
        removed_file = Path(offset_dir) / model / "accessions_removed.tsv"
        kept = len(pd.read_csv(kept_file, sep="\t")) if kept_file.exists() else None
        removed = list(pd.read_csv(removed_file, sep="\t")["accession"].astype(str)) if removed_file.exists() else []
        reasons = (summary.get(model, {}).get("left_out") or {})
        left_out = ", ".join(f"`{sample}` ({reasons.get(sample, 'no genotype or no climate')})"
                             for sample in removed) or "none"
        counts.append(kept)
        rows.append([f"`{model}`", "?" if kept is None else str(kept), left_out])
    known = [count for count in counts if count is not None]
    if known and min(known) == max(known) == total:
        sentence = f"Every climate scenario ran on the {total} samples of the run."
    elif known and min(known) == max(known):
        sentence = f"Every climate scenario ran on **{known[0]}** of the {total} samples of the run."
    elif known:
        sentence = (f"The climate scenarios ran on **{min(known)} to {max(known)}** of the {total} "
                    "samples of the run.")
    else:
        sentence = ""
    table = markdown_table(pd.DataFrame(rows, columns=["climate scenario", "samples", "left out"]))
    return sentence + "\n" + folded("Samples of each climate scenario", table)


def markdown_table(table):
    """a DataFrame of strings as a markdown table: a table meant to be read does not need a code
    cell, and it stays a table in the pdf and the epub of the report"""
    header = "| " + " | ".join(str(name) for name in table.columns) + " |"
    separator = "|" + "|".join(["---"] * len(table.columns)) + "|"
    rows = ["| " + " | ".join("" if value is None else str(value) for value in row) + " |"
            for row in table.itertuples(index=False)]
    return "\n".join([header, separator] + rows)


def intersect_cells(stats_file, element, minimum, title, level="###"):
    """Markdown and code of the section summarising an intersection with the annotation.

    `stats_file` is the nb_feature_by_gene_filter.csv written by stats_intersect.py in a directory
    of 14.ANNOTATION; the unfiltered table is its neighbour. The section says how many genes
    were hit and draws the genes carrying the most kmers (or contigs), their distribution, and the
    two counts per sequence of the reference when there are several of them."""
    # the threshold is not the same parameter for the kmers and for the contigs
    threshold = f"FILTER_NB_{element.upper()}_BY_FEATURE"
    texte = f"""\

{level} {title}

The genes carrying at least `{minimum}` of these {element}.
{folded("How the genes are counted", f"""
The {element} were mapped on the reference and intersected with its annotation using
[bedtools](references.qmd#ref-bedtools), keeping the alignments with a MAPQ over
`{snakemake.params.intersect_mapq}` (`PARAMS/INTERSECT/FILTER_MAPQ_STATS`). A gene is shown when
it carries at least `{minimum}` of them (`PARAMS/INTERSECT/{threshold}`).
""")}
"""
    code = f"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, Markdown

kept = pd.read_csv("{stats_file}")
every_gene = Path("{stats_file}").with_name("nb_feature_by_gene.csv")
genes = pd.read_csv(every_gene) if every_gene.exists() else kept

if kept.empty:
    print("no {element} of this set falls in a feature of the annotation")
else:
    best = kept.loc[kept['counts'].idxmax()]
    print(f"{{len(genes)}} genes carry at least one of these {element}, {{len(kept)}} of them reach {minimum}")
    print(f"{{kept['counts'].sum()}} {element} in those genes, {{best['counts']}} in {{best['ID']}} alone")

    top = kept.nlargest({snakemake.params.max_genes}, 'counts').iloc[::-1]
    figure, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    axes[0].barh(top['ID'], top['counts'], color="#4c72b0")
    axes[0].set_title("genes carrying the most {element}", fontsize=10)
    axes[0].set_xlabel("{element}")
    axes[0].tick_params(axis='y', labelsize=6)
    axes[1].hist(kept['counts'], bins=30, color="#4c72b0")
    axes[1].set_yscale('log')
    axes[1].set_title("how the {element} spread over the genes", fontsize=10)
    axes[1].set_xlabel("{element} in a gene")
    axes[1].set_ylabel("genes")
    for axis in axes:
        axis.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.show()

    # the sequences of the reference carrying the genes. A reference in one piece has nothing to
    # draw here, and an assembly in thousands of contigs cannot be drawn: only the first ones are,
    # sorted by the number of {element}, and the title says how many there are in all
    sequences = kept.groupby('contig_bam').agg(genes=('ID', 'count'), elements=('counts', 'sum'))
    sequences = sequences.sort_values('elements', ascending=False)
    if len(sequences) > 1:
        drawn = sequences.head({snakemake.params.max_genes})
        shown = f" ({{len(drawn)}} of {{len(sequences)}})" if len(drawn) < len(sequences) else ""
        figure, axes = plt.subplots(1, 2, figsize=(11, 3.6))
        axes[0].bar(drawn.index, drawn['genes'], color="#55a868")
        axes[0].set_title(f"genes hit, by sequence{{shown}}", fontsize=10)
        axes[0].set_ylabel("genes")
        axes[1].bar(drawn.index, drawn['elements'], color="#55a868")
        axes[1].set_title(f"{element}, by sequence{{shown}}", fontsize=10)
        axes[1].set_ylabel("{element}")
        for axis in axes:
            axis.tick_params(axis='x', labelrotation=90, labelsize=6)
            axis.spines[["top", "right"]].set_visible(False)
        plt.tight_layout()
        plt.show()
        print(f"{element} of {{len(sequences)}} sequences of the reference;"
              f" {{sequences['elements'].head(len(drawn)).sum() / sequences['elements'].sum():.0%}} of them"
              f" are on the {{len(drawn)}} drawn above")

    # the list behind the bar plot, folded: the plot already names these genes
    listed = top.iloc[::-1].reset_index(drop=True)
    rows = [f"| {{row.contig_bam}} | {{row.ID}} | {{row.counts:,}} |".replace(",", " ") for row in listed.itertuples()]
    display(Markdown("\\n".join(
        ['::: {{.callout-note collapse="true"}}',
         f"## The {{len(listed)}} genes carrying the most {element}", "",
         "| sequence | gene | {element} |", "|---|---|---|"] + rows + [":::"])))
"""
    return texte, code


def files_by_method(paths):
    """{method: file} from the files expanded over the methods by the Snakefile"""
    return {method: str(path) for method in ("PCADAPT", "LFMM") for path in paths if method in str(path)}



def annotation_cells(element, method, table_file, summary_file, title=None, level="###"):
    """Markdown of the merged table of an element: everything the activated modules know about it.

    `element` is "contigs" or "outlier kmers"; what is written depends on the columns the table
    holds, so a module that did not run leaves no trace instead of an empty paragraph. `title`
    opens a section of its own, for a run without INTERSECT where the per-gene analysis that
    usually opens it is absent.
    """
    counts = pd.read_csv(summary_file, sep='\t')
    # the rest of the report writes its numbers with a thin space, this table too
    counts["number"] = counts["number"].map(spaced)
    table = pd.read_csv(table_file, sep='\t').fillna("")
    key = "contig" if "contig" in table.columns else "kmer"
    heading = f"\n{level} {title}\n" if title else ""

    # `mapped` is only "not unmapped", and the intersect reads the bam unfiltered: without this
    # the gene counts of a repeated genome read as more solid than they are
    placed = "placed over the mapping filters" in set(counts.iloc[:, 0]) and folded(
        "Mapped is not placed", """
*Mapped on the reference* only means "not unmapped": one of a repeated region is placed with a
mapping quality of 0, that is to say anywhere, which is why the line below it counts those whose
alignment holds. The genes are read over `FILTER_MAPQ_STATS`, as the statistics beside them are.
""") or ""

    # what diamond made of them, when the module ran: the hit columns exist only then
    named = table[table["hit"].astype(bool)] if "hit" in table.columns else table.iloc[0:0]
    function = ""
    if "hit" in table.columns:
        best = named.sort_values("bitscore", ascending=False).head(snakemake.params.max_genes)
        columns = [column for column in (key, "length", "nb_merged_kmers", "genes", "hit",
                                         "identity_percent", "evalue", "hit_description")
                   if column in best.columns]
        shown = best[columns].rename(columns={"nb_merged_kmers": "outlier kmers",
                                              "identity_percent": "identity (%)",
                                              "hit_description": "what it looks like"})
        for column in ("length", "outlier kmers"):
            if column in shown.columns:
                shown[column] = shown[column].map(spaced)
        if "evalue" in shown.columns:
            # a float writes itself with seventeen digits, an e-value is read with two
            shown["evalue"] = shown["evalue"].map(lambda value: f"{value:.2e}")
        function = folded("How diamond names them", f"""
They were translated in six frames and searched with [diamond](references.qmd#ref-diamond) blastx
against `{snakemake.params.diamond_db}` (`PARAMS/DIAMOND/DB`), keeping the hits under an e-value
of `{snakemake.params.diamond_evalue}`. One that falls in a gene of the annotation already has a
name, so the number that matters is **recognised by diamond only**. Neither diamond line needs an
alignment on the reference, which is what makes them the solid ones.
""") + ("""
No contig was recognised: either the database holds nothing like them, or they are too short to
translate into something a protein database can match.
""" if not len(named) else f"""
The best hits, by bitscore:

{markdown_table(shown)}
""")

    # the sex detection, for LFMM only: a tag on the contigs, a class on the kmers
    sex_column = "sex_tag" if "sex_tag" in table.columns else (
        "sex_class" if "sex_class" in table.columns else None)
    sex = ""
    if sex_column:
        tagged = len(table[table[sex_column].isin(("MALE", "FEMALE"))])
        found = (f"**{spaced(tagged)}** of them are sex linked here" if tagged
                 else f"None of the {element} is sex linked in this run")
        sex = f"""
{found} (column `{sex_column}`).
"""
    return f"""\
{heading}
{markdown_table(counts.astype(str))}
{placed}{function}{sex}
One line per {element[:-1] if element.endswith('s') else element} with everything known about it:
`{Path(table_file).name}`.
"""


def manhattan_cells(method, positions_file, by_chrom_file, contigs=False, level="###"):
    """Markdown and code of a section drawing the outliers of a method (or the contigs assembled
    from them) along the sequences of the reference.

    The drawing itself is `manhattan_plots.py`, which the manipulation page imports too, so the
    report and the page the user renders again show the same plots. Only the first
    MAX_MANHATTAN_DIMENSIONS p-value columns are drawn here; the page has them all.
    """
    scripts = Path(snakemake.params.jaccard_template).parent.parent
    what = "contigs" if contigs else "outlier kmers"
    texte = f"""\

{level} {"Contigs" if contigs else "Outliers"} on Manhattan

Where the {what} of {method} are on `{snakemake.params.ref}`.
{folded("How they are placed", f"""
At the leftmost position of their alignment, and only when they pass the `FILTER_FLAG` /
`FILTER_QUAL` filters of `PARAMS/MAPPING_KMERS`. {"The height of a point is the number of outlier kmers mergeTags merged into that contig."
if contigs else "The p-values are the raw ones: every kmer here was already selected by the genome-wide correction of `merge_method`, so there is no threshold to show."}
""")}
"""
    code = f"""
import sys
import pandas as pd

sys.path.insert(0, "{scripts}")
from manhattan_plots import chromosomes_to_plot, pvalue_columns, manhattan

points = pd.read_csv("{positions_file}", sep="\t")
selected, lengths, notes = chromosomes_to_plot("{by_chrom_file}",
                                               {list(snakemake.params.plot_chromosomes)},
                                               {snakemake.params.max_contigs})
drawn = points[points["pass_filters"] & points["chrom"].astype(str).isin(selected)]
print(f"{{len(drawn):,}} of the {{len(points):,}} {what} are drawn, on {{len(selected)}} sequence(s)")
for note in notes:
    print(note)
"""
    if contigs:
        code += f"""
manhattan(drawn, "nb_merged_kmers", selected, lengths, "{method} — contigs",
          ylabel="outlier kmers in the contig", log_scale=False)
"""
    else:
        code += f"""
columns = pvalue_columns(points)
drawn_columns = columns[:{snakemake.params.max_manhattan}]
if len(columns) > len(drawn_columns):
    print(f"{{len(columns) - len(drawn_columns)}} other column(s) are not drawn here: "
          "manhattan_manipulation.qmd, next to the report, draws them all")
for column in drawn_columns:
    manhattan(drawn, column, selected, lengths, f"{method} — {{column}}")
"""
    return texte, code


# the positions of the outliers and of the contigs, by method: the manhattan sections of the
# PCADAPT and LFMM chapters read them, the manipulation page gets the same dictionaries
annotation_by_method = files_by_method(snakemake.input["contigs_annotation"]) if "contigs_annotation" in snakemake.input.keys() else {}
annotation_summary_by_method = files_by_method(snakemake.input["contigs_annotation_summary"]) if "contigs_annotation_summary" in snakemake.input.keys() else {}
outliers_annotation_by_method = files_by_method(snakemake.input["outliers_annotation"]) if "outliers_annotation" in snakemake.input.keys() else {}
outliers_annotation_summary_by_method = files_by_method(snakemake.input["outliers_annotation_summary"]) if "outliers_annotation_summary" in snakemake.input.keys() else {}
positions_by_method = files_by_method(snakemake.params.positions_by_method)
by_chrom_by_method = files_by_method(snakemake.params.by_chrom_by_method)
contigs_by_method = files_by_method(snakemake.params.contigs_by_method)
contigs_by_chrom_by_method = files_by_method(snakemake.params.contigs_by_chrom_by_method)

# variables from params
kmer_module_file_list = list(snakemake.params.list_log_kmer_per_sample)
rep_table2bed = snakemake.params.kmer_table_rep
plots_pcadapt = Path(snakemake.params.plots_pcadapt)
plots_lfmm = Path(snakemake.params.plots_lfmm)
plots_snmf = Path(snakemake.params.plots_snmf)
phenotype_pca_html = Path(snakemake.params.phenotype_pca_html)
contig_size = snakemake.params.contig_size
fastq_stats = snakemake.params.fastq_stats
kmers_matrix_intersect_stats = Path(snakemake.params.kmers_matrix_intersect_stats)
kmers_matrix_mapping_stats = Path(snakemake.params.kmers_matrix_mapping_stats)
kmers_table=Path(snakemake.input.kmers_table)


#########################################################################
##                             READS INFO                              ##
#########################################################################
texte = f"""\

# Reads Info

The reads and bases of every fastq file, and their quality, from [seqkit](references.qmd#ref-seqkit)
(`{Path(fastq_stats).name}`).
"""

code = f"""\
import pandas as pd

file = "{fastq_stats}"
data = pd.read_csv(file, delimiter="\\t")
"""

texte_plot = f"""\

## Reads by sample

"""

code_plot = f"""\
import matplotlib.pyplot as plt
{SIZED_BARS}
reads = data.copy()
# seqkit gives one line per fastq file: {{sample}}_R1 and {{sample}}_R2 for paired reads
reads["sample"] = reads["file"].str.replace(r"_R[12]$", "", regex=True)
reads["read"] = reads["file"].str.extract(r"_(R[12])$").fillna("R1")

samples = reads["sample"].nunique()
figure, axes = sized_bars(2, samples)
for (column, title), axis in zip((("num_seqs", "reads"), ("sum_len", "bases (Mb)")), axes):
    counts = reads.pivot_table(index="sample", columns="read", values=column, aggfunc="sum")
    if column == "sum_len":
        counts = counts / 1e6
    counts.plot.bar(ax=axis, width=0.8, legend=(column == "num_seqs"))
    axis.set_title(title, fontsize=10)
    axis.set_xlabel("")
    axis.spines[["top", "right"]].set_visible(False)
    thin_labels(axis, samples)
plt.tight_layout()
plt.show()

# the numbers behind the bars, folded: one line per fastq file
from IPython.display import display, Markdown
columns = [column for column in ("file", "num_seqs", "sum_len", "avg_len", "N50", "Q20(%)", "Q30(%)", "GC(%)")
           if column in data.columns]
cell = lambda value: f"{{value:,}}".replace(",", " ") if isinstance(value, int) else (
    f"{{value:.2f}}" if isinstance(value, float) else str(value))
rows = ["| " + " | ".join(cell(value) for value in row) + " |" for row in data[columns].itertuples(index=False)]
display(Markdown("\\n".join(['::: {{.callout-note collapse="true"}}', "## Statistics of each fastq file", "",
                               "| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)] + rows + [":::"])))
"""

texte_quality = f"""\

## Quality control

The share of bases over Q30, and the GC content, of every sample.
{folded("What to look for", """
A sample apart from the others, and a GC content that is not the one expected for the species.
The dashed line marks 80 % of bases over Q30. The values come from the same seqkit pass that counts
the reads, so they cost nothing more.
""")}
"""

code_quality = f"""\
import matplotlib.pyplot as plt

# the quality columns come from `seqkit stats -a`; an older run has only the lengths
quality_columns = [column for column in ("Q30(%)", "GC(%)") if column in reads.columns]
if not quality_columns:
    print("no quality column in the statistics of the fastq files")
else:
    figure, axes = sized_bars(len(quality_columns), samples)
    for column, axis in zip(quality_columns, axes):
        values = reads.pivot_table(index="sample", columns="read", values=column, aggfunc="mean")
        values.plot.bar(ax=axis, width=0.8, legend=(column == quality_columns[0]))
        axis.set_title(column, fontsize=10)
        axis.set_xlabel("")
        axis.spines[["top", "right"]].set_visible(False)
        thin_labels(axis, samples)
    axes[0].axhline(80, color="grey", linestyle="--", linewidth=0.8)
    plt.tight_layout()
    plt.show()
"""

nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))
nb['cells'].append(nbf.v4.new_markdown_cell(texte_plot))
nb['cells'].append(nbf.v4.new_code_cell(code_plot))
nb['cells'].append(nbf.v4.new_markdown_cell(texte_quality))
nb['cells'].append(nbf.v4.new_code_cell(code_quality))

reads_ipynb = f"{dir_jupyter}/reads.ipynb"
with open(reads_ipynb, 'w') as f:
    nbf.write(nb, f)
nb = nbf.v4.new_notebook()

#########################################################################
##                    KMERS: COUNTING AND MATRIX                       ##
#########################################################################
# the kmers of every sample and the table they are merged into are the same step of the workflow:
# they are two sections of the same page
# relative to the directory holding the run, never to the depth of dir_jupyter
kmers_table_path = kmers_table.relative_to(Path(book_dir).resolve().parents[2])

texte = f"""\

# Kmers

[KMC](references.qmd#ref-kokot_kmc_2017) counts the kmers of the **{samples_summary.get("samples")}**
samples of `SAMPLES_FILE`, and [kmersGWAS](references.qmd#ref-voichek_identifying_2020) merges them
into a presence/absence table, `{kmers_table_path}`.
{folded("About the samples", f"""
{f"{samples_summary['PHENOTYPE_FILE']['not_in_the_run']} line(s) of `PHENOTYPE_FILE` are not samples of the run and were not used." if samples_summary.get("PHENOTYPE_FILE", {}).get("not_in_the_run") else ""}
The modules may run on fewer samples: their pages say on how many, and `samples_summary.yaml`
gathers them.
""")}
## Kmers by sample
"""

code = f"""\
import pandas as pd
pd.set_option("display.precision", 2)

# the counts of kmers_add_strand_information, read in the logs by kmers_sharing.py when the
# workflow ran. A sample whose log holds no count is a line with no number, never a sample missing
df_kmer_module = pd.read_csv("{snakemake.input["kmers_by_sample"]}", sep='\\t', index_col="sample")

incomplete = df_kmer_module[df_kmer_module.isna().any(axis=1)]
if len(incomplete):
    print(f"counts missing in the log of: {{', '.join(incomplete.index)}}")
"""

code_plot = f"""\
import matplotlib.pyplot as plt
{SIZED_BARS}
if df_kmer_module.dropna(how="all").empty:
    print("no count in the logs of the kmers of the samples")
else:
    samples = len(df_kmer_module)
    figure, axes = sized_bars(1, samples)
    (df_kmer_module / 1e6).plot.bar(ax=axes[0], width=0.8)
    axes[0].set_ylabel("millions of kmers")
    axes[0].set_xlabel("")
    axes[0].legend(fontsize=7)
    axes[0].spines[["top", "right"]].set_visible(False)
    thin_labels(axes[0], samples)
    plt.tight_layout()
    plt.show()

# the numbers behind the bars, folded: one line per sample
from IPython.display import display, Markdown
spaced = lambda value: "" if pd.isna(value) else f"{{int(value):,}}".replace(",", " ")
header = "| sample | " + " | ".join(df_kmer_module.columns) + " |"
rows = ["| " + str(sample) + " | " + " | ".join(spaced(value) for value in row) + " |"
        for sample, row in df_kmer_module.iterrows()]
display(Markdown("\\n".join(['::: {{.callout-note collapse="true"}}', "## Kmers of each sample", "",
                               header, "|" + "---|" * (len(df_kmer_module.columns) + 1)] + rows + [":::"])))
"""

######### how the kmers are shared: what the study holds, what the methods work on
from kmers_sharing import composition

sharing = pd.read_csv(snakemake.input["kmers_sharing"], sep='\t')
pangenome = pd.read_csv(snakemake.input["kmers_pangenome"], sep='\t')
jaccard = pd.read_csv(snakemake.input["kmers_jaccard"], sep='\t')
carried_by = int(sharing["samples_carrying"].max())

# the kmers of the bed files, the ones every method reads: kmers_jaccard.py counted them, the
# same number for every group since the beds are the same
analysed = int(jaccard["kmers_in_the_beds"].max()) if len(jaccard) else None

classes = composition(sharing, carried_by, snakemake.params.soft_core,
                      snakemake.params.mac, analysed)
classes["kmers"] = classes["kmers"].map(spaced)
classes["percentage"] = classes["percentage"].map(lambda part: "" if pd.isna(part) else f"{part} %")

unknown = "" if len(pangenome) else f"""
The kmers seen in a single sample are not counted: with `MAC` at {snakemake.params.mac} and not 2
their number cannot be recovered, and the percentages are shares of the kmers of the table.
"""

texte_sharing = f"""\

## How the kmers are shared

How many samples carry each kmer, and what more samples would bring.
{unknown}
{markdown_table(classes)}
{folded("How to read it", f"""
The counts come from the sharing histogram [kmersGWAS](references.qmd#ref-voichek_identifying_2020)
wrote next to the table. A kmer is *present* when it was **seen**, so sequencing depth drives
these counts: read them next to the reads of each sample on the reads page.

The soft-core starts at `{snakemake.params.soft_core}` of the samples
(`PARAMS/KMERS_MODULE/SOFT_CORE`), and those kmers are **not** among the ones the methods work on:
`kmers_table_to_bed` asks `MAC` = `{snakemake.params.mac}` of *both* alleles, so a kmer carried by
almost every sample separates them no better than one carried by almost none. The whole histogram,
core and cloud included, is in `kmers_sharing.tsv`.
""")}
"""

code_sharing_plot = f"""\
import pandas as pd
import matplotlib.pyplot as plt

sharing = pd.read_csv("{snakemake.input["kmers_sharing"]}", sep='\\t')
pangenome = pd.read_csv("{snakemake.input["kmers_pangenome"]}", sep='\\t')

figure, axes = plt.subplots(1, 2, figsize=(11, 3.8))
known = sharing.dropna(subset=["kmers"])
axes[0].bar(known["samples_carrying"], known["kmers"], color="#4C72B0")
axes[0].set_yscale("log")
axes[0].set_xlabel("samples carrying the kmer", fontsize=9)
axes[0].set_ylabel("kmers", fontsize=9)
axes[0].set_title("how the kmers are shared", fontsize=10)

if len(pangenome):
    axes[1].plot(pangenome["samples"], pangenome["pangenome"], marker="o", label="kmers of the set")
    axes[1].plot(pangenome["samples"], pangenome["core"], marker="o", color="#C44E52",
                 label="kmers shared by all of them")
    axes[1].set_yscale("log")
    axes[1].set_xlabel("samples", fontsize=9)
    axes[1].set_title("what more samples would bring", fontsize=10)
    axes[1].legend(fontsize=8)
else:
    axes[1].set_axis_off()
for axis in axes:
    axis.tick_params(labelsize=8)
    axis.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""

######### how the kmers are shared inside every group (SHARING_BY_GROUP)
group_entry = samples_summary.get("SHARING_BY_GROUP")
texte_by_group = code_by_group_plot = None
if group_entry is not None:
    group_left_out = group_entry.get("left_out") or {}
    left_out_note = "" if not group_left_out else folded(
        f"{len(group_left_out)} group(s) left out", "\n".join(
            f"- `{group}`: {reason}" for group, reason in group_left_out.items()))
    if "kmers_sharing_by_group" in snakemake.input.keys():
        sharing_by_group = pd.read_csv(snakemake.input["kmers_sharing_by_group"], sep='\t', dtype={"group": str})
        group_classes = []
        for group, sizes in (group_entry.get("groups") or {}).items():
            table = sharing_by_group[sharing_by_group["group"] == str(group)]
            shares = composition(table, sizes, snakemake.params.soft_core, snakemake.params.mac)
            row = {"group": group, "samples": sizes}
            # rows of composition(): all of them, soft-core, shell
            # an empty class of a complete histogram is 0, not unknown
            numbers = shares["kmers"].fillna(0) if table["kmers"].notna().all() else shares["kmers"]
            row.update(dict(zip(["distinct kmers", "soft-core", "shell"], numbers.map(spaced))))
            singles = table.loc[table["samples_carrying"] == 1, "kmers"]
            row["cloud (1 sample)"] = spaced(singles.iloc[0]) if len(singles) else ""
            group_classes.append(row)
        texte_by_group = f"""\

## How the kmers are shared inside each group

The same counts for each group of `SAMPLES_FILE`.

{markdown_table(pd.DataFrame(group_classes))}
{left_out_note}
{folded("How to read it", """
A group is filtered on its own samples (`MAC`, `P`), so it is not a slice of the whole run and the
groups do not add up to it. The curves stop at the size of each group: compare them at the same
number of samples. Parameter: `PARAMS/KMERS_MODULE/SHARING_BY_GROUP`; the tables are
`kmers_sharing_by_group.tsv` and `kmers_pangenome_by_group.tsv`.
""")}
"""
        code_by_group_plot = f"""\
import pandas as pd
import matplotlib.pyplot as plt

pangenome = pd.read_csv("{snakemake.input["kmers_pangenome_by_group"]}", sep='\\t', dtype={{"group": str}})

from matplotlib.lines import Line2D

figure, axis = plt.subplots(figsize=(8, 4))
groups = []
for colour, (group, curve) in zip(plt.cm.tab10.colors, pangenome.groupby("group", sort=False)):
    axis.plot(curve["samples"], curve["pangenome"], marker="o", markersize=3, color=colour)
    axis.plot(curve["samples"], curve["core"], marker="o", markersize=3, color=colour, linestyle="--")
    groups.append(Line2D([], [], color=colour, linewidth=3, label=f"group {{group}}"))
# two legends: the colour is the group, the line is the curve
curves = [Line2D([], [], color="grey", label="kmers of the set"),
          Line2D([], [], color="grey", linestyle="--", label="shared by all of them")]
axis.add_artist(axis.legend(handles=groups, fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1)))
axis.legend(handles=curves, fontsize=8, handlelength=3, loc="lower left", bbox_to_anchor=(1.01, 0))
axis.set_yscale("log")
axis.set_xlabel("samples", fontsize=9)
axis.set_ylabel("kmers", fontsize=9)
axis.set_title("what more samples of a group would bring", fontsize=10)
axis.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
axis.tick_params(labelsize=8)
axis.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""
    else:
        texte_by_group = f"""\

## How the kmers are shared inside each group

`SHARING_BY_GROUP` is on, but no group was computed apart.
{left_out_note}"""

######### how alike the samples of a group are
jaccard = pd.read_csv(snakemake.input["kmers_jaccard"], sep='\t')
drawn = jaccard[~jaccard["exact"]] if "exact" in jaccard.columns else jaccard.iloc[0:0]
estimated = f"""
The index of {', '.join(str(group) for group in drawn["group"])} is estimated on
{spaced(snakemake.params.jaccard_pairs)} pairs of kmers drawn at random: those groups hold more
presence patterns than can be counted pair by pair.
""" if len(drawn) else ""

# a template filled with the paths of the run: the report shows one index per group of
# SAMPLES_FILE, this template is there to group the samples another way, keep the kmers the group
# does not carry, restrict the index to the outliers of a method, or compare the samples two by two
outlier_files = files_by_method(snakemake.input["method_kmers"]) if "method_kmers" in snakemake.input.keys() else {}
jaccard_parameters = f"""# the run this page was written for
scripts = "{Path(snakemake.params.jaccard_template).parent.parent}"
bed_dir = "{snakemake.params.bed_dir}"
samples_file = "{snakemake.params.samples_file}"
jaccard_file = "{snakemake.input["kmers_jaccard"]}"
jaccard_pairs_file = "{snakemake.input["kmers_jaccard_pairs"]}"
sharing_file = "{snakemake.input["kmers_sharing"]}"
# the outliers of every method that ran, to restrict the index to them
outlier_files = {outlier_files}
# how kmers_jaccard.py was called by the workflow
pattern_limit = {snakemake.params.jaccard_pattern_limit}
pairs = {snakemake.params.jaccard_pairs}
seed = {snakemake.params.jaccard_seed}"""
jaccard_template = fill_template(snakemake.params.jaccard_template, jaccard_parameters,
                                 "jaccard_manipulation.qmd")

shown = jaccard.rename(columns={"jaccard_similarity": "jaccard", "informative_kmers": "kmers used"})
shown = shown[["group", "samples", "kmers used", "jaccard", "median", "q1", "q3", "std", "cv"]]
shown["kmers used"] = shown["kmers used"].map(spaced)
for column in ("jaccard", "median", "q1", "q3", "std", "cv"):
    shown[column] = shown[column].map(lambda value: f"{value:.3f}")

# the groups of SAMPLES_FILE are the ones the user declared; when sNMF ran, the clusters it finds
# are the ones the kmers support, and its template computes the same index on them
snmf_link = manipulation_link("snmf_manipulation.qmd")
by_clusters = f"""
[`snmf_manipulation.qmd`]({snmf_link}) computes it on the clusters sNMF finds, at every K.
""" if "SNMF" in snakemake.params.workflow_steps else ""

texte_jaccard = f"""\

## How alike the samples of a group are

The mean Jaccard similarity inside each group of `SAMPLES_FILE`: close to 1 when its samples carry
the same kmers, lower for a diverse group.

{markdown_table(shown)}
{folded("How it is computed", f"""
Between the presence patterns of pairs of kmers, on the kmers of the bed files (those that vary
between the samples). The kmers no sample of the group carries are left out: they say what the
group lacks, not how alike it is.
{estimated}""")}
[`jaccard_manipulation.qmd`]({jaccard_template}) computes it again another way: other groups, only
the outliers of a method, or the samples two by two.
{by_clusters}"""

code_jaccard_plot = f"""\
import pandas as pd
import matplotlib.pyplot as plt

jaccard = pd.read_csv("{snakemake.input["kmers_jaccard"]}", sep='\\t')

figure, axes = plt.subplots(1, 2, figsize=(11, 3.6))
axes[0].bar(jaccard["group"].astype(str), jaccard["jaccard_similarity"], color="#55A868")
axes[0].set_ylabel("mean jaccard similarity", fontsize=9)
axes[0].set_title("how alike the samples of a group are", fontsize=10)

# the box is drawn from the quantiles of the whole distribution, computed once by kmers_jaccard.py
boxes = [{{"label": str(row.group), "med": row.median, "q1": row.q1, "q3": row.q3,
          "whislo": row.p5, "whishi": row.p95, "mean": row.jaccard_similarity, "fliers": []}}
         for row in jaccard.itertuples()]
axes[1].bxp(boxes, showmeans=True)
axes[1].set_title("similarity of the pairs of kmers", fontsize=10)
for axis in axes:
    axis.set_xlabel("group", fontsize=9)
    axis.tick_params(labelsize=8)
    axis.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""

nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))
nb['cells'].append(nbf.v4.new_code_cell(code_plot))
nb['cells'].append(nbf.v4.new_markdown_cell(texte_sharing))
nb['cells'].append(nbf.v4.new_code_cell(code_sharing_plot))
if texte_by_group:
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_by_group))
if code_by_group_plot:
    nb['cells'].append(nbf.v4.new_code_cell(code_by_group_plot))
# a single group has nothing to be compared with: the index would describe the whole study and
# say nothing about its structure, so the section is left out
if len(jaccard) > 1:
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_jaccard))
    nb['cells'].append(nbf.v4.new_code_cell(code_jaccard_plot))

if "KMERS_MODULE" in snakemake.params.workflow_steps:
    # the kmers of every plink file, counted here and not in a code cell: a table with one line
    # per file says nothing a reader needs -- the files are cut at a fixed size, so only their
    # number, that size and the total carry information
    bim_sizes = []
    for bim in sorted(Path(rep_table2bed).glob("*.bim")):
        with open(bim) as handle:
            bim_sizes.append(sum(1 for _ in handle))

    if len(bim_sizes) > 1:
        # they are all cut at PARAMS/KMERS_MODULE/B except the last one, which holds the remainder
        full = max(bim_sizes)
        last = bim_sizes[-1]
        remainder = f", the last one holding {spaced(last)}" if last != full else ""
        counted = f"""- **{len(bim_sizes)}** plink files, in `3.TABLE2BED`
- **{spaced(full)}** kmers in each{remainder} (`PARAMS/KMERS_MODULE/B`)
- **{spaced(sum(bim_sizes))}** kmers in all"""
    elif bim_sizes:
        # a study smaller than PARAMS/KMERS_MODULE/B fits in one file: "kmers in each" would
        # describe a split that did not happen
        counted = f"""- **1** plink file, in `3.TABLE2BED`: the whole table fits under
  `PARAMS/KMERS_MODULE/B`
- **{spaced(bim_sizes[0])}** kmers in all"""
    else:
        counted = "No plink file was found in `3.TABLE2BED`."

    texte_kmers_table = f"""\

## Kmers table

The table is split into plink files, which the methods analyse one by one.

{counted}
"""
    texte_bam_stats = f"""        

## Kmers mapping global stats

All the kmers mapped on the reference with [bwa](references.qmd#ref-bwa) or
[bwa-mem2](references.qmd#ref-bwamem2), counted with [samtools](references.qmd#ref-samtools).
"""
    code_bam_stats = f"""\
import pandas as pd
    
file = "{kmers_matrix_mapping_stats}"
columns=["QC-passed_reads", "QC-failed_reads ", "category_names"]
data = pd.read_csv(file, delimiter="\\t", header=None, names=columns)
data.style.format(thousands=" ", precision=2)

"""
    texte_global_matrix_with_annotation = f"""

## Kmers intersection global stats
 
All the kmers intersected with the features of the annotation, with
[bedtools](references.qmd#ref-bedtools).
"""
    code_global_matrix_with_annotation = f"""\
        import pandas as pd
        
        file = "{kmers_matrix_intersect_stats}"
        data = pd.read_csv(file, delimiter="\\t")
        data.style.format(thousands=" ", precision=2)
        """

    # the three figures are markdown now, there is no cell left to run for them
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_kmers_table))

    if "MAPPING_KMERS" in snakemake.params.workflow_steps and 'PCADAPT' not in snakemake.params.methods_steps and 'LFMM' not in snakemake.params.methods_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_bam_stats))
        nb['cells'].append(nbf.v4.new_code_cell(code_bam_stats))

        if "INTERSECT" in snakemake.params.workflow_steps:
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_global_matrix_with_annotation))
            nb['cells'].append(nbf.v4.new_code_cell(code_global_matrix_with_annotation))

kmers_info_ipynb = f"{dir_jupyter}/kmers_info.ipynb"
with open(kmers_info_ipynb, 'w') as f:
    nbf.write(nb, f)
nb = nbf.v4.new_notebook()

#########################################################################
##                      PCA: the raw structure                         ##
#########################################################################
# a PCA of the samples on one segment, with no test and no selection: what the kmers say about
# the samples before any method looks for outliers
if "PCA" in snakemake.params.workflow_steps:
    scores = pd.read_csv(snakemake.input["pca_scores"], sep='\t')
    variance = pd.read_csv(snakemake.input["pca_variance"], sep='\t')
    contributions = pd.read_csv(snakemake.input["pca_contributions"], sep='\t')
    kept = len(scores.columns) - 2

    texte_pca = f"""\
# PCA

A plain principal component analysis of the samples on **one** segment of kmers: nothing is
selected and no test is run, this is the structure the kmers carry before any method looks for
outliers. The segment is the first of the permutation drawn with `RANDOM_SEED`, the one PCADAPT
and sNMF also show, and the matrix is centred but not scaled: a presence is a presence, whatever
the kmer.

The {kept} dimensions kept hold
{round(variance["variance_percent"][:kept].sum(), 1)} % of the variance
(`PARAMS/PCA/K`).
"""

    code_pca_plot = f"""\
import pandas as pd
import matplotlib.pyplot as plt

scores = pd.read_csv("{snakemake.input["pca_scores"]}", sep='\t', dtype={{"group": str}})
variance = pd.read_csv("{snakemake.input["pca_variance"]}", sep='\t')

# the scatter is the result and the variance only says how much of it the two axes hold, so the
# figure is one column: the cloud as large as the page allows, the dimensions small underneath
figure, axes = plt.subplots(2, 1, figsize=(10, 10), gridspec_kw={{"height_ratios": [3, 1]}})
for group, part in scores.groupby("group", dropna=False):
    axes[0].scatter(part["Dim1"], part["Dim2"], s=40, label=f"group {{group}}")
# the names are readable up to a few dozen samples, beyond that the cloud speaks for itself
if len(scores) <= 40:
    for row in scores.itertuples():
        axes[0].annotate(row.accession_id, (row.Dim1, row.Dim2), fontsize=6,
                         xytext=(3, 3), textcoords="offset points")
axes[0].set_xlabel(f"Dim1 ({{variance['variance_percent'][0]:.1f}} %)", fontsize=10)
axes[0].set_ylabel(f"Dim2 ({{variance['variance_percent'][1]:.1f}} %)", fontsize=10)
axes[0].set_title("the samples on the first two dimensions", fontsize=11)
axes[0].legend(fontsize=9)

shown = variance.head(10)
axes[1].bar(shown["dimension"], shown["variance_percent"], color="#4C72B0")
axes[1].set_ylabel("variance (%)", fontsize=9)
axes[1].set_title("what each dimension holds", fontsize=10)
axes[1].tick_params(axis="x", rotation=90, labelsize=7)
for axis in axes:
    axis.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""

    # the first few kmers of every dimension kept: the file order is the rank the R script wrote,
    # so the groupby does not sort it (Dim10 would come before Dim2)
    shown = contributions.groupby("dimension", sort=False).head(5)
    shown = shown[["dimension", "rank", "sequence", "loading", "contribution_percent"]]
    shown = shown.rename(columns={"contribution_percent": "contribution (%)"})

    texte_pca_kmers = f"""\

## The kmers of the dimensions

The kmers whose presence weighs the most on each dimension, the five first of every one. A loading
is signed: two kmers of opposite sign pull the samples apart along the same axis.

{markdown_table(shown)}

The {snakemake.params.pca_top} most contributing kmers of every dimension are in
`kmers_pca_contributions.tsv`, next to the scores and the variance. Their sequence is what a
mapping, or a blast, starts from.
"""

    # a template filled with the paths of the run: the figures above are png, the page draws them
    # again with plotly (hover a point to read the sample, zoom, hide a group) and ends with a
    # cell that runs kmers_pca.R again on another segment
    pca_parameters = f"""# the three tsv the run wrote, read as they are
scores_file <- "{snakemake.input["pca_scores"]}"
variance_file <- "{snakemake.input["pca_variance"]}"
contributions_file <- "{snakemake.input["pca_contributions"]}"
samples_file <- "{snakemake.params.samples_file}"
# what the last cell needs to run the PCA again on a segment of your choosing. The bed and the
# segment come from the contributions table, which kmers_pca.R stamped with them
bedname <- "{contributions["bedname"].iloc[0]}"
segment <- "{contributions["segment_nb"].iloc[0]}"
k <- {snakemake.params.pca_k}
top <- {snakemake.params.pca_top}
bed_dir <- "{snakemake.params.bed_dir}"
ranges_dir <- "{snakemake.params.ranges_dir}"
scripts <- "{Path(snakemake.params.pca_template).parent.parent}"
work_dir <- "{manipulation_dir}\""""
    pca_template = fill_template(snakemake.params.pca_template, pca_parameters,
                                 "pca_manipulation.qmd")

    texte_pca_kmers += f"""
[`pca_manipulation.qmd`]({pca_template}) draws the same PCA **interactively** — the sample under
the cursor, any two dimensions, every plane at once — and its last cell runs the analysis again on
another segment or with more dimensions.
"""

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_pca))
    nb['cells'].append(nbf.v4.new_code_cell(code_pca_plot))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_pca_kmers))

    pca_ipynb = f"{dir_jupyter}/pca.ipynb"
    with open(pca_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()
    options.append("    - pca.qmd")

#########################################################################
##                             SNMF                                 ##
#########################################################################
if "SNMF" in snakemake.params.workflow_steps:
    texte_snmf = f"""\
# SNMF

[snmf](references.qmd#ref-snmf) ([LEA](references.qmd#ref-lea)) estimates the ancestry of the
samples from the kmers, for K = `{snakemake.params.k_min}` to `{snakemake.params.k_max}`.

"""
    # a template filled with the snmf projects of the run: the report shows the plots of the
    # pipeline, this template is there to choose K and redraw the barplots
    snmf_projects = sorted(str(project) for project in plots_snmf.glob("*_SNMF/kmer.snmfProject"))
    snmf_parameters = f"""# the snmf projects of the run, one per kmer segment analysed by iKISS
snmf_projects <- c({', '.join(f'"{project}"' for project in snmf_projects)})
snmf_project <- snmf_projects[1]
samples_file <- "{snakemake.params.samples_file}"
k_min <- {snakemake.params.k_min}
k_max <- {snakemake.params.k_max}
best_k <- {snakemake.params.best_k}
# to compute the jaccard similarity of the clusters, with the script of the rule kmers_stats
scripts <- "{Path(snakemake.params.snmf_template).parent.parent}"
bed_dir <- "{snakemake.params.bed_dir}"
work_dir <- "{manipulation_dir}\""""
    snmf_template = fill_template(snakemake.params.snmf_template, snmf_parameters, "snmf_manipulation.qmd")

    texte_plot_snmf = f"""\
## Plots of the drawn segments

Ancestry proportions and cross-entropy of the segments iKISS drew (`PARAMS/SNMF/NB_PLOTS`). The
files are in `{plots_snmf}`, next to the snmf projects.
{folded("How to read them", """
The barplot is the result; the cross-entropy, lowest at the K the kmers support best, says which
K to read it at.
""")}
{embed_plots_by_segment(plots_snmf, "SNMF", lead="ancestry")}

[`snmf_manipulation.qmd`]({snmf_template}) draws every K with the same colour for the same ancestry
and computes the Jaccard similarity of the clusters
([LEA doc](http://membres-timc.imag.fr/Olivier.Francois/LEA/files/LEA_snmf.html)).

    """

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_snmf))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_plot_snmf))

    # writing snmf results into an ipynb
    snmf_ipynb = f"{dir_jupyter}/snmf.ipynb"
    with open(snmf_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()
    options.append("    - snmf.qmd")

#########################################################################
##                             PCADAPT                                 ##
#########################################################################

if "PCADAPT" in snakemake.params.workflow_steps:
    texte_pcadapt = f"""\
# PCADAPT

[pcadapt](references.qmd#ref-luu_pcadapt_2017) ([version 4](references.qmd#ref-prive_performing_2020))
finds the kmers driving the population structure: **{spaced(count_outliers(outliers_pcadapt))}**
outlier kmers after the genome-wide correction (`{Path(outliers_pcadapt).name}`).
"""
    texte_pcadapt_bis = f"""\

## Plots of the drawn segments

Scores on PC1 and PC2, Manhattan and Q-Q plots and the distribution of the statistic, for the
segments iKISS drew (`PARAMS/PCADAPT/NB_PLOTS`), with the raw p-values of the segment. The files
are in `{plots_pcadapt}`.

{embed_plots_by_segment(plots_pcadapt, "PCADAPT")}
    """

    ##################################### OUTLIERS PCADAPT  ######################################

    texte_pcadapt_position = outliers_mapping_text(snakemake.params["ref"])

    code_pcadapt_position = f"""
import pandas as pd

stats_df = pd.read_csv("{stats_pcadapt}", sep='\t').fillna("").set_index('metric')
stats_df.style.format(thousands=" ", precision=3)
"""

    ##################################### INTERSECT OUTLIERS PCADAPT  ######################################

    texte_pcadapt_intersect_outliers, code_pcadapt_intersect_outliers = intersect_cells(
        stats_outliers_pcadapt, "kmers", snakemake.params.intersect_min_kmers,
        "Outliers and Annotation")

    ##################################### ASSEMBLY PCADAPT  ######################################

    texte_pcadapt_assembly, code_pcadapt_assembly = contigs_cells("PCADAPT", contigs_pcadapt_csv, contig_size)

    ##################################### INTERSECT CONTIGS PCADAPT  ######################################

    texte_pcadapt_intersect, code_texte_pcadapt_intersect = intersect_cells(
        stats_contigs_pcadapt, "contigs", snakemake.params.intersect_min_contigs,
        "Contigs and Annotation")

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_bis))
    if "MAPPING_KMERS" in snakemake.params.workflow_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_position))
        nb['cells'].append(nbf.v4.new_code_cell(code_pcadapt_position))
        if "INTERSECT" in snakemake.params.workflow_steps:
        #if "stats_outliers" in snakemake.input.keys():
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_intersect_outliers))
            nb['cells'].append(nbf.v4.new_code_cell(code_pcadapt_intersect_outliers))
            # and everything else known about an outlier kmer, in the same section
            if "PCADAPT" in outliers_annotation_by_method:
                nb['cells'].append(nbf.v4.new_markdown_cell(annotation_cells(
                    "outlier kmers", "PCADAPT", outliers_annotation_by_method["PCADAPT"],
                    outliers_annotation_summary_by_method["PCADAPT"])))
        # where the outliers are on the reference, after what they hit
        if "PCADAPT" in positions_by_method:
            texte_manhattan, code_manhattan = manhattan_cells(
                "PCADAPT", positions_by_method["PCADAPT"], by_chrom_by_method["PCADAPT"])
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_manhattan))
            nb['cells'].append(nbf.v4.new_code_cell(code_manhattan))
    if "ASSEMBLY_KMERS" in snakemake.params.workflow_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_assembly))
        nb['cells'].append(nbf.v4.new_code_cell(code_pcadapt_assembly))
        if "INTERSECT" in snakemake.params.workflow_steps:
        #if "stats_contigs" in snakemake.input.keys():
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_intersect))
            nb['cells'].append(nbf.v4.new_code_cell(code_texte_pcadapt_intersect))
        # everything known about a contig, under the Annotation section: the per-gene analysis
        # above opened it, unless INTERSECT did not run and this has to open it itself
        if "PCADAPT" in annotation_by_method:
            nb['cells'].append(nbf.v4.new_markdown_cell(annotation_cells(
                "contigs", "PCADAPT", annotation_by_method["PCADAPT"],
                annotation_summary_by_method["PCADAPT"],
                title=None if "INTERSECT" in snakemake.params.workflow_steps
                else "Contigs and Annotation")))
        # the same for the contigs, when MANHATTAN_CONTIGS mapped them
        if "PCADAPT" in contigs_by_method:
            texte_manhattan, code_manhattan = manhattan_cells(
                "PCADAPT", contigs_by_method["PCADAPT"], contigs_by_chrom_by_method["PCADAPT"],
                contigs=True)
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_manhattan))
            nb['cells'].append(nbf.v4.new_code_cell(code_manhattan))

    # writing pcadapt results into an ipynb
    pcadapt_ipynb = f"{dir_jupyter}/pcadapt.ipynb"
    with open(pcadapt_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()

    #options="    - pcadapt.qmd"
    options.append("    - pcadapt.qmd")

#########################################################################
##                             LFMM                                    ##
#########################################################################

if "LFMM" in snakemake.params.workflow_steps:
    # copied next to the qmd files: quarto does not follow resources outside REPORT/QMD
    phenotype_pca_html_path = phenotype_pca_html.name
    if phenotype_pca_html.is_file():
        shutil.copy(phenotype_pca_html, Path(book_dir) / phenotype_pca_html_path)
    # selected,db, with mapping stats . LOGS/11.OUTLIERS_LFMM_POSITION/OUTLIERS_POSITION.e
    texte_lfmm = f"""\
# LFMM

[lfmm](references.qmd#ref-lfmm) tests every kmer against each phenotype: **{spaced(count_outliers(outliers_lfmm))}**
outlier kmers after the genome-wide correction (`{Path(outliers_lfmm).name}`).
{samples_note(samples_summary["LFMM"], "LFMM") if "LFMM" in samples_summary else ""}
"""
    texte_lfmm_bis = f"""\
## Plots of the drawn segments

Manhattan and Q-Q plots of the segments iKISS drew (`PARAMS/LFMM/NB_PLOTS`), with the raw
p-values of the segment. The files are in `{plots_lfmm}`.

{embed_plots_by_segment(plots_lfmm, "LFMM")}

    """

    ##################################### PHENOTYPE ANALYSYS LFMM  ###############################

    texte_lfmm_phenotype_pca = f"""\

## Phenotype PCA

LFMM tested the principal components of the phenotypes: see the
[phenotype PCA report]({phenotype_pca_html_path}).
"""

    ##################################### OUTLIERS LFMM  ######################################

    texte_lfmm_position = outliers_mapping_text(snakemake.params.ref)

    code_lfmm_position = f"""
import pandas as pd

stats_df = pd.read_csv("{stats_lfmm}", sep='\t').fillna("").set_index('metric')
stats_df.style.format(thousands=" ", precision=3)
    """

    ##################################### INTERSECT OUTLIERS LFMM  ######################################

    texte_lfmm_intersect_outliers, code_lfmm_intersect_outliers = intersect_cells(
        stats_outliers_lfmm, "kmers", snakemake.params.intersect_min_kmers,
        "Outliers and Annotation")

    ################################# ASSEMBLY LFMM ########################################
    texte_lfmm_assembly, code_lfmm_assembly = contigs_cells("LFMM", contigs_lfmm_csv, contig_size)

    ##################################### INTERSECT CONTIGS LFMM  ######################################

    texte_lfmm_intersect, code_texte_lfmm_intersect = intersect_cells(
        stats_contigs_lfmm, "contigs", snakemake.params.intersect_min_contigs,
        "Contigs and Annotation")

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm))
    if not "" in snakemake.params.phenotype:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_phenotype_pca))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_bis))
    if "MAPPING_KMERS" in snakemake.params.workflow_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_position))
        nb['cells'].append(nbf.v4.new_code_cell(code_lfmm_position))
        if "INTERSECT" in snakemake.params.workflow_steps:
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_intersect_outliers))
            nb['cells'].append(nbf.v4.new_code_cell(code_lfmm_intersect_outliers))
            # and everything else known about an outlier kmer, in the same section
            if "LFMM" in outliers_annotation_by_method:
                nb['cells'].append(nbf.v4.new_markdown_cell(annotation_cells(
                    "outlier kmers", "LFMM", outliers_annotation_by_method["LFMM"],
                    outliers_annotation_summary_by_method["LFMM"])))
        # where the outliers are on the reference, after what they hit
        if "LFMM" in positions_by_method:
            texte_manhattan, code_manhattan = manhattan_cells(
                "LFMM", positions_by_method["LFMM"], by_chrom_by_method["LFMM"])
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_manhattan))
            nb['cells'].append(nbf.v4.new_code_cell(code_manhattan))
    if "ASSEMBLY_KMERS" in snakemake.params.workflow_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_assembly))
        nb['cells'].append(nbf.v4.new_code_cell(code_lfmm_assembly))
        if "INTERSECT" in snakemake.params.workflow_steps:
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_intersect))
            nb['cells'].append(nbf.v4.new_code_cell(code_texte_lfmm_intersect))
        # everything known about a contig, under the Annotation section: the per-gene analysis
        # above opened it, unless INTERSECT did not run and this has to open it itself
        if "LFMM" in annotation_by_method:
            nb['cells'].append(nbf.v4.new_markdown_cell(annotation_cells(
                "contigs", "LFMM", annotation_by_method["LFMM"],
                annotation_summary_by_method["LFMM"],
                title=None if "INTERSECT" in snakemake.params.workflow_steps
                else "Contigs and Annotation")))
        # the same for the contigs, when MANHATTAN_CONTIGS mapped them
        if "LFMM" in contigs_by_method:
            texte_manhattan, code_manhattan = manhattan_cells(
                "LFMM", contigs_by_method["LFMM"], contigs_by_chrom_by_method["LFMM"],
                contigs=True)
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_manhattan))
            nb['cells'].append(nbf.v4.new_code_cell(code_manhattan))


    # writing lfmm results into an ipynb
    lfmm_ipynb = f"{dir_jupyter}/lfmm.ipynb"
    with open(lfmm_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()

    options.append("    - lfmm.qmd")

#########################################################################
##                          MANHATTAN PLOTS                            ##
#########################################################################

# the chapters of PCADAPT and LFMM draw the first columns themselves: this page is there for the
# ones they leave out, and for choosing the sequences of the reference
if (snakemake.params.positions_by_method or snakemake.params.contigs_by_method) and snakemake.params.methods_steps:
    manhattan_parameters = f"""# the run this page was written for
scripts = "{Path(snakemake.params.manhattan_template).parent.parent}"
positions_files = {positions_by_method}
by_chrom_files = {by_chrom_by_method}
# the contigs assembled from the outliers, empty when MANHATTAN_CONTIGS is false
contigs_files = {contigs_by_method}
contigs_by_chrom_files = {contigs_by_chrom_by_method}
# sequences of the reference to draw (PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES); empty: iKISS chooses
plot_chromosomes = {list(snakemake.params.plot_chromosomes)}
# how many sequences iKISS draws at most when plot_chromosomes is empty
max_contigs = {snakemake.params.max_contigs}"""
    fill_template(snakemake.params.manhattan_template, manhattan_parameters,
                  "manhattan_manipulation.qmd")

#########################################################################
##                         SEX DETECTION                               ##
#########################################################################

if "SEX_DETECTION" in snakemake.params.workflow_steps:
    sex_kmers_file = snakemake.input["sex_kmers"]
    contigs_sex_file = snakemake.input["contigs_sex_kmers"]

    sex_summary = samples_summary.get("SEX_DETECTION")
    sex_samples = (samples_note(sex_summary, "The detection",
                                f" ({sex_summary['males']} males, {sex_summary['females']} females)")
                   if sex_summary else "")
    sex_method = folded("How the kmers are classified", f"""
Their presence/absence is read from the kmers table with
[kmersGWAS](references.qmd#ref-voichek_identifying_2020); LFMM tests the column like any other
phenotype, with the same correction over all the kmers.

- **MALE**: present in at least `{snakemake.params.sex_min_freq}` of the males and at most
  `{snakemake.params.sex_max_freq}` of the females
- **FEMALE**: the other way round
- **NONE**: neither

`M1` and `F1` are those frequencies, `nM1` and `nF1` the number of males and females carrying the
kmer. Parameters: `PARAMS/SEX_DETECTION/COLUMN`, `MIN_FREQ`, `MAX_FREQ`.
""")
    texte_sex = f"""\
# Sex detection

The kmers LFMM associates with the column `{snakemake.params.sex_column}` of the phenotype file
(`{snakemake.params.sex_male}` = male, `{snakemake.params.sex_female}` = female), classified by
their frequency in each sex. {sex_samples}
{sex_method}
"""

    code_sex_counts = f"""\
import pandas as pd
from IPython.display import display, Markdown

sex_kmers = pd.read_csv("{sex_kmers_file}", sep='\t')
counts = sex_kmers['class'].value_counts()
if not len(sex_kmers):
    display(Markdown("LFMM found no kmer associated with this column."))
else:
    display(Markdown(f"**{{len(sex_kmers):,}}** kmers associated with the sex: "
                     + ", ".join(f"**{{counts.get(c, 0):,}}** {{c}}" for c in ["MALE", "FEMALE", "NONE"])))
"""

    texte_sex_plot = f"""\
### Frequency in each sex

Every dot is a kmer; the sex specific ones sit in the upper left and lower right corners.
"""

    code_sex_plot = f"""\
import matplotlib.pyplot as plt
import seaborn as sns

# a run can give millions of kmers: a sample of them is enough to see the cloud
plot_data = sex_kmers.sample(n=min(len(sex_kmers), 50000), random_state=42)
figure, axes = plt.subplots(figsize=(6, 4.2))
sns.scatterplot(data=plot_data, x="M1", y="F1", hue="class", s=12, linewidth=0,
                hue_order=["MALE", "FEMALE", "NONE"], palette=["#1f4e79", "#b2182b", "#bbbbbb"],
                ax=axes)
axes.set_xlabel("frequency in the males (M1)")
axes.set_ylabel("frequency in the females (F1)")
axes.set_title(f"{{len(plot_data):,}} of the {{len(sex_kmers):,}} kmers associated with the sex")
plt.tight_layout()
plt.show()
"""

    contigs_method = folded("How the contigs are scored", """
The MALE and the FEMALE kmers are mapped with [bwa](references.qmd#ref-bwa) on the contigs
assembled from the LFMM outliers, and [`samtools coverage`](references.qmd#ref-samtools) counts how
many of each sex every contig carries. `z_male` and `z_female` are the z-scores of those counts
over all the contigs: a contig of a sex specific region stands out on one and not on the other.
""")
    texte_sex_contigs = f"""\
### Contigs carrying the sex kmers

The ten contigs with the highest `z_male`, then the ten with the highest `z_female`.
{contigs_method}
"""

    code_sex_contigs = f"""\
contigs_sex = pd.read_csv("{contigs_sex_file}", sep='\t')
tagged = contigs_sex["tag"].value_counts() if "tag" in contigs_sex.columns else {{}}
print(f"{{len(contigs_sex):,}} contigs, {{tagged.get('MALE', 0):,}} tagged MALE and "
      f"{{tagged.get('FEMALE', 0):,}} tagged FEMALE")
top = pd.concat([contigs_sex.nlargest(10, "z_male"), contigs_sex.nlargest(10, "z_female")])
top.style.format(thousands=" ", precision=3)
"""

    texte_sex_contigs_plot = f"""\
### Kmers of each sex carried by the contigs

Every dot is a contig; a contig of a sex specific region sits on one axis. The tag uses the
thresholds of the kmers.
"""

    code_sex_contigs_plot = f"""\
import matplotlib.pyplot as plt
import seaborn as sns

if not len(contigs_sex):
    print("no contig carries a sex kmer in this run")
else:
    figure, axes = plt.subplots(figsize=(6, 4.2))
    sns.scatterplot(data=contigs_sex, x="n_male_kmers", y="n_female_kmers", hue="tag", s=18,
                    linewidth=0, hue_order=["MALE", "FEMALE", "NONE"],
                    palette=["#1f4e79", "#b2182b", "#bbbbbb"], ax=axes)
    axes.set_xlabel("male kmers carried by the contig")
    axes.set_ylabel("female kmers carried by the contig")
    axes.set_title(f"{{len(contigs_sex):,}} contigs of the LFMM outliers")
    axes.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.show()
"""

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_sex))
    nb['cells'].append(nbf.v4.new_code_cell(code_sex_counts))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_sex_plot))
    nb['cells'].append(nbf.v4.new_code_cell(code_sex_plot))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_sex_contigs))
    nb['cells'].append(nbf.v4.new_code_cell(code_sex_contigs))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_sex_contigs_plot))
    nb['cells'].append(nbf.v4.new_code_cell(code_sex_contigs_plot))

    # the annotation of the tagged contigs exists when INTERSECT and MAPPING_CONTIGS are on
    if "sex_by_feature" in snakemake.input.keys():
        annotation_method = folded("How the contigs are annotated", f"""
Their alignments on the reference with a mapping quality over `{snakemake.params.intersect_mapq}`
(`PARAMS/INTERSECT/FILTER_MAPQ_STATS`) are intersected with the features of the annotation
(`PARAMS/INTERSECT/FEATURE`) using [bedtools](references.qmd#ref-bedtools). A gene annotated on
its transcripts is counted once; `features_hit` counts the transcripts.
""")
        texte_sex_intersect = f"""\
### Annotation of the tagged contigs

The tagged contigs that fall in a `{snakemake.params.intersect_feature}`, and the genes each sex hits.
{annotation_method}
"""

        code_sex_intersect = f"""\
stats = pd.read_csv("{snakemake.input["sex_intersect_stats"]}", sep='\t').fillna("")
display(stats.style.format(thousands=" ", precision=2).hide(axis="index"))

features = pd.read_csv("{snakemake.input["sex_by_feature"]}", sep='\t')
if not len(features):
    print("no tagged contig falls in a feature of the annotation")
else:
    figure, axes = plt.subplots(figsize=(7, 3.6))
    top_features = features.nlargest({snakemake.params.max_genes}, "contigs").iloc[::-1]
    axes.barh(top_features["gene"], top_features["male_contigs"], color="#1f4e79", label="MALE")
    axes.barh(top_features["gene"], top_features["female_contigs"],
              left=top_features["male_contigs"], color="#b2182b", label="FEMALE")
    axes.set_xlabel("contigs of the gene")
    axes.set_title(f"{{len(features):,}} genes hit by the tagged contigs", fontsize=10)
    axes.tick_params(axis='y', labelsize=6)
    axes.spines[["top", "right"]].set_visible(False)
    axes.legend(fontsize=8)
    plt.tight_layout()
    plt.show()
    display(features.head({snakemake.params.max_genes}).style.format(thousands=" ").hide(axis="index"))
"""
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_sex_intersect))
        nb['cells'].append(nbf.v4.new_code_cell(code_sex_intersect))

    sex_ipynb = f"{dir_jupyter}/sex.ipynb"
    with open(sex_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()

    options.append("    - sex.qmd")

#########################################################################
##                         GENOME OFFSET                               ##
#########################################################################

if "GENOME_OFFSET" in snakemake.params.workflow_steps:
    genome_offset_dir = Path(snakemake.params.genome_offset_dir)
    all_models_file = snakemake.input["genome_offset"]
    models = list(snakemake.params.genome_offset_models)

    offset_notes = offset_samples_note(models, genome_offset_dir)
    offset_climate = snakemake.params.genome_offset_climate
    # a scenario may come without past (empty cell of the manifest)
    without_past = [model for model in models if not offset_climate[model].get("past")]
    if not without_past:
        projected = "the past and the future are projected"
    elif len(without_past) == len(models):
        projected = "the future is projected"
    else:
        projected = ("the past and the future are projected (no past for "
                     + ", ".join(f"`{model}`" for model in without_past) + ")")

    def r_path_or_null(path):
        """a path as an R string, or NULL when the scenario has none"""
        return f'"{path}"' if path else "NULL"
    offset_method = folded("How it is computed", f"""
`genetic.offset` of [LEA](references.qmd#ref-lea), which follows a
[quantitative theory of the genomic offset](references.qmd#ref-gain_quantitative_2023), on the
kmers LFMM associated with the phenotype, with K = `{snakemake.params.genome_offset_k}` latent
factors (`PARAMS/GENOME_OFFSET/K`). The climatic space is the PCA of the reference climate, into
which {projected}; the offset goes from the reference to the future.

Climate scenarios: {', '.join(f'`{model}`' for model in models)}.
""")
    texte_offset = f"""\
# Genome offset

How far the local climate of each sample moves from the one its genotype goes with, for
**{len(models)}** climate scenario(s): the higher the offset, the further the change takes the
sample from its current association.
{offset_notes}
{offset_method}
"""

    # a template filled with the paths of the run: this page shows the figures the rule wrote, the
    # template draws them again from the tables, so they can be changed without running iKISS
    offset_parameters = f"""# the results of the run, one directory per climate scenario
offset_dirs <- list({', '.join(f'`{model}` = "{genome_offset_dir / model}"' for model in models)})
all_models_file <- "{all_models_file}"
# the climate files of every scenario (PARAMS/GENOME_OFFSET/CLIMATE_FILE)
climate_files <- list({', '.join(
        f'`{model}` = list(reference = "{files["reference"]}", '
        f'past = {r_path_or_null(files.get("past"))}, '
        f'future = "{files["future"]}")'
        for model, files in offset_climate.items())})
# the kmers the offset is computed on, and where their presence/absence is read
outliers_file <- "{snakemake.params.genome_offset_outliers}"
bed_dir <- "{snakemake.params.bed_dir}"
scripts <- "{Path(snakemake.params.genomeoffset_template).parent.parent}"
# PARAMS/GENOME_OFFSET, to compute the offset again with other settings
offset_k <- {snakemake.params.genome_offset_k}
pca_variance <- {snakemake.params.genome_offset_pca_variance}
exclude_vars <- "{snakemake.params.genome_offset_exclude}"
work_dir <- "{manipulation_dir}\""""
    offset_template = fill_template(snakemake.params.genomeoffset_template, offset_parameters,
                                    "genomeoffset_manipulation.qmd")

    code_offset_table = f"""\
import pandas as pd

from IPython.display import display, Markdown

offsets = pd.read_csv("{all_models_file}", sep='\t')
# the samples with the highest mean offset, folded: the plot below shows them
shown = offsets.head(20)
rows = ["| " + " | ".join(value if isinstance(value, str) else f"{{value:.3f}}" for value in row) + " |"
        for row in shown.itertuples(index=False)]
display(Markdown("\\n".join(['::: {{.callout-note collapse="true"}}',
                               f"## The {{len(shown)}} samples with the highest mean offset", "",
                               "| " + " | ".join(shown.columns) + " |",
                               "|" + "---|" * len(shown.columns)] + rows + [":::"])))
"""

    texte_offset_models = f"""\
### The climate scenarios compared

The samples with the highest mean offset: one high in every scenario is a robust result.
"""

    code_offset_models = f"""\
import matplotlib.pyplot as plt

models = {models}
# the samples with the highest mean offset first, at most 30 of them to stay readable
top = offsets.head(30).set_index("accession")
axes = top[models].plot.bar(figsize=(11, 3.6), width=0.8)
axes.set_xlabel("")
axes.set_ylabel("genomic offset")
axes.set_title("genomic offset of each sample, by climate scenario")
axes.legend(title="climate scenario", fontsize=8)
plt.xticks(rotation=90, fontsize=7)
plt.tight_layout()
plt.show()
"""

    # one folded box per climate scenario: five plots each
    plots_by_model = "".join(folded(f"`{model}`", embed_plots(genome_offset_dir / model))
                             for model in models)

    texte_offset_plots = f"""\
### Plots of each climate scenario

The climate PCA, the projections into it, the offset of every sample and its map. The files are in
`{genome_offset_dir}`.
{plots_by_model}
[`genomeoffset_manipulation.qmd`]({offset_template}) draws them again from the tables, with the
loadings of the climate PCA, and recomputes the offset with another K.
"""

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_offset))
    nb['cells'].append(nbf.v4.new_code_cell(code_offset_table))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_offset_models))
    nb['cells'].append(nbf.v4.new_code_cell(code_offset_models))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_offset_plots))

    offset_ipynb = f"{dir_jupyter}/genome_offset.ipynb"
    with open(offset_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()

    options.append("    - genome_offset.qmd")

#########################################################################
##                        RESOURCES OF THE RUN                         ##
#########################################################################
# snakemake writes a benchmark file for every job, in BENCHMARK/<rule>/: benchmark_stats.py
# turns them into one line per rule, which is what sizing the resources of a profile asks for.
from benchmark_stats import read_benchmarks, summarise, readable, human_duration, human_memory

benchmark_dir = Path(snakemake.params["benchmark_dir"])
summary_file = f"{benchmark_dir}/benchmark_summary.tsv"
jobs_file = f"{benchmark_dir}/benchmark_jobs.tsv"
max_rules = snakemake.params["max_rules"]

benchmark_jobs = read_benchmarks(benchmark_dir)
benchmark_summary = summarise(benchmark_jobs)
benchmark_summary.to_csv(summary_file, index=False, sep='\t')
benchmark_jobs.sort_values("s", ascending=False, ignore_index=True).to_csv(jobs_file, index=False, sep='\t')

if len(benchmark_jobs):
    cpu_time = human_duration(benchmark_summary["cpu_s"].sum())
    greediest = benchmark_jobs.loc[benchmark_jobs["max_rss"].idxmax()] if benchmark_jobs["max_rss"].notna().any() else None
    peak = (f"{human_memory(greediest['max_rss'])}, by `{greediest['rule']}` ({greediest['job']})"
            if greediest is not None else "not measured")
else:
    cpu_time = "0 s"
    peak = "not measured"

# the tables of this page are written out, not computed by a cell: a duration in seconds and a
# memory in MB are exactly what the tsv next to the results is for
longest_jobs = benchmark_jobs.sort_values("s", ascending=False).head(20)
longest_table = pd.DataFrame({
    "rule": longest_jobs["rule"],
    "job": longest_jobs["job"],
    "time": longest_jobs["s"].apply(human_duration),
    "peak memory": longest_jobs["max_rss"].apply(human_memory),
    "cpu time": longest_jobs["cpu_time"].apply(human_duration),
    "mean load": longest_jobs["mean_load"].apply(lambda load: "" if pd.isna(load) else f"{load:.0f}%"),
})

texte_resources = f"""\

# Resources

**{len(benchmark_jobs)}** jobs in {len(benchmark_summary)} rules, **{cpu_time}** of cpu time, a peak
memory of **{peak}**. On a cluster, reserve the **peak** of a rule, not its mean.

## The rules that cost the most

Time on the left, peak memory of a job on the right, `{max_rules}` rules at most.
"""

code_resources_plot = f"""\
import pandas as pd
import matplotlib.pyplot as plt

summary = pd.read_csv("{summary_file}", sep='\\t')

figure, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for column, axis, title, colour in (("total_s", axes[0], "time of the rule (s)", "#4C72B0"),
                                    ("max_rss_mb", axes[1], "peak memory of a job (MB)", "#C44E52")):
    top = summary.dropna(subset=[column]).nlargest({max_rules}, column).sort_values(column)
    if not len(top):
        continue
    axis.barh(top["rule"], top[column], color=colour)
    axis.set_title(title, fontsize=10)
    axis.tick_params(labelsize=7)
    axis.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""

texte_resources_jobs = f"""\
{folded("Time and memory of every rule", markdown_table(readable(benchmark_summary)))}
{folded(f"The {len(longest_table)} longest jobs", markdown_table(longest_table))}
From the benchmark files of `BENCHMARK/<rule>/`; the seconds and MB are in `benchmark_summary.tsv`
and `benchmark_jobs.tsv`, next to them.
"""

nb['cells'].append(nbf.v4.new_markdown_cell(texte_resources))
nb['cells'].append(nbf.v4.new_code_cell(code_resources_plot))
nb['cells'].append(nbf.v4.new_markdown_cell(texte_resources_jobs))

resources_ipynb = f"{dir_jupyter}/resources.ipynb"
with open(resources_ipynb, 'w') as f:
    nbf.write(nb, f)
nb = nbf.v4.new_notebook()

options.append("    - resources.qmd")

######### QUARTO YML #############

# ADAPTING _quarto.yml
options = '\n'.join(options)
#print (options)
with open(quarto_yml, 'r') as q:
    txt = q.read()
txt = txt.replace("    OPTIONS", options)

#writing in _quarto.yml conf to Book
with open (new_quarto_yml, 'w') as out:
    out.write(txt)

######### THE PAGES YOU RUN YOURSELF #############
# one README for REPORT/MANIPULATION, listing the pages this run wrote there
WHAT_THE_PAGES_DO = {
    "jaccard_manipulation.qmd": "the jaccard similarity again, from the bed files: another "
                                "grouping, the kmers a group lacks, the outliers of a method, "
                                "or the samples two by two",
    "snmf_manipulation.qmd": "the sNMF project reloaded: choose K, order and colour the samples, "
                             "and the jaccard similarity of the clusters at every K",
    "genomeoffset_manipulation.qmd": "the genomic offset drawn from the tables, the climate PCA "
                                     "and its loadings, and the offset recomputed with another K",
    "manhattan_manipulation.qmd": "the outlier kmers along the reference, every phenotype and "
                                  "every component this time, on the sequences you choose",
}
written = [page for page in WHAT_THE_PAGES_DO if (manipulation_dir / page).exists()]
if written:
    pages = "\n".join(f"| `{page}` | {WHAT_THE_PAGES_DO[page]} |" for page in written)
    with open(manipulation_dir / "README.md", "w") as out:
        out.write(f"""# The pages you run yourself

iKISS wrote them at the end of the run, with the paths of *your* data already in their first cell.
They are yours: edit them, render them, keep them.

| Page | What it does |
|---|---|
{pages}

```bash
quarto preview jaccard_manipulation.qmd   # edit and see the result as you type
quarto render  jaccard_manipulation.qmd   # one html, cells executed
ikiss run -c <your config> --cores 4 render_manipulation   # all of them at once
```

What a page writes (a figure, a tsv, an html) lands in this directory, never among the sources of
the report, which are in `../BOOK/`.
""")
