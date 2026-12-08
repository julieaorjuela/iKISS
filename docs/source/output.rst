iKISS Output
------------

This is a overwiew of iKISS output directory:

.. code-block:: bash

   OUTPUT-KISS/
      config_corrected.yaml
      samples_summary.yaml           # on how many samples each module ran, and who it left out
      0.FASTQ_STATS
      └── fastq_stats.txt          # seqkit stats -a: reads, bases, lengths, Q20, Q30, GC
      1.KMERS_MODULE
      ├── Clone12
      │   ├── Clone12_files.txt         # the fastq files of the sample
      │   └── Clone12_kmers_with_strand # its kmers, read by 2.KMERS_TABLE
      ├── Clone14
      ├── Clone16
      ├── Clone2
      ├── Clone20
      ├── Clone4
      └── Clone8
      2.KMERS_TABLE
      ├── kmers_by_sample.tsv               # the kmers every sample counted
      ├── kmers_sharing.tsv                 # how many samples carry each kmer
      ├── kmers_pangenome.tsv               # what more samples would bring
      ├── kmers_jaccard.tsv                 # how alike the samples of a group are
      ├── kmers_jaccard_pairs.tsv           # the distribution behind the boxes
      ├── kmers_sharing_by_group.tsv        # if SHARING_BY_GROUP: the same, per group
      ├── kmers_pangenome_by_group.tsv      # if SHARING_BY_GROUP
      ├── groups/<group>/kmers_to_use.shareness   # if SHARING_BY_GROUP
      ├── kmers_list_paths.txt
      ├── kmers_table.names
      ├── kmers_table.table
      ├── kmers_to_use
      ├── kmers_to_use.no_pass_kmers
      ├── kmers_to_use.shareness
      ├── kmers_to_use.stats.both
      ├── kmers_to_use.stats.only_canonical
      └── kmers_to_use.stats.only_non_canonical
      3.TABLE2BED
      ├── log
      ├── output_file.0.bed
      ├── output_file.0.bim
      ├── output_file.0.fam
      ├── output_file.1.bed
      ├── output_file.1.bim
      ├── output_file.1.fam
      ├── output_file.2.bed
      ├── output_file.2.bim
      ├── output_file.2.fam
      ├── output_file.3.bed
      ├── output_file.3.bim
      ├── output_file.3.fam
      ├── output_file.4.bed
      ├── output_file.4.bim
      └── output_file.4.fam
      4.EXTRACT_FASTA
      ├── output_file.0.fasta.gz
      ├── output_file.1.fasta.gz
      ├── output_file.2.fasta.gz
      ├── output_file.3.fasta.gz
      └── output_file.4.fasta.gz
      5.RANGES
      ├── output_file.0
      ├── output_file.1
      ├── output_file.2
      ├── output_file.3
      └── output_file.4
      6.LFMM
      ├── output_file.0_10_LFMM_outliers.csv
      ├── output_file.0_10_LFMM_pvalues.csv
      ├── output_file.0_10_LFMM_gif.tsv
      ├── output_file.0_10_LFMM.rplot.pdf
      ...
      6.LFMM_PHENO
      ├── PCA_from_phenotype.csv
      ├── PCA_from_phenotype.html
      └── PCA_from_phenotype.ipynb
      6.PCA                                 # if PCA
      ├── kmers_pca_scores.tsv
      ├── kmers_pca_variance.tsv
      ├── kmers_pca_contributions.tsv
      └── kmers_pca_patterns.tsv
      6.PCADAPT
      ├── output_file.0_10_PCADAPT_outliers.csv
      ├── output_file.0_10_PCADAPT_pvalues.csv
      ├── output_file.0_10_PCADAPT.rplot.pdf
      ├── output_file.0_10_PCADAPT_scores.csv
      6.SNMF
      ├── output_file.0_5_SNMF/
      ├── output_file.0_2_SNMF/
         ├── kmer.geno
         ├── kmer.snmf/
            ├── K2
                ├── run1
                ├── run2
                ├── run3
            ├── K3
         ├── kmer.snmf.pdf
         ├── kmer.snmfProject
      ...
      7.MERGED_LFMM
      ├── merged_LFMM_outliers.csv
      ├── merged_LFMM_pvalues.csv
      └── merged_LFMM_gif.tsv
      7.MERGED_PCADAPT
      ├── merged_PCADAPT_outliers.csv
      └── merged_PCADAPT_pvalues.csv
      8.MAPPING_KMERS
      └── output_file.0_vs_reference_sorted.bam.stats
      9.MERGE_BAM
      ├── kmer_position_samtools_merge.bam
      └── kmer_position_samtools_merge.stats
      10.OUTLIERS_LFMM_POSITION
      ├── LFMM_vs_reference_sorted.bam
      ├── LFMM_vs_reference_sorted.bam.bai
      ├── LFMM_vs_reference_sorted.bam.stats
      ├── outliers_by_chrom.tsv
      ├── outliers_with_position.csv
      └── stats.txt
      10.OUTLIERS_PCADAPT_POSITION
      └── ...
      11.ASSEMBLY_OUTLIERS_LFMM
      ├── contigs_by_chrom.tsv              # if MANHATTAN_CONTIGS
      ├── contigs_with_position.tsv         # if MANHATTAN_CONTIGS
      ├── contigs_LFMM_vs_reference.sorted.bam
      ├── contigs_LFMM_vs_reference.sorted.bam.bai
      ├── contigs_LFMM_vs_reference.sorted.bam.idxstats
      ├── contigs_LFMM_vs_reference.sorted.bam.stats
      ├── outliers_LFMM_mergetags.csv
      └── outliers_LFMM_mergetags.fasta
      11.ASSEMBLY_OUTLIERS_PCADAPT
      └── ...
      12.GFF_FEATURES
      └── extracted.gff
      13.CONTIGS_INTERSECT_LFMM
      └── LFMM_contigs_intersect_annotation.bed
      13.CONTIGS_INTERSECT_PCADAPT
      └── PCADAPT_contigs_intersect_annotation.bed
      13.KMERS_INTERSECT
      └── kmers_bedtools_intersect_annotation.bed
      13.KMERS_INTERSECT_LFMM
      └── LFMM_kmers_intersect_annotation.bed
      13.KMERS_INTERSECT_PCADAPT
      └── PCADAPT_kmers_intersect_annotation.bed
      14.ANNOTATION
      ├── ALLKMERS
      │   └── intersect_stats
      │       ├── nb_feature_by_chr.csv
      │       ├── nb_feature_by_gene.csv
      │       └── nb_feature_by_gene_filter.csv
      ├── OUTLIERS_PCADAPT
      ├── OUTLIERS_LFMM                     # one line per outlier kmer, plus the stats
      │                                     # and the sex columns, for LFMM
      │   ├── outliers_annotation_LFMM.tsv
      │   ├── outliers_annotation_LFMM_summary.tsv
      │   └── intersect_stats
      ├── CONTIGS_PCADAPT
      └── CONTIGS_LFMM                      # one line per contig, plus the stats
          ├── contigs_annotation_LFMM.tsv
          ├── contigs_annotation_LFMM_summary.tsv
          └── intersect_stats
      15.KMERS_IN_GENES_MATRIX          # global mode only
      ├── global_presence_absence_matrix.txt
      └── kmers_into_feature.fasta
      16.MATRIX_AND_ANNOTATION          # global mode only
      ├── annotations_and_binary_matrix_info.csv
      ├── occurrences_by_group.csv
      └── occurrences_by_sample.csv
      17.SEX_DETECTION                  # if SEX_DETECTION
      ├── sex_contigs.bed                   # if INTERSECT and MAPPING_CONTIGS
      ├── sex_contigs_by_feature.tsv        # if INTERSECT and MAPPING_CONTIGS
      ├── sex_contigs_intersect_annotation.bed
      ├── sex_intersect_stats.tsv
      ├── contigs_sex_kmers.tsv
      ├── female_kmers.fasta
      ├── female_kmers_vs_contigs.coverage.txt
      ├── female_kmers_vs_contigs.sorted.bam
      ├── male_kmers.fasta
      ├── male_kmers_vs_contigs.coverage.txt
      ├── male_kmers_vs_contigs.sorted.bam
      └── sex_kmers.tsv
      18.GENOME_OFFSET                      # if GENOME_OFFSET
      ├── genome_offset_all_models.tsv
      └── CanESM5_ssp585
          ├── accessions_kept.tsv
          ├── accessions_removed.tsv
          ├── climate_variables.tsv
          ├── genome_offset.tsv
          ├── offset.png
          ├── offset_map.png
          ├── pca_past_vs_future.png        # only when the scenario has a past climate
          ├── pca_reference_vs_future.png
          ├── pca_reference_vs_past.png     # only when the scenario has a past climate
          └── pca_variance.png
      19.CONTIGS_DIAMOND                    # if DIAMOND
      └── LFMM                              # one directory per method
          └── contigs_diamond_LFMM.tsv      # the raw hits; the table is in 14.ANNOTATION
      REF
      ├── reference2.fasta
      ├── reference2.fasta.0123
      ├── reference2.fasta.amb
      ├── reference2.fasta.ann
      ├── reference2.fasta.bwt.2bit.64
      ├── reference2.fasta.pac
      ├── reference.fasta
      ├── reference.fasta.amb
      ├── reference.fasta.ann
      ├── reference.fasta.bwt
      ├── reference.fasta.pac
      └── reference.fasta.sa
      REPORT
      ├── ikiss_report.html              # redirect to BOOK/ikiss_report/index.html
      ├── BOOK                           # the quarto project of the report
      │   ├── *.qmd                      # one page per module
      │   ├── plots/                     # the plots shown in the report
      │   └── ikiss_report/              # the report itself, rendered
      │       └── index.html             # the report
      ├── MANIPULATION                   # the pages you run yourself
      │   ├── README.md                  # what each one does
      │   ├── jaccard_manipulation.qmd   # the jaccard again, another way
      │   ├── pca_manipulation.qmd       # the PCA again, interactive
      │   ├── snmf_manipulation.qmd      # go further with snmf
      │   ├── manhattan_manipulation.qmd # every dimension, any chromosome
      │   └── genomeoffset_manipulation.qmd   # draw the offset plots again
      ├── IPYNB                          # the pages of the report, before quarto
      └── LOGS
      BENCHMARK
      ├── <rule>/                        # one benchmark file per job of that rule
      ├── benchmark_summary.tsv          # time and peak memory of every rule
      └── benchmark_jobs.tsv             # the same, one line per job
      LOGS


