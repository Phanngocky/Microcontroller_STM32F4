> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 5)**
> [← Lab4a](Lab4a%20-%20Tao%20tre%20va%20dinh%20thoi%20bang%20SysTick.md) | [📖 Lý thuyết Chương 04](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2004%20%28Mới%29%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md) | [Bài tiếp: Lab5 – Ngắt ngoại vi EXTI và NVIC →](Lab5%20-%20Ngat%20ngoai%20EXTI%20va%20quan%20ly%20ngat%20NVIC.md)

---

# Bài Thực hành Lab4b: Non-blocking Soft Timer và Đa nhiệm

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 5** (`Chương 04` – SysTick & Soft Timer).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 04 (Mới)** (SysTick) và hoàn thành **Lab3b**, **Lab4a**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> **Lab4b kế thừa bộ đếm thời gian `1 ms` đã xây dựng trong Lab4a.** Trong bài này, sinh viên không tiếp tục tạo nhiều bộ định thời phần cứng mà xây dựng các **Soft Timer** (bộ định thời phần mềm) dùng chung một nguồn tick SysTick để điều phối nhiều tác vụ trên STM32F407VET6. Triển khai theo hai cấp độ: Cấp độ 1 — Soft Timer đơn (`SoftTimer_Type` với 4 hàm API cơ sở); Cấp độ 2 — Mô hình **đa nhiệm cộng tác** (Scheduler thu nhỏ kết hợp mảng tác vụ và con trỏ hàm). Kiểm chứng hoạt động của **LED1 (PA6, chu kỳ 500 ms)** và **LED2 (PA7, chu kỳ 200 ms)** bằng Oscilloscope 2 kênh và Keil Watch Window.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. Phân biệt rõ bản chất giữa **Trễ chặn (Blocking Delay - `HAL_Delay`)** và **Trễ không chặn (Non-blocking - `HAL_GetTick`)** về cơ chế thực thi của CPU và tính thời gian thực của hệ thống.
> 2. Xây dựng cấu trúc dữ liệu `SoftTimer_Type` và viết trọn vẹn bộ 4 hàm API quản trị thời gian: `SoftTimer_Start`, `SoftTimer_Check`, `SoftTimer_Restart`, `SoftTimer_Stop`.
> 3. Vận dụng mô hình **đa nhiệm cộng tác (Cooperative Multitasking)** — CPU vẫn thực thi **tuần tự từng tác vụ trong vòng lặp chính** chứ không chạy song song vật lý — thông qua mảng cấu trúc và con trỏ hàm.
> 4. Điều khiển đồng thời **LED1 (PA6)** nhấp nháy $500\text{ ms}$, **LED2 (PA7)** nhấp nháy $200\text{ ms}$ và mở rộng **quét nút nhấn không chặn kế thừa từ `Lab3b`** chỉ với một SysTick chung (`HAL_GetTick()` là mốc thời gian hệ thống chung, không phải Timer riêng cho từng tác vụ).
> 5. Sử dụng **Oscilloscope 2 kênh** để quan sát đồng thời 2 dạng sóng xung vuông khác tần số chạy song song, đo đạc độ lệch pha và kiểm chứng tính phi khối của hệ thống.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn LED1 (PA6), LED2 (PA7), nút K0 (PE4) |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (USB) | 01 | Cáp bus cái - cái nối qua Header P1 (SWD) |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số **2 kênh** (băng thông $\ge 20\text{ MHz}$) | 01 | Bắt buộc 2 que đo để quan sát đồng thời 2 kênh |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp cấp nguồn 5V DC | 01 | Cấp nguồn nuôi bo mạch |
| 5 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x hoặc STM32CubeIDE & CubeMX | 01 | Đã cài đặt ST-Link USB Driver |

### 1.2 Sơ đồ kết nối phần cứng và thiết bị đo kiểm

