> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 10)**
> [← Lab7a – Output Compare và tạo tín hiệu bằng Timer](Lab7a%20-%20Su%20dung%20Output%20Compare%20tao%20tin%20hieu.md) | [📖 Lý thuyết Chương 07](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2007%20%28Mới%29%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [Bài tiếp: Lab8 – Input Capture đo tần số, chu kỳ và Duty Cycle →](Lab8%20-%20Su%20dung%20Input%20Capture%20do%20tan%20so%20chu%20ky%20va%20Duty%20Cycle.md)

---

# Bài Thực hành Lab7b: Điều chế độ rộng xung PWM điều khiển LED và Servo

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 10** (`Chương 07` – PWM; tiếp nối bài Output Compare Toggle ở **Buổi 9**).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 07 (Mới)** (Output Compare và PWM), hoàn thành **Lab6a**, **Lab6b** và **Lab7a**; nắm được `PSC`, `ARR`, `CNT`, `CCRx`, Compare Match và cấu hình Timer bằng CMSIS/HAL.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát chế độ **PWM Mode 1** trên **hai bộ Timer độc lập** nhằm đáp ứng đúng yêu cầu tần số riêng của từng tải:
> 1. **`TIM3_CH1` (`PA6`, `AF2`) – Fade LED D1 (Active-Low):** Tạo PWM tần số **`1 kHz`** (`PSC = 83`, `ARR = 999`, `CC1P = 1`), biến thiên Duty Cycle `0% → 100% → 0%` mượt mà, không nhấp nháy.
> 2. **`TIM4_CH1` (`PD12`, `AF2`) – Điều khiển Servo:** Tạo PWM tần số chuẩn **`50 Hz`** (chu kỳ `20 ms`, `PSC = 83`, `ARR = 19 999`, `CC1P = 0`), điều chế độ rộng xung tham khảo `1,0–2,0 ms` *(hiệu chỉnh theo Servo thực tế)*.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. **Làm chủ nguyên lý tạo xung PWM phần cứng:** Phân biệt nguyên lý PWM Mode 1 và Mode 2 trên cơ sở lý thuyết; triển khai **PWM Mode 1** trong bài thực hành thông qua so sánh liên tục giữa `TIMx_CNT` và `TIMx_CCRx`.
> 2. **Thiết kế chính xác tần số và độ phân giải PWM:** Tính toán bộ chia tần $PSC = 83$ và giới hạn đếm $ARR = 19999$ từ xung nhịp $F_{\text{TIMCLK}} = 84\text{ MHz}$ để tạo ra tần số chuẩn $50\text{ Hz}$ ($20\text{ ms}$) cho Servo RC với độ phân giải $1\text{ }\mu\text{s/tick}$.
> 3. **Nắm vững mối quan hệ giữa cực tính phần cứng (`CC1P = 1`) và mạch đèn LED Active-Low trên kit STM32F407VET6.**
> 4. **Hiểu cơ chế đệm Preload (`ARPE`, `OCxPE`):** Khi thay đổi `ARR` hoặc `CCRx` lúc Timer đang chạy, sử dụng cơ chế Preload để giá trị mới được áp dụng đồng bộ tại Update Event, giúp tránh thay đổi chu kỳ hoặc độ rộng xung đột ngột giữa chu kỳ PWM đang diễn ra *(không thay thế các biện pháp bảo vệ phần cứng tải)*.
> 5. **Lập trình Bare-metal CMSIS thành thạo:** Định tuyến chân **`PA6`** sang `AF2` (`TIM3_CH1`) và **`PD12`** sang `AF2` (`TIM4_CH1`), cấu hình độc lập hai bộ Timer (`CCMR1`, `CCER`) và cập nhật `TIM3->CCR1`, `TIM4->CCR1`.
> 6. **Lập trình chuyên nghiệp với thư viện HAL:** Sử dụng các hàm `HAL_TIM_PWM_Init()`, `HAL_TIM_PWM_ConfigChannel()`, `HAL_TIM_PWM_Start()` và macro tối ưu `__HAL_TIM_SET_COMPARE()`.
> 7. **Làm chủ giao thức điều khiển động cơ Servo RC:** Hiểu chu kỳ chuẩn $20\text{ ms}$ ($50\text{ Hz}$) và mốc độ rộng xung tham khảo ($1{,}0\text{ ms} \rightarrow 0^\circ$, $1{,}5\text{ ms} \rightarrow 90^\circ$, $2{,}0\text{ ms} \rightarrow 180^\circ$), biết hiệu chỉnh dải xung theo Servo thực tế và không ép Servo đến giới hạn cơ khí.
> 8. **Kỹ năng đo đạc và kiểm thử thực nghiệm:** Đo kiểm chu kỳ, tần số và độ rộng xung trên Oscilloscope; quan sát đèn LED D1 thở mượt mà và kiểm tra góc quay thực tế của cánh tay Servo.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn nút WK_UP (PA0 Pin 23), LED D1 (PA6 Pin 31) |
| 2 | Động cơ Servo mini | Động cơ RC Servo SG90 (hoặc MG996R) | 01 | Điện áp hoạt động: $4.8\text{ V} - 6.0\text{ V}$ |
| 3 | Nguồn điện ngoài | Nguồn DC rời phù hợp điện áp ($4{,}8\text{–}6{,}0\text{ V}$) và dòng hoạt động của Servo thực tế | 01 | Cấp nguồn động lực cho Servo *(SG90 và MG996R có dòng tiêu thụ khác nhau — đối chiếu thông số Servo trước khi chọn nguồn)* |
| 4 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Cáp nạp SWD nối Header P1 |
| 5 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số 2 kênh (băng thông $\ge 20\text{ MHz}$) | 01 | Đo kiểm dạng sóng xung PWM trên **`PA6` và `PD12`** |
| 6 | Dây cáp nối thí nghiệm | Cáp bus đực - cái, cáp Micro-USB | 01 bộ | Nối dây tín hiệu và tiếp địa |
| 7 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt driver ST-Link USB |

### 1.2 Sơ đồ kết nối phần cứng và phân định chân

> [!IMPORTANT] **Giải pháp kỹ thuật tách Timer cho LED (`1 kHz`) và Servo (`50 Hz`):**
> Các kênh trên cùng một Timer chia sẻ chung bộ đếm `CNT` và thanh ghi `ARR`, nên không thể vừa phát `1 kHz` cho LED vừa phát `50 Hz` cho Servo trên cùng `TIM3`. Vì vậy bài Lab **tách hai Timer độc lập**: **`TIM3_CH1` (`PA6`)** phát **`1 kHz`** cho LED D1 và **`TIM4_CH1` (`PD12`)** phát **`50 Hz`** cho Servo *(lưu ý không cắm màn hình TFT khi dùng `PD12` do xung đột chân trên cách bố trí phần cứng của Kit F4VE — đối chiếu sơ đồ mạch Kit đang dùng)*.

| Ngoại vi kết nối | Chân STM32 | Chức năng Timer | Cấu hình GPIO | Ghi chú kỹ thuật |
|:---|:---|:---|:---|:---|
| **LED D1 Onboard (D1)** | **PA6 (Pin 31)** | `TIM3_CH1` (`1 kHz`) | Alternate Function `AF2` | Active-Low, điều chế độ sáng Fade trực tiếp trên kit |
| **Dây tín hiệu Servo** | **PD12** | `TIM4_CH1` (`50 Hz`) | Alternate Function `AF2` | Chỉ nối dây tín hiệu (**Cam/Vàng**, mức logic `3,3 V`) |
| **Nguồn cấp Servo (VCC)** | **Nguồn ngoài** | Nguồn động lực | Điện áp phù hợp Servo ($5\text{ V}$) | Dây màu **Đỏ** nối nguồn ngoài (không cấp từ `3,3 V` MCU) |
| **Mass chung (GND)** | **GND Kit** | Mass hệ thống | Tiếp địa chung | Dây màu **Nâu** (hoặc Đen) — **Bắt buộc nối chung Mass** |

```text
                       KIT STM32F407VET6 (F4VE)
                     ┌───────────────────────────┐
                     │   PA6 (Pin 31 - LED D1)   ├──► [Active-Low] Fade LED 1 kHz (TIM3_CH1)
                     │                           │
     [Servo Tín hiệu]◄───┤   PD12 (Header Port D)  ├──► Xung PWM 50 Hz điều khiển góc (TIM4_CH1)
     (Dây Cam / Vàng)│                           │
                     │   GND (Cọc Mass Kit)      ├──► Nối chung Mass với cực âm nguồn 5V ngoài!
                     └───────────────────────────┘
```
*(Phân biệt nguồn động lực và nguồn tín hiệu: Tín hiệu PWM từ `PA6`/`PD12` là tín hiệu điều khiển mức logic `3,3 V`, **không phải nguồn cấp động lực cho Servo**. Dây nguồn Servo được cấp từ nguồn `5 V` bên ngoài; `GND` của nguồn ngoài và Kit phải nối chung để tín hiệu có cùng mức tham chiếu. Không đưa nguồn `5 V` vào chân GPIO STM32.)*

> [!WARNING] **CẢNH BÁO AN TOÀN NGUỒN ĐIỆN CHO ĐỘNG CƠ SERVO:**
> 1. **Tuyệt đối không cấp nguồn động lực Servo từ chân `3,3 V` của MCU:** Dòng khởi động hoặc dòng khi có tải có thể gây sụt áp lõi MCU, reset chip hoặc hỏng ổn áp.
> 2. **Chọn nguồn ngoài phù hợp Servo thực tế:** Không mặc định nguồn `1 A` phù hợp cho cả `SG90` và `MG996R`; đối chiếu thông số dòng hoạt động và dòng đỉnh của Servo đang dùng, và không dùng nguồn `5 V` lấy từ cổng USB máy tính khi tải lớn.
> 3. **Nối chung `GND` và tách dây tín hiệu:** Chỉ nối dây tín hiệu Servo với `PD12`, cấp nguồn riêng từ nguồn ngoài và nối chung `GND` nguồn ngoài với `GND` Kit.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI (RM0090)

### 2.1 Xung nhịp Timer trên Bus APB1

Xung nhịp cấp cho khối Time-Base của TIM3 và TIM4 nằm trên bus APB1. Với cấu hình hệ thống chuẩn HSE $8\text{ MHz}$, $\text{APB1 Prescaler} = /4$:

| Thông số | Giá trị |
|---|---|
| `SYSCLK` | `168 MHz` |
| `HCLK` | `168 MHz` |
| `PCLK1` | `42 MHz` |
| `TIMCLK APB1` (`TIM3`, `TIM4`) | `84 MHz` |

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

*(Phân biệt 3 khái niệm: **`OCxREF`** là tín hiệu tham chiếu nội do khối so sánh tạo ra; **`CCxP`** là bit cực tính quyết định có đảo tín hiệu trước khi đưa ra chân hay không; **mức điện áp chân GPIO** phụ thuộc cả `OCxREF`, `CCxP` và mạch nối tải. Do đó, Duty Cycle của `OCxREF` không phải lúc nào cũng trùng với Duty Cycle mức `HIGH` đo trên chân GPIO.)*

> [!NOTE] **Cấu hình cực tính cho LED D1 (PA6) Active-Low:**
> LED D1 trên kit được mắc kiểu **Active-Low** (Cathode nối vào PA6, Anode nối lên nguồn $3.3\text{ V}$). Do đó, mức 0V làm LED sáng và mức 3.3V làm LED tắt.
> Bật bit cực tính **`CC1P = 1`** (Active Low) trong thanh ghi `TIM3_CCER`:
> - Giai đoạn tích cực ($CNT < CCR1$): Chân PA6 xuất mức **LOW (0V) $\rightarrow$ LED sáng**.
> - Giai đoạn không tích cực ($CNT \ge CCR1$): Chân PA6 xuất mức **HIGH (3.3V) $\rightarrow$ LED tắt**.
> - Kết quả: Khi tăng `CCR1` từ `0 → ARR + 1`, **thời gian mức `LOW` trong mỗi chu kỳ tăng, do đó độ sáng trung bình của LED tăng**.

### 2.5 Tính toán tham số cho hai Timer độc lập (`TIM3` 1 kHz & `TIM4` 50 Hz)

**Công thức tổng quát (PWM Mode 1, đếm lên):**
$$f_{\mathrm{PWM}} = \frac{F_{\mathrm{TIMCLK}}}{(PSC + 1)(ARR + 1)}, \qquad T_{\mathrm{PWM}} = \frac{(PSC + 1)(ARR + 1)}{F_{\mathrm{TIMCLK}}}, \qquad D_{\mathrm{OCxREF}} \approx \frac{CCR_x}{ARR + 1} \times 100\%$$
*(Lưu ý: $D_{\mathrm{OCxREF}}$ là Duty Cycle của tín hiệu tham chiếu `OCxREF`, chưa xét đảo cực tính `CCxP`.)*

1. **`TIM3_CH1` (`PA6`, Fade LED `1 kHz`):**
   - Nhịp đếm $1\text{ }\mu\text{s}$: $PSC = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 83$.
   - Chu kỳ $1\text{ ms}$ ($1\text{ kHz}$): $ARR = 1000 - 1 = 999$; $CCR1 = 0$ (0% tích cực), $CCR1 = 500$ (~50%), $CCR1 = 1000$ (`ARR + 1` → `CNT` luôn nhỏ hơn `CCR1` trong dải `0..999`, duy trì trạng thái tích cực 100% chu kỳ).
2. **`TIM4_CH1` (`PD12`, Servo `50 Hz`):**
   - Nhịp đếm $1\text{ }\mu\text{s}$: $PSC = 83$.
   - Chu kỳ $20\text{ ms}$ ($50\text{ Hz}$): $ARR = 20\,000 - 1 = 19\,999$.
   - **Khoảng xung tham khảo cho góc quay Servo:** $1{,}0\text{ ms}$ ($CCR1 = 1000$) $\rightarrow 0^\circ$, $1{,}5\text{ ms}$ ($1500$) $\rightarrow 90^\circ$, $2{,}0\text{ ms}$ ($2000$) $\rightarrow 180^\circ$ *(đây là các mốc tham khảo thường dùng để minh họa; góc quay thực tế phụ thuộc loại Servo, sai số cơ khí và dải xung nhà sản xuất — phải hiệu chỉnh trên Servo thực tế và không ép Servo chạy tới giới hạn cơ khí)*.
   $$CCR1_{\text{TIM4}} = 1000 + \frac{\text{Góc}(^\circ) \times 1000}{180}$$

---

## 3. THỰC HÀNH PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

Trong chương trình Bare-metal:
- **`TIM3_CH1` (`PA6` — LED D1 Onboard):** Cấu hình `1 kHz` (`PSC = 83`, `ARR = 999`), cực tính `CC1P = 1` (Active-Low).
- **`TIM4_CH1` (`PD12` — Servo SG90):** Cấu hình `50 Hz` (`PSC = 83`, `ARR = 19999`), cực tính `CC1P = 0` (Active-High).
*(Lưu ý: `Delay_Soft_ms()` chỉ tạo trễ phần mềm ước lượng; khi mở rộng đa tác vụ nên thay bằng Soft Timer không chặn ở `Lab4b`.)*

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB7B – PHẦN 1: BARE-METAL CMSIS
 * TIM3_CH1 (PA6, 1 kHz): Fade LED D1 Onboard (Active-Low, CC1P = 1)
 * TIM4_CH1 (PD12, 50 Hz): Điều khiển góc quay Servo SG90 (Active-High, CC1P = 0)
 * Kit: STM32F407VET6 (F4VE)
 * ============================================================================== */

#include "stm32f4xx.h"

void PWM_GPIO_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIODEN;
    (void)RCC->AHB1ENR;

    /* PA6 -> AF2 (TIM3_CH1), Low speed, No pull */
    GPIOA->MODER   = (GPIOA->MODER   & ~(3U << (6U * 2U))) | (2U << (6U * 2U));
    GPIOA->OSPEEDR &= ~(3U << (6U * 2U));
    GPIOA->PUPDR   &= ~(3U << (6U * 2U));
    GPIOA->AFR[0]  = (GPIOA->AFR[0]  & ~(0xFU << (6U * 4U))) | (2U << (6U * 4U));

    /* PD12 -> AF2 (TIM4_CH1), Low speed, No pull */
    GPIOD->MODER   = (GPIOD->MODER   & ~(3U << (12U * 2U))) | (2U << (12U * 2U));
    GPIOD->OSPEEDR &= ~(3U << (12U * 2U));
    GPIOD->PUPDR   &= ~(3U << (12U * 2U));
    GPIOD->AFR[1]  = (GPIOD->AFR[1]  & ~(0xFU << ((12U - 8U) * 4U))) | (2U << ((12U - 8U) * 4U));
}

