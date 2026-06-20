import argparse
import sys

from models import (
    ROOM_TYPES,
    create_room,
    create_booking,
    cancel_booking,
    get_room_schedule,
    get_monthly_usage,
)


def cmd_add_room(args):
    ok, msg = create_room(args.room_id, args.name, args.capacity, args.type)
    print(msg)
    return 0 if ok else 1


def cmd_book(args):
    ok, msg = create_booking(
        args.room_id,
        args.org,
        args.contact,
        args.phone,
        args.date,
        args.start,
        args.end,
        args.purpose,
    )
    print(msg)
    return 0 if ok else 1


def cmd_cancel(args):
    ok, msg = cancel_booking(args.booking_id)
    print(msg)
    return 0 if ok else 1


def cmd_room_schedule(args):
    ok, msg, bookings = get_room_schedule(args.room_id, args.date)
    if not ok:
        print(msg)
        return 1
    if not bookings:
        print(f"房间 {args.room_id} 在 {args.date} 暂无预约")
        return 0
    print(f"=== 房间 {bookings[0]['room_name']} ({args.room_id}) {args.date} 预约列表 ===")
    for b in bookings:
        print(
            f"[{b['start']}-{b['end']}] {b['org']} - {b['purpose']} "
            f"(联系人：{b['contact']} {b['phone']}) 预约号：{b['id']}"
        )
    return 0


def cmd_monthly_usage(args):
    ok, msg, stats = get_monthly_usage(args.month)
    if not ok:
        print(msg)
        return 1
    print(f"=== {args.month} 各房间类型使用统计 ===")
    print(f"{'类型':<12}{'预约次数':<10}{'总时长(小时)':<12}")
    print("-" * 34)
    for rt in ROOM_TYPES:
        s = stats.get(rt, {"count": 0, "hours": 0.0})
        print(f"{rt:<12}{s['count']:<10}{s['hours']:<12.2f}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="meeting_room",
        description="街道办事处会议室预约管理工具",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add = subparsers.add_parser("add-room", help="添加会议室")
    p_add.add_argument("room_id", help="房间编号")
    p_add.add_argument("name", help="房间名称")
    p_add.add_argument("--capacity", type=int, required=True, help="容纳人数")
    p_add.add_argument(
        "--type",
        required=True,
        choices=ROOM_TYPES,
        help=f"房间类型：{'/'.join(ROOM_TYPES)}",
    )
    p_add.set_defaults(func=cmd_add_room)

    p_book = subparsers.add_parser("book", help="预约会议室")
    p_book.add_argument("room_id", help="房间编号")
    p_book.add_argument("--org", required=True, help="使用单位")
    p_book.add_argument("--contact", required=True, help="联系人")
    p_book.add_argument("--phone", required=True, help="联系电话")
    p_book.add_argument("--date", required=True, help="预约日期 YYYY-MM-DD")
    p_book.add_argument("--start", required=True, help="开始时间 HH:MM")
    p_book.add_argument("--end", required=True, help="结束时间 HH:MM")
    p_book.add_argument("--purpose", required=True, help="使用事由")
    p_book.set_defaults(func=cmd_book)

    p_cancel = subparsers.add_parser("cancel", help="取消预约")
    p_cancel.add_argument("booking_id", help="预约编号")
    p_cancel.set_defaults(func=cmd_cancel)

    p_sch = subparsers.add_parser("room-schedule", help="查看某房间某天预约")
    p_sch.add_argument("room_id", help="房间编号")
    p_sch.add_argument("--date", required=True, help="日期 YYYY-MM-DD")
    p_sch.set_defaults(func=cmd_room_schedule)

    p_month = subparsers.add_parser("monthly-usage", help="月度使用统计")
    p_month.add_argument("--month", required=True, help="月份 YYYY-MM")
    p_month.set_defaults(func=cmd_monthly_usage)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
