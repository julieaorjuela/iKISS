#!/usr/bin/env python3
"""Entry point of the ``ikiss`` command line.

snakecdysis builds the whole command set from ``dico_tool``. One of its commands,
``create_config``, is broken in the version iKISS pins (2.0.1) and is replaced here.
"""
import inspect
import os
import sys
from pathlib import Path
from shutil import copyfile

import click
from snakecdysis import main_wrapper

import ikiss
from ikiss import dico_tool

main = main_wrapper(**dico_tool)

#: the file ``create_config`` hands to the user, which is also snakecdysis' own default
GIT_CONFIGFILE = Path(ikiss.__file__).resolve().parent.joinpath("install_files", "configfile.yaml")


def create_config_is_broken(command):
    """Whether the ``create_config`` snakecdysis registered can run at all.

    Two defects in snakecdysis 2.0.1, one behind the other:

    * the command declares the option ``--configfile`` but names its callback parameter
      ``configyaml``, so click raises ``TypeError: create_config() got an unexpected keyword
      argument 'configfile'`` before anything runs;
    * ``edit_files.__create_config`` then reads ``snake_installer.git_configfiles_path``, while the
      attribute defined by ``SnakEcdysis`` is ``git_configfile_path``, in the singular.

    They are looked for in the installed code and not in a version number, so a snakecdysis that
    fixes them takes its command back by itself and this module has nothing to unlearn.
    """
    try:
        if "configfile" not in inspect.signature(command.callback).parameters:
            return True
        from snakecdysis import edit_files
        return "git_configfiles_path" in inspect.getsource(edit_files)
    except (TypeError, ValueError, OSError, ImportError):
        # introspection failed: leave the command of snakecdysis in place
        return False


@click.command("create_config", short_help="Create configfile.yaml for run", no_args_is_help=True)
@click.option("--configfile", "-c", required=True, show_default=True,
              type=click.Path(exists=False, file_okay=True, dir_okay=False, resolve_path=True),
              help="Path to create configfile.yaml")
def create_config(configfile):
    """Copy the template configuration file and open it in your editor."""
    configfile = Path(configfile)
    if configfile.exists() and not click.confirm(
            f"    {configfile} already exists, overwrite it?", default=False):
        click.secho("    nothing written", fg="yellow")
        return
    configfile.parent.mkdir(parents=True, exist_ok=True)
    copyfile(GIT_CONFIGFILE.as_posix(), configfile.as_posix())
    # same guard as snakecdysis: an editor is only opened when there is a terminal to open it in
    if sys.stdin.isatty() and os.isatty(sys.stdout.fileno()):
        click.edit(require_save=True, extension=".yaml", filename=configfile.as_posix())
    click.secho(f"    Success create config file on path '{configfile}'\n    add to command:", fg="yellow")
    click.secho(f"    ikiss run -c {configfile}\n", fg="bright_blue")


# snakecdysis only registers create_config once iKISS is installed, so it can be absent here
_registered = main.commands.get("create_config")
if _registered is not None and create_config_is_broken(_registered):
    main.add_command(create_config)

if __name__ == '__main__':
    main()
