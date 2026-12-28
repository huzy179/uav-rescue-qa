# Chapter 8. Conclusion and Future Work

> **Draft note (remove in the final document).** English version of `docs/luan_van/chuong6.md`. This chapter introduces **no new numbers**: each number is copied from Chapter 7. Shortened for length.

## 8.1 Answers to the Research Questions

**Research question 1 (accuracy).** Training data and the size of the person at the network input matter most. Fine-tuning on urban UAV images raises small-person AP50 strongly, adding people in water keeps swimmers, and mixing in pasted large people costs small people (Section 7.1.2). Under control on maritime images, the main model detects people well between 6 and 45 px at the input and not at all below 4 px or from 181 px, while the base model is good only from 45 px (Section 7.1.3); on 4K images with real altitude, altitude-based downscaling keeps people in that range, in the same direction for three training seeds of the main model (significant in all three at IoU 0.3). On the flood test set the prediction failed: fine-tuning significantly raises recall for small people but not AP50, because of false alarms, and the base model keeps the highest AP50 (0.269 versus 0.148; Section 7.1.1). Of the twelve techniques tried beyond the main model, three help: combining the two models at 45 px (0.1482 to 0.1681), test-time augmentation with a 1600 px pass (0.148 to 0.177), both significant but below the base model, and real search-and-rescue images in training (0.1619 to 0.3618 on held-out search-and-rescue images, one seed). A P2 head, brightening, fusing frames and generated small people do not help (Section 7.1.4). From the same ranges, the selected configuration can fly at 24.0–120.0 m over distribution lines and 76.0–120.0 m near 500 kV lines (a calculation, not a flight; Section 7.5).

**Research question 2 (speed).** On a T4 with TensorRT, FP16 is 1.833–3.028 times faster than PyTorch with almost no loss; INT8 adds little speed and, at the same threshold, loses half of the operating recall below 8 px, which its own threshold of 0.15 reduces from 0.109 to 0.033. The selected configuration is FP16 with altitude-based downscaling, which is both more accurate and cuts the tiles of a 4K frame at about 40 m from 32 to 6; the slowest stage left is resizing on the CPU. By estimate, weak Jetson devices fall short exactly when flying low.

**Research question 3 (system).** When few frames per second are processed, grouping detections on ground coordinates alerts at least as many people as image tracking, at the price of more false alerts; at 10 frames per second image tracking catches up (Section 7.3.2). Computing the rate from altitude reduces misses low and computation high; the 95% search area contains the person when GPS is as assumed; the outbox loses no alert in any simulated outage; merging at the station removes duplicates without dropping alerts. Most of these results come from simulation.

**Cross-cutting argument.** Flight data help at all three stages: choosing the image scale, reducing computation and confirming people at low rates (Section 7.4). Without telemetry, as in the flood test set, these benefits disappear.

## 8.2 Contributions

1. A self-labelled UAV flood test set (188 frames, 9 sources, 509 people, 88 below 8 px), locked with a hash before any model was run, with an evaluation by person size and confidence intervals by video.
2. A size-aware detection pipeline built on measured size ranges (altitude-based downscaling, combining two models by person size, a flight band over obstacles) and a systematic test of twelve techniques for small people against rules fixed in advance.
3. A measurement of ground-plane confirmation versus image-space tracking at the low processing rates of an edge device.

In addition: a complete system from video to map, simulators for flight, network and device timing, and open-source code with automated tests.

## 8.3 Limitations

- **Small flood set, one annotator**: wide intervals, no altitude, and one frame with a visible crowd left unlabelled (Section 7.1.1).
- **No real flights and no edge device**: speed is relative, weak devices are estimated, and confirmation and delivery rest mostly on simulation and three maritime sequences.
- **Size ranges from one maritime set**, with people made smaller by downscaling; the flight band uses partly foreign or regulatory obstacle heights.
- **One seed** for most training experiments, including the search-and-rescue candidate; the main model has three, which agree on VisDrone but spread widely on SeaDronesSee at IoU 0.5 (0.4255–0.5307 with downscaling). No comparison across model generations.
- **Geometry**: nadir camera, flat water and an undistorted lens are assumed.
- **No evaluation with users and no security**: the link is neither authenticated nor encrypted.
- **Data licences**: flood videos are copyrighted, so only labels are published; AFO is non-commercial.

## 8.4 Future Work

- Measure on a real Jetson and recalibrate the timing simulation; resize frames on its GPU.
- Extend the flood set, especially with telemetry, to evaluate downscaling on flood scenes.
- Train with public search-and-rescue images on three seeds and test on a new flood set: it is the only training addition that passed its rule.
- Reduce the false alarms of fine-tuned models on flood images, for example with flood images without people as negative examples.
- Run test-time augmentation and the two-model combination on the ground station for frames that raised an alert, after calibrating the confidence scales of the two models.
- Use several frames inside the network (feature aggregation) rather than by fusing boxes, since misses persist across frames; combine thermal and colour images.
