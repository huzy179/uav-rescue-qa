# Appendix C. Automated Tests

> **Draft note (remove in the final document).** Counts from `runs/qa/test_files.csv`, code-freeze snapshot of 29/11/2026 at commit `6cb6b0e`: 312 tests in 46 files.

The whole suite needs no model, GPU or dataset and runs in seconds (Section 5.3). Table C.1 lists every test file by the component it checks.

**Table C.1.** Test files by component, with the number of tests in each (`runs/qa/test_files.csv`).

| Component | Test files (tests) | What is checked |
|------------------------|-----------------------------------------------|-----------------------------|
| Edge: detection | `test_detector` (5), `test_gpu_resize` (10), `test_tile_cache` (5) | Tiling and mapping boxes back to the frame without a model; optional features give identical results when off |
| Edge: geolocation | `test_georef` (79) | Pixel → GPS → pixel round trips for nadir and tilted cameras, hand-computed cases |
| Edge: telemetry and rate | `test_telemetry` (10), `test_sampler_fps` (1) | Interpolation along the shortest arc, DJI subtitle parsing, rate from altitude and speed |
| Edge: confirmation | `test_confirm` (15) | Ground-plane grouping on scripted detection sequences |
| Edge: delivery | `test_alerts` (10), `test_status` (7) | Outbox order, resending after an outage, no alert lost after a restart; status messages |
| Ground station | `test_ground` (15), `test_priority` (3) | Duplicates stored once, unsafe input rejected, incident merging, priority by hand |
| Shared | `test_config` (2) | Options with a YAML file; command-line values take precedence |
| Evaluation metrics | `test_metrics` (8), `test_conf_by_size` (3), `test_recall_by_tag` (3), `test_track_confirm_eval` (3), `test_timing_summary` (2), `test_flood_tables` (2), `test_eval_flood` (2) | AP by size group, ignore regions and other metrics against hand-computed examples |
| Speed | `test_rq2_report` (8), `test_rq2_tradeoff` (1), `test_fit_device_profile` (2) | T4 report tables and device profile calibration |
| Simulation | `test_rq3` (12), `test_sim_scenario` (7), `test_device_sim` (8), `test_render` (4), `test_truth_layer` (2) | Flight, network and device simulation; system metrics on hand examples |
| Data tools | `test_convert_cvat` (7), `test_extract_frames` (8), `test_check_leakage` (1), `test_splits` (5), `test_relabel_agreement` (2), `test_flood_video` (2), `test_convert_yolo_subset` (3), `test_prepare_afo` (3), `test_make_tiles` (2), `test_rescale_dataset` (2) | Label conversion rejects unknown labels; frame extraction, leakage and duplicate checks |
| Training | `test_p2_transfer` (9) | Mapping pretrained weights onto the P2 model |
| Demonstration, console, thesis | `test_demo_panels` (2), `test_draw_text` (4), `test_console` (8), `test_sandbox` (7), `test_check_thesis_numbers` (4), `test_build_thesis` (7), `test_thesis_figures` (4), `test_qa_snapshot` (3) | Fixed frame-selection rules, console limits, thesis numbers traced to sources |
