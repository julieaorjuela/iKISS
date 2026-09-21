Kmers module
==============

KMERS_GWAS module decompose reads into kmers and create a binary table of presence/absence of kmers. This table can be filter to use only most informative kmers into the populations. PLINK format outfile are obtained in this module.

.. code-block:: yaml

   PARAMS:
      KMERS_MODULE:
         KMER_SIZE : 31
         MAC : 2
         P : 0.2
         MAF : 0.05
         B : 1000000 # nb kmers in each bed file
         SPLIT_LIST_SIZE : 100000
         MIN_LIST_SIZE : 50000
         SAMPLES_FILE: "samples.txt"


+---------------------+------------------------------------------------+----------------+
| Type                | Description                                    | Default Value  |
+=====================+================================================+================+
| KMER_SIZE           | Length of kmers (should be between 15-31)      |        31      |
+---------------------+------------------------------------------------+----------------+
| MAC                 | Minor allele count (min allowed appearance     |   2            |
|                     | of a kmer)                                     |                |
+---------------------+------------------------------------------------+----------------+
| P                   | Minimum percent of appearance in each strand   |     0.2        |
|                     | form                                           |                |
+---------------------+------------------------------------------------+----------------+
| MAF                 | Minimum allele frequency                       |    0.05        |
+---------------------+------------------------------------------------+----------------+
| B                   | Number of kmers in each bed file               |   1000000      |
+---------------------+------------------------------------------------+----------------+
| SPLIT_LIST_SIZE     | Number of kmers by bed file                    |   100000       |
+---------------------+------------------------------------------------+----------------+
| MIN_LIST_SIZE       | Minimal number of kmers allowed in the         |    50000       |
|                     | smaller bed file after splitting               |                |
+---------------------+------------------------------------------------+----------------+


.. note::

    if you active `KMERS_MODULE` and no active `PCADAPT` and `LFMM`, iKISS calculate occurrences of presence and absence of kmers into the populations using the whole of kmers and groups given by user into the SAMPLES_FILE. If `MAPPING` and `INTERSECT` are also activated you can check occurrences found into chosen features (genes). Check the 'go away in global mode' section.

.. note::

    Every sample is counted twice by KMC [canonical kmers, then all of them], and
    ``kmers_add_strand_information`` merges the two into ``1.KMERS_MODULE/<sample>/<sample>_kmers_with_strand``.
    The two KMC databases (``<sample>_kmc3_canon.*`` and ``<sample>_kmc3_all.*``) are removed as
    soon as that file is written: they are read by nothing else, and they are by far the biggest
    files of the step. Only ``<sample>_kmers_with_strand`` is needed afterwards, by
    ``list_kmers_found_in_multiple_samples`` and ``build_kmers_table``.
