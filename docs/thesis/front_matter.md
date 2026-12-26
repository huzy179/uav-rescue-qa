# Front Matter

> **Draft note (remove in the final document).** Written 25/11/2026. The cover pages follow the school template and are filled in when the Word file is built. The abstract (at most 150 words, FSB guidelines) introduces no new numbers: each number is copied from Chapter 7 (Tables 7.1, 7.5 and 7.7) or Chapter 6 (Table 6.3). The acknowledgments were drafted on 11/12/2026 for the submitted version, without names; the author may personalise them. The list of abbreviations follows the "English" column of `docs/THUAT_NGU.md`. Table of contents, list of tables, list of figures and list of appendices are generated when the Word file is built.

## Abstract

Flood victims must be found quickly, but in UAV video from a safe altitude a person covers a few pixels, the on-board computer is weak and the network is unreliable. FloodEye detects, geolocates and confirms people on board and alerts a ground station. A self-labelled flood test set (188 frames, 509 people) was locked before any model was run. Fine-tuning raised recall for people below 16 px but not AP50; the base model kept the highest AP50 (0.269 versus 0.148). The fine-tuned model detected well only at 6–45 px at the network input. Of twelve techniques tested against fixed rules, three helped: combining two models by person size, test-time augmentation and real search-and-rescue training images. On a T4, TensorRT FP16 ran 1.833–3.028 times faster than PyTorch, and altitude-based downscaling cut a 4K frame from 32 to 6 tiles. In simulation, ground-plane grouping beat image tracking at low frame rates.

**Keywords:** small object detection; UAV; flood search and rescue; edge computing; YOLO; multi-frame confirmation.

## Acknowledgments

I would like to thank my supervisor for the guidance and advice given throughout this thesis, and the lecturers of the Master of Software Engineering programme at FPT University for the knowledge on which this work is built. I thank the authors of the public datasets used here, in particular SeaDronesSee, SeaDronesSee-MOT, VisDrone and AFO, for making their data available to other researchers. Finally, I thank my family for their patience and support during the long weeks of this work.

## List of Abbreviations

| Abbreviation | Meaning |
|---------------------|-------------------------------------------------------------------------------|
| AFO | Aerial dataset of Floating Objects |
| AGL | Above ground level |
| AP, AP50 | Average precision; average precision at IoU 0.5 |
| C2A | Disaster image dataset with pasted people (Nihal et al., 2024) |
| CI | Confidence interval |
| CLAHE | Contrast-limited adaptive histogram equalisation |
| CMC | Camera motion compensation |
| COCO | Common Objects in Context dataset |
| CPU, GPU | Central processing unit, graphics processing unit |
| CVAT | Computer Vision Annotation Tool |
| DFOV, HFOV, VFOV | Diagonal, horizontal and vertical field of view |
| FP16, INT8 | 16-bit floating point, 8-bit integer |
| FPS | Frames per second (tables and figures only) |
| GPS | Global Positioning System |
| GPX | GPS Exchange Format |
| GSD | Ground sampling distance |
| IoU | Intersection over union |
| JSONL | JSON Lines (one JSON record per line) |
| MOT | Multi-object tracking |
| NMS | Non-maximum suppression |
| RGB | Red, green, blue (colour image) |
| RQ | Research question |
| SAHI | Slicing Aided Hyper Inference |
| SDS | SeaDronesSee dataset |
| SSE | Server-sent events |
| TTA | Test-time augmentation |
| UAV | Unmanned aerial vehicle |
| YOLO | You Only Look Once (family of object detectors) |
