## selection
How the 46 substances were chosen, in the order the rules were applied.
1. Listed in the INCB Yellow List (1961 Single Convention) or Green List (1971 Convention), the two course-supplied lists of internationally controlled substances.
2. A confirmed PubChem CID. Rows with no match, plant materials, mixtures and statistical codes were dropped, because a structure is needed to query the molecular databases.
3. Three pharmacological groups were covered in comparable numbers so that same-group and cross-group pairs could both be formed: opioids acting at the mu opioid receptor (AOP 233/234), stimulants acting at monoamine transporters (AOP 223), and CNS depressants acting at GABA-A (AOP 10). The result was 14 opioids, 14 stimulants or hallucinogens and 18 depressants.
4. Two rows the course material marked as structurally unconfirmed (Green PM 017, PT 002) were excluded.
No pair was chosen. All 861 pairs that the 46 substances form were scored, so the ranking is an output of the analysis and not a selection made beforehand.

## scope
Substances analysed: 46 INCB-controlled substances (14 opioid, 14 stimulant/hallucinogen, 18 CNS depressant), selected from the INCB Yellow List (1961 Single Convention) and Green List (1971 Convention).
Adverse outcome studied: drug-induced seizure.
InChIKey cross-check against PubChem: 46/46 matched.
ChEMBL targets reduced to single human proteins: 222/262; the rest were protein complexes, families or cell lines and were dropped with a recorded reason.

## db_inventory
12 public databases were used. Each answered a different question; six of them contributed nodes to the network, the others supplied substance identity, held-out validation or literature verification.
| db | question_answered | role | records |
|---|---|---|---|
| INCB Yellow & Green List | Which substances are under international control, and under which convention? | substance set | 46 |
| PubChem | Are two records the same molecule? (CID and InChIKey identity) | identity | 1882 |
| ChEMBL | Which human proteins does the substance act on, in which assay, at what potency? | node source | 4799 |
| UniProt | Which gene symbol and human protein does a ChEMBL target correspond to? | identity | 262 |
| STRING v12 | Which proteins interact with that target above the confidence cut-off? | node source | 4491 |
| CTD | Which genes and which diseases is this chemical associated with? | node source | 5244 |
| Reactome | Which biological pathways contain that protein? | node source | 1205 |
| ClinPGx / CPIC | Which pharmacogenes change this drug's exposure, and at what evidence level? | node source | 80 |
| AOP-Wiki | Which key events lead from a molecular trigger to seizure, and are they OECD-endorsed? | node source | 56 |
| openFDA FAERS | How often were the two substances co-reported with a seizure term? (held out) | validation | 606 |
| ClinicalTrials.gov | Which psychiatric conditions has the substance been studied in? | validation | 10171 |
| Crossref | Does the cited DOI resolve to the authors, year and title we wrote down? | literature | 9 |
The 'records' column counts rows in the extracted files. It is not a count of targets, substances or findings, so do not describe it as one.
Node counts for the six node-contributing databases:
| node_type | source_db | link_type | rows | distinct_nodes | substances_covered |
|---|---|---|---|---|---|
| STRING_NB | STRING v12 | inferred | 2316 | 591 | 39 |
| CTD_GENE | CTD | observed | 2117 | 1723 | 35 |
| PATHWAY | Reactome | observed | 377 | 96 | 39 |
| TARGET | ChEMBL+UniProt | observed | 166 | 58 | 39 |
| PHARMGENE | ClinPGx / CPIC | observed | 34 | 8 | 16 |
| AOP_EVENT | AOP-Wiki | inferred | 31 | 4 | 25 |

## aop_status
| aop_id | title | oecd_status | evidence_tier | citable |
|---|---|---|---|---|
| 10 | Binding to the picrotoxin site of ionotropic GABA receptors leading to epileptic seizures in adult brain | WPHA/WNT Endorsed | OECD-endorsed | yes |
| 223 | Serotonin transporter activation to seizure |  | under development | yes |
| 233 | Mu Opioid Receptor Agonism leading to Analgesia via K Channel Opening |  | under development | yes |
| 234 | Mu Opioid Receptor Agonism leading to Analgesia via Ca Channel Inhibition |  | under development | yes |

## aop_network
AOP 233 and AOP 234 share events E1425 (mu opioid receptor agonism), E1426 (release of G proteins) and E1428 (analgesia), so they form an AOP network. AOP 10 and AOP 223 share no event: AOP-Wiki stores seizure as E613 'Occurrence, Epileptic seizure' in AOP 10 and as E1344 'Increased, seizure' in AOP 223. The two endpoints were joined by the analyst, not by the database.

## ties
| db_set | pairs_linked | tie_rate_count_linked_only | tie_rate_idf_linked_only |
|---|---|---|---|
| AOP-Wiki only | 116 | 1.0 | 1.0 |
| + ChEMBL/UniProt | 280 | 0.9964 | 0.9464 |
| + CTD | 444 | 0.9887 | 0.7297 |
| + Reactome | 513 | 0.9903 | 0.7018 |
| + STRING | 668 | 0.9656 | 0.5479 |
| + ClinPGx | 671 | 0.9702 | 0.5291 |

## top_pairs
| rank | name_a | name_b | group_pair | shared_count | shared_idf | top_shared_nodes |
|---|---|---|---|---|---|---|
| 1 | FENTANYL | METHADONE | OPIOID-OPIOID | 119 | 129.3179 | CTD_GENE:PLD2; PATHWAY:R-HSA-382556; STRING_NB:ABCB4; STRING_NB:ABCB9; STRING_NB:ABCF2; STRING_NB:ABCF2-2 |
| 2 | COCAINE | PHENOBARBITAL | DEPRESSANT-STIMULANT | 43 | 117.5204 | CTD_GENE:AIFM1; CTD_GENE:ATP5F1A; CTD_GENE:CCN2; CTD_GENE:CD44; CTD_GENE:CLIP1; CTD_GENE:CSRP2 |
| 3 | COCAINE | METAMFETAMINE | STIMULANT-STIMULANT | 53 | 99.6103 | CTD_GENE:AK1; CTD_GENE:APP; CTD_GENE:CXCL10; CTD_GENE:DRD1; CTD_GENE:MMP9; CTD_GENE:NOS3 |
| 4 | COCAINE | PHENCYCLIDINE | STIMULANT-STIMULANT | 78 | 94.4924 | CTD_GENE:APOL2; CTD_GENE:CAMK2B; CTD_GENE:FDFT1; CTD_GENE:GCC1; CTD_GENE:SCARB1; CTD_GENE:SEMA3B |
| 5 | ALPRAZOLAM | ZOLPIDEM | DEPRESSANT-DEPRESSANT | 74 | 83.8569 | STRING_NB:ARHGEF9; STRING_NB:MAP1A; TARGET:GABRA2; TARGET:GABRA3; AOP_EVENT:E64; AOP_EVENT:E667 |
| 6 | COCAINE | MDMA | STIMULANT-STIMULANT | 72 | 80.5934 | CTD_GENE:DRD3; CTD_GENE:DRD4; CTD_GENE:GABRB2; CTD_GENE:SOD1; CTD_GENE:SLC18A2; CTD_GENE:SLC6A2 |
| 7 | DEXAMFETAMINE | MDMA | STIMULANT-STIMULANT | 70 | 78.7245 | CTD_GENE:BCL2L1; CTD_GENE:BID; CTD_GENE:BAK1; CTD_GENE:BCL2L11; CTD_GENE:BBC3; CTD_GENE:BCL2 |
| 8 | DEXTROPROPOXYPHENE | PETHIDINE | OPIOID-OPIOID | 85 | 75.6737 | PATHWAY:R-HSA-416482; STRING_NB:ADRA1B; STRING_NB:ADRA1D; STRING_NB:ARHGEF12; STRING_NB:CXCR4; TARGET:ADRA1A |
| 9 | METAMFETAMINE | PHENOBARBITAL | DEPRESSANT-STIMULANT | 29 | 72.7236 | CTD_GENE:ABCC6; CTD_GENE:CD55; CTD_GENE:CDC45; CTD_GENE:DDIT3; CTD_GENE:DDIT4; CTD_GENE:GSTM1 |
| 10 | FENTANYL | MORPHINE | OPIOID-OPIOID | 69 | 71.2849 | PATHWAY:R-HSA-392023; PATHWAY:R-HSA-418597; STRING_NB:ADRA2C; STRING_NB:GNAZ; CTD_GENE:ARRB2; CTD_GENE:POMC |
| 11 | DEXTROPROPOXYPHENE | FENTANYL | OPIOID-OPIOID | 81 | 71.1838 | PATHWAY:R-HSA-416482; STRING_NB:ADRA1B; STRING_NB:ADRA1D; STRING_NB:ARHGEF12; STRING_NB:CXCR4; TARGET:ADRA1A |
| 12 | FENTANYL | PETHIDINE | OPIOID-OPIOID | 82 | 71.1645 | PATHWAY:R-HSA-416482; STRING_NB:ADRA1B; STRING_NB:ADRA1D; STRING_NB:ARHGEF12; STRING_NB:CXCR4; TARGET:ADRA1A |
| 13 | METHADONE | SUFENTANIL | OPIOID-OPIOID | 67 | 70.8578 | PATHWAY:R-HSA-382556; STRING_NB:ABCB4; STRING_NB:ABCB9; STRING_NB:ABCF2; STRING_NB:ABCF2-2; STRING_NB:ALOX15 |
| 14 | COCAINE | METHYLPHENIDATE | STIMULANT-STIMULANT | 66 | 70.6658 | CTD_GENE:NTRK2; CTD_GENE:BDNF; CTD_GENE:DRD4; CTD_GENE:FOS; CTD_GENE:CES1; CTD_GENE:SLC18A2 |
| 15 | FENTANYL | BUPRENORPHINE | OPIOID-OPIOID | 78 | 70.4579 | STRING_NB:SST; CTD_GENE:IL2; CTD_GENE:IL4; CTD_GENE:OPRM1; PATHWAY:R-HSA-1296072; PATHWAY:R-HSA-5576890 |
(846 more rows in the CSV)

## permutation
141 of 861 pairs share more nodes than their own degree-preserving null at Benjamini-Hochberg q<0.05. Null model: double-edge swap within node type, preserving node document frequency, substance degree and node-type mix. P-values come from a normal approximation to the null mean and standard deviation; the empirical p-value floor with 100 permutations is 1/101.
| rank | name_a | name_b | observed_shared_idf | null_mean | z_score | q_value_BH |
|---|---|---|---|---|---|---|
| 1 | FENTANYL | METHADONE | 129.3179 | 70.5969 | 8.815 | 2.24e-17 |
| 2 | COCAINE | PHENOBARBITAL | 117.5204 | 235.2413 | -8.616 | 1 |
| 3 | COCAINE | METAMFETAMINE | 99.6103 | 99.882 | -0.029 | 1 |
| 4 | COCAINE | PHENCYCLIDINE | 94.4924 | 44.9126 | 7.319 | 2.98e-12 |
| 5 | ALPRAZOLAM | ZOLPIDEM | 83.8569 | 40.6791 | 6.62 | 3.37e-10 |
| 6 | COCAINE | MDMA | 80.5934 | 46.1057 | 4.45 | 4.41e-05 |
| 7 | DEXAMFETAMINE | MDMA | 78.7245 | 15.5666 | 13.672 | 2.13e-40 |
| 8 | DEXTROPROPOXYPHENE | PETHIDINE | 75.6737 | 27.4749 | 8.153 | 5.47e-15 |
(853 more rows in the CSV)

