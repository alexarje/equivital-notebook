# What a chest sensor records: the Equivital vest

A Jupyter notebook that opens the five data streams of an Equivital EQ02 LifeMonitor (ECG, beat
intervals, respiration, acceleration and the device's own 15-second summary), shows what each looks
like, and puts them on one time line. It was made for the PhD course Human Measurements at the
University of Oslo, 3 December 2026.

A companion notebook on video as data, with the Musical Gestures Toolbox and markerless full-body tracking, is at <https://github.com/alexarje/mgt-video-notebook>.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/alexarje/equivital-notebook/blob/main/equivital.ipynb)

## Run it

- In the browser: press the Colab button above and run the cells from the top. Nothing to install;
  the notebook fetches the data from this repository.
- On your own laptop, with Python 3.10 or newer:

      git clone https://github.com/alexarje/equivital-notebook.git
      cd equivital-notebook
      python3 -m venv .venv
      .venv/bin/pip install -r requirements.txt        (Windows: .venv\Scripts\pip ...)
      .venv/bin/jupyter lab equivital.ipynb

## The data

`data/` is an excerpt of *Stillness 2025 (Deichman): a group standstill performance with wearable
physiology (Equivital)*, by Alexander Refsum Jensenius and others, fourMs Lab, University of Oslo,
<https://doi.org/10.5281/zenodo.21840411>, licensed CC BY 4.0. It holds eight minutes of every
stream from one performer (P01, the author of the record) around a walk between two standstill
stations, the 15-second device summaries and a 5-second quantity of motion for all sixteen vests,
and the record's metadata tables, unchanged. `tools/make_excerpt.py` cuts it from the full record;
setting `FULL_RECORD = True` in the notebook downloads the whole record (429 MB) instead.

## Files

- `equivital.ipynb`: the notebook. It is written by `tools/make_notebook.py`, which is the source to edit; regenerate the notebook after a change.
- `data/`: the excerpt, under CC BY 4.0, as above.
- `tools/`: the scripts that make the excerpt (`make_excerpt.py`) and the notebook (`make_notebook.py`).

## Licence

Code and text: MIT (`LICENSE`). Data: CC BY 4.0, from the record cited above; cite the record when
you use them.
