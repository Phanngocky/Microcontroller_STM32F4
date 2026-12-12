> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 10: Bộ chuyển đổi tương tự - số (ADC) và DAC](Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 12: Đọc Ghi bộ nhớ FLASH nội vi STM32F4 →](Chuong_12_Doc_Ghi_Bo_Nho_FLASH_Noi_Vi_STM32F4.md)

---

# Chương 11: Truyền thông nối tiếp UART và USART


> [!NOTE]
> **Tóm tắt nội dung chương:**
> - Bản chất của truyền thông nối tiếp (Serial) đối chiếu truyền thông song song (Parallel); phân biệt truyền thông đồng bộ (Synchronous - USART) và bất đồng bộ (Asynchronous - UART).
> - Khung truyền dữ liệu tiêu chuẩn (Data Frame): Bit mồi Start bit, độ dài từ dữ liệu 8-bit hoặc 9-bit (Word Length), cơ chế kiểm tra tính toàn vẹn Parity (Chẵn/Lẻ) và số lượng Stop bits.
> - Cơ sở toán học tính tốc độ truyền Baudrate: Thanh ghi `USART_BRR`, hệ số chia `USARTDIV`, kỹ thuật lấy mẫu dư Oversampling by 16 (`OVER8 = 0`) và by 8 (`OVER8 = 1`), `DIV_Mantissa` và `DIV_Fraction`; bảng tính sai số Baudrate bám sát xung nhịp bus APB1 (42 MHz) và APB2 (84 MHz).
> - Cấu tạo khối truyền nhận đệm kép: Thanh ghi đệm phát (TDR), thanh ghi dịch phát (Transmit Shift Register), thanh ghi đệm nhận (RDR), thanh ghi dịch nhận (Receive Shift Register); các cờ trạng thái `TXE`, `TC`, `RXNE`, `IDLE` và các cờ lỗi phần cứng `ORE`, `FE`, `NF`, `PE`.
> - Kỹ thuật chuyển hướng hàm `printf()` chuẩn (`<stdio.h>`) qua UART để xuất log gỡ lỗi trên máy tính cho cả GCC và Keil MDK.
> - Hai giải pháp thu thập dữ liệu UART nâng cao: Ngắt kết hợp hàng đợi vòng **Ring Buffer** (hàng đợi vòng) và ngắt **IDLE Line kết hợp DMA Circular** để nhận gói tin có độ dài thay đổi tự động không tốn CPU.
> - Lập trình thực chiến song song: Bare-Metal CMSIS (thao tác trực tiếp thanh ghi bitmask) và Thư viện chuẩn STM32Cube HAL.
> - Lộ trình HAL gồm 9 nội dung thực hành API: truyền 1 ký tự, truyền chuỗi, nhận 1 ký tự, nhận chuỗi bằng Polling; truyền và nhận bằng ngắt; nhận bằng ngắt kết hợp Ring Buffer; xử lý lỗi `ORE`, `FE`, `NE`, `PE`; truyền nhận bằng DMA.
> - Phân tích chuyên sâu cấu trúc `UART_HandleTypeDef`, `UART_InitTypeDef`, Bảng Master API tra cứu 19 hàm HAL UART, Hệ thống 15 Macro tăng tốc và bảng chẩn đoán 10 lỗi thường gặp.
> - Bốn bài ứng dụng thực tế hoàn chỉnh: Giao diện dòng lệnh (CLI) điều khiển LED D1, D3 trên kit F4VE, nhận chuỗi bằng Ring Buffer, nhận gói tin bằng IDLE + DMA Circular, và mạng RS-485 Half-Duplex (PC0); kèm kỹ thuật loopback PA9 nối PA10 để tự kiểm tra khi chưa có mạch USB-TTL.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có khả năng:
> 1. Trình bày cấu trúc khung truyền bất đồng bộ UART (Start, dữ liệu 8 hoặc 9 bit, Parity, Stop) và sự khác biệt giữa UART và USART đồng bộ theo chuẩn RM0090.
> 2. Tính hệ số chia `USARTDIV`, `DIV_Mantissa` và `DIV_Fraction` nạp vào `USART_BRR` ở chế độ OVER16 và OVER8, với bus APB1 (42 MHz) và APB2 (84 MHz).
> 3. Phân biệt được hoạt động phần cứng của thanh ghi đệm kép (TDR / RDR) và ý nghĩa các cờ trạng thái `TXE`, `TC`, `RXNE`, `IDLE`.
> 4. Xử lý các lỗi phần cứng truyền thông: Overrun (`ORE`), Framing Error (`FE`), Noise (`NF`), Parity Error (`PE`).
> 5. Cấu hình chuyển hướng `printf` qua UART để xuất log gỡ lỗi trên máy tính.
> 6. Sử dụng các hàm API HAL UART ở ba chế độ Polling, IT, DMA, đi từ truyền nhận một ký tự đến chuỗi, và các macro đọc, xóa cờ tối ưu hóa tốc độ.
> 7. Nhận biết và phòng tránh các lỗi thường gặp: `ORE` khóa nhận, thiếu `volatile`, nhầm cờ `TXE` và `TC` trong RS-485, sai `HSE_VALUE`.
> 8. Viết hàng đợi vòng (Ring Buffer) và nhận gói tin độ dài thay đổi bằng ngắt IDLE Line kết hợp DMA.

> [!NOTE] **Kiến thức cần có và lộ trình tiếp cận 6 bước (tích hợp DMA)**
> - **Kiến thức nền tảng:** Cấu trúc Bus Matrix, `APB1 (/4 → 42 MHz)` và `APB2 (/2 → 84 MHz)` từ `HSE 8 MHz` (Chương 02); con trỏ và `struct` trong C (Chương 03); chân GPIO chế độ Alternate Function `AF7` (Chương 04); kiến trúc ngắt NVIC (Chương 06).
> - **Trình tự học ngoại vi tích hợp DMA:** Kiến thức DMA được lồng ghép trực tiếp vào đúng nhu cầu của UART theo 6 bước: *(1) Nguyên lý khung truyền & Baudrate → (2) Thanh ghi & cờ trạng thái → (3) Truyền nhận Polling → (4) Ngắt kết hợp Ring Buffer → (5) Tích hợp DMA (`Memory-to-Peripheral` / `Peripheral-to-Memory`) kết hợp ngắt `IDLE` → (6) So sánh ưu, nhược điểm ba phương pháp (Mục 11.8.2.10)*. Tài liệu tra cứu chuyên sâu về bộ điều khiển DMA nằm tại [Phụ lục D: Tham chiếu kiến trúc DMA](Phu_Luc_D_Tham_Chieu_Kien_Truc_Bo_Dieu_Khien_DMA_STM32F4.md).

---

## 11.1 Tổng quan về Truyền thông Nối tiếp và Giao thức UART/USART

Vi điều khiển trao đổi dữ liệu nhị phân với máy tính, cảm biến hoặc vi điều khiển khác theo hai phương thức vật lý cốt lõi:

```text
               SO SÁNH HAI PHƯƠNG THỨC TRUYỀN THÔNG DỮ LIỆU
 1. TRUYỀN THÔNG SONG SONG (PARALLEL):
    MCU (Bên phát)                                  Thiết bị (Bên nhận)
    ┌──────────┐   Dây D0 (Bit 0) ────────────────►┌──────────┐
    │          │   Dây D1 (Bit 1) ────────────────►│          │  • Ưu điểm: Tốc độ cực nhanh.
    │          │   Dây D2 (Bit 2) ────────────────►│          │  • Nhược điểm: Tiêu tốn nhiều
    │          │   ...                             │          │    chân I/O, dây cáp cồng kềnh,
    │          │   Dây D7 (Bit 7) ────────────────►│          │    dễ lệch pha (Clock Skew)
    └──────────┘   Dây Clock ─────────────────────►└──────────┘    khi kéo dài khoảng cách.
                   (Truyền 8-bit trong 1 nhịp)

 2. TRUYỀN THÔNG NỐI TIẾP (SERIAL):
    MCU (Bên phát)                                  Thiết bị (Bên nhận)
    ┌──────────┐                                   ┌──────────┐  • Ưu điểm: Tiết kiệm tối đa
    │  TDR     │   Dây TX ────► 1 0 1 1 0 0 1 0 ──►│   RDR    │    chân I/O (chỉ cần 2 dây),
    │ [Shift]  │   Dây RX ◄─────────────────────── │  [Shift] │    dây dẫn gọn nhẹ, truyền
    │ Register │   Dây GND ─────────────────────── │ Register │    được khoảng cách xa.
    └──────────┘                                   └──────────┘  • Nhược điểm: Băng thông trên
                   (Truyền tuần tự từng bit một)                   1 chu kỳ thấp hơn song song.
```

### 11.1.1 Phân biệt Truyền thông Đồng bộ (Synchronous) và Bất đồng bộ (Asynchronous)

| Tiêu chí kỹ thuật | Truyền thông Đồng bộ (Synchronous) | Truyền thông Bất đồng bộ (Asynchronous) |
|:---|:---|:---|
| **Đường dây xung Clock** | Có đường dây xung nhịp chung (`SCLK`, `SCL`). | Không có dây clock; hai bên tự căn thời gian. |
| **Cơ chế đồng bộ hóa** | Bên nhận lấy mẫu bit tại sườn xung clock chung. | Dựa vào **Start bit** để khởi động lại bộ đếm thời gian nội bộ. |
| **Tốc độ truyền (Baudrate)** | Do Master quyết định qua tần số clock. | Hai bên **phải cài đặt cùng một tốc độ**. |
| **Hiệu suất truyền tải** | Cao (không tốn bit mồi Start, Stop). | Thấp hơn do mỗi byte có thêm ít nhất 2 bit phụ (Start, Stop). |
| **Giao thức tiêu biểu** | SPI, I2C, USART Đồng bộ, I2S. | **UART**, RS-232, RS-485. |

### 11.1.2 Phân biệt giữa UART và USART trên STM32F4

- **UART (Universal Asynchronous Receiver-Transmitter):** Khối phần cứng chỉ hỗ trợ truyền bất đồng bộ, dùng 2 chân: `TX` (phát) và `RX` (nhận).
- **USART (Universal Synchronous/Asynchronous Receiver-Transmitter):** Khối mở rộng của UART. Ngoài chế độ bất đồng bộ giống UART, USART còn hỗ trợ:
  - **Chế độ đồng bộ (Synchronous Mode):** Xuất thêm chân xung nhịp `CK` (Serial Clock) để truyền đồng bộ với thiết bị như thẻ nhớ SPI, thanh ghi dịch.
  - Chế độ Smartcard (ISO 7816-3), chế độ hồng ngoại IrDA SIR, chế độ mạng cục bộ LIN (Local Interconnect Network) và chế độ điều khiển luồng phần cứng CTS/RTS.

Trên vi điều khiển **STM32F407VET6**, nhà sản xuất STMicroelectronics tích hợp tới **6 bộ USART/UART**:
- **USART1, USART6:** Nằm trên trục bus ngoại vi tốc độ cao **APB2** (xung nhịp bus tối đa 84 MHz), có khả năng đạt tốc độ truyền lên tới **10,5 Mbps** (chế độ $\text{OVER8} = 1$).
- **USART2, USART3, UART4, UART5:** Nằm trên trục bus **APB1** (xung nhịp bus tối đa 42 MHz), có khả năng đạt tốc độ truyền lên tới **5,25 Mbps** (chế độ $\text{OVER8} = 1$).

<div align="center">

![Hình 11.1: Sơ đồ khối kiến trúc phần cứng bộ ngoại vi USART (Trích từ RM0090 Figure 296)](assets/ch12/fig_296_usart_block_diagram.png)

*Hình 11.1 – Sơ đồ khối kiến trúc phần cứng bộ ngoại vi USART [RM0090, Figure 296].*

</div>

#### Nguyên lý hoạt động và chức năng các khối bên trong ngoại vi USART

Theo tài liệu STMicroelectronics RM0090 (Chương 30 - Universal Synchronous Asynchronous Receiver Transmitter), ngoại vi USART trên STM32F407 được cấu trúc thành các khối chức năng phần cứng chuyên biệt:

1. **Khối truyền dữ liệu (Transmitter Block):**
   - **Thanh ghi dữ liệu truyền TDR (Transmit Data Register):** Là nửa đệm ghi của thanh ghi kép `USART_DR`. Khi phần mềm ghi một byte/word vào `USART_DR`, dữ liệu được nạp vào TDR.
   - **Thanh ghi dịch truyền (Transmit Shift Register):** Khi thanh ghi dịch truyền sẵn sàng, dữ liệu song song từ TDR sẽ được chuyển tự động sang thanh ghi dịch. Tại đây, mạch logic sẽ thêm bit Start (mức 0), các bit dữ liệu từ LSB đến MSB, bit kiểm tra chẵn lẻ Parity (nếu được bật) và các bit Stop (mức 1), sau đó dịch nối tiếp từng bit đưa ra chân TX.
   - **Cờ trạng thái truyền:**
     - `TXE` (Transmit Data Register Empty): Bật lên mức 1 ngay khi dữ liệu từ TDR được chuyển sang thanh ghi dịch. Phần mềm có thể ghi byte tiếp theo vào `USART_DR` mà không cần đợi byte trước truyền xong ra chân TX.
     - `TC` (Transmission Complete): Bật lên mức 1 khi toàn bộ khung truyền (bao gồm cả bit Stop cuối cùng) đã xuất hoàn tất ra đường truyền TX và không còn dữ liệu chờ trong TDR.

2. **Khối nhận dữ liệu (Receiver Block):**
   - **Thanh ghi dịch nhận (Receive Shift Register):** Tiếp nhận luồng bit nối tiếp từ chân RX ở tốc độ Baud quy định, sau khi nhận đủ khung sẽ chuyển đổi thành dữ liệu song song.
   - **Thanh ghi dữ liệu nhận RDR (Receive Data Register):** Là nửa đệm đọc của thanh ghi `USART_DR`. Dữ liệu từ thanh ghi dịch nhận được chuyển tự động vào RDR và chốt cờ `RXNE` (Read Data Register Not Empty) lên mức 1 để thông báo cho CPU hoặc DMA đọc dữ liệu.
   - **Mạch lấy mẫu dữ liệu và khử nhiễu (Data Recovery / Oversampling):** Ngoại vi lấy mẫu đường truyền RX với tốc độ gấp 16 lần (`OVER8 = 0`) hoặc 8 lần (`OVER8 = 1`) tốc độ Baud. Mạch sử dụng thuật toán bỏ phiếu đa số (Majority Vote 3 mẫu ở giữa bit) để xác định chính xác mức logic thực tế và loại trừ xung nhiễu ngắn hạn.
   - **Các cờ báo lỗi phần cứng:** `ORE` (Overrun Error - dữ liệu mới ghi đè khi RDR chưa kịp đọc), `NE` (Noise Error - phát hiện xung nhiễu), `FE` (Framing Error - sai dạng bit Stop), `PE` (Parity Error - sai bit chẵn lẻ).

3. **Bộ tạo tốc độ Baud (Baud Rate Generator - `USART_BRR`):**
   - Nhận xung nhịp từ bus ngoại vi tương ứng:
     - Bus APB1 (cấp cho USART2, USART3, UART4, UART5): $f_{\text{PCLK1}} = 42\text{ MHz}$.
     - Bus APB2 (cấp cho USART1, USART6): $f_{\text{PCLK2}} = 84\text{ MHz}$.
   - Sử dụng thanh ghi 16-bit `USART_BRR` bao gồm phần nguyên 12-bit `DIV_Mantissa` và phần thập phân 4-bit `DIV_Fraction` để chia nhỏ tần số xung nhịp bus, cho phép thiết lập chính xác các tốc độ Baud tiêu chuẩn công nghiệp (9600, 115200, 921600 bps...) với sai số dưới 1%.

4. **Khối thanh ghi điều khiển và tạo ngắt (Control Registers & Interrupt Logic):**
   - `USART_CR1`, `USART_CR2`, `USART_CR3` quản lý việc bật/tắt ngoại vi (`UE`), cho phép bộ phát (`TE`), cho phép bộ thu (`RE`), chọn độ dài từ dữ liệu (`M` bit: 8 hoặc 9 bit), cấu hình số bit Stop (0.5, 1, 1.5, 2 bit), và kích hoạt các ngắt độc lập (`TXEIE`, `TCIE`, `RXNEIE`, `PEIE`).
   - Tín hiệu ngắt từ các cờ được gom chung vào một vector ngắt NVIC duy nhất cho mỗi bộ USART (`USART1_IRQn`, `USART2_IRQn`...).

5. **Giao tiếp điều khiển luồng phần cứng và DMA (Hardware Flow Control & DMA Interface):**
   - Hỗ trợ các chân tín hiệu chuẩn nRTS và nCTS nhằm tự động điều tiết tốc độ truyền giữa hai thiết bị mà không làm tràn bộ đệm.
   - Cung cấp các đường tín hiệu yêu cầu DMA cho cả kênh truyền (`DMAT`) và kênh nhận (`DMAR`), giúp truyền nhận các khối dữ liệu lớn bằng phần cứng mà CPU không phải xử lý từng byte.

### 11.1.3 Chân USART, UART trên STM32F407 và trên kit F4VE

Bảng 11.1 tra cứu chân TX, RX của các bộ USART/UART và tình trạng chân thực tế trên kit STM32F407VET6 (F4VE Black Board):

Bảng 11.1 – Chân TX, RX của các bộ USART, UART và tình trạng chân trên kit F4VE

| Bộ ngoại vi | Bus | Chân TX / RX (mã AF) | Tình trạng chân trên kit F4VE |
|:---|:---:|:---|:---|
| **USART1** | APB2 | **PA9 / PA10 (AF7)** | **Cổng Serial J6 (4 chân): TX = PA9, RX = PA10.** Dùng trong toàn bộ bài học chương |
| **USART2** | APB1 | PA2 / PA3 (AF7) | Chân tự do, không nối thiết bị onboard (PA2 nối Header) |
| **USART3** | APB1 | PB10 / PB11 (AF7) | Không nối thiết bị (PD8, PD9 là chân bus FSMC của màn hình TFT) |
| **UART4** | APB1 | PA0 / PA1 hoặc PC10 / PC11 (AF8) | PA0 nối nút WK_UP; PC10, PC11 nối khe cắm thẻ MicroSD |
| **UART5** | APB1 | PC12 / PD2 (AF8) | Chân PC12, PD2 nối khe cắm thẻ MicroSD |
| **USART6** | APB2 | PC6 / PC7 (AF8) | Chân tự do trên Header (PC6, PC7 cũng là kênh TIM3_CH1/CH2) |

Cổng Serial J6 của kit F4VE gồm 4 chân: `VCC` (nối rail +5V của kit), `GND`, `RX` (PA10), `TX` (PA9). Muốn xem dữ liệu trên máy tính cần mạch chuyển USB sang UART (USB-TTL, ví dụ CP2102, CH340, FT232).

> [!WARNING] **Nối mạch USB-TTL với kit F4VE:**
> - Chỉ nối đúng **ba dây**: TX của mạch nối RX (PA10) của kit, RX của mạch nối TX (PA9) của kit, và GND nối GND.
> - **Tuyệt đối không nối chân VCC (5V)**: Chân 5V của kit nối trực tiếp với rail 5V của cổng cáp nạp Mini-USB mà không có diode chống dòng ngược. Việc cấp nguồn đồng thời từ hai cổng USB có thể gây xung đột nguồn, làm nóng và hỏng chip hoặc cổng USB máy tính.

> [!TIP] **Kiểm tra khi chưa có mạch USB-TTL:**
> Nối một dây ngắn giữa PA9 (TX) và PA10 (RX) (kỹ thuật Loopback phần cứng). Byte gửi ra từ TX sẽ được nhận lại ngay tại RX, dùng để kiểm tra tính đúng đắn của chương trình mà không cần máy tính.

---

## 11.2 Cấu trúc Khung truyền Dữ liệu Tiêu chuẩn (Data Frame)

Ở chế độ bất đồng bộ (UART) không có dây clock chung, nên dữ liệu được đóng gói thành từng khung truyền (Frame) theo quy tắc cố định, chuẩn NRZ (Non-Return-to-Zero):

```text
                        CẤU TRÚC MỘT KHUNG TRUYỀN UART (8N1)
                ◄──────────────── 1 Khung truyền (Frame) ────────────────►
 Trạng thái tĩnh                                                           Trạng thái tĩnh
 (Đường dây HIGH)                                                          (Đường dây HIGH)
 ──────────────┐   ┌──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┐   ┌────────────
 (Idle Level)  │   │Bit 0 │Bit 1 │Bit 2 │Bit 3 │Bit 4 │Bit 5 │Bit 6 │Bit 7 │   │ (Idle Level)
               └───┴──────┴──────┴──────┴──────┴──────┴──────┴──────┴──────┴───┘
               Start   Dữ liệu 8-bit (Truyền từ LSB đến MSB)               Stop
               Bit = 0                                                     Bit = 1
               (1 bit)                                                    (1 bit)
```

### 11.2.1 Các thành phần của một khung truyền UART

1. **Trạng thái đường truyền tĩnh (Idle Line):** Khi không có dữ liệu truyền, đường dây luôn được giữ ổn định ở mức logic **Cao (HIGH / 3.3V)**.
2. **Bit bắt đầu (Start Bit):** Luôn luôn là **1 bit mức Thấp (LOW / 0V)**. Sự chuyển đổi điện áp từ High xuống Low đánh dấu thời điểm bắt đầu một khung truyền mới, kích hoạt bộ định thời bên trong máy nhận để chuẩn bị lấy mẫu.
3. **Từ dữ liệu (Data Word):** Gồm 8 bit hoặc 9 bit (cấu hình qua bit `M` trong thanh ghi `USART_CR1`). Dữ liệu luôn được truyền tuần tự bắt đầu từ **bit có trọng số nhỏ nhất (LSB - Bit 0)** tới bit có trọng số lớn nhất (MSB - Bit 7).
4. **Bit kiểm tra chẵn lẻ (Parity Bit - Tùy chọn):** Được chèn ngay sau bit dữ liệu cuối cùng để phát hiện lỗi đường truyền:
   - **None (N):** Không sử dụng bit kiểm tra.
   - **Even (E - Kiểm tra chẵn):** Phần cứng tự động tính tổng số bit 1 trong data; nếu tổng là số lẻ thì Parity bit = 1 để tổng toàn bộ là số chẵn.
   - **Odd (O - Kiểm tra lẻ):** Parity bit được đặt sao cho tổng toàn bộ số bit 1 là số lẻ.
   - *Lưu ý quan trọng:* Khi bật Parity, bit Parity chiếm vị trí bit cao nhất của từ dữ liệu. Muốn truyền đủ 8 bit dữ liệu kèm Parity thì bắt buộc phải chọn từ dữ liệu 9 bit (`M = 1`). Nếu chọn 8 bit (`M = 0`) thì dữ liệu thực tế chỉ còn lại 7 bit.
