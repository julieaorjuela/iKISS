# Title     : genome_offset
# Objective : genomic offset of every sample for one climate scenario, from the kmers LFMM found
#             associated with the phenotype (adapted from the notebook of Hiba El Moustansiri).
#             The climatic space is the PCA of the reference climate; the past and the future
#             climates are projected into it. The offset is computed between the reference and the
#             future climate, the past one (optional) is only used to compare the projections.
# Created by: iKISS

suppressPackageStartupMessages(library("optparse"))

option_list <- list(
  make_option(c("-o", "--outliers"), type = "character", default = NULL,
              help = "merged_LFMM_outliers.csv of merge_method.R"),
  make_option(c("-b", "--bed-dir"), type = "character", default = NULL,
              help = "directory of the plink files (3.TABLE2BED)"),
  make_option(c("-r", "--reference"), type = "character", default = NULL,
              help = "csv of the reference climate (observed)"),
  make_option(c("-p", "--past"), type = "character", default = NULL,
              help = "csv of the past climate simulated by the model (optional)"),
  make_option(c("-f", "--future"), type = "character", default = NULL,
              help = "csv of the future climate simulated by the model"),
  make_option(c("-m", "--model"), type = "character", default = "model",
              help = "name of the climate scenario, written in the plots [default %default]"),
  make_option(c("-k", "--k"), type = "integer", default = 4,
              help = "latent factors of genetic.offset [default %default]"),
  make_option(c("-v", "--pca-variance"), type = "double", default = 95,
              help = "percentage of cumulated variance kept from the climate PCA [default %default]"),
  make_option(c("-e", "--exclude-vars"), type = "character", default = "",
              help = "climatic variables to ignore, separated by commas"),
  make_option(c("-d", "--outdir"), type = "character", default = NULL,
              help = "directory of the results of this model")
)
args <- parse_args(OptionParser(option_list = option_list,
                                description = "genomic offset of the samples for one climate scenario"))

for (arg in c("outliers", "bed-dir", "reference", "future", "outdir")) {
  if (is.null(args[[arg]])) stop(paste0("--", arg, " must be provided. Run program with '--help' for more info on usage."))
}

suppressPackageStartupMessages(library("BEDMatrix"))
suppressPackageStartupMessages(library("LEA"))
suppressPackageStartupMessages(library("ggplot2"))

outdir <- args$outdir
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)
in_outdir <- function(name) file.path(outdir, name)

########################## CLIMATE ##############################
# the files can be comma separated csv with an unnamed index column and a text column (models)
read_climate <- function(path) {
    climate <- read.csv(path, header = TRUE, check.names = FALSE)
    if (!"accession" %in% names(climate)) {
        stop(paste(path, "has no accession column"))
    }
    climate$accession <- as.character(climate$accession)
    rownames(climate) <- climate$accession
    climate
}

clim_reference <- read_climate(args$reference)
# WorldClim CMIP6 has no past simulation per model, so a scenario may come without one
has_past <- !is.null(args$past) && args$past != ""
clim_past <- if (has_past) read_climate(args$past) else NULL
clim_future <- read_climate(args$future)
climates <- if (has_past) list(clim_reference, clim_past, clim_future) else list(clim_reference, clim_future)

# never climatic variables: the identifiers, the coordinates and the name of the model
always_excluded <- c("accession", "models", "model", "lat", "lon", "long", "latitude", "longitude", "")
excluded <- trimws(unlist(strsplit(args[["exclude-vars"]], ",")))
excluded <- excluded[excluded != ""]

common_columns <- Reduce(intersect, lapply(climates, names))
candidates <- setdiff(common_columns, c(always_excluded, excluded))
# the unnamed index column of the csv is read as an empty name or as X
candidates <- candidates[!candidates %in% c("X", "x")]
cat(length(candidates), "climatic variables common to the", length(climates), "files (", length(common_columns),
    "common columns,", length(excluded), "excluded by the user )\n")

as_numeric_frame <- function(climate, variables) {
    values <- climate[, variables, drop = FALSE]
    values[] <- lapply(values, function(column) suppressWarnings(as.numeric(as.character(column))))
    values
}

reference_vars <- as_numeric_frame(clim_reference, candidates)
future_vars <- as_numeric_frame(clim_future, candidates)

# a variable of the PCA needs at least two values and some variation in the reference climate
usable <- vapply(reference_vars, function(column) {
    values <- column[!is.na(column) & is.finite(column)]
    length(values) >= 2 && is.finite(sd(values)) && sd(values) > 0
}, logical(1))
reference_vars <- reference_vars[, usable, drop = FALSE]
future_vars <- future_vars[, usable, drop = FALSE]
variables <- colnames(reference_vars)
if (length(variables) < 2) stop("less than two usable climatic variables, check the climate files and EXCLUDE_VARS")
cat(length(variables), "variables kept for the PCA\n")
write.table(data.frame(variable = variables), in_outdir("climate_variables.tsv"),
            sep = "\t", quote = FALSE, row.names = FALSE)

