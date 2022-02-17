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

__version__ = "1.0.0b2"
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


MODULE_FILE = f"""#%Module1.0
##

## Required internal variables
set     prefix       {KISS_PATH.as_posix().strip()}
set     version      {__version__.strip()}

# check if install directory exist
if {{![file exists $prefix]}} {{
    puts stderr "\t[module-info name] Load Error: $prefix does not exist"
    break
    exit 1
}}

## List conflicting modules here
conflict kiss

## List prerequisite modules here
module load graphviz/2.40.1

set		fullname	KIsS-{__version__.strip()}
set		externalurl	"\n\t{DOCS.strip()}\n"
set		description	"\n\t{__doc__.strip()}

## Required for "module help ..."
proc ModulesHelp {{}} {{
  global description externalurl
  puts stderr "Description - $description"
  puts stderr "More Docs   - $externalurl"
}}

## Required for "module display ..." and SWDB
module-whatis   "loads the [module-info name] environment"

## Software-specific settings exported to user environment

prepend-path PATH $prefix

"""



### TODO
## Faire la documentation (minimal) en readthedocs
## Installer en mode cluster et lancer les test avec les modules
## Installer en mode cluster et lancer les test avec le singularity
## Sur itrop installer en mode local et lancer les test sur un seul node
## check si mapping false in config
