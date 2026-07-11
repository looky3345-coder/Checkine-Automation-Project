# app/routers/admin.py
import io
import os
import httpx
from fastapi import APIRouter, Depends, HTTPException, Header, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import and_
from pydantic import BaseModel
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from database import get_db
from services import admin_service
from crud import crud_user
from models.attendance import Attendance
from models.user import User
from utils.security import jwt, SECRET_KEY, ALGORITHM

router = APIRouter(prefix="/api/admin", tags=["Admin"])


def _get_current_user_id(authorization: str = Header(...)):
    token = authorization.split(" ")[1]
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return int(payload.get("sub"))


def require_admin(db: Session = Depends(get_db), user_id: int = Depends(_get_current_user_id)):
    user = crud_user.get_user_by_id(db, user_id)
    if not user or user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="관리자 권한이 필요합니다.")
    return user


class RoleUpdate(BaseModel):
    role: str

class MemberUpdate(BaseModel):
    role: str
    department: str
    position: str

class LocationUpdate(BaseModel):
    latitude: float
    longitude: float
    radius: int = 300

class ScheduleUpdate(BaseModel):
    work_start_time: str
    work_end_time: str

class AttendanceUpdate(BaseModel):
    check_in_time: str
    check_out_time: str
    is_late: bool = False
    is_early_leave: bool = False


@router.get("/users/today")
def get_all_users_today(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.get_today_users_status(db)


@router.get("/branch")
def get_branch_info(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.get_branch_info(db)


@router.post("/branch/invite-code/regenerate")
def regenerate_invite_code(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.regenerate_invite_code(db)


@router.get("/branch/members")
def get_branch_members(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.get_branch_members(db)


@router.patch("/branch/members/{user_id}/role")
def update_member_role(user_id: int, body: RoleUpdate, db: Session = Depends(get_db), current_admin=Depends(require_admin)):
    return admin_service.update_member_role(db, user_id, body.role, current_admin.id)


@router.patch("/branch/members/{user_id}")
def update_member(user_id: int, body: MemberUpdate, db: Session = Depends(get_db), current_admin=Depends(require_admin)):
    return admin_service.update_member(db, user_id, body, current_admin.id)

@router.delete("/branch/members/{user_id}")
def remove_member(user_id: int, db: Session = Depends(get_db), current_admin=Depends(require_admin)):
    return admin_service.remove_member(db, user_id, current_admin.id)


@router.patch("/branch/location")
def update_branch_location(body: LocationUpdate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.update_branch_location(db, body.latitude, body.longitude, body.radius)


@router.delete("/branch/location")
def delete_branch_location(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.update_branch_location(db, None, None, 300)


@router.patch("/branch/schedule")
def update_branch_schedule(body: ScheduleUpdate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.update_branch_schedule(db, body.work_start_time, body.work_end_time)


@router.patch("/attendance/{attendance_id}")
def update_attendance(attendance_id: int, body: AttendanceUpdate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.update_attendance_record(db, attendance_id, body.check_in_time, body.check_out_time, body.is_late, body.is_early_leave)


@router.get("/export/attendance")
def export_attendance(
    year: int = Query(...),
    month: int = Query(...),
    db: Session = Depends(get_db),
    _=Depends(require_admin),
):
    month_str = f"{year}-{month:02d}"

    records = (
        db.query(Attendance, User.name, User.department, User.position)
        .join(User, Attendance.user_id == User.id)
        .filter(Attendance.date.like(f"{month_str}-%"))
        .order_by(User.name, Attendance.date)
        .all()
    )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"{year}년 {month}월 근태"

    header_fill = PatternFill("solid", fgColor="1E40AF")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    center = Alignment(horizontal="center", vertical="center")
    thin = Side(style="thin", color="D4D4D4")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    headers = ["이름", "부서", "직위", "날짜", "출근시간", "퇴근시간", "근무시간", "지각", "조퇴", "상태", "메모"]
    col_widths = [12, 14, 12, 14, 14, 14, 12, 8, 8, 10, 30]

    for col, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center
        cell.border = border
        ws.column_dimensions[cell.column_letter].width = w

    ws.row_dimensions[1].height = 22

    status_map = {"WORKING": "근무중", "DONE": "퇴근완료"}
    even_fill = PatternFill("solid", fgColor="F8FAFC")

    for row_idx, (att, name, dept, pos) in enumerate(records, 2):
        def fmt_time(dt):
            return dt.strftime("%H:%M") if dt else "-"

        def fmt_seconds(s):
            if not s:
                return "-"
            h, m = divmod(s // 60, 60)
            return f"{h}시간 {m}분" if h else f"{m}분"

        row_fill = even_fill if row_idx % 2 == 0 else None
        values = [
            name, dept or "-", pos or "-", att.date,
            fmt_time(att.check_in_time), fmt_time(att.check_out_time),
            fmt_seconds(att.work_seconds),
            "O" if att.is_late else "-",
            "O" if att.is_early_leave else "-",
            status_map.get(att.status, att.status),
            att.daily_memo or "-",
        ]
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col, value=val)
            cell.alignment = Alignment(horizontal="center", vertical="center") if col != 11 else Alignment(vertical="center")
            cell.border = border
            if row_fill:
                cell.fill = row_fill

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:K{len(records) + 1}"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    filename = f"근태_{year}년_{month:02d}월.xlsx"
    encoded = filename.encode("utf-8").decode("latin-1", errors="replace")

    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename.replace(' ', '%20')}"},
    )


@router.get("/geocode")
async def geocode_address(q: str, _=Depends(require_admin)):
    kakao_key = os.getenv("KAKAO_API_KEY")
    if not kakao_key:
        raise HTTPException(status_code=500, detail="Kakao API 키가 설정되지 않았습니다.")

    headers = {"Authorization": f"KakaoAK {kakao_key}"}

    async with httpx.AsyncClient(timeout=5.0) as client:
        res = await client.get(
            "https://dapi.kakao.com/v2/local/search/address.json",
            params={"query": q, "size": 5},
            headers=headers,
        )
        docs = res.json().get("documents", [])
        results = [{"display_name": d["address_name"], "lat": d["y"], "lon": d["x"]} for d in docs]

        if not results:
            res = await client.get(
                "https://dapi.kakao.com/v2/local/search/keyword.json",
                params={"query": q, "size": 5},
                headers=headers,
            )
            for d in res.json().get("documents", []):
                addr = d.get("road_address_name") or d.get("address_name", "")
                display = f"{d['place_name']} ({addr})" if addr else d["place_name"]
                results.append({"display_name": display, "lat": d["y"], "lon": d["x"]})

    return results