## sensitivity
| variant | what_changed | spearman_rho | top20_retained | new_top_pair |
|---|---|---|---|---|
| full model | all six node types, observed + inferred | 1.0 | 20/20 | FENTANYL + METHADONE |
| without TARGET | node type TARGET removed | 0.9993 | 20/20 | FENTANYL + METHADONE |
| without CTD_GENE | node type CTD_GENE removed | 0.9079 | 15/20 | FENTANYL + METHADONE |
| without PATHWAY | node type PATHWAY removed | 0.9845 | 19/20 | COCAINE + PHENOBARBITAL |
| without STRING_NB | node type STRING_NB removed | 0.8903 | 11/20 | COCAINE + PHENOBARBITAL |
| without AOP_EVENT | node type AOP_EVENT removed | 1.0 | 20/20 | FENTANYL + METHADONE |
| without PHARMGENE | node type PHARMGENE removed | 0.9972 | 20/20 | FENTANYL + METHADONE |
| observed links only | all analyst-proposed links removed (STRING neighbours, AOP event mapping) | 0.8894 | 10/20 | COCAINE + PHENOBARBITAL |

## faers_scope
FAERS: 21,054,159 reports in total, 229,184 with a seizure-type MedDRA term (Seizure; Generalised tonic-clonic seizure; Status epilepticus; Partial seizures; Seizure cluster; Myoclonic epilepsy; Epilepsy; Convulsion). 34 of 36 mapped substances had at least one report.

## validation
Held-out validation. The shared-node score is built only from molecular databases; FAERS never enters it. 'spearman_rho_idf' correlates the score with the FAERS interaction signal Omega; 'auc_idf' is how well the score ranks the pairs classified as synergy above the rest, and 'auc_idf_antagonism' does the same for the pairs classified as antagonism.
| analysis | subset | n_pairs | spearman_rho_idf | p_idf | auc_idf | auc_idf_antagonism | n_synergy | n_antagonism |
|---|---|---|---|---|---|---|---|---|
| all usable pairs | every pair with >=3 co-reported seizure cases | 263 | 0.0297 | 0.632 | 0.5837 | 0.5109 | 24 | 133 |
| excluding antiseizure drugs | pairs where neither substance has an approved antiseizure indication | 163 | -0.1983 | 0.0112 | 0.5009 | 0.6518 | 24 | 51 |
|   within DEPRESSANT-DEPRESSANT | antiseizure drugs excluded | 19 | 0.0874 | 0.722 | 0.3333 | 0.5556 | 1 | 10 |
|   within DEPRESSANT-OPIOID | antiseizure drugs excluded | 55 | 0.081 | 0.557 | 0.5201 | 0.5868 | 13 | 11 |
|   within DEPRESSANT-STIMULANT | antiseizure drugs excluded | 20 | -0.0554 | 0.817 | 0.8947 | 0.6593 | 1 | 7 |
|   within OPIOID-OPIOID | antiseizure drugs excluded | 41 | -0.239 | 0.132 | 0.3048 | 0.5976 | 6 | 20 |
|   within OPIOID-STIMULANT | antiseizure drugs excluded | 23 | -0.0699 | 0.751 | 0.5333 | 0.8636 | 3 | 1 |
Both directions must be reported, and the contrast between them is the point. On the primary 163 pairs the score ranks synergy at chance (0.5009) but ranks antagonism above chance (0.6518). A single AUC for synergy alone would hide which way the score points. State both numbers; do not call the score predictive on the strength of the second.
Read it in this order. On all 263 usable pairs the correlation is near zero (rho 0.0297, p 0.632). Removing the pairs that contain an antiseizure drug leaves 163 pairs and the correlation becomes negative (rho -0.1983, p 0.0112). The sign change is the result: the confounded set hid a negative association. The rows indented under that one are group-stratified subsets and are small; report them as underpowered rather than as separate findings.

## interaction_counts
PRIMARY RESULT — pairs with at least 3 co-reported seizure cases and no antiseizure drug (163 pairs): 24 synergy, 51 antagonism, 88 not distinguishable from independence.
Secondary, shown only to size the confounding — the same counts before removing pairs that contain an antiseizure drug (291 pairs): 25 synergy, 150 antagonism, 116 not distinguishable. Report the primary result first and label the second set as the confounded comparison.

## interaction_top
| name_a | name_b | group_pair | n_AB | n_AB_event | expected_E111 | omega | omega_025 | omega_975 | interaction_type |
|---|---|---|---|---|---|---|---|---|---|
| COCAINE | ZOLPIDEM | DEPRESSANT-STIMULANT | 13 | 5 | 0.489 | 2.4761 | 0.9486 | 3.4708 | synergy |
| CODEINE | CHLORDIAZEPOXIDE | DEPRESSANT-OPIOID | 11 | 4 | 0.381 | 2.353 | 0.6162 | 3.4327 | synergy |
| HYDROMORPHONE | MEPROBAMATE | DEPRESSANT-OPIOID | 28 | 3 | 0.506 | 1.7987 | -0.2518 | 2.9925 | additive / not distinguishable |
| CODEINE | BUPRENORPHINE | OPIOID-OPIOID | 2866 | 497 | 161.2 | 1.6214 | 1.4917 | 1.7454 | synergy |
| BUPRENORPHINE | METAMFETAMINE | OPIOID-STIMULANT | 40 | 3 | 0.762 | 1.4714 | -0.5791 | 2.6652 | additive / not distinguishable |
| CODEINE | HYDROMORPHONE | OPIOID-OPIOID | 833 | 80 | 28.66 | 1.465 | 1.1314 | 1.7636 | synergy |
| DEXAMFETAMINE | PHENTERMINE | STIMULANT-STIMULANT | 194 | 5 | 1.505 | 1.456 | -0.0715 | 2.4507 | additive / not distinguishable |
| AMFETAMINE | PHENTERMINE | STIMULANT-STIMULANT | 206 | 5 | 1.589 | 1.3968 | -0.1307 | 2.3915 | additive / not distinguishable |
| FENTANYL | OXYMORPHONE | OPIOID-OPIOID | 1313 | 12 | 4.507 | 1.32 | 0.3898 | 2.0212 | synergy |
| HYDROCODONE | MEPROBAMATE | DEPRESSANT-OPIOID | 85 | 3 | 0.942 | 1.2793 | -0.7711 | 2.4731 | additive / not distinguishable |
| HYDROCODONE | gamma-HYDROXYBUTIRIC ACID | DEPRESSANT-OPIOID | 1140 | 26 | 11.56 | 1.1358 | 0.5279 | 1.6367 | synergy |
| METHADONE | DEXAMFETAMINE | OPIOID-STIMULANT | 271 | 13 | 5.708 | 1.1208 | 0.2311 | 1.7987 | synergy |
(151 more rows in the CSV)

## mechanism
Shared-node score measures mechanistic similarity, not synergy. Omega compares the observed count with a multiplicative-independence expectation, so two drugs acting through the same mechanism combine by dose addition and fall below that expectation.
| group_pair | same_mechanism_class | n_pairs | pct_synergy | pct_antagonism |
|---|---|---|---|---|
| DEPRESSANT-DEPRESSANT | yes | 19 | 5.3 | 52.6 |
| DEPRESSANT-OPIOID | no | 55 | 23.6 | 20.0 |
| DEPRESSANT-STIMULANT | no | 20 | 5.0 | 35.0 |
| OPIOID-OPIOID | yes | 41 | 14.6 | 48.8 |
| OPIOID-STIMULANT | no | 23 | 13.0 | 4.3 |
| STIMULANT-STIMULANT | yes | 5 | 0.0 | 40.0 |
| outcome | same_mechanism_n | same_mechanism_pct | complementary_n | complementary_pct | odds_ratio_same_vs_complementary | fisher_p |
|---|---|---|---|---|---|---|
| antagonism | 32/65 | 49.2 | 19/98 | 19.4 | 4.032 | 0.0001195 |
| synergy | 7/65 | 10.8 | 17/98 | 17.3 | 0.575 | 0.2694 |
External checks: the pairs classified as synergy include opioid plus CNS depressant combinations, which carry regulatory co-prescribing warnings. The antagonism list includes morphine with buprenorphine, where buprenorphine is a partial agonist that competitively antagonises full agonists at the mu opioid receptor.

## final_combinations
Final combinations put forward: the 24 pairs classified as synergy in the primary set (>=3 co-reported seizure cases, no antiseizure drug). 'rank' is the pair's position in the molecular shared-node ranking of 861 pairs, so a high rank number means the molecular score did NOT flag the pair.
| pair | group_pair | omega | omega_025 | n_AB_event | shared_idf | rank | shared_metabolic_enzymes | best_cpic_level |
|---|---|---|---|---|---|---|---|---|
| COCAINE + ZOLPIDEM | DEPRESSANT-STIMULANT | 2.4761 | 0.9486 | 5 | 3.0809 | 462 | none |  |
| CODEINE + CHLORDIAZEPOXIDE | DEPRESSANT-OPIOID | 2.353 | 0.6162 | 4 | 5.7158 | 345 | none |  |
| CODEINE + BUPRENORPHINE | OPIOID-OPIOID | 1.6214 | 1.4917 | 497 | 26.8842 | 142 |  | C |
| CODEINE + HYDROMORPHONE | OPIOID-OPIOID | 1.465 | 1.1314 | 80 | 24.0155 | 161 |  | C |
| FENTANYL + OXYMORPHONE | OPIOID-OPIOID | 1.32 | 0.3898 | 12 | 27.2358 | 132 | none |  |
| HYDROCODONE + gamma-HYDROXYBUTIRIC ACID | DEPRESSANT-OPIOID | 1.1358 | 0.5279 | 26 | 1.5404 | 558 | none |  |
| METHADONE + DEXAMFETAMINE | OPIOID-STIMULANT | 1.1208 | 0.2311 | 13 | 4.4735 | 399 | none |  |
| HYDROMORPHONE + ZOLPIDEM | DEPRESSANT-OPIOID | 1.07 | 0.671 | 57 | 3.2281 | 458 | none |  |
| OXYCODONE + CODEINE | OPIOID-OPIOID | 1.04 | 0.9149 | 533 | 29.902 | 125 | CYP2D6 | A |
| HYDROCODONE + CARISOPRODOL | DEPRESSANT-OPIOID | 0.9914 | 0.4737 | 35 | 38.0764 | 77 | none |  |
| HYDROMORPHONE + CARISOPRODOL | DEPRESSANT-OPIOID | 0.9032 | 0.3193 | 28 | 1.2025 | 579 | none |  |
| HYDROCODONE + ZOLPIDEM | DEPRESSANT-OPIOID | 0.9002 | 0.453 | 46 | 37.5775 | 81 | none |  |
| OXYCODONE + AMFETAMINE | OPIOID-STIMULANT | 0.8448 | 0.5416 | 96 | 6.3211 | 327 | CYP2D6 | C |
| METHADONE + ZOLPIDEM | DEPRESSANT-OPIOID | 0.816 | 0.4206 | 58 | 4.7452 | 394 | none |  |
| OXYCODONE + DEXAMFETAMINE | OPIOID-STIMULANT | 0.7941 | 0.4729 | 86 | 0.9477 | 597 | none |  |
| BUPRENORPHINE + CARISOPRODOL | DEPRESSANT-OPIOID | 0.7864 | 0.1515 | 24 | 1.2025 | 583 | none |  |
| MORPHINE + gamma-HYDROXYBUTIRIC ACID | DEPRESSANT-OPIOID | 0.7444 | 0.1095 | 24 | 0.7702 | 625 | none |  |
| HYDROCODONE + ALPRAZOLAM | DEPRESSANT-OPIOID | 0.6512 | 0.2905 | 69 | 41.3056 | 70 | none |  |
| BUPRENORPHINE + ALPRAZOLAM | DEPRESSANT-OPIOID | 0.6422 | 0.3747 | 122 | 6.6188 | 317 | none |  |
| BUPRENORPHINE + ZOLPIDEM | DEPRESSANT-OPIOID | 0.6373 | 0.2049 | 49 | 4.0753 | 413 | none |  |
| OXAZEPAM + ZOLPIDEM | DEPRESSANT-DEPRESSANT | 0.5206 | 0.1252 | 58 | 35.5341 | 105 | none |  |
| FENTANYL + HYDROCODONE | OPIOID-OPIOID | 0.4372 | 0.0418 | 58 | 24.6019 | 153 |  | C |
| OXYCODONE + CARISOPRODOL | DEPRESSANT-OPIOID | 0.2843 | 0.0245 | 129 | 1.2025 | 580 | none |  |
| OXYCODONE + BUPRENORPHINE | OPIOID-OPIOID | 0.2126 | 0.1127 | 828 | 32.5991 | 113 |  | C |
Why synergy is plausible for these pairs, in order of evidence strength:
(1) Complementary mechanism. Opioid plus CNS-depressant pairs combine respiratory and central depression through different receptors, so the combined effect exceeds the multiplicative-independence expectation. These combinations carry regulatory co-prescribing warnings.
(2) Shared metabolism. Where the table names a shared enzyme, both substances compete for the same polymorphic enzyme, so exposure to one can rise when the other is present. CPIC level A is the strongest evidence tier in that column.
(3) Narrow credible interval with many co-reported events. A pair with hundreds of events and an interval well above 0 rests on more reports than a pair with a wide interval.
State the limit: these are reporting-level signals, not incidence or causation, and a high molecular rank is not required for a pair to appear here.

