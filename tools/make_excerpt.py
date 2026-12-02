"""Cut the small excerpt this repository ships from the Stillness 2025 (Deichman) record.

The record is open on Zenodo (https://doi.org/10.5281/zenodo.21840411, CC BY 4.0). The notebook
runs on this excerpt, so that it starts in seconds in Colab; the full record is 429 MB.

    STILLNESS2025=/path/to/Stillness2025 .venv/bin/python tools/make_excerpt.py

What it writes to data/:
- P01/ (Alexander Refsum Jensenius, credited in the record) for eight minutes, 14:34:40 to
  14:42:40 UTC: the end of standstill SS2, the walk T3 and the start of SS3, every stream.
- summary/ and qom/: the 15 s device summary and the 5 s quantity of motion for all sixteen
  participants over the whole performance, which are small.
- metadata/: the tables that describe the record, copied unchanged.
"""
import os, shutil
from pathlib import Path

SRC = Path(os.environ.get("STILLNESS2025", Path.home() / "UiO Dropbox/alexanje@uio.no/writing/1-Still standing/v7-stillstanding-claude/deposit/to-Zenodo/Stillness2025"))
OUT = Path(__file__).resolve().parent.parent / "data"
START, END = "2025-10-09 14:34:40", "2025-10-09 14:42:40"
PERSON = "P01"
STREAMS = ["ecg", "accelerometer", "respiration", "rr", "summary"]
METADATA = ["performance_structure.tsv", "standstill_segments.tsv", "participant_sensor_map.tsv",
            "data_dictionary_ecg.tsv", "data_dictionary_accelerometer.tsv", "data_dictionary_respiration.tsv",
            "data_dictionary_rr.tsv", "data_dictionary_summary.tsv", "data_dictionary_qom.tsv",
            "codes_body_position.tsv", "codes_motion_state.tsv", "sensor_provenance.tsv"]


def cut(src, dst):
    """Copy the header and the rows whose time stamp lies in the window; rows are in time order."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    kept = 0
    with open(src, encoding="utf-8") as f, open(dst, "w", encoding="utf-8") as g:
        g.write(f.readline())
        for line in f:
            stamp = line[:19]                     # "2025-10-09 14:34:40"
            if stamp < START:
                continue
            if stamp >= END:
                break
            g.write(line); kept += 1
    return kept


for s in STREAMS:
    n = cut(SRC / "physiology_data" / PERSON / f"{s}.csv", OUT / PERSON / f"{s}.csv")
    print(f"{PERSON}/{s}.csv: {n} rows")
for p in sorted((SRC / "physiology_data").iterdir()):
    (OUT / "summary").mkdir(parents=True, exist_ok=True)
    shutil.copy(p / "summary.csv", OUT / "summary" / f"{p.name}.csv")
for p in sorted((SRC / "quantity_of_motion").iterdir()):
    (OUT / "qom").mkdir(parents=True, exist_ok=True)
    shutil.copy(p / "qom_5s.csv", OUT / "qom" / f"{p.name}.csv")
(OUT / "metadata").mkdir(parents=True, exist_ok=True)
for m in METADATA:
    shutil.copy(SRC / "metadata" / m, OUT / "metadata" / m)
print("written to", OUT)