5. **Bit kết thúc (Stop Bit):** Luôn là mức logic **Cao (HIGH / 3.3V)**, kéo dài 1 hoặc 2 khoảng thời gian bit (cấu hình bằng `STOP[1:0]` trong `USART_CR2`). Các giá trị 0.5 và 1.5 chủ yếu dùng ở chế độ Smartcard và không có ở UART4, UART5. Stop bit đưa đường dây về trạng thái tĩnh và tạo khoảng nghỉ cho máy nhận.

<div align="center">

![Hình 11.2: Định dạng cấu trúc từ dữ liệu 8-bit và 9-bit của USART (Trích từ RM0090 Figure 297)](assets/ch12/fig_297_word_length.png)

*Hình 11.2 – Định dạng cấu trúc từ dữ liệu 8-bit và 9-bit của USART [RM0090, Figure 297].*

</div>

<div align="center">

![Hình 11.3: Cấu hình các dạng Stop Bit 0.5, 1, 1.5 và 2 bit trên đường truyền (Trích từ RM0090 Figure 298)](assets/ch12/fig_298_stop_bits.png)

*Hình 11.3 – Cấu hình các dạng Stop Bit 0.5, 1, 1.5 và 2 bit trên đường truyền [RM0090, Figure 298].*

</div>

> [!NOTE] **Quy ước chuẩn thông dụng 8N1:**
> Cấu hình phổ biến nhất thế giới hiện nay là **8N1**: **8** bit dữ liệu, **N**o parity (không kiểm tra chẵn lẻ) và **1** bit Stop. Mỗi byte dữ liệu cần 10 bit vật lý trên đường dây (1 Start + 8 Data + 0 Parity + 1 Stop = 10 bit).

---

## 11.3 Cơ sở toán học tính toán Tốc độ truyền (Baudrate) và Thanh ghi USART_BRR

### 11.3.1 Khái niệm Tốc độ Baud (Baudrate)

Tốc độ Baud (**Baudrate**) là số lượng bit tín hiệu được truyền đi trên đường dây trong khoảng thời gian 1 giây, tính bằng đơn vị **bps (Bits Per Second)**.
- Các mức Baudrate tiêu chuẩn: 9600, 19200, 38400, 57600, 115200, 921600, 2000000 bps.
- **Độ rộng thời gian của 1 bit ($T_{\text{bit}}$):**

$$T_{\text{bit}} = \frac{1}{\text{Baudrate}}$$

  *Ví dụ:* Ở tốc độ 115200 bps, mỗi bit điện áp tồn tại trên dây trong khoảng:

$$T_{\text{bit}} = \frac{1}{115200} \approx 8{,}68\ \mu\text{s}$$

### 11.3.2 Cơ chế lấy mẫu dư (Oversampling) và Công thức Baudrate chuẩn RM0090

Để nhận biết chính xác trạng thái bit trong môi trường nhiễu mà không có dây clock, máy nhận UART lấy mẫu nhiều lần trên mỗi khoảng thời gian bit $T_{\text{bit}}$. STM32F4 hỗ trợ 2 chế độ lấy mẫu qua bit `OVER8` trong thanh ghi `USART_CR1`:
- **`OVER8 = 0` (mặc định, Oversampling by 16):** Lấy mẫu 16 lần trên mỗi bit. Máy nhận lấy giá trị tại các mẫu thứ 8, 9, 10 và chọn mức theo đa số (2 trong 3 mẫu giống nhau). Chống nhiễu tốt hơn `OVER8 = 1`.
- **`OVER8 = 1` (Oversampling by 8):** Lấy mẫu 8 lần trên mỗi bit (tại các mẫu thứ 4, 5, 6). Cho phép tốc độ truyền tối đa gấp đôi, đổi lại dung sai lệch tần số giữa hai bên thấp hơn.

```text
       CƠ CHẾ LẤY MẪU DƯ 16 LẦN TRÊN MỖI KHOẢNG THỜI GIAN BIT (OVER8 = 0)
 ──┐                                                                 ┌──
   │                     Khoảng thời gian 1 bit (T_bit)              │
   └─┴─┴─┴─┴─┴─┴─┴─┬───┬───┬─┴─┴─┴─┴─┴─┴─────────────────────────────┘
   1 2 3 4 5 6 7   8   9  10 11 12 13 14 15 16 (Các mốc lấy mẫu nhịp nội)
                   ▲   ▲   ▲
                   └───┼───┘
               Lấy 3 mẫu trung tâm
           (Dùng thuật toán biểu quyết 2/3)
```

#### Công thức toán học phần cứng xác định tốc độ Baud:

$$\text{Baudrate} = \frac{F_{\text{CK}}}{8 \times (2 - \text{OVER8}) \times \text{USARTDIV}}$$

Trong đó:
- $F_{\text{CK}}$: Tần số xung nhịp của trục bus ngoại vi cấp cho bộ USART:
  - Bus APB2 ($F_{\text{PCLK2}} = 84\text{ MHz}$) cấp cho USART1, USART6.
  - Bus APB1 ($F_{\text{PCLK1}} = 42\text{ MHz}$) cấp cho USART2, USART3, UART4, UART5.
- $\text{USARTDIV}$: Hệ số chia tốc độ thực không dấu. Giá trị này được nạp vào thanh ghi **`USART_BRR` (Baud Rate Register)** dưới dạng số cố định gồm 2 phần:
  - **`DIV_Mantissa[11:0]` (Bits 15:4):** Phần nguyên của hệ số chia.
  - **`DIV_Fraction[3:0]` (Bits 3:0):** Phần thập phân của hệ số chia.

```text
                     CẤU TRÚC THANH GHI TỐC ĐỘ USART_BRR
 ┌───────────────────────────────────────────────┬───────────────────────────────┐
 │ Bits 15:4 : DIV_Mantissa[11:0]                │ Bits 3:0 : DIV_Fraction[3:0]  │
 │ (Chứa phần nguyên của hệ số chia USARTDIV)    │ (Chứa phần thập phân đã nhân) │
 └───────────────────────────────────────────────┴───────────────────────────────┘
```

### 11.3.3 Ví dụ tính toán thiết lập thanh ghi USART_BRR ở tầng Bare-Metal

**Bài toán:** Cần cấu hình `USART1` (nằm trên bus APB2 có $PCLK2 = 84\text{ MHz}$) hoạt động ở tốc độ chuẩn **115200 bps**, chế độ lấy mẫu mặc định $\text{OVER8} = 0$.

1. **Tính hệ số chia lý thuyết $\text{USARTDIV}$:**

$$\text{USARTDIV} = \frac{F_{\text{CK}}}{16 \times \text{Baudrate}} = \frac{84\,000\,000}{16 \times 115\,200} = \frac{84\,000\,000}{1\,843\,200} \approx 45{,}572916$$

2. **Tách phần nguyên (`DIV_Mantissa`):**

$$\text{DIV}_{\text{Mantissa}} = \lfloor 45{,}572916 \rfloor = 45 = \text{0x2D}$$

   *(Phần nguyên bằng 45, chuyển sang mã Hex 12-bit tương ứng là `0x02D`).*

3. **Tính phần thập phân quy đổi (`DIV_Fraction`):**
   Do lấy mẫu 16 lần, phần thập phân được biểu diễn bằng 4 bit nhị phân (tương ứng mẫu số là 16):

$$\text{DIV}_{\text{Fraction}} = \text{round}(0{,}572916 \times 16) = \text{round}(9{,}166) = 9 = \text{0x9}$$

4. **Giá trị số nguyên 16-bit nạp vào thanh ghi `USART1->BRR`:**
   Ghép trường phần nguyên `DIV_Mantissa` (dịch trái 4 bit) và trường phần thập phân `DIV_Fraction`:

$$\text{USART}_{\text{BRR}} = (45 \times 16) + 9 = 729 = \text{0x02D9}$$

   Thao tác ghi trực tiếp vào thanh ghi trong mã nguồn C Bare-Metal:
   ```c
   // Mantissa = 0x2D (bits 15:4), Fraction = 0x9 (bits 3:0)
   USART1->BRR = (45U << 4) | 9U; // Nạp giá trị 0x02D9 vào USART_BRR
   ```

5. **Kiểm tra sai số thực tế:**
   - Tốc độ thực tế mạch phần cứng tạo ra:

$$\text{Baud}_{\text{actual}} = \frac{84\,000\,000}{16 \times \left(45 + \frac{9}{16}\right)} = \frac{84\,000\,000}{16 \times 45{,}5625} \approx 115\,226{,}33\text{ bps}$$

   - Sai số phần trăm:

$$\text{Error} = \frac{115\,226{,}33 - 115\,200}{115\,200} \times 100\% \approx +0{,}022\%$$

   - *Đánh giá sai số:* Sai số +0,022% nhỏ hơn nhiều ngưỡng cho phép của UART (thường khoảng ±2% đến ±3% tính cho cả hai bên tùy khung truyền).

#### Trường hợp OVER8 = 1

Khi kích hoạt chế độ lấy mẫu 8 lần ($\text{OVER8} = 1$), tốc độ baud tối đa có thể tăng gấp đôi so với chế độ lấy mẫu 16 lần thông thường. Công thức phần cứng RM0090 xác định hệ số chia như sau:

$$\text{USARTDIV} = \frac{F_{\text{CK}}}{8 \times \text{Baudrate}}$$

**Quy tắc mã hóa thanh ghi `USART_BRR` khi OVER8 = 1:**
- Trường phần nguyên `DIV_Mantissa[11:0]` vẫn giữ nguyên ở các bit 15:4.
- Trường phần thập phân `DIV_Fraction[2:0]` chỉ sử dụng **3 bit** (các bit 2:0) vì hệ số lấy mẫu là 8 ($2^3 = 8$). **Bit 3 bắt buộc phải giữ bằng 0**.
- Giá trị phần thập phân được tính theo công thức:

$$\text{DIV}_{\text{Fraction}} = \text{round}(\text{Fractional} \times 8)$$

- **Lưu ý:** `Fractional` là phần thập phân của hệ số chia `USARTDIV`. Nếu giá trị làm tròn đạt 8, ta tăng phần nguyên `DIV_Mantissa` lên 1 đơn vị và gán `DIV_Fraction = 0` (tương tự như khi làm tròn đạt 16 ở chế độ OVER8 = 0).

Giá trị 16-bit ghi vào thanh ghi `USART_BRR`:

$$\text{USART}_{\text{BRR}} = (\text{DIV}_{\text{Mantissa}} \times 16) + \text{DIV}_{\text{Fraction}}$$

Thao tác gán thanh ghi trong mã nguồn C Bare-Metal:
```c
// Mantissa nằm ở bits 15:4, Fraction nằm ở bits 2:0 (bit 3 = 0)
USART1->BRR = (Mantissa << 4) | (Fraction & 0x07);
```

**Ví dụ tính toán cụ thể:**
Cần cấu hình `USART1` trên bus APB2 ($F_{\text{CK}} = 84\text{ MHz}$) chạy ở tốc độ cao **921600 bps** với $\text{OVER8} = 1$:

1. **Tính hệ số chia $\text{USARTDIV}$:**

$$\text{USARTDIV} = \frac{84\,000\,000}{8 \times 921\,600} = \frac{84\,000\,000}{7\,372\,800} \approx 11{,}3932$$

2. **Tách phần nguyên và phần thập phân:**
   - Phần nguyên: $\text{DIV}_{\text{Mantissa}} = \lfloor 11{,}3932 \rfloor = 11 = \text{0x0B}$.
   - Phần thập phân: $\text{DIV}_{\text{Fraction}} = \text{round}(0{,}3932 \times 8) = \text{round}(3{,}1456) = 3 = \text{0x3}$ (thỏa mãn bit 3 = 0).

3. **Xác định giá trị nạp thanh ghi `USART_BRR`:**

$$\text{USART}_{\text{BRR}} = (11 \times 16) + 3 = 176 + 3 = 179 = \text{0x00B3}$$

Mã nguồn C thiết lập:
```c
USART1->BRR = (11U << 4) | (3U & 0x07); // Ghi giá trị 0x00B3 vào thanh ghi
```

4. **Kiểm tra tốc độ thực tế và sai số:**
   - Tốc độ baud thực tế do bộ chia tạo ra:

$$\text{Baud}_{\text{actual}} = \frac{84\,000\,000}{8 \times \left(11 + \frac{3}{8}\right)} = \frac{84\,000\,000}{8 \times 11{,}375} \approx 923\,076{,}92\text{ bps}$$

   - Sai số phần trăm:

$$\text{Error} = \frac{923\,076{,}92 - 921\,600}{921\,600} \times 100\% \approx +0{,}16\%$$

- *Đánh giá sai số:* Sai số +0,16% nằm rất sâu trong ngưỡng cho phép ±2%, bảo đảm đường truyền tốc độ cao hoạt động cực kỳ ổn định.

#### Bảng giá trị BRR và sai số tốc độ truyền (OVER8 = 0)

Bảng 11.2 – Giá trị USART_BRR và sai số tốc độ truyền trên bus APB1 (42 MHz) và APB2 (84 MHz)

| Baudrate (bps) | Mantissa / Fraction (APB1) | BRR (APB1) | Sai số (APB1) | Mantissa / Fraction (APB2) | BRR (APB2) | Sai số (APB2) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **9600** | 273 / 7 | `0x1117` | +0,00% | 546 / 14 | `0x222E` | +0,00% |
| **19200** | 136 / 12 | `0x088C` | -0,02% | 273 / 7 | `0x1117` | +0,00% |
| **57600** | 45 / 9 | `0x02D9` | +0,02% | 91 / 2 | `0x05B2` | +0,02% |
| **115200** | 22 / 13 | `0x016D` | -0,11% | 45 / 9 | `0x02D9` | +0,02% |
| **230400** | 11 / 6 | `0x00B6` | +0,16% | 22 / 13 | `0x016D` | -0,11% |
| **921600** | 2 / 14 | `0x002E` | -0,93% | 5 / 11 | `0x005B` | +0,16% |

### 11.3.4 Đánh giá sai số tốc độ Baud và Giới hạn an toàn trong truyền thông

Trong giao tiếp UART bất đồng bộ, bên truyền và bên nhận hoạt động dựa trên hai nguồn tạo dao động xung nhịp độc lập (ví dụ thạch anh của STM32 và thạch anh của mạch nạp USB-UART trên máy tính). Do không có đường dây clock dùng chung để đồng bộ từng bit, sự sai lệch tốc độ truyền giữa hai đầu thiết bị sẽ tích lũy dần theo từng khoảng thời gian bit từ Start bit cho đến Stop bit.

Sai số tốc độ baud tương đối giữa phía nhận ($\text{Baud}_{\text{RX}}$) và phía truyền ($\text{Baud}_{\text{TX}}$) được tính theo công thức:

$$\varepsilon = \frac{\text{Baud}_{\text{RX}} - \text{Baud}_{\text{TX}}}{\text{Baud}_{\text{TX}}} \times 100\%$$

**Bảng đánh giá mức độ ảnh hưởng của sai số baud tổng hợp:**

| Sai số baud tổng hợp | Đánh giá tham khảo |
|:---|:---|
| **Dưới 1%** | Thường hoạt động tốt, tỷ lệ lỗi bit cực thấp, đường truyền hoạt động hoàn toàn tin cậy. |
| **1% – 2%** | Thường vẫn có thể hoạt động ổn định trong điều kiện đường truyền ngắn và ít nhiễu. |
| **2% – 3%** | Cần kiểm tra cấu hình và chất lượng tín hiệu; có nguy cơ phát sinh lỗi bit ở các byte cuối khung nếu điểm lấy mẫu lệch xa tâm bit. |
| **Trên 3%** | Nguy cơ nhận sai tăng đáng kể; độ lệch thời gian tích lũy vượt quá giới hạn an toàn nửa chu kỳ bit, gây lỗi sai khung truyền (Framing Error `FE`). |

> [!NOTE] **Cơ chế vật lý dẫn đến ngưỡng an toàn 3%:**
> Trong khung truyền chuẩn 8N1 (1 Start + 8 Data + 1 Stop = 10 bit), máy nhận chỉ tái đồng bộ thời điểm tại cạnh xuống của Start bit. Mạch phần cứng tự canh nhịp để lấy mẫu tại tâm của từng bit (thời điểm $0{,}5 \times T_{\text{bit}}$, $1{,}5 \times T_{\text{bit}}$, ..., cho đến bit thứ 10 là Stop bit tại $9{,}5 \times T_{\text{bit}}$).
> Đến bit thứ 10, độ lệch thời gian tích lũy giữa hai bên đạt cực đại: $\Delta t \approx 9{,}5 \times |\varepsilon| \times T_{\text{bit}}$. Để điểm lấy mẫu vẫn rơi trúng vùng ổn định của bit mà không chạm vào vùng chuyển mức ở biên, điều kiện lý thuyết bắt buộc là $\Delta t < 0{,}5 \times T_{\text{bit}} \implies |\varepsilon| < 5{,}26\%$. Tính thêm ảnh hưởng của điện dung ký sinh đường dây (slew rate) và rung pha (jitter) của thạch anh, tiêu chuẩn thiết kế nhúng công nghiệp luôn khống chế sai số baud tổng hợp **dưới 3%**, và lý tưởng nhất là **dưới 1%** (như các kết quả ở Bảng 11.2 trên STM32F4 chỉ có sai số từ 0,00% đến 0,16%).

---

## 11.4 Kiến trúc Mạch truyền nhận và Hệ thống Cờ trạng thái

Khối phần cứng UART bên trong chip STM32 được thiết kế theo cấu trúc đệm kép (**Double-Buffered Architecture**) cho cả hai chiều phát và nhận:

```text
                          KIẾN TRÚC PHẦN CỨNG BỘ TRUYỀN NHẬN UART
 ┌────────────────────────────────────────────────────────────────────────┐
 │ CHIỀU PHÁT DỮ LIỆU (TRANSMITTER):                                      │
 │                                                                        │
 │ CPU / DMA ──► Thanh ghi đệm phát ──► Thanh ghi dịch phát ──► Chân TX   │
 │               (TDR - Transmit DR)    (Transmit Shift Reg)   (Truyền ra)│
 │                       │                       │                        │
 │                       ▼                       ▼                        │
 │                   Cờ TXE = 1              Cờ TC = 1                    │
 │               (Đệm phát rỗng,         (Đã phát xong toàn bộ,           │
 │                sẵn sàng nạp byte mới)  đường dây trở về Idle)          │
 ├────────────────────────────────────────────────────────────────────────┤
 │ CHIỀU NHẬN DỮ LIỆU (RECEIVER):                                         │
 │                                                                        │
 │ Chân RX   ──► Thanh ghi dịch nhận ──► Thanh ghi đệm nhận ──► CPU / DMA │
 │ (Nhận vào)    (Receive Shift Reg)     (RDR - Receive DR)               │
 │                                               │                        │
 │                                               ▼                        │
 │                                           Cờ RXNE = 1                  │
 │                                      (Có dữ liệu mới trong RDR)        │
 └────────────────────────────────────────────────────────────────────────┘
```

### 11.4.1 Cấu tạo thanh ghi dữ liệu kép `USART_DR`

Trên bản đồ bộ nhớ của STM32F407 [RM0090 Rev 21, Mục 30.6.2], ngoại vi USART chỉ có **duy nhất một địa chỉ thanh ghi vật lý** là `USART_DR` (độ lệch `+0x04` so với địa chỉ cơ sở ngoại vi — không có hai địa chỉ riêng `TDR` và `RDR` như một số dòng STM32 đời mới hơn). Tuy nhiên, bên trong phần cứng mạch số, địa chỉ `USART_DR` được đấu nối tới hai bộ đệm nội bộ tách biệt tùy theo chiều truy cập bus:
- **Bộ đệm phát nội (Transmit Data Register – TDR):** Khi CPU thực hiện lệnh **Ghi** (`USARTx->DR = data`), dữ liệu đi vào bộ đệm phát `TDR`.
- **Bộ đệm nhận nội (Receive Data Register – RDR):** Khi CPU thực hiện lệnh **Đọc** (`data = USARTx->DR`), phần cứng trả về dữ liệu nằm trong bộ đệm nhận `RDR`.

### 11.4.2 Bốn cờ trạng thái chính trong USART_SR

| Cờ trạng thái | Tên đầy đủ chuẩn RM0090 | Điều kiện phần cứng bật lên 1 | Cách xóa cờ về 0 |
|:---:|:---|:---|:---|
| **`TXE`** (Bit 7) | **Transmit Data Register Empty** | Bật khi dữ liệu từ bộ đệm `TDR` đã được chuyển vào thanh ghi dịch. Bộ đệm rỗng, cho phép CPU nạp byte tiếp theo. | Tự động xóa khi CPU **ghi một byte mới vào `USART_DR`**. |
| **`TC`** (Bit 6) | **Transmission Complete** | Bật khi toàn bộ khung truyền (bao gồm cả Stop bit) đã hoàn tất việc xuất ra ngoài chân TX vật lý. | Đọc `USART_SR` rồi ghi vào `USART_DR`, hoặc ghi số 0 trực tiếp vào bit `TC`. |
| **`RXNE`** (Bit 5) | **Read Data Register Not Empty** | Bật khi thanh ghi dịch nhận đã gom đủ 1 khung dữ liệu và đẩy an toàn vào bộ đệm `RDR`. Dữ liệu sẵn sàng để đọc. | Tự động xóa khi CPU **đọc thanh ghi `USART_DR`**, hoặc ghi số 0 vào bit `RXNE`. |
| **`IDLE`** (Bit 4) | **Idle Line Detected** | Bật khi đường dây RX giữ mức High trong thời gian một khung truyền sau khi đã nhận dữ liệu. Cờ không được đặt lại cho đến khi `RXNE` được đặt. | Đọc `USART_SR` rồi đọc tiếp `USART_DR`. |

<div align="center">

![Hình 11.4: Giản đồ thời gian cờ TXE và TC trong quá trình phát khung truyền (Trích từ RM0090 Figure 299)](assets/ch12/fig_299_txe_tc_behavior.png)

*Hình 11.4 – Giản đồ thời gian cờ TXE và TC trong quá trình phát khung truyền [RM0090, Figure 299].*

</div>

### 11.4.3 Bốn cờ báo lỗi phần cứng đường truyền (Hardware Error Flags)

