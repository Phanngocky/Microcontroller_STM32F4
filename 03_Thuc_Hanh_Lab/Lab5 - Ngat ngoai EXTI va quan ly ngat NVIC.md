> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 6)**
> [← Lab4b – Soft Timer và đa nhiệm không chặn](Lab4b%20-%20Xay%20dung%20Soft%20Timer%20va%20xu%20ly%20da%20nhiem%20khong%20chan.md) | [📖 Lý thuyết Chương 05](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2005%20%28Mới%29%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) | [Bài tiếp: Lab6a – Định thời Timer cơ bản →](Lab6a%20-%20Su%20dung%20Timer%20tao%20dinh%20thoi%20va%20ngat%20chu%20ky.md)

---

# Bài Thực hành Lab5: Ngắt ngoại vi EXTI và NVIC — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 6** (`Chương 05` – NVIC và EXTI).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 05 (Mới)** (NVIC và EXTI) và hoàn thành **Lab3b**, **Lab4a** và **Lab4b**.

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
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 (SWD) | 01 | Nối theo nhãn chân `SWDIO`, `SWCLK`, `GND` *(và `VTref` nếu mạch nạp yêu cầu)* |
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
*(Lưu ý phần cứng & đo kiểm: `PA0` (`WK_UP`) là ngõ vào **Active-High** với điện trở kéo xuống (`Pull-down`), nhấn nút tạo mức `HIGH` và sườn lên — tín hiệu đầu vào thực tế có thể có nhiều sườn do dội tiếp điểm. `PA6` là ngõ ra **Active-Low**. Cả CH1 và CH2 phải dùng chung `GND` với Kit; **tuyệt đối không** kẹp mass máy hiện sóng vào chân tín hiệu `PA0` hoặc `PA6`.)*

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI

### 2.1 Luồng tín hiệu ngắt từ chân vật lý vào lõi Cortex-M4

`PA0` (sườn lên) → `SYSCFG` → `EXTI` → `NVIC` → `CPU` → `EXTI0_IRQHandler()` → `main()` xử lý chống dội và cập nhật `PA6`.

- **`SYSCFG`:** Chọn cổng GPIO kết nối với từng đường EXTI (`EXTI0` chỉ kết nối với một trong các chân `Px0` tại một thời điểm).
- **`EXTI`:** Phát hiện sườn tín hiệu, dựng cờ Pending (`EXTI->PR`) và gửi yêu cầu ngắt tới NVIC.
- **`NVIC`:** Quản lý cho phép ngắt (`ISER`), mức ưu tiên (`IP`) và chuyển yêu cầu ngắt đến lõi Cortex-M4.
- **`CPU`:** Tạm dừng luồng chương trình hiện tại để thực thi `EXTI0_IRQHandler()`, sau đó quay lại `main()`.

*(Lưu ý: `EXTI->PR` là cờ Pending của ngoại vi `EXTI`, khác với trạng thái Pending bên trong `NVIC`. Xóa cờ `EXTI->PR` không đồng nghĩa với việc xóa mọi trạng thái Pending trong `NVIC`.)*

> [!CAUTION] **Cơ chế `W1C` (`Write 1 to Clear`) trên `EXTI->PR`:**
> - **SAI:** `EXTI->PR &= ~(1UL << 0);` (lệnh đọc–sửa–ghi có thể xóa nhầm cờ kênh khác đang dựng).
> - **ĐÚNG:** `EXTI->PR = (1UL << 0);` (ghi `1` vào đúng bit cần xóa; các bit ghi `0` không bị ảnh hưởng, vì vậy chỉ ghi `1` vào bit cần xóa).

| Ngoại vi | Thanh ghi | Địa chỉ | Tên CMSIS-Device | Chức năng cốt lõi |
|:---|:---|:---:|:---|:---|
| **RCC** | `AHB1ENR` / `APB2ENR` | `0x40023830` / `0x40023844` | `RCC->AHB1ENR` / `APB2ENR` | Bật clock `GPIOA` (Bit 0) và `SYSCFG` (Bit 14) |
| **SYSCFG** | `EXTICR1` | `0x40013808` | `SYSCFG->EXTICR[0]` | Chọn Port A (`0000b`) cho EXTI Line 0 |
| **EXTI** | `RTSR`, `FTSR`, `IMR`, `PR` | `0x40013C00..14` | `EXTI->RTSR/FTSR/IMR/PR` | Chọn sườn lên, mở mặt nạ và cờ Pending (`W1C`) |
| **NVIC** | `IP[6]`, `ISER[0]` | `0xE000E406`, `0xE000E100` | `NVIC->IP[6]`, `NVIC->ISER[0]` | `IP[6]` là byte ưu tiên của IRQ6 (`EXTI0_IRQn = 6`); bit 6 của `ISER[0]` cho phép `EXTI0` |

