> **HỆ THỐNG PHỤ LỤC GIÁO TRÌNH STM32F407**
> [← Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger](Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md) | [🏠 Mục lục Giáo trình](README.md) | [Phụ lục C: Sổ tay Gỡ rối Phần cứng →](Phu_Luc_C_So_Tay_Tra_Cuu_Loi_Va_Go_Roi_Phan_Cung_STM32F4.md)

---

# Phụ lục B: Ngân hàng Đáp án và Hướng dẫn Giải Bài tập Giáo trình STM32F407


> [!NOTE]
> **Tóm tắt nội dung Phụ lục B:**
> Tài liệu cung cấp đáp án chi tiết, phương pháp giải toán định lượng, phân tích mã nguồn và gợi ý kỹ thuật cho toàn bộ hệ thống câu hỏi lý thuyết, bài tập tính toán và bài tập lập trình từ **Chương 01 đến Chương 15** và **Phụ lục D (DMA)** của Giáo trình STM32F407:
> - **Phần B.1 - B.3: Nền tảng kiến trúc, Clock Tree và Ngôn ngữ C Bare-metal:** Giải thích cơ chế Bus Matrix, giải bài toán chia tần số PLL 168 MHz, phân tích con trỏ thanh ghi bitmask và cấu trúc CMSIS.
> - **Phần B.4 - B.6: GPIO, SysTick và Quản lý ngắt NVIC/EXTI:** Tính toán điện trở kéo, phân tích Non-blocking Soft Timer, phân bổ nhóm ưu tiên ngắt `NVIC_PriorityGroup_4` và chống dội phím.
> - **Phần B.7 - B.9: Timers, PWM và Khối Input Capture/Output Compare:** Công thức tính `PSC`/`ARR` cho tần số và độ phân giải PWM, đo chu kỳ/độ rộng xung siêu âm HC-SR04, tính vận tốc động cơ qua Encoder Mode.
> - **Phần B.10 - B.12: ADC/DAC (tích hợp DMA), UART/USART (tích hợp DMA + IDLE) và Flash nội vi:** Tính thời gian chuyển đổi ADC đa kênh DMA, thiết kế Ring Buffer ngắt UART, và thuật toán mô phỏng EEPROM trên Sector 7.
> - **Phần B.13 - B.15 & B.D: Các giao thức nối tiếp công nghiệp (I2C, SPI, 1-Wire) và Tham chiếu DMA:** Tính toán giá trị thanh ghi `CCR`/`TRISE` I2C, giải phóng bus 9-clock, tốc độ xung nhịp SPI2 trên APB1, cảm biến DS18B20 và chuyển khối nhớ DMA.

---

## B.1 Đáp án Chương 01: Kiến trúc ARM Cortex-M4 và Bus Matrix

### B.1.1 Câu hỏi lý thuyết
1. **Lõi Cortex-M4 và Khối FPU:**
   Lõi ARM Cortex-M4 kiến trúc ARMv7E-M trang bị pipeline 3 tầng (Fetch, Decode, Execute) và tập lệnh Thumb-2. Khối tính toán dấu phẩy động đơn FPU (FPv4-SP) tăng tốc các phép toán số thực `float` bằng phần cứng qua các lệnh chuyên dụng (như `VDIV.F32`, `VMUL.F32`), giảm thời gian thực thi phép nhân/chia số thực từ hàng trăm chu kỳ CPU xuống chỉ còn 1 chu kỳ.
2. **Kiến trúc Bus Matrix đa tầng (Multi-AHB Matrix):**
   Bus Matrix cho phép nhiều Master (lõi Cortex-M4 qua bus I, D, S; bộ điều khiển DMA1; DMA2; USB OTG) truy cập đồng thời vào các Slave khác nhau (Flash, SRAM1, SRAM2, AHB1, AHB2, APB1, APB2) mà không bị xung đột, nâng cao băng thông xử lý song song tối đa.

