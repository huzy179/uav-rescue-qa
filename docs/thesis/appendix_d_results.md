# Appendix D. Supplementary Tables and Figures

> **Draft note (remove in the final document).** Tables and figures moved here from Chapters 5–7 when the thesis was shortened; numbers and captions are unchanged. Each table still names its source file in `docs/results/`.

This appendix holds supporting tables and figures: full numbers behind figures, sensitivity analyses, negative variants, simulation grids and the requirement tables. Each is referred to from the section named in its heading.

## D.1 Data and Setup (Chapter 6)

People by size group in VisDrone (Section 6.1).

**Table D.1.** Number of people by size group in VisDrone.

| Split | Images | People | < 8 px | 8–16 px | 16–32 px | > 32 px |
|---|---|---|---|---|---|---|
| train | 6,471 | 106,396 | 22,952 | 43,596 | 31,001 | 8,847 |
| val | 548 | 13,969 | 3,306 | 6,364 | 3,793 | 506 |
| test-dev | 1,610 | 27,382 | 12,088 | 9,868 | 4,339 | 1,087 |

Simulation grids for research question 3 (Section 6.4.3).

**Table D.2.** Simulation grids for research question 3.

| Grid | Varied parameters | Sub-question |
|---|---|---|
| GPS noise and confirmation method | GPS σ 0–3 m × three confirmation methods | Ground-plane grouping or tracking |
| Why camera motion compensation fails | GPS σ × correlation time × altitude | As above |
| Flight altitude | 30–200 m × base or fine-tuned model | How many frames per second are enough, by altitude |
| Altitude-dependent rate | Altitude × views per person × altitude-based downscaling | As above |
| Altitude changing mid-flight | Altitude profile × rate | As above |
| Position error | Altitude × GPS σ × compass bias × altitude bias | How far GPS and altitude errors shift positions |
| Network | Packet loss × outages × link probing | How much outages delay alerts, and whether any are lost |
| Alert memory | Density of people × GPS σ × memory of alerted positions | How many duplicate alerts merging into incidents removes |

## D.2 Detecting Small People (Section 7.1)

Recall by pixels on the person behind Figure 7.1 (Section 7.1.1). Limitations: 1,055 people appear at five downscaling levels, so the size groups are not independent; there are only 11 videos.

**Table D.3.** Operating recall by the person's short side on downscaled SeaDronesSee. Bootstrap by video (`e6_sds_pilot.md`). **Preliminary.**

| Short side (px) | People | Base model (E1) | Main model (E2c) |
|---|---|---|---|
| 0–4 | 24 | 0.000 | 0.000 |
| 4–6 | 160 | 0.006 | 0.256 |
| 6–8 | 257 | 0.047 | 0.494 |
| 8–11 | 500 | 0.124 | 0.532 |
| 11–16 | 758 | 0.210 | 0.588 |
| 16–23 | 868 | 0.198 | 0.624 |
| 23–32 | 655 | 0.260 | 0.537 |
| 32–45 | 706 | 0.357 | 0.516 |
| 45–64 | 492 | 0.514 | 0.390 |
| 64–91 | 357 | 0.529 | 0.261 |
| ≥ 91 | 498 | 0.637 | 0.133 |

Sensitivity analysis without the unlabelled flood frame (Section 7.1.1); recall is unchanged because the frame has no labels.

**Table D.4.** Overall AP50 without the unlabelled frame. 187 frames; recall is unchanged because the frame has no labels.

| Model | AP50, locked set | AP50, without unlabelled frame | Precision, locked set | Precision, without frame |
|---|---|---|---|---|
| Base (E1) | 0.269 | 0.286 (0.224–0.411) | 0.615 | 0.667 |
| Fine-tuned on VisDrone (E2) | 0.147 | 0.220 (0.141–0.340) | 0.262 | 0.377 |
| Main model (E2c) | 0.148 | 0.233 (0.165–0.349) | 0.287 | 0.443 |
| P2 head (E3) | 0.162 | 0.248 (0.175–0.341) | 0.305 | 0.460 |
| Tiling (E4tiled) | 0.161 | 0.219 (0.128–0.332) | 0.209 | 0.265 |

