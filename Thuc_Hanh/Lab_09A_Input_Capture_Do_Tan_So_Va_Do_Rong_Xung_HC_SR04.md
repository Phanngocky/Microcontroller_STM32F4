> **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 9](../Ly_Thuyet/Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md) | [← Lab 08A (PWM LED & Servo)](Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md) | [Chương 10: Tích hợp Kiến thức & Kỹ thuật Debugger →](../Ly_Thuyet/Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md)

---

# Bài Thực hành Lab 09A: Input Capture đo Tần số và Khoảng cách HC-SR04

> [!NOTE] **Thông tin bài thực hành**
> - **Thời lượng thực hành:** 2 tiết (90 phút).
> - **Hình thức thực hiện:** Thực hành trên Kit vi điều khiển STM32F407VET6 (F4VE Black Board LQFP100).
> - **Điều kiện tiên quyết:**
>   - Đã học Chương 09: Khối Input Capture và Output Compare (Mục 9.2 & 9.3).
>   - Đã hoàn thành Lab 07A (Ngắt định thời Timer) và Lab 08A (Phát xung PWM).

> [!NOTE]
> **Tóm tắt bài Lab:**
> Khảo sát và làm chủ chế độ **Bắt giữ tín hiệu ngõ vào (Input Capture — IC)** trên vi điều khiển STM32F407VET6 thông qua bộ định thời đa năng TIM3 ($16\text{-bit}$, Bus APB1 $84\text{ MHz}$). Kênh 1 của TIM3 được định tuyến tới chân **PC6 (TIM3_CH1, AF2)** trên hàng rào header mở rộng nhằm tách biệt hoàn toàn khỏi đèn LED D1 Onboard (D1 — PA6). Nội dung thực hành gồm thiết kế và lập trình hai ứng dụng đo lường tham số thời gian và giao tiếp cảm biến kinh điển:
> 1. **Máy đo tần số và chu kỳ xung tín hiệu (Frequency Counter):** Sử dụng kênh Input Capture bắt sườn lên liên tiếp của nguồn xung ngoại vi ($10\text{ Hz} - 50\text{ kHz}$), xử lý thuật toán trừ mốc thời gian không dấu và khử nhiễu số bằng bộ lọc phần cứng `IC1F`. *(Hỗ trợ cơ chế tự phát xung PWM trên TIM4 tại chân header PD12 để tự kiểm thử Loopback khi không có máy phát xung ngoài).*
> 2. **Hệ thống đo khoảng cách vật cản bằng cảm biến siêu âm HC-SR04:** Phát xung kích Trigger $10\text{ }\mu\text{s}$ trên chân **PB1** và sử dụng Input Capture đổi cực tính linh hoạt (Sườn lên $\rightarrow$ Sườn xuống) trên chân **PC6** qua cầu phân áp bảo vệ ($1\text{ k}\Omega / 2\text{ k}\Omega$) để đo độ rộng xung Echo. Từ đó tính toán chính xác khoảng cách vật lý ($2\text{ cm} - 400\text{ cm}$) với độ phân giải $1\text{ }\mu\text{s}$. Khi phát hiện vật cản nguy hiểm ($< 10\text{ cm}$), tự động bật đèn **LED D3 Onboard (D3 — PA7, Active-Low)** để cảnh báo va chạm.
> 
> Triển khai bài toán bằng hai phương pháp song song: **Bare-metal CMSIS** (can thiệp trực tiếp các thanh ghi `RCC`, `GPIOC_MODER`, `GPIOC_AFR`, `TIMx_PSC`, `TIMx_ARR`, `TIMx_CCMR1`, `TIMx_CCER`, `TIMx_DIER`, `TIMx_SR`, `TIMx_CCR1`) và **Thư viện chuẩn HAL** kết hợp STM32CubeMX và hàm gọi lại `HAL_TIM_IC_CaptureCallback()`.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. **Làm chủ nguyên lý bắt giữ mốc thời gian phần cứng:** Giải thích bản chất mạch chốt dữ liệu từ bộ đếm `TIMx_CNT` sang thanh ghi `TIMx_CCR1` trong đúng $1$ chu kỳ clock khi phát hiện sườn xung hợp lệ.
> 2. **Thiết kế tầng lọc số và chọn sườn kích hoạt (RM0090):**
>    - Cấu hình các bit `IC1F[3:0]` để kích hoạt bộ lọc số lấy mẫu nội, triệt tiêu xung gai nhiễu điện từ.
>    - Làm chủ các bit phân cực `CC1P` và `CC1NP` để bắt sườn lên, sườn xuống linh hoạt trong thời gian thực.
> 3. **Thành thạo thuật toán đo thời gian và xử lý tràn bộ đếm:**
>    - Áp dụng nguyên lý số học không dấu (Unsigned arithmetic modulo $2^{16}$) để tính độ chênh lệch bước đếm $\Delta \text{Ticks} = t_2 - t_1$ chính xác ngay cả khi xảy ra tràn Timer.
>    - Tính toán tần số, chu kỳ và độ rộng xung theo nhịp đếm clock thực tế.
> 4. **Làm chủ nguyên lý giao tiếp cảm biến siêu âm HC-SR04:**
>    - Nắm vững giản đồ xung Trigger ($10\text{ }\mu\text{s}$) và tín hiệu phản hồi Echo.
>    - Chuyển đổi độ rộng xung micro-giây sang khoảng cách centimet theo tốc độ truyền âm thanh trong không khí ($343\text{ m/s}$ tại $20^\circ\text{C}$).
> 5. **Khai thác và bảo vệ phần cứng Kit STM32F407VET6:**
>    - Định tuyến ngõ vào Echo sang chân header độc lập **PC6** để không xung đột với đèn LED D1 tại PA6.
>    - Thiết kế mạch cầu phân áp điện trở ($1\text{ k}\Omega / 2\text{ k}\Omega$) hạ mức logic xung Echo từ $5\text{ V}$ xuống $3.3\text{ V}$ an toàn cho vi điều khiển.
>    - Điều khiển đèn báo động **LED D3 Onboard (D3 — PA7, Active-Low)** và nút bấm **WK_UP (PA0)**.
> 6. **Lập trình Bare-metal CMSIS và HAL chuyên nghiệp:** Trực tiếp cấu hình chân GPIO Alternate Function `AF2`, thiết lập thanh ghi chế độ `CCMR1`, ngắt `DIER`, cờ trạng thái `SR` và đọc dữ liệu `CCR1`.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn nút WK_UP (PA0 Pin 23), LED D3 (PA7 Pin 32) |
| 2 | Cảm biến siêu âm | Module HC-SR04 (Điện áp $5\text{ V}$, dải đo $2 - 400\text{ cm}$) | 01 | Tần số sóng âm $40\text{ kHz}$, góc quét $\pm 15^\circ$ |
| 3 | Điện trở phân áp | Điện trở $1\text{ k}\Omega$ và $2\text{ k}\Omega$ (công suất $1/4\text{ W}$) | 01 cặp | Cầu phân áp bảo vệ chân Echo $5\text{ V} \rightarrow 3.3\text{ V}$ |
| 4 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Cáp nạp SWD nối Header P1 (PA13/PA14) |
| 5 | Dụng cụ đo kiểm khoảng cách | Thước dây hoặc thước thẳng khắc vạch ($100\text{ cm}$) | 01 | Dùng làm mốc khoảng cách chuẩn để đối chiếu sai số |
| 6 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số 2 kênh (hoặc Logic Analyzer) | 01 | Quan sát đồng thời xung Trig và xung phản hồi Echo |
| 7 | Breadboard & Dây nối | Bo cắm thử nghiệm nhỏ, cáp bus đực - cái, đực - đực | 01 bộ | Nối mạch cầu phân áp và cảm biến |
| 8 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt driver ST-Link USB |

