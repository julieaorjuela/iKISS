Releasing a new version
=======================

This page is for the maintainers of iKISS. The version of the package is **the git tag**:
``setuptools_scm`` reads it when the package is built, no file of the code declares it. A build
made outside a tag gives a development version (``3.2.0.dev6``), and PyPI **accepts** it: it files
it as a pre-release, where it goes unnoticed until somebody wonders why ``pip install ikiss`` does
not give the version that was just announced. Always read the names in ``dist/`` before uploading.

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

   Open ``TEST/ikiss_OUTPUT/REPORT/ikiss_report.html`` and check the pages of the
   modules you changed.

#. The two refusals left on the phenotype stop the run before the first job. The CI does not
   check them, so run them with ``--dry-run`` on a doctored copy of the phenotype file:

   .. code-block:: bash

      P=TEST/DATATEST/pheno.txt
      # every variable emptied: LFMM has no sample left
      awk -F'\t' 'BEGIN{OFS="\t"} NR>1{for(i=3;i<=NF;i++)$i=""}1' $P > /tmp/lfmm0.txt
      # the sex of every male emptied: the sex detection has no male left
      awk -F'\t' 'BEGIN{OFS="\t"} NR>1 && $2=="1"{$2=""}1' $P > /tmp/sex0.txt
      for case in lfmm0 sex0; do
          sed "s#$PWD/$P#/tmp/$case.txt#" TEST/data_test_config.yaml > /tmp/$case.yaml
          ikiss run -c /tmp/$case.yaml --dry-run 2>&1 | grep "CHECKING ERROR"
      done

   The first must print ``LFMM has nothing left to analyse``, the second ``needs both``.

