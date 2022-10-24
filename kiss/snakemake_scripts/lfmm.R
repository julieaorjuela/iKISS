# Title     : LFMM
# Objective : run lfmm by using kmers selected randomly
# Created by: Julie Orjuela UMR DIADE IRD
# Created on: 20/10/2022

#### Loading required packages #####
suppressPackageStartupMessages(library("optparse"))
suppressPackageStartupMessages(library(Biostrings))

#### COMMAND LINE ARGUMENTS PARSING ######
option_list <- list(
  make_option(c("-e", "--bedFile"),
              type = "character",
              default = NULL,
              help = "Path of bed file"),
  make_option(c("-i", "--bimFile"),
              type = "character",
              default = NULL,
              help = "Path of bim file"),
  make_option(c("-a", "--famFile"),
              type = "character",
              default = NULL,
              help = "Path of fam file"),
  make_option(c("-o", "--outFilePath"),
              type = "character",
              default = NULL,
              help = "Path where output sequence file will be written."),
  make_option(c("-k", "--kmerList"),
              type = "character",
              default = NULL,
              help = "kmer list"),
  make_option(c("-p", "--phenoFile"),
              type = "character",
              default = NULL,
              help = "phenotype file"),
  make_option(c("-x", "--pcaAxes"),
              type = "character",
              default = 2,
              help = "axes in PCA, 2 by default")
)

##### RETRIEVEING PARAMS from optparse #####
myArgs <- parse_args(
  OptionParser(usage = "%prog [options]", option_list = option_list,
               description = "run LFMM R package over a subset of random kmers and a bed+bim+fam file"))

# assign parameter values
bed <- myArgs$bedFile
bim <- myArgs$bimFile
fam <- myArgs$famFile
out <- myArgs$outFilePath
kmer_list <- myArgs$kmerList
phenotype_file <- myArgs$phenoFile
nb_axes_pca <- strtoi(myArgs$pcaAxes, base=0L)

# controling parametters
if(is.null(out)) out <- paste0(gsub("(^.*)\\..*$", "\\1", bedFile), "_lfmm.csv")
if (is.null(bed)) stop("bed file must be provided. Run program with '--help' for more info on usage.")
if (is.null(bim)) stop("bim file must be provided. Run program with '--help' for more info on usage.")
if (is.null(fam)) stop("fam file must be provided. Run program with '--help' for more info on usage.")
if (is.null(phenotype_file)) stop("give phenotype file file to lfmm. Run program with '--help' for more info on usage.")

# loading R packages
library("BEDMatrix")
#library("pcadapt")
library("lfmm")
library("rlist")
library("stringr")

set.seed(802)

# reading samples file from FAM file
file_to_pop = read.delim(fam, sep = ' ', header = FALSE)

# get nb of samples from samples.txt
nb_samples = length(file_to_pop[[1]])

############# phenotype ##############"
# le phenotype est la matrice zscores pour les ind qui avaient des donnes phenotypiques disponibles
phenotype = read.delim(phenotype_file, sep = '\t', header = TRUE)
#print(phenotype[,1])
#print(phenotype)
phenotype = na.omit(phenotype)
#print(phenotype)


############# genotype ##############
# les genotypes correspond à la table de presence/absence des kmers
# create a BEDMatrix object the example .bed file
bed <- BEDMatrix(bed, simple_names = T)
# extraction of random kmers found in segment file
kl <- scan(kmer_list)

# reduction de la matrix bedmatrix
##genotype <- bed[which(rownames(bed) %in% rownames(phenotype)), sort(kl)]
genotype = bed[1:nb_samples, sort(kl)]
genotype_reduit = genotype[which(rownames(genotype) %in% phenotype[,1]),]

#str(genotype_reduit)

############# LFMM ##############
#The ridge_lfmm function returns an object that contains the latent variable score matrix U,
#the latent variable loading matrix U, and B the effect sizes for all SNPs.
#The result can be used to perform an association study:

#print(phenotype[,2])

mod.lfmm <- lfmm_ridge(Y = genotype_reduit, X = phenotype[,2], K = nb_axes_pca)
#mod.lfmm

pv <- lfmm_test(Y = genotype_reduit, X = phenotype[,2], lfmm = mod.lfmm, calibrate = "gif")

pvalues <- pv$calibrated.pvalue

# Screen plot
fileplot <- str_replace(out, "_outliers.csv", ".rplot.pdf")

pdf(file=fileplot)

qqplot(rexp(length(pvalues), rate = log(10)),
       -log10(pvalues), xlab = "Expected quantile",
       pch = 19, cex = .4)
abline(0,1)

## Manhattan plot with causal loci shown
plot(-log10(pvalues), pch = 19,
     cex = .2, col = "grey", xlab = "KMER")

points(example.data$causal.set,
      -log10(pvalues)[example.data$causal.set],
       type = "h", col = "blue")

dev.off()
