# Title     : LFMM Analysis with Randomly Selected Kmers
# Objective : Perform LFMM (Latent Factor Mixed Model) analysis using randomly selected kmers
#             from BED/BIM/FAM files and phenotype data
# Authors   : Julie Orjuela and Tram VI - UMR DIADE IRD
# Modified by: Hiba El-Moustansiri
# Created on: 20/10/2022
# Last updated: 24/07/2026

# This script performs LFMM analysis on a segment of kmers from PLINK BED/BIM/FAM files,
# using phenotype data, and writes the calibrated pvalues of every kmer for every phenotype
# (plus diagnostic plots). Outliers are selected afterwards by merge_method.R, with a
# multiple testing correction over all the kmers (genome-wide), not segment by segment.

#### LOAD REQUIRED PACKAGES ####
# Suppress package startup messages for cleaner output
suppressPackageStartupMessages(library("optparse"))  # For command line argument parsing

#### COMMAND LINE ARGUMENTS PARSING ####
# Define all possible command line options
option_list <- list(
  make_option(c("-e", "--bedFile"),
              type = "character",
              default = NULL,
              help = "Path to BED file containing genotype data"),

  make_option(c("-i", "--bimFile"),
              type = "character",
              default = NULL,
              help = "Path to BIM file containing variant information"),

  make_option(c("-a", "--famFile"),
              type = "character",
              default = NULL,
              help = "Path to FAM file containing sample information"),

  make_option(c("-o", "--outFilePath"),
              type = "character",
              default = NULL,
              help = "Path of the pvalues file (tsv) written for all kmers of the segment"),

  make_option(c("-k", "--kmerList"),
              type = "character",
              default = NULL,
              help = "File containing list of kmers to analyze"),

  make_option(c("-p", "--phenoFile"),
              type = "character",
              default = NULL,
              help = "Phenotype file containing trait measurements"),

  make_option(c("-x", "--kpops"),
              type = "integer",
              default = 2,
              help = "Number of PCA axes to use (default: 2)"),

  make_option(c("-f", "--alpha"),
              type = "double",
              default = 0.1,
              help = "pvalue threshold drawn on the diagnostic plots only (default: 0.1)"),

  make_option(c("--bedname"),
              type = "character",
              default = NULL,
              help = "bed name written in the output (e.g. output_file.0)"),

  make_option(c("--segment"),
              type = "character",
              default = NULL,
              help = "segment number written in the output"),

  make_option(c("--plot"),
              type = "character",
              default = "FALSE",
              help = "Generate LFMM diagnostic plots if TRUE"),

  make_option(c("--gif"),
              type = "character",
              default = NULL,
              help = "Path of the genomic inflation factor file (tsv, one line per phenotype). Default: the pvalues path with _pvalues.csv replaced by _gif.tsv")
)

##### PARSE COMMAND LINE ARGUMENTS #####
myArgs <- parse_args(
  OptionParser(usage = "%prog [options]",
               option_list = option_list,
               description = "Run LFMM analysis on a subset of random kmers using PLINK format files")
)
# Assign parameter values from command line
bed <- myArgs$bedFile
bim <- myArgs$bimFile
fam <- myArgs$famFile
out <- myArgs$outFilePath
kmer_list <- myArgs$kmerList
phenotype_file <- myArgs$phenoFile
nb_kpops <- myArgs$kpops
bedname <- myArgs$bedname
segment_nb <- myArgs$segment
alpha <- myArgs$alpha
plot <- as.logical(myArgs$plot)
gif_out <- myArgs$gif

# Validate required parameters
if (is.null(bed)) stop("BED file must be provided. Use '--help' for usage information.")
if (is.null(bim)) stop("BIM file must be provided. Use '--help' for usage information.")
if (is.null(fam)) stop("FAM file must be provided. Use '--help' for usage information.")
if (is.null(phenotype_file)) stop("Phenotype file must be provided. Use '--help' for usage information.")
if (is.null(out)) stop("Output pvalues file must be provided. Use '--help' for usage information.")
if (is.null(bedname) || is.null(segment_nb)) stop("--bedname and --segment must be provided. Use '--help' for usage information.")

