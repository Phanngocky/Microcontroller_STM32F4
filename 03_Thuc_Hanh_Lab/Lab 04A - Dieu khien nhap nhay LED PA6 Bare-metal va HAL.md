> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 03: GPIO](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2003%20(Mới)%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | [[Lab 00 - Cai dat moi truong va Lam quen Kit F4VE|← Lab 00 (Cài đặt môi trường)]] | [[Lab 04B - Doc nut nhan PA0 va dieu khien LED PA6|Lab 04B (GPIO Input) →]]

---

# Bài Thực hành Lab 04A: Điều khiển nhấp nháy LED PA6 Onboard — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 3** (`Chương 03` – GPIO Output).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 02 (Mới)** (C Bare-metal & CMSIS), **Chương 03 (Mới)** (GPIO) và hoàn thành **Lab 00**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Xây dựng chương trình điều khiển nhấp nháy **LED1 (D1) Onboard tại chân `PA6`** (Active-Low) theo ba cách tiếp cận rõ ràng: **(1) Bare-metal – Tự ánh xạ thanh ghi** (để hiểu địa chỉ nền và cấu trúc thanh ghi), **(2) CMSIS-Device chuẩn (`stm32f4xx.h`)** và **(3) STM32CubeMX / HAL**. Sinh viên dự đoán trước giá trị thanh ghi `MODER`, `OTYPER`, `BSRR`, `ODR`, kiểm chứng trên **Keil Debugger** và đo chu kỳ/tần số trên **Oscilloscope**.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. Trình bày được quy trình 5 bước khởi tạo ngoại vi GPIO từ cấp xung nhịp bus AHB1 đến cấu hình các thanh ghi chức năng (`MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `BSRR`).
> 2. Phân tích rõ sự khác biệt giữa phương pháp tiếp cận Bare-metal CMSIS và thư viện chuẩn STM32Cube HAL.
> 3. Cấu hình chân GPIO ngõ ra bằng phần mềm đồ họa STM32CubeMX và vận dụng thành thạo các hàm `HAL_GPIO_WritePin`, `HAL_GPIO_TogglePin`, `HAL_Delay`.
> 4. Sử dụng công cụ Keil C Watch Window để giám sát trạng thái từng bit của thanh ghi GPIOA và RCC theo thời gian thực.
> 5. Sử dụng máy hiện sóng Oscilloscope để đo đạc và đối chiếu các thông số xung thực tế: chu kỳ $T$, tần số $f$, điện áp đỉnh $V_{HIGH}$, thời gian sườn lên $t_r$ trên chân PA6 (hoặc chân mở rộng PA7).

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn LED1 (D1 - PA6) và LED2 (D3 - PA7) |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (giao tiếp USB) | 01 | Cáp bus cái - cái nối qua Header P1 (SWD) |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số 1 hoặc 2 kênh (băng thông $\ge 20\text{ MHz}$) | 01 | Kèm que đo $1\times/10\times$ kẹp mass |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp cấp nguồn 5V DC | 01 | Cấp nguồn nuôi bo mạch |
| 5 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x hoặc STM32CubeIDE & CubeMX | 01 | Đã cài đặt ST-Link USB Driver |

### 1.2 Sơ đồ kết nối phần cứng và mạch đo kiểm

```text
┌─────────────────────────────────────────────────────────────┐
│             STM32F407VET6 (F4VE - LQFP100)                  │
│                                                             │
│  3.3V ───[ LED1 (D1) Onboard ]───[ R 1kΩ ]─── PA6 (Pin 31)  │
│                                                │            │
│  3.3V ───[ LED2 (D3) Onboard ]───[ R 1kΩ ]─── PA7 (Pin 32)  │
│                                                             │
│  Đặc tính mạch LED Onboard (Kiểu Sink - Active-Low):        │
│  • PA6 = 0V  (Logic 0 / LOW)  ──► LED1 SÁNG                 │
│  • PA6 = 3.3V (Logic 1 / HIGH) ──► LED1 TẮT                 │
│                                                             │
│  💡 Tùy chọn cắm thêm LED rời ngoài header (ví dụ chân PD12):│
│     PD12 (Pin 59) ───[330Ω]───(+) Anode LED ─── GND Cathode │
│     (Mạch ngoài Active-HIGH: HIGH = Sáng, LOW = Tắt)        │
└─────────────────────────────────────────────────────────────┘
                         │
                         ├── Que đo CH1 (+) của Oscilloscope
                         └── Đầu kẹp cá sấu GND ──► Nối mass GND kit
```

---

## 2. CƠ SỞ LÝ THUYẾT TÓM TẮT

> [!NOTE] **Tham chiếu lý thuyết — Chương 4, mục 4.1 và 4.2**
> Trước khi thực hành, cần nắm vững các nguyên lý phần cứng cốt lõi:
> - **Cấu trúc 10 thanh ghi GPIO** theo chuẩn CMSIS [RM0090, Ch.8, Table 59].
> - **Cơ chế Clock Gating**: Mặc định xung nhịp đến tất cả các khối GPIO trên bus AHB1 đều bị khóa ngắt để tiết kiệm năng lượng. Phải kích hoạt bit tương ứng trong thanh ghi `RCC->AHB1ENR` trước khi ghi dữ liệu.
> - **Thanh ghi BSRR:** Cho phép đặt/xóa các chân GPIO bằng thao tác ghi đơn, **tránh kiểu đọc–sửa–ghi trên `ODR` đối với thao tác đặt/xóa bit** *(không khái quát rằng `BSRR` giải quyết mọi dạng Race Condition ở mức ứng dụng)*.

```text
                    QUY TRÌNH 5 BƯỚC KHỞI TẠO GPIOA (PA6)
  ┌────────────────────────────────────────────────────────────────────────┐
  │ Bước 1: RCC->AHB1ENR |= (1 << 0)    → Kích hoạt xung nhịp cho GPIOA   │
  │ Bước 2: GPIOA->MODER[13:12] = 01    → Cấu hình chân PA6 làm Output     │
  │ Bước 3: GPIOA->OTYPER[6]    = 0     → Kiểu lái dòng kéo - đẩy Push-Pull│
  │ Bước 4: GPIOA->OSPEEDR[13:12] = 00  → Tốc độ đáp ứng thấp Low Speed    │
  │ Bước 5: GPIOA->PUPDR[13:12]   = 00  → Không kích hoạt điện trở kéo nội │
  └────────────────────────────────────────────────────────────────────────┘
```

---

## 3. PHẦN 1: BARE-METAL (TỰ ÁNH XẠ THANH GHI) & ĐỐI CHIẾU CMSIS-DEVICE

> [!TIP] **Phân biệt rõ hai mức tiếp cận thanh ghi:**
> - **Bare-metal tự ánh xạ thanh ghi (Mục 3.1):** Tự định nghĩa địa chỉ nền và cấu trúc `MY_GPIO_TypeDef`, `MY_RCC_TypeDef` bằng C thuần (chạy trên **HSI 16 MHz** mặc định sau Reset).
> - **CMSIS-Device chuẩn (Mục 3.2):** Nạp `#include "stm32f4xx.h"` để dùng trực tiếp định nghĩa chuẩn `GPIOA->MODER`, `GPIOA->BSRR`, `RCC->AHB1ENR` có sẵn của hãng.

### 3.1 Mã nguồn Bare-metal — Tự ánh xạ thanh ghi (`HSI 16 MHz`)

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 04A – PHẦN 1: BARE-METAL CMSIS
 * Kit mục tiêu: STM32F407VET6 (F4VE - LQFP100) – Chân PA6 (LED1 D1 Onboard)
 * Biên soạn: GV Phan Ngọc Kỳ – Khoa Điện-Điện tử, ĐHSPKT Đà Nẵng
 * Tham chiếu: STM32F407 Reference Manual (RM0090, Ch.6 và Ch.8)
 * ============================================================================== */

#include <stdint.h>

/* Bước 1: Định nghĩa địa chỉ nền theo Memory Map [RM0090, Table 1] */
#define PERIPH_BASE         (0x40000000UL)
#define AHB1PERIPH_BASE     (PERIPH_BASE + 0x00020000UL) // 0x40020000 (Bus AHB1)
#define GPIOA_BASE          (AHB1PERIPH_BASE + 0x0000UL) // 0x40020000 (Port A)
#define RCC_BASE            (AHB1PERIPH_BASE + 0x3800UL) // 0x40023800 (Khối RCC)

/* Bước 2: Cấu trúc GPIO_TypeDef — ánh xạ 10 thanh ghi [RM0090, Table 59] */
typedef struct {
    volatile uint32_t MODER;    // 0x00 – Chế độ chân (2 bit/chân)
    volatile uint32_t OTYPER;   // 0x04 – Kiểu ngõ ra (Push-Pull / Open-Drain)
    volatile uint32_t OSPEEDR;  // 0x08 – Tốc độ đáp ứng (2 bit/chân)
    volatile uint32_t PUPDR;    // 0x0C – Trở kéo nội bộ (2 bit/chân)
    volatile uint32_t IDR;      // 0x10 – Dữ liệu ngõ vào (Read Only)
    volatile uint32_t ODR;      // 0x14 – Dữ liệu ngõ ra (Read/Write)
    volatile uint32_t BSRR;     // 0x18 – Đặt/xóa bit nguyên tử (Write Only)
    volatile uint32_t LCKR;     // 0x1C – Khóa cấu hình chân
    volatile uint32_t AFR[2];   // 0x20-0x24 – Chức năng thay thế (AFRL, AFRH)
} GPIO_TypeDef;

/* Cấu trúc RCC_TypeDef — trích thanh ghi kích hoạt xung nhịp AHB1ENR */
typedef struct {
    volatile uint32_t CR;           // 0x00 – Điều khiển dao động Clock
    volatile uint32_t PLLCFGR;      // 0x04 – Cấu hình bộ nhân tần PLL
    volatile uint32_t CFGR;         // 0x08 – Phân chia xung nhịp Bus
    volatile uint32_t CIR;          // 0x0C – Ngắt khối Clock
    volatile uint32_t AHB1RSTR;     // 0x10 – Reset ngoại vi AHB1
    volatile uint32_t AHB2RSTR;     // 0x14
    volatile uint32_t AHB3RSTR;     // 0x18
    uint32_t RESERVED0;             // 0x1C
    volatile uint32_t APB1RSTR;     // 0x20
    volatile uint32_t APB2RSTR;     // 0x24
    uint32_t RESERVED1[2];          // 0x28-0x2C
    volatile uint32_t AHB1ENR;      // 0x30 – Kích hoạt Clock AHB1 (GPIOAEN = Bit 0)
} RCC_TypeDef;

/* Bước 3: Ánh xạ con trỏ cấu trúc vào không gian địa chỉ vật lý */
#define GPIOA   ((GPIO_TypeDef *) GPIOA_BASE)
#define MY_RCC  ((RCC_TypeDef *)  RCC_BASE)

/* Hàm trễ phần mềm ước lượng (KHÔNG phải định thời chính xác;
 * phụ thuộc clock HSI 16 MHz, trình biên dịch và mức tối ưu hóa -O0/-O2) */
static void delay_ms_approx(volatile uint32_t ms) {
    while (ms--) {
        for (volatile uint32_t i = 0; i < 3000U; i++) {
            __asm("NOP");
        }
    }
}

int main(void) {
    /* BƯỚC 1: Cấp xung nhịp cho GPIOA trên bus AHB1 (Bit 0 của RCC->AHB1ENR) */
    MY_RCC->AHB1ENR |= (1UL << 0);

    /* BƯỚC 2: Cấu hình PA6 làm General Purpose Output (Mã 01 vào bit [13:12]) */
    GPIOA->MODER &= ~(0x3UL << (6 * 2)); // Xóa về 00
    GPIOA->MODER |=  (0x1UL << (6 * 2)); // Ghi mã 01

    /* BƯỚC 3: Cấu hình kiểu lái ngõ ra Push-Pull (Ghi 0 vào bit 6) */
    GPIOA->OTYPER &= ~(1UL << 6);

    /* BƯỚC 4: Cấu hình tốc độ đáp ứng thấp Low Speed (Ghi 00 vào bit [13:12]) */
    GPIOA->OSPEEDR &= ~(0x3UL << (6 * 2));

    /* BƯỚC 5: Không kích hoạt trở kéo nội bộ (Ghi 00 vào bit [13:12]) */
    GPIOA->PUPDR &= ~(0x3UL << (6 * 2));

    /* BƯỚC 6: Vòng lặp điều khiển nhấp nháy bằng thanh ghi nguyên tử BSRR
     * Đặc tính mạch LED1 PA6 trên kit F4VE là Sink (Active-LOW):
     * - Bit 22 (BR6 = 6 + 16): Ghi 1 kéo chân xuống 0V  ──► LED1 SÁNG
     * - Bit 6  (BS6):          Ghi 1 đưa chân lên 3.3V ──► LED1 TẮT */
    while (1) {
        GPIOA->BSRR = (1UL << (6 + 16));  // BR6 = 1 ──► PA6 = 0V   (LED1 SÁNG)
        delay_ms_approx(500);

        GPIOA->BSRR = (1UL << 6);         // BS6 = 1 ──► PA6 = 3.3V (LED1 TẮT)
        delay_ms_approx(500);
    }

    return 0;
}
```

### 3.2 Phiên bản CMSIS-Device chuẩn (`#include "stm32f4xx.h"`)

Khi dùng tệp tiêu đề chuẩn của **CMSIS-Device**, ta không phải tự khai báo lại địa chỉ nền hay `struct` thanh ghi:

```c
#include "stm32f4xx.h"

int main(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;

    GPIOA->BSRR   = GPIO_BSRR_BS6;                  /* Đặt sẵn PA6 = HIGH (tắt LED1) */
    GPIOA->MODER  = (GPIOA->MODER & ~GPIO_MODER_MODER6_Msk) | (1UL << GPIO_MODER_MODER6_Pos);
    GPIOA->OTYPER &= ~GPIO_OTYPER_OT6;

    while (1) {
        GPIOA->BSRR = GPIO_BSRR_BR6;                /* Bật LED1 */
        delay_ms_approx(500U);
        GPIOA->BSRR = GPIO_BSRR_BS6;                /* Tắt LED1 */
        delay_ms_approx(500U);
    }
}
```
*(Lưu ý: Phiên bản Bare-metal trên chạy ở **HSI 16 MHz** mặc định, còn dự án HAL ở Phần 2 chạy ở **168 MHz**; đây là hai dự án độc lập nên **không dùng kết quả độ trễ NOP ước lượng để so sánh trực tiếp với `HAL_Delay()`** — bài toán định thời chính xác sẽ chuyển sang **SysTick ở Lab 05A**.)*

### 3.3 Bảng phân tích vị trí bit thanh ghi cho chân PA6

| Thanh ghi | Ngoại vi / Chân | Vị trí bit | Giá trị ghi | Ý nghĩa kỹ thuật | Địa chỉ tuyệt đối |
|:----------|:---|:----------:|:------------|:---|:-----------------|
| **AHB1ENR** | GPIOA | Bit 0 | `1` | Kích hoạt xung nhịp ngoại vi GPIOA | `0x40023830` |
| **MODER** | PA6 | [13:12] | `01` | Cấu hình chế độ ngõ ra General Purpose Output | `0x40020000` |
| **OTYPER** | PA6 | Bit 6 | `0` | Chế độ ngõ ra kéo - đẩy Push-Pull | `0x40020004` |
| **OSPEEDR** | PA6 | [13:12] | `00` | Tốc độ đáp ứng thấp Low Speed (chống nhiễu EMI) | `0x40020008` |
| **PUPDR** | PA6 | [13:12] | `00` | Không dùng điện trở kéo nội (No Pull-up/down) | `0x4002000C` |
| **BSRR (Reset)** | PA6 | Bit 22 ($6+16$) | `1` | Kéo chân PA6 về 0V: **LED1 SÁNG** (Active-Low) | `0x40020018` |
| **BSRR (Set)** | PA6 | Bit 6 | `1` | Đưa chân PA6 lên 3.3V: **LED1 TẮT** (Active-Low) | `0x40020018` |

> [!NOTE] **Công thức tổng quát tính bitmask cho chân GPIO số n:**
> - **MODER:** Cặp bit vị trí $[2n+1 : 2n]$; Mặt nạ bit: `(0x3UL << (n * 2))`
> - **OTYPER:** Bit vị trí $n$; Mặt nạ bit: `(1UL << n)`
> - **BSRR Đặt mức cao (Set - BS):** Bit vị trí $n$; Lệnh: `GPIOx->BSRR = (1UL << n)`
> - **BSRR Xóa mức thấp (Reset - BR):** Bit vị trí $n + 16$; Lệnh: `GPIOx->BSRR = (1UL << (n + 16))`

---

## 4. PHẦN 2: STM32CUBE HAL — LẬP TRÌNH ỨNG DỤNG THỰC TẾ

### 4.1 Cấu hình dự án trên STM32CubeMX

| Nhóm chức năng | Tham số cấu hình | Giá trị thiết lập | Mục đích kỹ thuật |
|:---|:---|:---|:---|
| **Pinout & Configuration** | Chân **PA6** (Pin 31 LQFP100) | `GPIO_Output` | Gán chức năng ngõ ra cho LED1 Onboard |
| **System Core → SYS** | Debug | `Serial Wire` | Giữ nguyên chức năng chân nạp PA13/PA14 (SWD) |
| **System Core → RCC** | High Speed Clock (HSE) | `Crystal/Ceramic Resonator` | Sử dụng thạch anh ngoài 8 MHz trên kit |
| **GPIO Settings** | GPIO Mode | `Output Push Pull` | Kiểu lái dòng hai chiều kéo - đẩy |
| | GPIO Pull-up/Pull-down | `No pull-up and no pull-down` | Không kích hoạt trở kéo nội |
| | Maximum output speed | `Low` | Giảm nhiễu bức xạ sóng cao tần |
| **Clock Configuration** | System Clock Mux (SYSCLK) | `PLLCLK` $\rightarrow$ $168\text{ MHz}$ | Chạy tối đa hiệu năng lõi Cortex-M4 |
| **Project Manager** | Toolchain / IDE | `MDK-ARM` (Keil C) hoặc `STM32CubeIDE` | Xuất mã nguồn chuẩn tự động |

### 4.2 Mã nguồn hoàn chỉnh với STM32Cube HAL

Trong file `Core/Src/main.c`, mã nguồn được triển khai trong khối người dùng như sau:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
/* USER CODE END Includes */

/* Khai báo nguyên mẫu hàm */
void SystemClock_Config(void);
static void MX_GPIO_Init(void);

int main(void) {
    /* 1. Khởi tạo cấu trúc phần cứng HAL và cấu hình ngắt SysTick 1 ms */
    HAL_Init();

    /* 2. Cấu hình cây xung nhịp hệ thống chạy ở 168 MHz qua bộ nhân tần PLL */
    SystemClock_Config();

    /* 3. Khởi tạo các ngoại vi GPIO đã thiết lập từ CubeMX */
    MX_GPIO_Init();

    /* Vòng lặp điều khiển chính */
    while (1) {
        /* ----------------------------------------------------------------------
         * Phương pháp 1: Dùng HAL_GPIO_TogglePin (Đảo trạng thái chân)
         * Bản chất vi mạch: Đảo bit tương ứng trong thanh ghi ODR (GPIOA->ODR ^= Pin)
         * ---------------------------------------------------------------------- */
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
        HAL_Delay(500); // Tạo trễ chuẩn xác 500 ms dựa trên bộ định thời SysTick

        /* ----------------------------------------------------------------------
         * Phương pháp 2: Dùng HAL_GPIO_WritePin (Ghi mức logic tường minh)
         * Bản chất vi mạch: Ghi trực tiếp vào thanh ghi nguyên tử BSRR
         * ---------------------------------------------------------------------- */
        /*
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET); // Kéo 0V -> LED1 SÁNG
        HAL_Delay(500);
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);   // Đưa 3.3V -> LED1 TẮT
        HAL_Delay(500);
        */
    }
}

/* Hàm khởi tạo cấu hình phần cứng chân GPIOA (CubeMX tự động sinh mã) */
static void MX_GPIO_Init(void) {
    GPIO_InitTypeDef GPIO_InitStruct = {0};

    /* Bước 1: Kích hoạt xung nhịp cho cổng GPIOA (tương đương RCC->AHB1ENR |= (1 << 0)) */
    __HAL_RCC_GPIOA_CLK_ENABLE();

    /* Đặt trạng thái ngõ ra mặc định trước khi bật chân: HIGH (LED1 TẮT) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);

    /* Bước 2-5: Điền các tham số cấu hình vào cấu trúc GPIO_InitStruct */
    GPIO_InitStruct.Pin   = GPIO_PIN_6;
    GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;
    GPIO_InitStruct.Pull  = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;

    /* Nạp tham số vào các thanh ghi MODER, OTYPER, OSPEEDR, PUPDR */
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
}
```

### 4.3 Bảng đối chiếu bản chất kỹ thuật: Thư viện HAL ↔ Thanh ghi Bare-metal

| Hàm API thư viện HAL | Bản chất thao tác Bare-metal tương đương | Không gian thanh ghi vật lý |
|:---|:---|:---:|
| `__HAL_RCC_GPIOA_CLK_ENABLE()` | `MY_RCC->AHB1ENR \|= (1UL << 0)` | `0x40023830` |
| `HAL_GPIO_Init(GPIOA, &init)` | Ghi đồng thời vào `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR` | `0x40020000 – 0x4002000C` |
| `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET)` | `GPIOA->BSRR = (1UL << (6 + 16))` *(LED1 SÁNG)* | `0x40020018` |
| `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET)` | `GPIOA->BSRR = (1UL << 6)` *(LED1 TẮT)* | `0x40020018` |
| `HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6)` | `GPIOA->ODR ^= (1UL << 6)` | `0x40020014` |
| `HAL_Delay(500)` | Đếm đủ 500 chu kỳ ngắt SysTick Timer ($1\text{ ms}$/lần) | `0xE000E010` (SysTick) |

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Giám sát giá trị thanh ghi bằng Keil C Watch Window

> [!IMPORTANT] **Dự đoán trước khi chạy Debugger:**
> Trước khi nhấn *Run*, sinh viên phải tự ghi ra giấy giá trị nhị phân/Hex dự đoán của `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->OTYPER`, `GPIOA->BSRR` và `GPIOA->ODR` ở trạng thái TẮT và SÁNG của LED1, sau đó đối chiếu trên cửa sổ *Watch / SFRs*.

| Biểu thức kiểm tra (Expression) | Giá trị ghi nhận | Phân tích trạng thái phần cứng |
|:---|:---:|:---|
| `*(unsigned int*)0x40023830` *(RCC->AHB1ENR)* | `0x00000001` | Bit 0 (`GPIOAEN`) = 1: Cổng GPIOA đã được cấp xung nhịp |
| `*(unsigned int*)0x40020000` *(GPIOA->MODER)* | `...00001000...` | Cặp bit [13:12] = `01`: Chân PA6 hoạt động ở chế độ Output |
| `*(unsigned int*)0x40020004` *(GPIOA->OTYPER)* | `0x00000000` | Bit 6 = `0`: Ngõ ra kéo - đẩy Push-Pull |
| `*(unsigned int*)0x40020014` *(GPIOA->ODR)* | Nhấp nháy `0` và `1` tại Bit 6 | Giá trị điện thế ngõ ra đảo luân phiên giữa mức 0V và 3.3V |

### 5.2 Đo kiểm dạng sóng thực tế trên Oscilloscope

Kẹp que đo CH1 vào chân **PA6 (Pin 31)** và đầu kẹp mass vào chân **GND** của bo mạch. Thiết lập máy hiện sóng:
- **Timebase:** $200\text{ ms/div}$ (quan sát 1 đến 2 chu kỳ hoàn chỉnh của tín hiệu $1\text{ Hz}$).
- **Volt/div:** $1.0\text{ V/div}$ (đo mức điện thế logic $3.3\text{ V}$).
- **Trigger:** Sườn lên (Rising Edge), chế độ Auto/Normal.

```text
               DẠNG SÓNG THỰC TẾ ĐO TRÊN CHÂN PA6 (OSCILLOSCOPE)
     3.3V ───┐               ┌───────────────┐               ┌─── (Mức HIGH - LED TẮT)
             │               │               │               │
      0V  ───┴───────────────┘               └───────────────┴─── (Mức LOW  - LED SÁNG)
             ◄── T_sáng: 500ms ──►◄── T_tắt: 500ms ──►
             ◄────────────── Chu kỳ T = 1000 ms ──────────────►
                                (Tần số f = 1.0 Hz)