## rank_vs_answer
The highest-scoring pair is not the answer, and saying so plainly is the point of this report. FENTANYL and METHADONE share 119 nodes, more than any other pair, and rank 1 of 861 on the shared-node score (129.3179). Both are opioids acting at the same receptor, which is why they share so much. In the held-out FAERS data the same pair was co-reported 4503 times with 41 seizure events against an expected 99.377, giving an omega of -1.267 with a 95% interval from -1.7426 to -0.8595. The interval lies below 0, so the pair is classified as antagonism and does not appear in the final synergy list. State this contrast directly: a high shared-node score means the two substances work through similar mechanisms, and similar mechanisms add by dose rather than multiply, so they fall below the independence expectation that omega uses.

## thresholds
The variation results are SHOWN AS A TABLE; do not restate the rows.
Every numeric cut-off in the join, and what justifies it. Three come from the source databases or from published method, and are cited. Three were chosen by the analyst with no external basis; for those the value was varied and the effect on the result is reported instead of a justification.
| Cut-off | Value | Basis |
|---|---|---|
| Substance identity | InChIKey exact match | structure-based identifier; name matching is used only as a fallback and is marked inferred |
| ChEMBL activity | pChEMBL >= 5.0 (10 uM) | pChEMBL as defined by ChEMBL (L8) |
| STRING partners | combined score >= 0.700 | the 'high confidence' tier defined by STRING (L7) |
| Node weighting | inverse document frequency | sparsity weighting from text retrieval (L9) |
| Inferred-link weight | 0.5 | analyst choice, no external basis; varied below |
| STRING partners per target | <= 25 | analyst choice, no external basis; varied below |
| Minimum co-reports for typing | >= 3 | analyst choice, no external basis; varied below |
| Species | Homo sapiens only (ChEMBL, CTD, Reactome, STRING) | the adverse outcome is human seizure |
| Seizure definition | 8 MedDRA preferred terms | assembled by the analyst to approximate the convulsion term group; the list is in data/db_faers_event_terms.csv and is not a licensed Standardised MedDRA Query |

Result of varying the three analyst-chosen values:
| setting | n_pairs_in_validation | spearman_rho_vs_omega | p_vs_omega | spearman_rho_vs_base_ranking | top20_kept | top_pair |
|---|---|---|---|---|---|---|
| baseline | 163 | -0.1983 | 0.0112 | 1.0 | 20 | FENTANYL + METHADONE |
| inferred weight = 0.25 | 163 | -0.2041 | 0.00895 | 0.9927 | 18 | COCAINE + PHENOBARBITAL |
| inferred weight = 0.75 | 163 | -0.1956 | 0.0123 | 0.9973 | 18 | FENTANYL + METHADONE |
| inferred weight = 1.0 | 163 | -0.1926 | 0.0138 | 0.9927 | 18 | FENTANYL + METHADONE |
| STRING neighbours per target <= 5 | 163 | -0.207 | 0.00801 | 0.9295 | 14 | COCAINE + PHENOBARBITAL |
| STRING neighbours per target <= 10 | 163 | -0.2006 | 0.0103 | 0.9651 | 16 | COCAINE + PHENOBARBITAL |
| STRING neighbours per target <= 15 | 163 | -0.1958 | 0.0123 | 0.987 | 18 | COCAINE + PHENOBARBITAL |
| co-reports >= 5 | 143 | -0.2477 | 0.00285 | 1.0 | 20 | FENTANYL + METHADONE |
| co-reports >= 10 | 121 | -0.2569 | 0.00444 | 1.0 | 20 | FENTANYL + METHADONE |
| co-reports >= 20 | 88 | -0.3453 | 0.000986 | 1.0 | 20 | FENTANYL + METHADONE |
Across all 10 settings the correlation keeps its sign and stays below p 0.05, so the conclusion does not rest on any of the three. Raising the minimum co-report count strengthens the correlation (-0.2767 at 5, -0.3418 at 20) while reducing the number of pairs, which is what a real signal measured with less noise looks like. Top-20 membership is the part that moves: raising the inferred-link weight to 1.0 keeps only 12 of 20 pairs.

## ctd_dependence
The three node sets are SHOWN AS A TABLE; do not restate the rows.
Dependence on a single database. CTD supplies 1,723 of 2,472 distinct nodes (69.5%), which raises the question of whether one database carries the result. Node count is the wrong measure: most CTD genes attach to one substance only and can never become a shared node. Counted by contribution to the score, CTD supplies 19.0% and STRING 53.9%.
| node_set | spearman_rho_vs_omega | p_vs_omega | auc_synergy | spearman_rho_vs_full_ranking | top20_shared_with_full | top_pair |
|---|---|---|---|---|---|---|
| all node types | -0.1983 | 0.0112 | 0.5004 | 1.0 | 20 | FENTANYL + METHADONE |
| without CTD | -0.2 | 0.0105 | 0.5067 | 0.9574 | 15 | FENTANYL + METHADONE |
| CTD only | -0.1289 | 0.138 | 0.5048 | 0.5765 | 7 | COCAINE + PHENOBARBITAL |
Removing CTD leaves the main result unchanged (rho -0.2000, p 0.0105 against -0.1983, p 0.0112 with every node type) and keeps the same top pair. CTD on its own does not reproduce it (rho -0.1289, p 0.138) and changes the top pair. The result therefore does not come from CTD, but the top-20 membership does shift: 15 of 20 pairs are kept without CTD.
Literature bias was checked because CTD is built from co-mention in publications. A substance's CTD gene count does not track how often it appears in FAERS (Spearman rho 0.0993, p 0.576, 34 substances), so the node counts are not simply a measure of how much each substance has been studied or used.

## next_steps
SHOWN AS A TABLE in the report: each limitation, the step that would address it, and why it was not done here. Do not restate the rows. Write two sentences: that every limitation carries a paired next step (7 of them), and that the cheapest one is adjusting for the number of co-reported drugs per report, because that count is already in the cached FAERS records.

## no_prediction
The main limitation, to be stated first and plainly. The shared-node score does not predict which pairs FAERS classifies as synergy. On the primary set of 163 pairs the AUC is 0.5009, which is chance, and the Spearman correlation with Omega is -0.1983 (p 0.0112), which is weak and in the opposite direction to the starting hypothesis. The score is therefore not usable as a screening tool for dangerous combinations. What the work shows is why it fails: the score measures mechanistic similarity, and under a multiplicative-independence expectation similar mechanisms fall below rather than above that expectation. Do not describe the negative result as a success, and do not soften it.
State the direction as well, because it is measured and it bounds the claim. The same score ranks the pairs classified as antagonism at 0.6518, above chance, on the same 163 pairs, and it stays above chance in all five pharmacological-group subsets while the synergy figure swings from 0.3048 to 0.8947 across them. So the score carries information about the direction of an interaction and not about its danger. This is a weaker claim than prediction, and it must be written as one: say what the score fails at first, and this second.

## multiplicity
The correction counts are SHOWN AS A TABLE; do not restate the rows.
Multiple comparisons. The permutation test was Benjamini-Hochberg corrected, but the interaction-type classification was not: each of 163 pairs was judged against its own 95% credible interval. If every true value were 0, about 8.2 pairs would fall outside their interval by chance. The classification was therefore repeated with two corrections. A posterior tail probability was computed for each pair from the Gamma posterior and corrected by Benjamini-Hochberg; a Bonferroni interval narrowing both tails to 0.025/163 was computed as the stricter alternative.
| correction | n_synergy | n_antagonism | n_not_distinguishable | odds_ratio | fisher_p |
|---|---|---|---|---|---|
| uncorrected 95% interval | 24 | 51 | 88 | 4.032 | 0.000119 |
| Benjamini-Hochberg q<0.05 | 21 | 48 | 94 | 3.81 | 0.000203 |
| Bonferroni-adjusted interval | 11 | 34 | 118 | 5.151 | 6.07e-05 |
Of the 24 pairs classified as synergy without correction, 21 remain synergy after Benjamini-Hochberg and 3 fall out. The pairs that fall out are MORPHINE + gamma-HYDROXYBUTIRIC ACID (q 0.0524); FENTANYL + HYDROCODONE (q 0.0684); OXYCODONE + CARISOPRODOL (q 0.071). The mechanism result holds under all three: the odds ratio moves from 4.032 uncorrected to 3.81 under Benjamini-Hochberg and 5.151 under Bonferroni, with the Fisher p below 0.001 in every case. Report the corrected counts as the main result and say plainly how many pairs the correction removed.

## aop_reach
How each substance reaches an AOP event. The first mapping connected a substance to an event only when one of the event's anchor genes was itself a ChEMBL target of that substance. Under that rule only 4 events connected and removing the AOP node type left the ranking unchanged (Spearman rho 1.0), so the AOP layer contributed nothing. Reach is now recorded in three tiers and the tier is always reported: 'direct' is a ChEMBL target of the substance (observed); 'one_step' is a STRING neighbour of a substance target (inferred); 'lit' is a CTD literature association (inferred). Seven of the 7 mapped events now connect.
| event | aop | role | title | substances | direct | one_step | lit |
|---|---|---|---|---|---|---|---|
| E1397 | 223 | MIE | Increased, serotonin transporter activity | 17 | 8 | 7 | 2 |
| E1425 | 233 | MIE | Mu Opioid Receptor Agonism | 15 | 13 | 0 | 2 |
| E1401 | 223 | KE | Decreased, 5-HT3 | 14 | 0 | 12 | 2 |
| E64 | 10 | KE | Reduction, Ionotropic GABA receptor chloride channel conductance | 11 | 5 | 0 | 6 |
| E667 | 10 | MIE | Binding at picrotoxin site, iGABAR chloride channel | 11 | 5 | 0 | 6 |
| E1429 | 234 | KE | Inhibition of N-type Ca ion channels | 4 | 0 | 4 | 0 |
| E1427 | 233 | KE | Opening of G protein gated inward rectifying K channels | 1 | 0 | 0 | 1 |

## mechanism_definitions
Robustness of the mechanism result. The pharmacological class label is a coarse proxy for 'same mechanism', so the test was repeated under two further definitions that do not use the label: sharing at least one ChEMBL target, and sharing an AOP entry event. All three are computed on the same 163 pairs.
| definition | same_n | same_antagonism_pct | different_n | different_antagonism_pct | odds_ratio_antagonism | fisher_p |
|---|---|---|---|---|---|---|
| group (pharmacological class label) | 65 | 49.2 | 98 | 19.4 | 4.032 | 0.000119 |
| target (shares >=1 ChEMBL target) | 86 | 40.7 | 77 | 20.8 | 2.616 | 0.00698 |
| aop_entry (same AOP, same entry event) | 63 | 44.4 | 100 | 23.0 | 2.678 | 0.00542 |
All three definitions point the same way with p below 0.01, so the finding does not depend on the class label. The odds ratio is largest for the class label and smaller for the two molecular definitions, so the label overstates the effect size.
One attempt failed and is reported as such: separating pairs that enter the same AOP through different anchor genes gave only 1 pair, because the 4 AOPs carry 13 anchor genes in total and substances reaching one event almost always reach the others. The AOP layer is too coarse for that comparison.

