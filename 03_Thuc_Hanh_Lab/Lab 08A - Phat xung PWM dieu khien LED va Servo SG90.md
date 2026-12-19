> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 08 - Điều chế độ rộng xung PWM và Ứng dụng|📖 Lý thuyết Chương 8]] | [[Lab 07B - Dem su kien ngoai Counter Event dung Timer|← Lab 07B (Timer Counter Event)]] | [[Lab 09A - Input Capture do tan so chu ky va Duty Cycle|Bài tiếp: Lab 09A (Input Capture HC-SR04) →]]

---

# Bài Thực hành Lab 08A: Điều chế độ rộng xung PWM — Fade LED và Động cơ Servo

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Thời lượng thực hành:** 2 tiết (90 phút).
> - **Hình thức thực hiện:** Thực hành trên Kit vi điều khiển STM32F407VET6 (F4VE).
> - **Điều kiện tiên quyết:**
>   - Đã học Chương 08: Điều chế độ rộng xung (PWM) và Ứng dụng (Mục 8.2, 8.3 & 8.4).
>   - Đã hoàn thành Lab 07A: Định thời Timer tạo ngắt chu kỳ 1 giây.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát chế độ **Điều chế độ rộng xung (Pulse Width Modulation — PWM Mode 1)** trên vi điều khiển STM32F407VET6 thông qua bộ định thời đa năng TIM3 ($16\text{-bit}$). Nội dung thực hành gồm thiết kế và lập trình hai ứng dụng điều khiển công suất và cơ cấu chấp hành:
> 1. **Hiệu ứng đèn LED thở (Fade LED / Breathing Light):** Phát xung PWM trên chân Onboard **PA6 (LED D1 — Active-Low)**, biến thiên Duty Cycle từ $0\%$ đến $100\%$ theo dốc tuyến tính để tạo cảm giác sáng/tối mượt mà không cần gắn thêm linh kiện ngoài.
> 2. **Điều khiển góc quay động cơ RC Servo SG90:** Thiết kế xung PWM tần số chuẩn công nghiệp $50\text{ Hz}$ (chu kỳ $20\text{ ms}$) trên chân **PC7 (TIM3_CH2)** (tách khỏi LED D3 tại PA7 để tránh sụt áp và nhấp nháy đèn ngoài ý muốn). Điều chế độ rộng xung dương $T_{\text{on}}$ từ $1.0\text{ ms}$ đến $2.0\text{ ms}$ tương ứng với dải góc quay $0^\circ \rightarrow 180^\circ$. Kết hợp nút nhấn Onboard **WK_UP (PA0)** để chuyển đổi góc quay theo từng nấc.
> 
> Triển khai bằng hai phương pháp: **Bare-metal CMSIS** (can thiệp trực tiếp các thanh ghi `RCC`, `GPIOx_MODER`, `GPIOx_AFR`, `TIMx_CCMR1`, `TIMx_CCER`, `TIMx_CCRx`, `TIMx_CR1`) và **Thư viện chuẩn HAL** kết hợp STM32CubeMX, cập nhật Duty Cycle thời gian thực bằng macro `__HAL_TIM_SET_COMPARE()`. Phân tích dạng sóng trên máy hiện sóng Oscilloscope.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. **Làm chủ nguyên lý tạo xung PWM phần cứng:** Giải thích cặn kẽ cơ chế so sánh liên tục giữa thanh ghi bộ đếm `TIMx_CNT` và thanh ghi so sánh `TIMx_CCRx` trong chế độ PWM Mode 1 và PWM Mode 2.
> 2. **Thiết kế chính xác tần số và độ phân giải PWM:** Tính toán bộ chia tần $PSC = 83$ và giới hạn đếm $ARR = 19999$ từ xung nhịp $F_{\text{TIMCLK}} = 84\text{ MHz}$ để tạo ra tần số chuẩn $50\text{ Hz}$ ($20\text{ ms}$) cho Servo RC với độ phân giải $1\text{ }\mu\text{s/tick}$.
> 3. **Nắm vững mối quan hệ giữa cực tính phần cứng (CC1P = 1) và mạch đèn LED Active-Low trên kit STM32F407VET6.**
> 4. **Hiểu cơ chế đệm Preload:** Giải thích tại sao bắt buộc phải kích hoạt bit `ARPE` trên `CR1` và `OCxPE` trên `CCMR1` để bảo vệ tải công suất và động cơ không bị giật xung dị thường khi thay đổi Duty Cycle lúc runtime.
> 5. **Lập trình Bare-metal CMSIS thành thạo:** Định tuyến chân PA6 sang `AF2` (`TIM3_CH1`) và PC7 sang `AF2` (`TIM3_CH2`), cấu hình thanh ghi `CCMR1`, `CCER`, và trực tiếp cập nhật thanh ghi `CCR1`, `CCR2`.
> 6. **Lập trình chuyên nghiệp với thư viện HAL:** Sử dụng các hàm `HAL_TIM_PWM_Init()`, `HAL_TIM_PWM_ConfigChannel()`, `HAL_TIM_PWM_Start()` và macro tối ưu `__HAL_TIM_SET_COMPARE()`.
> 7. **Làm chủ giao thức điều khiển động cơ Servo RC:** Nắm vững đặc tính xung chuẩn: Chu kỳ $20\text{ ms}$ ($50\text{ Hz}$), độ rộng xung $1.0\text{ ms}$ ứng với góc $0^\circ$, $1.5\text{ ms}$ ứng với $90^\circ$, và $2.0\text{ ms}$ ứng với $180^\circ$. Xây dựng thuật toán nội suy tuyến tính quy đổi từ góc độ vật lý ($0^\circ - 180^\circ$) sang giá trị số nguyên nạp vào thanh ghi so sánh phần cứng.
> 8. **Kỹ năng đo đạc và kiểm thử thực nghiệm:** Đo kiểm chu kỳ, tần số và độ rộng xung trên Oscilloscope; quan sát đèn LED D1 thở mượt mà và kiểm tra góc quay thực tế của cánh tay Servo.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn nút WK_UP (PA0 Pin 23), LED D1 (PA6 Pin 31) |
| 2 | Động cơ Servo mini | Động cơ RC Servo SG90 (hoặc MG996R) | 01 | Điện áp hoạt động: $4.8\text{ V} - 6.0\text{ V}$ |
| 3 | Nguồn điện ngoài | Nguồn adapter hoặc nguồn DC $5\text{ V}$ (dòng $\ge 1\text{ A}$) | 01 | Cấp nguồn động lực cho Servo |
| 4 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Cáp nạp SWD nối Header P1 |
| 5 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số 2 kênh (băng thông $\ge 20\text{ MHz}$) | 01 | Đo kiểm dạng sóng xung PWM trên PA6 và PC7 |
| 6 | Dây cáp nối thí nghiệm | Cáp bus đực - cái, cáp Micro-USB | 01 bộ | Nối dây tín hiệu và tiếp địa |
| 7 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt driver ST-Link USB |

