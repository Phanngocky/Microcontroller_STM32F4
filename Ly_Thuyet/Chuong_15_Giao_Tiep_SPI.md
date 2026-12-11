> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 14: Giao tiếp I2C](Chuong_14_Giao_Tiep_I2C.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 16: Giao tiếp 1-Wire →](Chuong_16_Giao_Tiep_1_Wire.md)

---

# Chương 15: Giao tiếp SPI

> [!NOTE]
> **Tóm tắt nội dung chương:**
> - Bản chất vật lý của chuẩn giao tiếp ngoại vi nối tiếp đồng bộ, **song công đầy đủ (Full-Duplex)** SPI: 4 đường tín hiệu SCK, MOSI, MISO, CS (NSS) và tầng khuếch đại Push-Pull tốc độ cao.
> - Cơ chế dịch chuyển dữ liệu vòng giữa cặp thanh ghi dịch (Shift Registers): Quy tắc bắt buộc gửi byte giả (Dummy Byte `0xFF`/`0x00`) để thu nhận dữ liệu từ Slave.
> - Ba cấu hình kết nối đa thiết bị Slave: Kết nối song song (Multidrop - mỗi Slave một đường CS độc lập), kết nối chuỗi cúc áo (Daisy Chain - ghép nối tiếp thanh ghi dịch dùng chung CS), và mở rộng chân chọn chip qua bộ giải mã nhị phân (Demux).
> - Phân tích chi tiết 4 chế độ hoạt động chuẩn SPI (Mode 0, 1, 2, 3) theo cực tính xung nhịp `CPOL` và pha xung nhịp `CPHA`; các thời điểm dịch bit (Shift out) và bắt mẫu (Sample in).
> - So sánh đối chiếu toàn diện giữa hai chuẩn giao tiếp nối tiếp phổ biến SPI và I2C (Bảng so sánh 8 tiêu chí kỹ thuật then chốt, ưu nhược điểm và giải pháp đường báo ngắt INT ngoại vi).
> - Kiến trúc khối ngoại vi SPI trên STM32F407: Phân bố 3 khối SPI1 (APB2 - tối đa 42 MHz), SPI2 và SPI3 (APB1 - tối đa 21 MHz); các thanh ghi `SPI_CR1`, `SPI_CR2`, `SPI_SR`, `SPI_DR`; bộ chia tốc độ `BR[2:0]` và cơ chế quản lý NSS phần mềm (`SSM = 1, SSI = 1`).
> - **Cảnh báo xung đột phần cứng trên Kit STM32F407VET6:** Giải thích nguyên nhân chân SPI1 mặc định xung đột với LED1 (PA6), LED2 (PA7) và bộ DAC; quy chuẩn chuyển sang sử dụng ngoại vi **SPI2 trên PB12 (CS), PB13 (SCK), PB14 (MISO), PB15 (MOSI)**.
> - Lập trình Bare-Metal CMSIS: Khởi tạo thanh ghi, hàm truyền nhận một byte `SPI2_TransferByte()`, hàm đồng bộ chờ rảnh `SPI2_WaitIdle()`, và hàm truyền nhận mảng khối dữ liệu.
> - Lập trình với Thư viện chuẩn STM32Cube HAL: Phân tích cấu trúc `SPI_HandleTypeDef` & `SPI_InitTypeDef`, Bảng Master API tra cứu toàn diện 19 hàm HAL SPI (Polling, Interrupt, DMA, Callback), Hệ thống Macro tăng tốc và Bảng phân tích 10 lỗi thường gặp kinh điển.
> - 2 bài toán ứng dụng thực tế có mã nguồn hoàn chỉnh: Đọc mã nhận dạng JEDEC ID của chip nhớ Flash SPI W25Qxx (lệnh `0x9F`), và điều khiển hiển thị LED 7 đoạn 8 chữ số qua vi mạch MAX7219.
> - Khảo sát các biến thể mở rộng: SPI 3 dây (Half-Duplex), Dual SPI, Quad SPI (QSPI), Queued SPI, Microwire và SPI vi sai LVDS.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương học này, sinh viên có khả năng:
> 1. Giải thích nguyên lý hoạt động vật lý của giao tiếp SPI: Vai trò 4 dây SCK, MOSI, MISO, CS và cơ chế hoán đổi dữ liệu song công đồng thời qua thanh ghi dịch.
> 2. Phân biệt chính xác 4 chế độ hoạt động SPI (Mode 0 đến Mode 3) dựa trên các tham số `CPOL` và `CPHA`; chọn đúng chế độ theo biểu đồ thời gian trong datasheet thiết bị ngoại vi.
> 3. Nắm vững cấu trúc 4 thanh ghi cốt lõi (`CR1`, `CR2`, `SR`, `DR`) của ngoại vi SPI STM32F407; tính toán cấu hình hệ số chia `BR[2:0]` để xác lập tốc độ truyền SCK bám sát giới hạn xung nhịp APB1/APB2.
> 4. Nhận diện và giải quyết triệt để nguy cơ xung đột chân ngoại vi trên bo mạch học tập STM32F407VET6 (tránh các chân LED PA6/PA7 và chuyển sang sử dụng chân SPI2 trên GPIOB).
> 5. Viết thành thạo các hàm truyền nhận một byte, mảng khối dữ liệu theo cả hai phong cách: Bare-metal CMSIS (thao tác trực tiếp thanh ghi bitmask) và STM32Cube HAL (Polling, Interrupt, DMA).
> 6. So sánh ưu nhược điểm kỹ thuật giữa chuẩn SPI và I2C, từ đó đưa ra lựa chọn giao thức tối ưu cho từng bài toán nhúng thực tế.
> 7. Chẩn đoán và xử lý dứt điểm 10 lỗi thường gặp khi lập trình SPI (lỗi cờ tràn OVR, treo đường truyền, mất đồng bộ bit, tải điện dung đường mạch, xung đột nhiều slave).

> [!NOTE] **Kiến thức cần có**
> - Kiến trúc Bus Matrix, bus APB1 Prescaler (/4 -> 42 MHz) và bus APB2 Prescaler (/2 -> 84 MHz) (Chương 01 & Chương 02).
> - Thao tác cấu hình chân GPIO ở chế độ chức năng thay thế Alternate Function (AF5/AF6) và chế độ ngõ ra Push-Pull (Chương 04).
> - Kiến trúc phân cấp ưu tiên ngắt NVIC và cơ chế ngắt ngoại vi EXTI (Chương 06).
> - Kỹ thuật thao tác con trỏ ép kiểu cấu trúc dữ liệu thanh ghi CMSIS trong ngôn ngữ C (Chương 03).

---

## 15.1 Tổng quan về giao tiếp SPI

SPI (Serial Peripheral Interface) là chuẩn giao tiếp nối tiếp đồng bộ, **song công đầy đủ (Full-Duplex)**, do hãng Motorola đề xuất từ đầu thập niên 1980. Với ưu thế về cấu trúc phần cứng đơn giản và tốc độ truyền tải vượt trội (có thể đạt tới hàng chục megabit mỗi giây), SPI đã trở thành chuẩn giao tiếp công nghiệp thống trị trong các ứng dụng đòi hỏi băng thông lớn như: bộ nhớ Flash nối tiếp (W25Qxx), thẻ nhớ SD/microSD, màn hình đồ họa màu LCD/TFT, bộ chuyển đổi tương tự - số ADC/DAC tốc độ cao, và các module truyền thông không dây (NRF24L01, LoRa SX1278).

| Tên tín hiệu | Tên gọi thay thế | Hướng nhìn từ Master | Chức năng kỹ thuật chuẩn |
|:---:|:---:|:---:|:---|
| **SCK** | SCLK, CLK | Ngõ ra (Output) | Xung nhịp đồng bộ do Master chủ động tạo ra để nhịp các bit dữ liệu. |
| **MOSI** | SDO, DIN, SIMO | Ngõ ra (Output) | Đường truyền dữ liệu nối tiếp từ Master sang Slave (*Master Out Slave In*). |
| **MISO** | SDI, DOUT, SOMI | Ngõ vào (Input) | Đường truyền dữ liệu nối tiếp từ Slave phản hồi về Master (*Master In Slave Out*). |
| **CS** | SS, NSS, CE | Ngõ ra (Output) | Tín hiệu chọn chip Slave (*Chip Select*), quy ước chuẩn **tích cực mức Thấp (Active-Low)**. |

*Bảng 15.1 – Bốn đường tín hiệu tiêu chuẩn của bus SPI.*

Đặc điểm hoạt động cốt lõi của giao thức SPI:
- **Mô hình một Master – nhiều Slave:** Trong toàn bộ phiên làm việc, chỉ có duy nhất một thiết bị đóng vai trò Master làm chủ xung nhịp SCK. Mỗi thiết bị Slave trên bus được điều khiển chọn lọc thông qua **một đường chân CS riêng biệt**. Chỉ có thiết bị Slave nào có chân CS bị kéo xuống mức Thấp ($0\text{V}$) mới được phép kích hoạt mạch giao tiếp và lái tín hiệu lên đường MISO; tất cả các Slave còn lại bắt buộc phải thả chân MISO của mình về trạng thái trở kháng cao.
- **Không có địa chỉ, không có cơ chế ACK:** Khác với bus I2C sử dụng khung truyền địa chỉ 7-bit và bit phản hồi xác nhận ACK/NACK, giao thức SPI hoàn toàn **không định nghĩa địa chỉ thiết bị** và cũng **không có cơ chế báo nhận phần cứng**. Master truyền dữ liệu đi mà không thể tự động biết được Slave có tồn tại trên bus hay không. Nếu đường dây bị đứt hoặc Slave bị mất nguồn, dữ liệu Master đọc về thường sẽ là `0xFF` (nếu đường dây có trở kéo lên) hoặc `0x00`.
- **Tốc độ truyền không bị giới hạn cứng:** Giao thức SPI không áp đặt bất kỳ giới hạn tần số tối đa nào (như mức 100 kHz hay 400 kHz của I2C). Tốc độ truyền hoàn toàn phụ thuộc vào khả năng đáp ứng của phần cứng vi điều khiển Master, tốc độ chuyển mạch của IC Slave và độ dài đường dây mạch in (thường hoạt động ổn định từ $1\text{ MHz}$ đến trên $40\text{ MHz}$).
- **Tầng đệm ngõ ra kiểu Push-Pull:** Các đường truyền SCK, MOSI, MISO sử dụng mạch lái chủ động Push-Pull (cả transistor kéo lên nguồn và transistor kéo xuống mass), mang lại sườn xung lên dốc đứng, loại bỏ hoàn toàn sự phụ thuộc vào điện trở kéo lên như I2C, từ đó cho phép đạt tần số làm việc rất cao.

*Hình 15.1 – Sơ đồ ghép nối tổng quan bus SPI giữa Master và một Slave (SCK, MOSI, MISO, CS).*

---

### 15.1.1 Nguyên lý thanh ghi dịch (Shift Register Exchange)

Bản chất sâu xa bên trong phần cứng của giao tiếp SPI là **sự hoán đổi nội dung đồng thời giữa hai thanh ghi dịch 8-bit** (hoặc 16-bit): một thanh ghi đặt bên trong Master và một thanh ghi đặt bên trong Slave, được nối khép kín thành một vòng tròn thông qua hai đường dây MOSI và MISO.

```
       MASTER VI ĐIỀU KHIỂN                         SLAVE NGOẠI VI
  ┌───────────────────────────┐               ┌───────────────────────────┐
  │   Thanh ghi dịch Master   │    MOSI       │    Thanh ghi dịch Slave   │
  │ ┌─┬─┬─┬─┬─┬─┬─┐           │ ────────────> │           ┌─┬─┬─┬─┬─┬─┬─┐ │
  │ │7│6│5│4│3│2│1│0│ ───────┼───────────────┼──────────>│7│6│5│4│3│2│1│0│ │
  │ └─┴─┴─┴─┴─┴─┴─┘           │               │           └─┴─┴─┴─┴─┴─┴─┘ │
  │  ▲                     │  │    MISO       │  │                     ▲  │
  │  └─────────────────────┼──┼───────────────┼──┘                     │  │
  │                        │  │ <──────────── │                        │  │
  │                           │               │                           │
  │   Bộ phát xung [SCK] ─────┼───────────────┼─────────> Ngõ vào SCK     │
  │   Chân điều khiển [CS] ───┼───────────────┼─────────> Ngõ vào CS      │
  └───────────────────────────┘               └───────────────────────────┘
```

*Hình 15.2 – Nguyên lý hoán đổi nội dung dữ liệu thông qua cặp thanh ghi dịch vòng (Shift Registers).*

Cơ chế dịch bit diễn ra nhịp nhàng theo từng xung nhịp SCK:
1. Mỗi khi Master phát ra một sườn xung nhịp SCK, bit có trọng số cao nhất (MSB) của thanh ghi Master được đẩy ra đường dây **MOSI**, đồng thời bit MSB của thanh ghi Slave cũng được đẩy ra đường dây **MISO**.
2. Ở sườn xung SCK đối lập kế tiếp, Master sẽ đọc giá trị điện áp trên đường **MISO** để nạp vào bit có trọng số thấp nhất (LSB) của mình, và Slave cũng đọc đường **MOSI** để nạp vào bit LSB của nó.
3. Cứ sau mỗi chu kỳ xung nhịp SCK, toàn bộ dữ liệu trong hai thanh ghi dịch một bước. Đúng sau **8 chu kỳ xung nhịp SCK**, hai thanh ghi dịch đã hoàn tất một vòng tuần hoàn trọn vẹn: **dữ liệu ban đầu của Master đã chuyển hoàn toàn sang Slave, và dữ liệu ban đầu của Slave đã nằm trọn vẹn trong Master**.

