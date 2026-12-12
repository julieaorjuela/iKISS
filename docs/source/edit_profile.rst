Edit your profile
==========================

Before to running iKISS  you need to configurate local or cluster parameters running command line 'ikiss edit_profile'. Modify threads, ram, node and computer resources.

.. code-block:: bash

   ikiss edit_profile

In this file you can parameter cluster or local resources (RAM, cpu ...)

.. code-block:: bash

    # cluster params
    max-jobs-per-second: 10
    max-status-checks-per-second: 10
    jobs: 200

    # Snakemake params
    executor: dryrun        # slurm,slurm-jobstep,local,dryrun,touch
    software-deployment-method: apptainer
    latency-wait: 300
    printshellcmds: true
    #cores: 8
    keep-going: True
    rerun-incomplete: True
    restart-times: 0
    show-failed-logs: True
    rerun-triggers: ["code","input","mtime","params","software-env"]
    keep-incomplete: False

    # Default resources for all rules
    default-resources:
        #slurm_account: "your_account"   # commented out, see the warning below
        #slurm_extra: ""
        slurm_partition: PARTITION
        mem_per_cpu: 4G
        runtime: 130h

    # the only place that changes how many cores a rule gets
    set-threads:
      kmers_gwas_per_sample: 8
      kmers_to_use: 4
      kmers_table: 4
      extract_kmers_from_bed: 4
      mapping_kmers: 4
      filter_bam: 8
      kmer_position_from_bam: 8
      pcadapt: 8
      merge_method: 2
      outliers_position: 2
      lfmm: 8
      samtools_merge: 8
      index_ref: 8
      index_ref_to_assembly: 8
      get_pca_from_phenotype: 4

      kmers_pca: 1
      diamond_contigs: 8

    # Specific resources for some rules
    set-resources:
      kmers_pca:
        mem_per_cpu: 16G
      merge_method:
        mem_per_cpu: 16G


.. note::

    ``merge_method`` asks for the most memory of any rule: it holds the p-values of the whole
    study at once to correct them genome-wide. **76 GB were measured on 107 million k-mers.** The
    profile ships 32 GB (``16G`` over 2 threads); write ``64G`` past a hundred million k-mers.
    Giving it more cores does not help, the correction is serial.

.. warning::

    Keep **``slurm_account`` and ``cores`` commented out**, as the installed profile does. Both
    fail in a way that does not name them.

    ``slurm_account`` must be *commented out*, not left as an empty string: snakemake evaluates a
    resource value as a python expression, so ``slurm_account: ""`` stops the run before any job
    starts, with ``Failed to evaluate resources value ''`` blamed on whichever rule was looked at
    first. An account is only needed where slurm keeps associations; where it does not, passing
    one is what makes ``sbatch`` refuse the job, and the message ``Unable to guess SLURM account.
    Trying to proceed without`` is not a problem to fix.

    ``cores`` is worse, because it fails silently: ``jobs`` is what limits a run on a cluster,
    while ``cores`` caps snakemake's own scheduler, so a rule asking for more threads than that
    number is never schedulable and the workflow waits without submitting anything. It reads as a
    DAG that never ends.

.. warning::

    **Only** ``set-threads`` changes how many cores a rule gets. Writing ``threads:`` under
    ``set-resources`` creates a resource that nothing reads: the rule silently keeps the number
    declared in the Snakefile, and nothing warns you. The same goes for ``threads: 1`` under
    ``default-resources``.

    ``ikiss run -c <config> --set-threads <rule>=<N>`` overrides the profile for one run, which is
    the quickest way to check what a rule really received: every rule prints its ``threads:`` in
    the message snakemake writes when the job starts.

    Mind the spelling of the resources as well: it is ``mem_per_cpu``, with underscores, as in
    ``default-resources``. A misspelled resource is accepted and ignored.

