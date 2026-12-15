# ProtScribe — Toward Bounded Recursive Self-Improvement in Protein Design

**Large-Scale Synthetic Supervision and Failure-Guided Reinforcement Learning**

<p align="center">
  <a href="https://protscribe-bio.github.io/ProtScribe/">
    <img src="assets/protscribe_icon.svg" alt="Project page" height="18"><b>&nbsp;Project page</b></a>
  &nbsp;&nbsp;<span>&#124;</span>&nbsp;&nbsp;
  <a href="https://huggingface.co/collections/Hanlard/protscribe-9b-protein-design">
    <img src="assets/hf_logo.png" alt="Hugging Face" height="18"><b>&nbsp;ProtScribe-9B</b></a>
  &nbsp;&nbsp;<span>&#124;</span>&nbsp;&nbsp;
  <a href="https://swanlab.cn/@Hanlard_ZH_PCL/ProtScribe-2Stage-RL-Public/v1/392wng/runs">
    <img src="assets/swanlab_logo.png" alt="SwanLab" height="18"><b>&nbsp;RL training curves</b></a>
  &nbsp;&nbsp;<span>&#124;</span>&nbsp;&nbsp;
  <a href="https://github.com/HanlardResearch/ProtScribe-protein-design">
    <img src="assets/github_logo.png" alt="GitHub" height="18"><b>&nbsp;ProtScribe project</b></a>
  &nbsp;&nbsp;<span>&#124;</span>&nbsp;&nbsp;
  <a href="https://www.biorxiv.org/content/10.64898/2026.12.01.770703v6">
    <img src="assets/biorxiv_logo.png" alt="bioRxiv" height="18"><b>&nbsp;bioRxiv 2026.12.01.770703</b></a>
</p>

ProtScribe is a 9B-parameter language model that turns a natural-language description of a desired
function into a protein sequence. It is trained on a coverage-driven synthetic corpus and refined by a
verifier-gated, defect-directed curriculum: the failures of one checkpoint become the training tasks of
the next.

This repository accompanies the technical report of the same name.

---

## Method in one paragraph

Roughly **60B tokens** of machine-annotated supervision are synthesised from **92.71M near-redundancy
representatives** of TrEMBL. A protein knowledge graph anchors every design prompt to a knowledge point
and scores it on separate axes (validity, structural confidence, functional recovery, novelty). The
curriculum ranks the knowledge points the current checkpoint still fails, filters candidate sets with
external verifiers (ProTrek, ESMFold, InterProScan), and a two-stage reinforcement-learning loop turns
observed failures into recombined compositional prompts. The evaluator is fixed throughout, so the loop
is *bounded* self-improvement rather than open-ended self-modification.

A variant, **ProtScribe-SoT** (*Structure of Thought*), additionally writes DPLM2 structure codes as part
of its reasoning before emitting the sequence.

## Headline results

On the ProteinArena design track (870 prompts, ten candidates each; validity over all candidates, pLDDT,
InterPro recovery and novelty over the candidates that pass validity):

**Without structure**

| Configuration | Params | SR / Valid ↑ | pLDDT ↑ | IPR ↑ | Novelty-Hard (Seq) ↑ |
|---|---:|---:|---:|---:|---:|
| CPT + rules | 9B | 100.00 | 76.80 | 73.10 | 30.70 |
| SFT + rules | 9B | 100.00 | 77.69 | **78.11** | 29.29 |
| CPT + RL | 9B | 93.07 | **78.35** | 69.66 | 27.67 |
| SFT + RL (74k) | 9B | 99.89 | 71.19 | 68.09 | 34.01 |
| SFT + RL stage 2 (161k) | 9B | 95.30 | 75.04 | 72.55 | 26.58 |

**With structure (wiki rendering + DPLM2 codes)†**

| Configuration | Params | SR / Valid ↑ | pLDDT ↑ | IPR ↑ | Novelty-Hard (Seq) ↑ |
|---|---:|---:|---:|---:|---:|
| SFT | 9B | 82.72 | 73.09 | 67.19 | **46.56** |
| SFT + RL (161k) | 9B | 97.01 | 74.16 | 75.31 | 41.12 |

Rows marked `rules` are evaluated with the output-validity filter applied (`+Filter` in the report), which is
why their valid-sequence rate reads 100.00. `CPT + RL` is the RL run initialised from the
continued-pretraining checkpoint rather than from SFT.

