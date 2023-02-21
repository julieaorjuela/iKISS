import click
from shutil import copyfile
from ikiss.global_variable import *
from ikiss.usefull_function import get_install_mode

# NOTE : edit_files.py module was copied and adapt to KisS from the CulebrONT pipeline project https://culebront-pipeline.readthedocs.io/en/latest/

@click.command("edit_tools", short_help='Edit own tools version', no_args_is_help=False)
@click.option('--restore', '-r', is_flag=True, required=False, default=False, show_default=True, help='Restore default tools_config.yaml (from install)')
def edit_tools(restore):
    if restore:
        if IKISS_USER_TOOLS_PATH.exists():
            IKISS_USER_TOOLS_PATH.unlink()
            click.secho(f"\n    Success remove your own tools_path.yaml on path '{IKISS_USER_TOOLS_PATH}'\n    iKISS used '{IKISS_TOOLS_PATH}' at default now !!", fg="yellow")
    else:
        if not IKISS_USER_TOOLS_PATH.exists():
            IKISS_USER_TOOLS_PATH.parent.mkdir(parents=True, exist_ok=True)
            copyfile(IKISS_USER_TOOLS_PATH, IKISS_USER_TOOLS_PATH)
        click.edit(require_save=True, extension='.yaml', filename=IKISS_USER_TOOLS_PATH)
        click.secho(f"\n    Success install your own tools_path.yaml on path '{IKISS_USER_TOOLS_PATH}'\n    iKISS used it at default now !!", fg="yellow")


@click.command("create_config", short_help='create config.yaml for run', no_args_is_help=True)
@click.option('--configyaml', '-c', default=None,
              type=click.Path(exists=False, file_okay=True, dir_okay=False, readable=True, resolve_path=True),
              required=True, show_default=True, help='Path to create config.yaml')
def create_config(configyaml):
    configyaml = Path(configyaml)
    configyaml.parent.mkdir(parents=True, exist_ok=True)
    copyfile(IKISS_CONFIG_PATH.as_posix(), configyaml.as_posix())
    click.edit(require_save=True, extension='.yaml', filename=configyaml)
    mode = get_install_mode()
    #click.secho(f"\n    Success create config file on path '{configyaml}'\n    iKISS can be run now !!", fg="yellow")
    click.secho(f"    iKISS {'run_cluster' if mode == 'cluster' else 'run_local'} --config {configyaml}\n\n", fg="bright_blue")

@click.command("create_cluster_config", short_help='Create cluster_config.yaml', no_args_is_help=False)
#@click.option('--clusterconfig', '-c', default=None,
#               type=click.Path(exists=False, file_okay=True, dir_okay=False, readable=True, resolve_path=True),
#               required=True, show_default=True, help='Path to create cluster_config.yaml')
def create_cluster_config():
    # clusterconfig = Path(clusterconfig)
    IKISS_USER_CLUSTER_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    copyfile(IKISS_CLUSTER_CONFIG.as_posix(), IKISS_USER_CLUSTER_CONFIG.as_posix())
    click.edit(require_save=True, extension='.yaml', filename=IKISS_USER_CLUSTER_CONFIG.as_posix())
    click.secho(f"\n    Success create cluster_config file on path '{IKISS_USER_CLUSTER_CONFIG}'", fg="yellow")
    # click.secho(f"\n    Success create cluster_config file on path '{IKISS_USER_CLUSTER_CONFIG}', add to command:", fg="yellow")
    # click.secho(f"    culebrONT run_cluster --clusterconfig {IKISS_USER_CLUSTER_CONFIG}\n\n", fg="bright_blue")


