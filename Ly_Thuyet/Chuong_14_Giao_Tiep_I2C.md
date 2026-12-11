> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 13: Đọc Ghi bộ nhớ FLASH nội vi STM32F4](Chuong_13_Doc_Ghi_Bo_Nho_FLASH_Noi_Vi_STM32F4.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 15: Giao tiếp SPI →](Chuong_15_Giao_Tiep_SPI.md)

---

# Chương 14: Giao tiếp I2C

> [!NOTE]
> > **Tóm tắt nội dung chương:**
> - Bản chất vật lý và kiến trúc bus I2C: Cấu trúc 2 dây SDA (Serial Data) và SCL (Serial Clock), ngõ ra cực máng hở Open-Drain kết hợp điện trở kéo lên Pull-Up (Wired-AND), tính toán trị số điện trở theo tốc độ và điện dung bus.
> - Giao thức truyền thông I2C chuẩn: Khung thông điệp, điều kiện START, STOP, Repeated START, định dạng khung địa chỉ 7-bit/10-bit kèm bit R/W, cơ chế xác nhận ACK/NACK ở xung thứ 9, kỹ thuật kéo dãn xung nhịp (Clock Stretching) và cơ chế phân xử đa Master (Arbitration Lost).
> - Khối ngoại vi I2C trên vi điều khiển STM32F407: 3 bộ I2C1, I2C2, I2C3 trên bus APB1 (tối đa 42 MHz), chức năng chân Alternate Function AF4, nguyên lý tính toán hệ số chia xung `CCR` và thời gian tăng sườn xung `TRISE` ở cả hai chế độ Standard Mode (100 kHz) và Fast Mode (400 kHz).
> - Lập trình thực chiến Bare-metal CMSIS: Khởi tạo thanh ghi `CR1`, `CR2`, `CCR`, `TRISE`, quy trình xóa cờ `ADDR` (đọc SR1 rồi đọc SR2), máy trạng thái truyền ghi master, đọc master 1 byte / 2 byte / N byte có timeout an toàn và thuật toán quét bus I2C Probe.
> - Lập trình nâng cao với Thư viện chuẩn STM32Cube HAL: Phân tích cấu trúc `I2C_HandleTypeDef` & `I2C_InitTypeDef`, Bảng Master API tra cứu toàn diện 14 hàm HAL I2C (Polling, IT, DMA, Memory Read/Write), Hệ thống Macro tăng tốc và Bảng gỡ rối 8 lỗi kinh điển (Bus lock-up SDA bị kéo thấp, cờ BUSY treo sau Reset mềm, thiếu pull-up, nhầm địa chỉ 7-bit vs 8-bit,...).
> - Ứng dụng thực tế: Đọc và giải mã dữ liệu thời gian thực BCD từ RTC DS3231 song song Bare-metal và HAL, kỹ thuật khôi phục bus (Bus Recovery 9-Clock Pulse) giải phóng đường SDA bị kẹt.

> [!NOTE] Mục tiêu học tập
> Sau khi học xong chương này, sinh viên có khả năng:
> 1. Giải thích nguyên lý hoạt động của bus I2C: hai dây SDA/SCL, cấu hình open-drain, điện trở kéo lên, các điều kiện START/STOP, bit ACK/NACK.
> 2. Đọc và phân tích được giản đồ thời gian của một giao dịch I2C ghi và đọc thanh ghi thiết bị có Repeated START.
> 3. Tính toán chính xác giá trị nạp vào thanh ghi `CCR` và `TRISE` của STM32F407 tương ứng với xung bus APB1 = 42 MHz cho chế độ Standard (100 kHz) và Fast (400 kHz).
> 4. Viết hàm ghi, đọc và quét địa chỉ I2C theo cả hai phương pháp: Bare-metal CMSIS và thư viện chuẩn HAL.
> 5. Khai thác thành thạo các hàm API HAL I2C (`Master_Transmit`, `Master_Receive`, `Mem_Write`, `Mem_Read`) và hệ thống Macro thao tác cờ.
> 6. Chẩn đoán và xử lý triệt để 8 lỗi thường gặp trong truyền thông I2C: lỗi NACK, timeout, cờ BUSY bị kẹt, và thuật toán 9 xung SCL giải phóng bus khi SDA bị kéo thấp.

> [!NOTE] Kiến thức cần có
> - Cấu hình chân GPIO ở chế độ Alternate Function Open-Drain (AF4) (Chương 04).
> - Tần số bus ngoại vi APB1 = 42 MHz từ nguồn SYSCLK 168 MHz (Chương 02).
> - Cấu trúc dữ liệu `struct`, thao tác con trỏ và mã hóa số BCD trong C (Chương 03).
> - Kiến trúc ngắt NVIC phục vụ giao tiếp bất đồng bộ (Chương 06).

---

## 14.1 Tổng quan về giao tiếp I2C

I2C (Inter-Integrated Circuit) là chuẩn giao tiếp nối tiếp đồng bộ, bán song công (Half-Duplex), do hãng Philips Semiconductor (nay là NXP Semiconductors) đề xuất vào năm 1982. Chỉ với **hai dây** tín hiệu là SDA và SCL, một vi điều khiển có thể liên kết và điều khiển một mạng lưới gồm hàng chục thiết bị ngoại vi trên cùng một bo mạch như: cảm biến môi trường, bộ nhớ EEPROM, đồng hồ thời gian thực (RTC), màn hình OLED/LCD, và các IC mở rộng cổng I/O.

| Tín hiệu | Tên đầy đủ | Chức năng hoạt động |
|---|---|---|
| **SCL** | Serial Clock | Xung nhịp đồng bộ, do thiết bị **Master** tạo ra và điều phối nhịp truyền. |
| **SDA** | Serial Data | Tuyến truyền dữ liệu hai chiều (Bidirectional), dùng chung cho Master và Slave. |

Các đặc tính cốt lõi của giao thức I2C:

- **Kiến trúc Master – Slave:** Thiết bị Master khởi tạo giao dịch, phát địa chỉ và tạo xung nhịp SCL; thiết bị Slave lắng nghe và đáp ứng khi địa chỉ của mình được gọi. Chuẩn giao thức cho phép nhiều Master cùng chia sẻ bus (cơ chế phân xử Arbitration), nhưng trong hầu hết các ứng dụng vi điều khiển nhúng, STM32F407 đóng vai trò là Master duy nhất.
- **Cơ chế định địa chỉ (Addressing):** Mỗi Slave được định danh bằng một địa chỉ 7-bit (hoặc 10-bit) duy nhất trên bus. Do đó, bus I2C hoàn toàn không cần các đường dây chọn chip riêng biệt (Chip Select - CS) như trong giao thức SPI.
- **Tốc độ truyền chuẩn hóa:** Standard-mode đạt 100 kbit/s, Fast-mode đạt 400 kbit/s, Fast-mode Plus đạt 1 Mbit/s. Ngoại vi I2C của STM32F407 hỗ trợ phần cứng cho **Standard-mode** và **Fast-mode**.
- **Quy cách truyền nhận:** Dữ liệu truyền nối tiếp theo từng byte 8-bit, bit có trọng số cao nhất (**MSB**) được truyền đi trước. Sau mỗi byte dữ liệu luôn có một chu kỳ xung nhịp thứ 9 dành cho bit xác nhận phản hồi (**ACK/NACK**).

*Hình 14.1 – Sơ đồ cấu trúc mạng kết nối phần cứng bus I2C đa thiết bị Master - Slave.*

### 14.1.1 Vì sao chọn I2C: So sánh chuyên sâu với UART và SPI

Để làm rõ ưu thế kỹ thuật của I2C trong các hệ thống nhúng, bảng dưới đây đặt I2C lên bàn cân so sánh cùng hai chuẩn nối tiếp kinh điển: UART và SPI.

**1. UART (Truyền thông bất đồng bộ điểm - điểm):**
UART không truyền kèm đường xung nhịp, đòi hỏi hai thiết bị phải được cài đặt trước cùng một tốc độ Baudrate với độ chính xác dao động rất cao; sai số xung nhịp vượt quá $2 - 3\%$ sẽ làm toàn bộ dữ liệu bị sai lệch. Khung truyền UART bắt buộc phải có Start bit và Stop bit, khiến việc truyền 8-bit dữ liệu tiêu tốn ít nhất 10 chu kỳ bit thời gian. Về mặt kiến trúc điện học, UART là kết nối **điểm - điểm (Point-to-Point)** giữa 2 thiết bị; việc ghép nhiều thiết bị vào chung một cổng UART đòi hỏi phải có thêm mạch chuyển mạch hoặc transceiver ngoài (như mạng RS-485).

**2. SPI (Truyền thông đồng bộ 4 dây tốc độ cao):**
SPI có ưu thế vượt trội về tốc độ (lên tới hàng chục MHz), hoạt động song công toàn phần (Full-Duplex) và mạch phần cứng cực kỳ đơn giản. Tuy nhiên, nhược điểm lớn nhất của SPI là **rất tốn chân vi điều khiển**: một Master nối với 1 Slave cần 4 dây (SCK, MOSI, MISO, CS); khi nối thêm $N$ Slave, Master phải tốn thêm $N$ chân GPIO độc lập làm đường Chip Select. Khi hệ thống có 5-10 ngoại vi, số lượng đường mạch in trên PCB tăng vọt, gây nghẽn mạch và khó khăn cho thiết kế mạch in chật hẹp.

**3. I2C (Truyền thông đồng bộ 2 dây có địa chỉ):**
I2C giải quyết triệt để bài toán số chân: dù nối 1 hay 20 thiết bị, hệ thống vẫn **chỉ sử dụng đúng 2 chân vi điều khiển (SDA và SCL)** nhờ cơ chế định địa chỉ bằng phần mềm. Ngoài ra, I2C còn hỗ trợ cơ chế đa Master luân phiên chiếm bus. Đổi lại:
- Tốc độ truyền dữ liệu thấp hơn SPI (phổ biến ở 100 kHz hoặc 400 kHz).
- Hiệu suất đường truyền giảm do mỗi 8-bit dữ liệu tiêu tốn 9 xung nhịp (thêm 1 bit ACK/NACK).
- Giao thức phần cứng phức tạp hơn, đòi hỏi tuân thủ nghiêm ngặt các điều kiện START, STOP, và cơ chế cờ trạng thái chống treo bus.

| Tiêu chí kỹ thuật | UART / USART | SPI | I2C |
| :--- | :--- | :--- | :--- |
| **Số dây tín hiệu** | 2 dây (TX, RX) | 4 dây cơ bản (SCK, MOSI, MISO, CS) | **2 dây duy nhất (SDA, SCL)** |
| **Chế độ truyền** | Bán song công hoặc Song công | Song công toàn phần (Full-Duplex) | Bán song công (Half-Duplex) |
| **Cơ chế chọn thiết bị** | Không có (kết nối điểm - điểm) | Phần cứng: mỗi Slave tốn 1 chân CS riêng | **Phần mềm: gọi địa chỉ 7-bit/10-bit** |
| **Đồng bộ xung nhịp** | Bất đồng bộ (dùng chung baudrate) | Đồng bộ (Master phát SCK) | Đồng bộ (Master phát SCL) |
| **Tốc độ thông dụng** | $9.6\text{ kbps} - 115.2\text{ kbps}$ (tối đa vài Mbps) | $1\text{ MHz} - 42\text{ MHz}$ (rất cao) | $100\text{ kHz}$ (Chuẩn) - $400\text{ kHz}$ (Nhanh) |
| **Xác nhận dữ liệu** | Không có ở tầng vật lý | Không có | **Có (bit ACK/NACK sau mỗi byte)** |
| **Ứng dụng tiêu biểu** | Giao tiếp máy tính, GPS, GSM | Bộ nhớ Flash/SD Card, Màn hình TFT | **Cảm biến, RTC, EEPROM, OLED I2C** |

> [!NOTE] Lưu ý khi so sánh tốc độ
> Một số tài liệu cơ bản thường nêu UART chỉ đạt tối đa vài trăm kbit/s và SPI khoảng 10 MHz. Đó chỉ là con số trên các vi điều khiển 8-bit cổ điển. Trên STM32F407, USART có thể chạy tới $10.5\text{ Mbit/s}$ và SPI đạt tới $42\text{ MHz}$ (xem Chương 11 và Chương 14). Do đó, việc lựa chọn chuẩn giao tiếp phải căn cứ vào thông số phần cứng thực tế và đặc tính của cảm biến.

### 14.1.2 Lược sử phát triển và các cấp tốc độ của chuẩn I2C

Chuẩn I2C ra đời năm 1982 bởi Philips nhằm đơn giản hóa việc kết nối các mạch tích hợp trên bo mạch ti vi và thiết bị gia dụng. Trải qua hơn 40 năm phát triển, đặc tả giao thức đã được chuẩn hóa qua tài liệu NXP UM10204 với các mốc tiến hóa:

| Chế độ hoạt động | Tốc độ cực đại | Thời gian ra mắt | Hỗ trợ trên STM32F407 |
| :--- | :---: | :---: | :---: |
| **Standard-mode (Sm)** | $100\text{ kbit/s}$ | 1982 | **Có** |
| **Fast-mode (Fm)** | $400\text{ kbit/s}$ | 1992 | **Có** |
| **Fast-mode Plus (Fm+)** | $1\text{ Mbit/s}$ | 2006 | Không (có trên STM32F7/G4) |
| **High-speed mode (Hs-mode)** | $3.4\text{ Mbit/s}$ | 1998 | Không |
| **Ultra-fast mode (UFm)** | $5\text{ Mbit/s}$ (chỉ ghi 1 chiều) | 2012 | Không |

**Mối quan hệ giữa I2C và SMBus (System Management Bus):**
SMBus là một nhánh con của I2C do tập đoàn Intel đề xuất năm 1995 nhằm quản lý nguồn và cảm biến nhiệt độ trên bo mạch chủ PC. SMBus quy định giới hạn tần số khắt khe hơn ($10\text{ kHz} - 100\text{ kHz}$) và bổ sung một cơ chế bảo vệ cực kỳ quan trọng: **Timeout xung nhịp (Clock Low Timeout $35\text{ ms}$)**. Nếu đường SCL bị giữ ở mức thấp quá $35\text{ ms}$, tất cả các thiết bị trên bus phải tự động Reset giao tiếp để giải phóng bus. Ngoại vi I2C của STM32F407 tích hợp sẵn bộ phát hiện Timeout SMBus thông qua bit cấu hình `SMBUS` trong thanh ghi `I2C_CR1`.

### 14.1.3 Thuật ngữ quy chuẩn: Master/Slave và Controller/Target

Trong các tài liệu kỹ thuật quốc tế mới nhất, tổ chức IEEE và NXP khuyến nghị chuyển dịch thuật ngữ:
- **Master** $\longrightarrow$ **Controller**: Thiết bị nắm quyền điều khiển bus và tạo xung nhịp SCL.
- **Slave** $\longrightarrow$ **Target / Peripheral**: Thiết bị chấp hành đáp ứng theo lệnh và địa chỉ.

Trong giáo trình này, cả hai thuật ngữ được đề cập để người học thuận tiện đối chiếu tài liệu quốc tế, nhưng ưu tiên chuẩn hóa theo cặp thuật ngữ **Master / Slave** để bám sát tài liệu gốc *STM32F407 Reference Manual (RM0090)*, trong đó các thanh ghi phần cứng vẫn mang tên gốc (ví dụ bit `MSL` - Master/Slave trong `I2C_SR2`).

Giao thức I2C còn được các nhà sản xuất khác gọi dưới tên **TWI (Two-Wire Interface)** (như trong vi điều khiển AVR của Microchip/Atmel) do vấn đề bản quyền thương hiệu thời kỳ đầu. Bản chất kỹ thuật của TWI và I2C hoàn toàn là một.

---

## 14.2 Đặc tính điện môi và Mạch vật lý của bus I2C

### 14.2.1 Cấu hình cực máng hở Open-Drain và Mạch logic Wired-AND

Điểm đặc biệt nhất về mặt phần cứng của I2C là cả hai chân **SDA** và **SCL** của tất cả các thiết bị tham gia trên bus đều phải được cấu hình ở chế độ **Open-Drain (cực máng hở)** đối với MOSFET, hoặc Open-Collector đối với BJT:
- Thiết bị **chỉ có thể chủ động kéo đường dây xuống mức Thấp (GND - logic 0)** bằng cách kích dẫn transistor bên trong.
- Thiết bị **không bao giờ chủ động bơm dòng để kéo đường dây lên mức Cao (VDD - logic 1)**. Thay vào đó, nó thả nổi chân (High-Impedance - Hi-Z), và mức Cao hoàn toàn do **điện trở kéo lên ngoài (External Pull-Up Resistor $R_P$)** đảm nhiệm.

*Hình 14.2 – Cấu trúc ngõ ra Open-Drain và điện trở kéo lên Pull-Up trên hai đường SDA/SCL.*

Ưu điểm cơ bản của cấu hình cực máng hở Open-Drain:
1. **Triệt tiêu hiện tượng ngắn mạch:** Nếu một thiết bị xuất mức 1 và một thiết bị xuất mức 0 cùng một lúc trên đường dây chung, sẽ không xảy ra hiện tượng chập nguồn xuống mass phá hỏng chân chip. Mức 0 luôn thắng (được gọi là logic **Wired-AND**).
2. **Cơ sở cho việc kéo dãn xung (Clock Stretching):** Thiết bị Slave có thể tự ý kéo giữ chân SCL ở mức thấp để tạm dừng Master khi nó chưa xử lý kịp dữ liệu.
3. **Giao tiếp liên mức điện áp:** Các thiết bị chạy ở mức điện áp $3.3\text{V}$ và $5\text{V}$ có thể giao tiếp với nhau trên cùng một bus nếu điện trở $R_P$ được treo lên nguồn $3.3\text{V}$ và các chân I/O của thiết bị $5\text{V}$ là loại chịu áp tương thích (5V-tolerant).

### 14.2.2 Cơ sở tính toán và Chọn lựa Điện trở Kéo lên Pull-Up ($R_P$)

Trị số của điện trở kéo lên $R_P$ là yếu tố sống còn quyết định sự ổn định của mạng I2C. Việc chọn $R_P$ là bài toán cân hiệp giữa **dòng tiêu thụ** và **tốc độ sườn lên ($t_r$)**:

$$\frac{V_{DD} - V_{OL}}{I_{OL}} \le R_P \le \frac{t_{r(\max)}}{0.8473 \times C_b}$$