ProTrek validation reward rises from **14.92** after supervised fine-tuning to **23.74** after
retrieval-conditioned RL and **29.18** after compositional RL. Among the thirteen systems above 40 on
Novelty-Hard, ProtScribe-SoT is the only one that holds both pLDDT and InterPro recovery above 70.

† The two structure rows are decoded at temperature 0.2; the text rows at 0.6.

## The design space

Every configuration in the table is one point on the structure-function plane, and the ProtScribe rows sit in
the high-pLDDT, high-recovery corner:

![Mean ESMFold pLDDT against InterPro recovery](figures/fig5_pareto.png)

<sub>Mean ESMFold pLDDT against InterPro recovery for the 21 text-only configurations; the structure-of-thought
row is omitted here and appears in the radar below. Marker area scales with the reported valid-sequence rate;
dashed guides mark pLDDT = 65 and InterPro recovery = 60%, and the shaded band covers pLDDT >= 65.
ProtScribe+Filter has the highest reported recovery (78.11%) and Pinal the highest reported pLDDT (80.33).
Reproduced from the report, Fig. 5.</sub>

Five profiles side by side, with model size on the fifth axis - this is where structure-of-thought separates
from the text-only configurations:

![Five design profiles with model size](figures/fig6_radar_size.png)

<sub>ProtScribe+Filter and ProtScribe-SoT against AMix2-dLLM, BioMatrix and Trion-1 (BDLM). The axes are
valid-sequence rate (50-100), mean pLDDT (40-80), InterPro recovery (25-80), Novelty-Hard (0-45) and parameter
count (0-10B), each on its own scale; the right panel lists the underlying values. Both ProtScribe
configurations are 9B and each reference is 4B. ProtScribe-SoT has the highest Novelty-Hard of the five (41.12
against 29.29 for ProtScribe+Filter and 39.29 for Trion-1 (BDLM)) while holding pLDDT 74.16 and recovery
75.31%; ProtScribe+Filter has the highest pLDDT and recovery. Reproduced from the report, Fig. 6.</sub>


## Two training routes

ProtScribe is trained along two routes that share the same 92.71M TrEMBL representatives. They differ in one
thing only: whether the rendered corpus carries DPLM2 structure codes.

![Two ProtScribe training routes](figures/protscribe_two_routes_flow.png)

<sub>Regenerate with `python figures/make_two_routes_flow.py`; an ASCII version of the same diagram is folded below.</sub>

<details>
<summary>ASCII version (text-only clients)</summary>

```text
  ┌──────────────────────────────────────────────────────────────────────┐
  │source: TrEMBL 149M → QC → 141M → MMseqs2 (90% id / 90% cov)          │
  │→ 92.71M representatives (55.5% with an InterPro annotation)          │
  │                                                                      │
  │both routes use the SAME representatives; they differ only in whether │
  │the rendered corpus carries DPLM2 structure codes                     │
  └──────────────────────────────────────────────────────────────────────┘

ROUTE 1 · text only — 4 released checkpoints
  ┌──────────────────────────────────────────────────────────────────────┐
  │1 CPT ~60B tokens (plain text)                                        │
  │→ π_CPT ★ ProtScribe-CPT                                              │
  └──────────────────────────────────────────────────────────────────────┘
                                     │
                                     │  continued pretraining
                                     ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │2 SFT 388M rows (description ⇄ sequence)                              │
  │lr 5e-5 · bs 64 · pack 16k                                            │
  └──────────────────────────────────────────────────────────────────────┘
                                     │
                                     │  supervised fine-tuning
                                     ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │3 Best@10 SFT (sample 10, keep top ProTrek)                           │
  │→ π_SFT ★ ProtScribe-SFT (top1sft · step 950)                         │
  └──────────────────────────────────────────────────────────────────────┘
                                     │
                                     │  verifier-filtered SFT
                                     ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │4 RL stage 1 74k samples (retrieval prompts)                          │
  │weakest 30% knowledge points · ProTrek reward · Best@N                │
  │→ π_RL1 ★ ProtScribe-RL-Stage1 (70k · step 1450)                      │
  └──────────────────────────────────────────────────────────────────────┘
                                     │
                                     │  RL
                                     ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │5 RL stage 2 161k samples (compositional prompts)                     │
  │failure knowledge points recombined into new prompts                  │
  │→ π_RL2 ★ ProtScribe-RL-Stage2 (step 3300)                            │
  │ProTrek validation reward 29.18                                       │
  └──────────────────────────────────────────────────────────────────────┘

ROUTE 2 · + structure (wiki rendering + DPLM2 codes) — 3 checkpoints
  ┌──────────────────────────────────────────────────────────────────────┐
  │1 CPT 80B tokens (function + sequence + structure codes)              │
  │→ π_CPT-SoT ★ ProtScribe-SoT-CPT (v2.3WikiDplm-1ep)                   │
  └──────────────────────────────────────────────────────────────────────┘
                                     │
                                     │  structure-aware CPT
                                     ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │2 SFT 42M rows (structure trace as chain of thought)                  │
  │<protein_structure>(c_t,a_t)…</protein_structure>                     │
  │then <protein>a_1…a_L</protein>                                       │
  │→ π_SFT-SoT ★ ProtScribe-SoT-SFT (SFT-30kStep)                        │
  └──────────────────────────────────────────────────────────────────────┘
                                     │
                                     │  supervised fine-tuning
                                     ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │3 RL 161k samples (same two-stage recipe)                             │
  │→ π_RL2-SoT ★ ProtScribe-SoT-RL (SFT24k-161k-v2 · step 600)           │
  │SR 97.01 · pLDDT 74.16 · IPR 75.31 · Novelty 41.12 (T=0.2)            │
  └──────────────────────────────────────────────────────────────────────┘

legend: ★ = released on the Hub · T = decoding temperature · 74k/161k are prompts (samples),
        corresponding to optimiser steps 1,450 / 3,300
```

