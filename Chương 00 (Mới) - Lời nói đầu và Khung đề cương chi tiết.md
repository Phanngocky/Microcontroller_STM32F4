> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> **Chương 00: Lời nói đầu & Khung đề cương** | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 01: Kiến trúc hệ thống, cơ chế khởi động và quản lý hoạt động của STM32F407 →](Chương%2001%20(Mới)%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md)

---

# LỜI NÓI ĐẦU VÀ KHUNG ĐỀ CƯƠNG CHI TIẾT
## GIÁO TRÌNH: CƠ SỞ VI ĐIỀU KHIỂN STM32F4
### NỀN TẢNG ARM CORTEX-M4 — HỌ VI ĐIỀU KHIỂN STM32F407VET6

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

<div align="center">

**TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT – ĐẠI HỌC ĐÀ NẴNG**  
**KHOA ĐIỆN – ĐIỆN TỬ**  
*Bộ môn Kỹ thuật Điện tử & Kỹ thuật Máy tính*

---

### **TÀI LIỆU PHỤC VỤ GIẢNG DẠY VÀ THỰC HÀNH CHUYÊN NGÀNH**

# CƠ SỞ VI ĐIỀU KHIỂN STM32F4
## VI ĐIỀU KHIỂN 32-BIT ARM CORTEX-M4 (STM32F407VET6)

**Giảng viên biên soạn: PHAN NGỌC KỲ**

![Ảnh bìa giáo trình](images/ch00/fig_0_1_bia_giao_trinh.jpg)

**LƯU HÀNH NỘI BỘ — UTE-2026**

</div>

---

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Giới thiệu mục đích biên soạn giáo trình học phần **Cơ sở vi điều khiển STM32F4** gồm **01 chương mở đầu (`Chương 00`)**, **09 chương nội dung chuyên môn (`Chương 01`–`Chương 09`)** và **02 phụ lục tra cứu (`Phụ lục B`, `Phụ lục C`)**, triển khai trong **14 buổi học** (`14 × 90 phút = 21 giờ thực hành`) gắn với hệ thống bài thực hành kiểm chứng trên **Kit STM32F407VET6 (F4VE, LQFP100)**. Chương này trình bày triết lý sư phạm đi từ phần cứng lên phần mềm (**Bare-metal / CMSIS → HAL** kết hợp **Debugger**), chuẩn đầu ra học phần (CLO) theo tiếp cận CDIO, đặc tả phần cứng chuẩn Kit F4VE, cây xung nhịp chuẩn `HSE 8 MHz / SYSCLK 168 MHz`, ví dụ quy hoạch Flash 512 KB và lịch trình **14 buổi học** thống nhất. Các nội dung ghép nối ngoại vi (UART, ADC/DAC, DMA, Flash, I2C, SPI, 1-Wire, cảm biến) thuộc **học phần tiếp nối riêng** (*Ghép nối ngoại vi và Ứng dụng hệ thống nhúng*), không thuộc phạm vi giáo trình này.

---

## 1. LỜI NÓI ĐẦU

Trong kỷ nguyên của cuộc Cách mạng Công nghiệp lần thứ tư, các hệ thống nhúng (Embedded Systems), thiết bị biên thông minh (Edge Devices) và Internet vạn vật (IoT) đã trở thành trụ cột công nghệ then chốt trong nhiều lĩnh vực kỹ thuật. Đứng trước yêu cầu xử lý thời gian thực và mật độ ngoại vi ngày càng cao, kiến trúc vi điều khiển 8-bit và 16-bit truyền thống dần bộc lộ giới hạn về băng thông xử lý và không gian bộ nhớ.

Sự ra đời của dòng lõi xử lý 32-bit **ARM® Cortex®-M**, đặc biệt là dòng **Cortex-M4** tích hợp FPU và tập lệnh DSP, đã thiết lập chuẩn công nghiệp cho các hệ thống điều khiển nhúng hiện đại. Trong đó, họ **STM32F4** của **STMicroelectronics** — tiêu biểu là **STM32F407VET6** (`168 MHz`, `512 KB` Flash, `192 KB` SRAM) — được lựa chọn làm nền tảng giảng dạy chuẩn nhờ kiến trúc rõ ràng và hệ sinh thái công cụ hoàn thiện.

Tại Khoa Điện – Điện tử, Trường Đại học Sư phạm Kỹ thuật – Đại học Đà Nẵng, học phần này đảm nhận vai trò **trang bị kiến thức cơ sở** trong lộ trình đào tạo vi điều khiển:
- **Giáo trình Cơ sở vi điều khiển STM32F4 (`Chương 01` – `Chương 09`, 14 buổi học):** Trang bị nền tảng xuyên suốt từ kiến trúc hệ thống, cơ chế khởi động và Clock Tree (`Chương 01`), cơ sở ngôn ngữ C Bare-metal và CMSIS-Device (`Chương 02`), đến các ngoại vi cơ sở gồm GPIO (`Chương 03`), SysTick (`Chương 04`), NVIC/EXTI (`Chương 05`), Timer cơ bản & đa năng (`Chương 06`), Output Compare/PWM (`Chương 07`), Input Capture (`Chương 08`), và khép lại bằng tích hợp hệ thống FSM cùng hệ thống hóa kỹ thuật Debugger (`Chương 09`).
- **Hoạt động thực hành kiểm chứng (Hệ thống bài Lab song hành 14 buổi × 90 phút = 21 giờ thực hành):** Là hoạt động kiểm chứng và củng cố trực tiếp kiến thức từng buổi trên Kit F4VE bằng Keil MDK / STM32CubeIDE, ST-Link Debugger và thiết bị đo kiểm (Oscilloscope / Logic Analyzer).
- **Học phần tiếp nối – Ghép nối ngoại vi và Ứng dụng hệ thống nhúng *(đề cương và giáo trình riêng)*:** Bao gồm UART/USART, ADC/DAC, I2C, SPI, 1-Wire, ghi/xóa Flash, màn hình, cảm biến và DMA. Học phần sau kế thừa trực tiếp năng lực GPIO, ngắt, Timer, thao tác thanh ghi và Debugger hình thành từ giáo trình cơ sở này.

