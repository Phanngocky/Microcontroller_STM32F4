> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> **Chương 00: Lời nói đầu & Khung đề cương** | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 1: Kiến trúc lõi ARM Cortex-M4 và Bus Matrix →](Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md)

---

# LỜI NÓI ĐẦU VÀ KHUNG ĐỀ CƯƠNG CHI TIẾT
## GIÁO TRÌNH: LẬP TRÌNH VI ĐIỀU KHIỂN VÀ GHÉP NỐI NGOẠI VI
### NỀN TẢNG ARM CORTEX-M4 — HỌ VI ĐIỀU KHIỂN STM32F407VET6

<div align="center">

**TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT – ĐẠI HỌC ĐÀ NẴNG**  
**KHOA ĐIỆN – ĐIỆN TỬ**  
*Bộ môn Kỹ thuật Điện tử & Kỹ thuật Máy tính*

---

### **TÀI LIỆU PHỤC VỤ GIẢNG DẠY VÀ THỰC HÀNH CHUYÊN NGÀNH**

# LẬP TRÌNH VI ĐIỀU KHIỂN VÀ GHÉP NỐI NGOẠI VI
## VI ĐIỀU KHIỂN 32-BIT ARM CORTEX-M4 (STM32F407VET6)

**Giảng viên biên soạn: PHAN NGỌC KỲ**

![Ảnh bìa giáo trình](assets/ch00/fig_001.jpg)

**LƯU HÀNH NỘI BỘ — UTE-2026**

</div>

---

> [!NOTE]
> **Tóm tắt nội dung chương:**
> Giới thiệu mục đích biên soạn, triết lý sư phạm kết hợp chặt chẽ giữa Lý thuyết kiến trúc (Bare-metal thanh ghi CMSIS) và Thực hành ứng dụng công nghiệp (HAL / STM32CubeMX); chuẩn đầu ra học phần theo định hướng CDIO; đặc tả kỹ thuật phần cứng toàn diện của **Kit học tập STM32F407VET6** (Bảng chân Onboard, Cây xung nhịp chuẩn HSE 8 MHz / SYSCLK 168 MHz, Phân vùng Flash 512KB); và khung đề cương chi tiết 16 chương lý thuyết kèm các bài thực hành Lab tiêu chuẩn.

---

## 1. LỜI NÓI ĐẦU

Trong kỷ nguyên của cuộc Cách mạng Công nghiệp lần thứ tư, các hệ thống nhúng (Embedded Systems), thiết bị biên thông minh (Edge Devices) và Internet vạn vật (IoT) đã trở thành trụ cột công nghệ then chốt trong mọi lĩnh vực đời sống, từ tự động hóa công nghiệp, điện tử y sinh, robot tự hành đến các hệ thống điện tử trên ô tô hiện đại. Đứng trước sự phát triển vượt bậc đó, kiến trúc vi điều khiển 8-bit và 16-bit truyền thống dần bộc lộ những giới hạn nghiêm ngặt về băng thông xử lý, dung lượng bộ nhớ cũng như độ chính xác tính toán thời gian thực. 

Sự ra đời của dòng lõi xử lý 32-bit **ARM® Cortex®-M**, đặc biệt là dòng vi kiến trúc hiệu năng cao **Cortex-M4** tích hợp phần cứng tính toán số thực (FPU - Floating Point Unit) và tập lệnh xử lý tín hiệu số (DSP - Digital Signal Processing), đã thiết lập một tiêu chuẩn công nghiệp mới. Trong số các nhà sản xuất bán dẫn thương mại hóa nền tảng này, tập đoàn **STMicroelectronics** với họ vi điều khiển **STM32F4**, tiêu biểu là dòng chip **STM32F407VET6**, đã chiếm lĩnh vị trí hàng đầu nhờ sự cân bằng xuất sắc giữa sức mạnh tính toán (xung nhịp 168 MHz, 210 DMIPS), tập ngoại vi phong phú và hệ sinh thái công cụ hỗ trợ hoàn thiện.

Tại Khoa Điện – Điện tử, Trường Đại học Sư phạm Kỹ thuật – Đại học Đà Nẵng, học phần **"Vi điều khiển và ghép nối ngoại vi"** đóng vai trò là môn học cơ sở ngành và chuyên ngành cốt lõi, trang bị cho sinh viên năng lực làm chủ phần cứng, tư duy lập trình tầng thấp và kỹ năng thiết kế ghép nối hệ thống nhúng thực tế. Giáo trình này được biên soạn nhằm đáp ứng mục tiêu:

1. **Chuẩn hóa kiến thức học thuật theo tài liệu gốc của hãng sản xuất:** Toàn bộ cấu trúc thanh ghi, cơ chế truy xuất bộ nhớ, chu trình xung nhịp và hoạt động của từng khối ngoại vi đều được tham chiếu đối chiếu trực tiếp với tài liệu kỹ thuật chuẩn **STMicroelectronics RM0090 Reference Manual** và **ARM Cortex-M4 Devices Generic User Guide (PM0214)**.
2. **Triết lý sư phạm song hành "Bare-Metal (Bản chất) song song HAL (Ứng dụng)":** Không đào tạo sinh viên trở thành những người "cấu hình công cụ tự động một cách máy móc", giáo trình dẫn dắt người học từ bản chất toán học và cấu trúc thanh ghi phần cứng (CMSIS Register level), giải thích rõ từng bit điều khiển; sau đó đối chiếu với cách đóng gói của thư viện trừu tượng hóa phần cứng (HAL) kết hợp STM32CubeMX. Cách tiếp cận này giúp sinh viên hiểu sâu sắc "tại sao phần cứng hoạt động như vậy", từ đó có năng lực xử lý sự cố (Debug), tối ưu hóa hiệu năng và chuyển đổi linh hoạt giữa các dòng chip khác nhau.
3. **Thống nhất tuyệt đối giữa Lý thuyết và Thực hành trên Kit phần cứng chuẩn:** Giáo trình và toàn bộ hệ thống bài thực hành (Lab) được quy chuẩn hóa trên phần cứng **Kit phát triển STM32F407VET6 (LQFP100)**. Các bài học ưu tiên tối đa việc khai thác tài nguyên có sẵn trên bo mạch (các đèn LED D1/D3, các nút nhấn K_UP/K0/K1, bộ dao động thạch anh ngoài 8 MHz), giúp sinh viên dễ dàng tiếp cận, kiểm chứng kết quả trực quan ngay tại lớp học cũng như tự học ở nhà trước khi mở rộng ghép nối với các linh kiện ngoại vi phức tạp.