void TIM3_LED_PWM_1kHz_Init(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    TIM3->PSC   = 83U;                /* 84 MHz / 84 = 1 MHz (1 us/tick) */
    TIM3->ARR   = 999U;               /* 1000 us -> f_PWM = 1 kHz */
    TIM3->CCMR1 = (6U << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE; /* OC1M=110: PWM Mode 1, OC1PE=1: Preload CCR1 */
    TIM3->CCER  = TIM_CCER_CC1P | TIM_CCER_CC1E;   /* CC1P=1: đảo cực tính cho LED Active-Low */
    TIM3->CCR1  = 0U;
    TIM3->CR1  |= TIM_CR1_ARPE;       /* ARPE=1: Preload ARR */
    TIM3->EGR   = TIM_EGR_UG;         /* Nạp các giá trị Preload vào Shadow trước khi chạy chu kỳ đầu */
    TIM3->CR1  |= TIM_CR1_CEN;
}

void TIM4_Servo_PWM_50Hz_Init(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM4EN;
    TIM4->PSC   = 83U;                /* 84 MHz / 84 = 1 MHz (1 us/tick) */
    TIM4->ARR   = 19999U;             /* 20000 us -> f_PWM = 50 Hz */
    TIM4->CCMR1 = (6U << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE; /* PWM Mode 1 + Preload CCR1 */
    TIM4->CCER  = TIM_CCER_CC1E;      /* CC1P=0: xung dương cho Servo */
    TIM4->CCR1  = 1500U;              /* Vị trí tham khảo 90 độ */
    TIM4->CR1  |= TIM_CR1_ARPE;
    TIM4->EGR   = TIM_EGR_UG;         /* Cập nhật Preload trước khi bật CEN */
    TIM4->CR1  |= TIM_CR1_CEN;
}

/* Quy đổi góc tham khảo sang độ rộng xung (cần hiệu chỉnh theo Servo thực tế) */
void Servo_SetAngle_BareMetal(uint8_t angle) {
    if (angle > 180U) { angle = 180U; }
    TIM4->CCR1 = 1000U + ((uint32_t)angle * 1000U) / 180U;
}

/* Delay phần mềm ước lượng (phụ thuộc HCLK/compiler/-O): không dùng đánh giá thời gian PWM;
 * PWM vẫn do phần cứng Timer tạo ra, delay chỉ quyết định nhịp cập nhật CCR1 và góc Servo. */
void Delay_Soft_ms(uint32_t ms) {
    for (volatile uint32_t i = 0; i < ms * 16800U; i++) { __NOP(); }
}

int main(void) {
    /* BẮT BUỘC gọi SystemClock_Config() (HCLK = 168 MHz, PCLK1 = 42 MHz, TIM3/TIM4 = 84 MHz) */
    SystemClock_Config();

    PWM_GPIO_Init();
    TIM3_LED_PWM_1kHz_Init();
    TIM4_Servo_PWM_50Hz_Init();

    uint16_t led_duty = 0U;   /* CCR1 = 0: LED tắt; CCR1 = 1000: LED sáng tối đa (Active-Low) */
    int16_t  step = 20;
    uint8_t  servo_angle = 0U;
    int8_t   angle_step = 15;

    while (1) {
        TIM3->CCR1 = led_duty;
        led_duty   = (uint16_t)((int32_t)led_duty + step);
        if (led_duty >= 1000U) { led_duty = 1000U; step = -20; }
        else if (led_duty == 0U) { step = 20; }

        /* Giới hạn góc theo dải an toàn đã hiệu chuẩn trên Servo thực tế */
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
3. **Cấu hình `TIM4` cho Servo (`PD12`, `50 Hz`):**
   - `Channel 1 = PWM Generation CH1` (`PD12`), `Prescaler = 83`, `Counter Period = 19999`, `Pulse = 1500`, `CH Polarity = High` (`CC1P = 0`).
*(Lưu ý: `TIM3` và `TIM4` đều dùng clock APB1; không cần bật NVIC cho hai Timer trong bài cơ bản; CubeMX sẽ tự sinh cấu hình GPIO AF2 tương ứng — cần kiểm tra lại mã khởi tạo thực tế do CubeMX sinh ra. Ở Thử thách 1 cuối bài có thể bổ sung thêm nút `WK_UP` `PA0` có chống dội.)*

### 4.2 Mã nguồn hoàn chỉnh trong Keil C (Thư viện chuẩn HAL)

Trong file `main.c` *(nếu `main.h` đã khai báo `extern TIM_HandleTypeDef htim3, htim4;` thì không khai báo lặp lại)*:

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

    if (HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1) != HAL_OK) {
        Error_Handler();
    }
    if (HAL_TIM_PWM_Start(&htim4, TIM_CHANNEL_1) != HAL_OK) {
        Error_Handler();
    }

    /* Đưa Servo về vị trí tham khảo ban đầu 0 độ */
    Servo_SetAngle_HAL(0);
    HAL_Delay(500);
    /* USER CODE END 2 */

    uint8_t brightness = 0;
    int8_t fade_dir = 1;
    uint8_t servo_target_angle = 0;
    uint32_t last_servo_update = 0;

    while (1) {
        /* Tác vụ 1: Điều khiển Fade LED D1 (HAL_Delay(15) là blocking cho nhịp cập nhật độ sáng;
         * phần cứng Timer vẫn phát xung PWM liên tục trong lúc chờ) */
        LED_D1_SetBrightness_HAL(brightness);
        brightness += fade_dir;
        if (brightness >= 100) {
            brightness = 100;
            fade_dir = -1; // Đổi chiều tối dần
        } else if (brightness == 0) {
            fade_dir = 1;  // Đổi chiều sáng dần
        }
        HAL_Delay(15);

        /* Tác vụ 2: Servo chuyển sang góc tiếp theo sau khoảng 1,5 giây, kiểm tra bằng HAL_GetTick()
         * (có thể lệch nhỏ tùy thời điểm quay vòng của HAL_Delay(15)) */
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

*(Với PWM Mode 1, `CC1P = 1`, LED Active-Low: $D_{\text{LOW}} = \frac{CCR1}{ARR + 1}$ là tỷ lệ thời gian LED sáng, còn $D_{\text{HIGH}} = 1 - D_{\text{LOW}}$ là tỷ lệ mức HIGH đo được trên `PA6`.)*

| Giá trị `TIM3->CCR1` | $D_{\text{LOW}}$ (Thời gian LED sáng) | $D_{\text{HIGH}}$ đo trên `PA6` | Độ rộng mức thấp ($T_{\text{LOW}}$) | Nhận xét độ sáng LED D1 |
|:---:|:---:|:---:|:---:|:---|
| 100 | $10\%$ | $90\%$ | $\approx 100\ \mu\text{s}$ | Sáng mờ |
| 500 | $50\%$ | $50\%$ | $\approx 500\ \mu\text{s}$ | Sáng trung bình |
| 900 | $90\%$ | $10\%$ | $\approx 900\ \mu\text{s}$ | Sáng mạnh, không nhấp nháy |

**Bảng 2: Kiểm tra xung điều khiển Servo (`TIM4_CH1` trên PD12 — Chu kỳ $20\,000\text{ }\mu\text{s} = 20\text{ ms}$, $50\text{ Hz}$)**

| Góc tham khảo ($^\circ$) | Giá trị `TIM4->CCR1` nạp | Độ rộng xung lý thuyết | Độ rộng xung thực tế ($T_ {\text{on}}$) | Góc quay vật lý thực tế *(hiệu chỉnh theo Servo)* | Đánh giá sai số |
|:---:|:---:|:---:|:---:|:---:|:---|
| $0^\circ$ | 1000 | $1000\text{ }\mu\text{s}$ ($1.0\text{ ms}$) | ............ | ............ | Gần biên trái |
| $45^\circ$ | 1250 | $1250\text{ }\mu\text{s}$ ($1.25\text{ ms}$) | ............ | ............ | Lệch $\approx 45^\circ$ |
| $90^\circ$ | 1500 | $1500\text{ }\mu\text{s}$ ($1.5\text{ ms}$) | ............ | ............ | Vị trí trung tâm |
| $135^\circ$ | 1750 | $1750\text{ }\mu\text{s}$ ($1.75\text{ ms}$) | ............ | ............ | Lệch $\approx 135^\circ$ |
| $180^\circ$ | 2000 | $2000\text{ }\mu\text{s}$ ($2.0\text{ ms}$) | ............ | ............ | Gần biên phải |

### 5.3 Kiểm tra an toàn trước khi cấp nguồn Servo
1. Xác định đúng dây `VCC`, `GND` và `Signal` của Servo.
2. Kiểm tra nguồn ngoài đúng điện áp và dòng yêu cầu của Servo đang sử dụng.
3. Nối chung `GND` nguồn ngoài với `GND` Kit.
4. Kiểm tra chân `PD12` không bị nối đồng thời với ngoại vi khác (như màn hình TFT).
5. Bảo đảm tín hiệu điều khiển không vượt giới hạn điện áp GPIO của STM32.

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Cả hai PWM đều sai tần số** | • Chưa cấu hình `HCLK = 168 MHz` (`SystemClock_Config()`) hoặc tính sai `TIMCLK`. | • Kiểm tra Clock Tree, `RCC->CFGR` và `PSC/ARR`. |
| **2. `PA6` hoặc `PD12` không có xung PWM** | • Sai `AF2` trong `AFR`, quên cấp clock GPIO/Timer, chưa bật `CC1E`/`CEN`, hoặc `PD12` xung đột với TFT. | • Kiểm tra `MODER`, `AFR`, `CCER`, `CR1` và tháo màn hình TFT khi dùng `PD12`. |
| **3. LED D1 (`PA6`) càng tăng CCR càng tối** | • Cực tính `CC1P = 0` chưa phù hợp LED Active-Low. | • Bật `CC1P = 1` trong `TIM3->CCER` (CubeMX chọn `CH Polarity: Low`). |
| **4. Servo rung hoặc MCU reset** | • Nguồn Servo không đủ dòng, cấp từ `3,3 V` MCU, thiếu `GND` chung hoặc dây tín hiệu sai. | • Dùng nguồn `5 V` ngoài đủ dòng và nối chung `GND` với Kit. |
| **5. Servo không quay đúng góc** | • Sai tần số (`≠ 50 Hz`) hoặc dải xung điều khiển chưa hiệu chuẩn theo Servo thực tế. | • Đo chu kỳ `20 ms` trên Oscilloscope và hiệu chỉnh dải `CCR1`. |
| **6. Thay `CCR` làm xuất hiện xung bất thường** | • Chưa bật `OCxPE` hoặc cập nhật không đồng bộ. | • Kiểm tra bit `OC1PE` (`CCMR1`), `ARPE` (`CR1`) và sự kiện `UG`. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

**Câu 1:** Vì sao cần **tách `TIM3` (`1 kHz` cho LED) và `TIM4` (`50 Hz` cho Servo)** thay vì dùng chung hai kênh trên cùng một Timer?  
*Gợi ý trả lời:* Các kênh trên cùng một Timer dùng chung bộ đếm `CNT` và thanh ghi `ARR`, nên bắt buộc có cùng tần số PWM. LED cần tần số cao (ví dụ `1 kHz`) để tránh nhấp nháy, trong khi Servo cần tần số `50 Hz` (`T = 20 ms`), do đó cần tách hai Timer độc lập.

**Câu 2:** Tại sao trên kit STM32F407VET6, đèn LED D1 (PA6) lại cần cấu hình cực tính `CC1P = 1` (Active Low) để khi Duty Cycle tăng thì độ sáng của LED tăng? Nếu đặt `CC1P = 0` thì độ sáng sẽ biến thiên như thế nào?  
*Gợi ý trả lời:* Mạch LED D1 trên kit đấu kiểu Sink (Active-Low): chân PA6 ở mức 0V thì LED sáng, mức 3.3V thì LED tắt. Khi đặt `CC1P = 1`, trong giai đoạn $CNT < CCR1$ ngõ ra PA6 sẽ xuất mức 0V làm LED sáng. Nếu đặt `CC1P = 0`, pha ngõ ra bị nghịch đảo: khi tăng CCR1 thì khoảng thời gian mức 0V bị thu hẹp lại, làm LED càng tăng giá trị thì lại càng tối.

**Câu 3:** Vai trò của tầng đệm Preload (Preload Register) đối với thanh ghi so sánh CCRx là gì? Điều gì sẽ xảy ra cho dạng sóng xung nếu ghi trực tiếp giá trị mới vào CCRx mà không qua đệm Preload?  
*Gợi ý trả lời:* Khi `OCxPE = 0`, giá trị `CCRx` mới có thể được sử dụng ngay trong chu kỳ PWM đang chạy. Nếu giá trị mới được ghi khi `CNT` đã vượt qua mốc so sánh, sự kiện so sánh của chu kỳ hiện tại có thể không xảy ra như dự kiến, dẫn đến xung đầu ra bị kéo dài hoặc thay đổi bất thường. Khi bật `OCxPE`, giá trị mới được giữ trong thanh ghi Preload và chuyển sang thanh ghi hoạt động tại Update Event, giúp việc thay đổi Duty Cycle đồng bộ với chu kỳ PWM.

**Câu 4:** Vì sao hai kênh PWM trên cùng một Timer không thể độc lập tạo ra hai tần số khác nhau nếu dùng chung `CNT` và `ARR`?

**Câu 5:** Khi LED Active-Low sử dụng PWM Mode 1 và `CC1P = 1`, giá trị `CCR1` tăng thì thời gian mức `LOW` thay đổi như thế nào? Vì sao độ sáng LED tăng?

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

- **Thử thách 1 (Điều khiển góc quay Servo theo nút nhấn `WK_UP` trên chân `PA0`):**
  Tận dụng nút nhấn `WK_UP` (`PA0`, liên hệ `Lab3b`/`Lab5`): thực hiện chống dội phím, mỗi lần nhấn chỉ tạo **1 sự kiện**; xử lý đổi góc (`0° → 30° → ... → 180° → 0°`, trong dải hiệu chuẩn an toàn) ở **`main()`** — không đặt thuật toán dài trong ISR.
- **Thử thách 2 (Hệ thống phân loại sản phẩm kết hợp `Lab6b` & `Lab7b` theo tư duy FSM):**
  Xây dựng máy trạng thái hữu hạn (**FSM**): `IDLE → COUNTING → ACTUATING → WAITING → RETURNING → IDLE`. Counter (`Lab6b`) đếm đủ `10` sản phẩm → FSM chuyển sang điều khiển Servo (`CCR4/TIM4`) → dùng Timer hoặc `SysTick` theo dõi khoảng giữ `2 giây` (**không dùng `HAL_Delay(2000)` blocking**) → đưa Servo về vị trí ban đầu.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC — 10 ĐIỂM) & ĐỐI CHIẾU `Lab7a ↔ Lab7b`

| Tiêu chí | Điểm | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---:|:---|:---|:---|
| **Cấu hình Time-Base và hai bộ PWM độc lập** | 2,0 | Cấu hình đúng `TIM3` (`1 kHz`, `PA6`) và `TIM4` (`50 Hz`, `PD12`), đúng `AF2` | Lệch tần số hoặc dùng chung 1 Timer | Không tạo được PWM |
| **Điều khiển Fade LED đúng cực tính và Duty Cycle** | 2,0 | Đúng `CC1P = 1`, LED D1 thở mượt mà ở `1 kHz` | LED ngược pha sáng | LED không sáng |
| **Điều khiển Servo đúng tần số, độ rộng xung và nguồn cấp** | 2,0 | Chuẩn `50 Hz`, hiệu chuẩn dải xung thực tế, nối nguồn ngoài + `GND` chung an toàn | Lệch góc do chưa hiệu chuẩn | Servo rung/reset chip do sai nguồn |
| **Giải thích PWM Mode 1, `CCxP` và Preload** | 2,0 | Phân biệt rõ `OCxREF`, `CCxP`, mức chân GPIO và cơ chế `ARPE`/`OCxPE` | Chưa giải thích rõ `OCxPE` | Không nắm nguyên lý PWM |
| **Đo kiểm, phân tích kết quả và Debugger** | 2,0 | Đo được xung trên Oscilloscope (`PA6`, `PD12`) và phân tích sai lệch thực tế | Chỉ đo được 1 kênh | Không đo kiểm được |

**Bảng đối chiếu kiến thức `Lab7a` và `Lab7b`:**

| Nội dung | `Lab7a` – OC Toggle | `Lab7b` – PWM |
|---|---|---|
| Khối phần cứng | Output Compare | Output Compare |
| Điều kiện so sánh | `CNT = CCRx` | So sánh liên tục `CNT` với `CCRx` |
| Chế độ | `OC Toggle` | `PWM Mode 1` |
| Thay đổi đầu ra | Đảo trạng thái | Thay đổi thời gian mức tích cực |
| `ARR` | Xác định chu kỳ `CNT` | Xác định chu kỳ PWM |
| `CCRx` | Mốc đảo trạng thái | Xác định Duty Cycle |
| CPU | Không cần tham gia tạo xung | Không cần tham gia tạo xung |
| Ứng dụng | Tạo sóng vuông | Điều khiển LED, Servo, động cơ |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 10)**
> [← Lab7a – Output Compare và tạo tín hiệu bằng Timer](Lab7a%20-%20Su%20dung%20Output%20Compare%20tao%20tin%20hieu.md) | [📖 Lý thuyết Chương 07](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2007%20%28Mới%29%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [Bài tiếp: Lab8 – Input Capture đo tần số, chu kỳ và Duty Cycle →](Lab8%20-%20Su%20dung%20Input%20Capture%20do%20tan%20so%20chu%20ky%20va%20Duty%20Cycle.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_08a #pwm #timer #servo #sg90 #fade_led #bare_metal #hal #stm32f407vet6 #f4ve #oscilloscope
