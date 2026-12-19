> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 06: Timer cơ bản và đa năng](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | [[Lab 06A - Ngat ngoai EXTI va NVIC Bare-metal va HAL|← Lab 06A (Ngắt EXTI & NVIC)]] | [[Lab 07B - Dem su kien ngoai Counter Event dung Timer|Bài tiếp: Lab 07B (Timer Counter Event) →]]

---

# Bài Thực hành Lab 07A: Định thời Timer tạo ngắt chu kỳ 1 giây — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 7** (`Phần A: TIM6 Polling`) & **Buổi 8** (`Phần B: TIM6 Update Interrupt` + `Phần C: Mở rộng TIM2 32-bit`) — `Chương 06`.
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 06 (Mới)** (Timers cơ bản và đa năng) và hoàn thành **Lab 05A**, **Lab 06A**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát và làm chủ khối tạo cơ sở thời gian (Time-Base Generator) trên vi điều khiển STM32F407VET6 thông qua bộ định thời cơ bản TIM6 ($16\text{-bit}$) và mở rộng với TIM2 ($32\text{-bit}$). Nội dung thực hành gồm lập trình tạo khoảng thời gian trễ chính xác và ngắt định kỳ chu kỳ $1.0\text{ giây}$ để đảo trạng thái LED1 Onboard (**PA6**) và LED2 Onboard (**PA7**) bằng hai phương pháp: **Bare-metal CMSIS** (can thiệp trực tiếp các thanh ghi `RCC`, `TIMx_PSC`, `TIMx_ARR`, `TIMx_DIER`, `TIMx_SR`, `TIMx_CR1` và `NVIC`) và **Thư viện chuẩn HAL** (`HAL_TIM_Base_Init`, `HAL_TIM_Base_Start_IT`, `HAL_TIM_PeriodElapsedCallback`). Đo đạc, phân tích độ chính xác và jitter bằng Keil C Watch Window và máy hiện sóng Oscilloscope.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. **Hiểu rõ cấu trúc Time-Base Unit:** Nắm vững nguyên lý hoạt động của bộ chia tần Prescaler (PSC), thanh ghi tự động nạp lại Auto-Reload Register (ARR), bộ đếm Counter (CNT) và cơ chế bộ đệm hai tầng Shadow Registers.
> 2. **Làm chủ Clock Tree cho hệ thống Timers:** Giải thích chính xác cơ chế mạch nhân đôi tần số tự động (*Clock Doubler / Multiplier*) trên bus APB1/APB2 và tính toán chính xác tần số xung nhịp cơ sở $F_{\text{TIMCLK}} = 84\text{ MHz}$ (khi bus APB1 chạy $42\text{ MHz}$).
> 3. **Thiết kế cơ sở thời gian chuẩn:** Tính toán chính xác giá trị $PSC = 8399$ và $ARR = 9999$ để tạo ra nhịp đếm $10\text{ kHz}$ và chu kỳ ngắt chính xác $1.0\text{ s}$ ($1000\text{ ms}$).
> 4. **Phân biệt cơ chế xóa cờ ngắt:** Hiểu sâu sắc sự khác biệt giữa cơ chế **rc_w0** (Read / Clear by writing 0) trên thanh ghi trạng thái Timer `TIMx->SR` và cơ chế **W1C** (Write 1 to Clear) của ngắt ngoài `EXTI->PR`.
> 5. **Nắm vững quy trình cấu hình Bare-metal 6 bước:** Cấp Clock ngoại vi $\rightarrow$ Nạp PSC/ARR $\rightarrow$ Tạo sự kiện đồng bộ Shadow Register và "Khóa đuôi" cờ rác $\rightarrow$ Cấu hình cho phép ngắt (DIER) $\rightarrow$ Kích hoạt NVIC $\rightarrow$ Bật bộ đếm (CEN).
> 6. **Lập trình thành thạo với thư viện HAL:** Cấu hình Time-Base bằng STM32CubeMX, khởi tạo ngắt với `HAL_TIM_Base_Start_IT()`, xử lý phân luồng trong callback `HAL_TIM_PeriodElapsedCallback()`.
> 7. **Đo kiểm thực nghiệm:** Sử dụng Keil C Watch Window để giám sát thanh ghi thời gian thực và dùng Oscilloscope đo đạc chu kỳ sóng vuông ngõ ra, kiểm chứng sai số thời gian $< 0.1\%$ và độ ổn định tần số.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn LED1 (PA6 Pin 31), LED2 (PA7 Pin 32), thạch anh HSE 8 MHz |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Cáp bus nạp SWD nối Header P1 |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số kênh đôi (băng thông $\ge 20\text{ MHz}$) | 01 | Đo kiểm chu kỳ xung vuông ngõ ra tại PA6 |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp nguồn 5V DC | 01 | Cấp nguồn nuôi bo mạch qua cổng USB |
| 5 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt driver ST-Link USB |

### 1.2 Sơ đồ kết nối phần cứng và thiết bị đo kiểm

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                    STM32F407VET6 (LQFP100)                              │
│                                                                         │
│  [NGOẠI VI NỘI BỘ]                                                      │
│  APB1 = 42 MHz → xung Timer ×2 = 84 MHz ──► TIM6 (Basic Timer)          │
│                                              │                          │
│                                              └──► Update Event mỗi 1.0s │
│                                                    │                    │
│                                                    └──► NVIC IRQ 54     │
│                                                                         │
│  [NGÕ RA CHỈ THỊ ONBOARD]                                               │
│  3.3V ───[ LED1 (D1) Onboard ]───[ R 1kΩ ]─── PA6 (Pin 31)              │ ──► Sink Active-Low
│  3.3V ───[ LED2 (D3) Onboard ]───[ R 1kΩ ]─── PA7 (Pin 32)              │ ──► Sink Active-Low
│  → Mỗi chu kỳ ngắt 1s: Đảo trạng thái LED1 (PA6)                        │
└─────────────────────────────────────────────────────────────────────────┘
          │ (PA6)                               │ (GND)
          ▼                                     ▼
   ┌─────────────┐                       ┌─────────────┐
   │ Que đo CH1  │ (Oscilloscope)        │ Kẹp mass ⏚  │
   └─────────────┘                       └─────────────┘

    MẠCH NẠP ST-LINK V2 RỜI ──► CẮM VÀO HEADER P1 TRÊN BO MẠCH F4VE:
    ┌──────────────────────┐             ┌─────────────────────┐
    │  Chân ST-Link V2     │             │  Header P1 trên Kit │
    ├──────────────────────┤             ├─────────────────────┤
    │  Pin 1: VCC (3.3V)   │ ──────────► │  Chân 1: 3V3        │
    │  Pin 2: SWDIO        │ ──────────► │  Chân 2: PA13 (SWD) │
    │  Pin 6: SWCLK        │ ──────────► │  Chân 3: PA14 (SWC) │
    │  Pin 4: GND          │ ──────────► │  Chân 4: GND        │
    │  Pin 5: NRST         │ ──────────► │  Chân 5: RESET      │
    └──────────────────────┘             └─────────────────────┘
```

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI

### 2.1 Cấu trúc Clock cấp cho Timer trên Bus APB1

Trên vi điều khiển STM32F407 cấu hình hoạt động ở tần số cực đại $168\text{ MHz}$:
- Xung nhịp hệ thống $\text{SYSCLK} = \text{HCLK} = 168\text{ MHz}$.
- Trục bus ngoại vi **APB1** có tần số tối đa $42\text{ MHz}$ (Hệ số chia $\text{APB1 Prescaler} = /4$).
- Mạch nhân tần số phần cứng tự động kiểm tra: Vì hệ số chia bus $\text{PPRE1} \neq 1$ ($/4 \neq 1$), mạch nhân đôi được kích hoạt tự động:
  $$F_{\text{TIMCLK(APB1)}} = 2 \times F_{\text{PCLK1}} = 2 \times 42\text{ MHz} = 84\text{ MHz}$$
- Toàn bộ các bộ định thời thuộc bus APB1 (**TIM2, TIM3, TIM4, TIM5, TIM6, TIM7, TIM12, TIM13, TIM14**) đều nhận xung nhịp nội cấp vào khối Time-Base là **$84\text{ MHz}$**.

```text
[HSE 8MHz / HSI 16MHz] ──► [PLL] ──► SYSCLK (168 MHz)
                                          │
                                          ▼ [AHB Prescaler /1]
                                     HCLK (168 MHz)
                                          │
                                          ▼ [APB1 Prescaler /4]
                                     PCLK1 (42 MHz)
                                          │
                         [Bộ nhân đôi: nếu Div > 1 → x2]
                                          │
                                          ▼
                      F_TIMCLK = 84 MHz  (Cấp cho TIM6, TIM2, TIM3...)
```

### 2.2 Công thức tính toán thông số Time-Base Unit ($PSC = 8399, ARR = 9999$)

Khối cơ sở thời gian hoạt động theo nguyên lý đếm tiến:
1. **Tần số nhịp đếm của bộ đếm CNT ($f_{\text{CNT}}$ — tín hiệu CK_CNT):**
   $$f_{\text{CNT}} = \frac{F_{\text{TIMCLK}}}{PSC + 1}$$
   *Chu kỳ của 1 bước nhảy (tick):* $T_{\text{tick}} = \frac{1}{f_{\text{CNT}}} = \frac{PSC + 1}{F_{\text{TIMCLK}}}$

2. **Chu kỳ sự kiện cập nhật tràn bộ đếm (Update Event - UEV):**
   Bộ đếm $CNT$ đếm tăng từ $0$ lên đến $ARR$, sau đó tràn về $0$ và sinh cờ tràn $UIF$. Tổng số bước đếm trong một chu kỳ là $(ARR + 1)$.
   $$T_{\text{overflow}} = (ARR + 1) \times T_{\text{tick}} = \frac{(PSC + 1) \times (ARR + 1)}{F_{\text{TIMCLK}}}$$
   $$f_{\text{overflow}} = \frac{F_{\text{TIMCLK}}}{(PSC + 1) \times (ARR + 1)}$$

> [!TIP] **Giải thích chi tiết vì sao chọn $PSC = 8399$ và $ARR = 9999$:**
> - Nguồn xung cấp cho TIM6 là $F_{\text{TIMCLK}} = 84\text{ MHz} = 84\,000\,000\text{ Hz}$.
> - Yêu cầu bộ đếm chạy ở tần số nhịp đếm tròn $10\text{ kHz}$ ($10\,000\text{ xung/giây}$, mỗi tick ứng với $T_{tick} = 0.1\text{ ms} = 100\text{ }\mu\text{s}$):
>
$$PSC + 1 = \frac{84\,000\,000}{10\,000} = 8400 \implies PSC = 8400 - 1 = 8399$$
>
> - Để tạo chu kỳ ngắt chính xác $T = 1.0\text{ giây} = 1000\text{ ms}$:
>
$$ARR + 1 = \frac{T}{T_{tick}} = \frac{1000\text{ ms}}{0.1\text{ ms}} = 10\,000 \implies ARR = 10\,000 - 1 = 9999$$
> - Giá trị $9999 \le 65535$ nằm gọn trong thanh ghi $16\text{-bit}$ của TIM6!

### 2.3 Bản đồ thanh ghi bộ định thời TIM6 (Địa chỉ tuyệt đối trên STM32F407)

Khối Basic Timer TIM6 có địa chỉ cơ sở tại `0x4000 1000` trên bus APB1:

| Tên thanh ghi | Địa chỉ tuyệt đối | Ký hiệu CMSIS | Kiểu truy xuất | Chức năng chi tiết |
|:--------------|:-----------------:|:--------------|:--------------:|:-------------------|
| **RCC_APB1ENR** | `0x4002 3840` | `RCC->APB1ENR` | R/W | Bit 4 (`TIM6EN`): Cấp xung Clock cho TIM6 |
| **TIM6_CR1** | `0x4000 1000` | `TIM6->CR1` | R/W | Bit 0 (`CEN`): Bật/Tắt bộ đếm; Bit 7 (`ARPE`): Đệm ARR |
| **TIM6_CR2** | `0x4000 1004` | `TIM6->CR2` | R/W | Bit [6:4] (`MMS`): Chọn tín hiệu kích TRGO (kết nối DAC/ADC) |
| **TIM6_DIER** | `0x4000 100C` | `TIM6->DIER` | R/W | Bit 0 (`UIE`): Cho phép ngắt cập nhật tràn (Update Interrupt) |
| **TIM6_SR** | `0x4000 1010` | `TIM6->SR` | **rc_w0** | Bit 0 (`UIF`): Cờ ngắt tràn. **Xóa bằng cách ghi 0!** |
| **TIM6_EGR** | `0x4000 1014` | `TIM6->EGR` | W (Chỉ ghi) | Bit 0 (`UG`): Ép sinh sự kiện cập nhật để nạp Shadow Register |
| **TIM6_CNT** | `0x4000 1024` | `TIM6->CNT` | R/W | Thanh ghi chứa giá trị đếm hiện thời (16-bit) |
| **TIM6_PSC** | `0x4000 1028` | `TIM6->PSC` | R/W | Thanh ghi hệ số chia tần số Prescaler (16-bit) |
| **TIM6_ARR** | `0x4000 102C` | `TIM6->ARR` | R/W | Thanh ghi nạp lại chu kỳ tự động (16-bit) |
| **NVIC_ISER[1]** | `0xE000 E104` | `NVIC->ISER[1]` | R/W | Bit 22: Kích hoạt kênh ngắt số 54 (`TIM6_DAC_IRQn`) |
| **NVIC_IP[54]** | `0xE000 E436` | `NVIC->IP[54]` | R/W | Byte quy định độ ưu tiên ngắt của `TIM6_DAC_IRQn` |

> [!CAUTION] **ĐIỂM NHẤN CỐT LÕI: Phân biệt cơ chế xóa cờ rc_w0 và W1C**
> - **EXTI->PR (Ngắt ngoài):** Cơ chế **W1C** (Write 1 to Clear) $\rightarrow$ Ghi bit `1` vào để xóa cờ: `EXTI->PR = (1UL << 0);`.
> - **TIMx->SR (Bộ định thời Timer):** Cơ chế **rc_w0** (Read / Clear by software writing 0) $\rightarrow$ Ghi bit `0` để xóa cờ: **`TIM6->SR = ~TIM_SR_UIF;`** *(tránh dùng `&=` đọc–sửa–ghi trên các Timer đa năng có nhiều cờ thay đổi đồng thời)*.
>   Nếu viết `TIM6->SR |= TIM_SR_UIF;` (ghi 1) thì cờ `UIF` **không hề bị xóa**, dẫn đến việc CPU vừa thoát khỏi ISR sẽ bị kéo quay ngược lại ISR vô hạn lần làm **treo hệ thống**!

---

## 3. PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

> [!IMPORTANT] **Giả thiết xung nhịp cho Phần 1:**
> Các giá trị `PSC = 83` (Polling) và `PSC = 8399` (Interrupt) được tính cho cấu hình chuẩn **`SYSCLK = 168 MHz` (`APB1 TIMCLK = 84 MHz`)**. Phải bảo đảm hàm cấu hình Clock Tree (`SystemClock_Config()`) đã chạy trước khi khởi tạo Timer.

### 3.1 Phần A (Buổi 7): Delay phần cứng bằng kỹ thuật Polling cờ `UIF`

Phương pháp Polling phù hợp khi cần một hàm trễ chuẩn xác từng microsecond/millisecond mà không cần sử dụng ngắt, thay thế hoàn toàn các vòng lặp `NOP` vô định.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 07A – PHẦN 1.1: BARE-METAL CMSIS (POLLING DELAY)
 * Ngoại vi: TIM6 (Basic Timer) trên Bus APB1 (84 MHz)
 * Mục tiêu: Xây dựng hàm trễ phần cứng chính xác TIM6_Delay_ms() bằng Polling UIF
 * Kit: STM32F407VET6 (F4VE) – LED1: PA6 (Active-Low)
 * ============================================================================== */

#include "stm32f4xx.h"

/* Cấu hình chân LED1 (PA6) Onboard */
static void GPIO_LED_Init(void) {
    /* 1. Cấp xung clock cho GPIOA qua bus AHB1 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* 2. Cấu hình PA6 làm Output Push-Pull, Low speed */
    GPIOA->MODER &= ~(3UL << (6 * 2));
    GPIOA->MODER |=  (1UL << (6 * 2));    // 01: Output
    GPIOA->OTYPER &= ~(1UL << 6);         // Push-Pull
    GPIOA->OSPEEDR &= ~(3UL << (6 * 2));  // Low speed
    GPIOA->PUPDR &= ~(3UL << (6 * 2));    // No pull

    /* Trạng thái ban đầu: Kéo HIGH để TẮT LED1 (Active-Low) */
    GPIOA->BSRR = (1UL << 6);
}

/* Khởi tạo TIM6 cơ sở thời gian 1 tick = 1 microsecond (1 us) */
static void TIM6_Polling_Init(void) {
    /* 1. Cấp clock cho TIM6 trên bus APB1 (F_TIMCLK = 84 MHz) */
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;

    /* 2. Cấu hình Prescaler để tần số đếm f_CNT = 1 MHz (chu kỳ 1 tick = 1 us)
     * PSC = (84 MHz / 1 MHz) - 1 = 84 - 1 = 83 */
    TIM6->PSC = 83;

    /* 3. Không dùng ngắt, tắt chế độ đệm ARR */
    TIM6->CR1 = 0;
}

/* Hàm delay millisecond chính xác dựa trên TIM6 */
void TIM6_Delay_ms(uint16_t ms) {
    for (uint16_t i = 0; i < ms; i++) {
        /* Cần đếm 1000 us = 1 ms -> nạp ARR = 1000 - 1 = 999 */
        TIM6->ARR = 999;
        
        /* Reset bộ đếm CNT về 0 */
        TIM6->CNT = 0;
        
        /* Ép nạp ngay cấu hình vào Shadow Register */
        TIM6->EGR = TIM_EGR_UG;
        
        /* QUAN TRỌNG: Lệnh UG tự động bật cờ UIF lên 1!
         * Ta phải xóa cờ UIF ngay lập tức theo cơ chế rc_w0 (ghi 0) */
        TIM6->SR = ~TIM_SR_UIF;

        /* Bật bộ đếm chạy (CEN = 1) */
        TIM6->CR1 |= TIM_CR1_CEN;

        /* Chờ đến khi cờ Update Interrupt Flag (UIF) bật lên 1 (đủ 1 ms) */
        while (!(TIM6->SR & TIM_SR_UIF)) {
            // Chờ phần cứng đếm xong...
        }

        /* Tắt bộ đếm và xóa cờ tràn */
        TIM6->CR1 &= ~TIM_CR1_CEN;
        TIM6->SR   = ~TIM_SR_UIF;
    }
}

int main(void) {
    GPIO_LED_Init();
    TIM6_Polling_Init();

    while (1) {
        /* Đảo trạng thái LED1 (PA6) */
        GPIOA->ODR ^= (1UL << 6);

        /* Trễ chính xác 1000 ms (1 giây) */
        TIM6_Delay_ms(1000);
    }
}
```

---

### 3.2 Phần B (Buổi 8): Định thời Ngắt định kỳ chu kỳ 1s (Update Interrupt) bằng TIM6

Đây là phương pháp chuẩn mực trong hệ thống thời gian thực. CPU không phải đứng chờ (blocking) trong vòng lặp `while`, mà được giải phóng hoàn toàn để thực thi các tác vụ khác. Khi hết 1 giây, phần cứng Timer tự động ngắt CPU để đảo trạng thái LED.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 07A – PHẦN 1.2: BARE-METAL CMSIS (UPDATE INTERRUPT)
 * Ngoại vi: TIM6 (Basic Timer) phát ngắt chu kỳ 1.0 giây
 * F_TIMCLK: 84 MHz  |  PSC: 8399  |  ARR: 9999  |  T_INT = 1.0s
 * Kit: STM32F407VET6 (F4VE) – Điều khiển LED1 Onboard (PA6)
 * ============================================================================== */

#include "stm32f4xx.h"

/* Cờ sự kiện và biến đếm dùng chung giữa ISR và main() */
static volatile uint8_t  g_evt_tim6_1s    = 0U;
volatile uint32_t        cnt_tim6_overflow = 0U;

/* Khởi tạo GPIO cho LED1 (PA6) và LED2 (PA7) */
static void GPIO_LED_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* PA6 và PA7 Output Push-pull, Low speed */
    GPIOA->MODER &= ~((3UL << (6 * 2)) | (3UL << (7 * 2)));
    GPIOA->MODER |=  ((1UL << (6 * 2)) | (1UL << (7 * 2)));
    GPIOA->OTYPER &= ~((1UL << 6) | (1UL << 7));
    GPIOA->OSPEEDR &= ~((3UL << (6 * 2)) | (3UL << (7 * 2)));
    GPIOA->PUPDR  &= ~((3UL << (6 * 2)) | (3UL << (7 * 2)));

    /* Ban đầu kéo HIGH để TẮT cả 2 LED (Active-Low) */
    GPIOA->BSRR = (1UL << 6) | (1UL << 7);
}

