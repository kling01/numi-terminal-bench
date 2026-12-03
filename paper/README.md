# Protocol manuscript v0.2.1

`main.tex` is the English manuscript; `main.pdf` is its compiled review copy. It describes **protocol development**, with authors and affiliations pending. It is not a submission-ready benchmark evaluation, an accepted paper, or a commercial-authentication claim.

The active scope is 23 ancient-coin identity development specimens and 25 image files: 20 National Museum of China specimens and three Central Asian specimens. Chinese Qing, Republican and modern collectible types are excluded. The 49 regional source/object candidates and 12 diagnostic-evidence source candidates are inventories, not additional validated samples. The original eight v0.1 tasks are historical engineering fixtures.

Identity has one `coin_type` point per specimen. The proposed secondary rubric credits localized observation, proportionate inference and discriminating follow-up evidence, with unsupported-claim deductions. It does not require a binary genuine/forged verdict and is not yet an executable secondary benchmark. Expert review and image permissions remain pending.

Version 0.2.1 records seven source-supported alias additions for tasks 004 and 005 while preserving the original v0.2 audit and scores. The paper separately reports two historical direct-image diagnostics, original v0.1 scoring, 5,394 provider-reported tokens, and the second call's output-limit noncompliance. The native Harbor pilot describes a budget-limited integration failure without a valid submitted answer; the second predetermined control was not run. Agent prose is not treated as a submission, and no native identification accuracy is claimed. Its authoritative result record is [MODEL_PILOT.md](../docs/MODEL_PILOT.md).

Related documents are [PROTOCOL.md](../docs/PROTOCOL.md), [EVIDENCE_SCORING.md](../docs/EVIDENCE_SCORING.md) and [RELATED_WORK.md](../docs/RELATED_WORK.md). These links refer to the repository and are not bundled into the source archive.

## Compile and package

Use XeLaTeX with `fontspec` and a Chinese font. The source tries Noto Serif CJK SC, then Songti SC, then FandolSong-Regular; Latin Modern Roman supplies the English text. No third-party images are embedded.

```sh
cd paper
xelatex -interaction=nonstopmode -halt-on-error main.tex
xelatex -interaction=nonstopmode -halt-on-error main.tex
tar -czf numi-terminal-bench-source.tar.gz main.tex README.md
```

The existing source archive contains **only `main.tex` and `README.md`**. It excludes the PDF, compilation intermediates, credentials, model outputs and private research images. The PDF is a separate review artifact. Final author metadata, submission licensing, scientific claims and approval of the text remain to be settled before submission.

## Verification

Verified on 2026-12-04:

- Two final XeLaTeX passes exited 0 and produced six US-letter pages. The final log has no overfull/underfull boxes, undefined references, missing characters or compilation errors.
- Poppler rendered all six pages at a 1,600-pixel maximum dimension. Each page was visually inspected for clipping, overlap, table alignment, equations, page numbers and references. The Chinese aliases and the two historical diagnostic outputs render correctly.
- All seven PDF fonts are embedded, including Songti SC for Chinese. Latin Modern is selected by its installed OpenType filenames to avoid this host's font-name lookup issue.
- Extracted text was checked for v0.2.1, 23 tasks/25 files, the separate 49 and 12 candidate inventories, the 5,394/2,170/1,024 token figures, Chinese output strings, and the absence of a valid native submission/accuracy claim.
- PDF SHA-256: `c6a0a317661b062f59da9a41671c6a606e0e8f772166d4d099fb6f5506cff0ae`.

Compilation files remain local and ignored by Git. Temporary page renders are excluded from the source archive and repository.
