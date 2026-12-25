import io
import re
import unicodedata
from typing import List, Dict, Any
from openpyxl import Workbook, load_workbook


def slugify_vn(text: str) -> str:
    """Chuyển 'Trần Gia Bảo' -> 'TranGiaBao' để đặt tên file ảnh trong .zip không lỗi."""
    text = text.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    words = re.findall(r"[A-Za-z0-9]+", text)
    return "".join(w.capitalize() for w in words) or "HocVien"


def _parse_score_strict(val: Any, row_num: int, student_name: str, col_label: str) -> float:
    raw = "" if val is None else str(val).strip()
    if raw == "":
        raise ValueError(f"Dòng {row_num} ({student_name}): đang thiếu điểm ở cột '{col_label}'.")
    try:
        score = float(raw.replace(",", "."))
    except ValueError:
        raise ValueError(f"Dòng {row_num} ({student_name}): điểm cột '{col_label}' không hợp lệ ('{raw}'). Chỉ nhập số từ 0 đến 10.")
    if score < 0.0 or score > 10.0:
        raise ValueError(f"Dòng {row_num} ({student_name}): điểm cột '{col_label}' là {raw} (phải nằm trong khoảng 0 đến 10).")
    return round(score, 2)


def _is_stt_header(cell: Any) -> bool:
    s = str(cell or "").strip().lower()
    return s in ("stt", "#", "no", "no.", "tt", "số tt", "so tt")


def _is_header_name(cell: Any) -> bool:
    s = str(cell or "").strip().lower()
    return any(k in s for k in ["họ tên", "ho ten", "tên bé", "ten be", "học viên", "hoc vien", "học sinh", "hoc sinh", "name"])


def parse_excel_bytes(file_bytes: bytes, skill_labels: List[str] = None) -> List[Dict[str, Any]]:
    labels = skill_labels or ["Kỹ năng 1", "Kỹ năng 2", "Kỹ năng 3", "Kỹ năng 4"]
    wb = load_workbook(io.BytesIO(file_bytes), data_only=True)
    ws = wb.active

    all_rows = [list(r) for r in ws.iter_rows(values_only=True) if r and any(c is not None and str(c).strip() != "" for c in r)]
    if not all_rows:
        return []

    has_stt_col = False
    start_idx = 0
    first_row = all_rows[0]
    if _is_stt_header(first_row[0]):
        has_stt_col = True
        start_idx = 1
    elif _is_header_name(first_row[0]):
        start_idx = 1
    elif len(first_row) >= 8 and re.fullmatch(r"\d+", str(first_row[0] or "").strip()) and not re.fullmatch(r"\d+", str(first_row[1] or "").strip()):
        has_stt_col = True

    students = []
    for idx, row in enumerate(all_rows[start_idx:], start=1):
        cols = row[1:] if has_stt_col else row
        if not cols or cols[0] is None or not str(cols[0]).strip():
            continue
        name = str(cols[0]).strip()
        attendance = str(cols[1]).strip() if len(cols) > 1 and cols[1] is not None else ""
        if not attendance:
            raise ValueError(f"Dòng {idx} ({name}): đang thiếu thông tin chuyên cần (ví dụ 8/8 hoặc 1/1).")

        scores = [
            _parse_score_strict(cols[2] if len(cols) > 2 else None, idx, name, labels[0]),
            _parse_score_strict(cols[3] if len(cols) > 3 else None, idx, name, labels[1]),
            _parse_score_strict(cols[4] if len(cols) > 4 else None, idx, name, labels[2]),
            _parse_score_strict(cols[5] if len(cols) > 5 else None, idx, name, labels[3]),
        ]
        raw_note = str(cols[6]).strip() if len(cols) > 6 and cols[6] is not None else ""
        students.append({
            "id": f"st_{idx:02d}",
            "name": name,
            "attendance": attendance,
            "scores": scores,
            "raw_note": raw_note,
        })
    return students