</details>

| Route | Stage | Checkpoint | Hub |
|---|---|---|---|
| 1 | CPT (~60B tokens, text) | `v2.3max-clean-ep1` | [ProtScribe-CPT](https://huggingface.co/Hanlard/ProtScribe-CPT) |
| 1 | SFT 388M rows | `top1sft_sft5e5_rl1e5-step950` | [ProtScribe-SFT](https://huggingface.co/Hanlard/ProtScribe-SFT) |
| 1 | Best@10 SFT | (same checkpoint as above) | — |
| 1 | RL stage 1, 74k samples | `Stage1-RL70k-step1450` | [ProtScribe-RL-Stage1](https://huggingface.co/Hanlard/ProtScribe-RL-Stage1) |
| 1 | RL stage 2, 161k samples | `Stage2+161kRL-step3300` | [ProtScribe-RL-Stage2](https://huggingface.co/Hanlard/ProtScribe-RL-Stage2) |
| 1′ | CoT variant for keyword prompts (PDFBench) | `qa-locvar-think-1243k-v23max-full` | [ProtScribe-CoT](https://huggingface.co/Hanlard/ProtScribe-CoT) |
| 2 | CPT 80B tokens, wiki + DPLM2 codes | `v2.3WikiDplm-1ep` | [ProtScribe-SoT-CPT](https://huggingface.co/Hanlard/ProtScribe-SoT-CPT) |
| 2 | SFT 42M rows, structure as chain of thought | `v2.3WikiDplm-SFT-30kStep` | [ProtScribe-SoT-SFT](https://huggingface.co/Hanlard/ProtScribe-SoT-SFT) |
| 2 | RL 161k samples | `v2.3WikiDplm-SFT24k-161k-v2-600step` | [ProtScribe-SoT-RL](https://huggingface.co/Hanlard/ProtScribe-SoT-RL) |

Route 2 keeps the Qwen3.5 vocabulary of 248,044 tokens and adds **8,192 DPLM2 structure codes**
(`<dplm2_0000>`…`<dplm2_8191>`), so the model writes a structural plan before the sequence:
`<protein_structure>(c_t, a_t)…</protein_structure>` then `<protein>a_1…a_L</protein>`. The codes are
sampled by the model at inference, not supplied by the tokenizer.
## Training trajectory

The reward ladder that the two RL stages climb, from the base model to the end of stage 2:

![ProTrek validation reward from the base model through the second RL stage](figures/fig1_milestone.png)

<sub>ProTrek-based validation reward (x100) from the base model through the second RL stage. The three
continued-pretraining checkpoints improve by 3.23, 7.01 and 2.65 points; supervised fine-tuning on the
highest-scoring of ten candidates lowers the score by 1.09; the two RL stages add 8.82 and 5.44 points and end
at 29.18. Dashed lines mark the Laboratory Data (28.44) and Claude Opus 5 (25.24) references. Training budgets
differ across successive checkpoints. Reproduced from the report, Fig. 1.</sub>

The same trajectory per checkpoint, with the increments decomposed:

![Validation reward along one training trajectory](figures/fig7_reward.png)

<sub>Validation reward along one training trajectory (x100). Thin lines are per-checkpoint values, the thick
line a 5-point mean; the dashed line is the run initialised from continued pretraining and the dash-dotted
line the Stage2-DataV2 run, both for context. The right panel decomposes the increments:
14.92 -> +8.82 -> +5.44 -> 29.18, against the Laboratory Data (28.44) and Claude Opus 5 (25.24) references.
The stage-2 increment coincides with a change of prompt distribution and with additional optimisation; the
figure does not separate the two. Reproduced from the report, Fig. 7.</sub>


## Links

- **Project page** — <https://protscribe-bio.github.io/ProtScribe/>
- **Preprint** — [bioRxiv 2026.12.01.770703 (v5)](https://www.biorxiv.org/content/10.64898/2026.12.01.770703v5), CC-BY 4.0
- **Model weights and data cards** — [Hugging Face collection](https://huggingface.co/collections/Hanlard/protscribe-9b-protein-design)
  - route 1: `ProtScribe-CPT` · `ProtScribe-SFT` · `ProtScribe-RL-Stage1` · `ProtScribe-RL-Stage2` (plus `ProtScribe-CoT`)
  - route 2 (Structure of Thought): `ProtScribe-SoT-CPT` · `ProtScribe-SoT-SFT` · `ProtScribe-SoT-RL`
- **Training curves (public)** — [SwanLab: ProtScribe-2Stage-RL-Public](https://swanlab.cn/@Hanlard_ZH_PCL/ProtScribe-2Stage-RL-Public/v1/392wng/runs)
  - `ProtScribe-RL-Stage1` — retrieval-conditioned RL, 74k samples
  - `ProtScribe-RL-Stage2` — compositional RL, 161k additional samples

## What is in this repository

| Path | Contents |
|---|---|
| `README.md` | this file |
| `report/` | the technical report (PDF) and its LaTeX sources |
| `assets/` | link logos used in the header (project page, Hugging Face, SwanLab, GitHub, bioRxiv) |
| `figures/` | release figures (PNG: milestone ladder, structure-function plane, five-profile radar, reward trajectory, two-route diagram) and the script that regenerates the diagram |
| `configs/` | training and evaluation configurations reported in the paper |
| `eval/` | evaluation entry points for the ProteinArena design track |

Directories beyond `README.md` are populated as the release proceeds; the report, figures and evaluation
entry points are the first components to land.

## Reproducing the reported numbers

Every number in the report is tied to a checkpoint, and the report states which checkpoint produced it.
Two evaluation layouts are used:

1. **three-seed layout** — 100 design prompts per seed, greedy decoding, means over seeds;
2. **full-benchmark layout** — all 870 prompts, ten candidates each at temperature 0.6 and top-p 0.95,
   `max_tokens=2048`.

Validity is computed over all generated candidates; pLDDT, InterPro recovery and novelty are computed over
candidates that pass the validity check (20 standard amino acids, length 1–1024).

## Citation

```bibtex
@techreport{protscribe2026,
  title  = {Toward Bounded Recursive Self-Improvement in Protein Design:
            Large-Scale Synthetic Supervision and Failure-Guided Reinforcement Learning},
  author = {Zhang, Han and Tang, Chen and Wang, Aoran and Li, Mingxiao and Zhang, Jinouwen and
            Kong, Linghao and Su, Encheng and Wu, Jianyu and Li, Yulin and Yang, Zhenyu and
            Zhang, Jianyang and Fu, Rong and Li, Hengjie and Wang, Yizhou and Ouyang, Wanli and
            Tang, Shixiang and Bai, Lei},
  year   = {2026},
  note   = {Technical report, Shanghai Artificial Intelligence Laboratory}
}
```

## Contact

Correspondence: Shixiang Tang — `tangshixiang@pjlab.org.cn`

Shanghai Artificial Intelligence Laboratory · The Chinese University of Hong Kong · Harbin Institute of
Technology · University of Science and Technology of China · Shanghai Jiao Tong University
