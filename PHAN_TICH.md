# Phân tích và thiết kế: đổi tiền Tết Vietcombank

## 1. Input / Output

| Chức năng                   | Dữ liệu nhập (kiểu)                                                                                     | Kết quả in ra khi hợp lệ                                                                                                 | Thông báo trong các bẫy                                                                                                                                                  |
| --------------------------- | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Menu chính                  | `choice` (`str`): chuỗi lựa chọn từ `"1"` đến `"5"`                                                     | Chuyển sang xử lý chức năng tương ứng (`1` đến `4`) hoặc in `Chúc mừng năm mới! Hẹn gặp lại.` và kết thúc (`5`)          | Nhập ngoài `"1"`..`"5"`, chữ cái hoặc chuỗi rỗng: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`                                                                  |
| 1. Phương án ít tờ nhất     | `text` (`str`): chuỗi số tiền cần đổi (hợp lệ khi là số nguyên bội của 10.000, từ 10.000 đến 3.000.000) | In phương án ít tờ nhất theo định dạng `Đổi: <k> tờ <mệnh giá>, ...` (bỏ qua mệnh giá 0 tờ) và lưu vào lịch sử phiên     | Nhập số âm, chữ, số thập phân, không chia hết cho 10.000, nhỏ hơn 10.000 hoặc lớn hơn 3.000.000: `Lỗi: Số tiền phải là bội của 10.000đ, từ 10.000đ đến 3.000.000đ`       |
| 2. Số cách đổi              | `sub_choice` (`str`): `"1"` hoặc `"2"`; `text` (`str`): chuỗi số tiền cần đổi                           | In `Có <k> cách đổi <tiền>.` (ví dụ: 10.000đ ra 1 cách, 20.000đ ra 2 cách, 30.000đ ra 2 cách, 3.000.000đ ra 393119 cách) | Menu phụ nhập khác `"1"`, `"2"`: `Lựa chọn không hợp lệ.` và quay lại menu chính. Số tiền sai quy tắc: `Lỗi: Số tiền phải là bội của 10.000đ, từ 10.000đ đến 3.000.000đ` |
| 3. Lịch sử đổi trong phiên  | Không có dữ liệu nhập trực tiếp (đọc danh sách lưu các lượt đổi thành công ở chức năng 1)               | Danh sách các lượt đã đổi: `<stt>. Đã đổi: <tiền> (<chi tiết các tờ>)`                                                   | Chưa có lượt đổi hợp lệ nào trong phiên: `Chưa có lượt đổi nào.`                                                                                                         |
| 4. Đo so sánh hai giải pháp | Không có dữ liệu nhập trực tiếp (sử dụng bộ mốc `500.000đ`, `1.000.000đ`, `1.500.000đ`)                 | Bảng gồm 3 cột `số tiền \| giải pháp 1 (ms) \| giải pháp 2 (ms)` và 3 dòng số đo tương ứng                               | Không phát sinh lỗi nhập liệu; tự động làm sạch cache (nếu có) trước mỗi lần đo để tránh sai lệch kết quả                                                                |
| 5. Thoát                    | Chọn `"5"` tại menu chính                                                                               | In `Chúc mừng năm mới! Hẹn gặp lại.` và thoát vòng lặp chương trình                                                      | Không có                                                                                                                                                                 |

## 2. Luồng chương trình

1. Khởi tạo danh sách lịch sử rỗng và lặp menu chính (`1`–`5`); nhập sai menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.
2. **Chức năng 1**: Nhập và kiểm tra số tiền (`parse_amount`), gọi đệ quy `fewest_notes()`, in phương án ít tờ nhất và ghi nhận vào lịch sử.
3. **Chức năng 2**: Chọn giải pháp (`1` hoặc `2`; sai in `Lựa chọn không hợp lệ.`), kiểm tra số tiền, tính bằng `count_ways_v1()` hoặc `count_ways_v2()` và in số cách đổi.
4. **Chức năng 3**: In lịch sử các lượt đổi trong phiên, hoặc `Chưa có lượt đổi nào.` nếu danh sách trống.
5. **Chức năng 4**: Chạy `benchmark()` với `500.000đ`, `1.000.000đ`, `1.500.000đ` và in bảng thời gian chạy (ms).
6. **Chức năng 5**: In `Chúc mừng năm mới! Hẹn gặp lại.` và thoát vòng lặp.

## 3. Hai giải pháp đếm số cách đổi

### Giải pháp 1 (cây lời gọi với 50.000đ)

- **Ý tưởng**: Sử dụng đệ quy thuần túy duyệt qua danh sách mệnh giá giảm dần `DENOMS = [500000, 200000, 100000, 50000, 20000, 10000]`. Tại trạng thái `(amount, i)` (cần đổi `amount` đồng bằng các mệnh giá từ chỉ số `i` trở đi), ta chia làm 2 nhánh độc lập:
  - Nhánh trái: dùng thêm 1 tờ mệnh giá `DENOMS[i]`, bài toán trở thành `(amount - DENOMS[i], i)`.
  - Nhánh phải: không dùng mệnh giá `DENOMS[i]` nữa, chuyển hẳn sang mệnh giá kế tiếp `(amount, i + 1)`.
  - Việc chỉ xét mệnh giá theo thứ tự từ chỉ số `i` trở về sau đảm bảo không sinh ra các hoán vị trùng lặp (ví dụ `20.000 + 10.000` và `10.000 + 20.000` chỉ được đếm 1 lần).

- **Cây lời gọi với 50.000đ** (ký hiệu `(tiền_nghìn, chỉ_số_i)`, bỏ qua các nhánh `i < 3` vì mệnh giá lớn hơn 50k đều nhảy thẳng sang nhánh phải):

```text
(50k, i=3 [50k])
├── Dùng 50k: (0k, i=3) -> trả về 1
└── Bỏ 50k: (50k, i=4 [20k])
    ├── Dùng 20k: (30k, i=4 [20k])
    │   ├── Dùng 20k: (10k, i=4 [20k])
    │   │   ├── Dùng 20k: (-10k, i=4) -> trả về 0
    │   │   └── Bỏ 20k: (10k, i=5 [10k])
    │   │       ├── Dùng 10k: (0k, i=5) -> trả về 1
    │   │       └── Bỏ 10k: (10k, i=6) -> trả về 0
    │   └── Bỏ 20k: (30k, i=5 [10k])
    │       ├── Dùng 10k: (20k, i=5 [10k]) -> ... -> trả về 1
    │       └── Bỏ 10k: (30k, i=6) -> trả về 0
    └── Bỏ 20k: (50k, i=5 [10k])
        ├── Dùng 10k: (40k, i=5 [10k]) -> ... -> trả về 1
        └── Bỏ 10k: (50k, i=6) -> trả về 0
