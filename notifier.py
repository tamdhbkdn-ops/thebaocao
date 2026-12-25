import os
import httpx


async def send_delivery_email(
    to_email: str,
    center_name: str,
    class_name: str,
    period: str,
    total_students: int,
    job_id: str,
) -> None:
    api_key = os.getenv("RESEND_API_KEY", "").strip()
    if not api_key or not to_email:
        return

    from_email = os.getenv("RESEND_FROM_EMAIL", "TheBaoCao <onboarding@resend.dev>").strip()
    base_url = os.getenv("PUBLIC_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
    view_url = f"{base_url}/?job={job_id}"
    zip_url = f"{base_url}/api/jobs/{job_id}/zip"

    html = f"""
    <div style="font-family: Arial, sans-serif; max-width: 560px; margin: 0 auto; color: #0f172a; line-height: 1.6;">
      <h2 style="color: #0f766e; margin-bottom: 8px;">Trọn bộ Thẻ Báo Cáo lớp {class_name} đã sẵn sàng!</h2>
      <p>Cảm ơn bạn đã sử dụng <strong>TheBaoCao</strong> cho <strong>{center_name}</strong> ({period} — {total_students} học viên).</p>
      <p>Toàn bộ thẻ ảnh chuẩn Zalo (đã xóa dòng chân trang) cùng lời nhắn phụ huynh đã được xuất xong:</p>
      <div style="margin: 24px 0;">
        <a href="{zip_url}" style="display:inline-block; background:#0f766e; color:#ffffff; text-decoration:none; font-weight:700; padding:12px 20px; border-radius:10px; margin-right:10px;">
          ↓ Tải trọn bộ ảnh + Tin Zalo (.zip)
        </a>
        <a href="{view_url}" style="display:inline-block; background:#f1f5f9; color:#0f172a; text-decoration:none; font-weight:700; padding:12px 20px; border-radius:10px;">
          Mở trang Copy tin Zalo
        </a>
      </div>
      <p style="font-size: 13px; color: #64748b;">
        Mẹo: Bạn có thể mở lại đường link trên bất cứ lúc nào để sửa nhanh từng câu chữ của học viên và vẽ lại ảnh miễn phí.
      </p>
    </div>
    """

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            await client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": from_email,
                    "to": [to_email],
                    "subject": f"[TheBaoCao] Trọn bộ {total_students} thẻ báo cáo lớp {class_name} ({period})",
                    "html": html,
                },
            )
    except Exception as exc:
        print(f"[Resend] Lỗi gửi email tới {to_email}: {exc}")
