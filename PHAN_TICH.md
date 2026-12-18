# Phân tích lỗi: gom chuyến theo quận

## 1. Chạy tay kịch bản (mã hiện tại)

Ba quận theo dõi là `Ba Đình`, `Cầu Giấy`, `Hai Bà Trưng`. Gọi **L** là list duy nhất do `dict.fromkeys(districts, [])` tạo ra; cả ba khóa đều trỏ tới L.

| Chuyến | groups sau chuyến |
|---|---|
| (khởi tạo) | Ba quận → L = `[]` |
| `CX101`, Ba Đình | Ba quận → L = `[CX101]` |
| `CX102`, Cầu Giấy | Ba quận → L = `[CX101, CX102]` |
| `CX103`, Ba Đình | Ba quận → L = `[CX101, CX102, CX103]` |
| `CX104`, Long Biên | L không đổi; `Khác` → `[CX104]` |
| `CX105`, Cầu Giấy | Ba quận → L = `[CX101, CX102, CX103, CX105]`; `Khác` → `[CX104]` |
| `CX106`, Ba Đình | Ba quận → L = `[CX101, CX102, CX103, CX105, CX106]`; `Khác` → `[CX104]` |
| `CX107`, Gia Lâm | L không đổi; `Khác` → `[CX107]` (mất `CX104`) |

Cuối cùng `groups` có 4 khóa nhưng chỉ có **2 đối tượng list**: L và list của `Khác`. Kiểm chứng bằng `id`:

```python
print(len({id(codes) for codes in groups.values()}))   # mã cũ: 2, sau khi sửa: 4
```

## 2. Vì sao các quận dùng chung list

Python tính các đối số **trước** khi gọi hàm, nên `[]` trong `dict.fromkeys(districts, [])` chỉ được tạo một lần. `fromkeys` gán chính list đó cho mọi khóa, không sao chép. Vì vậy `groups["Ba Đình"].append(...)` sửa luôn list mà hai quận kia đang trỏ tới.

Sửa phần khởi tạo:

```python
groups = {district: [] for district in districts}
```

Trong dict comprehension, biểu thức `[]` chạy lại ở mỗi vòng, nên mỗi quận nhận một list mới.

## 3. Lỗi của khóa "Khác"

Dòng gây lỗi là `groups["Khác"] = [code]`. Phép gán này thay list cũ bằng list mới chỉ có một chuyến. Bình thường từ chuyến thứ hai, `"Khác"` đã có trong `groups`, nhưng điều kiện `if` kiểm tra **tên quận thật** (`"Gia Lâm"`), không phải `"Khác"`, nên chương trình vẫn vào nhánh `else` và ghi đè.

Cách dùng trong bài:

```python
groups.setdefault("Khác", []).append(code)
```

Cách tương đương, dùng `if`:

```python
if "Khác" not in groups:
    groups["Khác"] = []
groups["Khác"].append(code)
```

Hai cách **cùng độ phức tạp**: O(1) trung bình cho mỗi chuyến. Khác biệt chỉ ở hằng số: `setdefault` luôn tạo một list rỗng làm đối số, kể cả khi không dùng tới; cách `if` tra khóa nhiều lần hơn.

## 4. max(groups, key=len) so sánh gì

Duyệt một dict là duyệt các **khóa**, nên `key=len` tính độ dài tên quận:

| Khóa | `len(khóa)` | Số chuyến đúng |
|---|---|---|
| `Ba Đình` | 7 | 3 |
| `Cầu Giấy` | 8 | 2 |
| `Hai Bà Trưng` | **12** | 0 |
| `Khác` | 4 | 2 |

`Hai Bà Trưng` có tên dài nhất nên được chọn, dù không có chuyến nào.

Viết lại bằng một vòng lặp, so sánh số chuyến:

```python
best = None
for district, codes in groups.items():
    if best is None or len(codes) > len(groups[best]):
        best = district
return best
```

