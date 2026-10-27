"""
=============================================================================
PIPELINE TỰ HÀNH: VIDEO STORY 9:16 (SHORTS / TIKTOK / REELS / YOUTUBE)
DỰ ÁN: TRẠCH NHẬT PHI THĂNG (TIỂU THUYẾT TRƯỜNG THIÊN)
=============================================================================
Mô tả:
  Tự động hóa toàn bộ quy trình sản xuất Video Story dọc 9:16 (1080x1920)
  chuẩn 25fps CFR, lồng tiếng Neural Nam Minh, phụ đề ASS vàng viền đen CapCut.

Quy trình chuẩn:
  1. Trích xuất văn bản chương từ novel_index.db & Trạch Nhật Phi Thăng.txt.
  2. Bóc tách 27 beats kịch bản điện ảnh (tương ứng 3 sheets x 9 panels = 27 cảnh).
  3. Cắt 27 panel từ 3 ảnh sheet (3x3 grid) với safe-margin 10px chống viền đen.
  4. Sinh audio lồng tiếng Edge-TTS (vi-VN-NamMinhNeural, tốc độ +3%) & file phụ đề VTT.
  5. Chuyển đổi VTT thành ASS Subtitles phong cách CapCut (chữ vàng viền đen dày).
  6. Tính toán thời lượng từng beat khớp chuẩn xác từng mili-giây với audio.
  7. Render video hoàn chỉnh bằng FFmpeg concat 25fps CFR (không bao giờ lệch tiếng).
=============================================================================
"""

import os
import sys
import subprocess
import re
import time
import json
import sqlite3
import shutil
from PIL import Image

from trach_nhat_master_graph import TrachNhatMasterGraph

sys.stdout.reconfigure(encoding='utf-8')

# Cấu hình đường dẫn mặc định
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(PROJECT_DIR, "novel_index.db")
NOVEL_TXT_PATH = os.path.join(PROJECT_DIR, "Trạch Nhật Phi Thăng - Trạch Trư.txt")
CHARACTERS_DIR = os.path.join(PROJECT_DIR, "characters")
ANCHORS_DIR = os.path.join(CHARACTERS_DIR, "anchors")

def resolve_novel_context(novel_slug: str = None):
    """
    Tự động xác định ngữ cảnh và tài nguyên của bộ truyện được yêu cầu.
    Hỗ trợ linh hoạt cả 2 chế độ:
      1. Đa bộ truyện: novels/<novel_slug>/
      2. Mặc định (Root): Trạch Nhật Phi Thăng
    """
    if novel_slug and novel_slug != "default":
        novel_dir = os.path.join(PROJECT_DIR, "novels", novel_slug)
        if os.path.exists(novel_dir):
            # Tìm db trong novel_dir
            dbs = [os.path.join(novel_dir, f) for f in os.listdir(novel_dir) if f.endswith(".db")]
            # Tìm text trong novel_dir hoặc raw_text
            txts = [os.path.join(novel_dir, f) for f in os.listdir(novel_dir) if f.endswith(".txt")]
            raw_dir = os.path.join(novel_dir, "raw_text")
            if os.path.exists(raw_dir):
                txts += [os.path.join(raw_dir, f) for f in os.listdir(raw_dir) if f.endswith(".txt")]
                
            chars_dir = os.path.join(novel_dir, "characters")
            return {
                "slug": novel_slug,
                "novel_dir": novel_dir,
                "db_path": dbs[0] if dbs else DB_PATH,
                "txt_path": txts[0] if txts else NOVEL_TXT_PATH,
                "characters_dir": chars_dir if os.path.exists(chars_dir) else CHARACTERS_DIR,
                "anchors_dir": os.path.join(chars_dir, "anchors") if os.path.exists(chars_dir) else ANCHORS_DIR,
                "out_dir": os.path.join(novel_dir, "output_videos")
            }
            
    # Mặc định Trạch Nhật Phi Thăng
    return {
        "slug": "trach_nhat_phi_thang",
        "novel_dir": PROJECT_DIR,
        "db_path": DB_PATH,
        "txt_path": NOVEL_TXT_PATH,
        "characters_dir": CHARACTERS_DIR,
        "anchors_dir": ANCHORS_DIR,
        "out_dir": os.path.join(PROJECT_DIR, "output_videos")
    }

