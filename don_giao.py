"""Lịch giao đơn thuốc trong ngày của Long Châu: hai kho đã xếp theo giờ, trộn thành một lịch giao chung."""


def make_sources():
    """Có sẵn. Dữ liệu mẫu: hai kho, mỗi kho là list các cặp (giờ giao, mã đơn) đã xếp theo giờ."""
    store_a = [("08:00", "LC1001"), ("09:30", "LC1003"), ("11:15", "LC1006")]
    store_b = [("07:45", "LC1002"), ("09:30", "LC1004"), ("10:00", "LC1005"), ("13:20", "LC1007")]
    return store_a, store_b


def check_time(text):
    """Có sẵn. Giờ giao dạng HH:MM từ 06:00 đến 22:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "22:00":
        raise ValueError("Giờ giao phải có dạng HH:MM từ 06:00 đến 22:00")
    return t


def check_code(code):
    """Mã đơn dạng LC và 4 chữ số (không phân biệt hoa thường); trả mã viết hoa."""
    # Bỏ khoảng trắng thừa và viết hoa để so sánh không phân biệt hoa thường
    normalized = code.strip().upper()
    digits = normalized[2:]
    # Đúng 6 ký tự: "LC" và 4 chữ số từ 0 đến 9
    if not (len(normalized) == 6 and normalized.startswith("LC")
            and all(char in "0123456789" for char in digits)):
        raise ValueError("Mã đơn phải có dạng LC và 4 chữ số")
    return normalized


def add_order(store, other, code, time_text):
    """Thêm đơn vào cuối kho store (other là kho còn lại, để kiểm tra trùng mã); trả mã đã chuẩn hóa.

    Kho phải luôn đã xếp theo giờ: giờ mới không được sớm hơn đơn cuối của kho.
    """
    # Kiểm tra hết mọi điều kiện trước, chỉ thêm khi tất cả đều hợp lệ
    new_code = check_code(code)
    # Mã không được trùng ở cả hai kho
    for _, existing_code in store + other:
        if existing_code == new_code:
            raise ValueError("Mã đơn đã có: " + new_code)
    new_time = check_time(time_text)
    # Giờ dạng HH:MM đủ 2 chữ số nên so sánh chuỗi đúng theo thứ tự thời gian
    if store and new_time < store[-1][0]:
        raise ValueError("Giờ giao không được sớm hơn đơn cuối của kho (%s)" % store[-1][0])
    store.append((new_time, new_code))
    return new_code


def merge_orders(store_a, store_b):
    """Trộn hai kho thành list MỚI theo giờ; cùng giờ thì đơn của kho A trước; trả (list, số phép so sánh).

    Tự viết phép trộn bằng hai chỉ số, không dùng hàm sắp xếp có sẵn; không sửa hai kho.
    Mỗi lần so giờ của hai đơn tính 1 phép so sánh; phần nối đuôi không tính.
    """
    merged = []          # lịch giao chung (list mới)
    i, j = 0, 0          # vị trí đang xét ở kho A và kho B
    comparisons = 0      # số lần so giờ
    while i < len(store_a) and j < len(store_b):
        comparisons += 1
        # Dùng <= để khi cùng giờ thì lấy đơn của kho A trước
        if store_a[i][0] <= store_b[j][0]:
            merged.append(store_a[i])
            i += 1
        else:
            merged.append(store_b[j])
            j += 1
    # Một kho đã hết: nối phần còn lại của kho kia, không cần so sánh
    merged.extend(store_a[i:])
    merged.extend(store_b[j:])
    return merged, comparisons


def earliest(store_a, store_b, k_text):
    """k đơn giao sớm nhất của lịch chung (k từ 1 đến tổng số đơn)."""
    total = len(store_a) + len(store_b)
    text = k_text.strip()
    error_message = "Số đơn phải từ 1 đến %d" % total
    # Chỉ nhận chữ số 0-9 (loại chuỗi rỗng, số âm, chữ)
    if not text or any(char not in "0123456789" for char in text):
        raise ValueError(error_message)
    k = int(text)
    if not 1 <= k <= total:
        raise ValueError(error_message)
    merged, _ = merge_orders(store_a, store_b)
    return merged[:k]
