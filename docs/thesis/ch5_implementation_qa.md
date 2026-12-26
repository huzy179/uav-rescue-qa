# Chapter 5. Implementation and Quality Assurance

> **Draft note (remove in the final document).** Written for the English thesis (decision #21). Sources: `pyproject.toml`, `.github/workflows/tests.yml`, `docker/`, `.claude/rules/pipeline.md` and `experiments.md`, `docs/TECHNICAL.md` §6, 10, 12, 16. Test counts come from `runs/qa/` at code freeze (commit `6cb6b0e`). Halved for length; the milestone table with dates was dropped.

## 5.1 Technology

The system is written in Python with Ultralytics 8.4.174 [YOLO26; @ultralytics2026yolo26], PyTorch [@paszke2019pytorch] and TensorRT 10.16 [@nvidia2026tensorrt] for detection, OpenCV [@bradski2000opencv] for images, Pydantic [@colvin_pydantic] for the message schema and configuration, FastAPI [@ramirez_fastapi], SQLite [@hipp_sqlite] and Leaflet [@agafonkin_leaflet] for the ground station, pandas [@mckinney2010pandas] and matplotlib [@hunter2007matplotlib] for evaluation, pytest [@krekel2004pytest] with GitHub Actions for testing, and CVAT [@sekachev2020cvat] for labelling. Dependencies are pinned to exact versions in three install groups: `edge` (installable on a Jetson), `ground` (no PyTorch or OpenCV) and `dev`. Each experiment is one YAML configuration file whose outputs go to a directory of the same name.

## 5.2 Architectural Rules

Seven rules keep the design of Chapter 3 intact as the code grows; several are enforced by tests.

1. **The detection library is imported in one module only**, so the pipeline runs with a fake detector in tests.
2. **No wall-clock time inside the pipeline**: time comes from the frame timestamp.
3. **Each component is an interface with a fake implementation** (detector, telemetry, transport).
4. **The detector always returns boxes in original image coordinates**, even after downscaling or tiling.
5. **Every stage writes a JSON Lines log** [@jsonlines]; metrics are computed afterwards.
6. **Geolocation is a pure function with an inverse**, protected by a pixel → GPS → pixel round-trip test.
7. **The ground station never imports PyTorch, Ultralytics or OpenCV.**

New features are added as **options that are off by default**, with a test showing that the old behaviour is unchanged when the option is off. Earlier results therefore stay reproducible, and Chapter 7 can report techniques that were measured and kept off.

Every run writes a **provenance file** with the command, parameters, library versions, device, the SHA-256 hash of the model weights [@nist2015sha] and the git commit, with a flag for uncommitted changes; a result used in the thesis must come from a clean commit.

## 5.3 Testing and Integrity of the Evaluation

The test suite needs **no model, GPU or dataset** and runs in seconds; at code freeze (commit `6cb6b0e`) it contains 312 tests in 46 files, all passing (Appendix C), run by GitHub Actions on every push. The tests use five patterns: hand-computed examples for every metric (the AP implementation was also checked against the library's evaluator), round trips for invertible functions, fault injection with a fake transport (the link is cut and every alert must arrive exactly once), determinism of simulations with a fixed seed, and regression guards for optional features.

A wrong number in the thesis is also a defect. Before the flood test set was locked, every frame was compared with all training images by perceptual hash. Its images, labels and tags are listed in a SHA-256 manifest, and the evaluation script refuses to run if any file differs. Every parameter is chosen on other datasets, each final configuration runs once on the flood set, no model pre-labels it, and frames shown in the thesis and at the defence are selected by rules fixed before the lock.

## 5.4 Deployment and User Interfaces

The ground station is a Docker image with only the `ground` dependencies; the map library is bundled and map tiles are cached, so it works without internet. The default on-board configuration uses 640 px tiles with 20% overlap, ground-plane confirmation (3 detections within 5 s, 3 m radius) and 2 processed frames per second. Training and speed measurement run in Kaggle notebooks that clone the repository at a fixed commit.

The **dispatch screen** (Figure 7.5) shows UAV cards with altitude, frame rate and alerts waiting on board; a map with each UAV, the scanned area and incidents with their 95% search areas; and the incident list with crops and priority reasons. A red banner appears when a UAV is silent for more than three seconds. The rescue team sees distance, bearing and travel time to each incident and can export GPX. An **experiment console** lets the researcher run the pipeline, compare runs and generate an error-analysis report.

## 5.5 Project Management

The thesis was carried out by one person, **plan-driven at the level of milestones and incremental within each week**, with a weekly report to the supervisor. Training ran on free Kaggle GPUs with a weekly quota and a 12-hour session limit, which is why most experiments have one seed. Risks were handled as follows: with no edge device, speed is measured on a T4 and weak devices are estimated; when labelling ran late, the lock was postponed rather than the set reduced; and a cut order fixed in advance protected the flood test set, while the YOLO11 comparison was cut. Every open question was recorded with a number and a deadline, and a decision that changes a default of the final configuration required a measured result first. Two locks protect the evaluation: the hash manifest of the flood test set and the code freeze, after which only new tools were added. Weaknesses found in the measurements are kept in an improvement list; each is implemented as an option, measured and then kept or dropped (Section 7.1.4).
