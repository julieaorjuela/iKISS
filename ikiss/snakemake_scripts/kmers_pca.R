# Title     : kmers_pca
# Objective : a plain PCA of the samples on one segment of kmers, and the kmers that build its
#             dimensions. Nothing is selected and no test is run here: this is the raw structure
#             the kmers carry, which PCADAPT then looks at the other way round.
# Created by: iKISS

suppressPackageStartupMessages(library("optparse"))

option_list <- list(
  make_option(c("-e", "--bedFile"), type = "character", default = NULL,
              help = "plink bed file of 3.TABLE2BED"),
  make_option(c("-a", "--famFile"), type = "character", default = NULL,
              help = "the fam file next to it, for the names of the samples"),
  make_option(c("-k", "--kmerList"), type = "character", default = NULL,
              help = "kmer numbers of the segment (a file of 5.RANGES)"),
  make_option(c("-s", "--samplesFile"), type = "character", default = NULL,
              help = "SAMPLES_FILE, to colour the samples by their group"),
  make_option(c("-x", "--axes"), type = "integer", default = 4,
              help = "dimensions kept [default %default]"),
  make_option(c("-n", "--top"), type = "integer", default = 50,
              help = "kmers written per dimension, the most contributing ones [default %default]"),
  make_option(c("--bedname"), type = "character", default = "", help = "name of the bed, for the outputs"),
  make_option(c("--segment"), type = "character", default = "", help = "number of the segment"),
  make_option(c("-o", "--outdir"), type = "character", default = NULL,
              help = "directory of the three tsv")
)
args <- parse_args(OptionParser(option_list = option_list,
                                description = "PCA of the samples on one segment of kmers"))

for (arg in c("bedFile", "famFile", "kmerList", "outdir")) {
  if (is.null(args[[arg]])) stop(paste0("--", arg, " must be provided, see --help"))
}

suppressPackageStartupMessages(library("BEDMatrix"))

dir.create(args$outdir, showWarnings = FALSE, recursive = TRUE)
in_outdir <- function(name) file.path(args$outdir, name)

########################## THE SEGMENT ##############################
# simple_names: the column name is the kmer sequence, without the "_0" allele suffix
matrix_bed <- BEDMatrix(args$bedFile, simple_names = TRUE)
kmers <- sort(scan(args$kmerList, quiet = TRUE))
segment <- matrix_bed[, kmers, drop = FALSE]

samples <- read.delim(args$famFile, sep = " ", header = FALSE)[[2]]
rownames(segment) <- samples
cat(nrow(segment), "samples and", ncol(segment), "kmers in the segment\n")

# a kmer missing for a sample cannot go through prcomp: it takes the mean of the kmer, which is
# the usual choice for a genotype PCA and moves the sample towards the centre, not elsewhere
missing <- colSums(is.na(segment))
if (any(missing > 0)) {
    for (column in which(missing > 0)) {
        segment[is.na(segment[, column]), column] <- mean(segment[, column], na.rm = TRUE)
    }
    cat(sum(missing > 0), "kmers hold a missing value, replaced by the mean of the kmer\n")
}
# a kmer carried by everybody, or by nobody, says nothing about the samples and has no variance
# to give to a component
constant <- apply(segment, 2, function(column) var(column) == 0 || all(is.na(column)))
if (any(constant)) {
    segment <- segment[, !constant, drop = FALSE]
    cat(sum(constant), "kmers are the same in every sample, left out\n")
}
if (ncol(segment) < 2) stop("fewer than two kmers vary in this segment, nothing to analyse")

########################## THE PCA ##############################
# centred, not scaled: every kmer is presence/absence on the same scale already, and scaling
# would give the rarest ones the loudest voice
pca <- prcomp(segment, center = TRUE, scale. = FALSE)
# with n samples there are at most n-1 dimensions that mean anything
axes <- min(args$axes, nrow(segment) - 1, ncol(pca$rotation))
variance <- 100 * pca$sdev^2 / sum(pca$sdev^2)
cat(axes, "dimensions kept,", round(sum(variance[seq_len(axes)]), 1), "% of the variance\n")

