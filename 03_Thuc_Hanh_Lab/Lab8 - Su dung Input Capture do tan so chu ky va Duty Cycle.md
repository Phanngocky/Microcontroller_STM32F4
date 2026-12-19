> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 11)**
> [← Lab7b – Phát xung PWM điều khiển LED và Servo](Lab7b%20-%20Dieu%20che%20PWM%20dieu%20khien%20LED%20va%20Servo.md) | [📖 Lý thuyết Chương 08](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2008%20%28Mới%29%20-%20Input%20Capture%20và%20Đo%20lường%20Tín%20hiệu.md) | [Bài tiếp: Lab9 – Tích hợp hệ thống FSM và Kỹ thuật Debugger →](Lab9%20-%20Tich%20hop%20he%20thong%20FSM%20va%20ky%20thuat%20Debugger.md)

---

# Bài Thực hành Lab8: Input Capture đo Tần số, Chu kỳ, Độ rộng xung và Duty Cycle

> [!ABSTRACT] **Mục tiêu kỹ thuật bài thực hành:**
> Sau khi hoàn thành bài thực hành trên **Kit STM32F407VET6 (F4VE)**, sinh viên có khả năng:
> 1. **Hiểu và cấu hình nhánh đầu vào Input Capture** của khối Capture/Compare (`TIM3_CH1` trên chân `PC6`, `AF2`) gồm 4 tầng: bộ lọc số (`IC1F`), chọn cực tính sườn (`CC1P`/`CC1NP`), bộ chia đầu vào (`IC1PSC`) và chốt thanh ghi `CCR1` (`CC1IF`, `CC1OF`).
> 2. **Tích hợp hai Timer độc lập trên cùng một bo mạch:** Dùng **`TIM4_CH1` (`PD12`, `AF2`)** phát tín hiệu PWM chuẩn (kiến thức Chương 07) nối dây loopback sang **`TIM3_CH1` (`PC6`, `AF2`)** để đo lại bằng Input Capture (kiến thức Chương 08) mà không phụ thuộc máy phát xung ngoài.
> 3. **Triển khai theo hai cấp độ lập trình:** Cấu hình trực tiếp thanh ghi **Bare-metal / CMSIS-Device** và đối chiếu tương ứng sang **STM32CubeMX / HAL**.
> 4. **Đo đầy đủ 4 đại lượng tín hiệu số:** Chu kỳ ($T$), tần số ($f$), độ rộng mức cao ($t_{\text{HIGH}}$) và hệ số đầy ($\text{Duty Cycle}$), có xử lý tràn bộ đếm 16-bit và phát hiện lỗi mất mẫu Overcapture (`CC1OF`).
> 5. **Kiểm chứng bằng Debugger (quy trình thực hành 7 bước):** Dự đoán giá trị thanh ghi `PSC`, `ARR`, `CCR1`, `SR`, quan sát trên *SFRs / Live Expressions*, đối chiếu sai số lượng tử hóa `±1 tick` và phân tích lỗi.
>
> *(Ghi chú phạm vi: Bài toán ghép nối cảm biến siêu âm HC-SR04 đã được chuyển sang học phần Ghép nối ngoại vi và Ứng dụng hệ thống nhúng.)*

---

## 1. YÊU CẦU THIẾT BỊ VÀ KẾT NỐI PHẦN CỨNG

### 1.1 Danh mục thiết bị
| STT | Thiết bị | Thông số chuẩn | Số lượng | Ghi chú |
| :---: | :--- | :--- | :---: | :--- |
| 1 | Kit học tập STM32F407VET6 | F4VE Black Board (LQFP100, `HSE = 8 MHz`, `SYSCLK = 168 MHz`) | 01 | Quy chuẩn toàn học phần |
| 2 | Mạch nạp & gỡ lỗi | Mạch nạp ST-Link V2 (SWD: `SWDIO`, `SWCLK`, `GND`, `VTref` nếu cần) | 01 | Bắt buộc dùng Debugger |
| 3 | Dây cắm nối (Jumper Wire) | Dây cái–cái ngắn (`≤ 10 cm`) | 01 | Nối loopback `PD12 → PC6` |
| 4 | Máy hiện sóng / Logic Analyzer | Tùy chọn (nếu có tại phòng lab) | 01 | Đo kiểm chéo dạng sóng `PD12`/`PC6` |

### 1.2 Sơ đồ kết nối loopback hai Timer trên Kit F4VE
| Tín hiệu | Chân MCU | Chức năng Timer | Mã AF | Vai trò |
| :--- | :---: | :---: | :---: | :--- |
| **Nguồn phát PWM** | **`PD12`** | `TIM4_CH1` | `AF2` | Phát tín hiệu PWM chuẩn `1 kHz` (`3,3 V`), Duty thay đổi được (`25%`, `50%`, `75%`) |
| **Ngõ vào đo IC** | **`PC6`** | `TIM3_CH1` | `AF2` | Nhận tín hiệu số từ `PD12` để đo chu kỳ, tần số, độ rộng xung và Duty |
| **Đèn báo trạng thái** | **`PA6`** | GPIO Output (LED1, Active-Low) | — | Nhấp nháy khi có mẫu đo hợp lệ; tắt/sáng cố định khi có cờ `CC1OF` |
| **Nút đổi chế độ** | **`PE4`** | GPIO Input Pull-up (`K0`, Active-Low) | — | Chuyển đổi mức Duty phát của `TIM4` (`25% → 50% → 75%`) để kiểm chứng trực tiếp |

