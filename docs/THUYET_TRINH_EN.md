# Lời thuyết trình bảo vệ (tiếng Anh)

Dùng cùng `runs/slides/FloodEye_defence.pptx` (21 slide chính và 13 slide dự phòng sau slide cảm ơn) và màn trình chiếu demo (`./run.sh trinh-chieu`). Tổng khoảng 21 phút: slide khoảng 15 phút, demo khoảng 6 phút. Bản chính là tiếng Việt `THUYET_TRINH.md` (được chép vào ghi chú người nói của slide); bản này cùng nội dung, cùng số mục `## Slide N`, để dự phòng nếu phải nói tiếng Anh. Sửa bản Việt thì sửa bản này theo. Chỉ dẫn thao tác trong ngoặc vuông, tiếng Việt; lời nói tiếng Anh, số dùng dấu chấm thập phân như quyển và slide.

Số chép từ quyển (`docs/thesis/`, chương 7, 8, phụ lục D) và `docs/DEMO_BAO_VE.md`; không thêm số mới. Thuật ngữ theo cột tiếng Anh của `THUAT_NGU.md`. Ba điều không nói: thiết bị biên "keeps up" hay "real time"; kết quả mô phỏng như đo thật; thời gian Jetson như số đo.

Thiếu giờ: bỏ slide 13 (nói một câu: "Of twelve techniques tried, three help: combining the models and test-time augmentation on the ground station, and real search-and-rescue images in training"), rồi slide 10 (nói một câu ở slide 9), rồi trong demo bỏ màn 5, rồi màn 1. Slide 22–34 là dự phòng: không chiếu, chỉ mở khi được hỏi (trong PowerPoint gõ số slide rồi Enter để nhảy tới).

## Slide 1

[0:20] Good morning, members of the committee. My name is Mai Tran Huy. My thesis is FloodEye: detecting small people in UAV imagery of flooded areas, on an edge device. I will present three research questions, then show a live demonstration of about six minutes.

## Slide 2

[1:00] Why is this hard? Three constraints.
First, people are tiny. In the flood test set I labelled, 88 of 509 people are smaller than 8 pixels, and 205 more are between 8 and 16 pixels.
Second, the computer on the drone is weak. We cannot process every frame of 4K video.
Third, the link to the ground is unreliable. In a flood, the network may drop for tens of seconds.
So FloodEye does the work on board: it detects people, estimates their GPS position, confirms them over several frames, and sends only small alerts to a map at the ground station. Every design choice in the thesis comes from these three constraints.

## Slide 3

[1:00] The thesis answers three research questions.
Question 1 is accuracy: how well can we detect small people, and how much does each technique help.
Question 2 is speed: which configuration is fast enough on an edge device while keeping the highest recall.
Question 3 is the system: how many false alarms and misses, how long alerts take to reach the ground station, and which confirmation method tolerates GPS error.
One argument connects all three: the drone already knows its altitude, GPS position and heading. That flight data helps choose the image scale, reduce computation, and confirm people.

## Slide 4

[0:50] The system has two sides.
On the drone [chỉ hàng trên, trái sang phải]: frames are sampled, the detector finds people, each box is converted to a GPS position using telemetry, sightings are confirmed over several frames, and every alert is written to disk before it is sent.
At the ground station [chỉ hàng dưới]: alerts are received, alerts of the same person are merged into one incident, incidents are ranked, and the operator sees them on a map.
The drone never sends video, only small messages, because the link in the middle is unreliable.

## Slide 5

[0:50] The first key idea: flight altitude tells us how much to shrink the frame.
From the altitude and the camera, we know how many pixels a person should cover. We shrink the frame until people are about 10 pixels, a size the model handles well, and we never enlarge it.
For a 4K frame at about 40 metres, this reduces the work from 32 tiles to 6.
This idea has prior work. My contribution is putting it inside an edge pipeline and measuring accuracy by person size and computing cost together.

## Slide 6

[0:50] The second key idea: confirm people on the ground, not in the image.
An image tracker such as ByteTrack needs the boxes of the same person to overlap between frames. But when the drone processes only 2 frames per second, they hardly overlap: the median IoU is 0.46, 0.53 and 0.05 on three real sequences, against more than 0.8 at 30 frames per second.
So instead I group sightings by their GPS position, within 3 metres. Three sightings within 5 seconds become one alert. This needs no overlap in the image.