.. note::
    What you can remove, and when:

    * the KMC databases of every sample (``*_kmc3_canon.*``, ``*_kmc3_all.*``) are deleted by
      iKISS itself, as soon as ``kmers_add_strand_information`` has written the kmers of the
      sample with their strand: nothing else ever reads them, and they are the biggest files of
      the step. A run made with an older version of iKISS still holds them, they can be deleted
      by hand.
    * ``1.KMERS_MODULE`` (the ``*_kmers_with_strand`` files) once ``2.KMERS_TABLE`` is written.
      Keep it if you intend to build the table again with another **MAC** or **P**: it is what
      ``list_kmers_found_in_multiple_samples`` and ``build_kmers_table`` read.
    * ``2.KMERS_TABLE`` stays for the whole analysis: the presence/absence table is read by
      ``kmers_table_to_bed``, and by ``filter_kmers`` when **SEX_DETECTION** is on. The ``.tsv``
      of the sharing statistics are small, and they are what the report reads: keep them.

.. note::
    The numbered directories are the steps of the workflow, in order; the ones written depend on
    the modules you activated. Intermediate files are not kept: the per-bed alignments of
    ``8.MAPPING_KMERS`` are removed once they are merged, and only their statistics stay.

The report
----------

``REPORT/ikiss_report.html`` is the report of the run: the reads (with their statistics
and a quality control, the bases over Q20 and Q30 and the GC content of every fastq file), the
kmers (with their plots, how they are shared between the samples and how alike each group is),
one page per activated module, the manhattan plots of the outliers (and of the
contigs) mapped on the reference, the resources every rule needed, the workflow graph and the
versions of the tools. In the pages of
PCADAPT, LFMM and SNMF, the plots are grouped in one section per kmer segment, so the menu on the
right says which segment is shown. It is a `quarto <https://quarto.org/>`_ book whose source stays
in ``REPORT/BOOK``, so any page can be edited and rendered again with ``quarto render``: change
the chromosomes of a manhattan plot or the colours of a figure without running the workflow a
second time.

