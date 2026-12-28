# Lời thuyết trình bảo vệ (tiếng Anh)

Dùng cùng `runs/slides/FloodEye_defence_EN.pptx` (bản trình chiếu trước hội đồng) và màn trình chiếu demo (`./run.sh trinh-chieu`). Tổng 30 slide: 28 slide chính (slide 27 là demo, slide 28 cảm ơn) và 2 slide dự phòng (29, 30). Khoảng 20 phút: slide khoảng 15 phút (cộng giờ ghi ở các mục ra 14 phút 35 giây, chừa chỗ cho câu chuyển), demo khoảng 5 phút. Mỗi mục `## Slide N` được `runs/slides/build_deck.js` chép vào ghi chú người nói của bản tiếng Anh; bản tiếng Việt `THUYET_TRINH.md` cùng nội dung, cùng số mục, đi với `FloodEye_defence_VI.pptx` để chuẩn bị. Sửa một bản thì sửa bản kia theo.

Cách đọc: mỗi slide một thông điệp, chính là tiêu đề. Lời nói đi theo thứ tự trên màn, từ trái sang phải, từ trên xuống; chỉ dẫn trong ngoặc vuông bằng tiếng Việt, "[chỉ vào …]" là chỗ đưa tay hay con trỏ. Lời nói tiếng Anh, số dùng dấu chấm thập phân như quyển và slide. Mỗi slide chỉ đọc to một hai số chính; số còn lại để trên màn. Dòng "[Chuyển phần.]" ở cuối slide 5, 16, 19, 24 là câu nối sang phần sau. Tờ nhắc một trang: `THUYET_TRINH_NHAC.md`. Số chép từ quyển (`docs/thesis/`, chương 4, 7) và `docs/DEMO_BAO_VE.md`; không thêm số mới. Ba điều không nói: thiết bị biên "keeps up" hay "real time"; kết quả mô phỏng như đo thật; thời gian Jetson như số đo.

Mạch: bài toán (slide 2–5), câu hỏi 1, kỹ thuật cho người nhỏ (6–16), câu hỏi 2, tốc độ (17–19), câu hỏi 3, hệ thống (20–24), kết luận (25–26), demo (27). Góc phải mỗi slide có nhãn phần đang nói.

Thiếu giờ: bỏ slide 15 (nói một câu ở slide 16: "the six grey ones did not help"), rồi slide 22, rồi slide 24; trong demo bỏ màn 10, rồi màn 1. Slide 29–30 là dự phòng: không chiếu, chỉ mở khi được hỏi (trong PowerPoint gõ số slide rồi Enter để nhảy tới).

## Slide 1

[0:20] Good morning. My name is Mai Tran Huy. My thesis is about detecting small people in drone images of flooded areas, on an edge device. I will present for about fifteen minutes, then give a five-minute demonstration.

## Slide 2

[0:40] Let me start with a single frame.
[Chỉ khung trái.] This is a 4K frame from a drone; the person is inside the red circle. [Chỉ ô phóng to.] Enlarged, that person is only about 8 by 8 pixels.
[Chỉ ba dòng dưới.] This is not a rare case: in my flood test set, 88 of 509 people are below 8 pixels. On top of that, the computer on the drone is weak, and the link to the ground can drop for tens of seconds.

## Slide 3

[0:30] Those three constraints lead to three questions.
[Chỉ lần lượt ba thẻ.] Which techniques find more small people? Which configuration is fast enough on the drone? And do alerts reach the ground correctly, when GPS is off and the link is down?
[Chỉ dải dưới.] One idea runs through all three: the drone already knows its altitude, position and heading, and I make use of exactly that.

## Slide 4

[0:40] Before going question by question, here is the whole system.
[Chỉ hàng trên.] On the drone: detect people, turn pixel positions into ground coordinates, confirm over several frames, then write alerts to an outbox on disk. Under each block is the slide that covers it.
[Chỉ mũi tên đỏ.] Because the link is unreliable, the drone sends only alerts, never video.
[Chỉ hàng dưới.] The station receives them, merges them into incidents and puts them on a dispatch map.

## Slide 5

