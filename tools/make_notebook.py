"""Write equivital.ipynb from the cells below, so that the notebook has one readable source.

    .venv/bin/python tools/make_notebook.py
"""
from pathlib import Path
import nbformat as nbf

REPO = "alexarje/equivital-notebook"
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md(f"""
# What a chest sensor records: the Equivital vest

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/{REPO}/blob/main/equivital.ipynb)

One small device on the chest records the heart, the breath and the motion of the body at once. This
notebook opens each of its five data streams, shows what they look like, and then puts them on one
time line, so that you can see how they relate and what each can and cannot tell you.

The data come from *Stillness 2025*, a public performance at Deichman Bjørvika, Oslo's main library,
on 9 October 2025. Twenty-seven performers alternated standing still and walking together for two
hours, and sixteen of them wore an Equivital EQ02 LifeMonitor vest. The full record is open on Zenodo
under CC BY 4.0:

> Jensenius, A. R., et al. (2026). *Stillness 2025 (Deichman): a group standstill performance with
> wearable physiology (Equivital)*. fourMs Lab, University of Oslo. https://doi.org/10.5281/zenodo.21840411

This repository holds a small excerpt: eight minutes from one performer (P01, who is the author of the
record) around a walk between two standstill stations, plus the device's own 15-second summaries and
a quantity of motion for all sixteen. Run the cells from the top. Nothing needs installing: Colab and
any Python with numpy, pandas, scipy and matplotlib will do.
""")

code("""
# THINGS TO CHANGE
PERSON = "P01"            # the excerpt has P01 only; other people need FULL_RECORD = True
FULL_RECORD = False       # True downloads the whole record from Zenodo (429 MB) on the first run
ZOOM_SECONDS = 10         # how much ECG to show close up
""")

code(f"""
# Where the data are: in this repository's data/ folder. In Colab, which opens the notebook
# without the rest of the repository, the files are fetched from GitHub the first time.
import io, os, urllib.request, zipfile
from pathlib import Path

DATA = Path("data")
RAW = "https://raw.githubusercontent.com/{REPO}/main/data/"
FILES = ([f"P01/{{s}}.csv" for s in ["ecg", "accelerometer", "respiration", "rr", "summary"]]
         + [f"summary/P{{i:02d}}.csv" for i in range(1, 17)] + [f"qom/P{{i:02d}}.csv" for i in range(1, 17)]
         + [f"metadata/{{m}}" for m in ["performance_structure.tsv", "standstill_segments.tsv",
            "data_dictionary_summary.tsv", "data_dictionary_accelerometer.tsv",
            "data_dictionary_respiration.tsv", "data_dictionary_ecg.tsv", "data_dictionary_rr.tsv",
            "sensor_provenance.tsv"]])
for f in FILES:
    if not (DATA / f).exists():
        (DATA / f).parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(RAW + f, DATA / f)

if FULL_RECORD:   # the whole record, then this person's five streams from it
    url = "https://zenodo.org/records/21964815/files/Stillness2025.zip?download=1"
    zpath = Path("Stillness2025.zip")
    if not zpath.exists():
        print("Downloading 429 MB from Zenodo ...")
        urllib.request.urlretrieve(url, zpath)
    with zipfile.ZipFile(zpath) as z:
        for s in ["ecg", "accelerometer", "respiration", "rr", "summary"]:
            name = next(n for n in z.namelist() if n.endswith(f"physiology_data/{{PERSON}}/{{s}}.csv"))
            (DATA / PERSON).mkdir(parents=True, exist_ok=True)
            (DATA / PERSON / f"{{s}}.csv").write_bytes(z.read(name))
print("data ready in", DATA.resolve())
""")

md("""
## The five streams

The vest writes five files, each with its own sampling rate. That is normal for wearable devices, and
it is the first thing to notice: before anything can be compared, the streams have to be put on one
time line. Here the device did that for us, since all five carry time stamps from the same clock.
""")

