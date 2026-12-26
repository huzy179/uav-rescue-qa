# Copyright Acknowledgements

> **Draft note (remove in the final document).** Written 4/12/2026, following the template's optional "Copyright Acknowledgements" section after the appendices. Licences were read on 4/12/2026 from the source of each item: the Kaggle pages of the datasets, the SeaDronesSee README, the VisDrone README (no licence stated), the Esri map services (`copyrightText`), the installed Ultralytics package metadata and the bundled Leaflet `LICENSE`. The AFO licence was checked on 6/12/2026 on the three pages of the dataset author (Kaggle, Hugging Face and the AFO benchmark repository on GitHub): all state CC BY-NC-SA 3.0; the Kaggle metadata field alone says the IGO variant, with the same terms. The figure with flood frames was dropped on 11/12/2026 (decision #12); if it is ever added, its sources must be listed here.

**Flood test set.** The 188 frames of the flood test set (Section 6.2) were extracted from videos published online (YouTube and online news). The copyright of these videos remains with their owners. The frames were used only to evaluate the models in this research and are not redistributed; only the labels and the list of sources are released. No flood frame is reproduced in this document.

**Map imagery in screenshots.** Figure 7.5 is a screenshot of the ground station developed in this thesis. The satellite map layer shown in it comes from the Esri World Imagery service. Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community.

**Datasets.** The following datasets were used for training or evaluation under the terms published by their providers. No image from these datasets is reproduced in this document.

| Dataset | Use in this thesis | Terms as published |
|-----------------------------|-------------------------------|----------------------------------------|
| VisDrone2019-DET [@zhu2022visdrone] | Training, evaluation | No licence stated in the official repository, which invites researchers to use the data in publications; used for research only and cited |
| AFO [@gasienica2021afo] | Training, evaluation | Creative Commons CC BY-NC-SA 3.0 (non-commercial, attribution, share alike); commercial use requires the authors' permission, and the authors state that models trained on AFO inherit the non-commercial restriction |
| SeaDronesSee [@varga2022seadronessee] | Evaluation | Dataset: Creative Commons CC0 1.0; code: MIT |
| SeaDronesSee-MOT, sampled version [@akther2025sdsmot] | Evaluation on video | Apache 2.0 (Kaggle) |
| C2A [@nihal2024c2a] | Training (experiment E2e) | No licence stated in the GitHub repository; the Kaggle version states MIT |
| HydroVigilance [@usman2026hydrovigilance] | Converted and used in the leakage check only | MIT (Kaggle) |
| HERIDAL [@bozicstulic2019heridal], copy repackaged by @pyrro2021air | Training (search-and-rescue candidate) | Creative Commons CC BY 3.0 (Zenodo record of the repackaged copy) |
| WiSARD [@broyles2022wisard] | Training (search-and-rescue candidate) | [CHECK licence] |

**Software and model weights.** The base model weights (YOLO26s pre-trained on COCO) and the Ultralytics library [@ultralytics2026yolo26] are distributed under the GNU Affero General Public License v3.0 (AGPL-3.0). The Leaflet map library [@agafonkin_leaflet], bundled with the ground station, is distributed under the BSD 2-Clause License. The other libraries of Section 5.1 are used under their own open-source licences.