Tác giả xin chân thành cảm ơn các đồng nghiệp tại Khoa Điện – Điện tử, Trường Đại học Sư phạm Kỹ thuật – Đại học Đà Nẵng đã đóng góp nhiều ý kiến chuyên môn quý báu trong quá trình xây dựng đề cương và thử nghiệm bài giảng. Rất mong nhận được sự góp ý của quý thầy cô và các thế hệ sinh viên để giáo trình ngày càng hoàn thiện hơn trong các lần tái bản tiếp theo.

---

## 2. MỤC TIÊU VÀ CHUẨN ĐẦU RA HỌC PHẦN (COURSE LEARNING OUTCOMES - CLO)

Theo chuẩn kiểm định chất lượng giáo dục đại học và khung định hướng tiếp cận CDIO, sau khi hoàn thành học phần này, người học đạt được các chuẩn đầu ra cụ thể sau:

| Mã Chuẩn Đầu Ra | Nội dung Chuẩn Đầu Ra (Sau khi hoàn tất môn học, người học có khả năng:) | Thang đo Bloom |
|:---:|---|:---:|
| **CLO 1** | **Hiểu và giải thích được bản chất vi kiến trúc lõi ARM Cortex-M4**: Trình bày được kiến trúc Harvard, pipeline 3 giai đoạn, cấu trúc Bus Matrix đa tầng, bản đồ bộ nhớ 4GB, cơ chế phân bổ vùng nhớ linker script, và cơ chế bảo vệ truy xuất bộ nhớ. | Mức 2, 3 (Hiểu, Áp dụng) |
| **CLO 2** | **Làm chủ hệ thống xung nhịp và kỹ thuật lập trình Bare-metal CMSIS**: Thiết lập và tính toán chính xác cây xung nhịp (Clock Tree) với bộ nhân tần PLL từ thạch anh ngoài HSE 8 MHz đạt đỉnh 168 MHz; thành thạo thao tác ép kiểu con trỏ cấu trúc, dịch bit, mặt nạ bit và từ khóa `volatile` để can thiệp trực tiếp thanh ghi vi điều khiển. | Mức 3, 4 (Áp dụng, Phân tích) |
| **CLO 3** | **Lập trình điều khiển và cấu hình ngoại vi cơ sở**: Làm chủ khối vào/ra GPIO (Push-Pull, Open-Drain, BSRR nguyên tử), bộ quản lý thời gian SysTick (delay chính xác, Soft Timer không chặn), bộ quản lý ngắt lồng NVIC và ngắt ngoại vi EXTI; phân tích được thứ tự ưu tiên ngắt và xử lý chống rung phím. | Mức 4 (Phân tích, Thiết kế) |
| **CLO 4** | **Làm chủ các khối ngoại vi định thời và xử lý tín hiệu**: Thiết kế các hệ thống tạo cơ sở thời gian định kỳ (Timer cơ bản TIM6/TIM7), đếm sự kiện ngoài (TIM2..5), điều chế độ rộng xung (PWM Mode 1/2 trên TIM3), và đo tham số thời gian/tần số tín hiệu xung (Input Capture với cảm biến siêu âm HC-SR04). | Mức 4, 5 (Phân tích, Đánh giá) |
| **CLO 5** | **Thiết kế ghép nối ngoại vi tương tự và truyền thông số**: Lập trình khối ADC 12-bit đa kênh, chuyển đổi DAC phát tín hiệu analog; thiết kế giao tiếp truyền thông nối tiếp USART1 tốc độ 115200 bps kết hợp ngắt và cơ chế hàng đợi vòng (Ring Buffer); quy hoạch và thao tác đọc/ghi vùng nhớ Flash nội vi (Sector 7) để lưu trữ cấu hình an toàn. | Mức 5 (Thiết kế, Tích hợp) |
| **CLO 6** | **Năng lực đo kiểm, gỡ lỗi và giải quyết bài toán kỹ thuật thực tế**: Vận hành thành thạo các thiết bị đo kiểm trong phòng thí nghiệm (Oscilloscope, Logic Analyzer), sử dụng công cụ Live Watch / Logic Analyzer trên IDE để định vị lỗi phần cứng/phần mềm; có thái độ tuân thủ quy tắc an toàn điện và bảo vệ thiết bị. | Mức 4, 5 (Kỹ năng thực nghiệm) |

---

## 3. ĐẶC TẢ PHẦN CỨNG CHUẨN — KIT HỌC TẬP STM32F407VET6

Để đảm bảo tính nhất quán cao nhất từ bài giảng lý thuyết đến từng bước thực hành Lab, giáo trình quy chuẩn toàn bộ ví dụ trên vi điều khiển **STM32F407VET6** đóng gói dạng chân **LQFP100**.

### 3.1 Thông số kỹ thuật cốt lõi của vi điều khiển
- **Lõi xử lý:** ARM® 32-bit Cortex®-M4 với FPU (Đơn vị số thực dấu phẩy động độ chính xác đơn) và tập lệnh DSP.
- **Tần số hoạt động cực đại:** 168 MHz (đạt hiệu năng 210 DMIPS / 1.25 DMIPS/MHz).
- **Bộ nhớ Flash nội vi:** 512 Kbytes tổ chức thành 8 sector (Sector 0–3: 16 KB, Sector 4: 64 KB, Sector 5–7: 128 KB).
- **Bộ nhớ SRAM nội vi:** Tổng cộng 192 Kbytes (bao gồm 112 KB SRAM1, 16 KB SRAM2 và 64 KB CCM Data RAM kết nối trực tiếp với CPU qua D-bus).
- **Điện áp hoạt động:** $1.8\text{ V} - 3.6\text{ V}$ (Bo mạch học tập tích hợp IC hạ áp nguồn $5\text{V} \rightarrow 3.3\text{V}$).
- **Khả năng chịu áp 5V (5V-Tolerant):** Hầu hết các chân I/O số đều đạt chuẩn FT (Five-volt tolerant), an toàn khi giao tiếp trực tiếp với logic 5V khi cấu hình ở chế độ Digital.

