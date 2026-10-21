PCA
===

**PCA** is the plain look at the data: a principal component analysis of the samples on **one**
segment of kmers, with no test and no selection. It answers "what do these kmers say about my
samples?" before PCADAPT asks "which kmers are outliers?", and it runs on its own — PCADAPT does
not have to be activated.

.. code-block:: yaml

   WORKFLOW:
      PCA : true

   PARAMS:
      PCA:
         K : 4
         TOP_KMERS : 50

+---------------------+------------------------------------------------+----------------+
| Type                | Description                                    | Default Value  |
+=====================+================================================+================+
| K                   | Dimensions kept, at most the number of samples |        4       |
|                     | minus one                                      |                |
+---------------------+------------------------------------------------+----------------+
| TOP_KMERS           | Kmers, and presence patterns, written per      |       50       |
|                     | dimension                                      |                |
+---------------------+------------------------------------------------+----------------+

The segment is the **first of the permutation drawn with the seed of the workflow**, the one
PCADAPT and sNMF also plot: two runs on the same data analyse the same kmers, and the three views
are comparable. The matrix is centred but not scaled — a presence is a presence, whatever the
kmer — and a kmer missing for a sample takes the mean of that kmer.

Results are in ``6.PCA``:

+---------------------------------+------------------------------------------------------------------+
| File                            | Description                                                      |
+=================================+==================================================================+
| kmers_pca_scores.tsv            | the samples on the dimensions, with their group                  |
+---------------------------------+------------------------------------------------------------------+
| kmers_pca_variance.tsv          | the variance of every dimension, and its cumulated share         |
+---------------------------------+------------------------------------------------------------------+
| kmers_pca_contributions.tsv     | the **TOP_KMERS** kmers of each dimension: sequence, loading,    |
|                                 | contribution, and the presence pattern they carry                |
+---------------------------------+------------------------------------------------------------------+
| kmers_pca_patterns.tsv          | the same read by class: one line per presence pattern, with how  |
|                                 | many kmers share it and which samples carry it                   |
+---------------------------------+------------------------------------------------------------------+

.. note::

    With *n* samples a kmer has at most 2\ :sup:`n` ways of being present, so the kmers of a
    segment fall into classes that share one pattern, and **two kmers of the same class weigh
    exactly the same** in the analysis. On the data test, the fifty best kmers of the first
    dimension all carry the same pattern, shared by 11 422 kmers of the segment: the ranking
    inside a class is an arbitrary draw, which is why the loadings of the first kmers of a
    dimension are equal to the last decimal.

    The report shows the list of kmers, not the classes. ``kmers_pca_patterns.tsv`` is where you
    read a dimension by class, and the ``kmers_sharing_the_pattern`` column of
    ``kmers_pca_contributions.tsv`` says, kmer by kmer, how many others are interchangeable
    with it.

The sequence of a contributing kmer is what a mapping, or a blast, starts from: the kmers of
``kmers_pca_contributions.tsv`` can be followed up by hand, outside the workflow.

Looking at the PCA again, interactively
---------------------------------------

The figure of the report is a png of the first two dimensions.
``REPORT/MANIPULATION/pca_manipulation.qmd`` draws the same analysis **interactively**, from the
three tsv above: the
name of the sample under the cursor, any two dimensions you choose, every plane at once, the
variance with its cumulated share, and the loadings by rank. Its last cell runs ``kmers_pca.R``
again -- another segment of ``5.RANGES``, or more dimensions -- and writes its own three tsv next
to the page, leaving the ones of the run untouched.

.. code-block:: bash

   ikiss run -c <your config> --cores 4 render_manipulation   # renders every page
   quarto preview REPORT/MANIPULATION/pca_manipulation.qmd    # or edit it as you type

The interactive figures need nothing installed: the javascript is written next to the page and
they work with no network. See :doc:`output`.
