Dưới đây là bài làm đầy đủ cho **Bài 09 — Khung giờ đặt hàng**.

## `PHAN_TICH.md`

```markdown
# Phân tích & thiết kế — Báo cáo khung giờ đặt hàng

## 1. Phân tích Input / Output

### 1.1. `parse_hour(text)`

| Trường hợp | Đầu vào | Đầu ra |
|---|---|---|
| Hợp lệ | `str` dạng `"HH:MM"`, có thể thừa khoảng trắng hai đầu | `int` là giờ (0..23) |
| Sai độ dài | `""`, `"9:05"`, `"120:05"` | `None` |
| Sai vị trí dấu `:` | `"20-15"`, `"2015 "` | `None` |
| Có ký tự không phải chữ số | `"ab:cd"`, `"2O:15"` | `None` |
| Ngoài khoảng | `"24:10"`, `"07:60"`, `"-1:10"` | `None` |
| Sai kiểu | `None`, `123` (không phải `str`) | `None` |

Hàm **không bao giờ ném exception** với dữ liệu bẩn: mọi lỗi đều quy về `None`.

### 1.2. `count_by_hour(times)`

- **Input:** `times` — iterable các chuỗi thời điểm (có thể rỗng, có thể chứa dòng lỗi).
- **Output:** `tuple(counts, invalid)`
  - `counts`: `list[int]` **đúng 24 phần tử**, `counts[h]` = số đơn hợp lệ trong giờ `h`.
  - `invalid`: `int` — số dòng không parse được.
- Trường hợp biên: `times = []` → `([0]*24, 0)`; toàn dòng lỗi → `([0]*24, n)`.
- Không phân biệt hoa/thường, không cần: chỉ nhận `str`.

### 1.3. `peak_hour_message(times)`

- **Input:** như trên.
- **Output:** `str` thông báo.
  - Có ít nhất 1 đơn hợp lệ: `"Giờ cao điểm: HH:00 - HH:59 (k đơn). Bỏ qua m dòng lỗi."` (HH luôn 2 chữ số).
  - Không có đơn hợp lệ (rỗng hoặc toàn lỗi): `"Chưa có đơn hàng hợp lệ. Bỏ qua m dòng lỗi."`
- Hòa số đơn: chọn **giờ sớm hơn**.

## 2. Vì sao 24 ô đếm là đủ?

Mỗi đơn chỉ đóng góp **một** đơn vị vào **một** ô xác định bởi giờ của nó. Sau khi duyệt hết danh sách, mọi thông tin cần cho báo cáo (giờ nhiều nhất, số đơn, tổng số đơn hợp lệ) đều đọc được từ 24 ô này. Không cần biết đơn nào, chỉ cần biết **phân bố theo giờ**, nên không phải lưu từng đơn.

Số ô là **hằng số 24**, không phụ thuộc `n` → bộ nhớ phụ `O(1)`.

Bảng ô đếm sau khi xử lý danh sách trong kịch bản chạy thử
`["20:15", " 09:05 ", "20:47", "13:30", "24:10", "21:02", "20:00", "07:60", "9:05"]`
(chỉ ghi các ô khác 0):

| Giờ | 9 | 13 | 20 | 21 |
|---|---|---|---|---|
| Số đơn | 1 | 1 | **3** | 1 |

Số dòng lỗi: 3 (`"24:10"`, `"07:60"`, `"9:05"`). Giờ cao điểm: 20.

## 3. Thứ tự kiểm tra trong `parse_hour`

1. Kiểu dữ liệu phải là `str` (nếu không → `None`).
2. `strip()` bỏ khoảng trắng hai đầu (Bẫy 1).
3. **Độ dài phải đúng 5** → loại `""`, `"9:05"`, `"20:5"`.
4. **Ký tự thứ 3 phải là `:`** → loại `"20-15"`.
5. Hai ký tự đầu và hai ký tự cuối phải là **chữ số ASCII** (`"0".."9"`), không dùng `isdigit()` trơn vì `isdigit()` chấp nhận cả chữ số Unicode (`"٢٠"`, `"²"`).
6. Chuyển `int()` **sau khi** đã qua bước 3–5.
7. Kiểm tra miền: `0 <= hour <= 23` và `0 <= minute <= 59`.

**Vì sao phải kiểm tra độ dài và dấu `:` trước khi gọi `int()`?** Vì `int("")`, `int("ab")`, `int("2O")` ném `ValueError`. Nếu không chặn trước, một dòng lỗi sẽ làm **sập cả báo cáo** của mọi gian hàng — trái yêu cầu "không được làm chương trình dừng". Kiểm tra rẻ (`len`, so ký tự) trước cũng tránh chi phí `int()` cho dòng chắc chắn hỏng.

## 4. Mã giả `peak_hour_message`

```text
counts, invalid = count_by_hour(times)      # 1 lần duyệt, 24 ô

best_hour  = -1
best_count = 0
for h in 0..23:                              # luôn 24 vòng, hằng số
    if counts[h] > best_count:               # '>' nghiêm ngặt:
        best_count = counts[h]               #   hòa thì giữ h sớm hơn
        best_hour  = h

