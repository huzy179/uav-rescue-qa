# Appendix A. Labelling Guidelines for the Flood Test Set

> **Draft note (remove in the final document).** Condensed English version of `docs/LABELING.md`. Statistics of the locked set are in Table 6.3; the consistency check and the known unlabelled frame are in Sections 6.2 and 7.1.1.

## A.1 Videos, Frames and Labels

- **Sources.** UAV videos of flooded areas with people, seen from above or obliquely; at most 30 frames per video, one frame every 2 seconds, near-duplicates dropped by perceptual hash [dHash; @krawetz2013dhash], frames without people kept. Each video is recorded with its URL, resolution and copyright note; images are not redistributed.
- **Tool.** CVAT [@sekachev2020cvat], exported as CVAT XML because the YOLO format drops attributes and tags; the conversion tool rejects any label not in Table A.1.

**Table A.1.** Labels, attributes and tags.

| Name | Level | Used when |
|----------------------------|-----------------|-------------------------------------------------------|
| `person` | box | One person |
| `ignore` | box | A region that cannot be labelled (an object that may be a person; a crowd that cannot be split). Predictions inside it count neither as correct nor as false alarms |
| `partly_submerged` | box attribute | Water covers the person from the knees up |
| `occluded` | box attribute | About one third of the body or more is hidden |
| `glare`, `weather`, `blur`, `floating_debris` | image tags | Sun glare, rain or fog, motion blur, or person-sized floating objects clearly affect the frame |

## A.2 Rules

- A `person` box is drawn when the annotator is sure it is a person, even if only part of the body is visible; very small people are labelled when recognisable from shape, shadow or neighbouring frames. Reflections, shadows and people hidden inside vehicles or buildings are not labelled.
- The box encloses the **visible part** tightly; people below 16 px are drawn at 300–400% zoom. A crowd that cannot be separated gets one `ignore` region.
- Four videos below 1080p (74 of the 188 frames) were kept at their own resolution, because without them only 114 frames would remain, below the planned minimum of 150. Two videos of the same flood by the same police department were merged into one source of 30 frames.

## A.3 Quality Control and Locking

The planned relabelling of 20 frames two days later **was not done**; two videos labelled twice on the same day give the only indication of consistency (Section 6.2). Before locking, every test image was checked against all training sets for duplicates, and a SHA-256 [@nist2015sha] hash of every image, label and tag file was written to a manifest; the evaluation script stops if any file differs. After locking, no label is changed. One frame with a clearly visible crowd has no labels and no `ignore` region; it was found after locking and is reported with and without that frame (Section 7.1.1).
