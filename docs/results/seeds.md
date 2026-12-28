# Thêm hai seed cho mô hình chính (V18)

**Ba seed (0, 1, 2) của E2c, cùng dữ liệu, cùng lịch huấn luyện.** ROADMAP V18, CAI_TIEN mục 1.5. Seed 0 là mô hình chính đã dùng trong mọi kết quả trước (`E2c.md`); seed 1 và 2 huấn luyện thêm để xem các hiệu số đã báo có nằm trong dao động giữa seed không. Không chạy trên tập lũ đã khoá.

## Huấn luyện

- Cấu hình `configs/experiments/E2c_s1.yaml`, `E2c_s2.yaml`: như `E2c_s0.yaml` (VisDrone train + AFO train, YOLO26s, imgsz 1280, batch 8, `scale` 0,5, 55 epoch truyền từ notebook), chỉ đổi seed.
- Kaggle, Tesla T4, mã ở commit `8874d81` (`dirty: false`); seed 0 chạy ở `5c8a860`, mã huấn luyện giữa hai commit chỉ thêm tuỳ chọn mới, mặc định như cũ.
- Seed 1: 55 epoch trong 10,567 giờ; seed 2: 55 epoch trong 9,647 giờ; batch giữ 8 (log notebook, `runs/kaggle_dl/seeds_*`).
- mAP50 ultralytics lớn nhất trên val gộp VisDrone + AFO (`runs/train/E2c_s*/results.csv`): seed 0 0,78246 (epoch 54), seed 1 0,78103 (epoch 44), seed 2 0,78094 (epoch 44).

## Cách chấm

WSL2, RTX 5060; cùng cấu hình chấm như seed 0, chỉ đổi trọng số (`configs/experiments/E2cs1_*.yaml`, `E2cs2_*.yaml`): conf 0,001, `max_det` 1000, IoU 0,5, vùng bỏ qua với VisDrone. SeaDronesSee là 317 ảnh 4K từ 11 video (`sds_det.md`), chạy toàn ảnh 1280, cắt ô 640 ở độ phân giải gốc, và cấu hình cuối (cắt ô 640 thu nhỏ về 10 px theo độ cao, `scale_by_altitude.md`). Khoảng tin cậy bootstrap 1.000 lần, theo video với SeaDronesSee và VisDrone (`^(\d+)_`), theo ảnh với AFO. Trung bình và độ lệch chuẩn mẫu giữa ba seed do `tools/seed_spread.py` tính (`runs/seeds/spread_iou0.5.csv`). So cặp ở IoU 0,5 và 0,3 (`runs/seeds/compare_*`).

## Kết quả

### AP50 từng seed (IoU 0,5)

| Tập | Nhóm | Seed 0 | Seed 1 | Seed 2 | Trung bình | Độ lệch chuẩn | Khoảng (lớn − nhỏ) |
|---|---|---|---|---|---|---|---|
| VisDrone val | tất cả | 0,7471 | 0,7481 | 0,7498 | 0,7483 | 0,0014 | 0,0027 |
| VisDrone val | dưới 8 px | 0,5456 | 0,5429 | 0,5447 | 0,5444 | 0,0014 | 0,0027 |
| VisDrone test-dev | tất cả | 0,5071 | 0,503 | 0,5046 | 0,5049 | 0,0021 | 0,0041 |
| VisDrone test-dev | dưới 8 px | 0,2413 | 0,2383 | 0,2337 | 0,2378 | 0,0038 | 0,0076 |
| AFO test | tất cả | 0,5676 | 0,5649 | 0,5375 | 0,5567 | 0,0167 | 0,0301 |
| SeaDronesSee, toàn ảnh | tất cả | 0,4678 | 0,382 | 0,3905 | 0,4134 | 0,0473 | 0,0858 |
| SeaDronesSee, cắt ô gốc | tất cả | 0,2345 | 0,2295 | 0,2363 | 0,2334 | 0,0035 | 0,0068 |
| SeaDronesSee, cấu hình cuối | tất cả | 0,5307 | 0,4331 | 0,4255 | 0,4631 | 0,0587 | 0,1052 |

Recall @0,25 nhóm tất cả, trung bình ba seed (độ lệch chuẩn): VisDrone val 0,6686 (0,0034), test-dev 0,4586 (0,0008), AFO test 0,6413 (0,0262), SeaDronesSee toàn ảnh 0,4679 (0,0238), cắt ô gốc 0,3934 (0,0223), cấu hình cuối 0,5573 (0,0209). Precision @0,25 nhóm tất cả, trung bình (độ lệch chuẩn): SeaDronesSee toàn ảnh 0,5846 (0,0506), cắt ô gốc 0,04 (0,0263), cấu hình cuối 0,5978 (0,055).