Adding disaster images with large people (Section 7.1.2). The conclusion is the same at IoU 0.3.

**Table D.5.** Main model (E2c) and adding C2A (E2e). AP50 at IoU 0.5, paired bootstrap (`E2e.md`).

| Set | Size group | Main model | Adding C2A | Difference (95% CI) | Significant |
|---|---|---|---|---|---|
| VisDrone val | all | 0.747 | 0.718 | −0.029 (−0.035 to −0.023) | yes |
| | < 8 px | 0.546 | 0.492 | −0.053 (−0.067 to −0.040) | yes |
| VisDrone test-dev | all | 0.507 | 0.466 | −0.041 (−0.047 to −0.035) | yes |
| | < 8 px | 0.241 | 0.202 | −0.040 (−0.048 to −0.030) | yes |
| AFO test | all | 0.568 | 0.624 | +0.057 (+0.037 to +0.078) | yes |
| SeaDronesSee | all | 0.468 | 0.509 | +0.041 (−0.167 to +0.167) | no |
| | > 32 px | 0.470 | 0.525 | +0.055 (−0.161 to +0.173) | no |

Own tiler versus SAHI (Section 7.1.3). The two individual AP50 intervals (0.437–0.470 and 0.444–0.477) overlap, which read separately would wrongly suggest "equal"; at IoU 0.3 the own tiler is higher, because its boxes find the right place but fit less tightly.

**Table D.6.** Own tiler versus SAHI, base model, VisDrone val, paired bootstrap (`visdrone_tiled_vs_sahi.md`).

| IoU | Size group | SAHI | Own tiler | Difference (95% CI) |
|---|---|---|---|---|
| 0.5 | all | 0.460 | 0.454 | −0.006 (−0.011 to −0.003) |
| 0.5 | < 8 px | 0.149 | 0.153 | +0.004 (+0.001 to +0.009) |
| 0.5 | > 32 px | 0.749 | 0.706 | −0.043 (−0.071 to −0.015) |
| 0.3 | all | 0.569 | 0.585 | +0.016 (+0.011 to +0.021) |
| 0.3 | < 8 px | 0.300 | 0.324 | +0.024 (+0.017 to +0.030) |

The P2 detection head (Section 7.1.3). At IoU 0.3 the gain below 8 px disappears (val −0.008, −0.018 to +0.003); operating recall on VisDrone is lower (val −0.027, test-dev −0.025).

**Table D.7.** P2 head (E3) versus the main model (E2c). AP50 at IoU 0.5, paired bootstrap (`E3.md`).

| Set | Size group | Main model | P2 head | Difference (95% CI) | Significant |
|---|---|---|---|---|---|
| VisDrone val | all | 0.747 | 0.747 | −0.000 (−0.005 to +0.005) | no |
| | < 8 px | 0.546 | 0.558 | +0.012 (+0.000 to +0.025) | yes |
| | > 32 px | 0.888 | 0.858 | −0.029 (−0.045 to −0.011) | yes |
| VisDrone test-dev | < 8 px | 0.241 | 0.254 | +0.013 (+0.004 to +0.021) | yes |
| | > 32 px | 0.887 | 0.873 | −0.014 (−0.026 to −0.003) | yes |
| SeaDronesSee | all | 0.468 | 0.408 | −0.060 (−0.104 to +0.013) | no |

Image tags and person attributes on the flood test set (Section 7.1.5). Only one frame has bad weather.

**Table D.8.** Operating recall and false alarms of the main model by image tag and person attribute. False alarms are per frame; locked flood test set, IoU 0.5 (`flood.md`).

