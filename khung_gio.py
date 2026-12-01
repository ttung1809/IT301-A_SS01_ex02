_DIGITS = "0123456789"


def _is_two_digits(part):
    """True nếu part là đúng 2 chữ số ASCII ('0'..'9').

    Không dùng str.isdigit() vì nó chấp nhận cả chữ số Unicode
    như '٢' hay '²' — những chuỗi đó không có trong dữ liệu hợp lệ.
    """
    return len(part) == 2 and part[0] in _DIGITS and part[1] in _DIGITS


def parse_hour(text):
    """Đọc chuỗi "HH:MM" và trả về giờ (0..23), hoặc None nếu không hợp lệ."""
    if not isinstance(text, str):
        return None

    s = text.strip()                 # Bẫy 1: thừa khoảng trắng hai đầu
    if len(s) != 5:
        return None
    if s[2] != ":":                  # kiểm tra cấu trúc trước khi gọi int()
        return None

    hour_part = s[0:2]
    minute_part = s[3:5]
    if not (_is_two_digits(hour_part) and _is_two_digits(minute_part)):
        return None

    hour = int(hour_part)
    minute = int(minute_part)
    if hour > 23 or minute > 59:     # Bẫy 2: ngoài khoảng
        return None
    return hour


def count_by_hour(times):
    """Đếm số đơn theo từng giờ.

    Trả về (counts, invalid):
      - counts: list đúng 24 số nguyên, counts[h] = số đơn trong giờ h
      - invalid: số dòng không đọc được

    Chỉ một lần duyệt, bộ nhớ phụ O(1) (24 ô đếm cố định).
    """
    counts = [0] * 24                # 24 ô đếm, không tăng theo n
    invalid = 0

    for item in times:
        hour = parse_hour(item)
        if hour is None:
            invalid += 1
            continue
        counts[hour] += 1

    return counts, invalid


def peak_hour_message(times):
    """Trả về câu thông báo giờ cao điểm cho người bán."""
    counts, invalid = count_by_hour(times)

    best_hour = -1
    best_count = 0
    # Quét 0 -> 23 với so sánh nghiêm ngặt '>':
    # khi hai giờ bằng nhau, giờ SỚM HƠN được giữ lại (Bẫy 3).
    for hour in range(24):
        if counts[hour] > best_count:
            best_count = counts[hour]
            best_hour = hour

    if best_count == 0:              # Bẫy 5: rỗng hoặc toàn dòng lỗi
        return f"Chưa có đơn hàng hợp lệ. Bỏ qua {invalid} dòng lỗi."

    # Bẫy 4: giờ một chữ số hiển thị với 0 đứng đầu -> :02d
    return (
        f"Giờ cao điểm: {best_hour:02d}:00 - {best_hour:02d}:59 "
        f"({best_count} đơn). Bỏ qua {invalid} dòng lỗi."
    )


# ---------------------------------------------------------------------------
# Kịch bản chạy thử
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    times = [
        "20:15", " 09:05 ", "20:47", "13:30",
        "24:10", "21:02", "20:00", "07:60", "9:05",
    ]

    print('parse_hour(" 09:05 "):', parse_hour(" 09:05 "),
          '| parse_hour("24:10"):', parse_hour("24:10"))

    counts, invalid = count_by_hour(times)
    print("Số đơn lúc 20 giờ:", counts[20], "| số dòng lỗi:", invalid)

    print(peak_hour_message(times))                                   # hòa? không
    print(peak_hour_message(["13:10", "08:00", "13:55", "08:30"]))    # hòa -> 08
    print(peak_hour_message(["00:10", "00:59", "23:45"]))             # giờ 0 hiển thị 00
    print(peak_hour_message(["24:10", "ab:cd"]))                      # toàn lỗi
    print(peak_hour_message([]))                                      # rỗng