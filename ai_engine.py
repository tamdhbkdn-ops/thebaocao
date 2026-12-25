import asyncio
import json
import os
import re
from typing import List, Dict, Any

from anthropic import AsyncAnthropic

SYSTEM_PROMPT = """Bạn là Trưởng bộ phận Chuyên môn Sư phạm tại trung tâm Tiếng Anh & STEM chất lượng cao ở Việt Nam. Nhiệm vụ của bạn là chuyển đổi điểm số và ghi chú thô của giáo viên thành Thẻ Báo Cáo Tiến Độ cá nhân hóa cho từng học viên gửi phụ huynh qua Zalo.

QUY TẮC BẮT BUỘC VỀ GIỌNG VĂN:
1. Ấm áp, chân thành, cụ thể như giáo viên trực tiếp đứng lớp. Xưng hô tự nhiên: dùng "con" hoặc tên của bé; xưng "Cô/Thầy" khớp theo teacher_name, gọi phụ huynh là "ba mẹ".
2. TUYỆT ĐỐI CẤM các câu sáo rỗng, máy móc như: "Nhìn chung con rất ngoan", "Con cần cố gắng phát huy hơn nữa", "Mong gia đình phối hợp", "Tiềm năng rất lớn".
3. CHỐNG LẶP VĂN TRONG CÙNG LỚP: Mỗi bé phải có badge_title khác nhau hoàn toàn; không mở đầu highlight và parent_action bằng cùng một cấu trúc câu giữa các bé liền kề.
4. TRUNG THỰC VỚI DỮ LIỆU: Chỉ dựa vào điểm 4 kỹ năng, chuyên cần và raw_note. Không tự bịa thành tích không có trong ghi chú. Nếu chuyên cần vắng từ 2 buổi trở lên, nhắc nhẹ nhàng, tinh tế ở mục improvement.

QUY TẮC KHÓA ĐỘ DÀI (ĐỂ KHÔNG VỠ KHUNG ẢNH 1080x1620px):
- badge_title: 3–5 từ tích cực, sinh động.
- highlight: đúng 2 câu, tối đa 190 ký tự.
- improvement: 1–2 câu mang tính xây dựng + cách giáo viên đang hỗ trợ, tối đa 170 ký tự.
- parent_action: đúng 1 hoạt động thực tế ba mẹ làm cùng con 5-10 phút ở nhà, tối đa 150 ký tự.
- roadmap_pitch: 1 câu nối mềm sang khóa tiếp theo (hoặc định hướng tháng tới nếu chưa có khóa mới), tối đa 130 ký tự.
- zalo_message: 3–4 dòng ngắn gọn gửi phụ huynh trên Zalo, gọi đúng tên bé, nhắc xem ảnh đính kèm, có chèn tinh tế early_bird_note nếu được cung cấp.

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

    model = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-6")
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