## Slide 7

[0:50] To evaluate on real floods, I built a test set: 188 frames from 9 sources of online flood video, with 509 labelled people.
It was locked with a SHA-256 hash before any model was run, and no parameter was chosen on it. Results are reported with 95 percent confidence intervals, by bootstrap over the 9 sources.
Two weaknesses: it was labelled by one person, and 9 sources make the intervals wide. The flood images are copyrighted, so they are not printed in the thesis; you will see them only in the demonstration.

## Slide 8

[0:50] I trained on public data, because there is no flood set large enough to train on. VisDrone is urban drone imagery with very many small people. AFO shows swimmers, boards and boats seen from drones. C2A is disaster scenes with pasted people, used for one variant only. The main model is YOLO26s fine-tuned on VisDrone plus AFO, with a 1280-pixel input.
The table on the right is AP50 of four models on three kinds of data. The ranking flips: on VisDrone, all fine-tuned models are above 0.5 and the base model is at 0.269; but on SeaDronesSee and on the flood set, the base model is first.
So an urban set, even one with many small people, does not predict which model is best for flood scenes.

## Slide 9

[1:15] Here is the main result on the flood test set, and it is not what I predicted.
Fine-tuning finds more small people: recall below 8 pixels goes from 0.057 for the base model to 0.182 for the main model.
But it also produces more false alarms, so AP50 does not rise: the base model stays first, 0.269 against 0.148. One frame has a clearly visible crowd without labels; excluding it, it is still 0.286 against 0.233.
And the fine-tuned model loses large people: above 32 pixels, recall drops from 0.588 to 0.287.
The lesson: choosing a model on urban images is not enough for floods.

## Slide 10

[0:40] So what helps small people? Mainly training data.
Urban drone images help small people the most. Adding disaster images with pasted large people actually costs small people.
Architecture changes, a P2 head or tiling, help very little on medium-resolution images.
Altitude-based downscaling compensates the fine-tuned model's weakness with large people, on 4K images with real altitude.
And how many pixels a person needs before the model sees them: that is the next slide.

## Slide 11

[1:10] The practical question is: how many pixels does a person need to be seen reliably, and at which resolution. I answer it on the locked flood test set itself, by re-reading the saved predictions only: no model re-run, no parameter chosen on this set.
The key point: what counts is the pixels the network actually sees, not the pixels in the frame. With the full image at 1280, 1080p videos are shrunk to two thirds, and the 480p video is enlarged 1.5 times. [Chỉ bảng.] For the same 8 to 16 pixels in the frame, the 480p video reaches 0.390 and the 1080p videos only 0.150. Counted at the network input, the two are almost equal, 0.250 and 0.272.
[Chỉ hình.] At the network input: below 8 pixels it is not usable, only 0.101 at 6 to 8 pixels. The best range is 11 to 32 pixels, with recall from 0.319 to 0.379. On controlled downscaling of SeaDronesSee, the stable range is 8 to 45 pixels, with recall of 0.5 or more. The flood curve has the same shape but lies about a quarter lower: at the same pixel count, flood scenes are harder.
Why people are missed: most missed people are below 16 pixels. Within the same size, glare, blur or floating debris do not lower recall. There is only one 480p video, so the resolution comparison is a hint, not a controlled experiment.

## Slide 12

[0:50] From that threshold I derived a flight rule, using the camera formula of the pipeline, for a person 0.5 metres wide.
For a person to reach at least 8 pixels at the network input with the full image at 1280, a 4K, 1080p or 720p camera can all fly only up to 52.8 metres. A better camera is wasted. With tiles at the original resolution, a 4K camera can fly up to 158.4 metres.
But tiling costs more computation, and question 2 will show that speed is the limit. That is why the pipeline downscales by altitude: keep people in the range the network sees well, and spend no tiles on people already large enough. This rule has not yet been checked on a real flight.

## Slide 13

