# Chapter 2. Background and Related Work

> **Draft note (remove in the final document).** References checked against Crossref. Section 2.6 rests on the SARUAV abstract, the DroneDJ article on Loc8, DJI announcements and the ATAK-CIV repository page. Halved for length: Table 2.2 no longer repeats results, which are in Chapter 7. No claim was added.

## 2.1 Object Detection and Why Small People Are Missed

An object detector returns a bounding box and a confidence score for every object of the classes of interest. A predicted box is correct when its intersection over union (IoU) with a ground-truth box exceeds a threshold, usually 0.5; average precision (AP) is the area under the precision–recall curve, and AP50 is AP at IoU 0.5. One-stage detectors such as the YOLO family [@redmon2016yolo] predict boxes on a feature grid: a **backbone** extracts features at levels P1 to P5 (strides 2 to 32), a **neck** mixes them [@lin2017fpn; PAN, @liu2018pan] and a **head** predicts boxes, after which non-maximum suppression (NMS) removes duplicates. **YOLO26** [@ultralytics2026yolo26], released in January 2026, is the base model here (the `s` variant, about 10 million parameters); its finest level is P3 (stride 8), and all results use its default head with NMS.

Three mechanisms make a detector miss people of a few pixels (Figure 2.1): **resizing before the network** (a 4K frame at 640 px shrinks people six times), **downsampling** (a P3 cell covers 8 × 8 input pixels, so a 4 px person is mixed with the background) and a **weak training signal** (very small boxes receive few positive cells, and scale augmentation drops boxes below 2 px). IoU is also harsh at this size: for an 8 px person a 2 px shift gives IoU 0.6 and a 3 px shift falls below 0.5, so results are also reported at IoU 0.3.

![**Figure 2.1.** Why very small people are hard to detect and to score. (a) Resizing a 4K frame to a 640 px input shrinks a 25 px person to about 4 px. (b) At level P3, each cell covers 8 × 8 input pixels. (c) For an 8 px person, a box shifted by 2 px still has IoU 0.6, while a 3 px shift falls below 0.5.](figures/fig2_1_small_people.png){width=80%}

## 2.2 Techniques for Small Objects

Table 2.2 groups the techniques by what they change: **what the network sees**, **the network or its training data**, the **merging of predictions**, or the use of **several frames**. Chapter 4 describes how the thesis applies each one, and Chapter 7 what it measured.

**Table 2.2.** Techniques for small-person detection from UAVs.

| Technique | Main idea | Strengths | Weaknesses |
|----------------------------|-----------------------|--------------------------|-----------------------|
| Larger input | Run the frame at 1280 px instead of 640 px | No model change | Cost grows with the square of the side |
| Tiling [@akyon2022sahi] | Detect on overlapping tiles at native resolution | Large gains on high-resolution images | Cost grows with the tiles; background false alarms |
| Resizing by altitude [@messmer2022adaptive; @ahmed2025altitude] | Resize each frame so people reach a fixed pixel size | Uses flight data; fewer tiles | Needs reliable altitude and camera parameters |
| Finer detection level (P2 head) | Add a stride-4 level | Addresses downsampling directly | More computation; must be trained |
| Upscaling, super-resolution [@bai2018sodmtgan; @shermeyer2019superres] | Enlarge the image before detection | More pixels per person | Adds no real detail below a few pixels |
| Image enhancement [@zuiderveld1994clahe; @liu2022iayolo] | Brighten dark or low-contrast regions | Cheap, no retraining | Adds no pixels; may amplify noise |
| Domain data [@zhu2022visdrone; @gasienica2021afo; @nihal2024c2a] | Fine-tune on aerial images of people | Largest gains in the literature | No labelled flood set; size mismatch hurts [@yu2020scalematch] |
| Copy-paste augmentation [@kisantal2019augsmall; @dwibedi2017cutpaste] | Paste extra small objects into training images | Many examples cheaply | Gains inconsistent across datasets [@cheng2023sodsurvey] |
| Test-time augmentation and box fusion [@solovyev2021wbf] | Predict flipped or enlarged copies and merge the boxes | No retraining | Several inferences per frame |
| One model per size range [@singh2018snip] | Keep only boxes inside each model's valid size range | Uses each model where it is strong | Needs several models or scales |
| Several frames [@zhang2022bytetrack; @aharon2022botsort] | Link detections over time | Suppresses one-frame false alarms | Assumes small motion between frames |
| Compression [@nvidia2026tensorrt] | Compile the model and lower numerical precision | Large speed-up (FP16) | INT8 can hurt small objects [@johannsen2026int8] |

