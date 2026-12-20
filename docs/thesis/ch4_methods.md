# Chapter 4. Methods

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong3.md` §3.2–3.8; the architecture of the old §3.1 is now Chapter 3. Sources: `docs/TECHNICAL.md` §2, 4, 7–12, 14.6; `docs/THUAT_TOAN.md`; code in `edge/`, `ground/`, `sim/`. Numbers come from the `docs/results/` file named next to them; parameters are the defaults in `configs/edge.yaml`. Shortened for length. Section 4.3.4 follows decision #19 **[PENDING #19]**.

This chapter describes how the system detects and geolocates people: design principles (4.1), camera geometry and geolocation (4.2), detection (4.3), size-aware detection (4.4), the processing rate (4.5), ground-plane confirmation (4.6), alert delivery and the ground station (4.7), and the simulators used for evaluation (4.8).

## 4.1 Overview and Design Principles

The on-board stages and the ground station were introduced in Chapter 3 (Figure 3.2). One idea runs through this chapter: **the flight data the UAV already has (altitude, GPS, heading) is fed into detection, computation and confirmation** instead of fixed assumptions. Three design principles matter for the evaluation: every stage is an interface with a fake implementation, so the same code runs with the real model, replayed detections or a simulated detector; time comes from the frame, not the computer clock, so re-runs are exactly repeatable; and every stage writes a log from which all metrics are computed afterwards.

## 4.2 Camera Geometry and Geolocation

### 4.2.1 Camera Model

A pinhole camera **looking straight down** at altitude h is assumed. The focal length in pixels follows from the horizontal field of view and the image width W, `f = (W / 2) / tan(HFOV / 2)`; for an 82° diagonal camera and 3840 × 2160 video, f is about 2,534 px. A person about 0.5 m wide then covers

```
px_person = 0.5 · f / h
```

pixels: about 42 px at 30 m, 25 px at 50 m and 13 px at 100 m (Table 1.1). This number links flight altitude to detection in Section 4.4.

### 4.2.2 From Pixel to Ground Coordinates

For an image point (u, v), image centre (c_x, c_y), altitude h and heading ψ of the image top:

```
forward = −(v − c_y) · h / f          right = (u − c_x) · h / f
north   = forward · cos ψ − right · sin ψ
east    = forward · sin ψ + right · cos ψ
latitude  = UAV latitude  + north / R · 180/π
longitude = UAV longitude + east / (R · cos(UAV latitude)) · 180/π        (R = 6,378,137 m)
```

![**Figure 4.1.** Camera geometry. (a) Side view: with the camera pointing straight down from altitude h, the ground sampling distance is h / f and a 0.5 m wide person covers 0.5 · f / h pixels. (b) Top view: the pixel offset of a detection from the image centre is converted to metres forward and to the right, then rotated by the heading ψ of the image top into north and east offsets from the UAV.](figures/fig4_1_camera_geometry.png){width=100%}

The last step is a local flat-earth approximation, accurate within a few kilometres. The point taken from a box is the centre of its bottom edge. The inverse (GPS → pixel) is used for testing (round trips must return within 0.01 px) and for simulation. Telemetry is interpolated to each frame's time, heading along the shortest arc.

### 4.2.3 Position Error

Each alert carries an estimated 1σ position error, the root sum of squares of independent sources (Table 4.1).

**Table 4.1.** Sources of geolocation error. d is the ground distance from the point below the UAV to the person.

| Source | Position error | Default (standard GPS assumed) |
|---|---|---|
| UAV GPS, σ_GPS | σ_GPS | 3 m |
| Altitude, δh | d · δh / h | 2 m |
| Heading, δψ (radians) | d · δψ | 2° |
| Camera tilt, δθ | h · (1 + d²/h²) · δθ | 1° |

The ground error is two-dimensional: a 1σ circle contains only about 39% of cases (Rayleigh distribution), so the ground station draws a **95% search area** of radius `r_95 = √(−2 ln 0.05) · σ ≈ 2.448 σ`. Two optional extensions use telemetry to correct telemetry: σ_GPS can be taken from the receiver's own accuracy estimate, and a fixed compass bias can be estimated from the GPS course when flying straight. A projection for a tilted gimbal is implemented but did not give more stable positions on real video, so it remains optional.

## 4.3 Person Detection: Fine-Tuning and Tiling

### 4.3.1 Model and Fine-Tuning Data

The model is YOLO26s [Ultralytics 8.4.174; @ultralytics2026yolo26] with the library's default one-to-many head and NMS, for both PyTorch [@paszke2019pytorch] and TensorRT [@nvidia2026tensorrt] runs. It is fine-tuned from COCO [@lin2014coco] weights with a single person class at 1280 px input, on VisDrone [@zhu2022visdrone] (very small people seen from above) and AFO [@gasienica2021afo] (people in water). This is the main model (E2c); the alternatives tried are in Section 7.1.2. Training follows the library defaults (automatic optimiser, cosine learning rate, mosaic, random scaling, flips) with vertical flips added, 55 epochs to fit one Kaggle session, and weights selected on VisDrone val plus AFO val.

### 4.3.2 Batched Tiling

Reducing a 3840 px frame to 640 px divides it by 6, so a 25 px person shrinks to about 4 px. **Tiling** keeps native resolution: the frame is cut into 640 × 640 tiles overlapping by 20%, and the model runs at 640 so that one image pixel is one network pixel. A side of length L needs `n = ⌈(L − 640) / 512⌉ + 1` tiles, so a 4K frame has 32. Unlike SAHI [@akyon2022sahi], which runs one tile at a time, the thesis's own tiler **runs all tiles of a frame in one batch**, which suits the GPU and TensorRT export with a dynamic batch size.

### 4.3.3 Merging Boxes Across Tiles

Boxes are mapped back to image coordinates and merged greedily: keep the highest-confidence box and drop every remaining box whose **IoS** with it exceeds 0.5 (intersection over the smaller box, so a half box at a tile edge is recognised inside the full box). Merging keeps the best box rather than fusing coordinates as SAHI does; fusion was tried and dropped, because a large low-score box over a crowd turned each person's box into a box of the whole group.

### 4.3.4 Confidence Threshold

The pipeline keeps boxes with confidence ≥ 0.1, lower than the 0.25 used for operating recall; the extra false alarms are filtered by confirmation (Section 4.6), because they rarely recur at the same ground position.

## 4.4 Size-Aware Detection

A detector works well only within a range of person sizes at its input, and that range differs between models: the fine-tuned main model is strong for small people and weak for large ones, the base model the opposite (Section 7.1.7). The thesis therefore treats the **size of a person at the network input** as the quantity to control, in four steps that form a **size-aware detection pipeline**:

1. **Measure the range** in which each model detects people well, poorly or not at all, on labelled data other than the flood test set (Section 7.1.7).
2. **Estimate the person size** in each frame from altitude and camera parameters (Section 4.2.1).
3. **Bring people into the range** by altitude-based downscaling before tiling (Section 4.4.1), or, where no altitude is available, **combine the two models by person size** (Section 4.4.2).
4. **Recommend a flight band** in which people stay in range while the UAV clears common obstacles (Section 4.4.3).

### 4.4.1 Altitude-Based Frame Downscaling

When the UAV flies low, people grow into the range where the main model is weak, and tiling at native resolution makes them even larger: on 4K SeaDronesSee [@varga2022seadronessee], native-resolution tiling gives a much lower AP50 than the full image (0.235 versus 0.468). Before tiling, the expected person size is estimated from the altitude and the frame is downscaled so that people reach a target size p*:

```
px_expected = 0.5 · f / h
s = max(1, px_expected / p*)
downscale the frame by s → tile → detect → multiply box coordinates by s
```

Boxes are mapped back to original coordinates, so geolocation and confirmation never see the downscaling. Frames are never upscaled. The target p* = 10 px was chosen on SeaDronesSee, not on the flood set. Downscaling has two effects: **accuracy**, bringing people to the size the model handles best (Section 7.1.4), and **computation**, since the number of tiles falls with the square of s: at 30 m, s = 4.2 and a 4K frame needs 2 tiles instead of 32 (Figure 4.2).

![**Figure 4.2.** Batched tiling and altitude-based downscaling. (a) A 3840 × 2160 frame is cut into 32 tiles of 640 × 640 px with 20% overlap, all run through the model in one batch. (b) At 30 m a person is expected at about 42 px; with a target of p* = 10 px the frame is downscaled by s = 4.2 to about 914 × 514 px, which needs 2 tiles. Tile counts follow the tiling rule of Section 4.3.2.](figures/fig4_2_tiling_downscaling.png){width=100%}

Resizing by capture altitude is not new: @messmer2022adaptive resize UAV images by altitude, and @ahmed2025altitude combine altitude-based downscaling with a dynamic number of tiles on SeaDronesSee itself, with almost the same target size (about 9 px there, 10 px here). This step is therefore **not a new method**. What the thesis adds is how it is used and measured: a continuous scale recomputed per frame from telemetry; evaluation on the original SeaDronesSee split with real altitude, by person size and with a paired bootstrap over videos; speed measured on the whole pipeline with TensorRT; the same altitude also setting the processing rate and confirmation; and a target range that is measured rather than assumed. Real person boxes in SeaDronesSee are about 1.8–2.6 times larger than the 0.5 m assumption, so the assumed person size matters.

### 4.4.2 Combining Two Models by Person Size

When altitude is unknown, as in the flood videos, people cannot be brought into the main model's range before detection, and large people remain its blind spot. The base model is strong exactly there, so the two models are combined after detection, using the size of each predicted box at the network input:

```
px_in(box) = short side of box · 1280 / long side of frame
keep boxes of the main model with px_in < T and boxes of the base model with px_in ≥ T
remove duplicates between the two models (IoU > 0.5), keeping the more confident box
```

Duplicates are removed only **across** the models, so T = 0 reproduces the base model exactly and a very large T the main model, which the automated tests check. T is chosen on SeaDronesSee by a fixed procedure and only then applied to other sets. The combination needs no retraining but costs a second inference per frame.

### 4.4.3 Flight Band over Obstacles

For a person of width w, focal length f, altitude h and a scale r from the frame to the network (1280 / long side for the full-image pass, 1 for tiling), the person covers w · f / h · r px at the network input. A model's good range [p_low, p_high] then gives an altitude band:

```
large enough up to  h_max = w · f · r / p_low
too large below     h_min = w · f · r / p_high     (none with altitude-based downscaling)
lower bound = max(highest obstacle + safety margin, h_min)
upper bound = min(h_max, regulatory ceiling)
```

A configuration has no band when the lower bound exceeds the upper bound. Obstacle heights and the ceiling are inputs with their sources in a configuration file; where no source was found the value is left empty rather than guessed (Section 7.5).

## 4.5 Processing Rate by Altitude

The edge device cannot process 30 frames of 4K video per second, and it does not need to. A person stays in the frame for `T_dwell = L_v / v`, where `L_v = 2h · tan(VFOV / 2)` is the along-track footprint and v the ground speed, so at F frames per second the person is seen at most `K_max = ⌊T_dwell · F⌋` times (8 at 50 m, 10 m/s and 2 frames per second). If each view detects the person with probability r, independently,

```
P(confirm) = Σ_{k=N..K} C(K, k) · r^k · (1 − r)^(K − k)
```

With K = 8 and r = 0.5, N = 3 gives P ≈ 0.86 and N = 5 gives P ≈ 0.36. This formula links per-frame recall (research question 1) to confirmation (research question 3). Because a fixed rate does not suit every altitude, the **altitude-dependent rate** sets `F = clamp(n_views · v / L_v, F_min, F_max)`, recomputed after every frame from telemetry.

## 4.6 Contribution: Ground-Plane Confirmation

### 4.6.1 Why Common Tracking Breaks

In a single frame the detector may mistake waves, debris or reflections for people; such mistakes rarely recur at the same place, real people do. Confirmation therefore alerts only when a person has been seen N times, once per person, which requires knowing that boxes in different frames belong to **the same person**. Image-space tracking such as ByteTrack [@zhang2022bytetrack] matches boxes by overlap with a Kalman filter [@kalman1960filter], assuming people move a few pixels between frames. Here that fails: in the 0.5 s between two processed frames a UAV at 10 m/s covers 5 m, about **254 px** at 50 m, while a person's box is about 25 px. The boxes do not overlap, each frame starts a new track, and no one reaches N detections. Camera motion compensation from telemetry [as BoT-SORT does from images; @aharon2022botsort] inherits the telemetry jitter between two frames, which is about the size of a person's box.

### 4.6.2 Grouping by Ground Position

A person standing still or drifting slowly keeps **almost the same ground coordinates from frame to frame**, even though the camera moves, so association happens on the ground (Figure 4.3). The system keeps **clusters**, each a candidate person with a ground position, its sightings and an alerted flag (radius r = 3 m, N = 3 sightings, window 5 s, expiry 6 s):

```
For the geolocated detections of the frame at time t:
1. Remove clusters whose latest sighting is older than the expiry.
2. One-to-one matching: sort all (cluster, detection) pairs by ground distance;
   match a pair when the distance ≤ r and neither side is matched yet.