---

## 3. PHẦN A — SO SÁNH POLLING VÀ EXTI

1. Với **Polling GPIO thông thường** (như `Lab3b`), CPU chỉ phát hiện trạng thái chân tại thời điểm đọc `GPIOA->IDR`. Nếu tín hiệu thay đổi rồi trở về trạng thái cũ trước lần đọc tiếp theo, sự kiện có thể bị bỏ lỡ *(lưu ý một số ngoại vi khác có cờ trạng thái hoặc bộ đệm sự kiện riêng nên không phải mọi cơ chế Polling đều bỏ lỡ xung ngắn)*.
2. Với **EXTI**, phần cứng phát hiện sườn và lưu trạng thái Pending, nhờ đó CPU không cần liên tục đọc chân GPIO, có thể thực hiện công việc khác hoặc đi vào chế độ Sleep phù hợp và được đánh thức khi có ngắt *(mức tiết kiệm năng lượng còn phụ thuộc chế độ Sleep, nguồn clock và các ngoại vi đang hoạt động)*.

---

## 4. PHẦN B & C — ISR GHI NHẬN SỰ KIỆN, `main()` XỬ LÝ VÀ CHỐNG DỘI BẰNG SYSTICK

### 4.1 Phiên bản Bare-metal (Tự ánh xạ thanh ghi + SysTick 1 ms)

*(Lưu ý: Đoạn mã dưới đây minh họa cách tự ánh xạ `struct` thanh ghi để thấy rõ địa chỉ phần cứng; khi dùng dự án chuẩn CubeMX/Keil có sẵn `stm32f4xx.h`, nên dùng trực tiếp định nghĩa của `CMSIS-Device`.)*