**Resizing by flight altitude** is the closest prior work. @messmer2022adaptive resize UAV images so that the ground sampling distance stays constant, raising AP50 on UAVDT from 34.1 to 58.8 with EfficientDet-D0, without tiling and without reporting small objects separately. @ahmed2025altitude, on SeaDronesSee, compute the resolution from altitude so that a person covers about 80 px², then tile with SAHI; small-object mAP50 rises from 0.34 to 0.47 with YOLOv5s, in a single run without confidence intervals. TinyPerson [@yu2020scalematch] shows more generally that a detector works best in the size range it learned, and SNIP [@singh2018snip] keeps only the boxes inside a valid size range at each scale.

## 2.3 Data for Aerial Search and Rescue

VisDrone [@zhu2022visdrone] holds dry urban scenes with many very small people. SeaDronesSee [@varga2022seadronessee] holds swimmers at sea with flight metadata (position, altitude, camera angles). AFO [@gasienica2021afo] holds people and floating objects on water. C2A [@nihal2024c2a] pastes people into real disaster images. HERIDAL [@bozicstulic2019heridal] and WiSARD [@broyles2022wisard] hold search-and-rescue flights over land. Surveys of aerial rescue [@zhang_sarsurvey; @martinez2025maritime] name small size and scarce labelled data as the main difficulties. No public dataset of real UAV flood imagery with person labels was found on Kaggle, Hugging Face, Zenodo or Roboflow, which is why the thesis labels a flood set for evaluation only.

## 2.4 Tracking and Confirmation

ByteTrack [@zhang2022bytetrack] associates detections with tracks predicted by a Kalman filter [@kalman1960filter] by box overlap; such trackers are designed for video at full frame rate [@dendorfer2021motchallenge], where a person moves a few pixels between frames. BoT-SORT [@aharon2022botsort] compensates camera motion estimated from the images. On low-frame-rate benchmarks recent trackers degrade sharply, ByteTrack included, because boxes no longer overlap between frames [@feng2024framot]. Mapping a detection to the ground with a pinhole model is basic projective geometry [@hartley2004mvg], used for search and rescue by @rudol2008human. @wang2025middtd associate drone tracks of vehicles in world coordinates at 30 frames per second, reducing identity switches, but do not vary the processing rate. Track confirmation is a standard stage of target tracking: an M-of-N rule confirms a track matched M times in N looks [@blackman1986multiple; @mathworks2026mot].

## 2.5 Edge Devices and Model Compression

Jetson devices [@nvidia_jetson_orin] have a small GPU and a power budget of a few tens of watts. TensorRT [@nvidia2026tensorrt] compiles a model for one specific GPU: FP16 usually loses almost no accuracy, while INT8 needs calibration, can shift confidence scores down [@ngo2026drowning; @amd_vitisai_quant] and can hurt very small objects most [@johannsen2026int8]. An engine built on a T4 does not run on a Jetson, so without the device speed is reported in relative terms.

## 2.6 Existing Products

**Table 2.1.** Existing products compared with this thesis.

| Product | Detects | Runs where | Link needed |
|----------------------|-------------------------|-----------------------------|------------------------|
| SARUAV [@niedzielski2021saruav] | People, on nadir photos | On the ground, after upload | Photos must be transferred |
| Loc8 [@simmie2021loc8] | User-defined colours | Laptop | Not stated |
| DJI Matrice 4 [@dji2025matrice4] | Vehicles and vessels | On the drone | Not stated |
| DJI FlightHub 2 [@dji2025flighthub2], ATAK-CIV [@dod_atakciv] | No detection of their own | Cloud or devices | Network to the platform |
| This thesis | People, on video frames | On the drone; ground station offline | Tolerates outages |

None of these sources reports accuracy by person size or on flood imagery; unlike SARUAV, the thesis has not been used in a real search.

## 2.7 Research Gap

1. **No size-aware evaluation of person detection on UAV flood imagery**, and no systematic test of which small-object techniques transfer to it.
2. **No measurement of confirmation at the low processing rates of an edge device**, comparing ground-coordinate association with image tracking.
3. **Flight data used at only one stage**: altitude-based resizing has been measured for accuracy, but not combined in one system with geolocation and confirmation driven by the same telemetry.