### B.1.2 Bài tập tính toán
3. **Bài toán địa chỉ vùng nhớ bit-band:**
   Công thức chuyển đổi địa chỉ Bit-band SRAM ($0\text{x2000 0000} \dots 0\text{x200F FFFF}$):
$$\text{Bit-Word-Addr} = \text{Var-Base} + (\text{Byte-Offset} \times 32) + (\text{Bit-Number} \times 4)$$
   Với byte tại địa chỉ `0x20000100`, bit số 5:
   - $\text{Var-Base} = 0\text{x2200 0000}$ (Vùng Bit-band alias của SRAM)
   - $\text{Byte-Offset} = 0\text{x20000100} - 0\text{x20000000} = 0\text{x100}$ ($256$ thập phân)
   - $\text{Bit-Word-Addr} = 0\text{x22000000} + (0\text{x100} \times 32) + (5 \times 4) = 0\text{x22000000} + 0\text{x2000} + 0\text{x14} = 0\text{x22002014}$.

---

## B.2 Đáp án Chương 02: Quản lý Xung nhịp Hệ thống và Khởi động

### B.2.1 Bài toán tính toán thông số PLL cấu hình SYSCLK = 168 MHz
1. **Dữ liệu đầu vào:** Thạch anh ngoài $\text{HSE} = 8\text{ MHz}$. Mục tiêu: $\text{SYSCLK} = 168\text{ MHz}$, $\text{USB/SDIO} = 48\text{ MHz}$.
2. **Tính toán các hệ số chia/nhân PLL:**
   - Bước 1: Chuẩn hóa tần số ngõ vào bộ so pha $f_{\text{VCO-IN}} = 1\text{ MHz} \dots 2\text{ MHz}$ (Khuyến nghị $1\text{ MHz}$ để giảm jitter):
$$\text{PLLM} = 8 \implies f_{\text{VCO-IN}} = \frac{8\text{ MHz}}{8} = 1\text{ MHz}$$
   - Bước 2: Nhân tần số $f_{\text{VCO-OUT}}$ trong dải cho phép $192\text{ MHz} \dots 432\text{ MHz}$:
$$f_{\text{VCO-OUT}} = f_{\text{VCO-IN}} \times \text{PLLN} = 1\text{ MHz} \times 336 = 336\text{ MHz} \quad (\text{Thỏa mãn } \le 432\text{ MHz})$$
   - Bước 3: Chia cho $\text{PLLP}$ để lấy $\text{SYSCLK} = 168\text{ MHz}$:
$$\text{PLLP} = \frac{336\text{ MHz}}{168\text{ MHz}} = 2 \quad (\text{Mã cấu hình bit } 00\text{b})$$
   - Bước 4: Chia cho $\text{PLLQ}$ để lấy xung $48\text{ MHz}$ cho USB OTG FS:
$$\text{PLLQ} = \frac{336\text{ MHz}}{48\text{ MHz}} = 7$$
3. **Các bộ chia bus ngoại vi:**
   - $\text{AHB PRESC} = /1 \implies \text{HCLK} = 168\text{ MHz}$.
   - $\text{APB1 PRESC} = /4 \implies f_{\text{PCLK1}} = 42\text{ MHz}$ (Tối đa $42\text{ MHz}$).
   - $\text{APB2 PRESC} = /2 \implies f_{\text{PCLK2}} = 84\text{ MHz}$ (Tối đa $84\text{ MHz}$).

---

## B.3 Đáp án Chương 03: Cơ sở C trong Lập trình Bare-Metal

### B.3.1 Câu hỏi con trỏ và từ khóa `volatile`
1. **Tại sao thanh ghi phần cứng bắt buộc phải khai báo `volatile`?**
   Từ khóa `volatile` báo cho trình biên dịch C (như Arm Compiler / GCC) biết giá trị của biến tại địa chỉ ô nhớ này có thể bị thay đổi bất ngờ bởi phần cứng ngoại vi mà không phụ thuộc vào các dòng lệnh mã nguồn. Trình biên dịch sẽ bị cấm tối ưu hóa (không lưu biến tạm vào thanh ghi lõi R0-R12), bắt buộc mỗi lần đọc/ghi phải truy xuất trực tiếp vào ô nhớ bộ nhớ bus.