[0:50] Before moving to speed, here is everything I tried beyond the main model to find more small people: twelve techniques, collected in Table 7.15. Each had its decision rule written before running and its parameters chosen on validation data; the locked flood set was run once, and only for three of them.
Three help, on the left. Combining the two models at 45 pixels raises flood AP50 from 0.1482 to 0.1681, significantly. Test-time augmentation, a flip and an extra pass at 1600 pixels, raises it from 0.148 to 0.177; merging the four passes by weighted NMS adds another 0.0159 on VisDrone test-dev. Both are slow, so they suit the ground station only. And adding 1,000 real search-and-rescue images to training raises AP50 on held-out search-and-rescue images from 0.1619 to 0.3618 without a significant rise in flood false alarms; it is a candidate because it has one seed.
The eight on the right do not help: the P2 head, brightening, choosing the model by altitude, fusing frames, the union of both models' boxes, a second look at alert crops, and two ways of generating small people. Pasting people onto flood frames even raised false alarms from 0.083 to 0.288.
The lesson is again the data: real people help, generated ones do not; and no technique brings the main model up to the base model's AP50 on flood images.

## Slide 14

[1:00] Research question 2: speed.
I had no Jetson, so speed was measured on a Kaggle T4 GPU and is only compared relatively.
TensorRT FP16 is 1.833 to 3.028 times faster than PyTorch, with almost no loss in accuracy. INT8 adds little speed and, at the same threshold, loses half the recall of the smallest people.
The selected configuration, FP16 with altitude-based downscaling, runs at 11.58 frames per second at p95 with operating recall 0.580, the highest recall on the Pareto front.
For Jetson devices I only have an estimate from a timing simulation: about 4 frames per second at 30 to 50 metres, below the 8 frames per second needed when flying low. So I do not claim that the edge device keeps up.

## Slide 15

[1:00] Research question 3: confirmation, on a real sequence with telemetry.
At 2 frames per second, grouping on ground coordinates alerts 12 of 19 people; ByteTrack alerts only 2.
But I want to be clear about the trade-off. At 10 frames per second, ByteTrack catches up, 12 against 13 of 26 people, and it has only 2 false alerts out of 39, against 44 out of 78 for ground grouping.
So the advantage of ground grouping exists only at low processing rates. Its price is duplicate and false alerts, which the ground station reduces by merging alerts into incidents. I also tried letting the station re-run the base model on each alert's crop: it removes 51 of 60 false alerts, but the number of people alerted falls from 33 to 23, so it is not enabled.

## Slide 16

[0:45] What happens when the link drops?
Every alert is written to an outbox on disk first, then resent with a waiting time that doubles after each failure. I added link probing: when alerts are waiting and nothing has been sent for 2 seconds, the drone tries the oldest packet; if it goes through, the whole queue is sent at once.
In simulation, with probing, no alert is lost in any scenario of packet loss and outage. The worst delay also falls sharply, for example from 41.167 to 8.333 seconds when half of the packets are lost.
The remaining delay is the length of the outage itself. You will see this live in the demonstration.

## Slide 17

[0:40] At the ground station, alerts of the same person are merged into incidents: a new alert within 5 metres and 300 seconds joins the nearest incident. No alert is discarded, so a wrong merge only makes the map less tidy; it never loses a person.
Each incident has a priority that is a sum of explained parts [chỉ cột bên phải]: the operator looks at the crop and tags it, plus 3 for in water and 0.5 for on a roof; plus the highest confidence; plus 0.5 for each extra drone that saw it; plus 0.5 for each other open incident within 30 metres, up to 4; and waiting longer adds up to 2 points, reached after 600 seconds.
The weights are fixed, not learned, because there is no real rescue data to learn from; in return, the operator can see why one incident ranks above another. Around each incident is a 95 percent search area; the rescue team receives distance, bearing, suggested order and a GPX file for a handheld GPS.

## Slide 18

[0:30] I checked the 23 requirements from Chapter 3 against evidence.
17 are met. 3 operator functions are implemented but were not tried with rescue workers. 2 are partly met: running on a Jetson, and accuracy on the smallest people. And 1, throughput on the edge device, cannot be verified without a Jetson.

## Slide 19

[0:50] To summarise the contributions: a locked flood test set with evaluation by person size; altitude-based downscaling inside an edge pipeline, with accuracy and computing cost measured together; and a measurement of ground-plane confirmation against image tracking at low processing rates. Alongside them, a complete system from video to map, with simulators.
The limitations are real: a small flood set labelled by one person, no real flight and no Jetson, and most of research question 3 comes from simulation.
Next steps: measure on a real Jetson, extend the flood set with telemetry, reduce false alarms on flood images, train with search-and-rescue images on three seeds and test on a new flood set, and let the ground station take a second look at alerted frames with test-time augmentation.
Now let me show you the system.