########################## CLIMATE PCA ##############################
# the space is defined by the observed climate, the two others are projected into it with the same
# centring, scaling and loadings
pca_climate <- prcomp(reference_vars[complete.cases(reference_vars), , drop = FALSE], center = TRUE, scale. = TRUE)
variance <- 100 * pca_climate$sdev^2 / sum(pca_climate$sdev^2)
n_pc <- which(cumsum(variance) >= args[["pca-variance"]])[1]
if (is.na(n_pc)) n_pc <- length(variance)
cat(n_pc, "components keep", args[["pca-variance"]], "% of the variance\n")

png(filename = in_outdir("pca_variance.png"), width = 2400, height = 1800, res = 300)
plot(seq_along(variance), cumsum(variance), type = "b", pch = 19,
     xlab = "number of principal components", ylab = "cumulated variance (%)",
     main = paste("climate PCA -", args$model))
abline(h = args[["pca-variance"]], col = "blue", lty = 2)
abline(v = n_pc, col = "red", lty = 2)
dev.off()

project <- function(values) {
    scores <- predict(pca_climate, newdata = values)[, seq_len(n_pc), drop = FALSE]
    rownames(scores) <- rownames(values)
    scores
}
pca_reference <- project(reference_vars)
pca_past <- if (has_past) project(as_numeric_frame(clim_past, variables)) else NULL
pca_future <- project(future_vars)

plot_projection <- function(first, second, name_first, name_second, file) {
    if (n_pc < 2) return(invisible(NULL))
    points <- rbind(data.frame(dataset = name_first, first[, 1:2, drop = FALSE], check.names = FALSE),
                    data.frame(dataset = name_second, second[, 1:2, drop = FALSE], check.names = FALSE))
    points$dataset <- factor(points$dataset, levels = c(name_first, name_second))
    figure <- ggplot(points, aes(x = PC1, y = PC2, colour = dataset)) +
        geom_point(size = 2.2, alpha = 0.7) +
        geom_hline(yintercept = 0, linetype = "dashed", colour = "gray60") +
        geom_vline(xintercept = 0, linetype = "dashed", colour = "gray60") +
        labs(title = paste(name_first, "vs", name_second, "-", args$model),
             x = paste0("PC1 (", round(variance[1], 1), " % variance)"),
             y = paste0("PC2 (", round(variance[2], 1), " % variance)"),
             colour = "climate") +
        theme_minimal() +
        theme(plot.title = element_text(hjust = 0.5, face = "bold"), legend.position = "bottom")
    ggsave(filename = in_outdir(file), plot = figure, width = 8, height = 6, dpi = 300)
}
plot_projection(pca_reference, pca_future, "reference", "future", "pca_reference_vs_future.png")
past_plots <- c(reference = "pca_reference_vs_past.png", future = "pca_past_vs_future.png")
if (has_past) {
    plot_projection(pca_reference, pca_past, "reference", "past", past_plots[["reference"]])
    plot_projection(pca_past, pca_future, "past", "future", past_plots[["future"]])
} else {
    # a previous run of this scenario with a past may have left them, and the report shows every png
    unlink(in_outdir(past_plots))
}

########################## GENOTYPES ##############################
# the outliers are spread over several bed files, each one is opened by name and only the columns
# of its own outliers are read
outliers <- read.delim(args$outliers, header = TRUE, colClasses = "character")
for (column in c("sequence", "bedname")) {
    if (!column %in% names(outliers)) stop(paste0(args$outliers, " has no ", column, " column"))
}
genotypes <- NULL
samples <- NULL
for (bedname in unique(outliers$bedname)) {
    bed <- file.path(args[["bed-dir"]], paste0(bedname, ".bed"))
    if (!file.exists(bed)) stop(paste("bed file not found:", bed))
    matrix_bed <- BEDMatrix(bed, simple_names = TRUE)
    wanted <- intersect(colnames(matrix_bed), outliers$sequence[outliers$bedname == bedname])
    if (length(wanted) == 0) next
    part <- matrix_bed[, sort(wanted), drop = FALSE]
    if (is.null(samples)) {
        samples <- rownames(part)
    } else if (!identical(rownames(part), samples)) {
        # the fam files should hold the same samples in the same order, reorder if they do not
        if (!setequal(rownames(part), samples)) stop(paste("the samples of", bed, "differ from the ones of the other bed files"))
        part <- part[samples, , drop = FALSE]
    }
    genotypes <- if (is.null(genotypes)) part else cbind(genotypes, part)
}
if (is.null(genotypes)) stop("none of the LFMM outliers was found in the bed files")
# genetic.offset does not accept missing genotypes
complete_kmers <- colSums(is.na(genotypes)) == 0
if (any(!complete_kmers)) {
    cat(sum(!complete_kmers), "kmers dropped, their genotype is missing for at least one sample\n")
    genotypes <- genotypes[, complete_kmers, drop = FALSE]
}
cat(nrow(genotypes), "samples and", ncol(genotypes), "outlier kmers in the genotype matrix\n")

