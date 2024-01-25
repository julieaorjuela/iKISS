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
  make_option(c("-s", "--sample"),
              type = "character",
              help = "sample information"),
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
              help = "project name to save R snmf object")
)

myArgs <- parse_args(
OptionParser(usage = "%prog [options]", option_list = option_list,
               description = "run SNMF R package over a subset of random kmers and a bed bim fam file")
               )

# assign parameter values
bed <- myArgs$bedFile
kmer_list <- myArgs$kmerList
samples <- myArgs$sample
out <- myArgs$outFilePath
kmin <- myArgs$kmin
kmax <- myArgs$kmax
repetitions <- myArgs$repetitions
threads <- myArgs$threads
name_project <- myArgs$name_project

# controling parametters
if (is.null(bed)) stop("bed file must be provided. Run program with '--help' for more info on usage.")
if (is.null(kmer_list)) stop("kmer list file must be provided. Run program with '--help' for more info on usage.")
if (is.null(samples)) stop("sample file must be provided. Run program with '--help' for more info on usage.")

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
fileplot <- str_replace(out, ".geno", ".snmf.pdf")

pdf(file=fileplot)
# plot cross-entropy criterion of all runs of the project
plot(snmf_kmer, pch = 16, cex = 1.2, col = "lightblue")
# ## choose best run based on cross entropy
k <- 2
best_run <- which.min(cross.entropy(snmf_kmer, K = k))
## plot ancestry proportion
ind_order_kmer <- LEA::barchart(snmf_kmer, K = k, run = best_run, plot = T)
kmer_ref_prop <- as.data.frame(Q(snmf_kmer, K = k, run = best_run))

dev.off()

#kmer_ref_prop$Label <- paste(file_to_pop[,1], file_to_pop[,6], sep = "_")
# #kmer_ref_prop$prior <- factor(af_sample$phenotype_value, levels = c("OG"))
# kmer_ref_prop <- pivot_longer(kmer_ref_prop, cols = V1:V5, names_to = "ancestry", values_to = "proportion")
#
# ## rename ancestry
# repre <- kmer_ref_prop %>% group_by(ancestry) %>% arrange(desc(proportion)) %>% slice_head(n = 1) %>% slice_tail(n = 1)
#
# kmer_ref_prop$Label <- factor(kmer_ref_prop$Label, levels = unique(kmer_ref_prop$Label)[ind_order_kmer$order], ordered = F)
# kmer_ref_prop$ancestry <- sapply(kmer_ref_prop$ancestry, function(i) repre$prior[repre$ancestry == i], USE.NAMES = F)
#
# ## structure barplot
# ggplot(kmer_ref_prop) +
#   geom_col(aes(x = Label, y = proportion, fill = ancestry), position = position_stack(), width = .95, size = 0) +
#   # scale_fill_viridis_d(end = .9)+
#   scale_fill_manual(values = turbo(5)) +
#   scale_x_discrete(expand = c(0,0)) +
#   scale_y_continuous(expand = c(0, 0)) +
#   ylab("Ancestry proportion")  +
#   theme_minimal() +
#   theme(
#     axis.text.x = element_text(angle = 90, size = 10, hjust = 1),
#     axis.title.y = element_text(size = 12),
#     # axis.title.x = element_blank(),
#     legend.text = element_text(size = 12),
#     legend.title = element_text(size = 12),
#     legend.key.size = unit(5, "mm"),
#     axis.ticks.y = element_line(size = .1),
#     axis.text.y = element_text(size = 8),
#     panel.spacing = unit(2, "mm"),
#     # strip.text.x = element_text(angle = 90, size = 10, hjust = 1)
#     )
