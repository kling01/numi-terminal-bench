# Numi Terminal Bench preprint

The v0.4.2 manuscript reports the v0.4.0 evaluation, which contains 154 Harbor trials across seven configurations and 22 scored coin types. Its appendix links all 23 catalogue entries, including the unscored photograph-and-rubbing entry. Each case pairs its outcome table with a reference coin photograph or a historical catalogue illustration. The case text links the exact evaluation photos, submitted names and recorded tool actions.

[PDF](main.pdf) · [LaTeX source bundle](numi-terminal-bench-source.tar.gz) · [Release article](../docs/RELEASE_ARTICLE.md) · [Scores and diagnostic notes](../docs/LEADERBOARD.md)

The score records whether the agent delivered a saved coin name on the frozen alias list. Across all trials, 43 names earned credit, 26 fell outside the lists, two explicitly abstained, and 83 trials ended without an answer file. The source labels await independent assessment by numismatic experts. The [validation notes](../docs/VALIDATION.md) explain the scope of the deterministic recomputation.

## Build

Extract the source bundle into a working directory, or run these commands from `paper/` in the repository:

```sh
xelatex -interaction=nonstopmode -halt-on-error main.tex
xelatex -interaction=nonstopmode -halt-on-error main.tex
```

For arXiv, use XeLaTeX with TeX Live 2025. The source loads Latin Modern and Fandol by font filename. The bundle includes the LaTeX inputs, a supplemental font for two rare characters, the results figure and the licensed reference images. [Image credits](figures/specimens/README.md) · [arXiv TeX Live guidance](https://info.arxiv.org/help/faq/texlive.html)

## Submission status

The source bundle and PDF are available for review. The arXiv submission remains pending. The historical manuscript is attached to the [v0.3.0 release](https://github.com/kling01/numi-terminal-bench/releases/tag/v0.3.0).
