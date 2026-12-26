# Lời thuyết trình bảo vệ (tiếng Anh)

Dùng cùng `runs/slides/FloodEye_defence_EN.pptx` (25 slide chính và 12 slide dự phòng sau slide cảm ơn) và màn trình chiếu demo (`./run.sh trinh-chieu`). Tổng khoảng 20 phút: slide khoảng 15 phút, demo khoảng 5 phút. Mỗi mục `## Slide N` được `runs/slides/build_deck.js` chép vào ghi chú người nói của bản tiếng Anh; bản tiếng Việt `THUYET_TRINH.md` cùng nội dung, cùng số mục, đi với `FloodEye_defence_VI.pptx` để chuẩn bị. Sửa một bản thì sửa bản kia theo. Chỉ dẫn thao tác trong ngoặc vuông, tiếng Việt; lời nói tiếng Anh, số dùng dấu chấm thập phân như quyển và slide.

Trọng tâm là kỹ thuật: slide 6–15 đi qua từng kỹ thuật tìm người nhỏ (cách làm, chạy ở đâu, một hai số), slide 16–22 các kỹ thuật cho tốc độ và hệ thống. Số chép từ quyển (`docs/thesis/`, chương 4, 7) và `docs/DEMO_BAO_VE.md`; không thêm số mới. Ba điều không nói: thiết bị biên "keeps up" hay "real time"; kết quả mô phỏng như đo thật; thời gian Jetson như số đo.

Thiếu giờ: bỏ slide 14 (nói một câu ở slide 15: "the rest did not help: P2, brightening, frame fusion, a second look, choosing or merging models"), rồi slide 17, rồi slide 22; trong demo bỏ màn 10, rồi màn 1. Slide 26–37 là dự phòng: không chiếu, chỉ mở khi được hỏi (trong PowerPoint gõ số slide rồi Enter để nhảy tới).

## Slide 1

[0:20] Good morning, members of the committee. My name is Mai Tran Huy. My thesis is FloodEye: detecting small people in UAV imagery of flooded areas, on an edge device. Most of this talk is about the techniques I built and tested; at the end there is a short live demonstration.

## Slide 2

[0:50] Why is this hard? Three constraints.
First, people are tiny. In the flood test set I labelled, 88 of 509 people are smaller than 8 pixels, and 205 more are between 8 and 16 pixels.
Second, the computer on the drone is weak. We cannot process every frame of 4K video.
Third, the link to the ground is unreliable. In a flood, the network may drop for tens of seconds.
So FloodEye works on board: it detects people, estimates their position, confirms them over several frames, and sends only small alerts to a map at the ground station.

## Slide 3

[0:45] Three research questions.
Question 1, accuracy: how well can we detect small people, and which techniques help.
Question 2, speed: which configuration is fast enough on an edge device while keeping the highest recall.
Question 3, the system: false alarms and misses, alert delay, and a confirmation method that tolerates GPS error.
One argument connects them: the drone already knows its altitude, position and heading, and that flight data helps all three.

## Slide 4

[0:35] The system has two sides. On the drone [chỉ hàng trên]: sample frames, detect people, convert each box to a ground position, confirm over several frames, and write every alert to disk before sending. At the ground station [chỉ hàng dưới]: receive alerts, merge alerts of the same person into incidents, rank them on a map. The drone never sends video, only small messages.

## Slide 5

[0:45] Data. There is no flood set large enough to train on, so I train on public data: VisDrone, urban drone images with very many small people, and AFO, people in water. SeaDronesSee is used for evaluation because it is the only labelled set with real altitude.
For the target, I labelled 188 frames from 9 flood videos, 509 people, and locked them with a hash before running any model. No parameter is chosen on this set; intervals come from bootstrap over the 9 sources.

## Slide 6

[0:35] Here is the map of techniques for a tiny person. They can act in three places: on the pixels before the network, on the network and its training data, and on the boxes after the network.
The three dark ones form the main pipeline. The twelve light ones I tried as options, each with a decision rule written down before it was run. I will go through them now, one slide each, and come back to this map at the end.

