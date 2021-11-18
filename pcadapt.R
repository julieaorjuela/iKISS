# Title     : PCAdapt
# Objective : run pcadapt by using kmers selected randomly
# Created by: Julie Orjuela UMR DIADE IRD
# Created on: 26/10/2021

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
  make_option(c("-n", "--nbSamples"),
              type = "character",
              default = NULL,
              help = "sample number")
)

##### RETRIEVEING PARAMS from optparse #####
myArgs <- parse_args(
  OptionParser(usage = "%prog [options]", option_list = option_list,
               description = "run PCAdapt R package over a subset of random kmers and a bed+bim+fam file"))

# Assign parameter values
bed <- myArgs$bedFile
bim <- myArgs$bimFile
fam <- myArgs$famFile
out <- myArgs$outFilePath
nb_samples <- myArgs$nbSamples
kmer_list <- myArgs$kmerList

# controling parametters
if(is.null(out)) out <- paste0(gsub("(^.*)\\..*$", "\\1", bedFile), "_pca.csv")
if (is.null(bed)) stop("bed file must be provided. Run program with '--help' for more info on usage.")
if (is.null(bim)) stop("bim file must be provided. Run program with '--help' for more info on usage.")
if (is.null(fam)) stop("fam file must be provided. Run program with '--help' for more info on usage.")
if (is.null(nb_samples)) stop("give samples number. Run program with '--help' for more info on usage.")


# loading R packages
library("BEDMatrix")
library("pcadapt")
library("seqRFLP")
library("stringr")

# Create a BEDMatrix object the example .bed file
m <- BEDMatrix(bed, simple_names = TRUE)

########################## PCA ##############################
# Extraction of random kmers found in segment file
#klist = sort(ceiling(runif(5000, -1, 10000000)), decreasing = FALSE)
kl <- scan(kmer_list, sep = " ", what = list(NULL, name = integer()))

# data table containing random kmers
s = m[1:nb_samples, kl$name]

# PCA
filename <- read.pcadapt(s, type = "lfmm")
x = pcadapt(input = filename, K = 2)

# summary
summary(x)
# giving groups with names ************************************
#poplist.names <- c(rep("BARTHII", 81), rep("GLAB", 147 ))

########################## PLOTS ##############################
# Screen plot
fileplot <- str_replace(out, ".csv", ".rplot")
pdf(file=fileplot)
plot(x, option = "screeplot")
### A Manhattan plot displays −log10 of the p-values.
plot(x , option = "manhattan")
### The user can also check the expected uniform distribution of the p-values using a Q-Q plot
plot(x, option = "qqplot")
### An histogram of p-values confirms that most of the p-values follow an uniform distribution.
### The excess of small p-values indicates the presence of outliers.
hist(x$pvalues, xlab = "p-values", main = NULL, breaks = 50, col = "orange")
### The presence of outliers is also visible when plotting a histogram of the test statistic 𝐷𝑗.
plot(x, option = "stat.distribution")


########################## LOADINGS ##############################
x_cw <- pcadapt(filename, K = 2, method = "componentwise")
summary(x_cw$pvalues)
plot(x_cw, option = "stat.distribution", K = 2)
dev.off()

# showing loadings, recovey pvalues matrix
length(x_cw$pass)

################## CUTOFF OUTLIER SELECTION ##############################
#### q-values
if (!requireNamespace("BiocManager", quietly = TRUE))
  install.packages("BiocManager")
library(qvalue)

#### Benjamini-Hochberg Procedure lower than 5%: OUI
padj <- p.adjust(x$pvalues,method="BH")
alpha <- 0.05
outliersBH0.05 <- which(padj < alpha)
length(outliersBH0.05)

### Association between PCs and outliers
snp_pc <- get.pc(x, outliersBH0.05)

print("============>>>")
print(snp_pc)

### Récuperer la sequence des kmers sous selection
#snp_pc$SNP <- apply(snp_pc, FUN = function(x){col[as.numeric(x[1])]}, MARGIN = 1)

### Writing outlier file
write.csv(snp_pc, out)

# TODO : samples names into PCA
# TODO : recuperer la seq du kmer sous selection
# TODO : ajouter le nom du fichier initial au nom du kmer