Time and memory of every step
-----------------------------

Snakemake writes a benchmark file for every job it runs, in ``BENCHMARK/<rule>/``: the wall time,
the peak memory (``max_rss``, in MB), the cpu time, the io and the mean load. The **Resources**
page of the report is their summary, one line per rule, and the same table is written next to
them in ``BENCHMARK/benchmark_summary.tsv``, with one line per job in ``BENCHMARK/benchmark_jobs.tsv``.

The page writes the durations out (``1 min 22 s``, ``3 h 12 min``) and gives the share of the
compute every rule takes, so the rules a run really waits for can be read at a glance; the tsv
keeps the seconds and the MB, for a plot or a spreadsheet. The columns to look at are the total
time of a rule (all its jobs added, so a rule with many small jobs shows its real cost) and
``max_rss_mb``, the memory of the **greediest** job of the rule: that is the number to reserve on
a cluster, never the mean. ``ikiss edit_profile`` is where you write it, as ``mem_per_cpu`` under
``set-resources``; the cores of a rule go under ``set-threads``, and nowhere else (see
:doc:`edit_profile`).

The summary can be recomputed at any moment, on a run that is still going or that failed, without
running the workflow again:

.. code-block:: bash

   python ikiss/snakemake_scripts/benchmark_stats.py -b OUTPUT/BENCHMARK \
       -o benchmark_summary.tsv -j benchmark_jobs.tsv

