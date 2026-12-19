> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 05: NVIC và EXTI](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2005%20(Mới)%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) | [[Lab 05B - Non-blocking Soft Timer va Da nhiem|← Lab 05B (Soft Timer)]] | [[Lab 07A - Dinh thoi Timer tao ngat chu ky 1s Bare-metal va HAL|Bài tiếp: Lab 07A (Timer ngắt 1s) →]]

---

# Bài Thực hành Lab 06A: Ngắt ngoại vi EXTI và NVIC — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 6** (`Chương 05` – NVIC và EXTI).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 05 (Mới)** (NVIC và EXTI) và hoàn thành **Lab 04B**, **Lab 05A/B**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Cấu hình ngắt ngoài **EXTI0** trên chân **`PA0` (`WK_UP`, Active-High)** để điều khiển **LED1 (`PA6`, Active-Low)** theo mô hình chuẩn: **ISR chỉ xác nhận nguồn ngắt, xóa cờ `EXTI->PR` (`W1C`) và ghi nhận sự kiện; `main()` chống dội phím bằng mốc thời gian SysTick (`HAL_GetTick()`) và cập nhật LED**. Bài thực hành được tổ chức thành 4 phần: **(A)** So sánh Polling và EXTI; **(B)** Triển khai ISR ghi nhận sự kiện – `main()` xử lý (tự ánh xạ thanh ghi & HAL); **(C)** Chống dội phím bằng SysTick và phân biệt số lần ngắt thô với số lần nhấn hợp lệ; **(D)** Kiểm tra ưu tiên ngắt trên Debugger và đo kiểm Oscilloscope.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. Phân biệt cơ chế **Polling** và **Interrupt (EXTI)** trong việc nhận biết sự kiện bất đồng bộ.
> 2. Nắm vững **quy trình 5 bước** cấu hình ngắt ngoại vi EXTI mức thanh ghi (`RCC` → `GPIO` → `SYSCFG` → `EXTI` → `NVIC`) và cơ chế xóa cờ **`W1C` (`EXTI->PR = 1`)**.
> 3. Áp dụng đúng mô hình kiến trúc **ISR ngắn gọn ghi nhận sự kiện → `main()` xử lý logic & chống dội**, không xử lý ứng dụng trực tiếp trong ISR/Callback.
> 4. Phân biệt **số lần kích hoạt ngắt EXTI thô (`cnt_exti_raw`)** với **số lần nhấn nút hợp lệ sau chống dội (`cnt_press_valid`)**.
> 5. Kiểm chứng `EXTI->IMR`, `EXTI->RTSR`, `EXTI->PR`, `NVIC->IP[6]`, `NVIC->ISER[0]` trên Debugger và đo kiểm thời gian đáp ứng thực tế trên Oscilloscope.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn nút `WK_UP` (`PA0`), `K0` (`PE4`), LED1 (`PA6`) |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 (SWD) | 01 | Nối `SWDIO (PA13)`, `SWCLK (PA14)`, `GND` |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số **2 kênh** ($\ge 20\text{ MHz}$) | 01 | Đo đồng thời `PA0` và `PA6` |
| 4 | Cáp cấp nguồn & Máy tính | Cáp nguồn/USB + Keil MDK-ARM & STM32CubeMX | 01 | Đã cài đặt driver ST-Link |

### 1.2 Sơ đồ kết nối phần cứng và thiết bị đo kiểm

```text
┌─────────────────────────────────────────────────────────────┐
│                 STM32F407VET6 (LQFP100)                     │
│                                                             │
│  [NGÕ VÀO NGẮT EXTI0]                                       │
│  3.3V ───[ Nút WK_UP ]───┬─── PA0 (Pin 23)                  │ ──► Sườn lên khi nhấn (Active-High)
│                          │                                  │
│                      [ R 10kΩ ] (Pull-down nội bộ)          │
│                          │                                  │
│                         GND                                 │
│                                                             │
│  [NGÕ RA ĐIỀU KHIỂN LED1]                                   │
│  3.3V ───[ LED1 (D1) Onboard ]───[ R 1kΩ ]─── PA6 (Pin 31)  │ ──► Active-Low: 0V Sáng, 3.3V Tắt
└─────────────────────────────────────────────────────────────┘
          │ (PA0)                               │ (PA6)
          ▼                                     ▼
   ┌─────────────┐                       ┌─────────────┐
   │ Que đo CH1  │ (Oscilloscope)        │ Que đo CH2  │ (Oscilloscope)
   └─────────────┘                       └─────────────┘
          Kẹp mass GND cả 2 que đo ──────► Nối chung cọc GND trên kit
```

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI

### 2.1 Luồng tín hiệu ngắt từ chân vật lý vào lõi Cortex-M4

`PA0` (sườn lên) → `SYSCFG->EXTICR[0]` (chọn Port A cho Line 0) → `EXTI->RTSR` (dò sườn lên) → `EXTI->IMR` (mở mặt nạ) → `EXTI->PR` (dựng cờ Pending) → `NVIC` (`IP[6]`, `ISER[0]`) → CPU vào `EXTI0_IRQHandler()` → **Xóa cờ `EXTI->PR = (1UL << 0)` (`W1C`) & đặt cờ sự kiện** → `main()` xử lý chống dội và cập nhật `PA6`.

> [!CAUTION] **Cơ chế `W1C` (`Write 1 to Clear`) trên `EXTI->PR`:**
> - **SAI:** `EXTI->PR &= ~(1UL << 0);` (lệnh đọc–sửa–ghi có thể xóa nhầm cờ kênh khác đang dựng).
> - **ĐÚNG:** `EXTI->PR = (1UL << 0);` (ghi `1` vào đúng bit cần xóa).

| Ngoại vi | Thanh ghi | Địa chỉ | Tên CMSIS-Device | Chức năng cốt lõi |
|:---|:---|:---:|:---|:---|
| **RCC** | `AHB1ENR` / `APB2ENR` | `0x40023830` / `0x40023844` | `RCC->AHB1ENR` / `APB2ENR` | Bật clock `GPIOA` (Bit 0) và `SYSCFG` (Bit 14) |
| **SYSCFG** | `EXTICR1` | `0x40013808` | `SYSCFG->EXTICR[0]` | Chọn Port A (`0000b`) cho EXTI Line 0 |
| **EXTI** | `RTSR`, `FTSR`, `IMR`, `PR` | `0x40013C00..14` | `EXTI->RTSR/FTSR/IMR/PR` | Chọn sườn lên, mở mặt nạ và cờ Pending (`W1C`) |
| **NVIC** | `IP[6]`, `ISER[0]` | `0xE000E406`, `0xE000E100` | `NVIC->IP[6]`, `NVIC->ISER[0]` | Đặt ưu tiên (`0x20` = mức `2`) và bật `EXTI0_IRQn` (IRQ 6) |

---

## 3. PHẦN A — SO SÁNH POLLING VÀ EXTI

1. Với **Polling** (đã làm ở `Lab 04B`), CPU phải liên tục đọc `GPIOA->IDR` trong `while (1)`. Nếu trong vòng lặp có tác vụ chậm, CPU có thể bỏ lỡ cạnh xung ngắn.
2. Với **EXTI**, mạch phần cứng `EXTI` liên tục giám sát chân `PA0` độc lập với luồng lệnh CPU. Ngay khi có sườn lên hợp lệ, phần cứng dựng cờ `EXTI->PR[0]` và gửi yêu cầu tới `NVIC`, nhờ đó CPU rảnh tay thực hiện các tác vụ khác (hoặc chờ ở chế độ tiết kiệm năng lượng).

---

## 4. PHẦN B & C — ISR GHI NHẬN SỰ KIỆN, `main()` XỬ LÝ VÀ CHỐNG DỘI BẰNG SYSTICK

### 4.1 Phiên bản Bare-metal (Tự ánh xạ thanh ghi + SysTick 1 ms)

*(Lưu ý: Đoạn mã dưới đây minh họa cách tự ánh xạ `struct` thanh ghi để thấy rõ địa chỉ phần cứng; khi dùng dự án chuẩn CubeMX/Keil có sẵn `stm32f4xx.h`, nên dùng trực tiếp định nghĩa của `CMSIS-Device`.)*