```text
┌─────────────────────────────────────────────────────────────┐
│                 STM32F407VET6 (LQFP100)                     │
│                                                             │
│  3.3V ───[ LED1 (D1) Onboard ]───[ R 1kΩ ]─── PA6 (Pin 31)  │ ──► Tác vụ 1 (f = 1.0 Hz, 500 ms)
│  3.3V ───[ LED2 (D3) Onboard ]───[ R 1kΩ ]─── PA7 (Pin 32)  │ ──► Tác vụ 2 (f = 2.5 Hz, 200 ms)
│                                                             │
│  (Mạch LED Onboard đấu kiểu Sink: mức LOW=0V Sáng, HIGH=Tắt)│
└─────────────────────────────────────────────────────────────┘
          │                 │
          │ (PA6)           │ (PA7)
          ▼                 ▼
   ┌─────────────┐   ┌─────────────┐
   │ Que đo CH1  │   │ Que đo CH2  │    Kẹp mass GND cả 2 que ──► Nối chung cọc GND trên kit
   └─────────────┘   └─────────────┘
```

---

## 2. CƠ SỞ LÝ THUYẾT VÀ NGUYÊN LÝ NON-BLOCKING

> [!NOTE] **Định nghĩa Soft Timer và Phân biệt 4 thành phần:**
> **Soft Timer** là bộ định thời được xây dựng bằng **phần mềm**, sử dụng bộ đếm tick hệ thống làm cơ sở xác định thời điểm thực hiện tác vụ. Soft Timer **không phải** một bộ định thời phần cứng riêng biệt; nhiều Soft Timer có thể cùng sử dụng một nguồn tick SysTick:
> - **`SysTick`:** Bộ định thời phần cứng tích hợp trong lõi Cortex-M4.
> - **`msTick` / `uwTick`:** Biến đếm thời gian được cập nhật bởi ISR (`1 ms`).
> - **`Soft Timer`:** Cấu trúc dữ liệu và thuật toán phần mềm dùng `msTick` để xác định thời điểm thực hiện tác vụ.
> - **`Scheduler`:** Vòng lặp kiểm tra và gọi các tác vụ đã đến hạn theo cơ chế **Đa nhiệm cộng tác (Cooperative Multitasking)** — không phải đa nhiệm song song phần cứng hay RTOS.

### 2.1 Đối chiếu giữa Blocking Delay và Non-blocking Soft Timer

Trong lập trình vi điều khiển, lệnh trễ chặn `HAL_Delay()` ép CPU rơi vào vòng lặp rỗng (Polling cờ ngắt) trong suốt thời gian trễ. Nếu hệ thống cần nhấp nháy LED với trễ $500\text{ ms}$, CPU sẽ hoàn toàn "tê liệt" trong nửa giây đó, làm mất hoàn toàn khả năng quét nút bấm, đọc cảm biến hay giao tiếp UART.

```text
1. TRỄ CHẶN (BLOCKING DELAY — HAL_Delay):
   while(1) {
       LED_BAT();
       HAL_Delay(500);  ◄── CPU bị "giam lỏng" suốt 500 ms, không thể làm việc khác!
       LED_TAT();
       HAL_Delay(500);  ◄── Lại bị khóa thêm 500 ms! Nút bấm hoàn toàn bị liệt!
   }

2. ĐỊNH THỜI KHÔNG CHẶN (NON-BLOCKING — SOFT TIMER):
   while(1) {
       uint32_t now = HAL_GetTick();
       if (now - t0 >= 500) {   ◄── Chỉ thực thi trong vài nano giây khi tới hạn!
           LED_Dao_Trang_Thai();
           t0 = now;
       }
       Quet_Nut_Bam();          ◄── Chạy liên tục mỗi vòng lặp, phản hồi tức thời!
       Doc_Cam_Bien();          ◄── Hệ thống đa nhiệm vận hành mượt mà!
   }
```

### 2.2 Cấu trúc dữ liệu Soft Timer và Tác vụ đa nhiệm

```c
/* Cấu trúc dữ liệu của một Soft Timer cơ sở */
typedef struct {
    uint32_t start_tick; // Mốc thời gian kích hoạt hoặc lần chạy trước (ms)
    uint32_t period;     // Chu kỳ định thời cần đợi (ms)
    uint8_t  enable;     // Cờ cho phép: 1 = Đang chạy, 0 = Tạm dừng
    uint8_t  expired;    // Cờ báo hết giờ: 1 = Đã đến hạn thực thi, 0 = Chưa
} SoftTimer_Type;

/* Cấu trúc dữ liệu của một Tác vụ đa nhiệm (Task Descriptor) */
typedef struct {
    SoftTimer_Type timer;           // Bộ định thời riêng của tác vụ
    void         (*Task_Handler)(void); // Con trỏ hàm trỏ tới hàm xử lý tác vụ
} Task_Multi_Type;
```

