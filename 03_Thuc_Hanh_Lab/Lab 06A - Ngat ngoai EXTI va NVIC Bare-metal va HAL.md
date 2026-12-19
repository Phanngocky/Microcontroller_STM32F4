> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 06 - Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI|📖 Lý thuyết Chương 6]] | [[Lab 05B - Non-blocking Soft Timer va Da nhiem|← Lab 05B (Soft Timer)]] | [[Lab 07A - Dinh thoi Timer tao ngat chu ky 1s Bare-metal va HAL|Bài tiếp: Lab 07A (Timer ngắt 1s) →]]

---

# Bài Thực hành Lab 06A: Ngắt ngoại vi EXTI và NVIC — Bare-metal và HAL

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
>   - Đã học Chương 06: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI.
>   - Đã hoàn thành Lab 04B: Đọc nút nhấn PA0 (WK_UP) / PE3 (K1) và điều khiển LED PA6.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Cấu hình cơ chế ngắt ngoài (External Interrupt — EXTI) trên chân **PA0 (nút nhấn WK_UP)** để đảo trạng thái **LED1 Onboard (PA6)** theo thời gian thực trên kit STM32F407VET6. Triển khai theo hai phương pháp chuẩn: Bare-metal CMSIS (can thiệp trực tiếp 5 tầng thanh ghi phần cứng: RCC, GPIO, SYSCFG, EXTI, NVIC và hiểu sâu cơ chế xóa cờ W1C) và STM32Cube HAL (cấu hình CubeMX, ngắt NVIC và xử lý đa tầng thông qua Callback). Kiểm chứng độ trễ đáp ứng của CPU và hiện tượng nảy tiếp điểm nút bấm bằng công cụ Keil C Watch Window và máy hiện sóng Oscilloscope 2 kênh.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. Phân biệt rõ sự khác nhau giữa cơ chế **Thăm dò (Polling)** và **Ngắt (Interrupt)** về hiệu suất CPU và tính tức thời của hệ thống nhúng.
> 2. Nắm vững **quy trình 5 bước** cấu hình ngắt ngoại vi EXTI mức thanh ghi: Cấp clock ngoại vi $\rightarrow$ Cấu hình chân GPIO $\rightarrow$ Định tuyến SYSCFG $\rightarrow$ Cấu hình bộ kích hoạt EXTI $\rightarrow$ Thiết lập độ ưu tiên và bật kênh ngắt trong NVIC.
> 3. Hiểu sâu cơ chế **Write 1 to Clear (W1C)** trên thanh ghi cờ trạng thái `EXTI->PR` và hậu quả gây treo chip vĩnh viễn nếu xóa cờ sai cách.
> 4. Phân tích kiến trúc xử lý ngắt 3 tầng của thư viện HAL: Trình phục vụ ngắt ngoại lệ `EXTI0_IRQHandler` $\rightarrow$ Hàm điều phối trung gian `HAL_GPIO_EXTI_IRQHandler` $\rightarrow$ Hàm phản hồi ứng dụng `HAL_GPIO_EXTI_Callback`.
> 5. Sử dụng **Keil C Watch Window** để giám sát thanh ghi `EXTI->PR`, `NVIC->IP[]`, `NVIC->ISER[]` và biến đếm số lần ngắt `cnt_exti`.
> 6. Sử dụng **Oscilloscope 2 kênh** để đo đạc độ trễ đáp ứng ngắt (Interrupt Latency) từ lúc nút bấm tạo sườn lên tại PA0 đến khi chân ngõ ra PA6 đảo trạng thái (chỉ vài chục nano giây).

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn nút WK_UP (PA0), nút K0 (PE4), LED1 (PA6) |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Cáp bus nạp SWD nối qua Header P1 |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số **2 kênh** (băng thông $\ge 20\text{ MHz}$) | 01 | Đo tín hiệu nút bấm và tín hiệu đảo LED |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp nguồn 5V DC | 01 | Cấp nguồn bo mạch qua cổng Micro-USB |
| 5 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x hoặc STM32CubeIDE & CubeMX | 01 | Đã cài đặt driver ST-Link USB |

