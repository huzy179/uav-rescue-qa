# Appendix E. Detailed Design

> **Draft note (remove in the final document).** Detailed design moved here from Chapter 3 when the thesis was shortened; tables and figures are unchanged. Written from the code at the locked commit (`shared/schema.py`, `edge/alerts.py`, `ground/app.py`, `ground/incidents.py`, `ground/priority.py`, `docker/ground.Dockerfile`, `compose.yaml`).

This appendix refines the architecture of Chapter 3 into components, the data each side stores and exchanges, the interface of the ground station, the life cycles of the objects that carry state, and the deployment. The names are those of the code.

## E.1 Components

![**Figure E.1.** Packages and their imports. The arrows are measured from the import statements in the code. `edge/` and `ground/` depend on `shared/` and never on each other; the dashed imports exist only in the main loop, for replaying flights and drawing the saved video.](figures/fig3_2_packages.png){width=100%}

**Table E.1.** Components and responsibilities.

| Package | Component | Responsibility |
|---|---|---|
| `edge/` | Sampler, telemetry source | Timed frames; telemetry from CSV or DJI `.SRT`, interpolated in time |
| | Detector | Full-frame or batched tiled YOLO26 inference, box merging, altitude-based downscaling; the only module that imports the detection library |
| | Geolocation | Pixel ↔ GPS mapping, camera footprint, expected person size from altitude |
| | Confirmer | Ground-plane grouping, or ByteTrack with or without motion compensation |
| | Outbox and transport | SQLite queue, HTTP transport, retries and link probing |
| | Main loop | Wires the components together and writes logs; contains no logic of its own |
| `ground/` | API and storage | Receives alerts, crops and status; SQLite tables for alerts, crops and incidents |
| | Incident merging, priority | Pure functions for merging alerts and scoring incidents |
| | Dispatch screen | Map, UAV cards, incident list, rescue-team tools |
| `shared/` | Schema, configuration, provenance | Message types shared by both sides, YAML configuration, run provenance |
| `sim/` | Flight, scenario, network | Simulated flights and people, detectors with a given recall, lossy network with outages |
| `eval/` | Metrics | Accuracy by size, bootstrap, system metrics, timing summaries |

## E.2 Data Model

The UAV and the ground station share one module of message types, validated on both sides (Table E.2). IDs are restricted to letters, digits, "_", "." and "-", so that they are safe in a URL and in the page. Time is always the flight clock taken from frame timestamps; the ground station records its own wall-clock time only as the moment of receipt.

**Table E.2.** Messages between the UAV and the ground station.

| Message | Main fields | Sent | Delivery |
|---|---|---|---|
| Alert (coordinates) | schema version, alert ID (`<UAV ID>-<sequence number>`), UAV ID, time on the flight clock, latitude, longitude, position error (1σ, m), altitude, cluster ID, confidence, number of frames that confirmed it, box in the image, model name, estimated number of people | Once per confirmed person; a few hundred bytes | Outbox, at least once, acknowledged by message ID |
| Alert crop | alert ID, 256 × 256 px JPEG in Base64 | After the coordinates of the same alert are acknowledged | Outbox, at least once |
| UAV status | UAV ID, sequence number, time, position, altitude, heading, speed, camera footprint (four ground corners), achieved frame rate, pending messages, number of alerts, device profile, whether telemetry is real, trail points missed during an outage | Every few seconds when enabled | Sent once and never resent; the next status replaces it and carries the missed trail |

Both sides use SQLite [@hipp_sqlite] in write-ahead-log mode, so that a reader does not block a writer (Table E.3).

**Table E.3.** Stored data on each side.

| Side | Table or store | Content | Key and rules |
|---|---|---|---|
| UAV | `outbox` | one row per message: message ID, alert ID, kind (coordinates or crop), priority, JSON payload, status, attempts, next try time, creation time, acknowledgement time | Message ID `<alert ID>:coords` or `<alert ID>:crop`; inserting an existing ID is ignored; rows are never deleted |
| UAV | JSONL logs | one file per stage (detections, confirmations, alerts, sends, statuses sent, timings) and the configuration of the run | Append-only; all metrics are computed from them afterwards |
| Ground | `alerts` | every field of the alert message, the incident it belongs to and the time of receipt | Alert ID is the primary key: a resent alert is ignored |
| Ground | `incidents` | position (mean of its alerts), smallest position error, first and last time, number of alerts, UAV IDs, estimated number of people, status, tag | Status is open, resolved or false alarm; tag is none, in water or on a roof |
| Ground | `crops` | JPEG image and time of receipt | Alert ID is the primary key; a crop for an unknown alert is refused |
| Ground | UAV states (memory) | latest status, flight trail and camera footprints of each UAV, at most 7200 points each | Rebuilt from the next status messages after a restart |

## E.3 Ground Station Interface

The ground station is an HTTP service (FastAPI). The first three endpoints are used by the UAV, the others by the dispatch screen and the rescue team; the last two exist only for evaluation and demonstration.

**Table E.4.** Endpoints of the ground station.