> [!IMPORTANT] **Hệ quả kỹ thuật cốt lõi: Quy tắc truyền byte giả (Dummy Byte)**
> Vì phần cứng SPI hoạt động theo nguyên lý hoán đổi song công liên tục, **muốn đọc được 1 byte dữ liệu từ Slave, Master bắt buộc phải phát đi 1 byte dữ liệu**. Nếu Master chỉ muốn đọc mà không có dữ liệu gì cần gửi, nó bắt buộc phải phát đi một **byte giả (Dummy Byte)** – thông thường là giá trị `0xFF` hoặc `0x00`. Mỗi chu kỳ truyền nhận SPI luôn luôn diễn ra đồng thời cả hai chiều: vừa gửi vừa nhận.

---

### 15.1.2 Ba phương pháp kết nối nhiều Slave

Trong các hệ thống nhúng có nhiều thiết bị ngoại vi SPI, có ba phương pháp kiến trúc phần cứng để ghép nối các Slave với một vi điều khiển Master duy nhất:

#### a) Mắc song song độc lập (Multidrop / Star Topology - Phương pháp chuẩn)
Đây là cấu hình phổ biến và thông dụng nhất trong thiết kế mạch điện tử. Các đường tín hiệu SCK, MOSI, MISO được nối song song chung cho tất cả các Slave. Mỗi Slave được cấp riêng một đường chân chọn chip **CS độc lập** từ các chân GPIO của vi điều khiển Master.
- **Nguyên tắc vận hành:** Tại một thời điểm bất kỳ, Master chỉ được phép kéo mức Thấp ($0\text{V}$) trên **duy nhất một chân CS** của Slave mà nó muốn giao tiếp. Tất cả các chân CS của các Slave khác bắt buộc phải giữ ở mức Cao ($3.3\text{V}$).
- **Ưu điểm:** Tốc độ truy xuất nhanh, độ trễ thấp, độc lập hoàn toàn giữa các thiết bị. Một Slave bị hỏng không làm tê liệt toàn bus.
- **Nhược điểm:** Tốn chân GPIO của vi điều khiển. Mỗi khi gắn thêm một linh kiện SPI mới, hệ thống phải mất thêm đúng 1 chân I/O.

#### b) Mắc chuỗi nối tiếp (Daisy Chain Topology)
Một số linh kiện SPI đặc thù (như IC mở rộng ngõ ra 74HC595, IC đọc phím 74HC165, hoặc các driver điều khiển LED ma trận) hỗ trợ ghép nối tiếp theo dạng chuỗi cúc áo:
- **Nguyên tắc đấu nối:** Chân MOSI của Master nối vào ngõ vào dữ liệu của Slave 1; chân ngõ ra dữ liệu của Slave 1 nối tiếp vào ngõ vào của Slave 2; và chân ngõ ra của Slave cuối cùng mới nối ngược về chân MISO của Master.
- **Cơ chế hoạt động:** Tất cả các Slave trong chuỗi **dùng chung một đường xung SCK và dùng chung một đường CS**. Các thanh ghi dịch của từng Slave lúc này được ghép nối tiếp thành một thanh ghi dịch siêu dài. Ví dụ với 4 IC 8-bit nối chuỗi, Master cần phát liên tục $4 \times 8 = 32$ xung nhịp SCK để dữ liệu tràn qua từng tầng và định vị đúng linh kiện đích. Khi xung SCK kết thúc, Master kéo đường CS chung lên mức Cao để tất cả các linh kiện cùng chốt dữ liệu đồng thời.
- **Ưu điểm:** Cực kỳ tiết kiệm chân vi điều khiển (chỉ cần cố định 4 chân bất kể số lượng Slave).
- **Nhược điểm:** Tốc độ cập nhật chậm (tỉ lệ nghịch với độ dài chuỗi); giao thức phụ thuộc lẫn nhau, nếu một IC trong chuỗi bị đứt mạch thì toàn bộ các IC phía sau sẽ mất kiểm soát.

#### c) Mở rộng chân CS bằng bộ giải mã nhị phân (Decoder / Demux)
Khi số lượng Slave quá lớn nhưng vi điều khiển bị giới hạn số chân GPIO, lập trình viên có thể sử dụng một IC giải mã nhị phân sang thập phân tích cực mức thấp (ví dụ IC 74HC138: 3 đường vào chọn 8 đường ra Active-Low).
- Chỉ với 3 chân GPIO điều khiển địa chỉ và 1 chân kích hoạt (Enable), Master có thể điều khiển chọn lọc tới 8 đường CS riêng biệt mà không lo bị tranh chấp bus.

*Hình 15.4 – Hai mô hình kết nối nhiều Slave: Mắc song song (Multidrop) và Mắc chuỗi (Daisy Chain).*

> [!WARNING] **Lưu ý sống còn về trạng thái chân CS lúc khởi động hệ thống**
> Sau khi Reset vi điều khiển STM32, toàn bộ các chân GPIO đều ở trạng thái mặc định là **Input Floating (Ngõ vào thả nổi)** với mức điện áp không xác định. Nếu trên mạch in không có điện trở kéo lên ngoài ($10\text{ k}\Omega$ lên $3.3\text{V}$) cho các đường CS, các chân CS này có thể trôi xuống mức thấp, khiến nhiều Slave cùng bị kích hoạt cùng một lúc. Khi Master phát lệnh cấu hình cho Slave 1, Slave 2 có thể hiểu nhầm và nhận sai lệnh, gây treo thiết bị.
> **Quy tắc vàng:** Trong phần mềm, luôn luôn cấu hình các chân GPIO làm CS sang chế độ ngõ ra Push-Pull và **ghi mức Cao (`GPIO_PIN_SET`) ngay lập tức** trước khi bắt đầu khởi tạo bất kỳ ngoại vi SPI nào!

---

### 15.1.3 Trạng thái trở kháng cao (High-Impedance / Tri-State) của đường MISO

Trong cấu hình mắc song song (Multidrop), chân MISO của tất cả các Slave đều được đấu nối chung vào một đường mạch duy nhất dẫn về vi điều khiển Master. Để kiến trúc này hoạt động an toàn và không xảy ra hiện tượng đoản mạch:
- Slave nào **đang có chân CS ở mức Thấp** sẽ tích cực điều khiển đường MISO (kéo lên 3.3V hoặc kéo xuống 0V theo dữ liệu gửi đi).
- Tất cả các Slave còn lại (đang có chân CS ở mức Cao) **bắt buộc phải ngắt kết nối nội bộ và đưa chân MISO về trạng thái trở kháng cao (High-Z / Tri-State)**. Ở trạng thái này, chân MISO của Slave không hút dòng cũng không phát dòng, hoạt động như một công tắc hở mạch, nhường toàn quyền điều khiển đường dây cho Slave đang được chọn.

Nếu một linh kiện Slave giá rẻ thiết kế lỗi không đưa ngõ ra về High-Z khi $CS = 1$, nó sẽ liên tục ghì đường MISO xuống Mass hoặc kéo lên nguồn, dẫn đến hiện tượng tranh chấp bus (Bus Contention), làm méo dạng sóng tín hiệu và khiến Master đọc về toàn bit lỗi. Trong trường hợp đó, người thiết kế bắt buộc phải gắn thêm một IC đệm 3 trạng thái bên ngoài (như 74HC125) được điều khiển bởi chính đường CS của linh kiện đó.

---

### 15.1.4 Đặc điểm khung truyền dữ liệu SPI

Mặc dù giao thức SPI rất linh hoạt và không có tiêu chuẩn khung đóng gói khắt khe như UART hay I2C, phần cứng ngoại vi và thiết bị thực tế luôn tuân thủ các đặc tính sau:
1. **Độ dài từ dữ liệu (Data Size):** Khung truyền phổ biến nhất là **8-bit (1 byte)**. Tuy nhiên, ngoại vi SPI của STM32F407 hỗ trợ cấu hình chuyển đổi linh hoạt giữa khung **8-bit** và khung **16-bit** (thông qua bit `DFF` trong thanh ghi `SPI_CR1`). Khung 16-bit đặc biệt hữu dụng khi giao tiếp với các bộ điều khiển màn hình LCD màu TFT (chuẩn màu RGB565) hoặc các chip giải mã âm thanh Audio DAC 16-bit, giúp tăng gấp đôi thông lượng truyền mà không tốn công chia tách byte.
2. **Thứ tự truyền bit (Bit Order):** Đa số các thiết bị SPI chuẩn quy ước truyền **bit có trọng số cao nhất trước (MSB First)**. Một số ít vi mạch chuyên dụng (như chip đo năng lượng hoặc thẻ nhớ cũ) có thể chọn truyền **bit trọng số thấp trước (LSB First)**. STM32F4 hỗ trợ cấu hình lựa chọn thứ tự bit này thông qua bit `LSBFIRST`.
3. **Thời gian thiết lập và lưu giữ (Setup & Hold Time):** Sau khi Master kéo chân CS xuống mức Thấp, nhiều chip Slave (như Flash W25Qxx) đòi hỏi một khoảng thời gian trễ tối thiểu (gọi là $t_{\text{SLCH}}$, thường từ $5\text{ ns}$ đến vài microgiây) để mạch logic bên trong Slave thoát khỏi chế độ Standby trước khi xung SCK đầu tiên xuất hiện. Tương tự, sau khi phát xong byte cuối cùng, Master phải đợi SCK trở về trạng thái nghỉ hoàn toàn rồi mới được kéo chân CS lên mức Cao.

---

### 15.1.5 Bảng đối chiếu thuật ngữ chân tín hiệu theo các hãng

Do Motorola không đăng ký bản quyền thương hiệu cho SPI, mỗi nhà sản xuất vi điều khiển và linh kiện bán dẫn (TI, Microchip, NXP, Analog Devices) lại sử dụng những nhãn chân khác nhau trên sơ đồ nguyên lý. Bảng dưới đây giúp lập trình viên tra cứu chính xác bản chất chức năng:

| Chức năng tín hiệu | Ký hiệu chuẩn Motorola | Ký hiệu thường gặp trên Module / IC | Thuật ngữ mới OSHWA (Trung lập) |
|---|:---:|:---:|:---:|
| **Xung nhịp đồng bộ** | **SCK** | SCLK, CLK, SPC | SCLK |
| **Dữ liệu Master $\rightarrow$ Slave** | **MOSI** | SDO (trên Master), SDI / DIN / SI (trên Slave), SIMO, MTSR | **COPI** (*Controller Out Peripheral In*) / **PICO** |
| **Dữ liệu Slave $\rightarrow$ Master** | **MISO** | SDI (trên Master), SDO / DOUT / SO (trên Slave), SOMI, MRST | **CIPO** (*Controller In Peripheral Out*) / **POCI** |
| **Chọn chip Slave** | **CS** | SS (*Slave Select*), NSS (*Negative Slave Select* trên STM32), CE, SSEL | **CS** (*Chip Select*) |

*Bảng 15.2 – Bảng đối chiếu thuật ngữ chân SPI theo các tiêu chuẩn quốc tế.*

---

## 15.2 Bốn chế độ hoạt động của SPI: CPOL và CPHA

Khác với UART hay I2C có quy định sườn xung cứng nhắc, giao thức SPI cho phép lập trình viên tùy biến mối quan hệ đồng bộ giữa xung nhịp SCK và dữ liệu đường truyền thông qua hai tham số cấu hình phần cứng:
- **`CPOL` (Clock Polarity - Cực tính xung nhịp):** Xác định mức điện áp logic của đường xung SCK khi bus ở trạng thái rảnh rỗi (Idle state - khi không có giao dịch truyền dữ liệu):
  - $\text{CPOL} = 0$: Khi rảnh rỗi, đường SCK nằm ở **mức điện áp Thấp (Low - 0V)**.
  - $\text{CPOL} = 1$: Khi rảnh rỗi, đường SCK nằm ở **mức điện áp Cao (High - 3.3V)**.
- **`CPHA` (Clock Phase - Pha xung nhịp):** Xác định cạnh xung nào của SCK sẽ được sử dụng để bắt mẫu (Sample) dữ liệu vào, và cạnh xung nào dùng để dịch (Shift) bit dữ liệu mới ra dây:
  - $\text{CPHA} = 0$: Dữ liệu được **bắt mẫu ở cạnh xung đầu tiên** (First Edge) của chu kỳ SCK, và dịch dữ liệu mới ở cạnh xung thứ hai.
  - $\text{CPHA} = 1$: Dữ liệu được **bắt mẫu ở cạnh xung thứ hai** (Second Edge) của chu kỳ SCK, và dịch dữ liệu mới ở cạnh xung đầu tiên.

Sự kết hợp giữa 2 giá trị của `CPOL` và 2 giá trị của `CPHA` tạo ra **4 chế độ vận hành kinh điển (Mode 0, Mode 1, Mode 2, Mode 3)**:

| Chế độ (Mode) | `CPOL` | `CPHA` | Trạng thái SCK khi rảnh | Cạnh SCK bắt mẫu dữ liệu (Capture) | Cạnh SCK dịch dữ liệu (Shift Out) |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **Mode 0** | **0** | **0** | **Thấp ($0\text{V}$)** | **Cạnh lên (Rising Edge)** | Cạnh xuống (Falling Edge) & khi CS hạ Thấp |
| **Mode 1** | **0** | **1** | **Thấp ($0\text{V}$)** | **Cạnh xuống (Falling Edge)** | Cạnh lên (Rising Edge) |
| **Mode 2** | **1** | **0** | **Cao ($3.3\text{V}$)** | **Cạnh xuống (Falling Edge)** | Cạnh lên (Rising Edge) & khi CS hạ Thấp |
| **Mode 3** | **1** | **1** | **Cao ($3.3\text{V}$)** | **Cạnh lên (Rising Edge)** | Cạnh xuống (Falling Edge) |