### 1.2 Sơ đồ kết nối phần cứng và thiết bị đo kiểm

```text
┌─────────────────────────────────────────────────────────────┐
│                 STM32F407VET6 (LQFP100)                     │
│                                                             │
│  [NGÕ VÀO NGẮT EXTI0]                                       │
│  3.3V ───[ Nút WK_UP ]───┬─── PA0 (Pin 23)                  │ ──► Sườn lên khi nhấn (Active-High)
│                          │                                  │
│                      [ R 10kΩ ] (Kéo xuống nội bộ Pull-down)│
│                          │                                  │
│                         GND                                 │
│                                                             │
│  [NGÕ RA ĐIỀU KHIỂN LED1]                                   │
│  3.3V ───[ LED1 (D1) Onboard ]───[ R 1kΩ ]─── PA6 (Pin 31)  │ ──► Mạch Sink Active-Low: 0V Sáng, 3.3V Tắt
└─────────────────────────────────────────────────────────────┘
          │ (PA0)                               │ (PA6)
          ▼                                     ▼
   ┌─────────────┐                       ┌─────────────┐
   │ Que đo CH1  │ (Oscilloscope)        │ Que đo CH2  │ (Oscilloscope)
   └─────────────┘                       └─────────────┘
          Kẹp mass GND cả 2 que đo ──────► Nối chung cọc GND trên kit

    MẠCH NẠP ST-LINK V2 RỜI ──► NỐI VÀO HEADER P1 TRÊN BO MẠCH F4VE:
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

> [!IMPORTANT] **Đặc tả mức logic phần cứng kit F4VE:**
> - **Nút nhấn WK_UP (PA0 - Pin 23):** Mạch đấu kiểu **Active-High**. Khi nhấn nút: PA0 nối lên 3.3V (HIGH $\rightarrow$ tạo sườn lên); khi thả nút: PA0 về 0V (LOW). Bắt buộc phải cấu hình điện trở **Pull-down nội bộ** và kích hoạt ngắt theo **sườn lên (Rising Edge)**.
> - **LED1 Onboard (PA6 - Pin 31):** Mạch đấu kiểu **Active-Low (Sink current)**. Xuất 0V LED sáng, xuất 3.3V LED tắt.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ NGUYÊN LÝ NGẮT NGOẠI VI EXTI

### 2.1 Luồng tín hiệu ngắt từ phần cứng vào lõi ARM Cortex-M4

Tín hiệu ngắt từ một chân GPIO vật lý phải đi qua chuỗi 5 khối phần cứng trước khi CPU nhảy vào thực thi trình phục vụ ngắt (ISR):

```text
Chân PA0 vật lý (Nhấn nút → Sườn lên 0V lên 3.3V)
       │
       ▼
[Khối Dồn kênh SYSCFG_EXTICR1]: Chọn Port A kết nối vào Line 0 (Bit [3:0] = 0000)
       │
       ▼
[Khối Dò sườn EXTI_RTSR]: Bộ dò sườn lên phát hiện xung chuyển mức
       │
       ▼
[Khối Mặt nạ ngắt EXTI_IMR]: Cổng logic AND kiểm tra bit mở mặt nạ (IMR[0] = 1)
       │
       ▼
[Thanh ghi cờ EXTI_PR]: Cờ Pending bật lên 1 (PR[0] = 1)
       │
       ▼
[Bộ điều khiển NVIC]: Kiểm tra độ ưu tiên ngắt (IP[6]) và mặt nạ cho phép (ISER[0])
       │
       ▼
CPU tạm dừng chương trình chính → Nhảy vào EXTI0_IRQHandler()
       │
       ▼
Thực thi xử lý ứng dụng → XÓA CỜ NGẮT BẰNG CƠ CHẾ W1C (EXTI->PR = 1)
       │
       ▼
