import asyncio
import base64
import hmac
import io
import os
import re
import secrets
import shutil
import time
import uuid
import zipfile
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.async_api import async_playwright
from pydantic import BaseModel

from ai_engine import generate_class_reports
from notifier import send_delivery_email
from parser import build_sample_excel, parse_excel_bytes, parse_pasted_text, slugify_vn
from sample_showcase import SHOWCASE_ITEMS, get_showcase_item, get_today_str, try_build_sample_reports
from storage import (
    get_job,
    get_job_by_order_code,
    has_card_png,
    init_db,
    load_card_png,
    record_transaction_if_new,
    save_card_png,
    save_job,
    update_job_email,
    update_job_status,
)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
jinja_env = Environment(
    loader=FileSystemLoader(BASE_DIR / "templates"),
    autoescape=select_autoescape(["html"]),
)

# 10 nhóm lĩnh vực chuẩn Nex Edu + tương thích ngược các mã cũ
DEFAULT_SKILLS = {
    "formal_edu": ["Tiếp thu kiến thức", "Thực hành & Vận dụng", "Tập trung & Nề nếp", "Tương tác & Hợp tác"],
    "language": ["Kỹ năng Nghe", "Kỹ năng Nói", "Kỹ năng Đọc", "Kỹ năng Viết"],
    "english": ["Kỹ năng Nghe", "Kỹ năng Nói", "Kỹ năng Đọc", "Kỹ năng Viết"],
    "tutoring": ["Nắm kiến thức", "Tư duy & Vận dụng", "Trình bày & Chính xác", "Tự giác học tập"],
    "stem": ["Tư duy logic", "Thực hành lắp ráp", "Giải quyết vấn đề", "Thuyết trình nhóm"],
    "sports": ["Thể lực & Sức bền", "Kỹ thuật động tác", "Phối hợp & Kỷ luật", "Tinh thần tập luyện"],
    "music": ["Kỹ thuật thực hành", "Cảm âm & Nhịp điệu", "Độ tập trung", "Biểu cảm thể hiện"],
    "art": ["Bố cục & Hình khối", "Màu sắc & Thẩm mỹ", "Kỹ thuật thực hành", "Tư duy sáng tạo"],
    "culinary_beauty": ["Kỹ thuật thao tác", "Vệ sinh & An toàn", "Thẩm mỹ thành phẩm", "Sáng tạo & Ứng dụng"],
    "life_skills": ["Nhận thức & Tiếp thu", "Thực hành tình huống", "Tự tin giao tiếp", "Chủ động & Kỷ luật"],
    "business": ["Nắm khung kiến thức", "Thực hành tình huống", "Tư duy ứng dụng", "Tương tác thảo luận"],
    "tech_online": ["Tư duy logic & Hệ thống", "Thực hành dự án", "Giải quyết vấn đề", "Chủ động tự học"],
}

FREE_PREVIEW_LIMIT = 3
MAX_STUDENTS_PER_CLASS = 35
JOB_TTL_SECONDS = 7 * 86400
ORDER_PREFIX = "TBC"

SHOWCASE_PNG_CACHE: Dict[str, bytes] = {}
AI_IP_TIMESTAMPS: Dict[str, List[float]] = {}
SAMPLE_IP_TIMESTAMPS: Dict[str, List[float]] = {}


def get_price_vnd() -> int:
    return int(os.getenv("PRICE_VND", "99000"))


def get_daily_ai_preview_limit() -> int:
    return int(os.getenv("FREE_PREVIEW_DAILY_LIMIT", "5"))


def allow_demo_unlock() -> bool:
    return os.getenv("ALLOW_DEMO_UNLOCK", "true").lower() == "true"


def get_client_ip(request: Request) -> str:
    xff = request.headers.get("x-forwarded-for", "").strip()
    if xff:
        return xff.split(",")[0].strip()
    real_ip = request.headers.get("x-real-ip", "").strip()
    if real_ip:
        return real_ip
    return request.client.host if request.client else "unknown"