---

### 3.2 Bảng phân bổ chân linh kiện có sẵn trên bo mạch (Onboard Peripherals)

Tất cả các bài ví dụ cơ bản và bài Lab ban đầu **bắt buộc phải sử dụng tối đa các chân có sẵn trên bo mạch** dưới đây:

| Linh kiện Onboard | Chân MCU | Sơ đồ nguyên lý & Mức tích cực | Chức năng quy chuẩn trong Giáo trình & Lab |
|---|:---:|---|---|
| **LED1 (D1)** | **`PA6`** | Nối Anode lên 3.3V qua trở $1\text{ k}\Omega$, Cathode vào PA6.<br>**Mức tích cực: LOW (Mức 0: Sáng, Mức 1: Tắt)** | Đèn báo trạng thái GPIO, chớp tắt nhịp hệ thống, kênh phát xung PWM 1 (`TIM3_CH1`), ngõ vào Input Capture (`TIM3_CH1`). |
| **LED2 (D2)** | **`PA7`** | Nối Anode lên 3.3V qua trở $1\text{ k}\Omega$, Cathode vào PA7.<br>**Mức tích cực: LOW (Mức 0: Sáng, Mức 1: Tắt)** | Đèn báo sự kiện phụ, chỉ thị cờ ngắt, kênh phát xung PWM 2 (`TIM3_CH2`). |
| **Nút nhấn K_UP** | **`PA0`** | Chân nút bấm nối 3.3V, có trở kéo xuống $10\text{ k}\Omega$ về GND.<br>**Mức tích cực: HIGH (Nhấn: 1, Nhả: 0)** | Đọc nút bấm cơ bản, chân đánh thức (Wakeup pin), kích hoạt ngắt ngoài `EXTI0`. |
| **Nút nhấn K0** | **`PE4`** | Chân nút bấm nối GND, có trở kéo lên nội/ngoại $10\text{ k}\Omega$ lên 3.3V.<br>**Mức tích cực: LOW (Nhấn: 0, Nhả: 1)** | Phím bấm chức năng 1, kích hoạt ngắt ngoài `EXTI4`. |
| **Nút nhấn K1** | **`PE3`** | Chân nút bấm nối GND, có trở kéo lên nội/ngoại $10\text{ k}\Omega$ lên 3.3V.<br>**Mức tích cực: LOW (Nhấn: 0, Nhả: 1)** | Phím bấm chức năng 2, kích hoạt ngắt ngoài `EXTI3`. |
| **Nút nhấn RESET**| **`NRST`**| Nối vào chân NRST của MCU, kéo xuống đất khi nhấn. | Thiết lập lại toàn bộ phần cứng vi điều khiển về trạng thái khởi tạo. |
| **Thạch anh ngoài HSE**| `PH0/PH1` (`OSC_IN/OUT`) | Thạch anh kim loại có tần số cố định **8.000 MHz**. | Nguồn cấp xung gốc cho bộ Main PLL nhân tần lên 168 MHz. |
| **Thạch anh ngoài LSE**| `PC14/PC15` (`OSC32_IN/OUT`) | Thạch anh dao động tần số **32.768 kHz**. | Cấp xung nhịp cho khối đồng hồ thời gian thực RTC. |
| **Giao tiếp Debug SWD**| `PA13` (SWDIO)<br>`PA14` (SWCLK) | Kết nối ra hàng rào Header nạp ST-Link (GND, 3V3, SWDIO, SWCLK). | Nạp chương trình tốc độ cao và gỡ lỗi thời gian thực (Run, Step, Breakpoint, Live Watch). |
| **Cổng truyền thông UART1**| `PA9` (TX)<br>`PA10` (RX) | Nối ra chân cắm Header UART (kết nối Module USB-TTL). | Xuất dữ liệu `printf` lên máy tính, truyền nhận chuỗi lệnh cấu hình. |
| **Khối Tương tự ADC/DAC**| `PA1` (ADC1_IN1)<br>`PA4` (DAC_OUT1) | Chân vào/ra Analog chuyên dụng. | Lấy mẫu tín hiệu biến trở/cảm biến và phát dạng sóng điện áp tương tự. |

```
                       SƠ ĐỒ BỐ TRÍ LINH KIỆN TRÊN KIT STM32F407VET6
     ┌───────────────────────────────────────────────────────────────────┐
     │ [RESET]                           [K_UP: PA0] (Active HIGH)      │
     │                                   [K0:   PE4] (Active LOW)       │
     │                                   [K1:   PE3] (Active LOW)       │
     │                                                                   │
     │   ┌──────────────┐         ┌────────────────────────┐             │
     │   │ Thạch anh    │         │                        │             │
     │   │ HSE: 8.0 MHz │         │     STM32F407VET6      │             │
     │   └──────────────┘         │       (LQFP100)        │             │
     │                            │                        │             │
     │                            └────────────────────────┘             │
     │                                                                   │
     │   [LED1: PA6] (Active LOW)                                        │
     │   [LED2: PA7] (Active LOW)                                        │
     │                                                                   │
     │  [Cổng nạp SWD]             [Cổng USART1: PA9/PA10]   [Nguồn 5V/3V3]│
     └───────────────────────────────────────────────────────────────────┘
```

---

### 3.3 Quy chuẩn Cây xung nhịp hệ thống (Clock Configuration Tree)

Toàn bộ các ví dụ và bài thực hành trong toàn bộ giáo trình được thiết lập **thống nhất theo một cấu hình Clock duy nhất** dựa trên thạch anh ngoài HSE 8 MHz:

```
[HSE = 8 MHz] ──> [/M = 4] ──> [VCO In = 2 MHz] ──> [*N = 168] ──> [VCO Out = 336 MHz]
                                                                        │
                   ┌────────────────────────────────────────────────────┴─── [/P = 2]
                   ▼
         [SYSCLK = 168 MHz] (Bật Enable CSS - Clock Security System)
                   │
                   ├──> AHB Prescaler /1 ──> HCLK = 168 MHz (CPU Core, Memory, DMA, GPIO)
                   │                            └──> SysTick Timer (/1) = 168 MHz
                   │
                   ├──> APB1 Prescaler /4 ──> PCLK1 = 42 MHz (Ngoại vi APB1: I2C, DAC, UART2/3)
                   │                            └──> APB1 Timers (*2)  = 84 MHz (TIM2..7, TIM12..14)
                   │
                   └──> APB2 Prescaler /2 ──> PCLK2 = 84 MHz (Ngoại vi APB2: ADC, SPI1, USART1/6)
                                                └──> APB2 Timers (*2)  = 168 MHz (TIM1, TIM8..11)
```

#### Bảng thông số tính toán thời gian chuẩn hóa áp dụng toàn giáo trình:

| Thông số / Ngoại vi | Tần số Bus | Công thức tính toán | Giá trị nạp thanh ghi chuẩn |
|---|:---:|---|---|
| **Lõi CPU (SYSCLK / HCLK)** | **168 MHz** | $T_ {\text{cycle}} = \frac{1}{168\text{ MHz}} \approx 5.952\text{ ns}$ | 1 chu kỳ lệnh xấp xỉ 5.95 ns |
| **SysTick tạo trễ $1\text{ ms}$** | **168 MHz** | $\text{LOAD} = \frac{168\text{ MHz}}{1000\text{ Hz}} - 1$ | `SysTick->LOAD = 167999UL` |
| **SysTick tạo trễ $1\ \mu\text{s}$** | **168 MHz** | $\text{LOAD} = \frac{168\text{ MHz}}{1{,}000{,}000\text{ Hz}} - 1$ | `SysTick->LOAD = 167UL` |
| **Timer APB1 (TIM2..7) chu kỳ 1s** | **84 MHz** | $f_ {\text{CNT}} = \frac{84\text{ MHz}}{8399 + 1} = 10\text{ kHz}$<br>$T = \frac{9999 + 1}{10\text{ kHz}} = 1.0\text{ s}$ | `TIMx->PSC = 8399UL`<br>`TIMx->ARR = 9999UL` |
| **Timer APB1 phát PWM 1 kHz** | **84 MHz** | $f_ {\text{CNT}} = \frac{84\text{ MHz}}{83 + 1} = 1\text{ MHz}$<br>$f_ {\text{PWM}} = \frac{1\text{ MHz}}{999 + 1} = 1\text{ kHz}$ | `TIM3->PSC = 83UL`<br>`TIM3->ARR = 999UL`<br>`Duty 50%: CCR1 = 500UL` |
| **Timer APB2 phát PWM Servo 50Hz** | **168 MHz** | $f_ {\text{CNT}} = \frac{168\text{ MHz}}{167 + 1} = 1\text{ MHz}$ ($1\ \mu\text{s}$)<br>$T = \frac{19999 + 1}{1\text{ MHz}} = 20\text{ ms}$ ($50\text{ Hz}$) | `TIM1->PSC = 167UL`<br>`TIM1->ARR = 19999UL`<br>`Góc 0° (1ms): CCR = 1000UL` |
| **USART1 Baudrate 115200 bps** | **84 MHz** | $\text{USARTDIV} = \frac{84\times 10^6}{16 \times 115200} \approx 45.5729$<br>$\text{Mantissa} = 45\ (\text{0x2D})$, $\text{Fraction} = 0.5729 \times 16 \approx 9$ | `USART1->BRR = 0x02D9UL` |

---

### 3.4 Quy hoạch bộ nhớ Flash nội vi (512 Kbytes)

Chip STM32F407VET6 được tích hợp bộ nhớ Flash dung lượng **512 Kbytes**, phân bố thành 8 sector vật lý:

```
               BẢN ĐỒ PHÂN BỐ SECTOR FLASH TRÊN STM32F407VET6 (512 KB)
┌───────────┬───────────────┬───────────────────────────┬──────────────────────────────┐
│  Sector   │ Dung lượng    │ Địa chỉ bắt đầu - kết thúc │ Mục đích quy hoạch sử dụng   │
├───────────┼───────────────┼───────────────────────────┼──────────────────────────────┤
│ Sector 0  │    16 KB      │ 0x0800 0000 - 0x0800 3FFF │ Vector Table & Mã khởi động  │
│ Sector 1  │    16 KB      │ 0x0800 4000 - 0x0800 7FFF │ Mã chương trình (Code .text) │
│ Sector 2  │    16 KB      │ 0x0800 8000 - 0x0800 BFFF │ Mã chương trình (Code .text) │
│ Sector 3  │    16 KB      │ 0x0800 C000 - 0x0800 FFFF │ Mã chương trình (Code .text) │
│ Sector 4  │    64 KB      │ 0x0801 0000 - 0x0801 FFFF │ Hằng số bộ nhớ (.rodata)     │
│ Sector 5  │   128 KB      │ 0x0802 0000 - 0x0803 FFFF │ Mã chương trình mở rộng      │
│ Sector 6  │   128 KB      │ 0x0804 0000 - 0x0805 FFFF │ Mã chương trình mở rộng      │
├───────────┼───────────────┼───────────────────────────┼──────────────────────────────┤
│ Sector 7  │   128 KB      │ 0x0806 0000 - 0x0807 FFFF │ VÙNG DỮ LIỆU NGƯỜI DÙNG     │
│           │               │                           │ (Lưu cấu hình thiết bị)      │
└───────────┴───────────────┴───────────────────────────┴──────────────────────────────┘
```

> [!IMPORTANT] **Quy tắc an toàn khi thao tác Flash nội vi:**
> Để tránh làm hỏng chương trình đang chạy hoặc gây lỗi ngoại lệ `HardFault`, giáo trình và bài Lab 12A **quy định chỉ ghi và xóa dữ liệu tại Sector 7 (`0x08060000`)**. Tuyệt đối không xóa hay ghi vào các Sector từ 0 đến 4!

---

## 4. KHUNG ĐỀ CƯƠNG CHI TIẾT VÀ MỤC LỤC GIÁO TRÌNH

Bộ giáo trình được thiết kế theo cấu trúc mô-đun hóa gồm **17 chương lý thuyết** (từ Chương 00 đến Chương 16) và các bài thực hành Lab tương ứng chặt chẽ từ cơ bản đến nâng cao:

### 4.1 Danh mục các Chương Lý thuyết (Thư mục `01_Giao_Trinh_Ly_Thuyet/`)

| Thứ tự | Tên Chương | Nội dung tóm tắt & Khối kiến thức cốt lõi | Liên kết tệp tin |
|:---:|---|---|:---:|
| **Chương 00** | **Lời nói đầu và Khung đề cương chi tiết** | Mục tiêu, chuẩn đầu ra CDIO, đặc tả phần cứng Kit VET6, Cây xung nhịp 168 MHz, quy hoạch Flash. | [Chương 00](00_Phan_Mo_Dau.md) |
| **Chương 01** | **Kiến trúc lõi ARM Cortex-M4 và Bus Matrix** | Bản chất vi kiến trúc lõi Cortex-M4, Harvard vs Von-Neumann, Pipeline 3 giai đoạn, Thumb-2, FPU, DSP; Hệ thống Multi-layer AHB Bus Matrix, Memory Map 4GB, CCM RAM; Mô hình phân tầng phần mềm CMSIS, HAL, LL, Bare-metal. | [Chương 01](Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md) |
| **Chương 02** | **Quản lý xung nhịp hệ thống (Clock Tree) và Khởi động** | Triết lý Clock Gating; Đặc tính các nguồn xung HSI, HSE, LSI, LSE; Nguyên lý nhân tần Main PLL; Hệ thống phân phối xung HCLK, PCLK1, PCLK2; Cơ chế nhân đôi xung Timer; Tiến trình khởi động phần cứng MCU (BOOT0/BOOT1, MSP, Vector Reset). | [Chương 02](Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md) |
| **Chương 03** | **Cơ sở ngôn ngữ C trong lập trình Bare-Metal** | Kiểu dữ liệu nhúng `<stdint.h>`; Bản chất từ khóa `volatile`; Con trỏ cấu trúc (Struct pointer) chuẩn CMSIS; Kỹ thuật mặt nạ bit (Bit-masking) và thao tác SET/CLEAR/TOGGLE bit; Ánh xạ địa chỉ phần cứng (Base Address + Offset). | [Chương 03](Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md) |
| **Chương 04** | **Cổng vào ra đa năng (GPIO) và Ghép nối cơ bản** | Tầng đệm Push-Pull và Open-Drain; Trạng thái Floating, Pull-up/Pull-down, chống rung phím (Debouncing); 10 thanh ghi CMSIS GPIO; Tính nguyên tử của thanh ghi BSRR; Ghép nối mở rộng: Quét ma trận phím 4x4, đa LED 7 thanh (Time-Multiplexing), màn hình LCD 16x2 chế độ 4-bit. | [Chương 04](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md) |
| **Chương 05** | **Bộ định thời System Tick Timer (SysTick)** | Kiến trúc bộ đếm lùi 24-bit; 4 thanh ghi SysTick; Chế độ Polling và Exception #15; SysTick làm time-base cho thư viện HAL (`HAL_Delay`, `HAL_GetTick`); Xây dựng Soft Timer và bộ lập lịch tác vụ đa nhiệm bất đồng bộ (Non-blocking Cooperative Scheduler). | [Chương 05](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md) |
| **Chương 06** | **Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI** | Bản chất ngắt lồng (Nested Vectored Interrupt Controller); Phân cấp ưu tiên Preemption Priority và Sub-priority; Ghép kênh SYSCFG ánh xạ chân I/O vào EXTI Line 0–15; Bắt sườn xung kích hoạt và trách nhiệm xóa cờ ngắt trong `EXTI->PR`; Lập trình nút bấm ngắt ngoài trên PA0, PE3, PE4. | [Chương 06](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md) |
| **Chương 07** | **Bộ định thời Timers cơ bản và đa năng** | Cấu trúc khối tạo cơ sở thời gian (Time-Base Generator); Bộ chia tần Prescaler (PSC) và Thanh ghi nạp lại (ARR); So sánh Timer cơ bản (TIM6/TIM7) và Timer đa năng (TIM2–TIM5); Cơ chế đệm bóng (Shadow register / Preload bit `ARPE`); Tạo ngắt định kỳ chu kỳ chuẩn và đếm sự kiện ngoài (External Clock Mode 1). | [Chương 07](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md) |
| **Chương 08** | **Điều chế độ rộng xung PWM và Ứng dụng** | Nguyên lý so sánh đầu ra (Output Compare); Thanh ghi CCRx và mạch tạo xung PWM Mode 1 / Mode 2; Ứng dụng điều khiển công suất độ sáng LED PA6/PA7, điều khiển tốc độ động cơ DC qua mạch cầu H và điều khiển góc quay động cơ RC Servo SG90 ($50\text{ Hz}$). | [Chương 08](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md) |
| **Chương 09** | **Khối Input Capture và Output Compare** | Cơ chế bắt tín hiệu ngõ vào (Input Capture); Đo độ rộng xung và tần số tín hiệu; Đo khoảng cách cảm biến siêu âm HC-SR04 (phát Trigger $10\ \mu\text{s}$, bắt cạnh lên/cạnh xuống xung Echo trên chân PA6 `TIM3_CH1`); Thuật toán lọc số chống nhiễu ngõ vào phần cứng `IC1F`. | [Chương 09](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md) |
| **Chương 10** | **Bộ điều khiển DMA** | Kiến trúc hai bộ DMA1 và DMA2, 8 Stream, 8 Channel; Vùng nhớ truy cập được và cạm bẫy CCM RAM; Chế độ Direct và FIFO; Hai chế độ Normal và Circular; Kỹ thuật Ping-Pong Buffer với HTIF/TCIF; Lập trình CMSIS và HAL; Ứng dụng chép M2M so với memcpy() và Timer kích hoạt DMA nhấp nháy LED D1/D3 luân phiên khi CPU nghỉ. | [Chương 10](Chuong_10_Bo_Dieu_Khien_DMA.md) |
| **Chương 11** | **Bộ chuyển đổi tương tự - số ADC và DAC** | Nguyên lý biến đổi tương tự - số SAR ADC 12-bit; Thời gian lấy mẫu (Sampling Time) và trở kháng nguồn; Chế độ chuyển đổi đơn kênh, quét đa kênh, tuần hoàn; Bộ chuyển đổi số - tương tự DAC 12-bit tạo dạng sóng analog tại chân PA4; Kỹ thuật dịch chuyển dữ liệu DMA giảm tải CPU. | [Chương 11](Chuong_11_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md) |
| **Chương 12** | **Truyền thông nối tiếp UART và USART** | Cấu trúc khung truyền bất đồng bộ UART (Start, Data, Parity, Stop); Công thức tính Baudrate trên thanh ghi `BRR`; Cơ chế truyền/nhận dữ liệu bằng Polling, Ngắt `RXNE` và cờ phát hiện rảnh đường truyền `IDLE`; Kỹ thuật hàng đợi vòng (Circular Ring Buffer) xử lý nhận chuỗi ký tự tin cậy. | [Chương 12](Chuong_12_Truyen_Thong_Noi_Tiep_UART_Va_USART.md) |
| **Chương 13** | **Đọc Ghi bộ nhớ FLASH nội vi STM32F4** | Đặc tính vật lý bộ nhớ bán dẫn NOR Flash (cơ chế $1 \rightarrow 0$); Trình tự mở khóa phần cứng (Flash Unlock Key); Quy trình xóa sector (Sector Erase) và ghi dữ liệu (Flash Programming); Thiết kế phân vùng lưu trữ cấu hình thiết bị công nghiệp an toàn tại Sector 7. | [Chương 13](Chuong_13_Doc_Ghi_Bo_Nho_FLASH_Noi_Vi_STM32F4.md) |
| **Chương 14** | **Giao tiếp I2C** | Nguyên lý bus 2 dây (SDA, SCL), mạch cực máng hở Open-Drain và điện trở kéo lên; Điều kiện START/STOP, ACK/NACK, Repeated START; Tính toán CCR, TRISE cho Standard (100 kHz) và Fast Mode (400 kHz); Lập trình Bare-metal và HAL; Ứng dụng RTC DS3231 và thuật toán giải phóng bus 9-clock recovery. | [Chương 14](Chuong_14_Giao_Tiep_I2C.md) |
| **Chương 15** | **Giao tiếp SPI** | Nguyên lý truyền song công đầy đủ (Full-Duplex) 4 dây qua thanh ghi dịch; 4 chế độ SPI Mode 0-3 theo CPOL/CPHA; Cấu hình ngoại vi SPI1/2/3 và tính toán tốc độ truyền BR; Tránh xung đột chân LED PA6/PA7 và chuyển sang SPI2 PB12-PB15; Lập trình Bare-metal và HAL; Ứng dụng đọc Flash JEDEC ID W25Qxx và điều khiển LED qua MAX7219. | [Chương 15](Chuong_15_Giao_Tiep_SPI.md) |
| **Chương 16** | **Giao tiếp 1-Wire và Cảm biến DS18B20** | Nguyên lý bus 1 dây cực máng hở Open-Drain và điện trở kéo lên; Nguồn ngoài vs Nguồn ký sinh; Mã ROM 64-bit và thuật toán CRC8 Dallas/Maxim; 4 khe thời gian (Reset/Presence, Write 1, Write 0, Read bit); Thuật toán tìm kiếm Search ROM; Cảm biến nhiệt độ DS18B20 (Scratchpad 9 byte, công thức quy đổi $T = \text{raw} / 16$); Hiện thực trên STM32F407 bằng GPIO Open-Drain PB0 kết hợp TIM6 delay us; Khóa ngắt vi sai và Bảng 10 lỗi thường gặp. | [Chương 16](Chuong_16_Giao_Tiep_1_Wire.md) |

