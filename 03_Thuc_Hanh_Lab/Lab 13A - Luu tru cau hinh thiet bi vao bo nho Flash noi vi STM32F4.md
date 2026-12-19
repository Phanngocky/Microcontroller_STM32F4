> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 13 - Đọc Ghi bộ nhớ FLASH nội vi STM32F4|📖 Lý thuyết Chương 13]] | [[Lab 12A - Giao tiep UART truyen nhan du lieu va Bo dem Ring Buffer|← Lab 12A (UART & Ring Buffer)]] | [[Lab 14A - Giao tiep I2C doc RTC DS3231 va Khoi phuc Bus|Bài tiếp: Lab 14A (I2C & RTC DS3231) →]]

---

# Bài Thực hành Lab 13A: Lưu trữ Tham số Cấu hình Thiết bị và Mô phỏng EEPROM trên Bộ nhớ Flash Nội vi STM32F407 — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát và làm chủ ngoại vi điều khiển bộ nhớ bất biến **Embedded FLASH** trên vi điều khiển STM32F407VET6 (512 Kbytes Flash). Sinh viên sẽ trực tiếp xây dựng và làm chủ hệ thống lưu trữ tham số cấu hình thiết bị công nghiệp không mất dữ liệu khi mất nguồn điện:
> 1. **Quy hoạch phân vùng Flash an toàn:** Định vị và làm chủ không gian **Sector 7 (`0x0806 0000` - 128 Kbytes)** nằm ngoài phạm vi mã chương trình thực thi để mô phỏng bộ nhớ EEPROM (EEPROM Emulation).
> 2. **Bộ đếm số lần khởi động hệ thống (Boot Counter):** Tự động đọc số lần bật nguồn từ Flash, tăng giá trị lên 1 và ghi ngược lại vào ô nhớ bất biến mỗi khi chip được Reset hoặc cấp nguồn mới.
> 3. **Cấu trúc lưu trữ cấu hình có cơ chế phục hồi (Fault-Tolerant Config Struct):** Đóng gói tham số thiết bị (Magic Header `0xA5A55A5A`, phiên bản Version, ngưỡng nhiệt độ cảnh báo, tốc độ Baudrate, chế độ hoạt động) kèm mã kiểm tra toàn vẹn Checksum. Tự động phát hiện ô nhớ rác để khôi phục cấu hình mặc định nhà máy (Factory Reset).
> 4. **Giao tiếp tương tác qua nút nhấn và Serial Terminal:** Sử dụng nút nhấn trên kit để thay đổi tham số hoặc khôi phục cài đặt gốc, xuất log chi tiết qua cổng `USART1` ($115200\text{ bps}$, 8N1).
>
> Triển khai bài toán bằng hai phương pháp song song: **Bare-metal CMSIS** (thao tác trực tiếp thanh ghi bitmask `FLASH_KEYR`, `FLASH_CR`, `FLASH_SR`, `FLASH_ACR`) và **Thư viện chuẩn STM32Cube HAL** (`HAL_FLASH_Unlock`, `HAL_FLASHEx_Erase`, `HAL_FLASH_Program`).

**Liên kết lý thuyết:** Chương 13: Đọc Ghi bộ nhớ FLASH nội vi STM32F4

---

## 1. MỤC TIÊU BÀI LAB

Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
1. **Hiểu bản chất vật lý của bộ nhớ NOR Flash:** Nắm vững quy luật ô nhớ sau khi xóa mang giá trị `0xFF` (`0xFFFFFFFF` theo word), quá trình nạp dữ liệu chỉ cho phép chuyển bit từ $1 \rightarrow 0$, và bắt buộc phải xóa nguyên cả Sector nếu muốn chuyển bit từ $0 \rightarrow 1$.
2. **Quy hoạch bộ nhớ an toàn trên STM32F407VET6:** Giải thích lý do chọn **Sector 7** làm vùng lưu dữ liệu, tránh tuyệt đối việc ghi đè vào Sector 0 đến Sector 4 chứa bảng Vector ngắt và mã chương trình (gây lỗi sập hệ thống HardFault).
3. **Thành thạo cơ chế khóa 2 tầng (Unlock Sequence):** Giải thích vai trò của bit `LOCK` trong thanh ghi `FLASH_CR` và quy trình nạp cặp khóa bí mật `KEY1 = 0x45670123`, `KEY2 = 0xCDEF89AB` vào thanh ghi `FLASH_KEYR`.
4. **Làm chủ quy trình xóa Sector (Sector Erase):** Cấu hình đúng trường chọn Sector `SNB[3:0]`, độ rộng thao tác song song `PSIZE[1:0] = 10b` ($\times 32$ tại điện áp $3.3\text{V}$), phát xung kích hoạt `STRT` và giám sát cờ bận `BSY`.
5. **Thành thạo quy trình lập trình và đọc dữ liệu:** Lập trình ghi từng Word 32-bit (`PG = 1`), kiểm tra điều kiện căn lề địa chỉ 4-byte (`address & 0x03 == 0`), và đọc dữ liệu tức thời qua con trỏ bộ nhớ (Memory-Mapped I/O).
6. **Thiết kế cấu trúc dữ liệu mô phỏng EEPROM an toàn:** Sử dụng Magic Number để phân biệt bộ nhớ đã được cấu hình hay chưa, tích hợp thuật toán kiểm tra mã Checksum để chống đọc dữ liệu rác khi mất nguồn giữa chừng.
7. **Lập trình Bare-metal CMSIS chuyên sâu:** Tự xây dựng toàn bộ thư viện điều khiển Flash mức thấp không phụ thuộc bất kỳ hàm thư viện ngoài nào.
8. **Lập trình ứng dụng với thư viện HAL:** Sử dụng thành thạo `FLASH_EraseInitTypeDef`, các hàm `HAL_FLASH_Unlock()`, `HAL_FLASHEx_Erase()`, `HAL_FLASH_Program()`, `HAL_FLASH_Lock()`.
9. **Kiểm chứng tính bất biến của dữ liệu:** Thực hiện thí nghiệm ngắt nguồn điện, quan sát dữ liệu bảo toàn hoàn hảo trên Serial Terminal và công cụ đọc bộ nhớ STM32CubeProgrammer.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ TÍNH TOÁN THIẾT KẾ

### 2.1 Kiến trúc giao tiếp và Phân bố Sector Flash STM32F407 (RM0090)

![Cấu trúc giao tiếp Flash Interface RM0090](../images/lab13a/fig_03_flash_interface.png)

*Hình 13A.1: Sơ đồ khối giao tiếp bộ nhớ Flash (Flash memory interface) kết nối lõi Cortex-M4 qua bộ tăng tốc ART Accelerator và thanh ghi điều khiển Flash (Trích xuất từ RM0090 Figure 3).*

![Bảng tổ chức phân vùng bộ nhớ Flash STM32F4 RM0090](../images/lab13a/table_05_flash_organization.png)