def check_and_record_rate_limit(store: Dict[str, List[float]], ip: str, limit: int, window_sec: int) -> bool:
    if limit <= 0:
        return True
    now = time.time()
    cutoff = now - window_sec
    history = [ts for ts in store.get(ip, []) if ts > cutoff]
    if len(history) >= limit:
        store[ip] = history
        return False
    history.append(now)
    store[ip] = history
    return True


def _is_job_available(rec: Optional[Dict[str, Any]]) -> bool:
    if not rec or rec.get("status") == "deleted":
        return False
    payload = rec.get("payload") or {}
    if payload.get("deleted"):
        return False
    expires_at = payload.get("expires_at")
    if expires_at and time.time() > float(expires_at):
        return False
    return True


def _verify_edit_token(rec: Dict[str, Any], token: Optional[str]) -> None:
    expected = (rec.get("payload") or {}).get("edit_token", "")
    if not expected:
        return
    if not token or not hmac.compare_digest(token.strip(), expected):
        raise HTTPException(
            status_code=403,
            detail="Link này chỉ có quyền xem. Vui lòng mở trên trình duyệt đã tạo lớp để chỉnh sửa hoặc xóa dữ liệu.",
        )


def generate_order_code() -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    suffix = "".join(secrets.choice(alphabet) for _ in range(6))
    return f"{ORDER_PREFIX}{suffix}"


def build_vietqr_url(order_code: str, amount_vnd: int) -> str:
    bank = os.getenv("SEPAY_BANK_CODE", "MBBank").strip()
    acc = os.getenv("SEPAY_ACCOUNT_NUMBER", "").strip()
    holder = os.getenv("SEPAY_ACCOUNT_HOLDER", "").strip()
    params = {
        "acc": acc,
        "bank": bank,
        "amount": amount_vnd,
        "des": order_code,
        "template": "compact",
    }
    if holder:
        params["showinfo"] = "true"
        params["holder"] = holder
    return f"https://vietqr.app/img?{urlencode(params)}"


def make_default_logo_data_uri(center_name: str, color: str) -> str:
    initials = "".join(w[0] for w in center_name.split()[:2] if w).upper() or "TC"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160">'
        f'<rect width="160" height="160" rx="28" fill="{color}"/>'
        f'<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        f'fill="#ffffff" font-family="sans-serif" font-weight="800" font-size="64">{initials}</text>'
        f'</svg>'
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(
        args=[
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-dev-shm-usage",
        ]
    )
    app.state.browser = browser
    app.state.render_sem = asyncio.Semaphore(1)
    yield
    await browser.close()
    await pw.stop()


