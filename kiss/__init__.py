#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
from .run import run_local

CURRENT_PATH = Path(__file__).resolve().parent
logo = CURRENT_PATH.joinpath('logo_kiss.png').as_posix()

__version__ = "1.0.0b1"
__doc__ = """ kiss is a pipeline to identify kmers under selection  """