## Slide 7

[0:50] First technique: fine-tuning on the right data. The base model is YOLO26s pre-trained on COCO.
Adding VisDrone teaches small people: AP50 below 8 pixels on VisDrone validation goes from 0.167 to 0.554. But urban images alone lose people in water, so I add AFO; that is the main model, 0.568 on AFO test. Adding C2A, with large pasted people, made small people worse, so it is not used.
On the flood set there is a trade-off: recall below 8 pixels rises from 0.057 to 0.182, but AP50 falls, because the fine-tuned model also raises more false alarms. Keep this in mind: data decide what the model learns.

## Slide 8

[0:35] Second technique: batched tiling. Shrinking a 4K frame to 640 pixels divides every person by 6. So the frame is cut into 640-pixel tiles with 20 percent overlap, 32 tiles for 4K, and, unlike SAHI, all tiles go through the network in one batch, which suits TensorRT. Boxes cut by a tile edge are merged by intersection over the smaller box.
On the flood set tiling raises recall significantly. But tiling a low 4K frame at full size feeds the model large people it was not trained for, and precision drops to 0.065. That leads to the next idea.

## Slide 9

[0:40] The key measurement: what matters is the size of a person at the network input, not in the image.
On downscaled SeaDronesSee, the main model detects well from 6 to 45 pixels at the input; the base model is the opposite, 45 to 256 pixels. Below 4 pixels nobody is found, and on the flood set the main model misses 105 of the 115 people below 8 pixels at the input.
Each model has a size window. The next three techniques use this window in three ways.

## Slide 10

[0:45] Third technique: altitude-based downscaling. From altitude and camera, the expected person width is 0.5 metres times f over h, in pixels. I shrink the frame so people come to about 10 pixels, never enlarging, then tile and detect. Geolocation always uses the original pixels.
On 4K SeaDronesSee, AP50 of the main model goes from 0.235 with tiling at full size to 0.531, and a frame at about 40 metres needs 6 tiles instead of 32. The base model gains nothing: the method repairs exactly the weakness of the fine-tuned model.
Resizing by altitude has prior work; my part is doing it per frame from telemetry and measuring it by person size and on the whole pipeline.

## Slide 11

[0:40] Fourth technique, for when altitude is unknown, as in the flood videos: combine the two models after detection. For each box I compute its size at the network input; below 45 pixels I keep the main model's box, from 45 pixels the base model's. The 45 was chosen on SeaDronesSee, where the two models cross.
Applied once to the flood set, AP50 goes from 0.1482 to 0.1681, significant, mostly from large people. It is still below the base model, and it needs two inferences per frame, so it is an option for the ground station.

## Slide 12

[0:45] Fifth technique: test-time augmentation. The frame is predicted four times: original, flipped, enlarged to 1600 pixels, and both. The enlarged pass gives small people more pixels. The four sets of boxes are merged by weighted NMS, which averages overlapping boxes by confidence instead of keeping one.
On the flood set AP50 of the main model rises from 0.148 to 0.177, significant, the largest gain of all. Weighted NMS adds 0.0159 on VisDrone test-dev and 0.0221 on SeaDronesSee-MOT. But it is slow, 89.47 against 15.86 milliseconds per image, so it belongs on the ground station.

## Slide 13

[0:50] Sixth: more small people in the training data. Three ways, each against a control branch trained the same way.
Smaller swimmers made by tiling shrunken AFO images: the model learned the composites, but not real people. Pasting small people onto empty flood frames: false alarms on real empty flood frames rose from 0.083 to 0.288 boxes per frame. Not used.
Real search-and-rescue images from HERIDAL and WiSARD: AP50 on held-out rescue flights rose from 0.1619 to 0.3618, and flood false alarms did not rise significantly. It is a candidate, because it is one seed and there is no new flood set to test it on.
The lesson: generated people teach the model how they were generated; real people transfer.

## Slide 14