## Slide 20

[Chuyển sang màn trình chiếu `http://127.0.0.1:8600`, phím F toàn màn hình. Mạch: màn 0, 1, 9, 10, 6, 5, 8 (màn 7 Giới hạn mở bằng phím 7 nếu còn giờ, vì slide 19 đã nói giới hạn); phím → sang màn tiếp, phím cách là hành động chính. Thao tác chi tiết ở `docs/DEMO_BAO_VE.md`. Chữ trên màn demo là tiếng Việt: đọc to phần cần thiết bằng tiếng Anh.]

[Màn 0, khoảng 0:35. Im vài giây, rồi phím cách.] This is a person. Only 7.9 by 14.1 pixels in a drone image. This person has the median label area in the frame; I did not pick them by hand. [Phím cách: máy quay lùi ra.]

[Màn 1, khoảng 1:00. Phím cách, mời một thầy cô bấm 20 giây.] Could you click on every person you can find? [Hết giờ, bấm Mô hình gốc, rồi Đã tinh chỉnh.] This frame has 69 labelled people. The base model finds 11. The fine-tuned model finds 27, but 42 of its boxes match no label. The labels were made by one person, and some clearly visible people have none.

[Màn 9, khoảng 1:00. Phím cách: video chạy, tự dừng ở khung 300.] This is a real flood video, 21 seconds, uncut, with no telemetry. How many people do you see? [Phím cách: lớp mô hình hiện.] There are 21; the model sees 5. [Phím cách: chạy tiếp, dừng ở khung 600.] This frame has 67 people; the model sees 19 and misses 48. Of these 67 people, 48 are below 16 pixels. [Phím cách: màn kết.] Over the labelled frames of this video: 48 of 241 people found, 19 false alarms, at the operating threshold. This is not AP50.

[Màn 10 Thước pixel, khoảng 0:50. Phím cách: người thu nhỏ dần, mỗi mức gần 2 giây; phím cách lần nữa để dừng.] This is the same person in a SeaDronesSee image, chosen by label, not by result. I shrink the whole frame, as if the drone were climbing; the corner shows how many times the frame has been shrunk. The models really run at each level. [Ở 16 px.] The base model loses this person from 16 pixels; the main model still sees them. [Tới 4 px.] At 4 pixels this person is still found, but that is only one person. The curve on the right is measured over many people: at 4 to 6 pixels, only about a quarter are found on SeaDronesSee, and far fewer on flood images. That is why I say below 8 pixels is not usable.

[Màn 6, khoảng 1:15. Khi bản đồ có vài điểm, phím cách cắt sóng; chờ vài cảnh báo kẹt; phím cách nối lại.] Now I cut the link. Alerts pile up in the queue on the drone. [Nối lại.] The yellow points are alerts sent late. No alert is lost. Note that 37 alerts are not 37 people: 12 people, 13 false alerts, 12 duplicates. The link here is a simulated switch, but the queue is the real code that runs on the drone.

[Màn 5, khoảng 0:50. Mời một thầy cô khác chọn ảnh cần cử thuyền, 20 giây.] Now you are the rescue commander. Which alert would you send a boat to? These are the first 12 alerts in time, not selected: 7 people, 1 duplicate alert, 4 false alerts. That is why every alert carries a small crop. The thesis does not measure how well operators classify them.

[Màn 7, ngoài mạch, chỉ khi còn giờ: phím 7. Đọc từng dòng.] Before you ask, these are the limits of this work. [Đọc các dòng trên màn, bằng tiếng Anh.]

[Màn 8, khoảng 0:30. Để chạy 12 giây, im lặng ở câu cuối.] The base model missed the person we saw at the start; after fine-tuning, the model finds them. But 42 people in this image are still not found. That is the next piece of work.

[Quay về PowerPoint, sang slide 21.]

## Slide 21

