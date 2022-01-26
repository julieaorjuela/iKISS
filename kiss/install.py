import click
from click import Abort
from pathlib import Path
from shutil import rmtree, copyfile, unpack_archive
import kiss
import os
import re
from cookiecutter.main import cookiecutter
from kiss.global_variable import *
from kiss.usefull_function import command_required_option_from_option, multiprocessing_download, get_install_mode

# NOTE : install.py module was copied and adapt to KisS from the CulebrONT pipeline project https://culebront-pipeline.readthedocs.io/en/latest/


required_options = {
    True: 'modules_dir',
    False: 'scheduler'
}

def create_bash_completion():
    bashrc_file = Path("~/.bashrc").expanduser().as_posix()
    import subprocess
    output = subprocess.run(
        ["bash", "-c", "echo ${BASH_VERSION}"], stdout=subprocess.PIPE
    )
    match = re.search(r"^(\d+)\.(\d+)\.\d+", output.stdout.decode())
    if match is not None:
        major, minor = match.groups()
    if major < "4" or (major == "4" and minor < "4"):
        raise RuntimeError("Shell completion is not supported for Bash versions older than 4.4.")
    else:
        if not Path(f"{KISS_PATH}/kiss-complete.sh").exists():
            build_completion = f"_KISS_COMPLETE=bash_source kiss > {KISS_PATH}/kiss-complete.sh"
            os.system(build_completion)
        with open(bashrc_file, "r") as bash_file_read:
            if not [True for line in bash_file_read if "kiss" in line]:
                with open(bashrc_file, "a") as bash_file_open:
                    append_bashrc = f"\n#Add autocompletion for KIsS\n. {KISS_PATH}/kiss-complete.sh"
                    bash_file_open.write(append_bashrc)
                    click.secho(f"\n    INSTALL autocompletion for KIsS on {bashrc_file} with command {append_bashrc}\nUpdate with commande:\nsource ~/.bashrc",
                                fg="yellow")
            else:
                click.secho(f"\n    Warning autocompletion for KIsS already found on {bashrc_file} please check path",
                            fg="yellow")

##############################################################################
#                                   CLUSTER MODE
##############################################################################
@click.command("install_cluster", short_help='Install KIsS on HPC cluster', context_settings=dict(max_content_width=800),
               cls=command_required_option_from_option('create_envmodule', required_options), no_args_is_help=True)
@click.option('--scheduler', '-s', default="slurm", type=click.Choice(['slurm'], case_sensitive=False),
              prompt='Choose your HPC scheduler', show_default=True, help='Type the HPC scheduler')
@click.option('--env', '-e', default="modules", type=click.Choice(['modules', 'singularity'], case_sensitive=False),
              prompt='Choose mode for tools dependencies', show_default=True, help='Mode for tools dependencies ')
#@click.option('--bash_completion/--no-bash_completion', is_flag=True, required=False, default=True, show_default=True,
#              help='Allow bash completion of kiss commands on the bashrc file')
#@click.option('--create_envmodule/--no-create_enmodules', is_flag=True, required=False, default=False, show_default=True,
#              help='Create a env module file allowing load kiss in a cluster')
#@click.option('--modules_dir', '-m', default=None,
#              type=click.Path(exists=False, dir_okay=True, file_okay=False, readable=True, resolve_path=True),
#              required=False, show_default=True, help='Directory used to save the module created by --create_envmodule parameter', is_eager=True)