.. note::

    The rules that build the report itself (``report_ikiss``, ``ipynb_convert_qmd``,
    ``build_book``) are the only ones missing from the page: they are still running while it is
    written. A run made before iKISS wrote the benchmark files in a directory named after their
    rule has them all directly in ``BENCHMARK/``; they are not counted. Delete them or run iKISS
    again, and ``benchmark_stats.py`` says how many were left out when you run it yourself.

.. note::

    The pages of ``REPORT/MANIPULATION`` come from the templates
    of ``ikiss/snakemake_scripts/report_template/`` (the ``*_template.qmd`` files): iKISS replaces
    their single ``IKISS_PARAMETERS`` line with the paths of *your* run, the rest is yours to
    edit. ``pca_manipulation.qmd`` and ``snmf_manipulation.qmd`` hold **interactive** figures:
    hover a point of the PCA to read which sample it is, hover a bar of the ancestry barplot to
    read the sample and its proportion, zoom into a cloud, hide a group from the legend. The
    javascript is written next to the page, so they work with no network.
    ``quarto preview <page>.qmd`` renders one as you type, and

    .. code-block:: bash

       ikiss run -c <your config> --cores 4 render_manipulation

    renders them all, cells executed, next to their qmd. Nothing of the report depends on that
    rule, so it is only run when you ask for it by name.