code("""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy import signal

def read(name):
    \"\"\"Read one stream, tidy the column names, and index it by time.\"\"\"
    d = pd.read_csv(DATA / PERSON / f"{name}.csv", skipinitialspace=True)
    d["DateTime"] = pd.to_datetime(d["DateTime"], format="ISO8601")
    return d.set_index("DateTime")

ecg, acc, resp, rr, summ = (read(n) for n in ["ecg", "accelerometer", "respiration", "rr", "summary"])
for name, d in [("ecg", ecg), ("accelerometer", acc), ("respiration", resp), ("rr", rr), ("summary", summ)]:
    step = d.index.to_series().diff().dt.total_seconds().median()
    print(f"{name:14s} {len(d):7d} rows  columns: {', '.join(d.columns)[:70]:70s}  one row every {step:.4g} s")

# the performance: when people stood still and when they walked
seg = pd.read_csv(DATA / "metadata/standstill_segments.tsv", sep="\\t", comment="#")
seg["start"] = pd.to_datetime(seg["start_utc"]); seg["end"] = pd.to_datetime(seg["end_utc"])
t0, t1 = ecg.index[0], ecg.index[-1]
here = seg[(seg.end > t0) & (seg.start < t1)]
print(here[["kind", "label", "start_utc", "end_utc"]].to_string(index=False))

def shade(ax):
    \"\"\"Grey for walking, white for standing still, as in the performance score.\"\"\"
    for _, s in here[here.kind == "walking"].iterrows():
        ax.axvspan(max(s.start, t0), min(s.end, t1), color="0.88", zorder=0)
""")

md("""
## 1. The heart: ECG

The electrocardiogram is the electrical activity of the heart, measured between electrodes in the
belt, 256 times a second, on two leads. Each beat is a sharp spike, the R peak. The units are the
device's own, so the shape matters and the numbers on the axis do not.
""")

code("""
z = ecg.loc[t0 : t0 + pd.Timedelta(seconds=ZOOM_SECONDS)]
fig, ax = plt.subplots(figsize=(11, 3))
ax.plot(z.index, z["Lead 1"], lw=0.8, label="Lead 1")
ax.plot(z.index, z["Lead 2"], lw=0.8, label="Lead 2", alpha=0.7)
ax.set_title(f"{ZOOM_SECONDS} s of ECG while standing still"); ax.legend(loc="upper right")
plt.show()
""")

md("""
The interval between two R peaks is one heartbeat. The device detects the peaks itself and writes the
intervals to `rr.csv`. We can find them ourselves too, and compare: a measurement you can reproduce
is one you can trust a little more.
""")

code("""
fs = 256
x = ecg["Lead 1"].to_numpy()
x = signal.filtfilt(*signal.butter(3, [5, 30], btype="band", fs=fs), x)    # keep the QRS shape
peaks, _ = signal.find_peaks(x, distance=int(0.33 * fs), prominence=np.percentile(x, 99) * 0.4)
ours = np.diff(peaks) / fs * 1000                                             # ms between beats
theirs = rr["Interbeat Interval (MS)"].to_numpy()
print(f"beats we found: {len(peaks)}; beats in rr.csv: {len(theirs)}")
print(f"median interval, ours: {np.median(ours):.0f} ms; the device's: {np.median(theirs):.0f} ms")
""")

md("""
## 2. Heart rate, beat by beat

Heart rate is 60 000 divided by the interval in milliseconds. Drawn beat by beat it is never flat:
it moves up and down with every breath even when the body is still. The grey band is the walk
between the two standstill stations. You might expect the walk to raise the heart rate. Look at the
numbers below the figure before you decide: a slow walk in a group is not exercise.
""")