---

### 4.2 Danh mục các Bài Thực hành Lab Tương ứng (Thư mục `03_Thuc_Hanh_Lab/`)

Mỗi bài Lab được thiết kế với đầy đủ: Mục tiêu, Thiết bị & Kết nối phần cứng Kit VET6, Cơ sở thanh ghi RM0090, Phần thực hành Bare-metal, Phần thực hành HAL/CubeMX, Đo kiểm thực nghiệm và Thang điểm Rubric:

| Mã Bài Lab | Tên Bài Thực hành | Mục tiêu kỹ thuật & Ngoại vi kiểm chứng | Liên kết tệp tin |
|:---:|---|---|:---:|
| **Lab 00** | **Cài đặt môi trường phát triển và Làm quen Kit F4VE** | Cài đặt Keil MDK, STM32CubeIDE, cấu hình driver ST-Link V2, nạp thử chương trình đầu tiên và kiểm tra các chân Onboard. | [Lab 00](../Thuc_Hanh/Lab_00_Cai_Dat_Moi_Truong_Va_Lam_Quen_Kit_F4VE.md) |
| **Lab 04A** | **Điều khiển nhấp nháy LED Bare-metal và HAL** | So sánh trực quan giữa Bare-metal thanh ghi và hàm thư viện HAL (`HAL_GPIO_TogglePin`) qua cấu hình STM32CubeMX. | [Lab 04A](../Thuc_Hanh/Lab_04A_Dieu_Khien_Nhap_Nhay_LED_PA6_Bare_Metal_Va_HAL.md) |
| **Lab 04B** | **Đọc nút nhấn PA0 và điều khiển LED PA6** | Đọc trạng thái nút nhấn WK_UP (PA0), xử lý chống rung phần mềm, điều khiển chuyển đổi trạng thái LED. | [Lab 04B](../Thuc_Hanh/Lab_04B_Doc_Nut_Nhan_PA0_Va_Dieu_Khien_LED_PA6.md) |
| **Lab 05A** | **Delay chính xác dùng SysTick Bare-metal và HAL** | Xây dựng hàm delay chính xác miligiây và microgiây dùng bộ đếm lùi SysTick không chặn, kiểm chứng bằng máy hiện sóng. | [Lab 05A](../Thuc_Hanh/Lab_05A_Delay_Chinh_Xac_Dung_SysTick_Bare_Metal_Va_HAL.md) |
| **Lab 05B** | **Non-blocking Soft Timer và Đa nhiệm** | Lập trình bộ quản lý tác vụ Soft Timer, vận hành đồng thời 3 tác vụ nhấp nháy đèn LED và quét nút bấm độc lập không dùng trễ chặn. | [Lab 05B](../Thuc_Hanh/Lab_05B_Non_Blocking_Soft_Timer_Va_Da_Nhiem.md) |
| **Lab 06A** | **Ngắt ngoài EXTI và NVIC Bare-metal và HAL** | Cấu hình ngắt ngoài trên chân PA0 (WK_UP) và PE4 (K0), thiết lập mức ưu tiên lồng ngắt, đo thời gian đáp ứng ngắt (Latency). | [Lab 06A](../Thuc_Hanh/Lab_06A_Ngat_Ngoai_EXTI_Va_NVIC_Bare_Metal_Va_HAL.md) |
| **Lab 07A** | **Định thời Timer tạo ngắt chu kỳ 1s** | Cấu hình bộ định thời TIM6 (APB1 - 84 MHz) tạo sự kiện ngắt tràn chu kỳ đúng 1.0 giây điều khiển nhấp nháy LED Onboard. | [Lab 07A](../Thuc_Hanh/Lab_07A_Dinh_Thoi_Timer_Tao_Ngat_Chu_Ky_1s_Bare_Metal_Va_HAL.md) |
| **Lab 07B** | **Đếm sự kiện ngoài Counter Event dùng Timer** | Cấu hình TIM2 chế độ External Clock Mode 1 đếm xung nút bấm hoặc cảm biến, hiển thị mã nhị phân trên LED. | [Lab 07B](../Thuc_Hanh/Lab_07B_Dem_Su_Kien_Ngoai_Counter_Event_Dung_Timer.md) |
| **Lab 08A** | **Phát xung PWM điều khiển LED và Servo SG90** | Tạo xung PWM trên PA6 (`TIM3_CH1`) thay đổi độ sáng LED và tạo xung $50\text{ Hz}$ trên chân mở rộng điều khiển Servo SG90 quay góc $0^\circ - 180^\circ$. | [Lab 08A](../Thuc_Hanh/Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md) |
| **Lab 09A** | **Input Capture đo tần số và cảm biến HC-SR04** | Dùng TIM3 Kênh 1 (PA6) chế độ Input Capture bắt cạnh xung Echo cảm biến siêu âm HC-SR04, tính toán khoảng cách vật cản (cm). | [Lab 09A](../Thuc_Hanh/Lab_09A_Input_Capture_Do_Tan_So_Va_Do_Rong_Xung_HC_SR04.md) |
| **Lab 10A** | **DMA chép bộ nhớ và Timer kích hoạt DMA** | Sao chép mảng dữ liệu Memory-to-Memory đo chu kỳ xung nhịp DWT, cấu hình Timer TIM1 kích hoạt DMA2 điều khiển nhấp nháy luân phiên LED D1 (PA6) và LED D3 (PA7) ở chế độ ngủ `__WFI()`. | [Lab 10A](../Thuc_Hanh/Lab_10A_DMA_Chep_Bo_Nho_Va_Timer_Kich_Hoat_DMA.md) |
| **Lab 11A** | **Chuyển đổi ADC đa kênh dùng DMA và DAC** | Lấy mẫu tín hiệu biến trở analog qua ADC1_IN1 (PA1), đóng gói mảng SRAM bằng DMA; phát tín hiệu dạng sóng analog bằng DAC_OUT1 (PA4). | [Lab 11A](../Thuc_Hanh/Lab_11A_Chuyen_Doi_ADC_Da_Kenh_Dung_DMA_Va_Phat_Song_DAC.md) |
| **Lab 12A** | **Giao tiếp UART và Bộ đệm vòng Ring Buffer** | Cấu hình USART1 (PA9/PA10, 115200 bps), truyền nhận dữ liệu chuỗi lệnh với máy tính, tích hợp bộ đệm vòng chống mất mát dữ liệu. | [Lab 12A](../Thuc_Hanh/Lab_12A_Giao_Tiep_UART_Truyen_Nhan_Du_Lieu_Va_Ring_Buffer.md) |
| **Lab 13A** | **Lưu trữ tham số cấu hình vào Flash nội vi** | Xây dựng trình điều khiển mở khóa, xóa và ghi cấu hình thiết bị (Baudrate, chu kỳ, ngưỡng cảm biến) vào Sector 7 an toàn. | [Lab 13A](../Thuc_Hanh/Lab_13A_Luu_Tru_Cau_Hinh_Thiet_Bi_Vao_Flash_Noi_Vi_STM32F4.md) |
| **Lab 14A** | **Giao tiếp I2C đọc RTC DS3231 và Cứu bus** | Cấu hình ngoại vi I2C1 (PB8/PB9), đọc ghi thanh ghi thời gian thực RTC DS3231, quét bus tìm thiết bị và thuật toán 9-clock giải phóng bus kẹt. | [Lab 14A](../Thuc_Hanh/Lab_14A_Giao_Tiep_I2C_Doc_RTC_DS3231_Va_Khoi_Phuc_Bus.md) |
| **Lab 15A** | **Giao tiếp SPI đọc Flash W25Qxx & MAX7219** | Cấu hình ngoại vi SPI2 (PB12–PB15 tránh xung đột LED PA6/7), đọc JEDEC ID chip nhớ Flash W25Q16 và điều khiển ma trận LED qua IC MAX7219. | [Lab 15A](../Thuc_Hanh/Lab_15A_Giao_Tiep_SPI_Doc_Flash_W25Qxx_Va_Quet_LED_MAX7219.md) |
| **Lab 16A** | **Giao tiếp 1-Wire đọc nhiệt độ DS18B20** | Thiết kế bus 1 dây trên chân PB0 kết hợp TIM6 delay 1us, đo nhiệt độ cảm biến số DS18B20 và kiểm tra tính toàn vẹn dữ liệu bằng mã CRC8. | [Lab 16A](../Thuc_Hanh/Lab_16A_Giao_Tiep_1_Wire_Doc_Cam_Bien_Nhiet_Do_DS18B20.md) |