/* Quy trình 6 bước chuẩn Bare-metal cấu hình Time-Base và Ngắt TIM6 */
static void TIM6_Interrupt_1s_Init(void) {
    /* -------------------------------------------------------------
     * BƯỚC 1: Cấp xung Clock cho TIM6 trên bus APB1
     * ------------------------------------------------------------- */
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;

    /* -------------------------------------------------------------
     * BƯỚC 2: Thiết lập hệ số chia Prescaler (PSC) và giá trị đỉnh (ARR)
     * F_TIMCLK = 84 MHz
     * Tần số bộ đếm mong muốn: 10 kHz (chu kỳ 0.1 ms)
     * -> PSC = (84,000,000 / 10,000) - 1 = 8400 - 1 = 8399
     * Thời gian tràn mong muốn: 1.0 giây = 1000 ms
     * -> ARR = (1.0 s / 0.1 ms) - 1 = 10,000 - 1 = 9999
     * ------------------------------------------------------------- */
    TIM6->PSC = 8399;
    TIM6->ARR = 9999;
    TIM6->CNT = 0;

    /* -------------------------------------------------------------
     * BƯỚC 3: Đồng bộ Shadow Register và Kỹ thuật "KHÓA ĐUÔI"
     * Ghi bit UG để chuyển ngay PSC và ARR từ tầng Preload vào tầng Shadow.
     * Hành động này sẽ kích hoạt cờ UIF=1. Ta PHẢI xóa cờ UIF ngay lập tức!
     * ------------------------------------------------------------- */
    TIM6->EGR = TIM_EGR_UG;        // Ghi trực tiếp vào thanh ghi chỉ ghi EGR (không dùng |=)
    TIM6->SR  = ~TIM_SR_UIF;       // Xóa cờ ngắt giả theo cơ chế rc_w0

    /* -------------------------------------------------------------
     * BƯỚC 4: Mở mặt nạ cho phép Ngắt Cập nhật (Update Interrupt Enable)
     * ------------------------------------------------------------- */
    TIM6->DIER |= TIM_DIER_UIE;

    /* -------------------------------------------------------------
     * BƯỚC 5: Cấu hình Khối quản lý ngắt NVIC
     * - Vector ngắt: TIM6_DAC_IRQn (Kênh số 54)
     * - Đặt độ ưu tiên (Priority): Ví dụ 5
     * - Bật kênh ngắt trong NVIC_ISER
     * ------------------------------------------------------------- */
    NVIC_SetPriority(TIM6_DAC_IRQn, 5);
    NVIC_EnableIRQ(TIM6_DAC_IRQn);

    /* -------------------------------------------------------------
     * BƯỚC 6: Bắt đầu kích hoạt bộ đếm chạy (CEN = 1)
     * ------------------------------------------------------------- */
    TIM6->CR1 |= TIM_CR1_CEN;
}

