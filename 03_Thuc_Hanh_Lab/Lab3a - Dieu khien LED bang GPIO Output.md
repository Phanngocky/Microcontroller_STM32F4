> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 3)**
> [← Lab2](Lab2%20-%20Co%20so%20lap%20trinh%20C%20nhung%20va%20CMSIS-Device.md) | [📖 Lý thuyết Chương 03](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2003%20%28Mới%29%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | [Bài tiếp: Lab3b – Đọc nút nhấn PA0 và điều khiển LED PA6 →](Lab3b%20-%20Doc%20nut%20nhan%20va%20dieu%20khien%20LED%20bang%20GPIO%20Input.md)

---

# Bài Thực hành Lab3a: Điều khiển LED PA6 bằng Bare-metal, CMSIS-Device và STM32Cube HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 3** (`Chương 03` – GPIO Output).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 02 (Mới)** (C Bare-metal & CMSIS), **Chương 03 (Mới)** (GPIO) và hoàn thành **Lab00**, **Lab2**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Xây dựng chương trình điều khiển nhấp nháy **LED1 (D1) Onboard tại chân `PA6`** (Active-Low) theo ba cách tiếp cận rõ ràng: **(1) Bare-metal – Tự ánh xạ thanh ghi** (để hiểu địa chỉ nền và cấu trúc thanh ghi), **(2) CMSIS-Device chuẩn (`stm32f4xx.h`)** và **(3) STM32CubeMX / HAL**. Sinh viên dự đoán trước giá trị thanh ghi `MODER`, `OTYPER`, `ODR`, kiểm chứng trên **Keil Debugger** và đo chu kỳ/tần số trên **Oscilloscope**.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. Trình bày được quy trình khởi tạo ngoại vi GPIO từ cấp xung nhịp bus AHB1, thiết lập mức logic đầu ra ban đầu (`BSRR`) đến cấu hình các thanh ghi chức năng (`MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`).
> 2. Phân biệt được ba phương pháp lập trình điều khiển GPIO: **tự ánh xạ thanh ghi bằng C**, **sử dụng CMSIS-Device** và **sử dụng thư viện STM32Cube HAL**; giải thích được mối liên hệ giữa các thao tác thanh ghi và các hàm API tương ứng.
> 3. Cấu hình chân GPIO ngõ ra bằng phần mềm đồ họa STM32CubeMX và vận dụng thành thạo các hàm `HAL_GPIO_WritePin`, `HAL_GPIO_TogglePin`, `HAL_Delay`.
> 4. Sử dụng công cụ Keil C Watch Window để giám sát trạng thái từng bit của thanh ghi `GPIOA` và `RCC` theo thời gian thực.
> 5. Sử dụng máy hiện sóng Oscilloscope để đo đạc và đối chiếu các thông số cơ bản trên chân `PA6`: chu kỳ $T$, tần số $f$, mức điện áp $V_{OH}/V_{OL}$ và hiểu rõ đặc tính Active-Low *(quan sát sườn lên $t_r$ là nội dung tham khảo thêm)*.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn LED1 (D1 - PA6) và LED2 (D3 - PA7) |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (giao tiếp USB) | 01 | Cáp bus cái - cái nối qua Header P1 (SWD) |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số 1 hoặc 2 kênh (băng thông $\ge 20\text{ MHz}$) | 01 | Kèm que đo $1\times/10\times$ kẹp mass |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp cấp nguồn 5V DC | 01 | Cấp nguồn nuôi bo mạch |
| 5 | Máy tính thực hành | **Keil MDK-ARM v5.x** (môi trường biên dịch và Debugger chính) + **STM32CubeMX** (cấu hình ngoại vi và sinh mã) | 01 | Đã cài đặt ST-Link USB Driver *(STM32CubeIDE là lựa chọn thay thế nếu dùng trong buổi học)* |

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
*(Lưu ý: Sơ đồ `3.3V → LED → R 1kΩ → PA6` là sơ đồ nguyên lý minh họa dòng điện kiểu Sink, không phải sơ đồ bố trí linh kiện thực tế trên PCB.)*

> [!WARNING] **Cảnh báo an toàn khi đo bằng Oscilloscope:**
> - Đầu đo **CH1** nối vào chân **`PA6`**.
> - Kẹp **mass (GND)** của Oscilloscope nối vào chân **GND** của Kit.
> - **Tuyệt đối không** nối kẹp mass của máy hiện sóng vào chân tín hiệu `PA6` để tránh gây chập mạch đầu ra GPIO xuống đất.

---

## 2. CƠ SỞ LÝ THUYẾT TÓM TẮT

> [!NOTE] **Tham chiếu lý thuyết — Chương 03 (Mới)**
> Trước khi thực hành, cần nắm vững các nguyên lý phần cứng cốt lõi:
> - **Cấu trúc 10 thanh ghi GPIO** theo chuẩn CMSIS [RM0090, Ch.8, Table 59].
> - **Cơ chế Clock Gating**: Mặc định xung nhịp đến tất cả các khối GPIO trên bus AHB1 đều bị khóa ngắt để tiết kiệm năng lượng. Phải kích hoạt bit tương ứng trong thanh ghi `RCC->AHB1ENR` trước khi ghi dữ liệu.
> - **Thanh ghi `BSRR` (32-bit):**
>   - **Bit `[15:0]` (`BS0..BS15`):** Đặt các chân tương ứng lên mức `HIGH`.
>   - **Bit `[31:16]` (`BR0..BR15`):** Đặt các chân tương ứng xuống mức `LOW`.
>   - **Ghi `1`** vào bit tương ứng mới có tác dụng; **ghi `0`** không làm thay đổi trạng thái chân. Nhờ đó, CPU có thể ghi trực tiếp một giá trị vào `BSRR` mà không cần đọc thanh ghi trước, tránh thao tác đọc–sửa–ghi trên `ODR` đối với thao tác đặt/xóa bit *(không khái quát rằng `BSRR` giải quyết mọi dạng Race Condition ở mức ứng dụng)*.

```text
                    QUY TRÌNH 5 BƯỚC KHỞI TẠO GPIOA (PA6)
  ┌────────────────────────────────────────────────────────────────────────┐
  │ Bước 1: RCC->AHB1ENR |= (1 << 0)    → Kích hoạt xung nhịp cho GPIOA   │
  │ (Khuyến nghị): Ghi BSRR đặt mức HIGH trước khi chuyển sang Output      │
  │ Bước 2: GPIOA->MODER[13:12] = 01    → Cấu hình chân PA6 làm Output     │
  │ Bước 3: GPIOA->OTYPER[6]    = 0     → Kiểu lái dòng kéo - đẩy Push-Pull│
  │ Bước 4: GPIOA->OSPEEDR[13:12] = 00  → Tốc độ đáp ứng thấp Low Speed    │
  │ Bước 5: GPIOA->PUPDR[13:12]   = 00  → Không kích hoạt điện trở kéo nội │
  └────────────────────────────────────────────────────────────────────────┘
```
*(Lưu ý quan trọng: Trước khi chuyển chân sang chế độ Output ở `MODER`, cần thiết lập trước mức logic đầu ra mong muốn — ví dụ đặt `PA6 = HIGH` qua `BSRR` — để tránh LED nháy ngoài ý muốn ngay thời điểm chân được kích hoạt Output.)*

---

## 3. PHẦN 1: BARE-METAL (TỰ ÁNH XẠ THANH GHI) & ĐỐI CHIẾU CMSIS-DEVICE

> [!TIP] **Phân biệt rõ hai mức tiếp cận thanh ghi:**
> - **Bare-metal tự ánh xạ thanh ghi (Mục 3.1):** Tự định nghĩa địa chỉ nền và cấu trúc `MY_GPIO_TypeDef`, `MY_RCC_TypeDef` bằng C thuần (chạy trên **HSI 16 MHz** mặc định sau Reset).
> - **CMSIS-Device chuẩn (Mục 3.2):** Nạp `#include "stm32f4xx.h"` để dùng trực tiếp định nghĩa chuẩn `GPIOA->MODER`, `GPIOA->BSRR`, `RCC->AHB1ENR` có sẵn của hãng.

### 3.1 Mã nguồn Bare-metal — Tự ánh xạ thanh ghi (`HSI 16 MHz`)

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB3a – PHẦN 1: BARE-METAL – TỰ ÁNH XẠ THANH GHI BẰNG C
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

    /* Thiết lập sẵn PA6 = HIGH (LED1 TẮT) trước khi chuyển sang chế độ Output */
    GPIOA->BSRR = (1UL << 6);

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

Khi dùng tệp tiêu đề chuẩn của **CMSIS-Device**, ta không phải tự khai báo lại địa chỉ nền hay `struct` thanh ghi. Mã nguồn dưới đây kèm sẵn hàm `delay_ms_approx()` để có thể biên dịch và chạy **độc lập** trong một dự án Keil mới:

```c
#include "stm32f4xx.h"

/* Định nghĩa hàm trễ ước lượng để dự án CMSIS-Device biên dịch độc lập */
static void delay_ms_approx(volatile uint32_t ms) {
    while (ms--) {
        for (volatile uint32_t i = 0; i < 3000U; i++) {
            __asm("NOP");
        }
    }
}

int main(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;

    GPIOA->BSRR    = GPIO_BSRR_BS6;                  /* Đặt sẵn PA6 = HIGH (tắt LED1) */
    GPIOA->MODER   = (GPIOA->MODER & ~GPIO_MODER_MODER6_Msk) | (1UL << GPIO_MODER_MODER6_Pos);
    GPIOA->OTYPER  &= ~GPIO_OTYPER_OT6;
    GPIOA->OSPEEDR &= ~GPIO_OSPEEDR_OSPEED6_Msk;     /* Low Speed (tường minh) */
    GPIOA->PUPDR   &= ~GPIO_PUPDR_PUPD6_Msk;         /* No Pull-up/Pull-down (tường minh) */

    while (1) {
        GPIOA->BSRR = GPIO_BSRR_BR6;                /* Bật LED1 */
        delay_ms_approx(500U);
        GPIOA->BSRR = GPIO_BSRR_BS6;                /* Tắt LED1 */
        delay_ms_approx(500U);
    }
}
```
*(Lưu ý: Phiên bản Bare-metal/CMSIS trên chạy ở **HSI 16 MHz** mặc định, còn dự án HAL ở Phần 2 chạy ở **168 MHz**; không dùng kết quả của hàm `delay_ms_approx()` để đánh giá độ chính xác định thời — bài toán định thời chính xác sẽ chuyển sang **SysTick ở Lab4a**.)*

**Đối chiếu hai phương pháp tiếp cận thanh ghi:**

| Nội dung | Tự ánh xạ thanh ghi (Mục 3.1) | CMSIS-Device (Mục 3.2) |
|---|---|---|
| **Địa chỉ nền** | Tự khai báo | Có sẵn trong `stm32f4xx.h` |
| **Cấu trúc thanh ghi** | Tự định nghĩa `struct` | Có sẵn (`GPIO_TypeDef`, `RCC_TypeDef`) |
| **Tên thanh ghi** | Do người lập trình đặt | Theo chuẩn ST |
| **Bitmask** | Tự tính toán | Có thể dùng macro (`_Msk`, `_Pos`) |
| **Bản chất thao tác** | Ghi trực tiếp thanh ghi | Ghi trực tiếp thanh ghi |

> [!NOTE] **Lưu ý sư phạm:** `CMSIS-Device` **không phải là thư viện HAL**. `CMSIS-Device` cung cấp định nghĩa chuẩn về thiết bị, địa chỉ và thanh ghi; người lập trình vẫn thao tác trực tiếp với thanh ghi.

### 3.3 Bảng phân tích vị trí bit thanh ghi cho chân PA6

| Thanh ghi | Ngoại vi / Chân | Vị trí bit | Giá trị ghi | Ý nghĩa kỹ thuật | Địa chỉ tuyệt đối |
|:----------|:---|:----------:|:------------|:---|:-----------------|
| **AHB1ENR** | GPIOA | Bit 0 | `1` | Kích hoạt xung nhịp ngoại vi GPIOA | `0x40023830` |
| **MODER** | PA6 | [13:12] | `01` | Cấu hình chế độ ngõ ra General Purpose Output | `0x40020000` |
| **OTYPER** | PA6 | Bit 6 | `0` | Chế độ ngõ ra kéo - đẩy Push-Pull | `0x40020004` |
| **OSPEEDR** | PA6 | [13:12] | `00` | Cấu hình tốc độ đáp ứng thấp; phù hợp với tín hiệu điều khiển LED và giúp hạn chế tốc độ chuyển mức không cần thiết | `0x40020008` |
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
| **Clock Configuration** | System Clock Mux (SYSCLK) | `PLLCLK` $\rightarrow$ `SYSCLK = 168 MHz`, `AHB Prescaler = 1`, `APB1 Prescaler = 4`, `APB2 Prescaler = 2` | Chạy tối đa hiệu năng lõi Cortex-M4 *(kiểm tra lại HSE thực tế trên Kit)* |
| **Project Manager** | Toolchain / IDE | `MDK-ARM` (Keil C) hoặc `STM32CubeIDE` | Xuất mã nguồn chuẩn tự động |

### 4.2 Mã nguồn chính điều khiển LED bằng STM32Cube HAL

Trong file `Core/Src/main.c` do CubeMX sinh sẵn (đã có `#include "main.h"` và hàm `SystemClock_Config()` được sinh tự động — giữ nguyên phần mã khởi tạo hệ thống của CubeMX), triển khai đoạn mã điều khiển tại các khối `USER CODE`:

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
         * Bản chất vi mạch: Đọc ODR, xác định bit cần đảo rồi ghi Set/Reset vào BSRR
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

| Hàm API thư viện HAL | Bản chất thao tác tương ứng | Không gian thanh ghi vật lý |
|:---|:---|:---:|
| `__HAL_RCC_GPIOA_CLK_ENABLE()` | Kích hoạt bit `GPIOAEN` trong `RCC->AHB1ENR` | `0x40023830` |
| `HAL_GPIO_Init(GPIOA, &init)` | Cấu hình các thanh ghi `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR` | `0x40020000 – 0x4002000C` |
| `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET)` | Ghi bit Reset (`BR6`) tương ứng vào `BSRR` *(LED1 SÁNG)* | `0x40020018` |
| `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET)` | Ghi bit Set (`BS6`) tương ứng vào `BSRR` *(LED1 TẮT)* | `0x40020018` |
| `HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6)` | Đọc trạng thái `ODR`, xác định bit cần đảo, sau đó ghi Set/Reset vào `BSRR` | `0x40020014` + `0x40020018` |
| `HAL_Delay(500)` | Chờ dựa trên bộ đếm tick HAL, thông thường được cập nhật bởi SysTick ($1\text{ ms}$/lần) | `0xE000E010` (SysTick) |

> [!NOTE] **Phân biệt tính nguyên tử giữa `WritePin` và `TogglePin`:**
> - `HAL_GPIO_WritePin()` ghi trực tiếp vào **`BSRR`** để đặt hoặc xóa chân mà không cần đọc–sửa–ghi trên `ODR`.
> - `HAL_GPIO_TogglePin()` có bước **đọc trạng thái `ODR`** trước khi ghi `BSRR`, vì vậy không được khẳng định toàn bộ thao tác Toggle là nguyên tử trong mọi tình huống có truy cập đồng thời.

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Giám sát giá trị thanh ghi bằng Keil C Watch Window

> [!IMPORTANT] **Dự đoán trước khi chạy Debugger:**
> Trước khi nhấn *Run*, sinh viên phải tự ghi ra giấy giá trị nhị phân/Hex dự đoán của `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->OTYPER` và `GPIOA->ODR` ở trạng thái TẮT và SÁNG của LED1, sau đó đối chiếu trên cửa sổ *Watch / SFRs*. *(Lưu ý: `BSRR` là thanh ghi **ghi điều khiển**, không dùng để đọc giám sát trạng thái hiện tại của LED — trạng thái cần quan sát là `GPIOA->ODR`, `GPIOA->IDR` và điện áp thực tế trên chân `PA6`.)*

| Biểu thức kiểm tra (Expression) | Giá trị ghi nhận | Phân tích trạng thái phần cứng |
|:---|:---:|:---|
| `RCC->AHB1ENR` (`0x40023830`) | Bit 0 = `1` | Bit 0 (`GPIOAEN`) = 1: Cổng GPIOA đã được cấp xung nhịp |
| `GPIOA->MODER` (`0x40020000`) | Bit `[13:12]` = `01` | Trường 2-bit của `PA6` bằng `01`: Chân `PA6` hoạt động ở chế độ Output |
| `GPIOA->OTYPER` (`0x40020004`) | Bit 6 = `0` | Ngõ ra kéo - đẩy Push-Pull |
| `GPIOA->ODR` (`0x40020014`) | Bit 6 đảo `0` ↔ `1` | Trạng thái đầu ra mong muốn đảo luân phiên giữa `0` (LOW) và `1` (HIGH) |
| `GPIOA->IDR` (`0x40020010`) | Bit 6 đảo `0` ↔ `1` | Phản ánh mức logic thực tế đang xuất hiện trên chân vật lý `PA6` |

### 5.2 Đo kiểm dạng sóng thực tế trên Oscilloscope

Kẹp que đo CH1 vào chân **PA6 (Pin 31)** và đầu kẹp mass vào chân **GND** của bo mạch. Thiết lập máy hiện sóng:
- **Timebase:** $200\text{ ms/div}$ (quan sát 1 đến 2 chu kỳ hoàn chỉnh của tín hiệu $1\text{ Hz}$).
- **Volt/div:** $1.0\text{ V/div}$ (đo mức điện thế logic $3.3\text{ V}$).
- **Trigger:** Sườn lên (Rising Edge), chế độ Auto/Normal.

```text
               DẠNG SÓNG THỰC TẾ ĐO TRÊN CHÂN PA6 (OSCILLOSCOPE)
     3.3V ───┐               ┌───────────────┐               ┌─── (Mức HIGH: T_HIGH = 500ms, LED TẮT)
             │               │               │               │
      0V  ───┴───────────────┘               └───────────────┴─── (Mức LOW:  T_LOW  = 500ms, LED SÁNG)
             ◄── T_LOW = 500ms ──►◄── T_HIGH = 500ms ──►
             ◄────────────── Chu kỳ T = 1000 ms ───────────────►
                      (f = 1 Hz, Duty Cycle mức LOW = 50%)
```

**Bảng so sánh kết quả lý thuyết và thực nghiệm:**

| Đại lượng đo kiểm | Biểu thức tính toán | Giá trị danh định | Kết quả đo thực tế | Ghi chú / Sai số |
|:---|:---|:---:|:---:|:---|
| **Chu kỳ xung ($T$)** | $T = T_{\text{LOW}} + T_{\text{HIGH}}$ | $1000\text{ ms}$ | `.............. ms` | `..... %` |
| **Tần số xung ($f$)** | $f = 1 / T$ | $1.0\text{ Hz}$ | `.............. Hz` | `..... %` |
| **Mức điện áp cao ($V_{OH}$)** | Điện áp mức HIGH đo thực tế | $\approx 3.3\text{ V}$ | `.............. V` | So với mức danh định $3.3\text{ V}$ |
| **Mức điện áp thấp ($V_{OL}$)** | Điện áp mức LOW đo thực tế | $\approx 0.0\text{ V}$ | `.............. V` | Phụ thuộc khả năng kéo dòng chân GPIO và dòng LED |
| **Duty Cycle mức LOW** *(thời gian LED sáng)* | $D_{\text{LOW}} = (T_{\text{LOW}} / T) \times 100\%$ | $50.0\%$ | `.............. %` | Tránh nhầm với Duty Cycle mức HIGH trong PWM |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và khắc phục |
|:---|:---|:---|
| **1. LED1 không sáng hoặc sáng ngược mong muốn sau khi nạp code** | • Chưa kích hoạt xung clock `GPIOAEN`.<br>• Cấu hình nhầm chân hoặc nhầm logic Active-Low (viết `SET` để bật nhưng thực tế LED tắt).<br>• Mạch nạp ST-Link chưa nạp thành công mã mới. | • Kiểm tra lại thanh ghi `RCC->AHB1ENR` bit 0 phải bằng 1.<br>• Xác nhận chân vật lý LQFP100: PA6 là Pin 31 (LED1 D1 Onboard), kéo về `0V` mới sáng.<br>• Đo kiểm tra bằng đồng hồ VOM: Chân PA6 phải về 0V LED mới sáng. |
| **2. Chu kỳ đo trên máy hiện sóng bị sai lệch lớn** | • Vòng lặp trễ NOP bị compiler tối ưu hóa (`-O2`).<br>• Chạy Bare-metal trên xung HSI 16 MHz nhưng tính toán nhầm tần số 168 MHz. | • Với Bare-metal: Khai báo biến trễ kèm từ khóa `volatile`.<br>• Với HAL: Đảm bảo hàm `HAL_Init()` đã chạy để kích hoạt đúng ngắt SysTick 1 ms. |
| **3. ST-Link báo lỗi "No Target Connected"** | • Thiếu nguồn cấp cho Kit, lỏng `GND`, `SWDIO`, `SWCLK`, hoặc thiếu `VTref` (nếu mạch nạp yêu cầu).<br>• Chân nạp PA13/PA14 bị code cũ ghi đè sang GPIO thường. | • Kiểm tra nguồn cấp cho Kit, `GND` chung, `SWDIO`, `SWCLK` và `VTref` nếu mạch nạp yêu cầu; kiểm tra đúng vị trí chân trên đầu nối SWD của Kit và ST-Link.<br>• Nhấn giữ nút Reset (NRST), bấm Download rồi nhả nút Reset (*Connect Under Reset*). |
| **4. Chương trình bị treo trong hàm khởi tạo** | • Cấu hình CubeMX chọn sai nguồn thạch anh HSE.<br>• Lỗi phần cứng mạch dao động ngoài thạch anh 8 MHz. | • Kiểm tra trên Debugger: trạng thái **HSE Ready**, **PLL Ready**, nguồn clock **SYSCLK** đang được chọn và giá trị **`SystemCoreClock`**.<br>• Thử chuyển sang nguồn dao động nội HSI để kiểm tra phần cứng kit. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Trong mã nguồn Bare-metal, để cấu hình thêm chân **PA7** làm ngõ ra Push-Pull điều khiển LED2 (D3), cần thực hiện các thao tác trên những thanh ghi nào của `GPIOA`? Vì sao cần thiết lập đầy đủ cả `MODER`, `OTYPER`, `OSPEEDR` và `PUPDR` thay vì chỉ ghi `MODER`?
   - *Gợi ý trả lời:* Cần ghi giá trị `01` vào cặp bit $[15:14]$ của `GPIOA->MODER`, ghi `0` vào bit 7 của `GPIOA->OTYPER`, ghi `00` vào bit $[15:14]$ của `GPIOA->OSPEEDR` và `GPIOA->PUPDR`. Cần cấu hình đủ 4 thanh ghi để bảo đảm kiểu lái dòng, tốc độ chuyển mức và trạng thái kéo nội đúng thiết kế, không phụ thuộc ngầm vào trạng thái cũ của thanh ghi.
2. **Câu 2:** Phân biệt thao tác đặt mức logic bằng `BSRR` (`HAL_GPIO_WritePin`) với thao tác đảo trạng thái bằng `HAL_GPIO_TogglePin()`. Vì sao không nên xem hai thao tác này có cùng cơ chế thực hiện?
   - *Gợi ý trả lời:* `HAL_GPIO_WritePin()` ghi trực tiếp bit Set hoặc Reset vào thanh ghi `BSRR` trong một thao tác ghi đơn mà không cần đọc `ODR`. Ngược lại, `HAL_GPIO_TogglePin()` phải **đọc trạng thái hiện tại của `ODR`**, xác định bit cần đảo rồi mới ghi Set/Reset vào `BSRR`, do đó vẫn có bước đọc trước khi ghi và không mang cùng cơ chế nguyên tử như ghi thẳng `BSRR`.
3. **Câu 3:** So sánh cơ chế tạo trễ của `HAL_Delay(500)` với vòng lặp trễ phần mềm `delay_ms_approx()` Bare-metal.
   - *Gợi ý trả lời:* `HAL_Delay()` sử dụng bộ đếm tick của HAL, thường được cập nhật bởi ngắt SysTick với chu kỳ $1\text{ ms}$. Vì vậy, thời gian chờ được xác định theo đơn vị mili giây, ít phụ thuộc vào số vòng lặp và mức tối ưu hóa của trình biên dịch hơn delay bằng NOP. Tuy nhiên, độ chính xác vẫn phụ thuộc vào nguồn clock, cấu hình SysTick và độ phân giải của bộ đếm tick; `HAL_Delay()` cũng là hàm chờ dạng blocking, không phải giải pháp định thời chính xác cao (một chương trình Bare-metal dùng Timer hoặc SysTick cấu hình đúng vẫn đạt độ chính xác tương đương hoặc tốt hơn).

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Nhấp nháy xen kẽ 2 LED Onboard bằng một lần ghi `BSRR`):**
   - Viết chương trình điều khiển **LED1 (`PA6`)** và **LED2 (`PA7`)** nhấp nháy luân phiên ngược pha nhau: Khi LED1 SÁNG thì LED2 TẮT và ngược lại, chu kỳ $1.0\text{ s}$ ($500\text{ ms}$ mỗi trạng thái).
   - Yêu cầu thực hiện bằng cả 2 cách: Dùng **1 lần ghi duy nhất vào `GPIOA->BSRR`** (ví dụ `GPIOA->BSRR = (1UL << (6 + 16)) | (1UL << 7);` cho pha 1 và ngược lại cho pha 2) ở phiên bản Bare-metal và dùng `HAL_GPIO_WritePin()` ở phiên bản HAL.
