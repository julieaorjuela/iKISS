Releasing a new version
=======================

This page is for the maintainers of iKISS. The version of the package is **the git tag**:
``setuptools_scm`` reads it when the package is built, nothing else declares it. A build made
outside a tag gives a development version (``2.2.0.dev39``), which PyPI does not accept as a
release.

Before the tag
--------------

#. The work is merged in ``master`` and ``git status`` is clean.

   .. warning::

      ``ikiss/install_files/tools_path.yaml`` must **not** carry your own absolute path to the
      container. It is a file everyone gets when they install iKISS: check it before tagging,
      ``git checkout ikiss/install_files/tools_path.yaml`` if it is modified.

#. The data test runs from end to end, on a clean output directory:

   .. code-block:: bash

      ikiss install --mode local --env apptainer
      ikiss test_install -d TEST
      ikiss run -c TEST/data_test_config.yaml --cores 8 --apptainer-args "--bind /data,/home"

   Open ``TEST/ikiss_OUTPUT/REPORT/QMD/ikiss_report/index.html`` and check the pages of the
   modules you changed.

#. If the container recipe changed, rebuild the image and **upload it before tagging**:

   .. code-block:: bash

      apptainer build apptainer.ikiss_tools.sif ikiss/containers/apptainer.ikiss_tools.def

   The URL in ``ikiss/global_variables.py`` (``https://itrop.ird.fr/ikiss_utilities/``) carries no
   version number: every user of ``ikiss install`` gets the image that is there at that moment.
   The same goes for ``DATATEST.zip`` when the test data changes.

#. ``codemeta.json`` is not updated by anything: change ``version``, ``dateModified`` and the
   version in ``downloadUrl`` by hand.

#. The documentation follows the code: the parameters of ``ikiss/install_files/configfile.yaml``
   are described in ``docs/source/``, ``AUTHORS.md`` names the new contributors, and the build is
   clean:

   .. code-block:: bash

      cd docs && make html

The tag
-------

Tags are ``MAJOR.MINOR.PATCH`` with no ``v`` in front of them (that is the ``tag_regex`` of
``[tool.setuptools_scm]`` in ``pyproject.toml``): ``2.1.0``, ``2.2.0``. Raise

* the **major** when a configuration file of the previous version stops working,
* the **minor** when a module or a parameter is added,
* the **patch** for corrections only.

.. code-block:: bash

   git checkout master
   git tag 2.2.0
   git push origin master
   git push origin 2.2.0

.. note::

   The GitLab CI runs the install and test stages when a commit message starts with
   ``RUN_INSTALL:`` or ``RUN_TEST:``, when the pipeline is started by hand from the web interface,
   when the commit is part of a merge request, or on a tag matching ``^v.*rc``. A release tag
   (``2.2.0``) does not match that last rule: start the pipeline by hand, or push a candidate tag
   such as ``v2.2.0rc1`` first, to have the test run on the tagged code.

Build and publish on PyPI
-------------------------

Build from a clean checkout of the tag, so that ``setuptools_scm`` writes the version of the
release and not a development version:

.. code-block:: bash

   git clone --branch 2.2.0 https://forge.ird.fr/diade/iKISS.git /tmp/ikiss-2.2.0
   cd /tmp/ikiss-2.2.0
   python3 -m pip install -U build twine
   python3 -m build
   ls dist/                       # ikiss-2.2.0.tar.gz and ikiss-2.2.0-py3-none-any.whl
   python3 -m twine check dist/*
   python3 -m twine upload dist/*

.. warning::

   If ``dist/`` holds a ``.dev`` version, the build did not happen on the tag (or the working copy
   was dirty). Do not upload it: PyPI keeps for ever the version numbers it receives.

After the release
-----------------

#. Install the released package in an empty virtual environment and run the data test with it:

   .. code-block:: bash

      python3 -m venv /tmp/check-ikiss && source /tmp/check-ikiss/bin/activate
      pip install ikiss==2.2.0
      ikiss --version
      ikiss install --mode local --env apptainer
      ikiss test_install -d TEST
      ikiss run -c TEST/data_test_config.yaml --cores 8

#. Write the release notes on
   `forge.ird.fr <https://forge.ird.fr/diade/iKISS/-/releases>`_ : the new modules, the changed
   parameters of the configuration file, and what a user has to change in a configuration file of
   the previous version.

#. Check the build of the documentation on
   `ReadTheDocs <https://ikiss.readthedocs.io/en/latest/>`_.