[0:30] A word on data.
[Chỉ thẻ trái.] The flood test set is labelled by me: 188 frames, 509 people. I locked it with a hash before running any model, and no parameter is chosen on it, so the results cannot be tuned to it.
[Chỉ ba thẻ phải.] Training uses VisDrone and AFO; SeaDronesSee is for evaluation because it has real altitude. Flood images are copyrighted, so they appear only in the demonstration.
[Chuyển phần.] Now, the first question.

## Slide 6

[0:30] Question one: how to see more small people. I group the techniques by where they act.
[Chỉ ba cột.] Before the network, we change the pixels; in the network, its architecture and training data; after the network, how boxes are merged.
[Chỉ các ô đậm.] The three dark boxes are the main pipeline. I tried all the others, and each decision rule was written before measuring.

## Slide 7

[0:35] The first step is data.
[Chỉ ba thẻ, trái sang phải.] The base model reaches only 0.167 AP50 on people below 8 pixels. Fine-tuning on VisDrone takes it to 0.554. Adding AFO, people in water, gives the main model.
[Chỉ dải dưới.] But not every dataset helps: adding C2A, with large pasted people, made small people worse, so I dropped it.

## Slide 8

[0:40] On flood video, there is a price.
[Chỉ cặp cột đầu.] Recall below 8 pixels rises from 0.057 to 0.182. [Chỉ cặp cột precision.] In exchange, precision falls from 0.615 to 0.287, so overall AP50 falls.
In other words, the model has moved toward small people, but false alarms on flood images are still an open problem. The full table is on backup slide 29.

## Slide 9

[0:35] Why does this happen? Because each model sees well only within a size window.
[Chỉ trục ngang.] The horizontal axis is the person's size as it enters the network. [Chỉ đường đỏ.] The main model works well from 6 to 45 pixels; [chỉ đường xanh] the base model from 45 pixels up. Below 4 pixels, neither sees anyone.
So the task becomes: keep people inside the window. The next three slides are three ways to do it.

## Slide 10

[0:30] The first way is tiling.
[Chỉ lưới.] Shrinking a whole 4K frame to 640 pixels makes people six times smaller. Cutting it into 32 tiles keeps them at full size, and all 32 tiles run as one batch on the GPU.
[Chỉ hai số.] Flood recall rises by 0.051. But when flying low, people are already large, and tiling drops precision to 0.065. The next technique fixes exactly that.

## Slide 11

[0:40] The second way: use altitude to shrink the frame just enough.
[Chỉ hình trái.] At 30 metres a person is about 42 pixels; shrinking the frame 4.2 times brings them to about 10 pixels, and needs 2 tiles instead of 32. [Chỉ thẻ công thức.] The expected size comes from altitude and focal length, and the frame is never enlarged.
[Chỉ số bên phải.] On 4K SeaDronesSee, AP50 of the main model rises from 0.235 to 0.531. That is the best seed; I trained two more, the mean is 0.4631, but at IoU 0.3 all three seeds gain significantly. The idea exists in prior work; my part is computing it per frame from flight data, and measuring it by person size and by speed.

## Slide 12

[0:30] But flood videos have no altitude. Then I combine the two models by box size.
[Chỉ trục.] Boxes below 45 pixels come from the main model, larger ones from the base model; 45 is exactly where the two curves on slide 9 cross.
[Chỉ số.] Flood AP50 rises from 0.1482 to 0.1681, significantly, but stays below the base model. And it runs two models, so it is an option for the station.

## Slide 13

[0:30] What helps most on the flood set is looking several times.
[Chỉ bốn lượt.] The original, a flipped copy, and an enlarged pass at 1600 pixels that gives small people more pixels. [Chỉ thẻ cam.] The four results are merged with weighted NMS, which averages overlapping boxes.
[Chỉ số.] Flood AP50 goes from 0.148 to 0.177. But each image takes 89.47 milliseconds instead of 15.86, so I propose it for the station, not the drone.

## Slide 14

[0:35] I also tried adding small people to the training data, in three ways.
[Chỉ thẻ trái.] Composites of shrunken swimmers: not significant. [Thẻ giữa.] People pasted onto empty flood frames: false alarms rise from 0.083 to 0.288 per frame. [Thẻ phải.] Only real rescue images help: AP50 from 0.1619 to 0.3618, but with one seed, so I call it a candidate.
The lesson: generated people teach the model to recognise the generation, not people.

