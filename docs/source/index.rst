.. ikiss documentation master file, created by
   sphinx-quickstart on Fri Aug  2 13:48:06 2024.
   You can adapt this file completely to your liking, but it should at least
   contain the root `toctree` directive.

About iKISS
===============

.. image:: _static/logo_ikiss.png
    :target: https://forge.ird.fr/diade/iKISS

**iKISS Kmer Inference Selection and Structure** is a snakemake reference-Free pipeline for inferring diversity, structuration, selection and genotype-phenotype association.

iKISS uses `KmersGWAS <https://github.com/voichek/kmersGWAS>`_,
`pcadapt <https://cran.r-project.org/web/packages/pcadapt/readme/README.html>`_
and `lfmm <https://bcm-uga.github.io/lfmm/articles/lfmm>`_  to select genomics regions under selection.

Authors
========

.. image:: _static/ird_small.png
    :target: https://www.ird.fr

* `Julie Orjuela <mailto:julie.orjuela@ird.fr>`_ (UMR DIADE - IRD)

* Yves Vigouroux (UMR DIADE - IRD)

License
=======

Licensed under GNU GENERAL PUBLIC LICENSE V3

Intellectual property belongs to `IRD <https://www.ird.fr>`_ and authors.

------
.. toctree::
   :caption: Install
   :name: Install Guide
   :maxdepth: 2

   install.rst

.. toctree::
   :caption: Edit a profile
   :name: Profile
   :maxdepth: 2

   edit_profile.rst

.. toctree::
   :caption: Running a data test
   :name: Running test
   :maxdepth: 2

   run_test.rst


.. toctree::
   :caption: Sections
   :name: Sections
   :maxdepth: 2

   section.rst


.. toctree::
   :caption: KmerGwas
   :name: Kmers GWAS
   :maxdepth: 2

    kmer_gwas.rst

.. toctree::
   :caption: Pcadapt
   :name: pcadapt
   :maxdepth: 2

    pcadapt.rst


.. toctree::
   :caption: Lfmm
   :name: lfmm
   :maxdepth: 2

    lfmm.rst

.. toctree::
   :caption: Snmf
   :name: smnf
   :maxdepth: 2

    snmf.rst

.. toctree::
   :caption: About Us
   :name: Authors and Contributors
   :maxdepth: 2

   authors_contrib.rst