1. **`ORE` (Overrun Error - Tràn bộ đệm):** Xảy ra khi một byte mới nhận xong nhưng cờ `RXNE` cũ vẫn bằng 1 (CPU chưa đọc byte trước). Byte mới không được chép vào RDR và bị mất; dữ liệu cũ trong RDR giữ nguyên.
2. **`FE` (Framing Error - Lỗi khung truyền):** Xảy ra khi máy nhận không tìm thấy mức High của Stop bit tại thời điểm dự kiến (thường do lệch Baudrate hoặc xung nhiễu nặng).
3. **`NF` (Noise Flag - Lỗi xung nhiễu, HAL gọi là NE):** Bật khi 3 mẫu ở giữa bit không giống nhau.
4. **`PE` (Parity Error - Lỗi chẵn lẻ):** Bật khi số lượng bit 1 nhận được không khớp với cấu hình Parity chẵn/lẻ.

> [!NOTE]
> Bốn cờ lỗi `ORE`, `FE`, `NF` và `PE` đều được xóa bằng trình tự phần cứng: **Đọc thanh ghi `USART_SR` rồi đọc tiếp thanh ghi `USART_DR`**.

---

## 11.5 Kỹ thuật Chuyển hướng (Retarget) hàm `printf()` qua UART ở tầng Bare-Metal

Trong quá trình phát triển ứng dụng nhúng, việc xuất thông tin biến, chuỗi log hay thông báo lỗi lên màn hình máy tính thông qua cáp nạp hoặc mạch USB-to-UART (CH340, CP2102) là công cụ gỡ lỗi (Debugging) quan trọng nhất.

Thay vì phải triển khai các hàm in chuỗi thủ công, ta có thể chuyển hướng (**Retarget**) hàm xuất chuẩn `printf()` của thư viện chuẩn `<stdio.h>` trong ngôn ngữ C để tự động đẩy từng ký tự ra cổng UART.

> [!NOTE] **Cấu hình phần cứng trên kit STM32F407VET6 (F4VE Black Board):**
> - **Cổng USART1 Onboard (Serial J6):** `TX = PA9`, `RX = PA10` (nối trực tiếp ra header 4 chân J6).
> - **Cổng USART2 (Header ngoài):** `TX = PA2`, `RX = PA3`, chân tự do trên kit. Chỉ dùng khi cần một cổng UART thứ hai; các ví dụ trong chương này đều dùng USART1.
> - Cấu hình truyền thông chuẩn trong các bài học: Tốc độ Baud 115200 bps, định dạng khung truyền **8N1** (8 data bits, No parity, 1 stop bit).

### 11.5.1 Nguyên lý hoạt động của printf() và cơ chế Retarget trong ngôn ngữ C

Hàm `printf()` trong thư viện chuẩn `<stdio.h>` không làm việc trực tiếp với phần cứng. Khi được gọi, `printf()` phân tích chuỗi định dạng (format string), chuyển đổi các giá trị số nguyên, số thực thành chuỗi ký tự mã ASCII, rồi lần lượt đẩy từng ký tự ra luồng xuất chuẩn (Standard Output - `stdout`).

Ở tầng dưới cùng của thư viện C runtime:
- Trình biên dịch **GCC (STM32CubeIDE)** gọi hàm cấp thấp `int __io_putchar(int ch)`.
- Trình biên dịch **Keil MDK ARM Compiler (MicroLIB)** gọi hàm cấp thấp `int fputc(int ch, FILE *f)`.

Mặc định, các hàm này là hàm rỗng (stub/weak). Cơ chế chuyển hướng (**Retargeting**) là việc ta định nghĩa lại (override) các hàm này, bên trong đó nạp mã ký tự `ch` vào thanh ghi truyền của ngoại vi UART:

```text
               LUỒNG CHUYỂN HƯỚNG PRINTF QUA NGOẠI VI UART
 ┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
 │ printf("ADC=%d",│ ───►  │ Đổi định dạng:  │ ───►  │ Đẩy từng ký tự: │
 │          2048); │       │ 'A','D','C','=',│       │ 'A' -> fputc()  │
 └─────────────────┘       │ '2','0','4','8' │       │ 'D' -> fputc()  │
                           └─────────────────┘       └────────┬────────┘
                                                              │
                                                              ▼
 ┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
 │ Tín hiệu vật lý │ ◄───  │ USART_DR        │ ◄───  │ Ghi vào UART    │
 │ Chân TX (PA9)   │       │ (Thanh ghi phát)│       │ (Bare-metal/HAL)│
 └─────────────────┘       └─────────────────┘       └─────────────────┘
```

### 11.5.2 Triển khai Retarget printf ở tầng thanh ghi Bare-Metal CMSIS

Ở tầng thanh ghi trực tiếp, hàm `__io_putchar()` hoặc `fputc()` chỉ cần thực hiện 2 thao tác phần cứng cơ bản: chờ cờ `TXE = 1` trong thanh ghi `USART1->SR`, sau đó nạp byte dữ liệu vào thanh ghi `USART1->DR`:

```c
#include <stdio.h>
#include "stm32f4xx.h"

/**
 * @brief Tái định nghĩa hàm cấp thấp __io_putchar (dành cho GCC / STM32CubeIDE)
 */
int __io_putchar(int ch) {
    // 1. Chờ thanh ghi đệm phát rỗng (TXE = 1)
    while (!(USART1->SR & USART_SR_TXE));

    // 2. Nạp ký tự vào thanh ghi dữ liệu để phát đi
    USART1->DR = (uint8_t)ch;

    return ch;
}

/**
 * @brief Hỗ trợ tương thích cho Keil MDK ARM Compiler (MicroLIB)
 */
int fputc(int ch, FILE *f) {
    return __io_putchar(ch);
}
```

Sau khi khai báo các hàm trên, ta có thể dùng `printf()` trực tiếp trong dự án Bare-Metal:

```c
uint32_t freq = SystemCoreClock / 1000000U;
printf("Booting STM32F407... SYSCLK = %lu MHz\r\n", freq);
```

### 11.5.3 Ba lưu ý quan trọng khi sử dụng printf trong hệ thống nhúng

> [!IMPORTANT] **Ba lưu ý quan trọng khi sử dụng printf:**
> 1. Với trình biên dịch GCC (STM32CubeIDE), `printf` không in được số thực (`%f`) nếu chưa bật tùy chọn *"Use float with printf from newlib-nano"* (thêm cờ liên kết `-u _printf_float` trong Project Properties → C/C++ Build → Settings → Tool Settings).
> 2. Cuối mỗi chuỗi in bắt buộc nên có `\r\n`. Nếu không có ký tự xuống dòng, dữ liệu có thể nằm trong bộ đệm dòng của thư viện C runtime và chưa được xả ra ngoài chân TX.
> 3. **Tuyệt đối không gọi `printf()` trong trình phục vụ ngắt (ISR)** vì hàm này chờ cờ TXE (blocking) và chiếm dụng thời gian CPU rất lâu, làm tắc nghẽn toàn bộ hệ thống ngắt.

> [!NOTE] **Lộ trình Retarget printf hoàn chỉnh với Thư viện STM32Cube HAL:**
> Toàn bộ **Lộ trình 6 bước nhận thức tăng tiến** (từ viết hàm truyền 1 ký tự `UART_SendChar`, truyền chuỗi `UART_SendString`, cấu hình CubeMX, quản lý handle `huart1`, đến tích hợp `fputc` và `printf` trên Keil C và STM32CubeIDE) được trình bày chi tiết tại mục **12.8.4** (ngay sau mục 11.8.3 Cấu trúc Handle và cấu hình).

---

## 11.6 Các giải pháp Thu thập dữ liệu UART nâng cao

### 11.6.1 Kỹ thuật Nhận ngắt kết hợp Hàng đợi vòng Ring Buffer (Circular Queue)

Nếu vi điều khiển chỉ sử dụng hàm nhận ngắt đơn giản `HAL_UART_Receive_IT()`, khi máy tính hoặc mô-đun ngoài gửi về một chuỗi văn bản dài liên tục ở tốc độ cao (ví dụ: chuỗi tọa độ NMEA từ module GPS), CPU sẽ liên tục bị ngắt quãng. Nếu CPU bận thực thi tác vụ nặng trong hàm `main()`, các ký tự đến sau gây lỗi tràn bộ đệm `ORE` và dữ liệu bị mất.

**Giải pháp thông dụng:** Dùng **Bộ đệm vòng (Ring Buffer)** được ghi trong trình phục vụ ngắt `USART_IT_RXNE`:

```text
               KIẾN TRÚC HÀNG ĐỢI VÒNG RING BUFFER
                 [0]       [1]
             ┌───────┬───────┐
       [7]   │  'A'  │  'B'  │   [2]
   ┌─────────┼───────┴───────┼─────────┐
   │   'H'   │  RING BUFFER  │   'C'   │
   ├─────────┤   (8 byte)    ├─────────┤
   │   'G'   │               │   'D'   │ ◄─── Con trỏ Head (Ghi vào)
   └─────────┼───────┬───────┼─────────┘      (Di chuyển bởi ngắt ISR)
       [6]   │  'F'  │  'E'  │   [4]
             └───────┴───────┘
                    [5]
                     ▲
                     │ Con trỏ Tail (Đọc ra)
                     (Di chuyển bởi main())
```

**Nguyên lý hoạt động:**
- **Trình phục vụ ngắt (ISR):** Mỗi khi có 1 byte đến chân RX (`RXNE = 1`), ISR cất byte đó vào mảng tại vị trí `head`, tăng `head = (head + 1) % RING_BUFFER_SIZE` rồi thoát ngắt. ISR chỉ làm vài lệnh nên rất ngắn.
- **Chương trình chính (`main()`):** Khi rảnh tay, chương trình chính kiểm tra điều kiện `head != tail`. Nếu đúng, nó sẽ rút dữ liệu tại vị trí `tail` ra để xử lý và cập nhật `tail = (tail + 1) % RING_BUFFER_SIZE`.
- Hai con trỏ `head` và `tail` đuổi nhau trên vòng tròn bộ đệm, giải phóng hoàn toàn sự phụ thuộc thời gian giữa bên nhận và CPU.

### 11.6.2 Tích hợp DMA và ngắt IDLE Line để nhận luồng dữ liệu độ dài thay đổi

Khi tốc độ truyền cao hoặc khối lượng dữ liệu lớn, việc sinh ngắt `RXNE`/`TXE` cho từng byte vẫn tiêu tốn đáng kể chu kỳ CPU. **DMA** (*Direct Memory Access*) giải quyết bài toán này bằng cách để phần cứng tự vận chuyển dữ liệu giữa thanh ghi `USART1->DR` và bộ nhớ `SRAM` (`Peripheral-to-Memory` cho chiều nhận, `Memory-to-Peripheral` cho chiều phát) mà không cần CPU chép từng byte:

- **Ánh xạ phần cứng DMA cho `USART1` trên STM32F407 [RM0090 Rev 21, Table 43]:**
  - Chiều nhận **`USART1_RX`:** **`DMA2 Stream 2` (hoặc `Stream 5`), `Channel 4`** — kích thước dữ liệu `Byte`, địa chỉ ngoại vi cố định (`PeriphInc = DISABLE`), địa chỉ RAM tự tăng (`MemInc = ENABLE`), chế độ vòng tròn (**Circular Mode**).
  - Chiều phát **`USART1_TX`:** **`DMA2 Stream 7`, `Channel 4`** — chế độ thường (**Normal Mode**), truyền xong phát ngắt `TC` để gọi `HAL_UART_TxCpltCallback()`.
  - **Lưu ý bộ nhớ:** Không khai báo mảng đệm DMA trên `CCM RAM` (DMA không truy cập được vùng `0x1000 0000`) và không dùng biến cục bộ trên Stack cho truyền nhận không chặn. *(Xem thêm kiến trúc DMA1/DMA2, FIFO và chế độ M2M tại [Phụ lục D](Phu_Luc_D_Tham_Chieu_Kien_Truc_Bo_Dieu_Khien_DMA_STM32F4.md).)*

Để xử lý các gói tin có độ dài thay đổi không biết trước (như bản tin GPS NMEA, tập lệnh AT của module WiFi/4G):

1. **Vấn đề thực tế:** Nếu chỉ dùng DMA thuần túy, DMA chỉ tạo ngắt khi nhận đủ nửa (`HT`) hoặc toàn bộ (`TC`) kích thước mảng khai báo trước.
2. **Giải pháp kết hợp DMA Circular + ngắt `IDLE`:**
   - Kích hoạt kênh DMA nhận (`USART1_RX`) chạy liên tục ở chế độ Circular để hứng byte từ `USART1->DR` vào `dma_rx_buf[]`.
   - Bật cờ ngắt `IDLEIE` (*Idle Line Interrupt Enable*) của bộ USART.
   - Khi đường dây RX im lặng đủ thời gian 1 khung truyền sau khi nhận dữ liệu, phần cứng đặt cờ `IDLE = 1` và tạo ngắt CPU.
   - Trong ISR, CPU xóa cờ `IDLE` (đọc `SR` rồi đọc `DR`) và tính vị trí ghi hiện tại của DMA dựa vào bộ đếm lùi `NDTR`:

$$\text{Current Pos} = \text{Buffer Size} - \text{NDTR}$$

     *(Trong đó `Buffer Size` là kích thước mảng DMA, `NDTR` là số byte còn lại trong thanh ghi `DMA_Streamx->NDTR`.)*
   - Đẩy các byte mới nhận từ `dma_rx_buf` sang hàng đợi vòng `uart_rx_ring` (mã nguồn hoàn chỉnh và lưu ý giới hạn kỹ thuật xem Mục 11.9.3).

---

## 11.7 Hệ thống thanh ghi điều khiển USART theo RM0090

```text
                  BẢN ĐỒ THANH GHI NGOẠI VI USART (RM0090)
 ┌─────────────────┬──────────────────────────────────────────────────────────────────┐
 │ Tên thanh ghi   │ Chức năng điều khiển chính                                       │
 ├─────────────────┼──────────────────────────────────────────────────────────────────┤
 │ USART_SR        │ Chứa các cờ trạng thái: TXE, TC, RXNE, IDLE, ORE, NE, FE, PE     │
 │ USART_DR        │ Thanh ghi dữ liệu kép: Ghi vào TDR và Đọc từ RDR (Bits 8:0)      │
 │ USART_BRR       │ Thiết lập tốc độ Baudrate: DIV_Mantissa[11:0] và DIV_Fraction[3:0]│
 │ USART_CR1       │ Bật ngoại vi UE, độ rộng từ M, chẵn lẻ PCE/PS, bật ngắt TXEIE,   │
 │                 │ TCIE, RXNEIE, IDLEIE, cho phép phát TE, cho phép nhận RE         │
 │ USART_CR2       │ Cấu hình số lượng Stop bits (STOP[1:0]), ngắt LIN, xung CK       │
 │ USART_CR3       │ Bật DMA phát DMAT, bật DMA nhận DMAR, điều khiển luồng RTS/CTS   │
 └─────────────────┴──────────────────────────────────────────────────────────────────┘
```

<div align="center">

![Hình 11.5: Sơ đồ ánh xạ các sự kiện ngắt USART tới vector ngắt NVIC (Trích từ RM0090 Figure 320)](assets/ch12/fig_320_interrupt_mapping.png)

*Hình 11.5 – Sơ đồ ánh xạ các sự kiện ngắt USART tới vector ngắt NVIC [RM0090, Figure 320].*

</div>

---

## 11.8 Lập trình bằng thanh ghi (CMSIS) và bằng HAL

### 11.8.1 Khởi tạo và Truyền nhận ký tự bằng Bare-Metal CMSIS

Cấu hình `USART1` (PA9: TX, PA10: RX, cổng Serial J6 của kit F4VE) chạy ở tốc độ **115200 bps**, khung truyền 8N1, xung bus APB2 = 84 MHz:

```c
#include "stm32f4xx.h"

/**
 * @brief Khởi tạo ngoại vi USART1 ở tầng thanh ghi Bare-Metal
 */
void USART1_BareMetal_Init(void) {
    /* 1. Cấp xung nhịp cho GPIOA (AHB1) và USART1 (APB2) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* 2. Cấu hình chân PA9 (TX) và PA10 (RX) sang Alternate Function AF7 */
    // PA9 (TX): Chế độ AF, Push-Pull, High Speed
    GPIOA->MODER &= ~(3U << GPIO_MODER_MODER9_Pos);
    GPIOA->MODER |=  (2U << GPIO_MODER_MODER9_Pos);              // AF mode (10)
    GPIOA->AFR[1] &= ~(0xFU << GPIO_AFRH_AFSEL9_Pos);
    GPIOA->AFR[1] |=  (7U << GPIO_AFRH_AFSEL9_Pos);               // AF7 (USART1)
    GPIOA->OSPEEDR |= (2U << GPIO_OSPEEDER_OSPEED9_Pos);          // High speed

    // PA10 (RX): Chế độ AF, Pull-up (để đường nhận luôn HIGH khi rỗi)
    GPIOA->MODER &= ~(3U << GPIO_MODER_MODER10_Pos);
    GPIOA->MODER |=  (2U << GPIO_MODER_MODER10_Pos);             // AF mode (10)
    GPIOA->AFR[1] &= ~(0xFU << GPIO_AFRH_AFSEL10_Pos);
    GPIOA->AFR[1] |=  (7U << GPIO_AFRH_AFSEL10_Pos);              // AF7
    GPIOA->PUPDR &= ~(3U << GPIO_PUPDR_PUPD10_Pos);
    GPIOA->PUPDR |=  (1U << GPIO_PUPDR_PUPD10_Pos);              // Pull-up đường nhận RX

    /* 3. Cấu hình tốc độ Baudrate = 115200 bps trong USART1->BRR */
    // Với F_PCLK2 = 84 MHz, OVER8 = 0 -> USARTDIV = 45.5625 -> Mantissa = 45, Fraction = 9
    USART1->BRR = (45U << USART_BRR_DIV_Mantissa_Pos) | (9U << USART_BRR_DIV_Fraction_Pos);

    /* 4. Cấu hình khung truyền: 8 bit data (M=0), 1 Stop bit (STOP=00), No Parity (PCE=0) */
    USART1->CR1 &= ~(USART_CR1_M | USART_CR1_PCE);
    USART1->CR2 &= ~(USART_CR2_STOP);

    /* 5. Kích hoạt bộ phát (TE), bộ nhận (RE) và bật nguồn khối USART1 (UE) */
    USART1->CR1 |= (USART_CR1_TE | USART_CR1_RE | USART_CR1_UE);
}

/**
 * @brief Gửi 1 byte ký tự ra ngoài chân TX (Polling cờ TXE)
 */
void USART1_SendChar(char c) {
    while (!(USART1->SR & USART_SR_TXE)); // Chờ bộ đệm phát rỗng
    USART1->DR = (uint8_t)c;
}

/**
 * @brief Gửi một chuỗi văn bản kết thúc bằng ký tự rỗng '\0'
 */
void USART1_SendString(const char *str) {
    while (*str) {
        USART1_SendChar(*str++);
    }
}

/**
 * @brief Nhận 1 byte ký tự từ chân RX (Polling cờ RXNE)
 */
char USART1_ReceiveChar(void) {
    while (!(USART1->SR & USART_SR_RXNE)); // Chờ có dữ liệu đến
    return (char)(USART1->DR & 0xFF);
}
```

> [!NOTE]
> - Trước khi tắt UART hoặc đưa vi điều khiển vào chế độ ngủ tiết kiệm điện, cần chờ cờ `TC` (`while (!(USART1->SR & USART_SR_TC));`) để byte cuối cùng được phát xong hoàn toàn ra ngoài chân chip.
> - Hàm `USART1_ReceiveChar()` trên chưa xử lý cờ lỗi `ORE`. Mục 11.9.2 trình bày cách xử lý triệt để cờ `ORE` trong ngắt.

### 11.8.2 Triển khai UART bằng Thư viện STM32Cube HAL

Mục này đi từ đơn giản đến phức tạp. Người học bắt đầu bằng việc truyền một ký tự, sau đó truyền và nhận chuỗi, rồi chuyển từ Polling sang ngắt (Interrupt) và DMA. Mỗi nội dung kế thừa và phát triển từ kiến thức của nội dung trước.

```text
                 LỘ TRÌNH LẬP TRÌNH UART BẰNG HAL (USART1, PA9/PA10)
 POLLING (chặn)   1. Truyền 1 ký tự (Transmit) ──► 2. Truyền chuỗi
                  3. Nhận 1 ký tự (Receive)    ──► 4. Nhận chuỗi
                                  │
                                  ▼
 NGẮT (không chặn) 5. Truyền bằng ngắt (IT)    ──► 6. Nhận bằng ngắt (1 byte, chuỗi)
                   7. Nhận ngắt + Ring Buffer
                   8. Xử lý lỗi phần cứng (ORE, FE, NE, PE)
                                  │
                                  ▼
 DMA               9. Truyền & nhận bằng DMA (nối sang mục 11.9.3)
```

#### Chuẩn bị chung

**Biến handle `huart1`.** Trong HAL, mọi thông số, trạng thái và bộ đệm của một khối UART nằm trong một cấu trúc `UART_HandleTypeDef`. Với `USART1`, biến này tên là `huart1`.

- Khi chọn `USART1` ở chế độ **Asynchronous** trong STM32CubeMX, mã nguồn tự sinh dòng `UART_HandleTypeDef huart1;` trong `usart.c` (kèm `extern UART_HandleTypeDef huart1;` trong `usart.h`).
- Không tự khai báo thêm biến này bên ngoài các cặp thẻ `/* USER CODE BEGIN ... */` và `/* USER CODE END ... */`. Khi sinh mã lại, CubeMX có thể xóa dòng đó hoặc báo lỗi trùng định nghĩa (Duplicate Symbol).

**Cấu hình trong CubeMX cho các mục trong phần này:**

| Mục cấu hình | Giá trị | Phân mục áp dụng |
|:---|:---|:---:|
| Connectivity → USART1 → Mode | Asynchronous | 12.8.2.1 – 12.8.2.9 |
| Parameter Settings | 115200 Bits/s, Word Length 8 Bits, Parity None, Stop Bits 1 | 12.8.2.1 – 12.8.2.9 |
| NVIC Settings | Bật **USART1 global interrupt** | 12.8.2.5 – 12.8.2.9 |
| DMA Settings | Add `USART1_TX` (DMA2 Stream 7, Normal), Add `USART1_RX` (DMA2 Stream 2, Normal hoặc Circular), Data Width Byte, Memory Increment bật | 12.8.2.9 |