CPU khôi phục ngữ cảnh (Unstacking) và quay lại chương trình chính
```

### 2.2 Bản đồ thanh ghi ngoại vi liên quan

| Ngoại vi | Tên thanh ghi | Địa chỉ tuyệt đối | Tên CMSIS | Chức năng chi tiết |
|:---|:---|:---:|:---|:---|
| **RCC** | AHB1ENR | `0x40023830` | `RCC->AHB1ENR` | Bật clock GPIOA (Bit 0) cho PA0 và PA6 |
| **RCC** | APB2ENR | `0x40023844` | `RCC->APB2ENR` | Bật clock SYSCFG (Bit 14) cho bộ dồn kênh ngắt |
| **SYSCFG** | EXTICR1 | `0x40013808` | `SYSCFG->EXTICR[0]` | Định tuyến Port A (giá trị 0000) vào đường ngắt Line 0 |
| **EXTI** | RTSR | `0x40013C08` | `EXTI->RTSR` | Kích hoạt phát hiện sườn lên (Rising Trigger) cho Line 0 |
| **EXTI** | FTSR | `0x40013C0C` | `EXTI->FTSR` | Tắt phát hiện sườn xuống cho Line 0 |
| **EXTI** | IMR | `0x40013C00` | `EXTI->IMR` | Mở mặt nạ ngắt (Interrupt Mask) cho Line 0 |
| **EXTI** | PR | `0x40013C14` | `EXTI->PR` | Cờ báo ngắt đang chờ xử lý (Pending Register — cơ chế W1C) |
| **NVIC** | IP[6] | `0xE000E406` | `NVIC->IP[6]` | Thanh ghi 8-bit thiết lập độ ưu tiên của ngắt `EXTI0_IRQn` |
| **NVIC** | ISER[0] | `0xE000E100` | `NVIC->ISER[0]` | Bật kênh nhận ngắt `EXTI0_IRQn` (Bit 6 = 1) |

> [!CAUTION] **Cơ chế W1C (Write 1 to Clear) — Nguyên tắc sống còn:**
> Thanh ghi cờ ngắt `EXTI->PR` sử dụng cơ chế phần cứng **Write 1 to Clear**:
> - ❌ **LỆNH SAI:** `EXTI->PR &= ~(1UL << 0);` $\rightarrow$ Thao tác đọc-sửa-ghi này ghi `0` vào bit 0 và vô tình ghi `1` vào các bit pending khác, **không thể xóa cờ bit 0**!
> - ✅ **LỆNH ĐÚNG:** `EXTI->PR = (1UL << 0);` $\rightarrow$ Ghi trực tiếp giá trị `1` vào bit cần xóa. Phần cứng bên trong vi điều khiển sẽ kích hoạt mạch logic xóa cờ về `0`.
>
> Nếu quên xóa cờ ngắt, ngay khi CPU thoát khỏi ISR, NVIC thấy cờ `PR[0]` vẫn bằng `1` nên lập tức kích hoạt lại ngắt $\rightarrow$ CPU rơi vào vòng lặp ngắt vĩnh viễn (**Treo chip**).

---

## 3. PHẦN 1: BARE-METAL CMSIS — CẤU HÌNH NGẮT 5 BƯỚC

### 3.1 Mã nguồn C Bare-metal: Khởi tạo ngắt EXTI0 và điều khiển LED1 (PA6)

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 06A – PHẦN 1: BARE-METAL CMSIS
 * Cấu hình ngắt ngoài EXTI0 (chân PA0) điều khiển đảo trạng thái LED1 (PA6)
 * Kit: STM32F407VET6 (F4VE) – HCLK: 168 MHz
 * ============================================================================== */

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
    volatile uint32_t AHB1ENR;  // 0x30 — Bit 0 = GPIOAEN
    uint32_t          RESERVED2[3];
    volatile uint32_t APB2ENR;  // 0x44 — Bit 14 = SYSCFGEN
} RCC_TypeDef;

typedef struct {
    volatile uint32_t MEMRMP;
    volatile uint32_t PMC;
    volatile uint32_t EXTICR[4]; // EXTICR1-4: Dồn kênh chân GPIO vào EXTI Line
} SYSCFG_TypeDef;

typedef struct {
    volatile uint32_t IMR;    // Interrupt Mask Register
    volatile uint32_t EMR;    // Event Mask Register
    volatile uint32_t RTSR;   // Rising Trigger Selection Register
    volatile uint32_t FTSR;   // Falling Trigger Selection Register
    volatile uint32_t SWIER;  // Software Interrupt Event Register
    volatile uint32_t PR;     // Pending Register (W1C)
} EXTI_TypeDef;

typedef struct {
    volatile uint32_t ISER[8];        // Interrupt Set Enable
    uint32_t          RESERVED0[24];
    volatile uint32_t ICER[8];
    uint32_t          RESERVED1[24];
    volatile uint32_t ISPR[8];
    uint32_t          RESERVED2[24];
    volatile uint32_t ICPR[8];
    uint32_t          RESERVED3[24];
    volatile uint32_t IABR[8];
    uint32_t          RESERVED4[56];
    volatile uint8_t  IP[240];        // Priority Register (mỗi IRQ là 1 byte)
} NVIC_TypeDef;

#define GPIOA           ((GPIO_TypeDef *)   GPIOA_BASE)
#define RCC             ((RCC_TypeDef *)    RCC_BASE)
#define SYSCFG          ((SYSCFG_TypeDef *) SYSCFG_BASE)
#define EXTI            ((EXTI_TypeDef *)   EXTI_BASE)
#define NVIC            ((NVIC_TypeDef *)   NVIC_BASE)

/* Biến đếm số lần kích hoạt ngắt (volatile để tránh tối ưu hóa compiler) */
volatile uint32_t cnt_exti = 0;

/*
 * EXTI0_IRQHandler — Trình phục vụ ngắt ngoài cho Line 0 (Exception Vector)
 * Vị trí bảng Vector: Offset 0x00000058, IRQ số 6 (EXTI0_IRQn)
 */
void EXTI0_IRQHandler(void) {
    /* Bước 1: Kiểm tra đúng cờ ngắt Line 0 đang pending */
    if (EXTI->PR & (1UL << 0)) {
        /* Bước 2: Xử lý tác vụ ứng dụng */
        cnt_exti++;
        GPIOA->ODR ^= (1UL << 6); // Đảo trạng thái LED1 (PA6)

        /* Bước 3: XÓA CỜ NGẮT BẰNG CƠ CHẾ W1C (BẮT BUỘC) */
        EXTI->PR = (1UL << 0);    // Ghi 1 vào bit 0 để xóa cờ
    }
}

int main(void) {
    /* ═══════════════════════════════════════════════════════════════════
     * BƯỚC 1: Cấp xung nhịp Clock cho GPIOA và SYSCFG
     * ═══════════════════════════════════════════════════════════════════ */
    RCC->AHB1ENR |= (1UL << 0);   // Bật clock GPIOA (Bit 0)
    RCC->APB2ENR |= (1UL << 14);  // Bật clock SYSCFG (Bit 14)

    /* ═══════════════════════════════════════════════════════════════════
     * BƯỚC 2: Cấu hình GPIO (PA0 Input Pull-down, PA6 Output Push-Pull)
     * ═══════════════════════════════════════════════════════════════════ */
    /* Cấu hình PA0: Chế độ Input (00), Trở kéo xuống Pull-down (10) */
    GPIOA->MODER &= ~(0x3UL << (0 * 2));
    GPIOA->PUPDR &= ~(0x3UL << (0 * 2));
    GPIOA->PUPDR |=  (0x2UL << (0 * 2)); // Pull-down

    /* Cấu hình PA6: Chế độ Output (01), Push-Pull, Low speed */
    GPIOA->MODER &= ~(0x3UL << (6 * 2));
    GPIOA->MODER |=  (0x1UL << (6 * 2));
    GPIOA->OTYPER &= ~(1UL << 6);
    GPIOA->OSPEEDR &= ~(0x3UL << (6 * 2));
    GPIOA->PUPDR &= ~(0x3UL << (6 * 2));

    /* Ban đầu kéo HIGH để TẮT LED1 (Active-Low) */
    GPIOA->BSRR = (1UL << 6);

    /* ═══════════════════════════════════════════════════════════════════
     * BƯỚC 3: Cấu hình SYSCFG — Định tuyến chân PA0 vào đường ngắt EXTI0
     * ═══════════════════════════════════════════════════════════════════ */
    /* SYSCFG_EXTICR1: Bit [3:0] gán 0000 để chọn Port A cho EXTI Line 0 */
    SYSCFG->EXTICR[0] &= ~(0xFUL << 0);
    SYSCFG->EXTICR[0] |=  (0x0UL << 0);

    /* ═══════════════════════════════════════════════════════════════════
     * BƯỚC 4: Cấu hình EXTI — Kích hoạt sườn lên và mở mặt nạ ngắt
     * ═══════════════════════════════════════════════════════════════════ */
    EXTI->RTSR |= (1UL << 0);   // Bắt sườn lên (Rising edge khi nhấn WK_UP)
    EXTI->FTSR &= ~(1UL << 0);  // Tắt sườn xuống
    EXTI->IMR  |= (1UL << 0);   // Mở mặt nạ ngắt cho Line 0

    /* ═══════════════════════════════════════════════════════════════════
     * BƯỚC 5: Cấu hình NVIC — Đặt độ ưu tiên và cho phép ngắt EXTI0
     * ═══════════════════════════════════════════════════════════════════ */
    /* EXTI0_IRQn có số ngắt IRQ = 6. 
     * STM32F4 dùng 4 bit cao của byte IP[6]. Ghi 0x50 = mức ưu tiên 5. */
    NVIC->IP[6]     = (uint8_t)0x50; 
    NVIC->ISER[0]  |= (1UL << 6);     // Bật kênh ngắt số 6 trong ISER[0]

    /* Vòng lặp chính: CPU hoàn toàn rảnh rỗi */
    while (1) {
        /* CPU có thể thực thi các tác vụ tính toán khác hoặc ngủ ở chế độ Sleep */
    }

    return 0;
}
```

