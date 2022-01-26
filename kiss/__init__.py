#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
from .run import run_cluster, run_local
from .edit_files import edit_tools, create_config, create_cluster_config
from .install import install_cluster, install_local, test_install
from .usefull_function import get_version, get_last_version
from .global_variable import *

# NOTE : __init__.py module was copied and adapt to KisS from the CulebrONT pipeline project https://culebront-pipeline.readthedocs.io/en/latest/

CURRENT_PATH = Path(__file__).resolve().parent
logo = CURRENT_PATH.joinpath('logo_kiss.png').as_posix()

__version__ = "1.0.0b1"
__doc__ = """ KIsS is a pipeline to identify kmers under selection  """

description_tools = f"""
    Welcome to KisS version: {__version__} ! 
    @author: Julie Orjuela (IRD)
    @email: julie.orjuela@ird.fr

    Licencied under CeCill-C (http://www.cecill.info/licences/Licence_CeCILL-C_V1-en.html)
    and GPLv3 Intellectual property belongs to IRD and authors.

"""
#Documentation avail at: {DOCS}
#    {get_last_version(url=GIT_URL, current_version=__version__)}


### TODO
## Faire la documentation (minimal) en readthedocs
## Faire une Singularity def et la builder sif
## Faire une VM pour telecharger les données de test de KisS OK et ajouter l'image sif
## Fnstaller en mode cluster et lancer les test avec les modules
## Fnstaller en mode cluster et lancer les test avec le singularity
## Sur itrop installer en mode local et lancer les test sur un seul node