code("""
hr = 60000 / rr["Interbeat Interval (MS)"]
fig, ax = plt.subplots(figsize=(11, 3))
shade(ax)
ax.plot(hr.index, hr, lw=0.8, label="beat by beat, from rr.csv")
ax.plot(summ.index, summ["HR(BPM)"], "o-", label="the device's 15 s summary")
ax.set_ylabel("beats per minute"); ax.legend(loc="upper left"); ax.set_title("Heart rate")
plt.show()
for kind in ["standstill", "walking"]:
    m = np.concatenate([hr[(hr.index >= s.start) & (hr.index < s.end)].to_numpy() for _, s in here[here.kind == kind].iterrows()])
    print(f"{kind:10s} median {np.median(m):.0f} beats per minute")
""")

md("""
## 3. The breath

The belt stretches when the chest expands, and the vest records that stretch 25.6 times a second as
a number between 0 and 1023. One breath is one wave. Walking adds the steps on top, which is the most
common problem with this signal: the motion of the body leaks into the breathing channel.
""")

code("""
fr = 25.6
b = resp["Breathing"].to_numpy(dtype=float)
bf = signal.filtfilt(*signal.butter(2, [0.1, 0.7], btype="band", fs=fr), b)   # breaths are 0.1 to 0.7 Hz
pk, _ = signal.find_peaks(bf, distance=int(1.5 * fr), prominence=np.std(bf) * 0.5)
fig, ax = plt.subplots(figsize=(11, 3))
shade(ax)
ax.plot(resp.index, b - b.mean(), lw=0.5, color="0.6", label="as recorded")
ax.plot(resp.index, bf, lw=1, label="breathing band, 0.1 to 0.7 Hz")
ax.plot(resp.index[pk], bf[pk], "v", ms=4, label="one breath")
ax.legend(loc="upper left"); ax.set_title("Respiration"); plt.show()
times = resp.index[pk]
for kind in ["standstill", "walking"]:
    n = sum(((times >= s.start) & (times < s.end)).sum() for _, s in here[here.kind == kind].iterrows())
    mins = sum((min(s.end, t1) - max(s.start, t0)).total_seconds() for _, s in here[here.kind == kind].iterrows()) / 60
    print(f"{kind:10s} {n / mins:.1f} breaths per minute")
""")

md("""
## 4. Motion: the accelerometer

Three axes, 256 times a second, in the device's raw counts. Standing still, gravity is almost all
there is, so one axis sits near a constant and the others near zero. Walking adds a burst at every
step. The magnitude of the change, with gravity removed, is a simple measure of how much the body
moved.
""")

code("""
axes = ["Vert Accelerometer", "Lat Accelerometer", "Long Accelerometer"]
fig, ax = plt.subplots(2, 1, figsize=(11, 5), sharex=True)
shade(ax[0]); shade(ax[1])
for a in axes:
    ax[0].plot(acc.index[::8], acc[a].to_numpy()[::8], lw=0.5, label=a.split()[0])
ax[0].legend(loc="upper left"); ax[0].set_title("Three axes (every 8th sample)")
hp = signal.filtfilt(*signal.butter(2, 0.5, btype="high", fs=256), acc[axes].to_numpy(dtype=float), axis=0)
mag = pd.Series(np.linalg.norm(hp, axis=1), index=acc.index).resample("1s").mean()
ax[1].plot(mag.index, mag, lw=1); ax[1].set_title("Motion: magnitude above 0.5 Hz, 1 s means")
plt.show()
""")

md("""
## 5. What the device concludes: the 15-second summary

The vest also writes its own conclusions every 15 seconds: heart rate, how confident it is in that
rate, whether the belt or a lead came loose, a class of motion, the position of the body, the battery
and the skin temperature. These are convenient, and they are the manufacturer's algorithms, which we
cannot inspect. Compare the motion class with the score: does the device agree with what the people
were doing?
""")