> [!IMPORTANT] **Điều kiện để dùng ngắt UART:**
> Phải bật **USART1 global interrupt** trong NVIC Settings. Nếu không bật, CPU không nhận được ngắt từ ngoại vi và các hàm callback sẽ không bao giờ được gọi.

> [!IMPORTANT] **Thứ tự khởi tạo khi dùng DMA:**
> Trong `main()`, hàm `MX_DMA_Init()` phải được gọi **trước** `MX_USART1_UART_Init()`. Nếu đảo thứ tự, DMA chưa sẵn sàng khi UART khởi tạo và các hàm `_DMA` không chạy.

**Mã khởi tạo mà CubeMX sinh ra (viết lại ở đây để hiểu cách HAL hoạt động):**

```c
#include "stm32f4xx_hal.h"
#include <stdio.h>
#include <string.h>

UART_HandleTypeDef huart1;

void MX_USART1_UART_Init(void) {
    huart1.Instance = USART1;
    huart1.Init.BaudRate = 115200;
    huart1.Init.WordLength = UART_WORDLENGTH_8B;
    huart1.Init.StopBits = UART_STOPBITS_1;
    huart1.Init.Parity = UART_PARITY_NONE;
    huart1.Init.Mode = UART_MODE_TX_RX;
    huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
    huart1.Init.OverSampling = UART_OVERSAMPLING_16;
    HAL_UART_Init(&huart1);                 // Gọi ngầm HAL_UART_MspInit()
}

/* Cấp clock, cấu hình chân PA9 (TX), PA10 (RX) và ngắt NVIC cho USART1 */
void HAL_UART_MspInit(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};

        __HAL_RCC_USART1_CLK_ENABLE();
        __HAL_RCC_GPIOA_CLK_ENABLE();

        GPIO_InitStruct.Pin = GPIO_PIN_9 | GPIO_PIN_10;
        GPIO_InitStruct.Mode = GPIO_MODE_AF_PP;
        GPIO_InitStruct.Pull = GPIO_PULLUP;
        GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
        GPIO_InitStruct.Alternate = GPIO_AF7_USART1;
        HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

        HAL_NVIC_SetPriority(USART1_IRQn, 1, 0);
        HAL_NVIC_EnableIRQ(USART1_IRQn);
    }
}

/* Trong stm32f4xx_it.c */
void USART1_IRQHandler(void) {
    HAL_UART_IRQHandler(&huart1);           // HAL đọc cờ rồi gọi các callback
}
```

> [!TIP] **Kiểm tra bằng loopback:**
> Chưa có mạch USB-TTL thì nối PA9 với PA10 bằng một dây ngắn. Byte phát ra ở TX được nhận lại ngay ở RX. Các mục từ 12.8.2.3 đến 12.8.2.9 đều kiểm tra được theo cách này.

**Kiểu trả về của các hàm HAL UART.** Hầu hết các hàm trả về `HAL_StatusTypeDef`:

| Giá trị | Ý nghĩa với hàm UART |
|:---|:---|
| `HAL_OK` | Hàm thực hiện thành công (với hàm `_IT`, `_DMA`: đã bắt đầu thành công, chưa phải đã xong). |
| `HAL_ERROR` | Tham số sai: con trỏ `pData` bằng `NULL` hoặc `Size` bằng 0. |
| `HAL_BUSY` | UART đang bận một phiên truyền hoặc nhận khác. |
| `HAL_TIMEOUT` | Hết thời gian chờ (chỉ có ở hàm chế độ Polling). |

#### 11.8.2.1 Hàm truyền dữ liệu chế độ Polling HAL_UART_Transmit (Truyền 1 ký tự)

```c
HAL_StatusTypeDef HAL_UART_Transmit(UART_HandleTypeDef *huart, const uint8_t *pData, uint16_t Size, uint32_t Timeout);
```
- `huart`: Con trỏ tới biến quản lý ngoại vi UART (`&huart1`, `&huart2`, ...). Biến này được STM32CubeMX tự động sinh ra trong `usart.c`.
- `pData`: Con trỏ trỏ tới vùng nhớ đệm chứa dữ liệu cần truyền (ép kiểu sang `const uint8_t *`).
- `Size`: Số lượng byte dữ liệu cần truyền (khi truyền 1 ký tự thì `Size = 1`).
- `Timeout`: Thời gian chờ tối đa bằng mili-giây (ms); nếu sau khoảng thời gian này phần cứng chưa nạp xong dữ liệu thì hàm tự động thoát ra để tránh làm CPU bị treo vô hạn.

*Giá trị trả về (`HAL_StatusTypeDef`):*
- `HAL_OK`: Truyền dữ liệu thành công (đã nạp xong toàn bộ số byte vào thanh ghi truyền).
- `HAL_TIMEOUT`: Hết thời gian chờ quy định mà phần cứng chưa sẵn sàng.
- `HAL_BUSY`: Ngoại vi UART đang bận phiên truyền/nhận khác.
- `HAL_ERROR`: Tham số truyền vào không hợp lệ (`pData == NULL` hoặc `Size == 0`).

**Đặc tính hoạt động (Polling - Blocking Mode):**
Polling (thăm dò) là phương thức truyền có chặn (**Blocking**). Khi được gọi, hàm giữ CPU dừng lại trong vòng lặp kín để liên tục kiểm tra cờ trạng thái của phần cứng UART cho đến khi toàn bộ số byte được nạp vào thanh ghi truyền (hoặc hết thời gian chờ Timeout). Trong suốt thời gian này, CPU không thể thực hiện các công việc khác trong `main()`.

**Phần cứng kit STM32F407VET6 (F4VE):**
- Cổng kết nối: Cổng Serial J6 trên kit F4VE (chân PA9 là `USART1_TX`, chân PA10 là `USART1_RX`).
- Mạch nạp/giao tiếp: Kết nối chân PA9 (TX) với chân RX của mạch chuyển USB-TTL, chân GND nối chung với GND máy tính.
- Cấu hình phần mềm Serial Terminal (PuTTY / Tera Term): Tốc độ Baud `115200`, Data bits `8`, Parity `None`, Stop bits `1`, Flow Control `None`.

**Ví dụ thực tế 12.1: Truyền một ký tự 'A' qua USART1:**

```c
uint8_t ch = 'A';
HAL_StatusTypeDef st;

/* Truyền 1 ký tự 'A' qua USART1, thời gian chờ tối đa 100 ms */
st = HAL_UART_Transmit(&huart1, &ch, 1, 100);

if (st != HAL_OK)
{
    /* Xử lý khi truyền không thành công (HAL_TIMEOUT: quá 100 ms; HAL_BUSY: UART đang bận) */
}
```

**Bản chất Bare-metal bên dưới:**
Hàm `HAL_UART_Transmit()` thăm dò cờ `TXE` (Transmit Data Register Empty) trong thanh ghi trạng thái `USART_SR`, sau đó nạp byte dữ liệu vào thanh ghi `USART_DR`:
```c
/* Bản chất vòng lặp bên trong HAL_UART_Transmit khi truyền 1 byte: */
while (!(__HAL_UART_GET_FLAG(huart, UART_FLAG_TXE))) {
    if ((HAL_GetTick() - tickstart) > Timeout) {
        return HAL_TIMEOUT; // Thoát nếu vượt quá thời gian Timeout
    }
}
huart->Instance->DR = (*pData & (uint8_t)0xFF); // Nạp byte dữ liệu vào thanh ghi USART_DR
```
Cơ chế này hoàn toàn tương đương với việc chờ `!(USART1->SR & USART_SR_TXE)` rồi nạp `USART1->DR = ch` ở tầng Bare-metal CMSIS (mục 11.8.1), nhưng được HAL bổ sung cơ chế kiểm soát Timeout bằng hàm `HAL_GetTick()` để loại trừ triệt để nguy cơ treo CPU nếu phần cứng bị kẹt hoặc mất xung clock ngoại vi.

**Quy tắc tính toán và chọn tham số Timeout:**
Ở tốc độ truyền `115200 bps` theo khung chuẩn 8N1 (1 start bit + 8 data bits + 1 stop bit = 10 bit/khung), thời gian vật lý để phát xong 1 byte là:
$$T_{\text{byte}} = \frac{10\text{ bit}}{115200\text{ bps}} \approx 86{,}8\text{ µs} \approx 0{,}087\text{ ms}$$
- Khi truyền **1 byte**, thời gian vật lý chưa tới $0{,}1\text{ ms}$. Thiết lập `Timeout = 100 ms` là hoàn toàn an toàn và dư dả để ngoại vi hoàn tất việc nạp dữ liệu.
- Khi truyền **khối nhiều byte** (ví dụ gói tin $N = 1000$ byte mất thời gian truyền vật lý $T_{\text{truyền}} \approx 87\text{ ms}$), giá trị `Timeout` bắt buộc phải đặt lớn hơn thời gian truyền vật lý thực tế (khuyến nghị tối thiểu gấp đôi, tức $\ge 200\text{ ms}$) để tránh hiện tượng hàm ngắt giữa chừng và trả về lỗi `HAL_TIMEOUT`.

**Kết quả quan sát:**
Mở PuTTY hoặc Tera Term trên máy tính và nhấn nút Reset trên kit F4VE. Ký tự `'A'` xuất hiện chính xác trên màn hình Serial Terminal. Đây chính là nền tảng để xây dựng hàm `UART_SendChar()` trong lộ trình Retarget `printf` ở mục 11.8.4.

#### 11.8.2.2 Truyền chuỗi ký tự và dữ liệu số định dạng qua Polling

Hàm `HAL_UART_Transmit()` được thiết kế để truyền một khối dữ liệu có kích thước `Size` xác định. Để truyền một chuỗi ký tự chuẩn C kết thúc bằng mã rỗng `'\0'`, chuỗi cần được đóng gói qua hàm tiện ích `UART_SendString()`.

```c
void UART_SendString(const char *str);
```
- `str`: Con trỏ trỏ tới chuỗi ký tự cần truyền (chuỗi ký tự chuẩn C kết thúc bằng mã `\0`).

**Phương thức truyền:** Polling có chặn (Blocking). Hàm tính toán chiều dài chuỗi bằng hàm `strlen(str)` và gọi `HAL_UART_Transmit()` một lần duy nhất cho toàn bộ khối dữ liệu.

**Ví dụ thực tế 12.2: Truyền chuỗi ký tự và xuất dữ liệu số định dạng:**

Có hai cách tiếp cận:
- *Cách 1:* Dùng vòng lặp gọi hàm truyền từng ký tự (được đóng gói thành hàm `UART_SendChar()` ở mục 11.8.4, Bước 2).
- *Cách 2 (Khuyên dùng):* Gọi `HAL_UART_Transmit()` một lần duy nhất cho toàn bộ chuỗi:

```c
void UART_SendString(const char *str) {
    /* Ép kiểu sang (const uint8_t *) và truyền toàn bộ độ dài chuỗi, Timeout 100 ms */
    HAL_UART_Transmit(&huart1, (const uint8_t *)str, strlen(str), 100);
}

/* Trong hàm main() */
UART_SendString("Hello STM32!\r\n");

/* Định dạng dữ liệu số nguyên đưa vào chuỗi trước khi gửi */
char msg[48];
int adc = 2048;
snprintf(msg, sizeof(msg), "ADC = %d\r\n", adc);
UART_SendString(msg);
```

**Bản chất Bare-metal và Tối ưu hóa:**
- So với việc dùng vòng lặp gọi hàm truyền từng ký tự (`UART_SendChar()`), việc truyền trọn vẹn cả chuỗi qua `HAL_UART_Transmit()` với `Size = strlen(str)` giúp giảm đáng kể chi phí lệnh (overhead). Thư viện HAL chỉ cần thực hiện khóa tài nguyên (`__HAL_LOCK`), kiểm tra trạng thái ngoại vi một lần duy nhất ở đầu hàm, sau đó liên tục lặp kiểm tra cờ `TXE` và nạp vào thanh ghi `USART_DR` cho đến byte cuối cùng.
- Khi xuất dữ liệu số kèm văn bản, hàm chuẩn `snprintf()` chuyển đổi giá trị số nguyên thành chuỗi ký tự mã ASCII trong bộ đệm `msg`. Nên ưu tiên dùng số nguyên (ví dụ đơn vị mV thay vì Volt) vì trình biên dịch GCC trên STM32CubeIDE mặc định ngắt hỗ trợ in số thực `%f` để tiết kiệm bộ nhớ Flash (chi tiết xem tại mục 11.8.4).

**Kết quả quan sát:**
Trên Serial Terminal máy tính xuất hiện hai dòng thông tin rõ ràng:
```text
Hello STM32!
ADC = 2048
```

#### 11.8.2.3 Hàm nhận dữ liệu chế độ Polling HAL_UART_Receive (Nhận 1 ký tự)

```c
HAL_StatusTypeDef HAL_UART_Receive(UART_HandleTypeDef *huart, uint8_t *pData, uint16_t Size, uint32_t Timeout);
```
- `huart`: Con trỏ tới biến quản lý ngoại vi UART (`&huart1`, `&huart2`, ...).
- `pData`: Con trỏ trỏ tới vùng nhớ đệm lưu trữ dữ liệu nhận được từ ngoại vi (kiểu `uint8_t *`).
- `Size`: Số lượng byte dữ liệu cần nhận (với trường hợp nhận 1 ký tự thì `Size = 1`).
- `Timeout`: Thời gian chờ tối đa bằng mili-giây (ms); nếu sau khoảng thời gian này không có byte dữ liệu nào gửi đến chân RX, hàm tự động thoát ra để giải phóng CPU.

*Giá trị trả về (`HAL_StatusTypeDef`):*
- `HAL_OK`: Đã nhận đủ đúng `Size` byte dữ liệu vào bộ đệm `pData`.
- `HAL_TIMEOUT`: Hết thời gian chờ quy định mà chưa nhận đủ số byte yêu cầu.
- `HAL_BUSY`: Ngoại vi UART đang bận phiên truyền/nhận khác.
- `HAL_ERROR`: Tham số truyền vào không hợp lệ (`pData == NULL` hoặc `Size == 0`).

**Đặc tính hoạt động (Polling - Blocking Mode):**
Khi được gọi, hàm giữ CPU dừng lại trong vòng lặp kín để liên tục kiểm tra cờ trạng thái nhận `RXNE` (Receive Data Register Not Empty). Hàm chỉ thoát ra khi đã đọc đủ số byte yêu cầu hoặc khi đồng hồ đo thời gian vượt quá `Timeout`.

**Phần cứng kit STM32F407VET6 (F4VE):**
- LED D1 trên chân PA6: Mạch điều khiển Active-Low (Cực Cathode nối PA6, Anode nối 3.3V qua điện trở). LED D1 **sáng khi PA6 ở mức 0V (RESET)** và **tắt khi PA6 ở mức 3.3V (SET)**.
- Chân PA10 (`USART1_RX`): Nối với chân TX của mạch chuyển USB-TTL, cấu hình điện trở kéo lên nội vi (Pull-up) để đường truyền luôn ở mức logic cao ổn định khi rảnh.

**Ví dụ thực tế 12.3: Nhận ký tự điều khiển LED D1 và phản hồi Echo:**

```c
int UART_ReceiveChar(uint32_t timeout) {
    uint8_t c;
    /* Đợi nhận 1 byte qua USART1 trong khoảng thời gian timeout (ms) */
    if (HAL_UART_Receive(&huart1, &c, 1, timeout) == HAL_OK) {
        return c;       // Nhận thành công, trả về mã ASCII (0 - 255)
    }
    return -1;          // Hết thời gian chờ, không có byte nào gửi tới
}

/* Trong vòng lặp while(1) của main() */
while (1) {
    int c = UART_ReceiveChar(10); // Thăm dò với thời gian chờ ngắn 10 ms
    if (c == '1') {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET); // Bật LED D1 (Active-Low)
    } else if (c == '0') {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);   // Tắt LED D1
    }
    if (c >= 0) {
        /* Phản hồi (Echo) ký tự vừa nhận về máy tính */
        uint8_t echo_ch = (uint8_t)c;
        HAL_UART_Transmit(&huart1, &echo_ch, 1, 100);
    }
}
```

**Bản chất Bare-metal bên dưới:**
Bên trong hàm `HAL_UART_Receive()`, thư viện HAL thực hiện vòng lặp thăm dò cờ `RXNE` trong thanh ghi `USART_SR` và đọc dữ liệu từ thanh ghi `USART_DR`:
```c
/* Bản chất vòng lặp bên trong HAL_UART_Receive khi nhận 1 byte: */
while (!(__HAL_UART_GET_FLAG(huart, UART_FLAG_RXNE))) {
    if ((HAL_GetTick() - tickstart) > Timeout) {
        return HAL_TIMEOUT; // Hết hạn thời gian chờ
    }
}
*pData = (uint8_t)(huart->Instance->DR & (uint8_t)0x00FF); // Đọc byte và tự động xóa cờ RXNE
```
Cơ chế này hoàn toàn tương đương với việc chờ `!(USART1->SR & USART_SR_RXNE)` rồi đọc `c = USART1->DR` ở tầng Bare-metal CMSIS (mục 11.8.1). Thao tác đọc thanh ghi `DR` sẽ tự động xóa cờ `RXNE` về 0 ở tầng phần cứng.

**Kết quả quan sát:**
Mở PuTTY hoặc Tera Term, gõ phím `'1'`, LED D1 trên kit sáng lên và ký tự `'1'` xuất hiện trên màn hình; gõ phím `'0'`, LED D1 tắt đi.

> [!WARNING] **Hạn chế nghiêm trọng của Polling khi nhận dữ liệu:**
> CPU chỉ đọc được dữ liệu khi đang trực tiếp thi hành bên trong hàm `HAL_UART_Receive()`. Nếu chương trình chính bận thực thi tác vụ khác (ví dụ gọi `HAL_Delay()`), byte tiếp theo gửi đến trong khi byte cũ chưa được đọc khỏi `USART_DR` sẽ làm tràn bộ đệm phần cứng, gây lỗi `ORE` (Overrun Error) và làm mất dữ liệu. Để khắc phục triệt để, hệ thống bắt buộc phải dùng phương thức ngắt (mục 11.8.2.6).

#### 11.8.2.4 Thu nhận chuỗi ký tự qua Polling với ký tự kết thúc dòng

Hàm `HAL_UART_Receive(&huart1, buf, N, timeout)` mặc định chỉ thoát khi đã thu đủ đúng `N` byte dữ liệu. Phương thức này chỉ áp dụng được khi đã biết chính xác độ dài khung truyền cố định. Đối với các lệnh điều khiển nhập từ bàn phím máy tính có độ dài thay đổi bất kỳ, chương trình phải đọc từng ký tự cho đến khi bắt gặp ký tự kết thúc dòng (`\r` hoặc `\n`).

```c
HAL_StatusTypeDef UART_ReceiveLine(char *buf, uint16_t max_len, uint32_t timeout_ms);
```
- `buf`: Con trỏ tới mảng bộ đệm lưu trữ dòng văn bản nhận được.
- `max_len`: Kích thước tối đa của bộ đệm (nhằm chống tràn bộ nhớ đệm Buffer Overflow).
- `timeout_ms`: Thời gian chờ tối đa toàn cục cho toàn bộ quá trình nhập dòng lệnh.

**Ví dụ thực tế 12.4: Thu nhận chuỗi ký tự kết thúc bằng ký tự xuống dòng:**

```c
HAL_StatusTypeDef UART_ReceiveLine(char *buf, uint16_t max_len, uint32_t timeout_ms) {
    uint16_t idx = 0;
    uint8_t c;
    uint32_t t0 = HAL_GetTick();

    while (HAL_GetTick() - t0 < timeout_ms) {
        /* Đọc từng byte với timeout cực ngắn (1 ms) để không nghẽn vòng lặp toàn cục */
        if (HAL_UART_Receive(&huart1, &c, 1, 1) != HAL_OK) {
            continue;                               // Chưa có byte mới, tiếp tục thăm dò
        }
        if (c == '\r' || c == '\n') {
            if (idx > 0) {                          // Đã có dữ liệu thì chốt chuỗi và kết thúc
                buf[idx] = '\0';
                return HAL_OK;
            }
        } else if (idx < max_len - 1) {
            buf[idx++] = (char)c;                   // Lưu ký tự vào mảng bộ đệm
        }
    }
    buf[idx] = '\0';
    return HAL_TIMEOUT;                             // Hết thời gian chờ toàn cục
}

/* Sử dụng trong hàm main() */
char line[32];
while (1) {
    UART_SendString("> ");
    if (UART_ReceiveLine(line, sizeof(line), 10000) == HAL_OK) {
        UART_SendString("Ban vua nhap: ");
        UART_SendString(line);
        UART_SendString("\r\n");
    }
}
```

**Giải thích hoạt động:**
- Hàm đọc từng byte với thời gian chờ cực ngắn (1 ms) để không làm gián đoạn tiến trình kiểm tra timeout toàn cục.
- Ký tự hợp lệ được ghi lần lượt vào `buf[idx++]`. Bộ đếm `idx` luôn được giới hạn nhỏ hơn `max_len - 1` để đảm bảo mảng không bị tràn bộ nhớ và luôn chừa chỗ cho ký tự kết thúc chuỗi `\0`.
- Khi người dùng nhấn Enter, ký tự `\r` (CR - Carriage Return) hoặc `\n` (LF - Line Feed) xuất hiện, chuỗi được chốt bằng `\0` và hàm trả về `HAL_OK`.

**Kết quả quan sát:**
Màn hình Serial Terminal hiển thị dấu nhắc lệnh `> `. Khi gõ chuỗi `HELLO` rồi nhấn phím Enter, vi điều khiển phản hồi ngay lập tức:
```text
> HELLO
Ban vua nhap: HELLO
```

**Đánh giá hạn chế:** Trong suốt thời gian hàm `UART_ReceiveLine()` chờ người dùng nhập lệnh (tối đa lên đến 10 giây), CPU bị khóa cứng bên trong vòng lặp thăm dò (Blocking) và hoàn toàn tê liệt đối với các tác vụ điều khiển khác. Đây là lý do cốt lõi đòi hỏi phải chuyển sang cơ chế truyền nhận bằng ngắt (**Interrupt**).

#### 11.8.2.5 Hàm truyền dữ liệu chế độ Ngắt HAL_UART_Transmit_IT

```c
HAL_StatusTypeDef HAL_UART_Transmit_IT(UART_HandleTypeDef *huart, const uint8_t *pData, uint16_t Size);
```
- `huart`: Con trỏ tới cấu trúc quản lý UART (`&huart1`, `&huart2`, ...).
- `pData`: Con trỏ trỏ tới vùng đệm chứa dữ liệu cần truyền (ép kiểu sang `const uint8_t *`).
- `Size`: Số lượng byte dữ liệu cần truyền.