Trong đó:
- $V_{DD}$: Điện áp cấp cho bus (thường là $3.3\text{V}$).
- $V_{OL}$: Điện áp ngõ ra mức thấp tối đa theo chuẩn ($0.4\text{V}$).
- $I_{OL}$: Khả năng chìm dòng (sink current) của chân I/O khi kéo mức thấp (STM32F4 chịu được tối đa $3\text{mA}$ ở chế độ chuẩn).
- $C_b$: Tổng điện dung ký sinh của toàn bộ đường dây bus I2C (Bus Capacitance, bao gồm tụ ký sinh vết mạch PCB, chân linh kiện và dây nối, chuẩn I2C giới hạn tối đa $C_b \le 400\text{ pF}$).
- $t_{r(\max)}$: Thời gian tăng sườn xung tối đa (Rise Time) cho phép theo chuẩn NXP:
  - Standard Mode ($100\text{ kHz}$): $t_{r(\max)} = 1000\text{ ns} = 1\text{ }\mu\text{s}$.
  - Fast Mode ($400\text{ kHz}$): $t_{r(\max)} = 300\text{ ns} = 0.3\text{ }\mu\text{s}$.

**Quy tắc kinh nghiệm trong thiết kế thực tế:**
- Với hệ thống chạy nguồn $V_{DD} = 3.3\text{V}$:
  - Ở tốc độ **$100\text{ kHz}$ (Standard):** Chọn $R_P = \mathbf{4.7\text{ k}\Omega}$ (hoặc $10\text{ k}\Omega$ nếu đường mạch cực ngắn dưới $10\text{ cm}$).
  - Ở tốc độ **$400\text{ kHz}$ (Fast Mode):** Chọn $R_P = \mathbf{2.2\text{ k}\Omega}$ để sườn xung nạp điện dung nhanh chóng, đảm bảo $t_r < 300\text{ ns}$.