---

## 5. HƯỚNG DẪN PHƯƠNG PHÁP GIẢNG DẠY VÀ HỌC TẬP

### 5.1 Dành cho Giảng viên
- **Phân bổ thời lượng gợi ý:** Học phần tiêu chuẩn 3 tín chỉ (30 tiết lý thuyết + 30 tiết thực hành phòng thí nghiệm):
  - *Giai đoạn 1 (Tuần 1–4):* Kiến trúc lõi, Bus Matrix, Memory Map, Clock Tree, Lập trình C Bare-metal và Ngoại vi GPIO (Chương 01 đến Chương 04; Lab 00, 04A, 04B).
  - *Giai đoạn 2 (Tuần 5–8):* Quản lý thời gian SysTick, Ngắt NVIC/EXTI, Bộ định thời Timers và Điều chế PWM (Chương 05 đến Chương 08; Lab 05A, 05B, 06A, 07A, 07B, 08A).
  - *Giai đoạn 3 (Tuần 9–12):* Bắt xung Input Capture, Bộ điều khiển DMA, Xử lý tín hiệu tương tự ADC/DAC, Truyền thông UART và Flash nội vi (Chương 09 đến Chương 13; Lab 09A, 10A, 11A, 12A, 13A).
  - *Giai đoạn 4 (Tuần 13–15):* Giao tiếp I2C, SPI, 1-Wire và Đồ án / Bài tập lớn ghép nối ngoại vi tổng hợp (Chương 14 đến Chương 16; Lab 14A, 15A, 16A).
