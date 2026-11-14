# Model cá biển theo ảnh tham chiếu

## Hiện trạng ngày 14/11/2026

Đã tích hợp 25 model và thumbnail biển qua `src/art/sea-author.ts`, giữ model ID, catalog và luồng gameplay. Đây là bản triển khai **chưa đạt nghiệm thu mỹ thuật**: báo cáo tổng thể có `passed: false`. Không coi việc qua build/test là chứng minh giống ảnh 100%.

Nguồn gốc gồm năm PNG tại `design/reference/sea/boards/`, 25 crop/mask và `references.json`. `sea-guides.json` lưu đường bao, ba tiết diện thân, mốc mắt/miệng/mang/vây và polygon màu lượng tử hóa từ ảnh. Polygon được làm mềm khi sinh texture; chất lượng màu vẫn cần duyệt trực quan. Mask và guide có chung nguồn annotation, chưa được duyệt độc lập bởi họa sĩ.

## Đợt tăng chất lượng

Đã tăng mật độ LOD cao, số phân đoạn mắt và độ chi tiết polygon màu; giảm cường độ normal để bề mặt bớt gắt. Cá hề dùng vùng sắc tố ba dải trắng/viền tối sinh liên tục thay các mảng lượng tử hóa rời. Cá kiếm và cá cờ có kiếm khối riêng ở cả hai LOD, gán vào xương đầu. Đường bao cá kiếm tại góc mẫu tăng từ khoảng 69,4% lên 87,3%; vẫn chưa đạt 95%. Các số liệu không đo độ giống màu hoặc mọi góc 3D.

Build, 56 unit test và 5 browser test đã chạy lại thành công sau khi xuất asset. Cache version tăng lên `sea-v2`; bộ nước ngọt giữ nguyên.

## Tạo hình và tích hợp

Model có thể tích khép kín theo đường bao, tiết diện từng loài; mắt, môi, nắp mang và vây ngực có geometry. Cá mập có răng và năm khe mang; cá heo/cá voi có đuôi ngang. Nhiều chi tiết vây/tua hiện nằm trong thể tích đường bao chung; vây ngực còn dùng cùng một họ hình học với tỷ lệ theo thân. Cần tiếp tục tạo hình thủ công để đạt toàn bộ đặc tả từng loài, đặc biệt khoang hàm và các tia mảnh.

Hai LOD giữ bảy xương, đầu +X; texture color/normal/roughness dùng chung, tối đa 1024 px. Cá mặt trời có biên độ thân thấp. Asset biển dùng cache version `sea-v2`; tên file giữ nguyên. Giới hạn high/low là 20.000/4.000 tam giác, bốn draw call mỗi LOD, dưới 2 MB/GLB, tổng tối đa 52 MB.

Đã xác nhận 15 GLB, 15 thumbnail và 15 entry manifest nước ngọt không đổi so với baseline. Cước vẫn đi theo bóng cá như trước.

## Kiểm chứng và phần còn lại

- Tổng GLB và thumbnail biển: 43.351.624 byte; kiểm tra ngân sách đạt.
- 19/25 loài đạt IoU high ≥95%, low ≥90% và sai lệch mốc trung bình ≤2% trong phép đo hiện tại. Sáu loài chưa đạt: `swordfish`, `marlin`, `oarfish`, `pink_dolphin`, `orca`, `sperm_whale`.
- Báo cáo căn tỷ lệ đồng nhất, không kéo ảnh theo hai trục riêng. Camera preview đã sửa để chứa trọn các loài cao như cá mặt trời.
- 12 phép đo trước/sau: sáu loài đại diện, mỗi loài high/low, bốn instance, 60 frame làm nóng và 180 frame đo. Median tăng nhiều nhất khoảng 0,6%; p95 tăng nhiều nhất khoảng 2,25%. Chưa có benchmark cảnh hỗn hợp hoặc thiết bị di động; các số này chỉ thuộc preview Chromium trên máy hiện tại.
- Preview và fixture UI không ghi database. Chưa kiểm chứng kéo cá, vị trí tay mang cá và cước bằng server/database test riêng.
- Cần sửa sáu silhouette còn lỗi, hoàn thiện hình khối và màu theo ảnh, kiểm tra độc lập mốc kiếm/tua, và nghiệm thu đủ sáu góc. Video preview đã dùng chuyển động đuôi lên/xuống cho cá heo và cá voi.

Xem [báo cáo](validation/sea-models.json), [tổng hợp](images/sea/overview.png) và [video xoay/quẫy](video/sea-turntable.webm). Các bảng so sánh từng loài nằm trong `docs/images/sea/`. Đây là tài liệu review, không phải xác nhận đạt.

## Tạo lại

Giữ Vite ở cổng 5173, dùng Python với các dependency trong `scripts/requirements-freshwater.txt`. Chạy `scripts/prepare-sea-references.py`, sau đó truyền đúng 25 model ID biển vào `node scripts/build-fish-assets.mjs`. Không gọi exporter không có ID vì sẽ tái tạo cả nước ngọt.

Trước khi thay asset, lưu model/thumbnail, manifest và SHA-256 vào `.local/sea-v1/baseline/`; không ghi đè baseline bằng asset mới. Sau khi exporter kết thúc, chạy lần lượt:

```powershell
node scripts/qa-sea.mjs --benchmark --video
python scripts/report-sea.py
pnpm test
pnpm build
pnpm exec playwright test tests/browser/sea-models.spec.ts tests/browser/popup-design.spec.ts
```

`--publish` của script báo cáo chỉ xuất khi mọi gate đạt. `--review` xuất cả kết quả chưa đạt để đối chiếu, giữ nguyên `passed: false`. Không chạy benchmark đồng thời với exporter, build hoặc Playwright.