########################## WHAT THE SAMPLES DO ##############################
scores <- data.frame(accession_id = rownames(segment),
                     pca$x[, seq_len(axes), drop = FALSE], check.names = FALSE)
colnames(scores)[-1] <- paste0("Dim", seq_len(axes))
scores$group <- NA
if (!is.null(args$samplesFile)) {
    declared <- read.delim(args$samplesFile, sep = "\t", colClasses = "character")
    scores$group <- declared$group[match(scores$accession_id, declared$accession_id)]
}
write.table(scores, in_outdir("kmers_pca_scores.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)

write.table(data.frame(dimension = paste0("Dim", seq_along(variance)),
                       variance_percent = round(variance, 4),
                       cumulated_percent = round(cumsum(variance), 4)),
            in_outdir("kmers_pca_variance.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)

########################## WHAT THE KMERS DO ##############################
# with n samples there are at most 2^n presence patterns, so the kmers of a segment fall into a
# few large classes, and two kmers of the same class have the *same* loading: a list of the best
# kmers is a draw inside one class unless it says which class, and how big it is
patterns <- apply(segment > 0, 2, function(presence) paste0(as.integer(presence), collapse = ""))
class_size <- table(patterns)

# the loadings of a dimension have a norm of 1, so the square of one of them is the share of that
# dimension the kmer carries: that is its contribution, as FactoMineR names it
loadings <- pca$rotation[, seq_len(axes), drop = FALSE]
rows <- list()
for (axis in seq_len(axes)) {
    contribution <- 100 * loadings[, axis]^2
    best <- head(order(contribution, decreasing = TRUE), args$top)
    rows[[axis]] <- data.frame(dimension = paste0("Dim", axis),
                               rank = seq_along(best),
                               sequence = rownames(loadings)[best],
                               loading = round(loadings[best, axis], 6),
                               contribution_percent = round(contribution[best], 6),
                               pattern = patterns[best],
                               kmers_sharing_the_pattern = as.integer(class_size[patterns[best]]),
                               variance_percent = round(variance[axis], 4),
                               bedname = args$bedname,
                               segment_nb = args$segment)
}
contributions <- do.call(rbind, rows)
write.table(contributions, in_outdir("kmers_pca_contributions.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE)
cat(nrow(contributions), "kmers written, the", args$top, "most contributing of each dimension\n")

# the same thing read by class instead of by kmer: one line per presence pattern, which is what
# a dimension is really made of. `samples_carrying` names them, so the pattern can be read without
# counting the zeros and the ones
pattern_rows <- list()
for (axis in seq_len(axes)) {
    contribution <- 100 * loadings[, axis]^2
    by_pattern <- !duplicated(patterns)
    best <- order(contribution[by_pattern], decreasing = TRUE)[seq_len(min(args$top, sum(by_pattern)))]
    chosen <- which(by_pattern)[best]
    carrying <- vapply(patterns[chosen], function(pattern)
        paste(samples[strsplit(pattern, "")[[1]] == "1"], collapse = ","), character(1))
    pattern_rows[[axis]] <- data.frame(dimension = paste0("Dim", axis),
                                       rank = seq_along(chosen),
                                       pattern = patterns[chosen],
                                       kmers = as.integer(class_size[patterns[chosen]]),
                                       loading = round(loadings[chosen, axis], 6),
                                       contribution_percent = round(contribution[chosen], 6),
                                       samples_carrying = carrying,
                                       example_kmer = rownames(loadings)[chosen])
}
patterns_table <- do.call(rbind, pattern_rows)
write.table(patterns_table, in_outdir("kmers_pca_patterns.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE)
cat(length(class_size), "presence patterns in the segment,", args$top, "written per dimension\n")