*Hình 13A.2: Bảng phân vùng tổ chức không gian các Sector bộ nhớ Flash trên STM32F40xxx (Trích xuất từ RM0090 Table 5).*

![Bảng cấu hình số chu kỳ chờ Flash Latency RM0090](../images/lab13a/table_10_wait_states_latency.png)

*Hình 13A.3: Bảng tra cứu số chu kỳ chờ Flash Access Latency (Wait States) theo dải tần số xung nhịp HCLK và điện áp VDD (Trích xuất từ RM0090 Table 10).*

### 2.1 Bản đồ phân bố Sector trên chip STM32F407VET6 (512 Kbytes)

Chip STM32F407VET6 trang bị bộ nhớ Flash dung lượng **512 Kbytes**, được phân bổ thành 8 Sector:

```
               QUY HOẠCH BỘ NHỚ FLASH TRÊN STM32F407VET6 (512 KB)
 0x0807 FFFF ┌────────────────────────────────────────────────────────┐
             │ Sector 7 (128 KB): 0x0806 0000 - 0x0807 FFFF           │
             │ ⭐ VÙNG LƯU TRỮ DỮ LIỆU CẤU HÌNH / MÔ PHỎNG EEPROM     │
 0x0806 0000 ├────────────────────────────────────────────────────────┤
             │ Sector 6 (128 KB): 0x0804 0000 - 0x0805 FFFF           │
             │ Sector 5 (128 KB): 0x0802 0000 - 0x0803 FFFF           │
             │ Sector 4 (64 KB) : 0x0801 0000 - 0x0801 FFFF           │
             │ Sector 3 (16 KB) : 0x0800 C000 - 0x0800 FFFF           │
             │ Sector 2 (16 KB) : 0x0800 8000 - 0x0800 BFFF           │
             │ Sector 1 (16 KB) : 0x0800 4000 - 0x0800 7FFF           │
             │ ──► MÃ CHƯƠNG TRÌNH ỨNG DỤNG (FIRMWARE APPLICATION)    │
 0x0800 4000 ├────────────────────────────────────────────────────────┤
             │ Sector 0 (16 KB) : 0x0800 0000 - 0x0800 3FFF           │
             │ ──► BẢNG VECTOR NGẮT (VECTOR TABLE) & STARTUP CODE     │
 0x0800 0000 └────────────────────────────────────────────────────────┘
```

- **Địa chỉ bắt đầu Sector 7:** $\text{USER-FLASH-ADDR} = \text{0x08060000}$.
- **Kích thước Sector 7:** $128\text{ Kbytes} = 131.072\text{ bytes} = 32.768\text{ Words (32-bit)}$.
- **Độ bền chu kỳ ghi/xóa:** Tối thiểu $10.000$ lần xóa/ghi.
- **Thời gian xóa Sector 128KB:** $1.0\text{ s} - 2.0\text{ s}$ (Phần cứng thực hiện quá trình phóng điện tích).
- **Thời gian lập trình 1 Word 32-bit:** $\approx 16\ \mu\text{s}$.

### 2.2 Thiết kế Cấu trúc Dữ liệu Cấu hình An toàn (Fault-Tolerant Struct)

Để phát hiện tình trạng bộ nhớ chưa từng được ghi hoặc bị gián đoạn do mất nguồn, sử dụng cấu trúc `DeviceConfig_t`:

```c
#define CONFIG_MAGIC_HEADER   0xA5A55A5A // Mã nhận diện cấu hình hợp lệ
#define CONFIG_FLASH_SECTOR   7
#define CONFIG_FLASH_ADDR     0x08060000 // Địa chỉ bắt đầu của Sector 7

typedef struct {
    uint32_t magic;          // 0xA5A55A5A (4 bytes)
    uint32_t version;        // Phiên bản dữ liệu (4 bytes)
    uint32_t boot_count;     // Số lần vi điều khiển đã khởi động (4 bytes)
    float    temp_threshold; // Ngưỡng nhiệt độ cảnh báo (°C) (4 bytes)
    uint32_t baudrate;       // Tốc độ truyền thông UART (4 bytes)
    uint32_t device_mode;    // 0: Normal, 1: Calibration, 2: Low-Power (4 bytes)
    uint32_t checksum;       // Mã kiểm tra toàn vẹn XOR/Sum (4 bytes)
} DeviceConfig_t;
```

**Công thức tính mã kiểm tra toàn vẹn Checksum:**
$$\text{Checksum} = \text{magic} \oplus \text{version} \oplus \text{boot-count} \oplus [(\text{uint32-t})\text{temp-threshold}] \oplus \text{baudrate} \oplus \text{device-mode}$$

Khi khởi động:
1. Đọc vùng nhớ `0x08060000` vào con trỏ cấu trúc.
2. Nếu `magic == 0xFFFFFFFF` (Sector vừa xóa hoặc chip mới xuất xưởng) $\rightarrow$ Khởi tạo giá trị mặc định (Factory Default).
3. Nếu `magic == 0xA5A55A5A` nhưng $\text{checksum} \neq \text{Calculate-Checksum()}$ (Bị mất nguồn khi đang ghi dở) $\rightarrow$ Cảnh báo lỗi dữ liệu hỏng, khôi phục Factory Default.
4. Nếu cả `magic` và `checksum` đều chuẩn xác $\rightarrow$ Nạp cấu hình thành công!

---

## 3. THIẾT KẾ PHẦN CỨNG VÀ SƠ ĐỒ KẾT NỐI

### 3.1 Bảng kết nối phần cứng trên Kit STM32F407VET6

| Thiết bị / Linh kiện | Chân STM32F4 | Kiểu chân | Chức năng trong bài Lab |
|:---|:---|:---|:---|
| **USB-to-TTL (RXD)** | **PA9** | `USART1_TX` (AF7) | Xuất thông tin gỡ lỗi, báo cáo trạng thái Flash lên PC |
| **USB-to-TTL (TXD)** | **PA10** | `USART1_RX` (AF7) | Tiếp nhận lệnh từ máy tính (nếu mở rộng) |
| **GND** | **GND** | Nguồn Mass | Nối chung Mass với module USB-to-TTL |
| **LED1 có sẵn (D1)** | **PA6** | GPIO Output | Active-LOW (0 = Sáng): Khởi động OK & Ghi Flash hoàn tất |
| **LED2 có sẵn (D2)** | **PA7** | GPIO Output | Active-LOW (0 = Sáng): Phát hiện lỗi Flash / Checksum sai |
| **Nút nhấn K_UP có sẵn**| **PA0** | GPIO Input (Pull-down) | Active-HIGH: Tăng ngưỡng nhiệt độ & Ghi đè cấu hình mới |
| **Nút nhấn K0 có sẵn**  | **PE4** | GPIO Input (Pull-up) | Active-LOW: Khôi phục cài đặt gốc Factory Reset (Xóa Sector 7) |
| **LED mở rộng (tùy chọn)**| **PD12, PD14** | GPIO Output | Output mở rộng trên breadboard nếu cần |