### 1.2 Sơ đồ kết nối phần cứng và phân định chân

> [!IMPORTANT] **Giải pháp kỹ thuật tách kênh Servo khỏi chân LED D3 (D3 - PA7):**
> Trên kit STM32F407VET6, chân **PA7** được nối cố định với đèn LED D3 (D3 Onboard). Nếu dùng PA7 xuất xung Servo, LED D3 sẽ chớp liên tục và làm sụt áp trên đường tín hiệu điều khiển. Do đó, giải pháp kỹ thuật là định tuyến Kênh 2 của TIM3 sang chân **PC7 (Pin 64 LQFP100 — TIM3_CH2, AF2)** nằm trên hàng rào header mở rộng. Chân PC7 hoàn toàn độc lập, đảm bảo tín hiệu xung vuông xuất ra nguyên vẹn!

| Ngoại vi kết nối | Chân STM32 | Chức năng Timer | Cấu hình GPIO | Ghi chú kỹ thuật |
|:---|:---|:---|:---|:---|
| **LED D1 Onboard (D1)** | **PA6 (Pin 31)** | `TIM3_CH1` | Alternate Function `AF2` | Active-Low, điều chế độ sáng Fade trực tiếp trên kit |
| **Dây tín hiệu Servo SG90** | **PC7 (Pin 64)** | `TIM3_CH2` | Alternate Function `AF2` | Nối dây tín hiệu màu **Cam** (hoặc Vàng) của Servo SG90 |
| **Nút bấm WK_UP Onboard** | **PA0 (Pin 23)** | GPIO Input | Input Pull-down | Nút Onboard, bấm đổi góc quay $0^\circ \rightarrow 90^\circ \rightarrow 180^\circ$ |
| **Nguồn cấp Servo (VCC)** | **Cọc 5V Ngoài** | Nguồn động lực | Điện áp $5\text{ V}$ | Dây màu **Đỏ** của Servo (dòng tối thiểu $1\text{ A}$) |
| **Mass chung (GND)** | **GND Kit** | Mass hệ thống | Tiếp địa chung | Dây màu **Nâu** (hoặc Đen) — **Bắt buộc nối chung Mass** |

```text
                       KIT STM32F407VET6 (F4VE)
                     ┌───────────────────────────┐
     [Nút WK_UP Onb] ──► PA0 (Pin 23 - GPIO In)  │
                     │                           │
                     │   PA6 (Pin 31 - LED D1)   ├──► [Active-Low] Fade LED breathing (TIM3_CH1)
                     │                           │
     [Servo Tín hiệu]◄───┤   PC7 (Pin 64 - Header)   ├──► Xung PWM 50 Hz điều khiển góc (TIM3_CH2)
     (Dây Cam / Vàng)│                           │
                     │   GND (Cọc Mass Kit)      ├──► Nối chung Mass với cực âm nguồn 5V ngoài!
                     └───────────────────────────┘
```