/* ==============================================================================
 * TRÌNH PHỤC VỤ NGẮT (ISR) — TIM6_DAC_IRQHandler
 * Ngoại vi TIM6 dùng chung đường ngắt với DAC (TIM6_DAC_IRQn, IRQ số 54)
 * ============================================================================== */
void TIM6_DAC_IRQHandler(void) {
    /* 1. Kiểm tra cờ ngắt cập nhật tràn (UIF) */
    if ((TIM6->SR & TIM_SR_UIF) != 0U) {
        /* 2. Xóa cờ UIF (rc_w0) và ghi nhận sự kiện về main() */
        TIM6->SR = ~TIM_SR_UIF;
        cnt_tim6_overflow++;
        g_evt_tim6_1s = 1U;
    }
}

int main(void) {
    GPIO_LED_Init();
    TIM6_Interrupt_1s_Init();

    while (1) {
        if (g_evt_tim6_1s != 0U) {
            uint32_t primask = __get_PRIMASK();
            __disable_irq();
            g_evt_tim6_1s = 0U;
            __set_PRIMASK(primask);

            GPIOA->ODR ^= (1UL << 6);              /* Xử lý đảo LED1 ở main() */
        }
        __WFI();                                   /* Chờ ngắt kế tiếp để tiết kiệm năng lượng */
    }
}
```

---

### 3.3 Phần C (Mở rộng): Sử dụng Timer 32-bit (TIM2) để định thì khoảng thời gian cực lớn

Các Timer 16-bit như TIM6 chỉ đếm tối đa $ARR = 65535$. Do đó, với tần số nhịp đếm $10\text{ kHz}$, thời gian tối đa mà TIM6 tạo ra được là:
$$T_{\max} = \frac{65535 + 1}{10\,000} \approx 6.55\text{ giây}$$
Nếu muốn tạo ngắt định kỳ **$60\text{ giây}$ (1 phút)** hoặc **$1\text{ giờ}$**, lập trình viên thường phải dùng thêm biến đếm phần mềm phụ. 

Tuy nhiên, trên STM32F407, **TIM2 và TIM5 sở hữu thanh ghi đếm 32-bit mở rộng**, cho phép đếm tối đa $4\,294\,967\,295$ nhịp:

```c
/* Cấu hình TIM2 (32-bit) ngắt định kỳ chính xác 60 GIÂY (1 Phút) hoàn toàn bằng phần cứng */
void TIM2_32Bit_Interrupt_60s_Init(void) {
    /* 1. Cấp xung nhịp cho TIM2 (Bus APB1: 84 MHz) */
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;

    /* 2. Cấu hình PSC để tần số đếm là 10 kHz (1 tick = 0.1 ms) */
    TIM2->PSC = 8399;

    /* 3. Với chu kỳ 60 giây = 60,000 ms = 600,000 tick:
     * ARR = 600,000 - 1 = 599,999 (Vượt xa giới hạn 65535 của Timer 16-bit, 
     * nhưng hoàn toàn vừa vặn trong thanh ghi 32-bit của TIM2!) */
    TIM2->ARR = 599999;
    TIM2->CNT = 0;

    /* 4. Đồng bộ và xóa cờ rác */
    TIM2->EGR = TIM_EGR_UG;
    TIM2->SR  = ~TIM_SR_UIF;

    /* 5. Cho phép ngắt TIM2 và kích hoạt NVIC */
    TIM2->DIER |= TIM_DIER_UIE;
    NVIC_SetPriority(TIM2_IRQn, 6);
    NVIC_EnableIRQ(TIM2_IRQn);

    /* 6. Bật bộ đếm TIM2 */
    TIM2->CR1 |= TIM_CR1_CEN;
}

