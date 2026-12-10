# ProtScribe — Toward Bounded Recursive Self-Improvement in Protein Design

**Large-Scale Synthetic Supervision and Failure-Guided Reinforcement Learning**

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

On the ProteinArena design track (870 prompts, ten candidates each):

| Configuration | InterPro recovery | pLDDT | Rep5 | Novelty-Hard |
|---|---:|---:|---:|---:|
| ProtScribe+Filter | **78.11%** | 77.69 | 0.56 | 29.29 |
| ProtScribe-CPT | 69.66% | **78.35** | 0.46 | 27.67 |
| ProtScribe-SoT | 72.12% | 73.15 | 8.19 | **47.20** |

ProTrek validation reward rises from **14.92** after supervised fine-tuning to **23.74** after
retrieval-conditioned RL and **29.18** after compositional RL. Among the thirteen systems above 40 on
Novelty-Hard, ProtScribe-SoT is the only one that holds both pLDDT and InterPro recovery above 70.

## Links

- **Model weights and data cards** — [Hugging Face collection](https://huggingface.co/collections/Hanlard/protscribe-9b-protein-design)
- **Training curves (public)** — [SwanLab: ProtScribe-2Stage-RL-Public](https://swanlab.cn/@Hanlard_ZH_PCL/ProtScribe-2Stage-RL-Public/v1/392wng/runs)
  - `ProtScribe-RL-Stage1` — retrieval-conditioned RL, 74k samples
  - `ProtScribe-RL-Stage2` — compositional RL, 161k additional samples

## What is in this repository

| Path | Contents |
|---|---|
| `README.md` | this file |
| `report/` | the technical report (PDF) and its LaTeX sources |
| `figures/` | figure sources and the scripts that regenerate them |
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