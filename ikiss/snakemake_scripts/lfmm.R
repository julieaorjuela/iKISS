# Title     : LFMM Analysis with Randomly Selected Kmers
# Objective : Perform LFMM (Latent Factor Mixed Model) analysis using randomly selected kmers
#             from BED/BIM/FAM files and phenotype data
# Authors   : Julie Orjuela and Tram VI - UMR DIADE IRD
# Modified by: Hiba El-Moustansiri
# Created on: 20/10/2022
# Last updated: 24/07/2026

# This script performs LFMM analysis on a subset of random kmers from PLINK BED/BIM/FAM files,
# using phenotype data. It detects significant kmers associated with phenotypic traits,
# corrects for multiple testing, and outputs results and diagnostic plots.

#### LOAD REQUIRED PACKAGES ####
# Suppress package startup messages for cleaner output
suppressPackageStartupMessages(library("optparse"))  # For command line argument parsing
suppressPackageStartupMessages(library(Biostrings))  # For biological sequence handling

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
              help = "Output path for significant kmers with p-values"),

  make_option(c("-k", "--kmerList"),
              type = "character",
              default = NULL,
              help = "File containing list of kmers to analyze"),

  make_option(c("-p", "--phenoFile"),
              type = "character",
              default = NULL,
              help = "Phenotype file containing trait measurements"),

  make_option(c("-x", "--pcaAxes"),
              type = "integer",
              default = 2,
              help = "Number of PCA axes to use (default: 2)"),

  make_option(c("-c", "--correction"),
              type = "character",
              default = "FDR",
              help = "Multiple testing correction method (FDR, BONFERONNI, or BH)"),

  make_option(c("-f", "--alpha"),
              type = "double",
              default = 0.1,
              help = "Significance threshold for outlier detection (default: 0.1)"),

  make_option(c("--plot"),
              type = "character",
              default = "FALSE",
              help = "Generate LFMM diagnostic plots if TRUE")
)

##### PARSE COMMAND LINE ARGUMENTS #####
# Create parser and get arguments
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
nb_axes_pca <- myArgs$pcaAxes
correction <- myArgs$correction
alpha <- myArgs$alpha
plot <- myArgs$plot
#
# bed <- "/home/orjuela/Documents/2025/TEST_IKISS/ikiss_OUTPUT/3.TABLE2BED/output_file.0.bed"
# bim <- "/home/orjuela/Documents/2025/TEST_IKISS/ikiss_OUTPUT/3.TABLE2BED/output_file.0.bim"
# fam <- "/home/orjuela/Documents/2025/TEST_IKISS/ikiss_OUTPUT/3.TABLE2BED/output_file.0.fam"
# out <- "output_file.0_1_LFMM_outliers.csv"
# kmer_list <- "/home/orjuela/Documents/2025/TEST_IKISS/ikiss_OUTPUT/5.RANGES/output_file.0/1.txt"
# phenotype_file <- "/home/orjuela/Documents/2025/TEST_IKISS/ikiss_OUTPUT/6.LFMM_PHENO/PCA_from_phenotype.csv"
# nb_axes_pca <- 1
# correction <- "FDR"
# alpha <- 0.05
# plot <- F
#

# Validate required parameters
if (is.null(bed)) stop("BED file must be provided. Use '--help' for usage information.")
if (is.null(bim)) stop("BIM file must be provided. Use '--help' for usage information.")
if (is.null(fam)) stop("FAM file must be provided. Use '--help' for usage information.")
if (is.null(phenotype_file)) stop("Phenotype file must be provided. Use '--help' for usage information.")

#### LOAD ADDITIONAL REQUIRED PACKAGES ####
library("BEDMatrix")  # Efficient handling of PLINK BED files
library("lfmm")       # Latent Factor Mixed Models package
library("rlist")      # List manipulation utilities
library("stringr")    # String manipulation functions
library('qvalue')     # Q-value calculation for FDR control
library('tidyr')      # For data reshaping (e.g., pivot_wider)
library('dplyr')      # For data manipulation
library('ggplot2')    # For advanced plotting