void TIM2_IRQHandler(void) {
    if ((TIM2->SR & TIM_SR_UIF) != 0U) {
        TIM2->SR = ~TIM_SR_UIF;
        GPIOA->ODR ^= (1UL << 7);                  /* Ví dụ tối giản đảo trực tiếp; khuyến nghị chuyển về main() khi tích hợp */
    }
}
```

---

## 4. PHẦN 2: LẬP TRÌNH THỰC HÀNH VỚI THƯ VIỆN CHUẨN HAL

### 4.1 Cấu hình dự án bằng STM32CubeMX

1. **Khởi tạo chân GPIO:**
   - Chân `PA6`: Cấu hình `GPIO_Output`, gán Label `LED1` (LED Onboard Pin 31 LQFP100).
   - Chân `PA7`: Cấu hình `GPIO_Output`, gán Label `LED2` (LED Onboard Pin 32 LQFP100).
2. **Cấu hình Clock Tree:**
   - Chọn thạch anh ngoài `HSE` = 8 MHz.
   - Thiết lập `PLLCLK` $\rightarrow$ `SYSCLK` = 168 MHz.
   - `APB1 Prescaler` = /4 $\rightarrow$ `APB1 peripheral clocks` = 42 MHz $\rightarrow$ **`APB1 Timer clocks` = 84 MHz**.
3. **Cấu hình Bộ định thời TIM6:**
   - Nhóm `Timers` $\rightarrow$ Chọn `TIM6`.
   - Tích chọn mục `Activated`.
   - Tại tab **Parameter Settings**:
     - `Prescaler (PSC - 16 bits value)`: `8399`
     - `Counter Mode`: `Up`
     - `Counter Period (AutoReload Register - 16 bits value)`: `9999`
     - `auto-reload preload`: `Enable`
   - Tại tab **NVIC Settings**:
     - Tích chọn `TIM6 DAC global interrupt` $\rightarrow$ `Enabled`.
     - `Preemption Priority`: `5`, `Sub Priority`: `0`.
4. **Sinh mã nguồn (Generate Code):** Nhấn **GENERATE CODE** để tạo project cho Keil MDK-ARM.

![Cấu hình TIM6 trên STM32CubeMX](../images/lab07a/fig_cubemx_tim6.png)

---

### 4.2 Mã nguồn hoàn chỉnh phía HAL

Trong file `main.c`:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
/* USER CODE END Includes */

/* Khai báo biến xử lý cấu hình Timer của HAL */
TIM_HandleTypeDef htim6;

/* Biến đếm ngắt toàn cục */
volatile uint32_t hal_tim6_ticks = 0;

void SystemClock_Config(void);
static void MX_GPIO_Init(void);
static void MX_TIM6_Init(void);

int main(void)
{
  /* Khởi tạo thư viện HAL, cấu hình Flash prefetch và SysTick */
  HAL_Init();

  /* Cấu hình System Clock 168 MHz */
  SystemClock_Config();

  /* Khởi tạo GPIO và TIM6 */
  MX_GPIO_Init();
  MX_TIM6_Init();

  /* ==============================================================================
   * KÍCH HOẠT TIMER TRONG CHẾ ĐỘ NGẮT (START TIMER WITH INTERRUPT)
   * Hàm này sẽ:
   * 1. Bật bit UIE trong TIM6->DIER
   * 2. Bật bit CEN trong TIM6->CR1
   * ============================================================================== */
  HAL_TIM_Base_Start_IT(&htim6);

  /* Vòng lặp chính */
  while (1)
  {
    /* CPU rảnh rỗi làm các công việc khác */
  }
}

static void MX_TIM6_Init(void)
{
  TIM_MasterConfigTypeDef sMasterConfig = {0};

  htim6.Instance = TIM6;
  htim6.Init.Prescaler = 8399;
  htim6.Init.CounterMode = TIM_COUNTERMODE_UP;
  htim6.Init.Period = 9999;
  htim6.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
  if (HAL_TIM_Base_Init(&htim6) != HAL_OK)
  {
    Error_Handler();
  }
  sMasterConfig.MasterOutputTrigger = TIM_TRGO_RESET;
  sMasterConfig.MasterSlaveMode = TIM_MASTERSLAVEMODE_DISABLE;
  if (HAL_TIMEx_MasterConfigSynchronization(&htim6, &sMasterConfig) != HAL_OK)
  {
    Error_Handler();
  }
}

static void MX_GPIO_Init(void)
{
  GPIO_InitTypeDef GPIO_InitStruct = {0};

  __HAL_RCC_GPIOA_CLK_ENABLE();

  /* Ban đầu kéo HIGH để TẮT cả 2 LED (Active-Low) */
  HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);

  GPIO_InitStruct.Pin = GPIO_PIN_6 | GPIO_PIN_7;
  GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
  HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
}

/* ==============================================================================
 * CALLBACK XỬ LÝ SỰ KIỆN TRÀN CHU KỲ CỦA CÁC BỘ TIMER TRONG THƯ VIỆN HAL
 * Trình tự thực thi:
 * 1. Phần cứng tràn -> Nhảy vào TIM6_DAC_IRQHandler() trong stm32f4xx_it.c
 * 2. Hàm này gọi HAL_TIM_IRQHandler(&htim6)
 * 3. HAL_TIM_IRQHandler tự động kiểm tra cờ UIF, tự động XÓA CỜ UIF bằng phần cứng,
 *    sau đó gọi hàm Callback dưới đây:
 * ============================================================================== */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
  /* BẮT BUỘC: Kiểm tra con trỏ ngoại vi để nhận diện đúng Timer gọi ngắt */
  if (htim->Instance == TIM6)
  {
    /* Đảo trạng thái LED1 (PA6) */
    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);

    hal_tim6_ticks++;
  }
}
```