```c
#include <stdint.h>

#define PERIPH_BASE     (0x40000000UL)
#define APB2_BASE       (PERIPH_BASE + 0x00010000UL)
#define AHB1_BASE       (PERIPH_BASE + 0x00020000UL)
#define SCS_BASE        (0xE000E000UL)

#define GPIOA_BASE      (AHB1_BASE   + 0x0000UL)
#define RCC_BASE        (AHB1_BASE   + 0x3800UL)
#define SYSCFG_BASE     (APB2_BASE   + 0x3800UL)
#define EXTI_BASE       (APB2_BASE   + 0x3C00UL)
#define NVIC_BASE       (SCS_BASE    + 0x0100UL)
#define SYSTICK_BASE    (SCS_BASE    + 0x0010UL)

typedef struct {
    volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR, LCKR, AFR[2];
} MY_GPIO_TypeDef;

typedef struct {
    volatile uint32_t CR, PLLCFGR, CFGR, CIR, AHB1RSTR, AHB2RSTR, AHB3RSTR;
    uint32_t RESERVED0;
    volatile uint32_t APB1RSTR, APB2RSTR;
    uint32_t RESERVED1[2];
    volatile uint32_t AHB1ENR;
    uint32_t RESERVED2[3];
    volatile uint32_t APB2ENR;
} MY_RCC_TypeDef;

typedef struct {
    volatile uint32_t MEMRMP, PMC, EXTICR[4];
} MY_SYSCFG_TypeDef;

typedef struct {
    volatile uint32_t IMR, EMR, RTSR, FTSR, SWIER, PR;
} MY_EXTI_TypeDef;

typedef struct {
    volatile uint32_t ISER[8]; uint32_t RESERVED0[24];
    volatile uint32_t ICER[8]; uint32_t RESERVED1[24];
    volatile uint32_t ISPR[8]; uint32_t RESERVED2[24];
    volatile uint32_t ICPR[8]; uint32_t RESERVED3[24];
    volatile uint32_t IABR[8]; uint32_t RESERVED4[56];
    volatile uint8_t  IP[240];
} MY_NVIC_TypeDef;

typedef struct {
    volatile uint32_t CTRL, LOAD, VAL;
    volatile const uint32_t CALIB;
} MY_SysTick_TypeDef;

#define MY_GPIOA    ((MY_GPIO_TypeDef *)  GPIOA_BASE)
#define MY_RCC      ((MY_RCC_TypeDef *)   RCC_BASE)
#define MY_SYSCFG   ((MY_SYSCFG_TypeDef *)SYSCFG_BASE)
#define MY_EXTI     ((MY_EXTI_TypeDef *)  EXTI_BASE)
#define MY_NVIC     ((MY_NVIC_TypeDef *)  NVIC_BASE)
#define MY_SysTick  ((MY_SysTick_TypeDef *)SYSTICK_BASE)

/* Biến dùng chung giữa ISR và main() */
static volatile uint32_t g_ms_ticks      = 0U;
static volatile uint32_t g_cnt_exti_raw  = 0U;   /* Số lần EXTI kích hoạt thô (kể cả dội phím) */
static volatile uint8_t  g_evt_wkup      = 0U;   /* Cờ sự kiện gửi về main() */

/* Biến nội bộ trong main() */
static uint32_t s_cnt_press_valid = 0U;          /* Số lần nhấn hợp lệ sau Lockout Debounce */
static uint32_t s_last_valid_ms   = 0U;
static uint8_t  s_has_valid_press = 0U;          /* Tránh bỏ qua lần nhấn đầu khi now < 30 ms */
static uint8_t  s_led_state       = 0U;

void SysTick_Handler(void) {
    g_ms_ticks++;
}

void EXTI0_IRQHandler(void) {
    if ((MY_EXTI->PR & (1UL << 0)) != 0U) {
        MY_EXTI->PR = (1UL << 0);                /* Xóa cờ bằng W1C */
        g_cnt_exti_raw++;                        /* Chỉ thống kê số lần ngắt thô */
        g_evt_wkup = 1U;                         /* Ghi nhận sự kiện; KHÔNG đảo LED trong ISR */
    }
}

int main(void) {
    /* 1. Bật clock GPIOA và SYSCFG */
    MY_RCC->AHB1ENR |= (1UL << 0);
    MY_RCC->APB2ENR |= (1UL << 14);
    (void)MY_RCC->APB2ENR;

    /* 2. Cấu hình PA0 Input Pull-down, PA6 Output Push-Pull (tắt sẵn LED1) */
    MY_GPIOA->MODER &= ~(3UL << (0U * 2U));
    MY_GPIOA->PUPDR  = (MY_GPIOA->PUPDR & ~(3UL << (0U * 2U))) | (2UL << (0U * 2U));

    MY_GPIOA->BSRR   = (1UL << 6);               /* PA6 = HIGH -> Tắt LED1 (Active-Low) */
    MY_GPIOA->MODER  = (MY_GPIOA->MODER & ~(3UL << (6U * 2U))) | (1UL << (6U * 2U));
    MY_GPIOA->OTYPER &= ~(1UL << 6);

    /* 3. Cấu hình SysTick 1 ms (giả định chạy HSI mặc định 16 MHz; nếu 168 MHz đổi 16000 -> 168000) */
    MY_SysTick->LOAD = 16000UL - 1UL;
    MY_SysTick->VAL  = 0UL;
    MY_SysTick->CTRL = (1UL << 2) | (1UL << 1) | (1UL << 0);

    /* 4. SYSCFG -> EXTI0 (Port A, Rising Edge) -> NVIC (mức ưu tiên 2 -> 0x20 thống nhất với HAL) */
    MY_SYSCFG->EXTICR[0] &= ~(0xFUL << 0);
    MY_EXTI->RTSR |= (1UL << 0);
    MY_EXTI->FTSR &= ~(1UL << 0);
    MY_EXTI->IMR  |= (1UL << 0);

    MY_NVIC->IP[6]    = 0x20U;                   /* 4 bit cao = 2 (thống nhất Preemption Priority = 2) */
    MY_NVIC->ISER[0] |= (1UL << 6);

    while (1) {
        if (g_evt_wkup != 0U) {
            /* Lưu và khôi phục PRIMASK để bảo vệ đoạn găng mà không đổi trạng thái ngắt ban đầu */
            uint32_t primask;
            __asm volatile ("mrs %0, primask" : "=r" (primask) :: "memory");
            __asm volatile ("cpsid i" ::: "memory");
            g_evt_wkup   = 0U;
            uint32_t now = g_ms_ticks;
            __asm volatile ("msr primask, %0" :: "r" (primask) : "memory");

            /* Debounce kiểu khóa thời gian (Lockout Debounce 30 ms) + xử lý lần nhấn đầu tiên */
            if (((s_has_valid_press == 0U) || ((now - s_last_valid_ms) >= 30U)) &&
                ((MY_GPIOA->IDR & (1UL << 0)) != 0U)) {
                s_has_valid_press = 1U;
                s_last_valid_ms   = now;
                s_cnt_press_valid++;
                s_led_state ^= 1U;
                if (s_led_state != 0U) {
                    MY_GPIOA->BSRR = (1UL << (6U + 16U)); /* Bật LED1 */
                } else {
                    MY_GPIOA->BSRR = (1UL << 6);          /* Tắt LED1 */
                }
            }
        }
    }
}
```

