
remember that I always prefer...
Explore this codebase and document it in CLAUDE.md

# ikiss refactor

Cette branche `refactor` est crée pour reorganiser le package ikiss, resoudre des bugs et l'ameliorer.

## Recomendations

De preference, on garde le nombre de variables et des rules.

Quand on lance ikiss en local, il y a un jeu de données test associé qui permet de voir si tout se bien passé et aussi un container apptainer avec l'ensemble de dependances du package ikiss.

Je ne veux pas que tu commit, il faudra que j'autorise, tu peux faire de propositions de messages.

## Premier partie  

### Ameliorations du code

- eliminer le merge_kmer_position, je veux que dans la rule `outliers_position` seulement l'input soit le bam, que le script `python3 {ikiss_obj.snakemake_scripts}/outliers_and_position.py` soit adapté pour récuperer les positions des kmers mappés dans le genome. la rule `mapping_kmers_outliers` devra utiliser comme `input.fasta` l'ensemble de kmers outliers.

- le stats sont incorrectes `11.OUTLIERS_LFMM_POSITION/stats.txt` le nb total de kmers corresponds à la somme du nb de kmers dans les differents .bed; il faut ajouter le nb de kmers mappés dans le genome, et combien ont passé les filtres par example F4 et Q10. Pour les outliers repertorier le nb total et aussi combien ont été mappés. 

- eliminer de fichier innecessaires, typiquement si on a un bam sorted on remove le bam initial. 

- ameliorer le rapport quarto en integrant les plots quand c'est possible. Ajouter les references bib manquantes

- homogeneiser les scripts avec des arguments, je prefere avoir la posibilité de lancer un script en dehors du snakemake. Alors on evite d'utiliser la syntaxe example snakemake.output.about_ipynb

### Resoudre les bugs suivants : 

- Quand on lance ikiss apres que quelque chose ne s'est pas bien passé, la rule lfmm/pcadapt est lancé à nouveau, ce n'est pas normal, surement est dû à la création de plots choisi par l'user dans le configfile.yml, les plots generés sont choisis aleatoirements et le snakemake ne le retrouve quand il relance.

- Le dag du rapport est suivant en erreur, peut etre ce qu'il sera mieux d'ajouter toutes les dependances manquants dans le container apptainner 

### Documentation

- Ameliorer la documentation pour clarifier les etapes


## Deuxième partie - notebooks

- j'ai un jupyter dans le dossier `notebook/manhattan_plot.ipynb` je voudrais adapter les jupyter pour faire des manhattan plots des kmers outliers et des contigs de kmers sur le génome de reference et les proposer comme des fichiers quarto qui peuvent etre adaptés par l'user apres avoir lancé ikiss. 

- similar pour `notebook/snmf_manipulation.qmd` et `extract_clima`.


## Troisième partie - nouveaux paramettres

- on ajoute une option `ikiss --sex-detection` ca lancé tout `ikiss en mode lfmm` puis lance un script python qui sera cree en prenant en compte le code que j'ai mis et l'analyse fait dans le jupyter `/home/orjuela/Documents/2025/chamadorea/test_kmers/analyse_chamadorea_sex.ipynb`
surement pour cela il faudra ajouter une rule `filter_kmers -t ../2.KMERS_TABLE/kmers_table -k merged_lfmm_pvalues.kmerlist -o filter_table_lfmm.txt` dans laquel merged_lfmm_pvalues.kmerlist correspond aux kmers outliers detectés par lfmm. dans le fichier pheno.txt sera analysé la colonne group ou sex, et il faudra qu'elle soit donnée par l'user si jamais il y a plus d'informations on ne prendra cette info pour distinguer les males/femelles.


## Quatrieme partie - genome offset