```
                       SƠ ĐỒ ĐẤU DÂY THỰC HÀNH LAB 13A
 ┌───────────────────────────┐                     ┌───────────────────────────┐
 │   KIT STM32F407VET6       │                     │    MÔ-ĐUN USB-TO-TTL      │
 │                           │                     │    (CH340 / CP2102)       │
 │   PA9  (USART1_TX) ───────┼────────────────────►│ RXD                       │
 │   PA10 (USART1_RX) ◄──────┼─────────────────────┼ TXD                       │
 │   GND  (Mass chung) ──────┼─────────────────────┤ GND                       │
 │                           │                     └─────────────┬─────────────┘
 │   PA6  (LED1 Onb) ────────┼──► [Active-LOW] Báo Ghi Flash OK  │ Cáp USB
 │   PA7  (LED2 Onb) ────────┼──► [Active-LOW] Báo Lỗi Checksum  ▼
 │   PA0  (Nút K_UP) ────────┼──► [Active-HIGH] Nút Cập nhật  MÁY TÍNH (PC)
 │   PE4  (Nút K0)   ────────┼──► [Active-LOW] Factory Reset  Mở Serial Terminal
 └───────────────────────────┘                                (115200 bps, 8N1)
```

---

## 4. QUY TRÌNH THỰC HIỆN TRÊN STM32CubeMX (PHƯƠNG PHÁP HAL)

```
        CÁC BƯỚC CẤU HÌNH NGOẠI VI TRÊN GIAO DIỆN STM32CubeMX
┌────────────────────────┐      ┌────────────────────────┐      ┌────────────────────────┐
│ BƯỚC 1: PINOUT & CLOCK │      │ BƯỚC 2: CẤU HÌNH GPIO  │      │ BƯỚC 3: CẤU HÌNH UART1 │
│ • SYSCLK = 168 MHz     │ ──►  │ • PD12, PD14: Output   │ ──►  │ • Mode: Asynchronous   │
│ • APB1 = 42, APB2 = 84 │      │ • PA0: Input Pull-down │      │ • Baud: 115200 bps     │
│ • HCLK Flash Latency 5 │      │ • PE4: Input Pull-up   │      │ • Word: 8-bit, Stop: 1 │
└────────────────────────┘      └────────────────────────┘      └────────────────────────┘
```

1. **Cấu hình RCC & Clock:**
   - Chọn `High Speed Clock (HSE)`: `Crystal/Ceramic Resonator` ($8\text{ MHz}$).
   - Trong tab **Clock Configuration**: Cấu hình `HCLK = 168 MHz`. Hệ thống tự động đặt `Flash Latency = 5 WS` (Wait States) để CPU truy xuất Flash an toàn.
2. **Cấu hình GPIO:**
   - Đặt chân **PD12** và **PD14** làm `GPIO_Output` (Mức mặc định: Low).
   - Đặt chân **PA0** làm `GPIO_Input` với chế độ `Pull-down`.
   - Đặt chân **PE4** làm `GPIO_Input` với chế độ `Pull-up`.
3. **Cấu hình USART1:**
   - Chọn mục **Connectivity** $\rightarrow$ **USART1**.
   - Cấu hình: `Mode = Asynchronous`, `Baud Rate = 115200 Bits/s`, `Word Length = 8 Bits`, `Parity = None`, `Stop Bits = 1`.
4. **Sinh mã nguồn (Generate Code):** Đặt tên Project `Lab12A_Flash_HAL`, chọn Toolchain `STM32CubeIDE` hoặc `MDK-ARM (Keil)`.

---

## 5. MÃ NGUỒN HOÀN CHỈNH BARE-METAL CMSIS

Dưới đây là mã nguồn file `main_baremetal.c` hoàn chỉnh. Module điều khiển Flash trực tiếp qua thanh ghi theo đúng quy chuẩn tài liệu **ST RM0090**, tích hợp chuyển hướng hàm `printf()` qua `USART1`:

```c
/**
 ******************************************************************************
 * @file    main_baremetal.c
 * @author  Khoa Dien - Dien tu, Truong DH Su pham Ky thuat - DH Da Nang
 * @brief   Lab 13A: Mo phong EEPROM va Luu tru tham so tren Flash STM32F407
 *          Trien khai Bare-Metal CMSIS khong su dung thu vien HAL.
 ******************************************************************************
 */

#include "stm32f4xx.h"
#include <stdio.h>
#include <string.h>

/* --- DINH NGHIA THAM SO FLASH VA CAU TRUC CAU HINH --- */
#define CONFIG_MAGIC_HEADER   0xA5A55A5AU
#define CONFIG_FLASH_SECTOR   7U
#define CONFIG_FLASH_ADDR     0x08060000U // Sector 7 (128KB tren ban 512KB VET6)

typedef struct {
    uint32_t magic;          // Header kiem tra: 0xA5A55A5A
    uint32_t version;        // Phien ban cau truc
    uint32_t boot_count;     // So lan khoi dong he thong
    float    temp_threshold; // Nguong nhiet do canh bao (do C)
    uint32_t baudrate;       // Toc do Baudrate
    uint32_t device_mode;    // Che do hoat dong (0: Normal, 1: Fast, 2: Eco)
    uint32_t checksum;       // Ma toan ven du lieu
} DeviceConfig_t;

static DeviceConfig_t g_system_config;

/* --- HAM DELAY VA GIAO TIEP UART RETARGET PRINTF --- */
static void Delay_ms(uint32_t ms) {
    for (uint32_t i = 0; i < ms * 4000; i++) {
        __NOP();
    }
}

static void UART1_Init_Baremetal(void) {
    // 1. Cap xung clock cho GPIOA va USART1
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    // 2. Cau hinh PA9 (TX) che do Alternate Function AF7
    GPIOA->MODER &= ~(3U << (9 * 2));
    GPIOA->MODER |=  (2U << (9 * 2)); // AF Mode
    GPIOA->AFR[1] &= ~(0xFU << ((9 - 8) * 4));
    GPIOA->AFR[1] |=  (7U << ((9 - 8) * 4)); // AF7
    GPIOA->OSPEEDR |= (3U << (9 * 2)); // High speed

    // 3. Cau hinh Baudrate 115200 tren APB2 = 84MHz (OVER8 = 0)
    // USARTDIV = 84000000 / (16 * 115200) = 45.5729 -> Mantissa = 45 (0x2D), Fraction = 9 (0x9)
    USART1->BRR = 0x02D9;

    // 4. Cho phep bo phat TX va kich hoat USART1
    USART1->CR1 = USART_CR1_TE | USART_CR1_UE;
}

// Chuyen huong printf() qua USART1 cho trinh bien dich GCC / ARM
int __io_putchar(int ch) {
    while (!(USART1->SR & USART_SR_TXE));
    USART1->DR = (uint8_t)ch;
    return ch;
}

/* --- MODULE DIEU KHIEN FLASH BARE-METAL CMSIS (RM0090) --- */

/**
 * @brief Mo khoa thanh ghi Flash bang chuoi ma bi mat
 */
static void Flash_BM_Unlock(void) {
    if (FLASH->CR & FLASH_CR_LOCK) {
        FLASH->KEYR = 0x45670123U; // KEY1
        FLASH->KEYR = 0xCDEF89ABU; // KEY2
    }
}

/**
 * @brief Dong khoa bao ve thanh ghi Flash
 */
static void Flash_BM_Lock(void) {
    FLASH->CR |= FLASH_CR_LOCK;
}

/**
 * @brief Cho bo dieu khien Flash hoan tat thao tac vat ly
 */
static uint8_t Flash_BM_WaitBusy(void) {
    uint32_t timeout = 0x00FFFFFFU;
    while (FLASH->SR & FLASH_SR_BSY) {
        if (--timeout == 0) return 1; // Loi Timeout
    }
    if (FLASH->SR & (FLASH_SR_WRPERR | FLASH_SR_PGAERR | FLASH_SR_PGPERR | FLASH_SR_PGSERR)) {
        return 2; // Loi phan cung
    }
    return 0;
}

/**
 * @brief Xoa mot Sector tren Flash (Sector Erase)
 */
uint8_t Flash_BM_EraseSector(uint8_t sector_num) {
    if (Flash_BM_WaitBusy() != 0) return 1;

    Flash_BM_Unlock();

    // Xoa sach cac co loi cu
    FLASH->SR = (FLASH_SR_EOP | FLASH_SR_OPERR | FLASH_SR_WRPERR |
                 FLASH_SR_PGAERR | FLASH_SR_PGPERR | FLASH_SR_PGSERR);

    // Thiet lap xoa Sector, chon Sector va do rong x32
    FLASH->CR &= ~(FLASH_CR_SNB | FLASH_CR_PSIZE);
    FLASH->CR |= (2U << FLASH_CR_PSIZE_Pos);                // PSIZE = 10b (x32)
    FLASH->CR |= ((uint32_t)sector_num << FLASH_CR_SNB_Pos);// SNB = sector_num
    FLASH->CR |= FLASH_CR_SER;                              // Bat bit SER

    // Phat lenh bat dau xoa vat ly
    FLASH->CR |= FLASH_CR_STRT;

    // Cho den khi qua trinh phong dien tich hoan tat (1.0s - 2.0s)
    uint8_t res = Flash_BM_WaitBusy();

    // Tat bit xoa Sector
    FLASH->CR &= ~FLASH_CR_SER;

    Flash_BM_Lock();
    return res;
}

/**
 * @brief Ghi mot mang cac Word 32-bit vao Flash kem xac thuc du lieu
 */
uint8_t Flash_BM_WriteBuffer(uint32_t start_addr, const uint32_t *pData, uint32_t word_count) {
    if ((start_addr & 0x03U) != 0) return 1; // Loi dia chi khong can le 4-byte
    if (Flash_BM_WaitBusy() != 0) return 2;

    Flash_BM_Unlock();

    // Xoa cac co loi
    FLASH->SR = (FLASH_SR_EOP | FLASH_SR_OPERR | FLASH_SR_WRPERR |
                 FLASH_SR_PGAERR | FLASH_SR_PGPERR | FLASH_SR_PGSERR);

    for (uint32_t i = 0; i < word_count; i++) {
        uint32_t addr = start_addr + (i * 4U);

        // Bat che do lap trinh (PG = 1) va do rong x32
        FLASH->CR &= ~FLASH_CR_PSIZE;
        FLASH->CR |= (2U << FLASH_CR_PSIZE_Pos); // x32
        FLASH->CR |= FLASH_CR_PG;

        // Ghi gia tri 32-bit truc tiep qua con tro bo nho
        *(__IO uint32_t*)addr = pData[i];

        // Cho Flash ghi xong
        if (Flash_BM_WaitBusy() != 0) {
            FLASH->CR &= ~FLASH_CR_PG;
            Flash_BM_Lock();
            return 3;
        }

        FLASH->CR &= ~FLASH_CR_PG;

        // Xac thuc ngay lap tuc (Verify)
        if (*(__IO uint32_t*)addr != pData[i]) {
            Flash_BM_Lock();
            return 4; // Du lieu ghi bi sai lech!
        }
    }

    Flash_BM_Lock();
    return 0; // Ghi thanh cong
}

/* --- CAC HAM XU LY CAU HINH THIET BI --- */

static uint32_t Calculate_Checksum(const DeviceConfig_t *cfg) {
    uint32_t temp_raw;
    memcpy(&temp_raw, &cfg->temp_threshold, sizeof(float));
    return (cfg->magic ^ cfg->version ^ cfg->boot_count ^ temp_raw ^ cfg->baudrate ^ cfg->device_mode);
}

static void Save_Configuration(void) {
    printf("[FLASH] Bat dau qua trinh luu cau hinh vao Sector %d...\r\n", CONFIG_FLASH_SECTOR);
    g_system_config.magic = CONFIG_MAGIC_HEADER;
    g_system_config.checksum = Calculate_Checksum(&g_system_config);

    // 1. Xoa sach Sector 7 ve 0xFFFFFFFF
    if (Flash_BM_EraseSector(CONFIG_FLASH_SECTOR) != 0) {
        printf("[ERROR] Xoa Sector %d that bai!\r\n", CONFIG_FLASH_SECTOR);
        GPIOD->ODR |= (1U << 14); // Bat LED do PD14 bao loi
        return;
    }

    // 2. Ghi toan bo cau truc vao Flash
    uint32_t word_count = sizeof(DeviceConfig_t) / 4U;
    if (Flash_BM_WriteBuffer(CONFIG_FLASH_ADDR, (uint32_t*)&g_system_config, word_count) == 0) {
        printf("[FLASH] Luu cau hinh THANH CONG! Checksum = 0x%08lX\r\n", g_system_config.checksum);
        // Bat LED1 tren kit PA6 (Active-LOW: keo xuong 0V), tat LED2 PA7
        GPIOA->BSRR = (1U << (6 + 16)) | (1U << 7);
        GPIOD->BSRR = (1U << 12) | (1U << (14 + 16));
    } else {
        printf("[ERROR] Ghi du lieu vao Flash that bai!\r\n");
        // Bat LED2 bao loi tren kit PA7 (Active-LOW: keo xuong 0V), tat LED1 PA6
        GPIOA->BSRR = (1U << (7 + 16)) | (1U << 6);
        GPIOD->BSRR = (1U << 14) | (1U << (12 + 16));
    }
}

static void Load_Configuration(void) {
    DeviceConfig_t *flash_cfg = (DeviceConfig_t*)CONFIG_FLASH_ADDR;

    printf("\r\n======================================================\r\n");
    printf("     HE THONG QUAN LY CAU HINH FLASH BARE-METAL\r\n");
    printf("======================================================\r\n");
    printf("[FLASH] Doc du lieu tai dia chi: 0x%08X\r\n", CONFIG_FLASH_ADDR);
    printf("[FLASH] Magic Header doc duoc: 0x%08lX\r\n", flash_cfg->magic);

    if (flash_cfg->magic == CONFIG_MAGIC_HEADER) {
        uint32_t expected_chk = Calculate_Checksum(flash_cfg);
        if (flash_cfg->checksum == expected_chk) {
            memcpy(&g_system_config, flash_cfg, sizeof(DeviceConfig_t));
            printf("[FLASH] Tim thay cau hinh hop le! Phien ban: %lu\r\n", g_system_config.version);
            printf("[FLASH] Checksum hop le: 0x%08lX\r\n", g_system_config.checksum);
            
            // Tang Boot Counter va cap nhat lai
            g_system_config.boot_count++;
            printf("[SYSTEM] Boot Counter tang len: %lu\r\n", g_system_config.boot_count);
            Save_Configuration();
            return;
        } else {
            printf("[WARNING] Checksum sai lech! (Doc: 0x%08lX != Tinh: 0x%08lX)\r\n",
                   flash_cfg->checksum, expected_chk);
        }
    } else {
        printf("[NOTICE] Flash trong hoac chua khoi tao (Gia tri = 0x%08lX)\r\n", flash_cfg->magic);
    }

    // Khoi phuc cau hinh xuat xuong (Factory Default)
    printf("[FACTORY] Dang nap cau hinh mac dinh ban dau...\r\n");
    g_system_config.magic          = CONFIG_MAGIC_HEADER;
    g_system_config.version        = 1;
    g_system_config.boot_count     = 1;
    g_system_config.temp_threshold = 48.5f;
    g_system_config.baudrate       = 115200;
    g_system_config.device_mode    = 0; // Normal
    Save_Configuration();
}

/* --- HAM MAIN CHINH --- */
int main(void) {
    // 1. Bat xung nhịp cho GPIOA (LED1/2, Nut K_UP), GPIOE (Nut K0), GPIOD (LED mo rong)
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOEEN | RCC_AHB1ENR_GPIODEN;

    // Cấu hình PA6 (LED1) và PA7 (LED2) trên kit làm Output (Active-LOW)
    GPIOA->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOA->MODER |=  ((1U << (6 * 2)) | (1U << (7 * 2)));
    GPIOA->BSRR = (1U << 6) | (1U << 7); // Ban dau tat ca 2 LED (muc High)

    // Cấu hình PD12, PD14 làm Output mở rộng
    GPIOD->MODER &= ~((3U << (12 * 2)) | (3U << (14 * 2)));
    GPIOD->MODER |=  ((1U << (12 * 2)) | (1U << (14 * 2)));

    // Cấu hình PA0 làm Input Pull-down
    GPIOA->MODER &= ~(3U << (0 * 2));
    GPIOA->PUPDR &= ~(3U << (0 * 2));
    GPIOA->PUPDR |=  (2U << (0 * 2)); // Pull-down

    // Cấu hình PE4 làm Input Pull-up
    GPIOE->MODER &= ~(3U << (4 * 2));
    GPIOE->PUPDR &= ~(3U << (4 * 2));
    GPIOE->PUPDR |=  (1U << (4 * 2)); // Pull-up

    // 2. Khoi tao UART1
    UART1_Init_Baremetal();
    Delay_ms(100);

    // 3. Doc hoac khoi tao cau hinh tu Flash
    Load_Configuration();

    printf("\r\n[HE THONG SAN SANG] Huong dan thao tac:\r\n");
    printf(" - Nhan nut PA0 (K_UP): Tang nguong nhiet do (+1.5*C) va Luu vao Flash\r\n");
    printf(" - Nhan nut PE4 (K0)  : Khoi phuc cai dat goc (Factory Reset - Xoa Flash)\r\n");

    while (1) {
        // Kiem tra nut PA0 (Nhan o muc High)
        if (GPIOA->IDR & (1U << 0)) {
            Delay_ms(20); // Chống rung phím
            if (GPIOA->IDR & (1U << 0)) {
                g_system_config.temp_threshold += 1.5f;
                printf("\r\n[ACTION] Nhan nut PA0! Nguong nhiet do moi: %.2f *C\r\n",
                       g_system_config.temp_threshold);
                Save_Configuration();

                // Cho nha phim
                while (GPIOA->IDR & (1U << 0));
                Delay_ms(50);
            }
        }

        // Kiem tra nut PE4 (Nhan o muc Low)
        if (!(GPIOE->IDR & (1U << 4))) {
            Delay_ms(20); // Chống rung phím
            if (!(GPIOE->IDR & (1U << 4))) {
                printf("\r\n[ACTION] Nhan nut PE4! KHOI PHUC CAI DAT GOC (FACTORY RESET)...\r\n");
                Flash_BM_EraseSector(CONFIG_FLASH_SECTOR);
                printf("[FLASH] Da xoa sach Sector %d!\r\n", CONFIG_FLASH_SECTOR);
                
                // Nap lai thong so ban dau
                g_system_config.magic          = CONFIG_MAGIC_HEADER;
                g_system_config.version        = 1;
                g_system_config.boot_count     = 1;
                g_system_config.temp_threshold = 45.0f;
                g_system_config.baudrate       = 115200;
                g_system_config.device_mode    = 0;
                Save_Configuration();

                // Cho nha phim
                while (!(GPIOE->IDR & (1U << 4)));
                Delay_ms(50);
            }
        }

        Delay_ms(50);
    }
}
```