*Bảng 15.3 – Bảng phân loại 4 chế độ vận hành chuẩn của bus SPI.*

*Hình 15.3 – Giản đồ thời gian 4 chế độ hoạt động SPI (Mode 0 đến Mode 3) theo CPOL và CPHA.*

> [!IMPORTANT] **Quy tắc bắt buộc khi thiết lập Chế độ SPI**
> 1. Vi điều khiển Master và thiết bị ngoại vi Slave **bắt buộc phải được cấu hình chạy chung một Chế độ SPI duy nhất**. Nếu cấu hình sai Mode, dữ liệu đọc về sẽ bị lệch 1-bit, đảo bit, hoặc nhận toàn giá trị rác.
> 2. Trong thực tế công nghiệp, **Mode 0 (0,0)** và **Mode 3 (1,1)** là hai chế độ chiếm hơn 90% số lượng thiết bị ngoại vi trên thị trường. Hầu hết các dòng Flash SPI (như Winbond W25Qxx) đều hỗ trợ linh hoạt cả hai chế độ Mode 0 và Mode 3 mà không cần cấu hình lại.

---

### 15.2.1 Phân tích chi tiết thời điểm dịch bit và bắt mẫu

Một lỗi rất phổ biến của sinh viên là ghi nhớ máy móc: *"CPHA = 0 là lấy mẫu ở cạnh lên"*. Điều này **chỉ đúng khi $\text{CPOL} = 0$**. Định nghĩa chuẩn mực kỹ thuật theo Reference Manual RM0090 phải là:
- Với **$\text{CPHA} = 0$**: Bit dữ liệu đầu tiên (bit MSB) đã phải được đặt sẵn lên đường MOSI/MISO **ngay từ thời điểm chân CS được kéo xuống mức Thấp**, trước khi có bất kỳ cạnh xung SCK nào xuất hiện! Khi cạnh xung đầu tiên xuất hiện (cạnh lên nếu $\text{CPOL}=0$, cạnh xuống nếu $\text{CPOL}=1$), mạch thu lập tức bắt mẫu giá trị bit này. Cạnh xung thứ hai sau đó sẽ kích hoạt mạch phát đẩy bit tiếp theo ra dây.
- Với **$\text{CPHA} = 1$**: Chân CS kéo xuống mức Thấp không làm thay đổi dữ liệu trên dây. Cạnh xung đầu tiên của SCK đóng vai trò là sườn kích cho mạch phát đẩy bit đầu tiên ra đường truyền. Đến cạnh xung thứ hai, mạch thu mới chính thức đọc giá trị bit vào thanh ghi.

---

## 15.3 So sánh chuyên sâu giữa SPI và I2C

SPI và I2C là hai chuẩn truyền thông nối tiếp tầm gần (chạy trên cùng bo mạch) phổ biến nhất trong hệ thống nhúng. Bảng dưới đây đối chiếu toàn diện 8 tiêu chí cốt lõi giúp kỹ sư lựa chọn giải pháp tối ưu:

| Tiêu chí so sánh | Chuẩn I2C (Inter-Integrated Circuit) | Chuẩn SPI (Serial Peripheral Interface) |
|---|---|---|
| **Số dây tín hiệu** | Cố định **2 dây** (`SDA`, `SCL`) bất kể số lượng thiết bị. | **$3 + N$ dây** (`SCK`, `MOSI`, `MISO` và $N$ chân `CS` riêng cho $N$ Slave). |
| **Phương thức định địa chỉ** | Định địa chỉ qua phần mềm (**7-bit** hoặc 10-bit gửi trong khung truyền). | Định địa chỉ vật lý bằng phần cứng qua **chân CS riêng biệt**. |
| **Hướng truyền dữ liệu** | **Bán song công (Half-Duplex)**: Tại một thời điểm chỉ truyền hoặc nhận. | **Song công đầy đủ (Full-Duplex)**: Luôn truyền và nhận đồng thời trong từng xung nhịp. |
| **Tốc độ truyền tiêu chuẩn** | Thường giới hạn ở **100 kHz** (Standard) và **400 kHz** (Fast Mode). | Rất cao, thường từ **$1\text{ MHz} - 42\text{ MHz}$** trên STM32F4. |
| **Cơ chế xác nhận lỗi** | Có cờ xác nhận phần cứng **ACK/NACK** sau mỗi byte dữ liệu. | **Không có ACK/NACK**, Master không tự nhận biết Slave có phản hồi hay không. |
| **Kiểu mạch ngõ ra** | Cực máng để hở (**Open-Drain**), bắt buộc phải có điện trở kéo lên ngoài $R_ P$. | Tầng đệm kéo - đẩy chủ động (**Push-Pull**), không cần điện trở kéo lên. |
| **Khả năng mở rộng ngoại vi** | Rất dễ dàng, chỉ cần câu song song 2 dây, miễn không trùng địa chỉ I2C. | Tốn chân vi điều khiển nếu có nhiều Slave (mỗi Slave tốn thêm 1 chân I/O). |
| **Ứng dụng tiêu biểu** | Cảm biến môi trường, đồng hồ thời gian thực RTC, EEPROM nhỏ, màn OLED nhỏ. | Bộ nhớ Flash tốc độ cao, thẻ nhớ SD, màn hình màu TFT LCD, IC ADC/DAC nhanh. |

*Bảng 15.4 – Bảng so sánh đặc tính kỹ thuật giữa bus I2C và SPI.*

### Tín hiệu báo sự kiện ngoài (INT) và Ready/Busy
Vì giao thức SPI không có cơ chế dừng dòng chảy (Flow Control) hay kiểm tra trạng thái Slave qua phần mềm, các thiết bị ngoại vi thông minh thường bố trí thêm các chân tín hiệu phần cứng phụ trợ:
- **Chân báo ngắt `INT` / `IRQ`:** Nối vào một chân GPIO của vi điều khiển được cấu hình ngắt ngoài EXTI (Chương 06). Khi cảm biến có dữ liệu mới (ví dụ cảm biến gia tốc phát hiện va chạm), nó chủ động kéo chân này xuống mức Thấp để đánh thức vi điều khiển phát lệnh đọc qua SPI.
- **Chân báo bận `BUSY` / `READY`:** Khi Master ra lệnh cho Slave thực hiện một tác vụ phần cứng tốn thời gian (như màn hình e-Paper cập nhật mực điện tử, hoặc chip ADC hoàn tất chu trình biến đổi), Slave sẽ kéo chân `BUSY` lên cao để yêu cầu Master tạm dừng, không phát xung SCK cho đến khi nó sẵn sàng.

---

## 15.4 Khối ngoại vi SPI trên STM32F407

Vi điều khiển STM32F407VET6 tích hợp sẵn **3 bộ điều khiển ngoại vi SPI phần cứng độc lập** (SPI1, SPI2, SPI3), cung cấp khả năng cấu hình Master/Slave, hỗ trợ khung dữ liệu 8-bit hoặc 16-bit, quản lý cờ ngắt, kết nối trực tiếp với bộ điều khiển DMA đa luồng và tích hợp bộ tính mã kiểm tra dư thừa tuần hoàn CRC phần cứng.

| Bộ ngoại vi | Thuộc Bus hệ thống | Xung nhịp Bus cấp phát ($f_ {\text{PCLK}}$) | Tốc độ truyền SCK tối đa ($f_ {\text{SCK}(\max)}$) | Khuyến nghị ứng dụng trên bo mạch |
|:---:|:---:|:---:|:---:|:---|
| **SPI1** | **APB2** | **$84\text{ MHz}$** | **$42\text{ MHz}$** ($f_ {\text{PCLK2}} / 2$) | Giao tiếp màn hình màu TFT tốc độ cao, Flash ngoài tốc độ cao. |
| **SPI2** | **APB1** | **$42\text{ MHz}$** | **$21\text{ MHz}$** ($f_ {\text{PCLK1}} / 2$) | **Sử dụng chuẩn trong giáo trình & bài Lab** (an toàn, không xung đột chân). |
| **SPI3** | **APB1** | **$42\text{ MHz}$** | **$21\text{ MHz}$** ($f_ {\text{PCLK1}} / 2$) | Kết nối cảm biến mở rộng, module RF không dây NRF24L01. |

*Bảng 15.5 – Phân bổ tài nguyên bus và tốc độ của 3 khối SPI trên STM32F407.*

---

### 15.4.1 Bảng phân bổ chân tín hiệu và Cảnh báo xung đột phần cứng trên Kit F4VE

Bảng dưới đây liệt kê các chân chức năng thay thế (Alternate Function) của ngoại vi SPI trên STM32F407:

| Ngoại vi SPI | Đường SCK | Đường MISO | Đường MOSI | Đường NSS (Phần cứng) | Mã AF chuẩn CMSIS |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **SPI1** | **`PA5`** hoặc `PB3` | **`PA6`** hoặc `PB4` | **`PA7`** hoặc `PB5` | `PA4` hoặc `PA15` | **AF5** |
| **SPI2** | **`PB13`** hoặc `PB10`| **`PB14`** hoặc `PC2` | **`PB15`** hoặc `PC3` | **`PB12`** | **AF5** |
| **SPI3** | `PB3` hoặc `PC10` | `PB4` hoặc `PC11` | `PB5` hoặc `PC12` | `PA15` | **AF6** |

*Bảng 15.6 – Ánh xạ chân GPIO cho các khối SPI trên STM32F407.*

> [!CAUTION] **CẢNH BÁO XUNG ĐỘT PHẦN CỨNG ĐẶC BIỆT NGUY HIỂM TRÊN KIT STM32F407VET6**
> Theo thiết kế sơ đồ nguyên lý chuẩn của bo mạch học tập STM32F407VET6 (và các kit Black Pill F407 tương đương):
> 1. Ngoại vi **SPI1** mặc định sử dụng cụm chân `PA5`, `PA6`, `PA7`. Tuy nhiên:
>    - Chân **`PA6`** đã được nối cứng vào mạch đèn **LED1 (D1)** trên bo mạch!
>    - Chân **`PA7`** đã được nối cứng vào mạch đèn **LED2 (D2)** trên bo mạch!
>    - Chân **`PA4`** và **`PA5`** là hai kênh ngõ ra của khối biến đổi **DAC** (Chương 10).
>    Nếu sử dụng SPI1 trên PA6/PA7, dòng điện qua đèn LED sẽ kéo sụt áp logic, làm biến dạng dạng sóng tín hiệu MISO/MOSI, đồng thời đèn LED sẽ nhấp nháy điên cuồng theo dữ liệu truyền, gây sai lệch dữ liệu nghiêm trọng!
> 2. Cụm chân thay thế của SPI1 (`PB3`, `PB4`, `PA15`) mặc định là các chân giao tiếp gỡ lỗi phần cứng **JTAG (JTDO, JNTRST, JTDI)**. Nếu kích hoạt SPI1 trên các chân này, vi điều khiển sẽ bị mất kết nối với mạch nạp ST-Link!
> 
> **QUY CHUẨN TOÀN DIỆN CỦA GIÁO TRÌNH:**
> Để đảm bảo tính độc lập phần cứng và an toàn 100%, toàn bộ các bài giảng lý thuyết, ví dụ mẫu và bài thực hành Lab SPI bắt buộc sử dụng **ngoại vi SPI2** với sơ đồ chân chuẩn như sau:
> - **`PB13`**: Xung nhịp **SPI2_SCK** (Chức năng thay thế AF5).
> - **`PB14`**: Dữ liệu nhận **SPI2_MISO** (Chức năng thay thế AF5).
> - **`PB15`**: Dữ liệu phát **SPI2_MOSI** (Chức năng thay thế AF5).
> - **`PB12`**: Chân chọn chip **CS** (Cấu hình làm chân GPIO ngõ ra Push-Pull điều khiển bằng phần mềm).

---

### 15.4.2 Các thanh ghi cấu hình cốt lõi của ngoại vi SPI

Để làm chủ lập trình Bare-metal CMSIS, kỹ sư cần nắm vững vai trò của 4 thanh ghi 32-bit cốt lõi sau:

1. **Thanh ghi điều khiển 1 (`SPI_CR1` - Control Register 1):**
   - Bit `CPHA` (bit 0): Lựa chọn pha xung nhịp (0: bắt mẫu cạnh 1; 1: bắt mẫu cạnh 2).
   - Bit `CPOL` (bit 1): Lựa chọn cực tính xung nhịp khi rảnh (0: SCK mức Thấp; 1: SCK mức Cao).
   - Bit `MSTR` (bit 2): Lựa chọn vai trò (0: chế độ Slave; 1: chế độ **Master**).
   - Trường `BR[2:0]` (bit 5:3): Bộ chia xung nhịp Baudrate Prescaler (hệ số chia từ $/2$ đến $/256$).
   - Bit `SPE` (bit 6): Cho phép khối SPI hoạt động (*SPI Enable* - đặt 1 để bật, xóa 0 để tắt).
   - Bit `LSBFIRST` (bit 7): Thứ tự khung truyền (0: MSB truyền trước; 1: LSB truyền trước).
   - Bit `SSI` (bit 8): Giá trị chân NSS nội bộ (*Internal Slave Select* - đặt bằng 1 trong chế độ Software NSS).
   - Bit `SSM` (bit 9): Quản lý chân NSS bằng phần mềm (*Software Slave Management* - đặt bằng 1 để Master tự do dùng chân GPIO làm CS).
   - Bit `DFF` (bit 11): Định dạng độ dài khung dữ liệu (*Data Frame Format* - 0: khung 8-bit; 1: khung 16-bit).