---

## 4. PHẦN 2: STM32CUBE HAL — LẬP TRÌNH ỨNG DỤNG THỰC TẾ

### 4.1 Cấu hình dự án trên STM32CubeMX

| Mục cấu hình | Tham số thiết lập | Ý nghĩa chức năng |
|:---|:---|:---|
| **Pinout → Chân PA0** | `GPIO_EXTI0` | Gán chân PA0 làm nguồn kích hoạt ngắt EXTI Line 0 |
| **System Core → GPIO → PA0** | GPIO Mode: `External Interrupt Mode with Rising edge trigger detection`<br>GPIO Pull-up/Pull-down: `Pull-down` | Bắt sườn lên khi nhấn nút WK_UP, kéo chân xuống 0V khi thả nút |
| **Pinout → Chân PA6** | `GPIO_Output`, Label: `LED1` | Ngõ ra điều khiển LED1 D1 Onboard (Pin 31 LQFP100) |
| **System Core → NVIC** | `EXTI line0 interrupt`: **Enabled**<br>Preemption Priority: `2`, Sub Priority: `0` | Cho phép ngắt EXTI0 với mức ưu tiên thấp hơn SysTick (0) |
| **System Core → RCC** | High Speed Clock (HSE): `Crystal/Ceramic Resonator` | Sử dụng thạch anh ngoài $8\text{ MHz}$ |
| **Clock Configuration** | HCLK: `168 MHz` | Tốc độ xung nhịp tối đa |