code("""
show = summ[["HR(BPM)", "HRC(%)", "BELT OFF", "LEAD OFF", "MOTION", "BODY POSITION", "TEMPERATURE"]].copy()
show["score"] = ["walking" if any((t >= s.start) & (t < s.end) for _, s in here[here.kind == "walking"].iterrows()) else "standstill" for t in show.index]
print(show.to_string())
print(pd.crosstab(show["score"], show["MOTION"]))
""")

md("""
## 6. One time line

Now all of it together, on one time line. The motion shows without doubt when the walk started and
ended. Look at what the heart and the breath did at those moments, and how long each took to settle
afterwards. Each stream answers a different question, and none of them answers why.
""")

code("""
fig, ax = plt.subplots(4, 1, figsize=(11, 9), sharex=True)
for a in ax: shade(a)
ax[0].plot(hr.index, hr, lw=0.8); ax[0].set_ylabel("heart rate\\nbpm")
ax[1].plot(resp.index, bf, lw=0.6); ax[1].set_ylabel("breathing")
ax[2].plot(mag.index, mag, lw=1); ax[2].set_ylabel("motion")
ax[3].plot(summ.index, summ["TEMPERATURE"], "o-"); ax[3].set_ylabel("skin\\ntemperature °C")
ax[0].set_title(f"{PERSON}, {t0:%H:%M}-{t1:%H:%M} UTC: standing still, walking (grey), standing still")
plt.show()
""")

md("""
## 7. The heart follows the breath

Look closely at a minute of standing still. Heart rate rises a little with each breath in and falls
with each breath out. This is respiratory sinus arrhythmia, a sign of a healthy, relaxed heart, and a
reason why a heart-rate number is never just one number.
""")

code("""
s = here[here.kind == "standstill"].iloc[0]
a, b2 = max(s.start, t0), max(s.start, t0) + pd.Timedelta(seconds=60)
fig, ax1 = plt.subplots(figsize=(11, 3))
h = hr.loc[a:b2]; ax1.plot(h.index, h, "o-", ms=3, color="C3"); ax1.set_ylabel("heart rate, bpm", color="C3")
ax2 = ax1.twinx(); r = pd.Series(bf, index=resp.index).loc[a:b2]; ax2.plot(r.index, r, color="C0"); ax2.set_ylabel("breathing", color="C0")
ax1.set_title("One minute of standing still"); plt.show()
""")

md("""
## 8. Sixteen people at once

The device summaries are small, so the excerpt has them for all sixteen vests over the whole
performance, with a quantity of motion in 5-second bins derived from each accelerometer. Grey bands
are the walks. Each thin line is one person; the thick line is the group.
""")

code("""
segs = seg.copy()
hrs = {p: pd.read_csv(DATA / f"summary/P{p:02d}.csv", parse_dates=["DateTime"]).set_index("DateTime") for p in range(1, 17)}
qoms = {p: pd.read_csv(DATA / f"qom/P{p:02d}.csv", parse_dates=["DateTime"]).set_index("DateTime") for p in range(1, 17)}
fig, ax = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
for a in ax:
    for _, w in segs[segs.kind == "walking"].iterrows(): a.axvspan(w.start, w.end, color="0.88", zorder=0)
ok = lambda d: d[(d["BELT OFF"] == 0) & (d["LEAD OFF"] == 0) & (d["HRC(%)"] >= 50)]
for d in hrs.values(): ax[0].plot(ok(d).index, ok(d)["HR(BPM)"], lw=0.5, alpha=0.5)
ax[0].plot(pd.concat([ok(d)["HR(BPM)"].resample("1min").mean() for d in hrs.values()], axis=1, sort=True).mean(axis=1), "k", lw=1.5)   # the vests write a few seconds apart, so average per minute first
ax[0].set_ylabel("heart rate, bpm")
q = pd.concat([d.loc[d.edge == "ok", "qom_mm_s"] for d in qoms.values()], axis=1, sort=True)
for c in q: ax[1].plot(q.index, q[c], lw=0.4, alpha=0.4)
ax[1].plot(q.index, q.mean(axis=1), "k", lw=1.2); ax[1].set_yscale("log"); ax[1].set_ylabel("quantity of motion, mm/s")
plt.show()
""")