2. **Thanh ghi điều khiển 2 (`SPI_CR2` - Control Register 2):**
   - Bit `RXDMAEN` (bit 0): Kích hoạt yêu cầu truyền DMA cho bộ đệm nhận RX.
   - Bit `TXDMAEN` (bit 1): Kích hoạt yêu cầu truyền DMA cho bộ đệm phát TX.
   - Bit `ERRIE` (bit 5): Kích hoạt ngắt khi phát sinh lỗi phần cứng (Error Interrupt Enable).
   - Bit `RXNEIE` (bit 6): Kích hoạt ngắt khi bộ đệm nhận có dữ liệu mới (RX Buffer Not Empty).
   - Bit `TXEIE` (bit 7): Kích hoạt ngắt khi bộ đệm phát rỗng (TX Buffer Empty).

3. **Thanh ghi trạng thái (`SPI_SR` - Status Register):**
   - Bit `RXNE` (bit 0): *Receive Buffer Not Empty* - Bật lên 1 khi có 1 byte mới nhận thành công từ MISO nạp vào `SPI_DR`. Tự động xóa về 0 khi CPU đọc thanh ghi `SPI_DR`.
   - Bit `TXE` (bit 1): *Transmit Buffer Empty* - Bật lên 1 khi thanh ghi đệm phát đã chuyển dữ liệu vào thanh ghi dịch và sẵn sàng nhận byte tiếp theo. Tự động xóa về 0 khi CPU ghi vào `SPI_DR`.
   - Bit `BSY` (bit 7): *Busy Flag* - Bằng 1 khi SPI đang trong tiến trình truyền phát tín hiệu ra dây; bằng 0 khi SPI đã hoàn tất và bus rảnh rỗi.
   - Bit `OVR` (bit 6): *Overrun Flag* - Cờ báo lỗi tràn dữ liệu (xảy ra khi byte mới nhận về nhưng CPU chưa kịp đọc byte cũ trong `SPI_DR`).
   - Bit `MODF` (bit 5): *Mode Fault* - Cờ báo lỗi xung đột chế độ Master.

4. **Thanh ghi dữ liệu (`SPI_DR` - Data Register):**
   - Đóng vai trò là thanh ghi đệm kép: Khi ghi vào `SPI_DR`, dữ liệu được nạp vào bộ đệm phát (Tx Buffer); khi đọc từ `SPI_DR`, CPU sẽ nhận được dữ liệu lấy từ bộ đệm nhận (Rx Buffer).

---

### 15.4.3 Cách tính tốc độ xung nhịp SCK

Xung nhịp SCK phát ra từ Master được chia trực tiếp từ tần số xung nhịp của bus APB mà ngoại vi SPI đó trực thuộc, căn cứ theo 3 bit cấu hình `BR[2:0]` trong thanh ghi `SPI_CR1`:
$$f_{\text{SCK}} = \frac{f_{\text{PCLK}}}{2^{(\text{BR} + 1)}}$$

Với ngoại vi **SPI2** gắn trên bus **APB1 ($f_{\text{PCLK1}} = 42\text{ MHz}$)**, bảng quy đổi tần số SCK thực tế như sau:

| Giá trị bit `BR[2:0]` | Hệ số chia xung | Tần số SCK ngõ ra thực tế ($f_ {\text{PCLK1}} = 42\text{ MHz}$) | Tên hằng số định nghĩa trong STM32Cube HAL |
|:---:|:---:|:---:|:---|
| `000` | $/2$ | **$21.0\text{ MHz}$** | `SPI_BAUDRATEPRESCALER_2` |
| `001` | $/4$ | **$10.5\text{ MHz}$** | `SPI_BAUDRATEPRESCALER_4` |
| `010` | $/8$ | **$5.25\text{ MHz}$** | `SPI_BAUDRATEPRESCALER_8` |
| `011` | $/16$ | **$2.625\text{ MHz}$** *(Tần số tối ưu cho dây Breadboard)* | `SPI_BAUDRATEPRESCALER_16` |
| `100` | $/32$ | **$1.3125\text{ MHz}$** | `SPI_BAUDRATEPRESCALER_32` |
| `101` | $/64$ | **$656.25\text{ kHz}$** | `SPI_BAUDRATEPRESCALER_64` |
| `110` | $/128$ | **$328.125\text{ kHz}$** | `SPI_BAUDRATEPRESCALER_128` |
| `111` | $/256$ | **$164.0625\text{ kHz}$** | `SPI_BAUDRATEPRESCALER_256` |

*Bảng 15.7 – Bảng tra cứu tốc độ SCK của SPI2 trên bus APB1 theo hệ số chia Prescaler.*

> [!TIP] **Kinh nghiệm thực hành phòng Lab**
> Khi nối mạch thí nghiệm bằng dây cắm Breadboard dài ($15\text{ cm} - 20\text{ cm}$), điện dung ký sinh trên dây dẫn và tiếp xúc cơ học lỏng lẻo sẽ làm méo sườn xung cao tần. Sinh viên nên chọn bộ chia `SPI_BAUDRATEPRESCALER_16` ($2.625\text{ MHz}$) hoặc `SPI_BAUDRATEPRESCALER_32` ($1.3125\text{ MHz}$) để kiểm tra độ tin cậy của thuật toán trước, sau đó mới tăng dần tốc độ khi hàn mạch in cố định.

---

### 15.4.4 Quản lý chân chọn Slave bằng phần mềm (Software NSS Management)

Trên vi điều khiển STM32, chân chọn chip phần cứng NSS có cơ chế tự động bảo vệ chống xung đột đa Master (Multi-Master Protection). Nếu cấu hình chân NSS phần cứng mà vô tình có một tín hiệu điện áp kéo chân này xuống mức Thấp, khối SPI sẽ tự hiểu là có một Master khác đang chiếm bus, nó lập tức tự động tước quyền Master (xóa bit `MSTR = 0`), khóa phát xung SCK và bật cờ báo lỗi chế độ `MODF` (`SPI_SR_MODF`).

Để tránh hiện tượng phức tạp và dễ phát sinh lỗi này khi STM32 là Master duy nhất trong hệ thống:
1. Luôn kích hoạt chế độ **Software NSS** bằng cách đặt bit **`SSM = 1`** và bit **`SSI = 1`** trong thanh ghi `SPI_CR1`. Bit `SSI = 1` đóng vai trò giả lập một mức logic Cao vĩnh viễn đưa vào bộ so sánh nội, đảm bảo khối SPI không bao giờ bị nhảy vào lỗi `MODF`.
2. Dùng một chân GPIO độc lập bất kỳ (trong giáo trình quy chuẩn là chân **PB12**) làm chân chọn chip CS:
   - Trước khi bắt đầu giao dịch truyền nhận: Hạ chân CS xuống mức Thấp ($0\text{V}$).
   - Sau khi hoàn tất truyền nhận và cờ `BSY` tắt: Kéo chân CS lên mức Cao ($3.3\text{V}$).

---

## 15.5 Lập trình SPI Master bằng thanh ghi Bare-metal (CMSIS)

### 15.5.1 Cấu hình khởi tạo ngoại vi SPI2 Bare-metal
Quy trình cấu hình ngoại vi SPI2 hoạt động ở chế độ Master, Mode 0 (`CPOL=0, CPHA=0`), truyền MSB trước, tốc độ SCK = 2.625 MHz (chia 16), quản lý NSS bằng phần mềm:

```c
#include "stm32f4xx.h"

/* Định nghĩa macro điều khiển chân chọn chip CS (PB12) qua thanh ghi BSRR */
#define SPI2_CS_LOW()     (GPIOB->BSRR = (1U << (12 + 16)))  /* Ghi BR12 = 1 -> Kéo PB12 xuống 0V */
#define SPI2_CS_HIGH()    (GPIOB->BSRR = (1U << 12))         /* Ghi BS12 = 1 -> Kéo PB12 lên 3.3V */

void SPI2_Baremetal_Init(void)
{
    /* BƯỚC 1: Cấp xung nhịp bus cho GPIOB (AHB1) và ngoại vi SPI2 (APB1) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    RCC->APB1ENR |= RCC_APB1ENR_SPI2EN;

    /* BƯỚC 2: Cấu hình các chân PB13 (SCK), PB14 (MISO), PB15 (MOSI)
     * - Chế độ: Alternate Function (MODER = 10b)
     * - Loại ngõ ra: Push-Pull (OTYPER = 0)
     * - Tốc độ: Rất cao (OSPEEDR = 11b - Very High Speed)
     * - Trở kéo: Không kéo (PUPDR = 00b - No Pull)
     * - Ánh xạ chức năng thay thế: AF5 (SPI2) trên thanh ghi AFRH (AFR[1]) */
    GPIOB->MODER   &= ~((3U << (13 * 2)) | (3U << (14 * 2)) | (3U << (15 * 2)));
    GPIOB->MODER   |=  ((2U << (13 * 2)) | (2U << (14 * 2)) | (2U << (15 * 2)));
    
    GPIOB->OTYPER  &= ~((1U << 13) | (1U << 14) | (1U << 15));
    GPIOB->OSPEEDR |=  ((3U << (13 * 2)) | (3U << (14 * 2)) | (3U << (15 * 2)));
    GPIOB->PUPDR   &= ~((3U << (13 * 2)) | (3U << (14 * 2)) | (3U << (15 * 2)));

    /* Ghi mã AF5 (0101b) vào các trường AFRH13, AFRH14, AFRH15 */
    GPIOB->AFR[1]  &= ~((0xFU << ((13 - 8) * 4)) | (0xFU << ((14 - 8) * 4)) | (0xFU << ((15 - 8) * 4)));
    GPIOB->AFR[1]  |=  ((5U   << ((13 - 8) * 4)) | (5U   << ((14 - 8) * 4)) | (5U   << ((15 - 8) * 4)));

    /* BƯỚC 3: Cấu hình chân PB12 làm chân CS (GPIO ngõ ra Push-Pull)
     * Mặc định kéo lên mức Cao ngay từ đầu để không kích hoạt nhầm Slave */
    GPIOB->MODER   &= ~(3U << (12 * 2));
    GPIOB->MODER   |=  (1U << (12 * 2));   /* Output Mode (01b) */
    GPIOB->OTYPER  &= ~(1U << 12);         /* Push-Pull */
    GPIOB->OSPEEDR |=  (3U << (12 * 2));   /* Very High Speed */
    SPI2_CS_HIGH();                        /* CS = 1 (Chưa chọn Slave) */

    /* BƯỚC 4: Cấu hình thanh ghi SPI2->CR1
     * - MSTR = 1: Đặt làm Master
     * - SSM = 1, SSI = 1: Bật chế độ Software NSS, chống lỗi MODF
     * - BR[2:0] = 011b: Chia xung 16 (42 MHz / 16 = 2.625 MHz)
     * - CPOL = 0, CPHA = 0: Chế độ Mode 0 (SCK rảnh mức thấp, bắt mẫu cạnh lên)
     * - DFF = 0: Khung truyền 8-bit
     * - LSBFIRST = 0: Truyền MSB trước */
    SPI2->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI | (3U << SPI_CR1_BR_Pos);

    /* BƯỚC 5: Kích hoạt khối ngoại vi SPI (SPE = 1) */
    SPI2->CR1 |= SPI_CR1_SPE;
}
```

---

### 15.5.2 Hàm truyền nhận một byte và hàm đồng bộ chờ rảnh
Vì bản chất SPI là song công đầy đủ, một hàm duy nhất vừa gửi vừa nhận đồng thời:

```c
/**
 * @brief  Truyền đi 1 byte dữ liệu và đồng thời nhận về 1 byte từ Slave.
 * @param  tx_data: Byte dữ liệu cần phát đi (truyền 0xFF nếu chỉ muốn đọc).
 * @retval Byte dữ liệu đọc được từ đường MISO của Slave.
 */
uint8_t SPI2_TransferByte(uint8_t tx_data)
{
    /* 1. Chờ cho đến khi bộ đệm phát TXE trống (TXE = 1) */
    while (!(SPI2->SR & SPI_SR_TXE)) {
        /* Có thể bổ sung bộ đếm Timeout chống treo nếu cần */
    }

    /* 2. Ghi dữ liệu vào thanh ghi dữ liệu -> Phần cứng tự động phát 8 xung SCK */
    SPI2->DR = tx_data;

    /* 3. Chờ cho đến khi 8 bit dịch xong và dữ liệu nhận nạp đầy vào bộ đệm (RXNE = 1) */
    while (!(SPI2->SR & SPI_SR_RXNE)) {
        /* Chờ cờ RXNE */
    }

    /* 4. Đọc thanh ghi DR để lấy byte nhận về; thao tác đọc này tự động xóa cờ RXNE */
    return (uint8_t)SPI2->DR;
}

/**
 * @brief  Chờ cho toàn bộ tiến trình truyền phát trên dây kết thúc hoàn toàn.
 *         BẮT BUỘC gọi hàm này trước khi kéo chân CS lên mức Cao!
 */
void SPI2_WaitIdle(void)
{
    /* Chờ bộ đệm phát rỗng */
    while (!(SPI2->SR & SPI_SR_TXE)) { }
    
    /* Chờ cờ BSY tắt (BSY = 0: đường truyền đã thực sự rảnh rỗi) */
    while (SPI2->SR & SPI_SR_BSY) { }
}
```

> [!WARNING] **Tránh lỗi cờ tràn OVR (Overrun Error)**
> Trong hàm `SPI2_TransferByte()`, lệnh đọc `(uint8_t)SPI2->DR` ở cuối hàm là **bắt buộc phải thực hiện**, kể cả khi ứng dụng chỉ muốn phát lệnh mà không quan tâm đến dữ liệu phản hồi! Nếu bỏ qua thao tác đọc `SPI_DR`, byte nhận về sẽ bị tồn đọng trong bộ đệm. Khi lần phát kế tiếp diễn ra, phần cứng phát hiện dữ liệu cũ chưa được lấy ra đã bị dữ liệu mới ghi đè, nó sẽ kích hoạt cờ lỗi tràn `OVR` (`SPI_SR_OVR`), làm khóa cứng mạch nhận của SPI.

