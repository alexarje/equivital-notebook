"""Write mgt-video.ipynb, a short tour of the Musical Gestures Toolbox, from the cells below.

    .venv/bin/python tools/make_mgt_notebook.py
"""
from pathlib import Path
import nbformat as nbf

REPO = "alexarje/equivital-notebook"
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md(f"""
# Video as data: the Musical Gestures Toolbox in twenty minutes

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/{REPO}/blob/main/mgt-video.ipynb)

A camera is the measurement device most researchers already have. This notebook shows what an
ordinary video can tell you about how people move, with the
[Musical Gestures Toolbox for Python](https://github.com/fourMs/MGT-python) from the fourMs Lab at
the University of Oslo: pictures that summarise motion over time, numbers you can analyse, the body
as a skeleton, faces blurred for privacy, and sound beside motion. It uses two short example videos
that come with the toolbox (a dancer and a pianist), and you can try it on your own recording at the
end, whether it shows a conversation, a classroom, a therapy session, a game or a performance.

Run the cells from the top. In Colab, the first cell installs the toolbox; after it, restart the
session once (Runtime, Restart session) and continue from the second cell. Everything runs on
Google's computers when you use Colab, so read the note on your own material before you upload any.
""")

code("""
# Install the toolbox with its pose estimation (about a minute in Colab), then restart the session.
!pip install -q "musicalgestures[pose]"
""")

code("""
import os, shutil
import matplotlib.pyplot as plt
import pandas as pd
import musicalgestures as mg
print("Musical Gestures Toolbox", mg.__version__)

# Work on copies of the example videos, so that everything the toolbox writes lands beside this notebook.
for src in (mg.examples.dance, mg.examples.pianist):
    shutil.copy(src, os.path.basename(src))
dance = mg.MgVideo(os.path.basename(mg.examples.dance))
dance.info("summary")
""")

md("""
## Three ways to look at motion

Motion happens in space and in time, and a picture or a plot can show one, the other, or both:

- spatial: where in the picture something happened, summed over time;
- temporal: how much or how fast it happened, from moment to moment;
- spatiotemporal: where and when together.

The sections below show each, first from the video's pixels and then from a skeleton of the body.

## 1. Spatial: where

The average image lays all frames on top of each other: where the body spent its time, and, in the
blurred parts, where it moved.
""")

code("""
dance.average().show()
""")

md("""
## 2. Temporal: when, and how much

Frame differences also give numbers. Quantity of motion is the share of the picture that changed
from one frame to the next, and the centroid of motion is the middle of where it changed. They are
measured in the picture, in pixels, not in the room: a person moving towards the camera, or a camera
that shakes, changes them too.
""")

code("""
dance.motiondata()
motion = pd.read_csv(os.path.splitext(dance.filename)[0] + "_motion.csv")
motion["Time"] = motion["Time"] / 1000   # the file gives milliseconds
print(motion.head())

fig, ax = plt.subplots(2, 1, figsize=(10, 4), sharex=True)
ax[0].plot(motion["Time"], motion["Qom"], lw=0.8)
ax[0].set_ylabel("quantity of motion (relative)")
ax[1].plot(motion["Time"], motion["ComY"], lw=0.8, color="C1")
ax[1].set_ylabel("centroid, vertical")
ax[1].set_xlabel("time (s)")
plt.tight_layout(); plt.show()
""")

md("""
The file `dancer_motion.csv` beside this notebook holds these columns for every frame; it opens in a
spreadsheet. Try `dance.motiondata(threshold=0.2)` and see how much of the quantity of motion was
noise from the camera.

## 3. Spatiotemporal: where and when

A motiongram keeps only what changed from one frame to the next, squeezes each frame into a single
row or column, and lines them up in time. In the vertical motiongram, time runs left to right and
height in the picture runs up and down, so you see when the arms go up and down. A videogram does the
same with the picture itself instead of its changes. A motiongram of an hour-long session fits on one
page, which makes it a quick way to find the moments worth watching.
""")

code("""
dance.motiongrams()[1].show()   # vertical motion over time
dance.videograms()[1].show()    # the picture itself over time
""")

md("""
A time-coloured composite turns it round: the picture keeps its two dimensions, and time becomes
colour. Every place that moved is painted in the colour of the moment it moved most, from dark at the
start to bright at the end.
""")

code("""
dance.time_composite().show()
""")

md("""
## 4. Full-body tracking without markers

Motion capture in a lab puts reflective markers on the body and tracks them with infrared cameras,
in three dimensions, to a fraction of a millimetre, hundreds of times a second. That is not possible
in most places research happens. Markerless pose estimation now works well enough on an ordinary
video to do many of the same analyses: where the joints are, how fast they move, how far apart they
are, and when a movement starts and stops.

Pose estimation finds the body's joints in every frame, without markers, with a model trained on
photographs of people (MediaPipe, 33 points from the nose to the toes). It gives the joints' positions
in the picture, from 0 to 1 across its width and height, not in the room, and only for what the
camera sees: a hand behind the back, a profile, or two people overlapping are where it fails. It
takes about a minute for this video. The same three views apply to the skeleton.
""")

code("""
dance.pose(device="cpu", save_video=False, save_average_pose=True, save_trajectories=True)
pose = pd.read_csv(os.path.splitext(dance.filename)[0] + "_pose.csv")
pose["Time"] = pose["Time"] / 1000   # milliseconds to seconds
joints = pose.columns[1:]
pose[joints] = pose[joints].replace(0, float("nan"))   # 0 means the joint was not found
print(pose.shape[0], "frames,", (pose.shape[1] - 1) // 2, "joints")
""")

