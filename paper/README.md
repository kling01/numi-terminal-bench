# Numi Terminal Bench manuscript

The manuscript describes the active 23-task ancient-coin identification pack, its 25 original image files, and 73 frozen accepted answer strings. The study reports **open-internet terminal-agent task success** under the same custom Harbor BaseAgent for provider-reported `gpt-6.2-sol` and `gpt-6-sol`, accessed through Sidereus Responses. Historical direct-image diagnostics are not pooled into that leaderboard.

The source is split into four files:

- `main.tex`: task collection, grading, limitations, related work, and complete task inventory.
- `authors.tex`: author names and any verified affiliations/contact information.
- `run_protocol.tex`: exact agent, model, network, budget, and execution conditions.
- `results.tex`: results from independently checked per-trial artifacts.

The execution protocol is populated from the frozen run contract, adapter, and documented infrastructure recovery. Results use all 46 retained trials and a separate deterministic recomputation: `gpt-6.2-sol` succeeds on 7/23 tasks (30.4%) and `gpt-6-sol` on 4/23 (17.4%). Valid answer-file counts are 8 and 13; missing files are 15 and 10. These are terminal task outcomes, not pure-vision recognition accuracy.

The four Chinese author names appear in the order supplied directly by the user. The designated author-metadata PDF is anonymous; no affiliations or contact details have been invented. The manuscript discloses LLM-assisted curation, code preparation, drafting, and the meaning of separate verification. Expert numismatic adjudication remains pending. Preparation of this source package does not mean that an arXiv submission has been completed.

## Build

```sh
xelatex -interaction=nonstopmode -halt-on-error main.tex
xelatex -interaction=nonstopmode -halt-on-error main.tex
```

For arXiv, select **XeLaTeX / TeX Live 2025**. arXiv has supported XeLaTeX since November 2025 and requires filename-based font loading. The source uses Latin Modern font filenames and prefers `FandolSong-Regular.otf`, which is listed in arXiv's TeX Live 2025 font inventory. Local macOS fallback fonts are not included in the source archive.

Official references:

- [arXiv TeX Live and processors](https://info.arxiv.org/help/faq/texlive.html)
- [arXiv TeX Live 2025 font inventory](https://info.arxiv.org/help/faq/font-info-tl2025.html)

The source bundle must contain `main.tex`, `authors.tex`, `run_protocol.tex`, `results.tex`, and this README, plus any final figure files explicitly included by the source. It must exclude private photographs, original author-source papers, credentials, local logs, auxiliary files, and unreviewed run outputs.

The PDF is a separately compiled review artifact. Final delivery checks source compilation, every rendered page, references, and consistency with the scored run. The repository's wide leaderboard graphic is linked through the repository but is not embedded here: at this manuscript's text width its smallest labels would be approximately five points. The paper instead includes a readable count table and concrete submitted-answer examples.

## Evaluation notice

The v0.3.0 PDF is a historical draft. A continuation-state defect was subsequently found in its custom agent, alongside restrictive execution limits. Its scores must not be cited as coin-recognition accuracy or a clean capability comparison. See [evaluation status](../docs/KNOWN_ISSUES.md). A corrected manuscript and separately versioned evaluation are in preparation; no arXiv submission has been completed.