---

### 15.5.3 Hàm truyền nhận một khối dữ liệu (Buffer Transfer)

```c
/**
 * @brief  Truyền nhận một khối dữ liệu liên tục qua SPI.
 * @param  pTx: Con trỏ mảng dữ liệu phát (Nếu là NULL, tự động phát byte giả 0xFF).
 * @param  pRx: Con trỏ mảng lưu dữ liệu nhận (Nếu là NULL, bỏ qua không lưu).
 * @param  len: Số lượng byte cần truyền nhận.
 */
void SPI2_TransferBuffer(const uint8_t *pTx, uint8_t *pRx, uint16_t len)
{
    for (uint16_t i = 0; i < len; i++) {
        uint8_t byte_to_send = (pTx != 0) ? pTx[i] : 0xFF;
        uint8_t byte_received = SPI2_TransferByte(byte_to_send);
        
        if (pRx != 0) {
            pRx[i] = byte_received;
        }
    }
    
    /* Chờ bus hoàn toàn rảnh rỗi trước khi thoát */
    SPI2_WaitIdle();
}
```

---

## 15.6 Lập trình SPI Master với Thư viện chuẩn STM32Cube HAL

Thư viện chuẩn STM32Cube HAL đóng gói toàn bộ các thao tác thanh ghi phức tạp của ngoại vi SPI thành một hệ sinh thái hàm API cấp cao, hỗ trợ quản lý trạng thái máy và kiểm soát truyền nhận dữ liệu thông qua cơ chế Polling (chặn), Interrupt (ngắt bất đồng bộ) và DMA (tự động hóa không chiếm dụng CPU).

### 15.6.1 Cấu trúc điều khiển cốt lõi: `SPI_HandleTypeDef` & `SPI_InitTypeDef`

Mỗi ngoại vi SPI trong chương trình HAL được đại diện bởi một con trỏ cấu trúc quản lý `SPI_HandleTypeDef`:

```c
typedef struct __SPI_HandleTypeDef
{
  SPI_TypeDef                *Instance;      /* Địa chỉ phần cứng ngoại vi: SPI1, SPI2 hoặc SPI3 */
  SPI_InitTypeDef            Init;          /* Cấu trúc chứa các tham số cấu hình hoạt động */
  uint8_t                    *pTxBuffPtr;   /* Con trỏ trỏ tới bộ đệm phát dữ liệu */
  uint16_t                   TxXferSize;    /* Tổng số byte cần phát */
  __IO uint16_t              TxXferCount;   /* Số byte phát còn lại */
  uint8_t                    *pRxBuffPtr;   /* Con trỏ trỏ tới bộ đệm nhận dữ liệu */
  uint16_t                   RxXferSize;    /* Tổng số byte cần nhận */
  __IO uint16_t              RxXferCount;   /* Số byte nhận còn lại */
  DMA_HandleTypeDef          *hdmatx;       /* Con trỏ liên kết luồng DMA truyền */
  DMA_HandleTypeDef          *hdmarx;       /* Con trỏ liên kết luồng DMA nhận */
  HAL_LockTypeDef            Lock;          /* Khóa bảo vệ tài nguyên chống tranh chấp ngắt */
  __IO HAL_SPI_StateTypeDef  State;         /* Máy trạng thái hiện thời của ngoại vi SPI */
  __IO uint32_t              ErrorCode;     /* Mã lỗi phần cứng chi tiết nếu phát sinh */
} SPI_HandleTypeDef;
```

Cấu trúc cấu hình tham số `SPI_InitTypeDef` bao gồm các trường kỹ thuật chi tiết:

| Tên trường cấu hình | Kiểu dữ liệu / Giá trị hợp lệ | Ý nghĩa kỹ thuật & Hướng dẫn sử dụng |
|:---|:---|:---|
| `Mode` | `SPI_MODE_MASTER`, `SPI_MODE_SLAVE` | Chọn vai trò của STM32 là thiết bị Master làm chủ hay Slave. |
| `Direction` | `SPI_DIRECTION_2LINES`<br>`SPI_DIRECTION_2LINES_RXONLY`<br>`SPI_DIRECTION_1LINE` | Chế độ đường truyền: 2 dây song công đầy đủ (*2Lines Full-Duplex*), 2 dây chỉ nhận (*Rx Only*), hoặc 1 dây bán song công (*Half-Duplex*). |
| `DataSize` | `SPI_DATASIZE_8BIT`, `SPI_DATASIZE_16BIT` | Độ dài khung truyền mỗi giao dịch: 8-bit hoặc 16-bit. |
| `CLKPolarity` | `SPI_POLARITY_LOW`, `SPI_POLARITY_HIGH` | Cực tính `CPOL`: Mức logic của đường SCK khi rảnh rỗi. |
| `CLKPhase` | `SPI_PHASE_1EDGE`, `SPI_PHASE_2EDGE` | Pha xung `CPHA`: Lấy mẫu ở cạnh xung thứ nhất hay cạnh thứ hai. |
| `NSS` | `SPI_NSS_SOFT`<br>`SPI_NSS_HARD_INPUT`<br>`SPI_NSS_HARD_OUTPUT` | Cơ chế quản lý chân chọn Slave. **Khuyến nghị luôn chọn `SPI_NSS_SOFT`** để tự do điều khiển chân CS qua GPIO. |
| `BaudRatePrescaler` | `SPI_BAUDRATEPRESCALER_2` đến `SPI_BAUDRATEPRESCALER_256` | Bộ chia tần số Prescaler tạo xung SCK từ xung bus APB ($2, 4, 8, 16, \dots, 256$). |
| `FirstBit` | `SPI_FIRSTBIT_MSB`, `SPI_FIRSTBIT_LSB` | Thứ tự truyền bit: Bit có trọng số lớn trước (`MSB`) hay bé trước (`LSB`). |
| `TIMode` | `SPI_TIMODE_DISABLE`, `SPI_TIMODE_ENABLE` | Chuẩn giao thức TI đồng bộ khung (mặc định vô hiệu hóa: `DISABLE`). |
| `CRCCalculation` | `SPI_CRCCALCULATION_DISABLE`, `_ENABLE` | Cho phép bộ phần cứng tự tính toán mã kiểm tra toàn vẹn dữ liệu CRC. |
| `CRCPolynomial` | Số nguyên lẻ từ $1$ đến $65535$ | Đa thức CRC phần cứng (mặc định bằng $10$). |

*Bảng 15.8 – Ý nghĩa các trường cấu hình trong cấu trúc `SPI_InitTypeDef`.*

---

### 15.6.2 Bảng tra cứu tổng hợp các hàm HAL SPI thông dụng (Master API Table)

Bảng 15.9 hệ thống hóa đầy đủ các hàm API của thư viện STM32Cube HAL phục vụ điều khiển ngoại vi SPI trên STM32F4 theo chuẩn 6 cột thống nhất:

###### Bảng 15.9: Bảng tra cứu tổng hợp các hàm API HAL SPI trên STM32F4
| Hàm API HAL | Việc làm / Chức năng | Tham số chính | Kiểu trả về | Tương đương Bare-metal | Lưu ý / Lỗi thường gặp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `HAL_SPI_Init()` | Khởi tạo ngoại vi SPI theo cấu hình handle | `SPI_HandleTypeDef *hspi` | `HAL_StatusTypeDef` | Ghi `CR1`, `CR2` và gọi hàm `HAL_SPI_MspInit()` | Bắt buộc phải cấu hình xung clock RCC và chân GPIO AF5 trong `MspInit` trước khi gọi hàm này. |
| `HAL_SPI_DeInit()` | Đưa ngoại vi SPI về trạng thái mặc định sau Reset | `SPI_HandleTypeDef *hspi` | `HAL_StatusTypeDef` | Xóa bit `SPE`, ngắt xung RCC trong `MspDeInit` | Dùng khi cần chuyển đổi chức năng chân hoặc đưa chip vào chế độ tiết kiệm năng lượng sâu. |
| `HAL_SPI_Transmit()` | Truyền khối dữ liệu chặn (Polling / Blocking) | `hspi, *pData, Size, Timeout` | `HAL_StatusTypeDef` | Vòng lặp `while(!(SR & TXE)); DR = data;` | Hàm chặn CPU; tự động đọc bỏ thanh ghi DR để xóa cờ lỗi tràn `OVR` phát sinh khi truyền. |
| `HAL_SPI_Receive()` | Nhận khối dữ liệu chặn (Polling / Blocking) | `hspi, *pData, Size, Timeout` | `HAL_StatusTypeDef` | Phát byte giả, vòng lặp chờ `RXNE = 1`, đọc `DR` | **Lưu ý:** HAL phát ra chính nội dung hiện tại trong bộ đệm nhận làm byte giả. Nếu Slave đòi `0xFF`, phải nạp `0xFF` vào mảng trước! |
| `HAL_SPI_TransmitReceive()` | Phát và nhận dữ liệu đồng thời (Song công đầy đủ) | `hspi, *pTxData, *pRxData, Size, Timeout` | `HAL_StatusTypeDef` | Ghi `DR`, đồng thời chờ `RXNE` đọc `DR` | Phản ánh đúng 100% bản chất phần cứng SPI; là hàm chuẩn mực nhất để giao tiếp với Flash SPI và cảm biến. |
| `HAL_SPI_Transmit_IT()` | Bắt đầu phát dữ liệu bất đồng bộ qua cơ chế Ngắt | `hspi, *pData, Size` | `HAL_StatusTypeDef` | Nạp byte đầu, bật ngắt `TXEIE` trong `CR2` | Thoát ngay lập tức (Non-blocking); mảng `pData` phải là biến toàn cục/static, không dùng biến stack cục bộ. |
| `HAL_SPI_Receive_IT()` | Bắt đầu nhận dữ liệu bất đồng bộ qua cơ chế Ngắt | `hspi, *pData, Size` | `HAL_StatusTypeDef` | Bật ngắt `RXNEIE` và `ERRIE` trong `CR2` | Tự động phát byte giả từ ngắt; khi nhận đủ `Size` byte sẽ tự động kích hoạt callback `HAL_SPI_RxCpltCallback()`. |
| `HAL_SPI_TransmitReceive_IT()`| Bắt đầu truyền nhận song công bất đồng bộ qua Ngắt | `hspi, *pTxData, *pRxData, Size` | `HAL_StatusTypeDef` | Bật đồng thời ngắt `TXEIE`, `RXNEIE`, `ERRIE` | **Bắt buộc:** Phải kéo chân CS lên mức Cao bên trong hàm callback `HAL_SPI_TxRxCpltCallback()`, không kéo sau hàm này! |
| `HAL_SPI_Transmit_DMA()` | Phát dữ liệu tự động bằng bộ điều khiển DMA | `hspi, *pData, Size` | `HAL_StatusTypeDef` | Bật bit `TXDMAEN` trong `CR2`, kích hoạt luồng DMA | Hoàn toàn giải phóng CPU; lý tưởng để đẩy khung hình dung lượng lớn ra màn hình TFT LCD màu. |
| `HAL_SPI_Receive_DMA()` | Nhận dữ liệu tự động từ Slave vào RAM bằng DMA | `hspi, *pData, Size` | `HAL_StatusTypeDef` | Bật bit `RXDMAEN` trong `CR2`, kích hoạt luồng DMA | Tốc độ nhận cực đại, không sợ bị trễ ngắt gây lỗi tràn dữ liệu `OVR`. |
| `HAL_SPI_TransmitReceive_DMA()`| Phát và nhận dữ liệu đồng thời bằng 2 luồng DMA | `hspi, *pTxData, *pRxData, Size` | `HAL_StatusTypeDef` | Kích hoạt đồng thời cả hai luồng DMA Stream TX và RX | Cơ chế đỉnh cao đạt thông lượng cực đại cho tác vụ đọc/ghi thẻ nhớ SD hoặc Flash W25Qxx. |
| `HAL_SPI_Abort()` | Hủy ngay lập tức phiên truyền nhận đang chạy (Blocking)| `SPI_HandleTypeDef *hspi` | `HAL_StatusTypeDef` | Xóa `TXEIE`, `RXNEIE`, tắt DMA, xóa cờ `SPE` | Chuyển trạng thái ngoại vi về `HAL_SPI_STATE_READY` để sẵn sàng cho phiên giao tiếp mới sau sự cố. |
| `HAL_SPI_IRQHandler()` | Hàm xử lý phân phối sự kiện ngắt SPI tập trung | `SPI_HandleTypeDef *hspi` | `void` | Đọc `SR`, phân nhánh cờ `TXE, RXNE, OVR, MODF` | **Bắt buộc:** Phải được gọi bên trong hàm vector ngắt tương ứng trong tệp `stm32f4xx_it.c`. |
| `HAL_SPI_TxCpltCallback()` | Callback yếu thông báo đã phát xong dữ liệu qua ngắt/DMA | `SPI_HandleTypeDef *hspi` | `void` | Đoạn mã ngắt thực thi khi hoàn tất phát | Người dùng định nghĩa đè; dùng để đồng bộ tiến trình phát dữ liệu. |
| `HAL_SPI_RxCpltCallback()` | Callback yếu thông báo đã nhận đủ số byte đăng ký | `SPI_HandleTypeDef *hspi` | `void` | Đoạn mã ngắt thực thi khi nhận đủ số byte | Vị trí an toàn để bắt đầu giải mã gói tin vừa nhận được từ cảm biến. |
| `HAL_SPI_TxRxCpltCallback()` | Callback yếu thông báo hoàn tất phiên truyền nhận song công| `SPI_HandleTypeDef *hspi` | `void` | Kích hoạt khi cả hai bộ đệm TX và RX đều xong | **Vị trí chuẩn xác nhất để kéo chân CS lên mức Cao** kết thúc phiên giao dịch bất đồng bộ. |
| `HAL_SPI_ErrorCallback()` | Callback yếu thông báo phát sinh sự cố phần cứng SPI | `SPI_HandleTypeDef *hspi` | `void` | Kích hoạt khi có cờ `OVR`, `MODF`, `CRCERR` | Đọc mã lỗi bằng `HAL_SPI_GetError()`, tiến hành xóa cờ lỗi và khởi tạo lại trạng thái bus. |
| `HAL_SPI_GetState()` | Truy vấn trạng thái hoạt động hiện thời của ngoại vi SPI | `SPI_HandleTypeDef *hspi` | `HAL_SPI_StateTypeDef` | Đọc biến trạng thái nội bộ `hspi->State` | Kiểm tra xem SPI có đang rảnh rỗi (`READY`) hay đang bận truyền nhận (`BUSY_TX`, `BUSY_RX`). |
| `HAL_SPI_GetError()` | Đọc mã lỗi phần cứng chi tiết của lần thao tác gần nhất | `SPI_HandleTypeDef *hspi` | `uint32_t` | Trả về biến bitmask `hspi->ErrorCode` | Các mã lỗi: `HAL_SPI_ERROR_NONE`, `_MODF`, `_CRC`, `_OVR`, `_DMA`, `_FLAG`. |

