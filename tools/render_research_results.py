#!/usr/bin/env python3
"""Render the audited research-profile export as tables and static figures."""
import argparse
import collections
import json
from pathlib import Path


OUTCOMES = {
    'correct': ('C', 'Correct name', '#176b70'),
    'exact_alias_miss': ('W', 'Unaccepted name', '#b45925'),
    'abstention': ('A', 'Explicit unknown', '#7763a3'),
    'missing_or_nonregular': ('M', 'Missing file', '#e2e6e7'),
    'invalid': ('I', 'Invalid answer', '#e7c269'),
}


def category(row):
    value = row['answer_outcome']
    return value if value in OUTCOMES else 'invalid'


def table(models, trials, compact=False):
    columns = ['Provider-reported model', 'Correct / 22', 'Task success',
               'Valid files', 'Unaccepted names', 'Unknown', 'Missing / invalid']
    if not compact:
        columns += ['HTTP attempts', 'Reported tokens']
    lines = ['| ' + ' | '.join(columns) + ' |', '|---|' + '---:|' * (len(columns) - 1)]
    for m in models:
        rows = [x for x in trials if (x['provider'], x['model']) == (m['provider'], m['model'])]
        counts = collections.Counter(category(x) for x in rows)
        cells = [f"`{m['model']}`", f"{int(m['correct'])}/22", f"{m['rate_over_planned']:.1%}",
                 f"{m['valid_answer_files']}/22", str(counts['exact_alias_miss']),
                 str(counts['abstention']), f"{counts['missing_or_nonregular']} / {counts['invalid']}"]
        if not compact:
            cells += [str(m['http_dispatches']), f"{m['total_tokens']:,}"]
        lines.append('| ' + ' | '.join(cells) + ' |')
    return '\n'.join(lines)


