SNMF
===========

SNMF computes least-squares estimates of ancestry proportions and ancestral allelic frequencies (Frichot et al., 2014). It could be used to calculate ancestries in the populations.

.. code-block:: yaml

    PARAMS:
        SNMF:
            K_MIN : 2
            K_MAX : 6
            REPETITIONS : 5
            NB_PLOTS : 2
            BEST_K : 4


+----------------------------+-------------------------------------------------------------+
| Parameter                  | Description                                                 |
+============================+=============================================================+
| K_MIN                      | Minimal number of latent factors                            |
+----------------------------+-------------------------------------------------------------+
| K_MAX                      | Maximal number of latent factors                            |
+----------------------------+-------------------------------------------------------------+
| REPETITIONS                | Number of repetitions                                       |
+----------------------------+-------------------------------------------------------------+
| NB_PLOTS                   | Number of kmer segments over which SNMF is calculated. They |
|                            | are drawn with the seed of the workflow, so two runs on the |
|                            | same data use the same ones.                                |
+----------------------------+-------------------------------------------------------------+
| BEST_K                     | Expected best latent factor                                 |
+----------------------------+-------------------------------------------------------------+

For every segment, iKISS writes the snmf project, the cross-entropy plot and the ancestry
proportions in ``6.SNMF``.

.. note::

    To go further than the plots of the report, iKISS writes a quarto template in
    ``REPORT/MANIPULATION/snmf_manipulation.qmd``, with the paths of your run already filled in. It reloads
    the snmf project with ``LEA::load.snmfProject``, so you can choose K and redraw the ancestry
    proportions without computing anything again. It draws every K one under the other, in the
    same sample order and with **the same colour for the same ancestry**: sNMF numbers the
    ancestries of every K in its own order, so the template matches them with the ones of the K
    before (the correlation of their proportions over the samples) and only a new ancestry takes
    a colour nothing uses yet. It also computes the Jaccard similarity of the
    kmers **inside each cluster sNMF finds**, at the K of your choice and at every K of the run:
    a cluster that stays diverse whatever K is a group of its own, one that breaks into
    homogeneous pieces was a mixture. See :doc:`kmer_gwas`.
