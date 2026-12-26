# Chapter 4. Methods

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong3.md` §3.2–3.8. Sources: `docs/TECHNICAL.md` §2, 4, 7–12, 14.6; `docs/THUAT_TOAN.md`; code in `edge/`, `ground/`, `sim/`, `tools/`. Parameters are the defaults in `configs/edge.yaml` and the configuration files named in `docs/results/`. Section 4.4 is new: it describes how each technique tried for small people works, so that Chapter 7 only reports results.

This chapter describes the methods: camera geometry and geolocation (4.1), detection (4.2), size-aware detection (4.3), the further techniques tried for small people (4.4), the processing rate (4.5), ground-plane confirmation (4.6), alert delivery (4.7) and the simulators (4.8). One idea runs through it: **the flight data the UAV already has (altitude, GPS, heading) replaces fixed assumptions**.

## 4.1 Camera Geometry and Geolocation

A pinhole camera **looking straight down** at altitude h is assumed. The focal length in pixels is `f = (W / 2) / tan(HFOV / 2)` for image width W; for an 82° diagonal camera and 3840 × 2160 video, f is about 2,534 px, and a person about 0.5 m wide covers `px_person = 0.5 · f / h` pixels (Table 1.1). For an image point (u, v) with image centre (c_x, c_y) and heading ψ of the image top:

```
forward = −(v − c_y) · h / f          right = (u − c_x) · h / f
north   = forward · cos ψ − right · sin ψ
east    = forward · sin ψ + right · cos ψ
latitude  = UAV latitude  + north / R · 180/π
longitude = UAV longitude + east / (R · cos(UAV latitude)) · 180/π        (R = 6,378,137 m)
```

![**Figure 4.1.** Camera geometry. (a) Side view: the ground sampling distance is h / f and a 0.5 m wide person covers 0.5 · f / h pixels. (b) Top view: the pixel offset from the image centre becomes metres forward and to the right, rotated by the heading ψ into north and east.](figures/fig4_1_camera_geometry.png){width=70%}

The point taken from a box is the centre of its bottom edge; telemetry is interpolated to each frame's time. Each alert carries a 1σ position error, the root sum of squares of four sources (Table 4.1).

**Table 4.1.** Sources of geolocation error. d is the ground distance from the point below the UAV to the person.

| Source | Position error | Default |
|---------------------------------------------|-----------------------------------------|--------------|
| UAV GPS, σ_GPS | σ_GPS | 3 m |
| Altitude, δh | d · δh / h | 2 m |
| Heading, δψ (radians) | d · δψ | 2° |
| Camera tilt, δθ | h · (1 + d²/h²) · δθ | 1° |

A 1σ circle on the ground contains only about 39% of cases, so the ground station draws a **95% search area** of radius `r_95 = √(−2 ln 0.05) · σ ≈ 2.448 σ`. Optionally, σ_GPS is taken from the receiver's own accuracy estimate and a fixed compass bias is estimated from the GPS course when flying straight.

## 4.2 Person Detection: Fine-Tuning and Tiling

**Model and fine-tuning.** The model is YOLO26s [Ultralytics 8.4.174; @ultralytics2026yolo26], fine-tuned from COCO [@lin2014coco] weights with a single person class at 1280 px on VisDrone [@zhu2022visdrone] (very small people seen from above) and AFO [@gasienica2021afo] (people in water). This is the **main model** (E2c); the unmodified COCO model is the **base model** (E1). Training uses the library defaults with vertical flips added, 55 epochs to fit one Kaggle session, and weights selected on VisDrone val plus AFO val.

**Batched tiling.** Reducing a 3840 px frame to 640 px divides it by 6. Tiling keeps native resolution: the frame is cut into 640 × 640 tiles overlapping by 20%, so a 4K frame has 32 tiles. Unlike SAHI [@akyon2022sahi], the thesis's tiler **runs all tiles of a frame in one batch**, which suits the GPU and TensorRT. Boxes are mapped back to the frame and merged greedily by **intersection over the smaller box** (IoS > 0.5), so a half box at a tile edge is recognised inside the full box. The pipeline keeps boxes with confidence ≥ 0.1; the extra false alarms are filtered by confirmation (Section 4.6).

## 4.3 Size-Aware Detection

A detector works well only within a range of person sizes at its input, and that range differs between models: the fine-tuned main model is strong for small people and weak for large ones, the base model the opposite (Section 7.1.3). The thesis therefore treats the **size of a person at the network input** as the quantity to control: it measures each model's range on labelled data other than the flood set, estimates the person size in each frame from altitude, brings people into the range, and derives a flight band from it.

### 4.3.1 Altitude-Based Frame Downscaling

When the UAV flies low, people grow into the range where the main model is weak, and tiling at native resolution makes them larger still. Before tiling, the frame is downscaled so that people reach a target size p*:

```
px_expected = 0.5 · f / h
s = max(1, px_expected / p*)
downscale the frame by s → tile → detect → multiply box coordinates by s
```

Frames are never upscaled, and geolocation never sees the downscaling. The target p* = 10 px was chosen on SeaDronesSee. The number of tiles falls with the square of s: at 30 m, s = 4.2 and a 4K frame needs 2 tiles instead of 32 (Figure 4.2). Resizing by altitude has prior work [@messmer2022adaptive; @ahmed2025altitude] and is not claimed as new; the thesis recomputes the scale per frame from telemetry, measures it by person size with a paired bootstrap over videos and measures its speed on the whole pipeline.

![**Figure 4.2.** Batched tiling and altitude-based downscaling. (a) A 3840 × 2160 frame is cut into 32 tiles of 640 × 640 px with 20% overlap, run in one batch. (b) At 30 m a person is expected at about 42 px; with p* = 10 px the frame is downscaled by s = 4.2 to about 914 × 514 px, which needs 2 tiles.](figures/fig4_2_tiling_downscaling.png){width=80%}

### 4.3.2 Combining Two Models by Person Size

When altitude is unknown, as in the flood videos, people cannot be resized before detection. The two models are then combined after detection, using the size of each box at the network input:

```
px_in(box) = short side of box · 1280 / long side of frame
keep boxes of the main model with px_in < T and boxes of the base model with px_in ≥ T
remove duplicates between the two models (IoU > 0.5), keeping the more confident box
```

T = 0 reproduces the base model and a very large T the main model, which the tests check. T is chosen on SeaDronesSee by a fixed procedure, then applied to other sets. The combination needs no retraining but costs a second inference per frame, so it belongs on the ground station.

### 4.3.3 Flight Band over Obstacles

A person of width w covers `w · f / h · r` px at the network input, where r is the scale from frame to network (1280 / long side for the full image, 1 for tiling). A model's good range [p_low, p_high] gives `h_max = w · f · r / p_low` and `h_min = w · f · r / p_high` (none with downscaling). The band runs from the higher of h_min and the tallest obstacle plus a safety margin, to the lower of h_max and the regulatory ceiling; obstacle heights are inputs with their sources.

## 4.4 Further Techniques for Small People

Beyond the main model, twelve techniques were tried to find more small people: combining the two models (Section 4.3.2) and the eleven below, counting the two ways of merging the TTA passes separately. Each was implemented as an option that is off by default, with **a decision rule written down before it was run**: parameters were chosen on VisDrone or SeaDronesSee validation data, the result was checked on held-out public data, and the locked flood test set was run at most once. A technique is adopted only if it passes its rule.

**At inference, on one frame.**

- **Brightening.** Whole-frame enhancement before detection: contrast-limited adaptive histogram equalisation [CLAHE; @zuiderveld1994clahe] at clip limits 1, 2 and 3, and gamma brightening at 0.8 and 0.6.
- **Test-time augmentation (TTA).** The frame is predicted four times (original, horizontal flip, an extra pass at 1600 px, and both), so small people get more pixels in the enlarged pass. The passes were first merged by NMS at IoU 0.7, the library default; a second variant merges them by **weighted NMS**, which averages the coordinates of overlapping boxes weighted by confidence instead of keeping one, at IoU 0.55 chosen on validation data.
- **Union of both models' boxes.** Instead of splitting by size (Section 4.3.2), all boxes of the two models are merged by NMS, weighted NMS or weighted boxes fusion [@solovyev2021wbf].
- **One model per frame by altitude.** With telemetry, the base model alone is run when the expected person size at the input is at least 45 px, otherwise the main model: one inference per frame instead of two.

**In the network or its training.**

- **P2 detection head.** A stride-4 level lets an 8 px person cover 2 × 2 cells (115.0 instead of 93.9 GFLOPs).
- **Smaller swimmers by shrunken composites.** Following Scale Match [@yu2020scalematch], 1,000 frames were composed of 2 × 2 and 3 × 3 shrunken AFO training images, so people reach the network at 5.2 to 14.7 px.
- **Pasting small people onto flood frames.** People cut from VisDrone and AFO were pasted, two to six per frame at 6 to 24 px, onto real flood frames checked to contain nobody, with an elliptical mask and Gaussian or Poisson blending [@kisantal2019augsmall; @dwibedi2017cutpaste]: 1,000 frames from 138 backgrounds.
- **Real search-and-rescue images.** 1,000 drone images were added, 500 from HERIDAL [@bozicstulic2019heridal] and 500 visual images from WiSARD [@broyles2022wisard], drawn only where the median person reaches the network at 32 px or less, spread evenly over flights.

The three training additions continue fine-tuning the main model with the same schedule and seed as a **control branch** trained without them, so that any difference comes from the added data.

**Over several frames or after alerting.**

- **Fusing detections over frames.** Each frame receives the boxes of the previous k processed frames, grouped by centre distance and rescored by their mean confidence; only past frames are used, so it runs in real time (k = 2 chosen on training sequences).
- **Second look at alert crops.** The ground station re-runs the base model at input 640 and threshold 0.25 on the 256 × 256 crop of each alert to drop false alerts.

## 4.5 Processing Rate by Altitude

A person stays in the frame for `T_dwell = L_v / v`, where `L_v = 2h · tan(VFOV / 2)` is the along-track footprint and v the ground speed, so at F frames per second the person is seen at most `K = ⌊T_dwell · F⌋` times (8 at 50 m, 10 m/s and 2 frames per second). If each view detects the person independently with probability r,

```
P(confirm) = Σ_{k=N..K} C(K, k) · r^k · (1 − r)^(K − k)
```

With K = 8 and r = 0.5, N = 3 gives P ≈ 0.86 and N = 5 gives P ≈ 0.36. This links per-frame recall (research question 1) to confirmation (research question 3). The **altitude-dependent rate** sets `F = clamp(n_views · v / L_v, F_min, F_max)`, recomputed from telemetry after every frame.

## 4.6 Ground-Plane Confirmation

**Why image tracking breaks.** Confirmation alerts only when a person has been seen N times, so boxes in different frames must be linked to the same person. Image-space trackers such as ByteTrack [@zhang2022bytetrack] link boxes by overlap. Here that fails: in the 0.5 s between two processed frames a UAV at 10 m/s covers 5 m, about **254 px** at 50 m, while a person's box is about 25 px; the boxes do not overlap and each frame starts a new track. Motion compensation from telemetry inherits the GPS jitter between frames, which is about the size of a box.

**Grouping by ground position.** A person standing still or drifting slowly keeps almost the same ground coordinates from frame to frame, so association happens on the ground (Figure 4.3). The system keeps **clusters** with a ground position, sightings and an alerted flag (radius r = 3 m, N = 3 sightings, window 5 s, expiry 6 s):

```
For the geolocated detections of the frame at time t:
1. Remove clusters whose latest sighting is older than the expiry.
2. Sort all (cluster, detection) pairs by ground distance; match a pair
   one-to-one when the distance ≤ r.