---

## 3. PHẦN 1: BARE-METAL CMSIS — SOFT TIMER VÀ ĐA NHIỆM

### 3.1 Mã nguồn C Bare-metal: Soft Timer đơn điều khiển 2 LED độc lập

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB4B – PHẦN 1: BARE-METAL CMSIS
 * Điều khiển 2 LED Onboard (PA6: 500 ms, PA7: 200 ms) bằng 1 SysTick duy nhất
 * Kit: STM32F407VET6 (F4VE) – Xung nhịp: HSI 16 MHz
 * ============================================================================== */

#include <stdint.h>
#include <stddef.h>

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
    uint32_t RESERVED0;
    volatile uint32_t APB1RSTR;
    volatile uint32_t APB2RSTR;
    uint32_t RESERVED1[2];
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

/* Biến đếm thời gian toàn cục tăng mỗi 1 ms trong ngắt SysTick */
static volatile uint32_t msTick = 0;

void SysTick_Handler(void) {
    msTick++;
}

static uint32_t GetTick(void) {
    return msTick;
}

/* Khởi tạo SysTick ngắt chu kỳ 1 ms:
 * Lưu ý clock Bare-metal: KHÔNG cấu hình PLL, CLKSOURCE = HCLK, HCLK = HSI 16 MHz mặc định sau Reset (LOAD = 15999).
 * Bảo đảm startup và vector table sử dụng đúng SysTick_Handler() do bài định nghĩa (không dùng trùng handler mặc định). */
static void SysTick_Init(void) {
    SysTick->LOAD = (16000000UL / 1000UL) - 1; // 16,000 - 1 = 15,999
    SysTick->VAL  = 0;
    SysTick->CTRL = (1UL << 2) | (1UL << 1) | (1UL << 0); // CLKSOURCE | TICKINT | ENABLE
}

/* Đảo trạng thái LED an toàn theo chuẩn Lab3a (đọc ODR rồi ghi BSRR; tránh hiểu nhầm ODR ^= là nguyên tử) */
static void LED_Toggle_Pin(uint32_t pin_num) {
    if (GPIOA->ODR & (1UL << pin_num)) {
        GPIOA->BSRR = (1UL << (pin_num + 16U)); // Kéo LOW -> LED SÁNG
    } else {
        GPIOA->BSRR = (1UL << pin_num);         // Đưa HIGH -> LED TẮT
    }
}

/* Cấu hình chân PA6 và PA7 làm Output Push-Pull cho LED Onboard */
static void GPIO_Init_LEDs(void) {
    RCC->AHB1ENR |= (1UL << 0); // Bật clock GPIOA

    /* Cấu hình PA6 và PA7 làm Output (mã 01) */
    GPIOA->MODER &= ~((0x3UL << (6 * 2)) | (0x3UL << (7 * 2)));
    GPIOA->MODER |=  ((0x1UL << (6 * 2)) | (0x1UL << (7 * 2)));

    GPIOA->OTYPER &= ~((1UL << 6) | (1UL << 7));         // Push-Pull
    GPIOA->OSPEEDR &= ~((0x3UL << (6 * 2)) | (0x3UL << (7 * 2))); // Low speed
    GPIOA->PUPDR &= ~((0x3UL << (6 * 2)) | (0x3UL << (7 * 2)));   // No pull

    /* Trạng thái ban đầu: Kéo lên 3.3V để TẮT cả 2 LED (Sink Active-Low) */
    GPIOA->BSRR = (1UL << 6) | (1UL << 7);
}

/* ── BỘ 4 HÀM API QUẢN TRỊ SOFT TIMER ──────────────────────────────────────── */

typedef struct {
    uint32_t start_tick;
    uint32_t period;
    uint8_t  enable;
    uint8_t  expired;
} SoftTimer_Type;

void SoftTimer_Start(SoftTimer_Type *t, uint32_t period) {
    t->period     = period;
    t->start_tick = GetTick();
    t->enable     = 1;
    t->expired    = 0;
}

void SoftTimer_Check(SoftTimer_Type *t) {
    if (!t->enable || t->expired) return;
    /* Điều kiện an toàn khi tràn uint32_t: period phải nhỏ hơn 2^31 ms (~24.85 ngày) */
    if ((GetTick() - t->start_tick) >= t->period) {
        t->expired = 1;
    }
}