### 1.2 Sơ đồ kết nối phần cứng và phân định chân

> [!IMPORTANT] **Giải pháp kỹ thuật dùng chân PC6 làm ngõ vào Input Capture:**
> Trên kit STM32F407VET6, chân **PA6** được gắn cố định với đèn LED D1 (trên kit). Nếu dùng PA6 nhận tín hiệu Echo, tải của mạch đèn LED sẽ làm suy hao xung tín hiệu và làm đèn LED D1 chớp giật liên tục. Do đó, giải pháp kỹ thuật là định tuyến Kênh 1 của TIM3 sang chân **PC6 (Pin 63 LQFP100 — TIM3_CH1, Alternate Function AF2)** nằm trên hàng rào header mở rộng. Chân PC6 độc lập, đảm bảo biên dạng xung vuông nguyên vẹn và chuẩn xác!

| Ngoại vi kết nối | Chân STM32 | Chức năng phần cứng | Cấu hình GPIO | Ghi chú kỹ thuật |
|:---|:---|:---|:---|:---|
| **Chân Echo (HC-SR04)** | **PC6 (Pin 63)** | `TIM3_CH1` | Alternate Function `AF2` | Tín hiệu Echo qua cầu phân áp $1\text{ k}\Omega / 2\text{ k}\Omega$ |
| **Chân Trig (HC-SR04)** | **PB1 (Pin 36)** | GPIO Output | Output Push-Pull | Phát xung kích hoạt $10\text{ }\mu\text{s}$ (Chân nối LCD_BL khi không cắm màn hình) |
| **Đèn LED D3 Onboard (D3)** | **PA7 (Pin 32)** | GPIO Output | Output Push-Pull | Active-Low, sáng khi khoảng cách vật cản $< 10\text{ cm}$ |
| **Nút bấm WK_UP Onboard** | **PA0 (Pin 23)** | GPIO Input | Input Pull-down | Nút Onboard, bấm chuyển chế độ đo |
| **Chân kiểm thử Loopback** | **PD12 (Pin 59)** | `TIM4_CH1` | Alternate Function `AF2` | Header mở rộng, phát xung PWM $1\text{ kHz}$ tự kiểm tra |
| **Nguồn cấp HC-SR04 (VCC)**| **Cọc 5V Kit** | Nguồn nuôi 5V | Nguồn cấp từ USB | HC-SR04 chạy nguồn $5\text{ V}$, dòng tiêu thụ $\approx 15\text{ mA}$ |
| **Mass chung (GND)** | **GND Kit** | Mass hệ thống | Tiếp địa chung | Nối chung cực âm GND với Kit STM32 |

> [!NOTE] **Ghi chú về chân Trigger PB1:**
> Trên kit STM32F407VET6 (F4VE), chân **PB1** được nối song song với đường điều khiển đèn nền màn hình TFT LCD (`LCD_BL`). Khi thực hành bài Lab này, không gắn module màn hình LCD vào khe cắm, do đó chân PB1 hoạt động hoàn toàn độc lập như một chân GPIO Output tiêu chuẩn.

### 1.3 Mạch cầu phân áp bảo vệ ngõ vào Echo

```text
       CẢM BIẾN HC-SR04                            KIT STM32F407VET6
     ┌──────────────────┐                        ┌────────────────────────┐
     │     VCC (5V)     │◄───────────────────────┤ Cọc 5V (Nguồn USB)     │
     │                  │                        │                        │
     │     Trig         │◄───────────────────────┤ PB1 (Pin 36 - Trig Out)│
     │                  │                        │                        │
     │     Echo (5V)    │───►[ R1 = 1 kΩ ]───┬───┤ PC6 (Pin 63 - TIM3_CH1)│
     │                  │                    │   │                        │
     │                  │              [ R2 = 2 kΩ ]                      │
     │                  │                    │   │                        │
     │     GND          │───┬────────────────┴───┤ GND (Cọc Mass Kit)     │
     └──────────────────┘   │                    └────────────────────────┘
                            ▼
     Điện áp ngõ vào PC6: V_in = 5V × [2 kΩ / (1 kΩ + 2 kΩ)] ≈ 3.33 V (Chuẩn logic 3.3V)
```

