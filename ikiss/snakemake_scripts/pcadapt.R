# Title     : PCAdapt
# Objective : run pcadapt on a segment of kmers and write the pvalues of every kmer.
#             Outliers are selected afterwards by merge_method.R, with a multiple testing
#             correction over all the kmers (genome-wide), not segment by segment.
# Created by: Julie Orjuela UMR DIADE IRD
# Created on: 26/10/2021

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
              help = "Path of the pvalues file (tsv) written for all kmers of the segment"),
  make_option(c("-k", "--kmerList"),
              type = "character",
              default = NULL,
              help = "kmer list (kmer numbers in the bed) of the segment"),
  make_option(c("-x", "--pcaAxes"),
              type = "integer",
              default = 2,
              help = "axes in PCA, 2 by default"),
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
              help = "generates pcadapt plots")
)

##### RETRIEVEING PARAMS from optparse #####
myArgs <- parse_args(
  OptionParser(usage = "%prog [options]", option_list = option_list,
               description = "run PCAdapt R package over a segment of kmers of a bed+bim+fam file"))

bed <- myArgs$bedFile
bim <- myArgs$bimFile
fam <- myArgs$famFile
out <- myArgs$outFilePath
kmer_list <- myArgs$kmerList
nb_axes_pca <- myArgs$pcaAxes
bedname <- myArgs$bedname
segment_nb <- myArgs$segment
plot <- as.logical(myArgs$plot)

# controling parametters
for (arg in c("bedFile", "bimFile", "famFile", "outFilePath", "kmerList", "bedname", "segment")) {
  if (is.null(myArgs[[arg]])) stop(paste0("--", arg, " must be provided. Run program with '--help' for more info on usage."))
}

# loading R packages
suppressPackageStartupMessages(library("BEDMatrix"))
suppressPackageStartupMessages(library("pcadapt"))
suppressPackageStartupMessages(library("stringr"))

# reading samples file from FAM file, population is the 6th column
file_to_pop = read.delim(fam, sep = ' ', header = FALSE)
poplist.names <- unlist(file_to_pop[6])

# simple_names: kmer sequence as column name, without the allele suffix "_0"
m <- BEDMatrix(bed, simple_names = TRUE)

########################## PCA ##############################
# kmer numbers of the segment
kmer_names_list <- sort(scan(kmer_list, quiet = TRUE))
s <- m[, kmer_names_list]
pca <- read.pcadapt(s, type = "lfmm")

pcadapt <- pcadapt(input = pca, K = nb_axes_pca)
pcadapt_cw <- pcadapt(pca, K = nb_axes_pca, method = "componentwise")

########################## PLOTS ##############################
# one png per plot (the html report cannot show a pdf inline)
plot_file <- function(suffix) str_replace(out, "_pvalues.csv", paste0("_", suffix, ".png"))
save_plot <- function(suffix, expression) {
    png(filename = plot_file(suffix), width = 2400, height = 1800, res = 300)
    result <- expression()
    # pcadapt plots are ggplot objects: they only draw when printed, and a device with nothing
    # drawn writes no file at all
    if (inherits(result, "ggplot") || inherits(result, "gg")) print(result)
    dev.off()
}
if (plot) {
    ### projection of the samples onto PC1 and PC2
    save_plot("scores", function() plot(pcadapt, option = "scores", i = 1, j = 2, pop = poplist.names))
    ### A Manhattan plot displays −log10 of the p-values.
    save_plot("manhattan", function() plot(pcadapt, option = "manhattan", i = 1, j = 2))
    ### The user can also check the expected uniform distribution of the p-values using a Q-Q plot
    save_plot("qqplot", function() plot(pcadapt, option = "qqplot", i = 1, j = 2))
    ### An histogram of p-values confirms that most of the p-values follow an uniform distribution.
    ### The excess of small p-values indicates the presence of outliers.
    save_plot("pvalues_hist", function() hist(pcadapt$pvalues, xlab = "p-values", main = NULL, breaks = 50, col = "orange"))
    ### The presence of outliers is also visible when plotting a histogram of the test statistic 𝐷𝑗.
    save_plot("stat_distribution", function() plot(pcadapt, option = "stat.distribution"))
    save_plot("stat_distribution_by_pc", function() plot(pcadapt_cw, option = "stat.distribution", K = nb_axes_pca))
}

########################## PVALUES ##############################
## pvalue: global test over the K PCs, used by merge_method.R to select outliers
## PC: principal component the most correlated with each kmer (get.pc)
## pvalue.PC1..PCK: componentwise pvalues, informative only
kmer_pc <- get.pc(pcadapt, seq_len(ncol(s)))
pvalues_cw <- matrix(pcadapt_cw$pvalues, ncol = nb_axes_pca)
colnames(pvalues_cw) <- paste0("pvalue.PC", seq_len(nb_axes_pca))

df <- data.frame(sequence = colnames(s),
                 bedname = bedname,
                 segment_nb = segment_nb,
                 kmer_number = kmer_names_list,
                 pvalue = pcadapt$pvalues,
                 PC = kmer_pc$PC,
                 pvalues_cw,
                 check.names = FALSE)
write.table(df, out, quote = FALSE, sep = "\t", row.names = FALSE)

### Writing scores in a file
filescores <- str_replace(out, "_pvalues.csv", "_scores.csv")
write.table(pcadapt$scores, filescores, quote = FALSE, sep = "\t")
