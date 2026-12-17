# Phân tích và thiết kế: hàng chờ ưu tiên khách TikiNOW

## 1. Input / Output

| Hàm / phương thức | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `code` (`str`), `is_vip` (`bool`, mặc định `False`) | `True` | Bay 4 (trùng mã đang chờ): `False`, giữ nguyên hàng. Bay 5 (thêm lại sau khi rỗng): `True`. |
| `serve` | Không có | Mã khách tiếp theo; `None` nếu rỗng | Bay 1: chỉ VIP phục vụ liên tục, chỉ thường theo thứ tự. Bay 2: phục vụ 1 thường thì reset chuỗi VIP về `0`. Bay 3: đủ 3 VIP khi thường rỗng, khách thường vào thì phục vụ ngay lượt sau. Bay 5: rỗng trả `None`, giữ đếm `0`. |
| `waiting` | Không có | `(số VIP, số thường)` | Luôn đúng số lượng hiện tại mỗi hàng. |
| `serve_all` | `desk` (`PriorityDesk`) | `list` mã khách theo thứ tự | Bay 1: đủ danh sách 1 loại. Bay 5: 8.000 khách xong dưới 1 giây; rỗng trả `[]`. |

## 2. Thông tin lưu thêm; bảng điều kiện chọn hàng

Lưu thêm `vip_streak` (`int`, khởi tạo `0`), `active_codes` (`set` mã đang chờ để kiểm tra trùng O(1)), và hằng số `VIP_STREAK = 3`.

| VIP đang chờ | Thường đang chờ | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|
| Không | Không | Bất kỳ | `None` (`vip_streak = 0`) |
| Có | Không | Bất kỳ | Đầu `vip` (`popleft()`), `vip_streak + 1` |
| Không | Có | Bất kỳ | Đầu `normal` (`popleft()`), `vip_streak = 0` |
| Có | Có | Nhỏ hơn `VIP_STREAK` | Đầu `vip` (`popleft()`), `vip_streak + 1` |
| Có | Có | Lớn hơn hoặc bằng `VIP_STREAK` | Đầu `normal` (`popleft()`), `vip_streak = 0` |

## 3. Chạy tay ví dụ và bẫy 3

### Ví dụ mục 2.4 (`T1, T2` thường; `V1..V5` VIP)

| Lượt | Hàng VIP | Hàng thường | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|---|
| 1 | `['V1', 'V2', 'V3', 'V4', 'V5']` | `['T1', 'T2']` | `0` | `'V1'` (thành `1`) |
| 2 | `['V2', 'V3', 'V4', 'V5']` | `['T1', 'T2']` | `1` | `'V2'` (thành `2`) |
| 3 | `['V3', 'V4', 'V5']` | `['T1', 'T2']` | `2` | `'V3'` (thành `3`) |
| 4 | `['V4', 'V5']` | `['T1', 'T2']` | `3` | `'T1'` (thành `0`) |
| 5 | `['V4', 'V5']` | `['T2']` | `0` | `'V4'` (thành `1`) |
| 6 | `['V5']` | `['T2']` | `1` | `'V5'` (thành `2`) |
| 7 | `[]` | `['T2']` | `2` | `'T2'` (thành `0`) |
| 8 | `[]` | `[]` | `0` | `None` (thành `0`) |

### Bẫy 3 (`V1..V4` trước, thêm `T1` sau 3 lượt VIP)

| Lượt | Hàng VIP | Hàng thường | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|---|
| 1..3 | `['V4']` (sau 3 lượt) | `[]` | `2` rồi thành `3` | `'V1'`, `'V2'`, `'V3'` |
| Thêm `'T1'` | `['V4']` | `['T1']` | `3` | Chưa phục vụ |
| 4 | `['V4']` | `['T1']` | `3` | `'T1'` (thành `0`) |
| 5 | `['V4']` | `[]` | `0` | `'V4'` (thành `1`) |

## 4. Vì sao dùng deque

- `deque.popleft()` và `append()` đều O(1), còn `list.pop(0)` tốn O(n) nên kém hiệu quả với hàng đợi lớn hoặc 8.000 khách.
- Đổi sang 5 VIP rồi 2 thường: phải sửa ngưỡng đếm, thêm đếm khách thường liên tiếp và nhánh chọn trong `serve()`. Để không sửa logic khi đổi số, đưa hạn mức VIP và thường thành cấu hình/tham số và dùng chung một quy tắc chuyển lượt.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Bay 1a: 5 VIP `V0..V4`, `serve_all` | `['V0', 'V1', 'V2', 'V3', 'V4']` | Điền sau khi chạy |
| Bay 1b: 3 thường `T1..T3`, `serve_all` | `['T1', 'T2', 'T3']` | Điền sau khi chạy |
| Bay 2: 3 VIP, 1 thường, rồi thêm `V10..V12` và `T10` | `'V10'`, `'V11'`, `'V12'`, `'T10'` | Điền sau khi chạy |
| Bay 3: 3 VIP khi thường rỗng, thêm `'T1'`, `serve()` | `'T1'` | Điền sau khi chạy |
| Bay 4: `add('V2', True)` và `add('V2', False)` khi đang chờ | `False`, giữ nguyên hàng | Điền sau khi chạy |
| Bay 5: rỗng trả `None`, thêm lại và 8.000 khách | `None`, đúng thứ tự, dưới 1 giây | Điền sau khi chạy |

## 6. Độ phức tạp

Gọi `v` là số VIP chờ, `t` là số thường chờ:
- `add`: O(1) (`set` tra cứu và `deque.append` đều O(1)).
- `serve`: O(1) (`deque.popleft` và `set.discard` đều O(1)).
- `waiting`: O(1) (`len` của `deque` là O(1)).
- `serve_all`: O(v + t) (gọi `serve()` một lần cho mỗi khách).