md("""
Spatial: the average pose, where each joint was on average.
""")

code("""
dance.pose_average_image.show()
""")

md("""
Temporal: the height of both wrists and the nose over time. The picture's y axis points down, so the
plot is turned the right way up.
""")

code("""
fig, ax = plt.subplots(figsize=(10, 3))
for joint in ["Left Wrist", "Right Wrist", "Nose"]:
    ax.plot(pose["Time"], pose[f"{joint} Y"], lw=0.8, label=joint)
ax.invert_yaxis(); ax.set_xlabel("time (s)"); ax.set_ylabel("height in the picture")
ax.legend(loc="upper right"); plt.tight_layout(); plt.show()
""")

md("""
Spatiotemporal: the trajectories, the path of every joint drawn over the whole recording.
""")

code("""
dance.pose_trajectories_image.show()
""")

md("""
The same kinds of measure as in marker-based motion capture: the speed of each wrist, and the distance
between the two hands, both smoothed over a quarter of a second. The units are picture widths and
heights, not metres; with a known distance in the picture, such as the person's height, they can be
scaled to the room, but only for motion across the picture, not towards the camera.
""")

code("""
import numpy as np
fps = dance.fps
smooth = lambda x: x.rolling(int(fps / 4), center=True, min_periods=1).mean()
fig, ax = plt.subplots(2, 1, figsize=(10, 4.5), sharex=True)
for side in ["Left", "Right"]:
    x, y = smooth(pose[f"{side} Wrist X"]), smooth(pose[f"{side} Wrist Y"])
    speed = np.hypot(x.diff(), y.diff()) * fps
    ax[0].plot(pose["Time"], speed, lw=0.8, label=f"{side} wrist")
ax[0].set_ylabel("speed (picture units/s)"); ax[0].legend(loc="upper right")
dist = np.hypot(smooth(pose["Left Wrist X"]) - smooth(pose["Right Wrist X"]),
                smooth(pose["Left Wrist Y"]) - smooth(pose["Right Wrist Y"]))
ax[1].plot(pose["Time"], dist, lw=0.8, color="C2")
ax[1].set_ylabel("distance between hands"); ax[1].set_xlabel("time (s)")
plt.tight_layout(); plt.show()
""")

md("""
Compared with marker-based motion capture, the main limits are depth (one camera gives two
dimensions), accuracy (a joint's position can jump by a few per cent of the picture from one frame
to the next, which the smoothing hides), and occlusion. For posture, timing, quantity of motion and
comparisons between conditions recorded the same way, it is often enough; for small motion, such as
standing still, or exact distances, the lab is still needed.

The keypoints are in `dancer_pose.csv` beside the notebook, one row per frame and two columns per
joint, ready for your own analysis: distances between hands, speed of a joint, the posture at a
given moment.
""")

md("""
## 5. Privacy: blurring faces

Video of people is personal data, and a face makes a person identifiable. The toolbox can blur faces
automatically before a video is shared or analysed further. Check the result: a face turned away or
partly hidden may be missed.
""")

code("""
blurred = dance.blur_faces()
blurred.show()
""")

md("""
## 6. Sound beside motion

When a video has sound, the toolbox reads both. Here a pianist: the spectrogram of the sound, and
the motiongram of the same seconds, so you can see whether the hands' motion follows the music.
""")

code("""
pianist = mg.MgVideo(os.path.basename(mg.examples.pianist))
pianist.audio.spectrogram().show()
pianist.motiongrams()[1].show()
""")

md("""
## 7. Your own material

Upload a short video (under a minute is plenty) and run the same steps on it. Before you do:

- Only your own recording, or one where everyone in it has agreed to be recorded and analysed this way.
- In Colab, the video goes to Google's servers. For anything sensitive, install the toolbox on your
  own laptop instead (`pip install musicalgestures`, with Python 3.10 or newer) and run the notebook
  there.
- A camera on a tripod, the whole body in the picture, even light and a plain background give the
  cleanest results.
""")

code("""
# Optional: upload your own video in Colab, then rerun sections 1 to 4 with `video` instead of `dance`.
try:
    from google.colab import files
    name = next(iter(files.upload()))
    video = mg.MgVideo(name)
    video.motiongrams()[1].show()
except ImportError:
    print("Not in Colab: set video = mg.MgVideo('your-file.mp4') instead.")
""")

md("""
## What it cannot tell you

Everything here is measured in the picture. It says that something moved, where and when, not why,
and not what the movement meant to the person. Distances and speeds in the room need a calibrated
camera, or motion capture. The pictures and numbers are a way to find, compare and show moments; the
interpretation is yours.

Further: the toolbox's documentation (<https://mgt-python.readthedocs.io/>) and its full tutorial
notebook in the [repository](https://github.com/fourMs/MGT-python); the
[Video visualiser](https://fourms.github.io/sensingsoundandmusic/apps/video-visualiser/), which
does the first two sections live in the browser with your camera; and the chapter on the body in the
open textbook [Sensing Sound and Music](https://fourms.github.io/sensingsoundandmusic/the-body/).
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                               "colab": {"provenance": []}})
Path(__file__).resolve().parent.parent.joinpath("mgt-video.ipynb").write_text(nbf.writes(nb), encoding="utf-8")
print(len(cells), "cells written")