def install_cluster(scheduler, env, bash_completion, create_envmodule, modules_dir):
    """Run installation for HPC cluster"""
    # add file for installation mode:
    mode_file = KISS_MODE
    # rm previous install (ie @julie cluster then local)
    rmtree(Path("~/.config/kiss/").expanduser().as_posix())
    # build default profile path
    default_profile = KISS_PROFILE
    def fail():
        rmtree(default_profile, ignore_errors=True)
        mode_file.unlink(missing_ok=True)
        click.secho(f"\n    INSTALL FAIL remove previous install {default_profile} ", fg="red")
        exit()

    # test if install already run
    try:
        if default_profile.exists() and click.confirm(click.style(f'Profile "{default_profile}" exist do you want to remove and continue?', fg="red"), default=False, abort=True):
            rmtree(default_profile, ignore_errors=True)
        default_profile.mkdir(exist_ok=True)

        default_cluster = KISS_PATH.joinpath("install_files",f"cluster_config_{scheduler.upper()}.yaml")
        copyfile(default_cluster, default_profile.joinpath("cluster_config.yaml"))

        # Download cookiecutter of scheduler
        click.secho(f"You choose '{scheduler}' as scheduler. Download cookiecutter:\nhttps://github.com/Snakemake-Profiles/{scheduler.lower()}.git", fg="yellow")
        cookiecutter(f'https://github.com/Snakemake-Profiles/{scheduler.lower()}.git',
                     checkout=None,
                     no_input=True,
                     extra_context={"profile_name": f'KIsS',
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
                extra_slurm = f"use-envmodules: {'true' if env == 'modules' else 'false' }\nuse-singularity: {'true' if env == 'singularity' else 'false' }\nrerun-incomplete: true\nprintshellcmds: true"
                with open(f"{default_profile}/config.yaml", "a") as config_file:
                    config_file.write(extra_slurm)

            # Edit cluster_config.yaml, config.yaml and tools_path.yaml
            if click.confirm(click.style(f'Now Edit file cluster_config.yaml according to your HPC:\nMore info on on {DOCS} \n(enter to continue)', fg="blue"), default=True, abort=True, show_default=True):
                click.edit(require_save=False, extension='.yaml', filename=f"{default_profile}/cluster_config.yaml")

            if click.confirm(click.style(f'Now Edit file config.yaml according to your HPC:\nMore info on {DOCS}\n(enter to continue)', fg="blue"), default=True, abort=True, show_default=True):
                click.edit(require_save=False, extension='.yaml', filename=f"{default_profile}/config.yaml")

            if click.confirm(click.style(f'Now Edit file tools_path.yaml according to your HPC:\nMore info on {DOCS}\n(enter to continue)', fg="blue"), default=True, abort=True, show_default=True):
                click.edit(require_save=False, extension='.yaml', filename=f"{KISS_TOOLS_PATH}")
            click.secho(f"\n    Profile is success install on {default_profile}", fg="yellow")
        except Abort:
            fail()
    except Abort:
        click.secho(f"\n    Profile is already created, skipping {default_profile}", fg="yellow")
    except Exception as e:
        print(e)
        fail()
    # if env == 'singularity'
    if env == 'singularity':
        results = multiprocessing_download(SINGULARITY_URL_FILES)
        for r in results:
            click.secho(r, fg="blue")
    # if envmodule activation
    try:
        if create_envmodule:
            create_envmodules(modules_dir)
        # export to add bash completion
        if bash_completion:
            create_bash_completion()
        click.secho(f"\n    Congratulations, you have successfully installed KIsS !!!\n\n", fg="green", bold=True)
        mode_file.open("w").write("cluster")
    except Exception as e:
        click.secho(f"\n    ERROR : an error was detected, please check {e}",  fg="red")
        fail()

##############################################################################
#                                   LOCAL MODE
##############################################################################
@click.command("install_local", short_help='Install kiss on local computer', context_settings=dict(max_content_width=800), no_args_is_help=False)
#@click.option('--bash_completion/--no-bash_completion', is_flag=True, required=False, default=True, show_default=True,
#              help='Allow bash completion of kiss commands on the bashrc file')
def install_local(bash_completion):
    """
    \b
    Run installation for local computer with download the singularity images.
    """
    # add file for installation mode:
    mode_file = KISS_MODE
    # rm previous install (ie @julie cluster then local)
    rmtree(Path("~/.config/kiss/").expanduser().as_posix())
    # add path to download
    KISS_PATH.joinpath("containers").mkdir(exist_ok=True, parents=True)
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
        # export to add bash completion
        if bash_completion:
           create_bash_completion()
        click.secho(f"\n    Congratulations, you have successfully installed KIsS !!!\n\n", fg="green", bold=True)
        mode_file.open("w").write("local")
    except Exception as e:
        mode_file.unlink(missing_ok=True)
        click.secho(f"\n    ERROR : an error was detected, please check {e}", fg="red")
        exit()


@click.command("test_install", short_help='test kiss with data_test after install (local or cluster)', context_settings=dict(max_content_width=800), no_args_is_help=False)
@click.option('--data_dir', '-d', default=None,
              type=click.Path(exists=False, file_okay=False, dir_okay=True, readable=True, resolve_path=True),
              required=True, show_default=False, help='Path to download datatest and create config.yaml to run test')
def test_install(data_dir):
    # create dir test and configure config.yaml
    data_dir = Path(data_dir)
    data_config_path = data_dir.joinpath("data_test_config.yaml")
    data_dir.mkdir(parents=True, exist_ok=True)
    txt =  KISS_CONFIG_PATH.open("r").read().replace("./DATATEST",f"{data_dir}/DATATEST").replace("./kiss_OUTPUT/",f"{data_dir}/kiss_OUTPUT/")
    data_config_path.open("w").write(txt)

    # download data
    download_zip = data_dir.joinpath("DATATEST.zip")
    results = multiprocessing_download([("https://itrop.ird.fr/kiss_utilities/DATATEST.zip", download_zip.as_posix())], threads=1)
    for r in results:
        click.secho(r, fg="blue")
    unpack_archive(download_zip, data_dir)
    download_zip.unlink()

    # build commande line
    mode = get_install_mode()
    cmd = f"\n    kiss {'run_cluster' if mode == 'cluster' else 'run_local --threads 1'} --config {data_config_path}\n\n"
    click.secho(cmd, fg='bright_blue')