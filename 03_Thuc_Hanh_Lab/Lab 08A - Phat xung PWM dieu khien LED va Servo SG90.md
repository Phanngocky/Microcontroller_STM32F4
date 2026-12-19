> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 07: Output Compare & PWM](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2007%20(Mới)%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [[Lab 07B - Dem su kien ngoai Counter Event dung Timer|← Lab 07B (Timer Counter Event)]] | [[Lab 09A - Input Capture do tan so chu ky va Duty Cycle|Bài tiếp: Lab 09A (Input Capture) →]]

---

# Bài Thực hành Lab 08A: Điều chế độ rộng xung PWM — Fade LED và Động cơ Servo

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 10** (`Chương 07` – PWM; tiếp nối bài Output Compare Toggle ở **Buổi 9**).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 07 (Mới)** (Output Compare và PWM) và hoàn thành **Lab 07A**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát chế độ **PWM Mode 1** trên **hai bộ Timer độc lập** nhằm đáp ứng đúng yêu cầu tần số riêng của từng tải:
> 1. **`TIM3_CH1` (`PA6`, `AF2`) – Fade LED D1 (Active-Low):** Tạo PWM tần số **`1 kHz`** (`PSC = 83`, `ARR = 999`, `CC1P = 1`), biến thiên Duty Cycle `0% → 100% → 0%` mượt mà, không nhấp nháy.
> 2. **`TIM4_CH1` (`PD12`, `AF2`) – Điều khiển Servo SG90:** Tạo PWM tần số chuẩn **`50 Hz`** (chu kỳ `20 ms`, `PSC = 83`, `ARR = 19 999`, `CC1P = 0`), điều chế độ rộng xung tham khảo `1,0–2,0 ms` *(hiệu chỉnh theo Servo thực tế)*.
>
> *(Lưu ý: Nếu cần giữ chân `PC7` cho Servo khi đang cắm màn hình TFT dùng Port D, có thể chuyển sang `TIM8_CH2` (`PC7`, `AF3`, `TIMCLK = 168 MHz`, `PSC = 167`, `ARR = 19 999`, nhớ bật `TIM8->BDTR |= TIM_BDTR_MOE;`).)*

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

> [!IMPORTANT] **Giải pháp kỹ thuật tách Timer cho LED (`1 kHz`) và Servo (`50 Hz`):**
> Các kênh trên cùng một Timer chia sẻ chung bộ đếm `CNT` và thanh ghi `ARR`, nên không thể vừa phát `1 kHz` cho LED vừa phát `50 Hz` cho Servo trên cùng `TIM3`. Vì vậy bài Lab **tách hai Timer độc lập**: **`TIM3_CH1` (`PA6`)** phát **`1 kHz`** cho LED D1 và **`TIM4_CH1` (`PD12`)** phát **`50 Hz`** cho Servo SG90 *(lưu ý không cắm màn hình TFT khi dùng `PD12`)*.

| Ngoại vi kết nối | Chân STM32 | Chức năng Timer | Cấu hình GPIO | Ghi chú kỹ thuật |
|:---|:---|:---|:---|:---|
| **LED D1 Onboard (D1)** | **PA6 (Pin 31)** | `TIM3_CH1` (`1 kHz`) | Alternate Function `AF2` | Active-Low, điều chế độ sáng Fade trực tiếp trên kit |
| **Dây tín hiệu Servo SG90** | **PD12** | `TIM4_CH1` (`50 Hz`) | Alternate Function `AF2` | Nối dây tín hiệu màu **Cam** (hoặc Vàng) của Servo SG90 |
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

### 2.5 Tính toán tham số cho hai Timer độc lập (`TIM3` 1 kHz & `TIM4` 50 Hz)

1. **`TIM3_CH1` (`PA6`, Fade LED `1 kHz`):**
   - Nhịp đếm $1\text{ }\mu\text{s}$: $PSC = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 83$.
   - Chu kỳ $1\text{ ms}$ ($1\text{ kHz}$): $ARR = 1000 - 1 = 999$; $CCR1 \in [0, 1000]$ (ứng với $0\% \dots 100\%$).
2. **`TIM4_CH1` (`PD12`, Servo SG90 `50 Hz`):**
   - Nhịp đếm $1\text{ }\mu\text{s}$: $PSC = 83$.
   - Chu kỳ $20\text{ ms}$ ($50\text{ Hz}$): $ARR = 20\,000 - 1 = 19\,999$.
   - **Khoảng xung tham khảo cho góc quay Servo:** $1{,}0\text{ ms}$ ($CCR1 = 1000$) $\rightarrow 0^\circ$, $1{,}5\text{ ms}$ ($1500$) $\rightarrow 90^\circ$, $2{,}0\text{ ms}$ ($2000$) $\rightarrow 180^\circ$ *(đây là khoảng xung tham khảo; cần hiệu chỉnh theo Servo thực tế, không mặc định mọi Servo đều quay đúng $0^\circ - 180^\circ$ với đúng $1{,}0 - 2{,}0\text{ ms}$)*.
   $$CCR1_{\text{TIM4}} = 1000 + \frac{\text{Góc}(^\circ) \times 1000}{180}$$

---

## 3. THỰC HÀNH PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

Trong chương trình Bare-metal:
- **Kênh 1 (PA6 — LED D1 Onboard):** Cấu hình `CC1P = 1` (Active Low) để điều khiển độ sáng LED D1 tăng giảm mượt mà.
- **Kênh 2 (PC7 — Servo SG90):** Cấu hình `CC2P = 0` (Active High) để phát xung dương chuẩn $1.0 - 2.0\text{ ms}$.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 08A – PHẦN 1: BARE-METAL CMSIS
 * TIM3_CH1 (PA6, 1 kHz): Fade LED D1 Onboard (Active-Low, CC1P = 1)
 * TIM4_CH1 (PD12, 50 Hz): Điều khiển góc quay Servo SG90 (Active-High, CC1P = 0)
 * Kit: STM32F407VET6 (F4VE)
 * ============================================================================== */

#include "stm32f4xx.h"

void PWM_GPIO_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIODEN;
    (void)RCC->AHB1ENR;

    /* PA6 -> AF2 (TIM3_CH1) */
    GPIOA->MODER  = (GPIOA->MODER  & ~(3U << (6U * 2U))) | (2U << (6U * 2U));
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~(0xFU << (6U * 4U))) | (2U << (6U * 4U));

    /* PD12 -> AF2 (TIM4_CH1) */
    GPIOD->MODER  = (GPIOD->MODER  & ~(3U << (12U * 2U))) | (2U << (12U * 2U));
    GPIOD->AFR[1] = (GPIOD->AFR[1] & ~(0xFU << ((12U - 8U) * 4U))) | (2U << ((12U - 8U) * 4U));
}

