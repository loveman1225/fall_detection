# Elsevier BSPC submission source package notes

This directory contains the first formal Elsevier Biomedical Signal Processing and Control submission version.

The generic `article` manuscript in `docs/paper_latex/` is retained as the master draft. This directory is the BSPC-specific `elsarticle` version.

## Included source files

- `main.tex`: Elsevier `elsarticle` manuscript source.
- `references.bib`: BibTeX references.
- `elsarticle.cls`: Elsevier article class.
- `elsarticle-num.bst`: Elsevier numbered bibliography style.
- `complete_test_main.tex`, `high_missing_robustness.tex`, `baseline_comparison.tex`, `class_tradeoff.tex`: LaTeX table fragments.
- `macro_f1_missingness_curve.pdf`, `class_tradeoff_bar.pdf`: Figure files.

## Intentional placeholders

Author metadata is intentionally left as placeholder text for now:

- author names
- affiliations
- corresponding author email
- funding statement
- conflict of interest statement
- data availability statement
- author contribution statement

These should be completed before formal submission in Elsevier Editorial Manager.

## Build command

```powershell
C:\Users\16846\.codex\plugins\cache\openai-bundled\latex-tectonic\0.1.1\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex
```

The latest verified output PDF is:

```text
runs/paper_build_elsevier_bspc/main.pdf
```