### 4.2 Triển khai mã nguồn HAL — Kiến trúc 3 tầng ngắt Callback

Trong thư viện STM32Cube HAL, quá trình xử lý ngắt được phân chia thành 3 lớp rõ ràng:
1. **Lớp 1 (ISR phần cứng trong `stm32f4xx_it.c`):** Hàm `EXTI0_IRQHandler()` nhận ngắt từ NVIC và chuyển tiếp sang hàm xử lý chung của HAL.
2. **Lớp 2 (Hàm điều phối HAL trong `stm32f4xx_hal_gpio.c`):** Hàm `HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_0)` kiểm tra cờ `PR`, tự động thực hiện lệnh xóa cờ **W1C**, sau đó gọi hàm Callback.
3. **Lớp 3 (Hàm phản hồi ứng dụng trong `main.c`):** Hàm `HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin)` do người lập trình định nghĩa để thực hiện logic điều khiển LED.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 06A – PHẦN 2: STM32CUBE HAL
 * Xử lý ngắt nút nhấn PA0 điều khiển LED1 (PA6) bằng cơ chế Callback
 * Kit: STM32F407VET6 (F4VE)
 * ============================================================================== */

#include "main.h"

void SystemClock_Config(void);
static void MX_GPIO_Init(void);

/* Biến đếm số lần ngắt toàn cục */
volatile uint32_t cnt_exti = 0;

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();

    while (1) {
        /* CPU hoàn toàn tự do — ngắt PA0 được xử lý tự động trong Callback */
    }
}