| Subset | People | Recall | Frames | False alarms per frame |
|---|---|---|---|---|
| All | 509 | 0.244 (0.186–0.364) | 188 | 1.638 (0.309–3.624) |
| Glare | 184 | 0.321 (0.000–0.429) | 42 | 1.738 (0.222–4.408) |
| Rain, fog, darkness | 4 | 0.500 | 1 | 1.000 |
| Blur | 223 | 0.305 (0.146–0.469) | 54 | 1.407 (0.257–4.709) |
| Floating debris | 213 | 0.324 (0.164–0.447) | 117 | 0.863 (0.250–1.855) |
| Frames without tags | 262 | 0.191 (0.000–0.204) | 58 | 3.534 (0.100–6.392) |
| Partly submerged people | 70 | 0.243 (0.048–0.461) | | |
| Occluded people | 68 | 0.279 (0.136–0.535) | | |
| People without attributes | 373 | 0.236 (0.165–0.362) | | |

Size ranges behind Figure 7.3 (Section 7.1.7). Matching per person over the whole image differs slightly from the per-group matching of Table D.3, so counts and recalls differ slightly.

**Table D.9.** Operating recall and detection level by person size at the network input, tiling (one image pixel = one network pixel), downscaled SeaDronesSee val (`size_threshold.md`). The share is the person's short side over the side of a 4K frame (3840 px). In brackets: 95% CI by video. **Preliminary.**

| Short side (px) | Share of 4K frame side (%) | People | Base model (E1) | Level | Main model (E2c) | Level |
|---|---|---|---|---|---|---|
| 0–4 | 0.000–0.104 | 28 | 0.000 (0.000–0.000) | not detected | 0.000 (0.000–0.000) | not detected |
| 4–6 | 0.104–0.156 | 159 | 0.006 (0.000–0.010) | not detected | 0.258 (0.000–0.307) | poor |
| 6–8 | 0.156–0.208 | 272 | 0.048 (0.000–0.063) | not detected | 0.511 (0.236–0.631) | good |
| 8–11 | 0.208–0.286 | 502 | 0.127 (0.011–0.202) | poor | 0.528 (0.246–0.798) | good |
| 11–16 | 0.286–0.417 | 760 | 0.211 (0.042–0.382) | poor | 0.593 (0.464–0.809) | good |
| 16–23 | 0.417–0.599 | 872 | 0.200 (0.099–0.379) | poor | 0.617 (0.464–0.734) | good |
| 23–32 | 0.599–0.833 | 644 | 0.259 (0.185–0.624) | poor | 0.543 (0.304–0.696) | good |
| 32–45 | 0.833–1.172 | 703 | 0.361 (0.291–0.557) | poor | 0.516 (0.198–0.608) | good |
| 45–64 | 1.172–1.667 | 484 | 0.519 (0.379–0.635) | good | 0.386 (0.061–0.510) | poor |
| 64–91 | 1.667–2.370 | 354 | 0.528 (0.300–0.621) | good | 0.251 (0.018–0.356) | poor |
| 91–128 | 2.370–3.333 | 261 | 0.716 (0.561–0.811) | good | 0.207 (0.000–0.327) | poor |
| 128–181 | 3.333–4.714 | 95 | 0.663 (0.571–0.700) | good | 0.126 (0.000–0.367) | poor |
| 181–256 | 4.714–6.667 | 79 | 0.506 (0.492–0.562) | good | 0.000 (0.000–0.000) | not detected |
| 256–362 | 6.667–9.427 | 28 | 0.464 (0.464–0.464) | poor | 0.000 (0.000–0.000) | not detected |
| ≥ 362 | ≥ 9.427 | 34 | 0.382 (0.382–0.382) | poor | 0.000 (0.000–0.000) | not detected |

**Table D.10.** Operating recall by share of the frame, full image at 1280 px, original SeaDronesSee val (`size_threshold.md`). **Preliminary.** Area is the median of box area over frame area. In brackets: 95% CI by video. Groups below 8 px have too few people to classify.

