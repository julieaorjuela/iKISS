PCADAPT
==============

PCADAPT detects kmers involved in biological adaptation and provides outlier detection based on Principal Component Analysis (PCA)

.. code-block:: yaml

   PARAMS:
      PCADAPT:
         K : 2
         CORRECTION: 'FDR'
         ALPHA : 0.05
         NB_PLOTS : 2

+---------------------+------------------------------------------------+----------------+
| Type                | Description                                    | Default Value  |
+=====================+================================================+================+
| K                   | number K of principal components               |        2       |
+---------------------+------------------------------------------------+----------------+
| CORRECTION          | kmers outliers are obtained using a            | FDR            |
|                     | BONFERONNI, BH correction or a FDR model       |                |
+---------------------+------------------------------------------------+----------------+
| ALPHA               | modify the alpha cutoff for outlier detection  |      0.05      |
+---------------------+------------------------------------------------+----------------+
| NB_PLOTS            | number of kmer segments for which iKISS writes |      2         |
|                     | the pcadapt plots                              |                |
+---------------------+------------------------------------------------+----------------+

.. note::

    PCADAPT writes the pvalues of every kmer, segment by segment: the global pvalue of the test
    over the K components, the component the most correlated with the kmer, and the componentwise
    pvalues. The outliers are then selected by the `merge_method` rule with **one** correction of
    the global pvalue over all the kmers of the run (not segment by segment). Results are in
    ``7.MERGED_PCADAPT``.


`Sample file` is a tabulated file contains `accession_id` and `group` columns:

.. code-block:: bash

   accession_id	group
   Clone12	2
   Clone14	2
   Clone16	2
   Clone20	2
   Clone2	1
   Clone4	1
   Clone8	1

+---------------------+------------------------------------------------+----------------+
| Type                | Description                                    | Default Value  |
+=====================+================================================+================+
| accession_id        | contains exactly same name of samples in FASTQ |                |
+---------------------+------------------------------------------------+----------------+
| phenotype_value     | contains sample group                          |                |
|                     | (ex. wild=1, cultivated=2)                     |                |
+---------------------+------------------------------------------------+----------------+

