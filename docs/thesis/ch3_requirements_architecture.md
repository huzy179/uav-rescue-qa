# Chapter 3. System Requirements and Architecture

> **Draft note (remove in the final document).** Written for the English thesis (decision #21). Sources: `docs/TECHNICAL.md` §1, 6, 7, 10, 12, `docs/ROADMAP.md` §2–3, `.claude/rules/pipeline.md`. ISO/IEC 25010 names follow the 2023 edition (checked against the iso25000.com summary). Halved for length: the former Appendix E (detailed design) is folded into Section 3.3; use case, sequence, state and deployment diagrams were dropped.

## 3.1 Stakeholders and Usage Scenarios

The system serves **the UAV** (on-board software), **the ground operator** who watches the dispatch screen, **the rescue team** in a boat or on foot, and **the researcher** who replays flights and evaluates the system (Table 3.1).

**Table 3.1.** Use scenarios.

| ID | Scenario | Main actor |
|--------|--------------------------------------------------------------------------|------------------|
| UC1 | During a flight, the UAV detects people, confirms them over several frames, geolocates them and sends alerts; during an outage, alerts are stored and sent later | UAV |
| UC2 | The operator sees incidents on a map with a crop and a search area, tags each one and closes it as rescued or as a false alarm | Ground operator |
| UC3 | The system suggests a visiting order from the boat and exports open incidents as GPX [@topografix_gpx] | Rescue team |
| UC4 | Two UAVs see the same person; the ground station merges their alerts into one incident | UAV, operator |
| UC5 | The researcher replays a flight with saved detections or simulated flight, network or device, and computes metrics from the logs | Researcher |

In the main flow (UC1) the sampler takes a frame and the telemetry at its timestamp; the detector returns boxes; geolocation converts each box to a ground position with an error estimate; the confirmer alerts once a position has been seen N times within a window; the alert and a crop are written to the outbox in one transaction and sent, coordinates first. *Postcondition:* every confirmed person has exactly one alert stored at the ground station, possibly late.

## 3.2 Requirements

**Table 3.2.** Functional requirements.

| ID | Requirement | Component |
|---------|-------------------------------------------------------------------------|------------------|
| FR1 | Read 4K video or frames with telemetry (CSV or DJI `.SRT`) and sample frames at a configurable rate | UAV |
| FR2 | Detect people on the whole frame or on batched tiles, optionally downscaling the frame by altitude | UAV |
| FR3 | Map each detection between pixel and GPS coordinates and estimate a position error | UAV |
| FR4 | Confirm a person after N detections within a window, one alert per person; offer ByteTrack as an alternative | UAV |
| FR5 | Store every alert before sending; coordinates before crop; retry with backoff; probe the link after an outage | UAV |
| FR6 | Send periodic status (position, footprint, frame rate, pending alerts) and resend the trail missed during an outage | UAV |
| FR7 | Accept alerts and crops over HTTP, acknowledge each message, ignore duplicates | Ground station |
| FR8 | Merge alerts from one or several UAVs into incidents by distance and time | Ground station |
| FR9 | Score incident priority with an explainable rule and show the reasons | Ground station |
| FR10 | Show a dispatch screen with UAVs, footprint, scanned area, incidents, search areas and crops | Ground station |
| FR11 | Let the operator tag, close and reopen incidents | Ground station |
| FR12 | Give the rescue team distance, bearing, a visiting order and a GPX export | Ground station |
| FR13 | Replay saved detections and simulate flight, network and device timing with a fixed seed | Evaluation |
| FR14 | Compute all metrics afterwards from the logs | Evaluation |

**Table 3.3.** Non-functional requirements, with the ISO/IEC 25010 characteristic [@iso2023_25010].

| ID | Requirement | ISO/IEC 25010 | How it is met |
|---------|-------------------------------|--------------------------|----------------------------------|
| NFR1 | Keep native resolution for people of a few pixels; report results by person size | Functional suitability | Tiling, downscaling by altitude, fine-tuning |
| NFR2 | Process about 2 frames per second on the target device | Performance efficiency | TensorRT FP16, batched tiles, downscaling |
| NFR3 | Lose no alert during an outage; never show a duplicate | Reliability | Outbox [@richardson_outbox] in SQLite [@hipp_sqlite], de-duplication by message ID |
| NFR4 | Send only small messages, never video | Performance efficiency | Coordinates, then a small crop |
| NFR5 | Ground station works without internet | Reliability | Bundled map library, cached tiles |
| NFR6 | On-board part installs on a Jetson; ground part without PyTorch | Flexibility | Separate install groups, one shared schema |
| NFR7 | Same data gives the same result; every number traceable to a run | Maintainability | Frame timestamps, fixed seeds, provenance files, hash-locked test set |
| NFR8 | Every component testable without model, GPU or dataset | Maintainability | Interfaces with fake implementations |
| NFR9 | Every priority and alert explainable to the operator | Interaction capability | Rule-based priority with reasons; crops and search areas |

Compatibility, security and safety are not requirements of this prototype; in particular the link is neither authenticated nor encrypted (Section 8.3).

## 3.3 Architecture

The system has two sides connected by an unreliable link (Figure 3.1). **On the UAV**, each sampled frame passes through five stages: sampling, detection, geolocation, confirmation and delivery through an on-disk outbox. **At the ground station**, alerts are merged into incidents, prioritised and shown on a map.

![**Figure 3.1.** Two-sided architecture. On the UAV, five stages turn video and telemetry into alerts stored in an outbox; over an unreliable link, the ground station stores alerts, merges them into incidents, ranks them and shows them on the dispatch screen. Stages 1 and 2 have altitude-based options that are off by default.](figures/fig3_1_architecture.png){width=85%}

The code is split into `shared/` (message schema, geometry, configuration), `edge/` (on-board stages), `ground/` (ground station), `sim/` (simulators) and `eval/` (metrics); `edge/` and `ground/` depend on `shared/` and never on each other. **The two sides share only a versioned message schema** (alert, crop, UAV status). Alerts are sent with an HTTP `POST` and acknowledged by a `200` response carrying the message ID; delivery is at least once and the station ignores IDs it already has, so each alert is recorded once. Status messages bypass the outbox, because an old status is worthless.

**Table 3.4.** Main design decisions.

| Decision | Alternative | Reason |
|-----------------------------|-----------------------------|-----------------------------------------|
| Process on board, send only alerts | Stream video | The link cannot carry 4K video and drops for tens of seconds |
| Confirm on ground coordinates | Image-space tracking | At a few frames per second a person moves hundreds of pixels between frames |
| Own batched tiler | SAHI [@akyon2022sahi], one tile at a time | One batch per frame suits the GPU and TensorRT |
| Outbox in SQLite over HTTP | Message broker [MQTT; @oasis2019mqtt] | Same guarantee without an extra service on board |
| Rule-based priority | Learned priority | No real rescue data; the operator must understand each score |
| Time from frame timestamps | Wall-clock time | Replays and simulations are exactly repeatable |
| Every component behind an interface with a fake | Direct use of model and network | Testable and simulable without GPU, model or network |