2. **Kỹ thuật thao tác bitmask an toàn:**
   - Bật bit thứ $n$: `REG |= (1U << n);`
   - Xóa bit thứ $n$: `REG &= ~(1U << n);`
   - Đảo trạng thái bit thứ $n$: `REG ^= (1U << n);`
   - Kiểm tra bit thứ $n$: `if (REG & (1U << n)) { ... }`

---

## B.4 Đáp án Chương 04: Cổng Vào Ra Đa Năng GPIO

### B.4.1 Bảng phân tích trạng thái nút nhấn và LED trên Kit F4VE
###### Bảng B.1: Tóm tắt logic điều khiển ngoại vi Onboard Kit STM32F407VET6
| Ngoại vi Onboard | Chân MCU | Kiểu mạch phần cứng | Mức logic tác động | Cấu hình thanh ghi PUPDR |
| :--- | :---: | :--- | :---: | :--- |
| **LED D1** | `PA6` | Cực âm nối PA6, cực dương qua trở lên $3.3\text{V}$ (Current Sink) | **Mức 0 (Active-LOW)** | Không cần kéo trở nội (`PUPDR = 00b`) |
| **LED D3** | `PA7` | Cực âm nối PA7, cực dương qua trở lên $3.3\text{V}$ (Current Sink) | **Mức 0 (Active-LOW)** | Không cần kéo trở nội (`PUPDR = 00b`) |
| **Nút WK_UP** | `PA0` | Nút bấm nối lên $3.3\text{V}$, nhả nút thả nổi | **Mức 1 (Active-HIGH)** | Bắt buộc kéo trở xuống đất (`PUPDR = 10b` Pull-down) |
| **Nút K0** | `PE4` | Nút bấm nối xuống Mass GND, nhả nút thả nổi | **Mức 0 (Active-LOW)** | Bắt buộc kéo trở lên nguồn (`PUPDR = 01b` Pull-up) |
| **Nút K1** | `PE3` | Nút bấm nối xuống Mass GND, nhả nút thả nổi | **Mức 0 (Active-LOW)** | Bắt buộc kéo trở lên nguồn (`PUPDR = 01b` Pull-up) |

---

## B.5 Đáp án Chương 05: Bộ Định thời SysTick

### B.5.1 Tính toán thanh ghi `LOAD`
Tần số hệ thống $\text{HCLK} = 168\text{ MHz}$. Nguồn clock SysTick chọn lõi CPU (`CLKSOURCE = 1`).
1. **Chu kỳ ngắt $1\text{ ms}$ ($1000\text{ Hz}$):**
$$\text{LOAD} = (168\text{ MHz} \times 0.001\text{ s}) - 1 = 168000 - 1 = 167999 \quad (\text{0x28FFF})$$
2. **Chu kỳ ngắt $1\ \mu\text{s}$ ($1\text{ MHz}$):**
$$\text{LOAD} = (168\text{ MHz} \times 10^{-6}\text{ s}) - 1 = 168 - 1 = 167 \quad (\text{0xA7})$$

---

## B.6 Đáp án Chương 06: Bộ Quản lý Ngắt NVIC và EXTI

### B.6.1 Cơ chế chia nhóm độ ưu tiên `NVIC_PriorityGroup_4`
Trong nhóm `NVIC_PriorityGroup_4` (quy chuẩn khuyến nghị cho hệ thống Cortex-M4 và FreeRTOS):
- Toàn bộ 4 bit trong thanh ghi `IPR` được dùng làm **Preemption Priority** ($0 \dots 15$).
- Số bit dành cho Sub-priority là **0 bit**.
- Số giá trị ưu tiên càng nhỏ thì mức độ ưu tiên càng cao (mức 0 là ưu tiên cao nhất, mức 15 là thấp nhất).
- Ngắt có Preemption Priority thấp hơn có thể chen ngang (preempt) ngắt có Preemption Priority cao hơn đang thực thi.