md("""
## 9. Skin temperature

The vest also measures the temperature where the belt touches the skin, in steps of 0.1 °C, once
every 15 seconds in the summary. Skin temperature changes slowly and depends on clothing, the room
and how tight the belt sits, so it says more about the setting than about the moment. Here it is for
all sixteen vests over the whole performance, with the walks in grey.
""")

code("""
fig, ax = plt.subplots(figsize=(11, 3.5))
for _, w in segs[segs.kind == "walking"].iterrows():
    ax.axvspan(w.start, w.end, color="0.88", zorder=0)
temps = {p: ok(d)["TEMPERATURE"] for p, d in hrs.items()}
for t in temps.values():
    ax.plot(t.index, t, lw=0.5, alpha=0.6)
group = pd.concat([t.resample("1min").mean() for t in temps.values()], axis=1, sort=True).median(axis=1)
ax.plot(group.index, group, "k", lw=1.5, label="median of the sixteen")
ax.set_ylabel("skin temperature (°C)"); ax.legend(loc="lower right")
plt.tight_layout(); plt.show()
for p, t in temps.items():
    print(f"P{p:02d}: {t.iloc[0]:.1f} °C at the start, {t.iloc[-1]:.1f} °C at the end")
""")

md("""
Does the skin warm while people stand still? A rise within a standstill could be the body, or the
belt settling, or the room. The way to tell is a control from the same recording: compare the change
within standstills with the change within walks. Try it below, with the segments from the score.
""")

code("""
def change(kind):
    out = []
    for _, sgm in segs[segs.kind == kind].iterrows():
        for t in temps.values():
            part = t[(t.index >= sgm.start) & (t.index < sgm.end)]
            if len(part) >= 4:
                out.append(part.iloc[-1] - part.iloc[0])
    return pd.Series(out)
for kind in ["standstill", "walking"]:
    c = change(kind)
    print(f"{kind:10s} mean change {c.mean():+.3f} °C (median {c.median():+.1f}) over {len(c)} person-segments")
print("The sensor reports 0.1 °C steps, so most segments change by 0 or 0.1; the mean shows the drift.")
""")

md("""
## 10. Data, metadata, paradata

The record carries more than signals. Metadata describe them: the device, the sampling rates, the
units, the columns. Paradata describe how the recording happened: the score, the stations, which
quality flags to trust, and what was removed and why. Without them the numbers above could not be
read. Here are the descriptions that came with the data.
""")

code("""
prov = pd.read_csv(DATA / "metadata/sensor_provenance.tsv", sep="\\t", comment="#")
print(prov.to_string(index=False, max_colwidth=110))
print()
print(pd.read_csv(DATA / "metadata/data_dictionary_summary.tsv", sep="\\t", comment="#").to_string(index=False))
""")

md("""
## Try it yourself

- Change `ZOOM_SECONDS` and look for a beat the device or our detector missed.
- Change the breathing band in section 3 (0.1 to 0.7 Hz). What happens to the walk when the band is
  wider? What does that say about any breathing number measured while people move?
- In section 5, how often does the device's motion class agree with the score? Which would you trust?
- Set `FULL_RECORD = True` and `PERSON = "P04"`, one of the people who led the transitions, and run
  everything again. Does a leader's heart do anything the others' do not?
- In section 9, is the change in skin temperature during standstills larger than during walks? What else
  could explain a rise, besides the body?
- What would you need to know about these people, and about the day, before you could claim anything
  about stillness from these data? Which of it is in the record, and which could never be?
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                               "colab": {"provenance": []}})
Path(__file__).resolve().parent.parent.joinpath("equivital.ipynb").write_text(nbf.writes(nb), encoding="utf-8")
print(len(cells), "cells written")