| Network input (px) | Share of frame long side (%) | Area (% of frame, median) | People | Base model | Level | Main model | Level |
|---|---|---|---|---|---|---|---|
| 8–11 | 0.625–0.859 | 0.0196 | 77 | 0.208 (0.000–0.314) | poor | 0.623 (0.000–0.792) | good |
| 11–16 | 0.859–1.250 | 0.0303 | 251 | 0.323 (0.136–0.535) | poor | 0.721 (0.435–0.908) | good |
| 16–23 | 1.250–1.797 | 0.0548 | 224 | 0.393 (0.250–0.494) | poor | 0.339 (0.194–0.747) | poor |
| 23–32 | 1.797–2.500 | 0.1167 | 192 | 0.536 (0.158–0.559) | good | 0.479 (0.182–0.562) | poor |
| 32–45 | 2.500–3.516 | 0.187 | 155 | 0.761 (0.758–1.000) | good | 0.523 (0.000–0.544) | good |
| 45–64 | 3.516–5.000 | 0.3988 | 43 | 0.814 (0.792–1.000) | good | 0.279 (0.000–0.800) | poor |
| 64–91 | 5.000–7.109 | 0.7302 | 45 | 0.667 (0.606–0.833) | good | 0.000 (0.000–0.000) | not detected |
| 91–128 | 7.109–10.000 | 2.1708 | 22 | 0.591 (0.591–0.591) | good | 0.000 (0.000–0.000) | not detected |

**Table D.11.** Base model on VisDrone val, IoU 0.5 (`visdrone_baseline.md`).

| Setting | Size group | AP50 | Operating recall | Maximum recall |
|---|---|---|---|---|
| Full image, 640 input (E0) | all | 0.277 | 0.151 | 0.467 |
| | < 8 px | 0.050 | 0.007 | 0.105 |
| | 8–16 px | 0.255 | 0.105 | 0.462 |
| Full image, 1280 input (E1) | all | 0.497 | 0.322 | 0.720 |
| | < 8 px | 0.167 | 0.053 | 0.401 |
| | 8–16 px | 0.507 | 0.304 | 0.753 |
| | 16–32 px | 0.716 | 0.539 | 0.913 |
| | > 32 px | 0.836 | 0.733 | 0.966 |

**Table D.12.** Outcome for very large people, tiling, downscaled SeaDronesSee val (`size_threshold.md`). **Preliminary.** Recall, near miss, partly detected and missed sum to 1 for each row; extra boxes are per person; split is the share of people with two or more boxes inside them.

| Short side (px) | Model | Recall | Near miss | Partly detected | Missed | Extra boxes per person | Split |
|---|---|---|---|---|---|---|---|
| 91–128 | Base | 0.716 | 0.161 | 0.054 | 0.069 | 0.226 | 0.023 |
| | Main | 0.207 | 0.023 | 0.080 | 0.690 | 0.107 | 0.004 |
| 181–256 | Base | 0.506 | 0.228 | 0.215 | 0.051 | 0.506 | 0.076 |
| | Main | 0.000 | 0.013 | 0.076 | 0.911 | 0.101 | 0.013 |
| 256–362 | Base | 0.464 | 0.179 | 0.250 | 0.107 | 0.500 | 0.071 |
| | Main | 0.000 | 0.000 | 0.071 | 0.929 | 1.464 | 0.071 |
| ≥ 362 | Base | 0.382 | 0.176 | 0.382 | 0.059 | 0.853 | 0.206 |
| | Main | 0.000 | 0.000 | 0.529 | 0.471 | 10.706 | 0.412 |

## D.3 Speed on the Edge Device (Section 7.2)

INT8 versus PyTorch on VisDrone test-dev (Section 7.2.1). Maximum recall is almost unchanged, while the number of boxes with confidence 0.25 or above falls from 19,423 (FP16) to 10,940: INT8 compresses confidence downwards.