void TIM3_LED_PWM_1kHz_Init(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    TIM3->PSC   = 83U;                /* 84 MHz / 84 = 1 MHz (1 us/tick) */
    TIM3->ARR   = 999U;               /* 1000 us -> f_PWM = 1 kHz */
    TIM3->CCMR1 = (6U << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;
    TIM3->CCER  = TIM_CCER_CC1P | TIM_CCER_CC1E;   /* Active-Low cho LED D1 */
    TIM3->CCR1  = 0U;
    TIM3->CR1  |= TIM_CR1_ARPE;
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->CR1  |= TIM_CR1_CEN;
}

void TIM4_Servo_PWM_50Hz_Init(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM4EN;
    TIM4->PSC   = 83U;                /* 84 MHz / 84 = 1 MHz (1 us/tick) */
    TIM4->ARR   = 19999U;             /* 20000 us -> f_PWM = 50 Hz */
    TIM4->CCMR1 = (6U << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;
    TIM4->CCER  = TIM_CCER_CC1E;      /* Active-High cho Servo */
    TIM4->CCR1  = 1500U;              /* Vị trí tham khảo 90 độ */
    TIM4->CR1  |= TIM_CR1_ARPE;
    TIM4->EGR   = TIM_EGR_UG;
    TIM4->CR1  |= TIM_CR1_CEN;
}

void Servo_SetAngle_BareMetal(uint8_t angle) {
    if (angle > 180U) { angle = 180U; }
    TIM4->CCR1 = 1000U + ((uint32_t)angle * 1000U) / 180U;
}

void Delay_Soft_ms(uint32_t ms) {
    for (volatile uint32_t i = 0; i < ms * 16800U; i++) { __NOP(); }
}

int main(void) {
    PWM_GPIO_Init();
    TIM3_LED_PWM_1kHz_Init();
    TIM4_Servo_PWM_50Hz_Init();

    uint16_t led_duty = 0U;
    int16_t  step = 20;
    uint8_t  servo_angle = 0U;
    int8_t   angle_step = 15;

    while (1) {
        TIM3->CCR1 = led_duty;
        led_duty   = (uint16_t)((int32_t)led_duty + step);
        if (led_duty >= 1000U) { led_duty = 1000U; step = -20; }
        else if (led_duty == 0U) { step = 20; }

        Servo_SetAngle_BareMetal(servo_angle);
        if ((int16_t)servo_angle + angle_step >= 180) { servo_angle = 180U; angle_step = -15; }
        else if ((int16_t)servo_angle + angle_step <= 0) { servo_angle = 0U; angle_step = 15; }
        else { servo_angle = (uint8_t)((int16_t)servo_angle + angle_step); }

        Delay_Soft_ms(30U);
    }
}
```

---

## 4. THỰC HÀNH PHẦN 2: LẬP TRÌNH VỚI STM32CUBEMX VÀ HAL

### 4.1 Các bước cấu hình trên STM32CubeMX

1. **Cấu hình xung nhịp Clock hệ thống:**
   - Thạch anh ngoài HSE $8\text{ MHz}$, PLL $M=4, N=168, P=2 \rightarrow \text{SYSCLK} = 168\text{ MHz}$, $\text{APB1} = 42\text{ MHz} \rightarrow F_{\text{TIMCLK}} = 84\text{ MHz}$.
2. **Cấu hình `TIM3` cho LED D1 (`PA6`, `1 kHz`):**
   - `Channel 1 = PWM Generation CH1` (`PA6`), `Prescaler = 83`, `Counter Period = 999`, `Pulse = 0`, `CH Polarity = Low` (`CC1P = 1`).
3. **Cấu hình `TIM4` cho Servo SG90 (`PD12`, `50 Hz`):**
   - `Channel 1 = PWM Generation CH1` (`PD12`), `Prescaler = 83`, `Counter Period = 19999`, `Pulse = 1500`, `CH Polarity = High` (`CC1P = 0`).
4. **Cấu hình nút bấm PA0 (WK_UP):** `GPIO_Input`, `Pull-down`.

### 4.2 Mã nguồn hoàn chỉnh trong Keil C (Thư viện chuẩn HAL)

Trong file `main.c`:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
/* USER CODE END Includes */

/* USER CODE BEGIN PV */
extern TIM_HandleTypeDef htim3;
extern TIM_HandleTypeDef htim4;
/* USER CODE END PV */

/* USER CODE BEGIN 0 */
void Servo_SetAngle_HAL(uint8_t angle) {
    if (angle > 180U) { angle = 180U; }
    uint32_t pulse = 1000U + ((uint32_t)angle * 1000U) / 180U;
    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_1, pulse); /* TIM4_CH1 (PD12) */
}

void LED_D1_SetBrightness_HAL(uint8_t percent) {
    if (percent > 100U) { percent = 100U; }
    uint32_t pulse = ((uint32_t)percent * 1000U) / 100U; /* ARR = 999 -> 100% = 1000 */
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, pulse); /* TIM3_CH1 (PA6) */
}
/* USER CODE END 0 */

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_TIM3_Init();
    MX_TIM4_Init();

    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
    HAL_TIM_PWM_Start(&htim4, TIM_CHANNEL_1);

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

Kết nối đầu đo que CH1 vào chân **PA6** (`TIM3_CH1`, LED D1 `1 kHz`) và que CH2 vào chân **PD12** (`TIM4_CH1`, Servo SG90 `50 Hz`), đầu kẹp mass nối vào **GND** của kit:

```text
               KẾT QUẢ ĐO KIỂM MONG ĐỢI TRÊN MÁY HIỆN SÓNG (OSCILLOSCOPE)
  CH1 (PA6 - LED D1, TIM3_CH1): Tần số f = 1 kHz (T = 1 ms), Mức LOW kéo dài khi tăng độ sáng (Active-Low)
   3.3V ──┐   ┌───────┐   ┌───────┐   ┌───────
    0V  ──┴───┘       └───┘       └───┘       (T = 1 ms = 1000 us)
          ◄TLOW►

  CH2 (PD12 - Servo, TIM4_CH1): Tần số f = 50 Hz (T = 20 ms), Xung dương Ton tham khảo 1.0 - 2.0 ms
   3.3V ──┌─────┐                         ┌─────┐
    0V  ──┘     └─────────────────────────┘     └─────────────────────────
          ◄─Ton─► (Ton = 1.0 ms: 0°; Ton = 1.5 ms: 90°; Ton = 2.0 ms: 180°)
          ◄─────────────────── T = 20 ms (50 Hz) ────────────────────────►
```

### 5.2 Bảng kiểm thử đo đạc thực nghiệm

**Bảng 1: Kiểm tra xung điều khiển LED D1 (`TIM3_CH1` trên PA6 — Chu kỳ $1000\text{ }\mu\text{s} = 1\text{ ms}$, $1\text{ kHz}$)**

| Giá trị `TIM3->CCR1` | Duty lý thuyết | Chu kỳ đo thực tế ($T$) | Tần số đo ($f$) | Độ rộng mức thấp ($T_ {\text{LOW}}$) | Nhận xét độ sáng LED D1 |
|:---:|:---:|:---:|:---:|:---:|:---|
| 100 | $10\%$ | $1{,}000\text{ ms}$ | $1{,}0\text{ kHz}$ | $\approx 100\ \mu\text{s}$ | Sáng mờ |
| 500 | $50\%$ | $1{,}000\text{ ms}$ | $1{,}0\text{ kHz}$ | $\approx 500\ \mu\text{s}$ | Sáng trung bình |
| 900 | $90\%$ | $1{,}000\text{ ms}$ | $1{,}0\text{ kHz}$ | $\approx 900\ \mu\text{s}$ | Sáng mạnh, không nhấp nháy |

**Bảng 2: Kiểm tra xung điều khiển Servo SG90 (`TIM4_CH1` trên PD12 — Chu kỳ $20\,000\text{ }\mu\text{s} = 20\text{ ms}$, $50\text{ Hz}$)**

| Góc tham khảo ($^\circ$) | Giá trị `TIM4->CCR1` nạp | Độ rộng xung lý thuyết | Độ rộng xung thực tế ($T_ {\text{on}}$) | Góc quay vật lý thực tế *(hiệu chỉnh theo Servo)* | Đánh giá sai số |
|:---:|:---:|:---:|:---:|:---:|:---|
| $0^\circ$ | 1000 | $1000\text{ }\mu\text{s}$ ($1.0\text{ ms}$) | ............ | ............ | Gần biên trái |
| $45^\circ$ | 1250 | $1250\text{ }\mu\text{s}$ ($1.25\text{ ms}$) | ............ | ............ | Lệch $\approx 45^\circ$ |
| $90^\circ$ | 1500 | $1500\text{ }\mu\text{s}$ ($1.5\text{ ms}$) | ............ | ............ | Vị trí trung tâm |
| $135^\circ$ | 1750 | $1750\text{ }\mu\text{s}$ ($1.75\text{ ms}$) | ............ | ............ | Lệch $\approx 135^\circ$ |
| $180^\circ$ | 2000 | $2000\text{ }\mu\text{s}$ ($2.0\text{ ms}$) | ............ | ............ | Gần biên phải |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Servo bị giật rung liên tục, vi điều khiển bị reset ngẫu nhiên** | • Lấy nguồn nuôi Servo từ chân 3.3V hoặc từ cổng USB quá tải.<br>• Khi servo khởi động, sụt áp nguồn gây Brown-out Reset (BOR) cho vi điều khiển. | • Tách riêng nguồn nuôi: Cấp nguồn 5V DC rời cho Servo.<br>• Bắt buộc nối chung chân GND của nguồn ngoài với chân GND của kit F4VE. |
| **2. Servo không quay hoặc gạt kịch biên rồi nóng ran** | • Sai tần số PWM (do tính sai PSC/ARR không phải $50\text{ Hz}$).<br>• Giá trị `TIM4->CCR1` vượt ngoài dải xung thực tế của Servo. | • Đo kiểm tra bằng Oscilloscope: Chu kỳ trên `PD12` bắt buộc phải là $20\text{ ms}$.<br>• Giới hạn phần mềm và hiệu chỉnh dải xung theo Servo thực tế. |
| **3. Đèn LED D1 (PA6) bị ngược pha sáng (càng tăng CCR thì càng tối)** | • Cấu hình sai cực tính: đặt `CC1P = 0` (Active High) trong khi mạch LED D1 trên kit là Active-Low. | • Bật bit cực tính `CC1P = 1` trong `TIM3_CCER` (hoặc trong CubeMX chọn `CH Polarity: Low`). |
| **4. Không có xung PWM xuất ra tại chân PD12** | • Quên cấp clock cho Port D (`RCC->AHB1ENR \|= RCC_AHB1ENR_GPIODEN`) hoặc `TIM4`.<br>• Cấu hình sai mã `AF2` trong `GPIOD->AFR[1]`.<br>• Cắm đồng thời màn hình TFT gây xung đột bus FSMC. | • Kiểm tra `GPIOD->AFR[1]` bit `[19:16]` bằng `2` (`0010b`) và tháo màn hình TFT khi chạy `PD12`. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

**Câu 1:** Vì sao cần **tách `TIM3` (`1 kHz` cho LED) và `TIM4` (`50 Hz` cho Servo)** thay vì dùng chung hai kênh trên cùng một Timer?  
*Gợi ý trả lời:* Các kênh trên cùng một Timer dùng chung bộ đếm `CNT` và thanh ghi `ARR`, nên bắt buộc có cùng tần số PWM. LED cần tần số cao (ví dụ `1 kHz`) để tránh nhấp nháy, trong khi Servo cần tần số `50 Hz` (`T = 20 ms`), do đó cần tách hai Timer độc lập.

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
| **Cấu hình Time-Base & PWM (2 Timer)** | Tính đúng `TIM3` (`PSC = 83, ARR = 999` → `1 kHz` trên `PA6`) và `TIM4` (`PSC = 83, ARR = 19999` → `50 Hz` trên `PD12`), đúng `AF2` | Tần số một trong hai Timer bị lệch hoặc cấu hình nhầm chung 1 Timer | Không tạo được xung PWM, Timer không chạy |
| **Điều khiển Fade LED D1 (PA6)** | Cấu hình đúng cực tính `CC1P = 1`, LED D1 thở mượt mà ở `1 kHz` không bị nhấp nháy | LED sáng nhưng bị ngược pha (tăng CCR thì LED tối dần) | LED không sáng hoặc chỉ nhấp nháy on/off |
| **Điều khiển Servo SG90 (PD12)** | Tách độc lập sang `TIM4_CH1` (`PD12`), hiệu chỉnh dải xung phù hợp Servo thực tế, nối nguồn an toàn | Góc quay bị lệch do chưa hiệu chỉnh dải xung thực tế | Servo không quay, bị rung giật hoặc cấp nguồn sai làm sụt áp chip |
| **Hiểu nguyên lý** | Giải thích rõ vai trò của tầng đệm Preload (ARPE, OCxPE), phân biệt PWM Mode 1 và cực tính ngõ ra | Chỉ viết được code theo mẫu nhưng không giải thích được cơ chế tầng đệm | Không nắm được nguyên lý điều chế độ rộng xung PWM |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 07: Output Compare & PWM](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2007%20(Mới)%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [[Lab 07B - Dem su kien ngoai Counter Event dung Timer|← Lab 07B (Timer Counter Event)]] | [[Lab 09A - Input Capture do tan so chu ky va Duty Cycle|Bài tiếp: Lab 09A (Input Capture) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_08a #pwm #timer #servo #sg90 #fade_led #bare_metal #hal #stm32f407vet6 #f4ve #oscilloscope
