# Chapter 3. System Requirements and Architecture

> **Draft note (remove in the final document).** New chapter written for the English thesis (decision #21), because the Master of Software Engineering programme assesses requirements, design, implementation and quality assurance. Sources: `docs/luan_van/chuong3.md` §3.1, `docs/TECHNICAL.md` §1, 6, 7, 10, 12, `docs/ROADMAP.md` §2–3, `.claude/rules/pipeline.md`. The ISO/IEC 25010 column uses the nine characteristic names of the 2023 edition, checked against the iso25000.com summary (the standard itself was not read). Shortened for length: the detailed design (data model, interface, state diagrams, deployment) is in Appendix E.

This chapter states what the system must do and under which constraints, and gives the architecture that satisfies these requirements: stakeholders and use cases (3.1), functional (3.2) and non-functional requirements (3.3), the architecture (3.4) and the main design decisions (3.5). The detailed design is in Appendix E, the algorithms in Chapter 4, and the implementation in Chapter 5.

## 3.1 Stakeholders and Usage Scenarios

The system serves four kinds of users: **the UAV** (on-board software, no human in the loop), **the ground operator** who watches the dispatch screen and handles incidents, **the rescue team** in a boat or on foot, and **the researcher** who replays flights and evaluates the system. Five scenarios describe how they use it (Table 3.1, Figure 3.1).

**Table 3.1.** Use scenarios.

| ID | Scenario | Main actor |
|---|---|---|
| UC1 | During a flight, the UAV detects people, confirms them over several frames, geolocates them and sends alerts; while the link is down, alerts are stored and sent later | UAV |
| UC2 | The operator sees incidents appear on a map with an image crop and a search area, tags each one (in water, on a roof), and closes it as rescued or as a false alarm | Ground operator |
| UC3 | The operator places the boat on the map; the system suggests a visiting order and exports the open incidents as GPX [@topografix_gpx] for a handheld device | Ground operator, rescue team |
| UC4 | Two UAVs see the same person; the ground station merges their alerts into one incident | UAV, ground operator |
| UC5 | The researcher replays a recorded flight with saved detections, simulated flight, simulated network or a simulated edge device, and computes metrics from the logs | Researcher |

![**Figure 3.1.** Use case diagram. The UAV's on-board software, the ground operator, the rescue team and the researcher use the system through the scenarios of Table 3.1; the two highlighted use cases on each side are the main flows described below. Storing and forwarding alerts during an outage is part of every alert that is sent.](figures/fig3_0_use_cases.png){width=100%}

**UC1: detect people and send alerts.** The sampler takes a frame and the telemetry at its timestamp; the detector returns people boxes; geolocation converts each box to a ground position with an error estimate; the confirmer raises a confirmation once a ground position has been seen N times within a time window; the alert and an image crop are written to the outbox in one transaction; the coordinates are sent and, once acknowledged, the crop. *Alternative flows:* when the link is down, messages wait with an increasing delay and nothing is lost; when an acknowledgement is lost, the UAV resends and the station stores the alert only once. *Postcondition:* every confirmed person has exactly one alert stored at the ground station, possibly late.

**UC2: monitor and handle incidents.** Each arriving alert is attached to an incident and pushed to the screen with its search area, crop, estimated number of people and priority with reasons; the operator inspects the crop, tags the incident (in water, on a roof), and closes it as resolved or as a false alarm after the rescue team's visit. *Postcondition:* every alert belongs to one incident, and every incident is open, resolved or a false alarm.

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

The ISO/IEC 25010 column [@iso2023_25010] places each requirement in a common quality vocabulary; six of the nine characteristics are covered, while compatibility, security and safety are not requirements of this prototype. In particular, the link between the UAV and the ground station is neither authenticated nor encrypted (Section 8.3). NFR2 cannot be fully verified without a Jetson; Section 7.8 states for every requirement whether it is met and where the evidence is.

## 3.4 Architecture

The system has two sides connected by an unreliable link (Figure 3.2). **On the UAV**, each sampled frame passes through five stages: sampling (a frame and the telemetry at that time), detection (batched tiles, merged boxes), geolocation (each box to a ground position), confirmation (grouping on the ground over several frames) and delivery (an on-disk outbox that sends coordinates first and the crop later, retrying on failure). **At the ground station**, alerts are merged into incidents, prioritised and shown on a map for the operator and the rescue team.

![**Figure 3.2.** Two-sided architecture. On the UAV, five stages turn video and telemetry into alerts stored in an outbox; over an unreliable link, the ground station stores alerts, merges them into incidents, ranks them and shows them on the dispatch screen. Stages 1 and 2 have altitude-based options that are off by default.](figures/fig3_1_architecture.png){width=100%}

The code is split into `edge/`, `ground/` and `shared/`, plus `sim/` and `eval/` for evaluation; `edge/` and `ground/` depend on `shared/` and never on each other, and only the detector module imports the detection library (Appendix E). **The two sides share only a message schema** (alert, crop, UAV status), each message carrying a schema version. Alerts are sent with an HTTP `POST`; a `200` response carrying the message ID is the acknowledgement. Delivery is at least once, and the station makes it exactly once in effect by ignoring message IDs it already has. Status messages bypass the outbox: an old status is worthless, so a lost one is simply replaced by the next.

Figure 3.3 follows one alert from the confirmer to the dispatch screen in three situations: a working link, an outage, and a lost acknowledgement. The alert is stored before it is sent, the crop waits for the acknowledgement of the coordinates, and the station stores the alert and updates the incident in one transaction before acknowledging.

![**Figure 3.3.** Sequence of one alert. With the link up, the coordinates are acknowledged before the crop is sent, and the screen is told of the change by a Server-Sent Event. With the link down, sends fail, later alerts wait in the outbox, and a probe every 2 s detects the return of the link, after which every waiting message is sent. When an acknowledgement is lost, the UAV resends and the station ignores the duplicate.](figures/fig3_4_sequence.png){width=100%}

## 3.5 Design Decisions

**Table 3.4.** Main design decisions, alternatives and reasons.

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

The system serves four kinds of users through five use cases. Fourteen functional requirements cover detection, geolocation, confirmation, delivery, the ground station and the evaluation tools; nine non-functional requirements cover accuracy on small people, throughput on a weak device, robustness to an unreliable network, offline operation, portability, reproducibility, testability and explainability. The architecture separates the UAV from the ground station, connects them only through a versioned message schema over an at-least-once link, and places every component behind an interface with a fake implementation. Chapter 4 describes the algorithms inside these components.