Giáo trình được biên soạn theo ba nguyên tắc cốt lõi:

1. **Chuẩn hóa học thuật theo tài liệu gốc:** Toàn bộ cấu trúc thanh ghi, sơ đồ khối và chu trình xung nhịp được đối chiếu trực tiếp với **RM0090 Rev 21**, **PM0214**, **ARM DUI 0553A** và **STM32CubeF4 HAL**.
2. **Triết lý sư phạm đi từ phần cứng lên phần mềm và lấy Debugger làm công cụ giảng dạy cốt lõi:** Mỗi chủ đề bắt đầu từ nguyên lý phần cứng và thanh ghi, triển khai ứng dụng chính bằng **STM32CubeMX / HAL**, kiểm chứng bằng **Keil/CubeIDE Debugger**, đối chiếu cấu trúc thanh ghi chuẩn hóa qua **CMSIS-Device** (`stm32f407xx.h`) / **CMSIS-Core** (`core_cm4.h`) và phân tích địa chỉ/bit ở mức **Bare-metal**.
3. **Thống nhất phần cứng chuẩn trên Kit F4VE (`STM32F407VET6`):** Toàn bộ ví dụ và bài tập dùng chung quy chuẩn chân onboard (`PA6`, `PA7`, `PA0`, `PE4`, `PE3`) và cấu hình Clock Tree `168 MHz` (`HSE = 8 MHz`), tránh xung đột cấu hình giữa các chương.

---

## 2. MỤC TIÊU VÀ CHUẨN ĐẦU RA HỌC PHẦN (COURSE LEARNING OUTCOMES - CLO)

Nội dung chuẩn đầu ra học phần được xây dựng theo **định hướng tiếp cận CDIO** và **tham chiếu các yêu cầu kiểm định chất lượng giáo dục đại học** (theo thang Bloom sửa đổi: Mức 2 – *Hiểu*, Mức 3 – *Áp dụng*, Mức 4 – *Phân tích*, Mức 5 – *Đánh giá*, Mức 6 – *Sáng tạo / Thiết kế*):

| Mã CLO | Nội dung Chuẩn Đầu Ra (Sau khi hoàn tất học phần, người học có khả năng:) | Thang đo Bloom |
|:---:|---|:---:|
| **CLO 1** | **Giải thích được kiến trúc hệ thống, cơ chế khởi động và quản lý xung nhịp của STM32F407**: Trình bày kiến trúc Cortex-M4, Bus Matrix, Memory Map 4 GB, cơ chế Reset/Boot, tổ chức bộ nhớ chương trình và cấu hình Clock Tree chuẩn (`HSE 8 MHz → SYSCLK 168 MHz`, `PCLK1/2`, `TIMCLK`). | Mức 2, 3 *(Hiểu, Áp dụng)* |
| **CLO 2** | **Vận dụng ngôn ngữ C nhúng, CMSIS và thao tác thanh ghi**: Sử dụng thành thạo `<stdint.h>`, con trỏ, `volatile`, `Base + Offset`, ánh xạ `struct` CMSIS-Device, phép toán bit/trường bit và tổ chức chương trình đa mô-đun `.h`/`.c` để điều khiển trực tiếp thanh ghi. | Mức 3, 4 *(Áp dụng, Phân tích)* |
| **CLO 3** | **Phân tích và lập trình các ngoại vi vào/ra, định thời hệ thống và ngắt**: Cấu hình và điều khiển GPIO (`Chương 03`), bộ định thời hệ thống SysTick (`Chương 04`), bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI (`Chương 05`); phân tích ưu tiên ngắt và xử lý chống dội phím không chặn. | Mức 4 *(Phân tích)* |
| **CLO 4** | **Thiết kế giải pháp định thời, tạo tín hiệu và đo lường tín hiệu bằng Timer**: Thiết kế cấu hình định thời và đếm sự kiện (`Chương 06`), tạo xung Output Compare và PWM (`Chương 07`), và đo chu kỳ, tần số, độ rộng xung, Duty Cycle bằng Input Capture (`Chương 08`). | Mức 4, 6 *(Phân tích, Thiết kế)* |
| **CLO 5** | **Thiết kế và tích hợp hệ thống nhúng cơ sở theo mô hình FSM**: Phân tích yêu cầu, phân rã chức năng, thiết kế máy trạng thái hữu hạn (FSM) và tổ chức chương trình phối hợp GPIO, EXTI/NVIC, Timer và PWM không chặn theo mô hình *ISR ghi nhận sự kiện → `main()` xử lý* (`Chương 09`). | Mức 6 *(Thiết kế, Tích hợp)* |
| **CLO 6** | **Kiểm chứng, đo kiểm và phân tích nguyên nhân lỗi bằng Debugger**: Sử dụng Debugger xuyên suốt quá trình học (được hệ thống hóa ở `Chương 09`) kết hợp Oscilloscope / Logic Analyzer để đối chiếu thanh ghi, đánh giá kết quả thực nghiệm và **giải thích được vì sao hệ thống hoạt động sai dựa trên bằng chứng quan sát được**. | Mức 4, 5 *(Phân tích, Đánh giá)* |