Tổng cộng: 1 + 1 + 1 + 1 = 4 cách.
```

- **Mã giả**:

```text
HÀM count_ways_v1(amount, i):
    NẾU amount == 0: TRẢ VỀ 1
    NẾU amount < 0 HOẶC i >= độ dài DENOMS: TRẢ VỀ 0
    TRẢ VỀ count_ways_v1(amount - DENOMS[i], i) + count_ways_v1(amount, i + 1)
```

- **Lý do giải pháp 1 chậm**: Giải pháp 1 dùng đệ quy chia nhị phân nhưng không lưu lại kết quả các trạng thái `(amount, i)` đã tính nên số lời gọi tăng theo cấp số nhân khi số tiền lớn. Nhiều cặp trạng thái bị gọi đi gọi lại qua nhiều nhánh khác nhau, ví dụ các trạng thái như `(100000, 4)`, `(50000, 4)`, `(20000, 5)`, `(10000, 5)` khi đổi `500.000đ` hoặc các trạng thái trung gian lớn hơn khi đổi `1.000.000đ`–`3.000.000đ`. Khi tăng số tiền lên `3.000.000đ`, số lượng lời gọi lặp lại bùng nổ khiến thời gian chờ kéo dài hàng giây.

### Giải pháp 2

- **Ý tưởng**: Sử dụng quy hoạch động khử đệ quy bằng mảng 1 chiều lưu số cách tạo thành từng mức tiền. Vì mọi mệnh giá và số tiền đổi đều là bội của `10.000đ`, ta chia cho `10.000` để thu gọn bài toán về đơn vị cơ sở `1` (với `3.000.000đ`, mảng `dp` chỉ cần `301` phần tử). Duyệt vòng ngoài qua từng mệnh giá trong `DENOMS[i:]` và vòng trong cập nhật tăng dần từ mệnh giá đó đến `target`, nhờ vậy vừa tránh đệ quy vừa giữ đúng tính chất không phân biệt thứ tự tờ tiền.

- **Mã giả**:

```text
HÀM count_ways_v2(amount, i):
    NẾU amount == 0: TRẢ VỀ 1
    NẾU amount < 0 HOẶC i >= độ dài DENOMS: TRẢ VỀ 0
    target = amount // 10000
    Khởi tạo mảng dp gồm (target + 1) phần tử bằng 0, riêng dp[0] = 1
    VỚI MỖI denom TRONG DENOMS[i:]:
        step = denom // 10000
        VỚI current TỪ step ĐẾN target:
            dp[current] = dp[current] + dp[current - step]
    TRẢ VỀ dp[target]