[0:50] Six ideas that did not help, and why.
The P2 head gives a tiny gain below 8 pixels compared with what data give. Brightening hurts small people, and flood misses are not in dark regions. Choosing one model by altitude almost always picks the main model. Merging all boxes of both models trades precision for recall and is not better than combining by size. Fusing frames fails because misses persist: only 0.162 of misses were seen in the frame before. And a second look at alert crops removes false alerts but also 26 of 68 correct ones.

## Slide 15

[0:25] Back to the map, now coloured by result. Twelve tried, three help, in green and orange: combining the two models, test-time augmentation with weighted NMS, and real rescue images. The message: changing the network or the pixels does not find more small people; data, the size at the input, and more looks at a larger size do.

## Slide 16

[0:40] Question 2, speed. Without a Jetson, I measured on a Kaggle T4, for ranking only.
TensorRT FP16 is 1.833 to 3.028 times faster than PyTorch with almost no loss. INT8 compresses confidence, so at the same threshold recall below 8 pixels halves; not used. FP16 with altitude-based downscaling has the highest recall on the Pareto front, 11.58 frames per second at p95.
For Jetson I only have estimates: Orin NX and Orin Nano Super process about 4 of the 8 frames per second needed when flying low. I do not claim the edge device keeps up.

## Slide 17

[0:35] Seventh: the processing rate follows altitude. A person stays in view for the footprint length divided by speed, so at F frames per second they are seen K times, and an alert needs 3 of them.
So the rate is recomputed after every frame. In simulation at 30 metres the miss rate falls from 0.567 at a fixed 2 frames per second to 0.033, and at 120 metres the drone runs 71.7 frames a minute instead of 120 without missing anyone. This is simulation and optimistic.

## Slide 18

[0:30] Question 3. Eighth: from pixel to ground position. The pixel offset times the ground sampling distance gives metres forward and right, rotated by the heading into north and east. GPS error dominates, so the station draws a 95 percent search area, 2.448 sigma, not a 1 sigma circle: at GPS sigma 3 metres the 1 sigma circle holds only 0.278 of people, the 95 percent area all of them. A compass bias is corrected from the GPS course.

## Slide 19

[0:40] Ninth: confirm people on the ground, not in the image. At 2 frames per second the same person's boxes barely overlap, median IoU 0.46 against 0.93 at 30 frames per second, so an image tracker like ByteTrack starts a new track every frame.
I group detections by ground position within 3 metres; three sightings in 5 seconds raise one alert. On real sequence v21 this alerts 12 of 19 people, ByteTrack 2. At 10 frames per second ByteTrack is better on false alerts, so the choice depends on the rate.

## Slide 20

[0:30] Tenth: the outbox. Every alert is written to SQLite before sending, coordinates first and the crop after acknowledgement. Back-off alone can wait up to 30 seconds after the link returns, so I added probing: after 2 seconds of silence, try the oldest message, and if it passes, send everything. In simulation no alert is lost, and the worst delay at half packet loss falls from 41.167 to 8.333 seconds.

## Slide 21

[0:30] At the ground station, alerts within 5 metres and 300 seconds join one incident, and none is discarded: on v21, 37 alerts become 19 incidents. Each incident has a priority that is a sum of explained parts, the operator's tag, confidence, extra drones, neighbours and waiting time. The weights are fixed, not learned, because there is no real rescue data to learn from.

## Slide 22

[0:30] Last, the person-size window gives a flight band. With 4K, tiling and downscaling, a 0.5 metre person can be found from 24 to 120 metres over distribution lines, and from 76 metres near 500 kV lines. With the full image at 1280 the ceiling is 52.8 metres whatever the camera: a 4K camera is wasted without tiling. This is a calculation, not a flight test.

## Slide 23