## Slide 15

[0:30] The six remaining ideas did not help.
[Lướt theo hàng.] A P2 head adds very little. Brightening loses small people. Choosing a model by altitude almost always picks the main model. The union of all boxes trades precision for recall. Fusing frames does not help, because missed people stay missed. And a second look at crops removes real people too.
The numbers are on backup slide 30.

## Slide 16

[0:25] So, question one: twelve tried, three help.
[Chỉ ô xanh lá.] Combining two models and test-time augmentation, both for the station. [Chỉ ô cam.] Real rescue images are a candidate. On the drone, the main pipeline stays fine-tuning, tiling and altitude-based downscaling.
[Chuyển phần.] We can see people; the next question is whether it is fast enough.

## Slide 17

[0:40] Question two, speed.
[Chỉ ba nhóm cột.] These are frames per second for the whole pipeline, on a Tesla T4 with 4K frames. Tiling with 32 tiles is the slowest; altitude-based downscaling is much faster.
[Chỉ số trên phải.] TensorRT FP16 is 1.833 to 3.028 times faster than PyTorch, with almost no loss of accuracy. INT8 is a little faster still, but recall below 8 pixels falls from 0.217 to 0.108.
[Chỉ thẻ xanh.] So I chose FP16 with downscaling: 11.58 frames per second. I have no Jetson, so the T4 gives only a relative ranking.

## Slide 18

[0:35] What about weaker devices? This part is a simulation.
[Chỉ cột.] Flying 60 seconds at 30 metres requires 480 frames. The T4 and AGX Orin process them all; Orin NX and Orin Nano Super manage 240, that is 4 of 8 frames per second.
[Chỉ dòng dưới.] The slowest step is not the model, but shrinking the 4K frame on the CPU.
To be clear: Jetson speed is an estimate, and no configuration reaches 8 frames per second on these devices when flying low.

## Slide 19

[0:35] When not every frame can be processed, use frames where they matter.
[Chỉ các bước.] Flying low, a person crosses the frame very fast, and an alert needs 3 sightings. So after every frame, the drone recomputes its processing rate from altitude and speed.
[Chỉ cặp cột 30 mét.] At 30 metres, the miss rate falls from 0.567 to 0.033. [Chỉ số dưới.] At 120 metres it saves work: 71.7 frames instead of 120. This is a simulation, and an optimistic one.
[Chuyển phần.] Detection is fast enough; the last question is getting alerts to the ground correctly.

## Slide 20

[0:35] Question three, the system. The first job is turning a pixel into a ground position.
[Chỉ hình trái.] From the pixel offset, altitude and heading, I get north and east coordinates.
[Chỉ vòng tròn.] But with a GPS error of 3 metres, only 0.278 of people fall inside the 1σ circle, so a single point is not enough. I report a 95% search area, and every person falls inside it. This is a simulation at 50 metres over flat water.

## Slide 21

[0:40] The second job is confirmation, and I confirm on the ground, not in the image.
[Chỉ thẻ trái.] At 2 frames per second, the same person moves about 254 pixels between frames while the box is only about 25 pixels, so an image tracker loses them. [Chỉ thẻ giữa.] On the ground the person barely moves: 3 sightings within 3 metres make one alert.
[Chỉ số.] The result: alerts on 12 of 19 people, against 2 for ByteTrack. But at 10 frames per second ByteTrack gives fewer false alarms, so the choice depends on the processing rate.

## Slide 22

[0:30] The third job is sending alerts over a patchy link.
[Chỉ các bước.] Every alert is written to disk first; coordinates go first, the crop after. When the link is silent for 2 seconds, the drone tries the oldest message; if it passes, it sends everything.
[Chỉ biểu đồ.] With an outage, the maximum delay falls from 48.0 to 17.333 seconds. And no alert is lost.

## Slide 23

[0:30] At the station, alerts are merged into incidents.
[Chỉ ảnh.] This is the dispatch screen during a simulated flight with an outage; the interface is in Vietnamese for local operators.
[Chỉ số.] On a SeaDronesSee video, 37 alerts merge into 19 incidents, none discarded. [Chỉ danh sách.] Each incident has a priority score, and the operator can see where every point comes from. The weights are fixed, because there is no real rescue data to learn them from.

