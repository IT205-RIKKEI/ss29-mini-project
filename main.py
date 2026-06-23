import logging
import re
from abc import ABC, abstractmethod

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_id, name):
        self._id = device_id
        self._name = name
        self.__operating_hours = 0

    @property
    def operating_hours(self):
        return self.__operating_hours

    def _add_hours(self, hours):
        self.__operating_hours += hours

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = value.strip().upper()

    @abstractmethod
    def track_performance(self):
        pass

    @abstractmethod
    def run_diagnostic(self):
        pass

    def __add__(self, other):
        logger.debug(f"__add__ called: {self._id} + {other}")
        if not isinstance(other, BaseDevice):
            raise TypeError("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        logger.debug(f"__lt__ called: {self._id} < {other}")
        if not isinstance(other, BaseDevice):
            raise TypeError("[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.")
        return self.operating_hours < other.operating_hours

    @staticmethod
    def validate_device_code(device_code):
        logger.debug(f"validate_device_code called with: {device_code}")
        return len(device_code) == 10 and bool(re.match(r'^[A-Za-z]', device_code))

    @classmethod
    def update_maintenance_cost(cls, new_cost):
        logger.debug(f"update_maintenance_cost called with: {new_cost}")
        cls.base_maintenance_cost = new_cost
        logger.info(f"Chi phí bảo trì cập nhật thành: {new_cost}")


class ProductionRobot(BaseDevice):
    def __init__(self, device_id, name, completed_products=0):
        super().__init__(device_id, name)
        self.completed_products = completed_products

    def track_performance(self):
        logger.debug(f"track_performance (ProductionRobot) called for {self._id}")
        if self.operating_hours == 0:
            return 0.0
        oee = self.completed_products / (self.operating_hours * 50) * 100
        return oee

    def run_diagnostic(self):
        logger.debug(f"run_diagnostic (ProductionRobot) called for {self._id}")
        if self.completed_products > 10000:
            logger.warning(f"Thiết bị {self._id} vượt ngưỡng sản lượng bảo dưỡng.")
            return f"Cảnh báo: Cần bảo dưỡng cơ khí! (Sản lượng: {self.completed_products} sản phẩm > 10,000)"
        return f"Bình thường: Sản lượng hiện tại {self.completed_products} sản phẩm. Thiết bị hoạt động ổn định."


class ThermalSensor(BaseDevice):
    def __init__(self, device_id, name, current_temperature=0.0, safety_threshold=80.0):
        super().__init__(device_id, name)
        self.current_temperature = current_temperature
        self.safety_threshold = safety_threshold

    def track_performance(self):
        logger.debug(f"track_performance (ThermalSensor) called for {self._id}")
        return self.current_temperature - self.safety_threshold

    def run_diagnostic(self):
        logger.debug(f"run_diagnostic (ThermalSensor) called for {self._id}")
        if self.current_temperature > self.safety_threshold:
            logger.warning(f"Thiết bị {self._id} vượt ngưỡng nhiệt!")
            return f"Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ hiện tại: {self.current_temperature} độ C / Ngưỡng an toàn: {self.safety_threshold} độ C)"
        return f"An toàn: Nhiệt độ hiện tại {self.current_temperature} độ C / Ngưỡng an toàn: {self.safety_threshold} độ C"


class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_id, name, completed_products=0, current_temperature=0.0, safety_threshold=80.0):
        ProductionRobot.__init__(self, device_id, name, completed_products)
        self.current_temperature = current_temperature
        self.safety_threshold = safety_threshold

    def track_performance(self):
        logger.debug(f"track_performance (HybridSmartActuator) called for {self._id}")
        oee = ProductionRobot.track_performance(self)
        thermal_delta = ThermalSensor.track_performance(self)
        return oee, thermal_delta

    def run_diagnostic(self):
        logger.debug(f"run_diagnostic (HybridSmartActuator) called for {self._id}")
        robot_result = ProductionRobot.run_diagnostic(self)
        sensor_result = ThermalSensor.run_diagnostic(self)
        return robot_result, sensor_result


