# Title     : SNMF
# Objective : run snmf by using kmers selected randomly
# Created by: Tram VI and modify by Julie Orjuela UMR DIADE IRD
# Created on: 01/2024

#### Loading required packages #####
suppressPackageStartupMessages(library("optparse"))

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
              help = "Path where significant kmers with pvalue will be written."),
  make_option(c("-k", "--kmerList"),
              type = "character",
              default = NULL,
              help = "kmer list"),
  make_option(c("-c", "--correction"),
              type = "character",
              default = "FDR",
              help = "correction method to extrac kmers outliers"),
  make_option(c("-f", "--alpha"),
              type = "double",
              default = 0.1,
              help = "alpha cutoff for outlier detection")
)

##### RETRIEVING PARAMS from optparse #####
myArgs <- parse_args(
  OptionParser(usage = "%prog [options]", option_list = option_list,
               description = "run SNMF R package over a subset of random kmers and a bed+bim+fam file"))

# assign parameter values
bed <- myArgs$bedFile
bim <- myArgs$bimFile
fam <- myArgs$famFile
out <- myArgs$outFilePath
kmer_list <- myArgs$kmerList
correction <- myArgs$correction
alpha <- myArgs$alpha

# controling parametters
if (is.null(bed)) stop("bed file must be provided. Run program with '--help' for more info on usage.")
if (is.null(bim)) stop("bim file must be provided. Run program with '--help' for more info on usage.")
if (is.null(fam)) stop("fam file must be provided. Run program with '--help' for more info on usage.")

# loading R packages
library("BEDMatrix")
library("lfmm")
library("rlist")
library("stringr")
library('qvalue')
library('LEA')
library('tidyr')

set.seed(987654321)

# reading samples file from FAM file
file_to_pop = read.delim(fam, sep = ' ', header = FALSE)
# get nb of samples from samples.txt
nb_samples = length(file_to_pop[[1]])

### read a random kmer set
matrix <- BEDMatrix(bed, simple_names = T)
kl <- scan(kmer_list)
# reduction de la matrix bedmatrix
genotype = matrix[, sort(kl)]

### run snmf on the randomly selected kmer set
############# SNMF ##############
snmf_dir <- file.path(".", "snmf")
dir.create(snmf_dir, showWarnings = F)
geno_file <- file.path(snmf_dir, "kmer.geno")
write.geno(genotype, geno_file)

snmf_kmer <- snmf(geno_file, K = 1:10, CPU = 2, repetitions = 10, project = "new", entropy = T, seed = 987654321)
# plot c# plot cross-entropy criterion for all runs in the snmf project
plot(snmf_kmer, pch = 16)

## best k = 5
## choose best run based on cross entropy
k <- 5
best_run <- which.min(cross.entropy(snmf_kmer, K = k))

## plot ancestry proportion
ind_order_kmer <- LEA::barchart(snmf_kmer, K = k, run = best_run, plot = F)
kmer_ref_prop <- as.data.frame(Q(snmf_kmer, K = k, run = best_run))
kmer_ref_prop$Label <- paste(file_to_pop[,1], file_to_pop[,6], sep = "_")
#kmer_ref_prop$prior <- factor(af_sample$phenotype_value, levels = c("OG"))
kmer_ref_prop <- pivot_longer(kmer_ref_prop, cols = V1:V5, names_to = "ancestry", values_to = "proportion")

## rename ancestry
repre <- kmer_ref_prop %>% group_by(ancestry) %>% arrange(desc(proportion)) %>% slice_head(n = 1) %>% slice_tail(n = 1)

kmer_ref_prop$Label <- factor(kmer_ref_prop$Label, levels = unique(kmer_ref_prop$Label)[ind_order_kmer$order], ordered = F)
kmer_ref_prop$ancestry <- sapply(kmer_ref_prop$ancestry, function(i) repre$prior[repre$ancestry == i], USE.NAMES = F)

## structure barplot
ggplot(kmer_ref_prop) +
  geom_col(aes(x = Label, y = proportion, fill = ancestry), position = position_stack(), width = .95, size = 0) +
  # scale_fill_viridis_d(end = .9)+
  scale_fill_manual(values = turbo(5)) +
  scale_x_discrete(expand = c(0,0)) +
  scale_y_continuous(expand = c(0, 0)) +
  ylab("Ancestry proportion")  +
  theme_minimal() +
  theme(
    axis.text.x = element_text(angle = 90, size = 10, hjust = 1),
    axis.title.y = element_text(size = 12),
    # axis.title.x = element_blank(),
    legend.text = element_text(size = 12),
    legend.title = element_text(size = 12),
    legend.key.size = unit(5, "mm"),
    axis.ticks.y = element_line(size = .1),
    axis.text.y = element_text(size = 8),
    panel.spacing = unit(2, "mm"),
    # strip.text.x = element_text(angle = 90, size = 10, hjust = 1)
    )
