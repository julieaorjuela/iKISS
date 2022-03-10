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
  make_option(c("-s", "--samplesFile"),
              type = "character",
              default = NULL,
              help = "samples file")
)

##### RETRIEVEING PARAMS from optparse #####
myArgs <- parse_args(
  OptionParser(usage = "%prog [options]", option_list = option_list,
               description = "run PCAdapt R package over a subset of random kmers and a bed+bim+fam file"))

# assign parameter values
bed <- myArgs$bedFile
bim <- myArgs$bimFile
fam <- myArgs$famFile
out <- myArgs$outFilePath
samples_file <- myArgs$samplesFile
kmer_list <- myArgs$kmerList

# controling parametters
if(is.null(out)) out <- paste0(gsub("(^.*)\\..*$", "\\1", bedFile), "_pca.csv")
if (is.null(bed)) stop("bed file must be provided. Run program with '--help' for more info on usage.")
if (is.null(bim)) stop("bim file must be provided. Run program with '--help' for more info on usage.")
if (is.null(fam)) stop("fam file must be provided. Run program with '--help' for more info on usage.")
if (is.null(samples_file)) stop("give samples file to PCAdapt. Run program with '--help' for more info on usage.")

# loading R packages
library("BEDMatrix")
library("pcadapt")
library("seqRFLP")
library("stringr")
library(qvalue)

# reading samples file from FAM file
file_to_pop = read.delim(fam, sep = ' ', header = FALSE)
#print ("---filetopop--")
print (file_to_pop)

# get nb of samples from samples.txt
nb_samples = length(file_to_pop[[1]])
#print ("---nbsamples--")
print (nb_samples)
# giving groups with names
samplelist.names <- unlist(file_to_pop[1])  #convert a row from a dataframe into a horizontal vector ! thanks @yves!
poplist.names <- unlist(file_to_pop[6])

#print ("--samplelistnames---")
#print (samplelist.names)
#print ("---poplistnames--")
#print (poplist.names)

# create a BEDMatrix object the example .bed file
#m <- BEDMatrix(bed, n = NULL, p = NULL,  simple_names = FALSE)
m <- BEDMatrix(bed)

########################## PCA ##############################
# extraction of random kmers found in segment file
#klist = sort(ceiling(runif(5000, -1, 10000000)), decreasing = FALSE)
#kl <- scan(kmer_list, sep = " ", what = list(NULL, name = integer()))
kl <- scan(kmer_list)

#print ("-------------------")
#print("kmers in segment :")
#print (kl)
#print ("-------------------")


# data table containing random kmers (extraction by kmer name (number)
#kmer_names_list=sort(kl$name) # kmer number by segment
#s = m[1:nb_samples, sort(kl$name)]
kmer_names_list=sort(kl) # kmer number by segment
s = m[1:nb_samples, sort(kl)]

#print ("------s-------------")
#print (s)
#print ("-------------------")

# PCA
acp <- read.pcadapt(s, type = "lfmm")
pcadapt = pcadapt(input = acp, K = 2)
# summary PCA
#print ("-------------------")
#print (" summary pcadapt ")
summary(pcadapt)
#print ("-------------------")
#str(pcadapt)

########################## PLOTS ##############################
# Screen plot
fileplot <- str_replace(out, ".csv", ".rplot.pdf")
pdf(file=fileplot)
#plot(pcadapt, option = "screeplot")
### score plot
plot(pcadapt, option = "scores", i = 1, j = 2, pop = poplist.names)
#plot(pcadapt, option = "scores", i = 1, j = 2, pop = samplelist.names)
### A Manhattan plot displays −log10 of the p-values.
plot(pcadapt , option = "manhattan", i=1, j=2)
### The user can also check the expected uniform distribution of the p-values using a Q-Q plot
plot(pcadapt, option = "qqplot", i=1, j=2)
### An histogram of p-values confirms that most of the p-values follow an uniform distribution.
### The excess of small p-values indicates the presence of outliers.
hist(pcadapt$pvalues, xlab = "p-values", main = NULL, breaks = 50, col = "orange")
### The presence of outliers is also visible when plotting a histogram of the test statistic 𝐷𝑗.
plot(pcadapt, option = "stat.distribution")


########################## LOADINGS ##############################
pcadapt_cw <- pcadapt(acp, K = 2, method = "componentwise")
#print ("-------------------")
#print ("--summary pcadapt_cw (LOADINGS) ")
#summary(pcadapt_cw$pvalues)
#print ("-------------------/n/n")

plot(pcadapt_cw, option = "stat.distribution", K = 2)
dev.off()

# showing loadings, recovery pvalues matrix
length(pcadapt_cw$pass)

#print ("scores::::::::::")
#print(pcadapt_cw$scores)

################## CUTOFF OUTLIER SELECTION ##############################

#### Benjamini-Hochberg Procedure lower than 5%: OUI
padj = p.adjust(pcadapt$pvalues,method="BH")
alpha = 0.05
outliersBH0.05 = which(padj < alpha)
length(outliersBH0.05)

### Association between PCs and outliers
snp_pc = get.pc(pcadapt, outliersBH0.05)

####### recovey pvalues matrix !!!
# getting a output name to rescue pvalues and scores
filepvalues = str_replace(out, ".csv", ".pvalues")
filescores = str_replace(out, ".csv", ".scores")

# finding suffix of bed file
shortbedname = sub(pattern = "(.*)\\..*bed$", replacement = "\\1", basename(bed))
# doing a vector including original file bed name
filename_vector = rep(c(shortbedname),times=(length(colnames(acp))))
# doing a dataframe containing the sequence of kmer, number and file origin as well as pvalues info, use to output
df = data.frame(filename_vector, kmer_names_list, colnames(acp), pcadapt_cw$pvalues )
# changing names to col of df
names(df) = c("bedname","kmer_number","sequence","pvalue.X1","pvalue.X2")
# changing names to col of snp_pc
names(snp_pc) = c("kmer_number","PC")

#mergedf <- merge(df, snp_pc , by="kmer_number", all = TRUE)
#head(mergedf)
#tail(mergedf)
#summary(mergedf)

### Writing kmer name, sequence and pvalue file from all kmers in segment
write.csv(df, filepvalues)

### Writing outlier file
write.csv(snp_pc, out)

### Writing scores in a file
write.csv(pcadapt$scores, filescores)