[0:40] To sum up. Contributions: a locked flood test set with evaluation by person size; size-aware detection, with downscaling by altitude, combining models by measured size range and a flight band, and twelve techniques tested with fixed rules, three helping; and ground-plane confirmation at low processing rates. Plus a complete system with simulators.
Limitations are real: a small flood set with one labeller, no real flight and no Jetson, and most of question 3 from simulation.
Next: measure on a real Jetson, collect flood video with telemetry, train with rescue images on three seeds, and let the station take a second look with augmentation. Now the demonstration.

## Slide 24

[Chuyển sang màn trình chiếu `http://127.0.0.1:8600`, phím F toàn màn hình. Mạch: màn 0, 1, 9, 10, 6, 5, 8 (màn 7 Giới hạn mở bằng phím 7 nếu còn giờ, vì slide 23 đã nói giới hạn); phím → sang màn tiếp, phím cách là hành động chính. Thao tác chi tiết ở `docs/DEMO_BAO_VE.md`. Chữ trên màn demo là tiếng Việt: đọc to phần cần thiết bằng tiếng Anh.]

[Màn 0, khoảng 0:35. Im vài giây, rồi phím cách.] This is a person. Only 7.9 by 14.1 pixels in a drone image. This person has the median label area in the frame; I did not pick them by hand. [Phím cách: máy quay lùi ra.]

[Màn 1, khoảng 1:00. Phím cách, mời một thầy cô bấm 20 giây.] Could you click on every person you can find? [Hết giờ, bấm Mô hình gốc, rồi Đã tinh chỉnh.] This frame has 69 labelled people. The base model finds 11. The fine-tuned model finds 27, but 42 of its boxes match no label. The labels were made by one person, and some clearly visible people have none.

[Màn 9, khoảng 1:00. Phím cách: video chạy, tự dừng ở khung 300.] This is a real flood video, 21 seconds, uncut, with no telemetry. How many people do you see? [Phím cách: lớp mô hình hiện.] There are 21; the model sees 5. [Phím cách: chạy tiếp, dừng ở khung 600.] This frame has 67 people; the model sees 19 and misses 48. Of these 67 people, 48 are below 16 pixels. [Phím cách: màn kết.] Over the labelled frames of this video: 48 of 241 people found, 19 false alarms, at the operating threshold. This is not AP50.

[Màn 10 Thước pixel, khoảng 0:50. Phím cách: người thu nhỏ dần, mỗi mức gần 2 giây; phím cách lần nữa để dừng.] This is the same person in a SeaDronesSee image, chosen by label, not by result. I shrink the whole frame, as if the drone were climbing; the corner shows how many times the frame has been shrunk. The models really run at each level. [Ở 16 px.] The base model loses this person from 16 pixels; the main model still sees them. [Tới 4 px.] At 4 pixels this person is still found, but that is only one person. The curve on the right is measured over many people: at 4 to 6 pixels, only about a quarter are found on SeaDronesSee, and far fewer on flood images. That is why I say below 8 pixels is not usable.

[Màn 6, khoảng 1:15. Khi bản đồ có vài điểm, phím cách cắt sóng; chờ vài cảnh báo kẹt; phím cách nối lại.] Now I cut the link. Alerts pile up in the queue on the drone. [Nối lại.] The yellow points are alerts sent late. No alert is lost. Note that 37 alerts are not 37 people: 12 people, 13 false alerts, 12 duplicates. The link here is a simulated switch, but the queue is the real code that runs on the drone.

[Màn 5, khoảng 0:50. Mời một thầy cô khác chọn ảnh cần cử thuyền, 20 giây.] Now you are the rescue commander. Which alert would you send a boat to? These are the first 12 alerts in time, not selected: 7 people, 1 duplicate alert, 4 false alerts. That is why every alert carries a small crop. The thesis does not measure how well operators classify them.

[Màn 7, ngoài mạch, chỉ khi còn giờ: phím 7. Đọc từng dòng.] Before you ask, these are the limits of this work. [Đọc các dòng trên màn, bằng tiếng Anh.]

[Màn 8, khoảng 0:30. Để chạy 12 giây, im lặng ở câu cuối.] The base model missed the person we saw at the start; after fine-tuning, the model finds them. But 42 people in this image are still not found. That is the next piece of work.

