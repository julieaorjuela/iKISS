#!/usr/bin/env python3
import click
from click import Abort
from pathlib import Path
from shutil import rmtree, copyfile, unpack_archive
import subprocess
import ikiss
import os
import re
from cookiecutter.main import cookiecutter
from ikiss.global_variable import *
from ikiss.usefull_function import command_required_option_from_option, check_privileges, multiprocessing_download, get_install_mode

# NOTE : main.py module was copied and adapt to KisS from the CulebrONT pipeline project https://culebront-pipeline.readthedocs.io/en/latest/


#allowing help without -h
@click.group(help=click.secho(ikiss.description_tools, fg='green', nl=False), context_settings={'help_option_names': ('-h', '--help'),"max_content_width":800},
             invoke_without_command=True, no_args_is_help=True)
#allowing restore installation if root
@click.option('--restore', '-r', is_flag=True, required=False, default=False, show_default=True, help='Restore installation mode (need root or sudo)')
@click.version_option(ikiss.__version__, '--version', '-v')
@click.pass_context
def main(ctx, restore):
    if ctx.invoked_subcommand is None and restore and check_privileges():
        if IKISS_MODE.exists():
            IKISS_MODE.unlink(missing_ok=False)
    pass


# Hack for build docs with unspecified install
args = str(sys.argv)
if "sphinx" in args:
    main.add_command(ikiss.run_cluster)
    main.add_command(ikiss.create_cluster_config)
    main.add_command(ikiss.create_config)
    main.add_command(ikiss.edit_tools)
    main.add_command(ikiss.run_local)
    main.add_command(ikiss.install_cluster)
    main.add_command(ikiss.install_local)
    main.add_command(ikiss.test_install)
else:
    mode = get_install_mode()
    if mode == "cluster":
        main.add_command(ikiss.test_install)
        main.add_command(ikiss.run_cluster)
        main.add_command(ikiss.create_cluster_config)
        main.add_command(ikiss.create_config)
        main.add_command(ikiss.edit_tools)
    elif mode == "local":
        main.add_command(ikiss.test_install)
        main.add_command(ikiss.run_local)
        main.add_command(ikiss.create_config)
    else:
        main.add_command(ikiss.install_cluster)
        main.add_command(ikiss.install_local)


if __name__ == '__main__':
    main()