## Slide 24

[0:30] Finally, the size window also gives flight rules.
[Chỉ các thanh.] The lower bound is the obstacle plus a 10-metre margin; the upper bound is the 120-metre ceiling. Over distribution lines, fly 24 to 120 metres; over 500 kV towers, 76 to 120 metres.
[Chỉ dải dưới.] And a surprise: with the full image, a 4K camera does not help at all; the ceiling is 52.8 metres for every camera. This is a calculation, not a flight test.
[Chuyển phần.] Let me sum up.

## Slide 25

[0:30] Answers to the three questions.
[Câu 1.] Data and the person's size at the network input matter most; of twelve further techniques, three help, and below 8 pixels nothing is reliable yet.
[Câu 2.] TensorRT FP16 with altitude-based downscaling; speed on a Jetson is still an estimate.
[Câu 3.] Ground confirmation at low frame rates, a 95% search area, and an outbox that loses no alert.

## Slide 26

[0:35] [Chỉ thẻ trái.] The main contributions are three: a locked flood test set with evaluation by person size; size-aware detection, with twelve techniques tested by fixed rules; and confirmation on the ground.
[Chỉ thẻ phải.] The limits are clear too: a small flood set, no real flight, no Jetson, and most of question three is simulation.
[Chỉ dải dưới.] So the next steps are measuring on a real Jetson and collecting flood video with flight data. Now, the demonstration.

## Slide 27

[Chuyển sang màn trình chiếu `http://127.0.0.1:8600`, phím F toàn màn hình. Mạch: màn 0, 1, 9, 10, 6, 5, 8 (màn 7 Giới hạn nằm giữa 5 và 8: còn giờ thì đọc, thiếu giờ thì bấm → để qua); phím → sang màn tiếp, phím cách là hành động chính. Thao tác chi tiết ở `docs/DEMO_BAO_VE.md`. Chữ trên màn demo là tiếng Việt: đọc to phần cần thiết bằng tiếng Anh. Ba nguyên tắc: mỗi màn hỏi trước, máy trả lời sau; mời hội đồng tự tay làm ba lần (màn 1, 6, 5), nên để sẵn một bàn phím rời đưa cho thầy cô ở màn 6; để im lặng ở hai chỗ (video màn 9 lần đầu, câu cuối màn 8).]

[Mở màn, một câu.] The slides were mostly numbers; for these five minutes, I would like you to try it yourselves.

[Màn 0, khoảng 0:35. Im 3–4 giây, không nói gì.] Can you see a person in this image? [Chờ một chút. Phím cách.] This is a person. Only 7.9 by 14.1 pixels in a drone image. This person has the median label area in the frame; I did not pick them by hand. [Phím cách: máy quay lùi ra.]

[Màn 1, khoảng 1:00. Mời một thầy cô lên cầm chuột.] So how many people are in the whole frame? May I invite one of you to try: 20 seconds, click on every person you can find. [Phím cách để bắt đầu. Hết giờ, đọc số thầy cô tìm được, cảm ơn. Bấm Mô hình gốc, rồi Đã tinh chỉnh.] This frame has 69 labelled people. The base model finds 11. The fine-tuned model finds 27, but 42 of its boxes match no label. The labels were made by one person, and some clearly visible people have none. [Không so người với máy: hai bên chấm theo cách khác nhau.]

[Màn 9, khoảng 1:00. Phím cách: video chạy. Im lặng, để thầy cô xem.] This is a real flood video, 21 seconds, uncut, with no telemetry. [Video tự dừng ở khung 300.] How many people can you count in this frame? [Chờ một hai người trả lời. Phím cách: lớp mô hình hiện.] There are 21; the model sees 5. [Phím cách: chạy tiếp, dừng ở khung 600.] This frame is more crowded: 67 people; the model sees 19 and misses 48. Of these 67 people, 48 are below 16 pixels. [Phím cách: màn kết.] Over the labelled frames of this video: 48 of 241 people found, 19 false alarms, at the operating threshold. This is not AP50.