[0:20] Thank you. One sentence per question: training data matter most, and fine-tuning helps small people but adds false alarms on flood scenes; FP16 with altitude-based downscaling is the best configuration, while Jetson speed is only an estimate; and at low processing rates, confirmation on ground coordinates finds more people, while the outbox with link probing loses no alert. I would be glad to take your questions.
[Để slide này trong lúc hỏi đáp; câu hỏi dễ gặp ở `docs/DEMO_BAO_VE.md`.]

## Slide 22

[Dự phòng. Mở khi được hỏi số cụ thể trên tập lũ.] Read the rows of the base model and the main model. Stress: the intervals are wide because there are only 9 sources; fine-tuning raises recall for people below 16 pixels, while on AP50 the base model is first however it is counted.

## Slide 23

[Dự phòng. Mở khi được hỏi video nào bắt được người.] The main model finds the most in the Hue video, 0.471; tiling raises it to 0.588. The lowest is Washington, 0.094: the video with the largest people, and here the base model finds clearly more, 0.321. The 480p Thai Nguyen video has the smallest people and the most false alarms, mostly from the crowd frame without labels. One video has 241 of the 509 people, and four videos have 5 people or fewer, so per-video numbers are only illustrations.

## Slide 24

[Dự phòng. Mở khi được hỏi vì sao chọn FP16 mà không chọn INT8.] INT8 is fastest on the full image but has lower operating recall. The selected configuration is FP16 downscaled to 10 pixels: 11.58 frames per second at p95, operating recall 0.580, AP50 0.534, the highest on the Pareto front. Tiling at the original resolution is both slower and worse.

## Slide 25

[Dự phòng. Mở khi được hỏi thiết bị yếu có dùng được không.] This is simulation; the Jetson profiles are estimates, not measurements. At 30 metres, Orin NX and Orin Nano Super process only 240 frames in 60 seconds, with a miss rate of 0.067. At 100 metres, Nano Super processes 160 frames and still misses no one. So weak devices fall short exactly when flying low; the slowest stage is shrinking the 4K frame on the CPU.

## Slide 26

[Dự phòng. Mở khi được hỏi chi tiết mất mạng.] Without probing, the scenario with half of the packets lost plus an outage from second 20 to 35 loses on average a share of 0.033 of the alerts; with probing it is 0 in every row. The median latency sometimes rises slightly with probing, but the maximum latency always falls.

## Slide 27

[Dự phòng. Mở khi được hỏi cảnh báo thật trông thế nào.] These are the first 12 alerts in time on sequence v21, not selected: 7 first sightings of a person, 1 duplicate alert and 4 false alerts, and all 4 false alerts are boxes on boats.

## Slide 28

[Dự phòng. Mở khi được hỏi nên bay cao bao nhiêu.] In simulation, the main model misses no one from 80 metres up; flying low is the weak point, because people leave the frame faster and are seen fewer times. The base model misses many people at every altitude, worst when flying high (0.967 at 160 metres), because people are too small for it.

## Slide 29

[Dự phòng. Mở khi được hỏi mất ack thì sao.] Each alert is two packets with the same identifier: the position packet goes first, and the crop is sent only after the position is acknowledged. During an outage the packets wait in the queue on disk. If an acknowledgement is lost, the drone resends; the station sees an identifier it already has and ignores it, so each alert is recorded exactly once.

## Slide 30

[Dự phòng. Mở khi được hỏi triển khai.] On the drone runs a Python pipeline with YOLO26 and an SQLite queue; on the ground, an ordinary computer runs the station with FastAPI and SQLite, and the Leaflet map is bundled so it works without internet. The two sides share only the message schema; the station needs no GPU and does not install PyTorch.

## Slide 31

[Dự phòng. Mở khi được hỏi vị trí tính thế nào.] From the pixel coordinates, the altitude, the camera's field of view and the heading, I project onto the water surface, assumed flat. GPS, altitude and heading errors are propagated into a position error; the 95 percent search area has a radius of 2.448 times the 1σ error. Assumptions: the camera looks straight down, the water is flat, and the lens has no distortion.

## Slide 32

