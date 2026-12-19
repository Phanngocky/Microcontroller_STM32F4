> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 04: SysTick](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2004%20(Mới)%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md) | [[Lab 04B - Doc nut nhan PA0 va dieu khien LED PA6|← Lab 04B (GPIO Input)]] | [[Lab 05B - Non-blocking Soft Timer va Da nhiem|Bài tiếp: Lab 05B (Soft Timer & Đa nhiệm) →]]

---

# Bài Thực hành Lab 05A: Định thời chính xác dùng SysTick Timer — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 5** (`Chương 04` – SysTick).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 04 (Mới)** (SysTick) và hoàn thành **Lab 04A**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Xây dựng hàm tạo trễ chính xác theo mili-giây ($1\text{ ms}$) sử dụng bộ định thời phần cứng SysTick tích hợp trong nhân ARM Cortex-M4 trên vi điều khiển STM32F407VET6. Triển khai theo hai phương pháp cốt lõi: Bare-metal CMSIS (chế độ Polling cờ `COUNTFLAG` và chế độ ngắt `SysTick_Handler`) để hiểu sâu kiến trúc thanh ghi phần cứng; và STM32Cube HAL (`HAL_Delay` kết hợp kỹ thuật Non-blocking dựa trên `HAL_GetTick`). Kiểm chứng trực quan độ chính xác bằng công cụ Keil C Watch Window và máy hiện sóng Oscilloscope đo tín hiệu tại chân LED1 Onboard (**PA6**).

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. Hiểu rõ nguyên lý hoạt động của **SysTick Timer**: bộ đếm lùi $24\text{-bit}$ tự động nạp lại (Auto-reload), tích hợp sẵn trong lõi ARM Cortex-M4.
> 2. Khai thác thành thạo **4 thanh ghi điều khiển SysTick**: `CTRL`, `LOAD`, `VAL`, `CALIB` và ý nghĩa từng bit chức năng.
> 3. Tự lập trình hàm tạo trễ `delay_ms()` theo cả 2 phương thức: **Polling** (thăm dò cờ `COUNTFLAG`) và **Ngắt ngắt quãng (Interrupt)** thông qua hàm ngắt ngoại lệ `SysTick_Handler`.
> 4. So sánh sự khác biệt bản chất giữa vòng lặp trễ phần mềm (NOP loop ở Lab 04A) và định thời phần cứng SysTick về độ chính xác và tính phụ thuộc xung nhịp.
> 5. Nắm vững cơ chế vận hành nội bộ của thư viện HAL: hàm `HAL_Init()` khởi tạo SysTick, biến toàn cục `uwTick`, và nguyên nhân gây lỗi treo chip (**Deadlock**) khi gọi `HAL_Delay` trong trình phục vụ ngắt ISR.
> 6. Sử dụng **Keil C Watch Window** để theo dõi giá trị thanh ghi `SysTick->VAL`, cờ `COUNTFLAG` và biến đếm `msTick` theo thời gian thực.
> 7. Đo đạc và kiểm chứng xung vuông ngõ ra tại chân **PA6 (Pin 31)** bằng máy hiện sóng Oscilloscope, phân biệt rõ sai số clock, độ phân giải tick và thời gian xử lý phần mềm.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn LED1 (PA6 Pin 31), thạch anh HSE 8 MHz |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Cáp nạp SWD nối Header P1 |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số kênh đôi (băng thông $\ge 20\text{ MHz}$) | 01 | Đo kiểm xung nhịp tại chân PA6 |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp DC 5V | 01 | Cấp nguồn nuôi bo mạch qua cổng USB |
| 5 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt ST-Link USB Driver |

### 1.2 Sơ đồ kết nối phần cứng và thiết bị đo kiểm

Kit STM32F407VET6 (F4VE) không tích hợp mạch nạp ST-Link trên bo mạch. Kết nối mạch nạp ST-Link V2 rời qua hàng rào **Header P1** (chuẩn giao tiếp SWD) và que đo Oscilloscope vào chân **PA6 (Pin 31)** theo sơ đồ:

```text
┌─────────────────────────────────────────────────────────────┐
│                 STM32F407VET6 (LQFP100)                     │
│                                                             │
│  3.3V ───[ LED1 (D1) Onboard ]───[ R 1kΩ ]─── PA6 (Pin 31)  │ ──► Ngõ ra nhấp nháy 500 ms Sáng / 500 ms Tắt
│                                                             │
│  (Mạch LED Onboard đấu kiểu Sink: mức 0V SÁNG, mức 3.3V TẮT)│
└─────────────────────────────────────────────────────────────┘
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

> [!IMPORTANT] **Đặc tính phân cực của LED1 trên kit F4VE:**
> LED1 (D1) đấu vào chân **PA6 (Pin 31)** theo cấu hình **Active-Low (Sink current)**:
> - Khi chân PA6 xuất mức logic **LOW (0V)**: LED **SÁNG**.
> - Khi chân PA6 xuất mức logic **HIGH (3.3V)**: LED **TẮT**.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ NGUYÊN LÝ ĐỊNH THỜI SYSTICK

### 2.1 Cấu trúc bộ định thời SysTick Timer

Bộ định thời **System Tick Timer (SysTick)** là một bộ ngoại vi tiêu chuẩn nằm trực tiếp bên trong lõi xử lý ARM Cortex-M4, hoạt động độc lập với hệ thống ngoại vi timer của nhà sản xuất (TIM1–TIM14). Các đặc điểm kỹ thuật nổi bật:
- Bộ đếm lùi **24-bit** (`SysTick->VAL` đếm từ giá trị nạp lại `LOAD` giảm dần về $0$).
- Tự động nạp lại (Auto-reload) khi bộ đếm chạm mốc $0$, cờ `COUNTFLAG` tự động bật lên $1$.
- Có khả năng sinh ngắt ngoại lệ hệ thống (**SysTick Exception #15**) khi bit `TICKINT` được kích hoạt.

```text
  Xung Clock hệ thống (HCLK = 168 MHz hoặc HCLK/8)
                     │
                     ▼
       ┌───────────────────────────┐
       │     SysTick->LOAD         │ ◄── Nạp giá trị Reload (24-bit, tối đa 16,777,215)
       └─────────────┬─────────────┘
                     │ (Tự nạp lại khi chạm 0)
                     ▼
       ┌───────────────────────────┐
       │     SysTick->VAL          │ ◄── Đếm lùi: LOAD → ... → 2 → 1 → 0
       └─────────────┬─────────────┘
                     │
                     ▼ Khi đếm chạm 0:
       ┌───────────────────────────┐
       │  Bật cờ COUNTFLAG = 1     │
       │  [Nếu TICKINT=1] ─────────┼──► Kích hoạt ngắt SysTick_Handler
       └───────────────────────────┘