```text
          KIT STM32F407VET6 (F4VE — HSE 8 MHz, SYSCLK 168 MHz, APB1 TIMCLK = 84 MHz)
     ┌────────────────────────────────────────────────────────────────────────────────┐
     │   TIM4_CH1 (PWM Mode 1)                            TIM3_CH1 (Input Capture)    │
     │   f_PWM = 1 kHz, Duty 25/50/75%                    f_CNT = 1 MHz (1 us/tick)   │
     │             ┌──────┐                                     ┌──────┐              │
     │             │ PD12 ├────────── dây jumper ngắn ─────────►│ PC6  │              │
     │             └──────┘           (3,3 V logic)             └──────┘              │
     │                                                                                │
     │   [K0: PE4] đổi mức Duty trên TIM4               [LED1: PA6] báo mẫu đo mới    │
     └────────────────────────────────────────────────────────────────────────────────┘
```

> [!WARNING] **Kiểm tra trước khi cắm dây:**
> 1. **Không cắm màn hình TFT** lên bo mạch F4VE khi thực hành bài này vì bus FSMC dùng chung nhóm chân Port D (gồm `PD12`).
> 2. Ngắt nguồn USB trước khi cắm dây nối `PD12 → PC6`. Không nối nhầm `PD12` ra `3,3 V` hoặc `GND` để tránh ngắn mạch ngõ ra Push-Pull.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ THÔNG SỐ TÍNH TOÁN (RM0090 REV 21)

### 2.1 Hệ thống xung nhịp thống nhất
Cả `TIM3` và `TIM4` đều nằm trên bus **APB1** (`PCLK1 = 42 MHz`, bộ chia `APB1 = /4 ≠ /1`), do đó theo quy tắc nhân đôi xung Timer:
$$f_{\text{TIMCLK}} = 2 \times f_{\text{PCLK1}} = 2 \times 42\text{ MHz} = 84\text{ MHz}$$

### 2.2 Thông số hai bộ Timer
1. **Nguồn phát `TIM4_CH1` (`PD12`, phát PWM `1 kHz`):**
   - Chọn $f_{\text{CNT}} = 1\text{ MHz}$ ($1\ \mu\text{s}/\text{tick}$): $\text{PSC} = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 83$.
   - Chu kỳ $T = 1\text{ ms} = 1000\ \mu\text{s}$: $\text{ARR} = 1000 - 1 = 999$.
   - Giá trị `CCR1` tương ứng các mức Duty kiểm thử: `250` (`25%`), `500` (`50%`), `750` (`75%`).
2. **Bộ đo `TIM3_CH1` (`PC6`, Input Capture):**
   - Chọn $f_{\text{CNT}} = 1\text{ MHz}$ ($1\ \mu\text{s}/\text{tick}$): $\text{PSC} = 83$.
   - Chọn $\text{ARR} = 65\,535$ (`0xFFFF`) để một vòng đếm dài **$65\,536\ \mu\text{s} = 65.536\text{ ms}$** (đo được tần số xuống tới $\approx 15.26\text{ Hz}$ mà tối đa chỉ tràn 1 lần).
   - **Lưu ý phương pháp đổi cực tính trong ISR:** Phương pháp đổi sườn `RISING ↔ FALLING` trong ISR phù hợp với tín hiệu thử nghiệm tần số thấp/vừa phải (`1 kHz`); ở tần số cao, thời gian xử lý ISR có thể làm bỏ lỡ cạnh tiếp theo (khi đó cần dùng *PWM Input Mode*).
   - Bộ lọc số `IC1F = 0x3` ở đầu vào Capture (`f_sampling = f_CK_INT`, yêu cầu $N = 8$ mẫu liên tiếp phù hợp trước khi xác nhận chuyển mức): giúp chống nhiễu sườn mà vẫn phù hợp tín hiệu `1 kHz`, nhưng có thể gây trễ nhỏ cho cạnh tín hiệu *(không đồng nhất bộ lọc `IC1F` với thuật toán chống dội nút nhấn `PE4`; sai lệch do bộ lọc là yếu tố cần lưu ý khi đối chiếu kết quả đo)*.

### 2.3 Công thức đo và xử lý tràn bộ đếm 16-bit
- **Hàm tính khoảng đếm tổng quát (áp dụng cho mọi giá trị `ARR`, giả thiết giữa hai lần Capture có tối đa một lần tràn):**
```c
static uint16_t Timer_GetDelta(uint16_t current, uint16_t previous, uint16_t arr)
{
    if (current >= previous) {
        return (uint16_t)(current - previous);
    }
    return (uint16_t)((arr + 1U - previous) + current);
}
```
*(Khi `ARR = 0xFFFF`, nhánh `(arr + 1U - previous) + current` cho kết quả tương đương phép trừ không dấu 16-bit; khi đổi `ARR = 9999` ở **Test 5**, bắt buộc dùng hàm theo `arr` thực tế vì bộ đếm quay vòng theo modulo `10000`, không phải `65536`.)*

