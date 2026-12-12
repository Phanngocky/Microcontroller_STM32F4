> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 14: Giao tiếp SPI](Chuong_14_Giao_Tiep_SPI.md) | [🏠 Mục lục Giáo trình](README.md) | [Phụ lục B: Ngân hàng Đáp án →](Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md)

---

# Chương 15: Giao tiếp 1-Wire và Cảm biến nhiệt độ DS18B20


> [!NOTE]
> **Tóm tắt nội dung chương:**
> - Bản chất vật lý và kiến trúc bus truyền thông nối tiếp **1-Wire**: Sử dụng duy nhất một dây dữ liệu hai chiều (DQ) kết hợp cực máng hở (Open-Drain) và điện trở kéo lên ngoài ($4.7\text{ k}\Omega$).
> - Hai phương thức cấp nguồn cho thiết bị 1-Wire: Nguồn cấp ngoài độc lập (3 dây: VDD, DQ, GND) và phương thức cấp nguồn ký sinh (*Parasitic Power* - 2 dây).
> - Cấu trúc định danh toàn cầu: Mã **ROM 64-bit duy nhất** khắc laser trên từng vi mạch, bao gồm Mã họ 8-bit (*Family Code*), Số sê-ri 48-bit và byte kiểm tra mã dư thừa tuần hoàn **CRC8** Dallas/Maxim ($x^8 + x^5 + x^4 + 1$).
> - Chi tiết các khe thời gian (Time Slots) với độ chính xác micro-giây: Trình tự Reset và xung nhận diện Presence ($\ge 480\ \mu\text{s}$), khe ghi bit 1, khe ghi bit 0 và khe đọc bit (bắt buộc lấy mẫu trong vòng $15\ \mu\text{s}$).
> - Thuật toán tìm kiếm thiết bị **Search ROM (0xF0)**: Cơ chế phân nhánh cây nhị phân dựa trên dây-AND để tự động phát hiện mọi mã ROM trên bus mà không cần cấu hình trước.
> - Cảm biến nhiệt độ số **DS18B20**: Cấu trúc bộ nhớ nháp Scratchpad 9 byte, công thức quy đổi nhiệt độ bù hai 16-bit ($T = \text{raw} / 16$), dải đo $-55^\circ\text{C} \dots +125^\circ\text{C}$, và cấu hình độ phân giải từ 9-bit đến 12-bit (thời gian chuyển đổi tối đa $750\text{ ms}$).
> - Chiến lược hiện thực hóa trên STM32F407: Do không có khối ngoại vi 1-Wire chuyên dụng, giải pháp tiêu chuẩn là sử dụng **chân GPIO Open-Drain (PB0) kết hợp bộ định thời TIM6 tạo trễ micro-giây ($1\ \mu\text{s}/\text{tick}$)**.
> - Kỹ thuật khóa ngắt vi sai (`__disable_irq()` / `__set_PRIMASK()`) bảo toàn tính chính xác tuyệt đối cho các khe thời gian ngắn trước sự xen ngang của ngắt hệ thống.
> - Thiết kế kiến trúc phân lớp phần mềm: Lớp vật lý (PHY) tách biệt giữa Bare-metal CMSIS và STM32Cube HAL; Lớp giao thức (Protocol) dùng chung 100% cho các tác vụ bit, byte, CRC8, Search ROM và đọc DS18B20.
> - Bảng tra cứu Master API HAL và Macro hỗ trợ 1-Wire, phương án tham khảo UART nửa song công (Half-Duplex 9600/115200 bps) và Bảng chẩn đoán 10 lỗi thường gặp kinh điển.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương học này, sinh viên có khả năng:
> 1. Trình bày được nguyên lý hoạt động của bus 1-Wire: Cấu trúc mạch Open-Drain, vai trò của điện trở kéo lên ngoài, và sự khác biệt giữa chế độ cấp nguồn ngoài và nguồn ký sinh.
> 2. Phân tích cấu trúc định danh ROM 64-bit và thuật toán kiểm tra tính toàn vẹn dữ liệu bằng đa thức CRC8 Dallas/Maxim.
> 3. Mô tả và vẽ chính xác giản đồ thời gian của 4 loại khe thời gian 1-Wire: Xung Reset/Presence, khe ghi 1, khe ghi 0, và khe đọc bit; giải thích vì sao thời điểm lấy mẫu khe đọc bắt buộc phải diễn ra trong vòng $15\ \mu\text{s}$.
> 4. Trình bày nguyên lý thuật toán tìm kiếm Search ROM, cơ chế phát hiện xung đột bit (cặp bit 0, 0) và quá trình duyệt cây nhị phân để quét toàn bộ thiết bị trên bus.
> 5. Cấu hình ngoại vi Timer cơ bản (TIM6) trên STM32F407 để tạo hàm trễ micro-giây chuẩn xác $1\ \mu\text{s}$, và cấu hình chân GPIO Open-Drain (PB0) phục vụ giao tiếp.
> 6. Giải thích tầm quan trọng của việc khóa ngắt (`__disable_irq()`) trong từng khe thời gian và cơ chế khôi phục trạng thái ngắt cũ bằng thanh ghi `PRIMASK`.
> 7. Viết mã nguồn đọc nhiệt độ từ cảm biến DS18B20 theo cả hai phương pháp Bare-metal CMSIS và STM32Cube HAL, kiểm tra toàn vẹn CRC8 và tính toán chuyển đổi sang độ C.
> 8. Chẩn đoán và xử lý triệt để 10 lỗi thường gặp trong giao tiếp 1-Wire (lỗi luôn đọc ra 85°C, lỗi sai CRC, mất xung Presence, trôi khe thời gian do ngắt xen ngang).

> [!NOTE] **Kiến thức cần có**
> - Cơ chế cấp xung nhịp ngoại vi qua RCC, xung nhịp bus APB1 $42\text{ MHz}$ và bộ nhân đôi tần số Timer $84\text{ MHz}$ (Chương 02).
> - Thao tác cấu hình chân GPIO ngõ ra cực máng hở (Open-Drain) và tính nguyên tử của thanh ghi BSRR (Chương 04).
> - Cấu hình khối tạo cơ sở thời gian Time-Base Unit trên Timer cơ bản TIM6 (Chương 07).
> - Thao tác dịch bit, toán tử logic bitwise, mảng con trỏ và cấu trúc dữ liệu trong C (Chương 03).

---

## 15.1 Tổng quan về giao tiếp 1-Wire

Chuẩn giao tiếp 1-Wire do hãng **Dallas Semiconductor** (sau này được sáp nhập vào Maxim Integrated và hiện nay thuộc Analog Devices) phát minh và phát triển. Điểm độc đáo và mang tính đột phá của giao thức này là khả năng truyền thông nối tiếp hai chiều chỉ thông qua **duy nhất một dây tín hiệu dữ liệu** (cộng thêm một đường dây nối đất GND chung). Đặc biệt hơn nữa, các vi mạch 1-Wire còn có khả năng "hút" năng lượng trực tiếp từ chính đường truyền dữ liệu này để tự nuôi mạch điện tử bên trong thông qua một tụ điện tích hợp nội vi — cơ chế này được gọi là **nguồn ký sinh (Parasitic Power)**.

Nhờ việc tối giản hóa tối đa số lượng dây dẫn và đầu nối cơ học, chuẩn 1-Wire được ứng dụng rất rộng rãi trong các hệ sinh thái công nghiệp và đời sống:

| Dòng thiết bị 1-Wire | Chức năng kỹ thuật & Ứng dụng thực tế |
|---|---|
| **DS18B20 / DS18S20** | Cảm biến nhiệt độ số độ chính xác cao, độ phân giải cấu hình linh hoạt từ 9-bit đến 12-bit; ứng dụng rộng rãi trong giám sát kho lạnh, HVAC, nông nghiệp thông minh. |
| **DS2401 / DS2411** | Vi mạch cấp số định danh duy nhất (Silicon Serial Number), dùng làm mã phần cứng chống sao chép bản quyền firmware thiết bị. |
| **DS1990A (iButton)** | Chìa khóa điện tử dạng đồng xu bọc thép không gỉ, dùng trong hệ thống kiểm soát cửa ra vào, chấm công, thẻ căn cước nhân viên. |
| **DS2431 / DS2433** | Bộ nhớ EEPROM dung lượng nhỏ ($1\text{ Kbit} - 4\text{ Kbit}$), dùng lưu trữ thông số hiệu chuẩn đầu đo hoặc nhận dạng phụ kiện chính hãng. |

*Bảng 15.1 – Các dòng vi mạch 1-Wire thông dụng trong công nghiệp.*

*Hình 15.1 – Sơ đồ kết nối tổng quan mạng cảm biến 1-Wire giữa vi điều khiển Master và nhiều Slave.*

Đặc tính vận hành cốt lõi của giao thức 1-Wire:
- **Kiến trúc Một Master – Nhiều Slave (Single-Master Multi-Drop):** Toàn bộ bus chỉ có duy nhất một thiết bị đóng vai trò Master (thường là vi điều khiển STM32) chủ động khởi phát mọi chu trình giao dịch. Tất cả các Slave nằm trên đường dây đều ở trạng thái lắng nghe thụ động và chỉ được phép truyền dữ liệu khi có lệnh triệu tập từ Master.
- **Định danh toàn cầu bằng mã ROM 64-bit:** Mỗi một vi mạch 1-Wire xuất xưởng từ nhà máy đều được khắc laser một **mã số định danh ROM 64-bit duy nhất trên toàn thế giới**. Nhờ đó, hàng chục đến hàng trăm cảm biến có thể được đấu nối song song chung trên một sợi dây duy nhất mà không bao giờ xảy ra hiện tượng trùng lặp địa chỉ, không cần công tắc gạt cấu hình DIP switch và không cần thêm các chân chọn chip như SPI.
- **Tốc độ truyền khiêm tốn:** Bus 1-Wire hoạt động ở hai dải tốc độ: chế độ tiêu chuẩn (**Standard Speed**) đạt khoảng $15.4\text{ kbit/s}$, và chế độ tăng tốc (**Overdrive Speed**) đạt khoảng $125\text{ kbit/s}$. Tốc độ này hoàn toàn đáp ứng tối ưu cho các tác vụ thu thập dữ liệu cảm biến đo lường và đọc mã thẻ, nhưng không phù hợp cho việc truyền tải các khối dữ liệu hình ảnh hay âm thanh dung lượng lớn.
- **Không có khối ngoại vi chuyên dụng trên STM32F4:** Các dòng vi điều khiển ARM Cortex-M phổ biến (bao gồm STM32F407) không tích hợp sẵn bộ điều khiển phần cứng 1-Wire. Thay vào đó, lập trình viên sẽ tự tạo các khe thời gian chính xác bằng kỹ thuật **Bit-Banging** thông qua chân GPIO ngõ ra cực máng hở (Open-Drain) kết hợp với một bộ định thời Timer micro-giây.

---

### 15.1.1 Bảng so sánh tổng hợp giữa 1-Wire, I2C và SPI