---

### 4.3 So sánh đối chiếu kiến trúc Bare-metal vs HAL

| Tiêu chí phân tích | Bare-metal CMSIS | Thư viện HAL (Hardware Abstraction Layer) |
|:-------------------|:-----------------|:------------------------------------------|
| **Cơ chế gọi ngắt** | CPU nhảy thẳng từ Bảng Vector vào `TIM6_DAC_IRQHandler()` | Vector $\rightarrow$ `TIM6_DAC_IRQHandler()` $\rightarrow$ `HAL_TIM_IRQHandler()` $\rightarrow$ `HAL_TIM_PeriodElapsedCallback()` |
| **Xóa cờ ngắt (`UIF`)** | Cần tự xóa thủ công: `TIM6->SR &= ~TIM_SR_UIF;` | HAL tự động kiểm tra và xóa cờ bên trong `HAL_TIM_IRQHandler()` |
| **Thời gian trễ (Overhead)** | Cực nhỏ ($\approx 12 - 18$ chu kỳ lệnh CPU $\approx 70 - 100\text{ ns}$) | Lớn hơn do phải qua nhiều tầng hàm wrapper và kiểm tra con trỏ ($\approx 80 - 150$ chu kỳ lệnh) |
| **Dung lượng Flash/RAM** | Tiêu tốn cực ít bộ nhớ ($\approx$ vài chục bytes mã máy) | Tốn dung lượng cho struct `TIM_HandleTypeDef` và các thư viện liên kết |
| **Tính di động (Portability)** | Phụ thuộc chặt chẽ vào cấu trúc thanh ghi cụ thể của dòng chip | Dễ dàng chuyển đổi code sang STM32F1, F7, H7, G4 bằng cách tái sử dụng hàm Callback |

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Giám sát thanh ghi bằng Keil C Watch Window

