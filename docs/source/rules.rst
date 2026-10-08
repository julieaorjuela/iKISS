Rules
------

Here you can quickly find iKISS snakemake rules list :

.. code-block:: bash

   # kmers and plink files
   rule kmers_gwas_per_sample *
   rule kmers_to_use
   rule kmers_table
   checkpoint kmers_table_to_bed
   rule kmers_stats
   rule extract_kmers_from_bed
   checkpoint split_bed

   # methods, one job per kmer segment
   rule pcadapt *
   rule get_pca_from_phenotype
   rule lfmm *
   rule snmf *
   rule merge_method
   rule merge_diversity_method

   # a plain PCA of one segment, independent of the methods
   rule kmers_pca

   # mapping
   rule index_ref
   rule index_ref_to_assembly
   rule mapping_kmers *
   rule filter_bam *
   rule samtools_merge
   rule mapping_kmers_outliers
   rule outliers_position

   # assembly of the outliers
   rule mergetags
   rule mapping_contigs
   rule contigs_position

   # intersect with the annotation, and what is known about every element
   rule extracting_features_from_gff
   rule kmers_bedtools_intersect
   rule kmers_bedtools_intersect_method
   rule contigs_bedtools_intersect
   rule merge_annotations_from_contigs
   rule merge_annotations_from_outlier_kmers
   rule stats_intersect_allkmers

   # global mode (KMERS_MODULE without PCADAPT nor LFMM)
   checkpoint extract_fasta_after_intersect_all_kmers
   rule filter_presence_absence_matrix
   rule aggregate_presence_absence_matrix
   rule merging_annotations_and_binary_matrix

   # sex detection
   rule sex_kmers
   rule sex_contigs
   rule sex_intersect

   # genome offset
   rule genome_offset *
   rule genome_offset_models

   # a function on the contigs
   rule diamond_contigs *

   # report
   rule fastq_stats
   rule report_ikiss
   rule rule_graph
   rule report_about_workflow
   rule ipynb_convert_qmd
   rule build_book

* rules with a `*` can be parallelized.

.. note::

    The workflow graph of your own run is in the report, on the `About Workflow` page.