[Dự phòng. Mở khi được hỏi có kết hợp hai mô hình không, hay có thử WBF không.] The main model is strong on small people and the base model on large people, so I tried three ways to use both.
First, combining by size: boxes below 45 pixels at the network input come from the main model, boxes from 45 pixels from the base model. On the flood set AP50 rises from 0.1482 to 0.1681, significant, but stays below the base model, and it needs two models per frame, so it suits only the ground station.
Second, the cheap version: one model per frame, chosen from the person size expected at the flight altitude. On SeaDronesSee-MOT it does not differ from the main model, because only 0.150 of the frames are flown low enough to choose the base model.
Third, merging all boxes of both models with weighted NMS, compared with WBF. Recall rises strongly but precision falls, and it is not significantly better than combining by size. WBF was the weakest on crowded VisDrone, because it lowers the score of people seen by only one model, and small people are usually seen only by the main model.

## Slide 33

[Dự phòng. Mở khi được hỏi có huấn luyện thêm cho người nhỏ không, có dán người vào ảnh lũ không, hay có dùng dữ liệu tìm kiếm cứu nạn công khai không.] I tried three ways to add small people to the training data. Each fine-tunes the main model further for 10 epochs against the same control branch, with the decision rule written before training and without the locked flood set.
First, smaller swimmers, following Scale Match and SNIP: tiling downscaled AFO images so that swimmers enter the network at 5.2 to 14.7 pixels. The model learned them on the composites, AP50 below 8 pixels from 0.0489 to 0.3636, but this did not carry over to real people: SeaDronesSee changed by −0.0165 against the control branch, not significant. Not used.
Second, pasting people cut from VisDrone and AFO, 6 to 24 pixels, onto 138 real flood frames without people. On test composites AP50 rose from 0.1236 to 0.5926, but that may only reflect the pasting. On 156 real flood frames without people, false alarms rose from 0.083 to 0.288 boxes per frame, significant, and VisDrone below 8 pixels fell by 0.0142 against the main model, significant. Not used.
Third, real people: 1,000 public search-and-rescue images, 500 from HERIDAL and 500 from WiSARD, keeping only images with small people. On held-out flights AP50 rose from 0.1619 to 0.3618, significant, and every other condition passed: false alarms on flood frames without people went from 0.083 to 0.167, not significant; SeaDronesSee and VisDrone below 8 pixels were not worse. It is a candidate, not a replacement: one seed, a gain measured mostly on images like those added, and no new flood set to test it on.
The lesson: generated people teach the model the traces of how they were made; real people do not.

## Slide 34

[Dự phòng. Mở khi được hỏi chi tiết về tăng sáng, gộp nhiều khung hay tăng cường lúc suy luận.] These are three of the techniques in detail. Each variant was chosen on VisDrone and SeaDronesSee validation, then run once on the flood test set.
First, brightening the whole frame, following the suggestion to brighten regions where nothing is detected. The stronger CLAHE is, the more it hurts: recall below 8 pixels on VisDrone validation drops by up to 0.085. Gamma 0.8 changed nothing significant on the flood set. And on flood images, people in dark regions are not missed more often: 0.237 against 0.213. So it is not used.
Second, fusing the detections of the previous few frames, running at 10 frames per second on SeaDronesSee-MOT. It does not help, because misses persist: only 0.162 of the misses had been detected in the previous processed frame. This is preliminary, and these sequences contain almost no people below 16 pixels.
Third, test-time augmentation: a horizontal flip and an extra pass at 1600 pixels, then merging the boxes. This does help: AP50 of the main model on the flood set rises from 0.148 to 0.177, significantly. But each frame needs four inferences, 89.47 against 15.86 milliseconds on the development machine, and at the same precision flood recall rises by only 0.026, not significantly. Merging the four passes by weighted NMS at 0.55 instead of the default NMS raises AP50 further: by 0.0159 on VisDrone test-dev and 0.0221 on SeaDronesSee-MOT, significant; the flood set was not run again. No configuration on the drone reaches 8 frames per second even now, so I propose it for the ground station, as a second look at frames that raised an alert; that part is not implemented.

## Hỏi đáp dự kiến

Trả lời ngắn trước, rồi mở slide dự phòng nếu cần. Bảng câu hỏi gốc và nguồn ở `docs/DEMO_BAO_VE.md` (mục "Câu hỏi dễ gặp"); thứ tự câu hỏi như bản Việt.

**Without a Jetson, why call it an edge device?**
I measured on a T4 GPU and use it only to rank configurations. Jetson timing is an estimate from a timing simulation, with the assumptions stated and in a separate table. I do not claim the edge device keeps up; measuring on a real Jetson is the first item of future work. [Slide 25]

