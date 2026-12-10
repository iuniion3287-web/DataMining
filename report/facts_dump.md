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
| Crossref | Does the cited DOI resolve to the authors, year and title we wrote down? | literature | 6 |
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
Held-out validation. The shared-node score is built only from molecular databases; FAERS never enters it. 'spearman_rho_idf' correlates the score with the FAERS interaction signal Omega; 'auc_idf' is how well the score ranks the pairs classified as synergy above the rest.
| analysis | subset | n_pairs | spearman_rho_idf | p_idf | spearman_rho_count | p_count | auc_idf | n_synergy | n_antagonism |
|---|---|---|---|---|---|---|---|---|---|
| all usable pairs | every pair with >=3 co-reported seizure cases | 263 | 0.0297 | 0.632 | 0.0897 | 0.147 | 0.5837 | 24 | 133 |
| excluding antiseizure drugs | pairs where neither substance has an approved antiseizure indication | 163 | -0.1983 | 0.0112 | -0.1788 | 0.0224 | 0.5009 | 24 | 51 |
|   within DEPRESSANT-DEPRESSANT | antiseizure drugs excluded | 19 | 0.0874 | 0.722 | 0.0889 | 0.717 | 0.3333 | 1 | 10 |
|   within DEPRESSANT-OPIOID | antiseizure drugs excluded | 55 | 0.081 | 0.557 | 0.1397 | 0.309 | 0.5201 | 13 | 11 |
|   within DEPRESSANT-STIMULANT | antiseizure drugs excluded | 20 | -0.0554 | 0.817 | -0.2152 | 0.362 | 0.8947 | 1 | 7 |
|   within OPIOID-OPIOID | antiseizure drugs excluded | 41 | -0.239 | 0.132 | -0.2258 | 0.156 | 0.3048 | 6 | 20 |
|   within OPIOID-STIMULANT | antiseizure drugs excluded | 23 | -0.0699 | 0.751 | 0.0325 | 0.883 | 0.5333 | 3 | 1 |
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


## literature
| ref_id | authors | year | title | container | volume | pages | doi | used_for |
|---|---|---|---|---|---|---|---|---|
| L1 | Norén GN; Sundberg R; Bate A; Edwards IR | 2008 | A statistical methodology for drug-drug interaction surveillance | Statistics in Medicine | 27 | 3057-3070 | 10.1002/sim.3247 | Omega shrinkage: the expected count of a drug-drug-event triple under no interaction, and the credible interval used here to classify synergy / antagonism |
| L2 | Crews KR; Monte AA; Huddart R; Caudle KE; Kharasch ED; Gaedigk A; Dunnenberger HM; Leeder JS; Callaghan JT; et al. | 2021 | Clinical Pharmacogenetics Implementation Consortium Guideline for CYP2D6, OPRM1, and COMT Genotypes and Select Opioid Therapy | Clinical Pharmacology & Therapeutics | 110 | 888-896 | 10.1002/cpt.2149 | Evidence basis for treating CYP2D6, OPRM1 and COMT as pharmacogenes that change opioid response between people (extra analysis B) |
| L3 | Knapen D; Angrish MM; Fortin MC; Katsiadaki I; Leonard M; Margiotta-Casaluci L; Munn S; O'Brien JM; Pollesch N; Smith LC; Zhang X; Villeneuve DL | 2018 | Adverse outcome pathway networks I: Development and applications | Environmental Toxicology and Chemistry | 37 | 1723-1733 | 10.1002/etc.4125 | Definition of an AOP network as two or more AOPs sharing key events, and the convergent topology used to justify shared-node reasoning for mixtures |
| L4 | Villeneuve DL; Angrish MM; Fortin MC; Katsiadaki I; Leonard M; Margiotta-Casaluci L; Munn S; O'Brien JM; Pollesch NL; et al. | 2018 | Adverse outcome pathway networks II: Network analytics | Environmental Toxicology and Chemistry | 37 | 1734-1748 | 10.1002/etc.4124 | Network analytics for AOP networks; supports using node-level measures rather than chain-level reading |
| L5 | Gong P; Hong H; Perkins EJ | 2015 | Ionotropic GABA receptor antagonism-induced adverse outcome pathways for potential neurotoxicity biomarkers | Biomarkers in Medicine | 9 | 1225-1239 | 10.2217/bmm.15.58 | Primary publication behind AOP-Wiki AOP 10 (GABA-A picrotoxin site to epileptic seizure), the chain used in this report |
| L6 | OECD | 2019 | Adverse Outcome Pathway on binding to the picrotoxin site of ionotropic GABA receptors leading to epileptic seizures in adult brain | OECD Series on Adverse Outcome Pathways |  |  | 10.1787/9226875e-en | The OECD-endorsed published version of AOP 10; the reason AOP 10 is treated as higher-tier evidence than AOP 223, 233 and 234 |