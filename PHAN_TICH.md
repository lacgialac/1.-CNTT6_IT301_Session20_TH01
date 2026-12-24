# Phân tích và thiết kế: lịch giao đơn Long Châu

## 1. Input / Output

Dữ liệu dùng chung: hai kho `store_a`, `store_b`, mỗi kho là list các cặp `(giờ giao, mã đơn)` đã xếp theo giờ.

### 1.1. Trường hợp thường

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo lỗi có thể gặp |
|---|---|---|---|
| 1. Xem đơn hai kho | Không có | `Kho A (Quận 1):` và danh sách, `Kho B (Thủ Đức):` và danh sách | Không có |
| 2. Thêm đơn | Kho (str), mã đơn (str), giờ giao (str) | `Đã thêm <mã> vào kho <A/B>`, đơn nằm cuối kho | `Lỗi: Kho phải là A hoặc B`, `Lỗi: Mã đơn phải có dạng LC và 4 chữ số`, `Lỗi: Mã đơn đã có: <mã>`, `Lỗi: Giờ giao phải có dạng HH:MM từ 06:00 đến 22:00`, `Lỗi: Giờ giao không được sớm hơn đơn cuối của kho (<giờ>)` |
| 3. Xem lịch giao chung | Không có | Danh sách chung theo giờ và `Tổng <n> đơn, <c> phép so sánh` | Không có |
| 4. Xem k đơn sớm nhất | k (str, đổi sang int) | k dòng đầu của lịch chung | `Lỗi: Số đơn phải từ 1 đến <n>` |
| 5. Thoát | Không có | `Đang có <n> đơn. Tạm biệt!` | Không có |

Nhập menu khác 1-5: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi in lại menu.

### 1.2. Trường hợp bẫy

| Bẫy | Input | Output |
|---|---|---|
| 1. Cùng giờ | A có `("09:30", "LC1003")`, B có `("09:30", "LC1004")` | `LC1003` đứng trước `LC1004` |
| 2. Một kho rỗng | `merge_orders([], store_b)` | List mới bằng `store_b`, 0 phép so sánh (hai kho rỗng: `([], 0)`) |
| 3. Không sửa kho | Chọn chức năng 3 hoặc 4 | Hai kho giữ nguyên; kết quả là list mới, không phải list của kho nào |
| 4a. Giờ sớm hơn đơn cuối | Kho B, `LC1009`, `12:30` (đơn cuối 13:20) | `Lỗi: Giờ giao không được sớm hơn đơn cuối của kho (13:20)`, kho không đổi |
| 4b. Mã trùng ở kho kia | Kho B có `LC1004`, thêm `lc1004` vào kho A | `Lỗi: Mã đơn đã có: LC1004`, kho không đổi |
| 5. Ngày cao điểm | Mỗi kho 100.000 đơn | Trộn trong 2 giây, không dùng hàm sắp xếp có sẵn |

Giờ bằng đúng giờ đơn cuối của kho vẫn được nhận, vì đề chỉ cấm giờ sớm hơn.

## 2. Luồng chương trình

```text
(store_a, store_b) = make_sources()
LẶP:
    in menu, đọc lựa chọn
    THỬ:
        nếu "1": in kho A, in kho B
        nếu "2": đọc kho; nếu không phải A/B thì báo lỗi
                 đọc mã, giờ; add_order(kho được chọn, kho còn lại, mã, giờ)
                 in "Đã thêm ..."
        nếu "3": (lịch, c) = merge_orders(store_a, store_b); in lịch và tổng
        nếu "4": đọc k; in earliest(store_a, store_b, k)
        nếu "5": thoát vòng lặp
        khác   : in "Lựa chọn không hợp lệ ..."
    NẾU ValueError: in "Lỗi: <thông báo>"
    NẾU hết dữ liệu nhập hoặc Ctrl+C: thoát vòng lặp
in "Đang có <n> đơn. Tạm biệt!"
```

Thứ tự kiểm tra trong `add_order`: định dạng mã, mã trùng (cả hai kho), định dạng giờ, giờ so với đơn cuối. Đơn chỉ được thêm khi qua hết các bước. Nếu nhiều dữ liệu cùng sai, chương trình báo lỗi đầu tiên gặp.

Các hàm nghiệp vụ trong `don_giao.py` không gọi `input()`, `print()`; mọi nhập xuất nằm ở `main.py`.

## 3. Phép trộn: giải thuật, lưu đồ, chạy tay

### 3.1. Giải thuật

- **B1.** Tạo list mới `merged` rỗng; `i = 0`, `j = 0`, `c = 0`.
- **B2.** Nếu `i < n` và `j < m` thì sang B3, ngược lại sang B5.
- **B3.** `c = c + 1`. So giờ của `A[i]` và `B[j]`.
- **B4.** Nếu `A[i].giờ <= B[j].giờ`: thêm `A[i]` vào `merged`, `i = i + 1`. Ngược lại: thêm `B[j]`, `j = j + 1`. Quay lại B2.
- **B5.** Nối phần còn lại `A[i..]` và `B[j..]` vào `merged` (nhiều nhất một phần khác rỗng, không tính so sánh).
- **B6.** Trả về `(merged, c)`.