- **Đo chu kỳ, độ rộng mức cao và Duty Cycle (đổi cực tính sườn lên → sườn xuống → sườn lên):**
  - Sườn lên 1 ($t_{\text{rise1}}$) → đổi sang bắt sườn xuống → sườn xuống ($t_{\text{fall}}$) → đổi lại bắt sườn lên → sườn lên 2 ($t_{\text{rise2}}$):

$$\Delta N_{\text{HIGH}} = \text{Timer\_GetDelta}(t_{\text{fall}}, t_{\text{rise1}}, \text{ARR}), \qquad \Delta N_T = \text{Timer\_GetDelta}(t_{\text{rise2}}, t_{\text{rise1}}, \text{ARR})$$

$$T = \Delta N_T \times 1\ \mu\text{s}, \qquad f = \frac{1\,000\,000}{\Delta N_T}\ (\text{Hz}), \qquad \text{Duty (\%)} = \frac{\Delta N_{\text{HIGH}}}{\Delta N_T} \times 100\%$$
  - **Điều kiện hợp lệ của mẫu đo:** Phải thỏa mãn $\Delta N_T > 0$ và $0 \le \Delta N_{\text{HIGH}} \le \Delta N_T$ (nếu không thỏa mãn, mẫu đo được xem là không hợp lệ). Lưu ý công thức $f = \frac{1\,000\,000}{\Delta N_T}$ (Hz) chỉ đúng khi `1 tick = 1 µs` (phụ thuộc cấu hình `PSC` và `TIMCLK`).
- **Sai số lượng tử hóa:** Do cạnh tín hiệu có thể rơi giữa hai nhịp đếm $1\ \mu\text{s}$, sai số lượng tử hóa lý tưởng là `±1 tick` (`±1 µs`), ngoài ra kết quả thực tế còn chịu ảnh hưởng của bộ lọc `IC1F` và đồng bộ cạnh.

---

## 3. THỰC HÀNH PHẦN 1: BARE-METAL / CMSIS-DEVICE

Sinh viên triển khai hoàn chỉnh theo hai bước: **Phần 1A** (đo chu kỳ & tần số) và **Phần 1B** (mở rộng đổi cực tính đo độ rộng xung & Duty Cycle). **ISR** thực hiện các thao tác thu thập dữ liệu thời gian: đọc giá trị `CCR1`, xác định loại cạnh, chuyển đổi cực tính bắt cạnh và lưu các khoảng đếm thô; các phép chuyển đổi sang đơn vị thời gian, tính tần số, Duty Cycle, đọc nút `PE4` và điều khiển LED `PA6` được thực hiện trong **`main()`**.

