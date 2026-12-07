# Run with any Python 3.11+ that has pandas, numpy, scipy, statsmodels, matplotlib, requests.
PY ?= python3

.PHONY: fetch results figures all paper
fetch:            ## needs network; caches raw downloads in data/raw/
	$(PY) code/fetch_prices.py
	$(PY) code/fetch_perps.py
	$(PY) code/fetch_wayback.py
	$(PY) code/parse_wayback.py
	$(PY) code/fetch_sec.py
results:          ## offline: output/*.csv, output/results.md, figures/*.png
	$(PY) code/analysis.py
figures: results  ## offline: figures/portfolio/*.png, figures/blog/*.svg
	$(PY) code/make_portfolio_figures.py
	$(PY) code/blog_figures.py
all: results figures

paper:            ## writeup.md -> paper/writeup.tex -> paper/writeup.pdf (needs tectonic)
	$(PY) code/md2tex.py writeup.md paper/writeup.tex
	cd paper && tectonic writeup.tex