#### LOAD ADDITIONAL REQUIRED PACKAGES ####
library("BEDMatrix")  # Efficient handling of PLINK BED files
library("lfmm")       # Latent Factor Mixed Models package
library("rlist")      # List manipulation utilities
library("stringr")    # String manipulation functions
library('dplyr')      # For data manipulation
library('ggplot2')    # For advanced plotting

# Set random seed for reproducibility
set.seed(987654321)

#### PROCESS PHENOTYPE DATA ####
# Phenotype data contains z-scores for individuals with available phenotypic measurements
# read as text: a line outside the run may hold text and would make its column character
phenotype <- read.delim(phenotype_file, sep = '\t', header = TRUE, colClasses = "character")
phenotype[-1] <- lapply(phenotype[-1], function(values) suppressWarnings(as.numeric(values)))
# samples with a hole leave LFMM (announced by module.py)
phenotype <- na.omit(phenotype)

#### PROCESS GENOTYPE DATA ####
# Create BEDMatrix object from BED file (sample names from the fam, kmer sequences as column names)
bed <- BEDMatrix(bed, simple_names = TRUE)
# Read list of kmers to analyze
kl <- scan(kmer_list, quiet = TRUE)
# Align samples by name: keep samples having a phenotype, in the order of the fam file
# (rows were previously taken by position, which assumed the same order in both files)
idx <- match(rownames(bed), phenotype[[1]])
keep <- !is.na(idx)
if (sum(keep) == 0) stop("no sample of the fam file is found in the first column of the phenotype file")
genotype <- bed[keep, sort(kl), drop = FALSE]
phenotype <- phenotype[idx[keep], , drop = FALSE]

#### PERFORM LFMM ANALYSIS ####
# Run LFMM model
mod.lfmm <- lfmm_ridge(Y = genotype, X = phenotype[,2:ncol(phenotype)], K = nb_kpops)

# Perform association tests
asso.lffm <- lfmm_test(Y = genotype, X = phenotype[,2:ncol(phenotype)], lfmm = mod.lfmm, calibrate = "gif")

# Extract results. lfmm_test returns one kmers x phenotypes matrix per statistic, and a named
# vector of genomic inflation factors. Three of them used to be dropped on the floor:
#   pvalue   the uncalibrated pvalues, without which the effect of the calibration cannot be shown
#   B        the effect sizes, so the direction and the amplitude of the association
#   gif      the genomic inflation factor (lambda) of each phenotype, which is what
#            `calibrate = "gif"` divides the scores by: near 1 the K latent factors absorbed the
#            structure, well above 1 they did not and K is too small
# FIX : when X has a single column, `phenotype[, 2:ncol(phenotype)]` drops to a vector and the
# matrices come back without colnames, hence the recovery below, now shared by the three.
pheno_names <- colnames(phenotype)[2:ncol(phenotype)]
named_matrix <- function(m) {
  if (is.null(dim(m))) m <- matrix(m, ncol = 1)
  if (is.null(colnames(m))) colnames(m) <- pheno_names
  rownames(m) <- colnames(genotype)
  m
}
pvalues <- named_matrix(asso.lffm$calibrated.pvalue)
raw_pvalues <- named_matrix(asso.lffm$pvalue)
effect_sizes <- named_matrix(asso.lffm$B)
scores <- asso.lffm$score
gif <- asso.lffm$gif
if (is.null(names(gif))) names(gif) <- pheno_names


####### ALL P-VALUES ####
df_all <- data.frame(
  kmer = rownames(pvalues),  # Ajoute les kmer comme colonne
  pvalues  # Ajoute toutes les colonnes de pvalues (group, Dim1, Dim2, etc.)
)
colnames(df_all)[1] <- "sequence"

# the calibrated pvalues keep the bare phenotype name, because merge_method.R reads every column
# that is not sequence/bedname/segment_nb as a phenotype to correct. The two blocks added next to
# them are prefixed, and merge_method.R skips those prefixes: a column corrected by mistake would
# produce outliers that mean nothing. `pheno_cols` is read back from the data.frame rather than
# from the matrix, because data.frame() rewrites a name that is not syntactic and the prefixed
# columns have to carry the same spelling.
pheno_cols <- colnames(df_all)[-1]
df_raw <- as.data.frame(raw_pvalues)
colnames(df_raw) <- paste0("raw_pvalue_", pheno_cols)
df_effect <- as.data.frame(effect_sizes)
colnames(df_effect) <- paste0("effect_size_", pheno_cols)
df_all <- cbind(df_all, df_raw, df_effect)