### 2.1 Ma trận liên kết Chuẩn đầu ra (CLO) – Chương – Hình thức đánh giá

| Mã CLO | Chương lý thuyết đóng góp | Hình thức kiểm tra & minh chứng đánh giá |
|:---:|:---:|---|
| **CLO 1** | `Chương 01` | Bài tập phân tích Bus Matrix, Memory Map, tính tham số PLL/TIMCLK và câu hỏi kiểm tra |
| **CLO 2** | `Chương 02` | Bài tập thao tác trường bit, ánh xạ `struct` + `offsetof`, đối chiếu Disassembly (`C3-01`–`C3-24`) |
| **CLO 3** | `Chương 03`, `04`, `05` | Bài khảo sát Debugger, Lab GPIO, SysTick và EXTI/NVIC |
| **CLO 4** | `Chương 06`, `07`, `08` | Bài tập tính `PSC`/`ARR`/`CCR`, đo kiểm PWM/Servo và bài tích hợp `TIM4 PWM → TIM3 IC` |
| **CLO 5** | `Chương 09` *(kế thừa `Chương 03–08`)* | Bài thực hành tổng hợp FSM (`K0/K1/TIM6/TIM3`) trên Kit F4VE và vấn đáp |
| **CLO 6** | Xuyên suốt `Chương 01–09` *(hệ thống hóa ở `Chương 09`)* | Thực hành Debugger trên kit, phân tích bài cài lỗi `DBG-01–DBG-08` và Báo cáo 7 mục có bằng chứng |

---

## 3. ĐẶC TẢ PHẦN CỨNG CHUẨN — KIT HỌC TẬP STM32F407VET6 (F4VE)

### 3.1 Thông số kỹ thuật cốt lõi của vi điều khiển
- **Lõi xử lý:** ARM® 32-bit Cortex®-M4F (có FPU độ chính xác đơn và tập lệnh DSP), tần số tối đa `168 MHz`.
- **Bộ nhớ Flash nội vi:** `512 KB` (Sector 0–3: `16 KB`, Sector 4: `64 KB`, Sector 5–7: `128 KB`).
- **Bộ nhớ SRAM nội vi:** `192 KB` (`112 KB` SRAM1 + `16 KB` SRAM2 + `64 KB` CCM Data RAM).
- **Đóng gói & I/O:** `LQFP100`, **82 chân GPIO khả dụng**, điện áp hoạt động `1,8 V – 3,6 V` (nguồn bo mạch `3,3 V`); đa số chân số hỗ trợ chuẩn `5V-Tolerant (FT)` ở chế độ Digital (không áp dụng cho Analog).

### 3.2 Bảng phân bổ chân linh kiện có sẵn trên bo mạch (Onboard Peripherals)

| Linh kiện Onboard | Chân MCU | Sơ đồ & Mức tích cực | Chức năng quy chuẩn trong Giáo trình & Lab |
|---|:---:|---|---|
| **LED1 (`D1`)** | **`PA6`** | Active-Low (`0`: Sáng, `1`: Tắt) | Đèn báo GPIO, nhấp nháy SysTick/Timer, kênh PWM `TIM3_CH1` (`AF2`). |
| **LED2 (`D3`)** | **`PA7`** | Active-Low (`0`: Sáng, `1`: Tắt) | Đèn báo trạng thái hệ thống / chỉ thị sự kiện. *(Trên bo mạch F4VE, `D2` là LED nguồn).* |
| **Nút nhấn `WK_UP`** | **`PA0`** | Active-High (`Nhấn: 1`, `Nhả: 0`, có kéo xuống) | Đọc nút bấm cơ bản, ngắt ngoài `EXTI0`. |
| **Nút nhấn `K0`** | **`PE4`** | Active-Low (`Nhấn: 0`, `Nhả: 1`, có kéo lên) | Phím chức năng 1, ngắt ngoài `EXTI4`. |
| **Nút nhấn `K1`** | **`PE3`** | Active-Low (`Nhấn: 0`, `Nhả: 1`, có kéo lên) | Phím chức năng 2, ngắt ngoài `EXTI3`. |
| **Nút `RESET`** | **`NRST`** | Kéo xuống đất khi nhấn | Khởi tạo lại phần cứng MCU. |
| **Thạch anh `HSE`** | `PH0/PH1` | `8.000 MHz` | Nguồn xung gốc cho Main PLL đạt `168 MHz`. |
| **Thạch anh `LSE`** | `PC14/PC15` | `32.768 kHz` | Nhận diện phần cứng (dùng cho RTC ở học phần sau). |
| **Cổng Debug `SWD`** | `PA13`, `PA14` | `SWDIO`, `SWCLK` (`AF0`) | Nạp và gỡ lỗi ST-Link (**tuyệt đối không cấu hình đè làm GPIO thường**). |
| **Header `USART1`** | `PA9`, `PA10` | `TX`, `RX` | *Ngoài phạm vi học phần* — ghi nhận để tránh sử dụng nhầm khi cắm USB-TTL. |
| **Chân Analog** | `PA1`, `PA4` | `ADC1_IN1`, `DAC_OUT1` | *Ngoài phạm vi học phần* — dùng ở học phần Ghép nối ngoại vi. |