*Callback hoàn tất truyền dữ liệu (do HAL tự động kích hoạt sau khi phát xong toàn bộ byte):*
```c
void HAL_UART_TxCpltCallback(UART_HandleTypeDef *huart);
```

*Giá trị trả về (`HAL_StatusTypeDef`):*
- `HAL_OK`: Đã kích hoạt ngắt truyền thành công (CPU thoát ra ngay, việc truyền diễn ra ngầm).
- `HAL_BUSY`: Ngoại vi UART đang bận thực hiện phiên truyền/nhận khác.
- `HAL_ERROR`: Tham số truyền vào không hợp lệ (`pData == NULL` hoặc `Size == 0`).

**Đặc tính hoạt động (Interrupt - Non-blocking Mode):**
Khác với phương thức Polling, hàm `HAL_UART_Transmit_IT()` là hàm **không chặn (Non-blocking)**: hàm chỉ thiết lập con trỏ dữ liệu, số byte và bật cờ ngắt phát trong thanh ghi điều khiển rồi trả quyền thực thi về cho CPU ngay lập tức (không có tham số `Timeout`). Việc phát từng byte sẽ do phần cứng ngoại vi và trình phục vụ ngắt phối hợp thực hiện ngầm. Khi phát xong byte cuối cùng, thư viện HAL tự động gọi hàm phản hồi callback `HAL_UART_TxCpltCallback()`.

**Phần cứng kit STM32F407VET6 (F4VE):**
- LED D3 trên chân PA7: Mạch điều khiển Active-Low (0V sáng, 3.3V tắt). Đảo trạng thái chân PA7 trong khi UART phát để chứng minh CPU không bị chặn.
- Điều kiện tiên quyết: Bắt buộc phải tích chọn mục **USART1 global interrupt** trong bảng NVIC Settings của CubeMX để phần cứng kích hoạt ngắt NVIC lên lõi Cortex-M4.

**Ví dụ thực tế 12.5: Truyền chuỗi bằng ngắt kết hợp cờ trạng thái tx_done:**

```c
volatile uint8_t tx_done = 1;       // Cờ báo trạng thái truyền (1: rảnh, 0: đang phát)

HAL_StatusTypeDef UART_SendString_IT(const char *str) {
    if (tx_done == 0) return HAL_BUSY;  // Khối UART đang bận phát chuỗi trước
    tx_done = 0;                        // Đánh dấu UART bắt đầu bận
    HAL_StatusTypeDef st = HAL_UART_Transmit_IT(&huart1, (const uint8_t *)str, strlen(str));
    if (st != HAL_OK) tx_done = 1;      // Nếu khởi tạo ngắt lỗi thì giải phóng cờ
    return st;
}

/* Callback tự động kích hoạt bởi ngắt khi phần cứng phát xong byte cuối cùng */
void HAL_UART_TxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        tx_done = 1;                    // Đánh dấu đã phát xong toàn bộ chuỗi
    }
}

/* Trong hàm main() */
UART_SendString_IT("Line 1\r\n");
while (!tx_done) {
    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7);   // CPU làm việc khác song song: đảo trạng thái LED D3
    HAL_Delay(10);
}
UART_SendString_IT("Line 2\r\n");
```

**Bản chất Bare-metal bên dưới:**
Hàm `HAL_UART_Transmit_IT()` bật bit ngắt `TXEIE` trong thanh ghi điều khiển `USART_CR1`:
```c
/* Tương đương Bare-metal: */
USART1->CR1 |= USART_CR1_TXEIE; // Cho phép ngắt khi thanh ghi phát rỗng (TXE = 1)
```
Mỗi khi thanh ghi `DR` rỗng, phần cứng kích hoạt hàm ngắt `USART1_IRQHandler()`. Hàm này gọi `HAL_UART_IRQHandler()`, nạp byte tiếp theo vào `USART_DR`. Khi byte cuối cùng được nạp xong, HAL tắt `TXEIE` và bật bit ngắt `TCIE` (Transmission Complete). Khi byte cuối cùng dịch xong hoàn toàn ra chân chip, ngắt `TC` xảy ra, HAL tắt `TCIE` và gọi hàm callback `HAL_UART_TxCpltCallback(huart)`.

**Kết quả quan sát:**
Trên màn hình Serial Terminal xuất hiện lần lượt hai dòng `Line 1` và `Line 2`. Đồng thời trên kit F4VE, LED D3 nhấp nháy liên tục trong quá trình truyền dữ liệu, minh chứng rõ ràng cho tính chất đa nhiệm không chặn của phương thức ngắt.

> [!WARNING] **Ba lưu ý quan trọng khi truyền bằng ngắt:**
> 1. **Lỗi `HAL_BUSY`:** Gọi `HAL_UART_Transmit_IT()` lần thứ hai khi lần phát thứ nhất chưa hoàn tất sẽ khiến hàm trả về lỗi `HAL_BUSY` và dữ liệu bị mất. Luôn kiểm tra cờ `tx_done` hoặc giá trị trả về trước khi phát.
> 2. **Bộ đệm dữ liệu bị giải phóng (Stack Corruption):** Con trỏ `pData` truyền vào hàm `_IT` phải duy trì vùng nhớ hợp lệ trong suốt quá trình truyền ngầm. Tuyệt đối không truyền mảng biến cục bộ tự động trên Stack của hàm; bắt buộc dùng biến toàn cục, biến `static` hoặc chuỗi hằng số trong Flash.
> 3. **Xung đột tài nguyên giữa `printf()` và ngắt:** Khi UART đang bận phát dữ liệu bằng ngắt, nếu gọi hàm `printf()` (bên dưới dùng Polling chặn), hàm sẽ nhận mã lỗi `HAL_BUSY` làm mất ký tự log.

#### 11.8.2.6 Hàm nhận dữ liệu chế độ Ngắt HAL_UART_Receive_IT và Callback

```c
HAL_StatusTypeDef HAL_UART_Receive_IT(UART_HandleTypeDef *huart, uint8_t *pData, uint16_t Size);
```
- `huart`: Con trỏ tới cấu trúc quản lý UART (`&huart1`, `&huart2`, ...).
- `pData`: Con trỏ trỏ tới vùng nhớ đệm lưu trữ dữ liệu nhận được.
- `Size`: Số lượng byte dữ liệu cần nhận trước khi kích hoạt callback.

*Callback hoàn tất nhận dữ liệu:*
```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart);
```

**Đặc tính hoạt động (Interrupt Non-blocking):**
Hàm `HAL_UART_Receive_IT()` cấu hình con trỏ lưu trữ, số byte cần nhận và kích hoạt cờ ngắt nhận `RXNEIE` trong thanh ghi `USART_CR1` rồi thoát ra ngay. CPU hoàn toàn tự do thi hành mã nguồn trong `main()`. Khi có tín hiệu đến chân RX, phần cứng sinh ngắt để CPU tạm dừng vài chu kỳ đọc dữ liệu từ `DR` vào bộ đệm `pData`. Khi nhận đủ đúng `Size` byte, thư viện HAL tự động gọi callback `HAL_UART_RxCpltCallback()`.

**Mô hình A: Nhận từng byte dữ liệu bất đồng bộ:**
Đăng ký nhận với `Size = 1`. Mỗi khi có 1 byte đưa đến chân PA10 RX, ngắt kích hoạt và callback được gọi ngay lập tức.

**Ví dụ thực tế 12.6: Nhận từng byte và xử lý qua hàm callback:**

```c
uint8_t rx_byte;
volatile uint8_t rx_flag = 0;       // Cờ báo đã có byte mới

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        rx_flag = 1;                                    // Đặt cờ báo cho main()
        HAL_UART_Receive_IT(&huart1, &rx_byte, 1);      // BẮT BUỘC: Đăng ký nhận byte kế tiếp
    }
}

int main(void) {
    /* Khởi tạo hệ thống và ngoại vi USART1 */
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_USART1_UART_Init();

    HAL_UART_Receive_IT(&huart1, &rx_byte, 1);          // Kích hoạt nhận byte đầu tiên

    while (1) {
        if (rx_flag) {
            rx_flag = 0;
            /* Phản hồi Echo ký tự trong main(), tuyệt đối không gọi trong callback */
            HAL_UART_Transmit(&huart1, &rx_byte, 1, 100);
        }
        /* CPU tự do thực thi các thuật toán điều khiển khác tại đây */
    }
}
```

**Giải thích hoạt động:**
- **Nguyên tắc tái đăng ký ngắt:** Khác với chế độ thanh ghi tự động nhận liên tục, hàm HAL `HAL_UART_Receive_IT()` sẽ tự động vô hiệu hóa ngắt nhận sau khi đã thu đủ số lượng byte đăng ký (`Size = 1`). Do đó, ta bắt buộc phải gọi lại `HAL_UART_Receive_IT()` ở cuối hàm callback để sẵn sàng đón nhận byte tiếp theo.
- **Nguyên tắc chính của hàm ngắt (ISR):** Hàm callback chạy trong ngữ cảnh ngắt phần cứng. Tuyệt đối không gọi các hàm có tính chất chờ chặn lâu như `HAL_UART_Transmit()`, `printf()`, hay `HAL_Delay()` bên trong callback. Chỉ lưu dữ liệu, bật cờ báo hiệu rồi để hàm `main()` xử lý.

**Mô hình B: Thu nhận chuỗi ký tự kết thúc bằng xuống dòng:**
Khi không biết trước độ dài của chuỗi lệnh, callback gom từng byte vào mảng bộ đệm. Khi phát hiện ký tự kết thúc dòng (`\r` hoặc `\n`), callback đóng chuỗi bằng `\0` và chốt cờ `line_ready = 1`:

```c
#define LINE_MAX 32

uint8_t rx_byte;
char rx_line[LINE_MAX];
uint8_t rx_idx = 0;
volatile uint8_t line_ready = 0;

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        if (line_ready == 0) {                          // Chỉ gom dữ liệu khi main() đã xử lý dòng trước
            if (rx_byte == '\r' || rx_byte == '\n') {
                if (rx_idx > 0) {
                    rx_line[rx_idx] = '\0';             // Chốt chuỗi hoàn chỉnh
                    rx_idx = 0;
                    line_ready = 1;                     // Báo cho main() có dòng lệnh mới
                }
            } else if (rx_idx < LINE_MAX - 1) {
                rx_line[rx_idx++] = (char)rx_byte;
            }
        }
        HAL_UART_Receive_IT(&huart1, &rx_byte, 1);      // Đăng ký nhận byte kế tiếp
    }
}

/* Trong while(1) của main() */
if (line_ready) {
    UART_SendString("Ban vua nhap: ");
    UART_SendString(rx_line);
    UART_SendString("\r\n");
    line_ready = 0;                                     // Mở khóa cho phép nhận dòng lệnh tiếp theo
}
```

**Kết quả quan sát:**
Mỗi khi người dùng gõ lệnh và nhấn Enter trên terminal, vi điều khiển phản hồi ngay lập tức dòng chữ vừa nhập mà hàm `main()` không cần phải dừng lại chờ đợi.

> [!WARNING] **Điểm yếu của cơ chế cờ đơn giản:**
> Khi cờ `line_ready` đang bằng 1 (chờ `main()` xử lý), các byte dữ liệu mới truyền đến sẽ bị bỏ qua. Nếu máy tính gửi dồn dập nhiều dòng lệnh liên tiếp, dữ liệu sẽ bị mất. Giải pháp hoàn hảo là kết hợp ngắt nhận với Hàng đợi vòng **Ring Buffer** (mục 11.8.2.7).

#### 11.8.2.7 Thu nhận dữ liệu ngắt kết hợp Hàng đợi vòng Ring Buffer

**Yêu cầu:** Giải quyết triệt để vấn đề mất dữ liệu khi máy tính gửi dữ liệu liên tục ở tốc độ cao bằng cách tách rời hoàn toàn quá trình thu nhận dữ liệu (tầng ngắt - Producer) và quá trình phân tích xử lý dữ liệu (tầng ứng dụng - Consumer).

**Ví dụ thực tế 12.7: Tích hợp ngắt nhận UART với Hàng đợi vòng Ring Buffer:**

Sử dụng cấu trúc `RingBuffer_t` cùng hai hàm `RingBuffer_Put()` và `RingBuffer_Get()` đã được xây dựng ở mục 11.9.2:

```c
RingBuffer_t uart_rx_ring;          // Bộ đệm vòng toàn cục (mặc định head = tail = 0)
uint8_t rx_byte;

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        RingBuffer_Put(&uart_rx_ring, rx_byte);     // Cất byte nhận được vào hàng đợi vòng
        HAL_UART_Receive_IT(&huart1, &rx_byte, 1);  // Tiếp tục nhận byte tiếp theo
    }
}

/* Trong hàm main() */
int main(void) {
    /* Khởi tạo phần cứng */
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_USART1_UART_Init();

    HAL_UART_Receive_IT(&huart1, &rx_byte, 1);      // Đăng ký nhận lần đầu

    while (1) {
        uint8_t b;
        while (RingBuffer_Get(&uart_rx_ring, &b)) {
            CLI_Receive_Handler(b);                 // Đưa từng byte vào máy phân tích lệnh CLI (mục 11.9.1)
        }
        /* Thực hiện các tác vụ nền khác mà không sợ mất dữ liệu UART */
    }
}
```

**Bản chất Bare-metal và Giải thích hoạt động:**
- Trong trình phục vụ ngắt, callback chỉ thực hiện một thao tác cực nhanh là cất byte dữ liệu vào mảng tại vị trí con trỏ `head` rồi thoát ra ngay. Quá trình này chỉ tiêu tốn vài chu kỳ xung nhịp CPU.
- Vòng lặp `main()` rút dữ liệu ra tại vị trí con trỏ `tail` bất kỳ khi nào rảnh tay. Cho dù `main()` có bận xử lý tác vụ nặng mất vài chục mili-giây, luồng ngắt vẫn liên tục cất dữ liệu an toàn vào Ring Buffer mà không làm rơi rụng bất kỳ byte nào.

> [!NOTE] **Phân biệt lập trình ngắt cấp HAL và cấp Bare-metal:**
> Trong ví dụ ở mục 11.9.2, ngắt được viết trực tiếp trong hàm `USART1_IRQHandler()` bằng thanh ghi (`USART_SR` và `USART_DR`). Khi đã sử dụng thư viện HAL, hàm `USART1_IRQHandler()` trong tệp `stm32f4xx_it.c` bắt buộc phải gọi `HAL_UART_IRQHandler(&huart1)`. Hàm này sẽ tự động đọc cờ, kiểm tra lỗi và gọi callback `HAL_UART_RxCpltCallback()`. Hai phương pháp này không được viết chồng lấn trong cùng một dự án.

**Kết quả quan sát:**
Người dùng có thể dán (Paste) một đoạn văn bản dài hàng trăm ký tự từ máy tính vào phần mềm terminal, hệ thống vẫn thu nhận và xử lý đầy đủ 100% không sót một ký tự nào.

#### 11.8.2.8 Xử lý lỗi phần cứng và Tự động phục hồi bằng HAL_UART_ErrorCallback

Trong quá trình truyền thông thực tế, đường truyền có thể gặp xung nhiễu điện từ, sai lệch tốc độ Baud hoặc CPU bị trễ dẫn đến các lỗi phần cứng. Khi phát hiện các lỗi `PE` (Parity Error), `NE` (Noise Error), `FE` (Framing Error) hoặc `ORE` (Overrun Error), thư viện HAL sẽ chốt mã lỗi vào biến `huart->ErrorCode` và tự động kích hoạt callback `HAL_UART_ErrorCallback()`.

```c
void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart);
```
- `huart`: Con trỏ tới cấu trúc quản lý UART gặp lỗi (`&huart1`, `&huart2`, ...).

**Bảng mã lỗi phần cứng trong thư viện HAL:**

| Mã lỗi HAL | Cờ phần cứng | Ý nghĩa kỹ thuật | Nguyên nhân và Biện pháp xử lý |
|:---|:---:|:---|:---|
| `HAL_UART_ERROR_PE` | `PE` | Lỗi kiểm tra chẵn lẻ (Parity) | Sai lệch cấu hình Parity giữa 2 đầu truyền thông. |
| `HAL_UART_ERROR_NE` | `NF` | Nhiễu trên đường dây nhận | Nhiễu xung điện từ; cần bổ sung tụ lọc hoặc chống nhiễu cáp. |
| `HAL_UART_ERROR_FE` | `FE` | Sai khung truyền (Framing Error) | Sai Stop bit; nguyên nhân phổ biến do sai lệch tốc độ Baudrate. |
| `HAL_UART_ERROR_ORE` | `ORE` | Tràn bộ đệm nhận (Overrun Error) | Byte mới đè vào khi byte cũ chưa đọc; khóa cứng mạch nhận. |
| `HAL_UART_ERROR_DMA` | – | Lỗi truyền dữ liệu qua DMA | Kênh DMA bị chặn hoặc lỗi cấu hình bộ nhớ. |

**Yêu cầu:** Lập trình hàm callback xử lý lỗi phần cứng, tự động xóa cờ lỗi `ORE` để mở khóa mạch nhận và phục hồi hoạt động truyền thông.

**Ví dụ thực tế 12.8: Xử lý lỗi phần cứng và phục hồi tự động bằng ErrorCallback:**

```c
volatile uint32_t uart_err_count = 0; // Biến đếm số lần phát sinh lỗi phục vụ gỡ rối

void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        uint32_t err = HAL_UART_GetError(huart);
        if (err & HAL_UART_ERROR_ORE) {
            __HAL_UART_CLEAR_OREFLAG(huart);            // BẮT BUỘC: Xóa cờ ORE để mở khóa mạch nhận
        }
        uart_err_count++;                               // Tăng biến đếm lỗi
        if (huart->RxState == HAL_UART_STATE_READY) {   // Nếu phiên nhận ngắt bị ngắt quãng
            HAL_UART_Receive_IT(huart, &rx_byte, 1);    // Tự động đăng ký nhận lại
        }
    }
}
```

**Bản chất Bare-metal bên dưới:**
- Lỗi `ORE` là lỗi phổ biến và nguy hiểm nhất trong giao tiếp UART. Khi cờ `ORE = 1`, mạch nhận của bộ ngoại vi USART sẽ bị **khóa cứng hoàn toàn**, không thể nhận thêm bất kỳ dữ liệu nào cho đến khi cờ này được phần mềm xóa đi.
- Lệnh macro `__HAL_UART_CLEAR_OREFLAG(huart)` thực thi trình tự đọc thanh ghi `USART_SR` rồi đọc thanh ghi `USART_DR` theo đúng quy định phần cứng trong Reference Manual RM0090 để xóa sạch cờ `ORE`:
  ```c
  /* Bản chất thao tác xóa cờ ORE bên dưới: */
  __IO uint32_t tmpreg;
  tmpreg = huart->Instance->SR;  // Đọc thanh ghi trạng thái SR
  tmpreg = huart->Instance->DR;  // Đọc thanh ghi dữ liệu DR
  UNUSED(tmpreg);
  ```
- Sau khi mở khóa mạch nhận, hàm kiểm tra trạng thái `huart->RxState`. Nếu phiên nhận ngắt trước đó đã bị HAL hủy bỏ do lỗi, hàm lập tức gọi lại `HAL_UART_Receive_IT()` để tái khởi động quá trình thu nhận dữ liệu.

**Kết quả quan sát:**
Khi hệ thống gặp tải nặng dẫn đến tràn bộ đệm `ORE`, hàm callback tự động can thiệp, mở khóa và tiếp tục nhận dữ liệu bình thường mà vi điều khiển không bị treo cứng, biến đếm `uart_err_count` giúp kỹ sư định lượng độ ổn định của hệ thống.

#### 11.8.2.9 Truyền và nhận dữ liệu hiệu năng cao bằng DMA

**Bộ điều khiển DMA (Direct Memory Access)** cho phép truyền dữ liệu trực tiếp giữa bộ nhớ RAM và thanh ghi `USART_DR` của ngoại vi mà hoàn toàn không tiêu tốn chu kỳ xử lý của CPU. CPU chỉ cần kích hoạt lệnh truyền/nhận một lần duy nhất, toàn bộ quá trình dịch chuyển dữ liệu diễn ra hoàn toàn tự động ở tầng phần cứng.

```c
HAL_StatusTypeDef HAL_UART_Transmit_DMA(UART_HandleTypeDef *huart, const uint8_t *pData, uint16_t Size);
HAL_StatusTypeDef HAL_UART_Receive_DMA(UART_HandleTypeDef *huart, uint8_t *pData, uint16_t Size);
```
- `huart`: Con trỏ tới cấu trúc quản lý UART (`&huart1`, `&huart2`, ...).
- `pData`: Con trỏ tới mảng dữ liệu trên RAM (bắt buộc dùng mảng toàn cục hoặc `static` để đảm bảo vùng nhớ hợp lệ trong suốt quá trình DMA chạy ngầm).
- `Size`: Số lượng byte dữ liệu cần truyền hoặc nhận.

*Callback hoàn tất (dùng chung với chế độ ngắt):*
- Phát xong toàn bộ: `HAL_UART_TxCpltCallback(huart)`
- Nhận xong toàn bộ: `HAL_UART_RxCpltCallback(huart)`

**Yêu cầu:** Khai thác tối đa hiệu năng truyền thông UART trên STM32F407 bằng bộ điều khiển DMA2:
- Phát khối dữ liệu chuỗi ra chân TX bằng `HAL_UART_Transmit_DMA()`.
- Nhận khối dữ liệu cố định `N` byte qua DMA Normal bằng `HAL_UART_Receive_DMA()`.
- Nhận gói tin độ dài thay đổi tự động không tốn CPU bằng DMA Circular kết hợp ngắt IDLE Line.

**Ví dụ thực tế 12.9: Lập trình truyền nhận UART hiệu năng cao qua DMA:**

```c
/* A. Phát dữ liệu qua DMA */
uint8_t tx_msg[] = "Hello DMA World!\r\n";           // Bộ đệm toàn cục trên RAM
HAL_UART_Transmit_DMA(&huart1, tx_msg, sizeof(tx_msg) - 1);
/* Khi phát xong toàn bộ khối dữ liệu, HAL sẽ tự động gọi HAL_UART_TxCpltCallback() */

/* B. Nhận đủ N byte bằng DMA (Chế độ Normal) */
uint8_t dma_rx_buf[16];
volatile uint8_t dma_rx_done = 0;

HAL_UART_Receive_DMA(&huart1, dma_rx_buf, sizeof(dma_rx_buf));

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        dma_rx_done = 1;                            // Đã gom đủ 16 byte vào dma_rx_buf
    }
}
```

