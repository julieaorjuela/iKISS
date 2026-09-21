# Title     : SNMF
# Objective : run snmf by using kmers selected randomly
# Created by: Tram VI and modify by Julie Orjuela UMR DIADE IRD
# Created on: 01/2024
# SNMF estimates admixture coefficients using sparse Non-Negative Matrix Factorization algorithms, and provide STRUCTURE-like outputs

#### Loading required packages #####
suppressPackageStartupMessages(library("optparse"))

# loading R packages
library("BEDMatrix")
library("lfmm")
library("rlist")
library("stringr")
library('qvalue')
library('LEA')
library('tidyr')
library('stringi')
library('ggplot2')

set.seed(987654321)

#### COMMAND LINE ARGUMENTS PARSING ######
option_list <- list(
  make_option(c("-e", "--bedFile"),
              type = "character",
              default = NULL,
              help = "Path of bed file"),
  make_option(c("-k", "--kmerList"),
              type = "character",
              default = NULL,
              help = "kmer list"),
  make_option(c("-i", "--kmin"),
              type = "integer",
              default = 2,
              help = "Numbers of minimal ancestral populations K"),
  make_option(c("-a", "--kmax"),
              type = "integer",
              default = 6,
              help = "Numbers of maximal ancestral populations K"),
  make_option(c("-r", "--repetitions"),
              type = "integer",
              default = 2,
              help = "Numbers of ancestral populations K"),
  make_option(c("-j", "--best_k"),
              type = "integer",
              default = 2,
              help = "Numbers of best ancestral populations K"),
  make_option(c("-o", "--outFilePath"),
              type = "character",
              default = NULL,
              help = "Path where admixture proportion will be written."),
  make_option(c("-t", "--threads"),
              type = "integer",
              default = 8,
              help = "threads used by snmf"),
  make_option(c("-n", "--name_project"),
              type = "character",
              default = "snmf",
              help = "project name to save R snmf object"),
  make_option(c("--plot"),
              type = "character",
              default = "FALSE",
              help = "generates snmf plots")
)

myArgs <- parse_args(
OptionParser(usage = "%prog [options]", option_list = option_list,
               description = "run SNMF R package over a subset of random kmers and a bed bim fam file")
               )

# assign parameter values
bed <- myArgs$bedFile
kmer_list <- myArgs$kmerList
out <- myArgs$outFilePath
kmin <- myArgs$kmin
kmax <- myArgs$kmax
repetitions <- myArgs$repetitions
best_k <- myArgs$best_k
threads <- myArgs$threads
name_project <- myArgs$name_project
plot <- myArgs$plot

# controling parametters
if (is.null(bed)) stop("bed file must be provided. Run program with '--help' for more info on usage.")
if (is.null(kmer_list)) stop("kmer list file must be provided. Run program with '--help' for more info on usage.")

### read a random kmer set
matrix <- BEDMatrix(bed, simple_names = T)
kl <- scan(kmer_list)
# reduction de la matrix bedmatrix
genotype = matrix[, sort(kl)]

############# SNMF ##############
snmf_dir <- file.path(".", name_project)
dir.create(snmf_dir, showWarnings = F)
geno_file <- file.path(out)
write.geno(genotype, geno_file)

snmf_kmer <- snmf(geno_file, K = kmin:kmax, CPU = threads, repetitions = repetitions, project = "new", entropy = T)
# plot cross-entropy criterion for all runs in the snmf project
# one png per plot (the html report cannot show a pdf inline)
plot_file <- function(suffix) str_replace(out, ".geno", paste0(".snmf_", suffix, ".png"))
if (plot) {
    png(filename = plot_file("cross_entropy"), width = 1800, height = 1350, res = 200)
    plot(snmf_kmer, pch = 16, cex = 1.2, col = "blue")
    dev.off()
    png(filename = plot_file("ancestry"), width = 2200, height = 1200, res = 200)
}

# Choose best run based on cross entropy
k <- best_k
best_run <- which.min(cross.entropy(snmf_kmer, K = k))

# Adaptative color palette based on K
my.colors <- if (k <= 8) {
    # Use RColorBrewer for qualitative palettes (up to 8 colors)
    RColorBrewer::brewer.pal(k, "Set1")
} else if (k <= 12) {
    RColorBrewer::brewer.pal(k, "Set3")
} else {
    # For K > 12, use a gradient of colors
    rainbow(k, s = 0.8, v = 0.8)
}

# Plot ancestry proportion
# barchart reorders the individuals: bp$order gives their position in the bed/fam file, so the
# labels are the sample names read in that order and not the numbers of the lines
samples <- rownames(matrix)
par(mar = c(6, 4, 3, 1))
bp <- LEA::barchart(snmf_kmer, K = k, run = best_run,
    border = NA, space = 0, col = my.colors,
    xlab = "", ylab = "Ancestry proportions",
    main = paste("Ancestry matrix (K =", k, ")"))

labels <- if (length(samples) == length(bp$order)) samples[bp$order] else bp$order
axis(1, at = seq_along(bp$order) - 0.5,
    labels = labels, las = 2,
    cex.axis = if (length(labels) > 60) 0.35 else 0.6)

if (plot) {
    dev.off()  # close the ancestry png
}
