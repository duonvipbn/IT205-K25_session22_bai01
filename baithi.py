'''
YÊU CẦU 1: BÁO CÁO PHÂN TÍCH DEBUGGING VÀ LOGGING
1. Sử dụng Conditional Breakpoint (Điểm dừng có điều kiện)
Cách thiết lập trên VS Code / Visual Studio:

Mở file mã nguồn trong IDE.

Di chuột về phía bên trái của số dòng chứa hàm get_shipping_rate (ví dụ: dòng có chữ if distance >= 20:), click chuột phải vào chấm đỏ mờ và chọn Add Conditional Breakpoint... (hoặc chọn Expression).

Nhập điều kiện: distance == 25 rồi nhấn Enter. Chấm đỏ sẽ xuất hiện thêm một dấu bằng = hoặc dấu hỏi chấm ? bên trong.

Nhấn F5 để chạy chương trình ở chế độ Debug. Hệ thống sẽ bỏ qua các lượt chạy khác và chỉ dừng lại chính xác khi biến distance có giá trị là 25.

Phân tích giá trị biến trong vùng nhớ (Variables Panel):

Trước khi chạy qua dòng if distance >= 20:: Biến base_rate đang lưu giá trị là 30000 (do phương thức là "express").

Sau khi dùng lệnh Step Over (F10) chạy qua dòng base_rate = 10000: Giá trị của base_rate trong bảng Variables lập tức bị ghi đè, chuyển từ 30000 thành 10000.

2. Debug luồng Logging
Nguyên nhân dòng logger.info(...) không hiển thị: Do hệ thống đang cấu hình mức log nền là level=logging.WARNING. Theo cơ chế phân cấp của thư viện logging trong Python, hệ thống sẽ chỉ in ra các log có mức độ nghiêm trọng bằng hoặc cao hơn mức được cấu hình (tức là chỉ in WARNING, ERROR, CRITICAL). Các log thuộc mức INFO và DEBUG có độ ưu tiên thấp hơn nên đã bị bộ lọc (Filter) chặn lại, không xuất ra Console.

Cách sửa:
Cần thay đổi tham số cấu hình trong hàm logging.basicConfig() từ level=logging.WARNING thành level=logging.INFO.

3. Báo cáo lỗi (Bug Report)
Vị trí lỗi: Dòng code base_rate = 10000 (nằm trong khối lệnh kiểm tra if distance >= 20:).

Nguyên nhân: Đây là một lỗi logic (Logic Bug). Thay vì cộng dồn (tăng thêm) chi phí phụ thu đường xa vào số tiền nền có sẵn bằng toán tử gán cộng (+=), lập trình viên thử việc lại sử dụng toán tử gán bằng (=). Điều này làm mất đi giá trị phí cơ sở ban đầu (30000 của express bị biến thành 10000), dẫn đến việc đi càng xa thì tổng chi phí vận chuyển lại càng rẻ — sai hoàn toàn với nghiệp vụ thực tế.

YÊU CẦU 2: REFACTOR & CLEAN CODE
Dưới đây là toàn bộ mã nguồn đã được sửa đổi triệt để các lỗi logic, nâng cấp hệ thống xử lý ngoại lệ theo chuẩn PEP 8 và cấu hình lại Logging Level:

'''
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)




def get_shipping_rate(method: str, distance: int) -> float:
    """Trả về chi phí vận chuyển cơ sở dựa trên phương thức và khoảng cách."""
    logger.info("Đang tính phí giao hàng cho phương thức %s với khoảng cách %s km", method, distance)
    

    if distance <= 0:
        logger.error("Lỗi dữ liệu đầu vào: Khoảng cách vận chuyển = %s", distance)
        raise ValueError("Distance must be positive")
    if method == "standard":
        base_rate = 15000.0
    elif method == "express":
        base_rate = 30000.0
    elif method == "next_day":
        base_rate = 50000.0
    else:
        base_rate = 20000.0

    if distance >= 20:
        base_rate += 10000.0
        logger.info("Áp dụng phụ thu đường xa (>= 20km): +10,000đ")
        
    return base_rate


def calculate_final_shipping(weight: float, distance: int, method: str) -> float:
    """Tính tổng chi phí vận chuyển cuối cùng dựa trên trọng lượng hàng hóa."""
    if weight < 0:
        logger.error("Lỗi dữ liệu đầu vào: Trọng lượng hàng hóa = %s", weight)
        raise ValueError("Trọng lượng hàng hóa không được âm")
        

    base_rate = get_shipping_rate(method, distance)

    total_cost = base_rate + (weight * 2000)
    
    logger.info("Kết quả thành công: Tổng phí vận chuyển cho đơn hàng = %s VNĐ", total_cost)
    return total_cost



if __name__ == "__main__":
    print("--- Thử nghiệm 1: Case đường xa (Kiểm tra xem lỗi logic đã hết chưa) ---")
    try:
        cost_1 = calculate_final_shipping(3.5, 25, "express")
        print(f"-> Kết quả Test 1: {cost_1} VNĐ (Kỳ vọng: 47000.0)\n")
    except ValueError as e:
        print(f"-> Gặp lỗi: {e}\n")

    print("--- Thử nghiệm 2: Case lỗi dữ liệu biên (Khoảng cách âm) ---")
    try:
        cost_2 = calculate_final_shipping(2.0, -5, "standard")
        print(f"-> Kết quả Test 2: {cost_2} VNĐ")
    except ValueError as e:
        print(f"-> Đã bắt được ngoại lệ thành công đúng chuẩn: {e}\n")