> [!WARNING] **CẢNH BÁO AN TOÀN NGUỒN ĐIỆN CHO ĐỘNG CƠ SERVO:**
> 1. **Tuyệt đối không cấp nguồn cho Servo từ chân 3.3V của vi điều khiển:** Động cơ khi khởi động hoặc đổi chiều có thể tiêu thụ dòng đỉnh tức thời $500\text{ mA} - 1\text{ A}$, làm sụt áp nguồn lõi MCU gây reset chip liên tục hoặc cháy vi mạch ổn áp ASM1117-3.3V.
> 2. **Hạn chế dùng chân 5V lấy trực tiếp từ cổng USB máy tính:** Cổng USB máy tính thường chỉ chịu tải $500\text{ mA}$. Nếu servo bị kẹt cơ khí, dòng tăng vọt có thể kích hoạt mạch bảo vệ ngắt cổng USB của máy tính.
> 3. **Khuyến nghị chuẩn:** Dùng nguồn adapter 5V DC rời (hoặc module nguồn ngoài) để nuôi dây Đỏ của Servo, và **bắt buộc nối chung cực âm GND** của nguồn rời với chân GND của kit STM32F407VET6.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI (RM0090)

### 2.1 Xung nhịp Timer trên Bus APB1

Xung nhịp cấp cho khối Time-Base của TIM3 nằm trên bus APB1. Với cấu hình hệ thống chuẩn HSE $8\text{ MHz}$ ($\text{SYSCLK} = 168\text{ MHz}$, $\text{PCLK1} = 42\text{ MHz}$), mạch nhân đôi tần số tự động nâng xung nhịp Timer lên:
$$F_{\text{TIMCLK(APB1)}} = 2 \times 42\text{ MHz} = 84\text{ MHz}$$

### 2.2 Sơ đồ khối kênh so sánh ngõ ra và tầng xuất xung (RM0090 Figure 160 & 161)

![Mạch chính Kênh 1 So sánh Bắt giữ RM0090|80%](../images/lab08a/fig_160_capture_compare_channel1_main_circuit.png)

*Hình 8A.1: Sơ đồ mạch chính Kênh so sánh/Bắt giữ Channel 1 với tầng đệm Preload CCR1 và mạch so sánh với bộ đếm CNT (Trích xuất từ RM0090 Figure 160).*

![Tầng xuất ngõ ra Capture Compare RM0090|80%](../images/lab08a/fig_161_output_stage_capture_compare.png)

*Hình 8A.2: Tầng xuất tín hiệu ngõ ra so sánh (Output stage) điều khiển bit cho phép xuất CC1E và bit đảo cực tính CC1P (Trích xuất từ RM0090 Figure 161).*

### 2.3 Giản đồ thời gian phát xung PWM (RM0090 Figure 164 & 165)

![Dạng sóng xung PWM Edge aligned RM0090|80%](../images/lab08a/fig_164_edge_aligned_pwm_waveforms.png)

*Hình 8A.3: Dạng sóng PWM căn lề cạnh (Edge-aligned PWM waveforms) với ARR = 8 trong PWM Mode 1 và PWM Mode 2 tương ứng cực tính CC1P (Trích xuất từ RM0090 Figure 164).*

![Dạng sóng xung PWM Center aligned RM0090|80%](../images/lab08a/fig_165_center_aligned_pwm_waveforms.png)

*Hình 8A.4: Dạng sóng PWM căn lề giữa (Center-aligned PWM waveforms) giảm thiểu sóng hài nhiễu điện từ trong điều khiển động cơ (Trích xuất từ RM0090 Figure 165).*

### 2.4 Nguyên lý tạo xung PWM Mode 1 và Đặc tính LED Active-Low

Trong chế độ **PWM Mode 1** đếm lên (Upcounting):
- Khi bộ đếm $\text{CNT} < \text{CCRx}$: Tín hiệu nội $OCxREF = 1$ (Mức tích cực).
- Khi bộ đếm $\text{CNT} \ge \text{CCRx}$: Tín hiệu nội $OCxREF = 0$ (Mức không tích cực).

> [!NOTE] **Cấu hình cực tính cho LED D1 (PA6) Active-Low:**
> LED D1 trên kit được mắc kiểu **Active-Low** (Cathode nối vào PA6, Anode nối lên nguồn $3.3\text{ V}$). Do đó, mức 0V làm LED sáng và mức 3.3V làm LED tắt.
> Bật bit cực tính **`CC1P = 1`** (Active Low) trong thanh ghi `TIM3_CCER`:
> - Giai đoạn tích cực ($CNT < CCR1$): Chân PA6 xuất mức **LOW (0V) $\rightarrow$ LED sáng**.
> - Giai đoạn không tích cực ($CNT \ge CCR1$): Chân PA6 xuất mức **HIGH (3.3V) $\rightarrow$ LED tắt**.
> - Kết quả: Khi tăng giá trị $CCR1$ từ $0 \rightarrow ARR$, độ sáng của LED D1 tăng tuyến tính từ $0\% \rightarrow 100\%$, đồng pha hoàn toàn với mã lệnh.

### 2.5 Tính toán tham số xung nhịp TIM3 ($f_{\text{PWM}} = 50\text{ Hz}$)

Để điều khiển động cơ RC Servo SG90 đồng thời tạo hiệu ứng Fade cho LED:
- **Chu kỳ yêu cầu:** $T_{\text{PWM}} = 20\text{ ms} = 20\,000\text{ }\mu\text{s} \Longrightarrow f_{\text{PWM}} = 50\text{ Hz}$.
- **Thiết kế nhịp đếm $1\text{ }\mu\text{s}$:**
  $$PSC = \frac{F_{\text{TIMCLK}}}{1\text{ MHz}} - 1 = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 84 - 1 = 83$$
