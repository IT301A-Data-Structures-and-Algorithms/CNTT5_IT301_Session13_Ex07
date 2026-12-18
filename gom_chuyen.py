"""Gom chuyến đi Xanh SM theo quận cho bảng điều phối khung giờ cao điểm."""


def group_by_district(trips, districts):
    # trips: list các cặp (mã chuyến, quận đón khách); districts: list quận cần hiển thị.
    # Trả dict: mỗi quận trong districts (đúng thứ tự, kể cả quận chưa có chuyến) -> list mã chuyến
    # theo thứ tự trong trips; chuyến ở quận ngoài districts gom vào khóa "Khác" (chỉ có khi có ít nhất một chuyến).
    # Biểu thức [] chạy lại ở mỗi vòng nên mỗi quận có một list riêng
    # (dict.fromkeys(districts, []) chỉ tạo một list rồi dùng chung cho mọi khóa).
    groups = {district: [] for district in districts}
    for code, district in trips:
        if district in groups:   # tra khóa trong dict: O(1) trung bình
            groups[district].append(code)
        else:
            # Lần đầu tạo list rỗng, các lần sau lấy lại list đã có nên không mất chuyến cũ
            groups.setdefault("Khác", []).append(code)
    return groups


def busiest(groups):
    # Quận có nhiều chuyến nhất; bằng nhau thì lấy quận đứng trước. groups rỗng thì trả None.
    best = None
    for district, codes in groups.items():
        # Dùng > (không phải >=) để khi bằng nhau vẫn giữ quận đứng trước
        if best is None or len(codes) > len(groups[best]):
            best = district
    return best


if __name__ == "__main__":
    trips = [("CX101", "Ba Đình"), ("CX102", "Cầu Giấy"), ("CX103", "Ba Đình"), ("CX104", "Long Biên"),
             ("CX105", "Cầu Giấy"), ("CX106", "Ba Đình"), ("CX107", "Gia Lâm")]
    groups = group_by_district(trips, ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"])
    for district in groups:
        print(district, "->", groups[district])
    print("Đông nhất:", busiest(groups))
