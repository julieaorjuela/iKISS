#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from pathlib import Path
from setuptools import setup, find_packages

NAME = "ikiss"
URL = "https://forge.ird.fr/diade/iKISS.git"
CURRENT_PATH = Path(__file__).resolve().parent
VERSION = CURRENT_PATH.joinpath(f"{NAME}","VERSION").open('r').readline().strip()

# pypi short documentation of the project
__doc__ = """ iKISS is a snakemake pipeline to detect significant kmers under selection """

def main():
    setup(
        # Project information
        name=NAME,
        version=VERSION,
        url=URL,
        project_urls={
            "Bug Tracker": f"{URL}/issues",
            "Documentation": f"https://{NAME}.readthedocs.io/en/latest/",
            "Source Code": URL
        },
        download_url=f"{URL}/archive/{VERSION}.tar.gz",
        author="""
        Julie Orjuela (DIADE - IRD)
        """,
        author_email="julie.orjuela@ird.fr",
        #description=ikiss.__doc__,
        long_description=CURRENT_PATH.joinpath('README.rst').open("r", encoding='utf-8').read(),
        long_description_content_type='text/x-rst',
        license='MIT',

        # docs compilation utils
        command_options={
            'build_sphinx': {
                'project': ('setup.py', NAME),
                'version': ('setup.py', VERSION),
                'release': ('setup.py', VERSION),
                'source_dir': ('setup.py', CURRENT_PATH.joinpath("docs","source").as_posix()),
                'build_dir': ('setup.py', CURRENT_PATH.joinpath("docs","build").as_posix()),
            }},

        # Package information
        packages=find_packages(),
        package_data={
            '': ['*'],
        },
        include_package_data=True,
        python_requires=">=3.6",
        install_requires=[
            'PyYAML',
            'pandas',
            'matplotlib',
            'tabulate',
            'ipython',
            'biopython',
            'numpy',
            'argparse',
            'snakemake',
            'tqdm',
            'click>=8.0.3',
            'cookiecutter',
            'snakecdysis'
        ],
        extras_require={
            'docs': ['sphinx_copybutton',
                     'sphinx_rtd_theme',
                     'sphinx_click'],
        },
        entry_points={
            "ikiss": ["ikiss = __init__"],
             'console_scripts': [f'ikiss = ikiss.main:main']},


        # Pypi information
        platforms=['unix', 'linux'],
        keywords=[
            'snakemake',
            'kmers',
            'populations genomics'
        ],
        classifiers=[
            "License :: OSI Approved :: MIT",
            'Development Status :: 5 - Production/Stable',
            'Intended Audience :: Developers',
            'Intended Audience :: End Users/Desktop',
            'Operating System :: POSIX :: Linux',
            "Programming Language :: Python :: 3.6",
            "Programming Language :: Python :: 3.7",
            "Programming Language :: Python :: 3.8",
            "Programming Language :: Python :: 3.9",
            'Natural Language :: English',
        ],
        options={
            'bdist_wheel': {'universal': True} # plusieurs os
        },
        zip_safe=True,  # Don't install the lib as an .egg zipfile
    )


if __name__ == '__main__':
    main()
