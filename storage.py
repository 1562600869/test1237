import json
import os


DATA_FILE = os.path.expanduser("~/.meeting_room.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"rooms": {}, "bookings": {}}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {"rooms": {}, "bookings": {}}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_room(room_id, name, capacity, room_type):
    data = load_data()
    if room_id in data["rooms"]:
        return False, f"房间 {room_id} 已存在"
    data["rooms"][room_id] = {
        "id": room_id,
        "name": name,
        "capacity": capacity,
        "type": room_type,
    }
    save_data(data)
    return True, f"房间 {name} ({room_id}) 添加成功"


def get_room(room_id):
    data = load_data()
    return data["rooms"].get(room_id)


def list_rooms():
    data = load_data()
    return list(data["rooms"].values())


def add_booking(booking):
    data = load_data()
    booking_id = booking["id"]
    data["bookings"][booking_id] = booking
    save_data(data)
    return True, f"预约成功，预约编号：{booking_id}"


def get_booking(booking_id):
    data = load_data()
    return data["bookings"].get(booking_id)


def delete_booking(booking_id):
    data = load_data()
    if booking_id not in data["bookings"]:
        return False, f"预约 {booking_id} 不存在"
    del data["bookings"][booking_id]
    save_data(data)
    return True, "取消预约成功"


def list_bookings():
    data = load_data()
    return list(data["bookings"].values())