[Màn 10 Thước pixel, khoảng 0:50. Trước khi bấm.] Why does the model miss so many? This is one person in a SeaDronesSee image, chosen by label, not by result. I will shrink the whole frame, as if the drone were climbing. How small do you think this person can get before the model loses them? [Chờ một câu đoán. Phím cách: người thu nhỏ dần, mỗi mức gần 2 giây; phím cách lần nữa để dừng.] The models really run at each level. [Ở 16 px.] The base model loses this person from 16 pixels; the main model still sees them. [Tới 4 px.] At 4 pixels this person is still found, but that is only one person. [Chỉ vào đường cong.] The curve on the right is measured over many people: at 4 to 6 pixels, only about a quarter are found on SeaDronesSee, and far fewer on flood images. That is why I say below 8 pixels is not usable.

[Màn 6, khoảng 1:15. Đưa bàn phím rời cho một thầy cô.] On slide 22 I said no alert is lost when the link drops. Could you cut the link for me: when the map on the right has a few points, press the space bar. [Thầy cô cắt sóng.] Alerts pile up in the queue on the drone; the station receives nothing. Please press space again to restore the link. [Nối lại.] The yellow points are alerts sent late. No alert is lost. Note that 37 alerts are not 37 people: 12 people, 13 false alerts, 12 duplicates. The link here is a simulated switch, but the queue is the real code that runs on the drone. [Nhận lại bàn phím.]

[Màn 5, khoảng 0:50. Mời một thầy cô khác.] So at the station, who decides? Now you are the rescue commander: 20 seconds, click on the images you would send a boat to. [Phím cách để bắt đầu; phím cách lần nữa để chốt sớm.] These are the first 12 alerts in time, not selected: 7 people, 1 duplicate alert, 4 false alerts. That is why every alert carries a small crop: a person still makes the decision. The thesis does not measure how well operators classify them.

[Màn 7, chỉ khi còn giờ; thiếu giờ thì phím → để qua. Đọc từng dòng.] Before you ask, these are the limits of this work. [Đọc các dòng trên màn, bằng tiếng Anh.]

[Màn 8, khoảng 0:30. Để chạy 12 giây.] And the person we saw at the start? The base model missed them; after fine-tuning, the model finds them. [Câu cuối hiện. Im 3 giây.] But 42 people in this image are still not found. That is the next piece of work.

[Quay về PowerPoint, sang slide 28.]

## Slide 28

[0:15] Thank you. One point per question: data and the size at the network input matter most, and of twelve further techniques three help; FP16 with altitude-based downscaling, with Jetson speed still an estimate; and ground grouping at low frame rates, with an outbox that loses no alert. I welcome your questions.
[Để slide này trong lúc hỏi đáp; câu hỏi dễ gặp ở `docs/DEMO_BAO_VE.md`.]

## Slide 29

[Dự phòng. Mở khi được hỏi số cụ thể trên tập lũ.] Read the base and main model rows. Stress: the intervals are wide because there are only 9 sources; fine-tuning raises recall below 16 pixels, while the base model has the highest AP50.

## Slide 30

[Dự phòng. Mở khi được hỏi "which other techniques" hay số của một kỹ thuật.] One row per technique: where it runs, one number, and the decision. Three rows are not "Not used": combining two models and test-time augmentation with weighted NMS (options for the station), and real rescue images (a candidate, one seed).

## Hỏi đáp dự kiến

Trả lời ngắn trước, rồi mở slide dự phòng nếu cần. Bảng câu hỏi gốc và nguồn ở `docs/DEMO_BAO_VE.md` (mục "Câu hỏi dễ gặp"); thứ tự câu hỏi như bản Việt.

**Without a Jetson, why call it an edge device?**
I measured on a T4 GPU and use it only to rank configurations. Jetson timing is an estimate from a timing simulation, with the assumptions stated and in a separate table. I do not claim the edge device keeps up; measuring on a real Jetson is the first item of future work. [Slide 18]

**How many pixels does a person need to be seen reliably?**
Counted at what the network actually sees: below 8 pixels it is not usable; on flood images the best range is 11 to 32 pixels, recall 0.319 to 0.379; on controlled downscaling of SeaDronesSee, recall is 0.5 or more from 8 to 45 pixels. The rule for "stable" is point recall of 0.5 or more without a gap; I set it after seeing the SeaDronesSee curve, before computing the flood part, and I record that. [Slide 9, màn 10]