########################## GENOME OFFSET ##############################
# a sample needs a genotype and every climate given
projections <- Filter(Negate(is.null), list(pca_reference, pca_past, pca_future))
kept <- Reduce(intersect, c(list(rownames(genotypes)), lapply(projections, rownames)))
complete_climate <- Reduce(`&`, lapply(projections, function(scores) complete.cases(scores[kept, , drop = FALSE])))
removed <- setdiff(union(rownames(genotypes), rownames(pca_reference)), kept[complete_climate])
kept <- kept[complete_climate]
if (length(removed) > 0) {
    cat(length(removed), "samples left out (no genotype or no climate):", paste(removed, collapse = ", "), "\n")
}
if (length(kept) <= args$k) {
    stop(paste(length(kept), "samples left for the offset, that is not enough for K =", args$k))
}
write.table(data.frame(accession = kept), in_outdir("accessions_kept.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
write.table(data.frame(accession = removed), in_outdir("accessions_removed.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
cat(length(kept), "samples kept for the genome offset\n")

offset <- genetic.offset(input = as.matrix(genotypes[kept, , drop = FALSE]),
                         env = as.matrix(pca_reference[kept, , drop = FALSE]),
                         new.env = as.matrix(pca_reference[kept, , drop = FALSE]),
                         pred.env = as.matrix(pca_future[kept, , drop = FALSE]),
                         K = args$k)

results <- data.frame(accession = kept, offset = as.numeric(offset$offset))
write.table(results, in_outdir("genome_offset.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)

########################## PLOTS ##############################
figure <- ggplot(results, aes(x = reorder(accession, offset), y = offset)) +
    geom_col(fill = "#1f4e79") +
    coord_flip() +
    labs(title = paste("genomic offset -", args$model), x = NULL, y = "genomic offset") +
    theme_minimal() +
    theme(plot.title = element_text(hjust = 0.5, face = "bold"),
          axis.text.y = element_text(size = if (length(kept) > 50) 4 else 8))
ggsave(filename = in_outdir("offset.png"), plot = figure, width = 8, height = 6, dpi = 300)

# map of the offset, the extent comes from the coordinates of the samples
column_named <- function(climate, names_accepted) {
    found <- which(tolower(names(climate)) %in% names_accepted)
    if (length(found) == 0) NULL else names(climate)[found[1]]
}
latitude_column <- column_named(clim_reference, c("lat", "latitude"))
longitude_column <- column_named(clim_reference, c("lon", "long", "longitude"))
if (!is.null(latitude_column) && !is.null(longitude_column)) {
    map_data <- data.frame(accession = kept,
                           longitude = suppressWarnings(as.numeric(clim_reference[kept, longitude_column])),
                           latitude = suppressWarnings(as.numeric(clim_reference[kept, latitude_column])),
                           offset = results$offset)
    map_data <- map_data[complete.cases(map_data), , drop = FALSE]
    if (nrow(map_data) > 0) {
        margin <- 2
        limits_x <- range(map_data$longitude) + c(-margin, margin)
        limits_y <- range(map_data$latitude) + c(-margin, margin)
        world <- tryCatch({
            countries <- rnaturalearth::ne_countries(scale = "medium", returnclass = "sf")
            ggplot2::geom_sf(data = countries, fill = "gray95", colour = "black")
        }, error = function(e) {
            message("rnaturalearth not usable (", conditionMessage(e), "), the map is drawn without the countries")
            NULL
        })
        figure <- ggplot()
        if (!is.null(world)) figure <- figure + world
        figure <- figure +
            geom_point(data = map_data, aes(x = longitude, y = latitude, colour = offset), size = 2.5) +
            scale_colour_viridis_c(option = "plasma", name = "genomic offset") +
            labs(title = paste("genomic offset -", args$model), x = "longitude", y = "latitude") +
            theme_minimal()
        figure <- if (is.null(world)) figure + coord_cartesian(xlim = limits_x, ylim = limits_y)
                  else figure + ggplot2::coord_sf(xlim = limits_x, ylim = limits_y)
        # the map keeps the shape of the sampled area, so the png has no large empty bands
        shape <- diff(limits_y) / diff(limits_x)
        ggsave(filename = in_outdir("offset_map.png"), plot = figure,
               width = 8, height = max(3, min(10, 6.5 * shape + 1.5)), dpi = 300)
    }
} else {
    message("no coordinates in the reference climate, offset_map.png is not drawn")
}
