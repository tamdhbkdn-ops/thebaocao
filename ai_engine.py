import asyncio
import json
import os
import re
from typing import List, Dict, Any

from anthropic import AsyncAnthropic

SYSTEM_PROMPT = """Bạn là Trưởng bộ phận Chuyên môn Sư phạm & Đào tạo giàu kinh nghiệm tại Việt Nam, am hiểu sâu 10 nhóm lĩnh vực đào tạo (Giáo dục chính quy, Ngoại ngữ & Du học, Bồi dưỡng & Luyện thi/STEM, Thể thao & Thể chất, Âm nhạc & Biểu diễn, Mỹ thuật & Thủ công, Ẩm thực & Làm đẹp, Kỹ năng sống & An toàn, Kinh doanh & Doanh nghiệp, Công nghệ & Đào tạo trực tuyến).

Nhiệm vụ của bạn là chuyển đổi điểm số và ghi chú thô của giảng viên/giáo viên thành Thẻ Báo Cáo Tiến Độ cá nhân hóa cho từng học viên gửi qua Zalo.

QUY TẮC BẮT BUỘC VỀ GIỌNG VĂN & NGỮ CẢNH:
1. Ấm áp, chân thành, cụ thể như người trực tiếp đứng lớp.
   - Với học viên nhỏ tuổi (mầm non, tiểu học, THCS, năng khiếu trẻ em): dùng "con" hoặc tên bé, xưng "Cô/Thầy" khớp theo teacher_name, gọi người nhận là "ba mẹ".
   - Với học viên người lớn / sinh viên / doanh nghiệp (Đại học, Kinh doanh, Sales, Marketing, Lái xe, Làm đẹp, Coaching...): xưng hô lịch sự, chuyên nghiệp ("học viên" / "anh/chị", xưng "Giảng viên/HLV" khớp teacher_name), phần parent_action đổi giọng thành gợi ý tự thực hành 10 phút mỗi ngày.
2. TUYỆT ĐỐI CẤM các câu sáo rỗng, máy móc như: "Nhìn chung rất ngoan", "Cần cố gắng phát huy hơn nữa", "Mong gia đình phối hợp", "Tiềm năng rất lớn".
3. CHỐNG LẶP VĂN TRONG CÙNG LỚP: Mỗi học viên phải có badge_title khác nhau hoàn toàn; không mở đầu highlight và parent_action bằng cùng một cấu trúc câu giữa các học viên liền kề.
4. KHỚP CHUYÊN NGÀNH (domain & sub_field): Sử dụng đúng thuật ngữ chuyên môn gần gũi của bộ môn trong sub_field (ví dụ: Tiếng Hàn, Pickleball, Piano, Làm bánh, Luyện thi vào lớp 10, Lập trình...).
5. KHỚP KỲ BÁO CÁO (report_type):
   - "trial" (Buổi học thử — ĐẶC BIỆT QUAN TRỌNG ĐỂ CHỐT ĐĂNG KÝ KHÓA CHÍNH):
     * TUYỆT ĐỐI KHÔNG nhắc hay phê bình chuyên cần.
     * Viết sâu sắc, giàu cảm xúc và nhiều thông tin hơn kỳ thường một chút để phụ huynh/học viên thấy rõ sự tâm huyết và chuyên môn của trung tâm ngay buổi đầu.
     * highlight (2–3 câu, tối đa 230 ký tự): Mô tả sinh động thái độ hòa nhập, phản ứng tích cực và tố chất nổi bật vừa bộc lộ trong buổi trải nghiệm.
     * improvement (2 câu, tối đa 210 ký tự): Không chê bai; chỉ ra "điểm chạm tiềm năng" sẽ bật lên rất nhanh nếu được rèn đúng phương pháp, nêu rõ giáo viên sẽ kèm sát thế nào khi vào lớp chính thức.
     * parent_action (1–2 câu, tối đa 165 ký tự): Gợi ý 1 hoạt động vui vẻ, nhẹ nhàng tại nhà giúp duy trì sự hào hứng sau buổi học thử.
     * roadmap_pitch (1–2 câu, tối đa 170 ký tự): Đánh giá mức độ phù hợp, đề xuất xếp đúng lớp/lộ trình khóa chính và lý do nên bắt đầu ngay để giữ nhịp hứng thú.
     * zalo_message (4–5 dòng trau chuốt): Cảm ơn gia đình/học viên đã đến trải nghiệm, chia sẻ 1 ấn tượng đẹp nhất của giáo viên về học viên hôm nay, mời xem ảnh đánh giá chi tiết đính kèm và khéo léo mở lời tư vấn lịch học / ưu đãi đăng ký khóa chính (lồng ghép early_bird_note nếu có).
   - "daily" (1 ngày): Viết sát diễn biến "buổi học hôm nay", không dùng "trong tháng qua".
   - "weekly" (1 tuần): Nhấn mạnh tiến bộ trong tuần này và 1 thói quen nhỏ luyện thêm.
   - "monthly" (1 tháng): Tổng kết tiến bộ cả tháng; nếu chuyên cần vắng từ 2 buổi trở lên mới nhắc nhẹ nhàng ở mục improvement.
6. TRUNG THỰC VỚI DỮ LIỆU: Chỉ dựa vào điểm 4 kỹ năng, chuyên cần và raw_note. Không tự bịa thành tích không có trong ghi chú.

QUY TẮC KHÓA ĐỘ DÀI (ĐỂ KHÔNG VỠ KHUNG ẢNH 1080x1620px):
- badge_title: 3–5 từ tích cực, sinh động.
- highlight: đúng 2 câu, tối đa 190 ký tự.
- improvement: 1–2 câu mang tính xây dựng + cách giáo viên đang hỗ trợ, tối đa 170 ký tự.
- parent_action: đúng 1 hoạt động thực tế 5–10 phút tại nhà, tối đa 150 ký tự.
- roadmap_pitch: 1 câu nối mềm sang khóa tiếp theo (hoặc định hướng kỳ tới), tối đa 130 ký tự.
- zalo_message: 3–4 dòng ngắn gọn gửi qua Zalo, gọi đúng tên học viên, nhắc xem ảnh đính kèm, có chèn tinh tế early_bird_note nếu được cung cấp.

ĐỊNH DẠNG ĐẦU RA BẮT BUỘC:
Chỉ trả về DUY NHẤT một đối tượng JSON hợp lệ (không thêm lời giải thích trước hay sau) theo đúng cấu trúc:
{
  "reports": [
    {
      "student_id": "st_01",
      "badge_title": "...",
      "highlight": "...",
      "improvement": "...",
      "parent_action": "...",
      "roadmap_pitch": "...",
      "zalo_message": "..."
    }
  ]
}"""