```

### 2.2 Bản đồ thanh ghi SysTick theo chuẩn CMSIS

| Tên thanh ghi | Địa chỉ bộ nhớ | Tên trường CMSIS | Chức năng chi tiết |
|:---|:---:|:---|:---|
| **STK_CTRL** | `0xE000E010` | `SysTick->CTRL` | Điều khiển hoạt động, chọn nguồn xung, bật ngắt và cờ báo trạng thái đếm |
| **STK_LOAD** | `0xE000E014` | `SysTick->LOAD` | Thanh ghi giá trị nạp lại $24\text{-bit}$ (dải giá trị: $0 \rightarrow 0x00FFFFFF$) |
| **STK_VAL** | `0xE000E018` | `SysTick->VAL` | Thanh ghi giá trị đếm hiện tại $24\text{-bit}$ (ghi giá trị bất kỳ sẽ xóa thanh ghi về 0) |
| **STK_CALIB** | `0xE000E01C` | `SysTick->CALIB` | Thanh ghi thông tin hiệu chuẩn (**chỉ đọc**, không dùng để cấu hình định thời thông thường) |

**Chi tiết các bit quan trọng trong thanh ghi `SysTick->CTRL`:**
- **Bit 0 (`ENABLE`):** `1` = Bật bộ đếm hoạt động; `0` = Dừng bộ đếm.
- **Bit 1 (`TICKINT`):** `1` = Bật ngắt ngoại lệ SysTick khi đếm về 0; `0` = Tắt ngắt (chế độ Polling).
- **Bit 2 (`CLKSOURCE`):** `1` = Sử dụng xung nhịp lõi CPU HCLK ($168\text{ MHz}$); `0` = Sử dụng xung chia $8$ (HCLK / 8).
- **Bit 16 (`COUNTFLAG`):** Bật lên `1` khi bộ đếm chạm mốc $0$. Tự động bị xóa về `0` khi thanh ghi `CTRL` được đọc.

### 2.3 Công thức tính giá trị nạp lại (Reload Value)

Để tạo ra khoảng thời gian trễ $T$ với tần số xung nhịp SysTick $F_{\text{SysTick}}$:
$$\text{LOAD} = (F_{\text{SysTick}} \times T) - 1$$

Với hệ thống STM32F407 chạy cấu hình chuẩn HCLK = $168\text{ MHz}$, để tạo ngắt chu kỳ $T = 1\text{ ms} = 10^{-3}\text{ s}$:
$$\text{LOAD} = (168\,000\,000 \times 0.001) - 1 = 168\,000 - 1 = 167\,999 \quad (\text{mã hex: } 0x0002903F)$$

> [!TIP] **Tại sao công thức phải trừ 1?**
> Bộ đếm SysTick đếm lùi đúng $(N + 1)$ chu kỳ xung: $N \rightarrow N-1 \rightarrow \dots \rightarrow 1 \rightarrow 0 \rightarrow \text{Auto-reload}$. Do đó, để trải qua đúng $168\,000$ nhịp xung clock, giá trị nạp vào `LOAD` bắt buộc phải là $167\,999$.

---

## 3. PHẦN 1: BARE-METAL (TỰ ÁNH XẠ THANH GHI) — ĐỊNH THỜI BẰNG SYSTICK

> [!IMPORTANT] **Hai lưu ý bắt buộc trước khi chạy Phần 1:**
> 1. **Hai chương trình độc lập:** Phương pháp **1A (Polling)** và **1B (Interrupt)** là hai chương trình thử nghiệm riêng biệt, **không chạy đồng thời** trên cùng bộ đếm SysTick.
> 2. **Giả thiết xung nhịp (`HCLK`):** Giá trị `LOAD = 167999UL` chỉ đúng khi đã cấu hình `HCLK = 168 MHz` (`CLKSOURCE = HCLK`). Nếu chạy dự án Bare-metal độc lập ngay sau Reset mà **chưa gọi `SystemClock_Config()`**, chip đang chạy **`HSI = 16 MHz`**, khi đó phải nạp `LOAD = 15999UL` để đạt chu kỳ `1 ms`!

### 3.1 Phương pháp 1A: Polling — Thăm dò cờ COUNTFLAG

Ở chế độ Polling, CPU chủ động kiểm tra bit `COUNTFLAG` (bit 16 trong `SysTick->CTRL`). Bit ngắt `TICKINT` đặt bằng $0$.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 05A – PHẦN 1A: BARE-METAL CMSIS (POLLING)
 * Định thời trễ 500 ms điều khiển LED1 (PA6) bằng cách thăm dò cờ COUNTFLAG
 * Kit: STM32F407VET6 (F4VE) – HCLK: 168 MHz (HSE 8 MHz qua PLL)
 * ============================================================================== */

#include <stdint.h>

#define PERIPH_BASE     (0x40000000UL)
#define AHB1_BASE       (PERIPH_BASE + 0x00020000UL)
#define GPIOA_BASE      (AHB1_BASE   + 0x0000UL)
#define RCC_BASE        (AHB1_BASE   + 0x3800UL)

typedef struct {
    volatile uint32_t MODER;
    volatile uint32_t OTYPER;
    volatile uint32_t OSPEEDR;
    volatile uint32_t PUPDR;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
    volatile uint32_t BSRR;
    volatile uint32_t LCKR;
    volatile uint32_t AFR[2];
} GPIO_TypeDef;

typedef struct {
    volatile uint32_t CR;
    volatile uint32_t PLLCFGR;
    volatile uint32_t CFGR;
    volatile uint32_t CIR;
    volatile uint32_t AHB1RSTR;
    volatile uint32_t AHB2RSTR;
    volatile uint32_t AHB3RSTR;
    uint32_t          RESERVED0;
    volatile uint32_t APB1RSTR;
    volatile uint32_t APB2RSTR;
    uint32_t          RESERVED1[2];
    volatile uint32_t AHB1ENR;
} RCC_TypeDef;

typedef struct {
    volatile uint32_t CTRL;
    volatile uint32_t LOAD;
    volatile uint32_t VAL;
    volatile uint32_t CALIB;
} SysTick_TypeDef;

#define GPIOA           ((GPIO_TypeDef *)    GPIOA_BASE)
#define RCC             ((RCC_TypeDef *)     RCC_BASE)
#define SysTick         ((SysTick_TypeDef *) 0xE000E010UL)

/* Các mặt nạ bit thanh ghi SysTick */
#define SysTick_CTRL_ENABLE_Msk     (1UL << 0)
#define SysTick_CTRL_CLKSOURCE_Msk  (1UL << 2)
#define SysTick_CTRL_COUNTFLAG_Msk  (1UL << 16)

/*
 * delay_ms_Polling — Hàm tạo trễ mili-giây bằng phương pháp Polling
 * Lưu ý: 15999UL dùng cho HSI 16 MHz mặc định sau Reset;
 *        nếu đã cấu hình PLL HCLK = 168 MHz thì đổi thành 167999UL.
 */
void delay_ms_Polling(uint32_t ms) {
    /* 1. Nạp giá trị chu kỳ 1 ms (HSI 16 MHz -> 15999UL; HCLK 168 MHz -> 167999UL) */
    SysTick->LOAD = 15999UL;

    /* 2. Xóa bộ đếm hiện tại về 0 */
    SysTick->VAL = 0UL;

    /* 3. Bật bộ đếm, chọn xung HCLK, KHÔNG bật ngắt (TICKINT=0) -> CTRL = 0x05 */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_ENABLE_Msk;

    /* 4. Lặp đủ số mili-giây cần trễ */
    for (uint32_t i = 0; i < ms; i++) {
        /* Chờ cho đến khi cờ COUNTFLAG bật lên 1 (đếm hết 1 ms).
         * Thao tác đọc SysTick->CTRL sẽ tự động xóa cờ COUNTFLAG về 0. */
        while (!(SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk));
    }

    /* 5. Tắt SysTick khi hoàn thành trễ để tiết kiệm năng lượng */
    SysTick->CTRL = 0UL;
}

int main(void) {
    /* Bật clock cho cổng GPIOA (Bit 0 của RCC->AHB1ENR) */
    RCC->AHB1ENR |= (1UL << 0);

    /* Cấu hình chân PA6 làm Output Push-Pull, Low speed (LED1 Onboard) */
    GPIOA->MODER &= ~(0x3UL << (6 * 2));
    GPIOA->MODER |=  (0x1UL << (6 * 2)); // Output mode (01)
    GPIOA->OTYPER &= ~(1UL << 6);         // Push-Pull
    GPIOA->OSPEEDR &= ~(0x3UL << (6 * 2)); // Low Speed
    GPIOA->PUPDR &= ~(0x3UL << (6 * 2));   // No Pull

    /* Trạng thái ban đầu: TẮT LED1 (Mạch Sink Active-Low: HIGH = TẮT) */
    GPIOA->BSRR = (1UL << 6);

    while (1) {
        /* BẬT LED1 (kéo PA6 xuống mức 0V) */
        GPIOA->BSRR = (1UL << (6 + 16));
        delay_ms_Polling(500);

        /* TẮT LED1 (kéo PA6 lên mức 3.3V) */
        GPIOA->BSRR = (1UL << 6);
        delay_ms_Polling(500);
    }

    return 0;
}
```