1. Biên dịch chương trình và nạp xuống kit bằng mạch nạp ST-Link (`Ctrl + F5` để vào chế độ Debug).
2. Mở cửa sổ **Watch Window** (`View` $\rightarrow$ `Watch Windows` $\rightarrow$ `Watch 1`).
3. Thêm các biến và biểu thức sau vào danh sách theo dõi:
   - `cnt_tim6_overflow` (hoặc `hal_tim6_ticks`)
   - `TIM6->CNT`
   - `TIM6->ARR`
   - `TIM6->PSC`
   - `TIM6->SR`
4. Nhấn `F5` (Run) và quan sát:
   - Thanh ghi `TIM6->CNT` đếm liên tục từ `0` đến `9999` rồi quay vòng.
   - Cứ mỗi khi `TIM6->CNT` chạm ngưỡng `9999`, biến `cnt_tim6_overflow` tăng lên 1 đơn vị.
   - Đèn LED1 (PA6) trên bo mạch đổi trạng thái nhấp nháy tuần tự mỗi giây một lần.

```text
┌────────────────────────────────────────────────────────────────────────┐
│ Watch 1                                                                │
├─────────────────────┬──────────────┬───────────────┬───────────────────┤
│ Name                │ Value        │ Type          │ Location          │
├─────────────────────┼──────────────┼───────────────┼───────────────────┤
│ cnt_tim6_overflow   │ 42           │ unsigned long │ 0x20000004        │
│ TIM6->CNT           │ 4821         │ unsigned short│ 0x40001024        │
│ TIM6->ARR           │ 9999         │ unsigned short│ 0x4000102C        │
│ TIM6->PSC           │ 8399         │ unsigned short│ 0x40001028        │
│ TIM6->SR            │ 0x0000       │ unsigned short│ 0x40001010        │
└─────────────────────┴──────────────┴───────────────┴───────────────────┘
```