/*
 * HAL_GPIO_EXTI_Callback — Hàm phản hồi ngắt của người dùng (Lớp 3)
 * Lưu ý: Khi hàm này được gọi, HAL đã tự động xóa cờ EXTI->PR rồi.
 * Ta KHÔNG cần phải thao tác xóa cờ thủ công nữa.
 */
void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
    if (GPIO_Pin == GPIO_PIN_0) {
        cnt_exti++;
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); // Đảo trạng thái LED1 (PA6)
    }
}

static void MX_GPIO_Init(void) {
    GPIO_InitTypeDef GPIO_InitStruct = {0};

    /* 1. Bật clock cho cổng GPIOA */
    __HAL_RCC_GPIOA_CLK_ENABLE();

    /* 2. Cấu hình chân PA6 (LED1 Onboard) làm ngõ ra Output Push-Pull */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET); // Ban đầu TẮT LED (Active-Low)
    GPIO_InitStruct.Pin   = GPIO_PIN_6;
    GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;
    GPIO_InitStruct.Pull  = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

    /* 3. Cấu hình chân PA0 làm ngõ vào ngắt sườn lên có Pull-down */
    GPIO_InitStruct.Pin  = GPIO_PIN_0;
    GPIO_InitStruct.Mode = GPIO_MODE_IT_RISING;
    GPIO_InitStruct.Pull = GPIO_PULLDOWN;
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

    /* 4. Cấu hình mức ưu tiên và kích hoạt ngắt NVIC cho EXTI0 */
    HAL_NVIC_SetPriority(EXTI0_IRQn, 2, 0); // Preemption = 2, Sub = 0
    HAL_NVIC_EnableIRQ(EXTI0_IRQn);
}
```

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Giám sát giá trị bằng Keil C Watch Window

Trong phiên gỡ lỗi Keil MDK (`Ctrl + F5`), mở cửa sổ **`Watch 1`** và nhập các biểu thức kiểm tra:

| Biểu thức quan sát | Kiểu dữ liệu | Giá trị ghi nhận | Phân tích trạng thái phần cứng |
|:---|:---:|:---:|:---|
| `EXTI->IMR` | `uint32_t` | `0x00000001` | Bit 0 = 1: Tuyến ngắt Line 0 đã được mở mặt nạ |
| `EXTI->RTSR` | `uint32_t` | `0x00000001` | Bit 0 = 1: Bộ dò sườn lên đã kích hoạt |
| `EXTI->PR` | `uint32_t` | Thường trực `0x00000000` | Cờ chỉ nhảy lên `1` trong khoảnh khắc rồi được xóa về `0` |
| `NVIC->IP[6]` | `uint8_t` | `0x50` (hoặc `0x20`) | Byte ưu tiên của IRQ 6 trong NVIC |
| `cnt_exti` | `uint32_t` | Tăng mỗi lần nhấn | Số lần nhấn nút được ghi nhận |
| `GPIOA->ODR` | `uint32_t` | Bit 6 đảo trạng thái | Trạng thái bật/tắt của LED1 (PA6) |

### 5.2 Kết quả đo kiểm mong đợi trên Oscilloscope 2 kênh

Kẹp đầu que đo **CH1 vào chân PA0 (Pin 23)**, que đo **CH2 vào chân PA6 (Pin 31)**, kẹp mass vào chân **GND**. Thiết lập máy hiện sóng:
- **Timebase:** $5\text{ ms/div}$ (để quan sát hiện tượng nảy tiếp điểm) hoặc $50\text{ ns/div}$ (để đo độ trễ đáp ứng ngắt).
- **Trigger:** Kênh CH1, sườn lên (Rising Edge), chế độ **Single** hoặc **Normal**.

```text
               KẾT QUẢ ĐO KIỂM TRÊN MÁY HIỆN SÓNG (OSCILLOSCOPE 2 KÊNH)
  CH1 (PA0 - Nút WK_UP): Khi nhấn tạo sườn lên từ 0V lên 3.3V
   3.3V ──┐             ┌──────────────────────────────────────────────────
    0V  ──┴─────────────┘ (Khoảnh khắc nhấn nút)
          ▲
          │ Độ trễ đáp ứng ngắt (Interrupt Latency) ≈ 60 - 150 ns
          ▼
  CH2 (PA6 - LED1 D1): Đảo trạng thái ngõ ra (ví dụ từ TẮT sang SÁNG)
   3.3V ────────────────┐                                   (Trước: HIGH Tắt)
    0V  ────────────────┴────────────────────────────────── (Sau: LOW Sáng)