---

### 3.2 Phương pháp 1B: Interrupt — Trình phục vụ ngắt SysTick_Handler

Ở phương pháp ngắt, kích hoạt bit `TICKINT = 1`. Mỗi khi đếm về $0$, bộ xử lý tự động ngắt chương trình chính và thực thi hàm `SysTick_Handler()` để tăng biến đếm toàn cục `msTick`.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 05A – PHẦN 1B: BARE-METAL CMSIS (INTERRUPT)
 * Định thời ngắt 1 ms SysTick, tăng biến msTick toàn cục
 * Điều khiển LED1 Onboard (PA6) nhấp nháy 500 ms Sáng / 500 ms Tắt
 * ============================================================================== */

#include <stdint.h>

#define PERIPH_BASE     (0x40000000UL)
#define AHB1_BASE       (PERIPH_BASE + 0x00020000UL)
#define GPIOA_BASE      (AHB1_BASE   + 0x0000UL)
#define RCC_BASE        (AHB1_BASE   + 0x3800UL)

typedef struct {
    volatile uint32_t MODER;
    volatile uint32_t OTYPER;
    volatile uint32_t OSPEEDR;
    volatile uint32_t PUPDR;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
    volatile uint32_t BSRR;
    volatile uint32_t LCKR;
    volatile uint32_t AFR[2];
} GPIO_TypeDef;

typedef struct {
    volatile uint32_t CR;
    volatile uint32_t PLLCFGR;
    volatile uint32_t CFGR;
    volatile uint32_t CIR;
    volatile uint32_t AHB1RSTR;
    volatile uint32_t AHB2RSTR;
    volatile uint32_t AHB3RSTR;
    uint32_t          RESERVED0;
    volatile uint32_t APB1RSTR;
    volatile uint32_t APB2RSTR;
    uint32_t          RESERVED1[2];
    volatile uint32_t AHB1ENR;
} RCC_TypeDef;

typedef struct {
    volatile uint32_t CTRL;
    volatile uint32_t LOAD;
    volatile uint32_t VAL;
    volatile uint32_t CALIB;
} SysTick_TypeDef;

#define GPIOA           ((GPIO_TypeDef *)    GPIOA_BASE)
#define RCC             ((RCC_TypeDef *)     RCC_BASE)
#define SysTick         ((SysTick_TypeDef *) 0xE000E010UL)