void SoftTimer_Restart(SoftTimer_Type *t) {
    /* Phân biệt 2 cách tái kích hoạt:
     * - t->start_tick += t->period : giữ pha định kỳ ban đầu (phù hợp tác vụ nhấp nháy LED định kỳ;
     *   nếu Scheduler trễ lâu cần xử lý riêng các chu kỳ bỏ lỡ, không gọi bù liên tục máy móc).
     * - t->start_tick = GetTick()  : tính từ thời điểm thực thi hiện tại (phù hợp tác vụ cần khoảng nghỉ sau khi xong). */
    t->start_tick += t->period;
    t->expired     = 0;
}

void SoftTimer_Stop(SoftTimer_Type *t) {
    t->enable = 0;
}

/* ── CHƯƠNG TRÌNH CHÍNH ─────────────────────────────────────────────────────── */
int main(void) {
    SoftTimer_Type timerLED1;
    SoftTimer_Type timerLED2;

    GPIO_Init_LEDs();
    SysTick_Init();

    /* Khởi tạo 2 Soft Timer với chu kỳ khác nhau */
    SoftTimer_Start(&timerLED1, 500); // LED1 (PA6) nhấp nháy mỗi 500 ms
    SoftTimer_Start(&timerLED2, 200); // LED2 (PA7) nhấp nháy mỗi 200 ms

    while (1) {
        /* Kiểm tra trạng thái định thời */
        SoftTimer_Check(&timerLED1);
        SoftTimer_Check(&timerLED2);

        /* Tác vụ 1: Đảo trạng thái LED1 (PA6) khi hết 500 ms */
        if (timerLED1.expired) {
            LED_Toggle_Pin(6U);
            SoftTimer_Restart(&timerLED1);
        }

        /* Tác vụ 2: Đảo trạng thái LED2 (PA7) khi hết 200 ms */
        if (timerLED2.expired) {
            LED_Toggle_Pin(7U);
            SoftTimer_Restart(&timerLED2);
        }

        /* CPU hoàn toàn tự do thực thi các tác vụ khác ở đây mà không bị khóa */
    }

    return 0;
}
```

### 3.2 Mô hình Đa nhiệm cộng tác với Mảng tác vụ và Con trỏ hàm

Khi hệ thống mở rộng lên nhiều tác vụ (đọc nút nhấn, cập nhật màn hình, gửi log, đo cảm biến), việc viết hàng loạt `if (timer.expired)` rời rạc sẽ làm mã nguồn cồng kềnh. Phương pháp tối ưu là áp dụng mô hình **Đa nhiệm cộng tác (Cooperative Multitasking)**: các tác vụ được kiểm tra và thực thi **tuần tự** trong vòng lặp chính; mỗi tác vụ phải kết thúc nhanh để nhường quyền điều khiển cho Scheduler *(không phải đa nhiệm song song hay đa nhiệm có ngắt chuyển ngữ cảnh như RTOS)*.

```c
/* Định nghĩa tác vụ đa nhiệm */
typedef struct {
    SoftTimer_Type timer;
    void         (*Task_Handler)(void); // Con trỏ hàm
} Task_Multi_Type;

#define TOTAL_TASKS 2
Task_Multi_Type My_Tasks[TOTAL_TASKS];

void Task_LED1_Toggle(void) {
    LED_Toggle_Pin(6U); // Đảo LED1 (PA6)
}

void Task_LED2_Toggle(void) {
    LED_Toggle_Pin(7U); // Đảo LED2 (PA7)
}

void Task_System_Init(void) {
    /* Khởi tạo con trỏ hàm trước khi Scheduler chạy */
    SoftTimer_Start(&My_Tasks[0].timer, 500);
    My_Tasks[0].Task_Handler = Task_LED1_Toggle;

    SoftTimer_Start(&My_Tasks[1].timer, 200);
    My_Tasks[1].Task_Handler = Task_LED2_Toggle;
}