**C. Nhận gói tin có độ dài thay đổi tự động (DMA Circular + ngắt IDLE Line):**
Trong thực tế, các gói tin truyền thông (như bản tin GPS NMEA, tập lệnh AT của module WiFi/4G) thường có độ dài thay đổi không cố định. Để thu nhận tối ưu, ta cấu hình kênh DMA ở chế độ **Circular** và kích hoạt ngắt **IDLE Line** của bộ USART1 (chi tiết nguyên lý phần cứng ở mục 11.6.2 và mã nguồn hoàn chỉnh ở mục 11.9.3).

> [!NOTE] **Hàm mở rộng `HAL_UARTEx_ReceiveToIdle_DMA()` (STM32CubeF4 HAL v1.27+ / v1.28):**
> Từ các gói thư viện **STM32CubeF4 HAL v1.27 trở lên (bao gồm v1.28)**, STMicroelectronics bổ sung hàm API tiện ích `HAL_UARTEx_ReceiveToIdle_DMA()`. Hàm này tích hợp sẵn việc kích hoạt nhận DMA và bắt sự kiện rỗi đường truyền IDLE (cũng như `HT`/`TC`), sau đó gọi callback `HAL_UARTEx_RxEventCallback(huart, Size)`. Nếu dùng phiên bản HAL cũ hơn, hàm này không tồn tại; giáo trình trình bày phương pháp IDLE + DMA ở Mục 11.9.3 theo cách tiếp cận nền tảng để tương thích với mọi phiên bản HAL và giúp người học hiểu rõ cơ chế thanh ghi bên dưới.

**Kết quả quan sát:**
DMA truyền nhận trực tiếp ở tốc độ cực đại (có thể lên tới 10.5 Mbps trên USART1) mà mức tải CPU xấp xỉ 0%. Vi điều khiển có thể dành toàn bộ tài nguyên cho các thuật toán điều khiển động cơ hoặc xử lý tín hiệu phức tạp.

#### 11.8.2.10 Tổng hợp so sánh ba chế độ lập trình UART trên STM32 HAL

| Tiêu chí so sánh | Chế độ Polling (Thăm dò) | Chế độ Ngắt (Interrupt) | Chế độ DMA (Truy cập bộ nhớ trực tiếp) |
|:---|:---|:---|:---|
| **Trạng thái CPU** | Bị khóa cứng (Blocking) chờ từng byte | Rảnh, chỉ bị gián đoạn ngắt cho từng byte | Rảnh hoàn toàn, chỉ ngắt 1 lần khi xong cả khối |
| **Rủi ro mất dữ liệu** | Rất cao nếu hàm `main()` bận tác vụ khác | Thấp khi dùng Ring Buffer đủ lớn (có theo dõi `overflow_count`) | Rất thấp (phần cứng tự ghi vào RAM; vẫn cần đọc kịp tránh tràn vòng đệm) |
| **Độ phức tạp lập trình** | Đơn giản nhất, dễ tiếp cận | Trung bình (cần quản lý cờ `volatile`, callback) | Nâng cao (cần cấu hình kênh DMA, stream, buffer) |
| **Hàm API tương ứng** | `HAL_UART_Transmit`<br>`HAL_UART_Receive` | `HAL_UART_Transmit_IT`<br>`HAL_UART_Receive_IT` | `HAL_UART_Transmit_DMA`<br>`HAL_UART_Receive_DMA` |
| **Phạm vi ứng dụng tối ưu** | In log gỡ lỗi đơn giản, thử nghiệm ban đầu | Nhận lệnh điều khiển ngắt quãng, tốc độ trung bình | Luồng dữ liệu cảm biến liên tục, tốc độ cao, gói tin lớn |\n\n### 12.8.3 Cấu trúc Handle và cấu hình (UART_HandleTypeDef, UART_InitTypeDef)

Thư viện HAL quản lý ngữ cảnh truyền nhận, bộ đệm DMA hoặc ngắt và trạng thái của UART thông qua cấu trúc `UART_HandleTypeDef`:

#### 1. Cấu trúc ngữ cảnh hoạt động UART_HandleTypeDef
```c
typedef struct __UART_HandleTypeDef {
    USART_TypeDef            *Instance;   /*!< Địa chỉ cơ sở ngoại vi (USART1, USART2, ...) */
    UART_InitTypeDef         Init;       /*!< Tham số cấu hình truyền thông cơ bản */
    const uint8_t            *pTxBuffPtr; /*!< Con trỏ trỏ tới bộ đệm dữ liệu phát */
    uint16_t                 TxXferSize;  /*!< Tổng kích thước gói dữ liệu cần phát (bytes) */
    __IO uint16_t            TxXferCount; /*!< Số byte dữ liệu phát còn lại cần xử lý */
    uint8_t                  *pRxBuffPtr; /*!< Con trỏ trỏ tới bộ đệm nhận dữ liệu */
    uint16_t                 RxXferSize;  /*!< Tổng kích thước gói dữ liệu cần nhận (bytes) */
    __IO uint16_t            RxXferCount; /*!< Số byte dữ liệu nhận còn lại cần thu thập */
    DMA_HandleTypeDef        *hdmatx;     /*!< Con trỏ handle kênh DMA phát (nếu có) */
    DMA_HandleTypeDef        *hdmarx;     /*!< Con trỏ handle kênh DMA nhận (nếu có) */
    HAL_LockTypeDef          Lock;        /*!< Khóa đồng bộ tài nguyên tránh tranh chấp */
    __IO HAL_UART_StateTypeDef gState;    /*!< Trạng thái toàn cục của bộ phát và ngoại vi */
    __IO HAL_UART_StateTypeDef RxState;   /*!< Trạng thái riêng biệt của luồng nhận dữ liệu */
    __IO uint32_t            ErrorCode;   /*!< Mã lỗi phần cứng truyền thông (ORE, FE,...) */
} UART_HandleTypeDef;
```

#### 2. Cấu trúc tham số cấu hình UART_InitTypeDef
```c
typedef struct {
    uint32_t BaudRate;     /*!< Tốc độ Baud (bps): 9600, 115200, 921600,... */
    uint32_t WordLength;   /*!< Độ dài khung: UART_WORDLENGTH_8B hoặc _9B */
    uint32_t StopBits;     /*!< Số Stop bit: UART_STOPBITS_1 hoặc UART_STOPBITS_2 */
    uint32_t Parity;       /*!< Kiểm tra chẵn lẻ: UART_PARITY_NONE, _EVEN, _ODD */
    uint32_t Mode;         /*!< Chế độ: UART_MODE_TX_RX, UART_MODE_TX, UART_MODE_RX */
    uint32_t HwFlowCtl;    /*!< Điều khiển luồng: UART_HWCONTROL_NONE, _RTS, _CTS */
    uint32_t OverSampling; /*!< Lấy mẫu dư: UART_OVERSAMPLING_16 hoặc _8 */
} UART_InitTypeDef;
```

### 11.8.4 Lộ trình xây dựng từ truyền ký tự đến Retarget printf với HAL và Keil C (STM32F407VET6, USART1)

Để hiểu rõ bản chất sư phạm của quá trình chuyển hướng dữ liệu từ thư viện chuẩn C sang phần cứng vi điều khiển, người học tiếp cận theo lộ trình nhận thức tăng tiến qua 6 bước thực hành chi tiết dưới đây:

```text
               LỘ TRÌNH 6 BƯỚC XÂY DỰNG RETARGET PRINTF
 BƯỚC 1: UART_SendChar()    ──► Truyền 1 byte đơn lẻ qua thanh ghi/HAL
 BƯỚC 2: UART_SendString()  ──► Vòng lặp truyền chuỗi ký tự kết thúc '\0'
 BƯỚC 3: Hiểu printf()      ──► Định dạng chuỗi xuất ra Standard Output
 BƯỚC 4: Retarget fputc()   ──► Nối Standard Output của C vào HAL_UART_Transmit()
 BƯỚC 5: Kiểm tra main()    ──► Chạy thực nghiệm, xuất dữ liệu lên Serial Terminal
 BƯỚC 6: Đóng gói module    ──► Tổ chức tệp uart_io.c và đúc kết bản chất sư phạm
```

#### Bước 1: Tạo hàm truyền một ký tự (`UART_SendChar`)

Trước tiên, tạo hàm `UART_SendChar()` để truyền một ký tự (1 byte) qua USART1:

```c
void UART_SendChar(char data)
{
    HAL_UART_Transmit(&huart1, (uint8_t *)&data, 1, 100);
}
```

**Giải thích chi tiết các tham số:**
- `&huart1`: Sử dụng USART1 đã được cấu hình tự động thông qua STM32CubeMX.
- `(uint8_t *)&data`: Địa chỉ của ký tự cần truyền, được ép kiểu sang con trỏ `uint8_t *` theo đúng nguyên mẫu hàm HAL.
- `1`: Số byte dữ liệu cần truyền (ở đây là 1 ký tự = 1 byte).
- `100`: Thời gian chờ tối đa (Timeout) là 100 ms. Nếu sau 100 ms phần cứng chưa gửi xong, hàm sẽ thoát để tránh treo vi điều khiển.

**Ví dụ sử dụng:**
```c
UART_SendChar('A');
UART_SendChar('B');
UART_SendChar('C');
```
Khi thực thi, trên màn hình Serial Terminal sẽ lần lượt xuất hiện chuỗi ký tự `ABC`. Như vậy, hàm `UART_SendChar()` đã truyền thành công từng byte dữ liệu vật lý qua UART.

#### Bước 2: Tạo hàm truyền một chuỗi ký tự (`UART_SendString`)

Từ hàm truyền một ký tự đã xây dựng ở Bước 1, ta xây dựng hàm `UART_SendString()` để truyền liên tiếp toàn bộ một chuỗi ký tự kết thúc bằng mã rỗng `'\0'`:

```c
void UART_SendString(const char *str)
{
    while (*str != '\0')
    {
        UART_SendChar(*str);
        str++;
    }
}
```

**Ví dụ sử dụng:**
```c
UART_SendString("Hello STM32!\r\n");
```

**Giải thích hoạt động:**
- Chuỗi ký tự `"Hello STM32!\r\n"` được lưu trong bộ nhớ dưới dạng một mảng các byte liên tiếp và tự động kết thúc bằng ký tự rỗng `'\0'` (mã ASCII `0x00`).
- Vòng lặp `while (*str != '\0')` tuần tự đọc từng ký tự thông qua toán tử giải tham chiếu `*str`, gọi hàm `UART_SendChar()` để phát byte đó qua ngoại vi USART1, rồi tăng con trỏ `str++` để chuyển sang ký tự kế tiếp.
- Quá trình này lặp lại liên tục cho đến khi con trỏ gặp ký tự kết thúc chuỗi `'\0'` thì vòng lặp dừng lại. Kết quả trên màn hình Serial Terminal (PuTTY / Tera Term) hiển thị trọn vẹn dòng chữ `Hello STM32!` và con trỏ tự động xuống dòng mới nhờ cặp ký tự điều khiển `\r\n` (Carriage Return & Line Feed).

#### Bước 3: Tìm hiểu nguyên tắc hoạt động của `printf()`

Trong ngôn ngữ lập trình C tiêu chuẩn, `printf()` là hàm thuộc thư viện chuẩn `<stdio.h>`, có nhiệm vụ phân tích chuỗi định dạng (Format String), định dạng dữ liệu thành chuỗi ký tự và xuất dữ liệu ra thiết bị đầu ra chuẩn (**Standard Output - stdout**).

**Ví dụ sử dụng:**
```c
printf("Hello STM32!\r\n");
printf("ADC Value = %d\r\n", 2048);
printf("Voltage = %.2f V\r\n", 1.65);
```

Tuy nhiên, khi sử dụng trên vi điều khiển STM32 nhúng trần:
- Hàm `printf()` **chưa mặc nhiên biết** phải truyền dữ liệu qua USART1 hay bất kỳ cổng vật lý nào.
- Nếu không cấu hình, dữ liệu xuất ra sẽ bị rơi vào khoảng trống hoặc vi điều khiển bị treo do cơ chế Semihosting mặc định.

Do đó, ta cần **chuyển hướng đầu ra chuẩn của `printf()` sang UART**. Quá trình này thường được gọi là **Retarget printf**.

#### Bước 4: Tạo hàm `fputc()` để chuyển hướng `printf()` sang UART

Đây là bước quan trọng nhất trong toàn bộ quy trình. Trên trình biên dịch Keil MDK-ARM (khi bật MicroLIB), thư viện C runtime định tuyến từng ký tự xuất ra của hàm `printf()` thông qua một hàm cấp thấp có tên là `fputc()`.

Trước tiên, thêm các tệp tiêu đề thư viện cần thiết:
```c
#include <stdio.h>
#include "usart.h"
```

Sau đó, xây dựng hàm `fputc()` trong dự án:
```c
int fputc(int ch, FILE *f)
{
    uint8_t data = (uint8_t)ch;

    HAL_UART_Transmit(&huart1, &data, 1, HAL_MAX_DELAY);

    return ch;
}
```

**Nguyên lý hoạt động và luồng truyền dữ liệu:**

Khi ta gọi lệnh:
```c
printf("ABC");
```

Thư viện C định dạng nội dung cần xuất và lần lượt chuyển từng ký tự đến hàm `fputc()`. Có thể hình dung quá trình kết nối như sau:

```text
               SƠ ĐỒ NGUYÊN LÝ HOẠT ĐỘNG CỦA HÀM FPUTC() VÀ PRINTF()
 ┌────────────────────────────────────────────────────────────────────────┐
 │ Lệnh gọi: printf("ABC");                                              │
 │ (Yêu cầu xuất chuỗi định dạng ABC)                                     │
 └───────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
 ┌────────────────────────────────────────────────────────────────────────┐
 │ Thư viện C runtime lần lượt gọi hàm fputc() cho từng ký tự:            │
 │   • Ký tự 'A'  ──►  1 byte                                             │
 │   • Ký tự 'B'  ──►  1 byte                                             │
 │   • Ký tự 'C'  ──►  1 byte                                             │
 └───────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
 ┌────────────────────────────────────────────────────────────────────────┐
 │ Hàm fputc() gọi HAL_UART_Transmit(&huart1, &data, 1, HAL_MAX_DELAY):  │
 │ Truyền từng byte qua USART1                                            │
 └───────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
 ┌────────────────────────────────────────────────────────────────────────┐
 │ Tín hiệu vật lý xuất ra chân TX (PA9 trên kit STM32F407VET6)           │
 │ ──► Mạch chuyển đổi USB-TTL ──► Cổng USB Máy tính                      │
 │ ──► Hiển thị chuỗi "ABC" trên Serial Terminal                          │
 └────────────────────────────────────────────────────────────────────────┘
```

Như vậy, hàm `fputc()` đóng vai trò kết nối trực tiếp giữa hàm `printf()` của thư viện chuẩn C và hàm truyền dữ liệu UART của thư viện HAL.

#### Bước 5: Kiểm tra chương trình và các lưu ý trên Keil C

Trong hàm `main()` của tệp `main.c`, sau khi khởi tạo các ngoại vi hệ thống và USART1:

```c
/* USER CODE BEGIN Includes */
#include <stdio.h>
#include "usart.h"
/* USER CODE END Includes */

int main(void)
{
    /* 1. Khởi tạo cấu hình HAL và xung nhịp hệ thống */
    HAL_Init();
    SystemClock_Config();

    /* 2. Khởi tạo GPIO và USART1 do CubeMX sinh mã */
    MX_GPIO_Init();
    MX_USART1_UART_Init();

    /* 3. Xuất dữ liệu kiểm tra chuyển hướng printf */
    printf("Hello STM32!\r\n");
    printf("UART Communication\r\n");
    printf("ADC Value = %d\r\n", 2048);
    printf("Voltage = %.2f V\r\n", 1.65);

    while (1)
    {
        /* Vòng lặp chính của ứng dụng */
    }
}
```

**Kết quả quan sát trên Serial Terminal:**
```text
Hello STM32!
UART Communication
ADC Value = 2048
Voltage = 1.65 V
```

> [!WARNING] **Bốn lưu ý quan trọng khi sử dụng Keil C:**
> 1. **Khai báo đối tượng `huart1`:** Cần bảo đảm đã khai báo đúng biến ngoại vi `extern UART_HandleTypeDef huart1;` từ tệp `usart.h` (do CubeMX tự động sinh ra).
> 2. **Cấu hình tham số cổng Serial Terminal:** Đảm bảo phần mềm máy tính (PuTTY, Tera Term) được cấu hình đúng tốc độ Baud với USART1, ví dụ 115200 bps, định dạng **8N1** (8 data bits, No parity, 1 stop bit).
> 3. **Bật tùy chọn MicroLIB trong Keil C:** 
>    * Nếu sử dụng MicroLIB hoặc thay đổi thư viện C, cách Retarget có thể khác tùy cấu hình. Cần kiểm tra phương pháp Retarget phù hợp với phiên bản Keil đang sử dụng.
>    * Trong Keil uVision, vào **Project** → **Options for Target...** (phím tắt `Alt + F7`) → tab **Target** → tích chọn ô **"Use MicroLIB"**. Bật MicroLIB giúp tắt cơ chế Semihosting mặc định của ARM và kích hoạt cơ chế `fputc()` chuyển hướng ra UART mượt mà.
> 4. **In định dạng số thực (`%f`):** 
>    * Nếu muốn in số thực bằng `%f`, cần bật hỗ trợ *Floating Point Formatting* trong cấu hình thư viện C của Keil C (với Arm Compiler 6, mặc định đã hỗ trợ khi bật MicroLIB).

#### Bước 6: Tổng hợp các hàm sau khi hoàn thành

Sinh viên có thể tổ chức các hàm truyền dữ liệu trong một tệp riêng, ví dụ `uart_io.c` và khai báo nguyên mẫu trong `uart_io.h` để tái sử dụng thuận tiện:

| Tên hàm | Chức năng chi tiết trong kiến trúc hệ thống |
|:---|:---|
| **`UART_SendChar()`** | Truyền một ký tự (1 byte) qua phần cứng UART bằng thư viện HAL. |
| **`UART_SendString()`** | Truyền một chuỗi ký tự kết thúc bằng `'\0'` bằng cách gọi lặp `UART_SendChar()`. |
| **`fputc()`** | Chuyển hướng xuất ký tự của thư viện chuẩn C sang `HAL_UART_Transmit()`. |
| **`printf()`** | Xuất dữ liệu theo định dạng chuỗi, số nguyên và số thực tự động. |

> [!IMPORTANT] **ĐIỂM CẦN NHẤN MẠNH TRONG GIÁO TRÌNH:**
> `UART_SendChar()` là hàm truyền một byte thông qua HAL. `UART_SendString()` được xây dựng từ `UART_SendChar()` để truyền nhiều ký tự. Cuối cùng, hàm `fputc()` được xây dựng để chuyển hướng đầu ra của thư viện C sang UART, nhờ đó có thể sử dụng `printf()` để truyền các chuỗi và dữ liệu đã định dạng qua UART.

#### Triển khai Retarget printf trên trình biên dịch GCC (STM32CubeIDE) với HAL

Khi lập trình bằng trình biên dịch GCC trên STM32CubeIDE, hàm cấp thấp cần định nghĩa đè là `__io_putchar()`:

```c
#include <stdio.h>
#include "usart.h"

int __io_putchar(int ch) {
    HAL_UART_Transmit(&huart1, (uint8_t *)&ch, 1, HAL_MAX_DELAY);
    return ch;
}

int fputc(int ch, FILE *f) {
    return __io_putchar(ch);
}
```

> [!IMPORTANT] **Ba lưu ý quan trọng khi sử dụng printf trong hệ thống nhúng:**
> 1. Với trình biên dịch GCC (STM32CubeIDE), `printf` không in được số thực (`%f`) nếu chưa bật tùy chọn *"Use float with printf from newlib-nano"* (thêm cờ liên kết `-u _printf_float` trong Project Properties → C/C++ Build → Settings → Tool Settings).
> 2. Cuối mỗi chuỗi in bắt buộc nên có `\r\n`. Nếu không có ký tự xuống dòng, dữ liệu có thể nằm trong bộ đệm dòng của thư viện C runtime và chưa được xả ra ngoài chân TX.
> 3. **Tuyệt đối không gọi `printf()` trong trình phục vụ ngắt (ISR)** vì hàm này chờ cờ TXE (blocking) và chiếm dụng thời gian CPU rất lâu, làm tắc nghẽn toàn bộ hệ thống ngắt.

### 11.8.5 Bảng tra cứu tổng hợp các hàm HAL UART thông dụng (Master API Table)

Bảng 11.3 liệt kê 19 hàm API cốt lõi của thư viện STM32Cube HAL cho truyền nhận UART/USART ở cả ba chế độ: Polling (thăm dò), Interrupt (ngắt) và DMA:

Bảng 11.3: Bảng tra cứu các hàm API HAL UART trên STM32F4