#define SysTick_CTRL_ENABLE_Msk     (1UL << 0)
#define SysTick_CTRL_TICKINT_Msk    (1UL << 1)
#define SysTick_CTRL_CLKSOURCE_Msk  (1UL << 2)

/* Biến đếm thời gian toàn cục (bắt buộc volatile để tránh tối ưu hóa sai) */
static volatile uint32_t msTick = 0;

/*
 * SysTick_Handler — Trình phục vụ ngắt ngoại lệ SysTick (Exception #15)
 * Tên hàm bắt buộc khớp chính xác với khai báo trong startup_stm32f407xx.s
 */
void SysTick_Handler(void) {
    msTick++;
}

/* Khởi tạo SysTick ngắt chu kỳ 1 ms (HSI 16 MHz -> 15999UL; HCLK 168 MHz -> 167999UL) */
static void SysTick_Init(void) {
    SysTick->LOAD = 15999UL; // Đổi thành 167999UL nếu đã cấu hình HCLK = 168 MHz
    SysTick->VAL  = 0UL;
    /* Ghi 0x07: Bật bộ đếm, bật ngắt TICKINT, chọn HCLK */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | 
                    SysTick_CTRL_TICKINT_Msk   | 
                    SysTick_CTRL_ENABLE_Msk;
}

static uint32_t GetTick(void) {
    return msTick;
}

/* Hàm tạo trễ dựa trên biến ngắt msTick */
void delay_ms_Interrupt(uint32_t ms) {
    uint32_t start = GetTick();
    while ((GetTick() - start) < ms);
}

int main(void) {
    /* 1. Bật clock GPIOA */
    RCC->AHB1ENR |= (1UL << 0);

    /* 2. Cấu hình PA6 làm Output Push-Pull cho LED1 */
    GPIOA->MODER &= ~(0x3UL << (6 * 2));
    GPIOA->MODER |=  (0x1UL << (6 * 2));
    GPIOA->OTYPER &= ~(1UL << 6);
    GPIOA->OSPEEDR &= ~(0x3UL << (6 * 2));
    GPIOA->PUPDR &= ~(0x3UL << (6 * 2));

    /* Ban đầu kéo HIGH để TẮT LED1 (Active-Low) */
    GPIOA->BSRR = (1UL << 6);

    /* 3. Khởi tạo ngắt SysTick */
    SysTick_Init();

    /* 4. Vòng lặp chính */
    while (1) {
        GPIOA->BSRR = (1UL << (6 + 16)); // BẬT LED1 (LOW)
        delay_ms_Interrupt(500);

        GPIOA->BSRR = (1UL << 6);        // TẮT LED1 (HIGH)
        delay_ms_Interrupt(500);
    }

    return 0;
}
```

---

## 4. PHẦN 2: STM32CUBE HAL — ỨNG DỤNG THỰC TẾ

### 4.1 Cấu hình dự án trên STM32CubeMX

| Mục cấu hình | Tham số thiết lập | Ý nghĩa chức năng |
|:---|:---|:---|
| **Pinout → Chân PA6** | `GPIO_Output`, Label: `LED1` | Điều khiển LED1 D1 Onboard (Pin 31 LQFP100) |
| **System Core → SYS** | Debug: `Serial Wire` | Kích hoạt SWD cho PA13/PA14 (kết nối Header P1) |
| **System Core → SYS** | Timebase Source: `SysTick` | Cấu hình SysTick làm nhịp thời gian $1\text{ ms}$ cho thư viện HAL |
| **System Core → RCC** | High Speed Clock (HSE): `Crystal/Ceramic Resonator` | Sử dụng thạch anh ngoài $8\text{ MHz}$ trên kit |
| **Clock Configuration** | SYSCLK: `168 MHz`, HCLK: `168 MHz` | Bộ nhân tần số PLL đạt tốc độ tối đa |

### 4.2 Triển khai mã nguồn HAL: Trễ chặn (`HAL_Delay`) vs Không chặn (`HAL_GetTick`)

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 05A – PHẦN 2: STM32CUBE HAL
 * Điều khiển LED1 (PA6) bằng 2 phương pháp: HAL_Delay và Non-blocking HAL_GetTick
 * Kit: STM32F407VET6 (F4VE)
 * ============================================================================== */

#include "main.h"

void SystemClock_Config(void);
static void MX_GPIO_Init(void);

int main(void) {
    /* 1. HAL_Init tự động gọi SysTick_Config() cấu hình ngắt 1 ms */
    HAL_Init();

    /* 2. Cấu hình cây xung nhịp hệ thống đạt 168 MHz */
    SystemClock_Config();

    /* 3. Cấu hình chân PA6 cho LED1 Onboard */
    MX_GPIO_Init();

    /* Biến lưu mốc thời gian cho kỹ thuật Non-blocking */
    uint32_t prev_tick = HAL_GetTick();

    while (1) {
        /* CÁCH 1: TRỄ CHẶN (BLOCKING) DÙNG HAL_Delay
         * Nhược điểm: CPU bị khóa hoàn toàn trong 500 ms, không thể làm việc khác.
         *
         * HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET); // BẬT LED1
         * HAL_Delay(500);
         * HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);   // TẮT LED1
         * HAL_Delay(500);
         */

        /* CÁCH 2: TRỄ KHÔNG CHẶN (NON-BLOCKING) DÙNG HAL_GetTick (KHUYÊN DÙNG)
         * Ưu điểm: CPU được giải phóng hoàn toàn, phản hồi tức thời các tác vụ khác.
         */
        uint32_t current_tick = HAL_GetTick();
        if ((current_tick - prev_tick) >= 500) {
            HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); // Đảo trạng thái LED1 (PA6)
            prev_tick = current_tick;              // Cập nhật lại mốc thời gian
        }

        /* CPU hoàn toàn tự do thực thi các công việc nền tại đây:
         * Quet_Nut_Bam();
         * Doc_Gia_Tri_Cam_Bien();
         */
    }
}

static void MX_GPIO_Init(void) {
    GPIO_InitTypeDef GPIO_InitStruct = {0};

    __HAL_RCC_GPIOA_CLK_ENABLE();

    /* Khởi tạo ban đầu kéo HIGH để TẮT LED1 Onboard (Sink Active-Low) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);

    GPIO_InitStruct.Pin   = GPIO_PIN_6;
    GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;
    GPIO_InitStruct.Pull  = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
}
```