```c
#include "stm32f407xx.h"

/* Biến dùng chung giữa ISR và main() — bắt buộc khai báo volatile */
static volatile uint32_t g_ms_ticks     = 0U;
static volatile uint16_t g_rise_prev    = 0U;
static volatile uint16_t g_high_ticks   = 0U;
static volatile uint16_t g_period_ticks = 0U;
static volatile uint8_t  g_state        = 0U;   /* 0: chờ lên 1, 1: chờ xuống, 2: chờ lên 2 */
static volatile uint8_t  g_data_ready   = 0U;   /* Cờ 1-bit: nếu main() chậm, nhiều mẫu mới có thể gộp thành 1 thông báo */
static volatile uint8_t  g_overcap_cnt  = 0U;

static uint16_t Timer_GetDelta(uint16_t current, uint16_t previous, uint16_t arr)
{
    if (current >= previous) {
        return (uint16_t)(current - previous);
    }
    return (uint16_t)((arr + 1U - previous) + current);
}

void SysTick_Handler(void) { g_ms_ticks++; }

/* Cấu hình PA6 (LED1 Active-Low), PE4 (nút K0 Pull-up) và SysTick 1 ms (HCLK = 168 MHz) */
void GPIO_UI_SysTick_Init(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOEEN;
    (void)RCC->AHB1ENR;

    /* PA6 -> Output Push-Pull, ban đầu HIGH để TẮT LED1 (Active-Low) */
    GPIOA->BSRR   = (1UL << 6U);
    GPIOA->MODER  = (GPIOA->MODER & ~(3UL << (6U * 2U))) | (1UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6U);

    /* PE4 -> Input Pull-up (nút K0 Active-Low) */
    GPIOE->MODER &= ~(3UL << (4U * 2U));
    GPIOE->PUPDR  = (GPIOE->PUPDR & ~(3UL << (4U * 2U))) | (1UL << (4U * 2U));

    SysTick->LOAD = 168000UL - 1UL;
    SysTick->VAL  = 0UL;
    SysTick->CTRL = (1UL << 2) | (1UL << 1) | (1UL << 0);
}

/* Cấu hình TIM4_CH1 trên PD12 (AF2) phát PWM 1 kHz, mặc định Duty 50% */
void TIM4_PWM_Init(uint16_t ccr1_init)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIODEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM4EN;
    (void)RCC->APB1ENR;

    /* PD12 -> Alternate Function AF2 (TIM4_CH1) */
    GPIOD->MODER  &= ~(3U << (12U * 2U));
    GPIOD->MODER  |=  (2U << (12U * 2U));
    GPIOD->AFR[1] &= ~(0xFU << ((12U - 8U) * 4U));
    GPIOD->AFR[1] |=  (2U   << ((12U - 8U) * 4U));

    TIM4->CR1   = 0U;
    TIM4->PSC   = 83U;            /* 84 MHz / 84 = 1 MHz (1 us/tick) */
    TIM4->ARR   = 999U;           /* 1000 ticks = 1 ms -> 1 kHz */
    TIM4->CCR1  = ccr1_init;      /* 250 = 25%, 500 = 50%, 750 = 75% */

    /* PWM Mode 1 (OC1M = 110b) + bật Preload (OC1PE = 1) */
    TIM4->CCMR1 = (6U << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;
    TIM4->CCER  = TIM_CCER_CC1E;  /* Active High (CC1P = 0) */
    TIM4->CR1  |= TIM_CR1_ARPE;
    TIM4->EGR   = TIM_EGR_UG;     /* Nạp shadow registers ngay */
    TIM4->SR    = 0U;
    TIM4->CR1  |= TIM_CR1_CEN;
}

/* Cấu hình TIM3_CH1 trên PC6 (AF2) ở chế độ Input Capture */
void TIM3_IC_Init(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    /* PC6 -> Alternate Function AF2 (TIM3_CH1), không kéo trở */
    GPIOC->MODER  &= ~(3U << (6U * 2U));
    GPIOC->MODER  |=  (2U << (6U * 2U));
    GPIOC->PUPDR  &= ~(3U << (6U * 2U));
    GPIOC->AFR[0] &= ~(0xFU << (6U * 4U));
    GPIOC->AFR[0] |=  (2U   << (6U * 4U));

    TIM3->CR1   = 0U;
    TIM3->PSC   = 83U;            /* 1 MHz -> 1 us/tick */
    TIM3->ARR   = 0xFFFFU;        /* Đếm tự do 16-bit */

    /* CC1S = 01 (TI1), IC1PSC = 00 (/1), IC1F = 0011 (N = 8) */
    TIM3->CCMR1 = (1U << TIM_CCMR1_CC1S_Pos) | (3U << TIM_CCMR1_IC1F_Pos);

    /* Ban đầu bắt sườn lên (CC1P = 0, CC1NP = 0) và bật Capture (CC1E = 1) */
    TIM3->CCER  = TIM_CCER_CC1E;

    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = 0U;             /* Xóa mọi cờ giả sau UG */
    TIM3->CNT   = 0U;

    /* Dừng TIM3 khi dừng Breakpoint trong Debug */
    DBGMCU->APB1FZ |= DBGMCU_APB1_FZ_DBG_TIM3_STOP;

    TIM3->DIER |= TIM_DIER_CC1IE;
    NVIC_SetPriority(TIM3_IRQn, 2U);
    NVIC_EnableIRQ(TIM3_IRQn);

    TIM3->CR1  |= TIM_CR1_CEN;
}

*(Trong dự án STM32CubeMX, `TIM3_IRQHandler()` đã được sinh sẵn trong `stm32f4xx_it.c`; sinh viên **sửa trực tiếp hàm hiện có trong `stm32f4xx_it.c`**, không định nghĩa thêm một hàm trùng tên trong `main.c` để tránh lỗi multiple definition khi liên kết.)*

```c
/* Đặt trong stm32f4xx_it.c (thay thế thân TIM3_IRQHandler mặc định do CubeMX sinh) */
void TIM3_IRQHandler(void)
{
    /* 1. Kiểm tra Overcapture trước */
    if ((TIM3->SR & TIM_SR_CC1OF) != 0U) {
        TIM3->SR = ~TIM_SR_CC1OF;   /* rc_w0: ghi 0 xóa bit CC1OF, giữ nguyên các bit khác */
        (void)TIM3->CCR1;           /* Bỏ mẫu cũ */
        g_overcap_cnt++;
        g_data_ready = 0U;          /* Xóa cờ dữ liệu sẵn sàng để tránh xử lý nhầm mẫu cũ */
        g_state      = 0U;
        TIM3->CCER  &= ~(TIM_CCER_CC1P | TIM_CCER_CC1NP); /* Về lại sườn lên */
        return;
    }

    /* 2. Xử lý sự kiện Capture */
    if ((TIM3->SR & TIM_SR_CC1IF) != 0U) {
        uint16_t cap = (uint16_t)TIM3->CCR1; /* Đọc CCR1 trong chương trình tự động xóa CC1IF */
        uint16_t arr = (uint16_t)TIM3->ARR;

        if (g_state == 0U) {
            g_rise_prev = cap;
            g_state     = 1U;
            TIM3->CCER |= TIM_CCER_CC1P;     /* Đổi sang bắt sườn xuống */
        } else if (g_state == 1U) {
            g_high_ticks = Timer_GetDelta(cap, g_rise_prev, arr);
            g_state      = 2U;
            TIM3->CCER  &= ~TIM_CCER_CC1P;   /* Đổi lại bắt sườn lên */
        } else {
            g_period_ticks = Timer_GetDelta(cap, g_rise_prev, arr);
            g_rise_prev    = cap;
            g_data_ready   = 1U;
            g_state        = 1U;
            TIM3->CCER    |= TIM_CCER_CC1P;  /* Chuẩn bị bắt sườn xuống chu kỳ kế */
        }
    }
}
```

Chương trình `main()` hoàn chỉnh (gọi `SystemClock_Config()` thiết lập `168 MHz` trước khi khởi tạo Timer, đọc nút `PE4` chống dội không chặn đổi Duty `25% → 50% → 75%`, tính toán tần số/Duty và cập nhật `PA6`):
```c
volatile uint32_t g_freq_hz  = 0U;
volatile float    g_duty_pct = 0.0f;