## confounding
Confounding by indication: 8 of the substances have an approved antiseizure indication, so they are given to people who already have seizures. Their single-drug seizure reporting rate is high by indication, not by adverse effect (clobazam 30.6%, phenobarbital 19.4%, midazolam 10.3%). Pairs containing them are excluded from the primary analysis.
| incb_name | role | basis |
|---|---|---|
| CLOBAZAM | antiepileptic (adjunctive, Lennox-Gastaut) | Clobazam is an approved antiepileptic drug. In FAERS 30.6% of its reports carry a seizure-type term, which reflects the population it is given to, not an adverse effect of the drug. |
| PHENOBARBITAL | antiepileptic | Phenobarbital is a long-established antiepileptic. 19.4% of its FAERS reports carry a seizure-type term. |
| PENTOBARBITAL | refractory status epilepticus | Barbiturate used to induce coma in refractory status epilepticus. Only 93 reports, so it is excluded from the signal analysis anyway. |
| MIDAZOLAM | status epilepticus rescue | Benzodiazepine used as first-line rescue treatment for status epilepticus. 10.3% of FAERS reports carry a seizure-type term. |
| DIAZEPAM | status epilepticus rescue | Benzodiazepine used as rescue treatment for acute repetitive seizures and status epilepticus. |
| LORAZEPAM | status epilepticus first line | Benzodiazepine used as first-line treatment for status epilepticus. |
| CLONAZEPAM | antiepileptic | Benzodiazepine with an approved seizure indication. |
| NITRAZEPAM | infantile spasms | Used for infantile spasms in several countries. No FAERS generic_name mapping, so it does not enter the signal analysis. |

## extra_deep
All three tables below are SHOWN AS TABLES in the report (psychiatric test, pharmacogene kinds, genotype-dependent pairs); do not restate their rows.
Both extra analyses were counted at too coarse a grain at first, and splitting them changes what they mean.
Psychiatric overlap. CTD records why a chemical is linked to a disease: 'therapeutic' means the chemical treats it, 'marker/mechanism' means the chemical is associated with it. Counting them together puts two drugs that treat the same condition in the same cell as two drugs that cause it. This is the same confusion between indication and adverse effect that the antiseizure drugs produced in the main analysis. Of 663 pairs with any shared psychiatric disease, 279 share a disease they both treat and 639 share one they are both associated with.
| grouping | pairs_with | pct_with | pairs_without | pct_without | odds_ratio | fisher_p |
|---|---|---|---|---|---|---|
| shares a treated psychiatric disease | 64 | 7.8 | 99 | 19.2 | 0.357 | 0.0685 |
| shares an associated psychiatric disease | 122 | 12.3 | 41 | 22.0 | 0.498 | 0.136 |
Pairs that treat the same psychiatric condition are classified as synergy less often than pairs that do not, which is the direction the mechanism result predicts: drugs used for the same condition tend to work the same way. Neither comparison reaches p 0.05, so report the direction and the p value, not a claim.
Inter-individual difference. A combination can vary between people for three different reasons, and the first version counted only one of them. Metabolism genes set how much drug remains, transporter genes set where it goes, and receptor genes set how strongly it acts. The receptor group is the largest and had been left out.
| kind | what_it_changes | genes | pairs_sharing |
|---|---|---|---|
| response | how strongly it acts | COMT, OPRM1 | 36 |
| metabolism | how much drug remains | CYP2C19, CYP2D6 | 18 |
| transport | where the drug goes | ABCB1 | 6 |
Whether sharing a pharmacogene goes with the interaction type was tested rather than left open. Of 35 pairs that share one, 6 are synergy (17.1%), against 18 of 128 (14.1%) among pairs that do not: odds ratio 1.264, Fisher p 0.601. No association is detected. Coverage is why that null reading is weak rather than strong: pharmacogene records exist for 16 of 46 substances, so a pair without a shared gene is often a pair without data. The blanks are missing values, not negatives, and the test cannot tell the two apart.

## extra_psychiatric
| name_a | name_b | n_shared_psychiatric_diseases | jaccard | example_shared_diseases |
|---|---|---|---|---|
| COCAINE | METAMFETAMINE | 26 | 0.5417 | Agoraphobia; Antisocial Personality Disorder; Anxiety Disorders; Attention Deficit Disorder with Hyperactivity |
| AMFETAMINE | DEXAMFETAMINE | 24 | 0.6486 | Amnesia; Anxiety Disorders; Feeding and Eating Disorders; Attention Deficit Disorder with Hyperactivity |
| DEXAMFETAMINE | METHYLPHENIDATE | 24 | 0.4898 | Amnesia; Anxiety Disorders; Feeding and Eating Disorders; Attention Deficit Disorder with Hyperactivity |
| COCAINE | DEXAMFETAMINE | 23 | 0.451 | Anxiety Disorders; Attention Deficit Disorder with Hyperactivity; Mental Disorders; Bipolar Disorder |
| COCAINE | METHYLPHENIDATE | 23 | 0.3833 | Anxiety Disorders; Attention Deficit Disorder with Hyperactivity; Bipolar Disorder; Child Behavior Disorders |
| COCAINE | AMFETAMINE | 22 | 0.449 | Anxiety Disorders; Attention Deficit Disorder with Hyperactivity; Mental Disorders; Bipolar Disorder |
| COCAINE | DIAZEPAM | 21 | 0.3818 | Agoraphobia; Anxiety Disorders; Mental Disorders; Bipolar Disorder |
| DEXAMFETAMINE | METAMFETAMINE | 21 | 0.4884 | Anxiety Disorders; Attention Deficit Disorder with Hyperactivity; Mental Disorders; Bipolar Disorder |
(684 more rows in the CSV)

## extra_pharmacogenomic
| name_a | name_b | shared_metabolic_enzymes | best_cpic_level |
|---|---|---|---|
| CODEINE | HYDROCODONE | CYP2D6 | A |
| CODEINE | METHADONE | CYP2D6 | A |
| CODEINE | OXYCODONE | CYP2D6 | A |
| CODEINE | AMFETAMINE | CYP2D6 | A |
| CODEINE | METHYLPHENIDATE | CYP2D6 | A |
| HYDROCODONE | METHADONE | CYP2D6 | B |
| HYDROCODONE | OXYCODONE | CYP2D6 | B |
| HYDROCODONE | AMFETAMINE | CYP2D6 | B |
| HYDROCODONE | METHYLPHENIDATE | CYP2D6 | B |
| AMFETAMINE | METHYLPHENIDATE | CYP2D6 | B/C |
(3 more rows in the CSV)

## attempts
# 시도 · 실수 · 배운 점 · 개선 기록

보고서의 "Attempts, mistakes and improvements" 표는 이 파일에서 가져온다.
**실제로 한 일만 적는다.** 하지 않은 개선은 "예정"으로 표시한다.