> [!WARNING] **BẢO VỆ CHÂN NGÕ VÀO VI ĐIỀU KHIỂN ĐỐI VỚI TÍN HIỆU 5V:**
> Cảm biến siêu âm HC-SR04 hoạt động ở điện áp $5\text{ V}$ và phát xung Echo ngõ ra có biên độ đỉnh $5\text{ V}$. Mặc dù một số chân của STM32F407 có khả năng chịu áp 5V (5V-tolerant) khi ở chế độ digital, việc đưa trực tiếp xung 5V có thể gây nguy cơ rò áp sang thanh ghi analog hoặc quá áp ngẫu nhiên.
> 
> **Giải pháp an toàn:** Phải sử dụng cầu phân áp gồm hai điện trở $R_1 = 1\text{ k}\Omega$ (phía Echo) và $R_2 = 2\text{ k}\Omega$ (kéo xuống GND). Khi đó, điện áp đỉnh đi vào chân **PC6** được hạ xuống đúng $\approx 3.33\text{ V}$, vừa đảm bảo mức logic HIGH rõ ràng ($> 0.7 \times V_{DD}$), vừa an toàn cho vi điều khiển!

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI (RM0090)

### 2.1 Xung nhịp Timer trên Bus APB1

Xung nhịp cấp cho khối Time-Base của TIM3 nằm trên bus APB1. Với cấu hình hệ thống chuẩn HSE $8\text{ MHz}$ ($\text{SYSCLK} = 168\text{ MHz}$, $\text{PCLK1} = 42\text{ MHz}$), mạch nhân đôi tần số tự động nâng xung nhịp Timer lên:
$$F_{\text{TIMCLK(APB1)}} = 2 \times 42\text{ MHz} = 84\text{ MHz}$$

### 2.2 Sơ đồ khối tầng ngõ vào Input Capture (RM0090 Figure 159)

![Sơ đồ khối tầng ngõ vào Input Capture Channel 1 RM0090](assets/lab09a/fig_159_capture_compare_input_stage.png)

*Hình 9A.1: Sơ đồ khối tầng ngõ vào Kênh 1 Input Capture với bộ lọc số IC1F, mạch phát hiện sườn và bộ chia tần IC1PSC trước khi đưa vào thanh ghi CCR1 (Trích xuất từ RM0090 Figure 159).*

- **Tín hiệu ngõ vào `TI1`:** Đi qua bộ lọc số `IC1F[3:0]`. Khi cấu hình `IC1F = 0011b`, mạch số sẽ lấy mẫu tín hiệu với tần số clock $f_{\text{DTS}}$ trong $N = 8$ chu kỳ liên tiếp để khử hoàn toàn các xung gai nhiễu điện từ.
- **Mạch chọn sườn kích hoạt (Edge Detector):** Bit `CC1P` và `CC1NP` xác định loại sườn:
  - `CC1P = 0, CC1NP = 0`: Bắt sườn lên (Rising edge).
  - `CC1P = 1, CC1NP = 0`: Bắt sườn xuống (Falling edge).
- **Bộ chốt giá trị CCR1:** Khi xuất hiện sự kiện bắt giữ hợp lệ, giá trị hiện tại của bộ đếm `TIM3_CNT` được sao chép tức thời vào thanh ghi `TIM3_CCR1`, đồng thời cờ ngắt `CC1IF` trong `TIM3_SR` được bật lên $1$.

### 2.3 Giản đồ thời gian chế độ PWM Input Mode (RM0090 Figure 162)

![Giản đồ thời gian chế độ PWM Input Mode RM0090](assets/lab09a/fig_162_pwm_input_mode_timing.png)

*Hình 9A.2: Giản đồ thời gian chế độ PWM Input Mode đo đồng thời Chu kỳ xung (trên CCR1) và Độ rộng xung (trên CCR2) bằng hai kênh phần cứng song song (Trích xuất từ RM0090 Figure 162).*

### 2.4 Cấu hình Time-Base và Độ phân giải thời gian

Để độ phân giải của phép đo đạt giá trị nguyên chẵn $1\text{ }\mu\text{s}$ trên mỗi bước đếm (tick), cấu hình bộ chia tần số Prescaler ($PSC$):
$$f_{\text{CNT}} = \frac{F_{\text{TIMCLK}}}{PSC + 1} = 1\text{ MHz} \Longrightarrow PSC = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 83$$
- **Chu kỳ mỗi tick:** $\Delta t = \frac{1}{1\text{ MHz}} = 1\text{ }\mu\text{s}$.
- **Khoảng thời gian tối đa không tràn (Timer 16-bit, $ARR = 0xFFFF = 65535$):**
  $$T_{\text{max}} = 65535 \times 1\text{ }\mu\text{s} \approx 65.535\text{ ms}$$
  *(Phù hợp đo mọi cảm biến siêu âm tiêu chuẩn vì khoảng cách tối đa $400\text{ cm}$ chỉ tạo xung Echo dài tối đa $\approx 23.2\text{ ms}$).*

### 2.5 Thuật toán đo Tần số nguồn xung (Bài toán 1)

```text
 Tín hiệu xung vào PC6:
 ───┌──────┐      ┌──────┐      ┌──────┐
    │      │      │      │      │      │
 ───┘      └──────┘      └──────┘      └──────
    ▲                    ▲
    │                    │
  Sườn lên 1           Sườn lên 2
   (t1 = CCR1)          (t2 = CCR1)
    ◄──── Chu kỳ T ─────►
```

- Bắt sườn lên lần 1 tại thời điểm $t_1$.
- Bắt sườn lên lần 2 tại thời điểm $t_2$.
- Số tick của một chu kỳ (xử lý số học không dấu):
  $$\Delta \text{Period} = (\text{uint16-t})(t_2 - t_1)$$
- Tần số tín hiệu đo được:
  $$f_x (\text{Hz}) = \frac{f_{\text{CNT}}}{\Delta \text{Period}} = \frac{1.000.000}{\Delta \text{Period}}$$

### 2.6 Nguyên lý cảm biến siêu âm HC-SR04 (Bài toán 2)

```text
        GIẢN ĐỒ XUNG ĐO KHOẢNG CÁCH CẢM BIẾN SIÊU ÂM HC-SR04

             ┌──────┐ (T_trig >= 10 us trên chân PB1)
 1. Trig:    │      │
 ────────────┘      └──────────────────────────────────────────────────
                    ┌─┐┌─┐┌─┐┌─┐┌─┐┌─┐┌─┐┌─┐ (Phát chùm 8 sóng âm 40 kHz)
 2. Sóng âm:        │ ││ ││ ││ ││ ││ ││ ││ │
 ───────────────────┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴┴─┴───────────────────────────
                           ┌────────────────────────┐ (Độ rộng T_echo)
 3. Echo (PC6):            │                        │
 ──────────────────────────┘                        └──────────────────
                           ▲                        ▲
                           │                        │
                       Sườn lên (t_start)       Sườn xuống (t_end)
```