---

## B.7 Đáp án Chương 07: Bộ Định thời Timers Cơ bản và Đa năng

### B.7.1 Tính toán thông số định thời chu kỳ 1 giây ($1\text{ Hz}$)
- Tần số Timer clock trên APB1: $f_{\text{TIM-CLK}} = 42\text{ MHz} \times 2 = 84\text{ MHz}$.
- Công thức chu kỳ ngắt tràn Update Event:
$$T_{\text{UEV}} = \frac{(\text{PSC} + 1) \times (\text{ARR} + 1)}{f_{\text{TIM-CLK}}}$$
- Chọn $\text{PSC} = 8399 \implies \text{PSC} + 1 = 8400$:
  Tần số đếm của bộ đếm là:
$$f_{\text{CNT}} = \frac{84\text{ MHz}}{8400} = 10\text{ kHz} \quad (T_{\text{tick}} = 100\ \mu\text{s})$$
- Để đạt chu kỳ $1.0\text{ giây}$:
$$\text{ARR} + 1 = 1.0\text{ s} \times 10\text{ kHz} = 10000 \implies \text{ARR} = 9999$$

---

## B.8 Đáp án Chương 08: Điều Chế Độ Rộng Xung PWM

### B.8.1 Điều khiển động cơ Servo SG90 ($50\text{ Hz}$, $T = 20\text{ ms}$)
1. **Tính `PSC` và `ARR` cho Timer chạy ở tần số $84\text{ MHz}$:**
   - Chọn tần số đếm bộ đếm $f_{\text{CNT}} = 1\text{ MHz}$ ($1\ \mu\text{s}/\text{tick}$):
$$\text{PSC} = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 84 - 1 = 83$$
   - Chu kỳ PWM $T = 20\text{ ms} = 20000\ \mu\text{s}$:
$$\text{ARR} = 20000 - 1 = 19999$$
2. **Tính toán giá trị thanh ghi `CCR` điều khiển góc quay:**
   - Góc $0^\circ$ (Độ rộng xung $1.0\text{ ms} = 1000\ \mu\text{s}$): $\text{CCR} = 1000$.
   - Góc $90^\circ$ (Độ rộng xung $1.5\text{ ms} = 1500\ \mu\text{s}$): $\text{CCR} = 1500$.
   - Góc $180^\circ$ (Độ rộng xung $2.0\text{ ms} = 2000\ \mu\text{s}$): $\text{CCR} = 2000$.

---

## B.9 Đáp án Chương 09: Input Capture và Đo Cảm biến Siêu âm HC-SR04

### B.9.1 Tính toán khoảng cách từ độ rộng xung Echo
Xung phản hồi Echo có độ rộng xung đo được là $\Delta t = 1160\ \mu\text{s}$.
Vận tốc âm thanh trong không khí ở $25^\circ\text{C}$ là $v \approx 340\text{ m/s} = 0.034\text{ cm/}\mu\text{s}$.
Khoảng cách từ cảm biến tới vật cản:
$$D = \frac{v \times \Delta t}{2} = \frac{0.034 \times 1160}{2} = \frac{39.44}{2} = 19.72\text{ cm}$$

---

## B.10 Đáp án Chương 10: Bộ Chuyển đổi ADC và DAC

### B.10.1 Tính toán điện áp tương tự và nhiệt độ cảm biến nội
1. **Giá trị ADC 12-bit đọc về:** $\text{ADC-RAW} = 2480$, điện áp tham chiếu $V_{\text{REF+}} = 3.3\text{V}$.
$$V_{\text{IN}} = \frac{\text{ADC-RAW} \times V_{\text{REF+}}}{4095} = \frac{2480 \times 3.3}{4095} \approx 1.9985\text{ V}$$
2. **Cảm biến nhiệt độ nội STM32F407 (RM0090 Section 13.10):**
   - Thông số đặc tính: $V_{25} \approx 0.76\text{ V}$, Độ dốc $\text{Avg-Slope} \approx 2.5\text{ mV/}^\circ\text{C} = 0.0025\text{ V/}^\circ\text{C}$.
   - Đo được $V_{\text{SENSE}} = 0.81\text{ V}$.