- **Cảnh báo lỗi điện trở mắc song song:** Nhiều module cảm biến mua ngoài thị trường (như RTC DS3231, GY-521 MPU6050, OLED 0.96") đã hàn sẵn điện trở kéo lên $4.7\text{ k}\Omega$ trên bo mạch. Khi cắm 4 module cảm biến song song vào cùng một bus STM32, 4 điện trở kéo lên này sẽ mắc song song nhau:
  $$R_{P(\text{tương đương})} = \frac{4.7\text{ k}\Omega}{4} \approx 1.17\text{ k}\Omega$$
  Lúc này, dòng chìm khi kéo mass lên tới $I = \frac{3.3\text{V}}{1.17\text{ k}\Omega} \approx 2.82\text{ mA}$, chạm ngưỡng giới hạn an toàn của chân vi điều khiển. Cần kiểm tra kỹ sơ đồ nguyên lý các module để tháo bớt điện trở thừa nếu cần.

> [!WARNING] Tuyệt đối không dùng điện trở kéo lên nội của STM32 cho I2C
> Điện trở kéo lên nội (Internal Pull-Up) cấu hình qua thanh ghi `GPIOx->PUPDR` của STM32F4 có giá trị rất lớn, dao động từ **$30\text{ k}\Omega$ đến $50\text{ k}\Omega$ (điển hình $40\text{ k}\Omega$)**. Nếu dùng điện trở nội này thay cho $R_P$ ngoài, hằng số thời gian $\tau = R \times C$ sẽ rất lớn, khiến sườn xung lên bị méo mó hình sin cong vút, hoàn toàn không đạt được mức logic 1 ở tần số 100 kHz và gây lỗi giao tiếp ngay lập tức!

---

## 14.3 Giao thức Truyền dữ liệu I2C

Toàn bộ dữ liệu trao đổi trên bus I2C được đóng gói thành các **Thông điệp (Messages)** hoàn chỉnh. Một thông điệp bắt đầu bằng điều kiện START và kết thúc bằng điều kiện STOP, nằm giữa là khung địa chỉ và một hoặc nhiều khung dữ liệu:

<div align="center">

![Hình 14.3: Cấu trúc khung dữ liệu I2C](assets/ch14/fig_i2c_data_frame.png)

*Hình 14.3 – Cấu trúc khung dữ liệu I2C.*

</div>

| Thành phần khung | Kích thước | Chiều truyền | Ý nghĩa chức năng |
| :--- | :---: | :---: | :--- |
| **START Condition** | Trạng thái sườn | Master $\rightarrow$ Bus | Master phát tín hiệu chiếm quyền điều khiển bus. |
| **Khung Địa chỉ** | 8 bit (7-bit Addr + R/W) | Master $\rightarrow$ Bus | Chọn Slave đích cần giao tiếp và thiết lập chiều truyền (Ghi/Đọc). |
| **Bit ACK / NACK** | 1 bit (xung thứ 9) | Slave $\rightarrow$ Master | Slave xác nhận nhận diện địa chỉ thành công. |
| **Khung Dữ liệu 1** | 8 bit (MSB first) | Master $\leftrightarrow$ Slave | Truyền địa chỉ thanh ghi nội hoặc byte dữ liệu đầu tiên. |
| **Bit ACK / NACK** | 1 bit (xung thứ 9) | Bên nhận $\rightarrow$ Bên phát | Xác nhận đã nhận trọn vẹn byte dữ liệu. |
| **Khung Dữ liệu N** | 8 bit (MSB first) | Master $\leftrightarrow$ Slave | Các byte dữ liệu nối tiếp nhau. |
| **STOP Condition** | Trạng thái sườn | Master $\rightarrow$ Bus | Master kết thúc giao dịch và giải phóng bus về trạng thái rảnh. |

### 14.3.1 Điều kiện START, STOP và Repeated START

Trạng thái bình thường của bus khi rảnh rỗi (Bus Free) là cả hai đường SDA và SCL đều ở mức Cao nhờ điện trở kéo lên. Quy tắc chuyển đổi trạng thái của I2C được định nghĩa nghiêm ngặt:

1. **Quy tắc hợp lệ của dữ liệu (Data Validity Rule):**
   Trong suốt quá trình truyền nhận dữ liệu, đường **SDA bắt buộc phải giữ mức điện áp ổn định (không được lật mức) trong suốt khoảng thời gian đường SCL đang ở mức Cao**. SDA chỉ được phép chuyển đổi trạng thái logic khi SCL đang ở mức Thấp.
2. **Điều kiện START (S):**
   Khi SCL đang ở mức **CAO**, đường SDA tạo một bước chuyển trạng thái từ **CAO xuống THẤP** (sườn xuống). Đây là dấu hiệu duy nhất để Master báo hiệu cho tất cả các Slave rằng một giao dịch sắp bắt đầu.
3. **Điều kiện STOP (P):**
   Khi SCL đang ở mức **CAO**, đường SDA tạo một bước chuyển trạng thái từ **THẤP lên CAO** (sườn lên). Điều này đánh dấu kết thúc phiên giao dịch và trả bus về trạng thái rảnh.
4. **Điều kiện lặp lại Repeated START (Sr):**
   Nếu Master muốn chuyển đổi giữa chế độ Ghi sang chế độ Đọc (hoặc muốn giao tiếp với một Slave khác) mà không muốn giải phóng bus cho các Master khác tranh chấp, Master sẽ phát lại một điều kiện START mới ngay khi chưa phát STOP.

<div align="center">

![Hình 14.4: Giản đồ thời gian điều kiện START, STOP và truyền nhận bit dữ liệu trên bus I2C](assets/ch14/fig_i2c_start_stop_timing.jpg)

*Hình 14.4 – Giản đồ thời gian điều kiện START, STOP và truyền nhận bit dữ liệu trên bus I2C.*

</div>

### 14.3.2 Khung địa chỉ và Cơ chế so khớp trên Bus

Sau điều kiện START, Master bắt buộc phải phát đi một byte địa chỉ đầu tiên, bao gồm:
- **Bits [7:1]:** 7 bit địa chỉ định danh duy nhất của thiết bị Slave ($A_6 - A_0$).
- **Bit [0]:** Bit quy định hướng truyền dữ liệu **$\text{R}/\overline{\text{W}}$**:
  - $\text{R}/\overline{\text{W}} = 0$: Master **Ghi (Write)** dữ liệu vào Slave.
  - $\text{R}/\overline{\text{W}} = 1$: Master **Đọc (Read)** dữ liệu từ Slave.

| Bit 7 | Bit 6 | Bit 5 | Bit 4 | Bit 3 | Bit 2 | Bit 1 | Bit 0 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $A_ 6$ | $A_ 5$ | $A_ 4$ | $A_ 3$ | $A_ 2$ | $A_ 1$ | $A_ 0$ | $\text{R}/\overline{\text{W}}$ |

**Quy trình phần cứng so khớp địa chỉ:**
Mọi thiết bị Slave gắn trên bus đều nhận được 8 bit này. Khối lọc địa chỉ phần cứng của từng Slave sẽ tự động so sánh 7 bit $A_6 - A_0$ với địa chỉ cố định của nó.
- Nếu **trùng khớp:** Slave giữ quyền giao tiếp, chờ xung nhịp thứ 9 và chủ động kéo chân SDA xuống mức Thấp để phát bit **ACK**.
- Nếu **không trùng khớp:** Slave hoàn toàn phớt lờ phần còn lại của thông điệp, thả nổi chân SDA và đi vào trạng thái chờ giao dịch tiếp theo.

> [!IMPORTANT] Quy ước dịch bit địa chỉ cực kỳ dễ nhầm lẫn
> - Datasheet của các linh kiện cảm biến quốc tế luôn công bố **địa chỉ 7-bit thuần túy** (ví dụ: RTC DS3231 là `0x68`, EEPROM AT24C08 là `0x50`, Cảm biến nhiệt MPU6050 là `0x68`).
> - Tuy nhiên, thanh ghi dữ liệu của phần cứng vi điều khiển và thư viện STM32Cube HAL yêu cầu truyền vào **địa chỉ 8-bit đã được dịch trái 1 bit**:
>
$$\text{Address}_{\text{HAL}} = \text{Address}_{\text{7-bit}} \ll 1$$
>
> *Ví dụ:* Với DS3231 địa chỉ 7-bit là `0x68` (`0110 1000b`), khi truyền vào hàm `HAL_I2C_...`, giá trị bắt buộc phải là `0x68 << 1 = 0xD0` (`1101 0000b` cho lệnh Ghi) hoặc `0xD1` (`1101 0001b` cho lệnh Đọc).

**Không gian địa chỉ hợp lệ và Địa chỉ dành riêng:**
Không gian 7-bit có $2^7 = 128$ giá trị. Tuy nhiên, chuẩn I2C quy định dành riêng hai dải địa chỉ cho các mục đích đặc biệt:
- `0x00`: General Call (Gọi đồng loạt cho mọi Slave) hoặc START byte.
- `0x01` đến `0x07`: Dành riêng cho giao tiếp CBUS và chế độ tương thích cũ.
- `0x78` đến `0x7B`: Dành riêng cho chế độ định địa chỉ 10-bit (10-bit Addressing Header).
- `0x7C` đến `0x7F`: Dành riêng cho kiểm thử phần cứng và tương lai.

Do đó, chỉ có **112 địa chỉ khả dụng** nằm trong khoảng từ **`0x08` đến `0x77`**. Đây chính là phạm vi mà các thuật toán quét bus I2C (I2C Scanner) phải thực thi.

### 14.3.3 Trình tự Giao dịch Ghi dữ liệu chuẩn (Master Transmitter)

1. Master phát điều kiện **START**.
2. Master gửi byte: `[Địa chỉ Slave 7-bit] + [Bit W = 0]`.
3. Slave tương ứng phản hồi bit **ACK** (kéo SDA xuống mức thấp ở xung SCL thứ 9).
4. Master gửi tiếp byte dữ liệu thứ 1 (thường là địa chỉ ô nhớ/thanh ghi nội của Slave cần ghi) $\rightarrow$ Slave phản hồi **ACK**.
5. Master gửi byte dữ liệu cần nạp $\rightarrow$ Slave phản hồi **ACK**.
6. Master phát điều kiện **STOP** để kết thúc phiên truyền và trả bus.

### 14.3.4 Trình tự Giao dịch Đọc dữ liệu chuẩn (Master Receiver)

1. Master phát điều kiện **START**.
2. Master gửi byte: `[Địa chỉ Slave 7-bit] + [Bit R = 1]`.
3. Slave phản hồi bit **ACK**.
4. Slave bắt đầu phát byte dữ liệu ra đường SDA theo từng xung SCL do Master cung cấp.
5. Sau mỗi byte nhận được, nếu Master còn muốn đọc tiếp, Master phải chủ động phát bit **ACK** (kéo SDA thấp ở xung thứ 9).
6. Ở byte dữ liệu cuối cùng mong muốn, Master **bắt buộc phải phát bit NACK (thả nổi SDA ở mức cao)** để báo hiệu cho Slave biết phiên đọc đã kết thúc và ngừng truyền dữ liệu.
7. Master phát điều kiện **STOP** để giải phóng bus.

### 14.3.5 Đọc Thanh ghi Thiết bị bằng kỹ thuật Repeated START

Đa số các IC cảm biến và đồng hồ thời gian thực đều tổ chức bộ nhớ dưới dạng một bảng thanh ghi nội (Register Map). Để đọc một thanh ghi cụ thể, Master phải thực hiện thao tác phức hợp kết hợp giữa Ghi địa chỉ thanh ghi và Đọc nội dung:

1. Master phát **START**.
2. Gửi `[Địa chỉ Slave] + [W = 0]` $\rightarrow$ Slave phản hồi **ACK**.
3. Master gửi byte chỉ định `[Địa chỉ thanh ghi nội cần đọc]` $\rightarrow$ Slave phản hồi **ACK**.
4. Master không phát STOP, mà phát ngay điều kiện **Repeated START (Sr)**.
5. Gửi lại `[Địa chỉ Slave] + [R = 1]` $\rightarrow$ Slave phản hồi **ACK**.
6. Slave đẩy dữ liệu của thanh ghi nội ra ngoài $\rightarrow$ Master đọc và phản hồi **NACK** (nếu chỉ đọc 1 byte).
7. Master phát **STOP** kết thúc giao dịch.

*Hình 14.5 – Giản đồ thời gian giao dịch đọc thanh ghi thiết bị sử dụng Repeated START.*

### 14.3.6 Kỹ thuật Kéo dãn Xung nhịp (Clock Stretching)

Trong thực tế, một số thiết bị Slave tốc độ chậm (như cảm biến CO2, cảm biến nhiệt độ - độ ẩm phân giải cao, hoặc vi điều khiển khác làm Slave) cần thời gian để chuyển đổi tương tự - số hoặc xử lý ngắt trước khi có dữ liệu trả về cho Master. 
Sau khi nhận được byte địa chỉ hoặc byte dữ liệu, Slave sẽ chủ động **ghìm chân SCL ở mức Thấp**. Vì đường SCL là open-drain, Master dù có thả nổi SCL thì đường dây vẫn bị giữ ở mức Thấp. Mạch phần cứng của Master sẽ tự động dừng bộ đếm thời gian và kiên nhẫn chờ đợi cho đến khi Slave xử lý xong và nhả chân SCL lên mức Cao thì Master mới phát tiếp chu kỳ xung tiếp theo.

Ngoại vi I2C của STM32F407 hỗ trợ hoàn toàn cơ chế Clock Stretching phần cứng. Tuy nhiên, nếu lập trình mô phỏng I2C bằng phần mềm (Bit-Banging GPIO), ta phải chủ động đọc lại trạng thái chân SCL sau khi xuất mức 1 để tránh lỗi đồng bộ.

### 14.3.7 Bản chất Bit ACK/NACK và Nguyên nhân phát sinh NACK

Tại xung nhịp thứ 9 của mỗi khung truyền:
- Bên phát thả nổi đường SDA lên mức cao.
- Nếu bên nhận kéo SDA xuống mức Thấp trong suốt nửa chu kỳ cao của xung SCL $\implies$ **ACK (Acknowledge)**.
- Nếu đường SDA vẫn duy trì ở mức Cao $\implies$ **NACK (Not Acknowledge)**.

Ý nghĩa thực tế của việc xuất hiện NACK:
1. **Thiết bị không tồn tại:** Master gọi địa chỉ nhưng không có Slave nào trùng khớp $\implies$ Không ai kéo SDA $\implies$ NACK.
2. **Thiết bị đang bận phần cứng:** Slave đang bận chu kỳ ghi nội (như chip nhớ EEPROM AT24C mất $5\text{ ms}$ để ghi dữ liệu từ đệm vào ô nhớ Flash) $\implies$ Slave từ chối nhận lệnh và trả về NACK.
3. **Bộ đệm bị tràn:** Slave không còn đủ bộ nhớ RAM để nhận thêm byte dữ liệu tiếp theo.
4. **Lệnh hoặc thanh ghi không hợp lệ:** Master truy xuất vào vùng địa chỉ không được hỗ trợ.
5. **Master chủ động báo dừng đọc:** Master gửi NACK ở byte cuối cùng để Slave nhả chân SDA, tạo điều kiện cho Master phát xung STOP an toàn.

---

## 14.4 Khối Ngoại vi I2C trên Vi điều khiển STM32F407

STM32F407 tích hợp **3 khối ngoại vi I2C độc lập (I2C1, I2C2, I2C3)**, tất cả đều được cấp xung nhịp từ bus ngoại vi **APB1** (tần số tối đa $f_{\text{PCLK1}} = 42\text{ MHz}$).

### 14.4.1 Ánh xạ Chân Ngoại vi (Alternate Function AF4)

Các chân I2C của STM32F407 bắt buộc phải được cấu hình ở chế độ **Alternate Function AF4**, kiểu ngõ ra **Open-Drain**:

| Bộ I2C | Chân tín hiệu SCL | Chân tín hiệu SDA | Vị trí trên Kit STM32F407VET6 |
| :---: | :---: | :---: | :--- |
| **I2C1** | **PB6** hoặc **PB8** | **PB7** hoặc **PB9** | PB6/PB7 đưa ra hàng rào cắm mở rộng; PB8/PB9 thường nối IC mở rộng. |
| **I2C2** | **PB10** | **PB11** | Có sẵn trên hàng rào cắm GPIO Port B. |
| **I2C3** | **PA8** | **PC9** | Chân PA8 dùng chung với MCO1; PC9 nằm trên bus SDIO/Camera. |

#### Nguyên lý hoạt động và chức năng các khối bên trong ngoại vi I2C

Theo tài liệu STMicroelectronics RM0090 (Chương 27 - Inter-integrated circuit interface), bộ ngoại vi I2C trên STM32F407 được cấu trúc từ các khối chức năng phần cứng chuyên trách sau:

1. **Bộ tạo xung nhịp SCL (Clock Generator Logic):**
   - Nhận xung nhịp từ bus ngoại vi APB1 ($f_{\text{PCLK1}} = 42\text{ MHz}$).
   - Sử dụng các giá trị nạp trong thanh ghi điều khiển xung `I2C_CCR` và thanh ghi thời gian tăng sườn `I2C_TRISE` để tạo ra chuỗi xung nhịp SCL chính xác cho các chế độ Standard-mode (100 kHz) hoặc Fast-mode (400 kHz với tỷ lệ Duty Cycle $1:1$ hoặc $16:9$).

2. **Khối thanh ghi dịch và thanh ghi dữ liệu (Shift Register & Data Register `I2C_DR`):**
   - Khi truyền dữ liệu: Byte dữ liệu từ thanh ghi `I2C_DR` được nạp song song vào thanh ghi dịch và dịch nối tiếp từng bit ra chân SDA (truyền bit có trọng số lớn MSB trước) đồng bộ theo từng sườn xung trên đường SCL.
   - Khi nhận dữ liệu: Thanh ghi dịch lấy mẫu từng bit trên đường SDA đồng bộ với xung nhịp SCL; sau khi nhận đủ 8 bit và phát xung ACK/NACK, toàn bộ byte được chuyển song song vào thanh ghi `I2C_DR` và bật cờ `RXNE` lên mức 1.

3. **Mạch phát hiện và phát sinh điều kiện START / STOP:**
   - Mạch giám sát liên tục đường truyền SDA trong khi đường SCL đang duy trì ở mức logic cao (HIGH):
     - Chuyển mức SDA từ HIGH xuống LOW trong khi SCL HIGH: Xác lập điều kiện START hoặc Repeated START.
     - Chuyển mức SDA từ LOW lên HIGH trong khi SCL HIGH: Xác lập điều kiện STOP giải phóng bus.
   - Ở chế độ Master, mạch chủ động điều khiển hai chân GPIO Open-Drain để tạo chuỗi tín hiệu này khi phần mềm thiết lập bit `START` hoặc `STOP` trong thanh ghi `I2C_CR1`.

4. **Mạch so sánh địa chỉ và phân xử bus (Address Comparator & Arbitration Logic):**
   - Khi hoạt động ở chế độ Slave, mạch so sánh địa chỉ liên tục đối chiếu địa chỉ 7-bit hoặc 10-bit nhận được từ bus với địa chỉ riêng được cài đặt trong thanh ghi `I2C_OAR1` / `I2C_OAR2`. Khi phát hiện địa chỉ trùng khớp, cờ `ADDR` được kích hoạt và mạch tự động sinh xung ACK phản hồi cho Master.
   - Mạch phân xử bus (Bus Arbitration): Trong hệ thống đa Master (Multi-Master), mạch liên tục so sánh mức logic thực tế trên chân SDA với bit mà bộ phát đang cố gắng xuất ra. Nếu Master xuất mức 1 (thả nổi) nhưng chân SDA bị một Master khác kéo xuống 0, mạch lập tức ngắt quyền phát, bật cờ mất quyền phân xử `ARLO` (Arbitration Lost) và chuyển trạng thái về Slave.

5. **Bộ lọc xung nhiễu tương tự và số (Noise Filters):**
   - Đường vào SDA và SCL được tích hợp bộ lọc tương tự (Analog Filter) có khả năng triệt tiêu các xung gai nhiễu điện áp có độ rộng lên đến 50 ns theo đúng tiêu chuẩn NXP I2C Specification.
   - Phần cứng cũng tích hợp bộ lọc số (Digital Filter) cấu hình được, giúp hệ thống vận hành ổn định trong các môi trường công nghiệp có độ nhiễu cao.

6. **Khối quản lý sự kiện và ngắt (Event & Error Interrupt Management):**
   - Tạo tín hiệu ngắt sự kiện `I2C_EV_IRQn` khi các cờ truyền nhận và trạng thái bus được kích hoạt (`SB`, `ADDR`, `BTF`, `TXE`, `RXNE`).
   - Tạo tín hiệu ngắt lỗi `I2C_ER_IRQn` khi phát hiện các sự cố phần cứng (`BERR` - sai lệch điều kiện bus, `ARLO` - mất quyền phân xử, `AF` - thiết bị nhận không gửi ACK, `OVR` - tràn bộ đệm, `TIMEOUT` - vượt quá thời gian chờ bus).

### 14.4.2 Cấu trúc các Thanh ghi Cốt lõi của khối I2C

Khối I2C của STM32F407 được điều khiển thông qua hệ thống thanh ghi 32-bit theo tài liệu RM0090:

| Tên thanh ghi | Chức năng chi tiết theo Reference Manual (RM0090) |
| :--- | :--- |
| `I2C_CR1` | **Control Register 1:** Bật/Tắt ngoại vi (`PE`), phát lệnh `START`, `STOP`, cho phép xác nhận `ACK`, điều khiển cờ `POS`, và lệnh reset mềm `SWRST`. |
| `I2C_CR2` | **Control Register 2:** Cài đặt tần số xung clock bus APB1 (`FREQ[5:0]`), bật/tắt ngắt sự kiện (`ITEVTEN`), ngắt bộ đệm (`ITBUFEN`), ngắt lỗi (`ITERREN`), và kích hoạt DMA (`DMAEN`). |
| `I2C_OAR1` / `OAR2` | **Own Address Registers:** Cấu hình địa chỉ riêng của STM32 khi hoạt động ở chế độ Slave (chế độ 7-bit hoặc 10-bit). |
| `I2C_DR` | **Data Register:** Bộ đệm dữ liệu 8-bit truyền và nhận. |
| `I2C_SR1` | **Status Register 1:** Chứa các cờ sự kiện cốt lõi: `SB` (Start Bit), `ADDR` (Địa chỉ đã gửi/khớp), `BTF` (Byte Transfer Finished), `TXE` (Đệm phát rỗng), `RXNE` (Đệm nhận có dữ liệu), và các cờ lỗi phần cứng: `BERR` (Bus Error), `ARLO` (Arbitration Lost), `AF` (Acknowledge Failure), `OVR` (Overrun), `TIMEOUT`. |
| `I2C_SR2` | **Status Register 2:** Chứa các cờ trạng thái bus: `MSL` (Master/Slave Mode), `BUSY` (Bus đang có tín hiệu), `TRA` (Transmitter/Receiver). |
| `I2C_CCR` | **Clock Control Register:** Định cấu hình tốc độ truyền SCL (`CCR[11:0]`), chọn tỷ lệ chu kỳ nhiệm vụ xung `DUTY`, và chọn chế độ Standard hoặc Fast mode (`F/S`). |
| `I2C_TRISE` | **TRISE Register:** Cấu hình thời gian tăng sườn tối đa (Maximum Rise Time) tương ứng với chu kỳ xung của bus APB1. |

### 14.4.3 Cơ sở Toán học Tính toán Tham số CCR và TRISE

Để cấu hình xung nhịp SCL mong muốn ($f_{\text{SCL}}$), việc tính toán được căn cứ trên tần số xung nhịp bus APB1 ($f_{\text{PCLK1}} = 42\text{ MHz}$, chu kỳ $T_{\text{PCLK1}} = \frac{1}{42\text{ MHz}} \approx 23.81\text{ ns}$).

#### 1. Chế độ Chuẩn Standard-mode ($100\text{ kHz}$, $T_{\text{SCL}} = 10\text{ }\mu\text{s}$)
Ở chế độ này, xung SCL có dạng đối xứng với chu kỳ bán phần mức cao bằng mức thấp: $T_{\text{high}} = T_{\text{low}} = \frac{T_{\text{SCL}}}{2} = 5\text{ }\mu\text{s}$.
Theo RM0090: $T_{\text{high}} = \text{CCR} \times T_{\text{PCLK1}}$
$$\text{CCR} = \frac{f_{\text{PCLK1}}}{2 \times f_{\text{SCL}}} = \frac{42\,000\,000}{2 \times 100\,000} = \mathbf{210}$$

Thời gian tăng sườn tối đa cho phép là $t_{r(\max)} = 1000\text{ ns}$. Giá trị nạp vào thanh ghi `TRISE` được xác định bởi:
$$\text{TRISE} = \frac{t_{r(\max)}}{T_{\text{PCLK1}}} + 1 = \left( 1000\text{ ns} \times 42\text{ MHz} \right) + 1 = 42 + 1 = \mathbf{43}$$

#### 2. Chế độ Nhanh Fast-mode ($400\text{ kHz}$, $T_{\text{SCL}} = 2.5\text{ }\mu\text{s}$)
Ở Fast-mode, chuẩn I2C yêu cầu thời gian mức thấp phải dài hơn mức cao để đảm bảo xả hết điện tích bus. Bit `DUTY` trong `I2C_CCR` quy định 2 tỷ lệ:
- **Nếu `DUTY = 0` ($T_{\text{low}} / T_{\text{high}} = 2 / 1$):**
  $T_{\text{high}} = \text{CCR} \times T_{\text{PCLK1}}$, $T_{\text{low}} = 2 \times \text{CCR} \times T_{\text{PCLK1}} \implies T_{\text{SCL}} = 3 \times \text{CCR} \times T_{\text{PCLK1}}$
  $$\text{CCR} = \frac{f_{\text{PCLK1}}}{3 \times f_{\text{SCL}}} = \frac{42\,000\,000}{3 \times 400\,000} = \mathbf{35}$$
- **Thời gian tăng sườn tối đa ở Fast-mode** là $t_{r(\max)} = 300\text{ ns}$:
  $$\text{TRISE} = \left( 300\text{ ns} \times 42\text{ MHz} \right) + 1 = 12.6 + 1 \approx \mathbf{13}$$

---

## 14.5 Lập trình I2C Master bằng Thanh ghi Bare-metal CMSIS

### 14.5.1 Hàm Khởi tạo Khối I2C1 (PB6: SCL, PB7: SDA, 100 kHz)

```c
#include "stm32f4xx.h"

/**
 * @brief Khởi tạo phần cứng I2C1 Master ở tốc độ Standard 100 kHz
 */
void I2C1_BareMetal_Init(void) {
    /* 1. Cấp xung nhịp cho GPIOB (bus AHB1) và I2C1 (bus APB1) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    RCC->APB1ENR |= RCC_APB1ENR_I2C1EN;

    /* 2. Cấu hình chân PB6 (SCL) và PB7 (SDA) */
    // Chế độ Alternate Function (MODER = 10b)
    GPIOB->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOB->MODER |=  ((2U << (6 * 2)) | (2U << (7 * 2)));

    // Ngõ ra Open-Drain (OTYPER = 1) - BẮT BUỘC CHO I2C
    GPIOB->OTYPER |= (1U << 6) | (1U << 7);

    // Tốc độ cao High-Speed (OSPEEDR = 11b)
    GPIOB->OSPEEDR |= ((3U << (6 * 2)) | (3U << (7 * 2)));

    // Thả nổi không dùng kéo nội (PUPDR = 00b), dùng điện trở ngoài 4.7k
    GPIOB->PUPDR &= ~((3U << (6 * 2)) | (3U << (7 * 2)));

    // Ánh xạ sang Alternate Function AF4 (I2C1..3)
    GPIOB->AFR[0] &= ~((0xFU << (6 * 4)) | (0xFU << (7 * 4)));
    GPIOB->AFR[0] |=  ((4U << (6 * 4)) | (4U << (7 * 4)));

    /* 3. Reset mềm ngoại vi I2C1 để xóa sạch trạng thái lỗi cũ */
    I2C1->CR1 |=  I2C_CR1_SWRST;
    I2C1->CR1 &= ~I2C_CR1_SWRST;

    /* 4. Cấu hình tham số tốc độ hoạt động (khi bit PE = 0) */
    I2C1->CR2   = 42U;      // Tần số bus APB1 = 42 MHz (FREQ[5:0])
    I2C1->CCR   = 210U;     // 42 MHz / (2 * 100 kHz) = 210
    I2C1->TRISE = 43U;      // (1000 ns * 42 MHz) + 1 = 43

    /* 5. Kích hoạt ngoại vi I2C1 (Peripheral Enable) */
    I2C1->CR1 |= I2C_CR1_PE;
}
```

### 14.5.2 Cơ chế Chờ Cờ An toàn Chống Treo Máy (Timeout Protection)

Tuyệt đối không bao giờ dùng vòng lặp chờ cờ vô tận `while (!(I2C1->SR1 & ...));`. Nếu Slave bị mất nguồn, tuột dây hoặc treo bus, chương trình sẽ bị kẹt vĩnh viễn:

```c
#define I2C_TIMEOUT_CYCLES   100000UL

typedef enum {
    I2C_OK = 0,
    I2C_ERR_TIMEOUT,
    I2C_ERR_NACK
} I2C_Status_t;

/**
 * @brief Chờ cờ trạng thái trong SR1 kèm bộ đếm Timeout và phát hiện lỗi NACK (AF)
 */
static I2C_Status_t I2C1_WaitSR1_Flag(uint32_t flag_mask) {
    uint32_t timeout = I2C_TIMEOUT_CYCLES;
    while ((I2C1->SR1 & flag_mask) == 0U) {
        // Nếu phát hiện cờ AF (Acknowledge Failure) - Slave trả NACK
        if (I2C1->SR1 & I2C_SR1_AF) {
            I2C1->SR1 &= ~I2C_SR1_AF;   // Xóa cờ lỗi AF
            I2C1->CR1 |= I2C_CR1_STOP;  // Phát STOP giải phóng bus
            return I2C_ERR_NACK;
        }
        if (--timeout == 0U) {
            return I2C_ERR_TIMEOUT;
        }
    }
    return I2C_OK;
}

/**
 * @brief Xóa cờ ADDR theo đúng chuẩn RM0090: Đọc thanh ghi SR1 rồi đọc thanh ghi SR2
 */
static inline void I2C1_Clear_ADDR(void) {
    __IO uint32_t tmpreg;
    tmpreg = I2C1->SR1;
    tmpreg = I2C1->SR2;
    (void)tmpreg; // Tránh cảnh báo biến không sử dụng của compiler
}
```

### 14.5.3 Hàm Ghi Khối Dữ liệu (Master Transmitter)

```c
I2C_Status_t I2C1_BareMetal_Write(uint8_t addr7, const uint8_t *pData, uint16_t len, uint8_t send_stop) {
    I2C_Status_t status;

    /* 1. Phát điều kiện START */
    I2C1->CR1 |= I2C_CR1_START;
    if ((status = I2C1_WaitSR1_Flag(I2C_SR1_SB)) != I2C_OK) return status;

    /* 2. Gửi địa chỉ 7-bit + bit Write (0) */
    I2C1->DR = (uint8_t)(addr7 << 1);
    if ((status = I2C1_WaitSR1_Flag(I2C_SR1_ADDR)) != I2C_OK) return status;
    I2C1_Clear_ADDR(); // Xóa cờ ADDR để bắt đầu phiên truyền byte

    /* 3. Truyền từng byte dữ liệu */
    for (uint16_t i = 0; i < len; i++) {
        if ((status = I2C1_WaitSR1_Flag(I2C_SR1_TXE)) != I2C_OK) return status;
        I2C1->DR = pData[i];
    }

    /* 4. Chờ byte cuối cùng hoàn tất truyền xong (cờ BTF = 1) */
    if ((status = I2C1_WaitSR1_Flag(I2C_SR1_BTF)) != I2C_OK) return status;

    /* 5. Phát điều kiện STOP nếu được yêu cầu */
    if (send_stop) {
        I2C1->CR1 |= I2C_CR1_STOP;
    }
    return I2C_OK;
}
```

### 14.5.4 Hàm Đọc Khối Dữ liệu (Master Receiver Chuẩn RM0090)

```c
I2C_Status_t I2C1_BareMetal_Read(uint8_t addr7, uint8_t *pData, uint16_t len) {
    I2C_Status_t status;
    if (len == 0U) return I2C_OK;

    I2C1->CR1 |= I2C_CR1_ACK;
    if (len == 2U) I2C1->CR1 |= I2C_CR1_POS;

    /* 1. Phát START */
    I2C1->CR1 |= I2C_CR1_START;
    if ((status = I2C1_WaitSR1_Flag(I2C_SR1_SB)) != I2C_OK) return status;

    /* 2. Gửi địa chỉ 7-bit + bit Read (1) */
    I2C1->DR = (uint8_t)((addr7 << 1) | 1U);
    if ((status = I2C1_WaitSR1_Flag(I2C_SR1_ADDR)) != I2C_OK) return status;

    /* 3. Xử lý nhận theo số lượng byte quy định bởi RM0090 */
    if (len == 1U) {
        // Trường hợp nhận duy nhất 1 byte: Tắt ACK trước khi xóa ADDR
        I2C1->CR1 &= ~I2C_CR1_ACK;
        I2C1_Clear_ADDR();
        I2C1->CR1 |= I2C_CR1_STOP; // Phát STOP ngay lập tức
        if ((status = I2C1_WaitSR1_Flag(I2C_SR1_RXNE)) != I2C_OK) return status;
        pData[0] = (uint8_t)I2C1->DR;
    } 
    else if (len == 2U) {
        // Trường hợp nhận đúng 2 byte
        I2C1_Clear_ADDR();
        I2C1->CR1 &= ~I2C_CR1_ACK;
        if ((status = I2C1_WaitSR1_Flag(I2C_SR1_BTF)) != I2C_OK) return status;
        I2C1->CR1 |= I2C_CR1_STOP;
        pData[0] = (uint8_t)I2C1->DR;
        pData[1] = (uint8_t)I2C1->DR;
        I2C1->CR1 &= ~I2C_CR1_POS;
    } 
    else {
        // Trường hợp nhận từ 3 byte trở lên
        I2C1_Clear_ADDR();
        uint16_t remain = len;
        while (remain > 3U) {
            if ((status = I2C1_WaitSR1_Flag(I2C_SR1_RXNE)) != I2C_OK) return status;
            *pData++ = (uint8_t)I2C1->DR;
            remain--;
        }
        // Khi còn lại 3 byte cuối: Chờ BTF
        if ((status = I2C1_WaitSR1_Flag(I2C_SR1_BTF)) != I2C_OK) return status;
        I2C1->CR1 &= ~I2C_CR1_ACK;
        *pData++ = (uint8_t)I2C1->DR; // Byte N-2
        I2C1->CR1 |= I2C_CR1_STOP;    // Phát STOP
        *pData++ = (uint8_t)I2C1->DR; // Byte N-1
        if ((status = I2C1_WaitSR1_Flag(I2C_SR1_RXNE)) != I2C_OK) return status;
        *pData = (uint8_t)I2C1->DR;   // Byte N
    }
    return I2C_OK;
}
```

### 14.5.5 Đọc/Ghi Thanh ghi Nội Thiết bị (Repeated START)

```c
I2C_Status_t I2C1_BareMetal_ReadReg(uint8_t addr7, uint8_t reg_addr, uint8_t *pData, uint16_t len) {
    // Ghi địa chỉ thanh ghi nội nhưng KHÔNG phát STOP (send_stop = 0)
    I2C_Status_t status = I2C1_BareMetal_Write(addr7, &reg_addr, 1, 0);
    if (status != I2C_OK) return status;

    // Đọc dữ liệu ra bằng Repeated START
    return I2C1_BareMetal_Read(addr7, pData, len);
}

I2C_Status_t I2C1_BareMetal_WriteReg(uint8_t addr7, uint8_t reg_addr, const uint8_t *pData, uint16_t len) {
    uint8_t packet[32];
    if (len > 31U) return I2C_ERR_TIMEOUT;
    packet[0] = reg_addr;
    for (uint16_t i = 0; i < len; i++) {
        packet[i + 1] = pData[i];
    }
    return I2C1_BareMetal_Write(addr7, packet, len + 1, 1);
}
```

### 14.5.6 Thuật toán Quét Bus Tự động (I2C Bus Scanner)

```c
uint8_t i2c_found_devices[16];
uint8_t i2c_device_count = 0;

void I2C1_BareMetal_ScanBus(void) {
    i2c_device_count = 0;
    for (uint8_t addr = 0x08; addr <= 0x77; addr++) {
        // Phát START
        I2C1->CR1 |= I2C_CR1_START;
        if (I2C1_WaitSR1_Flag(I2C_SR1_SB) != I2C_OK) continue;

        // Gửi địa chỉ + W
        I2C1->DR = (uint8_t)(addr << 1);
        if (I2C1_WaitSR1_Flag(I2C_SR1_ADDR) == I2C_OK) {
            // Thiết bị có tồn tại và phản hồi ACK!
            I2C1_Clear_ADDR();
            I2C1->CR1 |= I2C_CR1_STOP;
            if (i2c_device_count < 16) {
                i2c_found_devices[i2c_device_count++] = addr;
            }
        }
        // Chờ cờ STOP xóa để bus rảnh trước khi thử địa chỉ tiếp theo
        while (I2C1->CR1 & I2C_CR1_STOP);
    }
}
```

---

## 14.6 Lập trình I2C Master bằng Thư viện STM32Cube HAL

Mục này hướng dẫn triển khai giao tiếp I2C Master trên vi điều khiển STM32F407 theo lộ trình từ đơn giản đến chuyên sâu, đồng bộ hoàn toàn với phong cách sư phạm đã thực hiện ở phần UART (Chương 12). Ta bắt đầu từ việc kiểm tra sự hiện diện của Slave trên bus, truyền nhận dữ liệu cơ bản ở chế độ Polling (thăm dò), làm chủ hai hàm đặc thù của I2C là đọc/ghi thanh ghi nội (`Mem_Read`/`Mem_Write`), rồi nâng cấp lên cơ chế xử lý bất đồng bộ qua Ngắt (Interrupt) và DMA.

```text
                 LỘ TRÌNH LẬP TRÌNH I2C MASTER BẰNG HAL (I2C1, PB6/PB7)
 POLLING (chặn)   1. Kiểm tra Slave sẵn sàng (IsDeviceReady) ──► Quét Bus (I2C Scanner)
                  2. Truyền 1 byte / khối byte (Master_Transmit)
                  3. Nhận 1 byte / khối byte (Master_Receive)
                  4. Ghi thanh ghi nội (Mem_Write: RTC, EEPROM, OLED)
                  5. Đọc thanh ghi nội (Mem_Read: Repeated START đọc cảm biến/RTC)
                                  │
                                  ▼
 NGẮT (không chặn) 6. Đọc/Ghi qua Ngắt (Master_Transmit_IT, Mem_Read_IT) + Callback
                  7. Xử lý lỗi phần cứng (AF/NACK, BERR, ARLO) & Phục hồi bằng ErrorCallback
                                  │
                                  ▼
 DMA              8. Truyền nhận khối dữ liệu lớn bằng DMA (Mem_Read_DMA, Transmit_DMA)
                  9. Tổng hợp so sánh 3 chế độ (Polling vs Ngắt vs DMA)
```

### 14.6.1 Chuẩn bị chung và Cấu hình STM32CubeMX

**Biến handle `hi2c1`:** Trong thư viện HAL, mọi thông số cấu hình, trạng thái vận hành, máy trạng thái và bộ đệm của module I2C đều được đóng gói trong cấu trúc `I2C_HandleTypeDef`. Với bộ điều khiển `I2C1`, biến này có tên chuẩn là `hi2c1`.
- Khi kích hoạt `I2C1` ở chế độ **I2C** trong STM32CubeMX, phần mềm tự động khai báo biến toàn cục `I2C_HandleTypeDef hi2c1;` trong tệp `i2c.c` và xuất biến ra ngoài qua `extern I2C_HandleTypeDef hi2c1;` trong `i2c.h`.
- Ta không tự ý khai báo lại biến này bên ngoài các khối ghi chú người dùng (`/* USER CODE BEGIN ... */`) để tránh lỗi trùng lặp định nghĩa (Duplicate Symbol) khi CubeMX tái sinh mã nguồn.

**Phần cứng kit STM32F407VET6 (F4VE):**
- Cụm chân I2C1 mặc định: Chân **PB6** là `I2C1_SCL` (Clock), chân **PB7** là `I2C1_SDA` (Data).
- Điện trở kéo lên (Pull-Up): Hai đường PB6 và PB7 bắt buộc phải được gắn điện trở kéo lên nguồn 3.3V ($R_P = 4.7\text{ k}\Omega$). Trên kit F4VE hoặc trên các module cảm biến thực tế (DS3231, AT24C08, SSD1306), các điện trở này thường đã được tích hợp sẵn.
- Thiết bị thử nghiệm chuẩn: Module đồng hồ thời gian thực **RTC DS3231** có địa chỉ 7-bit cố định là `0x68` (hoặc module EEPROM **AT24C08** có địa chỉ `0x50`).

**Cấu hình trong CubeMX cho các mục trong phần này:**

| Mục cấu hình | Giá trị | Phân mục áp dụng |
|:---|:---|:---:|
| Connectivity → I2C1 → Mode | I2C | Toàn bộ 14.6 |
| I2C Speed Mode | Standard Mode (100 kHz) hoặc Fast Mode (400 kHz) | Toàn bộ 14.6 |
| I2C Clock Speed (Hz) | 100000 | Toàn bộ 14.6 |
| Addressing Mode | 7-bit | Toàn bộ 14.6 |
| GPIO Settings (PB6, PB7) | Output Open-Drain, Pull-Up, Very High Speed, Alternate AF4 | Khởi tạo phần cứng |
| NVIC Settings | Bật **I2C1 event interrupt** và **I2C1 error interrupt** | 14.6.2.6 – 14.6.2.7 |
| DMA Settings | Add `I2C1_TX` (DMA1 Stream 6), Add `I2C1_RX` (DMA1 Stream 0 / Stream 5) | 14.6.2.8 |

> [!IMPORTANT] Quy tắc vàng về Dịch bit Địa chỉ 7-bit trong Thư viện HAL I2C
> Toàn bộ các hàm giao tiếp I2C của STM32 HAL (`HAL_I2C_Master_...`, `HAL_I2C_Mem_...`, `HAL_I2C_IsDeviceReady`) đều yêu cầu tham số địa chỉ thiết bị `DevAddress` **phải ở dạng 8-bit (tức địa chỉ 7-bit đã được dịch sang trái 1 bit)**:
> $$\text{DevAddress} = \text{Address}_{\text{7-bit}} \ll 1$$
> Ví dụ: Module RTC DS3231 có địa chỉ 7-bit là `0x68` (`0b1101000`), khi đưa vào hàm HAL ta bắt buộc phải truyền `(0x68 << 1)` tức `0xD0`. Nếu truyền nhầm trực tiếp `0x68`, HAL sẽ phát ra địa chỉ `0x34` lên bus và dẫn đến lỗi không nhận được ACK (`HAL_ERROR` / `HAL_BUSY`).

> [!IMPORTANT] Thứ tự khởi tạo khi dùng DMA cho I2C
> Trong hàm `main()`, hàm `MX_DMA_Init()` bắt buộc phải được gọi **trước** hàm `MX_I2C1_Init()`. Nếu đảo ngược thứ tự, kênh DMA chưa được cấp xung nhịp và cấu hình khi I2C liên kết luồng DMA, khiến các hàm `_DMA` không thể kích hoạt bus.

**Mã khởi tạo do CubeMX sinh ra:**

```c
#include "stm32f4xx_hal.h"
#include <stdio.h>

I2C_HandleTypeDef hi2c1;

void MX_I2C1_Init(void) {
    hi2c1.Instance             = I2C1;
    hi2c1.Init.ClockSpeed      = 100000;
    hi2c1.Init.DutyCycle       = I2C_DUTYCYCLE_2;
    hi2c1.Init.OwnAddress1     = 0;
    hi2c1.Init.AddressingMode  = I2C_ADDRESSINGMODE_7BIT;
    hi2c1.Init.DualAddressMode = I2C_DUALADDRESS_DISABLE;
    hi2c1.Init.OwnAddress2     = 0;
    hi2c1.Init.GeneralCallMode = I2C_GENERALCALL_DISABLE;
    hi2c1.Init.NoStretchMode   = I2C_NOSTRETCH_DISABLE;
    HAL_I2C_Init(&hi2c1); // Gọi ngầm HAL_I2C_MspInit()
}

/* Cấp clock APB1, cấu hình chân PB6 (SCL), PB7 (SDA) Open-Drain AF4 và ngắt NVIC */
void HAL_I2C_MspInit(I2C_HandleTypeDef *hi2c) {
    if (hi2c->Instance == I2C1) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};

        __HAL_RCC_GPIOB_CLK_ENABLE();
        __HAL_RCC_I2C1_CLK_ENABLE();

        /* PB6: I2C1_SCL, PB7: I2C1_SDA */
        GPIO_InitStruct.Pin = GPIO_PIN_6 | GPIO_PIN_7;
        GPIO_InitStruct.Mode = GPIO_MODE_AF_OD; // Bắt buộc là Cực máng hở Open-Drain
        GPIO_InitStruct.Pull = GPIO_PULLUP;
        GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
        GPIO_InitStruct.Alternate = GPIO_AF4_I2C1;
        HAL_GPIO_Init(GPIOB, &GPIO_InitStruct);

        /* Cấu hình ngắt NVIC cho I2C1 */
        HAL_NVIC_SetPriority(I2C1_EV_IRQn, 2, 0);
        HAL_NVIC_EnableIRQ(I2C1_EV_IRQn);
        HAL_NVIC_SetPriority(I2C1_ER_IRQn, 2, 0);
        HAL_NVIC_EnableIRQ(I2C1_ER_IRQn);
    }
}

/* Trong stm32f4xx_it.c: chuyển giao ngắt sự kiện và ngắt lỗi cho thư viện HAL */
void I2C1_EV_IRQHandler(void) {
    HAL_I2C_EV_IRQHandler(&hi2c1);
}

void I2C1_ER_IRQHandler(void) {
    HAL_I2C_ER_IRQHandler(&hi2c1);
}
```

**Kiểu trả về của các hàm HAL I2C:** Toàn bộ các hàm giao tiếp I2C đều trả về kiểu enum `HAL_StatusTypeDef`:

| Giá trị | Ý nghĩa với ngoại vi I2C |
|:---|:---|
| `HAL_OK` | Thao tác thành công (với hàm `_IT`, `_DMA`: lệnh kích hoạt thành công, phần cứng bắt đầu xử lý). |
| `HAL_ERROR` | Lỗi tham số (con trỏ `NULL`, kích thước 0) hoặc Slave không phản hồi ACK (lỗi NACK). |
| `HAL_BUSY` | Bus I2C hoặc module I2C đang bận xử lý giao dịch khác, hoặc bus đang bị khóa cứng. |
| `HAL_TIMEOUT` | Hết thời gian chờ tối đa mà cờ sự kiện phần cứng chưa xuất hiện (chỉ xảy ra ở Polling). |

---

### 14.6.2 Các hàm API cốt lõi và Lộ trình thực hành

#### 14.6.2.1 Hàm kiểm tra thiết bị sẵn sàng HAL_I2C_IsDeviceReady (Ping Slave và Quét Bus)

```c
HAL_StatusTypeDef HAL_I2C_IsDeviceReady(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint32_t Trials, uint32_t Timeout);
```
- `hi2c`: Con trỏ tới biến quản lý ngoại vi I2C (`&hi2c1`). Biến này được STM32CubeMX tự động sinh ra trong `i2c.c`.
- `DevAddress`: Địa chỉ của thiết bị Slave cần thăm dò ở dạng 8-bit (địa chỉ 7-bit đã dịch trái 1 bit: `Address << 1`).
- `Trials`: Số lần thử gửi lại địa chỉ nếu Slave phản hồi NACK hoặc chưa kịp phản hồi (thường đặt từ 1 đến 3 lần đối với kiểm tra thông thường, hoặc lớn hơn khi chờ chip EEPROM hoàn tất chu trình ghi nội bộ).
- `Timeout`: Thời gian chờ tối đa cho mỗi lần thử bằng mili-giây (ms); nếu sau khoảng thời gian này Slave chưa phản hồi thì hàm chuyển sang lần thử tiếp theo hoặc thoát ra.

*Giá trị trả về (`HAL_StatusTypeDef`):*
- `HAL_OK`: Thiết bị Slave có mặt trên bus và đã phát tín hiệu phản hồi ACK xác nhận.
- `HAL_ERROR`: Không có thiết bị nào tại địa chỉ này (phản hồi NACK), hoặc xảy ra lỗi phần cứng trên đường truyền.
- `HAL_BUSY`: Ngoại vi I2C hoặc đường truyền bus đang bận xử lý một phiên truyền thông khác.
- `HAL_TIMEOUT`: Hết thời gian chờ quy định cho các lần thử.

**Đặc tính hoạt động (Polling - Blocking Mode):**
Hàm hoạt động ở chế độ thăm dò có chặn. Khi được gọi, hàm tạo điều kiện START trên bus, phát ra byte địa chỉ `DevAddress` với bit $R/\overline{W} = 0$ (hướng Ghi), sau đó lắng nghe bit phản hồi ACK từ Slave tại xung nhịp thứ 9. Nếu Slave kéo SDA xuống mức Thấp (ACK), hàm phát điều kiện STOP và trả về ngay `HAL_OK`. Nếu Slave không phản hồi (NACK) và đã thử hết số lần `Trials`, hàm phát STOP và trả về `HAL_ERROR`.

**Phần cứng kit STM32F407VET6 (F4VE):**
- Ngoại vi `I2C1`: Chân PB6 (`I2C1_SCL`) và PB7 (`I2C1_SDA`) nối với chân SCL và SDA của module RTC DS3231 (địa chỉ 7-bit `0x68`) qua 2 điện trở kéo lên $4.7\text{ k}\Omega$ lên 3.3V, chân GND nối chung.

**Ví dụ thực tế 14.1: Quét toàn bộ bus I2C (I2C Bus Scanner):**

```c
/**
 * @brief Quét toàn bộ 112 địa chỉ khả dụng trên bus I2C1 và xuất kết quả qua USART1
 */
void I2C_Scan_Bus(void) {
    char msg[64];
    uint8_t count = 0;

    printf("\r\n--- BAT DAU QUET BUS I2C1 (HAL) ---\r\n");

    /* Quét dải địa chỉ chuẩn 7-bit từ 0x08 đến 0x77 */
    for (uint8_t addr = 0x08; addr <= 0x77; addr++) {
        /* Dịch trái 1 bit: DevAddress = addr << 1, thử 1 lần, Timeout 10 ms */
        if (HAL_I2C_IsDeviceReady(&hi2c1, (uint16_t)(addr << 1), 1, 10) == HAL_OK) {
            snprintf(msg, sizeof(msg), "[FOUND] Tim thay thiet bi tai dia chi 7-bit: 0x%02X\r\n", addr);
            printf("%s", msg);
            count++;
        }
    }

    if (count == 0) {
        printf("[CANH BAO] Khong tim thay thiet bi nao tren bus I2C1!\r\n");
    } else {
        printf("--- Quet hoan tat! Tim thay tong cong %d thiet bi ---\r\n", count);
    }
}
```

**Giải thích hoạt động:**
Hàm duyệt qua toàn bộ dải địa chỉ 7-bit chuẩn từ `0x08` đến `0x77` (112 địa chỉ). Tại mỗi vòng lặp, ta dịch địa chỉ sang trái 1 bit `(addr << 1)` để tạo thành byte địa chỉ 8-bit theo đúng quy ước của HAL. Nếu Slave tương ứng hiện diện trên bus, hàm `HAL_I2C_IsDeviceReady()` trả về `HAL_OK` và ta xuất thông báo tìm thấy địa chỉ lên Serial Terminal thông qua cổng `USART1`. Kết quả quan sát trên Serial Terminal khi cắm module RTC DS3231 (tích hợp cả chip nhớ EEPROM AT24C32):
```text
--- BAT DAU QUET BUS I2C1 (HAL) ---
[FOUND] Tim thay thiet bi tai dia chi 7-bit: 0x57
[FOUND] Tim thay thiet bi tai dia chi 7-bit: 0x68
--- Quet hoan tat! Tim thay tong cong 2 thiet bi ---
```
Trong đó địa chỉ `0x68` là chip RTC DS3231, còn `0x57` là chip nhớ EEPROM AT24C32 đi kèm trên module.

**Bản chất Bare-metal bên dưới:**
Hàm thiết lập bit `START` trong thanh ghi `I2C_CR1`, chờ cờ `SB` (Start Bit) trong `I2C_SR1`, sau đó nạp `I2C1->DR = DevAddress`. Hàm tiếp tục chờ cờ `ADDR` (bật lên khi Slave phát ACK) hoặc cờ `AF` (Acknowledge Failure khi Slave phát NACK). Nếu có cờ `ADDR`, hàm đọc `SR1` rồi `SR2` để xóa cờ, phát STOP bằng cách đặt bit `STOP` trong `CR1` và trả về `HAL_OK`. Nếu gặp cờ `AF`, hàm xóa cờ bằng macro `__HAL_I2C_CLEAR_FLAG(hi2c, I2C_FLAG_AF)`, phát STOP và thử lại hoặc thoát lỗi.

---

#### 14.6.2.2 Hàm Master truyền dữ liệu chế độ Polling HAL_I2C_Master_Transmit (Truyền 1 byte / khối byte)

```c
HAL_StatusTypeDef HAL_I2C_Master_Transmit(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint8_t *pData, uint16_t Size, uint32_t Timeout);
```
- `hi2c`: Con trỏ tới biến quản lý ngoại vi I2C (`&hi2c1`).
- `DevAddress`: Địa chỉ 8-bit của Slave (`Address << 1`).
- `pData`: Con trỏ trỏ tới vùng nhớ đệm chứa dữ liệu cần truyền (kiểu `uint8_t *`).
- `Size`: Số lượng byte dữ liệu cần truyền (khi truyền 1 byte thì `Size = 1`).
- `Timeout`: Thời gian chờ tối đa bằng mili-giây (ms).

*Giá trị trả về (`HAL_StatusTypeDef`):*
- `HAL_OK`: Đã truyền thành công toàn bộ `Size` byte và nhận đủ ACK từ Slave.
- `HAL_ERROR`: Slave phát NACK ở bất kỳ byte nào (kể cả byte địa chỉ), hoặc tham số sai (`pData == NULL`, `Size == 0`).
- `HAL_BUSY`: Bus I2C đang bận hoặc ngoại vi đang trong phiên truyền nhận khác.
- `HAL_TIMEOUT`: Hết thời gian Timeout trước khi truyền xong.

**Đặc tính hoạt động (Polling - Blocking Mode):**
Hàm giữ CPU dừng lại trong vòng lặp kín để kiểm soát toàn bộ chu trình truyền: phát START $\rightarrow$ phát `DevAddress` (Write) $\rightarrow$ chờ ACK $\rightarrow$ tuần tự nạp từng byte dữ liệu vào thanh ghi truyền và chờ Slave phát ACK $\rightarrow$ phát điều kiện STOP để giải phóng bus. Trong suốt thời gian này, CPU không thể thực thi công việc khác trong `main()`.

**Phần cứng kit STM32F407VET6 (F4VE):**
- Bus `I2C1` chân PB6/PB7 kết nối IC mở rộng GPIO như PCF8574 (địa chỉ mặc định `0x20`) hoặc màn hình OLED SSD1306 (địa chỉ `0x3C`).

**Ví dụ thực tế 14.2: Truyền 1 byte lệnh xuất mức logic qua IC mở rộng PCF8574:**

```c
#define PCF8574_ADDR   0x20

uint8_t output_data = 0xAA; // 0b10101010: Bật xen kẽ các ngõ ra P0 - P7
HAL_StatusTypeDef st;

/* Truyền 1 byte dữ liệu đến PCF8574, thời gian chờ tối đa 100 ms */
st = HAL_I2C_Master_Transmit(&hi2c1, (PCF8574_ADDR << 1), &output_data, 1, 100);

if (st != HAL_OK) {
    /* Xử lý lỗi: Slave không phản hồi hoặc hết hạn Timeout */
}
```

**Giải thích hoạt động:**
Ta khai báo biến `output_data = 0xAA` chứa dữ liệu 1 byte cần xuất. Khi gọi `HAL_I2C_Master_Transmit()`, hàm phát điều kiện START, gửi byte địa chỉ `(0x20 << 1) = 0x40`, kiểm tra ACK từ PCF8574, đẩy byte `0xAA` lên bus, nhận ACK thứ hai và kết thúc bằng điều kiện STOP. Toàn bộ 8 chân I/O của IC PCF8574 lập tức chuyển trạng thái sang mức logic xen kẽ `10101010`. Nếu IC không gắn trên mạch hoặc lỏng chân, hàm phát hiện NACK phần cứng và trả về ngay `HAL_ERROR` trong vòng chưa đầy $1\text{ ms}$.

**Bản chất Bare-metal bên dưới:**
Sau khi phát byte địa chỉ và xóa cờ `ADDR`, hàm liên tục lặp kiểm tra cờ `TXE` (Transmit buffer empty) trong thanh ghi `I2C_SR1`. Mỗi khi `TXE = 1`, HAL nạp byte tiếp theo vào `I2C1->DR`:
```c
/* Bản chất vòng lặp truyền từng byte trong HAL_I2C_Master_Transmit: */
while (Size > 0) {
    while (!(__HAL_I2C_GET_FLAG(hi2c, I2C_FLAG_TXE))) {
        if ((HAL_GetTick() - tickstart) > Timeout) return HAL_TIMEOUT;
    }
    hi2c->Instance->DR = *pData++;
    Size--;
    while (!(__HAL_I2C_GET_FLAG(hi2c, I2C_FLAG_BTF))) { // Chờ truyền xong byte và nhận ACK
        if ((HAL_GetTick() - tickstart) > Timeout) return HAL_TIMEOUT;
    }
}
```
Sau khi truyền xong byte cuối cùng, hàm ghi bit `STOP` vào `I2C_CR1` để giải phóng bus.

**Quy tắc Timeout trong I2C:**
Ở tần số chuẩn Standard-mode $100\text{ kHz}$, thời gian truyền 1 bit là $10\text{ µs}$. Một khung byte gồm 8 bit dữ liệu + 1 bit ACK mất $9 \times 10\text{ µs} = 90\text{ µs} = 0{,}09\text{ ms}$. Khi truyền một khối 100 byte, thời gian truyền vật lý chỉ khoảng $9\text{ ms}$. Do đó, thiết lập `Timeout = 100 ms` là hoàn toàn dư dả và an toàn, vừa đảm bảo thời gian cho Slave phản hồi, vừa bảo vệ hệ thống không bị treo vô hạn nếu xảy ra sự cố phần cứng.

---

#### 14.6.2.3 Hàm Master nhận dữ liệu chế độ Polling HAL_I2C_Master_Receive (Nhận 1 byte / khối byte)

```c
HAL_StatusTypeDef HAL_I2C_Master_Receive(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint8_t *pData, uint16_t Size, uint32_t Timeout);
```
- `hi2c`: Con trỏ tới handle I2C (`&hi2c1`).
- `DevAddress`: Địa chỉ Slave 8-bit (`Address << 1`).
- `pData`: Con trỏ trỏ tới bộ đệm nhận (kiểu `uint8_t *`).
- `Size`: Số lượng byte cần đọc.
- `Timeout`: Thời gian chờ tối đa (ms).

*Giá trị trả về (`HAL_StatusTypeDef`):*
- `HAL_OK`: Đã nhận đủ `Size` byte thành công.
- `HAL_ERROR`: Slave phát NACK ở pha gửi địa chỉ hoặc lỗi tham số.
- `HAL_BUSY`: Bus bận.
- `HAL_TIMEOUT`: Hết thời gian chờ.

**Đặc tính hoạt động (Polling - Blocking Mode):**
Master phát START $\rightarrow$ Gửi `DevAddress` với bit $R/\overline{W} = 1$ (hướng Đọc) $\rightarrow$ Đón nhận `Size` byte dữ liệu từ Slave. Master tự động phát ACK sau mỗi byte nhận được, riêng ở byte cuối cùng Master chủ động phát **NACK** và điều kiện **STOP** để báo cho Slave ngừng đẩy dữ liệu.

**Phần cứng kit STM32F407VET6 (F4VE):**
- Đọc trạng thái 8 chân ngõ vào từ IC mở rộng PCF8574 (địa chỉ `0x20`).

**Ví dụ thực tế 14.3: Đọc 1 byte trạng thái từ IC mở rộng PCF8574:**

```c
uint8_t pin_inputs = 0xFF;

/* Đọc 1 byte trạng thái từ PCF8574 qua I2C1, Timeout 100 ms */
if (HAL_I2C_Master_Receive(&hi2c1, (PCF8574_ADDR << 1), &pin_inputs, 1, 100) == HAL_OK) {
    printf("Gia tri ngo vao PCF8574: 0x%02X\r\n", pin_inputs);
}
```

**Giải thích hoạt động:**
Hàm đọc trực tiếp 1 byte từ Slave mà không chỉ định địa chỉ thanh ghi con (phù hợp với các linh kiện đơn giản như PCF8574 hoặc ADC ADS1115 ở chế độ chuyển đổi liên tục). Khi nhận byte duy nhất này, Master phát NACK và STOP theo đúng tiêu chuẩn bus I2C. Kết quả quan sát trên Serial Terminal: `Gia tri ngo vao PCF8574: 0xF0` tương ứng với 4 chân cao ở mức 1 và 4 chân thấp ở mức 0.

**Bản chất Bare-metal bên dưới:**
Khối nhận I2C trên STM32F4 có cơ chế shift-register kép rất phức tạp theo tài liệu *RM0090*. Khi chỉ nhận 1 byte (`Size == 1`), Master bắt buộc phải **xóa bit ACK (`ACK = 0`) và phát lệnh STOP ngay khi cờ `ADDR` vừa được xóa**, trước khi byte dữ liệu bắt đầu đưa đến chân SDA, nhằm ngăn ngừa Master tự động phát thêm một chu kỳ xung nhịp ngoài ý muốn. Thư viện HAL đóng gói toàn bộ quy trình phức tạp này bên trong `HAL_I2C_Master_Receive()`.

---

#### 14.6.2.4 Hàm ghi thanh ghi nội thiết bị HAL_I2C_Mem_Write (Memory Write)

```c
HAL_StatusTypeDef HAL_I2C_Mem_Write(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint16_t MemAddress, uint16_t MemAddSize, uint8_t *pData, uint16_t Size, uint32_t Timeout);
```
- `hi2c`: Con trỏ handle ngoại vi (`&hi2c1`).
- `DevAddress`: Địa chỉ Slave 8-bit (`Address << 1`).
- `MemAddress`: Địa chỉ thanh ghi con nội bộ (Internal Memory Address) cần ghi bên trong IC Slave (ví dụ địa chỉ thanh ghi cấu hình, địa chỉ ô nhớ EEPROM).
- `MemAddSize`: Độ dài địa chỉ thanh ghi con:
  - `I2C_MEMADD_SIZE_8BIT`: Dùng cho thanh ghi 1 byte (`0x00` – `0xFF`), áp dụng cho đại đa số cảm biến (RTC DS3231, MPU6050, BMP280, EEPROM AT24C02/04/08/16).
  - `I2C_MEMADD_SIZE_16BIT`: Dùng cho thanh ghi 2 byte (`0x0000` – `0xFFFF`), áp dụng cho EEPROM dung lượng lớn (AT24C32, AT24C64, AT24C256, AT24C512).
- `pData`: Con trỏ trỏ tới vùng nhớ chứa dữ liệu cần ghi.
- `Size`: Số lượng byte dữ liệu cần ghi vào thanh ghi nội.
- `Timeout`: Thời gian chờ tối đa bằng ms.

*Giá trị trả về (`HAL_StatusTypeDef`):* `HAL_OK`, `HAL_ERROR`, `HAL_BUSY`, `HAL_TIMEOUT`.

**Đặc tính hoạt động (Memory Write - Blocking Mode):**
Đây là hàm tiện ích cấp cao đặc thù của STM32 HAL. Thay vì ta phải tự cấp phát một mảng đệm tạm, ghép địa chỉ thanh ghi vào phần tử đầu rồi gọi `HAL_I2C_Master_Transmit()`, hàm `HAL_I2C_Mem_Write()` tự động điều khiển phần cứng: phát START $\rightarrow$ phát `DevAddress` (Write) $\rightarrow$ phát `MemAddress` (1 hoặc 2 byte) $\rightarrow$ liên tiếp phát toàn bộ `Size` byte dữ liệu trong `pData` $\rightarrow$ phát STOP.

**Phần cứng kit STM32F407VET6 (F4VE):**
- Module RTC DS3231 (địa chỉ `0x68`, thanh ghi Control `0x0E`) hoặc module EEPROM AT24C08 (địa chỉ `0x50`).

**Ví dụ thực tế 14.4: Cài đặt thanh ghi điều khiển Control Register (0x0E) của RTC DS3231:**

```c
#define DS3231_ADDR       0x68
#define DS3231_REG_CTRL   0x0E

/* Tắt ngắt Alarm và bật bộ dao động tạo xung 1 Hz trên chân SQW */
uint8_t ctrl_val = 0x00;
HAL_StatusTypeDef st;

st = HAL_I2C_Mem_Write(&hi2c1, (DS3231_ADDR << 1), DS3231_REG_CTRL,
                       I2C_MEMADD_SIZE_8BIT, &ctrl_val, 1, 100);

if (st != HAL_OK) {
    /* Xử lý lỗi giao tiếp */
}
```

**Giải thích hoạt động:**
Ta truyền tham số `MemAddress = DS3231_REG_CTRL` (`0x0E`) với kích thước `I2C_MEMADD_SIZE_8BIT`. Hàm gửi byte địa chỉ thiết bị `0xD0`, kế đến byte thanh ghi `0x0E`, và cuối cùng ghi giá trị `0x00` vào ô nhớ đó rồi phát STOP. Toàn bộ thao tác diễn ra trọn vẹn trong một giao dịch chuẩn mực. Chân SQW của module DS3231 lập tức bắt đầu phát xung vuông có tần số chính xác $1\text{ Hz}$.

**Bản chất Bare-metal bên dưới:**
Tương đương với chuỗi thao tác: phát START $\rightarrow$ gửi `ADDR+W` $\rightarrow$ gửi `MemAddress` qua `DR` $\rightarrow$ tuần tự nạp dữ liệu `pData` qua `DR` $\rightarrow$ phát STOP.

---

#### 14.6.2.5 Hàm đọc thanh ghi nội thiết bị HAL_I2C_Mem_Read (Memory Read - Repeated START)

```c
HAL_StatusTypeDef HAL_I2C_Mem_Read(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint16_t MemAddress, uint16_t MemAddSize, uint8_t *pData, uint16_t Size, uint32_t Timeout);
```
- `hi2c`: Con trỏ handle ngoại vi (`&hi2c1`).
- `DevAddress`: Địa chỉ Slave 8-bit (`Address << 1`).
- `MemAddress`: Địa chỉ thanh ghi con bắt đầu đọc.
- `MemAddSize`: Độ dài địa chỉ thanh ghi con (`I2C_MEMADD_SIZE_8BIT` hoặc `16BIT`).
- `pData`: Con trỏ trỏ tới vùng đệm lưu trữ dữ liệu đọc về.
- `Size`: Số lượng byte cần đọc liên tục.
- `Timeout`: Thời gian chờ tối đa bằng ms.

*Giá trị trả về (`HAL_StatusTypeDef`):* `HAL_OK`, `HAL_ERROR`, `HAL_BUSY`, `HAL_TIMEOUT`.

**Đặc tính hoạt động (Repeated START - Kỹ thuật kinh điển của I2C):**
Để đọc thanh ghi nội của thiết bị, giao thức I2C bắt buộc phải dùng 2 pha:
1. *Pha 1 (Chỉ định địa chỉ):* Master phát START $\rightarrow$ gửi `DevAddress` (Write) $\rightarrow$ gửi `MemAddress`.
2. *Pha 2 (Đọc dữ liệu):* Master phát ngay **Repeated START (Sr)** mà **không phát STOP** (nhờ đó không giải phóng bus cho thiết bị khác tranh chấp) $\rightarrow$ gửi lại `DevAddress` (Read) $\rightarrow$ đọc liên tiếp `Size` byte dữ liệu $\rightarrow$ phát STOP kết thúc.
Hàm `HAL_I2C_Mem_Read()` thực hiện trọn vẹn và tự động toàn bộ chu trình 2 pha này một cách hoàn hảo.

**Phần cứng kit STM32F407VET6 (F4VE):**
- Module RTC DS3231 nối PB6/PB7, đọc liên tiếp 3 thanh ghi Giây (`0x00`), Phút (`0x01`), Giờ (`0x02`).

**Ví dụ thực tế 14.5: Đọc 3 byte thời gian từ RTC DS3231:**

```c
#define DS3231_ADDR       0x68
#define DS3231_REG_SEC    0x00

uint8_t rtc_raw[3]; // Bộ đệm chứa: [0]=Giây, [1]=Phút, [2]=Giờ dạng BCD
HAL_StatusTypeDef st;

/* Đọc liên tục 3 byte bắt đầu từ thanh ghi 0x00 qua Repeated START */
st = HAL_I2C_Mem_Read(&hi2c1, (DS3231_ADDR << 1), DS3231_REG_SEC,
                      I2C_MEMADD_SIZE_8BIT, rtc_raw, 3, 100);

if (st == HAL_OK) {
    uint8_t sec  = ((rtc_raw[0] >> 4) * 10) + (rtc_raw[0] & 0x0F);
    uint8_t min  = ((rtc_raw[1] >> 4) * 10) + (rtc_raw[1] & 0x0F);
    uint8_t hour = (((rtc_raw[2] & 0x30) >> 4) * 10) + (rtc_raw[2] & 0x0F);
    printf("Thoi gian: %02d:%02d:%02d\r\n", hour, min, sec);
}
```

**Giải thích hoạt động:**
Nhờ con trỏ địa chỉ tự tăng (Auto-increment Pointer) tích hợp bên trong chip DS3231, ta chỉ cần chỉ định địa chỉ thanh ghi bắt đầu `0x00` và yêu cầu đọc `Size = 3` byte. Chip DS3231 tự động tuần tự trả về nội dung của thanh ghi `0x00` (Giây), `0x01` (Phút), và `0x02` (Giờ). Ta dùng công thức giải mã BCD sang thập phân và xuất thời gian thực lên Serial Terminal:
```text
Thoi gian: 18:45:00
```

**Bản chất Bare-metal bên dưới:**
Tương đương chính xác với quy trình bare-metal ở mục 14.5.5: ghi `MemAddress` vào `DR` $\rightarrow$ chờ `TXE` $\rightarrow$ kích hoạt Repeated START bằng cách đặt lại bit `START` trong `CR1` $\rightarrow$ nạp `ADDR+R` $\rightarrow$ đọc dữ liệu qua `DR` $\rightarrow$ phát STOP.

---

#### 14.6.2.6 Lập trình I2C chế độ Ngắt HAL_I2C_Master_Transmit_IT, HAL_I2C_Mem_Read_IT và Hệ thống Callback

```c
HAL_StatusTypeDef HAL_I2C_Master_Transmit_IT(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint8_t *pData, uint16_t Size);
HAL_StatusTypeDef HAL_I2C_Master_Receive_IT(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint8_t *pData, uint16_t Size);
HAL_StatusTypeDef HAL_I2C_Mem_Read_IT(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint16_t MemAddress, uint16_t MemAddSize, uint8_t *pData, uint16_t Size);
void HAL_I2C_MasterTxCpltCallback(I2C_HandleTypeDef *hi2c);
void HAL_I2C_MasterRxCpltCallback(I2C_HandleTypeDef *hi2c);
void HAL_I2C_MemRxCpltCallback(I2C_HandleTypeDef *hi2c);
```

**Đặc tính hoạt động (Interrupt - Non-blocking Mode):**
Chế độ Ngắt là phương thức truyền thông không chặn (**Non-blocking**). Khi ta gọi `HAL_I2C_Mem_Read_IT()` hoặc `HAL_I2C_Master_Transmit_IT()`, hàm chỉ lưu trữ địa chỉ bộ đệm, cấu hình máy trạng thái, kích hoạt ngắt sự kiện ngoại vi rồi trả quyền điều khiển ngay lập tức cho CPU (`HAL_OK`). CPU hoàn toàn tự do xử lý các tác vụ khác trong `main()`. Quá trình giao tiếp trên bus I2C được phần cứng ngoại vi và trình phục vụ ngắt `I2C1_EV_IRQHandler` âm thầm điều phối. Khi toàn bộ gói tin được truyền nhận xong, HAL sẽ tự động gọi hàm Callback tương ứng để thông báo.

**Cấu hình NVIC bắt buộc:** Phải bật cả **I2C1 event interrupt** và **I2C1 error interrupt** trong NVIC Settings của CubeMX.

**Nguyên tắc chính của hàm ngắt (ISR) trong I2C:**
1. Tuyệt đối không gọi các hàm chặn có độ trễ lớn như `HAL_Delay()` hay `printf()` bên trong các hàm Callback.
2. Không khởi động một giao dịch I2C mới dạng chặn (`HAL_I2C_Mem_Read` blocking) ngay bên trong Callback của chính nó.
3. Dùng cờ báo hiệu biến toàn cục có từ khóa `volatile` (ví dụ: `volatile uint8_t i2c_ready = 0;`) để kích hoạt xử lý trong vòng lặp chính của `main()`.
4. Bộ đệm dữ liệu `pData` bắt buộc phải là biến toàn cục hoặc biến `static`. Tuyệt đối không dùng biến cục bộ trên stack của hàm gọi vì biến stack sẽ bị giải phóng ngay sau khi hàm gọi thoát ra, dẫn đến việc ngắt ghi đè dữ liệu vào vùng nhớ rác.

**Ví dụ thực tế 14.6: Đọc thời gian thực DS3231 không chặn bằng HAL_I2C_Mem_Read_IT và Callback:**

```c
volatile uint8_t rtc_update_flag = 0;
uint8_t rtc_it_buf[3];

/* Định nghĩa đè hàm Callback hoàn tất đọc bộ nhớ của HAL */
void HAL_I2C_MemRxCpltCallback(I2C_HandleTypeDef *hi2c) {
    if (hi2c->Instance == I2C1) {
        rtc_update_flag = 1; // Bật cờ thông báo cho main()
    }
}

/* Trong hàm main() */
uint32_t last_read = 0;

while (1) {
    /* Cứ mỗi 1 giây (1000 ms), kích hoạt đọc RTC một lần qua ngắt */
    if ((HAL_GetTick() - last_read) >= 1000) {
        last_read = HAL_GetTick();
        /* Kích hoạt đọc không chặn, hàm trả về ngay lập tức */
        HAL_I2C_Mem_Read_IT(&hi2c1, (0x68 << 1), 0x00, I2C_MEMADD_SIZE_8BIT, rtc_it_buf, 3);
    }

    /* Khi ngắt I2C thu nhận xong 3 byte, xử lý hiển thị */
    if (rtc_update_flag) {
        rtc_update_flag = 0;
        uint8_t sec  = ((rtc_it_buf[0] >> 4) * 10) + (rtc_it_buf[0] & 0x0F);
        uint8_t min  = ((rtc_it_buf[1] >> 4) * 10) + (rtc_it_buf[1] & 0x0F);
        uint8_t hour = (((rtc_it_buf[2] & 0x30) >> 4) * 10) + (rtc_it_buf[2] & 0x0F);
        printf("RTC (Ngat): %02d:%02d:%02d\r\n", hour, min, sec);
    }

    /* CPU hoàn toàn rảnh rỗi để làm các công việc khác */
    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); // Nhấp nháy LED D1
    HAL_Delay(50);
}
```

**Giải thích hoạt động:**
Mỗi chu kỳ 1 giây, hàm `HAL_I2C_Mem_Read_IT()` được gọi và trả về ngay trong chưa đầy $2\text{ µs}$. CPU tiếp tục điều khiển chớp tắt LED D1 trên chân PA6 mượt mà không hề bị đứng hình. Khi 3 byte thời gian được phần cứng I2C thu nhận xong, ngắt phát sinh và `HAL_I2C_MemRxCpltCallback()` bật cờ `rtc_update_flag = 1`. Vòng lặp `main()` phát hiện cờ và in thời gian thực ra màn hình.

---

#### 14.6.2.7 Xử lý lỗi phần cứng và Tự động phục hồi bằng HAL_I2C_ErrorCallback

```c
void HAL_I2C_ErrorCallback(I2C_HandleTypeDef *hi2c);
```

**Các mã lỗi phần cứng cốt lõi trong `hi2c->ErrorCode`:**
- `HAL_I2C_ERROR_AF` (`0x00000004U` - Acknowledge Failure): Lỗi Slave không phản hồi ACK (NACK). Đây là lỗi phổ biến nhất, xảy ra khi thiết bị Slave bị rút nguồn, tuột dây bus, sai địa chỉ, hoặc chip đang bận xử lý chu kỳ ghi nội bộ.
- `HAL_I2C_ERROR_BERR` (`0x00000001U` - Bus Error): Lỗi bus do phát hiện sườn START hoặc STOP sai vị trí khi đang truyền byte dữ liệu. Nguyên nhân chủ yếu do nhiễu điện từ cảm ứng vào đường SDA/SCL.
- `HAL_I2C_ERROR_ARLO` (`0x00000002U` - Arbitration Lost): Mất quyền ưu tiên trên bus đa Master khi hai bên cùng phát đồng thời.
- `HAL_I2C_ERROR_OVR` (`0x00000008U` - Overrun/Underrun): Lỗi tràn hoặc hụt bộ đệm dữ liệu.
- `HAL_I2C_ERROR_TIMEOUT` (`0x00000020U` - Timeout Error): Hết hạn chờ phần cứng.

**Quy trình phục hồi:**
Khi cờ lỗi bật lên, nếu không có cơ chế phục hồi, khối I2C sẽ bị khóa ở trạng thái `HAL_I2C_STATE_ERROR` hoặc `HAL_I2C_STATE_BUSY`, khiến toàn bộ các lệnh truyền nhận kế tiếp đều thất bại. Trong hàm `HAL_I2C_ErrorCallback()`, ta kiểm tra mã lỗi, xóa lỗi phần cứng và đưa máy trạng thái I2C trở lại trạng thái sẵn sàng (`HAL_I2C_STATE_READY`).

**Ví dụ thực tế 14.7: Xử lý lỗi NACK và tái khởi động bus tự động:**

```c
void HAL_I2C_ErrorCallback(I2C_HandleTypeDef *hi2c) {
    if (hi2c->Instance == I2C1) {
        uint32_t err = HAL_I2C_GetError(hi2c);

        if (err & HAL_I2C_ERROR_AF) {
            printf("[I2C LOI] Phat hien NACK (Slave khong phan hoi ACK)!\r\n");
            /* Xoa co loi AF tren thanh ghi SR1 */
            __HAL_I2C_CLEAR_FLAG(hi2c, I2C_FLAG_AF);
        } else if (err & HAL_I2C_ERROR_BERR) {
            printf("[I2C LOI] Phat hien Bus Error do nhieu tin hieu!\r\n");
            __HAL_I2C_CLEAR_FLAG(hi2c, I2C_FLAG_BERR);
        }

        /* Buoc quan trong: Reset may trang thai HAL I2C ve READY de cho phep giao tiep tiep */
        hi2c->State = HAL_I2C_STATE_READY;
    }
}
```

**Giải thích hoạt động:**
Nếu bất ngờ rút dây SDA của module RTC DS3231 trong khi hệ thống đang chạy ngắt, lỗi NACK (`HAL_I2C_ERROR_AF`) lập tức kích hoạt hàm `HAL_I2C_ErrorCallback()`. Hàm xuất cảnh báo ra UART, xóa cờ lỗi và chuyển trạng thái của `hi2c1` về `READY`. Khi cắm lại dây SDA, các phiên giao tiếp ngắt kế tiếp tự động phục hồi bình thường mà không cần nhấn nút Reset vi điều khiển.

---

#### 14.6.2.8 Truyền và nhận dữ liệu I2C hiệu năng cao bằng DMA

```c
HAL_StatusTypeDef HAL_I2C_Master_Transmit_DMA(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint8_t *pData, uint16_t Size);
HAL_StatusTypeDef HAL_I2C_Master_Receive_DMA(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint8_t *pData, uint16_t Size);
HAL_StatusTypeDef HAL_I2C_Mem_Read_DMA(I2C_HandleTypeDef *hi2c, uint16_t DevAddress, uint16_t MemAddress, uint16_t MemAddSize, uint8_t *pData, uint16_t Size);
```

**Cấu hình phần cứng DMA trên STM32F407 (tra cứu Bảng ma trận DMA ở Chương 10):**
- Ngoại vi `I2C1_TX`: **DMA1 Stream 6, Channel 1**. Hướng truyền: Memory-to-Peripheral, Data Width: Byte, Increment: Memory Enable.
- Ngoại vi `I2C1_RX`: **DMA1 Stream 0** (hoặc **Stream 5**), **Channel 1**. Hướng truyền: Peripheral-to-Memory, Data Width: Byte, Increment: Memory Enable.

**Đặc tính hoạt động:**
Bộ điều khiển DMA tự động vận chuyển dữ liệu giữa bộ đệm trong bộ nhớ RAM và thanh ghi dữ liệu `I2C_DR` mà CPU không cần tham gia xử lý từng byte. Điều này cực kỳ hữu ích khi truyền nhận khối lượng dữ liệu lớn như đọc liên tục mảng 64 byte từ EEPROM AT24C hoặc gửi chuỗi hàng trăm byte ảnh bitmap lên màn hình đồ họa OLED SSD1306.

**Thứ tự khởi tạo bắt buộc:** Trong hàm `main()`, `MX_DMA_Init()` bắt buộc phải đứng trước `MX_I2C1_Init()`.

**Callback hoàn tất:** Các hàm DMA tự động kích hoạt chung các hàm Callback của ngắt: `HAL_I2C_MemRxCpltCallback()` và `HAL_I2C_MasterTxCpltCallback()`.

**Ví dụ thực tế 14.8: Đọc khối 64 byte từ EEPROM AT24C32 qua DMA:**

```c
#define EEPROM_ADDR       0x57
#define EEPROM_START_REG  0x0000

uint8_t eeprom_buf[64];
volatile uint8_t dma_read_done = 0;

void HAL_I2C_MemRxCpltCallback(I2C_HandleTypeDef *hi2c) {
    if (hi2c->Instance == I2C1) {
        dma_read_done = 1;
    }
}

/* Trong hàm main() */
/* Kich hoat doc 64 byte qua DMA voi dia chi thanh ghi 16-bit */
HAL_I2C_Mem_Read_DMA(&hi2c1, (EEPROM_ADDR << 1), EEPROM_START_REG,
                     I2C_MEMADD_SIZE_16BIT, eeprom_buf, sizeof(eeprom_buf));

while (!dma_read_done) {
    /* CPU rảnh rỗi thực hiện tác vụ nền trong khi DMA nạp dữ liệu */
}
printf("Doc thanh cong 64 byte tu EEPROM qua DMA!\r\n");
```

**Giải thích hoạt động:**
Lệnh đọc 64 byte được kích hoạt bằng `HAL_I2C_Mem_Read_DMA()`. Sau khi phát xong địa chỉ thanh ghi 16-bit `0x0000`, DMA1 Stream 0 âm thầm nhận đủ 64 byte nạp thẳng vào mảng `eeprom_buf`. Khi hoàn tất, ngắt DMA Transfer Complete kích hoạt hàm `HAL_I2C_MemRxCpltCallback()`. CPU có thể thực thi hàng triệu lệnh xử lý khác trong suốt thời gian truyền nhận diễn ra.

---

#### 14.6.2.9 Tổng hợp so sánh ba chế độ lập trình I2C trên STM32 HAL

| Tiêu chí kỹ thuật | Chế độ Polling (Thăm dò) | Chế độ Ngắt (Interrupt) | Chế độ DMA |
| :--- | :--- | :--- | :--- |
| **Mức chiếm dụng CPU** | $100\%$ trong suốt phiên truyền nhận (Blocking) | Rất thấp, chỉ chiếm vài chu kỳ CPU khi vào ISR | Gần như $0\%$, DMA tự chép dữ liệu ngầm |
| **Độ phức tạp mã nguồn** | Cực kỳ đơn giản, trực quan, tuần tự | Trung bình, cần hàm Callback và biến cờ `volatile` | Trung bình-Cao, cần liên kết Handle DMA |
| **Thời gian phản hồi** | Ngay lập tức trong luồng chính | Tức thì khi cờ sự kiện kích hoạt | Tức thì sau khi đủ số lượng khối byte |
| **Khả năng đa nhiệm** | Kém, làm đứng các tác vụ khác trong `main()` | Rất tốt, phù hợp hệ thống tương tác nhiều tác vụ | Xuất sắc, tối ưu tuyệt đối cho mảng dữ liệu lớn |
| **Nguy cơ kẹt bus** | Dễ gây treo máy nếu Slave không nhả SDA | Được bảo vệ tốt hơn nhờ ngắt Error | An toàn cao, tách biệt luồng xử lý phần cứng |
| **Tình huống áp dụng tối ưu** | Đọc/Ghi 1–2 byte cảm biến chu kỳ chậm, cấu hình ban đầu | Đọc định kỳ RTC, cảm biến nhiệt độ gia tốc | Đọc/Ghi khối EEPROM lớn, quét màn hình OLED |

---

### 14.6.3 Phân tích Cấu trúc Handle và Cấu hình Cốt lõi (I2C_HandleTypeDef & I2C_InitTypeDef)

Thư viện HAL trừu tượng hóa toàn bộ phần cứng phức tạp của bộ điều khiển I2C thông qua đối tượng quản lý trung tâm `I2C_HandleTypeDef`.

#### 1. Cấu trúc ngữ cảnh hoạt động `I2C_HandleTypeDef`
```c
typedef struct {
    I2C_TypeDef                *Instance;      /*!< Địa chỉ cơ sở ngoại vi (I2C1, I2C2, I2C3)           */
    I2C_InitTypeDef            Init;          /*!< Tham số cấu hình giao tiếp cơ bản                    */
    uint8_t                    *pBuffPtr;      /*!< Con trỏ trỏ tới bộ đệm dữ liệu truyền/nhận          */
    uint16_t                   XferSize;      /*!< Tổng kích thước gói dữ liệu cần truyền/nhận (bytes)  */
    __IO uint16_t              XferCount;     /*!< Số byte dữ liệu còn lại cần xử lý                    */
    __IO uint32_t              XferOptions;   /*!< Tùy chọn truyền thông (I2C_FIRST_FRAME, _LAST_FRAME)  */
    __IO uint32_t              PreviousState; /*!< Trạng thái phiên giao dịch trước đó                  */
    DMA_HandleTypeDef          *hdmatx;        /*!< Handle kênh DMA phát (nếu có)                        */
    DMA_HandleTypeDef          *hdmarx;        /*!< Handle kênh DMA nhận (nếu có)                        */
    HAL_LockTypeDef            Lock;           /*!< Khóa phần mềm bảo vệ chống truy cập đồng thời        */
    __IO HAL_I2C_StateTypeDef  State;          /*!< Máy trạng thái hoạt động hiện thời của I2C          */
    __IO HAL_I2C_ModeTypeDef   Mode;           /*!< Chế độ: HAL_I2C_MODE_MASTER hoặc HAL_I2C_MODE_SLAVE */
    __IO uint32_t              ErrorCode;      /*!< Mã lỗi phần cứng phát sinh (BERR, ARLO, AF, OVR,...) */
} I2C_HandleTypeDef;
```

#### 2. Cấu trúc tham số khởi tạo `I2C_InitTypeDef`
```c
typedef struct {
    uint32_t ClockSpeed;       /*!< Tần số SCL (Hz): 100000 (Standard) hoặc 400000 (Fast mode)          */
    uint32_t DutyCycle;        /*!< Tỷ lệ chu kỳ nhiệm vụ ở Fast mode: I2C_DUTYCYCLE_2 hoặc _16_9       */
    uint32_t OwnAddress1;      /*!< Địa chỉ riêng của thiết bị (dùng khi chip đóng vai trò Slave)       */
    uint32_t AddressingMode;   /*!< Chế độ địa chỉ: I2C_ADDRESSINGMODE_7BIT hoặc _10BIT                */
    uint32_t DualAddressMode;  /*!< Kích hoạt 2 địa chỉ Slave: I2C_DUALADDRESS_DISABLE hoặc _ENABLE     */
    uint32_t OwnAddress2;      /*!< Địa chỉ phụ thứ hai của Slave                                       */
    uint32_t GeneralCallMode;  /*!< Cho phép đáp ứng lệnh gọi chung: I2C_GENERALCALL_DISABLE hoặc _ENABLE*/
    uint32_t NoStretchMode;    /*!< Cấm Clock Stretching: I2C_NOSTRETCH_DISABLE hoặc _ENABLE            */
} I2C_InitTypeDef;
```

---

### 14.6.4 Bảng tra cứu tổng hợp các hàm HAL I2C thông dụng (Master API Table)

Bảng 14.1 hệ thống hóa danh mục 14 hàm API cốt lõi của module HAL I2C được sử dụng xuyên suốt trong giáo trình ở cả 3 chế độ: Polling (chặn), Interrupt (ngắt), và DMA.

###### Bảng 14.1: Bảng tra cứu tổng hợp các hàm API HAL I2C trên STM32F4
| Hàm API HAL | Việc làm / Chức năng | Tham số chính | Kiểu trả về | Tương đương Bare-metal | Lưu ý / Lỗi phần cứng cần tránh |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `HAL_I2C_Init()` | Khởi tạo phần cứng I2C theo thông số trong Handle | `I2C_HandleTypeDef *hi2c` | `HAL_StatusTypeDef` | Cấu hình `CR1`, `CR2`, `CCR`, `TRISE`, `PE = 1` | Phải cấu hình GPIO PB6/PB7 Open-Drain AF4 trong `HAL_I2C_MspInit()` trước. |
| `HAL_I2C_DeInit()` | Đưa ngoại vi I2C về trạng thái Reset ban đầu | `I2C_HandleTypeDef *hi2c` | `HAL_StatusTypeDef` | Đặt bit `SWRST`, tắt clock ngoại vi trong `RCC` | Giải phóng bus và đưa các chân GPIO về trạng thái thả nổi. |
| `HAL_I2C_IsDeviceReady()` | Thăm dò kiểm tra xem Slave có phản hồi ACK hay không | `hi2c, DevAddress, Trials, Timeout` | `HAL_StatusTypeDef` | Phát START + Addr, kiểm tra cờ `ADDR` hoặc `AF` | Cực kỳ tiện dụng để quét địa chỉ bus hoặc chờ EEPROM ghi xong chu kỳ nội bộ. |
| `HAL_I2C_Master_Transmit()` | Master truyền khối dữ liệu chặn (Polling / Blocking) | `hi2c, DevAddress, *pData, Size, Timeout` | `HAL_StatusTypeDef` | START $\rightarrow$ Gửi Addr $\rightarrow$ Vòng lặp gửi dữ liệu $\rightarrow$ STOP | `DevAddress` bắt buộc phải là địa chỉ 7-bit dịch trái 1 bit (`Addr << 1`). |
| `HAL_I2C_Master_Receive()` | Master nhận khối dữ liệu chặn (Polling / Blocking) | `hi2c, DevAddress, *pData, Size, Timeout` | `HAL_StatusTypeDef` | START $\rightarrow$ Addr+R $\rightarrow$ Đọc dữ liệu + ACK/NACK $\rightarrow$ STOP | Khóa CPU cho đến khi nhận đủ `Size` byte hoặc hết Timeout. |
| `HAL_I2C_Mem_Write()` | Ghi dữ liệu vào thanh ghi nội của thiết bị (Blocking) | `hi2c, DevAddress, MemAddress, MemAddSize, *pData, Size, Timeout` | `HAL_StatusTypeDef` | START $\rightarrow$ Addr+W $\rightarrow$ Gửi MemAddr $\rightarrow$ Gửi Data $\rightarrow$ STOP | `MemAddSize` chọn `I2C_MEMADD_SIZE_8BIT` hoặc `16BIT` (cho EEPROM lớn). |
| `HAL_I2C_Mem_Read()` | Đọc thanh ghi nội dùng Repeated START (Blocking) | `hi2c, DevAddress, MemAddress, MemAddSize, *pData, Size, Timeout` | `HAL_StatusTypeDef` | Ghi MemAddr $\rightarrow$ Repeated START $\rightarrow$ Đọc Data $\rightarrow$ STOP | Hàm tự động phát Repeated START mà không nhả bus, tối ưu tuyệt đối cho cảm biến/RTC. |
| `HAL_I2C_Master_Transmit_IT()` | Master truyền dữ liệu bất đồng bộ qua cơ chế Ngắt | `hi2c, DevAddress, *pData, Size` | `HAL_StatusTypeDef` | Bật ngắt `ITEVTEN`, `ITBUFEN`, phát START | Bộ đệm `pData` phải là biến toàn cục hoặc static; không dùng biến stack cục bộ. |
| `HAL_I2C_Master_Receive_IT()` | Master nhận dữ liệu bất đồng bộ qua cơ chế Ngắt | `hi2c, DevAddress, *pData, Size` | `HAL_StatusTypeDef` | Bật ngắt nhận và tự động xử lý cờ `RXNE` | Gọi hàm callback `HAL_I2C_MasterRxCpltCallback()` khi hoàn tất nhận đủ byte. |
| `HAL_I2C_Mem_Read_IT()` | Đọc thanh ghi nội bất đồng bộ qua Ngắt | `hi2c, DevAddress, MemAddress, MemAddSize, *pData, Size` | `HAL_StatusTypeDef` | Máy trạng thái ngắt xử lý gửi MemAddress rồi đọc | Gọi `HAL_I2C_MemRxCpltCallback()` khi hoàn tất. |
| `HAL_I2C_Master_Transmit_DMA()`| Master truyền dữ liệu tốc độ cao tự động bằng DMA | `hi2c, DevAddress, *pData, Size` | `HAL_StatusTypeDef` | Bật bit `DMAEN`, cấu hình kênh DMA Stream | Hoàn toàn giải phóng CPU trong suốt quá trình truyền dữ liệu dài. |
| `HAL_I2C_Master_Receive_DMA()` | Master nhận dữ liệu tự động vào bộ nhớ RAM bằng DMA | `hi2c, DevAddress, *pData, Size` | `HAL_StatusTypeDef` | Cấu hình kênh DMA nhận và kích hoạt bus | Cần xóa cờ ngắt DMA hợp lý khi kết thúc phiên nhận. |
| `HAL_I2C_EV_IRQHandler()` | Trình xử lý ngắt sự kiện chung của khối I2C | `I2C_HandleTypeDef *hi2c` | `void` | Phân giải các cờ `SB`, `ADDR`, `BTF`, `RXNE`, `TXE` | Bắt buộc phải đặt trong hàm vector ngắt `I2C1_EV_IRQHandler()`. |
| `HAL_I2C_ER_IRQHandler()` | Trình xử lý ngắt lỗi phần cứng chung của khối I2C | `I2C_HandleTypeDef *hi2c` | `void` | Xử lý cờ `BERR`, `ARLO`, `AF`, `OVR`, `TIMEOUT` | Bắt buộc phải đặt trong hàm vector ngắt `I2C1_ER_IRQHandler()`. |

---

### 14.6.5 Hệ thống Macro thông dụng thao tác I2C

Bảng 14.2 liệt kê các macro được cung cấp sẵn bởi thư viện HAL, giúp can thiệp nhanh vào thanh ghi I2C mà không phải chịu chi phí gọi hàm.

###### Bảng 14.2: Hệ thống Macro thông dụng thao tác I2C trên STM32F4
| Nhóm chức năng | Tên Macro | Cú pháp sử dụng | Tác động thanh ghi | Mục đích & Trường hợp áp dụng |
| :--- | :--- | :--- | :--- | :--- |
| **Cấp xung Clock RCC**| Bật clock cho I2C1 | `__HAL_RCC_I2C1_CLK_ENABLE()` | `RCC->APB1ENR \|= RCC_APB1ENR_I2C1EN` | Cấp xung APB1 cho I2C1 trước khi khởi tạo phần cứng. |
| | Reset ngoại vi I2C1 | `__HAL_RCC_I2C1_FORCE_RESET()` / `RELEASE_RESET()` | Ghi bit `I2C1RST` trong `RCC->APB1RSTR` | Reset cứng toàn bộ thanh ghi I2C1 về mặc định. |
| **Bật/Tắt Module** | Kích hoạt ngoại vi I2C | `__HAL_I2C_ENABLE(__HANDLE__)` | `I2Cx->CR1 \|= I2C_CR1_PE` | Đánh thức module I2C sẵn sàng hoạt động. |
| | Vô hiệu hóa ngoại vi I2C | `__HAL_I2C_DISABLE(__HANDLE__)` | `I2Cx->CR1 &= ~I2C_CR1_PE` | Tắt I2C để tiết kiệm điện hoặc khi chuẩn bị khôi phục bus. |
| | Đặt lại trạng thái Handle | `__HAL_I2C_RESET_HANDLE_STATE(__HANDLE__)` | `(__HANDLE__)->State = HAL_I2C_STATE_RESET` | Dùng khi cần tái khởi tạo struct handle sau sự cố kẹt bus. |
| **Quản lý Cờ Trạng thái** | Kiểm tra cờ trạng thái | `__HAL_I2C_GET_FLAG(__HANDLE__, __FLAG__)` | Đọc `SR1` hoặc `SR2` | Kiểm tra cờ: `I2C_FLAG_BUSY`, `I2C_FLAG_RXNE`, `I2C_FLAG_AF`. |
| | Xóa cờ lỗi phần cứng | `__HAL_I2C_CLEAR_FLAG(__HANDLE__, __FLAG__)` | Ghi 0 vào bit tương ứng trong `SR1` | Xóa cờ lỗi `I2C_FLAG_AF`, `I2C_FLAG_BERR`, `I2C_FLAG_ARLO`. |
| | Xóa cờ sự kiện ADDR | `__HAL_I2C_CLEAR_ADDRFLAG(__HANDLE__)` | Đọc `SR1` rồi đọc `SR2` | Chuỗi thao tác phần cứng bắt buộc để giải phóng cờ `ADDR`. |
| **Quản lý Nguồn Ngắt** | Bật nguồn ngắt ngoại vi | `__HAL_I2C_ENABLE_IT(__HANDLE__, __INTERRUPT__)` | Đặt bit trong `I2C_CR2` | Bật các ngắt: `I2C_IT_EVT`, `I2C_IT_BUF`, `I2C_IT_ERR`. |
| | Tắt nguồn ngắt ngoại vi | `__HAL_I2C_DISABLE_IT(__HANDLE__, __INTERRUPT__)`| Xóa bit tương ứng trong `I2C_CR2` | Vô hiệu hóa ngắt tạm thời trong các đoạn mã tới hạn. |

---

### 14.6.6 Các lỗi thường gặp khi lập trình I2C với HAL

Khi lập trình I2C với thư viện STM32 HAL, các sự cố thường gặp nhất gồm:
1. **Quên dịch trái 1 bit địa chỉ thiết bị:** Truyền trực tiếp địa chỉ 7-bit (`0x68`) thay vì dạng 8-bit (`0x68 << 1 = 0xD0`), khiến hàm luôn trả về `HAL_ERROR` (NACK).
2. **Cấu hình sai chế độ chân GPIO:** Chọn `GPIO_MODE_OUTPUT_PP` (Push-Pull) thay vì `GPIO_MODE_AF_OD` (Open-Drain), hoặc quên gắn điện trở kéo lên $R_P$, làm bus không thể kéo lên mức cao hoặc gây chập nguồn khi Slave kéo thấp.
3. **Kẹt bus I2C (SDA bị ghì mức thấp):** Slave bị ngắt điện giữa chừng khi đang kéo chân SDA xuống mức 0. Phần cứng STM32 Master không thể phát START, khiến cờ `BUSY` bật liên tục và toàn bộ các hàm HAL trả về `HAL_BUSY`.
4. **Không phục hồi trạng thái sau lỗi NACK trong ngắt:** Khi Slave phát NACK trong chế độ ngắt, nếu không xóa cờ lỗi và chuyển trạng thái handle về `HAL_I2C_STATE_READY` trong `HAL_I2C_ErrorCallback()`, module I2C sẽ bị khóa vĩnh viễn.

Bảng tra cứu chi tiết 8 lỗi kinh điển và giải pháp khắc phục triệt để được trình bày tại **Mục 14.8.2 (Bảng 14.3)** và Sổ tay tra cứu lỗi phần cứng ở **Phụ lục C (mục C.14)**.

---

## 14.7 Ví dụ Ứng dụng: Giao tiếp Đọc Thời gian Thực từ RTC DS3231

IC thời gian thực DS3231 có địa chỉ I2C 7-bit cố định là **`0x68`** (địa chỉ 8-bit tương ứng là `0xD0` cho lệnh Ghi và `0xD1` cho lệnh Đọc). Toàn bộ dữ liệu Giây, Phút, Giờ, Ngày, Tháng, Năm được lưu trữ trong các thanh ghi nội bắt đầu từ địa chỉ `0x00` dưới dạng **mã BCD (Binary-Coded Decimal)**:

| Địa chỉ thanh ghi | Nội dung lưu trữ | Định dạng bit | Dải giá trị thực |
| :---: | :--- | :--- | :---: |
| `0x00` | Giây (Seconds) | 10-Giây (Bits 6:4), Giây đơn vị (Bits 3:0) | 00 – 59 |
| `0x01` | Phút (Minutes) | 10-Phút (Bits 6:4), Phút đơn vị (Bits 3:0) | 00 – 59 |
| `0x02` | Giờ (Hours) | Bit 6: Chế độ 12h/24h; Bits 5:0: Giờ BCD | 00 – 23 (ở chế độ 24h) |

```c
#define DS3231_I2C_ADDR   0x68

/* Hàm chuyển đổi giữa BCD và số thập phân chuẩn */
static uint8_t BCD_To_Dec(uint8_t val) {
    return (uint8_t)(((val >> 4) * 10) + (val & 0x0F));
}

static uint8_t Dec_To_BCD(uint8_t val) {
    return (uint8_t)(((val / 10) << 4) | (val % 10));
}

typedef struct {
    uint8_t seconds;
    uint8_t minutes;
    uint8_t hours;
} RTC_Time_t;

/* Triển khai Đọc Giờ bằng Thư viện HAL */
HAL_StatusTypeDef DS3231_GetTime_HAL(RTC_Time_t *time) {
    uint8_t raw_data[3];
    // Đọc liên tiếp 3 byte bắt đầu từ thanh ghi 0x00
    HAL_StatusTypeDef status = HAL_I2C_Mem_Read(&hi2c1, (DS3231_I2C_ADDR << 1), 0x00,
                                                I2C_MEMADD_SIZE_8BIT, raw_data, 3, 100);
    if (status != HAL_OK) return status;

    time->seconds = BCD_To_Dec(raw_data[0] & 0x7FU);
    time->minutes = BCD_To_Dec(raw_data[1] & 0x7FU);
    time->hours   = BCD_To_Dec(raw_data[2] & 0x3FU); // Định dạng 24 giờ
    return HAL_OK;
}

/* Triển khai Cài đặt Giờ bằng Thư viện HAL */
HAL_StatusTypeDef DS3231_SetTime_HAL(uint8_t hours, uint8_t minutes, uint8_t seconds) {
    uint8_t set_data[3];
    set_data[0] = Dec_To_BCD(seconds);
    set_data[1] = Dec_To_BCD(minutes);
    set_data[2] = Dec_To_BCD(hours); // Chế độ 24 giờ

    return HAL_I2C_Mem_Write(&hi2c1, (DS3231_I2C_ADDR << 1), 0x00,
                             I2C_MEMADD_SIZE_8BIT, set_data, 3, 100);
}
```

---

## 14.8 Xử lý Lỗi và Gỡ rối (Troubleshooting)

### 14.8.1 Thuật toán Khôi phục Bus khi SDA bị Kéo thấp (Bus Recovery 9-Clock Pulse)

Một hiện tượng cực kỳ phổ biến trong giao tiếp I2C: Khi vi điều khiển Master bị Reset đột ngột (do nút bấm Reset, nạp code mới hoặc sụt áp) ngay đúng khoảnh khắc Slave đang truyền một bit 0 (kéo SDA xuống mass). Khi Master khởi động lại, Slave vẫn đang chờ xung clock SCL kế tiếp để hoàn thành bit đó nên nó **tiếp tục ghìm chặt chân SDA ở mức Thấp**. Hậu quả là đường SDA bị khóa cứng (Bus Lock-up), Master không thể phát được điều kiện START vì không thể kéo SDA từ cao xuống thấp!

**Quy trình khôi phục bus bằng phần mềm chuẩn NXP:**
1. Vô hiệu hóa ngoại vi I2C (`__HAL_I2C_DISABLE(&hi2c1)`).
2. Tạm thời chuyển hai chân PB6 (SCL) và PB7 (SDA) sang chế độ **GPIO Output Open-Drain**.
3. Kiểm tra chân SDA: Nếu SDA đang ở mức Thấp, Master tiến hành tạo **tối đa 9 xung nhịp thủ công trên chân SCL** (xuất mức 0 rồi xuất mức 1 tạo chu kỳ xung nhịp). Khi nhận được các xung nhịp này, Slave sẽ dịch hết các bit dữ liệu còn đọng và nhả đường SDA trở lại mức Cao.
4. Ngay khi SDA đã lên mức Cao, Master tạo thủ công một điều kiện **STOP** (kéo SDA thấp, đưa SCL lên cao, rồi đưa SDA lên cao).
5. Cấu hình lại chân PB6/PB7 về chế độ Alternate Function AF4 và khởi tạo lại ngoại vi I2C.

```c
void I2C1_Bus_Recovery(void) {
    GPIO_InitTypeDef GPIO_InitStruct = {0};

    // 1. Tắt ngoại vi I2C1
    __HAL_RCC_I2C1_CLK_ENABLE();
    I2C1->CR1 &= ~I2C_CR1_PE;

    // 2. Chuyển PB6 (SCL) và PB7 (SDA) sang GPIO Output Open-drain
    __HAL_RCC_GPIOB_CLK_ENABLE();
    GPIO_InitStruct.Pin = GPIO_PIN_6 | GPIO_PIN_7;
    GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_OD;
    GPIO_InitStruct.Pull = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_HIGH;
    HAL_GPIO_Init(GPIOB, &GPIO_InitStruct);

    // Đưa cả 2 chân lên mức cao (nhả bus)
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_6, GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_7, GPIO_PIN_SET);
    for (volatile int i = 0; i < 500; i++);

    // 3. Nếu SDA bị kéo thấp, tạo 9 xung nhịp trên SCL để nhả Slave
    for (int i = 0; i < 9; i++) {
        if (HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_7) == GPIO_PIN_SET) {
            break; // Slave đã nhả SDA lên cao!
        }
        HAL_GPIO_WritePin(GPIOB, GPIO_PIN_6, GPIO_PIN_RESET);
        for (volatile int d = 0; d < 500; d++);
        HAL_GPIO_WritePin(GPIOB, GPIO_PIN_6, GPIO_PIN_SET);
        for (volatile int d = 0; d < 500; d++);
    }

    // 4. Phát thủ công điều kiện STOP trên bus
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_7, GPIO_PIN_RESET);
    for (volatile int d = 0; d < 500; d++);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_6, GPIO_PIN_SET);
    for (volatile int d = 0; d < 500; d++);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_7, GPIO_PIN_SET);
    for (volatile int d = 0; d < 500; d++);

    // 5. Cấu hình lại ngoại vi I2C1
    HAL_I2C_DeInit(&hi2c1);
    MX_I2C1_Init();
}
```

---

### 14.8.2 Bảng các lỗi thường gặp khi lập trình I2C với HAL (Troubleshooting Table)

Bảng 14.3 tổng hợp 8 lỗi kinh điển nhất mà kỹ sư lập trình STM32 thường gặp phải khi làm việc với giao tiếp I2C, kèm theo nguyên nhân gốc rễ và giải pháp khắc phục dứt điểm.

###### Bảng 14.3: 8 lỗi kinh điển khi lập trình I2C HAL trên STM32F4
| STT | Tên lỗi thường gặp / Hiện tượng | Triệu chứng thực tế | Cơ chế lỗi gốc rễ (Root Cause) | Giải pháp triệt để |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Khóa cứng bus do Slave ghìm SDA ở mức Thấp (Bus Lock-up)** | Chương trình bị treo vĩnh viễn ở hàm `HAL_I2C_...`, đo chân SDA luôn luôn ở mức $0\text{V}$, nạp lại code hoặc nhấn Reset chip vẫn không hết. | Vi điều khiển bị reset giữa chừng một giao dịch đọc khi Slave đang kéo SDA xuống mức 0. Slave vẫn đang chờ xung nhịp để phát nốt dữ liệu nên nó tiếp tục giữ chặt đường SDA. Master khởi động lại không thể phát được điều kiện START vì SDA đã ở mức thấp sẵn. | Áp dụng quy trình khôi phục bus (mục 14.8.1): Chuyển chân sang GPIO, phát tối đa 9 xung trên chân SCL để Slave đẩy hết dữ liệu và nhả SDA, sau đó phát lệnh STOP và tái khởi tạo I2C. |
| **2** | **Cờ `BUSY` bị kẹt ở mức 1 sau khi nạp code hoặc Reset mềm** | Hàm `HAL_I2C_Init()` thành công nhưng mọi lệnh gọi truyền nhận sau đó đều trả về ngay lập tức mã lỗi `HAL_BUSY`. | Lỗi phần cứng đã được ghi nhận trong Errata của STM32F4 (ES0182): Khi khởi tạo I2C trong khi các chân GPIO chưa ổn định ở mức cao, khối logic I2C hiểu nhầm bus đang bận và bật cờ `BUSY` trong `I2C_SR2`. Cờ này không tự xóa được bằng phần mềm đơn thuần. | Thực hiện Reset mềm ngoại vi bằng cặp lệnh `I2C1->CR1 \|= I2C_CR1_SWRST;` rồi `I2C1->CR1 &= ~I2C_CR1_SWRST;` trước khi cấu hình các thanh ghi, hoặc khởi tạo GPIO trước khi cấp clock cho I2C. |
| **3** | **Quên dịch trái 1 bit địa chỉ thiết bị khi dùng hàm HAL** | Quét thiết bị không thấy, hàm `HAL_I2C_Master_Transmit()` luôn trả về `HAL_ERROR` (NACK) dù mạch nối dây hoàn toàn đúng. | Thư viện HAL yêu cầu tham số `DevAddress` là địa chỉ 8-bit hoàn chỉnh (đã bao gồm bit R/W ở vị trí bit 0). Nếu truyền trực tiếp địa chỉ 7-bit (ví dụ `0x68` cho DS3231) mà không dịch trái, HAL sẽ phát ra địa chỉ `0x34` lên bus, dẫn tới không Slave nào nhận diện. | Luôn luôn truyền địa chỉ vào hàm HAL dưới dạng dịch trái 1 bit: `(DEV_ADDR << 1)` (ví dụ `0x68 << 1 = 0xD0`). |
| **4** | **Thiếu điện trở kéo lên Pull-up hoặc dùng Pull-up nội $40\text{ k}\Omega$** | Bus hoàn toàn không hoạt động, đo điện áp SDA/SCL chỉ đạt khoảng $0.8\text{V} - 1.5\text{V}$, dạng sóng trên máy hiện sóng bị méo thành hình cong tù đầu. | Cấu hình cực máng hở Open-Drain bắt buộc phải có điện trở kéo lên ngoài. Điện trở kéo lên nội của STM32 quá lớn ($40\text{ k}\Omega$), kết hợp với điện dung ký sinh $C_ b$ tạo ra hằng số thời gian $\tau$ quá lớn, điện áp không kịp đạt ngưỡng logic 1 trước chu kỳ xung tiếp theo. | Hàn bổ sung cặp điện trở kéo lên ngoài $R_ P = 4.7\text{ k}\Omega$ (cho $100\text{ kHz}$) hoặc $2.2\text{ k}\Omega$ (cho $400\text{ kHz}$) nối từ đường SDA/SCL lên nguồn $V_ {DD} = 3.3\text{V}$. |
| **5** | **Bị NACK từ chối khi ghi dữ liệu liên tiếp vào EEPROM** | Ghi byte đầu tiên thành công, nhưng ghi byte thứ hai ngay sau đó thì hàm trả về lỗi `HAL_ERROR` hoặc dữ liệu ghi bị mất mát. | Chip nhớ EEPROM (như AT24C02/08/16) sau khi nhận đủ dữ liệu sẽ bắt đầu chu kỳ ghi vật lý nội bộ (Internal Write Cycle) kéo dài từ $3\text{ ms}$ đến $5\text{ ms}$. Trong suốt khoảng thời gian này, EEPROM ngắt giao tiếp và tự động trả về NACK với mọi yêu cầu từ Master. | Trước khi thực hiện lệnh ghi kế tiếp, sử dụng vòng lặp thăm dò `while (HAL_I2C_IsDeviceReady(&hi2c1, EEPROM_ADDR, 1, 10) != HAL_OK);` để chờ chip nhớ ghi xong hoàn toàn. |
| **6** | **Treo hệ thống do ngắt chen ngang giữa chu kỳ nhận 1 hoặc 2 byte** | Khi đọc 1 hoặc 2 byte từ cảm biến ở chế độ Bare-metal, thỉnh thoảng hàm bị kẹt vô tận hoặc nhận sai lệch giá trị byte. | Quy trình phần cứng đọc 1 byte hoặc 2 byte trên STM32F4 yêu cầu trình tự thao tác cực kỳ ngặt nghèo về thời gian: phải xóa cờ `ADDR`, tắt bit `ACK` và phát `STOP` chính xác trước khi byte dữ liệu kế tiếp kịp dịch vào thanh ghi đệm. Nếu một ngắt ISR khác chen ngang làm chậm trễ lệnh này, phần cứng sẽ phát nhầm ACK và nhận thừa byte rác. | Vô hiệu hóa ngắt toàn cục (`__disable_irq()`) trong đoạn mã thao tác đọc 1-2 byte Bare-metal, hoặc chuyển sang dùng hàm thư viện `HAL_I2C_Master_Receive()` / `HAL_I2C_Mem_Read()` đã được ST tối ưu sẵn. |
| **7** | **Quên cấu hình chân GPIO sang Open-Drain (OTYPER)** | Module I2C phát xung SCL bình thường nhưng không thể nhận dữ liệu từ Slave, hoặc Slave bị nóng bất thường. | Chân GPIO mặc định sau reset hoặc khi cấu hình sai là chế độ **Push-Pull**. Khi Master xuất mức 1 bằng Push-Pull trong khi Slave đang kéo mức 0 để gửi ACK, hai transistor đối nghịch sẽ tạo ra dòng ngắn mạch cực lớn chạy trực tiếp từ $V_ {DD}$ xuống Mass, làm sụt áp bus và hỏng chân chip. | Luôn luôn đảm bảo bit tương ứng trong thanh ghi `GPIOx->OTYPER` được set lên 1 (Open-Drain) cho cả 2 chân SCL và SDA. |
| **8** | **Lỗi thời gian tăng sườn TRISE khi chạy ở tốc độ cao Fast Mode ($400\text{ kHz}$)** | Chạy ở $100\text{ kHz}$ bình thường nhưng khi chuyển lên $400\text{ kHz}$ thì giao tiếp chập chờn, xuất hiện cờ lỗi Bus Error (`BERR`). | Ở Fast mode, thời gian tăng sườn tối đa cho phép giảm từ $1000\text{ ns}$ xuống còn $300\text{ ns}$. Nếu giá trị nạp vào thanh ghi `I2C_TRISE` bị tính toán sai, hoặc điện trở $R_ P$ quá lớn khiến sườn xung thực tế vượt quá $300\text{ ns}$, bộ lọc số phần cứng của STM32 sẽ nhận diện tín hiệu bị lỗi và kích hoạt cờ `BERR`. | Tính toán lại giá trị `TRISE = (300ns * 42MHz) + 1 = 13` và giảm điện trở kéo lên ngoài $R_ P$ xuống còn $2.2\text{ k}\Omega$ để sườn xung tăng dốc hơn. |

---

## 14.9 Tóm tắt chương

1. **Đặc tính 2 dây cực máng hở:** I2C chỉ sử dụng 2 dây SDA và SCL hoạt động theo nguyên lý Open-Drain kết hợp điện trở kéo lên $R_P$ ngoài (thường dùng $4.7\text{ k}\Omega$ ở 100 kHz, $2.2\text{ k}\Omega$ ở 400 kHz với nguồn 3.3V). Mức 0 luôn thắng (Wired-AND), triệt tiêu nguy cơ ngắn mạch.
2. **Cơ chế định địa chỉ:** Cho phép kết nối tối đa 112 thiết bị Slave hợp lệ trên cùng một bus (từ địa chỉ `0x08` đến `0x77`). Thư viện HAL yêu cầu truyền vào địa chỉ 8-bit đã dịch trái 1 bit (`Addr << 1`).
3. **Quy tắc khung truyền:**
   - **START:** SDA chuyển từ Cao xuống Thấp khi SCL ở mức Cao.
   - **STOP:** SDA chuyển từ Thấp lên Cao khi SCL ở mức Cao.
   - **Dữ liệu:** Luôn truyền 8-bit (MSB trước); SDA chỉ được đổi trạng thái khi SCL ở mức Thấp.
   - **ACK/NACK:** Phản hồi ở chu kỳ xung SCL thứ 9 (ACK = 0, NACK = 1).
   - **Repeated START:** Bắt đầu giao dịch mới mà không nhả bus, tối ưu cho tác vụ đọc thanh ghi thiết bị.
4. **Phần cứng STM32F407:** Tích hợp 3 khối I2C1, I2C2, I2C3 trên bus APB1 ($f_{\text{PCLK1}} = 42\text{ MHz}$). Chân I2C bắt buộc dùng chức năng thay thế AF4 Open-Drain. Với $f_{\text{PCLK1}} = 42\text{ MHz}$ và $f_{\text{SCL}} = 100\text{ kHz}$, giá trị thanh ghi là $\text{CCR} = 210$, $\text{TRISE} = 43$.
5. **Thao tác thanh ghi Bare-metal:** Trình tự cờ bắt buộc: phát START (chờ `SB`) $\rightarrow$ gửi địa chỉ (chờ `ADDR`) $\rightarrow$ xóa `ADDR` bằng cách đọc `SR1` rồi đọc `SR2` $\rightarrow$ truyền/nhận dữ liệu (giám sát cờ `TXE`, `RXNE`, `BTF`) $\rightarrow$ phát STOP. Luôn tích hợp bộ đếm Timeout và xử lý lỗi cờ `AF`.
6. **Thư viện chuẩn STM32Cube HAL:** Đơn giản hóa qua các hàm cấp cao: `HAL_I2C_Master_Transmit()`, `HAL_I2C_Master_Receive()`, `HAL_I2C_Mem_Write()`, `HAL_I2C_Mem_Read()` và `HAL_I2C_IsDeviceReady()`.
7. **Giải phóng bus bị kẹt (Bus Recovery):** Khi Slave ghìm chân SDA ở mức Thấp, Master tạm chuyển chân sang GPIO và phát chuỗi tối đa 9 xung trên SCL để ép Slave nhả SDA, sau đó phát STOP và tái kích hoạt ngoại vi.

---

## 14.10 Câu hỏi ôn tập và Bài tập tự luyện

### 14.10.1 Câu hỏi lý thuyết

1. Phân tích nguyên lý hoạt động của cấu hình ngõ ra Open-Drain và mạch logic Wired-AND trên bus I2C. Điều gì sẽ xảy ra nếu một kỹ sư vô tình cấu hình chân GPIO I2C ở chế độ Push-Pull?
2. Phân biệt sự khác nhau giữa điều kiện START, STOP và Repeated START về mặt giản đồ thời gian. Tại sao khi đọc dữ liệu từ một thanh ghi nội của cảm biến, việc sử dụng Repeated START là bắt buộc thay vì phát tín hiệu STOP rồi phát tín hiệu START mới?
3. Một cảm biến đo nhiệt độ có địa chỉ 7-bit ghi trong datasheet là `0x48`. Hãy xác định giá trị nhị phân và Hex của byte địa chỉ truyền trên đường dây khi Master muốn ghi dữ liệu, và giá trị truyền vào tham số `DevAddress` của hàm `HAL_I2C_Master_Transmit()`.
4. Trình bày vai trò của bit ACK và NACK ở xung nhịp thứ 9. Trong những trường hợp nào thì việc xuất hiện bit NACK được coi là hành vi bình thường của hệ thống?
5. Giải thích cơ chế kéo dãn xung nhịp (Clock Stretching). Thiết bị Slave thực hiện việc này bằng cách nào và phần cứng Master phản ứng ra sao?

### 14.10.2 Bài tập tính toán thông số

6. Cho vi điều khiển STM32F407 hoạt động ở tần số bus $\text{APB1} = 42\text{ MHz}$.
   - Tính giá trị cần nạp vào thanh ghi `I2C_CCR` và `I2C_TRISE` để cấu hình giao tiếp I2C chạy ở tốc độ Standard-mode ($100\text{ kHz}$).
   - Tính lại giá trị `I2C_CCR` và `I2C_TRISE` ở chế độ Fast-mode ($400\text{ kHz}$) với tùy chọn `DUTY = 0` ($T_{\text{low}} / T_{\text{high}} = 2$).
7. Giả sử hệ thống hạ xung nhịp để tiết kiệm năng lượng, tần số bus APB1 chỉ còn $f_{\text{PCLK1}} = 16\text{ MHz}$. Hãy tính toán giá trị các trường `FREQ[5:0]`, `CCR[11:0]` và `TRISE[5:0]` để tạo ra xung nhịp SCL chuẩn $100\text{ kHz}$.
8. Một đường bus I2C có tổng điện dung ký sinh đo được là $C_b = 150\text{ pF}$, điện áp nguồn $V_{DD} = 3.3\text{V}$. Hãy ước lượng thời gian tăng sườn xung $t_r$ khi sử dụng điện trở kéo lên $R_P = 4.7\text{ k}\Omega$ (biết công thức $t_r \approx 0.8473 \times R_P \times C_b$) và kiểm tra xem có thỏa mãn tiêu chuẩn Standard-mode ($t_r \le 1000\text{ ns}$) hay không.

### 14.10.3 Bài tập lập trình thực hành

9. Viết chương trình sử dụng thư viện HAL quét toàn bộ bus I2C1 (chân PB6/PB7). Nếu tìm thấy ít nhất một thiết bị trên bus, chương trình sẽ nhấp nháy đèn LED1 (PA6) với chu kỳ 200ms; nếu không tìm thấy thiết bị nào, đèn LED1 sẽ sáng liên tục.
10. Dựa vào cấu trúc thanh ghi của IC thời gian thực DS3231 ở mục 14.7, hãy viết hàm hoàn chỉnh `DS3231_SetDateTime_HAL()` cho phép cài đặt đầy đủ cả Giờ, Phút, Giây, Thứ, Ngày, Tháng, Năm (có xử lý chuyển đổi từ số thập phân sang mã BCD).
11. Viết một module phần mềm độc lập xử lý giao tiếp cảm biến I2C có tích hợp cơ chế tự phục hồi: Khi hàm đọc cảm biến trả về mã lỗi `HAL_TIMEOUT` hoặc `HAL_ERROR` quá 3 lần liên tiếp, hệ thống sẽ tự động gọi hàm `I2C1_Bus_Recovery()` để phát 9 xung giải phóng bus, sau đó khởi động lại ngoại vi I2C và thử lại.

---

## 14.11 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual: STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 27: Inter-integrated circuit (I2C) interface.
2. STMicroelectronics, *STM32F407xx Datasheet: Arm Cortex-M4 32-bit MCU+FPU*, Table 9: Alternate function mapping (AF4 - I2C1/I2C2/I2C3).
3. STMicroelectronics, *ES0182 Errata Sheet: STM32F405/407xx and STM32F415/417xx device limitations*, Section 2.14: I2C peripheral limitations.
4. NXP Semiconductors, *UM10204: I2C-bus specification and user manual*, Rev. 7.0.
5. Texas Instruments, *Understanding the I2C Bus*, Application Report SLVA704.
6. Maxim Integrated (Analog Devices), *DS3231: Extremely Accurate I2C-Integrated RTC/TCXO/Crystal Datasheet*.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 13: Đọc Ghi bộ nhớ FLASH nội vi STM32F4](Chuong_13_Doc_Ghi_Bo_Nho_FLASH_Noi_Vi_STM32F4.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 15: Giao tiếp SPI →](Chuong_15_Giao_Tiep_SPI.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_14 #i2c #sda #scl #open_drain #pull_up #start_stop #repeated_start #clock_stretching #bus_recovery #ds3231 #rtc #bare_metal #hal_i2c