- Tốc độ truyền âm thanh trong không khí ở $20^\circ\text{C}$ là $v = 343\text{ m/s} = 0.0343\text{ cm}/\mu\text{s}$.
- Do sóng âm truyền đi tới vật cản rồi phản xạ dội ngược lại (quãng đường truyền đi về gấp đôi), khoảng cách vật cản $S$ tính theo công thức:
  $$S = \frac{v \times T_{\text{echo}}}{2} = \frac{0.0343 \times T_{\text{echo}}(\mu\text{s})}{2} = \frac{T_{\text{echo}}(\mu\text{s})}{58.3} \approx \frac{T_{\text{echo}}}{58}\text{ (cm)}$$
- **Hệ số quy đổi chuẩn:** Mỗi khoảng cách $1\text{ cm}$ tương ứng với độ rộng xung Echo kéo dài xấp xỉ $58\text{ }\mu\text{s}$.
- **Giới hạn đo vật lý:** Cảm biến HC-SR04 có dải đo hiệu dụng từ $2\text{ cm}$ đến $400\text{ cm}$. Nếu vật cản gần hơn $2\text{ cm}$, sóng âm phản xạ về trước khi mạch thu kịp ổn định (vùng mù). Nếu vật cản xa hơn $400\text{ cm}$, sóng âm bị suy hao tán xạ không đủ biên độ để kích hoạt tầng so sánh.

---

## 3. THỰC HÀNH PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

Trong chương trình Bare-metal:
- **PC6 (`TIM3_CH1`):** Cấu hình Alternate Function `AF2`, kết nối với xung Echo qua cầu phân áp.
- **PB1:** Cấu hình Output Push-Pull, phát xung kích hoạt Trigger $12\text{ }\mu\text{s}$.
- **PA7:** Cấu hình Output Push-Pull, điều khiển đèn cảnh báo LED D3 Onboard (D3, Active-Low).
- **PD12 (`TIM4_CH1`):** Cấu hình phát xung PWM $1\text{ kHz}$ (Duty $50\%$) trên hàng rào header mở rộng để tự kiểm thử Loopback khi cần.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 09A – PHẦN 1: BARE-METAL CMSIS
 * Ngoại vi: TIM3 (Input Capture Ch1 trên PC6), PB1 (Trig), PA7 (LED D3)
 * Kiểm thử Loopback: TIM4 CH1 trên PD12 (PWM 1 kHz)
 * Kit: STM32F407VET6 (F4VE Black Board LQFP100)
 * ============================================================================== */

#include "stm32f4xx.h"

/* Biến đo đạc toàn cục */
volatile uint32_t gu32_EchoStart = 0;
volatile uint32_t gu32_EchoEnd = 0;
volatile uint32_t gu32_EchoWidthUs = 0;
volatile float    gf_DistanceCm = 0.0f;
volatile uint8_t  gu8_MeasureState = 0; // 0: Chờ sườn lên, 1: Chờ sườn xuống

/**
 * @brief Khởi tạo xung nhịp hệ thống 168 MHz từ HSE 8 MHz
 */
void SystemClock_Config_168MHz(void) {
    RCC->CR |= RCC_CR_HSEON;
    while (!(RCC->CR & RCC_CR_HSERDY));

    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    PWR->CR |= PWR_CR_VOS;

    FLASH->ACR = FLASH_ACR_ICEN | FLASH_ACR_DCEN | FLASH_ACR_LATENCY_5WS;

    /* HCLK = 168 MHz, PCLK1 = 42 MHz (TIM 84 MHz), PCLK2 = 84 MHz */
    RCC->CFGR |= RCC_CFGR_HPRE_DIV1 | RCC_CFGR_PPRE1_DIV4 | RCC_CFGR_PPRE2_DIV2;

    /* Cấu hình PLL: M=4, N=168, P=2 -> 168 MHz */
    RCC->PLLCFGR = (4U << RCC_PLLCFGR_PLLM_Pos) |
                   (168U << RCC_PLLCFGR_PLLN_Pos) |
                   (0U << RCC_PLLCFGR_PLLP_Pos) |
                   RCC_PLLCFGR_PLLSRC_HSE;

    RCC->CR |= RCC_CR_PLLON;
    while (!(RCC->CR & RCC_CR_PLLRDY));

    RCC->CFGR &= ~RCC_CFGR_SW;
    RCC->CFGR |= RCC_CFGR_SW_PLL;
    while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL);
}

/**
 * @brief Khởi tạo các chân GPIO
 */
void GPIO_Init_BareMetal(void) {
    /* 1. Cấp xung nhịp cho Port A, B, C, D */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOBEN |
                    RCC_AHB1ENR_GPIOCEN | RCC_AHB1ENR_GPIODEN;

    /* 2. Chân PC6: Alternate Function AF2 (TIM3_CH1 - Echo Input) */
    GPIOC->MODER &= ~(3U << (6 * 2));
    GPIOC->MODER |=  (2U << (6 * 2)); // Chế độ AF
    GPIOC->AFR[0] &= ~(0xFU << (6 * 4));
    GPIOC->AFR[0] |=  (2U << (6 * 4)); // AF2 = TIM3_CH1
    GPIOC->PUPDR  &= ~(3U << (6 * 2)); // Không kéo trở nội (No-pull)

    /* 3. Chân PB1: GPIO Output Push-Pull (HC-SR04 Trig Pin) */
    GPIOB->MODER &= ~(3U << (1 * 2));
    GPIOB->MODER |=  (1U << (1 * 2)); // Chế độ Output
    GPIOB->OSPEEDR |= (2U << (1 * 2)); // Tốc độ cao
    GPIOB->PUPDR  &= ~(3U << (1 * 2));
    GPIOB->BSRR = (1U << (1 + 16));   // Mức Low ban đầu

    /* 4. Chân PA7: Output Push-Pull cho LED D3 Onboard (Active-Low) */
    GPIOA->MODER &= ~(3U << (7 * 2));
    GPIOA->MODER |=  (1U << (7 * 2)); // Output Mode
    GPIOA->BSRR = (1U << 7);          // Mặc định tắt LED D3 (Mức High 3.3V)

    /* 5. Chân PD12: AF2 (TIM4_CH1 - PWM Loopback Test Source 1 kHz) */
    GPIOD->MODER &= ~(3U << (12 * 2));
    GPIOD->MODER |=  (2U << (12 * 2));
    GPIOD->AFR[1] &= ~(0xFU << ((12 - 8) * 4));
    GPIOD->AFR[1] |=  (2U << ((12 - 8) * 4)); // AF2 = TIM4_CH1
}