```

**Bảng so sánh kết quả lý thuyết và thực nghiệm:**

| Đại lượng đo kiểm | Biểu thức tính toán | Giá trị lý thuyết | Kết quả đo thực tế | Độ lệch sai số |
|:---|:---|:---:|:---:|:---:|
| **Chu kỳ xung ($T$)** | $T = T_ {\text{sáng}} + T_ {\text{tắt}}$ | $1000\text{ ms}$ | `.............. ms` | `..... %` |
| **Tần số xung ($f$)** | $f = 1 / T$ | $1.0\text{ Hz}$ | `.............. Hz` | `..... %` |
| **Mức điện áp cao ($V_ {OH}$)** | Điện thế nguồn logic | $3.3\text{ V}$ | `.............. V` | `..... %` |
| **Mức điện áp thấp ($V_ {OL}$)** | Điện thế nối đất GND | $0.0\text{ V}$ | `.............. V` | `—` |
| **Hệ số lấp đầy (Duty Cycle)** | $D = (T_ {\text{LOW}} / T) \times 100\%$ | $50.0\%$ | `.............. %` | `..... %` |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và khắc phục |
|:---|:---|:---|
| **1. LED1 không sáng sau khi nạp code** | • Chưa kích hoạt xung clock `GPIOAEN`.<br>• Cấu hình nhầm chân hoặc nhầm logic Active-Low.<br>• Mạch nạp ST-Link chưa nạp thành công mã mới. | • Kiểm tra lại thanh ghi `RCC->AHB1ENR` bit 0 phải bằng 1.<br>• Xác nhận chân vật lý LQFP100: PA6 là Pin 31 (LED1 D1 Onboard).<br>• Đo kiểm tra bằng đồng hồ VOM: Chân PA6 phải về 0V LED mới sáng. |
| **2. Chu kỳ đo trên máy hiện sóng bị sai lệch lớn** | • Vòng lặp trễ NOP bị compiler tối ưu hóa (`-O2`).<br>• Chạy Bare-metal trên xung HSI 16 MHz nhưng tính toán nhầm tần số 168 MHz. | • Với Bare-metal: Khai báo biến trễ kèm từ khóa `volatile`.<br>• Với HAL: Đảm bảo hàm `HAL_Init()` đã chạy để kích hoạt đúng ngắt SysTick 1 ms. |
| **3. ST-Link báo lỗi "No Target Connected"** | • Dây SWD tiếp xúc kém hoặc cắm sai thứ tự Header P1.<br>• Chân nạp PA13/PA14 bị code cũ ghi đè sang GPIO thường. | • Kiểm tra lại 4 dây nạp P1: 3V3, SWDIO (PA13), SWCLK (PA14), GND.<br>• Nhấn giữ nút Reset (NRST), bấm Download rồi nhả nút Reset (*Connect Under Reset*). |
| **4. Chương trình bị treo trong hàm khởi tạo** | • Cấu hình CubeMX chọn sai nguồn thạch anh HSE.<br>• Lỗi phần cứng mạch dao động ngoài thạch anh 8 MHz. | • Kiểm tra mục RCC trong CubeMX đã chọn đúng *Crystal/Ceramic Resonator* chưa.<br>• Thử chuyển sang nguồn dao động nội HSI để kiểm tra phần cứng kit. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Trong mã nguồn Bare-metal, để cấu hình thêm chân **PA7** làm ngõ ra Push-Pull điều khiển LED2 (D3), cần thực hiện các thao tác trên thanh ghi nào của GPIOA?
   - *Gợi ý trả lời:* Cần ghi giá trị `01` vào cặp bit $[15:14]$ của thanh ghi `GPIOA->MODER`, ghi `0` vào bit 7 của `GPIOA->OTYPER`, ghi `00` vào bit $[15:14]$ của `GPIOA->OSPEEDR` và `GPIOA->PUPDR`.
2. **Câu 2:** Tại sao hàm `HAL_GPIO_WritePin` sử dụng thanh ghi `BSRR` thay vì `ODR` để điều khiển xuất tín hiệu ra chân vi điều khiển?
   - *Gợi ý trả lời:* Thanh ghi `BSRR` cho phép đặt hoặc xóa mức logic của một hoặc nhiều chân chỉ bằng duy nhất một chu kỳ ghi phần cứng (Atomic Write). Nếu dùng `ODR`, CPU phải thực hiện 3 bước Read-Modify-Write, dễ xảy ra hiện tượng xung đột tài nguyên (Race Condition) khi có ngắt bất ngờ xảy ra.
3. **Câu 3:** Dạng sóng đo được trên máy hiện sóng khi chạy hàm `HAL_Delay(500)` có độ ổn định và chính xác vượt trội hơn hẳn so với hàm vòng lặp trễ `delay_ms()` Bare-metal. Hãy giải thích nguyên nhân cốt lõi.
   - *Gợi ý trả lời:* Hàm `HAL_Delay` đếm xung ngắt chuẩn xác của bộ định thời phần cứng SysTick (được nuôi bằng xung nhịp hệ thống đã qua mạch PLL ổn định). Trong khi đó, vòng lặp trễ Bare-metal phụ thuộc vào số chu kỳ CPU của từng lệnh hợp thức máy và dễ bị biến động bởi mức độ tối ưu hóa của trình biên dịch (`-O0`, `-O2`).

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Nhấp nháy xen kẽ 2 LED Onboard):**
   - Viết chương trình điều khiển **LED1 (PA6)** và **LED2 (D3) (PA7)** nhấp nháy luân phiên ngược pha nhau: Khi LED1 SÁNG thì LED2 TẮT và ngược lại, chu kỳ $1.0\text{ s}$ ($500\text{ ms}$ mỗi trạng thái).
   - Yêu cầu thực hiện bằng cả 2 cách: Dùng 1 lệnh ghi duy nhất vào `GPIOA->BSRR` (Bare-metal) và dùng hàm `HAL_GPIO_WritePin` (HAL).
2. **Thử thách 2 (Điều chế tần số nhấp nháy):**
   - Thay đổi tham số hàm trễ để tạo tín hiệu xung vuông tần số $5\text{ Hz}$ và $10\text{ Hz}$ trên chân PA6. Kết nối máy hiện sóng để quan sát độ dốc sườn xung ($t_r$, $t_f$) và ghi nhận kết quả.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 03: GPIO](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2003%20(Mới)%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | [[Lab 00 - Cai dat moi truong va Lam quen Kit F4VE|← Lab 00 (Cài đặt môi trường)]] | [[Lab 04B - Doc nut nhan PA0 va dieu khien LED PA6|Lab 04B (GPIO Input) →]]

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #bare_metal #hal #gpio #led #stm32f407vet6 #f4ve #oscilloscope #keil_c