app = FastAPI(
    title="TheBaoCao Core Engine",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


class BrandConfig(BaseModel):
    center_name: str
    logo_url: str
    primary_color: str = "#5B52E5"


class ClassInfo(BaseModel):
    class_name: str
    period: str
    teacher_name: str
    report_date: str
    skill_labels: List[str]


class RenewalConfig(BaseModel):
    next_course_name: Optional[str] = ""


class StudentReportData(BaseModel):
    name: str
    attendance: str
    scores: List[float]
    badge_title: str
    highlight: str
    improvement: str
    parent_action: str
    roadmap_pitch: str


class RenderCardRequest(BaseModel):
    is_free_tier: bool = True
    brand: BrandConfig
    class_info: ClassInfo
    renewal: RenewalConfig = RenewalConfig()
    student: StudentReportData


class UpdateStudentRequest(BaseModel):
    badge_title: str
    highlight: str
    improvement: str
    parent_action: str
    roadmap_pitch: str
    zalo_message: str


class CheckoutRequest(BaseModel):
    customer_email: Optional[str] = ""


async def render_card_png(payload: RenderCardRequest) -> bytes:
    skills = []
    for i, label in enumerate(payload.class_info.skill_labels):
        score = float(payload.student.scores[i]) if i < len(payload.student.scores) else 0.0
        pct = min(100, max(0, round((score / 10.0) * 100)))
        skills.append({"label": label, "score_str": f"{score:.1f}", "pct": pct})

    template = jinja_env.get_template("card.html")
    html = template.render(
        is_free_tier=payload.is_free_tier,
        brand=payload.brand,
        class_info=payload.class_info,
        renewal=payload.renewal,
        student=payload.student,
        skills=skills,
    )

    async with app.state.render_sem:
        page = await app.state.browser.new_page(
            viewport={"width": 1080, "height": 1620},
            device_scale_factor=1,
        )
        try:
            await page.set_content(html, wait_until="networkidle")
            await page.evaluate("() => document.fonts.ready")
            return await page.screenshot(type="png")
        finally:
            await page.close()


def _serialize_job_record(rec: Dict[str, Any], include_edit_token: bool = False, can_edit: bool = False) -> Dict[str, Any]:
    job_id = rec["job_id"]
    payload = rec["payload"]
    unlocked = rec["status"] == "unlocked"

    out_students = []
    for st in payload["students"]:
        rendered = has_card_png(job_id, st["id"]) and ("badge_title" in st)
        if not rendered:
            out_students.append({"id": st["id"], "name": st["name"], "locked": True})
        else:
            out_students.append({
                "id": st["id"],
                "name": st["name"],
                "attendance": st["attendance"],
                "scores": st["scores"],
                "badge_title": st["badge_title"],
                "highlight": st["highlight"],
                "improvement": st["improvement"],
                "parent_action": st["parent_action"],
                "roadmap_pitch": st["roadmap_pitch"],
                "zalo_message": st["zalo_message"],
                "image_url": f"/api/jobs/{job_id}/card/{st['id']}",
                "locked": False,
            })

    data = {
        "job_id": job_id,
        "order_code": rec["order_code"],
        "status": rec["status"],
        "unlocked": unlocked,
        "can_edit": can_edit or include_edit_token,
        "amount_vnd": rec["amount_vnd"],
        "customer_email": rec["customer_email"],
        "error_msg": rec["error_msg"],
        "allow_demo_unlock": allow_demo_unlock(),
        "total_students": len(payload["students"]),
        "class_name": payload["class_cfg"]["class_name"],
        "period": payload["class_cfg"]["period"],
        "students": out_students,
    }
    if include_edit_token and payload.get("edit_token"):
        data["edit_token"] = payload["edit_token"]
    return data


async def _render_students_to_disk(
    job_id: str,
    payload: Dict[str, Any],
    target_students: List[Dict[str, Any]],
    is_free_tier: bool,
) -> None:
    brand_cfg = BrandConfig(**payload["brand_cfg"])
    class_cfg = ClassInfo(**payload["class_cfg"])
    renewal_cfg = RenewalConfig(**payload["renewal_cfg"])

    async def _one(st: Dict[str, Any]):
        req = RenderCardRequest(
            is_free_tier=is_free_tier,
            brand=brand_cfg,
            class_info=class_cfg,
            renewal=renewal_cfg,
            student=StudentReportData(
                name=st["name"],
                attendance=st["attendance"],
                scores=st["scores"],
                badge_title=st["badge_title"],
                highlight=st["highlight"],
                improvement=st["improvement"],
                parent_action=st["parent_action"],
                roadmap_pitch=st["roadmap_pitch"],
            ),
        )
        png = await render_card_png(req)
        save_card_png(job_id, st["id"], png)

    await asyncio.gather(*[_one(st) for st in target_students])


async def process_paid_job_unlock(job_id: str) -> None:
    rec = get_job(job_id)
    if not _is_job_available(rec):
        return

    payload = rec["payload"]
    try:
        pending = [st for st in payload["students"] if "badge_title" not in st]
        if pending:
            prebuilt = try_build_sample_reports(payload["class_context"], pending)
            enriched_pending = prebuilt if prebuilt is not None else await generate_class_reports(payload["class_context"], pending)
            by_id = {s["id"]: s for s in enriched_pending}
            payload["students"] = [by_id.get(s["id"], s) for s in payload["students"]]

        await _render_students_to_disk(job_id, payload, payload["students"], is_free_tier=False)

        save_job(
            job_id=job_id,
            order_code=rec["order_code"],
            status="unlocked",
            amount_vnd=rec["amount_vnd"],
            payload=payload,
            customer_email=rec["customer_email"],
            error_msg="",
        )

        if rec["customer_email"]:
            await send_delivery_email(
                to_email=rec["customer_email"],
                center_name=payload["brand_cfg"]["center_name"],
                class_name=payload["class_cfg"]["class_name"],
                period=payload["class_cfg"]["period"],
                total_students=len(payload["students"]),
                job_id=job_id,
            )
    except Exception as exc:
        print(f"[Unlock Job {job_id}] Lỗi xử lý nền: {exc}")
        update_job_status(job_id, "failed", str(exc))



@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"detail": f"Lỗi server ({type(exc).__name__}): {exc}"},
    )



