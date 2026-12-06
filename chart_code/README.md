# Chart code (A5)

Python 3 with numpy, pandas, scipy and matplotlib. Reads the A4 dashboard data file
(`dashboard_data.rds`, 28,001 ZCTAs) with `read_rds.py`, a minimal .rds reader, so R is not needed.

From this folder:

    python check_numbers.py . path/to/dashboard_data.rds          # reproduces -0.288, 441 cells, -0.042, slopes -0.478 / -0.499 / -0.008
    python make_charts.py   . path/to/dashboard_data.rds ../story/visualizations   # charts 1, 3, 4
    python make_diagram.py  ../story/visualizations                                # chart 2

The PDF is generated from the Markdown:

    pandoc story.md -f markdown-implicit_figures -o story.pdf --pdf-engine=xelatex -V geometry:margin=1in -V fontsize=11pt