```
             SƠ ĐỒ MINH HỌA BỐ TRÍ LINH KIỆN TRÊN KIT STM32F407VET6
  (Chỉ mang tính minh họa trực quan, không thay thế sơ đồ nguyên lý hoặc ảnh thực tế)
     ┌───────────────────────────────────────────────────────────────────┐
     │ [RESET]                           [WK_UP: PA0] (Active HIGH)     │
     │                                   [K0:    PE4] (Active LOW)      │
     │                                   [K1:    PE3] (Active LOW)      │
     │   ┌──────────────┐         ┌────────────────────────┐             │
     │   │ HSE: 8.0 MHz │         │     STM32F407VET6      │             │
     │   └──────────────┘         │       (LQFP100)        │             │
     │                            └────────────────────────┘             │
     │   [LED1 (D1): PA6] (Active LOW)   [LED2 (D3): PA7] (Active LOW)   │
     │  [Cổng nạp SWD: PA13/PA14]        [Header USART1: PA9/PA10]       │
     └───────────────────────────────────────────────────────────────────┘
```

#### Bảng kiểm tra xung đột chức năng chân trên Kit F4VE

Trước khi đấu nối dây ngoài hoặc chọn chân *Alternate Function*, **phải kiểm tra đúng sơ đồ nguyên lý của phiên bản Kit F4VE đang sử dụng** (không mặc định một chân là trống nếu chưa kiểm tra mạch thực tế):

| Chân MCU | Linh kiện Onboard | Chức năng thay thế liên quan | Lưu ý tránh xung đột |
|:---:|---|---|---|
| **`PA6`**, **`PA7`** | LED `D1`, `D3` (Active-Low qua `1 kΩ`) | `TIM3_CH1/CH2` (`AF2`) | Xuất PWM/IC trên `PA6/PA7` sẽ làm LED nhấp nháy theo tín hiệu. |
| **`PA9`**, **`PA10`** | Header Serial J6 | `USART1_TX/RX` | Không dùng làm GPIO/Timer khi đang nối USB-TTL. |
| **`PC6`**, **`PC7`** | Header mở rộng *(kiểm tra bản kit)* | `TIM3_CH1/CH2` (`AF2`) | Quy chuẩn cho **Input Capture (`PC6`)** và **PWM Servo (`PC7`, `TIM3_CH2`, `TIMCLK = 84 MHz`)** để tách khỏi LED onboard `PA6/PA7`. |
| **`PD12`** | Bus mở rộng Port D | `TIM4_CH1` (`AF2`) | Dùng phát PWM loopback sang `PC6` ở Chương 08 *(chỉ dùng khi không cắm màn hình TFT dùng bus FSMC)*. |
| **`PB0`**, **`PB1`**, **`PB3–PB8`** | Flash W25Q16, đèn nền TFT, header nRF24L01 | `TIM3_CH3/4`, `TIM4_CH1–3`, `SPI1` | Có linh kiện onboard gắn sẵn trên nhiều phiên bản kit; kiểm tra sơ đồ mạch trước khi dùng. |
| **`PA13`**, **`PA14`** | Header SWD | `SWDIO`, `SWCLK` | Không cấu hình đè làm GPIO thường. |

---

### 3.3 Quy chuẩn Cây xung nhịp hệ thống (Clock Configuration Tree)

Toàn bộ ví dụ và bài tập trong giáo trình dùng cấu hình tham chiếu chuẩn từ thạch anh ngoài **`HSE = 8 MHz`**:

```
[HSE = 8 MHz] ──> [/M = 4] ──> [2 MHz] ──> [*N = 168] ──> [VCO = 336 MHz] ──> [/P = 2] ──> [SYSCLK = 168 MHz]
                                                                                                 │
   ├──> AHB  (/1) ──> HCLK  = 168 MHz ──> SysTick (/1, không chia 8) = 168 MHz
   ├──> APB1 (/4) ──> PCLK1 =  42 MHz ──> APB1 Timers (TIMCLK = 2 × PCLK1) = 84 MHz (TIM2..7, TIM12..14)
   └──> APB2 (/2) ──> PCLK2 =  84 MHz ──> APB2 Timers (TIMCLK = 2 × PCLK2) = 168 MHz (TIM1, TIM8..11)
```

> [!IMPORTANT] **Phân biệt `TIMCLK` và tần số bộ đếm `f_CNT`:**
> `TIMCLK` là tần số xung nhịp cấp vào ngoại vi Timer (`84 MHz` trên `APB1`, `168 MHz` trên `APB2`), còn tần số đếm thực tế của thanh ghi `CNT` sau bộ chia trước `PSC` là $f_{\text{CNT}} = \frac{\text{TIMCLK}}{\text{PSC} + 1}$. Không đồng nhất hai khái niệm này.