- **Thiết kế chu kỳ đếm ARR:**
  $$ARR = \frac{T_{\text{PWM}}}{1\text{ }\mu\text{s}} - 1 = \frac{20\,000\text{ }\mu\text{s}}{1\text{ }\mu\text{s}} - 1 = 19\,999$$
- **Quan hệ giữa góc quay Servo SG90 và giá trị thanh ghi CCR2 (chân PC7):**
  - **Góc $0^\circ$:** $T_{\text{on}} = 1.0\text{ ms} = 1000\text{ }\mu\text{s} \Longrightarrow CCR2 = 1000$
  - **Góc $90^\circ$ (Chính giữa):** $T_{\text{on}} = 1.5\text{ ms} = 1500\text{ }\mu\text{s} \Longrightarrow CCR2 = 1500$
  - **Góc $180^\circ$:** $T_{\text{on}} = 2.0\text{ ms} = 2000\text{ }\mu\text{s} \Longrightarrow CCR2 = 2000$
- **Công thức nội suy tuyến tính:**
  $$CCR2 = 1000 + \frac{\text{Góc}(^\circ) \times 1000}{180}$$

---

## 3. THỰC HÀNH PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

Trong chương trình Bare-metal:
- **Kênh 1 (PA6 — LED D1 Onboard):** Cấu hình `CC1P = 1` (Active Low) để điều khiển độ sáng LED D1 tăng giảm mượt mà.
- **Kênh 2 (PC7 — Servo SG90):** Cấu hình `CC2P = 0` (Active High) để phát xung dương chuẩn $1.0 - 2.0\text{ ms}$.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 08A – PHẦN 1: BARE-METAL CMSIS
 * Ngoại vi: TIM3 (PWM Mode 1, 50 Hz)
 * Kênh 1 (PA6): Fade LED D1 Onboard (Active-Low, CC1P = 1)
 * Kênh 2 (PC7): Điều khiển góc quay Servo SG90 (Active-High, CC2P = 0)
 * Kit: STM32F407VET6 (F4VE)
 * ============================================================================== */

#include "stm32f4xx.h"

/**
 * @brief Khởi tạo GPIO PA6 (TIM3_CH1) và PC7 (TIM3_CH2) ở chế độ Alternate Function AF2
 */
void PWM_GPIO_Init(void) {
    /* 1. Cấp xung nhịp cho Port A và Port C */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOCEN;

    /* 2. Cấu hình PA6 sang Alternate Function (MODER = 10b) */
    GPIOA->MODER &= ~(3U << (6 * 2));
    GPIOA->MODER |=  (2U << (6 * 2));
    GPIOA->OSPEEDR |= (3U << (6 * 2)); // Tốc độ cao
    GPIOA->PUPDR &= ~(3U << (6 * 2));   // No pull

    /* Định tuyến PA6 tới AF2 (TIM3_CH1) qua AFR[0] bit [27:24] */
    GPIOA->AFR[0] &= ~(0xFU << (6 * 4));
    GPIOA->AFR[0] |=  (2U << (6 * 4));   // AF2 = 0010b

    /* 3. Cấu hình PC7 sang Alternate Function (MODER = 10b) */
    GPIOC->MODER &= ~(3U << (7 * 2));
    GPIOC->MODER |=  (2U << (7 * 2));
    GPIOC->OSPEEDR |= (3U << (7 * 2)); // Tốc độ cao
    GPIOC->PUPDR &= ~(3U << (7 * 2));   // No pull

    /* Định tuyến PC7 tới AF2 (TIM3_CH2) qua AFR[0] bit [31:28] */
    GPIOC->AFR[0] &= ~(0xFU << (7 * 4));
    GPIOC->AFR[0] |=  (2U << (7 * 4));   // AF2 = 0010b
}

/**
 * @brief Khởi tạo TIM3 ở chế độ PWM Mode 1 phát xung 50 Hz (Chu kỳ 20 ms)
 */