.. note::

    Do not ask for the memory in two ways at once. iKISS sets ``mem_per_cpu`` in
    ``default-resources``, so a rule that needs more overrides **that same key** in
    ``set-resources``; mixing it with ``mem_mb`` is refused by the slurm executor.

.. note::

    What to write in `set-threads` and `set-resources` is in the run you already made: the
    **Resources** page of the report, and ``BENCHMARK/benchmark_summary.tsv`` next to the results,
    give the time and the peak memory (``max_rss_mb``) of every rule. Reserve the memory of the
    **greediest** job of a rule, not its mean; ``BENCHMARK/benchmark_jobs.tsv`` says which job it
    was. See :doc:`output`.

.. note::

    iKISS copies his provided `config.yaml` file into your home "/home/$USER/.config/ikiss-snake8/config.yaml".


.. warning::

    `latency-wait` is the time snakemake waits for an output file to appear on a shared file
    system before giving up, 300 seconds in the profile iKISS installs. A rule that ends without
    writing one of its outputs makes the workflow wait that long before it fails, so a very large
    value turns a failure into what looks like a hang: a profile written before this default may
    still carry 1296000, that is fifteen days. Raise it only if your scratch is slower than five
    minutes, and lower it (for example `60`) on a local disk.

.. note::

    `rerun-triggers` holds `code`, which is the shell command of the rule, not the content of the
    R or python scripts it calls. Editing a script of `snakemake_scripts` does not relaunch its
    rule by itself: use `snakemake --forcerun <rule>` (passed through `ikiss run`) to recompute
    the results.


Following the jobs on a cluster
-------------------------------

With ``executor: slurm``, every job of a run is submitted with the **same** name, the identifier
of the run (something like ``22971c6a-759a-49ad-a78e-fd905620922``). That is the Snakemake slurm
executor, not iKISS: it filters its own jobs with ``sacct --name <run id>``, and it refuses a
``--job-name`` given in ``slurm_extra``, so the name cannot be changed.

The name of the rule is in the **comment** of the job, as ``rule_<name>_wildcards_<wildcards>``:

.. code-block:: bash

   # what is running, %k is the comment
   squeue --me -o "%.10i %.9P %.11T %.10M %.6D %.40k %R"

   # the same, long form
   squeue --me --Format=JobID:12,State:12,TimeUsed:12,Comment:60

   # one job, running or pending
   scontrol show job 22971 | grep -i comment

   # once it is over
   sacct -j 22971 --format=JobID,State,Elapsed,Comment%60

The rule is also in the path of the slurm log, written next to the working directory:

.. code-block:: bash

   .snakemake/slurm_logs/rule_<rule name>/<wildcards>/<job id>.log   # a rule with wildcards
   .snakemake/slurm_logs/rule_<rule name>/<job id>.log                # a rule without any

   ls .snakemake/slurm_logs/                        # the rules of the run
   find .snakemake/slurm_logs -name "22971*.log"    # the rule of one job id

.. note::

    That log holds what slurm saw of the job. The logs of the tools themselves are the ones iKISS
    writes in ``LOGS/`` of the output directory, one directory per step.

    **A file of** ``LOGS/`` **that is empty means the tool never wrote anything**: the shell creates
    it when the job starts and the tool fills it afterwards, so a job killed by slurm (memory, time
    limit) leaves it empty. The reason is then in the slurm log above, and in ``sacct``:

    .. code-block:: bash

       sacct --starttime today --format=JobID,State,ExitCode,Elapsed,MaxRSS,ReqMem,Comment%50

    ``State`` says ``OUT_OF_MEMORY`` or ``TIMEOUT``, and ``MaxRSS`` next to ``ReqMem`` says by how
    much. A rule with no entry in ``set-resources`` takes the ``default-resources`` of the profile,
    which is 4 GB: that is what to raise, either in the profile or for one run with
    ``ikiss run ... --set-resources <rule>:mem_per_cpu=64G``.