### 4.2 Phiên bản STM32Cube HAL (Callback ghi nhận sự kiện → `main()` xử lý với `HAL_GetTick()`)

Trong HAL (`HCLK = 168 MHz`), `HAL_GPIO_EXTI_Callback()` **chỉ đặt cờ sự kiện**, toàn bộ việc chống dội bằng `HAL_GetTick()` và gọi `HAL_GPIO_TogglePin()` nằm trong `main()`:

```c
static volatile uint32_t g_cnt_exti_raw = 0U;
static volatile uint8_t  g_evt_wkup     = 0U;

static uint32_t s_cnt_press_valid = 0U;
static uint32_t s_last_valid_ms   = 0U;
static uint8_t  s_has_valid_press = 0U;

void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
    if (GPIO_Pin == GPIO_PIN_0) {
        g_cnt_exti_raw++;
        g_evt_wkup = 1U;                         /* Chỉ ghi nhận sự kiện */
    }
}

/* Trong vòng lặp main() sau MX_GPIO_Init() (đã đặt HAL_NVIC_SetPriority(EXTI0_IRQn, 2, 0)) */
while (1) {
    if (g_evt_wkup != 0U) {
        uint32_t primask = __get_PRIMASK();
        __disable_irq();
        g_evt_wkup = 0U;
        __set_PRIMASK(primask);

        uint32_t now = HAL_GetTick();
        if (((s_has_valid_press == 0U) || ((now - s_last_valid_ms) >= 30U)) &&
            (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET)) {
            s_has_valid_press = 1U;
            s_last_valid_ms   = now;
            s_cnt_press_valid++;
            HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
        }
    }
}
```

---

## 5. PHẦN D — KIỂM TRA ƯU TIÊN NGẮT, DEBUGGER VÀ ĐO KIỂM

### 5.1 Giám sát trên Debugger (Watch & SFRs)