int main(void)
{
    const uint16_t duty_lut[3] = { 250U, 500U, 750U }; /* 25%, 50%, 75% */
    uint8_t  duty_idx = 1U, k0_prev = 1U, led_state = 0U;
    uint32_t last_k0_ms = 0U;

    SystemClock_Config();           /* Bắt buộc thiết lập HCLK = 168 MHz, APB1 TIMCLK = 84 MHz */
    GPIO_UI_SysTick_Init();
    TIM4_PWM_Init(duty_lut[duty_idx]);
    TIM3_IC_Init();

    while (1) {
        /* 1. Đọc nút K0 (PE4, Active-Low) chống dội không chặn 30 ms để đổi Duty TIM4 */
        uint8_t k0_now = (uint8_t)((GPIOE->IDR >> 4U) & 1U);
        if ((k0_now == 0U) && (k0_prev == 1U) && ((g_ms_ticks - last_k0_ms) >= 30U)) {
            last_k0_ms = g_ms_ticks;
            duty_idx   = (uint8_t)((duty_idx + 1U) % 3U);
            TIM4->CCR1 = duty_lut[duty_idx];
        }
        k0_prev = k0_now;

        /* 2. Báo lỗi Overcapture hoặc xử lý mẫu đo mới */
        if (g_overcap_cnt != 0U) {
            GPIOA->BSRR = (1UL << (6U + 16U)); /* Sáng cố định LED1 PA6 báo lỗi Overcapture */
        }

        if (g_data_ready != 0U) {
            uint32_t primask = __get_PRIMASK();
            __disable_irq();
            uint16_t high_t = g_high_ticks;
            uint16_t per_t  = g_period_ticks;
            g_data_ready    = 0U;
            __set_PRIMASK(primask);

            if ((per_t > 0U) && (high_t <= per_t)) {
                g_freq_hz  = 1000000UL / (uint32_t)per_t;
                g_duty_pct = (100.0f * (float)high_t) / (float)per_t;
                if (g_overcap_cnt == 0U) {
                    led_state ^= 1U;           /* Nhấp nháy PA6 khi có mẫu đo hợp lệ */
                    GPIOA->BSRR = led_state ? (1UL << (6U + 16U)) : (1UL << 6U);
                }
            }
        }
    }
}
```

---

## 4. THỰC HÀNH PHẦN 2: STM32CUBEMX VÀ THƯ VIỆN HAL

### 4.1 Cấu hình trên STM32CubeMX
1. **System Core → RCC:** `HSE = Crystal/Ceramic Resonator (8 MHz)`; **Clock Configuration:** `SYSCLK = 168 MHz`, `APB1 Timer Clocks = 84 MHz`.
2. **Timers → TIM4:** `Channel 1 = PWM Generation CH1` trên `PD12`, `Prescaler = 83`, `Counter Period = 999`, `Pulse = 500`, `CH Polarity = High`, `Auto-reload preload = Enable`.
3. **Timers → TIM3:** `Channel 1 = Input Capture direct mode` trên `PC6`, `Prescaler = 83`, `Counter Period = 65535`, `Polarity = Rising Edge`, `IC Selection = Direct`, `Prescaler Division Ratio = No division`, `Input Filter = 3`.
4. **TIM3 → NVIC Settings:** Tích chọn `TIM3 global interrupt` (Preemption Priority `2`).
5. **GPIO:** `PA6` = `GPIO_Output` (ban đầu `High` để tắt LED1 Active-Low), `PE4` = `GPIO_Input` (`Pull-up`).

### 4.2 Mã nguồn HAL (`main.c`)
```c
static volatile uint16_t s_rise_prev = 0U, s_high = 0U, s_period = 0U;
static volatile uint8_t  s_ic_step   = 0U, s_ready = 0U, s_overcap = 0U;
volatile uint32_t g_hal_freq_hz  = 0U;
volatile float    g_hal_duty_pct = 0.0f;