# Supprimer les noms de lignes pour éviter la colonne d'index numérique
rownames(df_all) <- NULL
# Write all p-values to output file (tab-separated)

filename_vector <- rep(c(bedname),times=(length(df_all$sequence)))
segment_vector <- rep(c(segment_nb),times=(length(df_all$sequence)))
df_all <- df_all %>% mutate(filename_vector, segment_vector, .after=sequence)
names(df_all) <- gsub("filename_vector", "bedname", names(df_all))
names(df_all) <- gsub("segment_vector", "segment_nb", names(df_all))
write.table(df_all,
            file= out,
            quote = FALSE,
            col.names = TRUE,
            row.names = FALSE,
            sep = "\t"
            )

#### GENOMIC INFLATION FACTOR ####
# one scalar per phenotype and per segment, so it has no place in the per-kmer table: written on
# every line it would be a constant column over a hundred thousand kmers.
if (is.null(gif_out)) {
  gif_out <- if (grepl("_pvalues\\.csv$", out)) sub("_pvalues\\.csv$", "_gif.tsv", out) else paste0(out, "_gif.tsv")
}
write.table(data.frame(bedname = bedname,
                       segment_nb = segment_nb,
                       phenotype = names(gif),
                       gif = as.numeric(gif)),
            file = gif_out,
            quote = FALSE,
            col.names = TRUE,
            row.names = FALSE,
            sep = "\t"
            )

#### GENERATE DIAGNOSTIC PLOTS (IF REQUESTED) ####
if (plot) {
  # one line per kmer AND per phenotype: `pvalues` has one column per phenotype, and flattening
  # it with as.vector() used to pile every phenotype into the same cloud
  df_plots <- data.frame(
    kmer = rep(rownames(pvalues), times = ncol(pvalues)),
    index = rep(seq_len(nrow(pvalues)), times = ncol(pvalues)),
    phenotype = rep(colnames(pvalues), each = nrow(pvalues)),
    pvalue = as.vector(pvalues)
  )
  df_plots <- df_plots[!is.na(df_plots$pvalue), ]

  # QQ Plot: the observed pvalues have to be sorted inside each phenotype before they are put in
  # front of the quantiles of the uniform distribution, which ppoints() gives sorted. Without the
  # sort the two are paired in the order of the kmers and the plot means nothing.
  df_qq <- df_plots %>%
    group_by(phenotype) %>%
    arrange(pvalue, .by_group = TRUE) %>%
    mutate(observed = -log10(pvalue), expected = -log10(ppoints(n()))) %>%
    ungroup()
  p_qq <- ggplot(df_qq, aes(expected, observed)) +
    geom_point(alpha = 0.5, color = "blue") +
    geom_abline(slope = 1, intercept = 0, color = "red", linewidth = 1) +
    facet_wrap(~ phenotype) +
    labs(title = "QQ Plot of P-values", x = "Expected -log10(p)", y = "Observed -log10(p)") +
    theme_minimal()

  # Manhattan Plot, one panel per phenotype as well: the kmer index only makes sense inside one
  df_manhattan <- df_plots
  df_manhattan$significant <- ifelse(df_manhattan$pvalue < alpha, "Significant", "Not significant")
  df_manhattan$significant <- factor(df_manhattan$significant, levels = c("Not significant", "Significant"))
  p_manhattan <- ggplot(df_manhattan, aes(index, -log10(pvalue), color = significant)) +
    geom_point(alpha = 0.7, size = 2) +
    geom_hline(yintercept = -log10(alpha), color = "red", linetype = "dashed", linewidth = 1) +
    facet_wrap(~ phenotype) +
    labs(title = "Manhattan Plot of P-values", x = "Kmer Index", y = "-log10(p-value)", color = "Significance") +
    scale_color_manual(values = c("Not significant" = "grey", "Significant" = "red")) +
    theme_minimal() +
    theme(legend.position = "top")

  # Save plots
  ggsave(paste0(gsub("(^.*)\\..*$", "\\1", out), "_qqplot.png"), p_qq, width = 8, height = 6, dpi = 300)
  ggsave(paste0(gsub("(^.*)\\..*$", "\\1", out), "_manhattan.png"), p_manhattan, width = 12, height = 6, dpi = 300)
}