2. **Thử thách 2 (Tạo tín hiệu $5\text{ Hz}$ và $10\text{ Hz}$):**
   - Áp dụng công thức $T = \frac{1}{f}$ và $T_{\text{HIGH}} = T_{\text{LOW}} = \frac{T}{2}$ để tính thời gian chờ cho hai tần số mẫu:

| Tần số ($f$) | Chu kỳ ($T$) | Thời gian mỗi mức ($T_{\text{HIGH}} = T_{\text{LOW}}$) |
|:---:|:---:|:---:|
| $5\text{ Hz}$ | $200\text{ ms}$ | $100\text{ ms}$ |
| $10\text{ Hz}$ | $100\text{ ms}$ | $50\text{ ms}$ |

   - Thay đổi tham số hàm trễ để xuất tín hiệu trên `PA6` và đo kiểm lại bằng Oscilloscope *(lưu ý đây là kết quả dự kiến của chương trình; độ chính xác thực tế phụ thuộc hàm trễ sử dụng)*.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 3)**
> [← Lab2](Lab2%20-%20Co%20so%20lap%20trinh%20C%20nhung%20va%20CMSIS-Device.md) | [📖 Lý thuyết Chương 03](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2003%20%28Mới%29%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | [Bài tiếp: Lab3b – Đọc nút nhấn PA0 và điều khiển LED PA6 →](Lab3b%20-%20Doc%20nut%20nhan%20va%20dieu%20khien%20LED%20bang%20GPIO%20Input.md)

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #bare_metal #hal #gpio #led #stm32f407vet6 #f4ve #oscilloscope #keil_c