| Hàm API HAL | Việc làm / Chức năng | Tham số chính | Kiểu trả về | Tương đương Bare-metal | Lưu ý / Lỗi thường gặp |
|:---|:---|:---|:---:|:---|:---|
| `HAL_UART_Init()` | Khởi tạo phần cứng UART theo cấu hình handle | `huart` | `HAL_StatusTypeDef` | Ghi `USART_BRR`, `USART_CR1`, `CR2`, `CR3` | Bắt buộc phải kích hoạt clock APB và cấu hình chân GPIO AF7 trước trong `HAL_UART_MspInit()`. |
| `HAL_UART_DeInit()` | Hủy khởi tạo ngoại vi UART về trạng thái Reset | `huart` | `HAL_StatusTypeDef` | Xóa bit UE, xóa clock ngoại vi trong RCC | Hủy toàn bộ tiến trình truyền nhận đang dang dở và giải phóng chân GPIO. |
| `HAL_UART_Transmit()` | Truyền khối dữ liệu chặn (Polling / Blocking) | `huart`, `*pData`, `Size`, `Timeout` | `HAL_StatusTypeDef` | Vòng lặp `while(!(SR & TXE)); DR = byte;` | Khóa CPU cho đến khi gửi xong hoặc hết Timeout; không gọi trong ngắt ISR. |
| `HAL_UART_Receive()` | Nhận khối dữ liệu chặn (Polling / Blocking) | `huart`, `*pData`, `Size`, `Timeout` | `HAL_StatusTypeDef` | Vòng lặp `while(!(SR & RXNE)); byte = DR;` | Treo cứng CPU nếu thiết bị đầu xa không gửi đủ Size byte trước khi hết hạn Timeout. |
| `HAL_UART_Transmit_IT()` | Bắt đầu phát dữ liệu bất đồng bộ qua ngắt (Non-blocking) | `huart`, `*pData`, `Size` | `HAL_StatusTypeDef` | Ghi byte đầu vào DR, bật ngắt TXEIE | Bộ đệm pData phải tồn tại liên tục trên RAM (biến toàn cục/static); không dùng biến stack cục bộ. |
| `HAL_UART_Receive_IT()` | Đăng ký nhận khối dữ liệu bất đồng bộ qua ngắt | `huart`, `*pData`, `Size` | `HAL_StatusTypeDef` | Bật ngắt RXNEIE, lưu con trỏ đệm nhận | Chỉ kích hoạt ngắt 1 lần cho Size byte; muốn nhận chuỗi liên tục phải đăng ký lại trong callback. |
| `HAL_UART_Transmit_DMA()` | Bắt đầu truyền dữ liệu tự động bằng bộ điều khiển DMA | `huart`, `*pData`, `Size` | `HAL_StatusTypeDef` | Bật bit DMAT trong CR3, kích hoạt luồng DMA | Không tiêu hao CPU; sau khi phát xong sẽ gọi `HAL_UART_TxCpltCallback()`. |
| `HAL_UART_Receive_DMA()` | Bắt đầu nhận luồng dữ liệu tự động vào RAM bằng DMA | `huart`, `*pData`, `Size` | `HAL_StatusTypeDef` | Bật bit DMAR trong CR3, kích hoạt luồng DMA | Rất hiệu quả khi kết hợp với chế độ Circular hoặc ngắt phát hiện đường rỗi (IDLE Line). |
| `HAL_UART_DMAPause()` | Tạm dừng tiến trình truyền/nhận dữ liệu bằng DMA | `huart` | `HAL_StatusTypeDef` | Xóa bit DMAT hoặc DMAR trong CR3 | Dùng khi cần kiểm soát luồng dữ liệu tạm thời mà không hủy cấu hình kênh DMA. |
| `HAL_UART_DMAResume()` | Phục hồi tiến trình truyền/nhận DMA đã tạm dừng | `huart` | `HAL_StatusTypeDef` | Kích hoạt lại bit DMAT hoặc DMAR trong CR3 | Tiếp tục truyền nhận từ vị trí con trỏ đã dừng lại trước đó. |
| `HAL_UART_DMAStop()` | Dừng truyền nhận qua DMA và giải phóng kênh | `huart` | `HAL_StatusTypeDef` | Tắt DMA Stream, xóa cờ DMAT/DMAR | Đưa trạng thái gState và RxState của UART trở về `HAL_UART_STATE_READY`. |
| `HAL_UART_Abort()` | Hủy phiên truyền nhận đang chạy (Blocking) | `huart` | `HAL_StatusTypeDef` | Xóa TXEIE, TCIE, RXNEIE, tắt DMA | Chuyển trạng thái về READY để chuẩn bị cho giao dịch mới sau khi xảy ra sự cố. |
| `HAL_UART_Abort_IT()` | Hủy bất đồng bộ phiên truyền nhận qua cơ chế ngắt | `huart` | `HAL_StatusTypeDef` | Tắt ngắt nội bộ và kích hoạt Callback Abort | Trả quyền thực thi ngay cho CPU, gọi `HAL_UART_AbortCpltCallback()` khi hoàn tất. |
| `HAL_UART_IRQHandler()` | Hàm phân phối và xử lý toàn diện các sự kiện ngắt UART | `huart` | `void` | Đọc SR, phân nhánh cờ TXE, TC, RXNE, ORE, FE | Bắt buộc phải được gọi bên trong hàm vector ngắt `USARTx_IRQHandler()`. |
| `HAL_UART_TxCpltCallback()` | Callback thông báo đã phát xong hoàn toàn gói tin | `huart` | `void` | Kích hoạt khi cờ TC bật và gửi đủ Size | Người dùng định nghĩa đè; vị trí chuẩn nhất để hạ chân điều khiển chiều DE trong mạng RS-485. |
| `HAL_UART_RxCpltCallback()` | Callback thông báo đã nhận đủ số byte đăng ký | `huart` | `void` | Kích hoạt khi bộ đếm RxXferCount chạm 0 | Phải gọi lại `HAL_UART_Receive_IT()` ở cuối hàm này nếu muốn duy trì việc nhận liên tục. |
| `HAL_UART_ErrorCallback()` | Callback xử lý các lỗi phần cứng truyền thông | `huart` | `void` | Kích hoạt khi có lỗi ORE, NE, FE, PE | Khối nhận sẽ bị khóa cứng nếu cờ ORE bật; bắt buộc phải xóa lỗi và khởi động lại nhận tại đây. |
| `HAL_UART_GetState()` | Truy vấn máy trạng thái hiện thời của bộ điều khiển UART | `huart` | `HAL_UART_StateTypeDef` | Đọc các biến gState và RxState | Dùng để kiểm tra UART có sẵn sàng (READY) hay đang bận (BUSY_TX, BUSY_RX). |
| `HAL_UART_GetError()` | Đọc mã lỗi phần cứng phát sinh trong quá trình truyền nhận | `huart` | `uint32_t` | Trả về biến `huart->ErrorCode` | Trả về các bitmask: `HAL_UART_ERROR_NONE`, `_PE`, `_NE`, `_FE`, `_ORE`, `_DMA`. |

### 11.8.6 Hệ thống Macro thông dụng thao tác UART

Bảng 11.4 liệt kê các macro thao tác trực tiếp lên thanh ghi UART, không tốn chi phí gọi hàm của HAL:

Bảng 11.4: Các macro thông dụng thao tác UART trên STM32F4

| Nhóm chức năng | Tên Macro | Cú pháp sử dụng | Tác động thanh ghi | Mục đích & Trường hợp áp dụng |
|:---|:---|:---|:---|:---|
| **Quản lý Clock RCC** | Bật xung nhịp USART1 | `__HAL_RCC_USART1_CLK_ENABLE()` | `RCC->APB2ENR \\|= RCC_APB2ENR_USART1EN` | Cấp clock cho USART1 trước khi khởi tạo phần cứng. |
| | Bật xung nhịp USART2 | `__HAL_RCC_USART2_CLK_ENABLE()` | `RCC->APB1ENR \\|= RCC_APB1ENR_USART2EN` | Cấp clock cho USART2 (trên bus ngoại vi APB1). |
| | Reset ngoại vi USART1 | `__HAL_RCC_USART1_FORCE_RESET()`<br>`__HAL_RCC_USART1_RELEASE_RESET()` | Ghi bit USART1RST trong `RCC->APB2RSTR` | Reset cứng toàn bộ thanh ghi UART về giá trị mặc định ban đầu. |
| **Bật/Tắt Khối UART** | Bật module UART | `__HAL_UART_ENABLE(__HANDLE__)` | `USARTx->CR1 \\|= USART_CR1_UE` | Đánh thức và kích hoạt khối truyền nhận UART. |
| | Tắt module UART | `__HAL_UART_DISABLE(__HANDLE__)` | `USARTx->CR1 &= ~USART_CR1_UE` | Tắt UART để tiết kiệm năng lượng hoặc khi đổi cấu hình Baudrate. |
| | Xóa sạch bộ đệm dữ liệu | `__HAL_UART_FLUSH_DRREGISTER(__HANDLE__)` | `__IO uint32_t tmp = USARTx->DR; (void)tmp;` | Đọc bỏ thanh ghi DR để giải phóng dữ liệu đọng và xóa cờ RXNE. |
| **Quản lý Cờ Trạng thái** | Kiểm tra cờ trạng thái | `__HAL_UART_GET_FLAG(__HANDLE__, __FLAG__)` | `(USARTx->SR & (__FLAG__)) != 0` | Kiểm tra các cờ quan trọng: `UART_FLAG_TXE`, `UART_FLAG_TC`, `UART_FLAG_RXNE`, `UART_FLAG_IDLE`. |
| | Xóa cờ trạng thái | `__HAL_UART_CLEAR_FLAG(__HANDLE__, __FLAG__)` | Ghi logic 0 hoặc đọc chuỗi thanh ghi SR-DR | Xóa cờ `UART_FLAG_TC`, `UART_FLAG_RXNE` sau khi xử lý. |
| | Xóa cờ lỗi Parity | `__HAL_UART_CLEAR_PEFLAG(__HANDLE__)` | Đọc SR rồi đọc DR | Trình tự bắt buộc theo Reference Manual để giải phóng cờ lỗi Parity. |
| | Xóa cờ Overrun Error | `__HAL_UART_CLEAR_OREFLAG(__HANDLE__)` | Đọc SR rồi đọc DR | Xóa cờ lỗi tràn bộ đệm ORE để mở khóa mạch nhận phần cứng. |
| | Xóa cờ IDLE | `__HAL_UART_CLEAR_IDLEFLAG(__HANDLE__)` | Đọc SR rồi đọc DR | Xóa cờ IDLE sau khi xử lý gói tin (mục 11.9.3). |
| **Quản lý Ngắt Ngoại vi** | Kích hoạt nguồn ngắt | `__HAL_UART_ENABLE_IT(__HANDLE__, __INTERRUPT__)` | Đặt bit tương ứng trong CR1/CR2/CR3 | Bật các ngắt: `UART_IT_TXE`, `UART_IT_TC`, `UART_IT_RXNE`, `UART_IT_IDLE`, `UART_IT_ERR`. |
| | Vô hiệu hóa nguồn ngắt | `__HAL_UART_DISABLE_IT(__HANDLE__, __INTERRUPT__)` | Xóa bit tương ứng trong CR1/CR2/CR3 | Tắt ngắt để tránh CPU bị ngắt liên tục khi hàng đợi rỗng. |
| | Kiểm tra cờ ngắt kích hoạt | `__HAL_UART_GET_IT_SOURCE(__HANDLE__, __IT__)` | Đọc bit cho phép ngắt trong thanh ghi điều khiển | Xác định xem nguồn ngắt cụ thể có đang được phần mềm kích hoạt hay không. |

### 11.8.7 Các lỗi thường gặp khi lập trình UART với HAL

Các lỗi hay gặp được tóm tắt chi tiết ở mục 11.11.2. Bảng gỡ rối đầy đủ nằm ở Phụ lục C (mục C.7).

---

## 11.9 Các bài ứng dụng

### 11.9.1 Ứng dụng 1: Xây dựng giao diện dòng lệnh điều khiển thiết bị (CLI Command Shell)

Ứng dụng nhận lệnh từ máy tính để điều khiển bật/tắt LED D1 (PA6) và LED D3 (PA7) trên kit F4VE. Cả hai LED đều sáng khi chân ở mức thấp (**Active-Low**):

```c
#include <string.h>
#include <stdio.h>

char cmd_buffer[32];
uint8_t cmd_idx = 0;

void Process_CLI_Command(char *cmd) {
    /* Kit F4VE: LED D1 nối PA6, LED D3 nối PA7 (sáng khi mức thấp: RESET = BẬT, SET = TẮT) */
    if (strcmp(cmd, "D1 ON") == 0) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);
        printf("[ACK] LED D1 (PA6) turned ON\r\n");
    } else if (strcmp(cmd, "D1 OFF") == 0) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);
        printf("[ACK] LED D1 (PA6) turned OFF\r\n");
    } else if (strcmp(cmd, "D3 ON") == 0) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET);
        printf("[ACK] LED D3 (PA7) turned ON\r\n");
    } else if (strcmp(cmd, "D3 OFF") == 0) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET);
        printf("[ACK] LED D3 (PA7) turned OFF\r\n");
    } else if (strcmp(cmd, "STATUS") == 0) {
        printf("[ACK] System OK, SYSCLK = 168MHz, HSE = 8MHz, PCLK1 = 42MHz, PCLK2 = 84MHz\r\n");
    } else {
        printf("[ERR] Unknown command: %s\r\n", cmd);
    }
}

void CLI_Receive_Handler(uint8_t byte) {
    // Nếu gặp ký tự xuống dòng (Enter: '\r' hoặc '\n')
    if (byte == '\r' || byte == '\n') {
        if (cmd_idx > 0) {
            cmd_buffer[cmd_idx] = '\0'; // Kết thúc chuỗi
            Process_CLI_Command(cmd_buffer);
            cmd_idx = 0;
        }
    } else if (cmd_idx < sizeof(cmd_buffer) - 1) {
        cmd_buffer[cmd_idx++] = byte;
    }
}
```

> [!TIP]
> Gọi `CLI_Receive_Handler()` trong vòng lặp chính khi lấy byte từ Ring Buffer (mục 11.8.2.7 và mục 11.9.2). Có thể thử trước bằng cách nhận cả dòng lệnh theo mục 11.8.2.6 (Mô hình B). Gõ lệnh dạng `D1 ON` rồi nhấn Enter trên PuTTY/Tera Term (cấu hình gửi kèm ký tự `\r`).

### 11.9.2 Ứng dụng 2: Nhận chuỗi bằng bộ đệm vòng Ring Buffer *(Kiến thức trọng tâm)*

> [!NOTE]
> Ví dụ dưới đây viết ngắt bằng thanh ghi CMSIS-Device. Phiên bản dùng HAL (callback `HAL_UART_RxCpltCallback()`) nằm ở mục 11.8.2.7. Hai cách không dùng chung trong một chương trình.

Ở tốc độ **`115200 bps`** (khung `8N1 = 10 bit/byte`), tốc độ byte cực đại đạt `11 520 byte/giây` (trung bình `~86,8 µs/byte`). Với kích thước `RING_BUFFER_SIZE = 128` (chứa tối đa `127 byte` hữu ích do chừa 1 ô phân biệt đầy/rỗng), hàng đợi chỉ tích trữ được khoảng **`11,0 ms`** dữ liệu đến liên tục. Vì vậy, Ring Buffer giúp hấp thụ các đợt dữ liệu ngắn khi `main()` tạm bận và **giảm rủi ro mất mẫu**, nhưng **không đảm bảo "không bao giờ mất dữ liệu"** nếu vòng lặp chính đọc chậm hơn tốc độ truyền. Hàm `RingBuffer_Put()` cần trả về trạng thái và tăng bộ đếm tràn `overflow_count` để phát hiện lỗi khi gỡ lỗi trên Debugger:

```c
#define RING_BUFFER_SIZE 128U

typedef struct {
    uint8_t  buffer[RING_BUFFER_SIZE];
    volatile uint16_t head;
    volatile uint16_t tail;
    volatile uint32_t overflow_count;   /* Đếm số byte bị mất do đầy Ring Buffer */
    volatile uint32_t ore_count;        /* Đếm số lần tràn phần cứng USART_SR_ORE */
} RingBuffer_t;

RingBuffer_t uart_rx_ring = {{0}, 0U, 0U, 0U, 0U};

/* Trả về 1 nếu ghi thành công, trả về 0 và tăng overflow_count nếu bộ đệm đã đầy */
int RingBuffer_Put(RingBuffer_t *rb, uint8_t byte) {
    uint16_t next_head = (uint16_t)((rb->head + 1U) % RING_BUFFER_SIZE);
    if (next_head == rb->tail) {
        rb->overflow_count++;           /* Ghi nhận tràn đệm thay vì bỏ qua âm thầm */
        return 0;
    }
    rb->buffer[rb->head] = byte;
    rb->head = next_head;
    return 1;
}

int RingBuffer_Get(RingBuffer_t *rb, uint8_t *byte) {
    if (rb->head == rb->tail) {
        return 0;                       /* Bộ đệm rỗng */
    }
    *byte = rb->buffer[rb->tail];
    rb->tail = (uint16_t)((rb->tail + 1U) % RING_BUFFER_SIZE);
    return 1;
}

/* Trong ngắt USART1_IRQHandler (lập trình thanh ghi CMSIS-Device) */
void USART1_IRQHandler(void) {
    uint32_t sr = USART1->SR;

    /* Khi ORE = 1, byte hợp lệ trước đó vẫn nằm trong RDR (RXNE = 1).
     * Bắt buộc chỉ đọc USART1->DR MỘT LẦN duy nhất: vừa lấy được byte hợp lệ trong RDR,
     * vừa thực hiện đủ chuỗi "đọc SR rồi đọc DR" để xóa cờ ORE/FE/NF/PE.
     */
    if ((sr & (USART_SR_RXNE | USART_SR_ORE)) != 0U) {
        uint8_t data = (uint8_t)USART1->DR;
        if ((sr & USART_SR_ORE) != 0U) {
            uart_rx_ring.ore_count++;   /* Ghi nhận đã xảy ra mất byte mới trên đường truyền */
        }
        if ((sr & USART_SR_RXNE) != 0U) {
            (void)RingBuffer_Put(&uart_rx_ring, data);
        }
    }
}

/* Trong vòng lặp chính while (1) của hàm main(): */
// uint8_t b;
// while (RingBuffer_Get(&uart_rx_ring, &b)) {
//     CLI_Receive_Handler(b);
// }
```

> [!WARNING] **Tránh lỗi xóa oan dữ liệu khi xử lý `ORE` trước `RXNE`:**
> Không viết tách hai lệnh đọc `USART1->DR` liên tiếp (`if (sr & ORE) (void)USART1->DR;` rồi mới `if (sr & RXNE) data = USART1->DR;`). Khi tràn `ORE` xảy ra, byte hợp lệ cũ vẫn đang chờ trong `RDR` (`RXNE = 1`); lệnh đọc bỏ đầu tiên sẽ làm mất luôn byte hợp lệ đó và xóa mất cờ `RXNE`, khiến lần đọc thứ hai lấy dữ liệu sai.

### 11.9.3 Ứng dụng 3: Nhận luồng dữ liệu độ dài thay đổi bằng IDLE Line + DMA Circular *(Mở rộng)*

Cấu hình DMA nhận ở chế độ **Circular** (trong `HAL_UART_MspInit()`): `USART1` nhận bằng DMA2 Stream 2, Channel 4 (hoặc Stream 5, Channel 4), hướng Peripheral-to-Memory, kích thước dữ liệu Byte, tự tăng địa chỉ bộ nhớ Memory Increment. DMA ghi liên tục vào `dma_rx_buf` mà không cần dừng/khởi động lại sau mỗi sự kiện. Để tránh lỗi ghi đè cờ đơn khi các ngắt `HT`, `TC` và `IDLE` xảy ra sát nhau trước khi `main()` kịp xử lý, ta đẩy trực tiếp từng đoạn byte mới từ `dma_rx_buf` sang hàng đợi vòng `uart_rx_ring` (đã có `overflow_count`):

```c
#define DMA_RX_BUFFER_SIZE 256U

uint8_t  dma_rx_buf[DMA_RX_BUFFER_SIZE];
static uint16_t old_pos = 0U;          /* Vị trí đã chép đến trong bộ đệm vòng DMA */
volatile uint8_t uart_idle_event = 0U; /* Cờ báo hiệu phát hiện khoảng nghỉ IDLE */

void UART_DMA_Idle_Init(void) {
    /* 1. Kích hoạt DMA nhận chạy liên tục ở chế độ Circular */
    HAL_UART_Receive_DMA(&huart1, dma_rx_buf, DMA_RX_BUFFER_SIZE);

    /* 2. Xóa cờ cũ và bật ngắt IDLE Line trên USART1 */
    __HAL_UART_CLEAR_IDLEFLAG(&huart1);
    __HAL_UART_ENABLE_IT(&huart1, UART_IT_IDLE);
}

/* Đẩy đoạn byte mới từ dma_rx_buf vào uart_rx_ring (xử lý cả trường hợp vòng qua cuối bộ đệm) */
static void UART_PushChunk(const uint8_t *src, uint16_t len) {
    for (uint16_t i = 0U; i < len; i++) {
        (void)RingBuffer_Put(&uart_rx_ring, src[i]);
    }
}

static void UART_Process_NewData(void) {
    uint16_t pos = (uint16_t)(DMA_RX_BUFFER_SIZE - __HAL_DMA_GET_COUNTER(huart1.hdmarx));
    if (pos != old_pos) {
        if (pos > old_pos) {
            UART_PushChunk(&dma_rx_buf[old_pos], (uint16_t)(pos - old_pos));
        } else {
            /* Dữ liệu vòng qua cuối bộ đệm: chép 2 đoạn nối tiếp nhau */
            UART_PushChunk(&dma_rx_buf[old_pos], (uint16_t)(DMA_RX_BUFFER_SIZE - old_pos));
            if (pos > 0U) {
                UART_PushChunk(&dma_rx_buf[0], pos);
            }
        }
        old_pos = pos;
    }
}

/* Trong stm32f4xx_it.c */
void USART1_IRQHandler(void) {
    if (__HAL_UART_GET_FLAG(&huart1, UART_FLAG_IDLE)) {
        __HAL_UART_CLEAR_IDLEFLAG(&huart1); /* Đọc SR rồi DR để xóa cờ IDLE */
        UART_Process_NewData();
        uart_idle_event = 1U;               /* Báo cho vòng lặp chính biết vừa có khoảng nghỉ bus */
    }
    HAL_UART_IRQHandler(&huart1);
}

/* Khi luồng dữ liệu dài hơn nửa hoặc cả bộ đệm DMA mà chưa có IDLE */
void HAL_UART_RxHalfCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        UART_Process_NewData();
    }
}

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        UART_Process_NewData();
    }
}
```

> [!IMPORTANT] **Hai giới hạn kỹ thuật cần hiểu đúng về IDLE Line + DMA Circular:**
> 1. **IDLE không phải ranh giới gói tin tuyệt đối:** Ngắt `IDLE` chỉ báo rằng đường dây RX im lặng đủ thời gian 1 khung truyền (`~87 µs` ở `115200 bps`). Nếu bên phát tạm ngập ngừng giữa chừng một gói tin, `IDLE` sẽ nổ sớm làm tách gói; ngược lại nếu hai gói tin gửi sát nhau không có khoảng nghỉ, cả hai sẽ nhập chung. Vì vậy giao thức ứng dụng thực tế vẫn cần ký tự kết thúc (`\r\n`) hoặc cấu trúc `Header + Length + CRC` để phân tách bản tin trong `main()`.
> 2. **Vẫn có thể mất dữ liệu nếu tràn bộ đệm:** Dù DMA không bị dừng giữa các gói (giảm mạnh rủi ro mất byte so với `HAL_UART_DMAStop()`), nếu `main()` tiêu thụ chậm hơn tốc độ truyền kéo dài thì `uart_rx_ring` vẫn đầy (phản ánh qua `uart_rx_ring.overflow_count`) hoặc DMA quay vòng ghi đè vùng chưa kịp chép. Cần kích thước bộ đệm đủ lớn và theo dõi `overflow_count` khi kiểm thử tải nặng.