void TIM3_PWM_Init(void) {
    /* 1. Cấp xung nhịp cho ngoại vi TIM3 (Bus APB1: 84 MHz) */
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;

    /* 2. Thiết lập khối Time-Base Unit: Chu kỳ 20 ms (50 Hz), 1 tick = 1 us */
    TIM3->PSC = 84 - 1;               // PSC = 83 -> f_CK_CNT = 1 MHz (1 us)
    TIM3->ARR = 20000 - 1;            // ARR = 19999 -> T_PWM = 20,000 us = 20 ms

    /* 3. Cấu hình Kênh 1 (PA6) và Kênh 2 (PC7) sang PWM Mode 1 */
    // Kênh 1: Output, PWM Mode 1 (OC1M = 110b), Bật Preload (OC1PE = 1)
    TIM3->CCMR1 &= ~TIM_CCMR1_CC1S;
    TIM3->CCMR1 &= ~TIM_CCMR1_OC1M;
    TIM3->CCMR1 |=  (6U << TIM_CCMR1_OC1M_Pos);
    TIM3->CCMR1 |=  TIM_CCMR1_OC1PE;

    // Kênh 2: Output, PWM Mode 1 (OC2M = 110b), Bật Preload (OC2PE = 1)
    TIM3->CCMR1 &= ~TIM_CCMR1_CC2S;
    TIM3->CCMR1 &= ~TIM_CCMR1_OC2M;
    TIM3->CCMR1 |=  (6U << TIM_CCMR1_OC2M_Pos);
    TIM3->CCMR1 |=  TIM_CCMR1_OC2PE;

    /* 4. Cấu hình cực tính và kích hoạt ngõ ra:
       - Kênh 1 (PA6 LED D1): Cực tính Active-Low (CC1P = 1) vì LED D1 trên kit tích cực mức 0!
       - Kênh 2 (PC7 Servo): Cực tính Active-High (CC2P = 0) xuất xung dương điều khiển servo. */
    TIM3->CCER |= TIM_CCER_CC1P;                     // CC1P = 1: Active-Low cho LED D1
    TIM3->CCER &= ~TIM_CCER_CC2P;                    // CC2P = 0: Active-High cho Servo
    TIM3->CCER |= (TIM_CCER_CC1E | TIM_CCER_CC2E);   // Bật xuất ngõ ra cả 2 kênh

    /* 5. Thiết lập giá trị ban đầu cho thanh ghi so sánh */
    TIM3->CCR1 = 0;                   // Độ sáng LED ban đầu = 0%
    TIM3->CCR2 = 1500;                // Servo đưa về vị trí trung tâm 90 độ (1.5 ms)

    /* 6. Bật đệm Preload cho ARR và kích hoạt bộ đếm */
    TIM3->CR1 |= TIM_CR1_ARPE;        // Bật Auto-reload Preload
    TIM3->EGR = TIM_EGR_UG;           // Tạo UEV để nạp PSC, ARR, CCRx sang thanh ghi Shadow
    TIM3->CR1 |= TIM_CR1_CEN;         // Kích hoạt Timer chạy
}

/**
 * @brief Hàm nội suy đặt góc quay Servo SG90 (0 - 180 độ)
 */
void Servo_SetAngle_BareMetal(uint8_t angle) {
    if (angle > 180) angle = 180;
    /* Nội suy tuyến tính: 0 độ -> 1000 us; 180 độ -> 2000 us */
    uint32_t pulse = 1000U + ((uint32_t)angle * 1000U) / 180U;
    TIM3->CCR2 = pulse;
}

/**
 * @brief Hàm trễ phần mềm đơn giản
 */
void Delay_Soft_ms(uint32_t ms) {
    for (volatile uint32_t i = 0; i < ms * 16800; i++) {
        __NOP();
    }
}