if best_count == 0:
    return "Chưa có đơn hàng hợp lệ. Bỏ qua {invalid} dòng lỗi."

return "Giờ cao điểm: {best_hour:02d}:00 - {best_hour:02d}:59 ({best_count} đơn). Bỏ qua {invalid} dòng lỗi."
```

**Chỗ bảo đảm chọn khung giờ sớm hơn khi bằng nhau:** vòng lặp đi từ `h = 0` lên 23 và chỉ cập nhật khi `counts[h] > best_count` (so sánh **nghiêm ngặt**). Khi gặp `counts[h] == best_count`, điều kiện sai nên `best_hour` giữ nguyên giá trị nhỏ hơn đã ghi nhận trước đó.

## 5. Mở rộng: thêm "khung giờ vắng nhất"

Thiết kế hiện tại **không cần đổi cấu trúc dữ liệu**: 24 ô đếm đã chứa đủ thông tin. Chỉ cần thêm một vòng quét thứ hai (hoặc gộp vào vòng quét tìm max):

```text
quiet_hour = -1
quiet_count = +∞
for h in 0..23:
    if counts[h] > 0 and counts[h] < quiet_count:   # '<' nghiêm ngặt
        quiet_count = counts[h]                     # hòa -> giữ giờ sớm hơn
        quiet_hour  = h
```

- Điều kiện `counts[h] > 0` là mấu chốt: "vắng nhất **trong các giờ có ít nhất một đơn**", nên các giờ 0 đơn bị loại.
- Nếu không giờ nào có đơn → thông báo "Chưa có đơn hàng hợp lệ" như cũ.
- **Độ phức tạp không đổi:** thêm 24 phép so sánh = `O(1)`; vẫn `O(n)` thời gian cho một lần duyệt dữ liệu và `O(1)` bộ nhớ phụ.

## 6. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `parse_hour` | `O(1)` (chuỗi tối đa 5 ký tự sau `strip`) | `O(1)` |
| `count_by_hour` | `O(n)` — duyệt đúng một lần | `O(1)` — 24 ô đếm |
| `peak_hour_message` | `O(n)` — một lần duyệt + 24 vòng quét hằng số | `O(1)` |

**So với cách lưu tất cả giờ vào list rồi sắp xếp:**

| | 24 ô đếm | Lưu list + `sort()` |
|---|---|---|
| Thời gian | `O(n)` | `O(n log n)` |
| Bộ nhớ phụ | `O(1)` | `O(n)` — 100.000 đơn là 100.000 phần tử |
| Số lần duyệt dữ liệu | 1 | 1 (nhưng sắp xếp thêm `n log n` phép so sánh) |
| Chạy cho mọi gian hàng cùng lúc | an toàn | dễ tràn bộ nhớ |

Với hàng trăm nghìn đơn/ngày và báo cáo chạy cho toàn bộ gian hàng, `O(1)` bộ nhớ là yếu tố quyết định: chi phí không tăng theo quy mô dữ liệu.
```

## `khung_gio.py`

```python
"""Báo cáo khung giờ đặt hàng nhiều nhất.

Ràng buộc thiết kế:
- Chỉ duyệt danh sách thời điểm ĐÚNG MỘT LẦN.
- Không lưu lại từng đơn: chỉ dùng 24 ô đếm (hằng số) -> bộ nhớ phụ O(1).
- Không sắp xếp.
"""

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
```

Kết quả `python khung_gio.py`:

```text
parse_hour(" 09:05 "): 9 | parse_hour("24:10"): None
Số đơn lúc 20 giờ: 3 | số dòng lỗi: 3
Giờ cao điểm: 20:00 - 20:59 (3 đơn). Bỏ qua 3 dòng lỗi.
Giờ cao điểm: 08:00 - 08:59 (2 đơn). Bỏ qua 0 dòng lỗi.
Giờ cao điểm: 00:00 - 00:59 (2 đơn). Bỏ qua 0 dòng lỗi.
Chưa có đơn hàng hợp lệ. Bỏ qua 2 dòng lỗi.
Chưa có đơn hàng hợp lệ. Bỏ qua 0 dòng lỗi.
```

## Ghi chú khi ghép vào thư mục khởi đầu

- Nếu `khung_gio.py` gốc đã có sẵn đoạn `if __name__ == "__main__":` với dữ liệu khác, hãy **giữ nguyên đoạn chạy thử của đề** và chỉ thay ba hàm `parse_hour`, `count_by_hour`, `peak_hour_message`. Ba hàm trên độc lập với dữ liệu mẫu nên không ảnh hưởng kết quả.
- `count_by_hour` trả về **tuple** `(counts, invalid)` đúng như đề mô tả "bộ (list đúng 24 số nguyên, số dòng không hợp lệ)".
- Toàn bộ code tuân thủ: một lần duyệt dữ liệu, 24 ô đếm cố định, không `sort`, không lưu từng đơn, không sửa input.