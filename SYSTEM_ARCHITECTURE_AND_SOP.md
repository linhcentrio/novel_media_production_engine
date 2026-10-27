# 🏛️ TÀI LIỆU KIẾN TRÚC HỆ THỐNG & QUY TRÌNH VẬN HÀNH CHUẨN (SOP)
## DỰ ÁN: NOVEL MEDIA PRODUCTION ENGINE (v4.0 - ENTERPRISE AUTOMATION)
> **Bộ Quy Chuẩn Bất Biến Dành Cho Mọi AI Agent & Kỹ Sư Phát Triển**  
> **Cập nhật lúc**: 2026-10-09  
> **Tiêu chuẩn Kiến trúc**: BMAD-METHOD & Metahuman 3D Donghua Production Pipeline

---

## 🧭 1. TỔNG QUAN HỆ THỐNG & 4 TRỤ CỘT BẤT BIẾN (THE 4 PILLARS)

Novel Media Production Engine là động cơ tự động hóa sản xuất nội dung số từ bất kỳ bộ tiểu thuyết trường thiên nào. Hệ thống được xây dựng trên **4 Trụ Cột Bất Biến**:

```mermaid
graph TD
    A[1. lightrag_novel_db<br/>Knowledge Graph Memory] -->|Quan hệ, cảnh giới, thực thể| B[2. characters<br/>OmniChar .char.json & Anchors]
    B -->|Mỏ neo nhân diện 100%| C[3. video_storyboard_skills<br/>Director, Cinematography, Prompts]
    C -->|Sinh 5 Sheet 3x3 Metahuman| D[4. comics & video_viewer<br/>2K Webtoon, 9:16 CFR 25FPS Video]
```

### 🏛️ Chi Tiết Vai Trò Của 4 Trụ Cột:

| Trụ Cột | Đường Dẫn Thư Mục | Vai Trò Kỹ Thuật & Nghiệp Vụ | Tệp Tin Cốt Lõi |
| :--- | :--- | :--- | :--- |
| **Trụ Cột 1: Knowledge Graph Memory** | [`lightrag_novel_db/`](file:///C:/Users/admin/Documents/novel_media_production_engine/lightrag_novel_db) | Bộ nhớ đồ thị tri thức bóc tách từ hàng triệu chữ. Quản lý thực thể, môn phái, địa danh, pháp bảo và dòng thời gian, chống hallucination khi viết kịch bản. | `graph_chunk_entity_relation.graphml`, `kv_store_full_entities.json`, `novel_graph_engine.py` |
| **Trụ Cột 2: Character Consistency** | [`characters/`](file:///C:/Users/admin/Documents/novel_media_production_engine/characters) | Quản lý hồ sơ nhân vật chuẩn OmniChar `.char.json` và thư viện ảnh mỏ neo (`characters/anchors/`). Đảm bảo nhân diện không bao giờ bị đổi mặt, đổi trang phục. | `*.char.json`, `anchors/hua_ying_*.jpg`, `anchors/manh_ba_*.jpg` |
| **Trụ Cột 3: Storyboard & Cinematography** | [`video_storyboard_skills/`](file:///C:/Users/admin/Documents/novel_media_production_engine/video_storyboard_skills) | 10 kho công cụ đỉnh cao định hướng phân cảnh, góc máy quay điện ảnh, nhịp chuyển động và cấu trúc prompt Storyboard 3x3 Grid. | `seedance-2-5-video-director`, `higgsfield-ai-prompt-skill`, `minimax-h3`, `Open-AI-Micro-Drama-Generator` |
| **Trụ Cột 4: Production Pipeline & Readers** | [`comics/`](file:///C:/Users/admin/Documents/novel_media_production_engine/comics) | Lưu trữ thành phẩm chính thức: Thư mục `chuong_XXX/`, thuật toán nâng cấp ảnh 2K `ultra_upscaler.py`, cơ sở dữ liệu `manifest.json`, trình duyệt `index.html` và `video_viewer.html`. | `comics/chuong_XXX/`, `manifest.json`, `index.html`, `video_viewer_chapXXX.html` |

---

## 🔒 2. CÁC NGUYÊN TẮC BẤT BIẾN (ARCHITECTURAL INVARIANTS)

> [!CAUTION]
> **ĐÂY LÀ QUY TẮC SỐNG CÒN — TUYỆT ĐỐI KHÔNG ĐƯỢC VI PHẠM TRONG BẤT KỲ HOÀN CẢNH NÀO:**

1. **Phong Cách Duy Nhất: 3D Chinese Donghua Unreal Engine 5.5 Metahuman**:
   - Mọi hình ảnh bắt buộc phải theo phong cách hoạt hình 3D CGI Trung Quốc hiện đại (*Đấu Phá Thương Khung*, *Phàm Nhân Tu Tiên 3D*).
   - Chi tiết: Tán xạ dưới da (subsurface scattering), mắt sáng linh hoạt, tóc tơ mượt mà, gấm vóc hoa văn nổi, ánh sáng ray-tracing điện ảnh.
   - **CẤM**: Không tự tiện hạ cấp sang 2D anime phẳng, tranh màu nước hay nét vẽ chì thô sơ.
2. **Bộ 3 Mỏ Neo Bắt Buộc Khi Sinh Ảnh (`ImagePaths`)**:
   - Khi gọi `generate_image`, **bắt buộc truyền đồng thời 3 mỏ neo**:
     * `@Image1`: Mỏ neo nhân vật chính (`characters/anchors/hua_ying_standard_production_sheet_1790827537651.jpg`).
     * `@Image2`: Mỏ neo phong cách chuẩn từ Chương 407 (`characters/anchors/comic_p1_chap407_1790840238955.jpg`).
     * `@Image3`: Mỏ neo nhân vật mới trong chương (sinh từ file `.char.json`).
3. **Cấu Trúc Prompt Từng Panel Riêng Biệt (Cấm Gộp Panel)**:
   - Mỗi sheet 3x3 phải mô tả riêng rẽ từng ô từ `Panel 1:` đến `Panel 9:`.
   - **TUYỆT ĐỐI CẤM** viết gộp kiểu `"Panels 1-3:"` hay `"Panels 19-20:"`. Khi viết số ghép, AI khuếch tán sẽ in số to tướng lên tranh và sinh ảnh lặp.
   - **LỆNH CẤM BẮT BUỘC**: `strictly without speech bubbles, without dialog boxes, without text, without letters, without words, without numbers, without panel numbers, without digits, without watermarks`.
4. **Không Dùng Thư Mục Tạm Tạp Nham Cho Thành Phẩm**:
   - Thành phẩm ảnh comic phải được nâng cấp 2K và lưu vào `comics/chuong_XXX/`.
   - Video phải lưu vào thư mục gốc hoặc `videos/` và được liên kết trong `video_viewer.html`.
   - Tiến độ phải cập nhật vào `checkpoint.json`, `comics/manifest.json` và `index.html`.

---

## ⚡ 3. QUY TRÌNH SẢN XUẤT CHUẨN 6 BƯỚC (END-TO-END SOP)

Khi nhận lệnh sản xuất chương (ví dụ: *"chương 428"* hoặc *"làm chương 428"*):

```mermaid
flowchart TD
    S1[Bước 1: Đọc DB & Bóc tách Kịch Bản 45 Beats] --> S2[Bước 2: Quét Nhân Vật & Tạo Anchor Mới]
    S2 --> S3[Bước 3: Sinh 5 Sheet 3x3 Grid Chuẩn 3 Mỏ Neo]
    S3 --> S4[Bước 4: Upscale 2K & Lưu comics/chuong_XXX]
    S4 --> S5[Bước 5: Cắt 45 Panels 9:16 & Sinh Audio/ASS]
    S5 --> S6[Bước 6: Render CFR 25FPS & Cập Nhật Trình Duyệt Web]
```

### Bước 1: Trích Xuất Văn Bản & Bóc Tách 45 Beats
- Đọc nội dung chương từ SQLite `novel_index.db` thông qua `novel_graph_engine.py` hoặc `pipeline_video_story.py`.
- Bóc tách thành **45 câu thoại dồn dập (Beats)** tương ứng thời lượng vàng **4m30s - 5m00s** (giữ 65% chi tiết cốt truyện, kích thích tỷ lệ giữ chân người xem TikTok/Shorts).

### Bước 2: Quét Nhân Vật Mới & Khóa Nhân Diện Vĩnh Viễn
- Tra cứu `characters/` xem đã có file `.char.json` chưa. Nếu chưa:
  1. Tạo file `characters/<ten_nhan_vat>_chapXXX.char.json` chuẩn OmniChar.
  2. Dùng `generate_image` với prompt model turnaround sheet để tạo ảnh mỏ neo.
  3. Lưu ảnh vào `characters/anchors/<ten_nhan_vat>_sheet.jpg`.

### Bước 3: Sinh 5 Sheet 3x3 Grid (9:16 per cell)
- Gọi `generate_image` cho 5 Sheet với bộ 3 mỏ neo `@Image1`, `@Image2`, `@Image3`.
- Prompt chi tiết từng `Panel 1:` đến `Panel 9:`.
- Không chèn lời thoại trong ngoặc kép (tránh sinh bóng thoại).

### Bước 4: Nâng Cấp 2K QHD & Lưu Vào `comics/chuong_XXX`
- Áp dụng thuật toán OpenCV Lanczos4 + Bilateral Filter + Unsharp Masking (`ultra_upscaler.py`):
  $$\text{Sharpened} = 1.35 \times \text{Bilateral} - 0.35 \times \text{Gaussian}(\sigma=1.5)$$
- Xuất các file `sheet_01.jpg` đến `sheet_05.jpg` vào `comics/chuong_XXX/`.
- Tạo `comics/chuong_XXX/info.json`.
- Cập nhật `comics/manifest.json`.
- Cập nhật `index.html` (Comic Web Reader).

### Bước 5: Cắt 45 Panels Dọc 9:16 & Sinh Audio / Phụ Đề
- Cắt 45 ô từ 5 sheet với khoảng đệm an toàn `inset = 10px` để loại bỏ 100% đường viền phân cách, resize về chuẩn $1080 \times 1920$.
- Sinh Voiceover bằng Edge-TTS / CapCut TTS giọng **Nam Minh Neural** (`rate=+3%`).
- Sinh phụ đề ASS CapCut: chữ vàng ánh kim (`&H002BF7FC&`), viền đen dày 5.5px, vị trí cách đáy 240px.

### Bước 6: Render Video CFR 25 FPS & Hoàn Tất Trình Duyệt Web
- Sử dụng FFmpeg concat demuxer ghép 45 panels khớp chính xác từng mili-giây với 45-55 cues audio:
  ```bash
  ffmpeg -y -f concat -safe 0 -i concat_panels.txt -i voice.mp3 -vf "ass='subtitles.ass',fps=25" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest video_story_chuong_XXX.mp4
  ```
- Trích xuất 2 frame bằng chứng thực tế tại 30s và 150s (`proof_frame_*.jpg`).
- Cập nhật `checkpoint.json` và `task.md`.
- Tạo giao diện trình phát chuyên dụng `video_viewer_chapXXX.html` và bật trình duyệt ngoài cho người dùng xem.

---

---

## 🎬 4. KỸ NGHỆ PROMPT STORYBOARD ĐIỆN ẢNH TỪ 16 REPOSITORIES SOTA

Hệ thống kế thừa và tích hợp tinh hoa từ **16 kho công cụ (Repositories) đỉnh cao thế giới** đã được clone trực tiếp vào codebase:

```mermaid
graph TD
    subgraph G1["Nhóm 1: Image & Multi-Panel (6 Repos)"]
        R1[visual-skills]
        R2[awesome-nano-banana-pro-prompts]
        R3[awesome-nano-banana]
        R4[awesome-nanobanana-pro]
        R5[GPT-Image2-Skill]
        R6[awesome-gpt-image-2-API-and-Prompts]
    end
    subgraph G2["Nhóm 2: Video Directing & Storyboard (3 Repos)"]
        R7[GPT-Image-2-Seedance-2.5-Workflow]
        R8[seedance-2-5-video-director]
        R9[awesome-seedance]
    end
    subgraph G3["Nhóm 3: Character Consistency & Scripts (3 Repos)"]
        R10[higgsfield-ai-prompt-skill]
        R11[Open-AI-Micro-Drama-Generator]
        R12[script-to-video-prompts]
    end
    subgraph G4["Nhóm 4: H3 Multi-Modal & Creative Director (4 Repos)"]
        R13[minimax-h3-prompting-skill]
        R14[h3-storyboard-ALLInOne]
        R15[h3-studio]
        R16[creative-director-skill]
    end

    G1 -->|Cấu trúc 5-Slot & Lưới 3x3| S[PROMPT ENGINE CHUẨN]
    G2 -->|Nhịp phân cảnh & Camera Motion| S
    G3 -->|Khóa 3 Mỏ Neo & Static/Dynamic Traits| S
    G4 -->|Kịch bản đa phương thức & Âm hưởng| S
```

### 4.1. Bảng Đối Chiếu 16 Repositories & Vai Trò Trong Engine

| STT | Repository | Đường Dẫn | Vai Trò Kỹ Thuật Đóng Góp Vào Engine |
| :--- | :--- | :--- | :--- |
| 1 | **visual-skills** | `video_storyboard_skills/visual-skills` | Cung cấp **Template 5-Slot**, kỹ thuật bố cục đa khung (`multi-panel.md`), và bộ từ điển góc máy/ánh sáng (`camera-lighting-vocabulary.md`). |
| 2 | **awesome-seedance** | `video_storyboard_skills/awesome-seedance` | Thư viện mẫu video chuyển động, nhịp cắt nhanh (fast-cut) và prompt điều khiển camera Seedance 2.0/2.5. |
| 3 | **creative-director-skill** | `video_storyboard_skills/creative-director-skill` | Quy trình đạo diễn ý tưởng 5 pha (Intake, Insight, Ideation, Evaluate, Articulate) từ 571 chiến dịch kinh điển thế giới. |
| 4 | **h3-storyboard-ALLInOne** | `video_storyboard_skills/h3-storyboard-ALLInOne` | Chuẩn cấu trúc StoryDirector 5 chế độ (T2VA, I2VA, FL2VA, L2VA, REF2VA) và cú pháp đồng bộ khẩu hình (`SYSTEM_PROMPT_STORYDIRECTOR_web.txt`). |
| 5 | **h3-studio** | `video_storyboard_skills/h3-studio` | Thuật toán bóc tách prompt 3 tầng (`promptwriter.py`): hình ảnh đa phương thức, âm thanh môi trường vật lý, và âm nhạc nền cảm xúc. |
| 6 | **higgsfield-ai-prompt-skill** | `video_storyboard_skills/higgsfield-ai-prompt-skill` | Mẫu khóa đa nhân vật (`multi-character-anchor.md`), bảng thuộc tính nhân vật (`9-question-character-sheet.md`), và danh mục rào chắn cấm (`negative-constraints.md`). |
| 7 | **minimax-h3-prompting-skill** | `video_storyboard_skills/minimax-h3-prompting-skill` | Kỹ nghệ ngân sách thông tin (Information Budgeting): 7-9 semantic nodes cho 15s, phân bổ vai trò tham chiếu asset (Identity/Keyframe/Motion). |
| 8 | **Open-AI-Micro-Drama-Generator** | `video_storyboard_skills/Open-AI-Micro-Drama-Generator` | Kiến trúc bóc tách kịch bản phim ngắn (`character_extractor.py`, `storyboard_artist.py`) phân định rạch ròi `static_features` và `dynamic_features`. |
| 9 | **script-to-video-prompts** | `video_storyboard_skills/script-to-video-prompts` | Quy chuẩn bóc tách Beat kịch bản thành các đơn vị 10s (`clip-template.md`), từ điển tiếng động SFX, và khóa khẩu hình Voice Lock. |
| 10 | **seedance-2-5-video-director** | `video_storyboard_skills/seedance-2-5-video-director` | Bản thiết kế Storyboard đa lưới (`prompt-blueprints.md`), thứ tự lắp ráp prompt chuẩn, và 11 kỹ thuật chuyển cảnh điện ảnh. |
| 11 | **awesome-nano-banana-pro-prompts**| `awesome-nano-banana-pro-prompts` | 62 thể loại prompt mẫu chuyên sâu cho Google Nano Banana Pro, đặc biệt là Comic Book & 3D Render Illustration. |
| 12 | **GPT-Image-2-Seedance-2.5-Workflow**| `GPT-Image-2-Seedance-2.5-Workflow` | Quy trình cầu nối hai tầng (Two-Skill Workflow): Phương pháp lưới 3x3 Grid (`Case 2`), Storyboard-first cost control (`Case 19`), và Fast-cut video (`Case 10`). |
| 13 | **GPT-Image2-Skill** | `GPT-Image2-Skill` | Thư viện 163 prompt chuyên biệt, nguyên lý tối giản prompt và tối đa hóa mỏ neo tham chiếu ("minimize prompt, make reference clear"). |
| 14 | **awesome-gpt-image-2-API-and-Prompts**| `awesome-gpt-image-2-API-and-Prompts` | Tuyển tập prompt SOTA và thông số API kết xuất ảnh 2K QHD sắc nét. |
| 15 | **awesome-nano-banana** | `awesome-nano-banana` | Bộ sưu tập kiến trúc prompt nền tảng cho dòng mô hình Banana. |
| 16 | **awesome-nanobanana-pro** | `awesome-nanobanana-pro` | Các biến thể prompt nâng cao dành riêng cho kết xuất độ phân giải cao và texture vật lý. |

---

### 4.2. Cấu Trúc Prompt 5-Slot Chuẩn Cho Sheet 3x3 Grid

Mỗi Sheet 3x3 (chứa 9 panels dọc 9:16) khi sinh ảnh **BẮT BUỘC** tuân thủ cấu trúc **5-Slot Format** (tổng hợp từ `visual-skills/multi-panel.md` và `GPT-Image-2-Seedance-2.5-Workflow`):

```text
[Slot 1 - Scene & Grid Structure]
A high-resolution 3x3 storyboard grid containing 9 distinct cinematic vertical panels (9:16 aspect ratio per panel), arranged in 3 rows and 3 columns. Thin dark dividing gutters between panels.

[Slot 2 - Subject & Consistency Anchors]
- Main Character (@Image1): Hua Ying (Xu Ying), handsome 16-year-old youth, high ponytail tied with black silk ribbon, refined facial features, wearing light cyan and silver-gray cultivation robes with dark leather belt and bronze buckle.
- Art Style Anchor (@Image2): Premium 3D Chinese Donghua CGI animation style in Unreal Engine 5.5, realistic subsurface scattering (SSS) skin shader, ray-traced lighting, intricate fabric textures, cinematic volumetric atmosphere.
- Guest / Enemy Anchor (@Image3): [Tên nhân vật mới trong chương + đặc điểm nhận dạng từ .char.json].

[Slot 3 - Panel-by-Panel Chronological Narrative]
- Panel 1: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]
- Panel 2: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]
- Panel 3: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]
- Panel 4: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]
- Panel 5: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]
- Panel 6: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]
- Panel 7: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]
- Panel 8: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]
- Panel 9: [Framing] + [Subject Action] + [Camera Angle / Movement] + [Lighting & Effects]

[Slot 4 - Aesthetics & Lighting Atmosphere]
Dark fantasy xianxia aesthetic, volumetric god-rays piercing through mist, glowing taoist runes, dynamic particle embers, cinematic color grading with high dynamic contrast.

[Slot 5 - Negative Constraints (LỆNH CẤM BẤT BIẾN)]
strictly without speech bubbles, without text balloons, without dialog boxes, without text, without letters, without words, without numbers, without panel numbers, without digits, without watermarks, without UI overlays.
```

---

### 4.3. Quy Chuẩn Tạo Mỏ Neo Cho Nhân Vật Mới (Model Turnaround Sheet)

Khi phát hiện nhân vật mới (ví dụ: Mạnh Bà, Cửu Trọng Thiên Kiếp Chủ, Tần Nghiệp):
1. **Trích xuất thuộc tính chuẩn `character_extractor.py`**:
   - `static_features` (Bất biến): Giới tính, độ tuổi, ngũ quan, màu tóc, kiểu tóc, dáng người, vết sẹo/dấu ấn đặc thù.
   - `dynamic_features` (Biến thiên): Pháp bào, giáp trụ, pháp bảo cầm tay, thương tật trong cảnh.
2. **Cấu trúc Model Turnaround Sheet 4 góc nhìn** (`higgsfield-ai-prompt-skill` + `visual-skills`):
   - **Góc 1 (Front View)**: Toàn thân nhìn thẳng, tư thế trung tính (T-pose hoặc A-pose nhẹ).
   - **Góc 2 (Side Profile)**: Góc nhìn nghiêng $90^\circ$ chuẩn tỷ lệ khuôn mặt và vóc dáng.
   - **Góc 3 (3/4 Action Stance)**: Tư thế thi triển pháp thuật hoặc thủ ấn đặc trưng.
   - **Góc 4 (Macro Close-up)**: Cận cảnh thần thái khuôn mặt, ánh mắt, hoa văn trán hoặc nụ cười bí hiểm.
3. **Lưu trữ**: Tạo file `characters/<ten_nhan_vat>_chapXXX.char.json` và lưu ảnh mỏ neo tại `characters/anchors/<ten_nhan_vat>_sheet.jpg`.

---

### 4.4. Bộ Từ Điển Góc Máy, Ánh Sáng & Chuyển Cảnh Chuẩn (Vocab Matrix)

*(Kế thừa từ `visual-skills/camera-lighting-vocabulary.md` và `seedance-2-5-video-director/prompt-blueprints.md`)*

#### A. Góc Máy & Khung Hình (Framing & Camera Moves):
- **Framing**: `Extreme Wide Establishing Shot` (đại cảnh bối cảnh), `Full Body Shot` (toàn thân), `Medium Shot` (từ thắt lưng trở lên), `Close-Up` (cận cảnh biểu cảm), `Macro Insert` (siêu cận cảnh pháp bảo/mắt rồng), `Over-the-shoulder (OTS)` (qua vai khi đối thoại), `Low-Angle Dutch Tilt` (góc thấp nghiêng tạo cảm giác áp bức).
- **Movement**: `Slow Push-in` (đẩy chậm tăng kịch tính), `Dynamic Tracking Orbit` (quay vòng quanh chủ thể khi tụ lực), `Whip Pan` (lia nhanh chuyển động võ thuật), `Slow Dolly-out` (lùi máy hé lộ hiểm nguy), `Crane Shot` (cẩu máy từ trên cao nhìn xuống).

#### B. Ánh Sáng & Khí Quyển (Lighting & Atmosphere):
- **Nguồn sáng**: `Volumetric god-rays` (luồng sáng thần thánh xuyên sương mù), `Emissive ghostly fire glow` (lửa ma trơ trọi phát quang), `Rim light highlighting silhouettes` (đèn viền tách nhân vật khỏi phông nền tối), `Lightning flash illumination` (sấm chớp chớp nhoáng), `Subsurface scattering (SSS) on translucent skin` (tán xạ da người sống động).
- **Chất liệu PBR**: `Patinated ancient bronze bell` (chuông đồng cổ đóng rỉ xanh), `Iridescent reptile scales` (vảy rắn ngũ sắc lấp lánh), `Flowing embroidered silk robes` (áo gấm thêu kim tuyến bay trong gió).

#### C. Kỹ Thuật Chuyển Cảnh Tu Tiên (Xianxia Transitions):
- `Ink Diffusion`: Vết mực loang phong cách thủy mặc cổ phong khi chuyển cảnh hư không.
- `Match Object`: Chuyển cảnh tương đồng hình thể (từ con ngươi Hứa Ứng sang mặt trăng máu).
- `Whip/Action Transition`: Chuyển cảnh theo đường kiếm chém rách không gian.
- `Occlusion/Mask`: Nhân vật lướt ngang che kín khung hình để mở ra chiến trường mới.

---

## 📋 5. BẢNG CHECKLIST TRƯỚC KHI BÀN GIAO MỖI CHƯƠNG

- [ ] **Nhân diện Hứa Ứng**: Đúng thiếu niên 16 tuổi, tóc búi đuôi ngựa dải lụa đen, áo lam xám bạc thắt lưng da?
- [ ] **Mỏ neo nhân vật mới**: Đã có file `.char.json` và ảnh mỏ neo trong `characters/anchors/` chưa?
- [ ] **Phong cách 3D Donghua**: Có truyền đủ `@Image2` (`comic_p1_chap407`) để khóa chất liệu Unreal Engine 5.5 không?
- [ ] **Không in số / Không bóng thoại**: Các panel có bị dính số (19, 20...), chữ hay bóng thoại tiếng Anh không?
- [ ] **Chất lượng 2K**: 5 sheet trong `comics/chuong_XXX/` đã qua bộ lọc `ultra_upscaler.py` đạt chuẩn 2K QHD chưa?
- [ ] **Viền khung 9:16**: 45 panels cắt ra có bị dính vệt viền phân cách không? (Khoảng co an toàn $\ge 10\text{px}$).
- [ ] **Khớp âm & hình CFR 25 FPS**: Video đã dùng cờ `fps=25` để không bao giờ lệch tiếng khi tua chưa?
- [ ] **Đồng bộ hệ thống**: Đã cập nhật `comics/manifest.json`, `index.html`, `checkpoint.json` và `video_viewer.html` chưa?

---
*Tài liệu này là Single Source of Truth (SSOT) cho toàn bộ quy trình sản xuất đa phương tiện của dự án.*