class MQTTEngineGateway:
    def process_stream(self, device):
        logger.info(f"MQTT process_stream cho thiết bị {device._id}")
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Dữ liệu của thiết bị {device._id} đã được đóng gói và xuất chuỗi luồng thành công.")


class ERPReportGateway:
    def process_stream(self, device):
        logger.info(f"ERP process_stream cho thiết bị {device._id}")
        print("[Hệ thống ERP Report]: Đang kết nối với phần mềm quản trị doanh nghiệp...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Dữ liệu của thiết bị {device._id} đã được đồng bộ vào hệ thống ERP thành công.")


def export_telemetry_data(data_gateway, device_object):
    logger.debug(f"export_telemetry_data called for {device_object._id}")
    try:
        data_gateway.process_stream(device_object)
    except AttributeError:
        logger.error("Duck Typing thất bại: cổng ngoại vi không có process_stream")
        print("[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.")


def get_positive_number(prompt, allow_float=False):
    while True:
        raw = input(prompt)
        try:
            val = float(raw) if allow_float else int(raw)
            if val <= 0:
                raise ValueError
            return val
        except ValueError:
            logger.error(f"Nhập sai định dạng số: '{raw}'")
            print("[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.")


def get_device_id(prompt):
    while True:
        code = input(prompt)
        if BaseDevice.validate_device_code(code):
            return code
        logger.error(f"Mã thiết bị không hợp lệ: '{code}'")
        print("[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.")


def get_device_name(prompt):
    while True:
        raw = input(prompt)
        if raw.strip():
            return raw.strip().upper()
        print("[Lỗi]: Tên thiết bị không được để trống! Vui lòng nhập lại.")


def func1_register(devices_list):
    print("--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")
    print("1. Production Robot (Robot sản xuất lắp ráp)")
    print("2. Thermal Sensor (Cảm biến nhiệt độ)")
    print("3. Hybrid Smart Actuator (Thiết bị truyền động lai)")
    type_choice = input("Chọn phân loại thiết bị (1-3): ")
    device_id = get_device_id("Nhập mã thiết bị 10 ký tự: ")
    device_name = get_device_name("Nhập tên thiết bị: ")
    match type_choice:
        case "1":
            device = ProductionRobot(device_id, device_name)
            device.name = device_name
            devices_list.append(device)
            logger.info(f"Đăng ký ProductionRobot thành công: {device_id}")
            print(f"[Thành công]: Đăng ký Robot sản xuất thành công!")
            print(f"Tên thiết bị: {device.name}")
            print(f"Mã thiết bị: {device._id}")
            return device
        case "2":
            safety = get_positive_number("Nhập ngưỡng nhiệt độ an toàn (độ C): ", allow_float=True)
            device = ThermalSensor(device_id, device_name, safety_threshold=safety)
            device.name = device_name
            devices_list.append(device)
            logger.info(f"Đăng ký ThermalSensor thành công: {device_id}")
            print(f"[Thành công]: Đăng ký Cảm biến nhiệt độ thành công!")
            print(f"Tên thiết bị: {device.name}")
            print(f"Mã thiết bị: {device._id}")
            return device
        case "3":
            safety = get_positive_number("Nhập ngưỡng nhiệt độ an toàn (độ C): ", allow_float=True)
            device = HybridSmartActuator(device_id, device_name, safety_threshold=safety)
            device.name = device_name
            devices_list.append(device)
            logger.info(f"Đăng ký HybridSmartActuator thành công: {device_id}")
            print(f"[Thành công]: Đăng ký Hybrid Smart Actuator thành công!")
            print(f"Tên thiết bị: {device.name}")
            print(f"Mã thiết bị: {device._id}")
            return device
        case _:
            print("[Lỗi]: Lựa chọn phân loại không hợp lệ!")
            return None


