from pathlib import Path

def merge_lfmm(input_dir: str, output_pvalues: str, output_outliers: str) -> None:
    """
    Merge LFMM output files (outliers and pvalues CSV) into single files.

    Args:
        input_dir: Directory containing the LFMM output files.
        output_pvalues: Path to the merged pvalues output file.
        output_outliers: Path to the merged outliers output file.
    """
    input_path   = Path(input_dir)
    out_pvalues  = Path(output_pvalues)
    out_outliers = Path(output_outliers)

    # --- outliers ---
    outliers_files = sorted(input_path.glob("*outliers.csv"))
    if not outliers_files:
        raise FileNotFoundError(f"No *outliers.csv files found in {input_path}")

    out_outliers.parent.mkdir(parents=True, exist_ok=True)
    with out_outliers.open("w") as out_f:
        with outliers_files[0].open("r") as first_f:
            header = first_f.readline()
            out_f.write(header)
        for f in outliers_files:
            with f.open("r") as in_f:
                next(in_f)  # skip header
                for line in in_f:
                    out_f.write(line)

    # --- pvalues ---
    pvalues_files = sorted(input_path.glob("*pvalues.csv"))
    if not pvalues_files:
        raise FileNotFoundError(f"No *pvalues.csv files found in {input_path}")

    out_pvalues.parent.mkdir(parents=True, exist_ok=True)
    with out_pvalues.open("w") as out_f:
        with pvalues_files[0].open("r") as first_f:
            header = first_f.readline()
            out_f.write(header)
        for f in pvalues_files:
            with f.open("r") as in_f:
                next(in_f)  # skip header
                for line in in_f:
                    out_f.write(line)


def merge_pcadapt(input_dir: str, output_pvalues: str, output_outliers: str) -> None:
    """
    Merge PCADAPT output files (outliers and pvalues CSV) into single files.

    Args:
        input_dir: Directory containing the PCADAPT output files.
        output_pvalues: Path to the merged pvalues output file.
        output_outliers: Path to the merged outliers output file.
    """
    input_path   = Path(input_dir)
    out_pvalues  = Path(output_pvalues)
    out_outliers = Path(output_outliers)

    # --- pvalues ---
    pvalues_files = sorted(input_path.glob("*pvalues.csv"))
    if not pvalues_files:
        raise FileNotFoundError(f"No *pvalues.csv files found in {input_path}")

    pvalues_header = "bedname\tsegment_nb\tkmer_number\tsequence\tpvalue.X1\tpvalue.X2\n"
    out_pvalues.parent.mkdir(parents=True, exist_ok=True)
    with out_pvalues.open("w") as out_f:
        out_f.write(pvalues_header)
        for f in pvalues_files:
            with f.open("r") as in_f:
                for line in in_f:
                    # Suppression de la première colonne (équivalent cut -f2-)
                    cols = line.rstrip("\n").split("\t")
                    out_f.write("\t".join(cols[1:]) + "\n")

    # --- outliers ---
    outliers_files = sorted(input_path.glob("*outliers.csv"))
    if not outliers_files:
        raise FileNotFoundError(f"No *outliers.csv files found in {input_path}")

    outliers_header = "sequence\tbedname\tsegment_nb\tkmer_number\tpvalue.X1\tpvalue.X2\tkmer_number_index_get.pc\tPC\n"
    out_outliers.parent.mkdir(parents=True, exist_ok=True)
    with out_outliers.open("w") as out_f:
        out_f.write(outliers_header)
        for f in outliers_files:
            with f.open("r") as in_f:
                for line in in_f:
                    # Suppression de la première colonne (équivalent cut -f2-)
                    cols = line.rstrip("\n").split("\t")
                    out_f.write("\t".join(cols[1:]) + "\n")


def main() -> None:
    # Récupération des paramètres Snakemake
    method          = snakemake.params.method            # type: ignore[name-defined]
    input_dir       = snakemake.params.dir               # type: ignore[name-defined]
    output_pvalues  = snakemake.output.pvalues_combined  # type: ignore[name-defined]
    output_outliers = snakemake.output.outliers_combined # type: ignore[name-defined]
    log_error       = Path(snakemake.log.error)          # type: ignore[name-defined]

    try:
        log_error.parent.mkdir(parents=True, exist_ok=True)

        if method == "LFMM":
            merge_lfmm(input_dir, output_pvalues, output_outliers)

        elif method == "PCADAPT":
            merge_pcadapt(input_dir, output_pvalues, output_outliers)

        else:
            raise ValueError(f"Unknown method: {method}. Expected 'LFMM' or 'PCADAPT'.")

    except Exception as e:
        log_error.write_text(str(e))
        raise


if __name__ == "__main__":
    main()