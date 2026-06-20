import uuid
from datetime import datetime

from storage import (
    add_room as storage_add_room,
    add_booking as storage_add_booking,
    delete_booking as storage_delete_booking,
    get_room,
    list_bookings,
)


ROOM_TYPES = ("小会议室", "大会议室", "多功能厅", "培训室")


def validate_room_type(room_type):
    if room_type not in ROOM_TYPES:
        return False, f"房间类型必须是以下之一：{', '.join(ROOM_TYPES)}"
    return True, ""


def parse_time_str(t):
    return datetime.strptime(t, "%H:%M").time()


def validate_time(start, end):
    try:
        start_t = parse_time_str(start)
        end_t = parse_time_str(end)
    except ValueError:
        return False, "时间格式错误，应为 HH:MM"
    if end_t <= start_t:
        return False, "结束时间必须晚于开始时间"
    return True, ""


def validate_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True, ""
    except ValueError:
        return False, "日期格式错误，应为 YYYY-MM-DD"


def check_overlap(room_id, date, start, end, exclude_booking_id=None):
    bookings = list_bookings()
    try:
        new_start = parse_time_str(start)
        new_end = parse_time_str(end)
    except ValueError:
        return True, "时间格式错误"

    for b in bookings:
        if b["room_id"] != room_id or b["date"] != date:
            continue
        if exclude_booking_id and b["id"] == exclude_booking_id:
            continue
        try:
            exist_start = parse_time_str(b["start"])
            exist_end = parse_time_str(b["end"])
        except ValueError:
            continue
        if new_start < exist_end and new_end > exist_start:
            return True, f"时段冲突：该房间在 {b['start']}-{b['end']} 已被预约（{b.get('org', '')}）"
    return False, ""


def create_room(room_id, name, capacity, room_type):
    valid, msg = validate_room_type(room_type)
    if not valid:
        return False, msg
    try:
        capacity = int(capacity)
        if capacity <= 0:
            return False, "容量必须是正整数"
    except ValueError:
        return False, "容量必须是正整数"
    return storage_add_room(room_id, name, capacity, room_type)


def create_booking(room_id, org, contact, phone, date, start, end, purpose):
    room = get_room(room_id)
    if not room:
        return False, f"房间 {room_id} 不存在"

    valid, msg = validate_date(date)
    if not valid:
        return False, msg

    valid, msg = validate_time(start, end)
    if not valid:
        return False, msg

    overlap, msg = check_overlap(room_id, date, start, end)
    if overlap:
        return False, msg

    booking_id = "BK" + uuid.uuid4().hex[:8].upper()
    booking = {
        "id": booking_id,
        "room_id": room_id,
        "room_name": room["name"],
        "room_type": room["type"],
        "org": org,
        "contact": contact,
        "phone": phone,
        "date": date,
        "start": start,
        "end": end,
        "purpose": purpose,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    return storage_add_booking(booking)


def cancel_booking(booking_id):
    return storage_delete_booking(booking_id)


def get_room_schedule(room_id, date):
    valid, msg = validate_date(date)
    if not valid:
        return False, msg, []
    room = get_room(room_id)
    if not room:
        return False, f"房间 {room_id} 不存在", []
    bookings = list_bookings()
    result = [b for b in bookings if b["room_id"] == room_id and b["date"] == date]
    result.sort(key=lambda x: x["start"])
    return True, "", result


def calc_duration_hours(start, end):
    try:
        s = parse_time_str(start)
        e = parse_time_str(end)
    except ValueError:
        return 0.0
    if e <= s:
        return 0.0
    delta_minutes = (e.hour * 60 + e.minute) - (s.hour * 60 + s.minute)
    return delta_minutes / 60.0


def get_monthly_usage(month):
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        return False, "月份格式错误，应为 YYYY-MM", {}

    bookings = list_bookings()
    stats = {}
    for rt in ROOM_TYPES:
        stats[rt] = {"count": 0, "hours": 0.0}

    for b in bookings:
        if not b["date"].startswith(month):
            continue
        rt = b.get("room_type", "")
        if rt not in stats:
            continue
        stats[rt]["count"] += 1
        stats[rt]["hours"] += calc_duration_hours(b["start"], b["end"])

    return True, "", stats