Khi `groups` rỗng, vòng lặp không chạy lần nào và hàm trả `None`, nên không cần nhánh kiểm tra riêng.

## 5. Quy tắc khi bằng nhau

- Với `>`: quận đến sau chỉ thay `best` khi có **nhiều hơn hẳn**, nên khi bằng nhau thì quận đứng **trước** được giữ.
- Với `>=`: quận đến sau thay `best` cả khi bằng, nên quận đứng **sau cùng** trong nhóm bằng nhau được chọn.

Đặc tả cần quy tắc rõ ràng vì nếu không, hai cách viết đều "đúng" nhưng cho hai kết quả khác nhau: cùng một dữ liệu, xe dự phòng có thể bị điều tới hai nơi. Có quy tắc thì kết quả mới xác định và kiểm thử được.

## 6. Độ phức tạp

Với n chuyến và k quận theo dõi:

| Hàm | Thời gian | Lý do |
|---|---|---|
| `group_by_district` | **O(n + k)** trung bình | Tạo k list rỗng: O(k). Mỗi chuyến tra dict và `append`: O(1), tổng O(n) |
| `busiest` | **O(k)** | Duyệt tối đa k + 1 khóa, `len` của list là O(1) |

`district in groups` tra bảng băm nên tốn **O(1) trung bình**. `district in districts` phải so sánh lần lượt trong list, tốn O(k) cho mỗi chuyến, làm cả hàm thành O(n·k).

## 7. Thứ tự khóa

Thứ tự khóa là thứ tự của `districts`, rồi tới `"Khác"` nếu có.

Từ Python 3.7, dict giữ **thứ tự thêm khóa**. Các quận được thêm hết ở bước khởi tạo, trước khi xét chuyến đầu tiên; `"Khác"` chỉ được thêm trong vòng lặp sau đó nên luôn đứng cuối. `append` vào list của một khóa có sẵn không làm đổi vị trí khóa. Vì vậy không cần sắp xếp.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| **Không có chuyến**: `[]`; quận `Ba Đình, Cầu Giấy` | `{'Ba Đình': [], 'Cầu Giấy': []}`, không có `Khác`; đông nhất: `Ba Đình` (cùng 0 chuyến, lấy quận trước) | Đúng |
| **Mọi chuyến ngoài danh sách**: `CX1` Long Biên, `CX2` Gia Lâm; quận `Ba Đình` | `{'Ba Đình': [], 'Khác': ['CX1', 'CX2']}`; đông nhất: `Khác` | Đúng |
| **Danh sách quận rỗng**: `CX1` Ba Đình, `CX2` Cầu Giấy; quận `[]` | `{'Khác': ['CX1', 'CX2']}`; đông nhất: `Khác` | Đúng |
| **Hai quận bằng nhau**: `CX1` Cầu Giấy, `CX2` Ba Đình; quận `Ba Đình, Cầu Giấy` | `{'Ba Đình': ['CX2'], 'Cầu Giấy': ['CX1']}`; đông nhất: `Ba Đình` | Đúng |
| **Tên dài nhất, ít chuyến nhất**: `CX1`, `CX2` Ba Đình, `CX3` Hai Bà Trưng; quận `Hai Bà Trưng, Ba Đình` | `{'Hai Bà Trưng': ['CX3'], 'Ba Đình': ['CX1', 'CX2']}`; đông nhất: `Ba Đình` | Đúng |

Lưu ý: `busiest` xét mọi khóa trong `groups`, kể cả `"Khác"`, vì đặc tả không loại trừ khóa này. Nếu trưởng ca chỉ muốn điều xe tới một quận cụ thể thì cần bổ sung quy tắc cho trường hợp `"Khác"` đông nhất.

Kết quả chạy: `python gom_chuyen.py` in đúng 5 dòng của đề. `pytest -q`: mã cũ `4 failed, 1 passed`; sau khi sửa `5 passed`.