- on ajoute une nouvelle rule `kmers_genome_offset` apres `lfmm` et on integre le code du `kmer_PCA_GO.qmd` dans un nouveau script GO.Rscript, donc il faut ajouter un module additionel dans le configfile.yml. Actuellement le script lance l'analyse de "genome offset" sur un segment mais je voudrais que ca soit lancé avec l'ensemble de kmers outliers detectés par lfmm. il va falloir charger l'ensemble de beds et des liste de kmers par segment avant de lancer le genome offset.  il faudra aussi que les 3 fichiers climatiques (actuel, modele present, modele futur) soient ajoutés par l'user, il est possible aussi qu'on utilise plusieurs modeles de climat, peut etre quil faudra que l'user cree un fichier climat.txt  et que ikiss lancer le genome offset avec les differentes modeles qui peuvent etre ajoutes dans un dossier ou en se basant sur un fichier climat.txt avec la liste des modeles et les trios.


---

# Décisions de conception (session grill-me, 2026-09-18)

Cette section fixe les décisions prises lors de la revue du plan. Elle prime sur les formulations ci-dessus en cas de divergence.

## Règles transverses

- Depuis le 2026-09-18 : Claude peut commit (un commit par étape validée, sans `ikiss/install_files/tools_path.yaml`), mais ne push jamais : le push reste à l'user.
- Tous les scripts de `snakemake_scripts/` passent en CLI (`argparse` pour Python, `optparse` pour R), **sauf** les scripts du rapport (`report.py`, `generate_tools.py`, `get_versions.py`) qui restent en `script:` avec l'objet `snakemake` (jamais lancés hors Snakemake). Dans `report.py`, passer des inputs nommés (`stats_pcadapt=…`, `stats_lfmm=…`) au lieu de détecter la méthode par sous-chaîne dans le chemin.
- Constantes internes (pas de nouvelle variable de config) dans `global_variables.py` : `MAX_CONTIGS_REPORT = 100`, graine aléatoire des segments.
- Numérotation des répertoires de sortie continue, sans trou : `0.FASTQ_STATS` … `16.MATRIX_AND_ANNOTATION` (les étapes parallèles partagent un numéro : `6.PCADAPT`, `6.LFMM`, `6.SNMF`, `6.LFMM_PHENO`). Quand une étape disparaît, on renumérote la suite. Les nouveaux modules sont donc `17.SEX_DETECTION` et `18.GENOME_OFFSET`.
- Les nettoyages de fichiers intermédiaires se font avec de vrais `temp()` sur des `output:` (jamais `temp()` dans `params:`, qui n'a aucun effet) ; `--notemp` permet de les garder pour débugger.

## Partie 1 — refactor

### Correction multiple génome-entier (PCADAPT et LFMM)
- `pcadapt.R` et `lfmm.R` n'écrivent plus que `_pvalues.csv` par segment (plus de sélection d'outliers ni de `_piled`). `pcadapt.R` ajoute la colonne `PC` (`get.pc`) pour **tous** les kmers du segment.
- `merge_method.py` est remplacé par `merge_method.R` (optparse, `data.table::fread`, `qvalue`) : concatène les pvalues, applique `CORRECTION`/`ALPHA` **une seule fois sur l'ensemble des kmers** — LFMM : par phénotype ; PCADAPT : sur la pvalue **globale** `pcadapt$pvalues` (comme aujourd'hui, décision Q27), les pvalues par PC (`pvalue.PC1…PCK`) et `PC` (`get.pc`) restant informatives — et écrit `merged_{method}_outliers.csv` au même format qu'aujourd'hui (LFMM : `sequence, bedname, segment_nb`, pvalues par variable).
- `FDR` = q-value de Storey pour les deux méthodes (changement pour LFMM, où `fdr` valait BH). `BONFERONNI` garde son orthographe (valeur de config).
- `merge_method.R` écrit aussi `merged_{method}_outliers.fasta.gz`, en-tête `>{bedname}_{sequence}` (identifiant commun aux deux méthodes ; chaque kmer n'appartient qu'à un seul bed).

### Positions des outliers
- Suppression de `merge_kmer_position` **et** de `kmer_position_from_bam` (plus de `9.KMERPOSITION/`, `10.MERGE_KMERPOSITION/kmer_position_merged.txt`).
- `mapping_kmers_outliers` mappe le fasta des outliers ; `outliers_position` lit **uniquement le BAM** des outliers (pysam) pour les positions.
- Filtres dans `outliers_position` : `FILTER_FLAG`/`FILTER_QUAL` de la config + exclusion des alignements secondaires/supplémentaires (0x100/0x800). Le CSV garde tous les outliers avec une colonne `mapped` et la MAPQ.
- Coordonnées style BED : `chrom, start` (0-based, `reference_start`), `end, strand, mapq`. Pas de correction de brin (le calcul `POS - kmer_size - 1` actuel est faux).