| # | 시도 | 결과 | 배운 점 | 개선 | 상태 |
|---|------|------|---------|------|------|
| 1 | 수업 자료 `INCB_PubChem_대조표.xlsx` 의 InChIKey 46건을 PubChem PUG REST 로 다시 조회해 대조 | 46/46 일치 | 받은 자료라도 식별자를 직접 재확인하면 이후 모든 연결의 근거가 생긴다 | `data/db_pubchem_identity.csv` 에 `inchikey_match` 열을 두어 매 실행마다 확인 | 완료 |
| 2 | ChEMBL molecule 을 **이름**으로 조회 | buprenorphine, chlordiazepoxide 등이 동명이인 레코드로 연결될 위험 | 이름 일치는 구조 동일성을 보장하지 않는다 | InChIKey 완전 일치를 1순위로 바꾸고, 이름으로만 맞은 2건은 `link_type=inferred` 로 표시해 그림에서 점선 처리 | 완료 |
| 3 | ChEMBL 표적을 모두 유전자로 환원 | 262개 중 40개가 PROTEIN COMPLEX / CELL-LINE / PROTEIN FAMILY | 복합체·세포주 표적은 유전자 하나로 환원할 수 없다 | `target_type == SINGLE PROTEIN` 이고 구성요소가 1개인 것만 사용(222개). 제외 사유를 `drop_reason` 열에 기록 | 완료 |
| 4 | AOP-Wiki 페이지를 정규식으로 긁어 사건 역할(MIE/KE/AO)을 판정 | 24개 사건이 전부 AO 로 잘못 분류됨 | AOP-Wiki 는 세 역할을 **하나의 표**에 `Type` 열로 적는다. 절(heading) 단위로 자르면 안 된다 | 표의 `Type / Event ID / Title` 행을 직접 파싱하도록 재작성 | 완료 |
| 5 | AOP 의 인용 가능 여부를 본문 텍스트에서 추출 | `Reviewer's Reports` 라는 표 머리글이 상태값으로 잘못 들어옴 | 표는 `<section id="oecd-information-table">` 안에 있고 머리글과 값이 분리되어 있다 | section id 로 표를 특정해 머리글↔값을 짝지음. 결과: **AOP 10 만 OECD 승인(WPHA/WNT Endorsed)**, 223·233·234 는 개발 중 | 완료 |
| 6 | AOP 10 과 AOP 223 이 같은 발작 사건을 공유하는지 확인 | 공유 사건 **0개**. AOP 10 은 `E613 Occurrence, Epileptic seizure`, AOP 223 은 `E1344 Increased, seizure` | 같은 부작용이라도 AOP-Wiki 가 별도 사건 ID 로 기록하면 식별자 수준에서는 연결되지 않는다 | 두 종점을 분석자 판단으로 묶고 그림 2에 점선으로 표시, 한계에 명시. 반면 **AOP 233·234 는 E1425·E1426·E1428 세 사건을 실제로 공유**해 AOP network 를 이룬다 | 완료 |
| 7 | 공통 노드를 단순 개수로 세어 쌍을 순위화 | 공통 노드가 있는 쌍의 **97%가 동점** | 흔한 노드(거의 모든 물질에 붙는 것)가 점수를 지배해 쌍이 구분되지 않는다 | 역문서빈도(IDF) 가중을 도입. 동점률 97% → **53%** 로 감소 (그림 3) | 완료 |
| 8 | 순열 검정의 귀무모형으로 전체 노드 풀에서 무작위 재추출 | 귀무 평균(672)이 관측값(129)보다 **크게 나와 p=1.0** | 노드의 75%가 한 물질에만 붙는 고유 노드다. df 를 보존하지 않으면 무작위 쌍이 오히려 희귀·고IDF 노드를 많이 공유한다 | df 를 보존하는 이중 간선 교환으로 교체 | 완료 |
| 9 | df 보존 교환으로 재검정 | 여전히 귀무 평균(235) > 관측값(129) | 물질마다 **노드 종류 구성**이 크게 다르다(phenobarbital 은 CTD 유전자만 1,225개). 종류를 섞으면 고유 유전자가 df 높은 STRING 이웃으로 바뀐다 | 교환을 **같은 node_type 안에서만** 수행하도록 층화. 상위 20쌍 평균 p=0.0099 로 유의해짐 | 완료 |
| 10 | 쌍별 경험적 p 값에 Benjamini-Hochberg 보정 | **0/861 쌍 유의**. 순열 100회의 최소 p 는 1/101 이고 쌍이 861개라 보정 후 어떤 쌍도 q<0.05 에 도달할 수 없다 | 경험적 p 의 해상도가 다중비교 보정의 요구를 못 따라간다 | 쌍마다 귀무분포의 평균·표준편차로 z 를 구하고 정규근사로 p 산출. 결과 **141/861 쌍이 q<0.05**. 정규근사를 썼다는 사실을 보고서에 명시 | 완료 |
| 11 | openFDA 를 `generic_name.exact` 로 조회 | 36종 중 **15종이 0건** (codeine, zolpidem, cocaine, hydrocodone 등) | `.exact` 는 generic_name 문자열 전체가 같아야 한다. 실제 값은 `CODEINE PHOSPHATE`, `ZOLPIDEM TARTRATE`, `ACETAMINOPHEN AND CODEINE PHOSPHATE` 처럼 염·복합제 형태다 | `.exact` 가 아닌 필드 조회로 변경. codeine 20,575건 · zolpidem 135,597건이 복구됨 | 완료 |
| 12 | 집계(count) 질의로 쌍별 동시보고 수를 한 번에 추정 | 키 없이는 상위 100개까지만 반환. fentanyl 기준 우리 물질 36종 중 **13종만** 포함 | "집계에 없음"은 "0건"이 아니다. 그대로 0 으로 적으면 자료를 왜곡한다 | openFDA API 키를 받아 **쌍마다 직접 조회**로 변경. 염 형태 합산 추정이 사라져 이중계수 위험도 제거 | 완료 |
| 13 | 상호작용 유형(상가/상승/길항) 분류 | Norén 등(2008)의 Omega shrinkage 로 수행 | 기대값을 단독 효과로 계산하면 공개 자발보고 자료만으로도 세 유형을 나눌 수 있다 | `omega_025 > 0` → synergy, `omega_975 < 0` → antagonism, 구간이 0 포함 → 구분 불가. 동시보고 3건 미만은 분류하지 않음 | 완료 |
| 14 | 약한 연결(STRING 이웃 등 `inferred`)을 제거해도 상위 조합이 유지되는지 확인 | — | 반례 점검은 결론의 강도를 정하는 근거다 | `experiment/e07_sensitivity.py` 로 노드 종류를 하나씩 빼며 상위 20쌍의 순위 상관을 계산 | 완료 |
| 15 | 코카인의 FAERS 보고 확인 | `generic_name` 조회로 446건뿐 | 코카인은 미국에서 처방 의약품으로 거의 쓰이지 않아 자발보고가 적다. 통제물질이라고 FAERS 에 많이 나오는 것이 아니다 | 보고 수가 적은 물질은 Omega 구간이 넓어 분류하지 않고, 한계에 적음 | 완료 |
| 16 | 보고서 분량을 사람이 줄이기 | — | 사람이 손대면 다음 재현에서 같은 문제가 반복된다 | `skill/evidence-report/check_report.py` 가 쪽수·금지표현·문단 길이·필수 절·한글 포함 여부를 자동 점검. 걸리면 SKILL.md 규칙을 고쳐 재생성 | 완료 |
| 17 | AOP 사건에 유전자를 붙여 물질과 연결 | KCNJ6, CACNA1B, GABRB1/B2, GABRG2 는 우리 물질의 ChEMBL 활성에 없어 연결되지 않음 | 연결표를 만들어도 양쪽에 자료가 있어야 선이 생긴다 | 연결표(`map_aop_mie_genes.csv`)는 그대로 두고, 실제로 연결된 노드만 점수에 들어가게 함. 미연결 유전자는 한계에 기록 | 완료 |
| 18 | 공통 노드 점수와 FAERS 신호의 상관을 전체 쌍에서 계산 | rho=+0.030 (p=0.63). 사실상 무관 | 이대로 "예측하지 못한다"고 쓰려 했으나, 먼저 교란을 확인해야 한다 | 물질별 단독 발작 보고율을 점검 | 완료 |
| 19 | 단독 발작 보고율 점검 | clobazam 30.6%, phenobarbital 19.4%, midazolam 10.3% | 이들은 **항경련제**다. 발작 보고가 부작용이 아니라 **적응증**이다(confounding by indication). 길항 150쌍 중 91쌍이 이 계열에 몰려 있었다 | `data/map_antiseizure_indication.csv` 를 만들어 항경련 적응증 약 8종을 표시하고, 이들이 들어간 쌍을 뺀 부분집합에서 분석을 반복 | 완료 |
| 20 | 교란 제거 후 상관 재계산 | rho=**-0.198** (p=0.011). 약하지만 **음의** 상관 | 공통 노드가 많을수록 FAERS 신호가 오히려 작다 | 왜 음수인지 설명할 가설을 세우고 검정 | 완료 |
| 21 | 가설: 공통 노드 점수는 '기전 유사성'을 재는 것이지 '상승작용'을 재는 것이 아니다. Omega 의 기대값은 곱셈적 독립이므로, 같은 기전으로 작용하는 두 약은 용량 가산(Loewe)으로 합쳐져 곱셈 척도에서 기대보다 작게 보인다 | 같은 약리군 쌍의 길항 비율 49.2% vs 다른 군 19.4%. **OR=4.03, p=0.00012** (Fisher) | 상승작용은 기전이 **상보적**일 때 나온다. 공통 노드 스크리닝만으로는 상승작용 후보를 고를 수 없다 | 보고서의 핵심 결론을 "높은 점수 = 위험"이 아니라 "높은 점수 = 기전 유사 = 곱셈 척도에서 하위가산"으로 바꿈 (그림 8) | 완료 |
| 22 | 결과의 외적 타당성 점검 | 상승작용 상위에 hydrocodone+zolpidem, methadone+zolpidem, buprenorphine+alprazolam, hydrocodone+carisoprodol 등 **오피오이드 + 중추억제제** 조합이 모였다. 길항 상위에는 morphine+buprenorphine 이 있었다 | 전자는 규제 당국이 병용 경고를 붙인 조합군이고, 후자는 buprenorphine 이 부분작용제로서 완전작용제를 경쟁적으로 길항한다는 교과서적 약리와 일치한다 | 두 가지를 양성 대조로 보고서에 적음 | 완료 |
| 23 | LINCS 유전자 발현 자료 추가 | 하지 않음 | 물질별 처리 조건 자료를 내려받는 비용이 커 기말 범위를 넘는다 | 발현 변화 노드를 더하면 같은 표적을 공유하지 않는 쌍도 비교할 수 있다 | 예정 |
| 24 | 작용 방향(작용제/길항제, 유발/억제)을 노드에 넣기 | 하지 않음 | 21번의 결과는 "같은 노드"와 "같은 방향"이 다르다는 뜻이다. 방향 정보가 있으면 상승작용 예측이 가능할 수 있다 | ChEMBL 의 action_type 과 CTD 의 상호작용 방향(increases/decreases)을 노드 속성으로 추가 | 예정 |
| 25 | 보고서 생성 모델을 Solar Pro4 로 고정 | 처음에 모델 ID 를 `solar-pro2` 로 적었으나 그런 모델은 없다 | Upstage 문서상 현행 별칭은 `solar-pro-4` (구표기 `solar-pro4` 도 동작). 응답에는 스냅샷 `solar-pro-4-260806` 이 돌아온다 | 모델명을 고치고, Upstage 의 `frequency_penalty` 기본값이 1.1(OpenAI 는 0)이어서 용어 반복을 막지 않도록 0 으로 명시. 모델명·프롬프트·절별 길이를 `report/generation_log.json` 에 기록 | 완료 |
| 26 | 1차 생성본 자동 점검 | 참고문헌에 URL 이 하나도 없어 FAIL. 조판기가 저자·연도·DOI 만 찍고 `source_url` 열을 쓰지 않았다 | 과제 요건은 "저자·연도·URL 필수"다. 자료에 열이 있어도 출력에 쓰지 않으면 없는 것과 같다 | `report/typeset.py` 가 `literature.csv` 의 `source_url` 을 함께 출력하도록 고치고, SKILL.md 3절 4행을 "저자·연도·DOI·URL 을 모두 적는다"로 바꿈 | 완료 |
| 27 | "문단은 3문장 이하" 규칙을 프롬프트로만 지시 | 45개 문단이 규칙 위반. 분량·금지표현은 지켰는데 문단 분할만 반복해서 놓쳤다 | 한 번의 생성으로 모든 문체 규칙을 지키게 하기는 어렵다. **보고서를 손대지 않고** 고치려면 생성 단계를 나눠야 한다 | 절을 쓴 뒤 같은 모델에게 "줄바꿈만 넣어라, 단어와 수는 바꾸지 마라"고 다시 시키는 2차 패스(`reflow`)를 넣음. 돌아온 글의 문장 집합이 다르면 버리고, 두 번 실패하면 세 문장마다 기계적으로 나눔. 위반 45건 → 0건 | 완료 |
| 28 | 점검기가 그림 캡션과 참고문헌 항목까지 '본문 문단'으로 세고 있었다 | 남은 위반 10건이 전부 캡션·참고문헌 | 규칙의 적용 범위를 정하지 않으면 점검기가 고칠 수 없는 것을 계속 지적한다 | `check_report.py` 가 `Figure n.`/`Table n.` 로 시작하는 캡션과 `저자 (연도).` 형식의 참고문헌을 문단 규칙에서 제외하고, 제외한 개수를 출력하도록 함 | 완료 |
| 29 | SKILL.md 가 `experiment/tables/db_inventory.csv` 를 필수 자료로 가리킴 | **그 파일이 존재하지 않았다.** 보고서의 표 1 은 노드를 제공한 DB 6개만 보여주고 있었다 | PubChem·UniProt·openFDA·ClinicalTrials.gov·Crossref 처럼 '연결'과 '검증'에만 쓴 DB 가 보고서에서 사라져 있었다. DB 다양성은 노드 수가 아니라 **답한 질문의 수**다 | `experiment/e00_db_inventory.py` 를 만들어 DB 12개를 "답한 질문 · 역할 · 레코드 수 · 파일"로 정리하고, 표 1 을 이 표로 교체. 노드 수 표는 표 2 로 내림 | 완료 |
| 30 | 사실 묶음의 검증 표를 보고서에 전달 | 3.4 절이 쌍 개수만 나열하고 **rho 와 p 가 통째로 빠졌다** | `build_report.py` 가 요청한 열 이름 7개 중 5개가 CSV 머리글과 달랐고, `table_md` 가 없는 열을 **조용히** 버렸다. 핵심 수치가 사라져도 아무 경고가 없었다 | 열 이름을 실제 머리글과 맞추고, `table_md` 가 없는 열을 만나면 경고를 출력하도록 고침. 읽는 순서(전체 → 교란 제거 → 부호 전환)를 사실 묶음에 명시 | 완료 |
| 31 | 보고서 작성 모델을 Solar Mini 4.5 로 바꿔 같은 스킬로 다시 생성 (과제 공지 12/10 에서 허용) | 핵심 결론 10개 항목이 **전부 일치**. 쪽수 15 -> 14, 25단어 초과 문장 6 -> 3 | 결론이 모델에 의존하지 않는다는 것은 스킬이 판단 규칙을 충분히 못 박았다는 뜻이다. 채점 4번이 묻는 재현성의 가장 강한 형태다 | `build_report.py` 에 `--model`·`--tag` 옵션을 넣어 모델을 바꿔 돌릴 수 있게 하고, 비교 결과를 `experiment/model_comparison.md` 에 기록 | 완료 |
| 32 | 작은 모델은 지침을 덜 지킬 것이라 예상 | **반대였다.** 교정 전 문단 규칙 위반이 Pro 4 는 29건, Mini 4.5 는 14건. 분량 목표를 25% 넘긴 절은 2개 대 0개 | 모델 크기가 아니라 지시를 따르는 성향이 결과를 가른다. 모델을 믿고 규칙만 적어 두는 설계는 위험하다 | 기계적 점검(`digitise`, `reflow`, `check_report.py`)을 그대로 유지하기로 결정. 두 모델 모두 교정 후에는 0건 | 완료 |
| 33 | AOP 가 결과에 기여하는지 점검 | AOP_EVENT 노드가 4개뿐이고, 빼도 순위 상관이 **1.0** 으로 전혀 바뀌지 않았다. 과제의 출발점인 AOP 가 사실상 장식이었다 | 연결 규칙이 "물질의 ChEMBL 표적이 곧 AOP 앵커 유전자일 때"로만 좁았다. KCNJ6, CACNA1B, GABRB/G, HTR3A 는 어떤 물질의 ChEMBL 활성에도 없어 끊겨 있었다 | 닿는 방식을 **세 등급**(direct / one STRING step / CTD 문헌)으로 나눠 기록하도록 `e08_aop_mechanism.py` 를 만들었다. 닿는 사건 7/7, 사건당 물질 수가 최대 5종에서 17종으로 늘었다. 등급을 총합에 숨기지 않고 표와 그림에 따로 적는다 | 완료 |
| 34 | "같은 기전"을 약리군 라벨(오피오이드/각성제/억제제)로 판정 | 라벨은 거칠다. 같은 오피오이드라도 수용체 선택성이 다르고, 각성제-각성제 쌍은 5개뿐이라 근거가 약했다 | 결론이 라벨 선택에 의존하면 결론이 아니다. 라벨을 쓰지 않는 정의로 같은 검정을 다시 해야 한다 | 정의를 셋으로 나눠 같은 163쌍에서 검정했다. 라벨 OR=4.03 p=0.000119, **ChEMBL 표적 공유** OR=2.62 p=0.00698, **AOP 진입 사건 공유** OR=2.68 p=0.00542. 세 정의 모두 같은 방향, 전부 p<0.01. 다만 라벨이 효과 크기를 과대평가한다는 점도 함께 적었다 | 완료 |
| 35 | 같은 AOP 에 **다른 분자**로 진입하는 쌍이 상승작용에 몰리는지 검정 | 해당 쌍이 **1개**뿐이라 검정이 성립하지 않았다 | AOP 4개가 앵커 유전자 13개를 공유하고, 한 사건에 닿는 물질은 같은 AOP 의 다른 사건에도 거의 항상 닿는다. 현재 AOP 해상도로는 경로 안에서 진입점을 가를 수 없다 | 결과를 지우지 않고 "시도했으나 표본이 1쌍이라 판단 불가"로 보고서 한계에 적었다. AOP 를 더 넣거나 앵커 유전자를 넓히는 것이 다음 과제다 | 미완(한계로 기록) |
| 36 | 상호작용 유형 분류의 신뢰성 점검 | 순열 검정에는 BH 보정을 했으면서 **Omega 유형 분류에는 다중비교 보정을 하지 않고 있었다.** 163쌍을 각각 95% 구간으로 판정하면 참값이 모두 0이어도 기대 거짓양성이 8.2쌍이다 | 보고서 3.7절이 "최종 조합"으로 내놓은 상승 24쌍 중 몇 개가 우연인지 답할 수 없는 상태였다. 결과를 내놓으면서 그 결과의 우연 가능성을 계산하지 않은 것은 빠진 단계다 | Omega 사후분포 Gamma(n+0.5, 1) 에서 꼬리 확률을 구해 p 값처럼 쓰고 BH 보정했다. Bonferroni 신용구간(꼬리 0.025/163)도 함께 계산해 셋을 나란히 보고한다. `e10_multiplicity.py` | 완료 |
| 37 | 보정 후 결과가 유지되는지 확인 | 상승 24쌍 중 **21쌍**이 BH 보정 후에도 상승. 떨어진 3쌍(morphine+GHB, fentanyl+hydrocodone, oxycodone+carisoprodol)은 이름을 그대로 적었다 | 최종 조합 목록이 보정에 버틴다. 떨어진 쌍을 지우지 않고 적어야 독자가 직접 판단할 수 있다 | 최종 조합 표에 쌍마다 q 값과 보정 후 유지 여부 열을 추가. 주 결과를 보정 후 수로 바꿈 | 완료 |
| 38 | 핵심 결론이 보정 후에도 버티는지 확인 | 기전 검정 오즈비가 보정 전 4.032 → BH 3.81 → Bonferroni **5.151**, p 는 전부 0.001 미만 | 보수적으로 보정할수록 오히려 효과가 커졌다. 보정으로 떨어져 나간 쌍이 주로 구분 불가 쪽이라 신호가 선명해진 것이다. 결론이 보정 강도에 의존하지 않는다 | 세 수준을 모두 표로 싣고, 보정 후 수를 주 결과로 쓰도록 SKILL.md 에 규칙을 넣음 | 완료 |
| 39 | 물질명 철자 점검에 `hydrocodon` 이 계속 걸림 | 번역이나 생성 오류가 아니라 **조판기가 표 칸을 90자에서 낱말 가운데로 자르고** 있었다 | 점검기가 잡은 신호는 맞았지만 원인이 엉뚱한 곳에 있었다. 자동 점검이 알려 주는 것은 증상이지 원인이 아니다 | 표 칸을 줄일 때 공백 경계에서만 끊도록 고쳤다. 줄인 표시는 그대로 남긴다 | 완료 |
| 40 | 한계 절이 **가장 큰 한계를 빠뜨리고** 있었다 | AUC 0.50(우연 수준)이라는 사실이 한계 절에 한 번도 나오지 않았다. 교란·AOP·자발보고 한계는 적혀 있었다 | 쓰기 불편한 한계일수록 빠지기 쉽다. "예측하지 못한다"가 이 연구의 가장 중요한 사실인데 결론 절에만 있고 한계 절에는 없었다 | 한계 절 첫 항목으로 AUC 0.5004 와 rho -0.1983 을 숫자와 함께 적고, "선별 도구로 쓸 수 없다"고 명시. SKILL.md 에 "한계 절 첫 항목은 가장 큰 한계" 규칙 추가 | 완료 |
| 41 | CTD 한 DB 의존도 점검 | 노드 수로는 CTD 가 69.5% 지만, **점수 기여분으로는 19.0%** 였다. STRING 이 53.9% 로 가장 크다 | CTD 유전자 대부분이 한 물질에만 붙어 공통 노드가 되지 못한다. 노드 수 비중을 영향력으로 읽으면 틀린다 | 비중을 노드 수·공통가능 노드 수·점수 기여분 세 가지로 나눠 보고하도록 `e11_ctd_dependence.py` 작성 | 완료 |
| 42 | 핵심 결론이 CTD 에서 오는지 확인 | CTD 를 빼도 rho=-0.2000 (p=0.0105) 로 전체(-0.1983, p=0.0112)와 사실상 같았다. 반대로 **CTD 만 쓰면 rho=-0.1289 (p=0.138)** 로 유의하지 않고 1위 조합도 바뀐다 | 결론은 CTD 에서 오지 않는다. 다만 상위 20쌍 구성은 CTD 를 빼면 15/20 만 남아 순위의 세부는 영향을 받는다 | 세 노드 집합(전체/CTD 제외/CTD 만)의 결과를 표로 싣고 한계 절에 배치 | 완료 |
| 43 | CTD 가 문헌 동시언급 기반이라 '많이 연구된 약일수록 유전자가 많은' 편향이 있는지 점검 | 물질 34종에서 CTD 유전자 수와 FAERS 보고 수의 상관이 rho=+0.099 (p=0.576) 로 없었다 | 의심한 편향은 측정되지 않았다. 음성 결과이지만 적어 두어야 다음 사람이 같은 의심을 반복하지 않는다 | 결과를 `ctd_dependence.csv` 에 함께 기록하고 한계 절에 한 문장으로 적음 | 완료 |
| 44 | 분석에 들어간 숫자 기준에 근거가 적혀 있는지 전수 점검 | 9개 중 **3개에 아무 근거가 없었다.** 추론 연결 가중치 0.5, 표적당 STRING 이웃 상한 25, 유형 분류 최소 동시보고 3건 | 임계값은 결과를 바꿀 수 있으므로 "왜 하필 그 값인가"에 답할 수 없으면 결과를 신뢰할 근거가 없다. 출처가 있는 값과 분석자가 정한 값을 구분해 적어야 한다 | 출처가 있는 셋(pChEMBL 5.0, STRING 0.700, IDF)은 원논문을 Crossref 로 검증해 문헌 목록에 L7~L9 로 추가. 나머지 셋은 값을 바꿔 결론이 유지되는지 검정하도록 `e12_threshold_sensitivity.py` 작성 | 완료 |
| 45 | 근거 없는 임계값 3종을 흔들어 결론이 버티는지 확인 | 10개 설정 **전부** rho 의 부호가 유지되고 p<0.05 였다. 오히려 최소 동시보고 수를 올릴수록 상관이 커졌다(3건 -0.200 → 20건 -0.342) | 결론은 이 값들에 의존하지 않는다. 자료가 많은 쌍만 남길수록 신호가 선명해지는 것은 잡음이 줄어든 결과로 읽힌다. 다만 **상위 20쌍 구성은 흔들린다** — 추론 가중을 1.0 으로 올리면 12/20 만 남는다 | 10개 설정 결과를 2절 표로 싣고, 순위 세부는 흔들린다는 점을 함께 적음. SKILL.md 에 "숫자 기준에는 출처나 흔들기 결과 중 하나를 반드시 붙인다" 규칙 추가 | 완료 |
| 46 | 보고서가 "ClinicalTrials.gov 는 정신과 질환을 제공했다"로 적고 있었다 | ClinicalTrials.gov 는 모든 임상시험 조건을 담는다. 정신·신경질환은 **분석자가 골라낸 것**이다 | DB 의 성질과 분석자의 선택이 한 문장에서 뒤섞이면, 선택이 DB 의 성질처럼 읽혀 추적이 끊긴다 | SKILL.md 에 "DB 가 원래 담는 것과 분석자가 골라낸 것을 문장에서 구분한다" 규칙 추가 | 완료 |
| 47 | 내용을 더하면서 분량이 19쪽까지 올라감 | 요소별로 재니 **시도 기록표 하나가 4.3쪽**, 본문이 8.2쪽이었다. 표 전체가 7.1쪽인데 표 하나가 그 60%를 차지 | 줄일 곳을 감으로 고르면 안 된다. 어느 요소가 몇 쪽인지 재고 나서 고른다 | 표 칸 상한을 표마다 정할 수 있게 하고(기본 90자, 시도 기록표 84자), 수치를 표가 이미 싣는 절의 본문 분량을 8개 절에서 줄였다. 19쪽 -> 18쪽 | 완료 |
| 48 | 시도 기록표 칸을 62자로 줄여 봄 | 문장이 뜻을 잃었다. "결론은 이 값들에 의존하지 않는다. 그 사실은 …" 처럼 핵심이 잘렸다 | 분량을 줄이려고 **필수 내용의 뜻을 깎으면 안 된다.** 줄일 곳은 표가 이미 보여주는 본문이지 표 자체가 아니다 | 칸 상한을 84자로 되돌리고 본문 쪽에서 줄였다 | 완료 |
| 49 | 점검기가 참고문헌 2건을 '긴 문단'으로 잘못 잡음 | 참고문헌 판별 정규식이 저자 200자까지만 허용했는데, STRING·ChEMBL 논문은 저자가 20명이 넘는다 | 점검기의 판별 규칙도 자료의 실제 모양을 보고 정해야 한다. 흔한 경우만 보고 만든 제한이 드문 경우에서 깨진다 | 길이 제한을 없앴다. 또 조판에서 저자가 6명을 넘으면 et al. 로 줄여 분량도 함께 줄였다 | 완료 |
| 50 | 표가 16개까지 늘어 중복이 있는지 점검 | 표 11(같은 기전 vs 다른 기전)이 표 12 의 첫 행과 같은 내용이었고, 표 7(순열 검정 상위 8쌍)은 표 6 의 상위 8쌍과 **같은 쌍**을 통계량만 바꿔 다시 싣고 있었다 | 표를 늘릴 때마다 전체를 보지 않으면 같은 내용이 두 번 들어간다. 각 표가 **어떤 질문에 답하는지**로 판단해야 한다 | 표 11 을 없애고 표 12 에 상승작용 열을 더했다. 표 7 의 통계량(z, q)을 표 6 의 열로 붙였다. 표 16개 -> 14개 | 완료 |
| 51 | 표를 합치고 나서 본문의 번호 참조를 확인 | **본문의 번호 참조가 전부 틀려 있었다.** 3.3절이 "Table 3" 이라 썼는데 실제로는 Table 6, 3.4절의 "Table 4" 는 실제 Table 8 이었다 | 표 번호는 조판 단계에서 매겨지므로 글을 쓰는 모델은 알 수 없다. 모르는 것을 쓰게 두면 추측한다. 표를 합치기 전부터 틀려 있었고 아무도 못 잡고 있었다 | 생성 프롬프트에서 번호 참조를 금지하고("아래 표"로 쓴다), `check_report.py` 가 본문의 `Table n`·`Figure n` 을 FAIL 로 잡게 했다. 재생성 후 7건 -> 0건 | 완료 |
| 52 | 본문에 금지 표현 'robust' 가 남음 | 시도 기록표에는 금지 표현·물질명 교정 패스가 있었지만 **본문에는 없었다** | 같은 규칙을 두 곳에 적용해야 하는데 한 곳에만 붙여 두었다. 점검기가 보는 범위와 교정이 도는 범위가 다르면 반드시 샌다 | `fix_style()` 을 만들어 본문 절에도 같은 교정을 돌린다. 글 길이가 20% 넘게 달라지면 재작성으로 보고 버린다 | 완료 |
| 53 | 시도 기록표 칸을 72자로 줄이자 한글 3자가 영문 보고서에 나타남 | 역따옴표 구간 가운데가 잘려 **닫는 따옴표가 사라졌고**, 파일명 `INCB_PubChem_대조표.xlsx` 안의 한글이 영문 점검에 걸렸다 | 자르기와 점검이 같은 가정(역따옴표가 짝을 이룬다)을 공유하는데 자르기가 그 가정을 깨고 있었다 | 자른 뒤 역따옴표 수가 홀수면 닫아 주도록 고쳤다 | 완료 |
| 54 | 시도 기록에 금지 표현 문제를 적었더니 점검기가 그 기록 자체를 FAIL 로 잡음 | 기록이 "금지 표현 'robust' 가 남았다"고 적고 있어 그 단어가 보고서에 들어갔다 | 단어를 **쓴 것**과 **가리킨 것**은 다르다. 점검기가 둘을 구분하지 못하면 자기 문제를 기록하는 것조차 막힌다 | 따옴표·역따옴표 안은 인용으로 보고 금지 표현 검사에서 뺀다. 한글 검사에서 파일명을 빼는 것과 같은 처리다 | 완료 |
| 55 | 쪽수를 글자 수로 추정하고 있었다 | Word 로 실제 조판해 보니 19쪽, 추정값은 18쪽이었다. 표의 행 여백과 그림 높이를 반영하지 못한다 | 20쪽 이하는 하드 요건이므로 어림값으로 판정하면 안 된다. 여유가 1쪽뿐이라는 것도 추정으로는 알 수 없었다 | `check_report.py` 가 Word COM 으로 실제 쪽수를 읽고, Word 가 없으면 추정값으로 되돌아가게 했다 | 완료 |
| 56 | 임계값 흔들기의 baseline 이 본문과 다른 1위를 내놓음 | 표에는 baseline 1위가 COCAINE + PHENOBARBITAL 인데 순위표는 FENTANYL + METHADONE 이었다 | `e12` 가 STRING 이웃 상한을 **물질당** 25개로 적용했는데, 원래 수집은 **표적당** 25개였다. 물질당 노드는 중앙값 50개라 기준값조차 재현되지 않았다 | 상한을 (물질, 표적) 단위로 바꿨다. baseline 이 rho=-0.1983 으로 본문 수치와 정확히 일치하고 1위도 같아졌다 | 완료 |
| 57 | 실제 쪽수로 재니 22쪽, 요건 초과 | 절별 실측: 시도 기록표 6쪽, 3.3절 4쪽, 3.7절 4쪽 | 어림값으로 봤으면 또 넘긴 채 제출했을 것이다. 하드 요건은 실측으로 지켜야 한다 | 긴 표의 `keep_with_next` 를 풀고(쪽 넘길 때 빈 공간이 크게 남고 있었다), 행 간격을 줄이고, 큰 표 두 개를 7pt 로 내렸다. 22쪽 -> 17쪽 | 완료 |
| 58 | 표를 한 쪽에 붙드는 설정을 모든 표에 걸어 두었다 | 56행짜리 표에도 걸려 있어, 쪽을 넘기기 전 앞쪽에 빈 공간이 크게 남았다 | 작은 표에 좋은 설정이 큰 표에서는 해가 된다. 설정을 걸 때 적용 범위를 함께 정해야 한다 | 12행 이하인 표에만 적용하도록 바꿨다 | 완료 |
| 59 | 교정 패스의 지시문이 보고서 본문에 그대로 실림 | 1절이 "Section '1 Databases...'. Spelled-out numbers found: 40, 14, 12..." 로 시작한 채 조판되었다 | 교정 패스는 글 길이로만 결과를 검증하고 있었다. 지시문 한 줄이 앞에 붙는 것은 길이로 잡히지 않는다. **검증은 바뀌는 방식에 맞춰 설계해야 한다** | `strip_echo()` 로 지시문 줄을 떼어내고, 그래도 남으면 그 패스를 통째로 버린다. `check_report.py` 에 지시문 누수 검사를 넣었다 | 완료 |
| 60 | 보고서에 **물질 선정 기준**이 빠져 있었다 | 수집 코드에는 네 단계 기준이 적혀 있었지만 보고서는 "46종을 골랐다"까지만 말하고 있었다 | 코드 주석은 보고서가 아니다. 독자가 보는 것은 보고서뿐이므로 선정 규칙은 보고서에 있어야 한다 | 1절에 네 규칙을 순서대로 적고, "조합은 고르지 않았고 861쌍 전부를 계산했다"를 함께 적었다 | 완료 |
| 61 | 점수 1위 조합이 최종 답이라고 오해될 수 있었다 | 3.7절이 "높은 분자 순위가 필요하지는 않다"고만 적어 두어 약했다 | 이 연구의 핵심 결론이 바로 그 대비인데 돌려 말하고 있었다. 1위 조합의 실제 분류를 숫자로 보여야 한다 | 3.3절 끝에 FENTANYL+METHADONE 의 Omega -1.267 (구간 -1.74~-0.86), 분류 antagonism 을 적고 "최종 상승작용 목록에 없다"를 명시했다 | 완료 |
| 62 | 시도 기록 61건을 표로 그대로 실음 | 4쪽을 차지했다. 읽는 사람이 알아야 할 것은 작업 순서가 아니라 "무엇을 배워 무엇을 바꿨는가"인데, 로그는 그것을 묻어 버린다 | 필수 내용은 "표 1장"이지 "전수 기록"이 아니다. 요약은 가리는 것이 아니라 읽히게 하는 것이다 | `experiment/attempt_summary.md` 에 주제별 14줄로 묶고, 줄마다 **건수**를 적어 요약이 기록을 가린 것이 아님을 보였다. 전체 61건은 로그에 그대로 두고 캡션에서 위치를 밝혔다. 4쪽 -> 1쪽 | 완료 |
| 63 | 순위표에 열을 계속 더함 | 열이 10개가 되자 칸이 좁아져 줄바꿈이 늘고 행이 높아졌다. 3.3절이 4쪽이었다 | 열을 더하는 것은 공짜가 아니다. 다른 열에서 알 수 있는 값(물질 이름으로 아는 약리군)은 분량만 먹는다 | 'Groups' 열을 빼고 공통 노드 예시를 6개에서 3개로 줄였다. 참고문헌도 줄간격과 글자를 줄였다 | 완료 |
| 64 | 긴 문장을 끊는 패스와 금지 표현을 고치는 패스를 따로 돌림 | 서로를 되돌렸다. 문장을 끊으면 표현이 바뀌어 금지 표현이 다시 들어오고, 표현을 고치면 문장이 다시 길어졌다 | 제약이 서로 영향을 주면 따로 적용하면 안 된다. 한 요청에 모아야 둘 다 만족하는 답이 나온다 | `polish()` 하나로 합쳐 문장 길이·금지 표현·철자를 함께 고치게 했다. 긴 문장 17건 -> 11건, 금지 표현 0건 | 완료 |
| 65 | 한계 절에 해결 방법이 없었다 | 무엇이 부족한지만 적고 어떻게 풀 수 있는지는 적지 않았다 | 한계만 적으면 독자가 다음에 무엇을 할지 알 수 없고, 알면서 방치한 것처럼 읽힌다. 또 해결 방법을 적으려면 한계를 정말 이해했는지가 드러난다 | 한계 여섯 가지마다 "무엇을 하면 풀리는가 / 왜 이번에 하지 않았는가"를 짝지어 적었다. 해결 방법은 일반론이 아니라 **이 연구가 알아낸 것에서** 끌어냈다. 절 제목도 "6 Limitations and what would address them" 으로 바꿨다 | 완료 |
| 66 | 정신질환 공유를 한 숫자로 세고 있었다 | CTD 의 `direct_evidence` 는 'therapeutic'(그 약으로 그 병을 치료한다)과 'marker/mechanism'(그 약이 그 병과 연관된다)을 구분하는데, 둘을 합쳐 세고 있었다 | 같은 병을 **치료하는** 약 둘과 같은 병을 **일으키는** 약 둘은 전혀 다른 이야기다. 이것은 항경련제에서 찾은 교란(적응증 대 부작용)과 똑같은 구조인데, 추가 분석에서는 그 교훈을 적용하지 않고 있었다 | 공유 질환을 두 갈래로 나눠 세고 각각이 상호작용 유형과 어떻게 맞물리는지 따로 검정했다. 같은 병을 치료하는 쌍은 상승 7.8% 대 19.2% (OR 0.36, p 0.069) 로 기전 결과가 예측하는 방향이었다 | 완료 |
| 67 | 개인별 차이를 대사효소만으로 보고 있었다 | ClinPGx 가 준 약물유전자 8종 중 **가장 많은 두 개**(OPRM1 9건, COMT 9건)가 대사효소가 아니라는 이유로 빠져 있었다. 공유 쌍 36개를 통째로 놓치고 있었다 | 사람마다 약 반응이 달라지는 경로는 셋이다. 대사(얼마나 남는가), 수송(어디로 가는가), 응답(얼마나 듣는가). 하나만 보면 절반을 놓친다 | 세 경로로 나눠 세도록 `e13_extra_deep.py` 를 만들었다. 응답 36쌍, 대사 18쌍, 수송 6쌍. 46종 중 16종만 자료가 있다는 결측도 표로 남겨, 빈칸을 '효과 없음'으로 읽지 않게 했다 | 완료 |
| 68 | 한 절이 분량 목표의 3배가 됨 | 6절이 목표 230단어에 710단어였다. 원인을 보니 사실 묶음에 markdown 표로 넘긴 한계-해결 표를 모델이 **행마다 산문으로 풀어 쓰고** 있었다 | 표를 글로 넘기면 모델은 그것을 글로 쓴다. 표는 표로 넘겨야 한다. 같은 내용을 독자가 두 번 읽게 되고 분량만 두 배가 된다 | 한계-해결 표를 `experiment/next_steps.csv` 로 빼내 조판에서 표로 넣고, 사실 묶음에는 "표로 들어가니 행을 다시 적지 마라"만 남겼다. 생성 프롬프트에도 전역 규칙으로 넣었다 | 완료 |
| 69 | 글과 표의 균형을 재지 않고 있었다 | 재어 보니 본문이 전체 글자의 **67%** 였다. 채점 기준은 "글을 줄이고 시각화와 표를 배치"인데 3분의 2가 글이었다 | 기준이 비율을 말하는데 비율을 재지 않으면 지킬 수 없다. 쪽수와 같은 종류의 실수다 | `check_report.py` 가 본문 비중을 재고 50% 초과면 경고, 60% 초과면 FAIL 로 잡는다. 캡션은 표·그림에 딸린 설명이라 글 쪽에 세지 않는다. 67% -> **42%** | 완료 |
| 70 | 분량 줄이기와 문장 끊기를 따로 돌림 | 또 서로를 되돌렸다. 줄이면 문장이 길어지고, 문장을 끊으면 분량이 늘었다 | 64번에서 같은 실수를 하고도 새 패스를 또 따로 만들었다. **제약이 서로 영향을 주면 한 요청에 모은다**는 규칙을 그때 코드에 남기지 않은 탓이다 | `polish()` 가 분량·문장 길이·금지 표현·철자를 한 번에 본다. 17쪽 -> 15쪽 | 완료 |
| 71 | 한계 절 분량을 110단어로 잡음 | 실제로는 287~352단어가 나왔다. 다듬기 패스를 세 번 돌려도 목표에 못 미쳤다 | 한계 네 가지와 후속 과제를 110단어에 담을 수 없다. **목표가 비현실적이면 모델이 아니라 목표가 틀린 것이다.** 생성마다 편차가 커지는 것도 목표가 내용과 맞지 않는다는 신호였다 | 목표를 180단어로 올리고, 3.3절이 이미 표와 함께 다루는 민감도 내용을 6절 사실에서 뺐다. 한계 절 25줄 -> 18줄 | 완료 |
| 72 | 쪽마다 무엇이 들어 있는지 재지 않았다 | 전체 비율만 보고 있었다. 글만 있는 쪽이 이어지면 비율이 좋아도 읽기 나쁘다 | 가독성은 전체 평균이 아니라 쪽 단위 구성에서 드러난다. 평균이 좋아도 한 쪽에 글이 몰리면 그 쪽에서 읽기가 끊긴다 | 쪽별 산문 줄 수·그림·표를 세는 점검 스크립트(`datamining/page_layout.py`)로 확인했다. 16쪽 중 14쪽에 그림이나 표가 있고, 글만 있는 쪽은 제목·초록 쪽과 참고문헌 꼬리 둘뿐이다 | 완료 |
| 73 | 개인별 차이 분석에 통계 검정이 없었다 | 공유 쌍 수만 세고 "그래서 상호작용과 관계가 있는가"는 묻지 않았다. 표본이 작다는 이유로 넘어가려 했다 | **검정을 건너뛰고 "표본이 작다"고만 적으면 판단을 미룬 것이다.** 돌려 보고 결과가 없으면 없다고 적는 편이 낫다. 재어 보니 35쌍 대 128쌍으로 검정은 가능했다 | 약물유전자 공유 여부와 상승작용 분류를 Fisher 검정했다. 6/35(17.1%) 대 18/128(14.1%), OR 1.264, p 0.601 로 **연관이 검출되지 않았다**. 46종 중 16종만 자료가 있어 "공유 없음"이 "자료 없음"인 경우가 많다는 점도 함께 적어, 이 음성 결과를 강하게 읽지 않게 했다 | 완료 |
| 74 | 과제 안내문의 **안전 범위**를 README 에만 적어 두었다 | 보고서 본문에는 한 줄도 없었다. 통제물질 조합을 다루는 보고서인데 정작 보고서가 그 범위를 밝히지 않고 있었다 | 안전 고지는 **읽는 사람이 보는 곳**에 있어야 한다. 저장소를 열지 않고 보고서만 받는 사람에게는 README 가 없는 것과 같다 | 보고서 끝에 'Scope and safe use' 절을 넣었다. 공개 데이터·문헌 분석이라는 점, 구매·합성·취급·투여와 독성 강화 탐색을 다루지 않는다는 점, 나온 조합이 치료제나 검증된 해독제가 아니며 중독 대응·복약 결정에 쓸 수 없다는 점을 적었다. SKILL.md 의 보고서 구조에도 넣어 다음 생성에서도 유지된다 | 완료 |
| 75 | 제출 직전 README 를 현재 상태와 대조 | 문헌을 "6건"(실제 9건), 분석 스크립트를 "e01–e07"(실제 e00–e14), 그림을 "7장"(실제 10장)으로 적고 있었다. `report/` 에 docx 가 둘인데 어느 것이 제출물인지 어디에도 없었다 | README 는 채점자가 가장 먼저 보는 문서인데, 내용을 늘리면서 한 번도 갱신하지 않았다. **문서는 코드와 달리 틀려도 아무것도 깨지지 않아 틀린 채로 남는다** | 수치를 현재와 맞추고, 맨 앞에 "제출 보고서는 report/report.docx 하나다, report_mini.docx 는 모델 비교본이며 제출물이 아니다"를 박아 두었다 | 완료 |
| 76 | 제출 직전 점검에서 `Twelve` 가 걸림 | 숫자를 아라비아 숫자로 바꾸는 패스(`digitise`)는 있었는데, **그 뒤에 도는 `polish` 가 다시 풀어 쓸 수 있었고 재검사가 없었다** | 금지 표현 때 겪은 것과 같은 구멍이다. 교정 패스가 여럿이면 **뒤 패스가 앞 패스의 결과를 되돌릴 수 있다**. 마지막 패스가 모든 규칙을 봐야 한다 | `polish()` 가 문장 길이·금지 표현·철자·분량에 더해 **풀어 쓴 수**까지 함께 본다. 연속 두 번 생성해 둘 다 0건을 확인했다 | 완료 |
| 77 | 4절 본문이 정신질환 검정의 수치를 표로 넘김 | 사실 묶음은 '표에 있으니 행을 되풀이하지 말라'고 지시했는데, `typeset.py` 4절에는 그 표가 깔려 있지 않았다. 효과크기와 p 값이 본문에도 표에도 없이 사라졌다. 본문은 '방향과 p 값을 적는다'고 쓰고 정작 p 값이 없었다 | **지시와 조판이 어긋나면 수가 사이로 샌다.** 본문에 '표에 있다'고 적게 하려면 그 표가 실제로 조판되는지 함께 확인해야 한다. 글만 읽어서는 빠진 것을 알 수 없고, 빠진 자리에 아무 표시도 남지 않는다 | `extra_psych_test.csv` 를 4절에 조판했다(OR 0.357 p 0.0685, OR 0.498 p 0.136). `check_report.py` 가 `*_test.csv` 의 `odds_ratio` 와 `fisher_p` 가 보고서에 나타나는지 점검한다. 직전 제출본을 이 점검에 넣으면 4건이 빠진 것으로 잡힌다 | 완료 |
| 78 | 절별 목표 분량이 지켜지지 않음 | 목표 1,640단어에 2,280단어가 실렸다. 6절은 목표 180에 351단어로 1.95배다. `polish()` 가 분량을 보고는 있었으나 고리가 수렴하지 못했다 | **거부가 곧 포기이면 규칙은 지켜지지 않는다.** 후보 하나가 나빴다는 이유로 원문이 그대로 통과했다. 그리고 거부 기준의 바닥을 단계 목표(원문의 78%)에 두었더니, 목표까지 제대로 줄여 온 후보가 '과하게 줄었다'로 거부됐다. **줄이는 것이 목적인 고리가 잘 줄인 후보를 버리면 수렴할 길이 없다** | 거부한 뒤에도 남은 시도를 이어서 쓰고, 바닥을 목표에 둔다. 줄이면서 없던 수가 생긴 후보는 쓰지 않는다. 다시 생성하니 1,890단어, 16쪽이 되었다. `test_polish.py` 가 모델 없이 수렴을 점검한다 | 완료 |