/**
 * @brief Khởi tạo TIM3 Channel 1 chế độ Input Capture
 */
void TIM3_InputCapture_BareMetal_Init(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;

    /* PSC = 83 -> Nhịp đếm 1 MHz (1 us / tick) */
    TIM3->PSC = 84 - 1;
    TIM3->ARR = 0xFFFF; // Đếm tối đa 16-bit (65535 us)

    /* CC1S = 01: Ánh xạ ngõ vào trực tiếp TI1 (PC6) */
    TIM3->CCMR1 &= ~TIM_CCMR1_CC1S;
    TIM3->CCMR1 |=  TIM_CCMR1_CC1S_0;

    /* IC1F = 0011: Bật bộ lọc số lấy mẫu N=8 triệt tiêu xung gai nhiễu */
    TIM3->CCMR1 &= ~TIM_CCMR1_IC1F;
    TIM3->CCMR1 |=  (3U << TIM_CCMR1_IC1F_Pos);

    /* Bắt đầu bằng việc cấu hình bắt Sườn Lên (Rising Edge): CC1P = 0, CC1NP = 0 */
    TIM3->CCER &= ~(TIM_CCER_CC1P | TIM_CCER_CC1NP);
    TIM3->CCER |= TIM_CCER_CC1E; // Cho phép bắt tín hiệu Kênh 1

    /* Bật ngắt Capture Kênh 1 */
    TIM3->SR = 0;
    TIM3->DIER |= TIM_DIER_CC1IE;
    NVIC_SetPriority(TIM3_IRQn, 2);
    NVIC_EnableIRQ(TIM3_IRQn);

    /* Kích hoạt Timer chạy */
    TIM3->CR1 |= TIM_CR1_CEN;
}

/**
 * @brief Khởi tạo TIM4 CH1 phát PWM 1 kHz làm nguồn kiểm thử Loopback
 */