[Quay về PowerPoint, sang slide 25.]

## Slide 25

[0:15] Thank you. In one line per question: data and the size at the network input matter most, and of twelve further techniques three help; FP16 with altitude-based downscaling, with Jetson speed only estimated; and ground grouping at low rates, with an outbox that loses no alert. I welcome your questions.
[Để slide này trong lúc hỏi đáp; câu hỏi dễ gặp ở `docs/DEMO_BAO_VE.md`.]

## Slide 26

[Dự phòng. Mở khi được hỏi số cụ thể trên tập lũ.] Read the rows of the base model and the main model. Stress: the intervals are wide because there are only 9 sources; fine-tuning raises recall for people below 16 pixels, while on AP50 the base model is first however it is counted.

## Slide 27

[Dự phòng. Mở khi được hỏi vì sao chọn mô hình trên tập lũ khác với VisDrone.] On VisDrone the fine-tuned models are all above 0.5 and the base model is at 0.269; on SeaDronesSee and on the flood set the base model is first. The flood set agrees with SeaDronesSee, not VisDrone: an urban set measures small people on streets, not false alarms on water, roofs and crowds. Without the unlabelled crowd frame the gap narrows but the order stays.

## Slide 28

[Dự phòng. Mở khi được hỏi chi tiết ghép hai mô hình.] Against the main model the combination gains 0.0199 overall, significant, and 0.1048 above 32 pixels; against the base model it is still 0.1007 lower. Below 8 pixels its recall is the main model's, well above the base model. On VisDrone test-dev the combination is slightly worse above 32 pixels, because there the main model already learned large people of the same dataset.

## Slide 29

[Dự phòng. Mở khi được hỏi vì sao chọn FP16 mà không chọn INT8.] INT8 is fastest on the full image but has lower operating recall. The selected configuration is FP16 downscaled to 10 pixels: 11.58 frames per second at p95, operating recall 0.580, AP50 0.534, the highest on the Pareto front. Tiling at the original resolution is both slower and worse.

## Slide 30

[Dự phòng. Mở khi được hỏi thiết bị yếu có dùng được không.] This is simulation; the Jetson profiles are estimates, not measurements. At 30 metres, Orin NX and Orin Nano Super process only 240 frames in 60 seconds, with a miss rate of 0.067. At 100 metres, Nano Super processes 160 frames and still misses no one. So weak devices fall short exactly when flying low; the slowest stage is shrinking the 4K frame on the CPU.

## Slide 31

[Dự phòng. Mở khi được hỏi sai số vị trí hay mất mạng.] Top: with GPS noise only at 50 metres, the 95 percent area holds every person up to sigma 3 metres and 0.833 at sigma 5 metres. Bottom: Without probing, the scenario with half of the packets lost plus an outage from second 20 to 35 loses on average a share of 0.033 of the alerts; with probing it is 0 in every row. The median latency sometimes rises slightly with probing, but the maximum latency always falls.

## Slide 32

[Dự phòng. Mở khi được hỏi yêu cầu.] I checked the 23 requirements of Chapter 3 against evidence. 17 are met, one of them only in simulation. 3 operator functions exist but were not tried with rescue workers. 2 are partly met: running on a Jetson, and accuracy on the smallest people. 1, throughput on the edge device, could not be verified without a Jetson.

## Slide 33

[Dự phòng. Mở khi được hỏi người bao nhiêu pixel thì thấy.] 4K SeaDronesSee frames were downscaled by 1 to 6 and tiled one to one, so the pixels on the person are the only variable. Below 4 pixels neither model detects anyone; at 4 to 6 pixels the main model finds 0.256 and the base model almost no one; the main model needs about 6 to 8 pixels for a recall near 0.5, and from 45 pixels it falls below the base model.

## Slide 34

[Dự phòng. Mở khi được hỏi cảnh báo thật trông thế nào.] These are the first 12 alerts in time on sequence v21, not selected: 7 first sightings of a person, 1 duplicate alert and 4 false alerts, and all 4 false alerts are boxes on boats.