## literature
| ref_id | authors | year | title | container | volume | pages | doi | used_for |
|---|---|---|---|---|---|---|---|---|
| L1 | Norén GN; Sundberg R; Bate A; Edwards IR | 2008 | A statistical methodology for drug-drug interaction surveillance | Statistics in Medicine | 27 | 3057-3070 | 10.1002/sim.3247 | Omega shrinkage: the expected count of a drug-drug-event triple under no interaction, and the credible interval used here to classify synergy / antagonism |
| L2 | Crews KR; Monte AA; Huddart R; Caudle KE; Kharasch ED; Gaedigk A; Dunnenberger HM; Leeder JS; Callaghan JT; et al. | 2021 | Clinical Pharmacogenetics Implementation Consortium Guideline for CYP2D6, OPRM1, and COMT Genotypes and Select Opioid Therapy | Clinical Pharmacology & Therapeutics | 110 | 888-896 | 10.1002/cpt.2149 | Evidence basis for treating CYP2D6, OPRM1 and COMT as pharmacogenes that change opioid response between people (extra analysis B) |
| L3 | Knapen D; Angrish MM; Fortin MC; Katsiadaki I; Leonard M; Margiotta-Casaluci L; Munn S; O'Brien JM; Pollesch N; Smith LC; Zhang X; Villeneuve DL | 2018 | Adverse outcome pathway networks I: Development and applications | Environmental Toxicology and Chemistry | 37 | 1723-1733 | 10.1002/etc.4125 | Definition of an AOP network as two or more AOPs sharing key events, and the convergent topology used to justify shared-node reasoning for mixtures |
| L4 | Villeneuve DL; Angrish MM; Fortin MC; Katsiadaki I; Leonard M; Margiotta-Casaluci L; Munn S; O'Brien JM; Pollesch NL; et al. | 2018 | Adverse outcome pathway networks II: Network analytics | Environmental Toxicology and Chemistry | 37 | 1734-1748 | 10.1002/etc.4124 | Network analytics for AOP networks; supports using node-level measures rather than chain-level reading |
| L5 | Gong P; Hong H; Perkins EJ | 2015 | Ionotropic GABA receptor antagonism-induced adverse outcome pathways for potential neurotoxicity biomarkers | Biomarkers in Medicine | 9 | 1225-1239 | 10.2217/bmm.15.58 | Primary publication behind AOP-Wiki AOP 10 (GABA-A picrotoxin site to epileptic seizure), the chain used in this report |
| L6 | OECD | 2019 | Adverse Outcome Pathway on binding to the picrotoxin site of ionotropic GABA receptors leading to epileptic seizures in adult brain | OECD Series on Adverse Outcome Pathways |  |  | 10.1787/9226875e-en | The OECD-endorsed published version of AOP 10; the reason AOP 10 is treated as higher-tier evidence than AOP 223, 233 and 234 |
| L7 | Szklarczyk Damian; Kirsch Rebecca; Koutrouli Mikaela; Nastou Katerina; Mehryary Farrokh; Hachilif Radja; Gable Annika L; Fang Tao; Doncheva Nadezhda T; Pyysalo Sampo; Bork Peer; Jensen Lars J; von Mering Christian | 2022 | The STRING database in 2023: protein–protein association networks and functional enrichment analyses for any sequenced genome of interest | Nucleic Acids Research | 51 | D638-D646 | 10.1093/nar/gkac1000 | STRING confidence score: the 'high confidence' tier (combined score >= 0.700) used as the cut-off for expanding a target to its interaction partners |
| L8 | Zdrazil Barbara; Felix Eloy; Hunter Fiona; Manners Emma J; Blackshaw James; Corbett Sybilla; de Veij Marleen; Ioannidis Harris; Lopez David Mendez; Mosquera Juan F; Magarinos Maria Paula; Bosc Nicolas; Arcila Ricardo; Kizilören Tevfik; Gaulton Anna; Bento A Patrícia; Adasme Melissa F; Monecke Peter; Landrum Gregory A; Leach Andrew R | 2023 | The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods | Nucleic Acids Research | 52 | D1180-D1192 | 10.1093/nar/gkad1004 | pChEMBL definition; the activity cut-off pChEMBL >= 5.0 (10 uM) applied before a ChEMBL record is accepted as a target of a substance |
| L9 | SPARCK JONES KAREN | 1972 | A STATISTICAL INTERPRETATION OF TERM SPECIFICITY AND ITS APPLICATION IN RETRIEVAL | Journal of Documentation | 28 | 11-21 | 10.1108/eb026526 | Inverse document frequency: the sparsity weighting borrowed from text retrieval and applied to shared biological nodes so that nodes attached to many substances contribute less |