def func2_info(current_device):
    if current_device is None:
        logger.error("func2: current_device là None")
        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
        return
    print("--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
    print(f"Loại thiết bị: {type(current_device).__name__}")
    print(f"Nhà máy: {current_device.factory_name}")
    print(f"Mã thiết bị: {current_device._id}")
    print(f"Tên thiết bị: {current_device.name}")
    print(f"Số giờ vận hành: {current_device.operating_hours} giờ")
    if isinstance(current_device, ProductionRobot):
        print(f"Sản phẩm hoàn thành: {current_device.completed_products} sản phẩm")
    if isinstance(current_device, ThermalSensor):
        print(f"Nhiệt độ hiện tại: {current_device.current_temperature} độ C")
    mro_names = " -> ".join([c.__name__ for c in type(current_device).__mro__])
    print(f"[Hệ thống MRO]: {mro_names}")
    logger.info(f"Hiển thị thông tin thiết bị {current_device._id}")


def func3_checkin(current_device):
    if current_device is None:
        logger.error("func3: current_device là None")
        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
        return
    print("--- GHI NHẬN SỐ LIỆU VẬN HÀNH ---")
    hours = get_positive_number("Nhập số giờ chạy mới phát sinh: ", allow_float=False)
    current_device._add_hours(hours)
    match type(current_device).__name__:
        case "ProductionRobot":
            products = get_positive_number("Nhập số lượng sản phẩm hoàn thành mới bổ sung: ")
            current_device.completed_products += int(products)
            oee = current_device.track_performance()
            print(f"[Thành công]: Đã cập nhật số liệu vận hành.")
            print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")
            print(f"Chỉ số hiệu suất thiết bị tổng thể (OEE): {oee:.1f}%")
            logger.info(f"Check-in ProductionRobot {current_device._id} thành công. OEE={oee:.1f}%")
        case "ThermalSensor":
            temp = get_positive_number("Nhập nhiệt độ hiện tại (độ C): ", allow_float=True)
            current_device.current_temperature = temp
            delta = current_device.track_performance()
            print(f"[Thành công]: Đã cập nhật số liệu vận hành.")
            print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")
            print(f"Biên độ nhiệt so với ngưỡng an toàn: {delta:.1f} độ C")
            logger.info(f"Check-in ThermalSensor {current_device._id} thành công. Delta={delta:.1f}")
        case "HybridSmartActuator":
            products = get_positive_number("Nhập số lượng sản phẩm hoàn thành mới bổ sung: ")
            current_device.completed_products += int(products)
            temp = get_positive_number("Nhập nhiệt độ hiện tại (độ C): ", allow_float=True)
            current_device.current_temperature = temp
            oee, delta = current_device.track_performance()
            print(f"[Thành công]: Đã cập nhật số liệu vận hành.")
            print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")
            print(f"Chỉ số OEE: {oee:.1f}%")
            print(f"Biên độ nhiệt so với ngưỡng an toàn: {delta:.1f} độ C")
            logger.info(f"Check-in HybridSmartActuator {current_device._id} thành công.")


def func4_diagnostic(current_device):
    if current_device is None:
        logger.error("func4: current_device là None")
        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
        return
    print("--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
    result = current_device.run_diagnostic()
    is_warning = False
    match type(current_device).__name__:
        case "ProductionRobot":
            if current_device.completed_products > 10000:
                is_warning = True
            if is_warning:
                print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
            print(f"Kết quả chẩn đoán: {result}")
        case "ThermalSensor":
            if current_device.current_temperature > current_device.safety_threshold:
                is_warning = True
            if is_warning:
                print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
            print(f"Kết quả chẩn đoán: {result}")
        case "HybridSmartActuator":
            robot_r, sensor_r = result
            if current_device.completed_products > 10000 or current_device.current_temperature > current_device.safety_threshold:
                is_warning = True
            if is_warning:
                print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
            print(f"Kết quả chẩn đoán Robot: {robot_r}")
            print(f"Kết quả chẩn đoán Cảm biến: {sensor_r}")
    print(f"Định mức chi phí bảo trì hệ thống dự kiến: {current_device.base_maintenance_cost:,} VND")
    logger.info(f"Chẩn đoán thiết bị {current_device._id} hoàn tất.")


def func5_overloading(current_device, devices_list):
    if current_device is None:
        logger.error("func5: current_device là None")
        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
        return
    print("--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
    print(f"Thiết bị hiện tại (A): {current_device._id} (Số giờ chạy: {current_device.operating_hours} giờ)")
    others = [d for d in devices_list if d._id != current_device._id]
    if not others:
        print("[Lỗi]: Không có thiết bị nào khác trong hệ thống để so sánh.")
        return
    print("Danh sách thiết bị có thể so sánh:")
    for d in others:
        print(f"  {d._id} ({d.name} - Số giờ chạy: {d.operating_hours} giờ)")
    code_b = input("Chọn mã thiết bị đối ứng (B) từ danh sách: ")
    device_b = None
    for d in others:
        if d._id == code_b:
            device_b = d
            break
    if device_b is None:
        logger.error(f"Không tìm thấy mã thiết bị: {code_b}")
        print(f"[Lỗi]: Không tìm thấy thiết bị có mã '{code_b}' trong danh sách.")
        return
    try:
        lt_result = current_device < device_b
        add_result = current_device + device_b
        if lt_result:
            print(f"[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A ÍT HƠN thiết bị B.")
        else:
            print(f"[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A NHIỀU HƠN HOẶC BẰNG thiết bị B.")
        print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {add_result} giờ.")
        logger.info(f"Operator overloading thành công: {current_device._id} vs {device_b._id}")
    except TypeError as e:
        logger.error(f"Lỗi kiểu dữ liệu toán tử: {e}")
        print(str(e))


def func6_duck_typing(current_device):
    if current_device is None:
        logger.error("func6: current_device là None")
        print("[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.")
        return
    print("--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
    print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
    print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
    choice = input("Chọn cổng kết nối ngoại vi (1-2): ")
    match choice:
        case "1":
            gateway = MQTTEngineGateway()
        case "2":
            gateway = ERPReportGateway()
        case _:
            print("[Lỗi]: Lựa chọn không hợp lệ!")
            return
    export_telemetry_data(gateway, current_device)


def main():
    devices_list = []
    current_device = None
    print("=== RIKKEI SMART FACTORY IOT SIMULATOR ===")
    while True:
        print("\n--- MENU CHÍNH ---")
        print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
        print("2. Xem thông tin thiết bị & Thứ tự kế thừa (MRO)")
        print("3. Check-in giờ vận hành & Cập nhật chỉ số hiệu suất")
        print("4. Thực thi quy trình tự chẩn đoán kỹ thuật")
        print("5. Cộng gộp thời gian tải & So sánh hao mòn")
        print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi")
        print("7. Thoát chương trình")
        raw = input("Chọn chức năng (1-7): ")
        try:
            choice = int(raw)
            if choice < 1 or choice > 7:
                raise ValueError
        except ValueError:
            logger.error(f"Lựa chọn menu không hợp lệ: '{raw}'")
            print("[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7.")
            continue
        match choice:
            case 1:
                result = func1_register(devices_list)
                if result is not None:
                    current_device = result
            case 2:
                func2_info(current_device)
            case 3:
                func3_checkin(current_device)
            case 4:
                func4_diagnostic(current_device)
            case 5:
                func5_overloading(current_device, devices_list)
            case 6:
                func6_duck_typing(current_device)
            case 7:
                print("Cảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!")
                logger.info("Chương trình thoát bình thường.")
                break

if __name__ == "__main__":
    main()