---

### 5.2 Kết quả đo kiểm mong đợi trên Oscilloscope (Sai số < 0.1%)

**Kết nối đo:**
- Que đo CH1 gắn vào chân **PA6 (Pin 31)**. Kẹp mass kẹp vào chân **GND** của kit.
- Chế độ Trigger: Kênh CH1, sườn lên (Rising Edge), Sweep: Auto/Normal.
- Timebase: Cài đặt ở mức **$500\text{ ms/div}$** hoặc **$200\text{ ms/div}$**.
- Voltage: **$1.0\text{ V/div}$** hoặc **$2.0\text{ V/div}$**.

```text
               KẾT QUẢ ĐO KIỂM MONG ĐỢI TRÊN MÁY HIỆN SÓNG (OSCILLOSCOPE)
   Tín hiệu ngõ ra tại PA6 (LED1): Chu kỳ T = 2000 ms, Tần số f = 0.500 Hz
    3.3V ──┐                                   ┌─────────────────────────────────── (LED TẮT)
     0V  ──┴───────────────────────────────────┘ (LED SÁNG - Sink Active-Low)
           ◄───────────── 1000 ms ────────────►◄───────────── 1000 ms ────────────►
           ◄───────────────────────────── 2000 ms ────────────────────────────────►
```

**Bảng so sánh kết quả lý thuyết và đo đạc thực nghiệm:**

| Thông số cần đo | Giá trị lý thuyết | Kết quả đo thực tế | Sai số chấp nhận được |
|:---|:---:|:---:|:---:|
| **Thời gian mức CAO ($T_ {\text{HIGH}}$)** | $1000.0\text{ ms}$ | `............ ms` | $< 0.1\%$ |
| **Thời gian mức THẤP ($T_ {\text{LOW}}$)** | $1000.0\text{ ms}$ | `............ ms` | $< 0.1\%$ |
| **Chu kỳ toàn phần ($T_ {\text{Period}}$)** | $2000.0\text{ ms}$ | `............ ms` | $< 0.1\%$ |
| **Tần số sóng vuông ($f$)** | $0.500\text{ Hz}$ | `............ Hz` | $< 0.1\%$ |
| **Biên độ điện áp ($V_ {OH}$)** | $3.3\text{ V}$ | `............ V` | $\pm 5\%$ |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Tính toán dùng tần số $42\text{ MHz}$ khiến chu kỳ ngắt nhanh gấp đôi (0.5s thay vì 1s)** | • Quên mạch nhân đôi tần số tự động (Clock Doubler) trên bus APB1.<br>• Khi hệ số chia APB1 $\neq 1$ ($/4$), xung cấp cho Timer tự động nhân đôi: $F_ {\text{TIMCLK}} = 42\text{ MHz} \times 2 = 84\text{ MHz}$. | • Luôn lấy $84\text{ MHz}$ làm cơ sở tính toán cho các Timer thuộc APB1 (TIM2–TIM7, TIM12–TIM14) và $168\text{ MHz}$ cho các Timer thuộc APB2 (TIM1, TIM8–TIM11). |
| **2. Vi điều khiển bị treo cứng ngay khi vào ngắt Timer** | • Xóa cờ ngắt sai quy cách: ghi bit 1 để xóa (nhầm với EXTI) hoặc viết `TIM6->SR \|= TIM_SR_UIF`. | • Luôn xóa cờ theo cơ chế `rc_w0`: `TIM6->SR = ~TIM_SR_UIF;`. |
| **3. Ngắt giả kích hoạt ngay lập tức khi vừa khởi tạo xong Timer** | • Lệnh `TIM6->EGR = TIM_EGR_UG;` đồng thời set bit `UIF = 1`. | • Luôn xóa ngay cờ rác trước khi bật NVIC:<br>`TIM6->EGR = TIM_EGR_UG;`<br>`TIM6->SR = ~TIM_SR_UIF;`. |
| **4. Các Timer khác hoạt động cũng làm đảo trạng thái LED loạn xạ trong HAL** | • Thư viện HAL gom tất cả các ngắt tràn Timer về chung một hàm duy nhất là `HAL_TIM_PeriodElapsedCallback()`. | • Luôn luôn đặt điều kiện lọc con trỏ ngoại vi:<br>`if (htim->Instance == TIM6) { ... }`. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Tại sao tần số cấp cho các khối Timer trên bus APB1 của STM32F407 là $84\text{ MHz}$ trong khi tần số bus ngoại vi APB1 chỉ là $42\text{ MHz}$?
   - *Gợi ý trả lời:* Theo kiến trúc Clock Tree của dòng STM32F4, trên đường cấp xung từ bus APB sang các bộ Timer có một khối mạch nhân đôi tần số tự động (Timer Clock Multiplier). Nếu hệ số chia tần của APB Prescaler khác 1 (trong trường hợp này APB1 chia 4 để đạt $42\text{ MHz}$ từ $168\text{ MHz}$), mạch nhân đôi sẽ tự kích hoạt nhân $2$ tần số $PCLK1$, đưa tần số xung cấp cho Timer lên thành $42 \times 2 = 84\text{ MHz}$.