int main(void) {
    PWM_GPIO_Init();
    TIM3_PWM_Init();

    uint16_t led_duty = 0;
    int16_t step = 200;
    uint8_t servo_angle = 0;
    int8_t angle_step = 15;

    while (1) {
        /* 1. Hiệu ứng thở LED D1 trên chân PA6 (Active-Low, CC1P = 1) */
        TIM3->CCR1 = led_duty;
        led_duty += step;
        if (led_duty >= 20000) {
            led_duty = 20000;
            step = -200; // Đổi chiều tối dần
        } else if (led_duty <= 0) {
            led_duty = 0;
            step = 200;  // Đổi chiều sáng dần
        }

        /* 2. Quét góc quay Servo trên chân PC7 */
        Servo_SetAngle_BareMetal(servo_angle);
        servo_angle += angle_step;
        if (servo_angle >= 180) {
            servo_angle = 180;
            angle_step = -15; // Đổi chiều quay về
        } else if (servo_angle <= 0) {
            servo_angle = 0;
            angle_step = 15;  // Đổi chiều quay tiến
        }

        Delay_Soft_ms(30); // Cập nhật mượt mà
    }
}
```

---

## 4. THỰC HÀNH PHẦN 2: LẬP TRÌNH VỚI STM32CUBEMX VÀ HAL

### 4.1 Các bước cấu hình trên STM32CubeMX

1. **Cấu hình xung nhịp Clock hệ thống:**
   - Thạch anh ngoài HSE $8\text{ MHz}$, PLL $M=4, N=168, P=2 \rightarrow \text{SYSCLK} = 168\text{ MHz}$, $\text{APB1} = 42\text{ MHz} \rightarrow F_{\text{TIMCLK}} = 84\text{ MHz}$.
2. **Cấu hình ngoại vi TIM3 cho LED D1 và Servo SG90:**
   - Mở `Timers` $\rightarrow$ Chọn `TIM3`.
   - `Channel 1`: Chọn `PWM Generation CH1` (định tuyến vào chân `PA6`).
   - `Channel 2`: Chọn `PWM Generation CH2` (nhấp chọn chân `PC7` trên chip view $\rightarrow$ gán chức năng `TIM3_CH2`).
   - Trong tab **Parameter Settings**:
     - `Prescaler (PSC)`: `83` ($84 - 1 \rightarrow 1\text{ }\mu\text{s}/\text{tick}$)
     - `Counter Period (ARR)`: `19999` ($20000 - 1 \rightarrow 20\text{ ms} / 50\text{ Hz}$)
     - `Internal Clock Division`: `No Division`
     - **PWM Generation Channel 1 (PA6 — LED D1):**
       - `Pulse`: `0`
       - `CH Polarity`: `Low` (Tương ứng `CC1P = 1` cho LED Active-Low trên kit)
     - **PWM Generation Channel 2 (PC7 — Servo):**
       - `Pulse`: `1500` (Góc ban đầu $90^\circ$)
       - `CH Polarity`: `High` (Xung dương tiêu chuẩn cho Servo)
3. **Cấu hình nút bấm PA0 (WK_UP):**
   - Đặt chân `PA0` làm `GPIO_Input` với chế độ `Pull-down`.

### 4.2 Mã nguồn hoàn chỉnh trong Keil C (Thư viện chuẩn HAL)

Trong file `main.c`:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
/* USER CODE END Includes */

/* USER CODE BEGIN PV */
extern TIM_HandleTypeDef htim3;
/* USER CODE END PV */

/* USER CODE BEGIN 0 */
/**
 * @brief Đặt góc quay động cơ Servo SG90 qua thư viện HAL
 * @param angle: Góc từ 0 đến 180 độ
 */
void Servo_SetAngle_HAL(uint8_t angle) {
    if (angle > 180) angle = 180;

    /* Nội suy: 0 độ -> 1000 us; 180 độ -> 2000 us (ARR = 19999) */
    uint32_t pulse = 1000U + ((uint32_t)angle * 1000U) / 180U;

    /* Cập nhật thanh ghi CCR2 tức thời bằng Macro HAL (Kênh 2 trên PC7) */
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, pulse);
}

/**
 * @brief Đặt độ sáng LED D1 theo tỷ lệ phần trăm (0 - 100%)
 * @param percent: Tỷ lệ phần trăm công suất (0 - 100)
 */
void LED_D1_SetBrightness_HAL(uint8_t percent) {
    if (percent > 100) percent = 100;

    /* Quy đổi sang dải đếm của TIM3 (ARR = 19999) */
    uint32_t pulse = ((uint32_t)percent * 19999U) / 100U;

    /* Cập nhật thanh ghi CCR1 của TIM3 (Kênh 1 trên PA6) */
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, pulse);
}
/* USER CODE END 0 */

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_TIM3_Init();

    /* USER CODE BEGIN 2 */
    /* 1. Khởi động phát xung PWM trên Kênh 1 (PA6) và Kênh 2 (PC7) */
    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_2);

    /* Đưa Servo về góc ban đầu 0 độ */
    Servo_SetAngle_HAL(0);
    HAL_Delay(500);
    /* USER CODE END 2 */

    uint8_t brightness = 0;
    int8_t fade_dir = 1;
    uint8_t servo_target_angle = 0;
    uint32_t last_servo_update = 0;

    while (1) {
        /* Tác vụ 1: Điều khiển Fade LED D1 trên kit mượt mà mỗi 15 ms */
        LED_D1_SetBrightness_HAL(brightness);
        brightness += fade_dir;
        if (brightness >= 100) {
            brightness = 100;
            fade_dir = -1; // Đổi chiều tối dần
        } else if (brightness == 0) {
            fade_dir = 1;  // Đổi chiều sáng dần
        }
        HAL_Delay(15);

        /* Tác vụ 2: Đảo góc quay Servo mỗi 1.5 giây (0 độ -> 90 độ -> 180 độ) */
        if (HAL_GetTick() - last_servo_update >= 1500) {
            last_servo_update = HAL_GetTick();

            if (servo_target_angle == 0) {
                servo_target_angle = 90;
            } else if (servo_target_angle == 90) {
                servo_target_angle = 180;
            } else {
                servo_target_angle = 0;
            }

            Servo_SetAngle_HAL(servo_target_angle);
        }
    }
}
```

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Kết quả đo kiểm mong đợi trên Oscilloscope 2 kênh

Kết nối đầu đo que CH1 vào chân **PA6** (LED D1) và que CH2 vào chân **PC7** (Servo SG90), đầu kẹp mass nối vào **GND** của kit:

```text
               KẾT QUẢ ĐO KIỂM MONG ĐỢI TRÊN MÁY HIỆN SÓNG (OSCILLOSCOPE)
  CH1 (PA6 - LED D1): Tần số f = 50 Hz (T = 20 ms), Mức LOW kéo dài khi tăng độ sáng (Active-Low)
   3.3V ──┐       ┌───────────────────────┐       ┌───────────────────────
    0V  ──┴───────┘ (Duty LOW thay đổi)   └───────┘
          ◄─TLOW─►

  CH2 (PC7 - Servo): Tần số f = 50 Hz (T = 20 ms), Xung dương Ton thay đổi từ 1.0 ms đến 2.0 ms
   3.3V ──┌─────┐                         ┌─────┐
    0V  ──┘     └─────────────────────────┘     └─────────────────────────
          ◄─Ton─► (Ton = 1.0 ms: 0°; Ton = 1.5 ms: 90°; Ton = 2.0 ms: 180°)
          ◄─────────────────── T = 20 ms (50 Hz) ────────────────────────►
```