**Table D.13.** INT8 versus PyTorch, full image at 1280, VisDrone test-dev, IoU 0.5 (`rq2_t4.md`).

| Size group | AP50 PyTorch → INT8 | Operating recall (confidence 0.25) | Maximum recall (any threshold) |
|---|---|---|---|
| < 8 px | 0.241 → 0.223 | 0.217 → 0.108 | 0.477 → 0.461 |
| 8–16 px | 0.623 → 0.592 | 0.572 → 0.407 | 0.853 → 0.834 |
| 16–32 px | 0.823 → 0.808 | 0.783 → 0.664 | 0.951 → 0.945 |
| > 32 px | 0.888 → 0.879 | 0.853 → 0.768 | 0.969 → 0.970 |

The Pareto front plotted in Figure 7.5 (Section 7.2.1).

**Table D.14.** Pareto front of operating recall versus speed. SeaDronesSee val (`rq2_t4.md`); plotted in Figure 7.5.

| Configuration | Frames per second at p95 | Operating recall | AP50 | On the front |
|---|---|---|---|---|
| INT8, full image | 44.58 | 0.443 | 0.470 | yes |
| FP16, full image | 39.90 | 0.468 | 0.457 | yes |
| PyTorch, full image | 18.01 | 0.466 | 0.468 | |
| INT8, downscaled to 10 px | 11.98 | 0.554 | 0.524 | yes |
| FP16, downscaled to 10 px | 11.58 | 0.580 | 0.534 | yes |
| INT8, tiling at original resolution | 9.04 | 0.290 | 0.164 | |
| FP16, tiling at original resolution | 7.50 | 0.372 | 0.234 | |
| PyTorch, downscaled to 10 px | 6.32 | 0.579 | 0.531 | |
| PyTorch, tiling at original resolution | 2.48 | 0.374 | 0.234 | |

## D.4 Confirmation, Position and Delivery (Section 7.3)

Miss rate by altitude plotted in Figure 7.6 (Section 7.3.1).

**Table D.15.** Miss rate by altitude, 2 frames per second, recall by person size (`rq3_altitude.md`). **Simulation.**

| Altitude | Base model | Main model |
|---|---|---|
| 30 m | 0.767 | 0.567 |
| 50 m | 0.567 | 0.033 |
| 80 m | 0.533 | 0.000 |
| 120 m | 0.600 | 0.000 |
| 160 m | 0.967 | 0.000 |
| 200 m | 0.900 | 0.000 |

Why telemetry-based motion compensation breaks under GPS noise (Section 7.3.2).

**Table D.16.** Miss rate by GPS noise, at 50 m (`rq3_cmc_cause.md`). **Simulation.**

| GPS τ | GPS σ | ByteTrack with motion compensation | geo |
|---|---|---|---|
| 5 s | 0.5 m | 0.900 | 0.033 |
| 5 s | 1 m | 1.000 | 0.033 |
| 30 s | 0.5 m | 0.200 | 0.000 |
| 30 s | 1 m | 0.767 | 0.000 |
| 300 s | 0.5 m | 0.033 | 0.000 |
| 300 s | 1 m | 0.033 | 0.000 |

Maximum alert latency with and without probing (Section 7.3.4), including the packet-loss level 0.2 that Table 7.13 leaves out.

