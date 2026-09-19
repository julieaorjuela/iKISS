Running a datatest
====================

Running iKISS using the dataset provided by the tool. Here it will downloaded and decompressed on the TEST directory.

.. code-block:: bash

   ikiss test_install --help
   ikiss test_install -d TEST

Launch suggested command line done by iKISS, in local or cluster:

.. code-block:: bash

   ikiss run --help
   ikiss run -c TEST/data_test_config.yaml --apptainer-args "--bind $HOME"
   # @IFB
   ikiss run -c TEST/data_test_config.yaml --apptainer-args "--bind /shared:/shared"
   #you can also use snakemake parameters as
   ikiss run -c TEST/data_test_config.yaml --rerun-incomplete --nolock --apptainer-args "--bind $HOME"

.. warning::

    In i-Trop cluster, run iKISS using ONLY a node, data has to be in "/scratch" of chosen node. Use `nodelist : nodeX` parameter inside of config.yaml file.


* On your local computer, the number of cores used by iKISS is given by `--cores`.

.. code-block:: bash

   ikiss run -c TEST/data_test_config.yaml --cores 8 --apptainer-args "--bind $HOME"

.. note::

    Whether iKISS runs locally or on a cluster comes from the `executor` of the profile
    (`ikiss edit_profile`), not from the command line.

.. note::

    It is also possible to allocate threads to some rules using the `--set-threads` snakemake
    argument, such as

    .. code-block:: bash

        ikiss run -c TEST/data_test_config.yaml --cores 8 --set-threads kmers_gwas_per_sample=4 mapping_kmers=2 filter_bam=2 pcadapt=2 lfmm=2 extract_kmers_from_bed=2

.. warning::

    Every rule runs inside the container, and the container only sees the directories that are
    bound to it. Bind the directory of your data **and** the one where iKISS is installed, for
    example `--apptainer-args "--bind /data,/home"`, otherwise a rule can fail on a file that does
    exist on the machine.