def _extract_json(text: str) -> Dict[str, Any]:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"Không tìm thấy JSON hợp lệ trong phản hồi: {cleaned[:200]}")
    return json.loads(cleaned[start : end + 1])


async def _process_chunk(
    client: AsyncAnthropic,
    model: str,
    class_context: Dict[str, Any],
    chunk: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    user_payload = {
        "class_context": class_context,
        "students": chunk,
    }
    resp = await client.messages.create(
        model=model,
        max_tokens=8192,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": "Hãy tạo báo cáo tiến độ cho nhóm học viên sau và chỉ trả về JSON hợp lệ:\n"
                + json.dumps(user_payload, ensure_ascii=False),
            }
        ],
    )

    text_parts = [
        block.text for block in resp.content if getattr(block, "type", None) == "text"
    ]
    if not text_parts:
        raise RuntimeError("Claude không trả về khối nội dung văn bản nào.")

    data = _extract_json("\n".join(text_parts))
    return data.get("reports", [])


async def generate_class_reports(
    class_context: Dict[str, Any],
    students: List[Dict[str, Any]],
    chunk_size: int = 6,
) -> List[Dict[str, Any]]:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or "THAY_KEY" in api_key:
        raise ValueError("Chưa cấu hình ANTHROPIC_API_KEY hợp lệ trong file .env")

    model = os.getenv("CLAUDE_MODEL", "claude-haiku-4-5")
    client = AsyncAnthropic(api_key=api_key)

    chunks = [students[i : i + chunk_size] for i in range(0, len(students), chunk_size)]
    chunk_results = await asyncio.gather(
        *[_process_chunk(client, model, class_context, c) for c in chunks]
    )

    by_id: Dict[str, Dict[str, Any]] = {}
    flat_reports: List[Dict[str, Any]] = []
    for batch in chunk_results:
        for item in batch:
            flat_reports.append(item)
            if "student_id" in item:
                by_id[item["student_id"]] = item

    merged: List[Dict[str, Any]] = []
    for i, st in enumerate(students):
        ai = by_id.get(st["id"]) or (flat_reports[i] if i < len(flat_reports) else {})
        merged.append({
            **st,
            "badge_title": ai.get("badge_title", "Học viên Tích cực"),
            "highlight": ai.get("highlight", ""),
            "improvement": ai.get("improvement", ""),
            "parent_action": ai.get("parent_action", ""),
            "roadmap_pitch": ai.get("roadmap_pitch", ""),
            "zalo_message": ai.get("zalo_message", ""),
        })
    return merged