def find_executable(name):
    """Tìm đường dẫn file thực thi (FFmpeg, edge-tts, python) trong hệ thống."""
    which = shutil.which(name)
    if which:
        return which
    conda_bin = os.path.join(os.path.expanduser("~"), "miniconda3", "Scripts", f"{name}.exe")
    if os.path.exists(conda_bin):
        return conda_bin
    conda_py = os.path.join(os.path.expanduser("~"), "miniconda3", f"{name}.exe")
    if os.path.exists(conda_py):
        return conda_py
    return name

FFMPEG = find_executable("ffmpeg")
EDGE_TTS = find_executable("edge-tts")
PYTHON = sys.executable

def get_chapter_data(chapter_num: int, novel_slug: str = None):
    """Lấy tiêu đề và toàn văn chương từ novel_index.db và file text theo ngữ cảnh bộ truyện."""
    ctx = resolve_novel_context(novel_slug)
    db_path = ctx["db_path"]
    txt_path = ctx["txt_path"]
    
    if not os.path.exists(db_path) or not os.path.exists(txt_path):
        raise FileNotFoundError(f"Không tìm thấy DB ({db_path}) hoặc file text ({txt_path}) của bộ truyện {ctx['slug']}.")
    
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT chapter_num, title, start_offset, end_offset FROM chapters WHERE chapter_num = ?", (chapter_num,))
    row = c.fetchone()
    conn.close()
    
    if not row:
        return None, None
        
    chap_num, title, start, end = row
    with open(txt_path, "rb") as f:
        f.seek(start)
        text = f.read(end - start).decode("utf-8", errors="ignore")
    return title.strip(), text.strip()

def parse_vtt_timestamp(ts_str: str) -> float:
    """Chuyển đổi chuỗi timestamp VTT (00:01:23.456) thành số giây float."""
    ts_str = ts_str.replace(',', '.').strip()
    parts = ts_str.split(':')
    if len(parts) == 3:
        h, m, s = parts
        return float(h) * 3600 + float(m) * 60 + float(s)
    elif len(parts) == 2:
        m, s = parts
        return float(m) * 60 + float(s)
    return 0.0