| Thông số / Ngoại vi | Nguồn xung (`TIMCLK` / `HCLK`) | Công thức tính toán | Giá trị nạp thanh ghi chuẩn |
|---|:---:|---|---|
| **Lõi CPU (`SYSCLK` / `HCLK`)** | `168 MHz` | $T_{\text{cycle}} = 1 / 168\text{ MHz} \approx 5{,}95\text{ ns}$ | `FLASH 5WS`, `PWR Scale 1` |
| **SysTick tạo trễ `1 ms`** *(nguồn `HCLK`)* | `168 MHz` | $\text{LOAD} = (168\text{ MHz} / 1000) - 1$ | `SysTick->LOAD = 167999UL` |
| **Timer APB1 (`TIM6`) chu kỳ `1 s`** | `84 MHz` | $f_{\text{CNT}} = 84\text{ MHz}/8400 = 10\text{ kHz}$, $T = 10000/10\text{ kHz}$ | `PSC = 8399`, `ARR = 9999` |
| **Timer APB1 (`TIM3`) PWM `1 kHz`** | `84 MHz` | $f_{\text{CNT}} = 1\text{ MHz}$, $f_{\text{PWM}} = 1\text{ MHz}/1000$ | `PSC = 83`, `ARR = 999`, `CCR1 = 500` (`50%`) |
| **PWM Servo `50 Hz` (`TIM3_CH2` trên `PC7`)** | `84 MHz` | $f_{\text{CNT}} = 84\text{ MHz}/84 = 1\text{ MHz}$, $T = 20\text{ ms}$ | `PSC = 83`, `ARR = 19999`, `CCR2 = 1000–2000` |
| **Input Capture (`TIM3_CH1` trên `PC6`)** | `84 MHz` | $f_{\text{CNT}} = 1\text{ MHz}$ (`1 µs/tick`), $f = f_{\text{CNT}} / \Delta N$ | `PSC = 83`, `ARR = 0xFFFF` |

*(Ghi chú: Nếu dùng Timer trên `APB2` như `TIM1` ở `168 MHz` để tạo PWM `50 Hz` `1 µs/tick`, đặt `PSC = 167`, `ARR = 19999`; cần chọn đúng chân Timer và kiểm tra xung đột trước khi dùng.)*

> [!WARNING] **Thống nhất hằng số `HSE_VALUE = 8000000U`:**
> Bộ thư viện ST mặc định thường đặt `HSE_VALUE = 25000000U`. Với Kit F4VE (`8 MHz`), giá trị **`HSE_VALUE = 8000000U` phải được khai báo thống nhất giữa cấu hình CubeMX, thư viện HAL (`stm32f4xx_hal_conf.h`) và phần khởi tạo Clock của dự án Bare-metal (`system_stm32f4xx.c`)**.

---

## 3.4 Quy hoạch bộ nhớ Flash nội vi (512 KB – Ví dụ tổ chức học tập)

STM32F407VET6 có dung lượng Flash vật lý là **`512 KB`** (8 sector: `Sector 0–3` 16 KB, `Sector 4` 64 KB, `Sector 5–7` 128 KB). Trong một số bài toán học tập, ta có thể dùng **quy hoạch đề xuất giới hạn vùng chương trình ở `384 KB` (`Sector 0–6`)** và dành **`Sector 7` (`128 KB`)** làm vùng dữ liệu người dùng.

> [!NOTE] **Lưu ý phân biệt phần cứng mặc định và quy hoạch ví dụ:**
> - Đây là **quy ước tổ chức bộ nhớ phục vụ học tập**, **không phải phân vùng mặc định bắt buộc** của phần cứng STM32F407.
> - Không phải mọi dự án đều đặt `.rodata` ở Sector 4 hoặc chỉ đặt Vector Table/khởi động ở Sector 0 — **vị trí thực tế của `.text`, `.rodata`, `.data` hoàn toàn phụ thuộc *Linker Script***.
> - Trong học phần Cơ sở, bảng sector chỉ dùng để đọc hiểu Memory Map và tệp `.map`; thao tác xóa/ghi Flash thuộc học phần Ghép nối ngoại vi.

---

## 4. KHUNG ĐỀ CƯƠNG CHI TIẾT VÀ MỤC LỤC GIÁO TRÌNH

Giáo trình **Cơ sở Vi điều khiển STM32F4** gồm **01 chương mở đầu (`Chương 00`)**, **09 chương nội dung chuyên môn (`Chương 01`–`Chương 09`)**, **02 phụ lục (`Phụ lục B`, `Phụ lục C`)** và hệ thống bài thực hành tương ứng cho **14 buổi học** (`14 × 90 phút = 21 giờ thực hành`).

### 4.1 Danh mục 9 Chương Lý thuyết thống nhất