*(Trong dự án STM32CubeMX, `TIM3_IRQHandler()` đã được sinh sẵn trong `stm32f4xx_it.c`; sinh viên **sửa trực tiếp hàm hiện có trong `stm32f4xx_it.c`**, không định nghĩa thêm một hàm trùng tên trong `main.c` để tránh lỗi multiple definition khi liên kết.)*

```c
/* Đặt trong stm32f4xx_it.c (sửa trực tiếp hàm TIM3_IRQHandler do CubeMX sinh) */
void TIM3_IRQHandler(void)
{
    /* Kiểm tra và xử lý cờ Overcapture CC1OF trước khi HAL gọi Callback */
    if (__HAL_TIM_GET_FLAG(&htim3, TIM_FLAG_CC1OF) != RESET) {
        __HAL_TIM_CLEAR_FLAG(&htim3, TIM_FLAG_CC1OF); /* Macro HAL tương đương TIM3->SR = ~TIM_SR_CC1OF */
        (void)HAL_TIM_ReadCapturedValue(&htim3, TIM_CHANNEL_1);
        s_overcap++;
        s_ready   = 0U;             /* Xóa trạng thái dữ liệu cũ */
        s_ic_step = 0U;
        __HAL_TIM_SET_CAPTUREPOLARITY(&htim3, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_RISING);
        __HAL_TIM_CLEAR_FLAG(&htim3, TIM_FLAG_CC1IF);
        return;                     /* Không để HAL gọi Callback xử lý nhầm mẫu cũ */
    }
    HAL_TIM_IRQHandler(&htim3);
}

void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim)
{
    if ((htim->Instance == TIM3) && (htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1)) {
        uint16_t cap = (uint16_t)HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
        uint16_t arr = (uint16_t)__HAL_TIM_GET_AUTORELOAD(htim);

        if (s_ic_step == 0U) {
            s_rise_prev = cap;
            s_ic_step   = 1U;
            __HAL_TIM_SET_CAPTUREPOLARITY(htim, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_FALLING);
        } else if (s_ic_step == 1U) {
            s_high    = Timer_GetDelta(cap, s_rise_prev, arr);
            s_ic_step = 2U;
            __HAL_TIM_SET_CAPTUREPOLARITY(htim, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_RISING);
        } else {
            s_period    = Timer_GetDelta(cap, s_rise_prev, arr);
            s_rise_prev = cap;
            s_ready     = 1U;
            s_ic_step   = 1U;
            __HAL_TIM_SET_CAPTUREPOLARITY(htim, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_FALLING);
        }
    }
}
```
Trình tự khởi tạo và vòng lặp xử lý trong `main.c`:
```c
int main(void)
{
    const uint16_t duty_lut[3] = { 250U, 500U, 750U };
    uint8_t  duty_idx = 1U;
    GPIO_PinState k0_prev = GPIO_PIN_SET;
    uint32_t last_k0_ms = 0U;

    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_TIM4_Init();
    MX_TIM3_Init();

    if (HAL_TIM_PWM_Start(&htim4, TIM_CHANNEL_1) != HAL_OK) { Error_Handler(); }
    if (HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1) != HAL_OK) { Error_Handler(); }

    while (1) {
        /* 1. Đọc nút K0 (PE4) chống dội không chặn 30 ms -> đổi Duty TIM4 */
        GPIO_PinState k0_now = HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4);
        if ((k0_now == GPIO_PIN_RESET) && (k0_prev == GPIO_PIN_SET) && ((HAL_GetTick() - last_k0_ms) >= 30U)) {
            last_k0_ms = HAL_GetTick();
            duty_idx   = (uint8_t)((duty_idx + 1U) % 3U);
            __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_1, duty_lut[duty_idx]);
        }
        k0_prev = k0_now;

        /* 2. Báo lỗi Overcapture hoặc tính toán & cập nhật LED PA6 */
        if (s_overcap != 0U) {
            HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET); /* Sáng cố định báo lỗi */
        }

        if (s_ready != 0U) {
            uint32_t primask = __get_PRIMASK();
            __disable_irq();
            uint16_t h = s_high;
            uint16_t p = s_period;
            s_ready    = 0U;
            __set_PRIMASK(primask);

            if ((p > 0U) && (h <= p)) {
                g_hal_freq_hz  = 1000000UL / (uint32_t)p;
                g_hal_duty_pct = (100.0f * (float)h) / (float)p;
                if (s_overcap == 0U) {
                    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
                }
            }
        }
    }
}
```

---

## 5. QUY TRÌNH THỰC HÀNH 7 BƯỚC VÀ KIỂM CHỨNG DEBUGGER