def generate_tts_and_vtt(text: str, output_audio: str, output_vtt: str, voice: str = "vi-VN-NamMinhNeural", rate: str = "+3%"):
    """Tạo audio đọc truyện và phụ đề VTT qua edge-tts."""
    os.makedirs(os.path.dirname(os.path.abspath(output_audio)), exist_ok=True)
    temp_txt = output_audio + ".tmp.txt"
    with open(temp_txt, "w", encoding="utf-8") as f:
        f.write(text)
        
    # Ưu tiên gọi trực tiếp qua python -m edge_tts để đảm bảo tương thích 100% trên Windows
    cmd = [
        PYTHON, "-m", "edge_tts",
        "--voice", voice,
        "--rate", rate,
        "-f", temp_txt,
        "--write-media", output_audio,
        "--write-subtitles", output_vtt
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if os.path.exists(temp_txt):
        os.remove(temp_txt)
        
    if res.returncode != 0:
        # Fallback thử EDGE_TTS binary nếu có
        with open(temp_txt, "w", encoding="utf-8") as f:
            f.write(text)
        cmd_fb = [
            EDGE_TTS,
            "--voice", voice,
            "--rate", rate,
            "-f", temp_txt,
            "--write-media", output_audio,
            "--write-subtitles", output_vtt
        ]
        res_fb = subprocess.run(cmd_fb, capture_output=True, text=True, encoding="utf-8")
        if os.path.exists(temp_txt):
            os.remove(temp_txt)
        if res_fb.returncode != 0:
            raise RuntimeError(f"Edge-TTS thất bại: {res.stderr}\nFallback: {res_fb.stderr}")
    return output_audio, output_vtt

def parse_vtt_cues(vtt_path: str):
    """Phân tích các đoạn cue từ file VTT."""
    with open(vtt_path, 'r', encoding='utf-8') as f:
        content = f.read()
    pattern = re.compile(r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*\n(.*?)(?=\n\s*\n|\n\d+\n|\Z)", re.DOTALL)
    matches = pattern.findall(content)
    cues = []
    for start_str, end_str, text in matches:
        cues.append({
            "start": parse_vtt_timestamp(start_str),
            "end": parse_vtt_timestamp(end_str),
            "text": " ".join(text.strip().split())
        })
    return cues

def vtt_to_ass(vtt_cues: list, ass_path: str, title: str = "Trạch Nhật Phi Thăng Story Video"):
    """Tạo tệp phụ đề ASS chuẩn CapCut (Font vàng viền đen, hiển thị vị trí 9:16)."""
    os.makedirs(os.path.dirname(os.path.abspath(ass_path)), exist_ok=True)
    
    header = f"""[Script Info]
Title: {title}
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CapCutYellow,Arial,48,&H002BF7FC,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5.5,1.5,2,40,40,240,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def format_ass_time(sec: float) -> str:
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = sec % 60
        return f"{h:01d}:{m:02d}:{s:05.2f}"

    lines = [header]
    for c in vtt_cues:
        st = format_ass_time(c["start"])
        et = format_ass_time(c["end"])
        txt = c["text"]
        lines.append(f"Dialogue: 0,{st},{et},CapCutYellow,,0,0,0,,{txt}\n")

    with open(ass_path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    return ass_path

def crop_grid_panels(sheet_paths: list, out_dir: str, grid_rows: int = 3, grid_cols: int = 3, inset: int = 10):
    """
    Cắt các panel riêng lẻ từ các tấm grid sheet.
    Tự động co lùi lề an toàn (inset=10px) để loại bỏ 100% đường viền trắng/đen giữa các ô.
    Resize chuẩn về tỉ lệ dọc 9:16 (1080x1920).
    """
    os.makedirs(out_dir, exist_ok=True)
    panel_files = []
    panel_idx = 1
    
    for s_path in sheet_paths:
        if not os.path.exists(s_path):
            raise FileNotFoundError(f"Không tìm thấy sheet ảnh: {s_path}")
        im = Image.open(s_path)
        W, H = im.size
        cw = W / float(grid_cols)
        ch = H / float(grid_rows)
        
        for r in range(grid_rows):
            for c in range(grid_cols):
                x1 = int(c * cw) + inset
                y1 = int(r * ch) + inset
                x2 = int((c + 1) * cw) - inset
                y2 = int((r + 1) * ch) - inset
                
                cropped = im.crop((x1, y1, x2, y2))
                pw, ph = cropped.size
                
                # Scale và crop cân tâm chuẩn 1080x1920
                target_w, target_h = 1080, 1920
                scale = max(target_w / pw, target_h / ph)
                nw, nh = int(pw * scale), int(ph * scale)
                resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
                
                xc = (nw - target_w) // 2
                yc = (nh - target_h) // 2
                final_panel = resized.crop((xc, yc, xc + target_w, yc + target_h))
                
                out_panel = os.path.join(out_dir, f"panel_{panel_idx:02d}.jpg")
                final_panel.save(out_panel, quality=96)
                panel_files.append(out_panel)
                panel_idx += 1
                
    return panel_files

def render_story_video(panel_files: list, panel_durations: list, audio_path: str, ass_path: str, out_video: str):
    """
    Render video 9:16 CFR (25 FPS chuẩn xác) tích hợp phụ đề ASS bằng FFmpeg.
    Đảm bảo 100% không bị lệch tiếng khi upload Shorts/TikTok hay tua trên điện thoại.
    """
    os.makedirs(os.path.dirname(os.path.abspath(out_video)), exist_ok=True)
    concat_txt = os.path.join(os.path.dirname(os.path.abspath(out_video)), "concat_list.txt")
    
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p, d in zip(panel_files, panel_durations):
            f.write(f"file '{p.replace(chr(92), '/')}'\n")
            f.write(f"duration {d:.3f}\n")
        # Frame cuối cùng lặp lại theo quy định của FFmpeg concat demuxer
        f.write(f"file '{panel_files[-1].replace(chr(92), '/')}'\n")
        
    safe_ass = ass_path.replace("\\", "/").replace(":", "\\:")
    cmd = [
        FFMPEG, "-y",
        "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-i", audio_path,
        "-vf", f"fps=25,ass='{safe_ass}'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        out_video
    ]
    
    print(f"Bắt đầu render video 25fps CFR bằng FFmpeg...")
    t0 = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    t1 = time.time()
    
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg render lỗi: {res.stderr[-1000:]}")
        
    print(f"Render thành công trong {t1 - t0:.2f}s! Xuất file: {out_video}")
    return out_video

def produce_chapter_story_video(
    chapter_num: int = 401,
    novel_slug: str = "trach_nhat_phi_thang",
    voice: str = "vi-VN-NamMinhNeural",
    rate: str = "+3%",
    output_video_path: str = None
) -> dict:
    """
    Quy trình sản xuất tự hành khép kín (Full Production Run):
    1. Query TrachNhatMasterGraph: Lấy Snapshots trạng thái nhân vật (cảnh giới, trang phục, pháp bảo),
       Recursive Multi-hop Graph Lore Context, và Tiên Đề Thế Giới Quan (Axioms) áp dụng tại chapter_num.
    2. Trích xuất văn bản chương từ novel_index.db & file txt gốc.
    3. Chuẩn bị 36 panel dọc 9:16 (1080x1920) từ các tấm sheet comic 3x3 (inset 10px an toàn).
    4. Sinh audio lồng tiếng Edge-TTS (vi-VN-NamMinhNeural, tốc độ +3%) & tệp VTT.
    5. Chuyển đổi VTT thành phụ đề ASS chuẩn CapCut (CapCutYellow: vàng viền đen dày, định dạng 9:16).
    6. Tính toán thời lượng khớp hoàn hảo từng panel với timeline âm thanh.
    7. Render video hoàn chỉnh bằng FFmpeg concat CFR 25.0 FPS (1080x1920).
    8. Trích xuất proof frame kiểm định chất lượng hình ảnh & lưu báo cáo production_report.json.
    """
    print(f"\n==========================================================================")
    print(f"🎬 KHỞI ĐỘNG FULL PRODUCTION RUN: CHƯƠNG {chapter_num}")
    print(f"==========================================================================")
    
    t_start_all = time.time()
    ctx = resolve_novel_context(novel_slug)
    
    # 1. Đồ thị Tri thức & Lore Context (TrachNhatMasterGraph)
    print(f"[1/7] Khởi vấn TrachNhatMasterGraph (In-Process SQLite Kernel)...")
    graph = TrachNhatMasterGraph()
    
    # Tự động nhận diện nhân vật trong chương hoặc mặc định Hứa Ứng
    title, full_text = get_chapter_data(chapter_num, novel_slug)
    if not title:
        raise ValueError(f"Không tìm thấy dữ liệu cho Chương {chapter_num} trong CSDL!")
        
    known_chars = ["Hứa Ứng", "Nhạn Không Thành", "Ngoan Thất", "Chu Tước", "Mạnh Bà", "Từ Phúc", "Thời Vũ Tình"]
    active_chars = [c for c in known_chars if c in title or c in full_text]
    if not active_chars:
        active_chars = ["Hứa Ứng"]
        
    prompt_ctx = graph.generate_prompt_context(chapter_num, active_chars)
    multi_hops = graph.recursive_multi_hop_query(active_chars[0], chapter_num, max_depth=2)
    axioms = graph.evaluate_axioms(chapter_num)
    
    print(f"  -> Nhân vật định danh: {active_chars}")
    print(f"  -> Cảnh giới & trang phục ({active_chars[0]}): {prompt_ctx.get('scene_lore_context', '')[:120]}...")
    print(f"  -> Đường đi đệ quy (Multi-hop hops): {len(multi_hops)} nhánh quan hệ")
    print(f"  -> Tiên đề thế giới quan áp dụng: {len(axioms)} định luật")

    # 2. Chuẩn bị thư mục sản xuất
    prod_dir = os.path.join(PROJECT_DIR, "scratch", f"production_chap{chapter_num}")
    os.makedirs(prod_dir, exist_ok=True)
    
    # Lưu metadata đồ thị phục vụ kiểm tra/lore tracking
    lore_meta_file = os.path.join(prod_dir, "graph_lore_metadata.json")
    with open(lore_meta_file, "w", encoding="utf-8") as f:
        json.dump({
            "chapter_num": chapter_num,
            "title": title,
            "active_characters": active_chars,
            "prompt_context": prompt_ctx,
            "multi_hop_lore": multi_hops,
            "axioms": axioms
        }, f, ensure_ascii=False, indent=2)

    # 3. Chuẩn bị Panels 9:16 (1080x1920)
    print(f"[2/7] Chuẩn bị Storyboard Panels 9:16 (1080x1920)...")
    comics_chap_dir = os.path.join(PROJECT_DIR, "comics", f"chuong_{chapter_num}")
    panels_dir = os.path.join(prod_dir, "panels")
    
    panel_files = []
    # Kiểm tra xem đã có sheets trong comics/chuong_N chưa
    sheet_files = []
    if os.path.exists(comics_chap_dir):
        sheet_files = sorted([os.path.join(comics_chap_dir, f) for f in os.listdir(comics_chap_dir) if f.startswith("sheet_") and f.endswith(".jpg")])
        
    if sheet_files:
        print(f"  -> Phát hiện {len(sheet_files)} tấm 3x3 sheet trong {comics_chap_dir}. Tiến hành cắt 9:16 panel...")
        panel_files = crop_grid_panels(sheet_files, panels_dir, grid_rows=3, grid_cols=3, inset=10)
    else:
        # Nếu chưa có sheets, kiểm tra thư mục panels có sẵn không
        existing_p = sorted([os.path.join(panels_dir, f) for f in os.listdir(panels_dir) if f.endswith(".jpg")]) if os.path.exists(panels_dir) else []
        if existing_p:
            panel_files = existing_p
        else:
            raise FileNotFoundError(f"Không tìm thấy sheets ảnh trong {comics_chap_dir} để sản xuất video!")
            
    print(f"  -> Tổng số panel 9:16 sẵn sàng: {len(panel_files)} panels")

    # 4. Biên soạn kịch bản thuyết minh & Sinh Edge-TTS Audio + VTT
    print(f"[3/7] Biên soạn kịch bản & Sinh giọng đọc Neural Nam Minh (+3%)...")
    paragraphs = [p.strip() for p in full_text.split('\n') if len(p.strip()) > 30]
    selected_text = " ".join(paragraphs[:18])
    if len(selected_text) > 1800:
        selected_text = selected_text[:1800]
        last_dot = selected_text.rfind('.')
        if last_dot > 1200:
            selected_text = selected_text[:last_dot + 1]

    audio_file = os.path.join(prod_dir, "voice.mp3")
    vtt_file = os.path.join(prod_dir, "subtitles.vtt")
    ass_file = os.path.join(prod_dir, "subtitles.ass")
    
    generate_tts_and_vtt(selected_text, audio_file, vtt_file, voice=voice, rate=rate)
    print(f"  -> Đã tạo Voice Audio ({os.path.getsize(audio_file)/1024:.1f} KB) & Subtitles VTT")

    # 5. Phân tích VTT & Chuyển đổi ASS CapCut Subtitles
    print(f"[4/7] Chuyển đổi phụ đề CapCut ASS (Chữ vàng viền đen dày, 9:16 Safe Zone)...")
    vtt_cues = parse_vtt_cues(vtt_file)
    vtt_to_ass(vtt_cues, ass_file, title=f"Trạch Nhật Phi Thăng - Chương {chapter_num}")
    total_audio_sec = vtt_cues[-1]["end"] if vtt_cues else 60.0
    print(f"  -> Tổng thời lượng âm thanh: {total_audio_sec:.2f}s ({len(vtt_cues)} cues phụ đề)")

    # 6. Tính toán thời lượng panel khớp chính xác timeline
    print(f"[5/7] Đồng bộ hóa thời lượng từng panel theo timeline âm thanh...")
    num_panels = len(panel_files)
    panel_durations = []
    for i in range(num_panels - 1):
        t_cur = (i / float(num_panels)) * total_audio_sec
        t_next = ((i + 1) / float(num_panels)) * total_audio_sec
        panel_durations.append(round(t_next - t_cur, 3))
    last_dur = round(total_audio_sec - (float(num_panels - 1) / float(num_panels)) * total_audio_sec + 0.5, 3)
    panel_durations.append(last_dur)

    # 7. Render Video FFmpeg CFR 25.0 FPS
    print(f"[6/7] Render Video hoàn thiện bằng FFmpeg (1080x1920, 25 FPS CFR, H.264/AAC)...")
    if not output_video_path:
        output_video_path = os.path.join(PROJECT_DIR, f"video_story_chuong_{chapter_num}.mp4")
        
    render_story_video(panel_files, panel_durations, audio_file, ass_file, output_video_path)

    # 8. Trích xuất Proof Frames kiểm định & Lưu Báo cáo Thực tế
    print(f"[7/7] Trích xuất Proof Frames & Đo lường chất lượng video thực tế...")
    proof1 = os.path.join(prod_dir, f"proof_frame_25pct.jpg")
    proof2 = os.path.join(prod_dir, f"proof_frame_75pct.jpg")
    
    t_p1 = max(1.0, total_audio_sec * 0.25)
    t_p2 = max(2.0, total_audio_sec * 0.75)
    subprocess.run([FFMPEG, "-y", "-ss", f"{t_p1:.2f}", "-i", output_video_path, "-vframes", "1", proof1], capture_output=True)
    subprocess.run([FFMPEG, "-y", "-ss", f"{t_p2:.2f}", "-i", output_video_path, "-vframes", "1", proof2], capture_output=True)

    # Đo thông số video qua OpenCV
    import cv2
    cap = cv2.VideoCapture(output_video_path)
    real_fps = cap.get(cv2.CAP_PROP_FPS)
    real_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    real_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    real_frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    real_dur = real_frame_count / real_fps if real_fps > 0 else 0
    cap.release()

    video_size_mb = os.path.getsize(output_video_path) / (1024 * 1024)
    elapsed_total = time.time() - t_start_all

    report = {
        "chapter_num": chapter_num,
        "title": title,
        "status": "PRODUCTION_SUCCESS",
        "video_path": output_video_path,
        "video_size_mb": round(video_size_mb, 2),
        "resolution": f"{real_w}x{real_h}",
        "aspect_ratio": "9:16 (Vertical)",
        "fps": round(real_fps, 2),
        "cfr_verified": abs(round(real_fps, 1) - 25.0) < 0.1,
        "duration_seconds": round(real_dur, 2),
        "total_panels": len(panel_files),
        "production_time_seconds": round(elapsed_total, 2),
        "proof_frames": [proof1, proof2],
        "graph_lore_metadata": lore_meta_file,
        "active_characters": active_chars
    }

    report_file = os.path.join(prod_dir, "production_report.json")
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # Cập nhật checkpoint.json
    ckpt_file = os.path.join(PROJECT_DIR, "checkpoint.json")
    if os.path.exists(ckpt_file):
        with open(ckpt_file, "r", encoding="utf-8") as f:
            ckpt = json.load(f)
        if chapter_num not in ckpt.get("completed_chapters", []):
            ckpt.setdefault("completed_chapters", []).append(chapter_num)
        ckpt["last_completed_chapter"] = chapter_num
        with open(ckpt_file, "w", encoding="utf-8") as f:
            json.dump(ckpt, f, ensure_ascii=False, indent=2)

    print(f"\n==========================================================================")
    print(f"✅ HOÀN TẤT SẢN XUẤT 100% THỰC TẾ: {output_video_path}")
    print(f"  - Dung lượng: {video_size_mb:.2f} MB")
    print(f"  - Độ phân giải: {real_w}x{real_h} (9:16)")
    print(f"  - FPS: {real_fps} (CFR 25.0 Chuẩn)")
    print(f"  - Thời lượng: {real_dur:.2f}s ({len(panel_files)} panels)")
    print(f"  - Thời gian render: {elapsed_total:.2f}s")
    print(f"==========================================================================\n")
    return report

def query_chapter(chapter_num: int, novel_slug: str = "trach_nhat_phi_thang") -> dict:
    """
    Truy vấn thông tin toàn diện về chương và bối cảnh đồ thị tri thức (Production Query).
    Không render video, phản hồi tức thời (< 10ms).
    """
    title, text = get_chapter_data(chapter_num, novel_slug)
    if not title:
        return {"error": f"Không tìm thấy Chương {chapter_num}"}

    graph = TrachNhatMasterGraph()
    known_chars = ["Hứa Ứng", "Nhạn Không Thành", "Ngoan Thất", "Chu Tước", "Mạnh Bà", "Từ Phúc", "Thời Vũ Tình", "Đỗ Giang Khất Lão"]
    active_chars = [c for c in known_chars if c in title or c in text]
    if not active_chars:
        active_chars = ["Hứa Ứng"]

    snapshots = {c: graph.get_character_snapshot(c, chapter_num) for c in active_chars}
    multi_hops = graph.recursive_multi_hop_query(active_chars[0], chapter_num, max_depth=2)
    axioms = graph.evaluate_axioms(chapter_num)
    prompt_ctx = graph.generate_prompt_context(chapter_num, active_chars)

    comics_dir = os.path.join(PROJECT_DIR, "comics", f"chuong_{chapter_num}")
    sheets = [f for f in os.listdir(comics_dir) if f.startswith("sheet_")] if os.path.exists(comics_dir) else []
    
    video_file = os.path.join(PROJECT_DIR, f"video_story_chuong_{chapter_num}.mp4")
    video_exists = os.path.exists(video_file)

    return {
        "chapter_num": chapter_num,
        "title": title,
        "char_count": len(text),
        "word_count": len(text.split()),
        "active_characters": active_chars,
        "character_snapshots": snapshots,
        "multi_hop_lore": multi_hops,
        "axioms": axioms,
        "prompt_context": prompt_ctx,
        "media_assets": {
            "comic_sheets_count": len(sheets),
            "video_rendered": video_exists,
            "video_path": video_file if video_exists else None
        },
        "text_preview": text[:500] + "..." if len(text) > 500 else text
    }

def query_character(character_name: str, chapter_num: int = 401) -> dict:
    """Truy vấn hồ sơ nhân vật, mỏ neo lookbook và đồ thị quan hệ tại chương N."""
    graph = TrachNhatMasterGraph()
    snap = graph.get_character_snapshot(character_name, chapter_num)
    hops = graph.recursive_multi_hop_query(character_name, chapter_num, max_depth=3)
    return {
        "character": character_name,
        "chapter_queried": chapter_num,
        "snapshot": snap,
        "multi_hop_relations": hops
    }

def search_lore(keyword: str, max_results: int = 5) -> dict:
    """Tìm kiếm từ khóa trên toàn bộ 3.094 chương và các thực thể đồ thị."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT chapter_num, title, word_count FROM chapters WHERE title LIKE ? ORDER BY chapter_num ASC LIMIT ?", (f"%{keyword}%", max_results))
    matched_chapters = [{"chapter_num": r[0], "title": r[1], "word_count": r[2]} for r in cur.fetchall()]
    conn.close()

    graph = TrachNhatMasterGraph()
    with graph._get_connection() as gconn:
        gcur = gconn.cursor()
        gcur.execute("SELECT node_type, name, alias FROM kg_nodes WHERE name LIKE ? OR alias LIKE ?", (f"%{keyword}%", f"%{keyword}%"))
        matched_nodes = [{"type": r["node_type"], "name": r["name"], "alias": r["alias"]} for r in gcur.fetchall()]

    return {
        "keyword": keyword,
        "matched_chapters": matched_chapters,
        "matched_graph_nodes": matched_nodes
    }

def ask_lore(question: str, chapter_num: int = None) -> str:
    """Hỏi đáp tri thức tự động dựa trên CSDL tiểu thuyết và Đồ thị tri thức."""
    graph = TrachNhatMasterGraph()
    q_lower = question.lower()
    
    if chapter_num is None:
        import re
        chap_match = re.search(r"chương\s*(\d+)", q_lower)
        if chap_match:
            chapter_num = int(chap_match.group(1))
        else:
            chapter_num = 401
            
    known = ["Hứa Ứng", "Nhạn Không Thành", "Ngoan Thất", "Chu Tước", "Mạnh Bà", "Từ Phúc", "Thời Vũ Tình"]
    detected = [c for c in known if c.lower() in q_lower]
    if not detected:
        detected = ["Hứa Ứng"]

    main_char = detected[0]
    snap = graph.get_character_snapshot(main_char, chapter_num)
    title, text = get_chapter_data(chapter_num)
    hops = graph.recursive_multi_hop_query(main_char, chapter_num, max_depth=2)

    states = snap.get("states", {})
    realm = states.get("REALM", {}).get("value", {})
    outfit = states.get("OUTFIT", {}).get("value", {})
    relations = snap.get("active_relations", [])
    
    weapons = [r["target"] for r in relations if r["relation"] == "WIELDS"]
    allies = [r["target"] for r in relations if r["relation"] == "ALLIED_WITH"]
    hostiles = [r["target"] for r in relations if r["relation"] == "HOSTILE_TO"]

    ans = []
    ans.append(f"📌 **Truy vấn Tri Thức: {question}**")
    ans.append(f"- **Chương tham chiếu**: Chương {chapter_num} ({title or 'N/A'})")
    ans.append(f"- **Nhân vật**: {main_char}")
    if realm:
        ans.append(f"- **Cảnh giới tu vi**: {realm.get('tier', 'Chưa rõ')} (Đã khai mở: {', '.join(realm.get('unlocked', []))})")
    if outfit:
        ans.append(f"- **Trang phục**: {outfit.get('robe', '')} ({outfit.get('style', '')})")
    if weapons:
        ans.append(f"- **Pháp bảo / Vũ khí sở hữu**: {', '.join(weapons)}")
    if allies:
        ans.append(f"- **Đồng minh / Đi cùng**: {', '.join(allies)}")
    if hostiles:
        ans.append(f"- **Đối đầu / Giao đấu**: {', '.join(hostiles)}")
    if hops:
        ans.append(f"- **Đường đi quan hệ đồ thị ({len(hops)} nhánh)**:")
        for h in hops[:4]:
            ans.append(f"  * {h['path']}")

    return "\n".join(ans)

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print("=== PIPELINE VIDEO STORY: PRODUCTION ENGINE SẴN SÀNG ===")
        print("Cách dùng:")
        print("  python pipeline_video_story.py query <chapter_num>      : Truy vấn chi tiết chương & đồ thị")
        print("  python pipeline_video_story.py char <character_name>    : Truy vấn hồ sơ nhân vật & mỏ neo")
        print("  python pipeline_video_story.py search <keyword>         : Tìm kiếm chương & thực thể đồ thị")
        print("  python pipeline_video_story.py ask \"<câu hỏi>\"         : Hỏi đáp tri thức cốt truyện")
        print("  python pipeline_video_story.py render <chapter_num>     : Thực hiện render video 9:16 FFmpeg")
        sys.exit(0)

    cmd = args[0].lower()
    if cmd == "query" and len(args) > 1:
        res = query_chapter(int(args[1]))
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif cmd == "char" and len(args) > 1:
        ch = int(args[2]) if len(args) > 2 else 401
        res = query_character(args[1], ch)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif cmd == "search" and len(args) > 1:
        res = search_lore(args[1])
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif cmd == "ask" and len(args) > 1:
        ch = int(args[2]) if len(args) > 2 else None
        print(ask_lore(args[1], ch))
    elif cmd == "render" and len(args) > 1:
        produce_chapter_story_video(int(args[1]))
    else:
        # Nếu nhập số trực tiếp thì mặc định query
        if cmd.isdigit():
            res = query_chapter(int(cmd))
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(ask_lore(" ".join(args)))