---

### 15.6.3 Hệ thống Macro thông dụng thao tác SPI

Bảng 15.10 cung cấp danh mục các macro thao tác trực tiếp trên thanh ghi của ngoại vi SPI, giúp tăng tốc độ thực thi và tối ưu hóa tài nguyên phần mềm:

###### Bảng 15.10: Hệ thống Macro thông dụng thao tác SPI trên STM32F4
| Nhóm chức năng | Tên Macro chuẩn HAL | Cú pháp sử dụng | Tác động thanh ghi | Mục đích kỹ thuật & Trường hợp áp dụng |
| :--- | :--- | :--- | :--- | :--- |
| **Quản lý Clock RCC** | Bật xung nhịp SPI1 | `__HAL_RCC_SPI1_CLK_ENABLE()` | `RCC->APB2ENR \|= RCC_APB2ENR_SPI1EN` | Bắt buộc gọi trước khi truy xuất thanh ghi của SPI1 (bus APB2). |
| | Bật xung nhịp SPI2 | `__HAL_RCC_SPI2_CLK_ENABLE()` | `RCC->APB1ENR \|= RCC_APB1ENR_SPI2EN` | Cấp xung nhịp hoạt động cho SPI2 (trên bus APB1). |
| | Bật xung nhịp SPI3 | `__HAL_RCC_SPI3_CLK_ENABLE()` | `RCC->APB1ENR \|= RCC_APB1ENR_SPI3EN` | Cấp xung nhịp hoạt động cho SPI3 (trên bus APB1). |
| **Bật / Tắt Khối SPI**| Đánh thức ngoại vi SPI | `__HAL_SPI_ENABLE(__HANDLE__)` | `SPIx->CR1 \|= SPI_CR1_SPE` | Kích hoạt ngoại vi SPI bắt đầu phát/nhận xung nhịp trên chân vật lý. |
| | Tắt ngoại vi SPI | `__HAL_SPI_DISABLE(__HANDLE__)` | `SPIx->CR1 &= ~SPI_CR1_SPE` | Đưa SPI vào trạng thái nghỉ để tiết kiệm năng lượng hoặc thay đổi Mode. |
| **Quản lý Cờ Trạng thái**| Kiểm tra cờ trạng thái | `__HAL_SPI_GET_FLAG(__HANDLE__, __FLAG__)` | `(SPIx->SR & (__FLAG__)) != 0` | Thăm dò các cờ: `SPI_FLAG_TXE`, `SPI_FLAG_RXNE`, `SPI_FLAG_BSY`. |
| | Xóa cờ lỗi tràn bộ đệm | `__HAL_SPI_CLEAR_OVRFLAG(__HANDLE__)` | Đọc `DR` rồi đọc `SR` | **Trình tự phần cứng bắt buộc** để xóa cờ lỗi tràn dữ liệu `OVR`. |
| | Xóa cờ lỗi chế độ | `__HAL_SPI_CLEAR_MODFFLAG(__HANDLE__)` | Đọc `SR` rồi ghi `CR1` | Giải phóng cờ lỗi chế độ Master Fault `MODF` để mở khóa bus. |
| **Quản lý Ngắt Ngoại vi**| Kích hoạt nguồn ngắt | `__HAL_SPI_ENABLE_IT(__HANDLE__, __INTERRUPT__)` | Đặt bit tương ứng trong thanh ghi `CR2` | Cho phép các ngắt: `SPI_IT_TXE`, `SPI_IT_RXNE`, `SPI_IT_ERR`. |
| | Vô hiệu hóa nguồn ngắt| `__HAL_SPI_DISABLE_IT(__HANDLE__, __INTERRUPT__)`| Xóa bit tương ứng trong thanh ghi `CR2` | Tắt ngắt để tránh CPU bị ngắt liên tục khi hàng đợi rỗng. |
| **Điều khiển Chân CS** | Chọn Slave (Hạ CS = 0) | `HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_RESET)` | `GPIOB->BSRR = (1U << (12 + 16))` | Kéo đường chọn chip xuống mức thấp để kích hoạt Slave làm việc. |
| | Nhả Slave (Kéo CS = 1) | `HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_SET)` | `GPIOB->BSRR = (1U << 12)` | Kéo đường chọn chip lên mức cao để kết thúc phiên giao dịch SPI. |

---

### 15.6.4 Triển khai cấu hình phần cứng cấp thấp MSP và Quản lý Callback

Tệp `stm32f4xx_hal_msp.c` (hoặc mã sinh ra từ CubeMX) chứa hàm `HAL_SPI_MspInit()`, chịu trách nhiệm cấu hình xung nhịp, chân GPIO và vector ngắt NVIC:

```c
/* Hàm cấu hình phần cứng cấp thấp cho ngoại vi SPI2 */
void HAL_SPI_MspInit(SPI_HandleTypeDef *hspi)
{
    GPIO_InitTypeDef GPIO_InitStruct = {0};

    if (hspi->Instance == SPI2)
    {
        /* 1. Bật xung nhịp cho GPIOB và SPI2 */
        __HAL_RCC_GPIOB_CLK_ENABLE();
        __HAL_RCC_SPI2_CLK_ENABLE();

        /* 2. Cấu hình chân PB13 (SCK), PB14 (MISO), PB15 (MOSI)
         * Chế độ Alternate Function AF5, Push-Pull, tốc độ rất cao */
        GPIO_InitStruct.Pin       = GPIO_PIN_13 | GPIO_PIN_14 | GPIO_PIN_15;
        GPIO_InitStruct.Mode      = GPIO_MODE_AF_PP;
        GPIO_InitStruct.Pull      = GPIO_NOPULL;
        GPIO_InitStruct.Speed     = GPIO_SPEED_FREQ_VERY_HIGH;
        GPIO_InitStruct.Alternate = GPIO_AF5_SPI2;
        HAL_GPIO_Init(GPIOB, &GPIO_InitStruct);

        /* 3. Cấu hình ngắt trong NVIC (khi sử dụng các hàm _IT) */
        HAL_NVIC_SetPriority(SPI2_IRQn, 5, 0);
        HAL_NVIC_EnableIRQ(SPI2_IRQn);
    }
}
```

Cấu hình chân chọn chip CS (PB12) trong hàm `MX_GPIO_Init()`. **Luôn ghi mức 1 trước khi cấu hình chân**:
```c
/* Ghi mức Cao trước khi Init để tránh xung gai Thấp làm kích hoạt nhầm Slave */
HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_SET);

GPIO_InitTypeDef GPIO_InitStruct = {0};
GPIO_InitStruct.Pin   = GPIO_PIN_12;
GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;
GPIO_InitStruct.Pull  = GPIO_NOPULL;
GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
HAL_GPIO_Init(GPIOB, &GPIO_InitStruct);
```

Ví dụ triển khai ngắt bất đồng bộ đọc định danh thiết bị, nhả CS an toàn bên trong Callback:
```c
uint8_t spi_tx_buf[4] = {0x9F, 0xFF, 0xFF, 0xFF};
uint8_t spi_rx_buf[4];
volatile uint8_t is_spi_transfer_complete = 0;

void Start_SPI_Async_Read(void)
{
    /* 1. Kéo chân CS xuống mức Thấp để chọn Slave */
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_RESET);
    
    /* 2. Kích hoạt truyền nhận 4 byte qua cơ chế ngắt */
    if (HAL_SPI_TransmitReceive_IT(&hspi2, spi_tx_buf, spi_rx_buf, 4) != HAL_OK)
    {
        /* Nếu lỗi, kéo CS lên lại để bảo vệ bus */
        HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_SET);
        Error_Handler();
    }
}

/* Trình phục vụ Callback được HAL tự động gọi khi ngắt nhận đủ 4 byte */
void HAL_SPI_TxRxCpltCallback(SPI_HandleTypeDef *hspi)
{
    if (hspi->Instance == SPI2)
    {
        /* 3. KÉO CHÂN CS LÊN MỨC CAO ĐỂ KẾT THÚC GIAO DỊCH */
        HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_SET);
        
        /* Bật cờ thông báo cho luồng chính dữ liệu đã sẵn sàng trong spi_rx_buf[1..3] */
        is_spi_transfer_complete = 1;
    }
}
```

---

## 15.7 Các bài toán ứng dụng thực tế có mã nguồn hoàn chỉnh

### 15.7.1 Ứng dụng 1: Đọc mã nhận dạng JEDEC ID của chip nhớ Flash SPI W25Qxx

Dòng chip nhớ Flash nối tiếp Winbond W25Qxx (W25Q16, W25Q32, W25Q64, W25Q128) là bộ nhớ mở rộng tiêu chuẩn trong các thiết bị nhúng để lưu trữ phông chữ, hình ảnh giao diện và nhật ký dữ liệu. Thao tác chuẩn mực đầu tiên để kiểm tra đường truyền SPI có hoạt động chính xác hay không là **đọc mã nhận dạng quốc tế JEDEC ID** thông qua mã lệnh `0x9F`.

Theo datasheet W25Qxx:
- Master kéo CS xuống mức Thấp.
- Master gửi đi mã lệnh `0x9F`.
- Master phát tiếp 3 byte giả (`0xFF`) để nhận về 3 byte phản hồi từ Flash:
  - Byte 1: Mã nhà sản xuất (*Manufacturer ID* - Winbond luôn có mã là `0xEF`).
  - Byte 2: Loại bộ nhớ (*Memory Type* - thường là `0x40`).
  - Byte 3: Mã dung lượng (*Capacity Code*):
    - `0x15`: $2^{15} = 32768\text{ Kbits} = 2\text{ Mbytes}$ (W25Q16).
    - `0x16`: $2^{16} = 65536\text{ Kbits} = 4\text{ Mbytes}$ (W25Q32).
    - `0x17`: $2^{17} = 131072\text{ Kbits} = 8\text{ Mbytes}$ (W25Q64).
    - `0x18`: $2^{18} = 262144\text{ Kbits} = 16\text{ Mbytes}$ (W25Q128).
- Master kéo CS lên mức Cao để kết thúc lệnh.

```c
/* ====================================================================
 * PHIÊN BẢN 1: BARE-METAL CMSIS ĐỌC JEDEC ID CỦA W25QXX
 * ==================================================================== */
uint32_t W25Q_ReadJedecID_Baremetal(void)
{
    uint8_t id[3];

    /* 1. Kéo CS xuống mức Thấp để chọn Flash */
    SPI2_CS_LOW();

    /* 2. Gửi mã lệnh 0x9F */
    SPI2_TransferByte(0x9F);

    /* 3. Gửi 3 byte giả 0xFF để đồng thời nhận về 3 byte định danh */
    id[0] = SPI2_TransferByte(0xFF);  /* Mã nhà sản xuất (0xEF) */
    id[1] = SPI2_TransferByte(0xFF);  /* Loại bộ nhớ (0x40) */
    id[2] = SPI2_TransferByte(0xFF);  /* Dung lượng chip (0x15, 0x16, 0x17) */

    /* 4. Chờ đường truyền rảnh rỗi và nhả chân CS lên mức Cao */
    SPI2_WaitIdle();
    SPI2_CS_HIGH();

    /* Đóng gói thành số nguyên 24-bit: (ManufacturerID << 16) | (Type << 8) | Capacity */
    return ((uint32_t)id[0] << 16) | ((uint32_t)id[1] << 8) | id[2];
}

/* ====================================================================
 * PHIÊN BẢN 2: STM32CUBE HAL ĐỌC JEDEC ID CỦA W25QXX
 * ==================================================================== */
uint32_t W25Q_ReadJedecID_HAL(void)
{
    uint8_t cmd = 0x9F;
    uint8_t id[3] = {0xFF, 0xFF, 0xFF};

    /* 1. Kéo CS xuống mức Thấp */
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_RESET);

    /* 2. Truyền mã lệnh 0x9F (Thời gian chờ 100 ms) */
    HAL_SPI_Transmit(&hspi2, &cmd, 1, 100);

    /* 3. Nhận về 3 byte dữ liệu phản hồi (HAL tự phát dummy byte) */
    HAL_SPI_Receive(&hspi2, id, 3, 100);

    /* 4. Kéo CS lên mức Cao kết thúc lệnh */
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_SET);

    return ((uint32_t)id[0] << 16) | ((uint32_t)id[1] << 8) | id[2];
}
```

