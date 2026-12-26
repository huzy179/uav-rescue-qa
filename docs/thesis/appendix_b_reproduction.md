# Appendix B. Reproducing the Tables

> **Draft note (remove in the final document).** Compiled from the "Tái lập" section of each file in `docs/results/`; commands are copied, with comments translated. Each result file holds the full command block; this appendix keeps the main commands. Code freeze: commit `6cb6b0e`.

Every number in Chapters 6 and 7 is read from a file under `runs/`, written by one of the commands below; each run also writes a `run_config.json` with the command, parameters, versions, device, weight hash and git commit (Section 5.2). Commands run from the repository root with the project's virtual environment (`python` below). Training ran on Kaggle (`notebooks/kaggle_train.ipynb`, which clones a fixed commit and calls `training/train.py`); trained weights are not in the repository.

## B.1 Where Each Table Comes From

**Table B.1.** Source of each table and figure of results. Result files are in `docs/results/`.

| Table or figure | Result file |
|------------------|----------------------------------------------------------------------------------|
| Table 1.1 | `runs/gsd/m4t_diag82/gsd_table.csv` (`scripts/gsd_calc.py`) |
| Tables 4.2, 7.7, 7.8; Figure 7.3 | `rq2_t4.md` |
| Tables 6.3, 7.1 | `flood.md` |
| Table 7.2 | `E2c.md`, `E3.md`, `sds_det.md`, `flood.md` |
| Table 7.3 | `visdrone_E2.md`; AFO and C2A in text: `afo_E1_E2.md`, `E2e.md` |
| Table 7.4 | `scale_by_altitude.md`, `scale_base_model.md` |
| Table 7.5 | `E3.md`, `enhance.md`, `size_ensemble.md`, `tta.md`, `box_merge.md`, `size_select_altitude.md`, `temporal_fusion.md`, `scale_match.md`, `copy_paste.md`, `sar_data.md`, `alert_verify.md` (one row each, in table order) |
| Table 7.6 | `size_ensemble.md` |
| Table 7.9 | `rq3_adaptive.md` |
| Table 7.10 | `sds_mot_confirm.md` |
| Table 7.11 | `rq3_geoerr.md` |
| Table 7.12 | `rq3_network.md` |
| Section 7.3.4 | `alert_memory.md` |
| Figure 7.1 | `e6_sds_pilot.md` |
| Figure 7.2 | `size_threshold.md` |
| Section 7.5, Figure 7.4 | `flood_by_video.md`, `flight_band.md` |
| Section 7.1.5 | `flood.md`, `flood_text_overlay.md` |

## B.2 Main Commands

Each result file of Table B.1 ends with the full command block that produced it. The main entry points are: `scripts/run_baseline.py` and `scripts/run_tiled.py` (prediction on the full image or with the batched tiler, optionally downscaled by altitude with `--altitude-csv` and `--target-person-px`); `eval/eval_by_size.py` and `eval/compare_runs.py` (AP and recall by size group at IoU 0.5 and 0.3, paired bootstrap, `--cluster-pattern` to resample whole videos); `scripts/eval_flood.sh` (the whole flood evaluation, which stops if any file differs from `MANIFEST.sha256`); `tools/size_threshold.py`, `tools/size_ensemble.py` and `tools/flight_band.py` (size ranges, combining two models, flight band); `scripts/after_rq2.py` (T4 results downloaded from `notebooks/kaggle_rq2.ipynb`); `python -m sim.sweep_rq3 --config configs/experiments/rq3_<name>.yaml` (simulations); `python -m edge.main` with `--confirm geo` or `--confirm bytetrack` and `--replay` (confirmation on real video with identical detections); and `tools/qa_snapshot.py` (test counts). The video data are the sampled SeaDronesSee-MOT version published on Kaggle [@akther2025sdsmot]; the original dataset is described by @varga2022seadronessee.