| Tiêu chí kỹ thuật | Chuẩn 1-Wire | Chuẩn I2C | Chuẩn SPI |
|---|:---:|:---:|:---:|
| **Số dây tín hiệu (không tính mass)** | **1 dây** (`DQ`) | **2 dây** (`SDA`, `SCL`) | **$3 + N$ dây** (`SCK`, `MOSI`, `MISO`, `CS`) |
| **Cơ chế chọn thiết bị** | Mã ROM **64-bit** duy nhất toàn cầu (quét qua Search ROM). | Địa chỉ phần mềm **7-bit** (tối đa 127 thiết bị). | Chân chọn chip vật lý **CS riêng** cho từng Slave. |
| **Tốc độ truyền dữ liệu** | $\approx 15.4\text{ kbps}$ (Overdrive: $125\text{ kbps}$) | $100\text{ kbps} - 400\text{ kbps}$ (Fast Mode) | Rất cao: $1\text{ Mbps} - 42\text{ Mbps}$ |
| **Khối ngoại vi phần cứng trên STM32** | **Không có** (dùng GPIO + Timer) | Có sẵn khối ngoại vi I2C | Có sẵn khối ngoại vi SPI |
| **Cấp nguồn qua đường dữ liệu** | **Có** (chế độ nguồn ký sinh Parasitic) | Không hỗ trợ | Không hỗ trợ |
| **Cơ chế kiểm tra lỗi** | Kiểm tra toàn vẹn bằng **CRC8** | Bit phản hồi **ACK/NACK** | Không có (chỉ có CRC ở một số ngoại vi) |
| **Ứng dụng điển hình** | Đo nhiệt độ tầm xa, iButton, ID | Cảm biến môi trường, RTC, EEPROM | Thẻ nhớ SD, màn hình TFT LCD, Flash |

*Bảng 15.2 – So sánh đặc tính giữa chuẩn 1-Wire, I2C và SPI.*

---

## 15.2 Đặc tính điện và Cấu hình phần cứng của bus 1-Wire

### 15.2.1 Cực máng để hở (Open-Drain) và Điện trở kéo lên ngoài

Tương tự như đường truyền SDA/SCL của bus I2C, đường dây dữ liệu `DQ` của chuẩn 1-Wire hoạt động theo nguyên lý **cực máng để hở (Open-Drain / Open-Collector)**:
- Cả vi điều khiển Master và tất cả các cảm biến Slave đều chỉ có transistor kéo đường dây xuống mức Thấp ($0\text{V}$). Không một thiết bị nào được phép chủ động cấp điện áp mức Cao ($3.3\text{V}$ hoặc $5\text{V}$) ra dây.
- Mức điện áp logic Cao trên bus hoàn toàn được duy trì bởi một **điện trở kéo lên ngoài (External Pull-Up Resistor, ký hiệu $R_{\text{PU}}$)** nối từ đường `DQ` lên nguồn cấp $V_{\text{DD}}$.

*Hình 15.2 – Mạch ngõ ra cực máng để hở (Open-Drain) và điện trở kéo lên $4.7\text{ k}\Omega$ trên đường dữ liệu DQ.*

**Quy tắc lựa chọn giá trị điện trở kéo lên $R_{\text{PU}}$:**
- Trong điều kiện chuẩn (đường dây ngắn $< 2\text{ m}$, tải điện dung nhỏ), giá trị điện trở kéo lên tối ưu được nhà sản xuất Maxim khuyến nghị là **$R_{\text{PU}} = 4.7\text{ k}\Omega$** (nối lên nguồn $3.3\text{V}$ hoặc $5\text{V}$).
- Nếu điện trở quá lớn ($> 10\text{ k}\Omega$): Hằng số thời gian $\tau = R \times C$ tăng cao, làm sườn xung lên của tín hiệu bị méo cong, không kịp đạt ngưỡng logic 1 trong khe thời gian phục hồi $1\ \mu\text{s}$, khiến Master đọc sai dữ liệu.
- Nếu điện trở quá nhỏ ($< 1\text{ k}\Omega$): Dòng điện chìm qua transistor khi kéo đường dây xuống Thấp sẽ vượt quá khả năng chịu đựng của cảm biến ($I_{\text{sink}} > 4\text{ mA}$), làm nóng chip và gây sụt áp mức thấp ($V_{\text{OL}} > 0.4\text{V}$).
- Trong các mạng cảm biến công nghiệp đường dây dài ($50\text{ m} - 100\text{ m}$), điện dung ký sinh của cáp xoắn đôi có thể lên tới hàng chục nanofarad; khi đó kỹ sư thường giảm $R_{\text{PU}}$ xuống khoảng $2.2\text{ k}\Omega$ hoặc sử dụng vi mạch điều khiển bus chuyên dụng như DS2482 (I2C sang 1-Wire Master có tầng đệm chủ động Strong Pull-Up).

---

### 15.2.2 Hai phương thức cấp nguồn cho cảm biến DS18B20

| Phương thức | Cấu hình đấu nối dây | Ưu điểm kỹ thuật | Hạn chế & Thách thức thiết kế |
|---|---|---|---|
| **Nguồn ngoài độc lập (3 dây)** *(Quy chuẩn giáo trình)* | - Chân `VDD` nối nguồn $3.3\text{V}$ (hoặc $5\text{V}$).<br>- Chân `GND` nối đất chung.<br>- Chân `DQ` nối vào GPIO và có trở kéo $4.7\text{ k}\Omega$. | Hoạt động cực kỳ ổn định, đọc dữ liệu tin cậy; Master có thể phát lệnh thăm dò trạng thái chuyển đổi (Polling bit). | Tốn 3 sợi dây truyền dẫn trong ống bảo vệ. |
| **Nguồn ký sinh (Parasitic Power - 2 dây)** | - Chân `VDD` và chân `GND` của DS18B20 **được nối tắt chung với nhau xuống Mass**.<br>- Cảm biến chỉ nối 2 dây: `DQ` và `GND`. | Tiết kiệm tối đa chi phí dây dẫn; rất tiện lợi cho các ứng dụng đo nhiệt độ luồn qua vỏ cáp hẹp. | Trong lúc cảm biến thực hiện biến đổi nhiệt độ ADC (Convert T), dòng tiêu thụ tăng vọt lên khoảng $1.5\text{ mA}$. Điện trở $4.7\text{ k}\Omega$ sẽ làm sụt áp đường DQ khiến cảm biến bị mất nguồn. Bắt buộc phải có mạch đóng ngắt transistor MOSFET kéo nguồn trực tiếp (Strong Pull-Up). |

*Hình 15.3 – Hai phương thức cấp nguồn cho cảm biến DS18B20: Nguồn ngoài độc lập (3 dây) và Nguồn ký sinh Parasitic Power (2 dây).*

> [!IMPORTANT] **Quy chuẩn kỹ thuật áp dụng trong Giáo trình & Thực hành Lab:**
> Toàn bộ các bài giảng lý thuyết, mạch nguyên lý thí nghiệm và bài thực hành mẫu trong giáo trình này **quy chuẩn sử dụng 100% phương thức cấp nguồn ngoài 3 dây (VDD = 3.3V, DQ = PB0, GND = Mass)** để đảm bảo mạch hoạt động ổn định nhất, không bị lỗi sụt nguồn trong quá trình đo nhiệt độ.

---

### 15.2.3 Khả năng tương thích mức điện áp với STM32F407

Vi mạch DS18B20 hỗ trợ dải điện áp nguồn rất rộng từ **$3.0\text{V}$ đến $5.5\text{V}$**:
- Khi cấp nguồn $V_{\text{DD}} = 3.3\text{V}$ cho cảm biến và treo điện trở kéo lên $4.7\text{ k}\Omega$ về đường $3.3\text{V}$, mức logic trên đường `DQ` hoàn toàn tương thích chuẩn điện áp $3.3\text{V}$ LVTTL/LVCMOS của STM32F4. Bạn có thể cắm trực tiếp vào bất kỳ chân GPIO nào.
- Trong trường hợp cảm biến được đặt ở khoảng cách xa và được cấp nguồn $5.0\text{V}$ (với điện trở kéo lên về $5\text{V}$), chân GPIO trên STM32F4 nối với đường `DQ` **bắt buộc phải là chân có đặc tính chịu được điện áp 5V (ký hiệu FT - Five-Volt Tolerant)** theo Bảng chân ra trong STM32F407 Datasheet. Chân **PB0** trên kit F4VE là chân hỗ trợ chuẩn FT khi được cấu hình ở chế độ Digital.

---

## 15.3 Giao thức tầng liên kết của bus 1-Wire

### 15.3.1 Cấu trúc định danh toàn cầu: Mã ROM 64-bit

Mỗi một thiết bị 1-Wire đều sở hữu một mã định danh 64-bit bất biến được nhà sản xuất ghi cố định vào bộ nhớ ROM bằng công nghệ khắc laser trong quá trình đóng gói chip:

```
MSB                                                                    LSB
┌──────────────────────┬───────────────────────────────────┬─────────────┐
│  Byte 7: Mã kiểm tra │     Byte 6 đến Byte 1:            │ Byte 0:     │
│      CRC8 8-bit      │  Số sê-ri duy nhất (48-bit)       │ Mã họ 8-bit │
└──────────────────────┴───────────────────────────────────┴─────────────┘
       8 bits                        48 bits                   8 bits
```

*Hình 15.4 – Cấu trúc định dạng mã định danh ROM 64-bit khắc laser của thiết bị 1-Wire.*

Cấu trúc 8 byte của mã ROM bao gồm:
1. **Byte 0 - Mã họ thiết bị (8-bit Family Code):** Xác định mã định danh chủng loại linh kiện. Ví dụ:
   - `0x28`: Cảm biến nhiệt độ số **DS18B20**.
   - `0x10`: Cảm biến nhiệt độ thế hệ cũ **DS18S20**.
   - `0x01`: Thẻ định danh số duy nhất **DS2401** / chip iButton **DS1990A**.
   - `0x2D`: Bộ nhớ EEPROM 1-Wire **DS2431**.
2. **Byte 1 đến Byte 6 - Số sê-ri chế tạo (48-bit Serial Number):** Dãy số ngẫu nhiên gồm $2^{48} \approx 2.81 \times 10^{14}$ khả năng kết hợp, đảm bảo không có hai con chip nào xuất xưởng trên thế giới có thể bị trùng mã với nhau.
3. **Byte 7 - Byte kiểm tra mã dư thừa tuần hoàn (8-bit CRC):** Giá trị mã CRC8 được tính toán từ 7 byte dữ liệu đứng trước (Byte 0 đến Byte 6). Khi vi điều khiển Master đọc xong 8 byte mã ROM, nó chỉ cần chạy thuật toán CRC8 trên toàn bộ 8 byte; nếu kết quả thu được đúng bằng `0`, Master khẳng định 100% mã ROM đọc về là chuẩn xác và không bị nhiễu đường truyền.

---

### 15.3.2 Chi tiết 4 loại khe thời gian (Time Slots) của 1-Wire

Giao tiếp 1-Wire là giao thức bất đồng bộ định thời nghiêm ngặt. Mỗi một bit dữ liệu truyền nhận đều diễn ra trong một khoảng cửa sổ thời gian gọi là **khe thời gian (Time Slot)**. Mọi khe thời gian **luôn luôn do Master chủ động khởi xướng** bằng cách kéo đường dây `DQ` từ mức Cao xuống mức Thấp ($0\text{V}$).

*Hình 15.5 – Giản đồ định thời các khe thời gian chuẩn 1-Wire: Xung Reset/Presence, Khe ghi bit 1, Khe ghi bit 0 và Khe đọc bit.*