### 3.2. Lưu đồ

```mermaid
flowchart TD
    S(["Bắt đầu"]) --> B1["merged = rỗng; i = 0; j = 0; c = 0"]
    B1 --> B2{"i < n và j < m ?"}
    B2 -- Đúng --> B3["c = c + 1"]
    B3 --> B4{"giờ A[i] <= giờ B[j] ?"}
    B4 -- Đúng --> TA["Thêm A[i] vào merged; i = i + 1"]
    B4 -- Sai --> TB["Thêm B[j] vào merged; j = j + 1"]
    TA --> B2
    TB --> B2
    B2 -- Sai --> B5["Nối phần còn lại của A và B vào merged"]
    B5 --> E(["Trả về merged, c"])
```

### 3.3. Chạy tay trên dữ liệu mẫu

- A = `[08:00 LC1001, 09:30 LC1003, 11:15 LC1006]`, n = 3
- B = `[07:45 LC1002, 09:30 LC1004, 10:00 LC1005, 13:20 LC1007]`, m = 4

`i`, `j` là giá trị **trước** khi lấy đơn; `c` là số phép so sánh cộng dồn.

| Bước | i | j | So sánh | Đơn được lấy | So sánh ở bước này | c |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 08:00 <= 07:45: Sai | 07:45 LC1002 (B) | 1 | 1 |
| 2 | 0 | 1 | 08:00 <= 09:30: Đúng | 08:00 LC1001 (A) | 1 | 2 |
| 3 | 1 | 1 | 09:30 <= 09:30: Đúng | 09:30 LC1003 (A) | 1 | 3 |
| 4 | 2 | 1 | 11:15 <= 09:30: Sai | 09:30 LC1004 (B) | 1 | 4 |
| 5 | 2 | 2 | 11:15 <= 10:00: Sai | 10:00 LC1005 (B) | 1 | 5 |
| 6 | 2 | 3 | 11:15 <= 13:20: Đúng | 11:15 LC1006 (A) | 1 | 6 |
| Nối đuôi | 3 | 3 | Kho A đã hết | 13:20 LC1007 (B) | 0 | 6 |

Kết quả: 7 đơn, **6 phép so sánh**.

## 4. Số phép so sánh và Big-O

Với kho A có n đơn, kho B có m đơn:

| Trường hợp | Số phép so sánh | Khi nào xảy ra (n, m >= 1) |
|---|---|---|
| Một kho rỗng (n = 0 hoặc m = 0) | 0 | Chỉ nối phần còn lại |
| Ít nhất | min(n, m) | Toàn bộ kho ít đơn hơn được lấy hết trước, ví dụ mọi đơn của nó sớm hơn mọi đơn kho kia |
| Nhiều nhất | n + m - 1 | Hai kho xen kẽ đến cuối, khi một kho hết thì kho kia chỉ còn 1 đơn |

- Mỗi phép so sánh đưa đúng 1 đơn vào `merged`, và đơn cuối cùng luôn được nối mà không cần so, nên tối đa là n + m - 1.
- Vòng lặp chỉ dừng khi một kho hết, nên cần ít nhất min(n, m) phép so sánh.
- Dữ liệu mẫu: min = 3, max = 6; thực tế 6 (trường hợp nhiều nhất).
- **Thời gian:** O(n + m), vì mỗi đơn được đưa vào `merged` đúng một lần (kể cả khi 0 phép so sánh vẫn phải chép đơn).
- **Bộ nhớ phụ:** O(n + m) cho list mới (và lát cắt tạm khi nối đuôi); các biến `i`, `j`, `c` là O(1).
- So với cách nối rồi sắp xếp lại: sắp xếp tổng quát cần O((n + m) log(n + m)) trong trường hợp xấu nhất, còn phép trộn tận dụng việc hai kho đã xếp sẵn.

## 5. Vì sao dùng <=

Giờ có dạng `HH:MM` đủ 2 chữ số, nên so sánh chuỗi cho đúng thứ tự thời gian.

Khi `A[i]` và `B[j]` cùng giờ:

- Với `<=`: điều kiện **đúng**, lấy `A[i]` (kho A) trước. `B[j]` đứng yên, chỉ được lấy khi giờ của `A[i]` tiếp theo lớn hơn nó hoặc kho A đã hết. Vì vậy mọi đơn kho A cùng giờ đều đứng trước đơn kho B.
- Với `<`: điều kiện `09:30 < 09:30` **sai**, chương trình rơi vào nhánh `else` và lấy đơn kho B trước, trái yêu cầu (`LC1004` đứng trước `LC1003`).

Thứ tự các đơn trong cùng một kho cũng được giữ nguyên, vì `i` và `j` chỉ tăng dần.
