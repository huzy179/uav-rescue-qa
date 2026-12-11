# Lời thuyết trình bảo vệ (tiếng Anh)

Dùng cùng `runs/slides/FloodEye_defence.pptx` (16 slide) và màn trình chiếu demo (`./run.sh trinh-chieu`). Tổng khoảng 20 phút: slide khoảng 14 phút, demo khoảng 6 phút. Bản chính là tiếng Việt `THUYET_TRINH.md` (được chép vào ghi chú người nói của slide); bản này để dự phòng nếu phải nói tiếng Anh. Bản này theo bộ 16 slide cũ (chưa có slide 8 "bốn mô hình", slide 14 "trạm mặt đất", slide dự phòng và mục hỏi đáp): dùng thì dịch thêm từ bản Việt. Chỉ dẫn thao tác trong ngoặc vuông, tiếng Việt; lời nói tiếng Anh, số dùng dấu chấm thập phân như quyển.

Số chép từ quyển (`docs/thesis/`, chương 7, 8) và `docs/DEMO_BAO_VE.md`; không thêm số mới. Ba điều không nói: thiết bị biên "keeps up" hay "real time"; kết quả mô phỏng như đo thật; thời gian Jetson như số đo.

Thiếu giờ: bỏ slide 9 (nói một câu ở slide 8), rồi trong demo bỏ màn 5, rồi màn 1.

## Slide 1

[0:20] Good morning. My name is Mai Tran Huy. My thesis is FloodEye: detecting small people in UAV imagery of flooded areas, on an edge device. I will present three research questions, then show a six-minute live demonstration.

## Slide 2

[1:00] Why is this hard? Three constraints.
First, people are tiny. In the flood test set I built, 88 of 509 people are smaller than 8 pixels, and 205 more are between 8 and 16 pixels.
Second, the computer on the drone is weak. We cannot process every frame of 4K video.
Third, the link to the ground is unreliable. In a flood, the network may drop for tens of seconds.
So FloodEye does the work on board: it detects people, estimates their GPS position, confirms them over several frames, and sends only small alerts to a map at the ground station. Every design choice in the thesis comes from these three constraints.

## Slide 3

[1:00] The thesis answers three research questions.
Research question 1 is accuracy: how well can we detect small people, and which techniques help.
Research question 2 is speed: which configuration is fast enough on an edge device while keeping the highest recall.
Research question 3 is the system: how many false alarms and misses, how long alerts take, and which confirmation method tolerates GPS error.
One argument connects all three: the drone already knows its altitude, GPS position and heading. That flight data helps choose the image scale, reduce computation, and confirm people.

## Slide 4

[1:00] The system has two sides.
On the drone [chỉ hàng trên, trái sang phải]: frames are sampled, the detector finds people, each box is converted to a GPS position using telemetry, sightings are confirmed over several frames, and every alert is written to disk before it is sent.
At the ground station [chỉ hàng dưới]: alerts are received, alerts of the same person are merged into one incident, incidents are ranked, and the operator sees them on a dispatch map.
The drone never sends video, only small messages, because the link in the middle is unreliable.

## Slide 5

[1:00] The first key idea: flight altitude tells us how much to shrink the frame.
From the altitude and the camera, we know how big a person should appear. We shrink the frame until people are about 10 pixels, the size the model handles well, and we never enlarge it.
For a 4K frame at about 40 metres, this reduces the work from 32 tiles to 6.
This idea has prior work. My contribution is putting it inside an edge pipeline and measuring accuracy by person size and computing cost together.

## Slide 6

[1:00] The second key idea: confirm people on the ground, not in the image.
An image tracker such as ByteTrack needs the boxes of the same person to overlap between frames. But when the drone processes only 2 frames per second, they do not: the median overlap, measured as IoU, is 0.46, 0.53 and 0.05 on three real sequences, against more than 0.8 at 30 frames per second.
So instead I group sightings by their GPS position, within 3 metres. Three sightings within 5 seconds become one alert. This needs no overlap in the image.

## Slide 7

[1:00] To evaluate on real floods, I built a test set: 188 frames from 9 sources of online flood video, with 509 labelled people.
It was locked with a SHA-256 hash before any model was run, and no parameter was tuned on it. Results are reported with 95 percent confidence intervals, by bootstrap over the 9 sources.
Two weaknesses: it was labelled by one person, and 9 sources make the intervals wide. The frames are copyrighted, so they are not in the thesis; you will see them only in the demo.

## Slide 8

[1:15] Here is the main result on the flood test set, and it is not what I predicted.
Fine-tuning finds more small people: recall below 8 pixels goes from 0.057 for the base model to 0.182 for the main model.
But it also produces more false alarms. So AP50 does not rise: the base model stays first, 0.269 against 0.148. One frame has a visible crowd without labels; excluding it, it is still 0.286 against 0.233.
And fine-tuned models lose large people: above 32 pixels, recall drops from 0.588 to 0.287.
The lesson: choosing a model on urban images is not enough for floods.

## Slide 9

[1:00] What helps small people? Mainly training data.
Urban drone images help small people the most. Adding disaster images with pasted large people actually costs small people.
Architecture changes, a P2 head or tiling, help very little on medium-resolution images.
Altitude-based downscaling compensates the fine-tuned model's weakness with large people, on 4K images with real altitude.
And there is a floor: below about 6 to 8 pixels, no model here is reliable. The remedy is to fly lower, which needs a higher processing rate.

## Slide 10