def figures(root, data, models):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch

    target = root / 'assets/figures'
    target.mkdir(parents=True, exist_ok=True)
    style = {'font.family': 'DejaVu Sans', 'font.size': 11,
             'text.color': '#18343b', 'axes.labelcolor': '#18343b',
             'xtick.color': '#465c62', 'ytick.color': '#18343b',
             'pdf.fonttype': 42, 'svg.fonttype': 'path'}
    with plt.rc_context(style):
        fig, ax = plt.subplots(figsize=(11.4, 5.8), facecolor='#fafaf7')
        fig.subplots_adjust(left=.25, right=.93, top=.78, bottom=.21)
        ax.set_facecolor('#fafaf7')
        y = np.arange(len(models))
        ax.barh(y, [100*m['rate_over_planned'] for m in models], height=.58, color='#176b70')
        ax.set_yticks(y, [m['model'] for m in models]); ax.invert_yaxis()
        ax.set_xlim(0, 108); ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlabel('Exact-alias task success (%)')
        ax.grid(axis='x', color='#dce2e2', linewidth=.7); ax.set_axisbelow(True)
        for i, m in enumerate(models):
            ax.text(100*m['rate_over_planned']+1.5, i,
                    f"{m['rate_over_planned']:.1%}  ({int(m['correct'])}/22)",
                    va='center', fontsize=10)
        for spine in ax.spines.values(): spine.set_visible(False)
        ax.tick_params(axis='both', length=0)
        fig.text(.055,.93,'Numi Terminal Bench',fontsize=23,weight='bold')
        fig.text(.055,.865,'Seven configurations · 22 public coin types · one trial each',fontsize=12)
        fig.text(.055,.075,'Tool-assisted identification with public internet access. Provider-reported model identifiers.\n'
                 'Selected development set; no repeat-run uncertainty or general ranking claim.',fontsize=9,color='#465c62')
        for ext in ('png','svg','pdf'):
            fig.savefig(target/f'research_leaderboard.{ext}',dpi=220,facecolor=fig.get_facecolor())
        plt.close(fig)

        # A separately laid out manuscript figure preserves final-size labels.
        fig, ax = plt.subplots(figsize=(6.74, 4.3), facecolor='white')
        fig.subplots_adjust(left=.255, right=.97, top=.83, bottom=.21)
        ax.barh(np.arange(len(models)), [100*m['rate_over_planned'] for m in models],
                height=.55, color='#176b70')
        ax.set_yticks(np.arange(len(models)),[m['model'] for m in models],fontsize=8.5)
        ax.invert_yaxis(); ax.set_xlim(0,110); ax.set_xticks([0,25,50,75,100])
        ax.tick_params(axis='x',labelsize=8.5);ax.tick_params(axis='both',length=0)
        ax.set_xlabel('Exact-alias task success (%)',fontsize=9)
        ax.grid(axis='x',color='#e1e5e5',linewidth=.6);ax.set_axisbelow(True)
        for i,m in enumerate(models):
            ax.text(100*m['rate_over_planned']+1.5,i,
                    f"{int(m['correct'])}/22",va='center',fontsize=9)
        for spine in ax.spines.values():spine.set_visible(False)
        fig.text(.04,.94,'Numi Terminal Bench · Research profile',fontsize=13,weight='bold')
        fig.text(.04,.875,'Seven configurations; one trial on each of 22 selected public coin types.',fontsize=8.5)
        fig.text(.04,.045,'Tool-assisted identification; public internet permitted. Provider-reported model IDs.\n'
                 'No repeat-run uncertainty or population ranking is inferred.',fontsize=8.5)
        fig.savefig(target/'research_leaderboard_paper.pdf',facecolor='white')
        fig.savefig(target/'research_leaderboard_paper.png',dpi=220,facecolor='white')
        plt.close(fig)

        ids = sorted({x['task_id'] for x in data['trials']})
        index = {(x['provider'],x['model'],x['task_id']):x for x in data['trials']}
        names = list(OUTCOMES)
        matrix = np.array([[names.index(category(index[(m['provider'],m['model'],tid)]))
                            for tid in ids] for m in models])
        fig, ax = plt.subplots(figsize=(12.5,5.6),facecolor='#fafaf7')
        fig.subplots_adjust(left=.205,right=.975,top=.75,bottom=.29)
        ax.imshow(matrix,cmap=ListedColormap([v[2] for v in OUTCOMES.values()]),vmin=-.5,vmax=4.5,aspect='auto')
        ax.set_xticks(np.arange(len(ids)), [x[-3:] for x in ids],fontsize=9)
        ax.set_yticks(np.arange(len(models)),[m['model'] for m in models],fontsize=10)
        ax.set_xlabel('Task ID suffix · coin-id-004 was excluded before this run',labelpad=12,fontsize=10)
        for i in range(len(models)):
            for j in range(len(ids)):
                cat=names[matrix[i,j]]
                ax.text(j,i,OUTCOMES[cat][0],ha='center',va='center',fontsize=10,
                        color='#18343b' if cat in ('missing_or_nonregular','invalid') else 'white')
        ax.set_xticks(np.arange(-.5,len(ids),1),minor=True)
        ax.set_yticks(np.arange(-.5,len(models),1),minor=True)
        ax.grid(which='minor',color='#fafaf7',linewidth=2)
        ax.tick_params(which='both',length=0)
        for spine in ax.spines.values():spine.set_visible(False)
        fig.text(.04,.93,'Outcomes on all 154 trials',fontsize=22,weight='bold')
        fig.text(.04,.86,'A missing answer is visible separately from a submitted, unaccepted name.',fontsize=12)
        legend=[Patch(facecolor=v[2],label=f'{v[0]}  {v[1]}') for v in OUTCOMES.values()]
        fig.legend(handles=legend,loc='lower center',bbox_to_anchor=(.5,.115),ncol=5,frameon=False,fontsize=9)
        fig.text(.04,.045,'All 154 trials retained. One trial per model/type. Only C earns credit; API and budget stops are reported separately.',fontsize=9,color='#465c62')
        for ext in ('png','svg','pdf'):
            fig.savefig(target/f'research_outcomes.{ext}',dpi=220,facecolor=fig.get_facecolor())
        plt.close(fig)
    for name in ('research_leaderboard.svg', 'research_outcomes.svg'):
        path = target / name
        path.write_text(''.join(line.rstrip() + '\n' for line in path.read_text().splitlines()))
    manifest={'source':'data/research_results.json','version':'0.4.0','matplotlib_version':matplotlib.__version__,
              'transformations':['sort descending correct count, then model name','success=correct/22',
                                 'one category per saved answer; unknown categories rendered invalid'],
              'uncertainty':'none; one trial for each of 22 selected coin types',
              'formats':['PNG 220 DPI','SVG paths','PDF embedded TrueType'],
              'paper_leaderboard_inches':[6.74,4.3],'paper_leaderboard_min_font_points':8.5,
              'original_images_included':False,'publisher_layout_claim':'general repository and preprint figures; no venue compliance claim'}
    (target/'research_figure_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);args=p.parse_args()
    root=args.root.resolve();data=json.loads((root/'data/research_results.json').read_text())
    models=sorted(data['models'],key=lambda x:(-x['correct'],x['model']))
    if len(models)!=7 or len(data['trials'])!=154 or any(m['covered_tasks']!=22 for m in models):
        raise ValueError('Complete audited seven-by-22 export required')
    counts = collections.Counter(category(row) for row in data['trials'])
    outcome_breakdown = (
        f"The 154 saved-file outcomes comprise {counts['correct']} accepted names, "
        f"{counts['exact_alias_miss']} unaccepted names, {counts['abstention']} explicit abstentions, "
        f"{counts['missing_or_nonregular']} missing files and {counts['invalid']} invalid files. "
        "The first three categories form the valid-file count. Each trial contributes one file outcome. "
        "The execution table reports stop status for the same trials as a separate measure."
    )
    annotations={x['task_id']:x for x in json.loads((root/'data/IDENTITY_ANNOTATIONS.json').read_text())['annotations']}
    leaderboard=root/'docs/LEADERBOARD.md';history=root/'docs/LEADERBOARD_v0.3.0.md'
    if not history.exists():history.write_bytes(leaderboard.read_bytes())
    lines=['# Numi Terminal Bench · Research profile v0.4.0','',
           'Seven configurations ran once on each of 22 selected public coin types. The score is correct answer-file delivery under the same tool and budget contract. All 154 trials are retained. It is not pure visual accuracy or a population model ranking.','',
           '![Task success for seven configurations on 22 selected coin types](../assets/figures/research_leaderboard.png)','',
           table(models,data['trials']),'',
           'GPT routes use Sidereus; DeepSeek and StepFun use their respective official routes. Model names are provider-reported identifiers, not independent verification of underlying weights. The same custom Harbor agent exposes `shell`, `view_image` and `finish`. Public research is permitted; the saved file is scored by a separate network-disabled verifier.','',
           '[Full protocol](RESEARCH_PROTOCOL.md) · [All questions, sources and accepted names](TASK_CATALOG.md) · [Detailed examples](RESEARCH_EXAMPLES.md) · [Results JSON](../data/research_results.json) · [Tool-event metadata](../data/research_tool_events.json)','',
           '## Every outcome','',
           '![All 154 outcomes, separating correct names, unaccepted names, explicit unknown, missing files and invalid files](../assets/figures/research_outcomes.png)','',
           outcome_breakdown,'',
           'A budget or API stop can occur after the agent writes a correct file. The [diagnostic record](../data/research_diagnostics.json) documents one contradictory auxiliary completion flag.','',
           '| Task and source label | '+' | '.join('`'+m['model']+'`' for m in models)+' |',
           '|---|'+'---|'*len(models)]
    index={(x['provider'],x['model'],x['task_id']):x for x in data['trials']}
    for tid in sorted({x['task_id'] for x in data['trials']}):
        ann=annotations[tid];cells=[]
        for m in models:
            row=index[(m['provider'],m['model'],tid)];answer=row.get('answer')
            name=str(answer.get('coin_type','invalid answer')) if isinstance(answer,dict) else ('missing file' if category(row)=='missing_or_nonregular' else 'invalid answer')
            cells.append(f"**{int(row['score'])}** · "+name.replace('|','\\|').replace('\n',' '))
        lines.append(f"| {tid[-3:]} · [{ann['canonical_type']}]({ann['source_url']}) | "+' | '.join(cells)+' |')
    lines += ['', '## Execution diagnostics', '', '| Model | Stop status counts | Harbor exception trials |', '|---|---|---:|']
    for m in models:
        states=', '.join(f'`{k}`: {v}' for k,v in sorted(m['status_counts'].items()))
        lines.append(f"| `{m['model']}` | {states} | {m['exception_trials']} |")
    lines += ['',f"The observed peak of overlapping recorded HTTP dispatch intervals was {data['observed_peak_http_intervals']}. The configured trial launch target was 50, with two concurrent environment setup/verifier phases. These are different concurrency measures.",'',
              'Reported token totals come from returned provider usage and include context repeated across turns. An interrupted response may have unreported usage. Currency costs are unknown. Each trial permits 24 logical calls, 30 HTTP attempts, 4,096 requested output tokens per call, a post-response cumulative threshold of 60,000 tokens and 480 seconds.','',
              '## Interpretation and history','',
              'The collection is public, selected rather than randomly sampled, concentrated in one museum, and not independently adjudicated by numismatic experts. It has no held-out split or repeated-run variance estimate. Exact-name misses can include valid names missing from the frozen alias list. Identification does not establish authenticity.','',
              'The 23-entry catalogue retains coin-id-004 as unscored because its photograph/rubbing pairing is unverified; this exclusion predates the current dispatches. [Historical v0.3.0 scores](LEADERBOARD_v0.3.0.md) remain available with their evaluation notice. Multiple protocol factors changed between releases, so score differences do not measure the causal effect of a single repair.','']
    leaderboard.write_text('\n'.join(lines))
    figures(root,data,models)
    total_correct=sum(int(m['correct']) for m in models)
    valid=sum(m['valid_answer_files'] for m in models)
    missing=sum(category(x)=='missing_or_nonregular' for x in data['trials'])
    readme=f'''# Numi Terminal Bench

**Identifying ancient coins with terminal tools and public references.**

22 scored coin types · 24 original images · 7 configurations · Harbor 0.27.0 · v0.4.0

An ancient coin can be easy to describe and difficult to name. Worn inscriptions, unfamiliar scripts and similar coin legends make exact identification a useful test of how an agent inspects evidence and delivers a checkable answer.

Numi Terminal Bench supplies source-linked photographs in an isolated task environment. An agent can inspect and process the images, consult public references, and write a coin name to a JSON file. A separate verifier grades the saved answer against frozen accepted names.

The collection emphasizes Chinese coins before the Qing dynasty and Central Asian types. Its 23-entry catalogue retains every source and accepted name; 22 entries are scored, with one photograph/rubbing entry excluded before the current evaluation while its physical pairing is reviewed.

Across 154 trials, {total_correct} submitted names earned credit and {valid} trials delivered a valid answer file. {missing} trials had no regular answer file. These selected public development examples measure task success under the stated tool and budget contract; they do not estimate general model quality or authenticity expertise.

[Release article](docs/RELEASE_ARTICLE.md) · [Full results](docs/LEADERBOARD.md) · [Questions, sources and ground truth / 人工审核表](docs/TASK_CATALOG.md) · [Paper](paper/main.pdf)

## Results across seven configurations

![Task success for all seven configurations](assets/figures/research_leaderboard.png)

{table(models,data['trials'],compact=True)}

All models ran once on the same 22 tasks. GPT identifiers are reported by Sidereus; DeepSeek and StepFun use official routes. Provider-returned names do not independently verify the underlying weights. Unavailable routes are not assigned zero recognition scores.

![All 154 outcomes with correct, unaccepted, unknown, missing and invalid answers distinguished](assets/figures/research_outcomes.png)

[Per-trial answers and scores](data/research_results.json) and [tool-event metadata](data/research_tool_events.json) retain every outcome. A missing answer is distinct from a submitted incorrect name. Stop status, API failures, token use and valid-file counts accompany the [full table](docs/LEADERBOARD.md).

## Six examples to inspect

The [six detailed cases](docs/RESEARCH_EXAMPLES.md) include the exact task, source page and original-image links, all accepted answers, every model's submitted name, and recorded tool actions:

1. **大历元宝 / Dali yuanbao** — the regional Tang issue that motivated this pilot.
2. **建中通宝 / Jianzhong tongbao** — another regional Tang type with a different inscription.
3. **开元通宝 / Kaiyuan tongbao** — a familiar-type control.
4. **天赞通宝 / Tianzan tongbao** — identifying a particular inscription rather than a similar name.
5. **天德重宝 / Tiande zhongbao** — distinguishing 重宝 from 通宝.
6. **喀喇汗王朝迪拉姆 / Qarakhanid dirham** — a Central Asian polity-and-denomination target.

These cases illustrate coverage and outcomes; they are not a balanced sample of successes and failures. The complete catalogue and all 154 outcomes are available alongside them.

## What agents do

| Component | Research profile |
|---|---|
| Input | Local original image files and a shared identification instruction |
| Tools | `shell`, `view_image`, `finish`; public internet research allowed |
| Environment | curl, ImageMagick, Pillow, requests and Beautiful Soup preinstalled |
| Output | Model-written `/app/output/answer.json` with one `coin_type` string |
| Scoring | Exact accepted alias after surrounding whitespace trimming and Unicode NFC |
| Budget | 24 logical requests, 30 HTTP attempts, 4,096 output tokens per call, 480 seconds |
| Token stop | 60,000 reported cumulative tokens, checked after each response |
| Authenticity | No validated genuine/forged scoring set in this release |

Retries use the same payload and consume HTTP attempts and wall time, but not another logical turn. A final response may cross the cumulative-token threshold. Image bytes reach the model only after `view_image`; final chat text is not converted into an answer file. Public retrieval uses terminal commands; no provider-native `web_search` connector is supplied. This is a custom Harbor agent, not an official Terminal-Bench submission or a native Codex/Terminus2 score.

## Run the research profile

Use Python 3.12+, Docker and Harbor 0.27.0. Review source terms before retrieving third-party images. No model weights are required.

```sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install 'harbor==0.27.0'
python3 tools/fetch_assets.py --manifest data/active_image_manifest.json
python3 tools/build_tasks.py --spec data/terminal_task_specs.json --out runs/source_tasks --agent-timeout-sec 180
python3 tools/build_research_tasks.py --source runs/source_tasks --out runs/research_tasks
python3 tools/run_research.py --tasks-dir runs/research_tasks --model gpt-6.2-sol --protocol responses --provider sidereus --job-name numi-reproduction --dry-run
```

Set `NUMI_API_BASE` and `NUMI_API_KEY` securely in the host shell, then remove `--dry-run`. The launcher accepts exact compatible model identifiers and `responses` or `chat` routes. Credentials remain on the host. See the [complete protocol](docs/RESEARCH_PROTOCOL.md) for limits, image acquisition and reproduction details.

## Scope and reuse

The images and catalogue labels are public, with unknown prior model exposure. Most examples come from one museum. Labels await independent expert review, the accepted-name lists are finite, and each task has only one trial per model. Chinese inscriptions and Central Asian polity/type labels have different taxonomic depth. Identification does not certify authenticity, original mintage or market value.

The repository provides code, metadata, [audit details](docs/VALIDATION.md), a [source-linked catalogue](docs/TASK_CATALOG.md), [related work](docs/RELATED_WORK.md) and a [draft evidence rubric](docs/EVIDENCE_SCORING.md). The [historical six-request results](docs/LEADERBOARD_v0.3.0.md) remain available with their [evaluation notice](docs/KNOWN_ISSUES.md). Differences between versions combine several protocol changes and cannot isolate one cause.

Third-party coin photographs and source books are not redistributed. Retrieve images separately according to the [data-rights notes](docs/DATA_RIGHTS.md). No commercial image-use permission or general code/data license is granted by this release. The [manuscript status](paper/README.md) distinguishes a prepared PDF from a completed arXiv submission.
'''
    (root/'README.md').write_text(readme)
    print(json.dumps({'models':len(models),'trials':len(data['trials']),'figures':2,'leaderboard':str(leaderboard)}))


if __name__=='__main__':main()