#### 1. Chu trình Reset và Bắt xung nhận diện (Reset & Presence Pulse)
Đây là chu trình đồng bộ mở đầu cho bất kỳ phiên làm việc nào trên bus:
- **Xung Reset của Master:** Master kéo đường dây `DQ` xuống mức Thấp và giữ yên trong thời gian tối thiểu **$480\ \mu\text{s}$** (thường chọn $480\ \mu\text{s} - 500\ \mu\text{s}$). Thao tác này sẽ đặt lại toàn bộ máy trạng thái nội bộ của tất cả các Slave trên đường dây.
- **Thả bus:** Master nhả chân GPIO về trạng thái thả nổi (Open-Drain). Điện trở kéo lên ngoài $4.7\text{ k}\Omega$ sẽ kéo điện áp đường dây phục hồi về mức Cao ($3.3\text{V}$).
- **Xung Presence của Slave:** Tất cả các Slave trên bus phát hiện sườn xung lên, chúng chờ trong khoảng $15\ \mu\text{s} - 60\ \mu\text{s}$, sau đó đồng loạt **chủ động kéo đường dây xuống mức Thấp trong khoảng $60\ \mu\text{s} - 240\ \mu\text{s}$** để phát tín hiệu báo sự hiện diện (*Presence Pulse*).
- **Lấy mẫu của Master:** Khoảng **$70\ \mu\text{s}$** sau khi thả bus, Master đọc mức logic trên chân GPIO:
  - Nếu $\text{GPIO} == 0$: Có ít nhất một thiết bị 1-Wire đang kết nối trên bus và sẵn sàng làm việc.
  - Nếu $\text{GPIO} == 1$: Không có bất kỳ thiết bị nào hiện diện (đứt dây, mất nguồn, hỏng chip).
- **Thời gian phục hồi:** Master chờ thêm khoảng $410\ \mu\text{s}$ cho hết chu kỳ tối thiểu $960\ \mu\text{s}$ trước khi bắt đầu gửi dữ liệu.

#### 2. Khe thời gian Ghi bit 1 (Write-1 Time Slot)
- Master kéo đường dây xuống mức Thấp trong một khoảng thời gian cực ngắn từ **$1\ \mu\text{s}$ đến $15\ \mu\text{s}$** (khuyến nghị chuẩn: **$6\ \mu\text{s}$**).
- Master nhả chân GPIO để điện trở kéo lên đưa đường dây trở lại mức Cao trong suốt khoảng thời gian còn lại của khe (chờ thêm $64\ \mu\text{s}$, tổng khe thời gian là $70\ \mu\text{s}$).
- Slave lấy mẫu đường dây trong cửa sổ từ $15\ \mu\text{s} - 60\ \mu\text{s}$ kể từ cạnh xuống; do đường dây lúc này đã lên mức Cao, Slave ghi nhận giá trị bit là **1**.

#### 3. Khe thời gian Ghi bit 0 (Write-0 Time Slot)
- Master kéo đường dây xuống mức Thấp và **giữ ghì ở mức Thấp trong suốt hầu hết chu kỳ khe thời gian** (tối thiểu $60\ \mu\text{s}$, khuyến nghị chuẩn: **$60\ \mu\text{s}$**).
- Slave lấy mẫu trong khoảng $15\ \mu\text{s} - 60\ \mu\text{s}$; do đường dây vẫn đang bị giữ ở mức Thấp, Slave ghi nhận giá trị bit là **0**.
- Master nhả đường dây và chờ thêm $10\ \mu\text{s}$ để đường dây phục hồi mức cao chuẩn bị cho khe kế tiếp.

#### 4. Khe thời gian Đọc bit (Read-Bit Time Slot)
- Master phát xung kích khởi động khe đọc bằng cách kéo đường dây xuống mức Thấp trong khoảng thời gian rất ngắn từ **$1\ \mu\text{s} - 6\ \mu\text{s}$** (chuẩn: **$6\ \mu\text{s}$**), sau đó lập tức nhả chân GPIO ra.
- Nếu Slave muốn trả về bit **0**: Slave chủ động tiếp tục ghì đường dây ở mức Thấp.
- Nếu Slave muốn trả về bit **1**: Slave không làm gì cả, để mặc cho điện trở kéo lên đưa đường dây lên mức Cao.
- **Thời điểm lấy mẫu then chốt của Master:** Master bắt buộc phải đọc giá trị chân GPIO **trong vòng không quá $15\ \mu\text{s}$ kể từ cạnh xuống khởi đầu** (khuyến nghị chuẩn: chờ $9\ \mu\text{s}$ sau khi nhả chân, tức là tại thời điểm $6 + 9 = 15\ \mu\text{s}$). Sau khi đọc, Master chờ thêm $55\ \mu\text{s}$ cho hết khe thời gian phục hồi $70\ \mu\text{s}$.

| Loại khe thời gian | Master kéo Thấp | Master nhả đường dây | Thời điểm Master lấy mẫu | Tổng độ dài khe |
|:---|:---:|:---:|:---:|:---:|
| **Reset & Presence** | $480\ \mu\text{s}$ | Thả nổi, chờ $70\ \mu\text{s}$ | Tại $t = 550\ \mu\text{s}$ ($70\ \mu\text{s}$ sau nhả) | $960\ \mu\text{s}$ |
| **Ghi bit 1** | $6\ \mu\text{s}$ | Thả nổi, chờ $64\ \mu\text{s}$ | Không lấy mẫu | $70\ \mu\text{s}$ |
| **Ghi bit 0** | $60\ \mu\text{s}$ | Thả nổi, chờ $10\ \mu\text{s}$ | Không lấy mẫu | $70\ \mu\text{s}$ |
| **Đọc bit** | $6\ \mu\text{s}$ | Thả nổi, chờ $9\ \mu\text{s}$ | **Tại $t = 15\ \mu\text{s}$ kể từ cạnh xuống** | $70\ \mu\text{s}$ |

*Bảng 15.3 – Bảng quy chuẩn thời gian khuyến nghị của Maxim AN126 cho bus 1-Wire.*

---

### 15.3.3 Trình tự 3 bước của một giao dịch truyền thông 1-Wire

Bất kỳ một tương tác nào giữa Master và các vi mạch trên bus 1-Wire đều phải tuân thủ nghiêm ngặt theo đúng trình tự 3 bước nối tiếp nhau:

```
[BƯỚC 1: RESET & PRESENCE] ──> [BƯỚC 2: PHÁT LỆNH ROM] ──> [BƯỚC 3: PHÁT LỆNH CHỨC NĂNG]
```

Dữ liệu trên bus 1-Wire luôn được truyền theo quy ước: **Bit có trọng số thấp truyền trước (LSB First)**.

#### Bước 2: Danh mục các lệnh ROM (Dùng chung cho mọi thiết bị 1-Wire)
Sau khi nhận được xung Presence hợp lệ, Master phát đi một byte mã lệnh ROM để xác định thiết bị đích:

| Tên lệnh ROM | Mã Hex | Mục đích kỹ thuật & Quy tắc ứng dụng |
|:---|:---:|:---|
| **Search ROM** | `0xF0` | Kích hoạt thuật toán tìm kiếm cây nhị phân để tự động đọc mã ROM của tất cả các Slave đang gắn trên bus. |
| **Read ROM** | `0x33` | Đọc trực tiếp 8 byte mã ROM của thiết bị. **Chỉ được dùng khi trên bus có DUY NHẤT 1 thiết bị**. Nếu có từ 2 thiết bị trở lên, dữ liệu phát về sẽ bị chập đè lên nhau gây hỏng mã! |
| **Match ROM** | `0x55` | Master gửi tiếp 8 byte mã ROM cụ thể sau lệnh này. Chỉ duy nhất vi mạch nào có mã ROM khớp hoàn toàn mới tiếp tục giao tiếp; tất cả các Slave khác sẽ tự động ngắt và đi ngủ. |
| **Skip ROM** | `0xCC` | Bỏ qua bước định danh ROM, gửi lệnh tiếp theo cho **toàn bộ tất cả các thiết bị** trên bus. Thường dùng khi bus chỉ có 1 cảm biến duy nhất, hoặc khi Master muốn phát lệnh đồng loạt yêu cầu tất cả các cảm biến đo nhiệt độ cùng một lúc. |
| **Alarm Search** | `0xEC` | Tương tự như Search ROM nhưng chỉ có các cảm biến nào đang có nhiệt độ vượt ngưỡng báo động ($TH$ hoặc $TL$) mới được phép phản hồi. |

*Bảng 15.4 – Danh mục mã lệnh ROM tiêu chuẩn của bus 1-Wire.*

> [!WARNING] **Cảnh báo lỗi dùng lệnh Skip ROM (0xCC)**
> Không bao giờ được phép kết hợp lệnh `Skip ROM (0xCC)` với các **lệnh đọc dữ liệu** (như lệnh đọc bộ nhớ nháp `Read Scratchpad 0xBE`) khi trên đường dây có nhiều hơn 1 cảm biến! Nếu vi phạm, tất cả các cảm biến sẽ cùng lúc phát dữ liệu ra dây, gây đoản mạch logic giữa các bit 0 và 1, khiến Master đọc về toàn byte rác.

---

### 15.3.4 Thuật toán kiểm tra mã dư thừa tuần hoàn CRC8 Dallas/Maxim

Để phát hiện sai số truyền thông do xung gai điện từ trường hoặc dây nối quá dài, chuẩn 1-Wire tích hợp thuật toán mã kiểm tra CRC 8-bit sử dụng đa thức sinh:
$$G(x) = x^8 + x^5 + x^4 + 1$$
(Tương ứng với mã bitmask nhị phân đảo: `0x8C`).

Nguyên lý vận hành:
- Thuật toán nhận từng byte dữ liệu đi qua một thanh ghi dịch 8-bit có các cổng XOR phản hồi tại vị trí các bit tương ứng với đa thức.
- **Quy tắc kiểm tra nhanh cực kỳ tiện lợi:** Khi Master nhận được một chuỗi dữ liệu kèm theo byte CRC ở cuối (ví dụ đọc 8 byte ROM, hoặc đọc 9 byte Scratchpad của DS18B20), lập trình viên chỉ cần **nạp toàn bộ cả chuỗi (bao gồm cả byte CRC cuối cùng)** vào hàm tính CRC. Nếu chuỗi dữ liệu truyền nhận hoàn toàn không có lỗi, **giá trị CRC trả về cuối cùng bắt buộc phải đúng bằng `0x00`**!

---

## 15.4 Thuật toán tìm kiếm thiết bị trên bus: Search ROM (0xF0)

Khi một hệ thống nhúng có nhiều cảm biến 1-Wire mắc song song trên cùng một đường dây nhưng lập trình viên không biết trước mã ROM của từng con, làm thế nào để vi điều khiển có thể tự động dò tìm và liệt kê đầy đủ danh sách mã ROM của từng thiết bị mà không bị xung đột bus?

Để giải quyết bài toán hóc búa này, hãng Dallas Semiconductor đã sáng tạo ra **thuật toán Search ROM (0xF0)** dựa trên đặc tính kết nối logic **Wired-AND (dây-AND)** của mạch ngõ ra cực máng hở Open-Drain:
- Nếu trên bus có ít nhất một thiết bị kéo đường dây xuống mức Thấp ($0\text{V}$), toàn bộ bus sẽ nằm ở mức $0\text{V}$.
- Đường dây chỉ có thể ở mức Cao ($3.3\text{V}$) khi và chỉ khi **tất cả mọi thiết bị** trên bus đều thả nổi đường dây.