### Seed mới so với seed 0 (bootstrap cặp, AP50 nhóm tất cả)

| Tập | Seed 1 − seed 0 | KTC 95% | Seed 2 − seed 0 | KTC 95% |
|---|---|---|---|---|
| VisDrone val | +0,0009 | −0,0024 đến +0,0043 | +0,0027 | −0,0025 đến +0,0084 |
| VisDrone test-dev | −0,0042 | −0,0078 đến +0,001 | −0,0026 | −0,0074 đến +0,0057 |
| AFO test | −0,0027 | −0,0164 đến +0,0099 | **−0,0301** | −0,0431 đến −0,0172 |
| SeaDronesSee, toàn ảnh | −0,0858 | −0,1299 đến +0,0735 | −0,0773 | −0,1213 đến +0,0329 |
| SeaDronesSee, cấu hình cuối | **−0,0976** | −0,1904 đến −0,0107 | −0,1052 | −0,2051 đến +0,0175 |

### Thu nhỏ theo độ cao trong từng seed (SeaDronesSee, AP50)

| Seed | Cắt ô gốc → cấu hình cuối | KTC 95% | Toàn ảnh → cấu hình cuối | KTC 95% |
|---|---|---|---|---|
| 0 | 0,2345 → 0,5307 (+0,2962) | **+0,0607 đến +0,4117** | 0,4678 → 0,5307 (+0,0629) | −0,0164 đến +0,3768 |
| 1 | 0,2295 → 0,4331 (+0,2036) | −0,0359 đến +0,3519 | 0,382 → 0,4331 (+0,0511) | −0,0439 đến +0,2829 |
| 2 | 0,2363 → 0,4255 (+0,1892) | −0,1348 đến +0,3874 | 0,3905 → 0,4255 (+0,0349) | −0,0698 đến +0,359 |

### IoU 0,3 (bootstrap cặp, AP50 ở IoU 0,3 nhóm tất cả)

| So sánh | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|
| SeaDronesSee cấu hình cuối, AP | 0,8151 | 0,8362 | 0,8217 |
| Seed mới − seed 0, cấu hình cuối | | +0,0211 (−0,0288 đến +0,0454) | +0,0066 (−0,0724 đến +0,0385) |
| Cắt ô gốc → cấu hình cuối | 0,3178 → 0,8151, +0,4973 (**+0,113 đến +0,6505**) | 0,346 → 0,8362, +0,4902 (**+0,1124 đến +0,6423**) | 0,3383 → 0,8217, +0,4834 (**+0,0576 đến +0,7108**) |
| VisDrone val, seed mới − seed 0 | | +0,0021 (−0,0007 đến +0,0047) | +0,0013 (−0,0031 đến +0,0051) |
| VisDrone val dưới 8 px | | +0,0001 (−0,0071 đến +0,0067) | −0,0076 (−0,0161 đến +0,0001) |
| VisDrone test-dev, seed mới − seed 0 | | −0,0056 (−0,0084 đến +0,0002) | −0,0023 (−0,0057 đến +0,0065) |
| VisDrone test-dev dưới 8 px | | −0,0088 (−0,0126 đến +0,0026) | +0,0006 (−0,0073 đến +0,0253) |
| AFO test, seed mới − seed 0 | | **+0,0129** (+0,0053 đến +0,0219) | **−0,0141** (−0,0233 đến −0,0041) |

Recall, toàn ảnh → cấu hình cuối: seed 0 +0,1137 (+0,0525 đến +0,3924, có ý nghĩa), seed 1 +0,0919 (−0,0129 đến +0,3183), seed 2 +0,0626 (−0,0185 đến +0,3715).

## Nhận xét