```

**Bảng ghi nhận kết quả đo kiểm:**

| Thông số đo kiểm | Giá trị lý thuyết / Thiết kế | Giá trị đo thực tế trên kit | Nhận xét |
|:---|:---:|:---:|:---|
| **Điện áp PA0 khi thả nút** | $0.0\text{ V}$ (Pull-down) | `............ V` | Trở kéo xuống hoạt động tốt |
| **Điện áp PA0 khi nhấn nút** | $3.3\text{ V}$ | `............ V` | Tiếp điểm nút nhấn đóng chắc chắn |
| **Độ trễ đáp ứng ngắt** | $\le 150\text{ ns}$ tại $168\text{ MHz}$ | `............ ns` | Thời gian từ sườn lên PA0 đến khi PA6 đảo mức |
| **Số lần LED đảo sau 10 lần nhấn** | $10\text{ lần}$ | `............ lần` | Đánh giá mức độ ảnh hưởng của rung phím (Bounce) |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Nhấn nút 1 lần nhưng LED đảo liên tục nhiều lần (`cnt_exti` tăng vọt)** | • Hiện tượng rung nảy tiếp điểm cơ học (Contact Bounce) tạo ra hàng loạt sườn xung giả trong vài mili-giây đầu.<br>• Bộ phát hiện sườn EXTI cực nhạy nên nhận diện tất cả các xung nhiễu này. | • Thêm mạch lọc phần cứng: tụ gốm $100\text{ nF}$ mắc song song với nút nhấn.<br>• Hoặc thêm bộ lọc phần mềm trong Callback: kiểm tra thời gian trôi qua giữa 2 lần ngắt liên tiếp `if ((now - last_tick) > 50)`. |
| **2. Nhấn nút nhưng chương trình bị đơ cứng (CPU rơi vào vòng lặp vô tận)** | • Quên viết lệnh xóa cờ `EXTI->PR = (1UL << 0)` trong hàm ISR Bare-metal.<br>• Hoặc xóa sai cách bằng lệnh `EXTI->PR &= ~(1UL << 0)`. | • Kiểm tra lại cú pháp xóa cờ: bắt buộc ghi giá trị `1` trực tiếp vào cờ pending: `EXTI->PR = (1UL << 0);`. |
| **3. Nhấn nút nhưng LED hoàn toàn không phản ứng (không vào ngắt)** | • Quên cấp clock cho khối ngoại vi SYSCFG (`RCC->APB2ENR \|= (1<<14)`).<br>• Chưa bật bit mở mặt nạ trong `EXTI->IMR` hoặc chưa bật ngắt trong `NVIC->ISER[0]`.<br>• Cấu hình sai chiều sườn xung (bắt sườn xuống thay vì sườn lên cho nút WK_UP). | • Kiểm tra lại giá trị thanh ghi bằng Watch Window: `EXTI->IMR` phải có bit 0 bằng 1, `NVIC->ISER[0]` phải có bit 6 bằng 1.<br>• Đảm bảo `EXTI->RTSR` bật bit 0. |
| **4. Chương trình bị treo Deadlock khi gọi `HAL_Delay` trong Callback ngắt** | • Ngắt `EXTI0_IRQn` đang có độ ưu tiên cao hơn hoặc bằng ngắt SysTick (độ ưu tiên 0).<br>• Hàm `HAL_Delay()` chờ biến `uwTick` nhưng SysTick bị chặn không chạy được. | • Tuyệt đối không dùng `HAL_Delay()` bên trong hàm ngắt.<br>• Đặt độ ưu tiên của EXTI0 lớn hơn SysTick (ví dụ Preemption = 2) thông qua `HAL_NVIC_SetPriority()`. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Tại sao thanh ghi `EXTI->PR` lại được thiết kế theo cơ chế Write 1 to Clear (W1C) thay vì cơ chế ghi 0 để xóa thông thường?
   - *Gợi ý trả lời:* Cơ chế W1C cho phép xóa cờ của một kênh ngắt cụ thể một cách an toàn và mang tính nguyên tử (Atomic) chỉ bằng một lệnh ghi đơn lẻ (`STR`), không cần trải qua chuỗi lệnh Đọc - Sửa - Ghi (Read-Modify-Write). Nếu dùng cơ chế ghi 0, thao tác đọc-sửa-ghi có thể vô tình xóa nhầm cờ của một kênh ngắt khác vừa mới xuất hiện ngay tại thời điểm đó.
2. **Câu 2:** Giải thích vai trò của khối dồn kênh SYSCFG trong kiến trúc ngắt ngoại vi của vi điều khiển STM32.
   - *Gợi ý trả lời:* STM32 có hàng chục chân ngõ vào GPIO (PAx, PBx, PCx, PDx, PEx...) nhưng bộ EXTI chỉ có 16 đường ngắt GPIO độc lập (Line 0 đến Line 15). Khối dồn kênh SYSCFG đóng vai trò làm switch chuyển mạch cho phép chọn một trong các chân cùng số (ví dụ PA0, PB0, PC0, PD0 hoặc PE0) kết nối vào đường EXTI Line 0 tại một thời điểm nhất định.
3. **Câu 3:** Tại sao bắt buộc phải khai báo từ khóa `volatile` cho biến đếm `cnt_exti` được sửa đổi bên trong hàm phục vụ ngắt?
   - *Gợi ý trả lời:* Biến `cnt_exti` được thay đổi không đồng bộ bên trong ngắt ISR mà trình biên dịch không thể dự đoán được thông qua luồng thực thi thông thường của hàm `main()`. Từ khóa `volatile` chỉ thị cho compiler luôn luôn đọc giá trị trực tiếp từ ô nhớ RAM mỗi khi biến được truy xuất, ngăn chặn việc tối ưu hóa biến vào thanh ghi tạm thời của CPU.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Ngắt kép với hai nút bấm khác mức tích cực):**
   - Viết chương trình mở rộng kết hợp đồng thời **2 ngắt ngoài**:
     - Nút **WK_UP (PA0 - Pin 23)**: Kích hoạt ngắt **EXTI0**, bắt sườn lên (Rising edge), điều khiển bật/tắt **LED1 (PA6)**.
     - Nút **K0 (PE4 - Pin 3)**: Kích hoạt ngắt **EXTI4**, bắt sườn xuống (Falling edge do mạch nút K0 là Active-Low), điều khiển bật/tắt **LED2 (D3) (PA7)**.
2. **Thử thách 2 (Lọc rung phím bằng phần mềm Non-blocking):**
   - Cải tiến hàm `HAL_GPIO_EXTI_Callback` bằng cách sử dụng nhịp thời gian của `HAL_GetTick()` để loại bỏ hoàn toàn hiện tượng rung phím (Debounce) với ngưỡng cửa sổ thời gian $50\text{ ms}$.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 06 - Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI|📖 Lý thuyết Chương 6]] | [[Lab 05B - Non-blocking Soft Timer va Da nhiem|← Lab 05B (Soft Timer)]] | [[Lab 07A - Dinh thoi Timer tao ngat chu ky 1s Bare-metal va HAL|Bài tiếp: Lab 07A (Timer ngắt 1s) →]]

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #exti #nvic #interrupt #isr #bare_metal #hal #callback #w1c #stm32f407vet6 #f4ve #oscilloscope