*Hình 15.6 – Cây nhị phân và quá trình phân nhánh phát hiện xung đột trong thuật toán Search ROM.*

### Cơ chế hỏi đáp từng bit của thuật toán Search ROM:
Đối với mỗi một bit trong số 64-bit của mã ROM, Master sẽ thực hiện tuần tự 3 thao tác:
1. **Đọc bit thuận (`id_bit`):** Master khởi tạo một khe đọc bit. Tất cả các Slave còn đang tham gia cuộc tìm kiếm sẽ phát giá trị bit hiện tại của mã ROM của chúng ra dây. Master đọc và lưu giá trị này vào biến `id_bit`.
2. **Đọc bit bù (`cmp_id_bit`):** Master tiếp tục khởi tạo khe đọc bit thứ hai. Tất cả các Slave sẽ phát giá trị **bù logic (đảo ngược 0 $\leftrightarrow$ 1)** của bit hiện tại ra dây. Master đọc và lưu giá trị này vào biến `cmp_id_bit`.
3. **Phân tích kết quả cặp bit và Ra quyết định điều hướng:**

| Giá trị `id_bit` | Giá trị `cmp_id_bit` | Bản chất logic trên đường dây | Ý nghĩa kỹ thuật | Hành động của Master |
|:---:|:---:|:---:|:---|:---|
| **0** | **1** | Mọi Slave đều phát bit 0 (bù là 1). | **Tất cả** các Slave còn lại trên bus đều có bit tại vị trí này bằng **0**. | Master gửi bit $0$ ra dây. Toàn bộ Slave tiếp tục ở lại phiên tìm kiếm. |
| **1** | **0** | Mọi Slave đều phát bit 1 (bù là 0). | **Tất cả** các Slave còn lại trên bus đều có bit tại vị trí này bằng **1**. | Master gửi bit $1$ ra dây. Toàn bộ Slave tiếp tục ở lại phiên tìm kiếm. |
| **0** | **0** | Dây bị kéo xuống cả hai lần. | **XUNG ĐỘT (DISCREPANCY):** Trên bus có một nhóm Slave có bit bằng **0**, và một nhóm Slave khác có bit bằng **1**! | Master **chọn một nhánh** (thông thường ưu tiên chọn nhánh $0$ trước), ghi lại vị trí xung đột này vào biến `LastDiscrepancy`, và gửi bit đã chọn ra dây. Các Slave có bit khác với bit Master vừa gửi sẽ **tự động rút lui khỏi cuộc tìm kiếm**! |
| **1** | **1** | Đường dây không bị ai kéo xuống cả 2 lần. | Không có thiết bị nào phản hồi. | Lỗi mất kết nối phần cứng hoặc bus bị hở mạch. |

*Bảng 15.5 – Ý nghĩa logic của cặp bit trong chu trình Search ROM.*

Quá trình này lặp lại liên tục cho trọn vẹn 64 bit, Master sẽ thu được mã ROM hoàn chỉnh của cảm biến đầu tiên. Ở lần gọi Search ROM kế tiếp, Master lần theo dấu vết các vị trí xung đột đã lưu và chuyển hướng sang nhánh $1$ tại vị trí xung đột sâu nhất (`LastDiscrepancy`), từ đó tìm ra cảm biến thứ hai. Thuật toán tiếp tục lặp lại cho đến khi toàn bộ các nhánh của cây nhị phân đều được duyệt hết. Số lần thực hiện Search ROM đúng bằng tổng số lượng cảm biến đang có mặt trên bus.

---

## 15.5 Cảm biến nhiệt độ số DS18B20

### 15.5.1 Thông số kỹ thuật đo lường cốt lõi
- **Dải nhiệt độ hoạt động:** $-55^\circ\text{C}$ đến $+125^\circ\text{C}$ (tương đương $-67^\circ\text{F}$ đến $+257^\circ\text{F}$).
- **Độ chính xác cao:** Đạt sai số tuyệt đối trong khoảng $\mathbf{\pm 0.5^\circ\text{C}}$ trong dải đo thực tế từ $-10^\circ\text{C}$ đến $+85^\circ\text{C}$ mà hoàn toàn không cần mạch vi chỉnh hay điện trở bù nhiệt bên ngoài.
- **Độ phân giải cấu hình linh hoạt:** Người dùng có thể cấu hình độ phân giải của bộ chuyển đổi ADC nhiệt độ nội vi sang các mức: **9-bit, 10-bit, 11-bit hoặc 12-bit**.
- **Điện áp hoạt động:** $3.0\text{V} - 5.5\text{V}$ (tương thích hoàn hảo với mức nguồn $3.3\text{V}$ của kit STM32F4).

---

### 15.5.2 Cấu trúc bộ nhớ nháp (Scratchpad Memory) 9 byte
Toàn bộ dữ liệu đo lường, cấu hình ngưỡng nhiệt độ báo động và cờ chức năng của DS18B20 được lưu trữ trong một mảng bộ nhớ SRAM nội bộ gồm **9 byte (Byte 0 đến Byte 8)**:

| Vị trí Byte | Tên trường thanh ghi | Kiểu dữ liệu / Định dạng | Ý nghĩa kỹ thuật chi tiết |
|:---:|:---|:---:|:---|
| **Byte 0** | **Temperature LSB** | `uint8_t` | Byte có trọng số thấp của giá trị nhiệt độ thô. |
| **Byte 1** | **Temperature MSB** | `int8_t` | Byte có trọng số cao của giá trị nhiệt độ thô (chứa bit dấu). |
| **Byte 2** | **Th Register (User Byte 1)** | `int8_t` | Ngưỡng nhiệt độ cảnh báo trên (High Alarm Trigger). |
| **Byte 3** | **Tl Register (User Byte 2)** | `int8_t` | Ngưỡng nhiệt độ cảnh báo dưới (Low Alarm Trigger). |
| **Byte 4** | **Configuration Register** | `uint8_t` | Thanh ghi cấu hình độ phân giải (chứa hai bit `R1`, `R0`). |
| **Byte 5** | Reserved | `0xFF` | Byte dự phòng nội bộ của nhà sản xuất. |
| **Byte 6** | Reserved | `0x0C` | Byte dự phòng nội bộ của nhà sản xuất. |
| **Byte 7** | Reserved | `0x10` | Byte dự phòng nội bộ của nhà sản xuất. |
| **Byte 8** | **CRC Byte** | `uint8_t` | Mã kiểm tra CRC8 tính toán từ 8 byte đứng trước (Byte 0 đến Byte 7). |

*Bảng 15.6 – Cấu trúc bản đồ ô nhớ Scratchpad của vi mạch DS18B20.*

---

### 15.5.3 Thanh ghi cấu hình và Thời gian biến đổi nhiệt độ ADC

Thanh ghi cấu hình (Byte 4 trong Scratchpad) cho phép lập trình viên đánh đổi giữa **độ phân giải đo lường** và **tốc độ chuyển đổi ADC**:

```
Bit 7    Bit 6    Bit 5    Bit 4    Bit 3    Bit 2    Bit 1    Bit 0
┌──────┬────────┬────────┬────────┬────────┬────────┬────────┬──────┐
│  0   │   R1   │   R0   │   1    │   1    │   1    │   1    │  1   │
└──────┴────────┴────────┴────────┴────────┴────────┴────────┴──────┘
```

| Độ phân giải | Bit `R1` | Bit `R0` | Giá trị Byte 4 (Hex) | Bước nhảy nhiệt độ nhỏ nhất | Thời gian biến đổi tối đa ($t_ {\text{CONV}}$) |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **9-bit** | 0 | 0 | `0x1F` | $0.5^\circ\text{C}$ ($1/2^\circ\text{C}$) | **$93.75\text{ ms}$** |
| **10-bit**| 0 | 1 | `0x3F` | $0.25^\circ\text{C}$ ($1/4^\circ\text{C}$) | **$187.5\text{ ms}$** |
| **11-bit**| 1 | 0 | `0x5F` | $0.125^\circ\text{C}$ ($1/8^\circ\text{C}$) | **$375.0\text{ ms}$** |
| **12-bit** *(Mặc định)*| 1 | 1 | `0x7F` | $\mathbf{0.0625^\circ\text{C}}$ ($1/16^\circ\text{C}$) | **$750.0\text{ ms}$** |

*Bảng 15.7 – Bảng thông số độ phân giải và thời gian biến đổi nhiệt độ của DS18B20.*

---

### 15.5.4 Danh mục các mã lệnh chức năng điều khiển DS18B20

Sau khi phát lệnh ROM (ví dụ `Skip ROM 0xCC` hoặc `Match ROM 0x55`), Master phát tiếp một byte mã lệnh chức năng chuyên biệt cho DS18B20:

| Tên mã lệnh | Mã Hex | Ý nghĩa & Quy trình hoạt động của phần cứng |
|:---|:---:|:---|
| **Convert T** | `0x44` | Khởi động chu trình đo và chuyển đổi nhiệt độ ADC. Nếu dùng nguồn ngoài, cảm biến sẽ kéo bus xuống 0 khi đang đo và nhả lên 1 khi đo xong. |
| **Read Scratchpad** | `0xBE` | Master đọc tuần tự tối đa 9 byte từ bộ nhớ nháp Scratchpad (bắt đầu từ Byte 0 đến Byte 8). |
| **Write Scratchpad**| `0x4E` | Master ghi 3 byte liên tiếp vào Scratchpad: Byte 2 ($TH$), Byte 3 ($TL$) và Byte 4 (Thanh ghi cấu hình độ phân giải). |
| **Copy Scratchpad** | `0x48` | Sao chép giá trị của $TH, TL$ và thanh ghi cấu hình từ SRAM sang lưu trữ bất biến trong bộ nhớ EEPROM của cảm biến (mất khoảng $10\text{ ms}$). |
| **Recall E²** | `0xB8` | Tải lại các giá trị $TH, TL$ và cấu hình từ bộ nhớ EEPROM nạp ngược trở lại Scratchpad SRAM. |
| **Read Power Supply**| `0xB4` | Master phát xung đọc để xác định cảm biến đang dùng nguồn ngoài (trả về bit 1) hay nguồn ký sinh (trả về bit 0). |

*Bảng 15.8 – Các mã lệnh chức năng của cảm biến nhiệt độ DS18B20.*

---

### 15.5.5 Công thức toán học tính nhiệt độ từ giá trị thô (Raw Temperature)