/* Vòng lặp điều phối tập trung (Scheduler Loop): thực thi tuần tự các tác vụ đến hạn */
void Scheduler_Run(void) {
    for (int i = 0; i < TOTAL_TASKS; i++) {
        SoftTimer_Check(&My_Tasks[i].timer);
        if (My_Tasks[i].timer.expired && My_Tasks[i].Task_Handler != NULL) {
            My_Tasks[i].Task_Handler();            // Tác vụ chạy lâu sẽ làm chậm các tác vụ sau
            SoftTimer_Restart(&My_Tasks[i].timer); // Giữ pha chu kỳ mới
        }
    }
}

/* Hàm main() hoàn chỉnh tích hợp Scheduler (thay cho main() ở mục 3.1 khi chạy Mức 2) */
int main(void) {
    GPIO_Init_LEDs();
    SysTick_Init();
    Task_System_Init();

    while (1) {
        Scheduler_Run();
    }
}
```

---

## 4. PHẦN 2: STM32CUBE HAL — LẬP TRÌNH ỨNG DỤNG THỰC TẾ

### 4.1 Cấu hình dự án trên STM32CubeMX

| Mục cấu hình | Tham số thiết lập | Ý nghĩa chức năng |
|:---|:---|:---|
| **Pinout → Chân PA6** | `GPIO_Output`, Label: `LED1` | Điều khiển LED1 D1 Onboard (Pin 31) |
| **Pinout → Chân PA7** | `GPIO_Output`, Label: `LED2` | Điều khiển LED2 D3 Onboard (Pin 32) |
| **Pinout → Chân PE4** *(cho Thử thách 1)* | `GPIO_Input`, Pull-up, Label: `BTN_K0` | Nút bấm K0 Onboard *(kiểm tra đúng chân K0 trên phiên bản Kit F4VE đang dùng; cấu hình khi làm Thử thách 1)* |
| **System Core → SYS** | Debug: `Serial Wire`, Timebase Source: `SysTick` | Nguồn thời gian $1\text{ ms}$ cho hàm `HAL_GetTick` |
| **Clock Configuration** | SYSCLK: `168 MHz` | Tốc độ tối đa STM32F407 |

### 4.2 Mã nguồn HAL hoàn chỉnh

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB4B – PHẦN 2: STM32CUBE HAL
 * Hệ thống đa nhiệm Soft Timer điều khiển LED1 (PA6) và LED2 (PA7)
 * ============================================================================== */

#include "main.h"

void SystemClock_Config(void);
static void MX_GPIO_Init(void);

/* ── Cấu trúc Soft Timer dùng HAL_GetTick ──────────────────────────────────── */
typedef struct {
    uint32_t start_tick;
    uint32_t period;
    uint8_t  enable;
    uint8_t  expired;
} SoftTimer_Type;

void SoftTimer_Start(SoftTimer_Type *t, uint32_t period) {
    t->period     = period;
    t->start_tick = HAL_GetTick(); // Đọc biến uwTick nội bộ của HAL
    t->enable     = 1;
    t->expired    = 0;
}

void SoftTimer_Check(SoftTimer_Type *t) {
    if (!t->enable || t->expired) return;
    if ((HAL_GetTick() - t->start_tick) >= t->period) {
        t->expired = 1;
    }
}

void SoftTimer_Restart(SoftTimer_Type *t) {
    t->start_tick += t->period; /* Giữ pha chu kỳ định kỳ */
    t->expired     = 0;
}

/* Stop() dừng kiểm tra thời gian; khi Start() lại (Resume), start_tick lấy mốc hiện tại
 * nên thời gian của tác vụ được tính lại từ đầu (không cộng dồn phần còn lại trước khi Pause). */
void SoftTimer_Stop(SoftTimer_Type *t) {
    t->enable  = 0;
    t->expired = 0;
}

/* ── Cấu trúc Task và Scheduler ────────────────────────────────────────────── */
typedef struct {
    SoftTimer_Type timer;
    void         (*Task_Handler)(void);
} Task_Multi_Type;

#define TOTAL_TASKS 2
Task_Multi_Type My_Tasks[TOTAL_TASKS];

void Task_LED1_Toggle(void) {
    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); // Đảo LED1 (PA6)
}

void Task_LED2_Toggle(void) {
    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7); // Đảo LED2 (PA7)
}

void Task_System_Init(void) {
    SoftTimer_Start(&My_Tasks[0].timer, 500);
    My_Tasks[0].Task_Handler = Task_LED1_Toggle;

    SoftTimer_Start(&My_Tasks[1].timer, 200);
    My_Tasks[1].Task_Handler = Task_LED2_Toggle;
}

int main(void) {
    /* Lưu ý: Sau SystemClock_Config(), HAL tự động cập nhật cấu hình SysTick theo clock mới;
     * KHÔNG sao chép hàm SysTick_Init() Bare-metal vào dự án HAL. */
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();

    Task_System_Init();

    while (1) {
        /* Vòng lặp Scheduler điều phối đa nhiệm */
        for (int i = 0; i < TOTAL_TASKS; i++) {
            SoftTimer_Check(&My_Tasks[i].timer);
            if (My_Tasks[i].timer.expired && My_Tasks[i].Task_Handler != NULL) {
                My_Tasks[i].Task_Handler();
                SoftTimer_Restart(&My_Tasks[i].timer);
            }
        }
        /* Các tác vụ nền khác không bị trễ */
    }
}

static void MX_GPIO_Init(void) {
    GPIO_InitTypeDef GPIO_InitStruct = {0};

    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOE_CLK_ENABLE(); /* Cấp clock cho PE4 nếu dùng nút K0 ở Thử thách 1 */

    /* Ban đầu kéo HIGH để TẮT cả 2 LED Onboard (Active-Low) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);

    GPIO_InitStruct.Pin   = GPIO_PIN_6 | GPIO_PIN_7;
    GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;
    GPIO_InitStruct.Pull  = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

    /* Cấu hình PE4 (BTN_K0) Input Pull-up phục vụ Thử thách 1 */
    GPIO_InitStruct.Pin  = GPIO_PIN_4;
    GPIO_InitStruct.Mode = GPIO_MODE_INPUT;
    GPIO_InitStruct.Pull = GPIO_PULLUP;
    HAL_GPIO_Init(GPIOE, &GPIO_InitStruct);
}
```

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Giám sát giá trị bằng Keil C Watch Window