def parse_pasted_text(tsv_text: str, skill_labels: List[str] = None) -> List[Dict[str, Any]]:
    labels = skill_labels or ["Kỹ năng 1", "Kỹ năng 2", "Kỹ năng 3", "Kỹ năng 4"]
    raw_lines = [line for line in tsv_text.strip().splitlines() if line.strip()]
    if not raw_lines:
        return []

    parsed_rows = [line.split("\t") if "\t" in line else line.split("|") for line in raw_lines]
    has_stt_col = False
    start_idx = 0
    first_cols = parsed_rows[0]

    if first_cols and _is_stt_header(first_cols[0]):
        has_stt_col = True
        start_idx = 1
    elif first_cols and _is_header_name(first_cols[0]):
        start_idx = 1
    elif len(first_cols) >= 8 and re.fullmatch(r"\d+", first_cols[0].strip()) and not re.fullmatch(r"\d+", first_cols[1].strip()):
        has_stt_col = True

    students = []
    idx = 0
    for cols in parsed_rows[start_idx:]:
        row = cols[1:] if has_stt_col else cols
        if len(row) < 2:
            continue
        name = row[0].strip()
        if not name:
            continue
        idx += 1
        attendance = row[1].strip() if len(row) > 1 else ""
        if not attendance:
            raise ValueError(f"Dòng {idx} ({name}): đang thiếu thông tin chuyên cần (ví dụ 8/8 hoặc 1/1).")

        scores = [
            _parse_score_strict(row[2] if len(row) > 2 else "", idx, name, labels[0]),
            _parse_score_strict(row[3] if len(row) > 3 else "", idx, name, labels[1]),
            _parse_score_strict(row[4] if len(row) > 4 else "", idx, name, labels[2]),
            _parse_score_strict(row[5] if len(row) > 5 else "", idx, name, labels[3]),
        ]
        raw_note = row[6].strip() if len(row) > 6 else ""
        students.append({
            "id": f"st_{idx:02d}",
            "name": name,
            "attendance": attendance,
            "scores": scores,
            "raw_note": raw_note,
        })
    return students