Hai byte đầu tiên đọc về từ Scratchpad (Byte 0: LSB và Byte 1: MSB) ghép lại thành một **số nguyên có dấu 16-bit (`int16_t`)** theo định dạng bù hai (Two's Complement), trong đó trọng số của bit thấp nhất tương ứng với **$1/16^\circ\text{C} = 0.0625^\circ\text{C}$**:

```c
int16_t raw_temp = (int16_t)((scratchpad[1] << 8) | scratchpad[0]);
```

**Công thức quy đổi sang độ C:**
$$T\ (^\circ\text{C}) = \frac{\text{raw-temp}}{16.0} = \text{raw-temp} \times 0.0625$$

Để tối ưu hóa tốc độ xử lý số nguyên trong vi điều khiển và loại bỏ chi phí tính toán dấu phẩy động (Floating-point), thuật toán chuyển đổi sang đơn vị **phần trăm độ C ($0.01^\circ\text{C}$)** được áp dụng:
$$\text{temp-centi} = \frac{\text{raw-temp} \times 100}{16}$$

| Nhiệt độ thực tế ($^\circ\text{C}$) | Giá trị thanh ghi nhị phân (16-bit) | Giá trị Hexadecimal (`raw_temp`) |
|:---:|:---:|:---:|
| **$+125.0000^\circ\text{C}$** | `0000 0111 1101 0000` | `0x07D0` |
| **$+85.0000^\circ\text{C}$** *(Mặc định sau Reset)* | `0000 0101 0101 0000` | **`0x0550`** |
| **$+25.0625^\circ\text{C}$** | `0000 0001 1001 0001` | `0x0191` |
| **$+0.5000^\circ\text{C}$** | `0000 0000 0000 1000` | `0x0008` |
| **$0.0000^\circ\text{C}$** | `0000 0000 0000 0000` | `0x0000` |
| **$-0.5000^\circ\text{C}$** | `1111 1111 1111 1000` | `0xFFF8` |
| **$-25.0000^\circ\text{C}$** | `1111 1110 0111 0000` | `0xFE70` |
| **$-55.0000^\circ\text{C}$** | `1111 1100 1001 0000` | `0xFC90` |

*Bảng 15.9 – Bảng quy đổi các giá trị nhiệt độ mẫu theo định dạng số nguyên 16-bit của DS18B20.*

> [!CAUTION] **LỖI KINH ĐIỂN: TẠI SAO ĐỌC CẢM BIẾN LUÔN RA ĐÚNG 85°C?**
> Giá trị `0x0550` (tương ứng với đúng $+85^\circ\text{C}$) là **giá trị mặc định được ghi sẵn trong thanh ghi nhiệt độ của DS18B20 ngay sau khi vừa cấp nguồn**. Nếu chương trình của bạn liên tục đọc ra kết quả $85^\circ\text{C}$, điều đó có nghĩa là:
> 1. Bạn **chưa từng gửi lệnh Convert T (`0x44`)** trước khi đọc bộ nhớ nháp Scratchpad.
> 2. Hoặc bạn đã gửi lệnh `0x44` nhưng **không chờ đủ thời gian chuyển đổi** ($750\text{ ms}$ ở 12-bit) mà đã vội vàng gửi lệnh đọc `Read Scratchpad (0xBE)`. Lúc này bộ ADC chưa đo xong, và cảm biến sẽ trả về giá trị lưu trữ ban đầu lúc mới khởi động là $85^\circ\text{C}$!

---

## 15.6 Chiến lược hiện thực hóa 1-Wire trên STM32F407

Vi điều khiển STM32F407 không hỗ trợ khối ngoại vi phần cứng 1-Wire. Kỹ sư nhúng có ba giải pháp công nghệ:

| Phương án thiết kế | Cơ chế hoạt động kỹ thuật | Ưu điểm nổi bật | Hạn chế & Thách thức |
|:---|:---|:---|:---|
| **Phương án 1: GPIO Open-Drain + Timer Delay $\mu\text{s}$** *(Quy chuẩn giáo trình)* | Chân GPIO cấu hình ngõ ra cực máng hở; Timer cơ bản (TIM6) chạy ở tần số $1\text{ MHz}$ ($1\ \mu\text{s}/\text{tick}$) làm time-base tạo trễ micro-giây. | Trực quan, bám sát giản đồ giao thức, dễ chuyển đổi mã nguồn giữa Bare-metal và HAL. | Chiếm dụng chu kỳ CPU trong vòng lặp chờ; cần cơ chế khóa ngắt ngắn hạn. |
| **Phương án 2: Mẹo ngoại vi USART Half-Duplex** | Cấu hình USART ở chế độ 1 dây nửa song công (`HDSEL = 1`): Chạy baud 9600 để phát xung Reset (`0xF0`), đổi sang baud 115200 để truyền nhận từng bit 1-Wire (`0xFF`/`0x00`). | Khe thời gian do phần cứng USART đảm bảo tuyệt đối, không sợ bị trễ ngắt. | Cần chuyển đổi tốc độ Baud liên tục; không linh hoạt khi kết nối đa Slave trên dây dài. |
| **Phương án 3: Timer Input Capture / PWM DMA** | Sử dụng kênh Timer bắt sườn xung kết hợp luồng truyền dữ liệu DMA tự động. | Không chiếm CPU, độ chính xác phần cứng. | Thuật toán phức tạp vượt quá yêu cầu học phần cơ sở. |

**Quy chuẩn kiến trúc phần mềm phân tầng (Two-Layer Software Architecture):**
Để mã nguồn vừa tối ưu hiệu năng vừa dễ bảo trì, phần mềm được thiết kế phân chia thành hai tầng rõ rệt:
1. **Lớp vật lý (Hardware Abstraction / PHY Layer):** Chỉ bao gồm 4 hàm thao tác chân cơ bản: `ow_low()` (kéo mass), `ow_release()` (thả nổi), `ow_read()` (đọc mức logic chân) và `delay_us()` (trễ micro-giây).
2. **Lớp giao thức và ứng dụng (Protocol & Device Layer):** Bao gồm toàn bộ các hàm xử lý logic cấp cao: `OW_Reset()`, ghi/đọc bit, ghi/đọc byte, thuật toán tính `OW_CRC8()`, hàm duyệt cây `OW_Search()` và hàm đọc cảm biến `DS18B20_ReadRaw()`. Tầng giao thức này **hoàn toàn độc lập với phần cứng** và dùng chung 100% cho cả Bare-metal lẫn HAL!

Chân tín hiệu quy chuẩn cho 1-Wire trong giáo trình: **Chân `PB0` trên cổng GPIOB**.

---

## 15.7 Lớp vật lý bằng thanh ghi Bare-metal (CMSIS)

### 15.7.1 Cấu hình Timer cơ bản TIM6 tạo xung nhịp trễ micro-giây ($1\ \mu\text{s}/\text{tick}$)
Trên STM32F407, khối Timer TIM6 nằm trên bus APB1. Với cấu hình Clock Tree chuẩn của giáo trình ($HCLK = 168\text{ MHz}$, $PCLK1 = 42\text{ MHz}$ chia 4), bộ nhân đôi tần số tự động của Timer sẽ cấp cho TIM6 xung nhịp đầu vào là **$84\text{ MHz}$**.

Để bộ đếm `TIM6->CNT` tăng đúng 1 đơn vị sau mỗi $1\ \mu\text{s}$ (tần số đếm $1\text{ MHz}$):
$$\text{PSC} = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 84 - 1 = 83$$

```c
#include "stm32f4xx.h"

/* Khởi tạo khối Timer TIM6 làm bộ tạo trễ micro-giây */
void Delay_Timer_Init(void)
{
    /* 1. Cấp xung nhịp hoạt động cho khối TIM6 trên bus APB1 */
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;

    /* 2. Cấu hình bộ chia tần Prescaler để đạt tần số đếm 1 MHz (1 tick = 1 micro-giây) */
    TIM6->PSC = 84 - 1;

    /* 3. Đặt chu kỳ tự nạp cực đại 16-bit (tối đa trễ được 65535 micro-giây) */
    TIM6->ARR = 0xFFFF;

    /* 4. Kích hoạt sự kiện cập nhật để nạp giá trị PSC vào thanh ghi đệm bóng */
    TIM6->EGR = TIM_EGR_UG;

    /* 5. Cho phép bộ đếm TIM6 bắt đầu chạy tự do */
    TIM6->CR1 |= TIM_CR1_CEN;
}

/* Hàm tạo độ trễ chính xác theo đơn vị micro-giây */
static inline void delay_us(uint16_t us)
{
    TIM6->CNT = 0;
    while (TIM6->CNT < us) {
        /* Chờ cho đến khi bộ đếm đạt đủ số tick micro-giây yêu cầu */
    }
}
```

---

### 15.7.2 Cấu hình chân GPIO PB0 ở chế độ cực máng để hở (Open-Drain)

```c
#define OW_PORT   GPIOB
#define OW_PIN    0U

void OW_GPIO_Baremetal_Init(void)
{
    /* 1. Cấp xung nhịp bus AHB1 cho cổng GPIOB */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;

    /* 2. Đặt mức Cao (thả đường dây) TRƯỚC KHI chuyển chế độ chân */
    OW_PORT->BSRR = (1U << OW_PIN);

    /* 3. Cấu hình PB0: Chế độ General Purpose Output (MODER = 01b) */
    OW_PORT->MODER &= ~(3U << (OW_PIN * 2));
    OW_PORT->MODER |=  (1U << (OW_PIN * 2));

    /* 4. Cấu hình loại ngõ ra: CỰC MÁNG ĐỂ HỞ (OTYPER = 1: Open-Drain) */
    OW_PORT->OTYPER |= (1U << OW_PIN);

    /* 5. Cấu hình tốc độ chuyển mạch cao (OSPEEDR = 10b: High Speed) */
    OW_PORT->OSPEEDR &= ~(3U << (OW_PIN * 2));
    OW_PORT->OSPEEDR |=  (2U << (OW_PIN * 2));

    /* 6. Trở kéo nội: Không kéo (PUPDR = 00b: No Pull vì đã có trở ngoài 4.7k) */
    OW_PORT->PUPDR &= ~(3U << (OW_PIN * 2));
}

/* Các hàm thao tác phần cứng cấp thấp (Low-Level Primitives) */
static inline void ow_low(void) {
    /* Kéo PB0 xuống mức 0V qua phần Reset của thanh ghi BSRR */
    OW_PORT->BSRR = (1U << (OW_PIN + 16));
}

static inline void ow_release(void) {
    /* Thả PB0 nổi lên mức Cao (do trở kéo ngoài) qua phần Set của BSRR */
    OW_PORT->BSRR = (1U << OW_PIN);
}

static inline uint8_t ow_read(void) {
    /* Đọc trực tiếp mức logic thực tế trên đường dây thông qua thanh ghi IDR */
    return (uint8_t)((OW_PORT->IDR >> OW_PIN) & 1U);
}
```

---

## 15.8 Lớp giao thức 1-Wire dùng chung (Protocol Layer)

### 15.8.1 Cơ chế bảo vệ khe thời gian bằng kỹ thuật khóa ngắt (Atomic Critical Section)

Vì các khe thời gian của 1-Wire rất ngắn (đặc biệt là khe đọc bit: Master chỉ có vỏn vẹn **$15\ \mu\text{s}$** để lấy mẫu kể từ cạnh xuống), nếu một ngắt hệ thống (như ngắt `SysTick` chu kỳ 1 ms hoặc ngắt UART) xen ngang đúng thời điểm này, chương trình sẽ bị trễ hàng chục micro-giây, dẫn đến đọc sai toàn bộ bit dữ liệu.

Giải pháp chuẩn mực là bao bọc các khe thời gian bằng cặp hàm lưu/khôi phục thanh ghi trạng thái ngắt `PRIMASK`:

```c
static inline uint32_t ow_enter_critical(void)
{
    uint32_t primask = __get_PRIMASK(); /* Lưu lại trạng thái ngắt hiện thời của CPU */
    __disable_irq();                    /* Tạm thời vô hiệu hóa toàn bộ ngắt */
    return primask;                     /* Trả về trạng thái cũ */
}

static inline void ow_exit_critical(uint32_t primask)
{
    __set_PRIMASK(primask);             /* Khôi phục lại trạng thái ngắt ban đầu */
}
```

---

### 15.8.2 Triển khai hàm Reset, Ghi bit và Đọc bit

```c
/**
 * @brief  Phát xung Reset và kiểm tra xung nhận diện Presence từ Slave.
 * @retval 1: Có thiết bị phản hồi; 0: Không có thiết bị trên bus.
 */
uint8_t OW_Reset(void)
{
    uint8_t presence = 0;
    
    uint32_t mask = ow_enter_critical();
    ow_low();
    delay_us(480);             /* Phát xung Reset kéo dài 480 micro-giây */
    ow_release();
    delay_us(70);              /* Chờ 70 micro-giây để Slave kéo xung Presence */
    
    if (ow_read() == 0) {
        presence = 1;          /* Slave đã kéo thấp đường dây -> Có mặt */
    }
    ow_exit_critical(mask);
    
    delay_us(410);             /* Chờ hết thời gian phục hồi của khung Reset (tổng 960 us) */
    return presence;
}

/**
 * @brief Ghi 1 bit dữ liệu ra bus 1-Wire.
 */
void OW_WriteBit(uint8_t bit_val)
{
    uint32_t mask = ow_enter_critical();
    ow_low();
    if (bit_val) {
        /* Ghi bit 1: Kéo thấp cực ngắn 6 us rồi thả nổi */
        delay_us(6);
        ow_release();
        delay_us(64);
    } else {
        /* Ghi bit 0: Giữ thấp suốt 60 us rồi thả nổi */
        delay_us(60);
        ow_release();
        delay_us(10);
    }
    ow_exit_critical(mask);
}

/**
 * @brief Đọc 1 bit dữ liệu từ bus 1-Wire.
 */
uint8_t OW_ReadBit(void)
{
    uint8_t bit_val = 0;
    uint32_t mask = ow_enter_critical();
    
    ow_low();
    delay_us(6);               /* Kéo thấp 6 us khởi động khe đọc */
    ow_release();
    delay_us(9);               /* Chờ 9 us (tổng thời gian từ cạnh xuống là 15 us) */
    
    bit_val = ow_read();       /* BẮT MẪU ĐƯỜNG DÂY TRONG CỬA SỔ AN TOÀN */
    delay_us(55);              /* Chờ hết chu kỳ khe thời gian 70 us */
    
    ow_exit_critical(mask);
    return bit_val;
}
```

---

### 15.8.3 Hàm truyền nhận Byte (LSB First) và Hàm tính CRC8

```c
/**
 * @brief Ghi 1 byte dữ liệu ra bus 1-Wire (truyền LSB trước).
 */
void OW_WriteByte(uint8_t byte_val)
{
    for (uint8_t i = 0; i < 8; i++) {
        OW_WriteBit(byte_val & 0x01U);
        byte_val >>= 1;
    }
}

/**
 * @brief Đọc 1 byte dữ liệu từ bus 1-Wire (nhận LSB trước).
 */
uint8_t OW_ReadByte(void)
{
    uint8_t byte_val = 0;
    for (uint8_t i = 0; i < 8; i++) {
        if (OW_ReadBit()) {
            byte_val |= (uint8_t)(1U << i);
        }
    }
    return byte_val;
}

/**
 * @brief  Tính toán mã kiểm tra CRC8 Dallas/Maxim (đa thức x^8 + x^5 + x^4 + 1).
 * @param  pData: Con trỏ trỏ tới mảng dữ liệu cần tính CRC.
 * @param  len: Số byte dữ liệu.
 * @retval Giá trị mã CRC8. Nếu tính trên toàn mảng có kèm byte CRC ở cuối, kết quả đúng là 0.
 */
uint8_t OW_CRC8(const uint8_t *pData, uint8_t len)
{
    uint8_t crc = 0;
    while (len--) {
        uint8_t in_byte = *pData++;
        for (uint8_t i = 0; i < 8; i++) {
            uint8_t mix = (crc ^ in_byte) & 0x01U;
            crc >>= 1;
            if (mix) {
                crc ^= 0x8CU; /* Đa thức đảo 0x8C */
            }
            in_byte >>= 1;
        }
    }
    return crc;
}
```

---

### 15.8.4 Hàm chọn đích Match ROM và Thuật toán tìm kiếm Search ROM

```c
/**
 * @brief Gửi lệnh Match ROM (0x55) kèm 8 byte địa chỉ định danh để chọn duy nhất 1 cảm biến.
 */
void OW_MatchROM(const uint8_t rom[8])
{
    OW_WriteByte(0x55); /* Lệnh Match ROM */
    for (uint8_t i = 0; i < 8; i++) {
        OW_WriteByte(rom[i]);
    }
}

/* Các biến trạng thái toàn cục duy trì tiến trình tìm kiếm cây nhị phân */
static uint8_t  Found_ROM_NO[8];
static int      LastDiscrepancy_Marker;
static uint8_t  LastDevice_Flag;

void OW_Search_Reset(void)
{
    LastDiscrepancy_Marker = 0;
    LastDevice_Flag        = 0;
}

/**
 * @brief  Tìm kiếm cảm biến kế tiếp trên bus.
 * @param  new_rom: Con trỏ mảng 8 byte lưu mã ROM của cảm biến vừa tìm thấy.
 * @retval 1: Tìm thấy 1 cảm biến mới; 0: Đã quét hết toàn bộ thiết bị trên bus hoặc lỗi.
 */
uint8_t OW_Search_Next(uint8_t new_rom[8])
{
    int      id_bit_number = 1, last_zero = 0, rom_byte_number = 0;
    uint8_t  rom_byte_mask = 1, search_result = 0;
    uint8_t  id_bit, cmp_id_bit, search_direction;

    if (!LastDevice_Flag)
    {
        if (!OW_Reset()) {
            OW_Search_Reset();
            return 0;
        }

        OW_WriteByte(0xF0); /* Phát lệnh Search ROM */

        do {
            id_bit     = OW_ReadBit();
            cmp_id_bit = OW_ReadBit();

            /* Cả hai bit đều bằng 1 -> Không có thiết bị nào đáp ứng */
            if (id_bit && cmp_id_bit) {
                break;
            }

            if (id_bit != cmp_id_bit) {
                /* Tất cả các thiết bị đều có cùng giá trị bit */
                search_direction = id_bit;
            } else {
                /* Phát hiện xung đột (Collision) */
                if (id_bit_number < LastDiscrepancy_Marker) {
                    search_direction = ((Found_ROM_NO[rom_byte_number] & rom_byte_mask) > 0);
                } else {
                    search_direction = (id_bit_number == LastDiscrepancy_Marker);
                }
                if (search_direction == 0) {
                    last_zero = id_bit_number;
                }
            }

            if (search_direction) {
                Found_ROM_NO[rom_byte_number] |= rom_byte_mask;
            } else {
                Found_ROM_NO[rom_byte_number] &= (uint8_t)~rom_byte_mask;
            }

            /* Phát bit chọn hướng ra dây để loại bỏ các Slave thuộc nhánh đối lập */
            OW_WriteBit(search_direction);

            id_bit_number++;
            rom_byte_mask <<= 1;
            if (rom_byte_mask == 0) {
                rom_byte_number++;
                rom_byte_mask = 1;
            }
        } while (rom_byte_number < 8);

        if (id_bit_number > 64) {
            LastDiscrepancy_Marker = last_zero;
            if (LastDiscrepancy_Marker == 0) {
                LastDevice_Flag = 1; /* Đã quét trọn vẹn toàn bộ nhánh cây */
            }
            search_result = 1;
        }
    }

    if (!search_result || Found_ROM_NO[0] == 0 || OW_CRC8(Found_ROM_NO, 8) != 0) {
        OW_Search_Reset();
        search_result = 0;
    } else {
        for (uint8_t i = 0; i < 8; i++) {
            new_rom[i] = Found_ROM_NO[i];
        }
    }

    return search_result;
}
```

---

### 15.8.5 Hàm đọc nhiệt độ cảm biến DS18B20 hoàn chỉnh

```c
/* Mã trạng thái trả về của hàm đọc nhiệt độ */
#define DS18B20_OK                0
#define DS18B20_ERR_NO_DEVICE   (-1)
#define DS18B20_ERR_CRC_FAILED  (-2)
#define DS18B20_ERR_TIMEOUT     (-3)

/**
 * @brief  Kích hoạt đo và đọc giá trị nhiệt độ thô từ DS18B20 (chế độ 1 cảm biến Skip ROM).
 * @param  pRawTemp: Con trỏ biến lưu trữ giá trị nhiệt độ thô 16-bit (`int16_t`).
 * @retval Mã lỗi (DS18B20_OK nếu thành công).
 */
int DS18B20_ReadSingle_Raw(int16_t *pRawTemp)
{
    uint8_t scratchpad[9];
    uint32_t timeout_counter;

    /* BƯỚC 1: Khởi động giao dịch và phát lệnh Convert T */
    if (!OW_Reset()) {
        return DS18B20_ERR_NO_DEVICE;
    }
    OW_WriteByte(0xCC); /* Skip ROM: Phát cho toàn bus */
    OW_WriteByte(0x44); /* Convert T: Bắt đầu đo ADC nhiệt độ */

    /* BƯỚC 2: Thăm dò (Polling) chờ cảm biến hoàn tất biến đổi (chỉ dùng với nguồn ngoài) */
    timeout_counter = 12000; /* 12000 x 70 us ≈ 840 ms (vượt ngưỡng max 750 ms) */
    while (!OW_ReadBit()) {
        if (--timeout_counter == 0) {
            return DS18B20_ERR_TIMEOUT;
        }
    }

    /* BƯỚC 3: Khởi động giao dịch mới để đọc Scratchpad */
    if (!OW_Reset()) {
        return DS18B20_ERR_NO_DEVICE;
    }
    OW_WriteByte(0xCC); /* Skip ROM */
    OW_WriteByte(0xBE); /* Read Scratchpad */

    /* Đọc đủ 9 byte từ bộ nhớ nháp của DS18B20 */
    for (uint8_t i = 0; i < 9; i++) {
        scratchpad[i] = OW_ReadByte();
    }

    /* BƯỚC 4: Kiểm tra tính toàn vẹn dữ liệu bằng CRC8 */
    if (OW_CRC8(scratchpad, 9) != 0) {
        return DS18B20_ERR_CRC_FAILED; /* Dữ liệu bị nhiễu sai lệch */
    }

    /* BƯỚC 5: Đóng gói giá trị số nguyên có dấu 16-bit */
    *pRawTemp = (int16_t)((scratchpad[1] << 8) | scratchpad[0]);
    return DS18B20_OK;
}

/**
 * @brief Hàm tiện ích quy đổi từ raw sang nhiệt độ số thực Float (°C).
 */
float DS18B20_RawToFloat(int16_t raw)
{
    return (float)raw * 0.0625f;
}
```

---

## 15.9 Lập trình 1-Wire với Thư viện chuẩn STM32Cube HAL

### 15.9.1 Bảng tra cứu tổng hợp các hàm API HAL và Macro phục vụ 1-Wire

Bảng 15.10 hệ thống hóa các hàm API và macro của STM32Cube HAL được sử dụng để xây dựng lớp vật lý cho bus 1-Wire theo chuẩn 6 cột:

###### Bảng 15.10: Bảng tra cứu các hàm và macro HAL hỗ trợ hiện thực 1-Wire trên STM32F4
| Hàm API / Macro HAL | Việc làm / Chức năng | Tham số chính | Kiểu trả về | Tương đương Bare-metal | Lưu ý / Lỗi thường gặp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `HAL_GPIO_Init()` | Cấu hình chân GPIO ở chế độ Open-Drain | `GPIO_TypeDef *GPIOx, GPIO_InitTypeDef *init` | `void` | Ghi `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR` | Bắt buộc chọn `GPIO_MODE_OUTPUT_OD` và `GPIO_NOPULL`. |
| `HAL_GPIO_WritePin()` | Kéo thấp hoặc thả nổi đường dây 1-Wire | `GPIOx, GPIO_Pin, PinState` | `void` | Ghi `BSRR` (Set hoặc Reset) | Ghi `PIN_RESET` để kéo 0V (`ow_low`); ghi `PIN_SET` để thả nổi (`ow_release`). |
| `HAL_GPIO_ReadPin()` | Đọc mức điện áp logic trên đường dây dữ liệu | `GPIOx, GPIO_Pin` | `GPIO_PinState` | Đọc trường bit trong `IDR` | Ở chế độ Open-Drain, đọc chân khi đang ghi mức 1 sẽ phản ánh đúng mức do Slave kéo. |
| `HAL_TIM_Base_Init()` | Khởi tạo khối tạo cơ sở thời gian Timer TIM6 | `TIM_HandleTypeDef *htim` | `HAL_StatusTypeDef` | Ghi `PSC`, `ARR`, `CR1` | Phải bật clock TIM6 trong `MspInit` trước khi gọi hàm này. |
| `HAL_TIM_Base_Start()` | Bắt đầu cho bộ đếm Timer chạy tự do | `TIM_HandleTypeDef *htim` | `HAL_StatusTypeDef` | Đặt bit `CEN` trong `CR1` | Khởi động bộ đếm mà không kích hoạt ngắt phần cứng. |
| `__HAL_TIM_SET_COUNTER()` | Đặt lại giá trị bộ đếm Timer về 0 | `__HANDLE__, __COUNTER__` | `void` | `TIMx->CNT = val` | Dùng để reset bộ đếm ngay trước vòng lặp trễ micro-giây. |
| `__HAL_TIM_GET_COUNTER()` | Đọc giá trị hiện tại của bộ đếm Timer | `__HANDLE__` | `uint32_t` | Đọc `TIMx->CNT` | Dùng trong điều kiện vòng lặp `while(CNT < us)`. |
| `__HAL_RCC_GPIOB_CLK_ENABLE()`| Cấp xung nhịp cho cổng GPIOB | Không có | `void` | Đặt bit trong `RCC->AHB1ENR` | Phải gọi trước khi thao tác trên bất kỳ chân GPIO cổng B nào. |
| `__HAL_RCC_TIM6_CLK_ENABLE()` | Cấp xung nhịp cho bộ định thời TIM6 | Không có | `void` | Đặt bit trong `RCC->APB1ENR` | Bắt buộc để bộ định thời có thể đếm thời gian. |
| `HAL_Delay()` | Tạo trễ chặn mili-giây (Dựa vào SysTick) | `uint32_t Delay` | `void` | Thăm dò biến đếm `uwTick` | **TUYỆT ĐỐI KHÔNG DÙNG cho khe thời gian $\mu\text{s}$ 1-Wire**; chỉ dùng cho trễ lớn chu kỳ đọc (1s). |

---

### 15.9.2 Hiện thực Lớp vật lý (PHY Layer) bằng thư viện HAL

```c
#include "main.h"

extern TIM_HandleTypeDef htim6;

#define OW_PORT   GPIOB
#define OW_PIN    GPIO_PIN_0

void OW_HAL_Init(void)
{
    GPIO_InitTypeDef GPIO_InitStruct = {0};

    /* 1. Bật xung nhịp cho GPIOB và TIM6 */
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_TIM6_CLK_ENABLE();

    /* 2. Thả nổi đường dây trước khi khởi tạo */
    HAL_GPIO_WritePin(OW_PORT, OW_PIN, GPIO_PIN_SET);

    /* 3. Cấu hình PB0: Ngõ ra cực máng hở Open-Drain, tốc độ cao, không kéo nội */
    GPIO_InitStruct.Pin   = OW_PIN;
    GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_OD;
    GPIO_InitStruct.Pull  = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
    HAL_GPIO_Init(OW_PORT, &GPIO_InitStruct);

    /* 4. Cấu hình TIM6 đếm 1 micro-giây/tick (APB1 = 42 MHz -> Timer clock 84 MHz) */
    htim6.Instance               = TIM6;
    htim6.Init.Prescaler         = 84 - 1;
    htim6.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim6.Init.Period            = 0xFFFF;
    htim6.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    HAL_TIM_Base_Init(&htim6);
    HAL_TIM_Base_Start(&htim6);
}

/* Các hàm nguyên thủy lớp vật lý thay thế tương thích hoàn toàn */
static inline void delay_us(uint16_t us) {
    __HAL_TIM_SET_COUNTER(&htim6, 0);
    while (__HAL_TIM_GET_COUNTER(&htim6) < us) { }
}

static inline void ow_low(void) {
    HAL_GPIO_WritePin(OW_PORT, OW_PIN, GPIO_PIN_RESET);
}

static inline void ow_release(void) {
    HAL_GPIO_WritePin(OW_PORT, OW_PIN, GPIO_PIN_SET);
}

static inline uint8_t ow_read(void) {
    return (HAL_GPIO_ReadPin(OW_PORT, OW_PIN) == GPIO_PIN_SET) ? 1U : 0U;
}
```

Ví dụ triển khai luồng chính đọc nhiệt độ định kỳ 1 giây trong `main.c`:

```c
int main(void)
{
    HAL_Init();
    SystemClock_Config(); /* Cấu hình xung hệ thống 168 MHz */
    OW_HAL_Init();

    int16_t raw_temperature = 0;

    while (1)
    {
        int status = DS18B20_ReadSingle_Raw(&raw_temperature);
        if (status == DS18B20_OK)
        {
            float temp_c = DS18B20_RawToFloat(raw_temperature);
            /* Xuất nhiệt độ temp_c lên màn hình OLED, UART Console hoặc LCD */
            (void)temp_c; 
        }
        else if (status == DS18B20_ERR_NO_DEVICE)
        {
            /* Cảnh báo: Mất kết nối cảm biến DS18B20 */
        }
        else if (status == DS18B20_ERR_CRC_FAILED)
        {
            /* Cảnh báo: Lỗi sai mã kiểm tra CRC8 do nhiễu */
        }

        HAL_Delay(1000); /* Chu kỳ đo 1 giây */
    }
}
```

---

## 15.10 Xử lý lỗi và Gỡ rối chuyên sâu (Troubleshooting Table)

Bảng 15.11 tổng hợp 10 lỗi thường gặp kinh điển nhất trong kỹ thuật triển khai giao tiếp 1-Wire trên STM32F4, phân tích cơ chế vật lý gốc rễ và đưa ra giải pháp triệt để:

###### Bảng 15.11: 10 lỗi thường gặp kinh điển khi lập trình 1-Wire trên STM32F4
| STT | Hiện tượng lỗi thực tế | Nguyên nhân cơ chế gốc rễ | Giải pháp khắc phục triệt để |
|:---:|:---|:---|:---|
| **1** | **`OW_Reset()` luôn trả về 0 (Không phát hiện sự có mặt của thiết bị)** | 1. Quên hàn điện trở kéo lên ngoài $4.7\text{ k}\Omega$.<br>2. Đấu nối ngược chân cảm biến (nhầm chân `VDD` và `GND` khiến cảm biến bị nóng ran).<br>3. Chưa cấp nguồn nuôi hoặc chân GPIO chọn sai cổng. | Dùng đồng hồ đo điện áp trên chân `DQ`: khi rảnh rỗi điện áp bắt buộc phải là **$3.3\text{V}$**. Kiểm tra kỹ sơ đồ chân theo mặt vát lưng phẳng của vỏ TO-92 (Chân 1: GND, Chân 2: DQ, Chân 3: VDD). |
| **2** | **Đọc thanh ghi luôn nhận được đúng giá trị 85°C (`0x0550`)** | 1. Chưa gửi lệnh `Convert T (0x44)`.<br>2. Đọc Scratchpad quá sớm khi cảm biến chưa kịp hoàn tất chu trình biến đổi ADC ($750\text{ ms}$ ở 12-bit). Cảm biến trả về giá trị mặc định lúc Reset. | Luôn gửi lệnh `0x44`, sau đó thực hiện vòng lặp thăm dò `while(!OW_ReadBit())` hoặc bổ sung trễ `HAL_Delay(750)` trước khi phát lệnh đọc `Read Scratchpad (0xBE)`. |
| **3** | **Thỉnh thoảng hàm trả về lỗi `DS18B20_ERR_CRC_FAILED`** | Một ngắt ngoại vi (SysTick, ngắt UART, ngắt Timer) xen ngang đúng thời điểm Master đang thực hiện khe đọc bit, làm méo độ rộng xung và lấy mẫu trễ quá $15\ \mu\text{s}$. | Bắt buộc bọc các hàm thao tác bit bằng khối khóa ngắt vi sai: `uint32_t m = ow_enter_critical(); ... ow_exit_critical(m);`. |
| **4** | **Đọc dữ liệu về luôn bằng `0xFF` (`-0.0625°C`)** | Đường dây `DQ` bị hở mạch, lỏng dây cắm Breadboard, hoặc cảm biến bị ngắt mạch khỏi bus. Master chỉ đọc thấy điện áp kéo lên của điện trở. | Kiểm tra lại dây cáp tín hiệu, kiểm tra tiếp xúc của hàng rào cắm header. |
| **5** | **Đọc dữ liệu về luôn bằng `0x00` (`0.0000°C`)** | Đường dây `DQ` bị chạm chập đoản mạch xuống Mass (GND), hoặc chân GPIO của STM32 bị hỏng transistor nội. | Rút cảm biến ra và đo điện trở giữa chân `DQ` và `GND` (không được phép thông mạch). |
| **6** | **Treo vô tận trong hàm `delay_us()`** | Chưa cấp xung nhịp cho ngoại vi TIM6 (`__HAL_RCC_TIM6_CLK_ENABLE()`), hoặc chưa gọi hàm `HAL_TIM_Base_Start()`. Thanh ghi `TIM6->CNT` không tăng giá trị. | Đảm bảo gọi `Delay_Timer_Init()` trước khi thực hiện bất kỳ lệnh 1-Wire nào; kiểm tra thanh ghi `RCC->APB1ENR` xem bit `TIM6EN` đã bật lên 1 chưa. |
| **7** | **Mắc nhiều cảm biến song song nhưng chỉ đọc được 1 con** | Sử dụng lệnh `Skip ROM (0xCC)` để đọc dữ liệu. Nhiều cảm biến cùng trả lời làm đè bẹp tín hiệu của nhau. | Dùng thuật toán `OW_Search_Next()` để quét và lưu danh sách mã ROM của từng con vào mảng; sau đó dùng lệnh `Match ROM (0x55)` để giao tiếp tuần tự với từng cảm biến riêng biệt. |
| **8** | **Nhiệt độ đọc về bị sai số nhảy thất thường khi kéo dây xa ($> 10\text{ m}$)** | Điện dung ký sinh của đường cáp dài làm chậm sườn xung lên của tín hiệu; điện trở $4.7\text{ k}\Omega$ không đủ khả năng nạp nhanh cho đường dây. | Giảm giá trị điện trở kéo lên xuống mức **$2.2\text{ k}\Omega$** hoặc **$1.8\text{ k}\Omega$**; sử dụng cáp xoắn đôi chống nhiễu (Shielded Twisted Pair - STP). |
| **9** | **Cảm biến bị reset mất cấu hình độ phân giải sau khi ngắt nguồn** | Ghi cấu hình bằng lệnh `Write Scratchpad (0x4E)` nhưng quên phát lệnh `Copy Scratchpad (0x48)`. Cấu hình chỉ nằm tạm trên RAM nên bị xóa khi mất điện. | Sau khi ghi Scratchpad, gửi tiếp lệnh `0x48` và chờ tối thiểu $10\text{ ms}$ để cảm biến sao chép cấu hình vào bộ nhớ EEPROM bất biến nội vi. |
| **10** | **Điện áp mức thấp trên đường dây quá cao ($V_ {\text{OL}} > 0.8\text{V}$)** | Cấu hình nhầm chân GPIO ở chế độ ngõ ra Push-Pull thay vì Open-Drain (`GPIO_MODE_OUTPUT_PP`), khiến chân STM32 liên tục bơm dòng đối kháng với cảm biến. | Bắt buộc phải cấu hình `GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_OD;` và `GPIO_InitStruct.Pull = GPIO_NOPULL;`. |

---

## 15.11 Tóm tắt kiến thức cốt lõi toàn chương

1. **Chuẩn 1-Wire:** Chuẩn truyền thông nối tiếp 1 dây dữ liệu duy nhất (`DQ`) cực máng hở Open-Drain với điện trở kéo lên ngoài $4.7\text{ k}\Omega$, hoạt động theo mô hình Một Master - Nhiều Slave, tốc độ chuẩn $15.4\text{ kbps}$.
2. **Mã ROM 64-bit:** Gồm Mã họ 8-bit (DS18B20 là `0x28`), Số sê-ri 48-bit và mã kiểm tra toàn vẹn CRC8 8-bit. Cho phép ghép song song không giới hạn cảm biến trên một đường dây duy nhất.
3. **Các khe thời gian nhạy cảm:** Mọi khe thời gian đều do Master khởi tạo bằng cạnh xuống: Reset/Presence ($\ge 480\ \mu\text{s}$), Ghi 1 ($6\ \mu\text{s}$ kéo thấp), Ghi 0 ($60\ \mu\text{s}$ kéo thấp) và Đọc bit (bắt buộc lấy mẫu tại $t = 15\ \mu\text{s}$). Dữ liệu truyền LSB trước.
4. **Thuật toán Search ROM (0xF0):** Khai thác tính chất dây-AND để phát hiện xung đột cặp bit (0, 0), từ đó phân nhánh cây nhị phân để tự động nhận dạng mã ROM của mọi thiết bị trên mạng.
5. **Cảm biến DS18B20:** Độ phân giải 9 đến 12-bit, đo từ $-55^\circ\text{C} \dots +125^\circ\text{C}$ (sai số $\pm 0.5^\circ\text{C}$). Dữ liệu nhiệt độ thô là số nguyên có dấu 16-bit với bước nhảy $1/16^\circ\text{C}$ ($T = \text{raw} / 16.0$). Giá trị $85^\circ\text{C}$ là giá trị mặc định lúc Reset.
6. **Chiến lược trên STM32F407:** Sử dụng chân GPIO Open-Drain (PB0) kết hợp Timer cơ bản TIM6 ($84\text{ MHz} / 84 \rightarrow 1\ \mu\text{s}/\text{tick}$) làm bộ tạo trễ micro-giây.
7. **Khóa ngắt vi sai:** Bắt buộc phải vô hiệu hóa ngắt tạm thời (`__disable_irq()`) trong các khe thời gian đọc/ghi để chống hiện tượng giật pha thời gian do ngắt hệ thống.
8. **Kiểm tra CRC8:** Luôn chạy hàm kiểm tra CRC8 trên toàn bộ 9 byte của Scratchpad để loại bỏ hoàn toàn các gói tin bị biến dạng do nhiễu môi trường.

---

## 15.12 Câu hỏi ôn tập và Bài tập tự luyện

### 15.12.1 Câu hỏi lý thuyết
1. **Câu 1:** Tại sao đường dây truyền dữ liệu của bus 1-Wire bắt buộc phải cấu hình ở chế độ cực máng để hở (Open-Drain) và cần điện trở kéo lên ngoài? Nếu vô tình cấu hình chân GPIO ở chế độ Push-Pull thì hiện tượng nguy hiểm gì sẽ xảy ra khi Slave kéo xung Presence?
2. **Câu 2:** Vẽ giản đồ thời gian minh họa chu trình Reset và bắt xung nhận diện Presence. Tại sao thời điểm tối ưu để Master đọc kiểm tra sự có mặt của thiết bị là khoảng $70\ \mu\text{s}$ sau khi nhả đường dây?
3. **Câu 3:** Phân tích sự khác biệt về mặt định thời giữa khe thời gian Ghi bit 1, Ghi bit 0 và Đọc bit. Tại sao trong khe đọc bit, Master bắt buộc phải lấy mẫu tín hiệu trong khoảng thời gian không được vượt quá $15\ \mu\text{s}$ kể từ cạnh xuống?
4. **Câu 4:** Trình bày cấu trúc chi tiết của mã định danh ROM 64-bit. Nêu ý nghĩa của mã họ (Family Code) và vai trò của byte CRC8.
5. **Câu 5:** Khi nào lập trình viên được phép sử dụng lệnh `Skip ROM (0xCC)` và khi nào bắt buộc phải sử dụng lệnh `Match ROM (0x55)`? Nêu hậu quả khi dùng lệnh `Skip ROM` kèm lệnh đọc trên mạng có nhiều cảm biến.
6. **Câu 6:** Trong thuật toán tìm kiếm Search ROM, khi Master đọc được cặp bit (`id_bit = 0, cmp_id_bit = 0`), hiện tượng gì đang diễn ra trên bus và Master giải quyết xung đột này như thế nào?
7. **Câu 7:** Tại sao khi lập trình đọc cảm biến DS18B20, nhiều sinh viên luôn nhận được kết quả nhiệt độ bằng đúng $85^\circ\text{C}$? Trình bày nguyên nhân cốt lõi và biện pháp xử lý.
8. **Câu 8:** So sánh ưu điểm và hạn chế giữa hai phương thức cấp nguồn ngoài (3 dây) và nguồn ký sinh Parasitic Power (2 dây) cho DS18B20.

### 15.12.2 Bài tập tính toán định lượng
9. **Bài 1:** Cho biết giá trị thô 16-bit đọc về từ Byte 0 và Byte 1 của Scratchpad DS18B20 lần lượt là:
   - Trường hợp A: `raw = 0x0191`
   - Trường hợp B: `raw = 0x0550`
   - Trường hợp C: `raw = 0xFFF8`
   - Trường hợp D: `raw = 0xFC90`
   Hãy tính toán giá trị nhiệt độ thực tế tương ứng theo đơn vị $^\circ\text{C}$.
10. **Bài 2:** Khi cấu hình DS18B20 ở độ phân giải 10-bit:
    - Bước nhảy nhiệt độ nhỏ nhất đạt được là bao nhiêu?
    - Thời gian biến đổi nhiệt độ tối đa của bộ ADC nội vi là bao nhiêu mili-giây?
    - Nếu Master thực hiện vòng lặp thăm dò bit bận (mỗi lần thăm dò mất $70\ \mu\text{s}$), số lần lặp tối đa cần chờ trước khi báo lỗi Timeout là bao nhiêu?
11. **Bài 3:** Tính toán thời gian lý thuyết tối thiểu để Master thực hiện hoàn tất một chu trình đo và đọc nhiệt độ của 1 cảm biến DS18B20 ở độ phân giải 12-bit (bao gồm: 1 lần Reset phát lệnh Convert T, thời gian chờ đo $750\text{ ms}$, 1 lần Reset phát lệnh Read Scratchpad, và đọc đủ 9 byte dữ liệu).
12. **Bài 4:** Ngoại vi TIM6 gắn trên bus APB1 có tần số xung nhịp cấp phát là $84\text{ MHz}$. Nếu xung nhịp bus APB1 bị giảm xuống còn $21\text{ MHz}$ (dẫn tới tần số xung Timer cấp cho TIM6 là $42\text{ MHz}$), hãy tính lại giá trị nạp vào thanh ghi `TIM6->PSC` để bộ đếm vẫn duy trì tốc độ đếm chuẩn xác $1\ \mu\text{s}/\text{tick}$.

### 15.12.3 Bài tập lập trình thực hành
13. **Bài 5:** Dựa trên lớp giao thức đã học, hãy viết hàm `int DS18B20_SetResolution(uint8_t res_bits)` cho phép cấu hình độ phân giải cảm biến linh hoạt sang 9, 10, 11 hoặc 12 bit bằng cách ghi vào Byte 4 của Scratchpad, sau đó phát lệnh `Copy Scratchpad (0x48)` để lưu vĩnh viễn vào EEPROM.
14. **Bài 6:** Viết chương trình hoàn chỉnh sử dụng thư viện STM32Cube HAL: Quét và hiển thị mã ROM 64-bit của toàn bộ các cảm biến DS18B20 có mặt trên bus lên máy tính qua cổng USART1 (115200 bps, Chương 12), sau đó định kỳ mỗi giây đọc và in ra nhiệt độ của từng cảm biến tương ứng theo mã ROM.
15. **Bài 7:** Viết thuật toán cảnh báo nhiệt độ: Đọc cảm biến DS18B20; nếu nhiệt độ vượt ngưỡng $+35.0^\circ\text{C}$, bật sáng đèn LED1 trên chân PA6 và nhấp nháy còi báo động; nếu nhiệt độ hạ dưới $+30.0^\circ\text{C}$, tự động tắt đèn cảnh báo (ứng dụng điều khiển quạt làm mát thông minh có trễ trễ Hysteresis).

---

## 15.13 Tài liệu tham khảo

1. **STMicroelectronics**, *RM0090 Reference Manual: STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Section 6: General-purpose I/Os (GPIO) & Section 19: Basic timers (TIM6/TIM7).
2. **STMicroelectronics**, *STM32F407xx Datasheet: Arm Cortex-M4 32-bit MCU+FPU*, Table 9: Alternate function mapping & Five-volt tolerant (FT) pin specifications.
3. **Maxim Integrated (Analog Devices)**, *DS18B20: Programmable Resolution 1-Wire Digital Thermometer Datasheet*, 19-7487; Rev 6.
4. **Maxim Integrated**, *Application Note 126: 1-Wire Communication Through Software*, Tutorial on bit-banging 1-Wire timing slots.
5. **Maxim Integrated**, *Application Note 187: 1-Wire Search Algorithm*, Binary search tree traversal specification.
6. **Maxim Integrated**, *Application Note 214: Using a UART to Implement a 1-Wire Bus Master*, Hardware-assisted 1-Wire bus timing.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 14: Giao tiếp SPI](Chuong_14_Giao_Tiep_SPI.md) | [🏠 Mục lục Giáo trình](README.md) | [Phụ lục B: Ngân hàng Đáp án →](Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_15 #one_wire #ds18b20 #temperature_sensor #open_drain #pull_up #parasitic_power #rom_64bit #search_rom #crc8 #time_slots #tim6 #delay_us #bare_metal #hal_gpio
