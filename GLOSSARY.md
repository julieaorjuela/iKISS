# iKISS

Reference-free search for kmers under selection and for population structure, from the reads of a
set of samples.

## Samples

**Sample**:
One sequenced individual, named by its `accession_id`.
_Avoid_: accession, clone, individual

**Run**:
One analysis of a set of samples with one configuration.

**Analysed samples**:
The samples of the run, exactly those of the sample list, which must match the FASTQ files.
_Avoid_: samples of the phenotype, all samples

**Sample list**:
The file (`SAMPLES_FILE`) that is the authority on which samples the run analyses, and that gives
each one its group.
_Avoid_: samples file used as a synonym of phenotype file

**Group**:
The label the sample list gives a sample, describing the population structure the user declares.
_Avoid_: population, pop, cluster (a cluster is what sNMF finds)

## Phenotypes

**Phenotype file**:
Numeric measurements per sample that LFMM tests against the kmers. It may cover more samples than
the run.
_Avoid_: pheno, climate file (that is the genome offset's input)

**Variable**:
One column of the phenotype file.
_Avoid_: trait, feature

**Master phenotype file**:
A phenotype file shared by several runs, so it holds surplus lines.

**Surplus line**:
A line of the phenotype file that is not an analysed sample. It is counted, never read.
_Avoid_: extra sample, ignored sample

**Hole**:
An empty or `NA` value of an analysed sample in the phenotype file.
_Avoid_: missing value, NaN, gap

**Sex column**:
The variable that declares the sex of the samples, with one value for males and one for females.

## Analyses

**Module**:
An optional analysis switched on in `WORKFLOW` (PCA, sNMF, PCADAPT, LFMM, sex detection, genome
offset, annotation…).
_Avoid_: step, tool

**Method**:
A module that finds outliers: PCADAPT or LFMM.

**Left out**:
Said of an analysed sample that one module does not use, for a stated reason. The sample keeps its
kmers in the rest of the run.
_Avoid_: dropped, excluded, removed

**Kmer table**:
The presence/absence of every kmer in every analysed sample.
_Avoid_: matrix, kmers matrix

**Segment**:
A slice of the kmers of the table that one method job analyses.
_Avoid_: chunk, range

**Outlier**:
A kmer a method finds significant after correction over all kmers.
_Avoid_: selected kmer, significant kmer

**Contig**:
A sequence assembled from the outliers.

**Climate scenario**:
One climate model, with its reference, past and future climates, for which the genome offset is
computed.
_Avoid_: model alone, climate file