2. **Câu 2:** Giải thích vai trò của bit `ARPE` (Auto-reload preload enable) trong thanh ghi `TIMx_CR1`. Hiện tượng gì xảy ra khi thay đổi giá trị $ARR$ lúc Timer đang chạy nếu `ARPE = 0` so với `ARPE = 1`?
   - *Gợi ý trả lời:* Khi `ARPE = 0`, giá trị ghi vào `ARR` sẽ có hiệu lực ngay lập tức. Nếu bộ đếm hiện tại $CNT$ đã vượt qua giá trị $ARR$ mới vừa ghi, Timer sẽ buộc phải đếm tiếp tới giá trị cực đại ($0xFFFF$) rồi mới quay về $0$, gây ra một chu kỳ lỗi cực dài. Khi `ARPE = 1`, giá trị mới được giữ ở tầng Preload và chỉ được chuyển vào tầng Shadow khi xảy ra sự kiện tràn kế tiếp, đảm bảo tính liên tục và an toàn của chu kỳ.
3. **Câu 3:** Trình bày sự khác biệt giữa cơ chế xóa cờ **rc_w0** trên `TIMx->SR` và cơ chế **W1C** trên `EXTI->PR`.
   - *Gợi ý trả lời:* Cơ chế `rc_w0` yêu cầu phần mềm ghi giá trị `0` vào vị trí bit để xóa cờ, việc ghi giá trị `1` không làm ảnh hưởng tới trạng thái bit. Ngược lại, cơ chế `W1C` yêu cầu ghi giá trị `1` để kích hoạt mạch logic phần cứng xóa cờ về `0`, còn ghi `0` không có tác dụng.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Tạo đồng hồ bấm giờ Stopwatch độ phân giải 1 ms):**
   - Cấu hình TIM6 đếm ngắt mỗi $1\text{ ms}$. Xây dựng bộ đếm thời gian với cấu trúc `{giờ, phút, giây, mili-giây}`. Mỗi khi nhấn nút **WK_UP (PA0)** sẽ bật/tắt bộ đếm thời gian.
2. **Thử thách 2 (Định thời gian cực lớn 10 phút dùng TIM2 32-bit):**
   - Viết chương trình cấu hình bộ định thời $32\text{-bit}$ TIM2 phát ngắt chính xác mỗi $10\text{ phút}$ ($600\text{ giây}$) hoàn toàn bằng phần cứng mà không cần sử dụng biến đếm trung gian bằng phần mềm.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Cấu hình Clock & Time-Base** | Tính đúng $F_ {\text{TIMCLK}} = 84\text{ MHz}$, nạp đúng $PSC = 8399$ và $ARR = 9999$ tạo ngắt $1.0\text{ s}$ | Tính sai do quên mạch nhân 2 của APB1 ($F = 42\text{ MHz}$) khiến chu kỳ bị sai lệch | Không cấu hình được PSC/ARR, Timer không chạy |
| **Thao tác thanh ghi cờ ngắt** | Hiểu và thực hiện đúng kỹ thuật xóa cờ `rc_w0` (`TIM6->SR &= ~TIM_SR_UIF;`), có "khóa đuôi" cờ rác sau lệnh UG | Quên xóa cờ rác sau lệnh UG dẫn đến ngắt giả đầu tiên | Xóa cờ sai quy cách (ghi 1 vào SR) gây treo chip vô hạn |
| **Vận hành phần cứng & Đo kiểm** | LED1 (PA6) nhấp nháy đúng chu kỳ 2s (1s sáng / 1s tắt), đo kiểm Oscilloscope sai số $< 0.1\%$ | LED chớp nhưng sai chu kỳ do tính sai clock | LED không chớp, không đo được xung trên Oscilloscope |
| **Hiểu bản chất kiến trúc** | Phân biệt rõ ràng giữa cơ chế Timer ngắt phần cứng và Delay phần mềm, phân biệt `rc_w0` và `W1C` | Chỉ viết được code theo mẫu nhưng không giải thích được cơ chế tầng Shadow Register | Không nắm được nguyên lý hoạt động của khối Time-Base |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 06: Timer cơ bản và đa năng](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | [[Lab 06A - Ngat ngoai EXTI va NVIC Bare-metal va HAL|← Lab 06A (Ngắt EXTI & NVIC)]] | [[Lab 07B - Dem su kien ngoai Counter Event dung Timer|Bài tiếp: Lab 07B (Timer Counter Event) →]]

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #timer #basic_timer #tim6 #tim2 #time_base #update_interrupt #bare_metal #hal #stm32f407vet6 #f4ve #oscilloscope #shadow_register #rc_w0

