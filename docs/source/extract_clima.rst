Preparing the climate files
===========================

Two **pre-run** tools build, from the coordinates of the samples, the climate files iKISS reads:
``extract_clima.qmd`` writes the phenotype file of LFMM, ``extract_clima_offset.qmd`` writes the
climate files and the manifest of GENOME_OFFSET. Both are in ``ikiss/notebooks/`` and read the
coordinates the same way.

A climatic phenotype file for LFMM
----------------------------------

``extract_clima.qmd`` is a **pre-run** tool: it is not part of the workflow. It takes the
coordinates of your samples, extracts the 19 `WorldClim <https://www.worldclim.org/>`_ bioclimatic
variables at those coordinates and writes a phenotype file ready to be used as
**PARAMS/LFMM/PHENOTYPE_FILE**.

The document is in ``ikiss/notebooks/extract_clima.qmd``. Everything is done in R with
`geodata <https://cran.r-project.org/package=geodata>`_ and
`terra <https://rspatial.github.io/terra/>`_, both installed in the iKISS container:

.. code-block:: bash

   apptainer exec apptainer.ikiss_tools.sif quarto render extract_clima.qmd

The parameters are in the first cell of the document:

+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| Parameter                 | Description                                                                                                         |
+===========================+=====================================================================================================================+
| coordinates_file          | Tabulated file with the columns ``accession_id``, ``latitude`` and ``longitude`` (``lat``, ``lon`` and ``long``     |
|                           | are also accepted, whatever the case and the order). Decimal commas are accepted.                                   |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| output_file               | The phenotype file written for iKISS: ``accession_id`` then one column per bioclimatic variable, tab separated.     |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| worldclim_resolution      | Resolution of the WorldClim tiles in minutes of a degree: 10, 5, 2.5 or 0.5.                                        |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| worldclim_dir             | Where the tiles are downloaded; they are reused on the next run.                                                    |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+

The document also shows the correlation between the variables and their distribution, and lists
explicitly the samples it drops: those without usable coordinates, and those falling outside the
WorldClim coverage (in the sea, on a lake), which get no climatic value.

.. note::

    No PCA is done here: iKISS reduces the climatic variables itself when
    **PARAMS/LFMM/PHENOTYPE_PCA_ANALYSIS** is ``true``.

.. warning::

    The sample names of the phenotype file must be exactly the ones of the ``SAMPLES_FILE`` and of
    the fastq files, iKISS stops if they differ. Remove the dropped samples from the samples file
    and from the fastq directory, or give them coordinates.

The climate files of the genome offset
--------------------------------------

``extract_clima_offset.qmd`` writes, in one directory, what **PARAMS/GENOME_OFFSET/CLIMATE_FILE**
asks for (see :doc:`genome_offset`):

* ``reference_worldclim.csv``: the 19 WorldClim bioclimatic variables (1970-2000) at the
  coordinates,
* ``future_{GCM}_ssp{SSP}_{period}.csv``: the same 19 variables from the CMIP6 projections of
  WorldClim, one file per climate scenario (every model crossed with every SSP),
* ``climate.txt``: the manifest, one line per climate scenario named ``{GCM}_ssp{SSP}``.

.. code-block:: bash

   apptainer exec apptainer.ikiss_tools.sif quarto render extract_clima_offset.qmd

The CMIP6 projections of WorldClim are downscaled and corrected against the same 1970-2000
reference, and come with **no past simulation per model**: the ``past`` cell of the manifest is
left empty, and iKISS skips the two plots that compare the past with the other climates.

The parameters are in the first cell of the document:

+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| Parameter                 | Description                                                                                                         |
+===========================+=====================================================================================================================+
| coordinates_file          | The same file as for ``extract_clima.qmd``.                                                                         |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| climate_dir               | Directory written: the climate files and the manifest ``climate.txt``. Its paths are relative,                      |
|                           | so the directory can be moved as a whole.                                                                           |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| worldclim_resolution      | Resolution in minutes of a degree (10, 5, 2.5 or 0.5), the same for the reference and the                           |
|                           | future so both are read on the same grid. Default 2.5.                                                              |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| worldclim_dir             | Where the tiles are downloaded; they are reused on the next run.                                                    |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| cmip6_models              | The climate models (GCM). Default ``MPI-ESM1-2-HR``, ``IPSL-CM6A-LR`` and ``UKESM1-0-LL``, which                    |
|                           | span the climate sensitivity of CMIP6 (low, high, very high).                                                       |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| cmip6_ssps                | The emission scenarios: ``126``, ``245``, ``370`` or ``585``. Default ``245`` and ``585``.                          |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| cmip6_period              | ``2021-2040``, ``2041-2060``, ``2061-2080`` or ``2081-2100``. Default ``2041-2060``.                                |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+

The document also gives the mean change of every variable for every scenario, and draws the annual
mean temperature and the annual precipitation of each sample, reference against future.

.. note::

    A CMIP6 tile is global: 35 MB at 10 minutes, about 16 times more at 2.5 (0.5 GB), so about
    3.5 GB for the six default climate scenarios. They are downloaded once into ``worldclim_dir``.

.. note::

    A sample with no reference climate (sea, lake, outside the coverage) is dropped from the
    reference file, and iKISS reports it as absent from the reference climate. A sample with a
    reference climate but no future one (a coastal cell the CMIP6 tile treats as sea) is kept with
    ``NA``: ``genome_offset.R`` leaves it out of that scenario and lists it in
    ``accessions_removed.tsv``.