3. Update: a matched detection joins its cluster (position = confidence-weighted mean);
   an unmatched detection starts a new cluster.
4. Confirm: a cluster not yet alerted with ≥ N sightings in the window → alert.
```

![**Figure 4.3.** Why association is done on the ground. (a) In the image, the same person moves about 254 px between two processed frames (50 m, 10 m/s, 2 frames per second) while the box is about 25 px, so image-space tracking finds no overlap. (b) On the ground plane, the geolocated sightings of the person stay within the grouping radius r = 3 m and the third sighting within 5 s raises one alert; a wave seen once forms a cluster that expires without an alert.](figures/fig4_3_ground_confirmation.png){width=100%}

Matching is one-to-one so that two people side by side are not merged, and "N sightings within the window" tolerates misses in some frames. The radius tolerates GPS errors of a few metres because GPS drifts **slowly**: between two frames 0.5 s apart the error is almost the same. For a fair comparison, ground-plane grouping, ByteTrack and ByteTrack with motion compensation share expiry, update and confirmation and **differ only in association**.

### 4.6.3 Known Limitations

Two people closer than r may be merged into one alert, which in rescue is less dangerous than a miss; each alert carries an estimated number of people within 5 m. When GPS drifts, a person may be alerted again (a false split); this is handled at the ground station rather than suppressed on board, because suppression would also hide a real second person nearby. A fixed compass bias projects the same person to different places as the UAV passes, more so at higher altitude.

## 4.7 Alert Delivery and the Ground Station

**Send queue.** Every alert is written to an SQLite [@hipp_sqlite] table on the UAV before it is sent [the transactional outbox pattern; @richardson_outbox], so losing the link or power loses no alert. Each alert produces a small **coordinates** message (high priority) and a 256 × 256 px **image crop**, sent only after the coordinates are acknowledged. A failed send is retried after `min(30, 2^(attempts − 1))` seconds plus 0–20% jitter. **Link probing**, proposed in this thesis, avoids the long waits of this back-off: when nothing has been sent for 2 s, the oldest coordinate message is tried, and if it goes through all pending messages become due at once. Delivery is at least once; the station ignores message IDs it already has, so each alert is recorded exactly once.

**Incidents and priority.** The station attaches each new alert to the nearest **incident** within 5 m and 300 s, or opens a new one (alerts from two UAVs use the root sum of squares of their position errors). No alert is discarded, so a wrong merge never loses a person. An incident's priority is a weighted sum shown on the map with a reason for each part: the operator's tag after inspecting the crop (in water +3, on a roof +0.5), the highest confidence, the number of UAVs that saw it, nearby open incidents and the waiting time. The weights are an explainable design choice, not learned. The map draws the 95% search area of each incident, the UAV positions and the scanned area, and the rescue team gets distance and bearing, a suggested visiting order and a GPX [@topografix_gpx] file; the map works without internet.

## 4.8 Simulators Used for Evaluation

Three simulators replace the missing flood flight, Jetson device and real network; all three run **the same pipeline code** and change only the inputs, and their numbers are labelled **simulation** or **estimate**.

- **Simulated flight.** Straight or lawn-mower flights generate telemetry; people are placed at known coordinates, and a simulated detector detects each person with the recall measured on SeaDronesSee for its pixel size, plus random false alarms. GPS drifts as a first-order Gauss–Markov process (correlation time about 30 s), altitude and compass are biased. Known positions allow measuring miss rate, false alarms, time to alert and position error.
- **Simulated network.** Scattered packet loss, **burst loss** following the Gilbert–Elliott model [@gilbert1960burst; @elliott1963burst] and complete outages, all driven by the simulation clock with a fixed seed.
- **Edge-device timing.** The pipeline runs on the development machine, but each frame is charged the time the target device would take, and frames arriving while the device is busy are dropped:

```
latency = overhead + n_tiles × t_tile + n_full × t_full + megapixels_original × t_resize
```

**Table 4.2.** Device timing profiles, TensorRT FP16 (`configs/devices/`, `rq2_t4.md`). The T4 row is measured; the Jetson rows are estimates.

| Device | overhead (ms) | t_tile, 640 tile (ms) | t_full, 1280 (ms) | t_resize (ms per megapixel) |
|---|---|---|---|---|
| Tesla T4 (measured) | 0.55 | 3.75 | 23.72 | 5.574 |
| Jetson AGX Orin 64GB | 0.85 | 5.78 | 36.56 | 8.59 |
| Jetson Orin NX 16GB | 1.34 | 9.12 | 57.63 | 13.539 |
| Jetson Orin Nano Super | 1.48 | 10.09 | 63.77 | 14.983 |

The Jetson-to-T4 ratio from published YOLO26n inference times is also applied to the CPU part, an unverified assumption; thermal throttling and low-power modes are not simulated.

## Chapter Summary

The system detects people at native resolution with batched tiling, maps them to ground coordinates using telemetry, and alerts only when a ground position is seen repeatedly; alerts are stored before sending and merged into incidents at the ground station. Two methodological components use the flight data the UAV already has: **size-aware detection**, which measures the size range each model handles and keeps people inside it by altitude-based downscaling (prior work exists; the thesis integrates and measures it) or by combining two models by person size, and derives a flight band from the same range; and **ground-plane confirmation**, which associates sightings on the ground, where people stay still, instead of in the image, where association breaks when few frames are processed.