> [!TIP] **Chẩn đoán kết quả đọc Flash JEDEC ID**
> - Nếu kết quả trả về `0x000000`: Mạch bị chập mass đường MISO, hoặc Flash chưa được cấp nguồn $3.3\text{V}$, hoặc chân CS không kéo xuống được mức $0\text{V}$.
> - Nếu kết quả trả về `0xFFFFFF`: Đường MISO bị hở mạch (lỏng dây breadboard), hoặc Slave không phản hồi do chân CS không nối tới chip, hoặc cấu hình sai chế độ Mode SPI.
> - Nếu kết quả trả về `0xEF4017`: Giao tiếp phần cứng và phần mềm chuẩn xác 100% (Phát hiện đúng chip Winbond W25Q64 dung lượng 8MB).

---

### 15.7.2 Ứng dụng 2: Điều khiển hiển thị đa LED 7 đoạn bằng vi mạch MAX7219

MAX7219 là vi mạch điều khiển hiển thị LED ma trận / đa LED 7 đoạn (tối đa 8 chữ số) chuyên dụng. Vi mạch sử dụng giao thức nối tiếp tương thích SPI Mode 0 (`CPOL=0, CPHA=0`), truyền MSB trước, với khung dữ liệu cố định **16-bit** (bao gồm 8-bit địa chỉ thanh ghi `D15..D8` và 8-bit dữ liệu điều khiển `D7..D0`).

Dữ liệu được nạp liên tục vào thanh ghi dịch nội bộ khi chân CS (chân LOAD trên module) ở mức Thấp. Điểm đặc biệt của MAX7219 là **dữ liệu chỉ thực sự được chốt (Latch) vào thanh ghi hiển thị tại sườn xung lên (cạnh Low $\rightarrow$ High) của chân CS**!

| Tên thanh ghi | Địa chỉ nạp (Hex) | Dải giá trị dữ liệu | Ý nghĩa điều khiển |
|:---|:---:|:---:|:---|
| **Digit 0 … Digit 7** | `0x01` … `0x08` | `0x00` … `0xFF` | Dữ liệu hiển thị của chữ số từ 1 đến 8 (từ phải sang trái). |
| **Decode Mode** | `0x09` | `0x00` hoặc `0xFF` | `0x00`: Không giải mã (sáng theo từng đoạn LED); `0xFF`: Bật giải mã mã hóa BCD Code-B cho cả 8 số. |
| **Intensity** | `0x0A` | `0x00` … `0x0F` | Cài đặt độ sáng đèn LED (16 mức độ điều chế xung số, `0x08` là độ sáng trung bình). |
| **Scan Limit** | `0x0B` | `0x00` … `0x07` | Số lượng chữ số LED được quét hiển thị (`0x07`: Quét hiển thị trọn vẹn cả 8 chữ số). |
| **Shutdown** | `0x0C` | `0x00` hoặc `0x01` | `0x00`: Đưa IC vào chế độ ngủ tiết kiệm điện; `0x01`: Bật IC hoạt động bình thường. |
| **Display Test** | `0x0F` | `0x00` hoặc `0x01` | `0x01`: Bật sáng kiểm tra toàn bộ tất cả các đoạn LED; `0x00`: Chế độ hoạt động thực tế. |

*Bảng 15.11 – Bảng ánh xạ thanh ghi điều khiển của vi mạch MAX7219.*

```c
/**
 * @brief Ghi một khung lệnh 16-bit vào vi mạch MAX7219 qua SPI2.
 */
void MAX7219_WriteRegister(uint8_t reg_addr, uint8_t reg_data)
{
    /* 1. Kéo chân CS (LOAD) xuống mức Thấp để mở khung nạp */
    SPI2_CS_LOW();

    /* 2. Truyền 8-bit địa chỉ thanh ghi (MSB trước) */
    SPI2_TransferByte(reg_addr);

    /* 3. Truyền tiếp 8-bit dữ liệu điều khiển */
    SPI2_TransferByte(reg_data);

    /* 4. Chờ đường truyền rảnh rỗi */
    SPI2_WaitIdle();

    /* 5. CẠNH LÊN CỦA CHÂN CS SẼ CHỐT DỮ LIỆU VÀO MẠCH HIỂN THỊ CỦA MAX7219 */
    SPI2_CS_HIGH();
}

/**
 * @brief Khởi tạo các thông số vận hành ban đầu cho MAX7219.
 */
void MAX7219_Init(void)
{
    MAX7219_WriteRegister(0x0C, 0x01);  /* Thoát khỏi chế độ Shutdown (Bật hiển thị) */
    MAX7219_WriteRegister(0x0F, 0x00);  /* Tắt chế độ kiểm tra Display Test */
    MAX7219_WriteRegister(0x0B, 0x07);  /* Cấu hình quét trọn vẹn 8 chữ số (Digit 0..7) */
    MAX7219_WriteRegister(0x09, 0xFF);  /* Bật chế độ tự động giải mã BCD Code-B cho cả 8 số */
    MAX7219_WriteRegister(0x0A, 0x05);  /* Cài đặt độ sáng vừa phải (Mức 5/15) */
    
    /* Xóa sạch màn hình (Hiển thị trống) */
    for (uint8_t i = 1; i <= 8; i++) {
        MAX7219_WriteRegister(i, 0x0F); /* Mã 0x0F trong Code-B nghĩa là tắt số (Blank) */
    }
}

/**
 * @brief Hiển thị một số nguyên dương (0 đến 99,999,999) lên 8 LED 7 đoạn.
 */
void MAX7219_DisplayNumber(uint32_t number)
{
    for (uint8_t digit = 1; digit <= 8; digit++)
    {
        if (number > 0 || digit == 1)
        {
            uint8_t digit_value = (uint8_t)(number % 10);
            MAX7219_WriteRegister(digit, digit_value);
            number /= 10;
        }
        else
        {
            /* Xóa các chữ số 0 vô nghĩa ở phía trước */
            MAX7219_WriteRegister(digit, 0x0F);
        }
    }
}
```

---

## 15.8 Xử lý lỗi và gỡ rối (Troubleshooting Table)

### 15.8.1 Bảng các lỗi thường gặp khi lập trình SPI với HAL (Troubleshooting Table)

Bảng 15.12 đúc kết 10 lỗi kinh điển nhất mà sinh viên và kỹ sư thường gặp phải khi phát triển ứng dụng giao tiếp SPI trên STM32F4, phân tích cơ chế lỗi gốc rễ và đưa ra giải pháp khắc phục dứt điểm:

###### Bảng 15.12: 10 lỗi thường gặp kinh điển khi lập trình SPI HAL trên STM32F4
| STT | Tên lỗi thường gặp / Hiện tượng | Triệu chứng thực tế | Cơ chế lỗi gốc rễ (Root Cause) | Giải pháp triệt để |
|:---:|:---|:---|:---|:---|
| **1** | **Master đọc về toàn giá trị `0xFF`** | Gọi `HAL_SPI_Receive()` hoặc hàm đọc cảm biến luôn trả về toàn byte `0xFF` (`255`). | 1. Chân MISO bị hở mạch, lỏng dây cắm breadboard.<br>2. Chưa cấp nguồn $3.3\text{V}$ cho chip Slave.<br>3. Chân CS bị treo ở mức Cao (Slave chưa từng được chọn nên thả nổi MISO). | Kiểm tra nguồn Slave; dùng đồng hồ vạn năng đo thông mạch chân MISO; dùng Oscilloscope kiểm tra xem chân CS có thực sự kéo xuống mức Thấp ($0\text{V}$) khi truyền hay không. |
| **2** | **Master đọc về toàn giá trị `0x00`** | Dữ liệu trả về luôn bằng `0x00` bất kể ghi lệnh gì vào ngoại vi. | 1. Đường MISO bị chạm chập xuống mass (GND).<br>2. Slave chưa kịp hoàn tất chu trình khởi động nội bộ sau khi cấp nguồn (đang bị treo Reset). | Kiểm tra đoản mạch MISO-GND; bổ sung thời gian trễ trễ khởi động `HAL_Delay(10)` sau khi cấp nguồn trước khi gửi lệnh SPI đầu tiên. |
| **3** | **Dữ liệu đọc về bị lệch 1-bit hoặc sai lệch giá trị** | Đọc thanh ghi trả về giá trị bị dịch trái/phải 1 bit (ví dụ nhận `0x3A` thay vì `0x75`), hoặc chập chờn không ổn định. | Cấu hình sai chế độ **Mode SPI (CPOL và CPHA)**. Master và Slave bắt mẫu ở các cạnh xung nhịp đối lập nhau khiến bit đầu tiên bị bỏ qua hoặc bit cuối bị đọc hai lần. | Tra cứu kỹ mục *Timing Characteristics* trong datasheet của chip ngoại vi; đối chiếu chính xác cực tính SCK lúc rảnh và cạnh bắt mẫu (Mode 0 vs Mode 3). |
| **4** | **Dữ liệu bị lỗi ngẫu nhiên khi tăng tần số xung nhịp** | Ở tốc độ thấp ($1\text{ MHz}$) thì chạy tốt; khi tăng tốc độ lên $10.5\text{ MHz}$ hoặc $21\text{ MHz}$ thì dữ liệu bị méo mó, tỷ lệ lỗi bit tăng cao. | 1. Dây cắm breadboard quá dài ($> 15\text{ cm}$) tạo điện dung ký sinh lớn làm méo sườn xung nhịp SCK.<br>2. Quên nối chung đường Mass (GND) giữa vi điều khiển và mạch ngoại vi. | Cắt ngắn dây nối ($< 5\text{ cm}$); bắt buộc nối chung đường đất GND; chọn bộ chia Prescaler an toàn (`SPI_BAUDRATEPRESCALER_16`); thiết kế mạch in có mặt phẳng đất (Ground Plane) liên tục. |
| **5** | **Đèn LED trên Kit nhấp nháy điên cuồng và tín hiệu bị méo** | Khi chạy chương trình SPI thì đèn LED1 (PA6) hoặc LED2 (PA7) trên kit F4VE chớp tắt liên tục, dữ liệu đọc về từ cảm biến bị sai. | Sử dụng ngoại vi **SPI1 mặc định trên PA5, PA6, PA7**. Chân PA6 và PA7 bị mạch LED trên kit kéo dòng, làm suy hao biên độ điện áp tín hiệu SPI. | Chuyển toàn bộ cấu hình sang **ngoại vi SPI2** (PB12 làm CS, PB13 làm SCK, PB14 làm MISO, PB15 làm MOSI) theo đúng quy chuẩn giáo trình. |
| **6** | **Khóa cứng mạch nhận do cờ lỗi tràn `OVR` (Overrun Error)** | Sau khi truyền vài byte thành công, các lần nhận sau đó hoàn toàn không nhận được dữ liệu mới, hàm báo lỗi `HAL_SPI_ERROR_OVR`. | Không đọc thanh ghi `SPI_DR` sau mỗi lần truyền. Dữ liệu cũ còn đọng trong bộ đệm bị dữ liệu mới ghi đè, phần cứng kích hoạt cờ `OVR` và khóa toàn bộ mạch nhận. | Luôn luôn đọc thanh ghi `SPI_DR` sau khi cờ `RXNE = 1`; nếu dùng HAL, thực hiện macro `__HAL_SPI_CLEAR_OVRFLAG(hspi)` để xóa sạch lỗi và khôi phục hoạt động. |
| **7** | **Slave đáp ứng đúng ở lệnh đầu tiên nhưng tê liệt ở các lệnh sau** | Gửi lệnh đọc định danh ID chạy đúng, nhưng gửi tiếp lệnh đọc dữ liệu thì Slave không phản hồi hoặc trả về byte rác. | Master **quên kéo chân CS lên mức Cao giữa hai lệnh độc lập**. Mạch logic của Slave yêu cầu phải có một cạnh lên của CS để kết thúc phiên lệnh cũ và nhận diện lệnh mới. | Bắt buộc phải thực hiện cặp lệnh: Kéo CS xuống Thấp $\rightarrow$ Truyền lệnh & dữ liệu $\rightarrow$ Chờ `SPI_WaitIdle()` $\rightarrow$ **Kéo CS lên Cao** để chốt lệnh! |
| **8** | **Khởi tạo nhiều Slave nhưng một số Slave không đáp ứng** | Hệ thống mắc song song nhiều Slave; sau khi nạp code, chỉ có 1 Slave chạy, các Slave còn lại không nhận diện được. | Sau khi Reset, các chân GPIO làm CS ở trạng thái nổi (Floating). Trước khi Master cấu hình, chân CS của Slave 2 bị trôi xuống thấp và nhận nhầm các byte cấu hình gửi cho Slave 1. | Gắn thêm điện trở kéo lên ngoài $10\text{ k}\Omega$ cho tất cả các đường CS; trong phần mềm, kéo toàn bộ các chân CS lên mức Cao trước khi gọi bất kỳ hàm khởi tạo Slave nào. |
| **9** | **Đường tín hiệu MISO bị méo điện áp khi ghép nhiều Slave** | Khi cắm đồng thời 2 Slave vào bus, mức điện áp Cao trên MISO bị sụt xuống còn $1.8\text{V} - 2.2\text{V}$, Master không đọc được mức logic 1. | Slave không được chọn (CS = 1) nhưng không ngắt chân MISO về trạng thái trở kháng cao (High-Z), gây tranh chấp dòng điện trên đường MISO dùng chung. | Kiểm tra datasheet xem Slave có hỗ trợ ngắt Tri-state hay không; nếu không, bổ sung IC đệm 3 trạng thái 74HC125 bên ngoài điều khiển bởi chân CS của Slave đó. |
| **10** | **Kéo chân CS lên mức Cao quá sớm làm cắt cụt byte cuối** | Byte cuối cùng truyền cho thiết bị ngoại vi luôn bị mất bit hoặc Slave báo lỗi khung truyền (Frame Error). | Lập trình viên kéo chân CS lên mức Cao ngay khi cờ `TXE = 1`. Cờ `TXE` chỉ báo thanh ghi đệm đã trống, nhưng byte cuối cùng vẫn đang nằm trong thanh ghi dịch và đang phát dở trên chân MOSI! | Luôn luôn kiểm tra cờ bận **`SPI_SR_BSY == 0`** (sử dụng hàm `SPI2_WaitIdle()`) để đảm bảo xung nhịp SCK đã kết thúc hoàn toàn trước khi kéo chân CS lên mức Cao. |