**How many pixels does a person need to be seen reliably?**
Counted at what the network actually sees: below 8 pixels it is not usable; on flood images the best range is 11 to 32 pixels, recall 0.319 to 0.379; on controlled downscaling of SeaDronesSee, recall is 0.5 or more from 8 to 45 pixels. The rule for "stable" is point recall of 0.5 or more without a gap; I set it after seeing the SeaDronesSee curve, before computing the flood part, and I record that. [Slide 11, màn 10]

**Why not enlarge the frame when people are too small?**
I tried it: enlarging the frame to 8 pixels when the expected person is smaller, on downscaled SeaDronesSee. It brought no significant improvement at any level, while the number of tiles grows with the square of the enlargement. So the remedy for people who are too small is to fly lower or to tile at the original resolution, not to enlarge.

**Does a 4K camera help?**
Only if the network sees that resolution. With the full image at 1280, 4K, 1080p and 720p give the same person size at the network input; for at least 8 pixels, all can fly only up to 52.8 metres. With tiles at 1:1, 4K reaches 158.4 metres, but more slowly. [Slide 12]

**Is altitude-based downscaling a new idea?**
No. Messmer and colleagues in 2022, and Ahmed and Pizarro in 2025, did it. The part of this thesis is putting it into an edge pipeline driven by per-frame telemetry, measuring accuracy by person size with confidence intervals, measuring computing cost at the same time, and connecting it with the processing rate and confirmation.

**Are 188 frames enough to conclude anything?**
The 188 frames contain 509 people. With only 9 sources, the bootstrap intervals by source are wide, and one source has 241 people. I record this as a limitation. The main conclusion, that fine-tuning raises recall of small people but not AP50, holds also when the unlabelled frame is left out.

**Why is the fine-tuned model worse than the base model on flood images?**
Only on AP50. Fine-tuning raises recall for people below 16 pixels, but precision falls (0.287 against 0.615), with false alarms concentrated in the 480p video and in crowds. The base model is more cautious and clearly stronger on large people. Ways to fix it: a threshold chosen for flood scenes on a separate flood set, or flood images without people as negative examples. Negative examples were tried once and stopped before the negative arm was trained: continuing to fine-tune alone lowered validation mAP50 from 0.782 to 0.77729, so it needs a full training run.

**There are no small people in flood scenes to learn from: why not paste them in?**
I tried it. People cut from VisDrone and AFO, at 6 to 24 pixels, were pasted onto 138 real flood frames checked to contain nobody, and the main model was fine-tuned further, with the decision rule fixed before training. On test composites AP50 rose from 0.1236 to 0.5926, but they share the pasting method, so the model may have learned the pasting itself. On 156 real flood frames without people, boxes per frame rose from 0.083 to 0.288, significant. It fails its rule and is not used. [Slide 33]

**Did you use public search-and-rescue data?**
Yes, last. I added 1,000 images of real people from HERIDAL and WiSARD, only images with small people, spread over flights, and fine-tuned further, with the rule fixed before training. It is the only data change that passed its rule: on held-out search-and-rescue images AP50 rose from 0.1619 to 0.3618, significant, with no loss of small people on VisDrone and none on SeaDronesSee. False alarms on flood frames without people rose from 0.083 to 0.167, not significantly. I treat it as a candidate: one seed, and no new flood set to test it on flood scenes. [Slide 33]

**Why not fix the crowd frame without labels?**
The set was locked before any model was run. Fixing labels after seeing the results would mean adjusting the data to the model. I keep the numbers of the locked set as the main numbers and also report them without that frame; the conclusion does not change.

**Were the demo frames picked because they look good?**
No. Three rules for choosing frames were written before the lock: the frame with the most small people, a typical frame, and the frame where the model is most wrong. One frame shows the model clearly failing.

**Was brightening the regions where nothing is detected tried?**
Yes, with a negative result. CLAHE at three clip limits and gamma 0.8 and 0.6, chosen on validation sets. The stronger CLAHE is, the more small people are lost: recall below 8 pixels on VisDrone validation falls by 0.028, 0.061 and 0.085. Gamma 0.8 changed nothing significant on the flood set at IoU 0.5. On VisDrone, people in dark regions really are harder (0.573 against 0.693), but no enhancement helped them; on flood images, dark regions are not where people are missed (0.237 against 0.213). A better direction is brightness augmentation during training, or an enhancement module learned together with the detector such as IA-YOLO, which needs retraining. [Slide 13, chi tiết slide 34]

