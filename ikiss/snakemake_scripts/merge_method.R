# Title     : merge_method
# Objective : merge the per-segment pvalues of PCADAPT or LFMM and select the outlier kmers
#             with ONE multiple testing correction over all the kmers (genome-wide).
#             Segment by segment correction was much looser (each segment has ~100 000 kmers).
#   PCADAPT : correction of the global pvalue (column `pvalue`, test over the K PCs)
#   LFMM    : correction of each phenotype column separately; a kmer is an outlier if it is
#             significant for at least one phenotype
#   BONFERONNI = p.adjust bonferroni, BH = p.adjust BH, FDR = Storey q-value (qvalue package)
# Created by: Julie Orjuela UMR DIADE IRD

suppressPackageStartupMessages(library("optparse"))

option_list <- list(
  make_option(c("-m", "--method"), type = "character", default = NULL,
              help = "PCADAPT or LFMM"),
  make_option(c("-d", "--input-dir"), type = "character", default = NULL,
              help = "directory with the per-segment *_{method}_pvalues.csv files"),
  make_option(c("-n", "--n-expected"), type = "integer", default = NULL,
              help = "number of pvalues files expected (stops if the directory holds another number)"),
  make_option(c("-c", "--correction"), type = "character", default = "FDR",
              help = "multiple testing correction: FDR (q-value), BH or BONFERONNI [default %default]"),
  make_option(c("-a", "--alpha"), type = "double", default = 0.05,
              help = "threshold on adjusted pvalues [default %default]"),
  make_option(c("-p", "--out-pvalues"), type = "character", default = NULL,
              help = "merged pvalues of all kmers (tsv)"),
  make_option(c("-o", "--out-outliers"), type = "character", default = NULL,
              help = "outlier kmers (tsv, same columns as the pvalues)"),
  make_option(c("-f", "--out-fasta"), type = "character", default = NULL,
              help = "outlier kmers in fasta.gz, header >{bedname}_{sequence}")
)
args <- parse_args(OptionParser(option_list = option_list,
                                description = "merge per-segment pvalues and select outliers genome-wide"))

for (arg in c("method", "input-dir", "out-pvalues", "out-outliers", "out-fasta")) {
  if (is.null(args[[arg]])) stop(paste0("--", arg, " must be provided. Run program with '--help' for more info on usage."))
}
if (!args$method %in% c("PCADAPT", "LFMM")) stop(paste("unknown method:", args$method, "(PCADAPT or LFMM)"))
if (!args$correction %in% c("FDR", "BH", "BONFERONNI")) stop(paste("unknown correction:", args$correction, "(FDR, BH or BONFERONNI)"))

suppressPackageStartupMessages(library("data.table"))
suppressPackageStartupMessages(library("qvalue"))

#### READ AND MERGE ####
files <- sort(list.files(args[["input-dir"]], pattern = paste0("_", args$method, "_pvalues\\.csv$"), full.names = TRUE))
if (length(files) == 0) stop(paste("no *_", args$method, "_pvalues.csv file in ", args[["input-dir"]], sep = ""))
if (!is.null(args[["n-expected"]]) && length(files) != args[["n-expected"]]) {
  stop(paste(length(files), "pvalues files found in", args[["input-dir"]], "but", args[["n-expected"]],
             "expected: remove files left by a previous run"))
}
# sequence/bedname/segment_nb as character, pvalues as numeric
pvalues <- rbindlist(lapply(files, fread, sep = "\t", colClasses = list(character = c("sequence", "bedname", "segment_nb"))),
                     use.names = TRUE)
cat(nrow(pvalues), "kmers read from", length(files), "files\n")

#### GENOME-WIDE CORRECTION ####
adjust <- function(p, correction) {
  padj <- rep(NA_real_, length(p))
  ok <- !is.na(p)
  if (correction == "BONFERONNI") padj[ok] <- p.adjust(p[ok], method = "bonferroni")
  if (correction == "BH") padj[ok] <- p.adjust(p[ok], method = "BH")
  if (correction == "FDR") {
    # pi0 estimation can fail on unusual pvalue distributions: fall back to pi0 = 1 (= BH)
    padj[ok] <- tryCatch(qvalue(p[ok])$qvalues, error = function(e) {
      message("qvalue failed (", conditionMessage(e), "), using pi0 = 1")
      qvalue(p[ok], pi0 = 1)$qvalues
    })
  }
  padj
}

if (args$method == "PCADAPT") {
  tested <- "pvalue"
} else {
  # every other column of the LFMM table is a phenotype whose pvalues are to be corrected, except
  # the two diagnostic blocks lfmm.R writes next to them: the uncalibrated pvalues and the effect
  # sizes. Correcting those would select kmers on a statistic that is not a calibrated pvalue (an
  # effect size is not even in [0, 1]), so the prefixes are skipped here.
  tested <- setdiff(names(pvalues), c("sequence", "bedname", "segment_nb"))
  tested <- grep("^(raw_pvalue_|effect_size_)", tested, value = TRUE, invert = TRUE)
  if (length(tested) == 0) stop("no phenotype column found in the LFMM pvalues files")
}
is_outlier <- rep(FALSE, nrow(pvalues))
for (col in tested) {
  significant <- adjust(pvalues[[col]], args$correction) < args$alpha
  cat(col, ":", sum(significant, na.rm = TRUE), "significant kmers\n")
  is_outlier <- is_outlier | (!is.na(significant) & significant)
}
outliers <- pvalues[is_outlier]
cat(nrow(outliers), "outlier kmers (", args$correction, "<", args$alpha, ")\n")

#### GENOMIC INFLATION FACTOR ####
# lfmm.R writes one _gif.tsv next to each _pvalues.csv (one line per phenotype, a scalar per
# segment). They are gathered here, next to the merged pvalues, so the calibration of every
# segment is readable in one file: a lambda near 1 means the K latent factors absorbed the
# structure, well above 1 that K is too small. Written beside --out-pvalues rather than through an
# option of its own, as pcadapt.R does with its scores.
gif_files <- sort(list.files(args[["input-dir"]], pattern = "_gif\\.tsv$", full.names = TRUE))
if (length(gif_files) > 0) {
  gif <- rbindlist(lapply(gif_files, fread, sep = "\t"), use.names = TRUE)
  out_gif <- file.path(dirname(args[["out-pvalues"]]), paste0("merged_", args$method, "_gif.tsv"))
  fwrite(gif, out_gif, sep = "\t", quote = FALSE)
  cat("genomic inflation factor over", length(gif_files), "segments, median by phenotype:\n")
  print(gif[, .(median_gif = median(gif, na.rm = TRUE),
                min_gif = min(gif, na.rm = TRUE),
                max_gif = max(gif, na.rm = TRUE)), by = phenotype])
}

#### WRITE ####
fwrite(pvalues, args[["out-pvalues"]], sep = "\t", quote = FALSE)
fwrite(outliers, args[["out-outliers"]], sep = "\t", quote = FALSE)
fasta <- gzfile(args[["out-fasta"]], "w")
# paste0 on zero-length columns would still return one ">_" record
if (nrow(outliers) > 0) writeLines(paste0(">", outliers$bedname, "_", outliers$sequence, "\n", outliers$sequence), fasta)
close(fasta)