Trong phiên debug Keil MDK (`Ctrl + F5`), mở cửa sổ **`Watch 1`** và nhập các biểu thức kiểm tra:

| Biểu thức quan sát | Kiểu dữ liệu | Giá trị ghi nhận | Phân tích trạng thái hệ thống |
|:---|:---:|:---:|:---|
| `msTick` (hoặc `uwTick`) | `uint32_t` | Tăng liên tục | Đồng hồ hệ thống $1\text{ ms}$ hoạt động bình thường |
| `My_Tasks[0].timer.period` | `uint32_t` | `500` | Chu kỳ tác vụ 1 (LED1 PA6) |
| `My_Tasks[1].timer.period` | `uint32_t` | `200` | Chu kỳ tác vụ 2 (LED2 PA7) |
| `My_Tasks[0].timer.expired` | `uint8_t` | Chớp `1` rồi về `0` | Cờ báo hết hạn chu kỳ của tác vụ 1 |
| `GPIOA->ODR` | `uint32_t` | Bit 6, Bit 7 đảo trạng thái | Hai chân ngõ ra đảo độc lập ở 2 tốc độ khác nhau |

> [!TIP] **Kiểm chứng thứ tự thực thi trên Debugger:**
> Đặt Breakpoint trong `Task_LED1_Toggle()` và `Task_LED2_Toggle()` để quan sát thứ tự Scheduler gọi từng tác vụ. Giải thích vì sao hai tác vụ có chu kỳ khác nhau nhưng vẫn được thực thi **tuần tự** trên cùng một CPU.

### 5.2 Kết quả đo kiểm mong đợi trên Oscilloscope 2 kênh

Kẹp đầu đo que CH1 vào chân **PA6 (Pin 31)** và que CH2 vào chân **PA7 (Pin 32)**, đầu kẹp mass nối vào **GND**. Thiết lập Oscilloscope:
- **Timebase:** $100\text{ ms/div}$ (để quan sát đồng thời cả hai chu kỳ $1000\text{ ms}$ và $400\text{ ms}$).
- **Volt/div:** $1.0\text{ V/div}$ hoặc $2.0\text{ V/div}$ trên cả 2 kênh.
- **Trigger:** Kênh CH1, sườn lên (Rising Edge).

