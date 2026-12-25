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


def _parse_score(val: Any) -> float:
    if val is None or str(val).strip() == "":
        return 0.0
    try:
        cleaned = str(val).strip().replace(",", ".")
        score = float(cleaned)
        return max(0.0, min(10.0, score))
    except ValueError:
        return 0.0


def parse_excel_bytes(file_bytes: bytes) -> List[Dict[str, Any]]:
    """
    Đọc 7 cột chuẩn từ file .xlsx (bỏ qua dòng tiêu đề đầu tiên):
    0: Tên bé | 1: Chuyên cần | 2..5: Điểm 4 kỹ năng | 6: Ghi chú thô
    """
    wb = load_workbook(io.BytesIO(file_bytes), data_only=True)
    ws = wb.active

    students = []
    for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=1):
        if not row or not row[0] or not str(row[0]).strip():
            continue
        name = str(row[0]).strip()
        attendance = str(row[1]).strip() if len(row) > 1 and row[1] is not None else "8/8"
        scores = [
            _parse_score(row[2]) if len(row) > 2 else 8.0,
            _parse_score(row[3]) if len(row) > 3 else 8.0,
            _parse_score(row[4]) if len(row) > 4 else 8.0,
            _parse_score(row[5]) if len(row) > 5 else 8.0,
        ]
        raw_note = str(row[6]).strip() if len(row) > 6 and row[6] is not None else ""
        students.append({
            "id": f"st_{idx:02d}",
            "name": name,
            "attendance": attendance,
            "scores": scores,
            "raw_note": raw_note,
        })
    return students


def parse_pasted_text(tsv_text: str) -> List[Dict[str, Any]]:
    """Đọc dữ liệu giáo viên nhập bảng hoặc dán từ Google Sheets/Excel (tách bằng Tab hoặc |)."""
    students = []
    lines = [line for line in tsv_text.strip().splitlines() if line.strip()]
    idx = 0
    for line in lines:
        cols = line.split("\t") if "\t" in line else line.split("|")
        if len(cols) < 2:
            continue
        first_col = cols[0].strip()
        if not first_col:
            continue
        if idx == 0 and any(k in first_col.lower() for k in ["họ tên", "tên bé", "học viên", "học sinh", "name"]):
            continue
        idx += 1
        students.append({
            "id": f"st_{idx:02d}",
            "name": first_col,
            "attendance": cols[1].strip() if len(cols) > 1 and cols[1].strip() else "8/8",
            "scores": [
                _parse_score(cols[2]) if len(cols) > 2 else 8.0,
                _parse_score(cols[3]) if len(cols) > 3 else 8.0,
                _parse_score(cols[4]) if len(cols) > 4 else 8.0,
                _parse_score(cols[5]) if len(cols) > 5 else 8.0,
            ],
            "raw_note": cols[6].strip() if len(cols) > 6 else "",
        })
    return students


def build_sample_excel(domain: str = "stem", sub_language: str = "") -> bytes:
    """Tạo file Excel mẫu 5 học sinh khớp đúng chuyên ngành."""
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