3. A matched detection joins its cluster (confidence-weighted mean position);
   an unmatched detection starts a new cluster.
4. A cluster not yet alerted with ≥ N sightings in the window raises an alert.
```

![**Figure 4.3.** Why association is done on the ground. (a) In the image, the same person moves about 254 px between two processed frames while the box is about 25 px. (b) On the ground plane, the sightings stay within r = 3 m and the third within 5 s raises one alert; a wave seen once expires without an alert.](figures/fig4_3_ground_confirmation.png){width=80%}

Matching is one-to-one so that two people side by side are not merged, and the radius tolerates GPS errors of a few metres because GPS drifts slowly. For a fair comparison, ground-plane grouping and ByteTrack share expiry, update and confirmation and differ only in association. When GPS drifts, a person may be alerted twice; this is handled at the ground station rather than suppressed on board, because suppression would also hide a real second person nearby.

## 4.7 Alert Delivery and the Ground Station

Every alert is written to an SQLite [@hipp_sqlite] table before it is sent [transactional outbox; @richardson_outbox]. Each alert produces a small **coordinates** message and a 256 × 256 px **crop**, sent after the coordinates are acknowledged. A failed send is retried after `min(30, 2^(attempts − 1))` seconds plus jitter. **Link probing** avoids the long waits of this back-off: when nothing has been sent for 2 s, the oldest message is tried, and if it goes through all pending messages become due at once.

The station attaches each alert to the nearest **incident** within 5 m and 300 s, or opens a new one; no alert is discarded. An incident's priority is a weighted sum shown with a reason for each part: the operator's tag (in water +3, on a roof +0.5), confidence, the number of UAVs, nearby incidents and waiting time. The map draws the 95% search area, and the rescue team gets distance, bearing, a visiting order and a GPX file, without internet.

## 4.8 Simulators Used for Evaluation

Three simulators replace the missing flood flight, Jetson and real network; they run **the same pipeline code** and their numbers are labelled **simulation** or **estimate**.

- **Simulated flight.** Telemetry for straight or lawn-mower flights; people at known positions; a simulated detector that finds each person with the recall measured on SeaDronesSee for its pixel size; GPS drifting as a Gauss–Markov process (correlation time about 30 s).
- **Simulated network.** Scattered loss, burst loss [Gilbert–Elliott; @gilbert1960burst; @elliott1963burst] and complete outages, with a fixed seed.
- **Edge-device timing.** Each frame is charged the time the target device would take, `overhead + n_tiles × t_tile + n_full × t_full + megapixels × t_resize`, and frames arriving while busy are dropped (Table 4.2).

**Table 4.2.** Device timing profiles, TensorRT FP16. The T4 row is measured; the Jetson rows are estimates.

| Device | overhead (ms) | t_tile, 640 tile (ms) | t_full, 1280 (ms) | t_resize (ms per megapixel) |
|-------------------------|---------------|--------------------|---------------|-------------------------|
| Tesla T4 (measured) | 0.55 | 3.75 | 23.72 | 5.574 |
| Jetson AGX Orin 64GB | 0.85 | 5.78 | 36.56 | 8.59 |
| Jetson Orin NX 16GB | 1.34 | 9.12 | 57.63 | 13.539 |
| Jetson Orin Nano Super | 1.48 | 10.09 | 63.77 | 14.983 |

The Jetson-to-T4 ratio from published YOLO26n inference times is also applied to the CPU part, an unverified assumption; thermal throttling is not simulated.