---

## 6. MÃ NGUỒN HOÀN CHỈNH THƯ VIỆN STM32Cube HAL

Dưới đây là mã nguồn chuẩn hóa cho file `main_hal.c` sử dụng các hàm API chuyên dụng của bộ thư viện **STM32Cube HAL**:

```c
/**
 ******************************************************************************
 * @file    main_hal.c
 * @author  Khoa Dien - Dien tu, Truong DH Su pham Ky thuat - DH Da Nang
 * @brief   Lab 13A: Luu tru tham so va Mo phong EEPROM tren Flash STM32F407
 *          Trien khai bang Thu vien chuan STM32Cube HAL.
 ******************************************************************************
 */

#include "main.h"
#include <stdio.h>
#include <string.h>

/* Khai bao Handle ngoai vi */
UART_HandleTypeDef huart1;

/* Dinh nghia thong so Flash */
#define CONFIG_MAGIC_HEADER   0xA5A55A5AU
#define CONFIG_FLASH_SECTOR   FLASH_SECTOR_7
#define CONFIG_FLASH_ADDR     0x08060000U // Sector 7

typedef struct {
    uint32_t magic;          // 0xA5A55A5A
    uint32_t version;        // Phien ban
    uint32_t boot_count;     // So lan khoi dong
    float    temp_threshold; // Nguong nhiet do
    uint32_t baudrate;       // Toc do truyen
    uint32_t device_mode;    // Che do
    uint32_t checksum;       // Ma kiem tra
} DeviceConfig_t;

static DeviceConfig_t g_cfg;

/* Chuyen huong printf() qua UART1 */
int __io_putchar(int ch) {
    HAL_UART_Transmit(&huart1, (uint8_t*)&ch, 1, 0xFFFF);
    return ch;
}

/* Ham tinh toan ma kiem tra Checksum */
static uint32_t HAL_Calculate_Checksum(const DeviceConfig_t *cfg) {
    uint32_t raw_temp;
    memcpy(&raw_temp, &cfg->temp_threshold, sizeof(float));
    return (cfg->magic ^ cfg->version ^ cfg->boot_count ^ raw_temp ^ cfg->baudrate ^ cfg->device_mode);
}

/**
 * @brief Xoa Sector 7 va ghi cau truc du lieu bang API HAL
 */
HAL_StatusTypeDef HAL_Save_Config(void) {
    HAL_StatusTypeDef status;
    FLASH_EraseInitTypeDef EraseInitStruct;
    uint32_t SectorError = 0;

    printf("[HAL_FLASH] Bat dau mo khoa va xoa Sector 7...\r\n");

    /* 1. Cap nhat Header va Checksum */
    g_cfg.magic = CONFIG_MAGIC_HEADER;
    g_cfg.checksum = HAL_Calculate_Checksum(&g_cfg);

    /* 2. Mo khoa bo dieu khien Flash */
    HAL_FLASH_Unlock();

    /* 3. Cau hinh tham so xoa Sector 7 */
    EraseInitStruct.TypeErase    = FLASH_TYPEERASE_SECTORS;
    EraseInitStruct.VoltageRange = FLASH_VOLTAGE_RANGE_3; // 2.7V - 3.6V (x32)
    EraseInitStruct.Sector       = CONFIG_FLASH_SECTOR;
    EraseInitStruct.NbSectors    = 1;

    /* 4. Thuc hien xoa Sector */
    status = HAL_FLASHEx_Erase(&EraseInitStruct, &SectorError);
    if (status != HAL_OK) {
        printf("[ERROR] HAL Xoa Sector that bai! Ma loi: %lu\r\n", SectorError);
        HAL_FLASH_Lock();
        HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET); // LED do
        return status;
    }

    /* 5. Ghi tung Word 32-bit vao Flash */
    uint32_t *pSource = (uint32_t*)&g_cfg;
    uint32_t word_count = sizeof(DeviceConfig_t) / 4U;
    uint32_t target_addr = CONFIG_FLASH_ADDR;

    for (uint32_t i = 0; i < word_count; i++) {
        status = HAL_FLASH_Program(FLASH_TYPEPROGRAM_WORD, target_addr, pSource[i]);
        if (status != HAL_OK) {
            printf("[ERROR] HAL Ghi Word tai dia chi 0x%08lX that bai!\r\n", target_addr);
            HAL_FLASH_Lock();
            HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET); // Bat LED2 PA7
            HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);
            return status;
        }
        target_addr += 4U;
    }

    /* 6. Dong khoa bao ve Flash */
    HAL_FLASH_Lock();

    printf("[HAL_FLASH] Ghi cau hinh thanh cong! Checksum = 0x%08lX\r\n", g_cfg.checksum);
    // Bat LED1 tren kit PA6 (Active-LOW: RESET = ON), tat LED2 PA7
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);
    return HAL_OK;
}

/**
 * @brief Doc cau hinh tu Flash luc khoi dong
 */
void HAL_Load_Config(void) {
    DeviceConfig_t *pFlash = (DeviceConfig_t*)CONFIG_FLASH_ADDR;

    printf("\r\n======================================================\r\n");
    printf("       HE THONG QUAN LY CAU HINH FLASH (HAL API)\r\n");
    printf("======================================================\r\n");
    printf("[HAL] Doc du lieu tai dia chi: 0x%08X\r\n", CONFIG_FLASH_ADDR);
    printf("[HAL] Header: 0x%08lX\r\n", pFlash->magic);

    if (pFlash->magic == CONFIG_MAGIC_HEADER) {
        uint32_t expected_chk = HAL_Calculate_Checksum(pFlash);
        if (pFlash->checksum == expected_chk) {
            memcpy(&g_cfg, pFlash, sizeof(DeviceConfig_t));
            printf("[HAL] Cau hinh hop le! Boot Counter cu: %lu\r\n", g_cfg.boot_count);
            
            // Tang so lan khoi dong va ghi lai
            g_cfg.boot_count++;
            printf("[HAL] Boot Counter moi: %lu\r\n", g_cfg.boot_count);
            HAL_Save_Config();
            return;
        } else {
            printf("[WARNING] Phat hien Checksum khong khop!\r\n");
        }
    } else {
        printf("[NOTICE] Flash trong (0xFFFFFFFF). Thiet lap thong so ban dau.\r\n");
    }

    // Khoi tao cau hinh xuat xuong
    g_cfg.magic          = CONFIG_MAGIC_HEADER;
    g_cfg.version        = 1;
    g_cfg.boot_count     = 1;
    g_cfg.temp_threshold = 50.0f;
    g_cfg.baudrate       = 115200;
    g_cfg.device_mode    = 0;
    HAL_Save_Config();
}

/* Khoi tao ngoai vi */
static void MX_GPIO_Init(void);
static void MX_USART1_UART_Init(void);
void SystemClock_Config(void);

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_USART1_UART_Init();

    HAL_Delay(200);

    // Doc cau hinh va tang Boot Counter
    HAL_Load_Config();

    printf("\r\n[READY] He thong san sang tiep nhan lenh:\r\n");
    printf(" - Nhan nut PA0: Tang nguong nhiet do & Ghi lai vao Flash\r\n");
    printf(" - Nhan nut PE4: Xoa Flash ve gia tri xuat xuong\r\n");

    while (1) {
        // Kiem tra nut PA0
        if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
            HAL_Delay(20);
            if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
                g_cfg.temp_threshold += 2.0f;
                printf("\r\n[USER] PA0 pressed -> Nguong nhiet do moi: %.2f *C\r\n", g_cfg.temp_threshold);
                HAL_Save_Config();

                while (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET);
                HAL_Delay(50);
            }
        }

        // Kiem tra nut PE4
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) {
            HAL_Delay(20);
            if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) {
                printf("\r\n[USER] PE4 pressed -> FACTORY RESET (ERASE SECTOR 7)...\r\n");
                
                HAL_FLASH_Unlock();
                FLASH_EraseInitTypeDef Erase;
                uint32_t err;
                Erase.TypeErase = FLASH_TYPEERASE_SECTORS;
                Erase.VoltageRange = FLASH_VOLTAGE_RANGE_3;
                Erase.Sector = CONFIG_FLASH_SECTOR;
                Erase.NbSectors = 1;
                HAL_FLASHEx_Erase(&Erase, &err);
                HAL_FLASH_Lock();

                printf("[HAL] Da xoa sach Flash. Nap lai mac dinh ban dau...\r\n");
                g_cfg.magic          = CONFIG_MAGIC_HEADER;
                g_cfg.version        = 1;
                g_cfg.boot_count     = 1;
                g_cfg.temp_threshold = 45.0f;
                g_cfg.baudrate       = 115200;
                g_cfg.device_mode    = 0;
                HAL_Save_Config();

                while (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET);
                HAL_Delay(50);
            }
        }

        HAL_Delay(50);
    }
}
```

