# Related work and the proposed contribution

Checked 2026-12-04 against the linked primary sources. This is a focused comparison, not a systematic literature review.

| Work | Verified publication status | What it measures or trains | Implication for Numi Terminal Bench |
|---|---|---|---|
| [MCS-Bench](https://aclanthology.org/2025.acl-long.515/) | ACL 2025 long paper | Chinese classical studies across seven domains and 45 tasks, including cultural relics | Chinese cultural content alone is not a new benchmark contribution |
| [CArtBench](https://aclanthology.org/2026.findings-emnlp.2291/) | Findings of EMNLP 2026 | Museum-grounded Chinese art recognition, interpretation, catalog writing, and original-copy discrimination | Closely overlaps evidence use and visual authenticity; compare task definitions and controls explicitly |
| [CiQi-Agent / CiQi-Bench](https://arxiv.org/html/2603.28474) | arXiv v1, 2026-03-30; no additional acceptance verified here | Chinese porcelain attribute reasoning with visual tools, retrieval, supervised adaptation and reinforcement learning | Tool use and porcelain expertise are already studied; binary authentication is not the six-attribute benchmark |
| [From Classification to Generation: Vision-Language Models for Roman Imperial Coin Description](https://arxiv.org/abs/2611.14821) | arXiv v1, 2026-11-10; conference or journal acceptance not established by the checked record | About 30,000 auction records; Qwen3-VL-8B adapters for obverse/reverse legends and descriptions | Fine-grained coin descriptions are established training targets; reported domain gains do not demonstrate general reasoning gains |
| [CoinNUMS](https://www.frontiersin.org/journals/ict/articles/10.3389/fict.2017.00009/full) | Frontiers in ICT, 2017 | OCR of digits extracted from coins with difficult foreground segmentation | Useful OCR precedent; it is not a Chinese ancient-coin inscription benchmark |
| [Harbor](https://github.com/harbor-framework/harbor) | Open-source agent-evaluation infrastructure | Container tasks, agent execution, artifact collection and verification | Used as the execution substrate; the directory format itself is not research novelty |

There is demonstrated venue interest in cultural-heritage evaluation, including an ACL main-conference paper. That does not establish acceptance prospects for a new coin collection. A collection of obscure names that models miss would show a coverage gap; it would not by itself isolate a new capability.

The proposed contribution is narrower: evaluate whether an agent can turn uncertain visual evidence and imperfect documentation into a justified catalog or authentication decision, under explicitly different evidence conditions. Three hypotheses remain to be tested:

1. Correct inscriptions and plausible object names can coexist with unsupported authenticity claims.
2. A fixed reference library helps unfamiliar types, while conflicting source fields still trigger systematic errors.
3. Models that perform well on educational counterfeit examples may fail on a new source or forgery family, or accept fakes too confidently.

The necessary experiments are matched visual-only, text-only/OCR, reference-assisted, and measurement-assisted conditions; source- and family-held-out splits; and an abstention analysis. Include simple reference lookup and metadata/background controls. A model improvement must persist beyond the same physical specimens and repeated auction images.

The current pack contains 23 ancient-coin identity development tasks; diagnostic evidence cases remain drafts. The small model pilot does not test these hypotheses with sufficient sample size, and no model ranking is claimed. Adding Chinese coins, a terminal interface, or more images is not presented as proof of novelty. The relationship to CArtBench's original-copy task needs direct empirical comparison before a benchmark-paper submission.