### `10.OUTLIERS_{method}_POSITION/stats.txt`
TSV `metric	value` (plus de JSON ; adapter les deux `read_json` de `report.py`) :

| metric | source |
|---|---|
| `kmers_total` | somme des lignes des `.bim` de `3.TABLE2BED/` |
| `kmers_mapped` | somme des `reads mapped` des `{bed}_sorted.bam.stats` |
| `kmers_pass_filters` | primary mapped du flagstats `samtools_merge` |
| `outliers_total` | lignes de `merged_{method}_outliers.csv` |
| `outliers_mapped` | primary mapped du BAM des outliers |
| `outliers_pass_filters` | après filtres F/Q dans `outliers_position` |
| `pct_*` | pourcentages correspondants |
| `filter_flag`, `filter_qual` | valeurs utilisées |

- Fichier séparé `outliers_by_chrom.tsv` (`chrom, length, outliers_pass_filters, outliers_per_Mb`), toujours écrit (longueurs depuis l'en-tête BAM). Le rapport ne l'affiche que si la référence a ≤ `MAX_CONTIGS_REPORT` séquences.

### Nettoyage des fichiers
- Mapping (`mapping_kmers`, `mapping_kmers_outliers`, `mapping_contigs`) : pipe direct vers `samtools sort` (plus de BAM non trié) ; `.sai` en `temp()`.
- Par bed : `_sorted.bam` et `_FMQ.bam` en `temp()` ; le `.stats` du sorted reste en sortie permanente. `filter_bam` en un seul `samtools view -F … -q …`.
- Les bases KMC de `1.KMERS_MODULE/` sont **conservées** (réutilisables, ex. sexe).

### Bug : relance de pcadapt/lfmm
Cause : `generate_random_plot_segments()` tourne au parsing (liste vide au premier run → aucun plot ; tirage différent à la relance → `params` changé → rerun ; seul le n° de segment était tiré, pas le couple bed/segment).
- Fonction évaluée paresseusement après les checkpoints : liste triée de tous les couples `(bed, segment)`, tirage avec `random.Random(graine fixe)` ; chaque méthode prend les `NB_PLOTS` premiers de la même permutation.
- sNMF utilise le même tirage (mêmes segments) ; corriger le `return` mal placé dans `aggregate_segments_snmf` (seul le premier bed était utilisé). `SNMF/NB_PLOTS` = nombre de segments analysés par sNMF (clarifier le commentaire).
- Corriger `module.py` : `times_lfmm` lit `PARAMS/SNMF/NB_PLOTS` au lieu de `LFMM`.
- `split_bed.py` mélange les kmers avec `random.sample` sans graine : deux runs sur les mêmes données découpent des segments différents, donc des ACP par segment et des outliers différents (constaté sur DATATEST : 52 328 vs 52 344 outliers PCADAPT avec les mêmes 459 517 kmers). Ajouter la même graine interne (`global_variables.py`), passée en argument `--seed`.
- Les fichiers de segments `5.RANGES/{bed}/{i}.txt` n'ont pas de retour à la ligne final : en profiter pour en ajouter un.

### Bug : DAG du rapport
- `rule_graph` devient `localrule` et écrit seulement `REPORT/QMD/dag.dot` ; le rapport l'intègre via un bloc Quarto ```` ```{dot} ```` (`//| file: dag.dot`), sans binaire `dot`.
- Ajouter `graphviz` au `.def` (aligné sur le `Dockerfile`).

### Rapport Quarto
- `pcadapt.R` et `snmf.R` produisent des PNG (comme `lfmm.R`) ; les plots des segments tirés et les Manhattan sont intégrés dans le rapport.
- Liens relatifs via `os.path.relpath` (fin des `"../../../../../../` cassés).
- `references.bib` : supprimer doublons (`mergetags`, `snakemake`/`snakemake:2012`, `singularity`/`singularity:2017`) et restes du template (`lees2010theoretical`, `urmson2008autonomous`, `geiger2012we`) ; compléter les stubs (`seqtk`, `bedtools`, `mergetags`, `lfmm`, `snmf`) ; ajouter bwa-mem2, Apptainer, Quarto, LEA. Liste des DOI validée par l'user avant édition.

## Partie 2 — notebooks

- **Manhattan** : rendu dans le rapport + `.qmd` copié dans `REPORT/QMD/` pour être réadapté. Un Manhattan par phénotype LFMM / PC PCADAPT, colonnes `chrom, start…`.
  Nouveau paramètre `PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES: []` : vide → toutes les séquences si ≤ 100, sinon les 100 plus longues (signalé dans le rapport) ; non vide → uniquement celles-ci. `module.py` vérifie une liste de chaînes ; noms absents du BAM = avertissement dans le rapport.
- **sNMF** (`snmf_manipulation.qmd`) : template post-run copié dans `REPORT/QMD/`, chemins remplis depuis le run.
- **extract_clima** : outil **pré-run** autonome (pas dans le pipeline). `.qmd` 100 % R avec `geodata::worldclim_global` (plus de `raster::getData`, plus de `rpy2`). Entrée TSV `accession_id, latitude, longitude` (par nom de colonne) ; sortie `pheno.txt` au format iKISS ; pas d'ACP (faite par `PHENOTYPE_PCA_ANALYSIS`) ; heatmap de corrélation conservée ; liste explicite des échantillons supprimés pour NaN. Page de doc « Préparer un fichier phénotype climatique ».

## Partie 3 — détection du sexe

- Module `WORKFLOW/SEX_DETECTION` (pas d'option CLI `--sex-detection`, le CLI est généré par snakecdysis).
```yaml
PARAMS:
    SEX_DETECTION:
        COLUMN: 'sex'      # colonne de PHENOTYPE_FILE
        MALE: 1
        FEMALE: 2
        MIN_FREQ: 0.7      # fréquence minimale dans le sexe porteur
        MAX_FREQ: 0.3      # fréquence maximale dans l'autre sexe
```
- Validation `module.py` : `LFMM` et `ASSEMBLY_KMERS` obligatoires (PCADAPT non requis) ; `COLUMN` présente dans `PHENOTYPE_FILE` avec exactement les valeurs `MALE`/`FEMALE`.
- Si `PHENOTYPE_PCA_ANALYSIS: true`, `pca_from_phenotype.py` exclut `COLUMN` de l'ACP et la rajoute telle quelle à côté des PCs.
- Sélection des kmers sexe : depuis `merged_LFMM_pvalues.csv`, correction `CORRECTION`/`ALPHA` sur la colonne sexe sur tous les kmers.
- Classification : `MALE` = `M1 ≥ MIN_FREQ` et `F1 ≤ MAX_FREQ` ; `FEMALE` = inverse ; sinon `NONE`. Fréquences divisées par les vrais effectifs (pas le 5 codé en dur du notebook).
- Rule `sex_kmers` : `filter_kmers` sur `2.KMERS_TABLE/kmers_table` + script Python → `17.SEX_DETECTION/sex_kmers.tsv` (`sequence, nM1, nM0, nF1, nF0, M1, F1, class`), `male_kmers.fasta`, `female_kmers.fasta`.
- Rule `sex_contigs` : mapping des deux fasta sur les contigs mergetags de `11.ASSEMBLY_OUTLIERS_LFMM` (mode bwa de `MAPPING_KMERS`), `samtools coverage` → `contigs_sex_kmers.tsv` (`contig, n_male_kmers, n_female_kmers, z_male, z_female`).
- Rapport : effectifs par classe, scatter M1 vs F1, top contigs par z-score.

## Partie 4 — genome offset

- Indépendant de la détection du sexe. Module `WORKFLOW/GENOME_OFFSET`, requiert `LFMM`.
```yaml
PARAMS:
    GENOME_OFFSET:
        CLIMATE_FILE: ''    # manifeste TSV
        K: 4                # facteurs latents de genetic.offset (indépendant de LFMM/K)
        PCA_VARIANCE: 95    # % de variance cumulée pour le nb de PCs climatiques
        EXCLUDE_VARS: []    # variables à ignorer (ex. onset, cessation)
```
- Manifeste `CLIMATE_FILE` : une ligne par scénario, colonnes `model	reference	past	future` (chemins explicites). `{model}` = wildcard → un job par modèle dans `18.GENOME_OFFSET/{model}/`, plus `18.GENOME_OFFSET/genome_offset_all_models.tsv`.
- `module.py` : fichiers existants, `model` uniques, colonne `accession` et `lat`/`lon` (variantes de casse acceptées) dans la référence ; accessions vs `PHENOTYPE_FILE` = avertissement seulement.
- Variables climatiques : colonnes numériques communes aux 3 fichiers, hors `accession`, coordonnées (toujours exclues en interne) et `EXCLUDE_VARS`. Gère CSV à virgules, colonne d'index sans nom et colonne texte `models`.
- Génotypes : pour chaque `bedname` des outliers LFMM, `BEDMatrix` sur `3.TABLE2BED/{bedname}.bed`, colonnes des outliers par nom (`sequence`), `cbind` avec contrôle de l'ordre des `.fam`. Plus de `kmer_list` ni de segments. Tous les outliers LFMM sont utilisés.
- Script `genome_offset.R` (optparse), rule `genome_offset` : ACP sur la référence, projection past/future ; offset `reference → future` ; `past` sert aux plots de comparaison des projections.
- Sorties par modèle : `genome_offset.tsv` (`accession, offset`), accessions retenues/supprimées, PNG (projections ACP, offset, `offset_map.png` avec emprise calculée depuis la bbox des coordonnées, plus d'Afrique en dur). Le fichier passeport n'est plus utilisé. Section rapport comparant les modèles.
- Le notebook utilise `outliers_df$kmer` : en iKISS la colonne est `sequence`.

## Jeu de test

- DATATEST (`/data/TESTHIBA/TEST/DATATEST`, 7 échantillons `Clone*`) : `group` (1/2) sert de colonne sexe de test.
- `DATATEST/climate/` construit par `ikiss/useful_scripts/make_datatest_climate.py` depuis `~/Documents/2025/TEST_IKISS/stage_hiba_kgo/files` : 7 accessions tirées (graine fixe) parmi les 261 communes aux 7 fichiers, renommées en `Clone*`, format réel conservé ; manifeste `climat.txt` avec 3 modèles (CanESM5, INM-CM4-8, MPI-ESM1-2-HR, ssp585).
- `data_test_config.yaml` active `SEX_DETECTION` et `GENOME_OFFSET` (`K: 2`, `EXCLUDE_VARS: ['onset', 'cessation']`). L'user met à jour `DATATEST.zip` sur itrop.ird.fr.

## Ordre de mise en œuvre

| Phase | Contenu | Validation |
|---|---|---|
| 0. Container | Toutes les dépendances d'un coup dans `.def` **et** `Dockerfile` : `pysam` (env Python du container), `data.table`, `qvalue`, `graphviz`, `rnaturalearth`/`rnaturalearthdata`/`sf`, `LEA` avec `genetic.offset` (+ ce que `genome_offset.R` utilise réellement). Données climat DATATEST. | build `.sif` local, `R -e 'library(...)'` |
| 1. Partie 1 | 3 commits : (a) segments + correction génome-entier ; (b) positions par BAM + stats ; (c) nettoyage + DAG + rapport | `snakemake -n`, puis DATATEST lancé **deux fois** : la 2e ne doit rien relancer |
| 2. Partie 2 | Manhattan + `PLOT_CHROMOSOMES`, template sNMF, `extract_clima` | rendu du rapport |
| 3. Partie 3 | `SEX_DETECTION` | DATATEST avec `group` |
| 4. Partie 4 | `GENOME_OFFSET` | DATATEST avec 3 modèles climatiques |
| 5. Docs | Sphinx (nouveaux modules, manifeste climat, `extract_clima`), mise à jour `CLAUDE.md` | `make html` |