Sinh viên thực hiện đủ 7 bước bắt buộc sau và ghi kết quả vào bảng thực nghiệm:
1. **Phân tích yêu cầu & dự đoán:** Tính tay giá trị mong đợi của `TIM4->CCR1`, `TIM3->PSC`, `TIM3->ARR`, `g_high_ticks`, `g_period_ticks`, `g_freq_hz`, `g_duty_pct` cho 4 trường hợp kiểm thử ở Bảng 5.1.
2. **Viết chương trình:** Triển khai Phần 1 (CMSIS) và Phần 2 (HAL).
3. **Biên dịch & xử lý lỗi:** Biên dịch ở chế độ Debug (`-O0`/`-Og`), đảm bảo `0 Errors, 0 Warnings`.
4. **Nạp & chạy kiểm tra:** Nối dây `PD12 → PC6`, nạp chương trình qua ST-Link V2.
5. **Quan sát bằng Debugger:**
   - Mở *SFRs → TIM3 & TIM4*: xác nhận `TIM4->CR1.CEN = 1`, `TIM3->CCMR1.CC1S = 01b`, `TIM3->CCER.CC1E = 1`.
   - Đặt Breakpoint ngay **trước** và **sau** dòng đọc `TIM3->CCR1` trong `TIM3_IRQHandler()` để kiểm chứng lệnh đọc trong chương trình tự xóa `TIM3->SR.CC1IF` về `0` *(lưu ý phân biệt với việc mở cửa sổ SFR/Peripheral của Debugger: thao tác đọc thanh ghi từ Debugger cũng có thể làm xóa cờ `CC1IF`, vì vậy không dùng cửa sổ SFR thay cho bước kiểm chứng trong mã nguồn)*.
   - Theo dõi *Live Expressions*: `g_high_ticks`, `g_period_ticks`, `g_freq_hz`, `g_duty_pct`, `g_overcap_cnt`.
   - **Kiểm chứng `CC1OF` (tách riêng với chế độ `DBG_TIM3_STOP`, không chèn trễ chặn vào ISR):**
     - *Trường hợp 1 (Hoạt động bình thường):* Bật `DBG_TIM3_STOP`, đặt Breakpoint và quan sát Timer dừng theo cấu hình Debug.
     - *Trường hợp 2 (Overcapture):* Tắt `DBG_TIM3_STOP`, dừng CPU tại Breakpoint trong khi `TIM3` vẫn tiếp tục chạy, sau đó cho chạy tiếp (`Run`) và kiểm tra `CC1OF` *(lưu ý kết quả phụ thuộc thời điểm dừng và cơ chế Debugger)*.
6. **Đối chiếu kết quả thực tế với dự đoán:** Điền Bảng 5.1 và giải thích mọi sai lệch (gồm sai số lượng tử hóa `±1 tick`, ảnh hưởng bộ lọc `IC1F` và đồng bộ cạnh).
7. **Ghi nhận lỗi & cách khắc phục:** Liệt kê ít nhất 1 lỗi gặp phải (hoặc tự tạo lỗi cấu hình như tắt `CC1E` hoặc sai `AF`) và bằng chứng Debugger đã dùng để khoanh vùng.

### Bảng 5.1: Bảng kiểm thử thực nghiệm (Test Sheet)
| Trường hợp | Cấu hình `TIM4` (`PSC / ARR / CCR1`) | Lý thuyết (`f`, `t_HIGH`, `Duty`) | Đo được trên `TIM3` (`g_period_ticks`, `g_high_ticks`) | Kết quả tính (`f`, `Duty`) | Trạng thái mẫu (Hợp lệ / Overcapture) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **Test 1** | `83 / 999 / 250` | `1000 Hz`, `250 µs`, `25,0%` | `...` / `...` | `...` | `...` |
| **Test 2** | `83 / 999 / 500` | `1000 Hz`, `500 µs`, `50,0%` | `...` / `...` | `...` | `...` |
| **Test 3** | `83 / 999 / 750` | `1000 Hz`, `750 µs`, `75,0%` | `...` / `...` | `...` | `...` |
| **Test 4** | `83 / 4999 / 1500` | `200 Hz`, `1500 µs`, `30,0%` | `...` / `...` | `...` | `...` |
| **Test 5** | `83 / 8332 / 4166` (~`119,995 Hz`, Duty `~50%`) + đặt `TIM3->ARR = 9999` (`T_tràn = 10 ms`) | `≈ 120 Hz`, `~4166 µs`, `~50%` | Quan sát nhiều chu kỳ và chọn cặp cạnh có **`C2 < C1`** để kiểm chứng `Timer_GetDelta()` | `...` | `...` |