### 5.2 Bảng kiểm thử đo đạc thực nghiệm

**Bảng 1: Kiểm tra xung điều khiển LED D1 (PA6 — Chu kỳ $20\,000\text{ }\mu\text{s}$)**

| Giá trị CCR1 | Duty lý thuyết | Chu kỳ đo thực tế ($T$) | Tần số đo ($f$) | Độ rộng mức thấp ($T_ {\text{LOW}}$) | Nhận xét độ sáng LED D1 |
|:---:|:---:|:---:|:---:|:---:|:---|
| 2000 | $10\%$ | $20.000\text{ ms}$ | $50.0\text{ Hz}$ | $\approx 2.0\text{ ms}$ | Sáng mờ |
| 10000 | $50\%$ | $20.000\text{ ms}$ | $50.0\text{ Hz}$ | $\approx 10.0\text{ ms}$ | Sáng trung bình |
| 18000 | $90\%$ | $20.000\text{ ms}$ | $50.0\text{ Hz}$ | $\approx 18.0\text{ ms}$ | Sáng mạnh |

**Bảng 2: Kiểm tra xung điều khiển Servo SG90 (PC7 — Chu kỳ $20\,000\text{ }\mu\text{s}$)**

| Góc đặt ($^\circ$) | Giá trị CCR2 nạp | Độ rộng xung lý thuyết | Độ rộng xung thực tế ($T_ {\text{on}}$) | Góc quay vật lý thực tế | Đánh giá sai số |
|:---:|:---:|:---:|:---:|:---:|:---|
| $0^\circ$ | 1000 | $1000\text{ }\mu\text{s}$ ($1.0\text{ ms}$) | ............ | ............ | Cánh tay gạt kịch trái |
| $45^\circ$ | 1250 | $1250\text{ }\mu\text{s}$ ($1.25\text{ ms}$) | ............ | ............ | Lệch $45^\circ$ |
| $90^\circ$ | 1500 | $1500\text{ }\mu\text{s}$ ($1.5\text{ ms}$) | ............ | ............ | Cánh tay gạt thẳng đứng |
| $135^\circ$ | 1750 | $1750\text{ }\mu\text{s}$ ($1.75\text{ ms}$) | ............ | ............ | Lệch $135^\circ$ |
| $180^\circ$ | 2000 | $2000\text{ }\mu\text{s}$ ($2.0\text{ ms}$) | ............ | ............ | Cánh tay gạt kịch phải |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Servo bị giật rung liên tục, vi điều khiển bị reset ngẫu nhiên** | • Lấy nguồn nuôi Servo từ chân 3.3V hoặc từ cổng USB quá tải.<br>• Khi servo khởi động, sụt áp nguồn gây Brown-out Reset (BOR) cho vi điều khiển. | • Tách riêng nguồn nuôi: Cấp nguồn 5V DC rời cho Servo.<br>• Bắt buộc nối chung chân GND của nguồn ngoài với chân GND của kit F4VE. |
| **2. Servo không quay hoặc gạt kịch biên rồi nóng ran** | • Sai tần số PWM (do tính sai PSC/ARR không phải $50\text{ Hz}$).<br>• Giá trị CCR2 vượt ngoài dải $1000 - 2000$ (quá dải giới hạn cơ khí của Servo). | • Đo kiểm tra bằng Oscilloscope: Chu kỳ bắt buộc phải là $20\text{ ms}$.<br>• Giới hạn phần mềm: `if (angle > 180) angle = 180;` để bảo vệ động cơ. |
| **3. Đèn LED D1 (PA6) bị ngược pha sáng (càng tăng CCR thì càng tối)** | • Cấu hình sai cực tính: đặt `CC1P = 0` (Active High) trong khi mạch LED D1 trên kit là Active-Low. | • Bật bit cực tính `CC1P = 1` trong `TIM3_CCER` (hoặc trong CubeMX chọn `CH Polarity: Low`). |
| **4. Không có xung PWM xuất ra tại chân PC7** | • Quên cấp clock cho Port C (`RCC->AHB1ENR \|= RCC_AHB1ENR_GPIOCEN`).<br>• Cấu hình sai mã Alternate Function AF2 trong thanh ghi `GPIOC->AFR[0]`. | • Kiểm tra thanh ghi: `GPIOC->AFR[0]` bit [31:28] phải chứa giá trị 2 (`0010b`). |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

**Câu 1:** Tại sao đối với bài toán điều khiển LED thường chọn tần số $1\text{ kHz}$ khi dùng riêng biệt, nhưng khi ghép chung với Servo SG90 trên cùng Timer TIM3 chọn $50\text{ Hz}$? Mắt người có bị nhấp nháy ở $50\text{ Hz}$ không?  
*Gợi ý trả lời:* Các kênh trên cùng một Timer chia sẻ chung bộ chia tần PSC và giá trị đỉnh ARR, do đó bắt buộc phải có cùng tần số PWM ($50\text{ Hz}$ để đáp ứng chuẩn giao thức điều khiển của Servo SG90). Tần số $50\text{ Hz}$ tương đương 50 khung hình/giây, vượt qua ngưỡng lưu ảnh của mắt người (khoảng $24 - 30\text{ Hz}$), do đó mắt người vẫn cảm nhận được độ sáng biến thiên liên tục mà không thấy chớp giật.

