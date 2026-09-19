# Title     : sex_pvalues
# Objective : select the kmers associated with the sex column of the phenotype file, from the
#             merged LFMM pvalues, with one multiple testing correction over all the kmers.
#             Writes the sequences of the selected kmers, one per line: the list that
#             filter_kmers (kmersGWAS) takes to extract their presence/absence pattern.
# Created by: iKISS

suppressPackageStartupMessages(library("optparse"))

option_list <- list(
  make_option(c("-p", "--pvalues"), type = "character", default = NULL,
              help = "merged_LFMM_pvalues.csv of merge_method.R"),
  make_option(c("-s", "--column"), type = "character", default = NULL,
              help = "name of the sex column (PARAMS/SEX_DETECTION/COLUMN)"),
  make_option(c("-c", "--correction"), type = "character", default = "BH",
              help = "multiple testing correction: FDR (q-value), BH or BONFERONNI [default %default]"),
  make_option(c("-a", "--alpha"), type = "double", default = 0.05,
              help = "threshold on adjusted pvalues [default %default]"),
  make_option(c("-o", "--output"), type = "character", default = NULL,
              help = "kmer sequences of the significant kmers, one per line")
)
args <- parse_args(OptionParser(option_list = option_list,
                                description = "kmers associated with the sex, from the LFMM pvalues"))

for (arg in c("pvalues", "column", "output")) {
  if (is.null(args[[arg]])) stop(paste0("--", arg, " must be provided. Run program with '--help' for more info on usage."))
}
if (!args$correction %in% c("FDR", "BH", "BONFERONNI")) stop(paste("unknown correction:", args$correction, "(FDR, BH or BONFERONNI)"))

suppressPackageStartupMessages(library("data.table"))
suppressPackageStartupMessages(library("qvalue"))

pvalues <- fread(args$pvalues, sep = "\t", colClasses = list(character = c("sequence", "bedname", "segment_nb")))
if (!args$column %in% names(pvalues)) {
  stop(paste0("'", args$column, "' is not a column of ", args$pvalues, ". LFMM tested: ",
              paste(setdiff(names(pvalues), c("sequence", "bedname", "segment_nb")), collapse = ", "),
              ". The sex column is kept out of the phenotype PCA and added back next to the PCs, ",
              "check PARAMS/SEX_DETECTION/COLUMN."))
}

# same correction as merge_method.R, on the sex column only
p <- pvalues[[args$column]]
padj <- rep(NA_real_, length(p))
ok <- !is.na(p)
if (args$correction == "BONFERONNI") padj[ok] <- p.adjust(p[ok], method = "bonferroni")
if (args$correction == "BH") padj[ok] <- p.adjust(p[ok], method = "BH")
if (args$correction == "FDR") {
  # pi0 estimation can fail on unusual pvalue distributions: fall back to pi0 = 1 (= BH)
  padj[ok] <- tryCatch(qvalue(p[ok])$qvalues, error = function(e) {
    message("qvalue failed (", conditionMessage(e), "), using pi0 = 1")
    qvalue(p[ok], pi0 = 1)$qvalues
  })
}
significant <- !is.na(padj) & padj < args$alpha
cat(nrow(pvalues), "kmers tested by LFMM,", sum(significant), "associated with", args$column,
    "(", args$correction, "<", args$alpha, ")\n")

writeLines(pvalues$sequence[significant], args$output)