| Method and path | Used by | Purpose | Response |
|---|---|---|---|
| `POST /api/alerts` | UAV | Store an alert and attach it to an incident in one transaction | `200` with the acknowledgement `<alert ID>:coords`, also for a duplicate |
| `POST /api/alerts/{id}/crop` | UAV | Store the crop of an alert | `200` with `<alert ID>:crop`; `409` if the coordinates have not arrived; `400` for an invalid image |
| `POST /api/uav/state` | UAV | Update the UAV's position, footprint and trail | `200` with `<UAV ID>:state:<sequence>`; an older status is acknowledged but not applied |
| `GET /api/incidents` | Dispatch screen | Incidents in decreasing priority, each with score, reasons and alerts; closed incidents last | JSON list |
| `PATCH /api/incidents/{id}` | Dispatch screen | Set the status (open, resolved, false alarm) or the tag | `400` for an unknown status or tag |
| `GET /api/alerts`, `GET /api/alerts/{id}/crop` | Dispatch screen | Alerts, newest first; the JPEG of one alert | JSON list; image |
| `GET /api/uavs` | Dispatch screen | Every UAV with its latest status, seconds since it was received, trail and scanned area | JSON |
| `GET /api/stream` | Dispatch screen | Server-Sent Events: an "update" event whenever alerts, crops or incidents change | Event stream |
| `GET /tiles/{layer}/{z}/{x}/{y}` | Dispatch screen | Map tile from the disk cache, fetched once if the internet is available | Image; `404` offline and not cached |
| `GET /api/incidents.gpx` | Rescue team | Open incidents as GPX [@topografix_gpx] waypoints in priority order | GPX file |
| `POST /api/reset`, `POST`/`GET /api/truth` | Evaluation and demonstration | Start a new run; load or read the ground-truth overlay | JSON |

## E.4 Behaviour

A message in the outbox is either pending or acknowledged; a failure only changes when it is tried next. An incident is open, resolved or a false alarm, and the operator can reopen a closed incident. The merging rule looks only at distance and time, not at the status: an alert near a closed incident joins it and the incident stays closed, which keeps one person from appearing twice after being rescued but means that a second person found there is not brought back to the operator's attention by itself (Section 8.3).

![**Figure E.2.** State diagrams. (a) A message in the UAV outbox stays pending until it is acknowledged; a failed send increases its waiting time, a failed probe does not, and a crop can be sent only after its coordinates are acknowledged. (b) An incident is opened by an alert with no incident within reach, grows with each new alert, and is closed as resolved or as a false alarm by the operator, who can also reopen it.](figures/fig3_5_states.png){width=100%}

## E.5 Deployment

The on-board part is a Python program installed with the `edge` dependency group on an NVIDIA Jetson [@nvidia_jetson_orin], with a TensorRT engine built on the device; the ground station is a Docker image with only the `ground` dependency group (no PyTorch or OpenCV), its SQLite file on a mounted volume, and the dispatch screen in a browser on the same laptop. The two communicate only by HTTP over the radio link; the rescue team receives a GPX file or coordinates by phone.

![**Figure E.3.** Deployment. The UAV runs the five-stage pipeline with its outbox and logs; the ground station runs the HTTP service, its database, the map tile cache and the dispatch screen, without internet access. The Jetson is the target device; no real device was used in this work, so its timing is estimated (Section 7.2).](figures/fig3_6_deployment.png){width=100%}

## E.6 Code and Tests

**Table E.5.** Packages, number of Python files and lines of code (`runs/qa/code_lines.csv`).

| Package | Role | Files | Lines |
|---|---|---|---|
| `edge/` | On-board pipeline | 13 | 2217 |
| `ground/` | Ground station | 4 | 567 |
| `shared/` | Message schema, configuration, provenance | 4 | 235 |
| `sim/` | Flight, scenario and network simulators | 7 | 944 |
| `eval/` | Metrics computed from logs | 22 | 3053 |
| `tools/` | Data conversion and checks | 26 | 3251 |
| `scripts/` | Experiment runners | 7 | 931 |
| `console/` | Experiment console (web) | 9 | 1414 |
| `training/` | Fine-tuning entry point | 1 | 193 |
| `tests/` | Automated tests | 46 | 3316 |

**Table E.6.** Test files by component, with the number of tests in each (`runs/qa/pytest.xml`; selected files).

| Component | Test file (tests) | What is checked |
|---|---|---|
| Geolocation | `test_georef` (79) | Pixel → GPS → pixel round trips for nadir and tilted cameras, hand-computed examples, footprint, error propagation |
| Confirmation | `test_confirm` (15), `test_track_confirm_eval` (3) | Ground-plane grouping on scripted detection sequences; ByteTrack [@zhang2022bytetrack] on hand-built scenes |
| Delivery | `test_alerts` (10), `test_status` (7) | No alert lost and none duplicated across an outage; coordinates before crops; status trail resent after an outage |
| Telemetry, sampling | `test_telemetry` (10), `test_sampler_fps` (1) | Interpolation of angles along the shortest path, DJI `.SRT` parsing, frame timing |
| Detector | `test_detector` (5), `test_gpu_resize` (10), `test_tile_cache` (5) | Tiling and box mapping back to the original frame; GPU resizing close to OpenCV; options off give identical results |
| Ground station | `test_ground` (15), `test_priority` (3) | Duplicate alerts stored once, crop requires coordinates, unsafe input rejected, incident merging, offline map, GPX export |
| Metrics | `test_metrics` (8), `test_rq3` (12) | AP against a hand-computed example, size bins, ignore regions, bin-edge rounding, paired and cluster bootstrap, system metrics on a hand example |
| Simulation | `test_sim_scenario` (7), `test_device_sim` (8), `test_render` (4) | Simulated detection rates, GPS noise statistics, device busy time and dropped frames |
| Data tools | `test_convert_cvat` (7), `test_extract_frames` (8), `test_check_leakage` (1), `test_relabel_agreement` (2) | Label conversion rejects unknown labels, frame selection, leakage detection, annotator agreement |
