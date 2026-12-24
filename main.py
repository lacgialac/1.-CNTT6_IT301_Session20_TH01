"""Chương trình menu dòng lệnh lịch giao đơn Long Châu. Chạy: python main.py"""
from don_giao import make_sources, add_order, merge_orders, earliest


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== LONG CHÂU - LỊCH GIAO ĐƠN THUỐC =====")
    print("1. Xem đơn của hai kho")
    print("2. Thêm đơn vào một kho")
    print("3. Xem lịch giao chung")
    print("4. Xem k đơn sớm nhất")
    print("5. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. 07:45 | LC1002"."""
    for k, (time, code) in enumerate(rows, 1):
        print("%d. %s | %s" % (k, time, code))


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store_a, store_b = make_sources()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                print("Kho A (Quận 1):")
                show_rows(store_a)
                print("Kho B (Thủ Đức):")
                show_rows(store_b)
            elif choice == "2":
                name = input("Kho (A/B): ").strip().upper()
                # Sai tên kho thì báo ngay, không hỏi tiếp mã đơn và giờ
                if name not in ("A", "B"):
                    raise ValueError("Kho phải là A hoặc B")
                code = input("Mã đơn: ")
                time_text = input("Giờ giao (HH:MM): ")
                if name == "A":
                    store, other = store_a, store_b
                else:
                    store, other = store_b, store_a
                new_code = add_order(store, other, code, time_text)
                print("Đã thêm %s vào kho %s" % (new_code, name))
            elif choice == "3":
                merged, comparisons = merge_orders(store_a, store_b)
                show_rows(merged)
                print("Tổng %d đơn, %d phép so sánh" % (len(merged), comparisons))
            elif choice == "4":
                k_text = input("Số đơn cần xem (k): ")
                show_rows(earliest(store_a, store_b, k_text))
            elif choice == "5":
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print("Lỗi: %s" % error)
        except (EOFError, KeyboardInterrupt):
            # Hết dữ liệu nhập hoặc bấm Ctrl+C: thoát bình thường
            print()
            break
    print("Đang có %d đơn. Tạm biệt!" % (len(store_a) + len(store_b)))


if __name__ == "__main__":
    main()