- **Phương pháp truyền đạt:** Luôn giải thích song song 3 lớp thông tin khi giảng dạy một ngoại vi:
  1. *Lớp 1 (Phần cứng):* Sơ đồ khối bên trong chip (tra cứu RM0090) $\rightarrow$ luồng dữ liệu và thanh ghi kiểm soát.
  2. *Lớp 2 (Mã nguồn Bare-metal):* Thao tác trực tiếp các bit trong thanh ghi CMSIS để sinh viên thấy rõ nguyên lý hoạt động.
  3. *Lớp 3 (Thư viện chuẩn HAL / STM32CubeMX):* Hướng dẫn sinh viên cấu hình đồ họa, phân tích mã nguồn HAL sinh ra, chỉ rõ hàm HAL tác động vào thanh ghi nào đã học ở Lớp 2.

### 5.2 Dành cho Sinh viên
1. **Chuẩn bị trước bài học:** Đọc kỹ mục *Mục tiêu học tập* và *Cơ sở thanh ghi* trong từng chương lý thuyết trước khi đến lớp; đối chiếu các địa chỉ thanh ghi với tài liệu RM0090.
2. **Kỷ luật thực hành:**
   - Tuyệt đối tuân thủ sơ đồ chân của **Kit STM32F407VET6** đã quy chuẩn trong giáo trình.
   - Khi nối linh kiện mở rộng bên ngoài (màn hình, cảm biến), phải **ngắt nguồn điện của kit trước khi cắm dây**. Kiểm tra kỹ chân cấp nguồn $3.3\text{V}$, $5\text{V}$ và $\text{GND}$ trước khi cấp điện trở lại để tránh gây chập cháy chip vi điều khiển.
   - Tập thói quen sử dụng công cụ gỡ lỗi (Debug, Live Watch) và đo kiểm thực tế (Oscilloscope / Logic Analyzer) để đo dạng sóng thay vì chỉ phán đoán cảm tính.

---

## 6. DANH MỤC THUẬT NGỮ VÀ TỪ VIẾT TẮT

| Thuật ngữ | Tiếng Anh đầy đủ | Ý nghĩa kỹ thuật |
|---|---|---|
| **AHB** | Advanced High-performance Bus | Trục bus hệ thống tốc độ cao kết nối CPU, Flash, SRAM và DMA (HCLK). |
| **APB** | Advanced Peripheral Bus | Trục bus ngoại vi tốc độ thấp (APB1 - 42 MHz) và tốc độ cao (APB2 - 84 MHz). |
| **Bare-metal**| Bare-metal Programming | Phương pháp lập trình trực tiếp trên thanh ghi phần cứng không qua thư viện trừu tượng. |
| **BSRR** | Bit Set/Reset Register | Thanh ghi thiết lập/xóa bit ngõ ra GPIO nguyên tử (Atomic access trong 1 chu kỳ máy). |
| **CMSIS** | Cortex Microcontroller Software Interface Standard | Chuẩn giao tiếp phần mềm cho vi điều khiển Cortex do ARM ban hành. |
| **CSS** | Clock Security System | Hệ thống giám sát an toàn xung nhịp, tự động chuyển về HSI khi HSE bị lỗi. |
| **DMA** | Direct Memory Access | Bộ truy xuất bộ nhớ trực tiếp, truyền dữ liệu ngoại vi - bộ nhớ không qua CPU. |
| **EXTI** | Extended Interrupt and Event Controller | Bộ điều khiển ngắt và sự kiện ngoại vi mở rộng. |
| **FPU** | Floating Point Unit | Đơn vị tính toán số thực dấu phẩy động phần cứng trên lõi Cortex-M4. |
| **HAL** | Hardware Abstraction Layer | Lớp thư viện trừu tượng hóa phần cứng do STMicroelectronics cung cấp. |
| **HSE / HSI**| High-Speed External / Internal | Nguồn xung nhịp tốc độ cao thạch anh ngoài (8 MHz) / mạch dao động RC nội (16 MHz). |
| **NVIC** | Nested Vectored Interrupt Controller | Bộ điều khiển ngắt lồng nhau tích hợp sâu bên trong lõi ARM Cortex-M. |
| **PLL** | Phase-Locked Loop | Mạch khóa pha phần cứng nhân tần số xung nhịp lên tần số cao (168 MHz). |
| **PWM** | Pulse Width Modulation | Phương pháp điều chế độ rộng xung để điều khiển công suất tải hoặc cơ cấu chấp hành. |
| **RM0090** | Reference Manual 0090 | Tài liệu tra cứu thanh ghi kỹ thuật chính thức của dòng STM32F405/407/415/417. |
| **SysTick** | System Tick Timer | Bộ định thời hệ thống 24-bit đếm lùi tích hợp trong lõi phục vụ RTOS và hàm delay. |

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_00 #de_cuong #kit_vet6 #pinout #clock_tree #rm0090