## Slide 35

[Dự phòng. Mở khi được hỏi nên bay cao bao nhiêu.] In simulation, the main model misses no one from 80 metres up; flying low is the weak point, because people leave the frame faster and are seen fewer times. The base model misses many people at every altitude, worst when flying high (0.967 at 160 metres), because people are too small for it.

## Slide 36

[Dự phòng. Mở khi được hỏi mất ack thì sao.] Each alert is two packets with the same identifier: the position packet goes first, and the crop is sent only after the position is acknowledged. During an outage the packets wait in the queue on disk. If an acknowledgement is lost, the drone resends; the station sees an identifier it already has and ignores it, so each alert is recorded exactly once.

## Slide 37

[Dự phòng. Mở khi được hỏi triển khai.] On the drone runs a Python pipeline with YOLO26 and an SQLite queue; on the ground, an ordinary computer runs the station with FastAPI and SQLite, and the Leaflet map is bundled so it works without internet. The two sides share only the message schema; the station needs no GPU and does not install PyTorch.

## Hỏi đáp dự kiến

Trả lời ngắn trước, rồi mở slide dự phòng nếu cần. Bảng câu hỏi gốc và nguồn ở `docs/DEMO_BAO_VE.md` (mục "Câu hỏi dễ gặp"); thứ tự câu hỏi như bản Việt.

**Without a Jetson, why call it an edge device?**
I measured on a T4 GPU and use it only to rank configurations. Jetson timing is an estimate from a timing simulation, with the assumptions stated and in a separate table. I do not claim the edge device keeps up; measuring on a real Jetson is the first item of future work. [Slide 16, dự phòng 30]

**How many pixels does a person need to be seen reliably?**
Counted at what the network actually sees: below 8 pixels it is not usable; on flood images the best range is 11 to 32 pixels, recall 0.319 to 0.379; on controlled downscaling of SeaDronesSee, recall is 0.5 or more from 8 to 45 pixels. The rule for "stable" is point recall of 0.5 or more without a gap; I set it after seeing the SeaDronesSee curve, before computing the flood part, and I record that. [Slide 9, dự phòng 33, màn 10]

**Why not enlarge the frame when people are too small?**
I tried it: enlarging the frame to 8 pixels when the expected person is smaller, on downscaled SeaDronesSee. It brought no significant improvement at any level, while the number of tiles grows with the square of the enlargement. So the remedy for people who are too small is to fly lower or to tile at the original resolution, not to enlarge.

**Does a 4K camera help?**
Only if the network sees that resolution. With the full image at 1280, 4K, 1080p and 720p give the same person size at the network input; for at least 8 pixels, all can fly only up to 52.8 metres. With tiles at 1:1, 4K reaches 158.4 metres, but more slowly. [Slide 22]

**Is altitude-based downscaling a new idea?**
No. Messmer and colleagues in 2022, and Ahmed and Pizarro in 2025, did it. The part of this thesis is putting it into an edge pipeline driven by per-frame telemetry, measuring accuracy by person size with confidence intervals, measuring computing cost at the same time, and connecting it with the processing rate and confirmation.

**Are 188 frames enough to conclude anything?**
The 188 frames contain 509 people. With only 9 sources, the bootstrap intervals by source are wide, and one source has 241 people. I record this as a limitation. The main conclusion, that fine-tuning raises recall of small people but not AP50, holds also when the unlabelled frame is left out.

**Why is the fine-tuned model worse than the base model on flood images?**
Only on AP50. Fine-tuning raises recall for people below 16 pixels, but precision falls (0.287 against 0.615), with false alarms concentrated in the 480p video and in crowds. The base model is more cautious and clearly stronger on large people. Ways to fix it: a threshold chosen for flood scenes on a separate flood set, or flood images without people as negative examples. Negative examples were tried once and stopped before the negative arm was trained: continuing to fine-tune alone lowered validation mAP50 from 0.782 to 0.77729, so it needs a full training run.