void TIM4_PWM_Loopback_Init(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM4EN;
    TIM4->PSC = 84 - 1;
    TIM4->ARR = 1000 - 1; // 1 kHz
    TIM4->CCMR1 |= (6U << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;
    TIM4->CCER  |= TIM_CCER_CC1E;
    TIM4->CCR1   = 500;   // Duty 50%
    TIM4->CR1   |= TIM_CR1_ARPE | TIM_CR1_CEN;
}

/**
 * @brief Trình phục vụ ngắt TIM3 xử lý Input Capture
 */
void TIM3_IRQHandler(void) {
    if (TIM3->SR & TIM_SR_CC1IF) {
        uint32_t captured_value = TIM3->CCR1; // Đọc giá trị tự động xóa cờ CC1IF

        if (gu8_MeasureState == 0) {
            /* 1. Bắt được sườn lên (Bắt đầu xung Echo) */
            gu32_EchoStart = captured_value;

            /* Đổi cực tính sang bắt Sườn Xuống: CC1P = 1 */
            TIM3->CCER |= TIM_CCER_CC1P;
            gu8_MeasureState = 1;
        } else {
            /* 2. Bắt được sườn xuống (Kết thúc xung Echo) */
            gu32_EchoEnd = captured_value;

            /* Tính độ rộng xung xử lý số học không dấu tràn 16-bit */
            if (gu32_EchoEnd >= gu32_EchoStart) {
                gu32_EchoWidthUs = gu32_EchoEnd - gu32_EchoStart;
            } else {
                gu32_EchoWidthUs = (0xFFFF - gu32_EchoStart) + gu32_EchoEnd + 1;
            }

            /* Tính khoảng cách: S = T_echo / 58 (cm) */
            gf_DistanceCm = (float)gu32_EchoWidthUs / 58.0f;

            /* Cảnh báo va chạm trên LED D3 PA7 (Active-Low: Mức 0 = Bật, Mức 1 = Tắt) */
            if (gf_DistanceCm < 10.0f) {
                GPIOA->BSRR = (1U << (7 + 16)); // BẬT LED D3 (0V)
            } else {
                GPIOA->BSRR = (1U << 7);        // TẮT LED D3 (3.3V)
            }

            /* Đổi lại cực tính sang bắt Sườn Lên: CC1P = 0 */
            TIM3->CCER &= ~TIM_CCER_CC1P;
            gu8_MeasureState = 0;
        }
    }
}

/**
 * @brief Hàm trễ micro-giây
 */
void Delay_us(uint32_t us) {
    uint32_t count = us * 28U;
    while (count--) { __NOP(); }
}

/**
 * @brief Phát xung kích Trigger 12 us trên chân PB1
 */
void HCSR04_Trigger_Pulse(void) {
    GPIOB->BSRR = (1U << 1);        // Kéo PB1 lên High (3.3V)
    Delay_us(12);                   // Duy trì ít nhất 10 us
    GPIOB->BSRR = (1U << (1 + 16)); // Kéo PB1 về Low (0V)
}

int main(void) {
    SystemClock_Config_168MHz();
    GPIO_Init_BareMetal();
    TIM3_InputCapture_BareMetal_Init();
    TIM4_PWM_Loopback_Init(); // Phát xung 1 kHz sẵn sàng trên PD12

    while (1) {
        HCSR04_Trigger_Pulse();
        Delay_us(60000); // Khoảng nghỉ 60 ms giữa hai chu kỳ đo để sóng âm tan hết
    }
}
```

---

## 4. THỰC HÀNH PHẦN 2: LẬP TRÌNH VỚI STM32CUBEMX VÀ HAL

### 4.1 Các bước cấu hình trên STM32CubeMX

1. **Cấu hình xung nhịp Clock hệ thống:**
   - Thạch anh ngoài HSE $8\text{ MHz}$, PLL nạp $M=4, N=168, P=2 \rightarrow \text{SYSCLK} = 168\text{ MHz}$, $\text{APB1} = 42\text{ MHz} \rightarrow F_{\text{TIMCLK}} = 84\text{ MHz}$.
2. **Cấu hình chân GPIO:**
   - `PB1`: Đặt làm `GPIO_Output` (Trigger xung $10\text{ }\mu\text{s}$, gán nhãn `HCSR04_TRIG`).
   - `PA7`: Đặt làm `GPIO_Output` (Đèn LED D3 Onboard D3 báo động va chạm, Active-Low, mặc định mức High).
   - `PA0`: Đặt làm `GPIO_Input` với `Pull-down` (Nút nhấn Onboard `WK_UP`).
3. **Cấu hình Timer 3 (Input Capture trên PC6):**
   - Mở mục `Timers` $\rightarrow$ Chọn `TIM3`.
   - Trên sơ đồ chân chip view: Nhấp vào chân **PC6** $\rightarrow$ Chọn chức năng `TIM3_CH1`.
   - Trong panel cấu hình `TIM3`:
     - `Channel 1`: Chọn `Input Capture direct mode`.
   - Tab **Parameter Settings**:
     - `Prescaler (PSC)`: `83` ($84 - 1 \rightarrow 1\text{ }\mu\text{s}/\text{tick}$)
     - `Counter Period (ARR)`: `65535` ($0xFFFF$)
     - **Input Capture Channel 1**:
       - `Polarity Selection`: `Rising Edge` (Bắt đầu với sườn lên)
       - `IC Selection`: `Direct`
       - `Prescaler Division Ratio`: `No division`
       - `Input Filter`: `3` (Bộ lọc số 8 chu kỳ lấy mẫu)
   - Tab **NVIC Settings**:
     - Tích chọn `TIM3 global interrupt` $\rightarrow$ `Enabled`.

### 4.2 Mã nguồn hoàn chỉnh trong Keil C (Thư viện chuẩn HAL)

Trong file `main.c`:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
#include <stdio.h>
/* USER CODE END Includes */

/* USER CODE BEGIN PV */
extern TIM_HandleTypeDef htim3;
volatile uint32_t u32_Echo_Val1 = 0;
volatile uint32_t u32_Echo_Val2 = 0;
volatile uint32_t u32_Echo_Width = 0;
volatile float    f_Distance_cm = 0.0f;
volatile uint8_t  u8_Is_Edge_Captured = 0; // 0: Chờ sườn lên, 1: Chờ sườn xuống
/* USER CODE END PV */

/* USER CODE BEGIN 0 */
/**
 * @brief Phát xung kích hoạt Trigger 12 us cho cảm biến HC-SR04
 */
void HCSR04_Trigger(void) {
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_1, GPIO_PIN_SET);
    for (volatile int i = 0; i < 200; i++) {
        __NOP(); // Tạo trễ khoảng 12 us ở 168 MHz
    }
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_1, GPIO_PIN_RESET);
}

/**
 * @brief Hàm Callback xử lý sự kiện ngắt Input Capture của HAL
 */
void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM3 && htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1) {
        if (u8_Is_Edge_Captured == 0) {
            /* 1. Bắt được sườn Lên */
            u32_Echo_Val1 = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
            u8_Is_Edge_Captured = 1;

            /* Chuyển sang bắt sườn Xuống */
            __HAL_TIM_SET_CAPTUREPOLARITY(htim, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_FALLING);
        } else {
            /* 2. Bắt được sườn Xuống */
            u32_Echo_Val2 = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);

            /* Tính độ rộng xung có bù trừ tràn bộ đếm 16-bit */
            if (u32_Echo_Val2 >= u32_Echo_Val1) {
                u32_Echo_Width = u32_Echo_Val2 - u32_Echo_Val1;
            } else {
                u32_Echo_Width = (0xFFFF - u32_Echo_Val1) + u32_Echo_Val2 + 1;
            }

            /* Quy đổi khoảng cách centimet */
            f_Distance_cm = (float)u32_Echo_Width / 58.0f;

            /* Cảnh báo va chạm gần trên LED D3 PA7 (Active-Low) */
            if (f_Distance_cm < 10.0f) {
                HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET); // BẬT LED D3 (0V)
            } else {
                HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET);   // TẮT LED D3 (3.3V)
            }

            /* Chuyển lại sang bắt sườn Lên */
            __HAL_TIM_SET_CAPTUREPOLARITY(htim, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_RISING);
            u8_Is_Edge_Captured = 0;
        }
    }
}
/* USER CODE END 0 */

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_TIM3_Init();

    /* USER CODE BEGIN 2 */
    /* Mặc định tắt LED D3 PA7 (Mức High 3.3V) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET);

    /* Khởi động Input Capture có ngắt trên TIM3 Kênh 1 (PC6) */
    HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1);
    /* USER CODE END 2 */

    while (1) {
        HCSR04_Trigger();
        HAL_Delay(60); // Đo định kỳ mỗi 60 ms
    }
}
```

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Dạng sóng mong đợi trên máy hiện sóng Oscilloscope 2 kênh

Kẹp que đo CH1 vào chân **PB1** (Trig), que đo CH2 vào chân **PC6** (Echo sau cầu phân áp), đầu kẹp Mass nối vào chân **GND** của kit:

```text
               DẠNG SÓNG THỰC TẾ TRÊN MÁY HIỆN SÓNG (OSCILLOSCOPE)
   CH1 (PB1 - Trig): Xung kích 12 us lặp lại mỗi 60 ms
    3.3V ──┌──┐
     0V  ──┘  └─────────────────────────────────────────────────────────────
           ◄12us►

   CH2 (PC6 - Echo): Xung phản hồi biên độ 3.3V, độ rộng tỷ lệ với khoảng cách
    3.3V ────────────┌───────────────────────┐
     0V  ────────────┘                       └──────────────────────────────
                     ◄──────── T_echo ───────►
                     • 5 cm:   T_echo ≈ 290 us   -> LED D3 (PA7) BẬT SÁNG
                     • 20 cm:  T_echo ≈ 1160 us  -> LED D3 (PA7) TẮT
                     • 50 cm:  T_echo ≈ 2900 us  -> LED D3 (PA7) TẮT
                     ◄─────────── Chu kỳ lặp lại T = 60 ms ────────────────►
```

### 5.2 Bảng kiểm thử đo đạc thực nghiệm (Test Sheet)

Thực hiện kiểm thử trên kit phần cứng, dùng thước đo vật lý làm chuẩn và ghi nhận kết quả vào bảng sau:

| Mốc khoảng cách chuẩn ($S_ {\text{chuẩn}}$) | Độ rộng xung lý thuyết ($T_ {\text{lý thuyết}}$) | Độ rộng đo thực tế ($T_ {\text{thực tế}}$) | Khoảng cách tính toán ($S_ {\text{đo}}$) | Trạng thái LED D3 (PA7) | Đánh giá sai số ($\lvert S_ {\text{đo}} - S_ {\text{chuẩn}} \rvert$) |
|:---:|:---:|:---:|:---:|:---:|:---|
| **$5\text{ cm}$** | $\approx 290\text{ }\mu\text{s}$ | `............` | `............` | **SÁNG (Báo động va chạm)** | $\le 0.5\text{ cm}$ |
| **$10\text{ cm}$** | $\approx 580\text{ }\mu\text{s}$ | `............` | `............` | **TẮT** (Ngưỡng biên) | $\le 0.5\text{ cm}$ |
| **$20\text{ cm}$** | $\approx 1160\text{ }\mu\text{s}$ | `............` | `............` | **TẮT** | $\le 1.0\text{ cm}$ |
| **$50\text{ cm}$** | $\approx 2900\text{ }\mu\text{s}$ | `............` | `............` | **TẮT** | $\le 1.5\text{ cm}$ |
| **$100\text{ cm}$** | $\approx 5800\text{ }\mu\text{s}$ | `............` | `............` | **TẮT** | $\le 2.0\text{ cm}$ |

> [!NOTE] **Ghi chú về độ chính xác và giới hạn đo:**
> - Cảm biến siêu âm HC-SR04 chỉ đạt độ chính xác cao nhất đối với các vật cản có bề mặt phẳng, cứng và đặt vuông góc với hướng phát sóng âm.
> - Nếu bề mặt vật cản gồ ghề, nghiêng quá $15^\circ$, hoặc làm bằng vật liệu hấp thụ âm thanh (vải, xốp bông), sóng phản xạ sẽ bị lệch hướng hoặc suy hao mạnh, dẫn tới thời gian chờ kéo dài quá mức hoặc mất mẫu đo.

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Không vào ngắt Capture (Biến khoảng cách không đổi)** | • Quên bật bit cho phép ngắt Kênh 1 (`TIM_DIER_CC1IE`) hoặc chưa bật ngắt trong NVIC (`NVIC_EnableIRQ`).<br>• Cắm nhầm chân Echo vào PA6 thay vì chân PC6.<br>• Mất mass chung GND giữa HC-SR04 và kit. | • Kiểm tra thanh ghi: `TIM3->DIER & TIM_DIER_CC1IE` phải bằng 1.<br>• Kiểm tra dây nối: Dây Echo từ cầu phân áp phải vào đúng chân **PC6**.<br>• Đo thông mạch dây GND nối chung giữa module và kit. |
| **2. Khoảng cách nhảy loạn xạ hoặc vọt lên giá trị rất lớn** | • Xung Trigger phát quá dày ($< 50\text{ ms}$) khiến sóng âm của chu kỳ trước dội ngược vào chu kỳ sau.<br>• Xung gai nhiễu điện từ trên đường dây Echo làm ngắt kích hoạt sớm.<br>• Xử lý tràn số Timer 16-bit bị sai logic. | • Tăng khoảng thời gian trễ giữa các lần phát Trigger lên tối thiểu $60\text{ ms}$.<br>• Bật bộ lọc số ngõ vào `IC1F = 3` (lọc 8 mẫu chu kỳ clock).<br>• Dùng công thức số học không dấu: `Delta = (uint16_t)(Val2 - Val1)`. |
| **3. Cảm biến luôn đo ra 0 cm hoặc đơ treo hệ thống** | • Cấp nguồn HC-SR04 từ chân 3.3V thay vì chân 5V (HC-SR04 không chạy ở 3.3V).<br>• Vòng lặp chờ cờ ngắt theo cơ chế Polling bị kẹt vô tận khi không có sóng phản xạ. | • Phải cấp nguồn 5V cho chân VCC của cảm biến HC-SR04.<br>• Tuyệt đối không dùng vòng lặp chờ vô hạn; sử dụng cơ chế ngắt kết hợp Timeout để tự động reset trạng thái nếu quá $30\text{ ms}$ không có Echo. |
| **4. LED D3 (PA7) luôn sáng hoặc luôn tắt ngược quy luật** | • Nhầm lẫn cực tính LED: LED D3 trên kit F4VE là Active-Low (Mức 0V = Sáng, Mức 3.3V = Tắt). | • Kiểm tra mã lệnh: Khi $S < 10\text{ cm}$ ghi mức 0 (`BSRR` bit `7+16`), khi $S \ge 10\text{ cm}$ ghi mức 1 (`BSRR` bit `7`). |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Tại sao trong bài toán đo cảm biến HC-SR04 cần đổi cực tính sườn bắt từ Sườn lên sang Sườn xuống bên trong hàm phục vụ ngắt? Nếu sử dụng chế độ PWM Input Mode (RM0090 Figure 162) thì phần cứng làm thay việc này như thế nào?
   - *Gợi ý trả lời:* Xung Echo mang thông tin khoảng cách dưới dạng độ rộng của mức logic cao ($T_{\text{on}}$). Do đó, bắt buộc phải ghi nhận thời điểm sườn lên $t_1$ (bắt đầu xung) rồi đổi cấu hình sang bắt sườn xuống $t_2$ (kết thúc xung) để tính $\Delta t = t_2 - t_1$. Nếu dùng chế độ PWM Input Mode, phần cứng sử dụng đồng thời 2 kênh (CH1 bắt sườn lên để reset bộ đếm, CH2 bắt sườn xuống để chốt độ rộng) mà không cần phần mềm phải can thiệp đổi cực tính lúc runtime.
2. **Câu 2:** Giải thích tại sao công thức tính khoảng cách siêu âm lại chia cho hằng số $58\text{ }\mu\text{s}/\text{cm}$? Nếu nhiệt độ môi trường thay đổi từ $20^\circ\text{C}$ lên $40^\circ\text{C}$, tốc độ truyền âm thanh thay đổi thế nào và ảnh hưởng gì đến kết quả đo?
   - *Gợi ý trả lời:* Tốc độ âm thanh ở $20^\circ\text{C}$ là $v = 343\text{ m/s} = 0.0343\text{ cm}/\mu\text{s}$. Quãng đường sóng đi khứ hồi là $2S = v \times T \Longrightarrow S = T \times 0.0343 / 2 = T / 58.3 \approx T / 58$. Khi nhiệt độ tăng lên $40^\circ\text{C}$, vận tốc âm thanh tăng lên ($v \approx 331.3 + 0.606 \times T^\circ\text{C} \approx 355.5\text{ m/s}$), thời gian sóng dội về ngắn hơn khiến công thức cố định chia 58 sẽ tính ra khoảng cách nhỏ hơn thực tế khoảng $3.6\%$.
3. **Câu 3:** Trình bày nguyên lý hoạt động của cờ cảnh báo mất mẫu `CC1OF` trong thanh ghi `TIMx_SR`. Khi nào cờ này được bật và làm cách nào để xóa nó?
   - *Gợi ý trả lời:* Cờ `CC1OF` (Capture/Compare 1 Overcapture Flag) được phần cứng bật lên khi có một sự kiện bắt giữ mới xảy ra trong khi cờ `CC1IF` của sự kiện trước đó vẫn chưa được CPU xóa (tức là CPU xử lý ngắt quá chậm làm mất mẫu dữ liệu trước). Cờ `CC1OF` được xóa bằng phần mềm bằng cách ghi số 0 vào bit này trong thanh ghi `TIMx_SR`.
4. **Câu 4:** Tại sao trên chân PC6 của kit STM32F407VET6 khi nhận tín hiệu từ cảm biến HC-SR04 (Echo $5\text{ V}$), nên mắc thêm mạch cầu phân áp điện trở $1\text{ k}\Omega / 2\text{ k}\Omega$?
   - *Gợi ý trả lời:* Xung Echo của HC-SR04 có biên độ $5\text{ V}$. Mặc dù một số chân GPIO của STM32F407 chịu được $5\text{ V}$ ở chế độ số, cầu phân áp $1\text{ k}\Omega / 2\text{ k}\Omega$ hạ điện áp ngõ vào xuống $\approx 3.33\text{ V}$, giúp bảo vệ tuyệt đối diode bảo vệ ESD bên trong chip, tránh quá dòng rò và đảm bảo khả năng tương thích logic tối ưu với mức nguồn $3.3\text{ V}$ của kit.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Bộ lọc trung bình trượt Moving Average 8 mẫu):**
   - Xây dựng mảng đệm vòng 8 phần tử lưu trữ 8 kết quả đo khoảng cách gần nhất.
   - Mỗi lần hoàn thành một chu kỳ đo mới, loại bỏ giá trị cũ nhất, tính trung bình cộng của 8 mẫu để làm mượt kết quả hiển thị, triệt tiêu hoàn toàn hiện tượng số đo bị nhảy giật do nhiễu môi trường.
