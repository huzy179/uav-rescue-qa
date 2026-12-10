# Chapter 3. System Requirements and Architecture

> **Draft note (remove in the final document).** New chapter written for the English thesis (decision #21, 21/11/2026), because the Master of Software Engineering programme assesses requirements, design, implementation and quality assurance. Sources: `docs/luan_van/chuong3.md` §3.1, `docs/TECHNICAL.md` §1, 6, 7, 10, 12, `docs/ROADMAP.md` §2–3, `.claude/rules/pipeline.md`. The ISO/IEC 25010 column uses the nine characteristic names of the 2023 edition; the ISO catalogue page confirms the title, edition and number of characteristics, and the names and subcharacteristics were checked on 6/12/2026 against the iso25000.com summary of the standard (the standard itself was not read). Requirements are stated as the system was built; the "Verified by" column points to the chapter that tests or measures each one, and no number appears here unless it comes from `docs/results/`. Figures 3.2 and 3.3 were drawn on 26/11/2026; Section 3.5 (detailed design), Figures 3.1 and 3.4–3.6 and Tables 3.5–3.7 were added on 11/12/2026 from the code at the locked commit (`shared/schema.py`, `edge/alerts.py`, `ground/app.py`, `ground/incidents.py`, `ground/priority.py`, `docker/ground.Dockerfile`, `compose.yaml`).

This chapter states what the system must do and under which constraints, and gives the architecture that satisfies these requirements. Section 3.1 introduces the stakeholders and use cases, Section 3.2 the functional requirements, Section 3.3 the non-functional requirements, Section 3.4 the architecture, Section 3.5 the detailed design (data model, interfaces, behaviour and deployment), and Section 3.6 the main design decisions and their alternatives. The algorithms inside each component are described in Chapter 4, and the implementation and its quality assurance in Chapter 5.

## 3.1 Stakeholders and Usage Scenarios

The system serves four kinds of users.

- **The UAV** (on-board software, no human in the loop): processes the video and telemetry of one aircraft and sends alerts.
- **The ground operator** at the ground station: watches the dispatch screen, inspects alerts, tags and closes incidents.
- **The rescue team** in a boat or on foot: receives the positions of people and an order in which to visit them.
- **The researcher** (in this thesis, the author): replays flights, runs experiments and evaluates the system against labels.

Five scenarios describe how they use the system (Table 3.1).

**Table 3.1.** Use scenarios.

| ID | Scenario | Main actor |
|---|---|---|
| UC1 | During a flight, the UAV detects people, confirms them over several frames, geolocates them and sends alerts; while the link is down, alerts are stored and sent later | UAV |
| UC2 | The operator sees incidents appear on a map with an image crop and a search area, tags each one (in water, on a roof), and closes it as rescued or as a false alarm | Ground operator |
| UC3 | The operator places the boat on the map; the system suggests a visiting order and exports the open incidents as GPX [@topografix_gpx] for a handheld device | Ground operator, rescue team |
| UC4 | Two UAVs see the same person; the ground station merges their alerts into one incident | UAV, ground operator |
| UC5 | The researcher replays a recorded flight with saved detections, simulated flight, simulated network or a simulated edge device, and computes metrics from the logs | Researcher |

Figure 3.1 places the scenarios in a use case diagram. The UAV is drawn as an actor because, from the point of view of the ground station, it is an external system that sends messages; on board it has no human operator.

![**Figure 3.1.** Use case diagram. The UAV's on-board software, the ground operator, the rescue team and the researcher use the system through the scenarios of Table 3.1; the two highlighted use cases on each side are the main flows described below. Storing and forwarding alerts during an outage is part of every alert that is sent.](figures/fig3_0_use_cases.png){width=100%}

The two main use cases are described below as flows of events; the other three follow the same pattern and are covered by the requirements of Section 3.2.

**UC1: detect people and send alerts.** *Precondition:* the UAV is flying with the camera running and telemetry available; the ground station may or may not be reachable.

1. The sampler takes a frame at the configured rate and the telemetry at that frame's timestamp.
2. The detector returns the people boxes in the frame, in original image coordinates.
3. Geolocation converts each box to a ground position with an error estimate.
4. The confirmer adds each position to the nearest group on the ground; a group seen N times within the time window becomes a confirmation, once per group.
5. The UAV builds an alert and an image crop, and writes both to the outbox in one transaction.
6. The outbox sends the coordinates; after the ground station acknowledges them, it sends the crop.

*Alternative flows.* (6a) The link is down: the send fails, the message waits with an increasing delay and nothing is lost; when the link returns, every waiting message is sent in order (Section 3.5.3). (6b) The acknowledgement is lost: the UAV resends, and the ground station stores the alert only once. *Postcondition:* every confirmed person has exactly one alert stored at the ground station, possibly late.

**UC2: monitor and handle incidents.** *Precondition:* the dispatch screen is open at the ground station.

1. When an alert arrives, the station attaches it to an incident and pushes an update to the screen.
2. The screen shows the incident on the map with its search area, crop, estimated number of people and priority, together with the reasons for the priority.
3. The operator inspects the crop and tags the incident as in water or on a roof; the priority and the order of the list change.
4. The rescue team visits the incident; the operator closes it as resolved, or as a false alarm if nobody is there.

*Alternative flows.* (1a) The crop has not arrived yet: the incident is shown without an image and the image appears when it arrives. (2a) A UAV goes silent: its card shows how long ago its last status arrived. (4a) A closed incident is reopened by the operator. *Postcondition:* every alert belongs to one incident, and every incident is open, resolved or a false alarm.

## 3.2 Functional Requirements

**Table 3.2.** Functional requirements by component.

| ID | Requirement | Component | Verified by |
|---|---|---|---|
| FR1 | Read 4K video or a folder of frames together with telemetry (CSV or DJI `.SRT`) and sample frames at a configurable rate, with the telemetry interpolated to each frame's timestamp | UAV | Ch. 5 (tests) |
| FR2 | Detect people with YOLO26 [@ultralytics2026yolo26] either on the whole frame or on tiles processed in one batch, merge duplicate boxes across tiles, and optionally downscale the frame according to flight altitude | UAV | Ch. 7, RQ1 |
| FR3 | Map each detection from pixel to GPS coordinates and back, for a nadir or tilted camera, and estimate a position error | UAV | Ch. 5 (round-trip tests), Ch. 7, RQ3c |
| FR4 | Confirm a person only after N detections within a time window, issue one alert per person, and offer image-space tracking (ByteTrack [@zhang2022bytetrack], with or without telemetry-based motion compensation) as alternatives | UAV | Ch. 7, RQ3b |
| FR5 | Store every alert on disk before sending; send coordinates before the image crop; retry with exponential backoff; probe the link to resume quickly after an outage | UAV | Ch. 5 (outbox tests), Ch. 7, RQ3d |
| FR6 | Send a periodic status message (position, camera footprint, achieved frame rate, pending alerts) and resend the flight trail missed during an outage | UAV | Ch. 5 |
| FR7 | Accept alerts and crops over HTTP, acknowledge each message, and ignore duplicates | Ground station | Ch. 5 (API tests) |
| FR8 | Merge alerts from one or several UAVs into incidents by distance and time | Ground station | Ch. 7, RQ3e |
| FR9 | Score each incident's priority with an explainable rule (operator tag, confidence, number of UAVs, nearby incidents, waiting time) and show the reasons | Ground station | Ch. 5 |
| FR10 | Show a dispatch screen: map with UAV positions, current camera footprint, area already scanned, incidents with search areas and crops, and a warning when a UAV goes silent | Ground station | Ch. 7, Section 7.6 |
| FR11 | Let the operator tag, close and reopen incidents | Ground station | Ch. 5 (API tests) |
| FR12 | For the rescue team: distance, bearing and travel time from the boat to each incident, a suggested visiting order, copyable coordinates and a GPX export | Ground station | Ch. 5 |
| FR13 | Replay saved detections instead of running the model, and simulate flight, network and edge-device timing with a fixed seed | Evaluation tools | Ch. 4, Section 4.8 |
| FR14 | Compute all metrics afterwards from the logs: AP and recall by person size, paired comparisons, system metrics of research question 3 | Evaluation tools | Ch. 6 |

## 3.3 Non-Functional Requirements

**Table 3.3.** Non-functional requirements.

| ID | Quality | ISO/IEC 25010 | Requirement | How it is met | Verified by |
|---------|-----------------|------------------|---------------------|---------------------|--------------|
| NFR1 | Accuracy on small people | Functional suitability | Keep native resolution for people of a few pixels; report results by person size | Tiling, altitude-based downscaling, fine-tuning | Ch. 7, RQ1 |
| NFR2 | Throughput on the edge device | Performance efficiency | Process about 2 frames per second on the target device (proposal) | TensorRT FP16 [@nvidia2026tensorrt], batched tiles, altitude-based downscaling, GPU resizing | Ch. 7, RQ2 (measured on a T4; Jetson estimated) |
| NFR3 | Robustness to the network | Reliability | No alert is lost during an outage; the ground station never shows a duplicate | Outbox [@richardson_outbox] in SQLite [@hipp_sqlite], at-least-once delivery with de-duplication by message ID | Ch. 5 (tests), Ch. 7, RQ3d |
| NFR4 | Bandwidth | Performance efficiency | Send only small messages; never stream video to the ground | Coordinates first, then a small JPEG crop | Ch. 4, Section 4.7 |
| NFR5 | Offline operation | Reliability | The ground station works without internet | Bundled map library, cached map tiles | Ch. 5 (test that the page loads nothing from the internet) |
| NFR6 | Portability | Flexibility | The on-board part installs on an NVIDIA Jetson [@nvidia_jetson_orin]; the ground part installs without PyTorch | Separate install groups; the two parts share only one message schema | Ch. 5 |
| NFR7 | Reproducible results | Maintainability | Re-running the same data gives the same result; every number in the thesis can be traced to a run | Time taken from frame timestamps, fixed seeds, a provenance file per run, pinned dependencies, hash-locked test set | Ch. 5 |
| NFR8 | Testability | Maintainability | Every component can be tested without a model, GPU or dataset | Each component behind an interface with a fake implementation | Ch. 5 |
| NFR9 | Explainability for operators | Interaction capability | Every priority and every alert can be explained to the operator | Rule-based priority with reasons; crops and search areas shown | Ch. 4, Section 4.7 |

The third column places each requirement in the product quality model of ISO/IEC 25010 [@iso2023_25010], so that the requirements can be read against a common vocabulary. Six of the nine characteristics are covered; compatibility, security and safety are not stated as requirements of this prototype. In particular, the link between the UAV and the ground station is neither authenticated nor encrypted, which a deployment would have to add (Section 8.3).

NFR2 is the requirement the thesis cannot fully verify, because no Jetson device was available; Section 7.2 reports measured speed on a T4 GPU and estimates for Jetson devices, both labelled as such. Chapter 7, Section 7.8 states for every requirement of Tables 3.2 and 3.3 whether it is met and where the evidence is.

## 3.4 Architecture

The system has two sides connected by an unreliable link (Figure 3.2).

**On the UAV (edge device)**, each sampled frame passes through five stages:

1. **Sampling:** take a frame from the video and the telemetry at that exact time.
2. **Detection:** cut the frame into tiles, run YOLO26 on all tiles in one batch, merge duplicate boxes.
3. **Geolocation:** convert each box to a GPS position on the ground.
4. **Confirmation:** group detections by ground position over several frames; a position seen N times within a time window becomes an alert, once per person.
5. **Delivery:** write the alert to an on-disk queue (outbox) and send the coordinates first and the image crop later, retrying on failure.

**At the ground station**, alerts are merged into incidents, prioritised and shown on a map for the operator and the rescue team.

![**Figure 3.2.** Two-sided architecture. On the UAV, five stages turn video and telemetry into alerts stored in an outbox; over an unreliable link, the ground station stores alerts, merges them into incidents, ranks them and shows them on the dispatch screen. Stages 1 and 2 have altitude-based options that are off by default.](figures/fig3_1_architecture.png){width=100%}

![**Figure 3.3.** Packages and their imports. The arrows are measured from the import statements in the code. `edge/` and `ground/` depend on `shared/` and never on each other; the dashed imports exist only in the main loop, for replaying flights and drawing the saved video.](figures/fig3_2_packages.png){width=100%}

**Table 3.4.** Components and responsibilities.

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

**Interfaces between the sides.** The UAV and the ground station share only a message schema (alert, crop, UAV status), each message carrying a schema version. Alerts are sent with an HTTP `POST`; a `200` response carrying the message ID is the acknowledgement. Because an acknowledgement can be lost and the message resent, delivery is at least once; the ground station makes it exactly once in effect by ignoring a message ID it has already stored. Status messages bypass the outbox: an old status is worthless, so a lost one is simply replaced by the next.

## 3.5 Detailed Design

This section refines the architecture into the data each side stores and exchanges, the interface of the ground station, the behaviour of an alert from the UAV to the screen, and the deployment of the two sides. The names are those of the code.

### 3.5.1 Data Model

The UAV and the ground station share one module of message types (`shared/schema.py`), validated on both sides. Table 3.5 lists the three messages that cross the link.

**Table 3.5.** Messages between the UAV and the ground station.

| Message | Main fields | Sent | Delivery |
|---|---|---|---|
| Alert (coordinates) | schema version, alert ID (`<UAV ID>-<sequence number>`), UAV ID, time on the flight clock, latitude, longitude, position error (1σ, m), altitude, cluster ID, confidence, number of frames that confirmed it, box in the image, model name, estimated number of people | Once per confirmed person; a few hundred bytes | Outbox, at least once, acknowledged by message ID |
| Alert crop | alert ID, 256 × 256 px JPEG in Base64 | After the coordinates of the same alert are acknowledged | Outbox, at least once |
| UAV status | UAV ID, sequence number, time, position, altitude, heading, speed, camera footprint (four ground corners), achieved frame rate, pending messages, number of alerts, device profile, whether telemetry is real, trail points missed during an outage | Every few seconds when enabled | Sent once and never resent; the next status replaces it and carries the missed trail |

IDs are restricted to letters, digits, "_", "." and "-", so that they are safe in a URL and in the page. Time is always the flight clock taken from frame timestamps (NFR7); the ground station records its own wall-clock time only as the moment of receipt.

Table 3.6 lists what each side stores. Both sides use SQLite [@hipp_sqlite] in write-ahead-log mode, so that a reader does not block a writer.

**Table 3.6.** Stored data on each side.

| Side | Table or store | Content | Key and rules |
|---|---|---|---|
| UAV | `outbox` | one row per message: message ID, alert ID, kind (coordinates or crop), priority, JSON payload, status, attempts, next try time, creation time, acknowledgement time | Message ID `<alert ID>:coords` or `<alert ID>:crop`; inserting an existing ID is ignored; rows are never deleted |
| UAV | JSONL logs | one file per stage (detections, confirmations, alerts, sends, statuses sent, timings) and the configuration of the run | Append-only; all metrics are computed from them afterwards |
| Ground | `alerts` | every field of the alert message, the incident it belongs to and the time of receipt | Alert ID is the primary key: a resent alert is ignored |
| Ground | `incidents` | position (mean of its alerts), smallest position error, first and last time, number of alerts, UAV IDs, estimated number of people, status, tag | Status is open, resolved or false alarm; tag is none, in water or on a roof |
| Ground | `crops` | JPEG image and time of receipt | Alert ID is the primary key; a crop for an unknown alert is refused |
| Ground | UAV states (memory) | latest status, flight trail and camera footprints of each UAV, at most 7200 points each | Rebuilt from the next status messages after a restart |

### 3.5.2 Ground Station Interface

The ground station is an HTTP service (FastAPI); Table 3.7 lists its endpoints. The first three are used by the UAV, the others by the dispatch screen and the rescue team; the last two exist only for evaluation and demonstration.

**Table 3.7.** Endpoints of the ground station.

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

### 3.5.3 Behaviour

Figure 3.4 follows one alert from the confirmer on the UAV to the dispatch screen, in three situations: a working link, a link outage, and a lost acknowledgement. The order of the steps is that of the code: the alert is stored before it is sent, the crop waits for the acknowledgement of the coordinates, and the station stores the alert and updates the incident in one transaction before it acknowledges. The algorithms behind these steps (retry delays, link probing, the merging rule) are given in Chapter 4, Section 4.7.

![**Figure 3.4.** Sequence of one alert. With the link up, the coordinates are acknowledged before the crop is sent, and the screen is told of the change by a Server-Sent Event. With the link down, sends fail, later alerts wait in the outbox, and a probe every 2 s detects the return of the link, after which every waiting message is sent. When an acknowledgement is lost, the UAV resends and the station ignores the duplicate.](figures/fig3_4_sequence.png){width=100%}

Figure 3.5 gives the life cycle of the two objects that carry state: a message in the outbox and an incident at the ground station. A message is either pending or acknowledged; a failure only changes when it is tried next. An incident is open, resolved or a false alarm, and the operator can reopen a closed incident. The merging rule looks only at distance and time, not at the status: an alert that arrives near a closed incident joins it, and the incident stays closed. This keeps one person from appearing twice after being rescued, but it also means that a person found near a closed incident is not brought back to the operator's attention by itself; Chapter 8, Section 8.3 lists this as a limitation.

![**Figure 3.5.** State diagrams. (a) A message in the UAV outbox stays pending until it is acknowledged; a failed send increases its waiting time, a failed probe does not, and a crop can be sent only after its coordinates are acknowledged. (b) An incident is opened by an alert with no incident within reach, grows with each new alert, and is closed as resolved or as a false alarm by the operator, who can also reopen it.](figures/fig3_5_states.png){width=100%}

### 3.5.4 Deployment

Figure 3.6 shows where each part runs. The on-board part is a Python program installed with the `edge` dependency group on an NVIDIA Jetson [@nvidia_jetson_orin], with a TensorRT engine built on the device; the ground station is a Docker image with only the `ground` dependency group (FastAPI and uvicorn, without PyTorch or OpenCV), its SQLite file on a mounted volume, and the dispatch screen in a browser on the same laptop. The two communicate only by HTTP over the radio link. The rescue team receives a GPX file or coordinates by phone; it needs no software from this system. Training and speed measurement run on Kaggle at a fixed commit (Chapter 5, Section 5.7).

![**Figure 3.6.** Deployment. The UAV runs the five-stage pipeline with its outbox and logs; the ground station runs the HTTP service, its database, the map tile cache and the dispatch screen, without internet access. The Jetson is the target device; no real device was used in this work, so its timing is estimated (Section 7.2).](figures/fig3_6_deployment.png){width=100%}

## 3.6 Design Decisions

**Table 3.8.** Main design decisions, alternatives and reasons.

| Decision | Alternative considered | Reason |
|---|---|---|
| Process on board and send only alerts | Stream video to the ground and process there | The link in a flood area cannot carry 4K video and drops for tens of seconds (NFR3, NFR4) |
| Confirm on ground coordinates | Image-space tracking (ByteTrack) | At a few processed frames per second a person moves hundreds of pixels between frames; image-space association breaks (Section 7.3.2) |
| Batched tiling written for this system | SAHI [@akyon2022sahi], which runs tiles one by one | One batch per frame suits the GPU and a TensorRT engine with a fixed tile size |
| Outbox in SQLite with HTTP | A message broker [e.g. MQTT with QoS 1; @oasis2019mqtt] | Same at-least-once guarantee without an extra service to run on board |
| Rule-based priority | A learned priority model | No real rescue data to learn from; the operator must understand each score (NFR9) |
| Time from frame timestamps | Wall-clock time | Replays and simulations give identical results and can run faster than real time (NFR7) |
| Metrics computed from logs afterwards | Metrics computed inside the pipeline | A metric can be changed without re-running the pipeline; the pipeline stays simple |
| Every component behind an interface with a fake | Direct use of the model and network | The whole system can be tested and simulated without a GPU, a model or a network (NFR8) |

## Chapter Summary

The system serves four kinds of users through five use cases, of which detecting and sending alerts and handling incidents are described as flows of events. Fourteen functional requirements cover detection, geolocation, confirmation, delivery, the ground station and the evaluation tools; nine non-functional requirements cover accuracy on small people, throughput on a weak device, robustness to an unreliable network, offline operation, portability, reproducibility, testability and explainability. The architecture separates the UAV side from the ground station, connects them only through a versioned message schema over an at-least-once link, and places every component behind an interface with a fake implementation. The detailed design fixes three messages, an outbox on the UAV and three tables at the ground station, a small HTTP interface, the life cycles of a message and of an incident, and a deployment in which the ground station runs offline in a container. Chapter 4 describes the algorithms inside these components.