| Biểu thức / Thanh ghi | Giá trị mong đợi | Ý nghĩa kiểm chứng |
|:---|:---:|:---|
| `EXTI->IMR` / `EXTI->RTSR` | `0x00000001` | Đã mở mặt nạ và chọn sườn lên cho Line 0 |
| `EXTI->PR` | `0x00000000` (lúc rảnh) | Cờ đã được xóa sạch theo cơ chế `W1C` |
| `NVIC->IP[6]` / `NVIC->ISER[0]` | `0x20` / Bit 6 = `1` | Cả Bare-metal và HAL thống nhất mức ưu tiên `2` |
| `g_cnt_exti_raw` vs `s_cnt_press_valid` | `g_cnt_exti_raw ≥ s_cnt_press_valid` | Quan sát trực tiếp hiệu quả lọc dội phím của `main()` |

### 5.2 Đo kiểm trên Oscilloscope 2 kênh

Kẹp **CH1 vào `PA0`**, **CH2 vào `PA6`**, kẹp mass chung `GND`. Cần phân biệt hai khoảng thời gian khác nhau:
- **Độ trễ vào ISR (*Interrupt Latency*):** Khoảng thời gian từ cạnh lên tại `PA0` đến khi CPU bắt đầu thực thi lệnh đầu tiên trong `EXTI0_IRQHandler()` (phụ thuộc cấu hình clock `16 MHz` hay `168 MHz`, mức tối ưu hóa và các ngắt khác đang chạy — không mặc định một con số cố định).
- **Thời gian đáp ứng đầu ra (*PA0 → PA6*):** Trong mô hình mới (`ISR → cờ → main()`), thời gian từ lúc nhấn nút đến khi `PA6` đổi mức còn bao gồm thời gian quay vòng của `main()` và kiểm tra chống dội (nhưng vẫn nhỏ hơn vài chục microgiây khi `main()` không bị chặn).

| Thông số đo kiểm | Kết quả đo thực tế trên kit | Nhận xét |
|:---|:---:|:---|
| Số lần `g_cnt_exti_raw` sau 10 lần nhấn `WK_UP` | `............ lần` | Ghi nhận cả xung dội tiếp điểm |
| Số lần `s_cnt_press_valid` sau 10 lần nhấn `WK_UP` | `............ lần` | Mong đợi đúng `10 lần` nhờ lọc dội `30 ms` |
| Thời gian trễ từ cạnh lên `PA0` đến khi `PA6` đảo mức | `............ µs` | Phụ thuộc clock thực tế và luồng `main()` |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP & CÂU HỎI ÔN TẬP

- **Treo chip khi nhấn nút:** Quên xóa `EXTI->PR = (1UL << 0)` hoặc xóa sai bằng `&= ~`.
- **Không vào ngắt:** Quên bật clock `SYSCFG` (`RCC->APB2ENR` bit 14), quên `IMR`, quên `NVIC->ISER[0]` hoặc chọn sai sườn (`RTSR` cho `PA0`, `FTSR` cho `PE3/PE4`).
- **Câu hỏi kiểm tra:** (1) Vì sao không nên đảo LED và đếm số lần nhấn hợp lệ trực tiếp trong `EXTI0_IRQHandler()`? (2) Giải thích sự khác nhau giữa `g_cnt_exti_raw` và `s_cnt_press_valid` khi nhấn nút cơ khí. (3) Vì sao `EXTI->PR` dùng cơ chế `W1C`?

---

## 7. BÀI TẬP MỞ RỘNG

1. **Ngắt kép 2 nút khác cực tính:** Kết hợp `WK_UP` (`PA0`, `EXTI0` sườn lên) và `K0` (`PE4`, `EXTI4` sườn xuống) theo đúng mô hình *ISR chỉ đặt cờ sự kiện → `main()` chống dội và điều khiển riêng LED1 (`PA6`), LED2 (`PA7`)*.
2. **Thử nghiệm mức ưu tiên NVIC:** Giả lập một tác vụ nặng hoặc ngắt định kỳ có mức ưu tiên cao hơn/thấp hơn `EXTI0` và quan sát sự thay đổi thứ tự phục vụ trên Debugger.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 05: NVIC và EXTI](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2005%20(Mới)%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) | [[Lab 05B - Non-blocking Soft Timer va Da nhiem|← Lab 05B (Soft Timer)]] | [[Lab 07A - Dinh thoi Timer tao ngat chu ky 1s Bare-metal va HAL|Bài tiếp: Lab 07A (Timer ngắt 1s) →]]

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #exti #nvic #interrupt #isr #debounce #bare_metal #hal #w1c #stm32f407vet6 #f4ve
