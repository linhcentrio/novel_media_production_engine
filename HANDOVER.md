# TÀI LIỆU BÀN GIAO KỸ THUẬT & HƯỚNG DẪN THỰC THI HỆ THỐNG
## DỰ ÁN: NOVEL MEDIA PRODUCTION ENGINE (ĐỘNG CƠ SẢN XUẤT ĐA PHƯƠNG TIỆN CHO MỌI BỘ TIỂU THUYẾT)
> **Dành cho Agent kế tiếp / Lập trình viên tiếp quản hệ thống**  
> **Phiên bản**: v4.0-Enterprise-Production-Master  
> **Tiêu chuẩn Kiến trúc**: BMAD-METHOD & 4 Trụ Cột Bất Biến (`lightrag_novel_db`, `characters`, `video_storyboard_skills`, `comics`)  
> **Tài liệu quy trình chi tiết (SOP)**: Xem [SYSTEM_ARCHITECTURE_AND_SOP.md](file:///C:/Users/admin/Documents/novel_media_production_engine/SYSTEM_ARCHITECTURE_AND_SOP.md)

---

## 1. TỔNG QUAN HỆ THỐNG (SYSTEM OVERVIEW)

**Novel Media Production Engine** là hệ thống tự động hóa toàn bộ chuỗi sản xuất nội dung kỹ thuật số chất lượng cao từ **bất kỳ bộ tiểu thuyết trường thiên nào** (như *Trạch Nhật Phi Thăng*, *Phàm Nhân Tu Tiên*, *Thôn Phệ Tinh Không*, *Mục Thần Ký*, v.v.).

Hệ thống cho phép nạp hàng nghìn chương truyện, tự động lập chỉ mục SQLite, quản lý hồ sơ nhân vật đa phương thức (Anchor Sheets), trích xuất kịch bản điện ảnh và sản xuất tự động:
1. **Video Story Dọc 9:16 (Shorts / TikTok / Reels / YouTube)**: 3-5 phút/chương, chuẩn 25 FPS CFR, lồng tiếng Neural Nam Minh, phụ đề ASS vàng viền đen CapCut.
2. **Truyện Tranh Webtoon 2K**: 4-5 sheet dài/chương, thuật toán OpenCV 2x Upscaling.
3. **Knowledge Graph & Memory Engine**: Quản lý thực thể, cảnh giới, pháp bảo xuyên suốt hàng triệu chữ.

---

## 2. KIẾN TRÚC BẤT BIẾN & NGUYÊN TẮC KHÓA NHÂN DIỆN (INVARIANTS)

> [!IMPORTANT]
> **ĐÂY LÀ QUY TẮC SỐNG CÒN CỦA DỰ ÁN - TUYỆT ĐỐI KHÔNG ĐƯỢC TỰ Ý THAY ĐỔI:**

1. **Phong cách Hình ảnh Duy nhất: 3D Donghua Unreal Engine 5.5 Metahuman**:
   - Mọi hình ảnh phải theo chuẩn 3D CGI Donghua (phim hoạt hình 3D Trung Quốc hiện đại như *Đấu Phá Thương Khung*, *Phàm Nhân Tu Tiên 3D*, *Hoàn Mỹ Thế Giới*).
   - Chi tiết: Da người có hiệu ứng tán xạ dưới bề mặt (subsurface scattering), mắt sáng linh động, tóc từng lọn mượt mà, hoa văn vải gấm thêu nổi, ánh sáng dò tia ray-tracing điện ảnh.
   - **CẤM**: Không chuyển đổi sang phong cách 2D anime Nhật Bản vẽ tay, không dùng tranh màu nước phẳng lì nếu chưa có chỉ thị rõ ràng.
2. **Quy tắc Khóa Nhân Diện (Character Consistency Lock via Anchors)**:
   - **CẤM** sinh ảnh bằng prompt chay mà không kèm ảnh mỏ neo.
   - Mọi yêu cầu sinh ảnh nhân vật chính phải đính kèm ảnh tham chiếu từ thư mục `characters/anchors/` qua cơ chế đa phương thức (`@Image1`, `@Image2`).
   - Bảng ánh xạ mỏ neo gốc:
     * **Hứa Ứng (Hua Ying)**: `characters/anchors/hua_ying_standard_production_sheet_1790827537651.jpg` (hoặc `hua_ying_cinematic_production_sheet_1790827714319.jpg`).
     * **Nhạn Không Thành**: `characters/anchors/nhan_khong_thanh_comprehensive_matrix_sheet_1790827772257.jpg`.
     * **Ngài Chuông (Chung Gia)**: `characters/anchors/ngai_chuong_cinematic_production_sheet_1790828149703.jpg`.
     * **Ngoan Thất (Hắc Xà)**: `characters/anchors/ngoan_that_cinematic_production_sheet_1790828068758.jpg`.
     * **Nhân vật phản diện/Phụ mới**: Trước khi làm phân cảnh chiến đấu, phải tạo 1 Sheet nhân vật độc lập (như `villains_chap409_sheet_1790869112714.jpg`), sau đó dùng sheet đó làm anchor cho toàn bộ các cảnh trong chương.

---

## 3. CẤU TRÚC THƯ MỤC MÃ NGUỒN (DIRECTORY LAYOUT)

```
novel_media_production_engine/
│
├── core & pipelines/
│   ├── pipeline_video_story.py        # PIPELINE TỔNG: Sinh Video Story 9:16 (hỗ trợ --novel)
│   ├── create_novel_project.py        # CÔNG CỤ: Tự động khởi tạo cấu trúc bộ truyện mới
│   ├── comic_strip_maker.py           # Ghép ảnh Webtoon dọc & chèn thoại
│   ├── ultra_upscaler.py              # Bộ nâng cấp ảnh 2x siêu nét bằng OpenCV
│   └── novel_graph_engine.py          # Động cơ lập chỉ mục và phân tích đồ thị tri thức
│
├── novels/                            # QUẢN LÝ ĐA BỘ TRUYỆN (MULTI-NOVEL REPOSITORY)
│   ├── trach_nhat_phi_thang/          # Bộ 1: Trạch Nhật Phi Thăng (Sản phẩm mẫu 3.094 chương)
│   └── pham_nhan_tu_tien/             # Bộ 2: Phàm Nhân Tu Tiên (Mẫu khởi tạo mới)
│       ├── raw_text/                  # Chứa file .txt tiểu thuyết gốc
│       ├── characters/anchors/        # Chứa ảnh mỏ neo nhân vật chính/phụ
│       ├── output_videos/             # Video Story 9:16 thành phẩm
│       └── output_comics/             # Comic Webtoon thành phẩm
│
├── characters/anchors/                # Thư viện 18 ảnh mỏ neo chuẩn (Hứa Ứng, Nhạn Không Thành, ...)
├── novel_index.db                     # SQLite DB chỉ mục 3.094 chương Trạch Nhật Phi Thăng
├── Trạch Nhật Phi Thăng - Trạch Trư.txt # Văn bản gốc Trạch Nhật Phi Thăng (UTF-8)
│
├── video_viewer.html                  # Trình duyệt web xem Video Story Shorts
├── index.html                         # Trình duyệt web xem Comic Webtoon 2K
│
├── requirements.txt                   # Danh sách thư viện Python cần cài đặt
└── HANDOVER.md                        # Tài liệu chuyển giao kỹ thuật này
```

---

### 🌟 CÁCH THÊM MỘT BỘ TIỂU THUYẾT MỚI (CHỈ 3 BƯỚC)

Để sản xuất video hoặc truyện tranh cho một bộ tiểu thuyết mới (ví dụ: *Phàm Nhân Tu Tiên*):

1. **Khởi tạo bộ truyện mới bằng lệnh tự động**:
   ```bash
   python create_novel_project.py --slug pham_nhan_tu_tien --title "Phàm Nhân Tu Tiên" --author "Vong Ngữ"
   ```
2. **Thả file văn bản gốc & nạp ảnh mỏ neo nhân vật**:
   - Copy file text truyện vào: `novels/pham_nhan_tu_tien/raw_text/pham_nhan_tu_tien.txt`
   - Bỏ ảnh mỏ neo của Hàn Lập vào: `novels/pham_nhan_tu_tien/characters/anchors/han_lap_sheet.jpg`
3. **Chạy Pipeline sản xuất tự động**:
   ```bash
   python pipeline_video_story.py --novel pham_nhan_tu_tien --chapter 1
   ```

---

## 4. HƯỚNG DẪN CÀI ĐẶT MÔI TRƯỜNG TRÊN MÁY MỚI

### Bước 1: Yêu Cầu Tiên Quyết
- Hệ điều hành: Windows 10/11, Linux hoặc macOS.
- Python: Phiên bản **3.10** hoặc mới hơn.
- **FFmpeg**: Bắt buộc phải có và cấu hình trong PATH hệ thống (hỗ trợ libx264, aac, và bộ lọc `ass`/`subtitles`).
  * *Trên Windows*: Tải từ `https://ffmpeg.org` hoặc chạy `winget install Gyan.FFmpeg` / `choco install ffmpeg`.
  * *Kiểm tra*: Chạy lệnh `ffmpeg -version` trên terminal.

### Bước 2: Cài Đặt Thư Viện Python
Mở Terminal / PowerShell tại thư mục dự án và chạy:
```bash
pip install -r requirements.txt
```
*Các gói cài đặt cốt lõi:*
- `edge-tts`: Sinh giọng nói AI Neural chất lượng cao và file phụ đề VTT.
- `pillow`: Xử lý cắt ghép ảnh, crop grid và co lùi biên an toàn.
- `opencv-python`: Nâng cấp độ phân giải ảnh 2x (Unsharp Masking filter).
- `numpy`: Ma trận tính toán xử lý hình ảnh.

### Bước 3: Kiểm Tra Tính Toàn Vẹn Hệ Thống
Chạy lệnh kiểm tra đọc cơ sở dữ liệu:
```bash
python pipeline_video_story.py
```
Nếu màn hình xuất hiện:
```
=== PIPELINE VIDEO STORY ĐÃ SẴN SÀNG ===
Kiểm tra DB: Đọc thành công Chương 409 ...
```
Nghĩa là cơ sở dữ liệu và môi trường Python đã sẵn sàng 100%!

---

## 5. QUY TRÌNH THỰC THI CHI TIẾT (STEP-BY-STEP EXECUTION)

### QUY TRÌNH A: SẢN XUẤT VIDEO STORY 9:16 (CHƯƠNG BẤT KỲ)

Quy trình chuẩn gồm 6 bước thực thi tuần tự:

#### Bước 1: Trích xuất nội dung chương từ DB
```python
from pipeline_video_story import get_chapter_data

chap_num = 410 # Chọn số chương cần làm
title, raw_text = get_chapter_data(chap_num)
print(f"Tiêu đề: {title} | Độ dài: {len(raw_text)} ký tự")
```

#### Bước 2: Bóc tách kịch bản 27 Beats điện ảnh
Chia nội dung chương thành **27 câu thoại/lời dẫn ngắn** (mỗi beat khoảng 15-25 từ, mạch lạc, dồn dập, kích thích người xem).
- **Sheet 1 (Beats 1 - 9)**: Khởi đầu, xung đột mở màn, phát hiện kẻ địch.
- **Sheet 2 (Beats 10 - 18)**: Cao trào trận chiến, phản công, chiêu thức bùng nổ.
- **Sheet 3 (Beats 19 - 27)**: Đại thắng, thu dọn chiến trường, mở ra diễn biến tiếp theo.

#### Bước 3: Sinh 3 Sheet ảnh 3x3 Grid (9:16 per cell)
Sử dụng công cụ tạo ảnh AI (như Google Flow / Nanobana 2 / GPT-Image 2 / Midjourney):
- **Tham chiếu bắt buộc**: Đính kèm ảnh mỏ neo Hứa Ứng `characters/anchors/hua_ying_standard_production_sheet_1790827537651.jpg`.
- **Cấu trúc prompt mẫu**:
  ```text
  [Image 1: Reference character Hua Ying - Keep 100% exact facial features, hairstyle, and grey-azure Daoist robe]
  A professional 3x3 storyboard grid (9 distinct vertical panels, 9:16 aspect ratio per panel) showing sequential scenes of Hua Ying in a fierce battle against four-armed mutants in an ancient wasteland.
  Style: Unreal Engine 5.5 cinematics, 3D Chinese Donghua CGI animation, ray-traced lighting, subsurface scattering, dramatic dynamic angles, ultra-detailed 8K render.
  Clean grid layout, clear white gutter lines between panels, no text, no speech bubbles.
  ```
- Lưu 3 sheet thành phẩm: `sheet1.jpg`, `sheet2.jpg`, `sheet3.jpg`.

#### Bước 4: Tự động Crop 27 Panels chuẩn 1080x1920
Sử dụng hàm `crop_grid_panels` trong `pipeline_video_story.py`:
```python
from pipeline_video_story import crop_grid_panels

sheets = ["path/to/sheet1.jpg", "path/to/sheet2.jpg", "path/to/sheet3.jpg"]
panels = crop_grid_panels(sheets, out_dir="production_chapXXX/panels", inset=10)
# Tự động co lề 10px để loại bỏ hoàn toàn viền đen/trắng, xuất 27 ảnh 1080x1920
```

#### Bước 5: Sinh Audio Edge-TTS & Subtitles ASS
```python
from pipeline_video_story import generate_tts_and_vtt, parse_vtt_cues, vtt_to_ass

full_script = " ".join(beats_list)
audio_path = "production_chapXXX/voice.mp3"
vtt_path = "production_chapXXX/subtitles.vtt"
ass_path = "production_chapXXX/subtitles.ass"

# 1. Tạo audio & VTT
generate_tts_and_vtt(full_script, audio_path, vtt_path, voice="vi-VN-NamMinhNeural", rate="+3%")

# 2. Parse thời gian và chuyển sang ASS vàng viền đen CapCut
cues = parse_vtt_cues(vtt_path)
vtt_to_ass(cues, ass_path, title=f"Trạch Nhật Phi Thăng Chương {chap_num}")
```

#### Bước 6: Render Video Hoàn Chỉnh 25fps CFR
Tính toán thời lượng khớp giữa 27 panels và 27 cues, sau đó gọi hàm render:
```python
from pipeline_video_story import render_story_video

# Tính duration cho từng panel dựa trên cue VTT
panel_durations = [cues[i+1]["start"] - cues[i]["start"] for i in range(len(cues)-1)]
panel_durations.append(cues[-1]["end"] - cues[-1]["start"] + 0.5)

out_video = f"video_story_chuong_{chap_num}.mp4"
render_story_video(panels, panel_durations, audio_path, ass_path, out_video)
```

---

### QUY TRÌNH B: SẢN XUẤT COMIC WEBTOON 2K & UPSCALE 2X

1. **Sinh trang truyện**: Mỗi chương tạo 4 đến 5 sheet dọc ($1080 \times 3840$ hoặc $1200 \times 4000$).
2. **Nâng cấp độ phân giải 2x bằng OpenCV**:
   Chạy script:
   ```bash
   python ultra_upscaler.py --input path/to/page.jpg --output path/to/page_2k.jpg
   ```
   *Cơ chế*: Áp dụng bộ lọc Unsharp Masking $\text{Sharpened} = 1.5 \times \text{Original} - 0.5 \times \text{Gaussian}(\sigma=1.0)$, giúp chi tiết nét vẽ và chữ thoại sắc bén không bị mờ nhòe.
3. **Cập nhật danh mục web**:
   Chạy `python update_index_html.py` để bổ sung chương mới vào giao diện `index.html`.

---

## 6. DANH SÁCH CHECKLIST TRƯỚC KHI XUẤT XƯỞNG VIDEO

- [ ] **Mặt nhân vật**: Có bị đổi mặt không? (So sánh với `characters/anchors/hua_ying_standard_production_sheet_1790827537651.jpg`).
- [ ] **Trang phục**: Đúng áo đạo bào xanh xám thêu vân mây của Hứa Ứng, tóc búi đuôi ngựa cao buộc dải lụa đen chưa?
- [ ] **Viền khung**: 27 panels cắt ra có bị dính vệt viền đen/trắng không? (Nếu còn, tăng tham số `inset` từ 10 lên 14).
- [ ] **Lệch tiếng/hình**: Video render ra đã dùng đúng cờ `fps=25` trong FFmpeg chưa? (Đảm bảo CFR 25 FPS).
- [ ] **Phụ đề**: Chữ màu vàng sáng viền đen đậm, vị trí cách đáy 240px, font chữ tiếng Việt hiển thị rõ ràng, không bị lỗi dấu.

---
**Tài liệu được biên soạn và bảo chứng bởi BMAD-METHOD & AI Architecture Team.**
Mọi thắc mắc kỹ thuật hãy kiểm tra trực tiếp mã nguồn tại `pipeline_video_story.py` hoặc tham khảo cấu hình trong `characters/`.