- **Trên VisDrone, dao động giữa seed rất nhỏ:** khoảng giữa ba seed 0,0027 (val) và 0,0041 (test-dev) AP50, dưới 8 px 0,0027 và 0,0076; không seed mới nào khác seed 0 có ý nghĩa. Các hiệu trên VisDrone đã báo lớn hơn khoảng này (E2c − E2 trên val −0,011, `E2c.md`; E3 − E2c, `E3.md`) nên không phải do seed; hiệu nhỏ hơn khoảng 0,004–0,008 thì cần đọc thận trọng.
- **AFO dao động vừa:** seed 2 thấp hơn seed 0 có ý nghĩa (−0,0301).
- **SeaDronesSee dao động lớn:** tập không dùng để huấn luyện hay chọn trọng số, chỉ 11 video. AP50 cấu hình cuối 0,4255–0,5307; seed 0 cao nhất ở cả toàn ảnh lẫn cấu hình cuối, và cao hơn seed 1 có ý nghĩa ở cấu hình cuối. Số SeaDronesSee của mô hình chính (0,531 ở cấu hình cuối) nằm ở đầu trên của dao động; trung bình ba seed là 0,4631.
- **Cắt ô gốc gần như không đổi giữa seed** (0,2295–0,2363), vì cắt ô gốc đưa vào mạng người to mà mọi seed đều yếu.
- **Hướng của thu nhỏ theo độ cao giữ nguyên ở cả ba seed** (so với cắt ô gốc +0,1892 đến +0,2962; so với toàn ảnh +0,0349 đến +0,0629), nhưng **mức có ý nghĩa của "cắt ô gốc → cấu hình cuối" chỉ có ở seed 0**; ở seed 1 và 2 khoảng tin cậy chạm 0. Với 11 video, khoảng tin cậy theo video rộng; kết luận "thu nhỏ theo độ cao tốt hơn cắt ô gốc" nên báo là cùng hướng ở ba seed, có ý nghĩa ở một.
- **Ở IoU 0,3, ba seed như nhau trên SeaDronesSee** (cấu hình cuối 0,8151 / 0,8362 / 0,8217, không seed mới nào khác seed 0 có ý nghĩa), và **thu nhỏ theo độ cao tốt hơn cắt ô gốc có ý nghĩa ở cả ba seed** (+0,4834 đến +0,4973). Vậy phần dao động ở IoU 0,5 chủ yếu là độ khít của box quanh người bơi nhỏ (box nhãn SeaDronesSee gồm cả thân, tay và bọt nước, `person_px_check.md`), không phải số người tìm thấy. Với cứu hộ, tìm thấy người quan trọng hơn box khít, nên kết luận về thu nhỏ theo độ cao đứng vững qua seed ở IoU 0,3.

## Giới hạn

- Ba seed chỉ cho mô hình chính E2c; các ứng viên (V16) và các mô hình khác vẫn một seed.
- SeaDronesSee 11 video: khoảng tin cậy theo video rộng, dao động giữa seed lớn có thể một phần do tập nhỏ.
- Không chấm ba seed trên tập lũ đã khoá (không chạy thêm cấu hình nào trên tập đó).
- Hai commit huấn luyện khác nhau (seed 0 ở `5c8a860`, seed 1, 2 ở `8874d81`), mặc định như nhau.

## Tái lập

```bash
# Huấn luyện: notebooks/kaggle_train.ipynb, COMMIT 8874d81, CONFIG configs/experiments/E2c_s1.yaml (và E2c_s2.yaml), MODE "train", EPOCHS 55, Add Input AFO
# Chấm mỗi seed S ∈ {1, 2}, N=E2csS:
.venv/bin/python scripts/run_baseline.py --config configs/experiments/${N}_visdrone.yaml   # tương tự _visdrone-testdev, _afo, _sds
.venv/bin/python scripts/run_tiled.py --config configs/experiments/${N}_sds_tiled.yaml
.venv/bin/python scripts/run_tiled.py --config configs/experiments/${N}_sds_tiled_px10.yaml
.venv/bin/python eval/eval_by_size.py --runs runs/sds_det/${N}_tiled_px10 --images data/processed/sds_det/images/val \
  --labels data/processed/sds_det/labels/val --iou 0.5 --cluster-pattern '^(v\d+)_' --output runs/sds_det/eval_${N}_tiled_px10_iou0.5
# eval_by_size các tập khác như E2c.md; so cặp với seed 0:
.venv/bin/python eval/compare_runs.py --a runs/sds_det/E2c_tiled_px10 --b runs/sds_det/${N}_tiled_px10 \
  --images data/processed/sds_det/images/val --labels data/processed/sds_det/labels/val --iou 0.5 \
  --cluster-pattern '^(v\d+)_' --output runs/seeds/compare_sdspx10_s0_sS_iou0.5
# tương tự compare_vdval_, compare_vdtd_ (cụm '^(\d+)_'), compare_afo_, compare_sds_, compare_sds_tiled_px10_sS, compare_sds_whole_px10_sS
.venv/bin/python tools/seed_spread.py --seeds 0 1 2 --sets vdval=... vdtd=... afo=... sds=... sdstiled=... sdspx10=... \
  --output runs/seeds/spread_iou0.5.csv
```