**Why not enlarge the frame when people are too small?**
I tried it: enlarging the frame to 8 pixels when the expected person is smaller, on downscaled SeaDronesSee. It brought no significant improvement at any level, while the number of tiles grows with the square of the enlargement. So the remedy for people who are too small is to fly lower or to tile at the original resolution, not to enlarge.

**Does a 4K camera help?**
Only if the network sees that resolution. With the full image at 1280, 4K, 1080p and 720p give the same person size at the network input; for at least 8 pixels, all can fly only up to 52.8 metres. With tiles at 1:1, 4K reaches 158.4 metres, but more slowly. [Slide 24]

**Is the main model stable across seeds?**
I trained two more seeds. On VisDrone the three seeds barely differ: AP50 on val varies by 0.0027. On SeaDronesSee they spread widely: the final configuration gives 0.5307, 0.4331 and 0.4255, and the seed I use is the best. At IoU 0.3 the three seeds are alike (0.8151, 0.8362, 0.8217), so the difference is how tightly the box fits, not how many people are found; downscaling beats tiling at original resolution significantly in all three seeds.

**Is altitude-based downscaling a new idea?**
No. Messmer and colleagues in 2022, and Ahmed and Pizarro in 2025, did it. The part of this thesis is putting it into an edge pipeline driven by per-frame telemetry, measuring accuracy by person size with confidence intervals, measuring computing cost at the same time, and connecting it with the processing rate and confirmation.

**Are 188 frames enough to conclude anything?**
The 188 frames contain 509 people. With only 9 sources, the bootstrap intervals by source are wide, and one source has 241 people. I record this as a limitation. The main conclusion, that fine-tuning raises recall of small people but not AP50, holds also when the unlabelled frame is left out.

**Why is the fine-tuned model worse than the base model on flood images?**
Only on AP50. Fine-tuning raises recall for people below 16 pixels, but precision falls (0.287 against 0.615), with false alarms concentrated in the 480p video and in crowds. The base model is more cautious and clearly stronger on large people. Ways to fix it: a threshold chosen for flood scenes on a separate flood set, or flood images without people as negative examples. Negative examples were tried once and stopped before the negative arm was trained: continuing to fine-tune alone lowered validation mAP50 from 0.782 to 0.77729, so it needs a full training run.

**There are no small people in flood scenes to learn from: why not paste them in?**
I tried it. People cut from VisDrone and AFO, at 6 to 24 pixels, were pasted onto 138 real flood frames checked to contain nobody, and the main model was fine-tuned further, with the decision rule fixed before training. On test composites AP50 rose from 0.1236 to 0.5926, but they share the pasting method, so the model may have learned the pasting itself. On 156 real flood frames without people, boxes per frame rose from 0.083 to 0.288, significant. It fails its rule and is not used. [Slide 14]

**Did you use public search-and-rescue data?**
Yes, last. I added 1,000 images of real people from HERIDAL and WiSARD, only images with small people, spread over flights, and fine-tuned further, with the rule fixed before training. It is the only data change that passed its rule: on held-out search-and-rescue images AP50 rose from 0.1619 to 0.3618, significant, with no loss of small people on VisDrone and none on SeaDronesSee. False alarms on flood frames without people rose from 0.083 to 0.167, not significantly. I treat it as a candidate: one seed, and no new flood set to test it on flood scenes. [Slide 14]

**Why not fix the crowd frame without labels?**
The set was locked before any model was run. Fixing labels after seeing the results would mean adjusting the data to the model. I keep the numbers of the locked set as the main numbers and also report them without that frame; the conclusion does not change.

**Were the demo frames picked because they look good?**
No. Three rules for choosing frames were written before the lock: the frame with the most small people, a typical frame, and the frame where the model is most wrong. One frame shows the model clearly failing.

**Was brightening the regions where nothing is detected tried?**
Yes, with a negative result. CLAHE at three clip limits and gamma 0.8 and 0.6, chosen on validation sets. The stronger CLAHE is, the more small people are lost: recall below 8 pixels on VisDrone validation falls by 0.028, 0.061 and 0.085. Gamma 0.8 changed nothing significant on the flood set at IoU 0.5. On VisDrone, people in dark regions really are harder (0.573 against 0.693), but no enhancement helped them; on flood images, dark regions are not where people are missed (0.237 against 0.213). A better direction is brightness augmentation during training, or an enhancement module learned together with the detector such as IA-YOLO, which needs retraining. [Slide 15]