| Chương | Tên chương thống nhất | Nội dung trọng tâm | Liên kết tệp tin |
|:---:|---|---|---|
| **Chương 00** | **Lời nói đầu và Khung đề cương chi tiết** | Mục tiêu, chuẩn đầu ra CLO, đặc tả Kit F4VE, Clock Tree `168 MHz`, quy hoạch Flash và lịch trình 14 buổi. | [Chương 00](Chương%2000%20(Mới)%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) |
| **Chương 01** | **Kiến trúc hệ thống, cơ chế khởi động và quản lý hoạt động của STM32F407** | Kiến trúc Cortex-M4, Bus Matrix, Memory Map, Clock Tree (`HSE/PLL/TIMCLK`), cơ chế Reset, Boot và nguồn `PWR`. | [Chương 01](Chương%2001%20(Mới)%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md) |
| **Chương 02** | **Cơ sở ngôn ngữ C trong lập trình Bare-metal** | C nhúng, kiểu dữ liệu `<stdint.h>`, con trỏ, `volatile`, ánh xạ `struct` thanh ghi, CMSIS-Device, `Base + Offset`, thao tác bit và mô-đun `.h`/`.c`. | [Chương 02](Chương%2002%20(Mới)%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md) |
| **Chương 03** | **Cổng vào ra đa năng GPIO và điều khiển cơ bản** | Cấu trúc chân GPIO, các chế độ vào/ra (`Push-Pull`, `Open-Drain`, `Pull-up/down`), thanh ghi, `BSRR`, điều khiển LED và đọc nút nhấn. | [Chương 03](Chương%2003%20(Mới)%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) |
| **Chương 04** | **Bộ định thời hệ thống SysTick** | Bộ đếm 24-bit SysTick, Polling, Interrupt, HAL Time-Base (`HAL_GetTick`), Delay chính xác và Soft Timer không chặn. | [Chương 04](Chương%2004%20(Mới)%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md) |
| **Chương 05** | **Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI** | Vector ngắt, NVIC, ưu tiên ngắt (`Preemption`/`Sub-priority`), SYSCFG/EXTI, `EXTI->PR` (`W1C`), ISR ngắn gọn và xử lý sự kiện. | [Chương 05](Chương%2005%20(Mới)%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) |
| **Chương 06** | **Bộ định thời Timer cơ bản và đa năng** | Cấu trúc Timer (`TIM6`, `TIM2–5`), `TIMCLK`, `PSC`, `ARR`, `CNT`, `UEV/UIF`, Polling, ngắt Timer và đếm sự kiện ngoài. | [Chương 06](Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) |
| **Chương 07** | **Output Compare và Điều chế độ rộng xung PWM** | Compare Match, các chế độ Output Compare (`OC Toggle`), PWM Mode 1/2, cực tính `CCxP`, tính toán `PSC/ARR/CCR`, điều khiển LED và Servo. | [Chương 07](Chương%2007%20(Mới)%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) |
| **Chương 08** | **Input Capture và Đo lường Tín hiệu** | Nguyên lý Input Capture (4 tầng `ICxF`, `CCxP`, `ICxPSC`, `CCRx`), đo chu kỳ, tần số, độ rộng xung, Duty Cycle và bài tích hợp 2 Timer. | [Chương 08](Chương%2008%20(Mới)%20-%20Input%20Capture%20và%20Đo%20lường%20Tín%20hiệu.md) |
| **Chương 09** | **Tích hợp kiến thức và kỹ thuật Debugger trong lập trình STM32F4** | Tích hợp GPIO, EXTI, Timer và PWM theo mô hình FSM; tổ chức chương trình đồng bộ (`PRIMASK`) và quy trình Debugger 6 bước (`DBG-01–08`). | [Chương 09](Chương%2009%20(Mới)%20-%20Tích%20hợp%20kiến%20thức%20và%20Kỹ%20thuật%20Debugger%20trong%20Lập%20trình%20STM32F4.md) |
| **Phụ lục B & C** | **Ngân hàng đáp án & Sổ tay gỡ rối** | Đáp án câu hỏi/bài tập và sổ tay tra cứu xử lý lỗi phần cứng/phần mềm STM32F4. | [Phụ lục B](Phụ%20lục%20B%20-%20Ngân%20hàng%20Đáp%20án%20và%20Hướng%20dẫn%20Giải%20bài%20tập.md) / [Phụ lục C](Phụ%20lục%20C%20-%20Sổ%20tay%20Tra%20cứu%20Lỗi%20và%20Gỡ%20rối%20Phần%20cứng%20STM32F4.md) |

### 4.2 Danh mục Bài Thực hành Lab tương ứng & Ma trận Chương – Lab