---

## 7. QUY TRÌNH THÍ NGHIỆM VÀ KIỂM CHỨNG ĐO ĐẠC

### Bước 1: Kiểm thử lần nạp đầu tiên (First Boot - Factory Reset)
1. Kết nối kit STM32F407VET6 với máy tính qua cổng ST-Link và module USB-to-TTL (PA9 nối RXD, PA10 nối TXD, GND nối chung).
2. Mở phần mềm Serial Terminal (Hercules, TeraTerm hoặc PuTTY), chọn đúng cổng COM, tốc độ `115200 bps`, `8 Data bits`, `No Parity`, `1 Stop bit`.
3. Biên dịch và nạp chương trình vào kit.
4. Quan sát cửa sổ Terminal:
   - Hệ thống phát hiện ô nhớ Flash đang trống (`0xFFFFFFFF`).
   - Tự động nạp cấu hình xuất xưởng (Factory Default) với `Boot Counter = 1`, `temp_threshold = 48.5 °C`.
   - LED xanh PD12 bật sáng báo hiệu ghi Flash thành công.

### Bước 2: Kiểm thử tính năng Boot Counter qua nút nhấn RESET
1. Nhấn nút **RESET (NRST)** vật lý trên bo mạch STM32F407.
2. Quan sát log trên màn hình Terminal:
   - Hệ thống đọc thành công Magic Header `0xA5A55A5A` và Checksum hợp lệ.
   - Số lần khởi động tự động tăng lên: `Boot Counter = 2`.
   - Dữ liệu được ghi đè an toàn vào Sector 7.