![**Figure D.1.** Maximum alert latency with and without link probing in simulation. Latency is the time from creating an alert to the station's acknowledgement of its coordinates; each bar is the mean over 3 seeds of the largest latency in a 60 s flight, with ±1 standard deviation cut at 0. The figure includes the packet-loss level 0.2 that Table 7.13 leaves out. Probing never makes the maximum worse, and helps most when packets are lost often.](figures/fig7_7_latency.png){width=100%}

Scattered versus burst loss at the same average loss rate (Section 7.3.4; 120 s flights and 5 seeds, so not directly comparable with Table 7.13). Without probing, the 30 s burst cells lose 0.080–0.180 of the alerts.

**Table D.17.** Scattered versus burst loss, average loss rate 0.5, with probing (`rq3_burst.md`). **Simulation.**

| Loss pattern | Median latency (s) | Maximum latency (s) | Alerts lost |
|---|---|---|---|
| Scattered 0.5 | 0.850 | 8.400 | 0.000 |
| Bursts bad 10 s / good 10 s | 4.350 | 15.800 | 0.000 |
| Bursts bad 30 s / good 30 s | 19.900 | 44.400 | 0.000 |

![**Figure D.2.** The first 12 alerts on the real sequence v21, in time order. Grouping on ground coordinates, main model, 2 frames per second, N = 3. Each tile is a square crop around the confirmed box (yellow) in the frame where the alert was raised; the title gives the alert number and its time from the start of the sequence. The border shows the kind under the rule of Figure 7.7: first alert of a labelled person, duplicate of an earlier alert for the same person, or false alert matching no labelled person. In this window every false alert is a box on a boat. Frames from SeaDronesSee-MOT (Apache 2.0).](figures/fig7_6_alerts.png){width=100%}

## D.5 Error Analysis and Flight Band (Section 7.5)

Detected people by video on the flood test set.

**Table D.18.** Detected people by video on the flood test set. Confidence 0.25, IoU 0.5. Scale: factor from the original frame to the 1280 input of the full-image pass. Median sizes are short sides of the labelled boxes, in the original frame and at the network input. In brackets: operating recall. Videos are named as in Table 6.3 without the video ID; Base, Main and Main + tiles are the base model, the main model and the main model with tiling; false alarms are those of the main model.

| Video | Frame | Scale | People | Median px, frame | Median px, input | Base | Main | Main + tiles | False alarms / frame |
|---|---|---|---|---|---|---|---|---|---|
| hue | 1080p | 0.667 | 51 | 14.550 | 9.700 | 17 (0.333) | 24 (0.471) | 30 (0.588) | 1.000 |
| hue-short | 1080p, vertical | 0.667 | 35 | 25.970 | 17.313 | 11 (0.314) | 12 (0.343) | 15 (0.429) | 0.348 |
| nidarx | 1080p | 0.667 | 241 | 14.890 | 9.927 | 44 (0.183) | 48 (0.199) | 63 (0.261) | 2.375 |
| sanangelo | 720p | 1.000 | 5 | 47.640 | 47.640 | 0 (0.000) | 0 (0.000) | 0 (0.000) | 0.733 |
| texas | 720p | 1.000 | 21 | 34.810 | 34.810 | 10 (0.476) | 8 (0.381) | 9 (0.429) | 1.133 |
| thainguyen | 480p | 1.499 | 98 | 7.935 | 11.893 | 11 (0.112) | 27 (0.276) | 27 (0.276) | 7.621 |
| vn-tuoitre | 1080p | 0.667 | 5 | 11.550 | 7.700 | 0 (0.000) | 0 (0.000) | 0 (0.000) | 0.250 |
| washington | 1080p | 0.667 | 53 | 35.730 | 23.820 | 17 (0.321) | 5 (0.094) | 6 (0.113) | 0.133 |
| **All 10 videos** | | | 509 | 14.050 | 11.193 | 110 (0.216) | 124 (0.244) | 150 (0.295) | 1.638 |

Flight band of the main model (Figure 7.9).

**Table D.19.** Flight band of the main model by camera and processing, 82° diagonal field of view, nadir view (`flight_band.md`). "Too large below" and "large enough up to" come from the good range of Section 7.1.7 (tiling 6–45 px, full image 8–45 px at the network input). A calculation, not checked on a real flight.

| Camera | Processing | Person | Too large below | Large enough up to | No obstacle | Distribution poles (14 m) | Trees (15 m) | Houses (25 m) | 500 kV towers (66 m) |
|---|---|---|---|---|---|---|---|---|---|
| 4K | Full image at 1280 | 0.5 m | 9.4 m | 52.8 m | 9.4–52.8 m | 24.0–52.8 m | 25.0–52.8 m | 35.0–52.8 m | **no band** |
| 4K | Full image at 1280 | 1.0 m | 18.8 m | 105.6 m | 18.8–105.6 m | 24.0–105.6 m | 25.0–105.6 m | 35.0–105.6 m | 76.0–105.6 m |
| 4K | Tiles of 640 at 1:1 | 0.5 m | 28.2 m | 211.2 m | 28.2–120.0 m | 28.2–120.0 m | 28.2–120.0 m | 35.0–120.0 m | 76.0–120.0 m |
| 4K | Tiles of 640 at 1:1 | 1.0 m | 56.3 m | 422.4 m | 56.3–120.0 m | 56.3–120.0 m | 56.3–120.0 m | 56.3–120.0 m | 76.0–120.0 m |
| 4K | Tiles, downscaled by altitude | 0.5 m | — | 211.2 m | 0.0–120.0 m | 24.0–120.0 m | 25.0–120.0 m | 35.0–120.0 m | 76.0–120.0 m |
| 1080p | Full image at 1280 | 0.5 m | 9.4 m | 52.8 m | 9.4–52.8 m | 24.0–52.8 m | 25.0–52.8 m | 35.0–52.8 m | **no band** |
| 1080p | Tiles of 640 at 1:1 | 0.5 m | 14.1 m | 105.6 m | 14.1–105.6 m | 24.0–105.6 m | 25.0–105.6 m | 35.0–105.6 m | 76.0–105.6 m |
| 1080p | Tiles, downscaled by altitude | 0.5 m | — | 105.6 m | 0.0–105.6 m | 24.0–105.6 m | 25.0–105.6 m | 35.0–105.6 m | 76.0–105.6 m |

**Table D.20.** Main model, people of 8–16 px, by frame resolution. Detected / people = operating recall.

| Size measured | 1080p (5 videos, scale 0.667) | 480p (Thai Nguyen, scale 1.499) |
|---|---|---|
| 8–16 px in the original frame | 24 / 160 = 0.150 | 16 / 41 = 0.390 |
| 8–16 px as seen by the network | 46 / 169 = 0.272 | 19 / 76 = 0.250 |

**Table D.21.** Maximum altitude for a 0.5 m person to reach a given size at the network input.

| Camera | Processing | Scale | Person ≥ 8 px | Person ≥ 16 px |
|---|---|---|---|---|
| 4K (3840×2160) | Full image at 1280 | 0.333 | 52.8 m | 26.4 m |
| 4K | Tiles of 640 at 1:1 | 1.000 | 158.4 m | 79.2 m |
| 1080p | Full image at 1280 | 0.667 | 52.8 m | 26.4 m |
| 1080p | Tiles of 640 at 1:1 | 1.000 | 79.2 m | 39.6 m |
| 720p | Full image or tiles | 1.000 | 52.8 m | 26.4 m |

## D.6 Requirements Verification (Section 7.8)

Statuses: **met** (verified by tests or by the results of Chapter 7), **met in simulation**, **implemented, not evaluated with users**, **partly met** and **not verified**.

**Table D.22.** Verification of the functional requirements (Table 3.2).

| ID | Short name | Status | Evidence |
|--------|------------------|--------------|------------------------------------------|
| FR1 | Video and telemetry input | Met | Telemetry interpolation, DJI `.SRT` parsing and frame timing tests (Chapter 5, Section 5.4); real telemetry of three SeaDronesSee sequences (Section 7.3.2). No DJI flight log of this thesis was available |
| FR2 | Person detection, tiling, altitude-based downscaling | Met | Section 7.1; tiling and box-mapping tests (Section 5.4) |
| FR3 | Pixel-to-GPS mapping and position error | Met, with a limit | Round-trip tests (Section 5.4); the 95% search area contains the real person when GPS is no worse than assumed (Section 7.3.3, simulation). Projection with the gimbal angle is not yet more stable on real video |
| FR4 | Confirmation and alternative tracking | Met | Section 7.3.2, three real sequences and simulation |
| FR5 | Outbox, ordering, retry, link probing | Met | Fault-injection tests (Section 5.4); no alert lost in any outage scenario (Section 7.3.4, simulation) |
| FR6 | Periodic status and trail resend | Met | Status tests (Section 5.4); dispatch screen (Section 7.6) |
| FR7 | Alert intake with acknowledgement and de-duplication | Met | Ground-station API tests (Section 5.4) |
| FR8 | Merging alerts into incidents | Met | Section 7.3.5: duplicates reduced without dropping alerts |
| FR9 | Explainable priority | Implemented, not evaluated with users | Priority tests (Section 5.4); reasons shown on the dispatch screen (Section 5.6) |
| FR10 | Dispatch screen | Met | Section 7.6, Figures 7.11, D.3 and D.4 |
| FR11 | Tag, close and reopen incidents | Met | Ground-station API tests (Section 5.4) |
| FR12 | Rescue-team tools | Implemented, not evaluated with users | GPX export test (Section 5.4); Section 5.6 |
| FR13 | Replay and simulators with a fixed seed | Met | Determinism tests (Section 5.4); Chapter 4, Section 4.8 |
| FR14 | Metrics computed from logs | Met | Hand-computed metric examples (Section 5.4); Chapter 6, Section 6.3 |

**Table D.23.** Verification of the non-functional requirements (Table 3.3).

| ID | Quality | Status | Evidence |
|--------|------------------|--------------|------------------------------------------|
| NFR1 | Accuracy on small people | Partly met | Results are reported by person size throughout Section 7.1, but below about 6–8 px no model detects people reliably, and on the flood test set fine-tuning raised small-person recall without raising AP50 (Section 7.1.1) |
| NFR2 | Throughput on the edge device | Not verified on the target device | On the T4 the selected configuration is above the 8 frames per second ceiling of research question 3 (Table D.14). Weak Jetson devices reach the 2 frames per second of the proposal only by estimate, and fall short of the higher rate needed when flying low (Table 7.9) |
| NFR3 | Robustness to the network | Met in simulation | Fault-injection tests (Section 5.4); no alert lost and no duplicate shown (Section 7.3.4) |
| NFR4 | Bandwidth | Met | Only coordinates and small crops are sent, never video (Chapter 4, Section 4.7) |
| NFR5 | Offline operation | Met | Test that the dispatch page loads nothing from the internet (Section 5.4) |
| NFR6 | Portability | Partly met | The ground station installs and runs without PyTorch (Docker image, Section 5.6); installation on a Jetson was not possible in this work |
| NFR7 | Reproducible results | Met | Provenance file per run, pinned dependencies, hash-locked test set (Sections 5.3 and 5.5); every table of this chapter names its source (Appendix B) |
| NFR8 | Testability | Met | The whole test suite runs without a model, GPU or dataset (Section 5.4) |
| NFR9 | Explainability for operators | Implemented, not evaluated with users | Priority reasons, crops and search areas on the dispatch screen (Section 5.6) |

## D.7 Ground Station Screens

The interface is in Vietnamese for local operators.

![**Figure D.3.** Map after the flight with the ground-truth overlay. The overlay is switched on for illustration only; the official metrics are those of Section 7.3.](figures/fig7_10_dispatch_truth.png){width=100%}

![**Figure D.4.** Dispatch screen during a simulated link outage. The status pill and the UAV card show the lost link and the time since the last message, while alerts wait on board to be resent. Captured from the defence demonstration script (simulated flight over a synthetic flood scene, outage from 60 s to 90 s of flight time); the interface is in Vietnamese for local operators.](figures/fig5_1_dispatch_outage.png){width=100%}
