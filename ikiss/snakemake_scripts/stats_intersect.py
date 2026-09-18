import argparse
from pathlib import Path, PurePosixPath
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("-v", "--verbose", help="increase output verbosity", action="store_true")
parser.add_argument("-o", "--bed", help="bed file from bedtools intersect", type=str, required=True)
parser.add_argument("-m", "--mapq", help="mapq filter used in stats", type=int)
parser.add_argument("-n", "--nbinfeature", help="contigs/kmers number used in stats", type=int)
parser.add_argument("-d", "--outdir", help="output directory for stats files (default: directory of --bed)", type=str)

args = parser.parse_args()

if args.mapq is not None:
    mapq = args.mapq
else:
    mapq = 10

if args.nbinfeature is not None:
    nbinfeature = int(args.nbinfeature)
else:
    nbinfeature = 2

# 1. Charger le fichier BED
bed = args.bed
bed = Path(bed).resolve()
name_bed = PurePosixPath(bed).stem
dir_bed = PurePosixPath(bed).parent
outdir = Path(args.outdir).resolve() if args.outdir else Path(dir_bed)
outdir.mkdir(parents=True, exist_ok=True)
element = "feature"

def stats_from_intersect_element_and_ref(df, direc, element, nbinfeature):
    # Compter le nombre de kmers/contigs par gène
    gp = df.groupby('contig_bam')['ID'].value_counts().reset_index(name='counts')
    # explicit order: value_counts does not order ties the same way across pandas versions
    gp = gp.sort_values(['contig_bam', 'counts', 'ID'], ascending=[True, False, True], ignore_index=True)
    gp.to_csv(f"{direc}/nb_{element}_by_gene.csv", index=False)

    # Filtrer les gènes avec au moins `nbinfeature` kmers/contigs
    gp10 = gp.query("counts >= @nbinfeature")
    gp10.to_csv(f"{direc}/nb_{element}_by_gene_filter.csv", index=False)

    # Compter le nombre de kmers/contigs par chromosome
    nb_km_by_chr = gp10.groupby('contig_bam')['counts'].sum()
    nb_km_by_chr.to_csv(f"{direc}/nb_{element}_by_chr.csv", index=True)

    # Compter le nombre de gènes par chromosome
    nb_gn_by_chr = gp10.groupby('contig_bam')['ID'].count()
    nb_gn_by_chr.to_csv(f"{direc}/nb_{element}_by_chr.csv", mode='a', index=True)

# Charger le fichier BED
df_intersection = pd.read_csv(bed, delimiter='\t', header=None)

# Supprimer les colonnes inutiles
df_intersection.drop([6, 7, 8, 10, 11, 13, 17, 18, 19], axis=1, inplace=True)

# Renommer les colonnes de base
df_intersection.rename(
    columns={
        0: "contig_bam",
        1: "start",
        2: "stop",
        3: "name",
        4: "MAPQ",
        5: "brin",
        12: "contig_gff",
        14: "feature",
        15: "start_gene",
        16: "stop_gene",
        20: "gene_info"
    },
    inplace=True
)

# Extraire les paires clé:valeur de la colonne `gene_info`
def extract_key_value_pairs(gene_info_series):
    # Initialiser une liste pour stocker les dictionnaires
    dict_list = []

    # Parcourir chaque ligne de la colonne `gene_info`
    for info in gene_info_series:
        if pd.isna(info):
            dict_list.append({})
            continue

        # Diviser les paires clé:valeur
        pairs = info.split(';')
        info_dict = {}

        for pair in pairs:
            if '=' in pair:
                key, value = pair.split('=', 1)
                info_dict[key] = value

        dict_list.append(info_dict)

    return dict_list

# Appliquer la fonction pour extraire les paires clé:valeur
key_value_list = extract_key_value_pairs(df_intersection['gene_info'])

# Créer un DataFrame à partir des dictionnaires
df_key_value = pd.DataFrame(key_value_list)

# Fusionner avec le DataFrame principal
df = pd.concat([df_intersection, df_key_value], axis=1)

# Filtrer par MAPQ
df15 = df.query(f"MAPQ > {mapq}")

# Statistiques
stats_from_intersect_element_and_ref(df15, outdir, element, nbinfeature)