**Câu 2:** Tại sao trên kit STM32F407VET6, đèn LED D1 (PA6) lại cần cấu hình cực tính `CC1P = 1` (Active Low) để khi Duty Cycle tăng thì độ sáng của LED tăng? Nếu đặt `CC1P = 0` thì độ sáng sẽ biến thiên như thế nào?  
*Gợi ý trả lời:* Mạch LED D1 trên kit đấu kiểu Sink (Active-Low): chân PA6 ở mức 0V thì LED sáng, mức 3.3V thì LED tắt. Khi đặt `CC1P = 1`, trong giai đoạn $CNT < CCR1$ ngõ ra PA6 sẽ xuất mức 0V làm LED sáng. Nếu đặt `CC1P = 0`, pha ngõ ra bị nghịch đảo: khi tăng CCR1 thì khoảng thời gian mức 0V bị thu hẹp lại, làm LED càng tăng giá trị thì lại càng tối.

**Câu 3:** Vai trò của tầng đệm Preload (Preload Register) đối với thanh ghi so sánh CCRx là gì? Điều gì sẽ xảy ra cho dạng sóng xung nếu ghi trực tiếp giá trị mới vào CCRx mà không qua đệm Preload?  
*Gợi ý trả lời:* Tầng đệm Preload giữ giá trị mới và chỉ nạp vào thanh ghi thực thi Shadow khi xảy ra sự kiện tràn chu kỳ (Update Event). Nếu không có đệm Preload (`OCxPE = 0`), khi ghi giá trị mới vào CCRx lúc bộ đếm CNT đang chạy ở giữa chu kỳ, mạch so sánh có thể bỏ lỡ điểm so sánh, dẫn đến hiện tượng xung ngõ ra bị kéo dài bất thường (Glitch), gây giật rung động cơ hoặc làm hỏng thiết bị công suất.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

- **Thử thách 1 (Điều khiển góc quay Servo theo nút nhấn WK_UP trên chân PA0):**  
  Tận dụng nút nhấn Onboard PA0 (WK_UP). Mỗi lần nhấn phím PA0, góc quay Servo tăng thêm đúng $30^\circ$ ($0^\circ \rightarrow 30^\circ \rightarrow 60^\circ \rightarrow \dots \rightarrow 180^\circ$). Khi đạt mốc $180^\circ$, lần nhấn tiếp theo đưa Servo quay mượt mà về lại vị trí xuất phát $0^\circ$.
- **Thử thách 2 (Hệ thống phân loại sản phẩm tự động kết hợp Lab 07B & Lab 08A):**  
  Tích hợp ngoại vi Counter Mode từ Lab 07B đếm số lượng sản phẩm bằng cảm biến ngoài trên chân PA0. Cứ mỗi khi đếm đủ $10$ sản phẩm: Tự động kích hoạt Servo SG90 quay từ $0^\circ$ sang $90^\circ$ để đóng chốt gạt phân loại. Giữ vị trí trong $2\text{ giây}$. Sau đó điều khiển Servo quay về $0^\circ$ để tiếp tục đón đợt hàng tiếp theo.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Cấu hình Time-Base & PWM** | Tính đúng $PSC = 83$, $ARR = 19999$ tạo tần số chuẩn $50\text{ Hz}$, định tuyến đúng PA6 và PC7 sang AF2 | Tần số tạo ra bị lệch so với $50\text{ Hz}$ do tính sai clock | Không tạo được xung PWM, Timer không chạy |
| **Điều khiển Fade LED D1 (PA6)** | Cấu hình đúng cực tính `CC1P = 1`, LED D1 thở mượt mà không bị giật hoặc ngược sáng | LED sáng nhưng bị ngược pha (tăng CCR thì LED tối dần) | LED không sáng hoặc chỉ nhấp nháy on/off |
| **Điều khiển Servo SG90 (PC7)** | Tách độc lập sang chân PC7, nội suy chính xác góc quay $0^\circ - 180^\circ$ tương ứng xung $1.0 - 2.0\text{ ms}$, nối nguồn an toàn | Góc quay bị lệch do công thức nội suy chưa chuẩn | Servo không quay, bị rung giật hoặc cấp nguồn sai làm sụt áp chip |
| **Hiểu nguyên lý** | Giải thích rõ vai trò của tầng đệm Preload (ARPE, OCxPE), phân biệt PWM Mode 1 và cực tính ngõ ra | Chỉ viết được code theo mẫu nhưng không giải thích được cơ chế tầng đệm | Không nắm được nguyên lý điều chế độ rộng xung PWM |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 08 - Điều chế độ rộng xung PWM và Ứng dụng|📖 Lý thuyết Chương 8]] | [[Lab 07B - Dem su kien ngoai Counter Event dung Timer|← Lab 07B (Timer Counter Event)]] | [[Lab 09A - Input Capture do tan so chu ky va Duty Cycle|Bài tiếp: Lab 09A (Input Capture HC-SR04) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_08a #pwm #timer #servo #sg90 #fade_led #bare_metal #hal #stm32f407vet6 #f4ve #oscilloscope