**What about slowing the video down, processing more frames and fusing them?**
I ran the main model at 10 frames per second on all 23 SeaDronesSee-MOT sequences and fused the boxes of the 2 previous processed frames by centre distance, using only past frames so it can still run in real time. Chosen on 12 training sequences and checked on 11 validation sequences: AP50 rose by 0.026, not significantly, and at the same precision recall fell by 0.030. The reason is that misses persist: only 0.162 of the misses had been detected in the previous frame. This is preliminary, because these sequences contain almost no people below 16 pixels. Multi-frame information is better used inside the network, which needs retraining. [Slide 13, chi tiết slide 34]

**Which other techniques help detect small people?**
I tried twelve techniques beyond the main model, collected in Table 7.15; three help: combining the two models by size, test-time augmentation, and adding real search-and-rescue images in training. The one with the highest flood AP50 is test-time augmentation: a horizontal flip and an extra pass at 1600 pixels. On VisDrone validation, AP50 below 8 pixels rises by 0.040; on the flood set, AP50 rises from 0.148 to 0.177, significantly, more than combining two models but still below the base model. Part of the higher recall comes from extra boxes: at the same precision, flood recall rises by only 0.026, not significantly. And it is slow: 89.47 against 15.86 milliseconds per image on the development machine. Merging the four passes by weighted NMS at 0.55 instead of the default NMS adds more: 0.0159 on VisDrone test-dev and 0.0221 on SeaDronesSee-MOT, significant. So it is not enabled on the drone, but proposed for the ground station. [Slide 13, chi tiết slide 34]

**Did you try WBF or other ways to merge boxes?**
Yes. I merged the union of both models' boxes with NMS, weighted NMS and WBF, chose on VisDrone and SeaDronesSee validation, and weighted NMS at IoU 0.5 was selected. On SeaDronesSee-MOT it beats the main model by 0.0973, significant, but by trading precision for recall (precision 0.6435 to 0.4954), and it is not significantly better than combining by size; on VisDrone test-dev it is 0.0061 worse than combining by size. WBF was the weakest in crowded scenes, as a 2026 study of sliced inference also found. Not enabled. For merging the four passes of test-time augmentation, also chosen on the two validation sets, weighted NMS at 0.55 beats NMS at 0.7 significantly on both VisDrone test-dev (+0.0159) and SeaDronesSee-MOT (+0.0221), so it is used with augmentation on the station. [Slide 32, slide 13]

**Why not choose the model from the altitude, which is cheaper?**
I tried it: one model per frame, chosen from the expected person size, with the 45-pixel threshold taken unchanged from the size combination. On SeaDronesSee-MOT it does not differ from the main model (−0.006). Search flights are usually high enough that the rule almost always picks the main model, and large people on the UAV are already handled by altitude-based downscaling. [Slide 32]

**Why does the pipeline use a threshold of 0.1 but evaluate at 0.25?**
The low threshold reduces misses; the extra false alarms are filtered by multi-frame confirmation, because false alarms rarely repeat at the same ground position over several frames. The threshold of 0.25 is a common threshold for comparing operating recall between models. I also tried thresholds by box size; they did not help.

**Why bootstrap by video and not by image?**
Frames of the same video share scene and altitude, so the model's errors on them are correlated. Treating them as independent gives falsely narrow intervals. So for SeaDronesSee and the flood set, I resample by video, that is, by source.

**Why not use ByteTrack?**
At 2 frames per second, the boxes of the same person in two consecutive frames hardly overlap, so ByteTrack starts a new track almost every frame. Grouping by ground position confirms 12 of 19 people, ByteTrack 2. But at 10 frames per second ByteTrack is better because it has fewer false alarms, so the choice depends on the processing rate. [Slide 15]

**Why are there so many duplicate alerts?**
The drone's GPS drifts, so one person splits into several clusters on the ground. The station merges nearby alerts into one incident and discards no alert. [Slide 17]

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