---

### 15.8.2 Kỹ thuật kiểm tra đo kiểm bằng Logic Analyzer và Máy hiện sóng

Khi gỡ lỗi đường truyền SPI, quan sát trực quan bằng máy đo là giải pháp nhanh chóng và chính xác nhất:
1. **Sử dụng bộ phân tích logic (Logic Analyzer - Saleae / 24MHz 8-Channel):**
   - Kẹp 4 kênh đo vào 4 chân: Chân 0 $\rightarrow$ `CS`, Chân 1 $\rightarrow$ `SCK`, Chân 2 $\rightarrow$ `MOSI`, Chân 3 $\rightarrow$ `MISO`.
   - Cài đặt bộ giải mã phần mềm (SPI Decoder): Chọn đúng chân, chọn chế độ `Mode 0 (CPOL=0, CPHA=0)`, chọn `MSB First`, độ dài `8-bit`, tín hiệu chọn chip `Enable: CS Active Low`.
   - Phần mềm sẽ tự động biên dịch các chuỗi xung vuông thành các giá trị số Hexadecimal rõ ràng, giúp đối chiếu tức thời giữa dữ liệu Master phát và Slave phản hồi.
2. **Sử dụng máy hiện sóng (Oscilloscope):**
   - Dùng que đo kiểm tra chất lượng dạng sóng xung nhịp SCK ở tần số cao. Nếu đỉnh xung bị bo tròn (dạng tích phân RC) hoặc có hiện tượng gai xung (Overshoot/Ringing), cần hạ tốc độ Prescaler hoặc hàn thêm điện trở nối tiếp $22\ \Omega - 33\ \Omega$ trên đường SCK để triệt tiêu phản xạ đường truyền.

---

## 15.9 Các biến thể mở rộng của chuẩn SPI

Nhờ tính mở và linh hoạt của chuẩn thực tế, trong công nghiệp đã phát triển nhiều biến thể SPI chuyên biệt:
1. **SPI 3 dây (3-Wire Half-Duplex SPI):**
   - Loại bỏ chân MISO, chỉ dùng 1 đường dây dữ liệu hai chiều duy nhất (thường ký hiệu là `SDA` hoặc `SDIO`) kết hợp với `SCK` và `CS`.
   - Thường gặp trong các cảm biến áp suất siêu nhỏ hoặc màn hình LCD kích thước nhỏ. Ngoại vi SPI của STM32F4 hỗ trợ chế độ này thông qua bit `BIDIMODE` và `BIDIOE` trong thanh ghi `SPI_CR1`.
2. **Dual SPI (2-Bit Data SPI):**
   - Sử dụng đồng thời cả hai chân MISO và MOSI làm đường truyền dữ liệu 2 chiều song song. Trong mỗi chu kỳ xung nhịp SCK, hệ thống truyền/nhận được **2 bit dữ liệu**, giúp nhân đôi thông lượng so với SPI tiêu chuẩn.
3. **Quad SPI (QSPI - 4-Bit Data SPI):**
   - Bổ sung thêm hai đường dữ liệu (`IO2` và `IO3`), truyền đồng thời **4 bit (1 nibble) trong một chu kỳ xung nhịp**. Đây là giao tiếp tiêu chuẩn cho các dòng bộ nhớ Flash dung lượng cao thế hệ mới, cho phép vi điều khiển thực thi mã trực tiếp từ bộ nhớ ngoài (Execute-in-Place - XIP) với tốc độ tương đương bus song song.
4. **Microwire (Chuẩn giao tiếp 3 dây của National Semiconductor):**
   - Tiền thân của chuẩn SPI; hoạt động ở chế độ bán song công, cố định ở Mode 0 (`CPOL=0, CPHA=0`) với tốc độ xung nhịp thường thấp hơn ($< 2\text{ MHz}$).
5. **SPI vi sai (Differential SPI qua chuẩn giao tiếp LVDS):**
   - Chuyển đổi các tín hiệu SCK, MOSI, MISO sang dạng tín hiệu vi sai (mỗi tín hiệu gồm cặp dây $+/-$) để truyền dẫn dữ liệu tốc độ cao trong môi trường công nghiệp có nhiễu điện từ trường cực mạnh hoặc kéo dài khoảng cách truyền lên hàng chục mét.

---

## 15.10 Tóm tắt kiến thức then chốt toàn chương

1. **Bản chất giao tiếp SPI:** Là chuẩn truyền thông nối tiếp đồng bộ, song công đầy đủ (Full-Duplex), một Master điều khiển nhiều Slave thông qua các chân chọn chip `CS` độc lập. Tầng đệm Push-Pull mang lại tốc độ cao vượt trội ($1\text{ MHz} - 42\text{ MHz}$).
2. **Nguyên lý dịch vòng thanh ghi:** Dữ liệu được hoán đổi đồng thời giữa Master và Slave. Muốn đọc 1 byte từ Slave, Master bắt buộc phải phát đi một **byte giả (Dummy Byte)**.
3. **Bốn chế độ vận hành (Mode 0 đến Mode 3):** Được xác lập bởi `CPOL` (mức SCK khi rảnh) và `CPHA` (cạnh xung bắt mẫu). Mode 0 (`0,0`) và Mode 3 (`1,1`) là hai chế độ chiếm ưu thế tuyệt đối trong công nghiệp. Master và Slave bắt buộc phải chạy cùng Mode.
4. **Tránh xung đột chân trên Kit STM32F407VET6:** Tuyệt đối không dùng SPI1 mặc định vì xung đột với LED1 (PA6), LED2 (PA7) và bộ DAC. Toàn bộ giáo trình chuẩn hóa sử dụng **SPI2 trên PB12 (CS), PB13 (SCK), PB14 (MISO), PB15 (MOSI)**.
5. **Quản lý Software NSS:** Đặt `SSM = 1` và `SSI = 1` trong `SPI_CR1` để loại bỏ nguy cơ lỗi chế độ `MODF`, sau đó điều khiển chân chọn chip CS độc lập bằng phần mềm qua chân GPIO.
6. **Kỹ thuật lập trình Bare-metal:** Trình tự truyền nhận: Chờ `TXE = 1` $\rightarrow$ ghi `DR` $\rightarrow$ chờ `RXNE = 1` $\rightarrow$ **bắt buộc đọc `DR`** để xóa cờ và tránh lỗi tràn `OVR`. Trước khi kéo chân CS lên mức Cao, bắt buộc phải chờ cờ bận **`BSY = 0`**.
7. **Thư viện chuẩn STM32Cube HAL:** Khai thác các hàm `HAL_SPI_Transmit()`, `HAL_SPI_Receive()`, `HAL_SPI_TransmitReceive()` ở chế độ Polling, Interrupt hoặc DMA. Chân CS luôn được điều khiển chủ động bằng `HAL_GPIO_WritePin()`.
8. **Đa Slave:** Mắc song song yêu cầu chân CS của tất cả các Slave chưa chọn phải ở mức Cao và chân MISO của chúng phải ở trạng thái trở kháng cao (High-Z).

---

## 15.11 Câu hỏi ôn tập và Bài tập tự luyện

### 15.11.1 Câu hỏi lý thuyết
1. **Câu 1:** Tại sao giao tiếp SPI được gọi là giao tiếp song công đầy đủ (Full-Duplex)? Trình bày nguyên lý hoạt động của cặp thanh ghi dịch bên trong Master và Slave, từ đó giải thích vì sao muốn đọc 1 byte dữ liệu từ Slave thì Master vẫn bắt buộc phải phát đi một byte.
2. **Câu 2:** Định nghĩa ý nghĩa vật lý của hai tham số `CPOL` và `CPHA`. Vẽ giản đồ thời gian minh họa dạng sóng của xung SCK và dữ liệu MOSI cho hai chế độ Mode 0 và Mode 3.
3. **Câu 3:** Lập bảng so sánh đối chiếu giữa giao tiếp SPI và I2C về các tiêu chí: Số dây truyền dẫn, kiểu tầng đệm ngõ ra, cơ chế chọn thiết bị, tốc độ truyền và cơ chế phát hiện lỗi. Trong ứng dụng đọc cảm biến nhiệt độ chu kỳ 1 giây và ứng dụng hiển thị màn hình LCD màu $320 \times 240$, giao thức nào là lựa chọn tối ưu? Giải thích lý do.
4. **Câu 4:** Giải thích hiện tượng tranh chấp bus (Bus Contention) trên đường MISO khi ghép nhiều Slave theo cấu hình song song. Trạng thái trở kháng cao (Tri-State) giải quyết vấn đề này như thế nào?
5. **Câu 5:** Tại sao sau khi Reset vi điều khiển, các chân GPIO dùng làm CS bắt buộc phải được phần mềm kéo lên mức logic Cao ngay lập tức trước khi khởi tạo ngoại vi SPI?

### 15.11.2 Bài tập tính toán định lượng
6. **Bài 1:** Ngoại vi SPI2 của STM32F407 gắn trên bus APB1 có tần số $f_{\text{PCLK1}} = 42\text{ MHz}$. Nếu cấu hình trường `BR[2:0] = 010b` trong thanh ghi `SPI_CR1`:
   - Tính tần số xung nhịp phát ra trên chân SCK.
   - Tính thời gian lý thuyết tối thiểu để Master truyền nhận một khối dữ liệu dung lượng $1\text{ KB}$ ($1024\text{ bytes}$) ở chế độ song công.
7. **Bài 2:** Yêu cầu thiết kế đặt ra là cần cấu hình ngoại vi SPI1 (trên bus APB2, tần số $f_{\text{PCLK2}} = 84\text{ MHz}$) để giao tiếp với chip nhớ Flash có tốc độ SCK cực đại cho phép là $12\text{ MHz}$. Hãy chọn giá trị nạp vào trường `BR[2:0]` để đạt tốc độ SCK cao nhất mà không vượt quá ngưỡng cho phép, và tính tần số SCK thực tế đạt được.
8. **Bài 3:** Một bộ điều khiển LED ma trận gồm 4 vi mạch 74HC595 (mỗi IC có thanh ghi dịch 8-bit) ghép nối tiếp theo mô hình chuỗi cúc áo (Daisy Chain). Để cập nhật toàn bộ trạng thái của 32 bóng LED, Master cần phát ra tối thiểu bao nhiêu xung nhịp SCK? Cần điều khiển chân CS như thế nào để dữ liệu đồng loạt xuất hiện ra các chân ngõ ra?

### 15.11.3 Bài tập lập trình thực hành
9. **Bài 4:** Dựa trên cấu hình ngoại vi SPI2 Bare-metal đã học, hãy viết hàm `uint8_t W25Q_ReadStatusReg(void)` để đọc giá trị thanh ghi trạng thái 1 (Status Register 1, mã lệnh `0x05`) của chip nhớ Flash W25Qxx. Kiểm tra bit `BUSY` (bit 0) và trả về 1 nếu Flash đang bận ghi/xóa, trả về 0 nếu Flash đã rảnh rỗi.
10. **Bài 5:** Viết chương trình hoàn chỉnh sử dụng thư viện STM32Cube HAL kết hợp Timer ngắt chu kỳ 1 giây: Cứ sau mỗi giây, chương trình tự động đọc mã JEDEC ID của Flash W25Qxx qua SPI2; nếu byte đầu tiên đọc về đúng bằng `0xEF` (Winbond), hãy bật sáng đèn LED1 trên chân PA6, ngược lại nếu sai hoặc mất kết nối thì nhấp nháy cảnh báo.
11. **Bài 6:** Viết chương trình điều khiển IC MAX7219 hiển thị đồng hồ đếm giây từ `0` đến `9999` (sử dụng bộ đếm thời gian thực SysTick không chặn đã học ở Chương 05).
12. **Bài 7:** Nâng cấp hàm khởi tạo `SPI2_Baremetal_Init(uint8_t spi_mode)` nhận tham số đầu vào là số Mode ($0$ hoặc $3$). Hàm sẽ tự động cấu hình các bit `CPOL` và `CPHA` tương ứng khi ngoại vi đang ở trạng thái tắt (`SPE = 0`).

---

## 15.12 Tài liệu tham khảo

1. **STMicroelectronics**, *RM0090: Reference manual – STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Section 28: Serial Peripheral Interface (SPI).
2. **STMicroelectronics**, *STM32F407xx Datasheet – Production data*, Table 9: Alternate function mapping (AF5/AF6 SPI pinouts) & Table 51: SPI characteristics.
3. **STMicroelectronics**, *UM1725 User Manual: Description of STM32F4 HAL and LL drivers*, Chapter: HAL SPI Generic Driver.
4. **Motorola / Freescale Semiconductor**, *SPI Block Guide V04.01*, Technical Specification Document.
5. **Winbond Electronics Corporation**, *W25Q64JV: 3V 64M-Bit Serial Flash Memory with dual/quad SPI and QPI Datasheet*, Revision J.
6. **Maxim Integrated**, *MAX7219/MAX7221: Serially Interfaced, 8-Digit LED Display Drivers Datasheet*, 19-4452; Rev 4.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 14: Giao tiếp I2C](Chuong_14_Giao_Tiep_I2C.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 16: Giao tiếp 1-Wire →](Chuong_16_Giao_Tiep_1_Wire.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_15 #spi #sck #mosi #miso #cs #nss #full_duplex #shift_register #cpol #cpha #spi_mode #w25qxx #max7219 #bare_metal #hal_spi
