# Chapter 5. Implementation and Quality Assurance

> **Draft note (remove in the final document).** New chapter written for the English thesis (decision #21). Sources: `pyproject.toml`, `.github/workflows/tests.yml`, `docker/`, `compose.yaml`, `.claude/rules/pipeline.md` and `experiments.md`, `docs/TECHNICAL.md` §6, 10, 12, 16, `docs/LABELING.md` §8. Test and code counts come from `runs/qa/` (`pytest.txt`, `pytest.xml`, `code_lines.csv`, `commit.txt`), regenerated at code freeze (commit `6cb6b0e`). Shortened for length: the code size and test file tables are in Appendix E, the dispatch screen during an outage in Appendix D.

This chapter describes how the system of Chapter 3 is implemented (5.1–5.3), how its quality is assured (5.4–5.5), how it is deployed and used (5.6) and how the project was run (5.7).

## 5.1 Technology

**Table 5.1.** Main technologies and pinned versions (`pyproject.toml`).

| Concern | Technology | Version | Used in |
|---|---|---|---|
| Language | Python | ≥ 3.10 (3.12 locally, 3.13 on Kaggle and in CI) | Everywhere |
| Detection | Ultralytics (YOLO26) [@ultralytics2026yolo26] | 8.4.174 | UAV side, training |
| Deep learning runtime | PyTorch [@paszke2019pytorch]; TensorRT [@nvidia2026tensorrt] for FP16/INT8 engines | torch 2.14.1 (CI); TensorRT 10.16 (Kaggle) | UAV side, speed measurement |
| Image processing | OpenCV [@bradski2000opencv] | 5.0.0.93 | UAV side |
| Message schema, configuration | Pydantic [@colvin_pydantic], PyYAML | 2.14.0, 6.0.3 | Both sides |
| Ground station | FastAPI [@ramirez_fastapi], Uvicorn, SQLite [@hipp_sqlite], Leaflet [@agafonkin_leaflet] | 0.143.0, 0.54.0, —, 1.9.4 (bundled) | Ground station |
| Evaluation | pandas [@mckinney2010pandas], matplotlib [@hunter2007matplotlib], SAHI [@akyon2022sahi] (baseline) | 3.0.6, 3.11.2, 0.12.8 | Evaluation tools |
| Testing, CI | pytest [@krekel2004pytest], GitHub Actions | 9.1.1 | Quality assurance |
| Labelling | CVAT [@sekachev2020cvat] (CVAT for images 1.1 export) | — | Flood test set |

Dependencies are pinned to exact versions and split into three install groups: `edge` (installable on an NVIDIA Jetson), `ground` (no PyTorch or OpenCV), and `dev` (both, plus evaluation and testing tools). The code is organised in the packages of Chapter 3 plus evaluation, tools and the experiment console (Table E.5). Each experiment is one YAML configuration file and writes its outputs to a directory with the same name.

## 5.2 Architectural Rules

The following rules keep the design of Chapter 3 intact as the code grows. They are written down in the repository and checked in code review; several are also enforced by tests.

1. **The detection library is imported in one module only**; every other component receives the shared `Detection` type, so the pipeline runs with a fake detector in tests.
2. **No wall-clock time inside the pipeline.** Time comes from the frame timestamp; processing time is measured separately and only logged.
3. **Each component is an interface with a fake implementation** (detector, telemetry source, transport); the main loop only wires components.
4. **The detector always returns boxes in original image coordinates**, even after downscaling or tiling.
5. **Every stage writes a JSON Lines [@jsonlines] log; metrics are computed afterwards** by separate evaluation scripts.
6. **Geolocation is a pure function with an inverse**, protected by a pixel → GPS → pixel round-trip test.
7. **Alerts go through the outbox** [@richardson_outbox]: coordinates first, crop second, same alert ID.
8. **Incident merging is a pure function**, run inside one `BEGIN IMMEDIATE` transaction.
9. **The ground station never imports PyTorch, Ultralytics or OpenCV.**
10. **Every configuration is read through Pydantic**, so a misspelled key or a wrong type fails at start-up.

New features are added as options that are **off by default**, with a test showing that the old behaviour is unchanged when the option is off. Earlier results therefore stay reproducible after every change, and Chapter 7 can report options that were measured and kept off (negative results).

## 5.3 Configuration and Provenance

Every command-line tool accepts a `--config` YAML file whose keys match the command-line options; options typed on the command line take precedence, and an unknown key is an error. Every run writes a provenance file with the command, all parameters, library versions, the device, the **SHA-256 hash of the model weights** [@nist2015sha] and the **git commit with a flag telling whether the working tree had uncommitted changes**. A result used in the thesis must come from a run without uncommitted changes, so the exact code behind each number is known.

## 5.4 Testing Strategy

The test suite runs in seconds and needs **no model, GPU or dataset**; at code freeze (commit `6cb6b0e`) it contains 312 tests in 46 files, all passing. GitHub Actions runs it on every push and pull request. Table E.6 lists the test files by component. The tests follow five patterns:

- **Hand-computed examples** for every metric, so that the evaluation code is checked against numbers computed by hand rather than against itself; the AP implementation was also checked against the evaluator built into Ultralytics.
- **Round-trip properties** for invertible functions, such as geolocation.
- **Fault injection** with the fake transport: the link is cut and restored, and every alert must arrive exactly once.
- **Determinism**: simulations with a fixed seed must give identical results.
- **Regression guards for optional features**: with the option off, the output must equal that of the code before the option existed.

## 5.5 Integrity of the Evaluation

A wrong number in the thesis is also a defect. Before the flood test set was locked, every frame was compared with all training images using a perceptual hash, so that near-duplicates would stop the process. The images, labels, ignore regions and tags of the flood test set are listed in a SHA-256 manifest, and the evaluation script refuses to run if any file differs, is added or is removed. Every threshold and parameter is chosen on other datasets, each final configuration runs once on the flood test set, and no model is used to pre-label it. The flood frames shown in the thesis and at the defence are selected by fixed rules written down before the lock (Section 7.5). Every number in the thesis is copied from a result file produced by a script, and every table names its source.

## 5.6 Deployment and User Interfaces

The ground station is a Docker image with only the `ground` dependencies, started by `docker compose up ground`; the map library is bundled and viewed map tiles are cached, so the dispatch screen works without internet. The UAV side is installed with the `edge` dependencies; on a Jetson the TensorRT engine must be built on the device. The default on-board configuration uses tiling with 640 px tiles and 20% overlap, ground-plane confirmation (3 detections within 5 s, 3 m radius) and 2 processed frames per second. Training and speed measurement run in Kaggle notebooks that clone the repository at a fixed commit and call the same scripts.

The **dispatch screen** (Figure 7.11; Appendix D shows it during an outage) has three columns: UAV cards with altitude, frame rate and alerts still waiting on board; a map with each UAV, the area seen and scanned, and incidents with their 95% search areas; and the list of incidents with crops and priority reasons. A red banner appears when a UAV has been silent for more than three seconds. For the **rescue team**, each open incident shows distance, bearing and travel time from the boat, a simple nearest-next visiting order within each priority level, and GPX export. A separate **experiment console** lets the researcher run the pipeline, compare two runs, and generate an error-analysis report whose examples are selected automatically.

## 5.7 Development Process and Project Management

The thesis was carried out by one person, **plan-driven at the level of milestones and incremental within each week**: a roadmap turned the proposal into one row per week (data, experiments, code, writing, labelled flood frames), and a weekly report to the supervisor compared progress with the plan and asked for the decisions that were due. Table 5.2 compares the planned and actual milestones.

**Table 5.2.** Planned and actual milestones (2026).

| Milestone | Planned | Actual | Note |
|---|---|---|---|
| Flood test set locked | 4 November | 24 November | Moved twice (decision #10), because labelling started late; the set was locked with 188 frames, above the minimum of 150 |
| First speed measurement on the T4 | 9 November | 7–8 November | Started early, since no Jetson device was available (Section 6.4.2) |
| Code freeze | 28 November | 29 November | Commit `6cb6b0e`; every number in Chapters 6 and 7 comes from this code |
| Draft to supervisor | 4 December | | |
| Defence | 15 December | | |

**Resources and risks.** Training ran on free Kaggle GPUs with a weekly quota and a 12-hour limit per session, and each long run was planned against that quota; the planned extra training seeds did not fit and are reported as a limitation (Section 8.3). The main risks were handled as follows: with no edge device, speed is measured on a T4 and compared only in relative terms, and weak devices are estimated by a timing simulation (Section 4.8); when labelling ran late, the lock was postponed rather than reduced; and a cut order fixed in advance protected the flood test set and its evaluation, while the YOLO11 comparison and two fine-tuning variants were cut.

**Decisions and configuration management.** Every open question was recorded with a number, the person who decides and a deadline; 21 questions were recorded, and a decision that changes a default of the final configuration required a measured result first. All code and documents are in one git repository; a change of status is written in the same commit to the status table, the roadmap and the result file. Two locks protect the evaluation: the hash manifest of the flood test set and the code freeze, after which only tools that produce no number were changed. Weaknesses found in the measurements are kept in an improvement list; each is implemented as an option that is off by default, measured on a validation set, and then kept or dropped (Chapter 7).

## Chapter Summary

The system is implemented in Python with pinned dependencies split into on-board, ground and development groups. Ten architectural rules keep the two sides independent, the pipeline deterministic and every component testable with a fake. Quality is assured by a fast test suite built on hand-computed examples, round trips, fault injection, determinism checks and regression guards, and by measures that protect the evaluation itself: leakage checks, a hash-locked test set, parameters chosen elsewhere and provenance for every run. Chapter 6 describes the data and the experimental setup.