```text
               KẾT QUẢ ĐO KIỂM MONG ĐỢI TRÊN MÁY HIỆN SÓNG (2 KÊNH)
  CH1 (PA6 - LED1): Chu kỳ T1 = 1000 ms, f1 = 1.0 Hz, Duty = 50% (LOW = SÁNG, HIGH = TẮT)
   3.3V ──┐                   ┌───────────────────┐                   ┌── (PA6 HIGH - TẮT)
    0V  ──┴───────────────────┘                   └───────────────────┴── (PA6 LOW  - SÁNG)
          ◄── T_LOW = 500ms ─►◄─ T_HIGH = 500ms ─►

  CH2 (PA7 - LED2): Chu kỳ T2 = 400 ms, f2 = 2.5 Hz, Duty = 50% (LOW = SÁNG, HIGH = TẮT)
   3.3V ──┐       ┌───────┐       ┌───────┐       ┌───────┐       ┌───────┐
    0V  ──┴───────┘       └───────┘       └───────┘       └───────┘       └──
          ◄─200ms►◄─200ms►◄─200ms►◄─200ms►◄─200ms►◄─200ms►◄─200ms►◄─200ms►
```
*(Lưu ý: Hai tác vụ được điều phối tuần tự trong cùng vòng lặp, **không** thực thi song song vật lý; tín hiệu trên Oscilloscope có vẻ chạy đồng thời vì chu kỳ của chúng độc lập nhau.)*

**Bảng so sánh kết quả lý thuyết và thực nghiệm:**

| Đại lượng đo kiểm | LED1 (CH1 — PA6) Lý thuyết | LED1 Đo thực tế | LED2 (CH2 — PA7) Lý thuyết | LED2 Đo thực tế |
|:---|:---:|:---:|:---:|:---:|
| **Chu kỳ ($T$)** | $1000\text{ ms}$ | `............ ms` | $400\text{ ms}$ | `............ ms` |
| **Tần số ($f$)** | $1.0\text{ Hz}$ | `............ Hz` | $2.5\text{ Hz}$ | `............ Hz` |
| **Hệ số lấp đầy ($D$)** | $50.0\%$ | `............ %` | $50.0\%$ | `............ %` |
| **Biên độ điện áp ($V_ {OH}$)** | $3.3\text{ V}$ | `............ V` | $3.3\text{ V}$ | `............ V` |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Cả 2 LED chớp giật cục hoặc Scheduler bị trễ** | • Có lệnh trễ chặn (`HAL_Delay` hoặc vòng lặp rỗng dài) bên trong tác vụ.<br>• Một tác vụ xử lý quá lâu làm chậm các tác vụ sau. | • Đo thời gian thực thi của từng tác vụ; kiểm tra xem có vòng lặp chờ hay `HAL_Delay()` không.<br>• Không thực hiện xử lý kéo dài trong một lần gọi Scheduler; tách tác vụ nặng thành nhiều bước nhỏ. |
| **2. Soft Timer không đếm thời gian (LED đứng yên)** | • Biến `msTick` không tăng do chưa kích hoạt ngắt SysTick (`TICKINT = 1`).<br>• Với HAL: Quên gọi `HAL_Init()` khiến `uwTick` không hoạt động. | • Kiểm tra hàm ngắt `SysTick_Handler` đã được liên kết trong bảng Vector ngắt chưa.<br>• Trong HAL: Đảm bảo ngắt SysTick có độ ưu tiên phù hợp (mặc định Priority 0 hoặc 15). |
| **3. LED chỉ nhấp nháy đúng 1 lần rồi ngừng hẳn** | • Quên gọi hàm `SoftTimer_Restart()` sau khi xử lý tác vụ xong.<br>• Cờ `expired` vẫn giữ giá trị 1 khiến hàm `SoftTimer_Check()` bỏ qua. | • Bổ sung lệnh `SoftTimer_Restart(t)` ngay sau khi thực thi hàm tác vụ để nạp mốc thời gian mới. |
| **4. Nguy cơ tràn số của biến thời gian `uint32_t` sau ~49.7 ngày** | • Biến đếm $32\text{-bit}$ sẽ tràn từ `0xFFFFFFFF` về `0x00000000` sau $2^{32}\text{ ms} \approx 49.71\text{ ngày}$. | • Phép tính hiệu `(uint32_t)(now - start) >= period` vẫn hoạt động đúng khi biến tick tràn một lần, với điều kiện khoảng thời gian cần đo nhỏ hơn miền phân biệt an toàn (**`period < 2^31 ms`**). |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Nếu thay đoạn mã kiểm tra `SoftTimer_Check` bằng lệnh `HAL_Delay(500)` để điều khiển LED1 (PA6), hiện tượng gì sẽ xảy ra với LED2 (PA7 vốn cần nhấp nháy mỗi 200 ms)?
   - *Gợi ý trả lời:* Trong thời gian `HAL_Delay(500)`, `SysTick` vẫn cập nhật bộ đếm tick `uwTick`, nhưng CPU bị giữ trong hàm chờ và không quay lại Scheduler để kiểm tra tác vụ LED2. Vì vậy, tác vụ LED2 bị trễ và không duy trì được chu kỳ $200\text{ ms}$.
