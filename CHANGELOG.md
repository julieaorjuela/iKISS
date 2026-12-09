# CHANGELOG

<!-- version list -->

## v3.5.0 (2026-12-09)

### Bug Fixes

- **genome_offset**: Drop stale past plots, review follow-ups
  ([`57a2b90`](https://forge.ird.fr/diade/iKISS/-/commit/57a2b904a2548d429f3b1677d997b5032de41ab3))

- **report**: Genome offset samples in a folded box, counted from genome_offset.R
  ([`643dbf5`](https://forge.ird.fr/diade/iKISS/-/commit/643dbf53066fde8039bdad76735bf458d239f588))

### Documentation

- GitLab Pages as canonical, ReadTheDocs built from a GitHub mirror
  ([`30fcea1`](https://forge.ird.fr/diade/iKISS/-/commit/30fcea16428990cba881b07e8ea9f6aa0979b3d5))

- **release**: One frozen ReadTheDocs version per release, linked from the notes
  ([`f578510`](https://forge.ird.fr/diade/iKISS/-/commit/f578510339927339e60bf9737e97c0d21790e625))

- **release**: Semantic-release publish does nothing on GitLab
  ([`9d60ee7`](https://forge.ird.fr/diade/iKISS/-/commit/9d60ee7d86e3004da6e37e67c652ef5beafce50f))

### Features

- **genome_offset**: CMIP6 climate files from coordinates, past climate optional
  ([`71f57c8`](https://forge.ird.fr/diade/iKISS/-/commit/71f57c8deef42059fb7a7d670959d69f37aeffd5))

- **kmers**: Kmer sharing and pangenome curve per group (SHARING_BY_GROUP)
  ([`68cf6f2`](https://forge.ird.fr/diade/iKISS/-/commit/68cf6f22d53e638fd940f6b583e5d0a8d2381c16))

- **report**: Changing the home page
  ([`da887c6`](https://forge.ird.fr/diade/iKISS/-/commit/da887c6833257b647ee5937d6fbfb371840b495c))

- **report**: New home page, references as a table, tool versions shown
  ([`850e489`](https://forge.ird.fr/diade/iKISS/-/commit/850e4893fa3c90c540be7ceedf93d15073583b7b))

### Refactoring

- **report**: Shorter pages, method and long tables in folded boxes
  ([`3fc51b0`](https://forge.ird.fr/diade/iKISS/-/commit/3fc51b0342b3a88a3e539379fc1af9e0bbf5e63a),
  [`28e897a`](https://forge.ird.fr/diade/iKISS/-/commit/28e897a37453d286e84d18a7a86131b93c717432))


## v3.4.0 (2026-11-27)

### Bug Fixes

- **ci**: Read the test output where the run writes it
  ([`f21dc11`](https://forge.ird.fr/diade/iKISS/-/commit/f21dc11bf90cfa2a498d1a7c545b0a93cd4c082f))

### Code Style

- **module**: Drop the duplicated clause of the fastq name test
  ([`a0147fe`](https://forge.ird.fr/diade/iKISS/-/commit/a0147fe265716b37428d3624c93326069c23b33f))

### Documentation

- Add the glossary of iKISS terms
  ([`42fa4e4`](https://forge.ird.fr/diade/iKISS/-/commit/42fa4e401bdae7daff520551280c695eeeb86690))

- Phenotype file format and the samples summary
  ([`27f23ad`](https://forge.ird.fr/diade/iKISS/-/commit/27f23ad61a3d26c3f139331188fb689badaa9574))

- **release**: Correct the post-release check from PyPI
  ([`faa6139`](https://forge.ird.fr/diade/iKISS/-/commit/faa61390d8b2bb72e8230401c499e799e4526e6c))

### Features

- **samples**: SAMPLES_FILE is the authority, a wider phenotype is accepted
  ([`4c65031`](https://forge.ird.fr/diade/iKISS/-/commit/4c65031165548ad42a38ef05dd59e87eab2f861e))

- **sex**: Accept a phenotype file wider than the run
  ([`4c742ab`](https://forge.ird.fr/diade/iKISS/-/commit/4c742ab82739d2a2b0dc09be4c048ac7e53141ea))

### Testing

- **ci**: Compare the samples summary and exercise a wider phenotype
  ([`823331d`](https://forge.ird.fr/diade/iKISS/-/commit/823331d1b87b82693ec43f65000fdaf4e68e18d3))


## v3.3.0 (2026-11-25)

### Bug Fixes

- **cli**: Replace create_config, broken in snakecdysis 2.0.1
  ([`13ed015`](https://forge.ird.fr/diade/iKISS/-/commit/13ed0152ac61a99bfc8995649d4c174a45e25fbf))

- **docs**: Add the files the sidebar version block needs
  ([`b7a85b7`](https://forge.ird.fr/diade/iKISS/-/commit/b7a85b7ec4421a6f838b7b546fdf80edbf7336ff))

- **docs**: Name the Read the Docs configuration .readthedocs.yaml
  ([`ac91846`](https://forge.ird.fr/diade/iKISS/-/commit/ac91846f688f640f6069a25ec55fe52d9c687215))

- **docs**: Show the version in the sidebar again
  ([`c6a27cc`](https://forge.ird.fr/diade/iKISS/-/commit/c6a27cc7bc7af22f9be6957f6433c3ed1f6065ba))

- **docs**: The version of the documentation, and the branch of its edit links
  ([`6b3d428`](https://forge.ird.fr/diade/iKISS/-/commit/6b3d4281e39f405748c60d8398db7c043e06703c))

- **profile**: Leave slurm_account empty and cores commented out
  ([`4f06988`](https://forge.ird.fr/diade/iKISS/-/commit/4f06988a5e2b87b644aa5053d66b03369b2a2ef2))

- **release**: Build with the version semantic-release just computed
  ([`0c8f51c`](https://forge.ird.fr/diade/iKISS/-/commit/0c8f51c38d5a74e5193fc9ba2d64dae8e662dfba))

- **snakefile**: An unset path is an empty list, and slurm_account must be commented out
  ([`1ee7875`](https://forge.ird.fr/diade/iKISS/-/commit/1ee78759881eb9f9ec27e4444f9a68f9b5958373))

- **snakefile**: Create the output directory of kmers_table_to_bed before entering it
  ([`65b4135`](https://forge.ird.fr/diade/iKISS/-/commit/65b4135a05f9d00d52c1f44d2f7b71bc23745ae5))

- **snmf**: Draw the ancestry barplot at BEST_K, which was hardcoded to 4
  ([`0bb0593`](https://forge.ird.fr/diade/iKISS/-/commit/0bb05937580b8f19c6521f9b1176aa1a902b303d))

### Chores

- **release**: Update dateModified for 3.3.0
  ([`14befe7`](https://forge.ird.fr/diade/iKISS/-/commit/14befe79e4d486b9c54e901b81a2f8af41f7fefa))

### Continuous Integration

- **docs**: Publish the documentation on GitLab Pages
  ([`0c3aa0e`](https://forge.ird.fr/diade/iKISS/-/commit/0c3aa0e99e67e01d933c61d02db16d358c8e8bae))

### Documentation

- Publish on GitLab Pages at each release, and name both sources
  ([`c434dd0`](https://forge.ird.fr/diade/iKISS/-/commit/c434dd0e73c015b6fa5fc57c3f99ef612116ee9b))

- **genome_offset**: What GENOME_OFFSET inherits from LFMM and what it does not on docs
  ([`75c165e`](https://forge.ird.fr/diade/iKISS/-/commit/75c165e051f62c35dea44cea0333d3e29fde2ff4))

- **release**: Rebuild before uploading, semantic-release leaves a dev version
  ([`eb9560e`](https://forge.ird.fr/diade/iKISS/-/commit/eb9560e90a3f711392a880868592420dfca3e7c5))

### Features

- **kmers**: Accept any group label in SAMPLES_FILE, and declare the .names of the table
  ([`3086eaa`](https://forge.ird.fr/diade/iKISS/-/commit/3086eaa15deb10e8e2cdf9c3745d9acba9a92768))

- **lfmm**: Write the genomic inflation factor, the raw pvalues and the effect sizes
  ([`d36d81a`](https://forge.ird.fr/diade/iKISS/-/commit/d36d81a9ebfe7012dcfae2a7eb2102794c877b98))

- **report**: A redirect instead of a symlink, lighter kmers table, and interactive PCA and sNMF
  pages
  ([`cc88ca4`](https://forge.ird.fr/diade/iKISS/-/commit/cc88ca4bc44b4f148c48d8f525ab95aeba96d0ed))


## v3.2.0 (2026-10-08)

### Documentation

- **annotation**: A page for the module, and diamond back to searching
  ([`b12941e`](https://forge.ird.fr/diade/iKISS/-/commit/b12941ec892148353757ba6c23d42e72b9e06847))

### Features

- **annotation**: A merged table for the outlier kmers too
  ([`00781c9`](https://forge.ird.fr/diade/iKISS/-/commit/00781c9e1a9fe7803f49dfd32ee383ac4df8d05a))

- **annotation**: The sex of a contig and of a kmer become columns
  ([`abd2f01`](https://forge.ird.fr/diade/iKISS/-/commit/abd2f015e21a50837f253e3fd464119e32e5a3da))

- **diamond**: An OPTIONS key, since a profile cannot pass diamond's own flags
  ([`be36377`](https://forge.ird.fr/diade/iKISS/-/commit/be36377c41428318f47b8b73cb648b1916db2664))

### Refactoring

- **annotation**: The merged table leaves the DIAMOND module
  ([`7d1d7fe`](https://forge.ird.fr/diade/iKISS/-/commit/7d1d7fe51d656c03b0ec1cc09ad27ef640376039))

- **report**: One Annotation section per element, no section per module
  ([`a3a9234`](https://forge.ird.fr/diade/iKISS/-/commit/a3a9234f3bf84953481fd84e50c4d82b6737a6e5))


## v3.1.0 (2026-10-08)

### Bug Fixes

- **diamond**: Count the merged table on the contigs diamond actually searched
  ([`c3277c9`](https://forge.ird.fr/diade/iKISS/-/commit/c3277c95fa9bdaa3e95300be3338ecdc571b9f6f))

- **diamond**: Read the genes of the intersect over FILTER_MAPQ_STATS
  ([`1c64a19`](https://forge.ird.fr/diade/iKISS/-/commit/1c64a1917d04b07b3805eb8673c24e59a8f0eda7))

- **profile**: Latency-wait of 300 s, not fifteen days
  ([`339be95`](https://forge.ird.fr/diade/iKISS/-/commit/339be958c6f9e430d1ae04be40f67d873284823b))

- **profile**: The threads of a rule come from set-threads, and nowhere else
  ([`cf9ee47`](https://forge.ird.fr/diade/iKISS/-/commit/cf9ee47490cdfb6add8a6eaed5b97375465034fd))

### Chores

- Ignore the .claude directory, as cahier_charges.md and CLAUDE.md already are
  ([`574e5f9`](https://forge.ird.fr/diade/iKISS/-/commit/574e5f9e6cdae185b6df49521dcd909cbfa5dca5))

### Documentation

- The output tree and the rule list of the two new modules
  ([`79b414f`](https://forge.ird.fr/diade/iKISS/-/commit/79b414f696cc6716aaee6587bb765cb9c2139c7b))

- **codemeta**: The date and the release notes of 3.1.0
  ([`08b7582`](https://forge.ird.fr/diade/iKISS/-/commit/08b7582383475065a31a39888c227496736a7f61))

- **genome_offset**: The sentence was missing its verb
  ([`0fbc5d8`](https://forge.ird.fr/diade/iKISS/-/commit/0fbc5d8913639735d1e48f5b8f7c158627408da7))

- **profile**: Say the magnitude, not the figures of a private run
  ([`c34f8fb`](https://forge.ird.fr/diade/iKISS/-/commit/c34f8fba0fc91379e4c6b46f0d3c6c96dc719645))

### Features

- **acp**: A plain PCA of one segment, and the kmers that build its dimensions
  ([`d519dd0`](https://forge.ird.fr/diade/iKISS/-/commit/d519dd0c3a5d18b3581be0d68f91aeac4004e027))

- **diamond**: Put a function on the contigs, and gather what is known about them
  ([`241d428`](https://forge.ird.fr/diade/iKISS/-/commit/241d428d9e0e729289b6157be89242770c1d3a01))

- **diamond**: Tell a contig that is placed from one that is merely mapped
  ([`739b258`](https://forge.ird.fr/diade/iKISS/-/commit/739b25805dd6352609ff9abd4a0a813ba481f1ff))

- **pca**: The module is named PCA, and its chapter lists kmers not classes
  ([`3edd9d0`](https://forge.ird.fr/diade/iKISS/-/commit/3edd9d0db7e387a2daf3b4ecb2f0c9fb5ded58ae))

- **report**: Say on the diamond page what a mapped contig is worth
  ([`88ca150`](https://forge.ird.fr/diade/iKISS/-/commit/88ca1506a19426335d158c059fcd5b02a0d695c8))


## v3.0.0 (2026-09-28)

### Bug Fixes

- No more SyntaxWarning on the gff feature extraction
  ([`652c28d`](https://forge.ird.fr/diade/iKISS/-/commit/652c28d29f18e395a7850a721fd3f2d3cb685a55))

- **lfmm**: The phenotype pairplot timed the notebook out on real data
  ([`82d4f38`](https://forge.ird.fr/diade/iKISS/-/commit/82d4f388de3b7cc75934b92967952d707bd045bc))

- **lfmm**: The phenotype PCA no longer assumes two columns to skip
  ([`f4e5925`](https://forge.ird.fr/diade/iKISS/-/commit/f4e592544ac578726c210ca506bf722b1cde95b2))

- **logs**: Get_pca_from_phenotype was logging only its first command
  ([`f73c751`](https://forge.ird.fr/diade/iKISS/-/commit/f73c75135cad3a8ef40cd91c3f575baf5a1baa96))

- **report**: A QQ plot that means something, and six things read on the rice run
  ([`73bea07`](https://forge.ird.fr/diade/iKISS/-/commit/73bea0776edc828cfcfb94a8d46c14fb6735b450))

- **report**: A warning on stdout was ending up in the middle of dag.dot
  ([`262e441`](https://forge.ird.fr/diade/iKISS/-/commit/262e441be2fae888bf8c41950edd6c0d5ad5e9c3))

- **report**: Clean references.bib and cite the tools in the text
  ([`900893b`](https://forge.ird.fr/diade/iKISS/-/commit/900893b34b515a35de9f97895332df049779c567))

- **report**: Read the kmer counts of a sample by label, not by position
  ([`7e3c058`](https://forge.ird.fr/diade/iKISS/-/commit/7e3c058ea6c4879e3829815621d8d46445a0cdb5))

- **report**: The annotation plot by sequence says what it leaves out
  ([`aa783cd`](https://forge.ird.fr/diade/iKISS/-/commit/aa783cd6ebf5e9b352ae31bf0414f73f4d867b30))

- **report**: The link to the report is relative, so a moved run still opens
  ([`a1ceb46`](https://forge.ird.fr/diade/iKISS/-/commit/a1ceb4695df59bd014ace050396b4ceead982011))

- **sex**: One line per gene, and no contig placed at random
  ([`09db08b`](https://forge.ird.fr/diade/iKISS/-/commit/09db08bef64f0dc76d298f6f4780b8b9282e78aa))

- **stats_intersect**: Add --outdir so outputs land where the Snakefile
  ([`59b73da`](https://forge.ird.fr/diade/iKISS/-/commit/59b73da7f8ec7d7c21a9738c22bcb74249476456))

- **stats_intersect**: Add --outdir so outputs land where the Snakefile expects
  ([`d90bc32`](https://forge.ird.fr/diade/iKISS/-/commit/d90bc326a1635ca6aa7ad25c2320c642140e47ee))

### Build System

- Repair the semantic-release configuration
  ([`7a5424a`](https://forge.ird.fr/diade/iKISS/-/commit/7a5424a17f942d54ed6efc8c2c92fe4dd1919d52))

### Chores

- Add DATATEST climate builder script, plan split_bed seed
  ([`ff43240`](https://forge.ird.fr/diade/iKISS/-/commit/ff43240dacaf518c40561991835b223a5580465b))

- Back to GPLv3, everywhere this time
  ([`018e7ed`](https://forge.ird.fr/diade/iKISS/-/commit/018e7eddad2521b8d270fb5d04c94fb94ae2eb01))

- MIT everywhere, and a real AUTHORS.md
  ([`cc58181`](https://forge.ird.fr/diade/iKISS/-/commit/cc5818188d8d15d944f50300518650e10a95a18c))

- **kmers**: Drop the Fonio jaccard scripts, the workflow does it now
  ([`c1522db`](https://forge.ird.fr/diade/iKISS/-/commit/c1522db7075d93e95bf6acef045268bd1f1915ad))

### Code Style

- **report**: Drop the bar plot of the kmers per plink file
  ([`78671fd`](https://forge.ird.fr/diade/iKISS/-/commit/78671fd58afc246b564a673de5fcbebb814a7f19))

- **report**: Less text on the resources page
  ([`5e68610`](https://forge.ird.fr/diade/iKISS/-/commit/5e68610f143e40a2d246de23e7c764c3a5845133))

- **report**: Show the paths as paths, and name the parameter behind a value
  ([`7eab975`](https://forge.ird.fr/diade/iKISS/-/commit/7eab97546b6cc9bc2384aa35baaf6b7bc5085da9))

### Documentation

- A release checklist for the maintainers
  ([`801a1b9`](https://forge.ird.fr/diade/iKISS/-/commit/801a1b906450e533fc45aad05cf27bb8a0641915))

- Claude may commit but not push
  ([`df5425e`](https://forge.ird.fr/diade/iKISS/-/commit/df5425e6b8a511fb138787d1611538fc7ff8f67e))

- Fix CLAUDE.md commands and tools path, add split_bed seed to plan
  ([`e0ae56c`](https://forge.ird.fr/diade/iKISS/-/commit/e0ae56c11c2d0d49d3bb92c97c6b2a6a3f407daa))

- How to know which rule a slurm job is
  ([`84fbc6f`](https://forge.ird.fr/diade/iKISS/-/commit/84fbc6fc0221367b42e376f982cefcd4ed2d017b))

- Record refactor design decisions in cahier_charges and CLAUDE.md
  ([`a622b74`](https://forge.ird.fr/diade/iKISS/-/commit/a622b746b6253f4856d65ba0cc1c7ea8790e61f5))

- The new modules and the refactored workflow
  ([`cbdf037`](https://forge.ird.fr/diade/iKISS/-/commit/cbdf037d598fc64ba4836cffebba989b332f1597))

- **notebooks**: Keep an example of every page iKISS writes
  ([`fd9fab0`](https://forge.ird.fr/diade/iKISS/-/commit/fd9fab0e89cac58ec6cfbc5b13cda00f17c33e89))

- **notebooks**: Keep only the pages worth rendering again
  ([`6a4d16e`](https://forge.ird.fr/diade/iKISS/-/commit/6a4d16e19db4f0e5a8892153791ad9a8e4f53703))

- **release**: The notes of iKISS 3.0.0
  ([`5c45e05`](https://forge.ird.fr/diade/iKISS/-/commit/5c45e05452b4fa16681aea4ce8c281b0f6c880f9))

- **report**: The home page says what the two modules do, with the logos
  ([`1bc89ce`](https://forge.ird.fr/diade/iKISS/-/commit/1bc89ced8157a32f899e6cddfee1aeb979cc7bf5))

- **report**: The logos of the institutes, centred and bigger
  ([`0a0b2fa`](https://forge.ird.fr/diade/iKISS/-/commit/0a0b2fa5a782a3fcaa5b07ad953095c376b85c5d))

- **report**: The report no longer follows the structure of CulebrONT
  ([`4927f85`](https://forge.ird.fr/diade/iKISS/-/commit/4927f85b442a1133980059b0d78c9b65f73bf7cf))

- **slurm**: A rule without wildcards has no wildcards directory in its log path
  ([`de4a900`](https://forge.ird.fr/diade/iKISS/-/commit/de4a900c36ceb7a67e2b697a89c6cd5c2f96b7cb))

### Features

- Genome-wide outlier selection and reproducible segments
  ([`248b32f`](https://forge.ird.fr/diade/iKISS/-/commit/248b32f963dc76910584f98a390512e196f19694))

- Outlier positions read from the outlier bam only
  ([`c9685fa`](https://forge.ird.fr/diade/iKISS/-/commit/c9685fa0cd8fafdaffeefb5ad49c5c09c4045640))

- Stop keeping intermediate bams, render the dag with quarto
  ([`01d9e65`](https://forge.ird.fr/diade/iKISS/-/commit/01d9e6521f34313ab6ef33440c32073c8180dca3))

- **kmers**: How the kmers are shared, and how alike each group is
  ([`7857eeb`](https://forge.ird.fr/diade/iKISS/-/commit/7857eeb636560ea83262280a8c7f25f5802433c1))

- **lfmm**: A biplot of the variables, and figures that fit on a screen
  ([`aff9db2`](https://forge.ird.fr/diade/iKISS/-/commit/aff9db2ae6bd2be9505f2b91d7fb8e8e62cf9060))

- **offset**: GENOME_OFFSET module
  ([`ab7176a`](https://forge.ird.fr/diade/iKISS/-/commit/ab7176a573462ac20bab68b5c5120f7b37aa2b77))

- **report**: A genome offset template, and templates that say they are templates
  ([`14ae1c5`](https://forge.ird.fr/diade/iKISS/-/commit/14ae1c5208b828d07b0c192bffd427e0a57c3a17))

- **report**: A quality control of the reads, with the tools already there
  ([`a279ba9`](https://forge.ird.fr/diade/iKISS/-/commit/a279ba99146785a0ddc2e4525e7bfad2ca3098e6))

- **report**: A template to compute the jaccard again without iKISS
  ([`b19da68`](https://forge.ird.fr/diade/iKISS/-/commit/b19da68dba3b9ee243f56c1b3217344cfc9e14e1))

- **report**: Manhattan chapter, snmf and climate templates
  ([`0b10f26`](https://forge.ird.fr/diade/iKISS/-/commit/0b10f26f3d1b2d59f88f4177baa024d466708e95))

- **report**: Plots for the reads and the kmers, one section per segment
  ([`db62fef`](https://forge.ird.fr/diade/iKISS/-/commit/db62fefcba64e5043d5cbaf1e006068ed47b71cb))

- **report**: Png plots embedded in the quarto report
  ([`85669e4`](https://forge.ird.fr/diade/iKISS/-/commit/85669e484595d2cd41d6841cdc64db29666449d1))

- **report**: The annotation statistics, summarised and plotted
  ([`0d93e2e`](https://forge.ird.fr/diade/iKISS/-/commit/0d93e2ecfd3f75c3f7e070c3f2b9bf7a5e6515af))

- **report**: The name of a tool links to its reference
  ([`3f4b16d`](https://forge.ird.fr/diade/iKISS/-/commit/3f4b16d705e82693dd51c4c5283265ae7c9021fc))

- **report**: Time and peak memory of every rule
  ([`7769183`](https://forge.ird.fr/diade/iKISS/-/commit/7769183ae9b3907ec379f5501700b90545aa9701))

- **report**: Write the resources table for a reader, not for a parser
  ([`0327cfa`](https://forge.ird.fr/diade/iKISS/-/commit/0327cfa6c58e0b0d81a2bb0cb7c90d1d2f3823f4))

- **sex**: SEX_DETECTION module
  ([`6e1c462`](https://forge.ird.fr/diade/iKISS/-/commit/6e1c4629dd88fdfa920c19670b8e8cb88e84bfa1))

- **sex**: Tag the contigs and annotate the tagged ones
  ([`123420b`](https://forge.ird.fr/diade/iKISS/-/commit/123420b1c7a5b41d48c64575f503cbb4f1609afa))

### Performance Improvements

- **kmers**: Drop the KMC databases once the kmers are written
  ([`cde62fb`](https://forge.ird.fr/diade/iKISS/-/commit/cde62fb336b6f4185c0e5e8825c972053934ff82))

- **report**: The quality control keeps only what seqkit already reads
  ([`95f7b8a`](https://forge.ird.fr/diade/iKISS/-/commit/95f7b8a1d399562a9cf3ab83e5b374483054834a))

### Refactoring

- Continuous numbering of the output directories
  ([`2c2b798`](https://forge.ird.fr/diade/iKISS/-/commit/2c2b79857125414cea20ce4e5275eaea78bff0e6))

- **report**: One directory per thing, and a rule to render the pages you run
  ([`718ed84`](https://forge.ird.fr/diade/iKISS/-/commit/718ed844be214087261791f4955971114f2b929a))

- **report**: One sharing table, and the jaccard on the sNMF clusters
  ([`fd9b345`](https://forge.ird.fr/diade/iKISS/-/commit/fd9b345652215e875f298fcfe9b71b00fbc64942))

### Breaking Changes

- **release**: The output directories are renumbered from the outliers on (11.OUTLIERS_* becomes
  10.OUTLIERS_*, and so on up to 17.MATRIX_AND_ANNOTATION which becomes 16.), REPORT/ is reorganised
  into BOOK/, MANIPULATION/, IPYNB/ and LOGS/, and PCADAPT and LFMM now select their outliers with
  one multiple-testing correction over all the k-mers instead of one correction per segment, so the
  outliers of 3.0.0 are not those of 2.1.0. A configuration file written for 2.1.0 still runs: every
  new parameter has a default.


## v2.1.0 (2026-02-25)


## v2.0.0 (2025-11-10)


## v1.5.2 (2025-10-27)


## v1.5.1 (2024-07-24)


## v1.5.0 (2023-09-05)


## v1.4.2 (2023-08-25)


## v1.4.1 (2023-08-22)


## v1.4.0 (2023-06-08)

### Ci

- Include pheno in minimal test
  ([`dc5a95b`](https://forge.ird.fr/diade/iKISS/-/commit/dc5a95bcd60aa2fb39c8820f1b264739def3ebbf))

- Snakecdysis from pip directly in a 0.0.4 version
  ([`086d265`](https://forge.ird.fr/diade/iKISS/-/commit/086d26583b4c57d035b5f6107f2b437c3140393e))

### Doc

- Adding pypi in readme
  ([`9ab588b`](https://forge.ird.fr/diade/iKISS/-/commit/9ab588b0ecbdc0e18acf404e0f7b25e16b3932af))

- Create_cluster_config doesn t exist but edit_cluster_config
  ([`ba96837`](https://forge.ird.fr/diade/iKISS/-/commit/ba9683799aa4b71fd03d7adb2465d6625423b9d9))

- Minor changes in doc
  ([`18da74c`](https://forge.ird.fr/diade/iKISS/-/commit/18da74cb944b4848b43f256f7118d04e1521226b))

- Not guimets in singularity binding
  ([`e15aec9`](https://forge.ird.fr/diade/iKISS/-/commit/e15aec996864b2eb18c75cfb820720fdd7a8823e))

### Doc

- Shorter titles to pypi in doc
  ([`aa071f3`](https://forge.ird.fr/diade/iKISS/-/commit/aa071f3b5be1fed1ab44e4f13d37c711ca6c8b92))

### Docs

- Some minor changes in doc: assembly step and new rules
  ([`037f344`](https://forge.ird.fr/diade/iKISS/-/commit/037f34474bdb9a1d662884dad2f8ff575fa74089))

### Feat

- Version is fixed and not dynamic in pyproject, correction of licence
  ([`b40c287`](https://forge.ird.fr/diade/iKISS/-/commit/b40c287476ec83fc9750403d82066221dccf4b47))

### Fix

- Bug in pearson analysis in pca from phenotype
  ([`5158e73`](https://forge.ird.fr/diade/iKISS/-/commit/5158e7382a0f45742d4ef6ddf303582e14a22ce8))

- Forget change name version
  ([`1fec46c`](https://forge.ird.fr/diade/iKISS/-/commit/1fec46c34c120c114bc2fb8b9d9d09f930ccf297))

- Renaming column dataframe in report.py
  ([`d94fe10`](https://forge.ird.fr/diade/iKISS/-/commit/d94fe10058d0b9e6c6d3260f54bcaba8762c2333))


## v1.3.0 (2023-02-24)

### Doc

- Adding snakecdysis in doc
  ([`ee5d4ec`](https://forge.ird.fr/diade/iKISS/-/commit/ee5d4eca91e637483e792a727f605e3fcf71724b))

- Changing name of (only) Pypi package by ikiss
  ([`4160d97`](https://forge.ird.fr/diade/iKISS/-/commit/4160d97df019051beb079ba7dfd0c6ffdfa7f40e))

- Fixing bug while twine check dist
  ([`293e0a1`](https://forge.ird.fr/diade/iKISS/-/commit/293e0a1f9a2d21f67805d740912f87ec38094af8))

### Feat

- Fixing bug in ikiss package
  ([`6bd966b`](https://forge.ird.fr/diade/iKISS/-/commit/6bd966b4bfe3c9aabbb02058604bf4a060f5fa43))

- Fixing bug in name of package
  ([`0dbed54`](https://forge.ird.fr/diade/iKISS/-/commit/0dbed54f0772c59215d845a34b9b97daa3b512fc))

- Including snakecdysis in ikiss project
  ([`4936bf7`](https://forge.ird.fr/diade/iKISS/-/commit/4936bf7c5bdeeae104c64c480cd4a4137b01f297))

- Modifying import of modules because snakecdysis integration
  ([`62b796d`](https://forge.ird.fr/diade/iKISS/-/commit/62b796d6c96634b7d962710de0052fa3af3a55cb))

- Moving img files inside ikiss directory
  ([`57e1882`](https://forge.ird.fr/diade/iKISS/-/commit/57e1882017b05ca74cfefcd337f85c99a5977d15))

- Removing dag images
  ([`cb4b496`](https://forge.ird.fr/diade/iKISS/-/commit/cb4b496568938d7fe3448f2b7f5df16eb24ae53a))

- Setup.py was removed
  ([`d00b0f1`](https://forge.ird.fr/diade/iKISS/-/commit/d00b0f10e8fa4f3e9908b69f25a4ea44b4d1a937))

- Setup.py was replaced by pyproject.toml
  ([`c0c6af5`](https://forge.ird.fr/diade/iKISS/-/commit/c0c6af5d065a929561a31f89d5cd84ac150f5c52))

### Fix

- Add path to Snakefile and snakemake_scripts to snakecdysis
  ([`3da8d40`](https://forge.ird.fr/diade/iKISS/-/commit/3da8d40541051425378b781c2baa3f05e5595336))

- Bug in singularity name in itrop server for singularity
  ([`c4c24e1`](https://forge.ird.fr/diade/iKISS/-/commit/c4c24e15a8aa5242428774f3d3f0ce887b6609ed))

- Changing name in singularity path
  ([`425be7f`](https://forge.ird.fr/diade/iKISS/-/commit/425be7fca4e4fec441bf3f5c71ff380aa19eb2ce))

- Intergration of snakecdysis
  ([`f474d6f`](https://forge.ird.fr/diade/iKISS/-/commit/f474d6f097e8d3f608b601ac4caf01562b9ec14f))

### Perf

- Snakedycsys is now working in ikiss
  ([`9dd1b01`](https://forge.ird.fr/diade/iKISS/-/commit/9dd1b01ed399b1a3764c0096a3eadb9896769ae2))


## v1.2.0 (2023-02-21)

### Feat

- Fixing MIT Licence
  ([`eb3db5c`](https://forge.ird.fr/diade/iKISS/-/commit/eb3db5ce002883e5b52616dd61323844c60ff1bc))

- Report contains css
  ([`f034293`](https://forge.ird.fr/diade/iKISS/-/commit/f03429353e9b4c9e9fe6071d711bce093aedaa9d))

### Test

- Artifacts
  ([`442c458`](https://forge.ird.fr/diade/iKISS/-/commit/442c458349bc6b356c7c19e3814c64a204fbdc7b))

- Installation with culebront docker
  ([`23ac020`](https://forge.ird.fr/diade/iKISS/-/commit/23ac020910fdee1427f805e0e0c50dd8ec38b703))

- Installing dependances before install
  ([`031bc82`](https://forge.ird.fr/diade/iKISS/-/commit/031bc8244514d27bf0a82ad99cacfd6bc147ba30))

- Marre des artifacts :S
  ([`be578a9`](https://forge.ird.fr/diade/iKISS/-/commit/be578a9efccce9e8e6220dd9d30f864be6815b3b))

- New light docker to test in .gitlab-ci.yml file
  ([`a8457fd`](https://forge.ird.fr/diade/iKISS/-/commit/a8457fd164238b0db1d187a6cf0fcc27f9e278e8))

- Not tag but message
  ([`0659f68`](https://forge.ird.fr/diade/iKISS/-/commit/0659f680bd5bb1a6d8003d114ac6f0c2a22046d6))

- Without $
  ([`8870516`](https://forge.ird.fr/diade/iKISS/-/commit/887051601c2310ab2eb8bacf3cf34047f594633f))


## v1.1.0 (2022-12-07)

### Doc

- Adding more information about params and workflow in to the README.rst
  ([`ec4abc9`](https://forge.ird.fr/diade/iKISS/-/commit/ec4abc9e6e52c46bb997dfcdf99c6fb050d66a1d))

- Adding some explications about params in conf file README.rst
  ([`35b29b6`](https://forge.ird.fr/diade/iKISS/-/commit/35b29b6c62c2845c81053a282b9a372037abe7b6))

- Command line about cluster config in doc
  ([`6ecbe17`](https://forge.ird.fr/diade/iKISS/-/commit/6ecbe171db1c40ba02447d04c6351e2fe7cc99cc))

- Parameters in PARAMS section doc in README.rst
  ([`ec379d5`](https://forge.ird.fr/diade/iKISS/-/commit/ec379d5a0596b22a2ac1f9d2463fd915afd86423))

### Fix

- Adding lfmm module
  ([`23ec291`](https://forge.ird.fr/diade/iKISS/-/commit/23ec291a2197352c847b1b58336800fcdf8555f0))

- Ubuntu22.04 and upgrade of tools
  ([`d46f057`](https://forge.ird.fr/diade/iKISS/-/commit/d46f0578d9bcf0b80de31b781e7a95d6481fef06))

- Ubuntu22.04 and upgrade of tools
  ([`16ea211`](https://forge.ird.fr/diade/iKISS/-/commit/16ea21111d181e4cc87fc37b80a307362154858a))


## v1.0.0 (2022-02-23)

- Initial Release