| Mã Lab | Tên Bài Thực hành *(theo khung 14 buổi)* | Buổi áp dụng | Thời lượng | Liên kết tệp tin |
|:---:|---|:---:|:---:|:---:|
| **Lab00** | Cài đặt môi trường và làm quen Kit STM32F407 | Buổi 01 | 90 phút | [Lab00](../03_Thuc_Hanh_Lab/Lab00%20-%20Cai%20dat%20moi%20truong%20va%20lam%20quen%20Kit%20STM32F407.md) |
| **Lab2a** | Cơ sở C nhúng, Con trỏ và `volatile` | Buổi 02 | 90 phút | [Lab2a](../03_Thuc_Hanh_Lab/Lab2a%20-%20Co%20so%20C%20nhung%20con%20tro%20va%20volatile.md) |
| **Lab2b** | Ánh xạ Thanh ghi và CMSIS-Device | Buổi 03 | 90 phút | [Lab2b](../03_Thuc_Hanh_Lab/Lab2b%20-%20Anh%20xa%20thanh%20ghi%20va%20CMSIS-Device.md) |
| **Lab3a** | Điều khiển LED bằng GPIO Output | Buổi 04 | 90 phút | [Lab3a](../03_Thuc_Hanh_Lab/Lab3a%20-%20Dieu%20khien%20LED%20bang%20GPIO%20Output.md) |
| **Lab3b** | Đọc nút nhấn, bộ đếm `00–99`, LED 7 đoạn & LCD cơ bản | Buổi 05 | 90 phút | [Lab3b](../03_Thuc_Hanh_Lab/Lab3b%20-%20Doc%20nut%20nhan%20va%20dieu%20khien%20LED%20bang%20GPIO%20Input.md) |
| **Lab4a** | Tạo trễ và định thời bằng SysTick *(Phần A)* | Buổi 06 | 90 phút tổng *(gồm Lab4a + Lab4b)* | [Lab4a](../03_Thuc_Hanh_Lab/Lab4a%20-%20Tao%20tre%20va%20dinh%20thoi%20bang%20SysTick.md) |
| **Lab4b** | Xây dựng Soft Timer và xử lý đa nhiệm không chặn *(Phần B)* | Buổi 06 | *(chung Buổi 06)* | [Lab4b](../03_Thuc_Hanh_Lab/Lab4b%20-%20Xay%20dung%20Soft%20Timer%20va%20xu%20ly%20da%20nhiem%20khong%20chan.md) |
| **Lab5** | Ngắt ngoài EXTI và quản lý ngắt NVIC | Buổi 07 | 90 phút | [Lab5](../03_Thuc_Hanh_Lab/Lab5%20-%20Ngat%20ngoai%20EXTI%20va%20quan%20ly%20ngat%20NVIC.md) |
| **Lab6a** | Sử dụng Timer tạo định thời và ngắt chu kỳ | Buổi 08 | 90 phút | [Lab6a](../03_Thuc_Hanh_Lab/Lab6a%20-%20Su%20dung%20Timer%20tao%20dinh%20thoi%20va%20ngat%20chu%20ky.md) |
| **Lab6b** | Đếm sự kiện bên ngoài bằng Timer Counter | Buổi 09 | 90 phút | [Lab6b](../03_Thuc_Hanh_Lab/Lab6b%20-%20Dem%20su%20kien%20ben%20ngoai%20bang%20Timer%20Counter.md) |
| **Lab7a** | Sử dụng Output Compare tạo tín hiệu | Buổi 10 | 90 phút | [Lab7a](../03_Thuc_Hanh_Lab/Lab7a%20-%20Su%20dung%20Output%20Compare%20tao%20tin%20hieu.md) |
| **Lab7b** | Điều chế PWM điều khiển LED và Servo | Buổi 11 | 90 phút | [Lab7b](../03_Thuc_Hanh_Lab/Lab7b%20-%20Dieu%20che%20PWM%20dieu%20khien%20LED%20va%20Servo.md) |
| **Lab8** | Sử dụng Input Capture đo tần số, chu kỳ và Duty Cycle | Buổi 12 | 90 phút | [Lab8](../03_Thuc_Hanh_Lab/Lab8%20-%20Su%20dung%20Input%20Capture%20do%20tan%20so%20chu%20ky%20va%20Duty%20Cycle.md) |
| **Lab9** | Tích hợp hệ thống FSM *(Buổi 13)* & Kỹ thuật Debugger *(Buổi 14)* | Buổi 13–14 | 90 phút × 2 buổi | [Lab9](../03_Thuc_Hanh_Lab/Lab9%20-%20Tich%20hop%20he%20thong%20FSM%20va%20ky%20thuat%20Debugger.md) |

**Ma trận liên kết Chương – Lab:**

| Chương | Nội dung | Lab tương ứng |
|:---:|---|---|
| **01** | Kiến trúc, khởi động và quản lý hoạt động STM32F407 | `Lab00` |
| **02** | Cơ sở C nhúng và lập trình Bare-metal | `Lab2a`, `Lab2b` |
| **03** | GPIO và điều khiển cơ bản | `Lab3a`, `Lab3b` |
| **04** | SysTick | `Lab4a`, `Lab4b` |
| **05** | NVIC và EXTI | `Lab5` |
| **06** | Timer cơ bản và đa năng | `Lab6a`, `Lab6b` |
| **07** | Output Compare và PWM | `Lab7a`, `Lab7b` |
| **08** | Input Capture | `Lab8` |
| **09** | Tích hợp hệ thống và Debugger | `Lab9` |

---

## 5. PHÂN BỔ THỜI LƯỢNG 14 BUỔI HỌC VÀ PHƯƠNG PHÁP GIẢNG DẠY

### 5.1 Lịch trình thống nhất 14 buổi học (`14 × 90 phút = 21 giờ thực hành`)

Bảng dưới đây là **lịch trình 14 buổi chính thức duy nhất** của học phần **Cơ sở vi điều khiển STM32F4**:

| Buổi | Chương | Mã Lab | Nội dung thực hành chính | Thời lượng |
|:---:|:---:|:---:|---|:---:|
| **01** | **01** | **`Lab00`** | Làm quen Kit, cài đặt công cụ (Keil, CubeMX, ST-Link), nạp chương trình, Debugger cơ bản | 90 phút |
| **02** | **02** | **`Lab2a`** | C nhúng, kiểu dữ liệu, con trỏ, bộ nhớ Little-Endian, `volatile`, thao tác bit trên SRAM | 90 phút |
| **03** | **02** | **`Lab2b`** | Ánh xạ thanh ghi, `Base + Offset`, `struct`, `offsetof`/`_Static_assert`, thao tác bit, CMSIS-Device (`GPIOA`), mô-đun `.h/.c` | 90 phút |
| **04** | **03** | **`Lab3a`** | GPIO Output, cấu hình thanh ghi, điều khiển LED bằng Bare-metal, CMSIS-Device và HAL | 90 phút |
| **05** | **03** | **`Lab3b`** | GPIO Input, nút nhấn, chống dội, bộ đếm `00–99`, quét LED 7 đoạn bằng GPIO và LCD cơ bản | 90 phút |
| **06** | **04** | **`Lab4a` + `Lab4b`** | SysTick, Polling, Interrupt, HAL Tick và Soft Timer không chặn | 90 phút tổng |
| **07** | **05** | **`Lab5`** | NVIC, EXTI, ưu tiên ngắt, ISR ngắn gọn, xử lý sự kiện và chống dội nút nhấn | 90 phút |
| **08** | **06** | **`Lab6a`** | Timer Time-base, `TIMCLK`, `PSC`, `ARR`, `CNT`, `UIF`, Polling và Update Interrupt | 90 phút |
| **09** | **06** | **`Lab6b`** | Timer External Clock Mode, lọc số `IC1F` và đếm sự kiện ngoài | 90 phút |
| **10** | **07** | **`Lab7a`** | Output Compare, Compare Match, OC Toggle, tạo tín hiệu vuông và thay đổi tần số | 90 phút |
| **11** | **07** | **`Lab7b`** | PWM Mode 1/2, tính `PSC`/`ARR`/`CCR`, điều khiển độ sáng LED và Servo | 90 phút |
| **12** | **08** | **`Lab8`** | Input Capture, đo chu kỳ, tần số, độ rộng xung và Duty Cycle | 90 phút |
| **13** | **09** | **`Lab9` – Giai đoạn 1** | Thiết kế và triển khai ứng dụng FSM tích hợp GPIO, EXTI, Timer và PWM | 90 phút |
| **14** | **09** | **`Lab9` – Giai đoạn 2** | Phân tích lỗi bằng Debugger (`DBG-01–08`), đo kiểm, hoàn thiện ứng dụng và báo cáo | 90 phút |

> [!NOTE] **Về học phần Ghép nối ngoại vi và Ứng dụng hệ thống nhúng:**
> Các nội dung UART/USART, ADC/DAC, DMA, ghi/xóa Flash, I2C, SPI, 1-Wire và cảm biến (như HC-SR04) thuộc **học phần tiếp nối riêng**. Ở Buổi 05 (`Lab3b`), LED 7 đoạn chỉ thực hành quét trực tiếp bằng GPIO và LCD chỉ dừng ở điều khiển hiển thị song song cơ bản (không đưa giao thức I2C/SPI vào học phần Cơ sở).

### 5.2 Dành cho Sinh viên
1. **Chuẩn bị trước buổi học:** Đọc trước *Mục tiêu học tập* và *Cơ sở thanh ghi* trong chương tương ứng; đối chiếu địa chỉ thanh ghi với **RM0090**.
2. **Kỷ luật thực hành:** Tuân thủ sơ đồ chân chuẩn **Kit F4VE**, ngắt nguồn trước khi đấu nối dây ngoài, kiểm tra `3,3 V / 5 V / GND` và ưu tiên kiểm chứng bằng **Debugger** + **Oscilloscope / Logic Analyzer** trước khi kết luận.

---

## 6. DANH MỤC THUẬT NGỮ VÀ TỪ VIẾT TẮT

| Thuật ngữ | Tiếng Anh đầy đủ | Ý nghĩa kỹ thuật |
|---|---|---|
| **AHB / APB** | Advanced High-performance / Peripheral Bus | Trục bus hệ thống (`HCLK = 168 MHz`) và bus ngoại vi (`PCLK1 = 42 MHz`, `PCLK2 = 84 MHz`). |
| **Bare-metal** | Bare-metal Programming | Lập trình trực tiếp trên phần cứng không có hệ điều hành quản lý ứng dụng. |
| **BSRR** | Bit Set/Reset Register | Thanh ghi đặt/xóa bit ngõ ra GPIO bằng một lệnh ghi đơn (tránh Read-Modify-Write trên `ODR`). |
| **CMSIS** | Cortex Microcontroller Software Interface Standard | Chuẩn giao diện phần mềm cho Cortex-M (gồm `CMSIS-Core` của Arm và `CMSIS-Device` cho từng MCU). |
| **EXTI / NVIC** | Extended Interrupt / Nested Vectored Interrupt Controller | Bộ điều khiển ngắt ngoài và bộ điều phối ngắt lồng nhau của lõi Cortex-M4. |
| **HAL** | Hardware Abstraction Layer | Thư viện trừu tượng hóa phần cứng do STMicroelectronics cung cấp. |
| **HSE / HSI** | High-Speed External / Internal | Nguồn xung thạch anh ngoài (`8 MHz`) / mạch dao động RC nội (`16 MHz`). |
| **PLL** | Phase-Locked Loop | Mạch khóa pha nhân tần số xung nhịp lên `168 MHz`. |
| **PWM** | Pulse Width Modulation | Điều chế độ rộng xung để điều khiển độ sáng LED, góc Servo hoặc công suất tải. |
| **RM0090** | Reference Manual 0090 | Tài liệu tra cứu kỹ thuật và thanh ghi chính thức của dòng STM32F405/407. |
| **SysTick** | System Tick Timer | Bộ định thời hệ thống 24-bit đếm lùi tích hợp trong lõi Cortex-M4. |

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> **Chương 00: Lời nói đầu & Khung đề cương** | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 01: Kiến trúc hệ thống, cơ chế khởi động và quản lý hoạt động của STM32F407 →](Chương%2001%20(Mới)%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_00 #de_cuong #kit_f4ve #pinout #clock_tree #rm0090
