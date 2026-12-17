"""Hàng chờ chăm sóc khách hàng Tiki có ưu tiên khách TikiNOW (VIP) nhưng không bỏ quên khách thường."""


from collections import deque

VIP_STREAK = 3


class PriorityDesk:
    """Hai hàng chờ: khách VIP (TikiNOW) và khách thường; VIP được phục vụ trước, nhưng sau 3 khách VIP liên tiếp mà có khách thường đang chờ thì phục vụ một khách thường."""

    def __init__(self):
        self.vip = deque()
        self.normal = deque()
        self.vip_streak = 0
        self.active_codes = set()

    def add(self, code, is_vip=False):
        """Thêm khách vào cuối hàng tương ứng; mã đã có trong một trong hai hàng thì trả False."""
        #Kiểm tra code có tồn tại
        if code in self.active_codes:
            return False
        self.active_codes.add(code)
        if is_vip:
            self.vip.append(code)
        else:
            self.normal.append(code)
        return True

    def serve(self):
        """Mã khách được phục vụ tiếp theo theo quy tắc ưu tiên; cả hai hàng rỗng trả None."""
        has_vip = len(self.vip) > 0
        has_normal = len(self.normal) > 0

        if not has_vip and not has_normal:
            self.vip_streak = 0
            return None
        #Khach o hang vip
        if has_vip and not has_normal:
            code = self.vip.popleft()
            self.active_codes.discard(code)
            self.vip_streak += 1
            return code
        #Khach o hang normal
        if not has_vip and has_normal:
            code = self.normal.popleft()
            self.active_codes.discard(code)
            self.vip_streak = 0
            return code
        if self.vip_streak >= VIP_STREAK:
            code = self.normal.popleft()
            self.active_codes.discard(code)
            self.vip_streak = 0
            return code
        code = self.vip.popleft()
        self.active_codes.discard(code)
        self.vip_streak += 1
        return code

    def waiting(self):
        """Bộ (số khách VIP đang chờ, số khách thường đang chờ)."""
        return (len(self.vip), len(self.normal))


def serve_all(desk):
    """List mã khách theo thứ tự được phục vụ cho tới khi hết hàng."""
    served_order = []
    while True:
        code = desk.serve()
        if code is None:
            break
        served_order.append(code)
    return served_order

if __name__ == "__main__":
    desk = PriorityDesk()
    for code in ("T1", "T2"):
        desk.add(code)
    for code in ("V1", "V2", "V3", "V4", "V5"):
        desk.add(code, is_vip=True)
    print("Thêm trùng V2:", desk.add("V2", is_vip=True), "| đang chờ (VIP, thường):", desk.waiting())
    print("Thứ tự phục vụ:", serve_all(desk))
    only_vip = PriorityDesk()
    for k in range(5):
        only_vip.add(f"V{k}", is_vip=True)
    print("Chỉ có VIP:", serve_all(only_vip))
