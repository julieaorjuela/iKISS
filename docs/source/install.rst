1. Install dependencies and get iKISS
=============================================

Check dependencies for iKISS : python and apptainer

Install apptainer and python3 in your local machine OR use module load to add apptainer and python3 in your environment if you are working in a cluster :

.. code-block:: bash

   module load system/python/3.12.0
   module load system/apptainer/4.1.0

iKISS is NOW available as a PyPI package (recommended)

.. code-block:: bash

   python3 -m pip install ikiss


OR you can also install iKISS from git repository

.. code-block:: bash

   python3 -m pip install ikiss@git+https://forge.ird.fr/diade/iKISS.git

   #OR

   git clone https://forge.ird.fr/diade/iKISS.git
   cd iKISS
   python3 -m pip install .


1.1 Installing in cluster mode
-------------------------------

Install iKISS in cluster mode using **apptainer** container from ikiss_utilities https://itrop.ird.fr/ikiss_utilities/

.. code-block:: bash

   ikiss install --help
   ikiss install --mode slurm --env apptainer


1.2 Installing in local mode
----------------------------

.. code-block:: bash

   ikiss install --help
   ikiss install --mode local --env apptainer