3. Tiếp tục nhấn nút RESET lần nữa $\rightarrow$ `Boot Counter = 3`.

```
======================================================
     HE THONG QUAN LY CAU HINH FLASH BARE-METAL
======================================================
[FLASH] Doc du lieu tai dia chi: 0x08060000
[FLASH] Magic Header doc duoc: 0xA5A55A5A
[FLASH] Tim thay cau hinh hop le! Phien ban: 1
[FLASH] Checksum hop le: 0x3F982A1B
[SYSTEM] Boot Counter tang len: 3
[FLASH] Bat dau qua trinh luu cau hinh vao Sector 7...
[FLASH] Luu cau hinh THANH CONG! Checksum = 0x3F982A1C
```

### Bước 3: Thí nghiệm ngắt nguồn điện đột ngột (Power-Cut Test)
1. Rút hoàn toàn cáp USB cấp nguồn cho kit vi điều khiển.
2. Đợi $15$ giây để toàn bộ tụ điện nguồn trên bo mạch xả hết điện áp về $0\text{ V}$.
3. Cắm lại cáp nguồn USB vào máy tính.
4. **Kết quả kỳ vọng:** Giá trị `Boot Counter` tiếp tục tăng lên $4$, các tham số cấu hình trước khi mất nguồn hoàn toàn được bảo toàn nguyên vẹn, chứng minh độ tin cậy tuyệt đối của bộ nhớ Flash bất biến.

### Bước 4: Kiểm tra và thay đổi tham số qua Nút nhấn
1. Nhấn nút **PA0 (K_UP)**:
   - Ngưỡng nhiệt độ cảnh báo tăng thêm $+1.5^\circ\text{C}$ (Ví dụ từ $48.5^\circ\text{C} \rightarrow 50.0^\circ\text{C}$).
   - Log hiển thị Checksum mới được tính toán và lưu thành công.
2. Nhấn nút **PE4 (K0)**:
   - Toàn bộ Sector 7 bị xóa trắng (`0xFFFFFFFF`).
   - Hệ thống khôi phục trạng thái mặc định ban đầu (`Boot Counter = 1`).

### Bước 5: Kiểm tra trực tiếp vùng nhớ Flash qua STM32CubeProgrammer
1. Mở phần mềm **STM32CubeProgrammer**, nhấn nút `Connect` để kết nối ST-Link với vi điều khiển.
2. Tại ô `Address`, nhập địa chỉ: **`0x08060000`**, chọn `Size = 64 Bytes`, nhấn `Read`.
3. Quan sát bảng dữ liệu nhị phân (Hex Dump):
   - $4$ byte đầu tiên mang giá trị `5A 5A A5 A5` (Do kiến trúc Little-Endian của ARM, số `0xA5A55A5A` được lưu byte thấp trước).
   - Các byte tiếp theo lần lượt là Version (`01 00 00 00`), Boot Count, dữ liệu Float của nhiệt độ và mã Checksum.

---

## 8. BẢNG CHẨN ĐOÁN LỖI THỰC TẾ (TROUBLESHOOTING MATRIX)

| Hiện tượng lỗi quan sát được | Nguyên nhân gốc rễ theo chuẩn RM0090 | Giải pháp khắc phục chuẩn kỹ thuật |
|:---|:---|:---|
| **Chương trình bị kẹt cứng (Hang) tại vòng lặp `while(FLASH->SR & FLASH_SR_BSY)`** | 1. Chưa mở khóa Flash (`FLASH_CR_LOCK = 1`).<br>2. Các cờ báo lỗi cũ (`WRPERR`, `PGAERR`) trong `FLASH_SR` chưa được xóa trước khi kích hoạt lệnh mới. | 1. Kiểm tra lại trình tự nạp `KEY1 = 0x45670123` và `KEY2 = 0xCDEF89AB` vào `FLASH_KEYR`.<br>2. Luôn ghi giá trị `0xF3` vào `FLASH_SR` để xóa sạch toàn bộ cờ lỗi cũ trước khi xóa/ghi. |
| **Giá trị đọc ra từ Flash bị sai lệch bit so với dữ liệu vừa ghi (Verify Mismatch)** | Ô nhớ Flash chưa được xóa về trạng thái `0xFFFFFFFF` trước khi ghi dữ liệu mới. Lập trình NOR Flash chỉ có thể ép bit từ $1 \rightarrow 0$, không thể chuyển từ $0 \rightarrow 1$. | Bắt buộc phải thực thi lệnh **Xóa Sector (`SER = 1`, `STRT = 1`)** trước khi thực hiện ghi dữ liệu mới vào vùng đó. |
| **Vi điều khiển bị nhảy vào ngắt lỗi nghiêm trọng `HardFault_Handler`** | 1. Ghi đè vào các Sector từ 0 đến 4 chứa mã chương trình và bảng Vector ngắt.<br>2. Cố tình truy xuất ô nhớ Flash vượt quá dung lượng vật lý của chip (ví dụ truy xuất Sector 8 trên chip 512KB VET6). | 1. Chỉ quy hoạch ghi dữ liệu vào Sector 7 (`0x0806 0000`) đối với chip 512KB VET6.<br>2. Tuyệt đối không tính toán địa chỉ Flash vượt quá mốc `0x0807 FFFF`. |
| **Cờ lỗi căn lề địa chỉ `PGAERR` (Programming Alignment Error) bật lên 1** | Ghi Word 32-bit nhưng địa chỉ ghi không chia hết cho 4 (Ví dụ: `0x0806 0001`, `0x0806 0002`). | Kiểm tra điều kiện căn lề `(address & 0x03) == 0` trước khi gán con trỏ `*(__IO uint32_t*)address = data`. |
| **Dữ liệu bị hỏng sau khi tắt nguồn đột ngột (Checksum Error)** | Nguồn cấp cho vi điều khiển bị sụt áp từ từ khi tắt máy, khiến CPU rơi vào trạng thái bất định (Brownout) và vô tình kích hoạt các chu kỳ ghi rác. | Cấu hình khối giám sát nguồn **BOR (Brown-Out Reset)** ở mức cấp 3 ($V_ {\text{BOR3}} \approx 2.7\text{ V}$) trong Option Bytes để cưỡng chế Reset CPU ngay khi điện áp bắt đầu tụt. |

