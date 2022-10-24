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
              help = "samples file"),
  make_option(c("-x", "--pcaAxes"),
              type = "character",
              default = 2,
              help = "axes in PCA, 2 by default")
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
nb_axes_pca <- strtoi(myArgs$pcaAxes, base=0L)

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
library("qvalue")

# finding suffix of _BH0.05.pcadapt_outliers.csv file
short_segment_name = sub(pattern = "(.*)_BH0.05.pcadapt_outliers.csv", replacement = "\\1", basename(out))
#sub(search_term, replacement_term, string_searched, ignore.case = FALSE, perl = FALSE, fixed = FALSE, useBytes = FALSE)
#print (short_segment_name)
ss = str_split(short_segment_name, "_")
short_bed_name = paste (ss[[1]][1],"_",ss[[1]][2], sep = "")
segment_nb = ss[[1]][3]
#print (short_bed_name)
#print(segment_nb)

# reading samples file from FAM file
file_to_pop = read.delim(fam, sep = ' ', header = FALSE)
#print (file_to_pop)

# get nb of samples from samples.txt
nb_samples = length(file_to_pop[[1]])

# giving groups with names
samplelist.names <- unlist(file_to_pop[1])  #convert a row from a dataframe into a horizontal vector ! thanks @yves!
poplist.names <- unlist(file_to_pop[6])

# create a BEDMatrix object the example .bed file
m <- BEDMatrix(bed)
#print ("====================> BEDMATRIX")
#rownames(m)
#head(colnames(m))

########################## PCA ##############################
# extraction of random kmers found in segment file
kl <- scan(kmer_list)
#print ("====================> KL : random kmers")
#print (head(kl))

# data table containing random kmers (extraction by kmer name (number)
kmer_names_list=sort(kl) # kmer number by segment
print ("====================> KL : random kmers (kmer number)")
print (head(kmer_names_list))

# reduction de la matrix bedmatrix
s = m[1:nb_samples, sort(kl)]
#print(s)
#print ("====================> S ")
#print (head(s))

# PCA with the reduited bedmatrix s
acp <- read.pcadapt(s, type = "lfmm")
#print ("====================> ACP")
#print(str(acp))
#colnames(acp)

# TODO : sortir le nb de axes dans les params du fichier config
pcadapt = pcadapt(input = acp, K = nb_axes_pca)
# summary PCA
# print ("====================> pcadapt SUMMARY")
# summary(pcadapt)

########################## PLOTS ##############################
# Screen plot
fileplot <- str_replace(out, "_outliers.csv", ".rplot.pdf")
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
pcadapt_cw <- pcadapt(acp, K = nb_axes_pca, method = "componentwise")

plot(pcadapt_cw, option = "stat.distribution", K = 2)
dev.off()

# showing loadings, recovery pvalues matrix
length(pcadapt_cw$pass)

################## CUTOFF OUTLIER SELECTION ##############################

#print ("====================> PCADAPT")
# attibutes de l'objet pcadapt
#print (str(pcadapt))

#### Benjamini-Hochberg Procedure lower than 5%: OUI
padj = p.adjust(pcadapt$pvalues,method="BH")

#print ("====================> PADJ")
#print (head(padj))
alpha = 0.05
outliersBH0.05 = which(padj < alpha)
#print ("====================> OUTLIERSBH0.5")
#print (head(outliersBH0.05))
#length(outliersBH0.05)

### Association between PCs and outliers
## get.pc returns a data frame such that each row contains the index of the genetic
## marker and the principal component the most correlated with it. => thanks @tram
snp_pc = get.pc(pcadapt, outliersBH0.05)
#print ("====================> BUGGGGG")
#print(head(snp_pc))
#print(length(snp_pc$SNP))
#print(head(snp_pc$SNP))

#adding kmer name into snp_pc before merge
#print ("====================> KMERS LIST")
#print (colnames(acp)[2])
klist = list()
for (i in 1:length(snp_pc$SNP))
  klist <- append(klist, colnames(acp)[snp_pc$SNP[i]])
  #print (colnames(acp)[snp_pc$SNP[i]])
#print(klist)
#print(length(klist))

snp_pc$klist <- klist
#print(head(snp_pc))

####### recovey pvalues matrix !!!
# getting a output name to rescue pvalues and scores
filepvalues = str_replace(out, "_outliers.csv", "_pvalues.csv")
filescores = str_replace(out, "_outliers.csv", "_scores.csv")

#print ("====================> FILENAME VECTOR AND SEGMENT")
# doing a vector including original file bed and segment name
filename_vector = rep(c(short_bed_name),times=(length(colnames(acp))))
#print(head(filename_vector))
segment_vector = rep(c(segment_nb),times=(length(colnames(acp))))
#print(head(segment_vector))
#print (length(segment_vector))
#print(length(colnames(acp)))
#print(length(pcadapt_cw$pvalues))

# doing a dataframe containing the sequence of kmer, number and file origin as well as pvalues info, use to output
df = data.frame(filename_vector, segment_vector, kmer_names_list, colnames(acp), pcadapt_cw$pvalues )
# changing names to col of df
names(df) = c("bedname", "segment_nb", "kmer_number","sequence","pvalue.X1","pvalue.X2")
#print ("====================> LAST DF OUTLIERS")
#print (head(df))

# changing names to col of snp_pc
#names(snp_pc) = c("kmer_index","PC")
#print ("====================> LAST DF PC")
names(snp_pc) = c("kmer_number","PC", "sequence" )
#print (head(snp_pc))

# merging by sequence
mergedf <- merge(df, snp_pc , by="sequence")
#print ("====================> LAST DF mergedf")
names(mergedf) = c("sequence", "bedname", "segment_nb", "kmer_number","pvalue.X1","pvalue.X2", "kmer_number_index_get.pc", "PC")
#print (head(mergedf))
#print (colnames(mergedf))

### Writing kmer name, sequence and pvalue file from all kmers in segment
write.table(df, filepvalues, quote = FALSE, sep="\t")

### Writing outlier kmers with merged information from df kmer sequence and pvalues
write.table(mergedf, out, quote = FALSE, sep = "\t")

### Writing scores in a file
write.table(pcadapt$scores, filescores, quote = FALSE, sep = "\t")
