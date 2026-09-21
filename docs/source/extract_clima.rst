Preparing a climatic phenotype file
=====================================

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

.. note::

    ``ikiss/notebooks/examples/`` holds a copy of every page iKISS writes in ``REPORT/QMD/`` for
    the datatest: it shows what the report looks like, and what a page you want to adapt contains,
    without having to run the workflow first.