---

## 9. CÂU HỎI CỦNG CỐ VÀ BÀI TẬP MỞ RỘNG

### 9.1 Câu hỏi tự đánh giá
1. **Tại sao bộ nhớ NOR Flash không cho phép ghi đè trực tiếp từng byte giống như bộ nhớ SRAM hay EEPROM?**
   *Gợi ý:* Giải thích dựa trên cơ chế vật lý phóng/nạp điện tích của cổng trôi (Floating Gate Transistor).
2. **Nếu vi điều khiển đang hoạt động ở điện áp $V_{\text{DD}} = 2.0\text{ V}$, cần cấu hình trường `PSIZE[1:0]` trong thanh ghi `FLASH_CR` bằng bao nhiêu? Việc cấu hình sai `PSIZE` sẽ gây ra hậu quả gì?**
   *Gợi ý:* Tra cứu bảng quan hệ giữa $V_{\text{DD}}$ và `PSIZE` trong RM0090 (Trang 78).
3. **Tại sao việc xóa Sector 128KB (Sector 7) lại tiêu tốn thời gian lên tới hàng giây ($1.0\text{ s} - 2.0\text{ s}$), trong khi ghi 1 Word chỉ mất vài micro-giây?**

### 9.2 Bài tập nâng cao
- **Bài tập 1: Xây dựng cơ chế Cân bằng hao mòn (Wear-Leveling Ping-Pong Buffer)**
  Tuổi thọ của Sector 7 là $10.000$ lần xóa. Nếu hệ thống ghi dữ liệu liên tục 1 phút một lần, Sector sẽ bị hỏng sau khoảng một tuần! Hãy thiết kế thuật toán phân chia không gian 128KB của Sector 7 thành $4000$ bản ghi con (mỗi bản ghi $32\text{ bytes}$). Mỗi lần lưu chỉ ghi tiếp vào bản ghi kế tiếp mà **không cần xóa Sector**. Chỉ khi nào toàn bộ 128KB đều đã được lấp đầy thì mới xóa Sector 7 một lần. Tính toán xem tuổi thọ của bộ nhớ sẽ tăng lên bao nhiêu lần?
- **Bài tập 2: Kích hoạt Bảo vệ bản quyền mã nguồn Flash (Readout Protection Level 1)**
  Viết một hàm cấu hình thanh ghi `FLASH_OPTCR` để kích hoạt mức bảo vệ RDP Level 1. Nạp code vào chip, sau đó dùng ST-Link Utility kết nối thử để chứng minh máy tính không thể đọc trộm mã nguồn nhị phân từ Flash được nữa.

---

## 10. TIÊU CHÍ ĐÁNH GIÁ BÀI THỰC HÀNH (RUBRIC)

| Tiêu chí | Trọng số | Mức Đạt (5.0 - 6.9) | Mức Khá (7.0 - 8.4) | Mức Xuất sắc (8.5 - 10) |
|:---|:---:|:---|:---|:---|
| **Chuẩn bị và Hiểu bản chất Flash** | 20% | Hiểu sự khác nhau giữa RAM và Flash; giải thích được cơ chế $1 \rightarrow 0$. | Nắm vững bản đồ phân bổ Sector trên bản 512KB VET6; giải thích đúng cơ chế Unlock. | Phân tích sâu sắc hiện tượng mòn Flash, nguyên lý BOR chống mất điện và cấu hình `PSIZE`. |
| **Kỹ năng Lập trình Bare-metal CMSIS** | 30% | Viết được hàm mở khóa Flash và xóa Sector theo mẫu có sẵn. | Tự cài đặt đầy đủ hàm xóa Sector, ghi Word, đọc mảng Word và kiểm tra căn lề địa chỉ. | Tối ưu hóa mã nguồn Bare-metal: có Timeout chống treo, xóa sạch cờ lỗi, xác thực Verify tức thời. |
| **Kỹ năng Lập trình Thư viện HAL** | 20% | Sử dụng được `HAL_FLASH_Unlock()` và `HAL_FLASH_Program()`. | Cấu hình đúng `FLASH_EraseInitTypeDef`, xóa và ghi mảng dữ liệu thành công không phát sinh lỗi. | Đóng gói cấu trúc dữ liệu chuyên nghiệp, xử lý mượt mà mã Checksum và cơ chế Factory Reset. |
| **Kiểm chứng Thí nghiệm & Báo cáo** | 20% | Đọc được Boot Counter tăng lên trên Serial Terminal khi Reset. | Thực hiện thành công bài test ngắt nguồn điện; chứng minh dữ liệu bảo toàn 100%. | Đọc và giải thích được Hex Dump trên phần mềm STM32CubeProgrammer; giải quyết tốt bài toán Wear-Leveling. |
| **Ý thức Kỷ luật và An toàn Thiết bị** | 10% | Đấu nối đúng dây; không gây chập nguồn. | Giữ gìn thiết bị tốt; không ghi Flash trong vòng lặp vô hạn gây hỏng chip. | Thao tác chuyên nghiệp, độc lập sáng tạo, hoàn thành bài tập mở rộng xuất sắc. |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 13 - Đọc Ghi bộ nhớ FLASH nội vi STM32F4|📖 Lý thuyết Chương 13]] | [[Lab 12A - Giao tiep UART truyen nhan du lieu va Bo dem Ring Buffer|← Lab 12A (UART & Ring Buffer)]] | [[Lab 14A - Giao tiep I2C doc RTC DS3231 va Khoi phuc Bus|Bài tiếp: Lab 14A (I2C & RTC DS3231) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_13a #flash #eeprom_emulation #bare_metal #hal #stm32f407vet6 #f4ve #thuc_hanh
