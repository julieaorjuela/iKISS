# iKISS authors and contributors

iKISS is developed in the [DIADE](https://diade.ird.fr) joint research unit (IRD, Université de
Montpellier, CIRAD) in Montpellier, France.

## Authors

* **Yves Vigouroux** (UMR DIADE, IRD)
  — original idea, scientific design of the k-mer, selection and landscape genomics analyses.
  [ORCID 0000-0002-8361-6040](https://orcid.org/0000-0002-8361-6040)
* **Julie Orjuela** (UMR DIADE, IRD)
  — design and writing of the iKISS package: the Snakemake workflow, the python and R scripts, the
  container, the documentation and the releases.
  [ORCID 0000-0001-8387-2266](https://orcid.org/0000-0001-8387-2266)

## Contributors

* **Tram Vi** — first version of `snmf.R`, fixes in `pcadapt.R`, and the tests of iKISS on coffee
  data.
* **Hiba El-Moustansiri** — fixes in `lfmm.R` and improvements of the genome offset analysis on
  rice data.
* **Philippe Cubry** (UMR DIADE, IRD) — climatic data of the test dataset.
* **Sébastien Ravel** — author and maintainer of
  [SnakEcdysis](https://snakecdysis.readthedocs.io), the package iKISS uses to install and run
  itself in local and cluster mode.

Contributions are welcome: open an issue or a merge request on
[forge.ird.fr/diade/iKISS](https://forge.ird.fr/diade/iKISS).

## How to cite

iKISS has no publication of its own yet. Please cite the repository,
<https://forge.ird.fr/diade/iKISS>, **and the tools of the modules you activated**: the results
come from them, and their authors deserve the citation.

| Module (`WORKFLOW`)      | What to cite                                                        |
|--------------------------|---------------------------------------------------------------------|
| `KMERS_MODULE`           | kmersGWAS                                                            |
| `PCADAPT`                | pcadapt                                                              |
| `LFMM`                   | LFMM 2                                                               |
| `SNMF`                   | sNMF and LEA                                                         |
| `MAPPING_KMERS`          | BWA or bwa-mem2, SAMtools                                            |
| `ASSEMBLY_KMERS`         | mergeTags (DE-kupl)                                                  |
| `INTERSECT`              | BEDTools                                                             |
| `SEX_DETECTION`          | LFMM 2 (the sex k-mers come from its p-values)                       |
| `GENOME_OFFSET`          | LEA, and WorldClim if the climate came from `extract_clima.qmd`      |
| every run                | Snakemake, and Apptainer for the container                           |

## The tools iKISS builds on

Methods:

* **kmersGWAS** — counts the k-mers of every sample and builds the presence/absence table.
  Voichek Y. & Weigel D. (2020) *Identifying genetic variants underlying phenotypic variation in
  plants without complete genomes*, Nature Genetics 52:534–540.
  <https://github.com/voichek/kmersGWAS>
* **pcadapt** — k-mers under selection from a principal component analysis.
  Luu K., Bazin E. & Blum M.G.B. (2017) *pcadapt: an R package to perform genome scans for
  selection based on principal component analysis*, Molecular Ecology Resources 17:67–77; and
  Privé F., Luu K., Blum M.G.B., McGrath J.J. & Vilhjálmsson B.J. (2020) *Performing highly
  efficient genome scans for local adaptation with R package pcadapt version 4*, Molecular Biology
  and Evolution 37:2153–2154.
* **LFMM** — association between the k-mers and the phenotypic or climatic variables.
  Caye K., Jumentier B., Lepeule J. & François O. (2019) *LFMM 2: fast and accurate inference of
  gene-environment associations in genome-wide studies*, Molecular Biology and Evolution
  36:852–860.
* **sNMF / LEA** — population structure from the k-mers, and the genetic offset.
  Frichot E., Mathieu F., Trouillon T., Bouchard G. & François O. (2014) *Fast and efficient
  estimation of individual ancestry coefficients*, Genetics 196:973–983; Frichot E. & François O.
  (2015) *LEA: an R package for landscape and ecological association studies*, Methods in Ecology
  and Evolution 6:925–929; and Gain C. & François O. (2021) *LEA 3: factor models in population
  genetics and ecological genomics with R*, Molecular Ecology Resources 21:2738–2748.
* **mergeTags** (DE-kupl) — assembly of the outlier k-mers into contigs.
  Audoux J. *et al.* (2017) *DE-kupl: exhaustive capture of biological variation in RNA-seq data
  through k-mer decomposition*, Genome Biology 18:243.
  <https://github.com/Transipedia/dekupl-mergeTags>
* **BWA** and **bwa-mem2** — mapping of the k-mers and of the contigs on a reference.
  Li H. & Durbin R. (2009) *Fast and accurate short read alignment with Burrows-Wheeler transform*,
  Bioinformatics 25:1754–1760; and Vasimuddin Md., Misra S., Li H. & Aluru S. (2019) *Efficient
  architecture-aware acceleration of BWA-MEM for multicore systems*, IEEE IPDPS 2019.
* **SAMtools** — the alignments. Danecek P. *et al.* (2021) *Twelve years of SAMtools and
  BCFtools*, GigaScience 10:giab008.
* **BEDTools** — intersection of the k-mers and the contigs with the annotation.
  Quinlan A.R. & Hall I.M. (2010) *BEDTools: a flexible suite of utilities for comparing genomic
  features*, Bioinformatics 26:841–842.
* **WorldClim** — the bioclimatic variables of `notebooks/extract_clima.qmd`, read with the R
  packages geodata and terra. Fick S.E. & Hijmans R.J. (2017) *WorldClim 2: new 1-km spatial
  resolution climate surfaces for global land areas*, International Journal of Climatology
  37:4302–4315.
* **Snakemake** — the workflow engine. Mölder F. *et al.* (2021) *Sustainable data analysis with
  Snakemake*, F1000Research 10:33.

Also installed in the container and used by the workflow: **seqkit** and **seqtk** (fasta),
**PLINK** (through kmersGWAS), **Quarto** (the report), **Apptainer** (the image itself), and the
python and R libraries of the scripts. The recipe
`ikiss/containers/apptainer.ikiss_tools.def` lists them all, with their versions.

## Funding and computing resources

iKISS is funded by the [IRD](https://www.ird.fr) (French National Research Institute for
Sustainable Development). The authors acknowledge the [i-Trop](https://bioinfo.ird.fr/) HPC of IRD
Montpellier and the [IFB](https://www.france-bioinformatique.fr/en/home/) for the computing
resources that contributed to this work.

iKISS is inspired by the [culebrONT](https://culebront-pipeline.readthedocs.io/en/latest/)
project.

## Contact

* Julie Orjuela — <julie.orjuela@ird.fr>
* Yves Vigouroux — <yves.vigouroux@ird.fr>

## Licence

iKISS is released under the GNU General Public License v3, see [LICENCE](LICENCE). The tools listed
above keep their own licences, and the container image distributes them: check them before you
redistribute the image or a work derived from it.