2. **Câu 2:** Tại sao trường `expired` trong cấu trúc `SoftTimer_Type` bắt buộc phải được đặt lại về 0 sau khi tác vụ xử lý xong?
   - *Gợi ý trả lời:* Nếu không đặt lại `expired = 0` (thông qua `SoftTimer_Restart`), ở các vòng lặp tiếp theo, điều kiện `if (timer.expired)` sẽ luôn luôn đúng. Hệ thống sẽ liên tục gọi hàm tác vụ ở mỗi vòng lặp `while(1)` với tốc độ hàng triệu lần/giây thay vì đợi đủ chu kỳ thời gian quy định.
3. **Câu 3:** Trình bày ưu điểm của việc sử dụng mảng cấu trúc kết hợp con trỏ hàm `void (*Task_Handler)(void)` khi số lượng tác vụ trong hệ thống tăng lên từ 2 tác vụ lên 10 tác vụ.
   - *Gợi ý trả lời:* Với con trỏ hàm, thuật toán điều phối (Scheduler) được khái quát hóa thành một vòng lặp `for (int i = 0; i < N; i++)` duy nhất (độ phức tạp $O(N)$). Khi thêm một tác vụ mới, người lập trình chỉ cần tăng kích thước mảng và khai báo hàm mới mà không cần phải can thiệp hay sửa đổi cấu trúc vòng lặp chính `while(1)`.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Bổ sung tác vụ quét nút bấm Non-blocking kế thừa `Lab3b`):**
   - Mở rộng hệ thống lên **3 tác vụ** (`#define TOTAL_TASKS 3`):
     - Tác vụ 1: Nhấp nháy LED1 (`PA6`) mỗi $500\text{ ms}$.
     - Tác vụ 2: Nhấp nháy LED2 (`PA7`) mỗi $200\text{ ms}$.
     - Tác vụ 3: Quét nút bấm **K0 (`PE4`)** với chu kỳ $20\text{ ms}$, xử lý **dội phím không chặn** (không dùng `HAL_Delay()` trong tác vụ quét nút), **chỉ tạo sự kiện một lần cho mỗi lần nhấn hợp lệ** để tránh lặp Pause/Resume khi giữ nút. *(Lưu ý: Khi Resume bằng `SoftTimer_Start()`, thời gian của tác vụ được tính lại từ đầu.)*
2. **Thử thách 2 (Điều khiển nhịp tim LED Breathing Non-blocking — Nâng cao):**
   - Viết tác vụ thay đổi độ sáng LED bằng thuật toán PWM mềm (Soft PWM) dựa trên Soft Timer chu kỳ $1\text{ ms}$ mà không ảnh hưởng tới LED còn lại *(lưu ý Soft PWM có giới hạn về độ phân giải và độ ổn định thời gian, không thay thế PWM phần cứng ở `Lab7b` trong ứng dụng thực tế)*.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 5)**
> [← Lab4a](Lab4a%20-%20Tao%20tre%20va%20dinh%20thoi%20bang%20SysTick.md) | [📖 Lý thuyết Chương 04](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2004%20%28Mới%29%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md) | [Bài tiếp: Lab5 – Ngắt ngoại vi EXTI và NVIC →](Lab5%20-%20Ngat%20ngoai%20EXTI%20va%20quan%20ly%20ngat%20NVIC.md)

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #systick #soft_timer #non_blocking #da_nhiem #cooperative_multitasking #function_pointer #stm32f407vet6 #f4ve #oscilloscope

