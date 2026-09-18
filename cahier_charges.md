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


## Deuxième partie

- j'ai un jupyter dans le dossier `notebook/manhattan_plot.ipynb` je voudrais adapter les jupyter pour faire des manhattan plots des kmers outliers et des contigs de kmers sur le génome de reference et les proposer comme des fichiers quarto qui peuvent etre adaptés par l'user apres avoir lancé ikiss. il y a aussi `notebook/snmf_manipulation.qmd` et `extract_clima`.

## Troisième partie

### nouveaux paramettres

- on ajoute une option `ikiss --sex-detection` ca lancé tout `ikiss en mode lfmm` puis lance un script python qui sera cree en prenant en compte le code que j'ai mis et l'analyse fait dans le jupyter `/home/orjuela/Documents/2025/chamadorea/test_kmers/analyse_chamadorea_sex.ipynb`
surement pour cela il faudra ajouter une rule `filter_kmers -t ../2.KMERS_TABLE/kmers_table -k merged_lfmm_pvalues.kmerlist -o filter_table_lfmm.txt` ou merged_lfmm_pvalues.kmerlist correspond aux kmers outliers detectés par lfmm. dans le fichier pheno.txt est analysé la colonne group ou sex, et il faudra qu'elle soit donnée par l'user si jamais il y a plus d'informations on ne prendra cette info pour distinguer les males/femelles.


## Quatrieme partie

- on ajoute des nouvelles rules kmers_genome_offset et on integre le script  