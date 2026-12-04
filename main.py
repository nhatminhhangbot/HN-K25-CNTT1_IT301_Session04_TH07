"""Chương trình menu dòng lệnh quầy đổi tiền Tết Vietcombank. Chạy: python main.py"""
from doi_tien import money, parse_amount, count_ways_v1, count_ways_v2, fewest_notes, benchmark

AMOUNTS = (500000, 1000000, 1500000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETCOMBANK HOÀN KIẾM - ĐỔI TIỀN MỚI =====")
    print("1. Phương án ít tờ nhất")
    print("2. Số cách đổi")
    print("3. Lịch sử đổi trong phiên")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def handle_fewest_notes(history):
    """Chức năng 1: Tính và in phương án ít tờ nhất, đồng thời lưu vào lịch sử phiên."""
    raw_amount = input("Số tiền đổi (đồng): ")
    try:
        amount = parse_amount(raw_amount)
    except ValueError as err:
        print(f"Lỗi: {err}")
        return

    notes = fewest_notes(amount)
    details = ", ".join(f"{count} tờ {money(denom)}" for denom, count in notes)
    print(f"Đổi: {details}")
    history.append((amount, notes))


def handle_count_ways():
    """Chức năng 2: Menu phụ chọn giải pháp và tính số cách đổi tiền."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    sub_choice = input("Chọn giải pháp: ").strip()
    if sub_choice not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return

    raw_amount = input("Số tiền đổi (đồng): ")
    try:
        amount = parse_amount(raw_amount)
    except ValueError as err:
        print(f"Lỗi: {err}")
        return

    ways = count_ways_v1(
        amount) if sub_choice == "1" else count_ways_v2(amount)
    print(f"Có {ways} cách đổi {money(amount)}.")


def handle_history(history):
    """Chức năng 3: Hiển thị các lượt đổi đã thực hiện ở chức năng 1 trong phiên."""
    if not history:
        print("Chưa có lượt đổi nào.")
        return

    for index, (amount, notes) in enumerate(history, start=1):
        details = ", ".join(
            f"{count} tờ {money(denom)}" for denom, count in notes)
        print(f"{index}. Đã đổi: {money(amount)} ({details})")


def handle_benchmark():
    """Chức năng 4: Đo và in bảng so sánh thời gian chạy hai giải pháp."""
    rows = benchmark(AMOUNTS)
    print("số tiền | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for amount, ms_v1, ms_v2 in rows:
        print(f"{money(amount)} | {ms_v1} | {ms_v2}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    session_history = []

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_fewest_notes(session_history)
        elif choice == "2":
            handle_count_ways()
        elif choice == "3":
            handle_history(session_history)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Chúc mừng năm mới! Hẹn gặp lại.")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