#. If the container recipe changed, rebuild the image and **upload it before tagging**:

   .. code-block:: bash

      apptainer build apptainer.ikiss_tools.sif ikiss/containers/apptainer.ikiss_tools.def

   The URL in ``ikiss/global_variables.py`` (``https://itrop.ird.fr/ikiss_utilities/``) carries no
   version number: every user of ``ikiss install`` gets the image that is there at that moment.
   The same goes for ``DATATEST.zip`` when the test data changes.

#. In ``codemeta.json``, update ``dateModified``. The ``version`` is stamped by
   ``semantic-release`` when you tag with it (see below); change it by hand if you tag by hand.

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

With semantic-release
^^^^^^^^^^^^^^^^^^^^^

``[tool.semantic_release]`` of ``pyproject.toml`` is configured for this repository:
`python-semantic-release <https://python-semantic-release.readthedocs.io>`_ reads the commits since
the last tag, deduces the number of the version, writes it in ``codemeta.json``, generates
``CHANGELOG.md``, commits, tags, pushes and creates the release on the forge.

.. code-block:: bash

   python3 -m pip install "python-semantic-release>=10"
   export GITLAB_TOKEN=<a forge.ird.fr token with the api scope>

   git checkout master
   semantic-release --noop version        # says what it would do, changes nothing
   semantic-release version               # stamps, commits, tags, pushes, creates the release, builds dist/

``GITLAB_TOKEN`` must be exported in the same shell: without it ``version`` still tags and pushes
but creates no release on the forge (3.4.0). Create it afterwards with
``semantic-release changelog --post-to-release-tag <version>``. ``semantic-release publish`` does
nothing on GitLab (``upload_dists is not supported by Gitlab``): ``dist/`` goes to PyPI only.

The number comes from the messages of the commits, which are read as
`conventional commits <https://www.conventionalcommits.org>`_:

* ``feat: ...`` raises the minor,
* ``fix: ...`` and ``perf: ...`` raise the patch,
* a commit whose body holds ``BREAKING CHANGE: ...`` raises the major,
* ``docs:``, ``chore:``, ``refactor:``, ``test:``, ``ci:``, ``style:`` and ``build:`` change
  nothing by themselves.

.. note::

   ``semantic-release`` only releases from ``master`` or ``main``
   (``[tool.semantic_release.branches.main]``); on any other branch it says
   ``branch 'x' isn't in any release groups`` and stops. Run ``--noop`` first: it prints the
   version it would tag.

By hand
^^^^^^^

.. code-block:: bash

   git checkout master
   git tag 2.2.0
   git push origin master
   git push origin 2.2.0

Then change ``version`` in ``codemeta.json`` yourself, and write ``CHANGELOG.md`` if you keep one.

.. note::

   The GitLab CI runs the install and test stages when a commit message starts with
   ``RUN_INSTALL:`` or ``RUN_TEST:``, when the pipeline is started by hand from the web interface,
   when the commit is part of a merge request, or on a tag matching ``^v.*rc``. A release tag
   (``2.2.0``) does not match that last rule: start the pipeline by hand, or push a candidate tag
   such as ``v2.2.0rc1`` first, to have the test run on the tagged code.

Build and publish on PyPI
-------------------------

PyPI is not part of what ``semantic-release`` publishes: send it with twine.

.. code-block:: bash

   python3 -m pip install -U twine
   ls dist/                       # ikiss-3.3.0.tar.gz, and no .dev in sight
   python3 -m twine check dist/ikiss-3.3.0*
   python3 -m twine upload dist/ikiss-3.3.0*

.. warning::

    Name the version, do not write ``dist/*``. ``semantic-release`` does not empty ``dist/``, so
    it still holds the files of the previous releases: ``twine upload dist/*`` then tries to
    republish a version PyPI already has, which it refuses, and the whole upload fails.

.. note::

    **Read the names in ``dist/`` before uploading.** ``semantic-release`` builds *before* it
    commits and tags, so ``setuptools_scm`` would count the commits since the previous tag and
    write ``3.2.0.dev6``: that is how a development version reached PyPI on 3.1.0 and again on
    3.2.0. The ``build_command`` of ``pyproject.toml`` now pretends the version
    ``semantic-release`` just computed, which it hands over as ``NEW_VERSION``, so the build no
    longer depends on the tag existing yet. The check costs nothing and the trap was expensive.

    Should you ever need to rebuild by hand, do it with the tag checked out, or pass the number
    yourself:

    .. code-block:: bash

       rm -rf dist build *.egg-info
       SETUPTOOLS_SCM_PRETEND_VERSION=3.2.0 python3 -m build .

.. note::

    **The labels of** ``[project.urls]`` **are limited to 32 characters.** The core metadata says
    so and PyPI enforces it at the upload, with a ``400 Bad Request`` naming the label; nothing
    before that point complains, neither the build nor ``twine check``, so a label too long is
    only discovered once the version is tagged and pushed
    (``Documentation (ReadTheDocs mirror)``, 34 characters, on 3.3.0). Check a new label before
    tagging.

A development version uploaded by mistake cannot be replaced: the number is taken for good. Upload
the real one, which is a different version, then **yank** the stray one on PyPI — reversible, and
it hides it from the resolvers — rather than deleting it, which is final and frees nothing.

When you tagged by hand, build from a clean checkout of the tag, so that ``setuptools_scm`` writes
the version of the release and not a development version:

.. code-block:: bash

   git clone --branch 2.2.0 https://forge.ird.fr/diade/iKISS.git /tmp/ikiss-2.2.0
   cd /tmp/ikiss-2.2.0
   python3 -m pip install -U build twine
   python3 -m build

.. warning::

   If ``dist/`` holds a ``.dev`` version, the build did not happen on the tag (or the working copy
   was dirty). Do not upload it: PyPI keeps for ever the version numbers it receives.

After the release
-----------------

#. Install the released package in an empty virtual environment and check the commands that the
   data test of the previous step could not exercise, ``install`` and ``test_install``:

   .. warning::

      **This check is not read-only.** ``ikiss install`` writes the profile to
      ``~/.config/<tool>-snake8/``, which does not depend on the virtual environment: it
      **overwrites** your own ``tools_path.yaml`` and ``config.yaml``, and it appends a line
      sourcing ``ikiss-complete.sh`` to ``~/.bashrc``, pointing inside the throwaway
      environment. Move the directory aside first and put it back afterwards, and remove that
      line from ``~/.bashrc``.

   .. code-block:: bash

      mv ~/.config/ikiss-snake8 ~/.config/ikiss-snake8.bak

      python3 -m venv /tmp/check-ikiss && source /tmp/check-ikiss/bin/activate
      pip install ikiss==2.2.0
      ikiss --version
      ikiss install --mode local --env apptainer   # downloads the 1.9 GB image
      ikiss edit_profile                           # mandatory, see below
      ikiss create_config -c /tmp/check-ikiss/cfg.yaml
      ikiss test_install -d /tmp/check-ikiss/TEST
      ikiss run -c /tmp/check-ikiss/TEST/data_test_config.yaml --dry-run

      deactivate
      rm -rf ~/.config/ikiss-snake8 && mv ~/.config/ikiss-snake8.bak ~/.config/ikiss-snake8

   .. note::

      ``ikiss edit_profile`` is not optional and the order matters. Only ``install`` is
      registered before the install, and only ``edit_profile`` after it: ``run``,
      ``test_install``, ``create_config``, ``edit_tools`` and ``show_tools`` appear once
      ``~/.config/<tool>-snake8/config.yaml`` exists, which ``edit_profile`` creates from the
      ``default_profile/config.yaml`` the install wrote. A ``No such command 'run'`` right after
      an install is that step missing, not a broken install. In a script, give it an editor that
      returns at once (``EDITOR=/bin/true``).

   The full ``ikiss run`` is worth it only when the data test of the previous step did not run on
   the very same commit; otherwise ``--dry-run`` is enough here, since it is the resolution of the
   DAG and the validation of the configuration that the released package has to prove, not the
   workflow again.

#. Complete the release notes on
   `forge.ird.fr <https://forge.ird.fr/diade/iKISS/-/releases>`_: the generated changelog lists the
   commits, add the new modules, the changed parameters of the configuration file, and what a user
   has to change in a configuration file of the previous version. End them with the link to the
   documentation of that version, ``https://ikiss.readthedocs.io/en/<version>/``: Pages only holds
   the last release, and a configuration of this version has to be read with its own doc.

#. Check the build of the documentation on
   `GitLab Pages <https://diade.pages.ird.fr/iKISS/>`_. The ``pages`` job of ``.gitlab-ci.yml`` publishes it at every
   release tag, or by hand from the pipeline page. Then check that
   `ReadTheDocs <https://ikiss.readthedocs.io/en/stable/>`_ built the tag twice: ``stable``, and
   the frozen ``/en/<version>/`` that an automation rule of the project activates for every
   SemVer tag (*Admin → Automation rules*). If the version is missing, activate it by hand in
   *Versions*.

   .. note::

      GitLab Pages is the reference: ``html_baseurl`` in ``conf.py`` makes every page, the
      ReadTheDocs copy included, declare its Pages address as canonical. ReadTheDocs cannot clone
      ``forge.ird.fr`` (``Failed to connect to forge.ird.fr port 443``), so its project builds
      from a read-only GitHub mirror that the forge pushes to (*Settings → Repository →
      Mirroring repositories*, only protected branches, SSH deploy key with write access on
      GitHub), tags included; a GitHub webhook starts the ReadTheDocs builds. If ``stable`` stays
      on the previous release, look at the mirror row on the forge first, then at *Recent
      Deliveries* of the webhook on GitHub. Only ``stable``, ``latest`` and the tags from 3.4.0
      are active: the ``conf.py`` of older tags does not read the version and shows v0.0.0.