*(Lưu ý Test 5: Chu kỳ `8,33 ms` nhỏ hơn chu kỳ tràn `10 ms` của `TIM3` khi `ARR = 9999` nên không phải mọi cặp cạnh đều đi qua điểm tràn; sinh viên cần quan sát nhiều chu kỳ để bắt gặp và kiểm chứng đúng trường hợp `C2 < C1`.)*

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Triệu chứng | Nguyên nhân gốc | Cách kiểm tra trên Debugger & xử lý |
| :--- | :--- | :--- |
| Không bao giờ vào `TIM3_IRQHandler()` | Chưa bật `TIM3->CCER.CC1E`, `DIER.CC1IE`, `NVIC->ISER`; hoặc `PD12` chưa phát xung; hoặc `PC6` sai `AF2`. | Xem `TIM4->CR1.CEN` và `TIM4->CCER.CC1E`; xem `GPIOC->AFR[0]` bit `[27:24] = 0x2`. |
| `g_freq_hz` sai gấp đôi hoặc một nửa | Nhầm `TIMCLK` (`42 MHz` thay vì `84 MHz`), hoặc quên đổi cực tính sườn trong ISR. | Kiểm tra `TIM3->PSC = 83` và quan sát bit `TIM3->CCER.CC1P` đảo `0 ↔ 1` mỗi lần vào ngắt. |
| `g_overcap_cnt` tăng liên tục | Dừng Breakpoint lâu làm cạnh mới đến trước khi đọc `CCR1`, hoặc ISR quá dài. | Khi đo thực tế không đặt Breakpoint chặn; chỉ dùng *Live Expressions* để theo dõi biến. |
| Kết quả sai khi đặt `TIM3->ARR = 9999` | Vẫn dùng phép trừ `(uint16_t)(c2 - c1)` (chỉ đúng khi `ARR = 0xFFFF`). | Thay bằng công thức có nhánh theo `ARR`: `(ARR + 1 - c1) + c2` khi `c2 < c1`. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. Vì sao trong bài thực hành này sử dụng **hai Timer độc lập** (`TIM4` để phát PWM và `TIM3` để đo Input Capture)? Trong trường hợp nào có thể sử dụng các kênh khác nhau của cùng một Timer?
2. Vì sao khi `TIM3->ARR = 0xFFFF` và chu kỳ tín hiệu `< 65,536 ms`, phép trừ `(uint16_t)(c2 - c1)` vẫn cho kết quả đúng kể cả khi `c2 < c1`? Điều kiện nào làm phép trừ này sai?
3. So sánh vai trò của thanh ghi `CCRx` ở `TIM4` (Chương 07 – Output Compare/PWM) và ở `TIM3` (Chương 08 – Input Capture).
4. Khi đọc `TIM3->CCR1` trong ISR, cờ `CC1IF` thay đổi ra sao? Cờ `CC1OF` báo hiệu sự cố gì và phải xóa bằng cách nào?

---

## 8. BÀI TẬP MỞ RỘNG (KHÔNG BẮT BUỘC)

- **Mở rộng 1 – PWM Input Mode:** Thay thuật toán đổi cực tính bằng chế độ **PWM Input Mode** trên `TIM3`: `CH1` Direct Input bắt sườn lên, `CH2` Indirect Input bắt sườn xuống, `Slave Reset Mode` dùng cạnh lên làm mốc reset `CNT` — đọc trực tiếp chu kỳ từ `CCR1` và độ rộng mức `HIGH` từ `CCR2`.
- **Mở rộng 2 – Đo tần số rất thấp (`10 Hz`):** Đổi `TIM4` sang `10 Hz` (`PSC = 8399`, `ARR = 999`) và mở rộng `TIM3` kết hợp ngắt Update (`UIE`) để đếm số lần tràn, sau đó ghép số lần tràn với giá trị `CCR` để đo chính xác tín hiệu có chu kỳ dài hơn `65,536 ms`.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Đạt yêu cầu (Đầy đủ) | Chưa đạt | Trọng số |
| :--- | :--- | :--- | :---: |
| **Cấu hình phát PWM (`TIM4`) & đo IC (`TIM3`)** | Cấu hình đúng `TIMCLK = 84 MHz`, `PD12`/`PC6` (`AF2`), `PA6`/`PE4`, chạy được cả CMSIS và HAL | Thiếu một trong hai cấp độ hoặc sai cấu hình chân/clock | **30%** |
| **Đo đúng 4 đại lượng & xử lý tràn** | Đo đúng `T`, `f`, `t_HIGH`, `Duty` ở cả Test 1–4; xử lý đúng Test 5 (`ARR = 9999`) với `Timer_GetDelta()` | Chỉ đo được tần số, chưa đo Duty hoặc sai khi tràn | **30%** |
| **Kiểm chứng Debugger & xử lý `CC1OF`** | Kiểm chứng `SFRs` và `CC1IF` tự xóa khi đọc `CCR1` trong hoạt động bình thường; hiểu nguyên nhân, cách phát hiện và xóa `CC1OF` *(phép thử tạo lỗi có kiểm soát đánh giá riêng)* | Chỉ chạy không đối chiếu Debugger | **25%** |
| **Trả lời vấn đáp & giải thích sai số** | Giải thích đúng chiều dữ liệu `CCRx` (OC vs IC), ảnh hưởng bộ lọc `IC1F`/lượng tử hóa và vai trò ISR | Không giải thích được mã nguồn đã viết | **15%** |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 11)**
> [← Lab7b – Phát xung PWM điều khiển LED và Servo](Lab7b%20-%20Dieu%20che%20PWM%20dieu%20khien%20LED%20va%20Servo.md) | [📖 Lý thuyết Chương 08](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2008%20%28Mới%29%20-%20Input%20Capture%20và%20Đo%20lường%20Tín%20hiệu.md) | [Bài tiếp: Lab9 – Tích hợp hệ thống FSM và Kỹ thuật Debugger →](Lab9%20-%20Tich%20hop%20he%20thong%20FSM%20va%20ky%20thuat%20Debugger.md)