```c
#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h" /* Cung cấp CMSIS Core intrinsics (__get_PRIMASK, __disable_irq, __set_PRIMASK) */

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
    volatile uint32_t AHB1ENR;   /* Offset 0x30 */
    uint32_t RESERVED2[3];       /* 0x34 (AHB2ENR), 0x38 (AHB3ENR), 0x3C (Reserved) */
    volatile uint32_t APB1ENR;   /* Offset 0x40 */
    volatile uint32_t APB2ENR;   /* Offset 0x44 */
} MY_RCC_TypeDef;

_Static_assert(offsetof(MY_RCC_TypeDef, AHB1ENR) == 0x30U, "Sai offset AHB1ENR!");
_Static_assert(offsetof(MY_RCC_TypeDef, APB2ENR) == 0x44U, "Sai offset APB2ENR!");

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

    /* 3. Cấu hình SysTick 1 ms (chạy HSI 16 MHz; kiểm tra SystemInit() trong startup, nếu 168 MHz đổi 16000 -> 168000) */
    MY_SysTick->LOAD = 16000UL - 1UL;            /* LOAD: giá trị nạp lại; VAL: giá trị đếm hiện tại */
    MY_SysTick->VAL  = 0UL;
    MY_SysTick->CTRL = (1UL << 2) | (1UL << 1) | (1UL << 0); /* CLKSOURCE = 1 (HCLK), TICKINT = 1, ENABLE = 1 */

    /* 4. Trình tự an toàn SYSCFG -> EXTI -> xóa Pending cũ -> NVIC -> cuối cùng mở IMR */
    MY_SYSCFG->EXTICR[0] &= ~(0xFUL << 0);       /* Chọn Port A cho EXTI0 */
    MY_EXTI->RTSR |= (1UL << 0);                 /* Sườn lên */
    MY_EXTI->FTSR &= ~(1UL << 0);                /* Tắt sườn xuống */
    MY_EXTI->PR    = (1UL << 0);                 /* Xóa cờ Pending EXTI0 cũ bằng W1C */
    MY_NVIC->ICPR[0] = (1UL << 6);               /* Xóa trạng thái Pending của IRQ6 trong NVIC */

    MY_NVIC->IP[6]    = 0x20U;                   /* 4 bit cao = 2 (phụ thuộc AIRCR.PRIGROUP; khớp HAL Priority 2) */
    MY_NVIC->ISER[0] |= (1UL << 6);              /* Cho phép IRQ6 (EXTI0) trong NVIC */
    MY_EXTI->IMR     |= (1UL << 0);              /* Cuối cùng mới mở mặt nạ EXTI0 */

    while (1) {
        if (g_evt_wkup != 0U) {
            /* Dùng CMSIS Core intrinsics (tương thích Keil MDK) và giữ đoạn tắt ngắt thật ngắn */
            uint32_t primask = __get_PRIMASK();
            __disable_irq();
            g_evt_wkup   = 0U;
            uint32_t now = g_ms_ticks;
            __set_PRIMASK(primask);

            /* Chống dội kiểu khóa thời gian 30 ms (Lockout Debounce), kết hợp kiểm tra PA0 hiện tại */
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
*(Lưu ý về cờ sự kiện Boolean `g_evt_wkup`: Cờ chỉ có 2 trạng thái `0/1`, phù hợp để báo đã có sự kiện cần xử lý nhưng sẽ gộp nhiều ngắt xảy ra liên tiếp trước khi `main()` đọc — trong khi `g_cnt_exti_raw` vẫn đếm từng lần ISR chạy. Thuật toán trên là **Lockout Debounce 30 ms**, không phải chờ 30 ms để xác nhận mức ổn định.)*

### 4.2 Phiên bản STM32Cube HAL (CubeMX, `HAL_GPIO_EXTI_IRQHandler()` và Callback)

**Bảng cấu hình chuẩn trên STM32CubeMX:**

| Chân / Ngoại vi | Cấu hình trên CubeMX |
|---|---|
| `PA0` | `GPIO_EXTI0`, Trigger: `Rising Edge`, Pull: `Pull-down` |
| `PA6` | `GPIO_Output`, Output Type: `Push-Pull`, Pull: `No Pull` |
| `NVIC EXTI0` | `Enabled`, `Preemption Priority = 2`, `Subpriority = 0` *(cùng nhóm ưu tiên với Bare-metal)* |

Trong dự án HAL, CubeMX sinh sẵn trình phục vụ ngắt trong `stm32f4xx_it.c`:
```c
void EXTI0_IRQHandler(void) {
    HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_0); /* HAL kiểm tra và xóa cờ EXTI->PR rồi mới gọi Callback */
}
```
*(Không tự định nghĩa thêm một `EXTI0_IRQHandler()` khác nếu CubeMX đã sinh hàm này trong `stm32f4xx_it.c`. Chỉ viết logic ghi nhận sự kiện vào `HAL_GPIO_EXTI_Callback()`.)*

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
        g_evt_wkup = 1U;                         /* Chỉ ghi nhận sự kiện; KHÔNG xóa EXTI->PR lần nữa */
    }
}

/* Trong vòng lặp main() sau MX_GPIO_Init() (đã đặt HAL_NVIC_SetPriority(EXTI0_IRQn, 2, 0)) */
while (1) {
    if (g_evt_wkup != 0U) {
        /* Bảo vệ tránh trường hợp ISR cập nhật cờ đúng lúc main() đang đọc và xóa cờ */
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

**Đối chiếu Bare-metal tự ánh xạ và STM32Cube HAL:**

| Nội dung | Bare-metal tự ánh xạ | STM32Cube HAL |
|---|---|---|
| Chọn Port cho EXTI | `SYSCFG->EXTICR[0]` | CubeMX / HAL |
| Chọn sườn kích hoạt | `EXTI->RTSR` / `FTSR` | CubeMX |
| Xóa cờ EXTI | Ghi `W1C` vào `EXTI->PR` | `HAL_GPIO_EXTI_IRQHandler()` |
| Cho phép ngắt | `NVIC->ISER[0]` | `HAL_NVIC_EnableIRQ()` |
| Đặt ưu tiên | `NVIC->IP[6]` | `HAL_NVIC_SetPriority()` |
| Xử lý sự kiện ứng dụng | `EXTI0_IRQHandler()` | `HAL_GPIO_EXTI_Callback()` |
| Xử lý logic & chống dội | `main()` | `main()` |

*(Lưu ý: HAL không loại bỏ cơ chế phần cứng `EXTI` và `NVIC`; HAL chỉ cung cấp lớp API để cấu hình và xử lý thuận tiện hơn.)*

---

## 5. PHẦN D — KIỂM TRA ƯU TIÊN NGẮT, DEBUGGER VÀ ĐO KIỂM

### 5.1 Giám sát trên Debugger (Watch & SFRs)

| Biểu thức / Thanh ghi | Giá trị mong đợi | Ý nghĩa kiểm chứng |
|:---|:---:|:---|
| `EXTI->IMR` / `EXTI->RTSR` / `FTSR` | Bit 0: `1` / `1` / `0` | Mở mặt nạ Line 0, chọn sườn lên, tắt sườn xuống |
| `EXTI->PR` | Bit 0 = `0` *(khi hệ thống đã xử lý xong)* | Cờ đã được xóa theo cơ chế `W1C` (không yêu cầu luôn bằng `0` ngay lúc ngắt đang Pending) |
| `SYSCFG->EXTICR[0]` | Trường `EXTI0` = `0000` | Chọn Port A cho Line 0 |
| `NVIC->IP[6]` / `NVIC->ISER[0]` | `0x20` / Bit 6 = `1` | Cả Bare-metal và HAL thống nhất mức ưu tiên `2` (kiểm tra `SCB->AIRCR.PRIGROUP`) |
| `g_evt_wkup`, `g_cnt_exti_raw`, `s_cnt_press_valid`, `s_last_valid_ms` | `g_cnt_exti_raw ≥ s_cnt_press_valid` | Quan sát quá trình chuyển sự kiện từ ISR sang `main()` và hiệu quả lọc dội phím |

### 5.2 Đo kiểm trên Oscilloscope 2 kênh

Kẹp **CH1 vào `PA0`**, **CH2 vào `PA6`**, kẹp mass chung `GND`. Cần phân biệt hai khái niệm:
- **Interrupt Latency:** Thời gian từ lúc phần cứng nhận biết sự kiện ngắt đến khi CPU bắt đầu thực thi lệnh đầu tiên trong `EXTI0_IRQHandler()`. Phép đo 2 kênh `PA0 → PA6` **không trực tiếp xác định** thời điểm vào ISR (nếu muốn ước lượng gần đúng, có thể đảo một chân GPIO thử nghiệm ở đầu ISR và lưu ý thao tác này làm tăng nhẹ thời gian thực thi ISR).
- **Thời gian đáp ứng toàn hệ thống (*Response Time: `PA0 → PA6`*):** Thời gian từ cạnh lên `PA0` đến khi `PA6` đổi mức (bao gồm thời gian vào/ra ISR, quay vòng `main()` và kiểm tra chống dội; phụ thuộc tần số clock, mã lệnh, tối ưu hóa và các ngắt khác — không quy định trước một ngưỡng cố định).

| Thông số đo kiểm (10 lần nhấn `WK_UP`, khoảng cách đủ lớn giữa các lần nhấn) | Kết quả đo thực tế trên kit | Nhận xét |
|:---|:---:|:---|
| Khoảng cách ước lượng giữa các lần nhấn | `............ ms / s` | Bảo đảm lớn hơn `30 ms` |
| Số lần `g_cnt_exti_raw` quan sát được | `............ lần` | Không phải hằng số cố định; phụ thuộc dội tiếp điểm và thao tác nhấn |
| Số lần `s_cnt_press_valid` (mong đợi `10`) | `............ lần` | Mong đợi đủ `10 lần` hợp lệ nhờ Lockout Debounce `30 ms` |
| Thời gian đáp ứng `PA0 → PA6` đo được | `............ µs` | Giải thích các thành phần ảnh hưởng |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP & CÂU HỎI ÔN TẬP

- **Treo chip khi nhấn nút:** Quên xóa `EXTI->PR = (1UL << 0)` hoặc xóa sai bằng `&= ~`.
- **Không vào được `EXTI0` dù đã cấu hình NVIC:** Quên bật clock `SYSCFG` (`RCC->APB2ENR` bit 14), `SYSCFG->EXTICR[0]` chọn sai Port, chưa xóa cờ Pending cũ trước khi mở `IMR`, `PA0` chưa cấu hình Input, quên `NVIC->ISER[0]` hoặc chọn sai sườn kích hoạt.
- **Số lần nhấn hợp lệ (`s_cnt_press_valid`) ít hơn số lần nhấn thực tế:** Khoảng cách giữa hai lần nhấn nhỏ hơn thời gian khóa `30 ms`; cờ Boolean `g_evt_wkup` gộp nhiều sự kiện trước khi `main()` xử lý; `PA0` đã trở về `LOW` trước khi `main()` kiểm tra trạng thái; hoặc tác vụ trong `main()` chạy quá lâu.
- **Câu hỏi kiểm tra:**
  1. Vì sao không nên đảo LED và đếm số lần nhấn hợp lệ trực tiếp trong `EXTI0_IRQHandler()`?
  2. Giải thích sự khác nhau giữa `g_cnt_exti_raw` và `s_cnt_press_valid` khi nhấn nút cơ khí.
  3. Vì sao `EXTI->PR` dùng cơ chế `W1C`?
  4. Vì sao phải cấu hình `SYSCFG->EXTICR` trước khi sử dụng `EXTI0`? Nếu không bật clock `SYSCFG` thì điều gì có thể xảy ra?
  5. Phân biệt `EXTI->PR` và trạng thái Pending của `NVIC`. Vì sao phải xử lý cờ Pending của ngoại vi trước khi kết thúc ISR?

---

## 7. BÀI TẬP MỞ RỘNG & RUBRIC ĐÁNH GIÁ

1. **Ngắt kép 2 nút khác cực tính:** Kết hợp `WK_UP` và `K0` theo bảng cấu hình dưới đây *(kiểm tra lại sơ đồ điện Kit F4VE đang dùng)*; cấu hình hai đường EXTI và hai IRQ độc lập (`EXTI4` dùng **`EXTI4_IRQn`**, không phải `EXTI0_IRQn`), mỗi ISR chỉ xóa cờ và ghi nhận sự kiện để `main()` xử lý hai LED riêng, không dùng delay blocking trong ISR:

| Nút nhấn | Chân | EXTI | Cạnh kích hoạt | Pull |
|---|---|---|---|---|
| `WK_UP` | `PA0` | `EXTI0` | Rising | Pull-down |
| `K0` | `PE4` | `EXTI4` | Falling | Pull-up |

2. **Thử nghiệm mức ưu tiên NVIC *(Nâng cao — không bắt buộc trong 90 phút)*:** Dùng một Timer tạo ngắt định kỳ làm nguồn ngắt thứ hai, thay đổi mức ưu tiên của Timer và `EXTI0`, quan sát thứ tự phục vụ khi hai ngắt xuất hiện gần nhau trên Debugger; phân biệt preemption priority với subpriority và giải thích trường hợp ngắt ưu tiên cao hơn xen ngang ISR ưu tiên thấp hơn.

**Rubric đánh giá tham khảo (10 điểm — có thể chọn 1 phiên bản làm chính trong 90 phút, bản còn lại để đối chiếu):**

| Tiêu chí | Điểm | Yêu cầu |
|---|:---:|---|
| Cấu hình GPIO, SYSCFG, EXTI và NVIC | 2,0 | Cấu hình đúng `PA0`, `EXTI0`, sườn lên và `NVIC` |
| Xử lý ISR | 2,0 | Xóa cờ `W1C` đúng cách, ISR ngắn gọn, chỉ ghi nhận sự kiện |
| Xử lý sự kiện và chống dội | 2,0 | Phân biệt số lần ngắt thô và số lần nhấn hợp lệ |
| Debugger | 2,0 | Kiểm tra được thanh ghi (`SYSCFG`, `EXTI`, `NVIC`) và giải thích luồng ngắt |
| Đo kiểm và giải thích kết quả | 2,0 | Đo `PA0`, `PA6` và giải thích được kết quả thực nghiệm |

> [!TIP] **Chuyển tiếp sang `Lab6a`:**
> Trong `Lab5`, sinh viên đã sử dụng ngắt ngoại vi `EXTI` để nhận biết sự kiện từ bên ngoài và chuyển việc xử lý ứng dụng về chương trình chính. Ở **`Lab6a`**, sinh viên tiếp tục tìm hiểu bộ định thời **Timer** của STM32F407, sử dụng bộ đếm phần cứng để tạo các khoảng thời gian xác định và kiểm tra cờ Update Event bằng phương pháp Polling và Interrupt.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 6)**
> [← Lab4b – Soft Timer và đa nhiệm không chặn](Lab4b%20-%20Xay%20dung%20Soft%20Timer%20va%20xu%20ly%20da%20nhiem%20khong%20chan.md) | [📖 Lý thuyết Chương 05](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2005%20%28Mới%29%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) | [Bài tiếp: Lab6a – Định thời Timer cơ bản →](Lab6a%20-%20Su%20dung%20Timer%20tao%20dinh%20thoi%20va%20ngat%20chu%20ky.md)

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #exti #nvic #interrupt #isr #debounce #bare_metal #hal #w1c #stm32f407vet6 #f4ve
