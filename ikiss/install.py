import click
from click import Abort
from pathlib import Path
from shutil import rmtree, copyfile, unpack_archive
import ikiss
import os
import re
import subprocess
from cookiecutter.main import cookiecutter
from ikiss.global_variable import *
from ikiss.usefull_function import command_required_option_from_option, multiprocessing_download, get_install_mode

# NOTE : install.py module was copied and adapt to KisS from the CulebrONT pipeline project https://culebront-pipeline.readthedocs.io/en/latest/

required_options = {
    True: 'modules_dir',
    False: 'scheduler'
}


def create_envmodules(modules_dir):
    from ikiss import MODULE_FILE
    modules_dir = Path(modules_dir)
    modules_dir.mkdir(parents=True, exist_ok=True)
    modules_dir.joinpath(f"{ikiss.__version__}").open("w").write(MODULE_FILE)
    click.edit(require_save=False, extension='', filename=modules_dir.joinpath(f"{ikiss.__version__}").as_posix())
    click.secho(f"\n    Success install module file for version {ikiss.__version__} on path '{modules_dir}'", fg="yellow")

def clean_home():
    if Path("~/.config/ikiss/").expanduser().exists():
        rmtree(Path("~/.config/ikiss/").expanduser().as_posix())

def check_and_download_singularity():
    # check if already download if true pop from list
    SINGULARITY_URL_FILES_DOWNLOAD = []
    for imgs_list in SINGULARITY_URL_FILES:
        url, path_install = imgs_list
        if not Path(path_install).exists():
            SINGULARITY_URL_FILES_DOWNLOAD.append(imgs_list)
        else:
            click.secho(f"    File: {path_install} already download, done.", fg="yellow", nl=True)
    results = multiprocessing_download(SINGULARITY_URL_FILES_DOWNLOAD)
    for r in results:
        click.secho(r, fg="blue")
    click.secho(f"\n    WARNNING please check if binding is active on your singularity configuration, see https://sylabs.io/guides/3.0/user-guide/bind_paths_and_mounts.html", fg = "bright_red")




##############################################################################
#                                   CLUSTER MODE
##############################################################################


@click.command("install_cluster", short_help='Install iKISS on HPC cluster', context_settings=dict(max_content_width=800),
               cls=command_required_option_from_option('create_envmodule', required_options), no_args_is_help=True)
@click.option('--scheduler', '-s', default="slurm", type=click.Choice(['slurm'], case_sensitive=False),
              prompt='Choose your HPC scheduler', show_default=True, help='Type the HPC scheduler')
@click.option('--env', '-e', default="modules", type=click.Choice(['modules', 'singularity'], case_sensitive=False),
              prompt='Choose mode for tools dependencies', show_default=True, help='Mode for tools dependencies ')
@click.option('--create_envmodule/--no-create_enmodules', is_flag=True, required=False, default=False, show_default=True,
              help='Create a env module file allowing load iKISS in a cluster')
@click.option('--modules_dir', '-m', default=None,
              type=click.Path(exists=False, dir_okay=True, file_okay=False, readable=True, resolve_path=True),
              required=False, show_default=True, help='Directory used to save the module created by --create_envmodule parameter', is_eager=True)