$$T(^\circ\text{C}) = \frac{V_{\text{SENSE}} - V_{25}}{\text{Avg-Slope}} + 25 = \frac{0.81 - 0.76}{0.0025} + 25 = \frac{0.05}{0.0025} + 25 = 20 + 25 = 45^\circ\text{C}$$

---

## B.11 Đáp án Chương 11: Truyền thông Nối tiếp UART/USART

### B.11.1 Tính toán thanh ghi `USART_BRR` cho Baudrate 115200 bps
Ngoại vi USART1 nối trên bus APB2 có tần số $f_{\text{PCLK2}} = 84\text{ MHz}$. Chế độ lấy mẫu `OVER8 = 0` (lấy mẫu 16 lần):
$$\text{USARTDIV} = \frac{f_{\text{PCLK2}}}{16 \times \text{Baudrate}} = \frac{84000000}{16 \times 115200} = \frac{84000000}{1843200} \approx 45.5729$$
- Phần nguyên (Mantissa): $\text{DIV-Mantissa} = 45 = 0\text{x2D}$.
- Phần thập phân (Fraction): $\text{DIV-Fraction} = \text{round}(0.5729 \times 16) = \text{round}(9.166) = 9 = 0\text{x09}$.
- Giá trị nạp vào thanh ghi `USART1->BRR`:
$$\text{BRR} = (45 \ll 4) | 9 = 0\text{x2D9}$$
- Tốc độ Baud thực tế đạt được:
$$\text{Baud}_{\text{real}} = \frac{84000000}{16 \times (45 + \frac{9}{16})} = \frac{84000000}{16 \times 45.5625} = 115226.07\text{ bps}$$
- Sai số Baudrate:
$$\text{Error} = \frac{115226.07 - 115200}{115200} \times 100\% = +0.0226\% \quad (\text{Thỏa mãn chuẩn } < 1.5\%)$$

---

## B.12 Đáp án Chương 12: Đọc Ghi Bộ nhớ Flash Nội vi

### B.12.1 Tại sao phải chọn Sector 7 trên STM32F407VET6 để mô phỏng EEPROM?
- STM32F407VET6 có dung lượng Flash 512 Kbytes phân bổ từ Sector 0 đến Sector 7.
- Sector 0 ($16\text{ KB}$, `0x08000000`) chứa Vector Table và Reset Handler.
- Các Sector 1 đến Sector 6 chứa mã máy của chương trình ứng dụng (giới hạn `FLASH LENGTH = 384K` trong Linker Script).
- Sector 7 có dung lượng $128\text{ KB}$ nằm ở cuối cùng (`0x08060000` đến `0x0807FFFF`), cách ly với vùng thực thi mã lệnh, bảo đảm quá trình xóa Sector không ghi đè chương trình đang chạy (kèm kiểm tra `Magic/CRC` tránh dữ liệu hỏng khi mất nguồn).

---

## B.13 Đáp án Chương 13: Giao tiếp I2C

### B.13.1 Tính toán thanh ghi `CCR` và `TRISE` (APB1 = 42 MHz)
- Chế độ Standard Mode $100\text{ kHz}$:
$$\text{CCR} = \frac{5\ \mu\text{s}}{\frac{1}{42\text{ MHz}}} = 210, \quad \text{TRISE} = (1000\text{ ns} \times 42\text{ MHz}) + 1 = 43$$
- Chế độ Fast Mode $400\text{ kHz}$ với $\text{DUTY} = 0$ ($T_{\text{low}} / T_{\text{high}} = 2$):
  - Chu kỳ $T_{\text{SCL}} = 2.5\ \mu\text{s} \implies T_{\text{high}} = \frac{2.5}{3} \approx 0.8333\ \mu\text{s}$.