[1:15] Research question 2: speed.
I had no Jetson, so speed was measured on a Kaggle T4 GPU and is only compared relatively.
TensorRT FP16 is 1.833 to 3.028 times faster than PyTorch, with almost no loss in accuracy. INT8 adds little speed and, at the same threshold, halves the recall of the smallest people.
The selected configuration, FP16 with altitude-based downscaling, runs at 11.58 frames per second at p95 with operating recall 0.580, the highest recall on the Pareto front.
For Jetson devices I only have an estimate from a timing simulation: about 4 frames per second at 30 to 50 metres, below the 8 frames per second needed when flying low. So I do not claim the edge device keeps up.

## Slide 11

[1:15] Research question 3: confirmation, on a real sequence with telemetry.
At 2 frames per second, grouping on the ground alerts 12 of 19 people; ByteTrack alerts only 2.
But I want to be clear about the trade-off. At 10 frames per second, ByteTrack catches up, 12 against 13 of 26 people, and it produces only 2 false alerts out of 39, against 44 out of 78 for ground grouping.
So the advantage of ground grouping is specific to low processing rates. Its price is duplicate and false alerts, which the ground station reduces by merging alerts into incidents.

## Slide 12

[1:00] What happens when the link drops?
Every alert is stored on disk first, then resent with a waiting time that doubles after each failure. I added link probing: when alerts are waiting and nothing has been sent for 2 seconds, the drone tries the oldest waiting packet; if it goes through, it sends everything at once.
In simulation, with probing, no alert is lost in any scenario of packet loss and outage. And the worst delay falls a lot, for example from 41.167 to 8.333 seconds at 50 percent packet loss.
The remaining delay is simply the length of the outage. You will see this live in the demo.

## Slide 13

[0:45] I checked the 23 requirements from Chapter 3 against evidence.
17 are met. 3 operator functions are implemented but were not tried with rescue workers. 2 are partly met: portability to a Jetson, and accuracy on the smallest people. And 1, throughput on the edge device, cannot be verified without a Jetson.

## Slide 14

[1:00] To summarise the contributions: a locked flood test set with evaluation by person size; altitude-based downscaling inside an edge pipeline, with accuracy and cost measured together; and a measurement of ground-plane confirmation against image tracking at low processing rates. Plus a complete system from video to map, with simulators.
The limitations are real: a small flood set labelled by one person, no real flight and no Jetson, and most of research question 3 comes from simulation.
Next steps: measure on a real Jetson, extend the flood set with telemetry, and reduce false alarms on flood images.
Now let me show you the system.

## Slide 15

[Chuyển sang màn trình chiếu `http://127.0.0.1:8600`, phím F toàn màn hình. Mạch: màn 0, 1, 9, 6, 5, 7, 8; phím → sang màn tiếp, phím cách là hành động chính. Thao tác chi tiết ở `docs/DEMO_BAO_VE.md`.]

[Màn 0, khoảng 0:35. Im vài giây, rồi phím cách.] This is a person. Only 7.9 by 14.1 pixels in a drone image. This person has the median label size in the frame, not a hand-picked one. [Phím cách: máy quay lùi ra.]

[Màn 1, khoảng 1:00. Phím cách, mời một thầy cô bấm 20 giây.] Could you click on every person you can find? [Hết giờ, bấm Mô hình gốc, rồi Đã tinh chỉnh.] There are 69 labelled people. The base model finds 11. The fine-tuned model finds 27, but 42 of its boxes match no label. Labels were made by one person, and some clearly visible people have none.

[Màn 9, khoảng 1:00. Phím cách: video chạy, tự dừng ở khung 300.] This is a real flood video, 21 seconds, uncut, with no telemetry. How many people do you see? [Phím cách: lớp mô hình hiện.] There are 21; the model sees 5. [Phím cách: chạy tiếp, dừng ở khung 600.] Here there are 67 people; the model sees 19 and misses 48. 48 of these 67 people are below 16 pixels. [Phím cách: màn kết.] Over the labelled frames of this video: 48 of 241 people found, 19 false alarms, at the operating threshold. This is not AP50.

[Màn 6, khoảng 1:15. Khi bản đồ có vài điểm, phím cách cắt sóng; chờ vài cảnh báo kẹt; phím cách nối lại.] I cut the link now. Alerts queue on the drone. [Nối lại.] The yellow points are resent alerts. No alert is lost. Note that 37 alerts are not 37 people: 12 people, 13 false alerts, 12 duplicates. The link here is a simulated switch, but the queue is the real code from the drone.

[Màn 5, khoảng 0:50. Mời một thầy cô khác chọn ảnh cần cử thuyền, 20 giây.] You are the rescue commander. Which of these alerts would you send a boat to? These are the first 12 alerts in time, not selected: 7 people, 1 repeated alert, 4 false alerts. That is why every alert carries a small crop. I did not measure how well operators judge them.

[Màn 7, khoảng 0:30. Đọc từng dòng.] Before you ask, these are the limits of this work. [Đọc các dòng trên màn.]

[Màn 8, khoảng 0:30. Để chạy 12 giây, im lặng ở câu cuối.] The base model missed the person we started with; after fine-tuning, the model finds them. But 42 people in this image are still not found. That is the next piece of work.

[Quay về PowerPoint, sang slide 16.]

## Slide 16

[0:20] Thank you. In one sentence per question: training data matter most, and fine-tuning helps small people but adds false alarms on floods; FP16 with altitude-based downscaling is the best configuration, with Jetson speed only estimated; and at low frame rates, grouping on the ground confirms more people, while the outbox with probing loses no alert. I am happy to take your questions.
[Để slide này trong lúc hỏi đáp; câu hỏi dễ gặp ở `docs/DEMO_BAO_VE.md`.]