### 4.3 Phân tích cơ chế nội bộ của thư viện HAL và nguy cơ Deadlock

| Hàm HAL | Bản chất phần cứng tương đương | Cơ chế thực thi |
|:---|:---|:---|
| `HAL_Init()` | `SysTick_Config(SystemCoreClock / 1000)` | Nạp `LOAD=167999`, xóa `VAL=0`, bật `CTRL=0x07` |
| `SysTick_Handler()` | Gọi hàm callback `HAL_IncTick()` | Tăng biến toàn cục `uwTick += 1` mỗi $1\text{ ms}$ |
| `HAL_GetTick()` | `return uwTick;` | Trả về tổng số mili-giây kể từ khi vi điều khiển khởi động |
| `HAL_Delay(ms)` | `while((HAL_GetTick() - start) < ms);` | Vòng lặp chờ chặn Polling biến `uwTick` |

> [!NOTE] **Phân biệt 3 phương pháp (không thay thế tương đương hoàn toàn) & Lưu ý `SysTick_Handler()` trong HAL:**
> - **Polling:** CPU bận chờ cờ `COUNTFLAG`; **Interrupt:** CPU xử lý ngắt định kỳ tăng `msTick`; **HAL:** dùng `HAL_GetTick()` / `HAL_Delay()` (độ phân giải theo tick `1 ms`, không khẳng định chính xác tuyệt đối).
> - Trong dự án HAL, `SysTick_Handler()` mặc định gọi `HAL_IncTick()`. Nếu tự viết lại `SysTick_Handler()` mà quên gọi `HAL_IncTick()`, cả `HAL_Delay()` lẫn `HAL_GetTick()` sẽ ngừng hoạt động.

> [!CAUTION] **Cảnh báo lỗi treo chip (Deadlock) kinh điển với `HAL_Delay()`:**
> Biến `uwTick` được tăng bên trong ngắt `SysTick_Handler`. Nếu gọi hàm `HAL_Delay()` bên trong một trình phục vụ ngắt ngoại vi (ví dụ ngắt nút bấm `EXTI0_IRQHandler`) có mức ưu tiên **cao hơn hoặc bằng** độ ưu tiên của ngắt SysTick, CPU sẽ không bao giờ nhường quyền cho `SysTick_Handler` chạy.
> Kết quả là biến `uwTick` không bao giờ tăng, và vòng lặp `while` trong `HAL_Delay()` bị **treo vĩnh viễn (Deadlock)**!
> **Giải pháp:** Tuyệt đối không dùng `HAL_Delay()` trong ISR, hoặc phải hạ độ ưu tiên của ngắt ngoại vi xuống thấp hơn SysTick trong NVIC.

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Giám sát thanh ghi bằng Keil C Watch Window

Trong phiên gỡ lỗi Keil MDK (`Ctrl + F5`), mở cửa sổ **`Watch 1`** và nhập các biểu thức kiểm tra:

| Biểu thức quan sát | Kiểu dữ liệu | Giá trị ghi nhận | Phân tích trạng thái phần cứng |
|:---|:---:|:---:|:---|
| `SysTick->CTRL` | `uint32_t` | `0x00010007` | Bit 0, 1, 2 đều bật `1`; Bit 16 (`COUNTFLAG`) nhấp nháy liên tục |
| `SysTick->LOAD` | `uint32_t` | `167999` (`0x0002903F`) | Giá trị reload $1\text{ ms}$ đã cấu hình chính xác |
| `SysTick->VAL` | `uint32_t` | Biến thiên `167999 → 0` | Giá trị đếm lùi thực tế của phần cứng |
| `msTick` (hoặc `uwTick`) | `uint32_t` | Tăng đều đặn mỗi $1\text{ ms}$ | Nhịp thời gian hệ thống hoạt động ổn định |
| `GPIOA->ODR` | `uint32_t` | Bit 6 đảo trạng thái | Chân PA6 đảo mức mỗi $500\text{ ms}$ |

### 5.2 Kết quả đo kiểm mong đợi trên Oscilloscope

Kẹp que đo kênh CH1 của Oscilloscope vào chân **PA6 (Pin 31)** và kẹp mass vào chân **GND** trên bo mạch. Thiết lập máy hiện sóng:
- **Timebase:** $200\text{ ms/div}$.
- **Volt/div:** $1.0\text{ V/div}$ hoặc $2.0\text{ V/div}$.
- **Trigger:** Kênh CH1, sườn lên (Rising Edge).

```text
               KẾT QUẢ ĐO KIỂM MONG ĐỢI TRÊN MÁY HIỆN SÓNG (OSCILLOSCOPE)
   Tín hiệu ngõ ra tại chân PA6 (LED1): Chu kỳ T = 1000 ms, Tần số f = 1.0 Hz
    3.3V ──┐                   ┌───────────────────┐                   ┌── (LED TẮT - Mức HIGH)
     0V  ──┴───────────────────┘                   └───────────────────┴── (LED SÁNG - Mức LOW)
           ◄───── 500 ms ─────►◄───── 500 ms ─────►
           ◄─────────────────── 1000 ms ──────────────────►
```

**Bảng so sánh độ chính xác giữa hai phương pháp định thời:**

| Tiêu chí so sánh | Delay bằng vòng lặp NOP (Lab 04A) | Delay bằng SysTick Timer (Lab 05A) | Kết quả đo thực tế trên kit |
|:---|:---:|:---:|:---:|
| **Chu kỳ xung ($T$)** | $\approx 1000\text{ ms}$ (sai số lớn $5 - 20\%$) | $1000\text{ ms} \pm 1\text{ chu kỳ clock}$ | `............ ms` |
| **Tần số ngõ ra ($f$)** | $\approx 1.0\text{ Hz}$ | $\approx 1.0\text{ Hz}$ *(phụ thuộc sai số clock, độ phân giải 1 ms và thời gian xử lý)* | `............ Hz` |
| **Tính độc lập với CPU** | Phụ thuộc mức tối ưu hóa trình biên dịch | Đếm theo xung nhịp phần cứng độc lập | Xác nhận chính xác |
| **Điện áp mức cao ($V_ {OH}$)** | $3.3\text{ V}$ | $3.3\text{ V}$ | `............ V` |
| **Hệ số lấp đầy ($D$)** | Dao động | $50.0\%$ | `............ %` |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Chương trình bị treo cứng khi gọi hàm `delay_ms_Interrupt`** | • Quên định nghĩa hàm `SysTick_Handler` hoặc sai tên hàm trong bảng Vector ngắt.<br>• Biến `msTick` thiếu từ khóa `volatile` khiến compiler tối ưu hóa vòng lặp rỗng thành vô hạn. | • Khai báo chính xác: `extern void SysTick_Handler(void);`.<br>• Đảm bảo biến đếm thời gian được khai báo: `volatile uint32_t msTick = 0;`. |
| **2. Hàm trễ `delay_ms_Polling` bị lặp vô tận** | • Chưa bật bit `ENABLE` (bit 0) hoặc chưa cấp xung HCLK (bit 2) trong `SysTick->CTRL`.<br>• Giá trị `LOAD = 0` khiến cờ `COUNTFLAG` không thể kích hoạt đúng chu kỳ. | • Kiểm tra giá trị ghi vào `SysTick->CTRL`: phải có giá trị `0x05` (bit 2 và bit 0 bật `1`).<br>• Đảm bảo `LOAD = 167999` trước khi kích hoạt bộ đếm. |
| **3. Tần số chớp LED đo trên Oscilloscope bị chậm gấp 10 lần (f ≈ 0.1 Hz)** | • Vi điều khiển đang chạy xung nội $16\text{ MHz}$ (HSI) thay vì cấu hình PLL $168\text{ MHz}$, nhưng thanh ghi `LOAD` lại tính theo $168\text{ MHz}$. | • Kiểm tra lại cấu hình hàm `SystemClock_Config()`. Nếu chạy xung HSI $16\text{ MHz}$, giá trị `LOAD` cho $1\text{ ms}$ chỉ là $16\,000 - 1 = 15\,999$. |
| **4. Lỗi Deadlock khi gọi `HAL_Delay` trong ngắt ngoại vi EXTI** | • Ngắt SysTick có mức ưu tiên NVIC mặc định thấp hơn ngắt EXTI.<br>• Ngắt ngoại vi khóa CPU khiến ngắt SysTick không thể tăng biến `uwTick`. | • Không dùng trễ chặn bên trong hàm ngắt.<br>• Nếu bắt buộc, cấu hình độ ưu tiên: `HAL_NVIC_SetPriority(SysTick_IRQn, 0, 0)` và hạ ưu tiên EXTI xuống cấp 1. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Tại sao thanh ghi `SysTick->VAL` khi được ghi bất kỳ giá trị nào đều bị xóa về $0$?
   - *Gợi ý trả lời:* Theo tài liệu kiến trúc ARM Cortex-M4 Generic User Guide, bất kỳ thao tác ghi nào vào `SysTick->VAL` đều kích hoạt phần cứng xóa thanh ghi về $0$ và đồng thời xóa luôn cờ `COUNTFLAG` trong thanh ghi `CTRL`. Cơ chế này giúp lập trình viên nhanh chóng đồng bộ hóa và tái thiết lập bộ đếm về trạng thái bắt đầu một chu kỳ mới.