def build_sample_excel(domain: str = "stem", sub_language: str = "") -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "DanhSachLop"

    if domain in ("language", "english"):
        lang = sub_language or "Tiếng Anh"
        headers = ["Tên học viên", "Chuyên cần", "Nghe", "Nói", "Đọc", "Viết", f"Ghi chú nhanh ({lang})"]
        rows = [
            ["Nguyễn Minh Anh (Bống)", "8/8", 8.5, 7.5, 9.0, 8.0, f"nhớ từ vựng {lang} nhanh, phát âm tiến bộ rõ, còn hơi ngại nói trước lớp"],
            ["Lê Hoàng Nam", "7/8", 9.0, 9.0, 8.0, 7.0, "phản xạ giao tiếp tự nhiên, hay xung phong, cần soát kỹ lỗi ngữ pháp khi viết"],
            ["Phạm Bảo Ngọc", "8/8", 8.0, 8.5, 8.5, 8.5, "học đều 4 kỹ năng, chăm chỉ làm bài tập, cần luyện thêm ngữ điệu câu dài"],
            ["Trần Đức Khôi", "6/8", 7.5, 7.0, 7.5, 7.0, "vắng 2 buổi đầu nên hơi hụt từ mới, mấy buổi cuối bắt nhịp lại rất tốt"],
            ["Võ Thảo Vy", "8/8", 9.5, 8.5, 9.0, 8.5, "nghe hiểu xuất sắc, thích đóng vai hội thoại, có tố chất dẫn nhóm"],
        ]
    elif domain == "tutoring":
        headers = ["Tên học viên", "Chuyên cần", "Nắm kiến thức", "Vận dụng", "Trình bày bài", "Tự giác", "Ghi chú nhanh của giáo viên"]
        rows = [
            ["Nguyễn Gia Huy", "8/8", 8.5, 8.0, 7.5, 9.0, "hiểu chắc dạng toán phân số, làm bài cẩn thận, cần trình bày sạch rõ các bước hơn"],
            ["Trần Ngọc Diệp", "8/8", 9.0, 9.0, 8.5, 8.5, "tư duy nhanh, tự giải được bài nâng cao, đôi khi đọc lướt đề hơi vội"],
            ["Lê Minh Triết", "7/8", 7.5, 7.0, 8.0, 7.5, "nắm công thức cơ bản tốt, gặp bài toán lời văn còn hơi lúng túng bước tóm tắt"],
            ["Phạm Khánh An", "8/8", 8.0, 8.5, 9.0, 9.0, "chữ viết đẹp, làm đủ bài tập về nhà, chủ động hỏi khi chưa hiểu bài"],
            ["Đỗ Hoàng Bách", "6/8", 7.5, 7.5, 7.0, 7.5, "tiếp thu nhanh nhưng hơi mất tập trung cuối buổi, đang rèn chia nhỏ mục tiêu làm bài"],
        ]
    elif domain == "art":
        headers = ["Tên học viên", "Chuyên cần", "Bố cục tranh", "Màu sắc", "Kỹ thuật nét", "Sáng tạo", "Ghi chú nhanh của giáo viên"]
        rows = [
            ["Nguyễn Bảo Trâm", "8/8", 8.5, 9.5, 8.0, 9.0, "cảm thụ màu sắc tinh tế, hay phối gam màu ấm rất sinh động, cần tự tin đi nét dứt khoát hơn"],
            ["Trần Nhật Minh", "7/8", 9.0, 8.0, 8.5, 9.5, "ý tưởng vẽ nhân vật và bối cảnh cực kỳ phong phú, hơi vội ở bước tô nền cuối giờ"],
            ["Lê Thảo Nhi", "8/8", 8.0, 8.5, 9.0, 8.0, "đi nét chì và viền rất đều tay, kiên nhẫn hoàn thiện chi tiết nhỏ"],
            ["Phạm Gia Khánh", "6/8", 7.5, 8.0, 7.5, 8.5, "thích vẽ chủ đề động vật và xe cộ, cần canh tỷ lệ mảng chính phụ cân đối hơn"],
            ["Võ Ngọc Hân", "8/8", 9.0, 9.0, 8.5, 9.0, "hoàn thành tranh đúng tiến độ, biết lắng nghe góp ý và chỉnh sửa ánh sáng rất tốt"],
        ]
    elif domain == "music":
        headers = ["Tên học viên", "Chuyên cần", "Kỹ thuật", "Cảm âm & Nhịp", "Tập trung", "Biểu cảm", "Ghi chú nhanh của giáo viên"]
        rows = [
            ["Lê Quỳnh Chi", "8/8", 8.5, 9.0, 8.5, 9.0, "giữ nhịp vững, chuyển hợp âm mượt, cần giữ cổ tay thả lỏng hơn ở đoạn nhanh"],
            ["Nguyễn Anh Khoa", "7/8", 8.0, 8.5, 7.5, 8.0, "nhớ giai điệu rất nhanh, hay tự đàn thêm đoạn mới, cần luyện đều bài chạy ngón ở nhà"],
            ["Trần Bảo Châu", "8/8", 9.0, 8.5, 9.0, 8.5, "đọc bản nhạc tốt, tư thế ngồi chuẩn, biểu cảm nhẹ nhàng tinh tế"],
            ["Phạm Đức Anh", "6/8", 7.5, 8.0, 7.5, 8.0, "nhạy cảm âm, vắng 2 buổi nên cần ôn lại phần ghép hai tay cho đều nhịp"],
            ["Đặng Minh Anh", "8/8", 8.5, 9.0, 8.5, 9.5, "rất tự tin khi biểu diễn trước lớp, truyền tải cảm xúc bài hát cuốn hút"],
        ]
    else:
        headers = ["Tên học viên", "Chuyên cần", "Tư duy logic", "Thực hành lắp ráp", "Giải quyết vấn đề", "Thuyết trình nhóm", "Ghi chú nhanh của giáo viên"]
        rows = [
            ["Trần Gia Bảo", "7/8", 9.0, 8.5, 8.0, 7.0, "lắp nhanh, hiểu lệnh vòng lặp, hơi vội khi thuyết trình sản phẩm"],
            ["Nguyễn Hà My", "8/8", 8.5, 8.0, 9.0, 9.0, "tư duy sáng tạo, hay nghĩ ra cách cải tiến robot, trình bày cực tự tin"],
            ["Đặng Minh Khang", "8/8", 8.0, 9.5, 8.5, 7.5, "rất khéo tay ở phần cơ khí, kiên trì sửa lỗi, cần chủ động trao đổi với bạn cùng nhóm hơn"],
            ["Lê Anh Quân", "6/8", 7.5, 8.0, 7.5, 8.0, "thích lập trình cảm biến, vắng 2 buổi nên phần điều kiện if-else cần ôn thêm"],
            ["Bùi Khánh Linh", "8/8", 9.0, 8.5, 9.0, 8.5, "nắm bài chắc, hay giúp đỡ bạn bên cạnh, giữ phong độ rất ổn định"],
        ]

    ws.append(headers)
    for r in rows:
        ws.append(r)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