### 11.9.4 Ứng dụng 4: Mạng RS-485 Half-Duplex *(Mở rộng, cần module MAX485)*

Mạng RS-485 truyền tín hiệu vi sai hai dây (A và B) ở chế độ bán song công (Half-Duplex), dùng IC chuyển đổi MAX485 với chân điều khiển chiều `DE/RE`. Trên kit F4VE, nối chân `DE/RE` vào **PC0** (chân tự do, không nối thiết bị nào trên kit).

> [!WARNING] **Tránh xung đột chân với màn hình TFT:**
> Tuyệt đối không dùng chân PD4 để điều khiển DE/RE của MAX485, vì trên kit F4VE chân **PD4 chính là tín hiệu `FSMC_NOE`** (Read Enable) của bus màn hình LCD TFT. Dùng PD4 sẽ làm treo bus màn hình ngay lập tức!

```c
#define RS485_DIR_PIN   GPIO_PIN_0
#define RS485_DIR_PORT  GPIOC

void RS485_SetMode_TX(void) {
    HAL_GPIO_WritePin(RS485_DIR_PORT, RS485_DIR_PIN, GPIO_PIN_SET);   /* Chế độ Phát */
}

void RS485_SetMode_RX(void) {
    /* Bảo đảm bit cuối cùng (Stop bit) đã ra khỏi thanh ghi dịch (TC = 1) rồi mới hạ DE/RE */
    uint32_t t0 = HAL_GetTick();
    while (!__HAL_UART_GET_FLAG(&huart1, UART_FLAG_TC)) {
        if ((HAL_GetTick() - t0) > 10U) {
            break;                                                     /* Giới hạn thời gian chờ 10 ms */
        }
    }
    HAL_GPIO_WritePin(RS485_DIR_PORT, RS485_DIR_PIN, GPIO_PIN_RESET); /* Chế độ Nhận */
}

HAL_StatusTypeDef RS485_SendMessage(uint8_t *data, uint16_t len) {
    RS485_SetMode_TX();
    /* HAL_UART_Transmit() là hàm chặn (blocking), đã chờ cờ TC = 1 trước khi trả về HAL_OK.
     * Nếu chuyển sang chế độ không chặn (HAL_UART_Transmit_IT / _DMA), phải hạ DE/RE
     * bên trong hàm callback HAL_UART_TxCpltCallback() (được gọi khi cờ TC bật). */
    HAL_StatusTypeDef st = HAL_UART_Transmit(&huart1, data, len, 100U);
    RS485_SetMode_RX();
    return st;
}
```

---

## 11.10 Bài thực hành

> [!NOTE]
> Xem **[Lab 12A: UART truyền nhận dữ liệu và Ring Buffer](../Thuc_Hanh/Lab_12A_Giao_Tiep_UART_Truyen_Nhan_Du_Lieu_Va_Ring_Buffer.md)** để thực hành bài loopback tự kiểm tra, kết nối mạch USB-TTL với kit, truyền dữ liệu lên máy tính và điều khiển LED bằng lệnh.

---

## 11.11 Tổng kết và lỗi thường gặp

### 11.11.1 Tóm tắt chương

- **Khung truyền 8N1:** 10 bit mỗi byte ($1\text{ Start} + 8\text{ Data} + 0\text{ Parity} + 1\text{ Stop} = 10\text{ bit}$). Thời gian một bit $T_{\text{bit}} = 1 / \text{Baudrate}$. Khi bật Parity với 8 bit dữ liệu bắt buộc phải chọn `M = 1` (9-bit).
- **Tốc độ Baudrate:**

$$\text{Baudrate} = \frac{F_{\text{CK}}}{8 \times (2 - \text{OVER8}) \times \text{USARTDIV}}$$

  Thanh ghi `USART_BRR = (Mantissa << 4) | Fraction`. Bộ USART1, USART6 dùng bus APB2 (84 MHz); bộ USART2 đến UART5 dùng bus APB1 (42 MHz).
- **Cờ trạng thái then chốt:** `TXE` (đệm phát rỗng, sẵn sàng nhận byte tiếp), `TC` (phát xong toàn bộ khung ra chân TX), `RXNE` (có dữ liệu mới trong RDR), `IDLE` (đường dây rỗi sau khi nhận). Trong mạng RS-485 phải chờ cờ `TC` trước khi hạ chân DE/RE về mức nhận.
- **Cờ lỗi phần cứng:** `ORE`, `FE`, `NF`, `PE` được xóa bằng cách đọc `USART_SR` rồi đọc `USART_DR`. Khi bị lỗi `ORE`, byte mới đến bị mất hoàn toàn và mạch nhận bị khóa cứng.
- **Ba giải pháp nhận dữ liệu:** Polling (đơn giản, khóa CPU), ngắt kết hợp Ring Buffer có đếm tràn `overflow_count` (hấp thụ đợt dữ liệu ngắn khi CPU bận), và IDLE kết hợp DMA Circular đẩy sang hàng đợi vòng (giảm tải CPU rõ rệt khi nhận luồng dữ liệu độ dài thay đổi).
- **Lập trình HAL:** `HAL_UART_Receive_IT()` chỉ nhận một lần duy nhất, bắt buộc phải gọi lại ở cuối hàm callback `HAL_UART_RxCpltCallback()`. Bộ đệm dùng cho hàm IT và DMA phải tồn tại liên tục (biến toàn cục hoặc static).
- **Kit F4VE:** Cổng Serial J6 (`TX = PA9`, `RX = PA10`). Khi nối USB-TTL chỉ nối 3 dây: TX, RX, GND; **tuyệt đối không nối VCC 5V**. Khi chưa có mạch USB-TTL, nối tắt PA9 với PA10 để thực hiện loopback tự kiểm tra.

### 11.11.2 Lỗi thường gặp

Bảng 11.5 chẩn đoán 10 lỗi thường gặp nhất trong quá trình lập trình và kết nối phần cứng UART trên STM32F4:

Bảng 11.5 – Bảng chẩn đoán lỗi thường gặp khi làm việc với UART/USART

| Hiện tượng lỗi | Nguyên nhân gốc rễ | Biện pháp khắc phục chuẩn kỹ thuật |
|:---|:---|:---|
| **Máy tính nhận toàn ký tự rác lạ (như `???x` hay ký tự vô nghĩa)** | 1. Baudrate giữa 2 bên không khớp.<br>2. Tính BRR sai bus ngoại vi (APB1 hoặc APB2).<br>3. Khai báo tần số thạch anh `HSE_VALUE` sai. | 1. Cài đặt cùng Baudrate ở cả 2 đầu.<br>2. USART1, USART6 dùng bus 84 MHz, các bộ còn lại dùng 42 MHz.<br>3. Đặt đúng `HSE_VALUE = 8000000` (kit F4VE dùng thạch anh 8 MHz). |
| **Máy tính hoàn toàn không nhận được dữ liệu** | 1. Nối TX với TX, RX với RX.<br>2. Thiếu dây nối Mass chung (GND). | 1. **Bắt buộc nối chéo:** TX của kit sang RX của mạch chuyển, RX của kit sang TX của mạch chuyển.<br>2. Bắt buộc nối chung GND giữa Kit và mạch USB-TTL. |
| **Nhận mất ký tự khi truyền ở tốc độ cao hoặc chuỗi dài** | Lỗi tràn bộ đệm `ORE` do CPU bận tác vụ khác không kịp đọc `USART_DR`. | Chuyển sang dùng hàng đợi vòng **Ring Buffer** trong ngắt hoặc dùng **DMA Circular**; bổ sung xử lý cờ ORE trong ngắt. |
| **Chỉ nhận được đúng một byte đầu tiên rồi dừng hẳn** | Quên gọi lại hàm `HAL_UART_Receive_IT()` bên trong `HAL_UART_RxCpltCallback()`. | Bắt buộc gọi lại `HAL_UART_Receive_IT(&huart1, &rx_byte, 1)` ở cuối hàm Callback. |
| **Dữ liệu phát ra màn hình bị sai lệch hoặc vi điều khiển bị HardFault** | Khai báo bộ đệm truyền phát `pData` là biến cục bộ (nằm trên vùng nhớ Stack) khi gọi `HAL_UART_Transmit_IT()` hoặc `_DMA()`. | Bắt buộc dùng biến toàn cục (Global) hoặc biến có từ khóa `static` để vùng nhớ không bị giải phóng khi thoát hàm. |
| **Hệ thống bị treo cứng khi gọi `HAL_UART_Transmit()` bên trong ngắt ISR** | Hàm blocking chờ cờ và dùng `HAL_GetTick()`, nhưng ngắt SysTick không chạy được do có cùng hoặc thấp hơn độ ưu tiên ngắt. | **Tuyệt đối không gọi hàm blocking trong ISR**; chỉ đặt cờ báo hiệu rồi xử lý việc gửi dữ liệu trong vòng lặp chính. |
| **Mạng RS-485 bị mất từ 1 đến 2 byte cuối cùng của bản tin** | Hạ chân điều khiển chiều `DE/RE` khi mới thấy cờ `TXE = 1`, lúc này byte cuối vẫn đang nằm trong thanh ghi dịch phát. | Phải chờ cờ **`TC = 1` (Transmission Complete)** bật lên rồi mới được hạ chân `DE/RE` về mức nhận. |
| **Vòng lặp `while(!flag)` kiểm tra cờ nhận trong ngắt không bao giờ thoát** | Biến cờ `flag` chia sẻ giữa ISR và hàm `main()` không được khai báo từ khóa `volatile`. | Khai báo biến cờ với từ khóa: `volatile uint8_t flag = 0;` để trình biên dịch không tối ưu hóa vào thanh ghi CPU. |
| **Không nhận được gói tin có độ dài thay đổi không biết trước** | Hàm `HAL_UART_Receive_IT()` bắt buộc phải biết trước chính xác tham số `Size` mới tạo ngắt. | Chuyển sang sử dụng giải pháp kết hợp **ngắt đường rỗi IDLE Line + DMA Circular** (mục 11.9.3). |
| **Kit bị nóng bất thường hoặc máy tính ngắt kết nối USB** | Nối cả chân VCC 5V của mạch USB-TTL vào chân 5V trên cổng J6 của kit F4VE. | **Rút ngay dây VCC**: Chỉ nối 3 dây TX, RX, GND giữa kit và module USB-TTL (mục 11.1.3). |

*Bảng gỡ rối đầy đủ nằm ở Phụ lục C (mục C.7).*

---

## 11.12 Câu hỏi ôn tập và bài tập

*Đáp án và gợi ý nằm ở Phụ lục B (mục B.11).*

### A. Câu hỏi trắc nghiệm

**Câu 1.** Truyền một byte theo khung truyền 8N1 ở tốc độ 115200 bps mất khoảng thời gian bao lâu?
- A. 8,68 µs
- B. 69,4 µs
- C. 86,8 µs
- D. 868 µs

**Câu 2.** Khối USART1 (bus APB2 84 MHz, $\text{OVER8} = 0$) cần cấu hình tốc độ 9600 bps. Giá trị 16-bit nạp vào `USART1->BRR` là:
- A. `0x222E`
- B. `0x02D9`
- C. `0x1117`
- D. `0x0222`

**Câu 3.** Cờ trạng thái `RXNE` được xóa về 0 bằng cách nào sau đây?
- A. Ghi 1 vào bit RXNE
- B. Đọc thanh ghi `USART_DR`
- C. Ghi dữ liệu vào thanh ghi `USART_DR`
- D. Tắt bit UE trong CR1

**Câu 4.** Trong giao tiếp RS-485 Half-Duplex, cờ trạng thái nào cho biết đã phát xong hoàn toàn và an toàn để hạ chân `DE/RE` về mức nhận?
- A. `TXE`
- B. `RXNE`
- C. `TC`
- D. `IDLE`

**Câu 5.** Khi xảy ra lỗi phần cứng Overrun Error (`ORE`), điều gì sau đây xảy ra?
- A. Byte cũ trong RDR bị ghi đè bằng byte mới
- B. Byte mới không được chép vào RDR và bị mất mát vĩnh viễn
- C. Bộ UART tự động khởi động lại
- D. Cờ TXE bị xóa về 0

**Câu 6.** Ngắt phát hiện đường rỗi (IDLE Line Interrupt) thường được sử dụng hiệu quả nhất để:
- A. Báo phát xong một byte
- B. Báo kết thúc một gói tin có độ dài thay đổi không biết trước
- C. Báo lỗi Parity
- D. Thay đổi tốc độ Baudrate tự động

**Câu 7.** Hai chân PA9 và PA10 dùng làm cổng USART1 trên STM32F407 cần được cấu hình Alternate Function mã nào?
- A. AF1
- B. AF5
- C. AF7
- D. AF8

**Câu 8.** Muốn truyền 8 bit dữ liệu kèm theo một bit kiểm tra Parity chẵn, cần cấu hình độ dài từ dữ liệu (Word Length) trong `USART_CR1` là:
- A. 7 bit (`M = 0`)
- B. 8 bit (`M = 0`)
- C. 9 bit (`M = 1`)
- D. 10 bit

---

### B. Câu hỏi lý thuyết

**Câu 9.** Phân tích sự khác biệt căn bản giữa cờ trạng thái `TXE` (Transmit Data Register Empty) và cờ `TC` (Transmission Complete). Trong ứng dụng giao tiếp RS-485 bán song công (Half-Duplex), tại sao việc hạ chân điều khiển chiều `DE/RE` ngay khi có cờ `TXE = 1` sẽ làm mất dữ liệu?

**Câu 10.** Trình bày cơ chế lấy mẫu dư (Oversampling by 16) khi phát hiện Start Bit và giải mã các bit dữ liệu. Điều gì xảy ra khi xung clock của hai thiết bị lệch nhau quá nhiều?

**Câu 11.** Vì sao cờ `RXNE` tự động được xóa khi đọc thanh ghi `USART_DR`, trong khi cờ báo lỗi tràn `ORE` lại yêu cầu trình tự xóa đặc biệt: đọc `USART_SR` rồi đọc `USART_DR`?

**Câu 12.** So sánh ba giải pháp thu nhận dữ liệu UART trên vi điều khiển: Polling cờ `RXNE`, ngắt `RXNEIE` kết hợp Ring Buffer, và ngắt `IDLE Line` kết hợp DMA Circular. Nêu rõ ưu, nhược điểm và phạm vi ứng dụng của từng phương pháp.

**Câu 13.** Trình bày vai trò của điện trở kéo lên nội vi (Pull-up) trên chân RX khi cấu hình GPIO ở chế độ Alternate Function.

**Câu 14.** Nêu cách kết nối chuẩn giữa mạch chuyển USB-TTL với kit F4VE và giải thích lý do kỹ thuật vì sao tuyệt đối không nối chân VCC 5V.

**Câu 15.** Khi dùng hàm `printf` để in số thực (`%f`) trên trình biên dịch GCC (STM32CubeIDE), màn hình hiển thị khoảng trắng hoặc ký tự lỗi. Nêu nguyên nhân gốc rễ và biện pháp xử lý.

---

### C. Bài tập tính toán

**Bài 1 (Tính toán thanh ghi Baudrate).** Hệ thống vi điều khiển STM32F407 sử dụng thạch anh ngoài HSE 8 MHz, thiết lập SYSCLK = 168 MHz, hệ số chia APB1 Prescaler = /4 (APB1 = 42 MHz), APB2 Prescaler = /2 (APB2 = 84 MHz).
- a) Tính giá trị thập lục phân nạp vào thanh ghi `USART2->BRR` để đạt tốc độ 9600 bps và 115200 bps ở chế độ $\text{OVER8} = 0$.
- b) Tính sai số phần trăm thực tế cho từng trường hợp.

**Bài 2 (Truyền thông tốc độ cao).** Ngoại vi USART1 (bus APB2 84 MHz) cần hoạt động ở tốc độ cao 921600 bps.
- a) Tính `USARTDIV`, giá trị nạp vào `USART1->BRR` và sai số phần trăm ở chế độ $\text{OVER8} = 0$.
- b) Lặp lại phép tính với chế độ lấy mẫu $\text{OVER8} = 1$. So sánh sai số giữa hai chế độ.

**Bài 3 (Tính thời gian truyền và thông lượng).** Một hệ thống gửi một khối dữ liệu gồm 1000 byte theo khung truyền chuẩn 8N1 ở tốc độ 115200 bps.
- a) Tính tổng thời gian vật lý cần thiết để phát xong toàn bộ khối dữ liệu.
- b) Tính tốc độ truyền dữ liệu hiệu dụng (Effective Throughput) theo đơn vị Byte/giây.

**Bài 4 (Xác định kích thước an toàn của Ring Buffer).** Luồng dữ liệu cảm biến truyền về liên tục ở tốc độ 115200 bps (khung 8N1). Chương trình chính `main()` có tác vụ ghi Flash mất tối đa 20 ms không thể đọc dữ liệu ra khỏi Ring Buffer. Cần cấp phát bộ đệm Ring Buffer tối thiểu bao nhiêu byte để đảm bảo không bao giờ bị tràn dữ liệu (`ORE`)?

**Bài 5 (Thời điểm kích hoạt ngắt IDLE Line).** Ở tốc độ truyền 115200 bps với khung truyền 8N1, sau khi bit Stop của byte cuối cùng trong gói tin xuất hiện xong, cần khoảng thời gian bao lâu để phần cứng phát hiện đường rỗi và kích hoạt ngắt `IDLE`?

---

### D. Bài tập lập trình

- **Bài L1 (Kiểm tra Loopback phần cứng):** Nối chân PA9 (TX) với PA10 (RX) trên kit F4VE. Viết chương trình phát chuỗi `"HELLO\r\n"` bằng `HAL_UART_Transmit()` và nhận lại chuỗi bằng ngắt `HAL_UART_Receive_IT()`. So sánh chuỗi nhận được với chuỗi phát, nếu khớp 100% thì bật LED D1 (PA6, Active-Low) để báo thành công.
- **Bài L2 (Giao diện dòng lệnh CLI mở rộng):** Mở rộng chương trình CLI ở mục 11.9.1 kết nối với máy tính qua cổng Serial J6: hỗ trợ các lệnh `D1 ON`, `D1 OFF`, `D3 ON`, `D3 OFF`, `STATUS`. Bổ sung thêm lệnh `BTN` trả về trạng thái logic hiện tại của ba nút nhấn trên kit: WK_UP (PA0), K0 (PE4), K1 (PE3).
- **Bài L3 (Nút nhấn phát dữ liệu qua UART):** Cấu hình các nút nhấn trên kit F4VE: mỗi lần nhấn nút K1 (PE3) gửi chuỗi `"K1\r\n"`, nhấn K0 (PE4) gửi `"K0\r\n"`, nhấn WK_UP (PA0) gửi `"WK\r\n"` lên máy tính. Sử dụng giải pháp Ring Buffer ở phía nhận (loopback) và điều khiển bật LED D3 (PA7) khi nhận được đúng chuỗi `"K1"`. Chú ý giải thuật chống dội phím (debounce) phần mềm cho các nút nhấn.
- **Bài L4 (Thu nhận gói tin biến đổi độ dài với IDLE + DMA):** Kết nối loopback PA9 nối PA10. Mỗi lần nhấn nút K1 gửi một gói tin có độ dài thay đổi lần lượt là 3 byte, 10 byte, 40 byte. Triển khai phương pháp DMA Circular kết hợp ngắt IDLE Line (mục 11.9.3) để đo chính xác độ dài từng gói tin nhận được và in ra màn hình máy tính để đối chiếu.
- **Bài L5 (Nhận chuỗi bằng ngắt, truyền bằng ngắt):** Theo mục 11.8.2.5 và mục 11.8.2.6 (Mô hình B), nhận một dòng lệnh kết thúc bằng `'\r'` bằng `HAL_UART_Receive_IT()`, sau đó gửi lại dòng đó kèm tiền tố `"Echo: "` bằng `HAL_UART_Transmit_IT()`. Dùng biến `tx_done` để không gửi chồng. Trong lúc chờ, nháy LED D3 (PA7) bằng `HAL_GetTick()` để chứng tỏ CPU không bị chặn.
- **Bài L6 (Gây lỗi ORE và phục hồi):** Theo mục 11.8.2.8, cho `main()` bận 2 giây bằng `HAL_Delay(2000)` trong khi gõ nhanh nhiều ký tự từ máy tính. Đếm số lần cờ `ORE` bật. Sau đó chuyển sang nhận bằng ngắt có `HAL_UART_ErrorCallback()` và so sánh số byte mất.

---

## 11.13 Tài liệu tham khảo

1. **STMicroelectronics, RM0090 Reference Manual:** Chương *Universal synchronous asynchronous receiver transmitter (USART)*: Sơ đồ khối, định dạng khung truyền, lấy mẫu dư, hệ thống thanh ghi `USART_SR`, `USART_DR`, `USART_BRR`, `USART_CR1`, `USART_CR2`, `USART_CR3`.
2. **STMicroelectronics, Datasheet STM32F407xx (DocID022152):** Bảng *Alternate function mapping*: Mã AF7 (USART1 đến USART3), AF8 (UART4, UART5, USART6). Mục *USART interface characteristics*: Tần số truyền tối đa và đặc tính điện động.
3. **STMicroelectronics, UM1725 User Manual:** Mô tả chi tiết các hàm API `HAL_UART_*` và hệ thống macro `__HAL_UART_*`.
4. **Tài liệu kit STM32 F4VE V2.0 (STM32F407VET6):** Cổng Serial J6 (`TX = PA9`, `RX = PA10`), LED D1 (`PA6`), LED D3 (`PA7`), nút nhấn WK_UP (`PA0`), K0 (`PE4`), K1 (`PE3`); sơ đồ chân kết nối ngoại vi onboard (thẻ MicroSD, màn hình TFT FSMC, SPI Flash W25Q16, nRF24L01).
5. **Bokath, N., "Serial Port Complete: COM Ports, USB Virtual COM Ports, and Ports for Embedded Systems", Lakeview Research.**

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[Lab 12A: UART truyền nhận dữ liệu và Hàng đợi vòng Ring Buffer](../Thuc_Hanh/Lab_12A_Giao_Tiep_UART_Truyen_Nhan_Du_Lieu_Va_Ring_Buffer.md)** để thực hành toàn bộ quy trình thiết kế, kết nối máy tính qua Virtual COM và kiểm thử trên Kit STM32F407VET6.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 10: Bộ chuyển đổi tương tự - số (ADC) và DAC](Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 12: Đọc Ghi bộ nhớ FLASH nội vi STM32F4 →](Chuong_12_Doc_Ghi_Bo_Nho_FLASH_Noi_Vi_STM32F4.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_11 #uart #usart #baudrate #printf_retarget #ring_buffer #dma_idle #rs485