2. **Thử thách 2 (Hệ thống cảnh báo lùi xe 3 cấp độ):**
   - Kết hợp nút nhấn Onboard `WK_UP (PA0)` để bật/tắt hệ thống cảnh báo.
   - Phân cấp khoảng cách an toàn:
     - $S > 30\text{ cm}$ (Vùng an toàn): LED D3 tắt hoàn toàn.
     - $10\text{ cm} \le S \le 30\text{ cm}$ (Vùng cảnh giác): Điều khiển LED D3 nhấp nháy với tần số tỷ lệ nghịch với khoảng cách (càng gần vật cản, LED chớp càng nhanh).
     - $S < 10\text{ cm}$ (Vùng nguy hiểm): LED D3 sáng liên tục báo động va chạm khẩn cấp.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Cấu hình Input Capture & Time-Base** | Thiết lập đúng $PSC = 83$ ($1\text{ }\mu\text{s/tick}$), $ARR = 65535$, kích hoạt bộ lọc số $IC1F = 3$ và định tuyến đúng PC6 sang AF2 | Cấu hình được Timer nhưng tính sai Prescaler làm nhịp đếm bị lệch sai số | Không cấu hình được Input Capture, Timer không chạy |
| **Giao tiếp HC-SR04 & Đổi cực tính** | Phát đúng xung Trig $\ge 10\text{ }\mu\text{s}$, đổi cực tính linh hoạt Sườn lên $\rightarrow$ Sườn xuống trong ISR mượt mà, tính đúng khoảng cách qua hệ số 58 | Đo được khoảng cách nhưng bị gián đoạn hoặc xử lý tràn số 16-bit chưa chuẩn | Không đọc được xung Echo, hàm callback/ISR không kích hoạt |
| **Khớp phần cứng F4VE & An toàn điện** | Đấu nối đúng cầu phân áp $1\text{ k}\Omega / 2\text{ k}\Omega$ bảo vệ chân PC6, LED D3 PA7 cảnh báo chính xác $< 10\text{ cm}$ | Quên lắp cầu phân áp (nối thẳng 5V) hoặc điều khiển ngược pha LED D3 Onboard | Đấu nối sai chân, gây chập nguồn hoặc treo vi điều khiển |
| **Hiểu bản chất kỹ thuật** | Giải thích rõ cơ chế chốt thanh ghi CCR1, thuật toán trừ số không dấu, vai trò bộ lọc số và giới hạn vật lý của cảm biến | Viết được mã lệnh theo mẫu nhưng chưa giải thích được bản chất đổi cực tính hoặc công thức quy đổi | Không nắm được nguyên lý hoạt động của Input Capture |

---

> **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 9](../Ly_Thuyet/Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md) | [← Lab 08A (PWM LED & Servo)](Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md) | [Chương 10: Tích hợp Kiến thức & Kỹ thuật Debugger →](../Ly_Thuyet/Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md)

---
**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_09a #input_capture #hc_sr04 #timer #ultrasonic #bare_metal #hal #stm32f407vet6 #f4ve #oscilloscope