**There are no small people in flood scenes to learn from: why not paste them in?**
I tried it. People cut from VisDrone and AFO, at 6 to 24 pixels, were pasted onto 138 real flood frames checked to contain nobody, and the main model was fine-tuned further, with the decision rule fixed before training. On test composites AP50 rose from 0.1236 to 0.5926, but they share the pasting method, so the model may have learned the pasting itself. On 156 real flood frames without people, boxes per frame rose from 0.083 to 0.288, significant. It fails its rule and is not used. [Slide 13]

**Did you use public search-and-rescue data?**
Yes, last. I added 1,000 images of real people from HERIDAL and WiSARD, only images with small people, spread over flights, and fine-tuned further, with the rule fixed before training. It is the only data change that passed its rule: on held-out search-and-rescue images AP50 rose from 0.1619 to 0.3618, significant, with no loss of small people on VisDrone and none on SeaDronesSee. False alarms on flood frames without people rose from 0.083 to 0.167, not significantly. I treat it as a candidate: one seed, and no new flood set to test it on flood scenes. [Slide 13]

**Why not fix the crowd frame without labels?**
The set was locked before any model was run. Fixing labels after seeing the results would mean adjusting the data to the model. I keep the numbers of the locked set as the main numbers and also report them without that frame; the conclusion does not change.

**Were the demo frames picked because they look good?**
No. Three rules for choosing frames were written before the lock: the frame with the most small people, a typical frame, and the frame where the model is most wrong. One frame shows the model clearly failing.

**Was brightening the regions where nothing is detected tried?**
Yes, with a negative result. CLAHE at three clip limits and gamma 0.8 and 0.6, chosen on validation sets. The stronger CLAHE is, the more small people are lost: recall below 8 pixels on VisDrone validation falls by 0.028, 0.061 and 0.085. Gamma 0.8 changed nothing significant on the flood set at IoU 0.5. On VisDrone, people in dark regions really are harder (0.573 against 0.693), but no enhancement helped them; on flood images, dark regions are not where people are missed (0.237 against 0.213). A better direction is brightness augmentation during training, or an enhancement module learned together with the detector such as IA-YOLO, which needs retraining. [Slide 14]

**What about slowing the video down, processing more frames and fusing them?**
I ran the main model at 10 frames per second on all 23 SeaDronesSee-MOT sequences and fused the boxes of the 2 previous processed frames by centre distance, using only past frames so it can still run in real time. Chosen on 12 training sequences and checked on 11 validation sequences: AP50 rose by 0.026, not significantly, and at the same precision recall fell by 0.030. The reason is that misses persist: only 0.162 of the misses had been detected in the previous frame. This is preliminary, because these sequences contain almost no people below 16 pixels. Multi-frame information is better used inside the network, which needs retraining. [Slide 14]

**Which other techniques help detect small people?**
I tried twelve techniques beyond the main model, collected in Table 7.5; three help: combining the two models by size, test-time augmentation, and adding real search-and-rescue images in training. The one with the highest flood AP50 is test-time augmentation: a horizontal flip and an extra pass at 1600 pixels. On VisDrone validation, AP50 below 8 pixels rises by 0.040; on the flood set, AP50 rises from 0.148 to 0.177, significantly, more than combining two models but still below the base model. Part of the higher recall comes from extra boxes: at the same precision, flood recall rises by only 0.026, not significantly. And it is slow: 89.47 against 15.86 milliseconds per image on the development machine. Merging the four passes by weighted NMS at 0.55 instead of the default NMS adds more: 0.0159 on VisDrone test-dev and 0.0221 on SeaDronesSee-MOT, significant. So it is not enabled on the drone, but proposed for the ground station. [Slide 12, slide 15]