**What about slowing the video down, processing more frames and fusing them?**
I ran the main model at 10 frames per second on all 23 SeaDronesSee-MOT sequences and fused the boxes of the 2 previous processed frames by centre distance, using only past frames so it can still run in real time. Chosen on 12 training sequences and checked on 11 validation sequences: AP50 rose by 0.026, not significantly, and at the same precision recall fell by 0.030. The reason is that misses persist: only 0.162 of the misses had been detected in the previous frame. This is preliminary, because these sequences contain almost no people below 16 pixels. Multi-frame information is better used inside the network, which needs retraining. [Slide 15]

**Which other techniques help detect small people?**
I tried twelve techniques beyond the main model, collected in Table 7.5; three help: combining the two models by size, test-time augmentation, and adding real search-and-rescue images in training. The one with the highest flood AP50 is test-time augmentation: a horizontal flip and an extra pass at 1600 pixels. On VisDrone validation, AP50 below 8 pixels rises by 0.040; on the flood set, AP50 rises from 0.148 to 0.177, significantly, more than combining two models but still below the base model. Part of the higher recall comes from extra boxes: at the same precision, flood recall rises by only 0.026, not significantly. And it is slow: 89.47 against 15.86 milliseconds per image on the development machine. Merging the four passes by weighted NMS at 0.55 instead of the default NMS adds more: 0.0159 on VisDrone test-dev and 0.0221 on SeaDronesSee-MOT, significant. So it is not enabled on the drone, but proposed for the ground station. [Slide 13, dự phòng 30]

**Did you try WBF or other ways to merge boxes?**
Yes. I merged the union of both models' boxes with NMS, weighted NMS and WBF, chose on VisDrone and SeaDronesSee validation, and weighted NMS at IoU 0.5 was selected. On SeaDronesSee-MOT it beats the main model by 0.0973, significant, but by trading precision for recall (precision 0.6435 to 0.4954), and it is not significantly better than combining by size; on VisDrone test-dev it is 0.0061 worse than combining by size. WBF was the weakest in crowded scenes, as a 2026 study of sliced inference also found. Not enabled. For merging the four passes of test-time augmentation, also chosen on the two validation sets, weighted NMS at 0.55 beats NMS at 0.7 significantly on both VisDrone test-dev (+0.0159) and SeaDronesSee-MOT (+0.0221), so it is used with augmentation on the station. [Slide 12, slide 13, slide 15]

**Why not choose the model from the altitude, which is cheaper?**
I tried it: one model per frame, chosen from the expected person size, with the 45-pixel threshold taken unchanged from the size combination. On SeaDronesSee-MOT it does not differ from the main model (−0.006). Search flights are usually high enough that the rule almost always picks the main model, and large people on the UAV are already handled by altitude-based downscaling. [Slide 15]

**Why does the pipeline use a threshold of 0.1 but evaluate at 0.25?**
The low threshold reduces misses; the extra false alarms are filtered by multi-frame confirmation, because false alarms rarely repeat at the same ground position over several frames. The threshold of 0.25 is a common threshold for comparing operating recall between models. I also tried thresholds by box size; they did not help.

**Why bootstrap by video and not by image?**
Frames of the same video share scene and altitude, so the model's errors on them are correlated. Treating them as independent gives falsely narrow intervals. So for SeaDronesSee and the flood set, I resample by video, that is, by source.

**Why not use ByteTrack?**
At 2 frames per second, the boxes of the same person in two consecutive frames hardly overlap, so ByteTrack starts a new track almost every frame. Grouping by ground position confirms 12 of 19 people, ByteTrack 2. But at 10 frames per second ByteTrack is better because it has fewer false alarms, so the choice depends on the processing rate. [Slide 21]

**Why are there so many duplicate alerts?**
The drone's GPS drifts, so one person splits into several clusters on the ground. The station merges nearby alerts into one incident and discards no alert. [Slide 23]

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