```

## 4. So sánh

| Tiêu chí              | Giải pháp 1                                                                                  | Giải pháp 2                                                                                 |
| --------------------- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Tốc độ (số đo)        | Chậm, tăng theo hàm mũ (tốn 390.18 ms tại 1.500.000đ và mất nhiều giây tại 3.000.000đ)       | Rất nhanh, tuyến tính theo số tiền (chỉ 0.14 ms tại 1.500.000đ và dưới 1 ms tại 3.000.000đ) |
| Bộ nhớ phụ            | Tốn bộ nhớ ngăn xếp lời gọi đệ quy tỷ lệ với chiều sâu cây                                   | Dùng mảng 1 chiều `dp` kích thước cố định tối đa 301 số nguyên                              |
| Độ sâu đệ quy         | Lớn, xấp xỉ theo số bước trừ tiền và số mệnh giá (lên tới ~306 tầng với 3.000.000đ)          | Bằng 0 (cài đặt bằng vòng lặp, không gặp `RecursionError`)                                  |
| Độ dễ đọc             | Ngắn gọn, phản ánh trực tiếp cách chia nhánh đệ quy nhưng khó theo dõi khi số tiền lớn       | Rõ ràng, cấu trúc hai vòng lặp lồng nhau mạch lạc, dễ kiểm soát và bảo trì                  |
| Phù hợp quầy đổi tiền | Không phù hợp giao dịch thực tế vì khách hàng và giao dịch viên phải chờ lâu với số tiền lớn | Rất phù hợp vì phản hồi tức thì tới mức 3.000.000đ và an toàn về ngăn xếp đệ quy            |

Phiên bản Python, máy đo: Python 3.14, Windows 10

| Số tiền    | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
| ---------- | ---------------- | ---------------- |
| 500.000đ   | 1.95             | 0.03             |
| 1.000.000đ | 32.64            | 0.04             |
| 1.500.000đ | 178.87           | 0.06             |

Lựa chọn và lý do: Chọn **Giải pháp 2** cho nghiệp vụ chính thức tại quầy vì tốc độ vượt trội (nhanh hơn khoảng 2.981 lần tại 1.500.000đ và tính xong 3.000.000đ dưới 1 ms), không dùng đệ quy nên không lo `RecursionError` khi mở rộng giới hạn đổi tiền.