2. **Câu 2:** Sự khác biệt cốt lõi giữa phương pháp Polling cờ `COUNTFLAG` và phương pháp ngắt `SysTick_Handler` là gì? Khi nào nên chọn phương pháp nào?
   - *Gợi ý trả lời:* Polling bắt CPU liên tục chiếm dụng chu kỳ lệnh để đọc cờ trạng thái, gây lãng phí năng lượng và không thể thực thi tác vụ khác; phù hợp cho các đoạn trễ cực ngắn vài micro-giây trong giai đoạn khởi động driver phần cứng. Ngược lại, phương pháp ngắt giải phóng hoàn toàn CPU để xử lý các tác vụ nền trong khi bộ đếm phần cứng tự chạy; phù hợp cho các hệ thống đa nhiệm và hệ điều hành thời gian thực.
3. **Câu 3:** Tại sao trong kỹ thuật Non-blocking sử dụng phép trừ `(current_tick - prev_tick) >= period` thay vì so sánh tuyệt đối `current_tick >= (prev_tick + period)`?
   - *Gợi ý trả lời:* Biến `uint32_t` sẽ bị tràn số (Overflow) từ giá trị cực đại `0xFFFFFFFF` về `0` sau khoảng $49.71\text{ ngày}$. Phép trừ số học số nguyên không dấu `(current_tick - prev_tick)` nhờ quy tắc bù 2 (Two's Complement) vẫn cho ra kết quả khoảng cách thời gian hoàn toàn chính xác ngay cả khi biến `current_tick` đã tràn về giá trị nhỏ.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Tạo hàm trễ micro-giây chuẩn xác):**
   - Viết hàm `delay_us_SysTick(uint32_t us)` tận dụng thanh ghi đếm lùi `SysTick->VAL` với độ phân giải $1\text{ }\mu\text{s}$ (tương ứng với $168$ xung clock tại $168\text{ MHz}$). Đo kiểm độ chính xác trên Oscilloscope tại chu kỳ $10\text{ }\mu\text{s}$.
2. **Thử thách 2 (Điều khiển đồng thời 2 LED không khóa CPU):**
   - Áp dụng nguyên lý Non-blocking `HAL_GetTick()`, điều khiển **LED1 (PA6)** nhấp nháy chu kỳ $500\text{ ms}$ và **LED2 (D3) (PA7)** nhấp nháy chu kỳ $200\text{ ms}$ song song mà không làm gián đoạn lẫn nhau.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 04: SysTick](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2004%20(Mới)%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md) | [[Lab 04B - Doc nut nhan PA0 va dieu khien LED PA6|← Lab 04B (GPIO Input)]] | [[Lab 05B - Non-blocking Soft Timer va Da nhiem|Bài tiếp: Lab 05B (Soft Timer & Đa nhiệm) →]]

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #systick #delay #bare_metal #hal #polling #interrupt #non_blocking #stm32f407vet6 #f4ve #oscilloscope