$$\text{CCR} = \frac{0.8333\ \mu\text{s}}{\frac{1}{42\text{ MHz}}} = 35$$
  - Thời gian sườn lên tối đa trong Fast mode là $300\text{ ns}$:
$$\text{TRISE} = (300\text{ ns} \times 42\text{ MHz}) + 1 = 12.6 + 1 = 13$$

---

## B.14 Đáp án Chương 14: Giao tiếp SPI

### B.14.1 Tính toán tốc độ truyền ngoại vi SPI2 (APB1 = 42 MHz)
Cấu hình trường `BR[2:0] = 010b` (Bộ chia Prescaler $/8$):
$$f_{\text{SCK}} = \frac{f_{\text{PCLK1}}}{8} = \frac{42\text{ MHz}}{8} = 5.25\text{ MHz}$$
Thời gian lý thuyết để truyền một khối dữ liệu $1024\text{ bytes}$ ($8192\text{ bits}$):
$$t_{\text{transfer}} = \frac{8192\text{ bits}}{5.25 \times 10^6\text{ bits/s}} \approx 1.56\text{ ms}$$

---

## B.15 Đáp án Chương 15: Giao tiếp 1-Wire và Cảm biến DS18B20

### B.15.1 Chuyển đổi mã thô bù hai sang nhiệt độ thực tế
- Trường hợp A: `raw = 0x0191` (nhị phân `0000 0001 1001 0001b` - số dương):
$$T = \frac{0\text{x0191}}{16} = \frac{401}{16} = +25.0625^\circ\text{C}$$
- Trường hợp B: `raw = 0x0550` (nhị phân `0000 0101 0101 0000b` - số dương):
$$T = \frac{0\text{x0550}}{16} = \frac{1360}{16} = +85.0^\circ\text{C} \quad (\text{Mã mặc định sau Reset})$$
- Trường hợp C: `raw = 0xFFF8` (Số âm bù hai):
  - Lấy bù hai: $\sim\text{0xFFF8} + 1 = 0\text{x0007} + 1 = 8$.
$$T = -\frac{8}{16} = -0.5^\circ\text{C}$$
- Trường hợp D: `raw = 0xFC90` (Số âm bù hai):
  - Lấy bù hai: $\sim\text{0xFC90} + 1 = 0\text{x036F} + 1 = 0\text{x0370} = 880$.
$$T = -\frac{880}{16} = -55.0^\circ\text{C} \quad (\text{Giới hạn dưới của cảm biến})$$

---

## B.D Đáp án Phụ lục D: Tham chiếu Bộ Điều khiển DMA

### B.D.1 So sánh thời gian chuyển khối nhớ $1024\text{ bytes}$
- Sử dụng hàm `memcpy()` của CPU (Bare-metal không tối ưu): Mất khoảng 4 chu kỳ máy trên mỗi 4-byte word $\rightarrow \approx 1024$ chu kỳ máy ($\approx 6.09\ \mu\text{s}$ tại $168\text{ MHz}$). Trong thời gian này, lõi CPU bị khóa 100% không thể thực thi việc khác.
- Sử dụng DMA2 Stream 0 (Burst 4-beat, Memory-to-Memory, Word 32-bit): DMA thực thi qua AHB Bus Matrix độc lập, giúp CPU rảnh rỗi để xử lý các phép toán giải thuật hoặc ngắt ngoại vi khác.

---

> **HỆ THỐNG PHỤ LỤC GIÁO TRÌNH STM32F407**
> [← Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger](Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md) | [🏠 Mục lục Giáo trình](README.md) | [Phụ lục C: Sổ tay Gỡ rối Phần cứng →](Phu_Luc_C_So_Tay_Tra_Cuu_Loi_Va_Go_Roi_Phan_Cung_STM32F4.md)