# Extract base name from BED file (without extension)
base_name <- gsub("(^.*)\\..*$", "\\1", bed)
# Build suffix with correction method and alpha (as percentage)
correction_suffix <- paste0(correction,"-",alpha)
# Build final output filenames
#out <- paste0(base_name, ".", nb_axes_pca, "_LFMM_outliers_", correction_suffix, ".csv")
#out_piled <- paste0(base_name, ".", nb_axes_pca, "_LFMM_outliers_", correction_suffix, "_wide.csv")
#out_all <- paste0(base_name, ".", nb_axes_pca, "_LFMM_pvalues_", correction_suffix, ".csv")

out_piled <- str_replace(out, "_outliers.csv", "_outliers_piled.csv")
out_all <- str_replace(out, "_outliers.csv", "_pvalues.csv")

# finding suffix of _outliers.csv file
short_segment_name <- sub(pattern = "(.*)_LFMM_outliers.csv", replacement = "\\1", basename(out))
ss <- str_split(short_segment_name, "_")
short_bed_name <- paste (ss[[1]][1],"_",ss[[1]][2], sep = "")
segment_nb <- ss[[1]][3]

# Set random seed for reproducibility
set.seed(987654321)

#### READ AND PROCESS SAMPLE INFORMATION ####
# Read sample information from FAM file
file_to_pop <- read.delim(fam, sep = ' ', header = FALSE)
# Get number of samples from FAM file
nb_samples <- length(file_to_pop[[1]])

#### PROCESS PHENOTYPE DATA ####
# Phenotype data contains z-scores for individuals with available phenotypic measurements
phenotype <- read.delim(phenotype_file, sep = '\t', header = TRUE)
# Remove any rows with missing values
phenotype <- na.omit(phenotype)

#### PROCESS GENOTYPE DATA ####
# Genotypes represent presence/absence matrix of kmers
# Create BEDMatrix object from BED file
bed <- BEDMatrix(bed, simple_names = TRUE)
# Read list of kmers to analyze
kl <- scan(kmer_list)
# Subset BEDMatrix to include only selected kmers
genotype <- bed[1:nb_samples, sort(kl)]
# Further subset to include only samples present in phenotype data
genotype_reduit <- genotype[which(rownames(genotype) %in% phenotype[,1]),]

#### PERFORM LFMM ANALYSIS ####
# The ridge_lfmm function returns:
# - U: latent variable score matrix
# - V: latent variable loading matrix
# - B: effect sizes for all SNPs
# Results can be used for association studies

# Run LFMM model
mod.lfmm <- lfmm_ridge(Y = genotype_reduit,
                      X = phenotype[,2:ncol(phenotype)],
                      K = nb_axes_pca)

# Perform association tests
asso.lffm <- lfmm_test(Y = genotype_reduit,
                      X = phenotype[,2:ncol(phenotype)],
                      lfmm = mod.lfmm,
                      calibrate = "gif")

# Extract results
pvalues <- asso.lffm$calibrated.pvalue
scores <- asso.lffm$score

#### DETECT SIGNIFICANT OUTLIERS ####
# Initialize list to store outliers for each phenotype/climatic variable
outliers_list <- list()

# Loop through each phenotype column to detect and store significant kmers
for (col_name in colnames(pvalues)) {
  col_pvalues <- pvalues[, col_name]

  # Apply multiple testing correction
  if (correction == "BONFERONNI") {
    padj <- p.adjust(col_pvalues, method = "bonferroni")
  } else if (correction == "BH") {
    padj <- p.adjust(col_pvalues, method = "BH")
  } else if (correction == "FDR") {
    padj <- p.adjust(col_pvalues, method = "fdr")
  }

  # Identify significant kmers (outliers)
  outliers <- which(padj < alpha)

  # Store outliers if any found
  if (length(outliers) > 0) {
    outliers_list[[col_name]] <- data.frame(
      kmer = rownames(pvalues)[outliers],
      phenotype = col_name,
      pvalue = col_pvalues[outliers],
      stringsAsFactors = FALSE
    )
  }
}

# Combine all outliers into single dataframe
final_outliers <- do.call(rbind, outliers_list)
colnames(final_outliers)[1] <- "sequence"
##### PILED
# Write significant kmers to output file
write.table(final_outliers,
          file = out_piled,
          row.names = FALSE,
          col.names = TRUE,
          quote = FALSE,
          sep = "\t"
)