**Did you try WBF or other ways to merge boxes?**
Yes. I merged the union of both models' boxes with NMS, weighted NMS and WBF, chose on VisDrone and SeaDronesSee validation, and weighted NMS at IoU 0.5 was selected. On SeaDronesSee-MOT it beats the main model by 0.0973, significant, but by trading precision for recall (precision 0.6435 to 0.4954), and it is not significantly better than combining by size; on VisDrone test-dev it is 0.0061 worse than combining by size. WBF was the weakest in crowded scenes, as a 2026 study of sliced inference also found. Not enabled. For merging the four passes of test-time augmentation, also chosen on the two validation sets, weighted NMS at 0.55 beats NMS at 0.7 significantly on both VisDrone test-dev (+0.0159) and SeaDronesSee-MOT (+0.0221), so it is used with augmentation on the station. [Slide 14, slide 12]

**Why not choose the model from the altitude, which is cheaper?**
I tried it: one model per frame, chosen from the expected person size, with the 45-pixel threshold taken unchanged from the size combination. On SeaDronesSee-MOT it does not differ from the main model (−0.006). Search flights are usually high enough that the rule almost always picks the main model, and large people on the UAV are already handled by altitude-based downscaling. [Slide 14]

**Why does the pipeline use a threshold of 0.1 but evaluate at 0.25?**
The low threshold reduces misses; the extra false alarms are filtered by multi-frame confirmation, because false alarms rarely repeat at the same ground position over several frames. The threshold of 0.25 is a common threshold for comparing operating recall between models. I also tried thresholds by box size; they did not help.

**Why bootstrap by video and not by image?**
Frames of the same video share scene and altitude, so the model's errors on them are correlated. Treating them as independent gives falsely narrow intervals. So for SeaDronesSee and the flood set, I resample by video, that is, by source.

**Why not use ByteTrack?**
At 2 frames per second, the boxes of the same person in two consecutive frames hardly overlap, so ByteTrack starts a new track almost every frame. Grouping by ground position confirms 12 of 19 people, ByteTrack 2. But at 10 frames per second ByteTrack is better because it has fewer false alarms, so the choice depends on the processing rate. [Slide 19]

**Why are there so many duplicate alerts?**
The drone's GPS drifts, so one person splits into several clusters on the ground. The station merges nearby alerts into one incident and discards no alert. [Slide 21]

**Can the simulation results be trusted?**
The simulation runs the real code of the pipeline; only the video and the detector are replaced. The simulated detector follows the recall measured by person size, plus random false alarms. But I also record a case where simulation was wrong: counting people by group looked better in simulation and worse on real video, because the simulation does not split one person into several clusters when GPS drifts. That is why I always label results as simulation.

**What about several drones flying together?**
The station already receives alerts from several drones: two alerts from different drones use a wider merging radius, because the two GPS receivers are independent; each extra drone that sees the person adds 0.5 to the priority. Coordinating several drones and dividing the search area is future work, not done.

**How is this different from existing products?**
SARUAV analyses images after upload, Loc8 scans images or video on a laptop, and FlightHub 2 relies on streaming video to the ground. FloodEye detects, locates and confirms on the drone and sends only small alerts, because a flood area may have no good link. But this is a research prototype, not used in real rescues as SARUAV is.

**How is software quality ensured?**
Each component is an interface with a fake implementation, so tests run without a model, GPU or data. At the code lock there were 312 tests in 46 files, all passing, run automatically on GitHub Actions. Each stage writes JSONL logs and metrics are computed afterwards from the logs; each run records its configuration, commit and model hash for reproduction.

**Privacy and security?**
This is a recorded limitation: the link between drone and station is not authenticated or encrypted; the station has no access control and no retention period for person crops. Flood images are copyrighted, so only labels and sources are published, not the images. The main model inherits the non-commercial restriction of AFO.

**With more time, what would you do first?**
Measure on a real Jetson, including power and heat; extend the flood set with videos that have telemetry, to evaluate altitude-based downscaling on flood scenes; reduce the false alarms of the fine-tuned model on flood images; train with search-and-rescue images on three seeds and test on a new flood set, since it is the only data addition that passed its rule; and let the ground station take a second look at alerted frames with test-time augmentation.