NEX_ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#6157E8"/>
      <stop offset="100%" stop-color="#4B41C8"/>
    </linearGradient>
  </defs>
  <rect width="512" height="512" rx="120" fill="url(#bg)"/>
  <path d="M0 320 Q256 210 512 175 L512 512 L0 512 Z" fill="#463CB8" opacity="0.45"/>
  <path d="M158 368 V188 C158 164 186 152 204 168 L308 264 V232 C308 214 322 200 340 200 C358 200 372 214 372 232 V346 C372 370 344 382 326 366 L222 270 V368 C222 386 208 400 190 400 C172 400 158 386 158 368 Z" fill="#FFFFFF"/>
  <circle cx="338" cy="140" r="40" fill="#F5B027"/>
</svg>"""


@app.get("/nexedu-icon.png")
@app.get("/favicon.ico")
async def serve_brand_icon():
    icon_file = BASE_DIR / "nexedu-icon-512.png"
    if icon_file.exists() and icon_file.stat().st_size > 0:
        return FileResponse(
            icon_file,
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=86400"},
        )
    return Response(
        content=NEX_ICON_SVG,
        media_type="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.get("/", response_class=HTMLResponse)
async def home_page():
    return HTMLResponse((BASE_DIR / "templates" / "index.html").read_text(encoding="utf-8"))


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/showcase")
async def list_showcase_cards():
    return [
        {
            "key": item["key"],
            "tab_label": item["tab_label"],
            "domain": item["domain"],
            "sub_language": item["sub_language"],
            "report_type": item["report_type"],
            "tagline": item["tagline"],
            "center_name": item["brand"]["center_name"],
            "class_name": item["class_info"]["class_name"],
            "period": item["class_info"]["period"],
            "teacher_name": item["class_info"]["teacher_name"],
            "student_name": item["student"]["name"],
            "badge_title": item["student"]["badge_title"],
            "zalo_message": item["zalo_message"],
            "image_url": f"/api/showcase/{item['key']}/card",
        }
        for item in SHOWCASE_ITEMS
    ]


@app.get("/api/showcase/{key}/card")
async def get_showcase_card_png(key: str):
    item = get_showcase_item(key)
    if not item:
        raise HTTPException(status_code=404, detail="Không tìm thấy mẫu thẻ.")

    png = SHOWCASE_PNG_CACHE.get(key)
    if png is None:
        brand_data = item["brand"]
        logo_url = make_default_logo_data_uri(brand_data["center_name"], brand_data["primary_color"])
        req = RenderCardRequest(
            is_free_tier=False,
            brand=BrandConfig(
                center_name=brand_data["center_name"],
                logo_url=logo_url,
                primary_color=brand_data["primary_color"],
            ),
            class_info=ClassInfo(
                class_name=item["class_info"]["class_name"],
                period=item["class_info"]["period"],
                teacher_name=item["class_info"]["teacher_name"],
                report_date=get_today_str(),
                skill_labels=item["class_info"]["skill_labels"],
            ),
            renewal=RenewalConfig(**item["renewal"]),
            student=StudentReportData(**item["student"]),
        )
        png = await render_card_png(req)
        SHOWCASE_PNG_CACHE[key] = png

    return Response(
        content=png,
        media_type="image/png",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.post("/api/jobs")
async def create_report_job(
    request: Request,
    center_name: str = Form(...),
    primary_color: str = Form("#5B52E5"),
    domain: str = Form("tutoring"),
    sub_field: str = Form(""),
    sub_language: str = Form(""),
    report_type: str = Form("monthly"),
    class_name: str = Form(...),
    period: str = Form(...),
    teacher_name: str = Form(...),
    next_course_name: str = Form(""),
    early_bird_note: str = Form(""),
    pasted_text: str = Form(""),
    excel_file: Optional[UploadFile] = File(None),
    logo_file: Optional[UploadFile] = File(None),
):
    effective_sub = (sub_field or sub_language or "").strip()
    if domain == "tutoring" and "STEM" in effective_sub.upper():
        skill_labels = DEFAULT_SKILLS["stem"]
    else:
        skill_labels = DEFAULT_SKILLS.get(domain, DEFAULT_SKILLS["tutoring"])

    try:
        if excel_file and excel_file.filename:
            students = parse_excel_bytes(await excel_file.read(), skill_labels)
        else:
            students = parse_pasted_text(pasted_text, skill_labels)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

    if not students:
        raise HTTPException(status_code=400, detail="Không đọc được học sinh nào. Vui lòng kiểm tra lại dữ liệu trong bảng.")

    if len(students) > MAX_STUDENTS_PER_CLASS:
        overflow = len(students) - MAX_STUDENTS_PER_CLASS
        raise HTTPException(
            status_code=400,
            detail=f"Danh sách đang có {len(students)} học sinh (vượt giới hạn {MAX_STUDENTS_PER_CLASS} bé/lớp, dư {overflow} bé). Vui lòng chia thành 2 lớp để xuất đủ nhé.",
        )

    logo_url = make_default_logo_data_uri(center_name, primary_color)
    if logo_file and logo_file.filename:
        logo_bytes = await logo_file.read()
        if logo_bytes:
            mime = logo_file.content_type or "image/png"
            logo_url = f"data:{mime};base64,{base64.b64encode(logo_bytes).decode('ascii')}"

    report_date = datetime.now().strftime("%d/%m/%Y")
    class_context = {
        "domain": domain,
        "sub_field": effective_sub,
        "sub_language": effective_sub if domain == "language" else "",
        "report_type": report_type,
        "center_name": center_name,
        "class_name": class_name,
        "period": period,
        "teacher_name": teacher_name,
        "skill_labels": skill_labels,
        "next_course_name": next_course_name,
        "early_bird_note": early_bird_note,
    }

    preview_raw = students[:FREE_PREVIEW_LIMIT]
    remaining_raw = students[FREE_PREVIEW_LIMIT:]
    client_ip = get_client_ip(request)

    try:
        prebuilt_preview = try_build_sample_reports(class_context, preview_raw)
    except Exception as sample_exc:
        print(f"[SampleCheck] Bỏ qua sample cache cho domain={domain}: {sample_exc}")
        prebuilt_preview = None
    if prebuilt_preview is not None:
        if not check_and_record_rate_limit(SAMPLE_IP_TIMESTAMPS, client_ip, limit=15, window_sec=3600):
            raise HTTPException(
                status_code=429,
                detail="Bạn vừa tạo nhiều lượt xem thử liên tiếp. Vui lòng bấm 'Xem mẫu thẻ báo cáo' hoặc thử lại sau vài phút.",
            )
        enriched_preview = prebuilt_preview
    else:
        daily_limit = get_daily_ai_preview_limit()
        if not check_and_record_rate_limit(AI_IP_TIMESTAMPS, client_ip, limit=daily_limit, window_sec=86400):
            raise HTTPException(
                status_code=429,
                detail=f"Bạn đã dùng hết {daily_limit} lượt tạo xem trước miễn phí trong 24 giờ qua. Hãy mở 'Xem mẫu thẻ báo cáo' hoặc quay lại vào ngày mai nhé.",
            )
        try:
            enriched_preview = await generate_class_reports(class_context, preview_raw)
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Lỗi xử lý hệ thống: {exc}")

    job_id = uuid.uuid4().hex[:12]
    order_code = generate_order_code()
    amount_vnd = get_price_vnd()
    edit_token = secrets.token_urlsafe(16)

    payload = {
        "edit_token": edit_token,
        "expires_at": time.time() + JOB_TTL_SECONDS,
        "class_context": class_context,
        "brand_cfg": {
            "center_name": center_name,
            "logo_url": logo_url,
            "primary_color": primary_color,
        },
        "class_cfg": {
            "class_name": class_name,
            "period": period,
            "teacher_name": teacher_name,
            "report_date": report_date,
            "skill_labels": skill_labels,
        },
        "renewal_cfg": {"next_course_name": next_course_name},
        "students": enriched_preview + remaining_raw,
    }

    try:
        await _render_students_to_disk(job_id, payload, enriched_preview, is_free_tier=True)
        save_job(job_id=job_id, order_code=order_code, status="preview", amount_vnd=amount_vnd, payload=payload)
        return _serialize_job_record(get_job(job_id), include_edit_token=True, can_edit=True)
    except Exception as exc:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Lỗi xuất thẻ ({type(exc).__name__}): {exc}")


@app.get("/api/jobs/{job_id}")
async def get_job_detail(job_id: str, x_edit_token: Optional[str] = Header(None)):
    rec = get_job(job_id)
    if not _is_job_available(rec):
        raise HTTPException(status_code=404, detail="Phiên làm việc không tồn tại hoặc đã bị xóa/hết hạn.")
    expected = (rec.get("payload") or {}).get("edit_token", "")
    can_edit = (not expected) or (bool(x_edit_token) and hmac.compare_digest(x_edit_token.strip(), expected))
    return _serialize_job_record(rec, include_edit_token=False, can_edit=can_edit)


@app.delete("/api/jobs/{job_id}")
async def delete_job_data(job_id: str, x_edit_token: Optional[str] = Header(None)):
    rec = get_job(job_id)
    if not _is_job_available(rec):
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên làm việc.")
    _verify_edit_token(rec, x_edit_token)

    # Xóa sạch file PNG vật lý của lớp trên ổ đĩa (A6)
    data_roots = [
        Path(os.getenv("DATA_DIR", "/data")),
        BASE_DIR / "data",
        BASE_DIR / "storage_data",
    ]
    for root in data_roots:
        for candidate in (root / "cards" / job_id, root / job_id):
            if candidate.exists() and candidate.is_dir():
                shutil.rmtree(candidate, ignore_errors=True)
        cards_dir = root / "cards"
        if cards_dir.exists() and cards_dir.is_dir():
            for f in cards_dir.glob(f"{job_id}*"):
                if f.is_file():
                    f.unlink(missing_ok=True)
                elif f.is_dir():
                    shutil.rmtree(f, ignore_errors=True)

    save_job(
        job_id=job_id,
        order_code=rec["order_code"],
        status="deleted",
        amount_vnd=rec["amount_vnd"],
        payload={"deleted": True, "students": []},
        customer_email="",
        error_msg="",
    )
    return {"deleted": True}


@app.post("/api/jobs/{job_id}/checkout")
async def create_checkout_qr(job_id: str, body: CheckoutRequest):
    rec = get_job(job_id)
    if not _is_job_available(rec):
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên làm việc.")

    if body.customer_email:
        update_job_email(job_id, body.customer_email)

    acc = os.getenv("SEPAY_ACCOUNT_NUMBER", "").strip()
    bank = os.getenv("SEPAY_BANK_CODE", "MBBank").strip()
    holder = os.getenv("SEPAY_ACCOUNT_HOLDER", "").strip()

    return {
        "job_id": job_id,
        "order_code": rec["order_code"],
        "amount_vnd": rec["amount_vnd"],
        "bank_code": bank,
        "account_number": acc,
        "account_holder": holder,
        "qr_url": build_vietqr_url(rec["order_code"], rec["amount_vnd"]) if acc else "",
        "sepay_configured": bool(acc),
        "allow_demo_unlock": allow_demo_unlock(),
    }


@app.post("/api/webhooks/sepay")
async def sepay_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(None),
):
    expected_key = os.getenv("SEPAY_API_KEY", "").strip()
    if expected_key:
        auth_val = (authorization or "").strip()
        prefix = "Apikey "
        if not auth_val.lower().startswith(prefix.lower()):
            return JSONResponse(status_code=401, content={"success": False, "message": "Unauthorized"})
        token = auth_val[len(prefix):].strip()
        if not hmac.compare_digest(token, expected_key):
            return JSONResponse(status_code=401, content={"success": False, "message": "Invalid API key"})

    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"success": False, "message": "Invalid JSON"})

    if str(data.get("transferType", "")).lower() != "in":
        return {"success": True}

    amount = int(float(data.get("transferAmount") or 0))
    tx_id = str(data.get("id") or data.get("referenceCode") or uuid.uuid4().hex)

    search_text = f"{data.get('code') or ''} {data.get('content') or ''}".upper()
    match = re.search(rf"\b({ORDER_PREFIX}[A-Z0-9]{{6}})\b", search_text)
    if not match:
        return {"success": True}

    order_code = match.group(1)
    if not record_transaction_if_new(tx_id, order_code, amount, data):
        return {"success": True}

    rec = get_job_by_order_code(order_code)
    if not _is_job_available(rec):
        return {"success": True}

    if amount < rec["amount_vnd"]:
        print(f"[SePay] Thiếu tiền cho đơn {order_code}: nhận {amount}, cần {rec['amount_vnd']}")
        return {"success": True}

    if rec["status"] in ("preview", "failed"):
        update_job_status(rec["job_id"], "processing")
        background_tasks.add_task(process_paid_job_unlock, rec["job_id"])

    return {"success": True}


@app.post("/api/jobs/{job_id}/unlock-demo")
async def unlock_job_demo(job_id: str, x_edit_token: Optional[str] = Header(None)):
    if not allow_demo_unlock():
        raise HTTPException(status_code=403, detail="Chế độ mở khóa thử nghiệm đã tắt trên môi trường chạy thật.")

    rec = get_job(job_id)
    if not _is_job_available(rec):
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên làm việc.")
    _verify_edit_token(rec, x_edit_token)

    if rec["status"] != "unlocked":
        update_job_status(job_id, "processing")
        await process_paid_job_unlock(job_id)

    return _serialize_job_record(get_job(job_id), include_edit_token=False, can_edit=True)


@app.get("/api/jobs/{job_id}/card/{student_id}")
async def get_job_card_image(job_id: str, student_id: str, download: int = 0):
    rec = get_job(job_id)
    if not _is_job_available(rec):
        raise HTTPException(status_code=404, detail="Không tìm thấy ảnh thẻ báo cáo.")
    png = load_card_png(job_id, student_id)
    if not png:
        raise HTTPException(status_code=404, detail="Không tìm thấy ảnh thẻ báo cáo.")

    headers = {}
    if download:
        st = next((s for s in rec["payload"]["students"] if s["id"] == student_id), None)
        fname = f"{slugify_vn(st['name'])}.png" if st else f"{student_id}.png"
        headers["Content-Disposition"] = f'attachment; filename="{fname}"'

    return Response(content=png, media_type="image/png", headers=headers)


@app.post("/api/jobs/{job_id}/students/{student_id}/update")
async def update_single_student(
    job_id: str,
    student_id: str,
    body: UpdateStudentRequest,
    x_edit_token: Optional[str] = Header(None),
):
    rec = get_job(job_id)
    if not _is_job_available(rec) or not has_card_png(job_id, student_id):
        raise HTTPException(status_code=404, detail="Không tìm thấy học sinh để chỉnh sửa.")
    _verify_edit_token(rec, x_edit_token)

    payload = rec["payload"]
    st = next((s for s in payload["students"] if s["id"] == student_id), None)
    if not st:
        raise HTTPException(status_code=404, detail="Không tìm thấy học sinh.")

    st.update(body.model_dump())
    await _render_students_to_disk(job_id, payload, [st], is_free_tier=(rec["status"] != "unlocked"))
    save_job(
        job_id=job_id,
        order_code=rec["order_code"],
        status=rec["status"],
        amount_vnd=rec["amount_vnd"],
        payload=payload,
        customer_email=rec["customer_email"],
    )
    return {
        "id": st["id"],
        "badge_title": st["badge_title"],
        "highlight": st["highlight"],
        "improvement": st["improvement"],
        "parent_action": st["parent_action"],
        "roadmap_pitch": st["roadmap_pitch"],
        "zalo_message": st["zalo_message"],
    }


@app.get("/api/jobs/{job_id}/zip")
async def download_job_zip(job_id: str):
    rec = get_job(job_id)
    if not _is_job_available(rec):
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên làm việc.")

    payload = rec["payload"]
    class_name = payload["class_cfg"]["class_name"]
    period = payload["class_cfg"]["period"]

    zip_buf = io.BytesIO()
    zalo_lines = [f"=== LỜI NHẮN ZALO LỚP {class_name.upper()} ({period}) ===\n"]

    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for idx, st in enumerate(payload["students"], start=1):
            png = load_card_png(job_id, st["id"])
            if not png:
                continue
            fname = f"{idx:02d}_{slugify_vn(st['name'])}.png"
            zf.writestr(fname, png)
            zalo_lines.append(f"--- {fname} | {st['name']} ---\n{st.get('zalo_message', '')}\n")
        zf.writestr("TinNhan_Zalo.txt", "\n".join(zalo_lines).encode("utf-8"))

    zip_name = f"TheBaoCao_{slugify_vn(class_name)}.zip"
    return Response(
        content=zip_buf.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{zip_name}"'},
    )


@app.get("/api/sample-excel")
async def download_sample_excel(domain: str = "stem", sub_language: str = ""):
    mapped = domain if domain in ("language", "english", "tutoring", "art", "music", "stem") else "tutoring"
    xlsx_bytes = build_sample_excel(mapped, sub_language)
    suffix = slugify_vn(sub_language) if mapped in ("language", "english") and sub_language else mapped.upper()
    filename = f"Mau_BangDiem_{suffix}.xlsx"
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/render-card")
async def api_render_card(payload: RenderCardRequest, x_internal_api_key: Optional[str] = Header(None)):
    expected = os.getenv("INTERNAL_API_KEY", "").strip()
    if not expected or not x_internal_api_key or not hmac.compare_digest(x_internal_api_key.strip(), expected):
        raise HTTPException(status_code=403, detail="Forbidden")
    png_bytes = await render_card_png(payload)
    return Response(content=png_bytes, media_type="image/png")