def install_cluster(scheduler, env, create_envmodule, modules_dir):
    """Run installation for HPC cluster"""
    # add file for installation mode:
    mode_file = IKISS_MODE
    # rm previous install (ie @julie cluster then local)
    clean_home()
    # build default profile path
    default_profile = IKISS_PROFILE
    def fail():
        rmtree(default_profile, ignore_errors=True)
        mode_file.unlink(missing_ok=True)
        click.secho(f"\n    INSTALL FAIL remove already install files: {default_profile} ", fg="red", err=True)
        exit()

    # test if install already run
    try:
        if default_profile.exists() and click.confirm(click.style(f'    Profile "{default_profile}" exists do you want to remove and continue?\n\n', fg="red"), default=False, abort=True):
            rmtree(default_profile, ignore_errors=True)
        default_profile.mkdir(exist_ok=True)

        default_cluster = IKISS_PATH.joinpath("install_files",f"cluster_config_{scheduler.upper()}.yaml").open("r").read()
        command = r"""sinfo -s | grep "*" | cut -d"*" -f1 """
        default_partition = subprocess.check_output(command, shell=True).decode("utf8").strip()
        if not default_partition:
            click.secho("    Error: Slurm was not found on your system !!", fg="red", err=True)
            exit()
        default_profile.joinpath("cluster_config.yaml").open("w").write(default_cluster.replace("PARTITION", default_partition))

        # Download cookiecutter of scheduler
        click.secho(f"    You choose '{scheduler}' as scheduler. Download cookiecutter:\n    https://github.com/Snakemake-Profiles/{scheduler.lower()}.git", fg="yellow")
        cookiecutter(f'https://github.com/Snakemake-Profiles/{scheduler.lower()}.git',
                     checkout=None,
                     no_input=True,
                     extra_context={"profile_name": f'',
                                    "sbatch_defaults": "--export=ALL",
                                    "cluster_config": f"{default_profile}/cluster_config.yaml",
                                    "advanced_argument_conversion": 1,
                                    "cluster_name": ""
                                    },
                     replay=False, overwrite_if_exists=True,
                     output_dir=f'{default_profile}', config_file=None,
                     default_config=False, password=None, directory=None, skip_if_file_exists=True)

        try:
            # default slurm cookiecutter not contain all snakemake variables
            if scheduler == "slurm":
                default_slurm = 'restart-times: 0\njobscript: "slurm-jobscript.sh"\ncluster: "slurm-submit.py"\ncluster-status: "slurm-status.py"\nmax-jobs-per-second: 1\nmax-status-checks-per-second: 10\nlocal-cores: 1\njobs: 200\nlatency-wait: 60000000\n'
                extra_slurm = f"use-envmodules: {'true' if env == 'modules' else 'false' }\nuse-singularity: {'true' if env == 'singularity' else 'false' }\nrerun-incomplete: true\nprintshellcmds: true"
                with open(f"{default_profile}/config.yaml", "w") as config_file:
                    config_file.write(f"{default_slurm}{extra_slurm}")
                with open(f"{default_profile}/slurm-submit.py", "r") as slurm_submit_script:
                    search_text = '"nodes": ("nodes", "nnodes"),'
                    replace_text = '"nodes": ("nodes", "nnodes"),\n    "nodelist" : ("w", "nodelist"),'
                    data = slurm_submit_script.read()
                    #print (search_text,"\n---------\n", replace_text)
                    data = data.replace(search_text, replace_text)
                with open(f"{default_profile}/slurm-submit.py", "w") as slurm_submit_script:
                    slurm_submit_script.write(data)

            click.secho(f"\n    Profile is success install on {default_profile}", fg="yellow")
        except Abort:
            fail()
    except Abort:
        click.secho(f"\n    Profile is already created, skipping {default_profile}", fg="yellow")
    except Exception as e:
        print(e)
        fail()
    try:
        # if singularity activation
        if env == 'singularity':
            # check if already download
            check_and_download_singularity()
        # if envmodule activation
        if create_envmodule:
            create_envmodules(modules_dir)
        # export to add bash completion
        #if bash_completion:
        #    create_bash_completion()
        click.secho(f"\n    Congratulations, you have successfully installed iKISS !!!\n\n", fg="green", bold=True)
        mode_file.open("w").write("cluster")
    except Exception as e:
        click.secho(f"\n    ERROR : an error was detected, please check {e}",  fg="red")
        fail()




##############################################################################
#                                   LOCAL MODE
##############################################################################
@click.command("install_local", short_help='Install ikiss on local computer', context_settings=dict(max_content_width=800), no_args_is_help=False)

def install_local():
    """
    \b
    Run installation for local computer with download the singularity images.
    """
    # add file for installation mode:
    mode_file = IKISS_MODE
    # rm previous install (ie @julie cluster then local)
    #rmtree(Path("~/.config/ikiss/").expanduser().as_posix())
    # add path to download
    IKISS_PATH.joinpath("containers").mkdir(exist_ok=True, parents=True)
    # check if already download if true pop from list
    SINGULARITY_URL_FILES_DOWNLOAD = []
    for indice, imgs_list in enumerate(SINGULARITY_URL_FILES):
        url, path_install = imgs_list
        if not Path(path_install).exists():
            SINGULARITY_URL_FILES_DOWNLOAD.append(imgs_list)
        else:
            click.secho(f"\n    File: {path_install} already download, done.", fg="yellow")
    try:
        results = multiprocessing_download(SINGULARITY_URL_FILES_DOWNLOAD)
        for r in results:
            click.secho(r, fg="blue")
        click.secho(f"\n    Congratulations, you have successfully installed iKISS !!!\n\n", fg="green", bold=True)
        mode_file.open("w").write("local")
    except Exception as e:
        mode_file.unlink(missing_ok=True)
        click.secho(f"\n    ERROR : an error was detected, please check {e}", fg="red")
        exit()


@click.command("test_install", short_help='test ikiss with data_test after install (local or cluster)', context_settings=dict(max_content_width=800), no_args_is_help=False)
@click.option('--data_dir', '-d', default=None,
              type=click.Path(exists=False, file_okay=False, dir_okay=True, readable=True, resolve_path=True),
              required=True, show_default=False, help='Path to download datatest and create config.yaml to run test')
def test_install(data_dir):
    # create dir test and configure config.yaml
    data_dir = Path(data_dir)
    data_config_path = data_dir.joinpath("data_test_config.yaml")
    data_dir.mkdir(parents=True, exist_ok=True)
    txt =  IKISS_CONFIG_PATH.open("r").read().replace("./DATADIR",f"{data_dir}/DATATEST/").replace("./ikiss_OUTPUT/",f"{data_dir}/ikiss_OUTPUT/")
    data_config_path.open("w").write(txt)

    # download data
    download_zip = data_dir.joinpath("DATATEST.zip")
    #https://itrop.ird.fr/ikiss_utilities/DATATEST.zip
    results = multiprocessing_download([("https://itrop.ird.fr/ikiss_utilities/DATATEST.zip", download_zip.as_posix())], threads=1)
    for r in results:
        click.secho(r, fg="blue")
    unpack_archive(download_zip, data_dir)
    download_zip.unlink()

    # build commande line
    mode = get_install_mode()
    cmd = f"\n    ikiss {'run_cluster' if mode == 'cluster' else 'run_local --threads 1'} --config {data_config_path}\n\n"
    click.secho(cmd, fg='bright_blue')