# Reshape to wide format
final_outliers_wide <- final_outliers %>%
  pivot_wider(
    names_from = phenotype,
    values_from = pvalue)


##### OUTLIERS on mode WIDE : PBM

# getting a output name to rescue pvalues and scores
# doing a vector including original file bed and segment name
#filename_vector <- rep(c(short_bed_name),times=(length(final_outliers_wide$sequence)))
#segment_vector <- rep(c(segment_nb),times=(length(final_outliers_wide$sequence)))
#final_outliers_wide <- final_outliers_wide %>% mutate(filename_vector, segment_vector, .after=sequence)

# Write wide format output file (tab-separated)
# write.table(
#   final_outliers_wide,
#   file = out,
#   sep = "\t",
#   row.names = FALSE,
#   col.names = TRUE,
#   quote = FALSE,
#   na = "NA"
# )

####### ALL P-VALUES ####
# Prepare all p-values for output
df_all <- data.frame(
  kmer = rownames(pvalues),  # Ajoute les kmer comme colonne
  pvalues  # Ajoute toutes les colonnes de pvalues (group, Dim1, Dim2, etc.)
)
colnames(df_all)[1] <- "sequence"

# Supprimer les noms de lignes pour éviter la colonne d'index numérique
rownames(df_all) <- NULL
# Write all p-values to output file (tab-separated)

filename_vector <- rep(c(short_bed_name),times=(length(df_all$sequence)))
segment_vector <- rep(c(segment_nb),times=(length(df_all$sequence)))
df_all <- df_all %>% mutate(filename_vector, segment_vector, .after=sequence)
names(df_all) <- gsub("filename_vector", "bedname", names(df_all))
names(df_all) <- gsub("segment_vector", "segment_nb", names(df_all))
write.table(df_all,
            file= out_all,
            quote = FALSE,
            col.names = TRUE,
            row.names = FALSE,
            sep = "\t"
            )

#### ALL PVALUES ONLY ON OUTLIERS
df_outliers_all_pvalues <- inner_join(final_outliers_wide[1],df_all, by="sequence")
colnames(df_outliers_all_pvalues)[1] <- "sequence"

write.table(
  df_outliers_all_pvalues,
  file = out,
  sep = "\t",
  row.names = FALSE,
  col.names = TRUE,
  quote = FALSE,
  na = "NA"
)


#### GENERATE DIAGNOSTIC PLOTS (IF REQUESTED) ####
if (plot) {
  # QQ Plot
  observed <- -log10(as.vector(pvalues))
  expected <- -log10(ppoints(length(observed)))
  df_qq <- data.frame(observed, expected)
  p_qq <- ggplot(df_qq, aes(expected, observed)) +
    geom_point(alpha = 0.5, color = "blue") +
    geom_abline(slope = 1, intercept = 0, color = "red", linewidth = 1) +
    labs(title = "QQ Plot of P-values", x = "Expected -log10(p)", y = "Observed -log10(p)") +
    theme_minimal()

  # Manhattan Plot
  df_manhattan <- data.frame(
    kmer = rownames(pvalues),
    pvalue = as.vector(pvalues),
    index = 1:nrow(pvalues)
  )
  df_manhattan$significant <- ifelse(df_manhattan$pvalue < alpha, "Significant", "Not significant")
  df_manhattan$significant <- factor(df_manhattan$significant, levels = c("Not significant", "Significant"))
  p_manhattan <- ggplot(df_manhattan, aes(index, -log10(pvalue), color = significant)) +
    geom_point(alpha = 0.7, size = 2) +
    geom_hline(yintercept = -log10(alpha), color = "red", linetype = "dashed", linewidth = 1) +
    labs(title = "Manhattan Plot of P-values", x = "Kmer Index", y = "-log10(p-value)", color = "Significance") +
    scale_color_manual(values = c("Not significant" = "grey", "Significant" = "red")) +
    theme_minimal() +
    theme(legend.position = "top")

  # Save plots
  ggsave(paste0(gsub("(^.*)\\..*$", "\\1", out), "_qqplot.png"), p_qq, width = 8, height = 6, dpi = 300)
  ggsave(paste0(gsub("(^.*)\\..*$", "\\1", out), "_manhattan.png"), p_manhattan, width = 12, height = 6, dpi = 300)
}