> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 14 - Giao tiếp I2C|📖 Lý thuyết Chương 14]] | [[Lab 13A - Luu tru cau hinh thiet bi vao bo nho Flash noi vi STM32F4|← Lab 13A (Flash Lưu trữ)]] | [[Lab 15A - Giao tiep SPI doc Flash W25Qxx va Quet LED MAX7219|Bài tiếp: Lab 15A (SPI Flash & LED) →]]

---

# Bài Thực hành Lab 14A: Giao tiếp I2C Đọc Ghi Đồng hồ Thời gian thực RTC DS3231 và Thuật toán Khôi phục Bus (Bus Recovery) — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Bài thực hành trang bị cho sinh viên kỹ năng làm chủ ngoại vi giao tiếp nối tiếp 2 dây **I2C (Inter-Integrated Circuit)** trên vi điều khiển STM32F407VET6 kết nối với vi mạch đồng hồ thời gian thực độ chính xác cao **Maxim DS3231**:
> 1. **Cấu hình phần cứng I2C chuẩn:** Thiết lập chân `PB8` (SCL) và `PB9` (SDA) ở chế độ Alternate Function Open-Drain (AF4), tính toán thông số thanh ghi `CCR` và `TRISE` với tần số bus APB1 = 42 MHz ở tốc độ Standard Mode (100 kHz).
> 2. **Giải mã dữ liệu thời gian thực BCD:** Lập trình đọc và ghi 7 thanh ghi thời gian (Giây, Phút, Giờ, Thứ, Ngày, Tháng, Năm) và thanh ghi nhiệt độ nội tích hợp sẵn trên DS3231.
> 3. **Thuật toán quét bus I2C Probe:** Tự động dò tìm tất cả các thiết bị có mặt trên bus I2C từ địa chỉ 7-bit `0x08` đến `0x77` để hiển thị bản đồ địa chỉ lên Serial Terminal.
> 4. **Xử lý sự cố kẹt bus kinh điển (Bus Lock-up Recovery):** Hiện thực hóa thuật toán phát chuỗi tối đa 9 xung nhịp SCL bằng phần mềm GPIO để ép Slave nhả đường SDA khi xảy ra hiện tượng kẹt đường truyền do Reset đột ngột giữa chùm dữ liệu.
> 
> Triển khai bài toán đồng bộ qua hai phương pháp: **Bare-metal CMSIS** (thao tác trực tiếp thanh ghi bitmask `I2C_CR1`, `I2C_CR2`, `I2C_SR1`, `I2C_SR2`, `I2C_CCR`, `I2C_TRISE`) và **Thư viện chuẩn STM32Cube HAL** (`HAL_I2C_Master_Transmit`, `HAL_I2C_Master_Receive`, `HAL_I2C_Mem_Read`, `HAL_I2C_Mem_Write`).

**Liên kết lý thuyết:** Chương 14: Giao tiếp I2C (Mục 14.3, 14.5, 14.6 & 14.8)

---

## 1. MỤC TIÊU BÀI LAB

Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
1. **Phân tích bản chất vật lý của Bus I2C:** Giải thích lý do chân SDA và SCL bắt buộc phải cấu hình Open-Drain và vai trò sống còn của điện trở kéo lên Pull-up (Wired-AND).
2. **Tính toán chính xác thông số thời gian I2C:** Tính giá trị nạp vào `CCR` và `TRISE` dựa trên xung nhịp bus $f_{\text{PCLK1}} = 42\text{ MHz}$ cho tốc độ chuẩn $100\text{ kHz}$.
3. **Thành thạo chuyển đổi mã BCD:** Viết các hàm chuyển đổi hai chiều giữa số nhị phân thập phân (BCD) và số nguyên thập phân (Decimal) phục vụ truyền nhận dữ liệu RTC.
4. **Lập trình I2C Bare-metal CMSIS:** Làm chủ trình tự giám sát cờ phần cứng: `SB` (Start Generated) $\rightarrow$ `ADDR` (Address Sent) $\rightarrow$ Đọc `SR1` rồi `SR2` để xóa `ADDR` $\rightarrow$ `TXE`/`RXNE` $\rightarrow$ `BTF` $\rightarrow$ `STOP`.
5. **Khai thác API thư viện STM32Cube HAL:** Sử dụng thành thạo các hàm đọc ghi bộ nhớ thiết bị ngoại vi `HAL_I2C_Mem_Read()` và `HAL_I2C_Mem_Write()` với địa chỉ dịch trái 1 bit (`DevAddress = 0x68 << 1`).
6. **Làm chủ kỹ thuật Bus Recovery 9-Clock:** Xây dựng module tự động phát hiện kẹt đường SDA và phát 9 xung SCL cứu bus thành công mà không cần ngắt nguồn hệ thống.
7. **Đo đạc và kiểm chứng dạng sóng:** Quan sát các điều kiện START, STOP, ACK/NACK và xung thứ 9 trên máy hiện sóng hoặc bộ phân tích logic Logic Analyzer.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ TÍNH TOÁN THIẾT KẾ

### 2.1 Tính toán thông số thanh ghi I2C trên STM32F407 (APB1 = 42 MHz)

Ngoại vi I2C1 được cấp xung từ bus ngoại vi APB1. Với thạch anh ngoài $8\text{ MHz}$, cấu hình PLL tạo ra $\text{SYSCLK} = 168\text{ MHz}$, bộ chia $\text{AHB PRESC} = /1 \rightarrow \text{HCLK} = 168\text{ MHz}$, và $\text{APB1 PRESC} = /4 \rightarrow f_{\text{PCLK1}} = 42\text{ MHz}$.

#### 1. Thanh ghi điều khiển tần số `I2C_CR2`
Trường `FREQ[5:0]` xác định tần số xung nhịp bus APB1 tính theo MHz:
$$\text{FREQ}[5:0] = 42 \quad (\text{giá trị thập phân } 42 = \text{0x2A})$$

#### 2. Thanh ghi cấu hình tốc độ xung nhịp `I2C_CCR`
Ở chế độ Standard Mode ($f_{\text{SCL}} = 100\text{ kHz}$), chu kỳ xung nhịp là:
$$T_{\text{SCL}} = \frac{1}{100\text{ kHz}} = 10\ \mu\text{s}$$
Tiêu chuẩn I2C quy định tỷ lệ chia đôi đối xứng: $T_{\text{high}} = T_{\text{low}} = 5\ \mu\text{s}$.
Công thức tính giá trị nạp vào `CCR` (với bit `F/S = 0` - Standard Mode):
$$T_{\text{high}} = \text{CCR} \times T_{\text{PCLK1}} \implies \text{CCR} = \frac{T_{\text{high}}}{T_{\text{PCLK1}}} = \frac{5\ \mu\text{s}}{\frac{1}{42\text{ MHz}}} = 5 \times 10^{-6} \times 42 \times 10^{6} = 210$$
Kiểm tra điều kiện: $\text{CCR} = 210 \ge 4$ (Thỏa mãn yêu cầu RM0090).

#### 3. Thanh ghi thời gian tăng sườn xung `I2C_TRISE`
Thời gian sườn lên tối đa cho phép trong Standard Mode theo đặc tả I2C là $t_{r(\max)} = 1000\text{ ns}$.
Công thức tính toán:
$$\text{TRISE} = \frac{t_{r(\max)}}{T_{\text{PCLK1}}} + 1 = (1000\text{ ns} \times 42\text{ MHz}) + 1 = (10^{-6} \times 42 \times 10^{6}) + 1 = 42 + 1 = 43$$

### 2.2 Bản đồ thanh ghi IC thời gian thực DS3231

IC DS3231 giao tiếp qua bus I2C với địa chỉ 7-bit cố định là `0x68` (nhị phân `1101 000b`).
Khi truyền qua hàm HAL, địa chỉ 8-bit là `(0x68 << 1) = 0xD0` cho tác vụ Ghi và `0xD1` cho tác vụ Đọc.

###### Bảng 14A.1: Bản đồ các thanh ghi chính trên vi mạch DS3231
| Địa chỉ Hex | Tên thanh ghi | Dải giá trị (BCD) | Cấu trúc bit và Định dạng dữ liệu |
| :---: | :--- | :---: | :--- |
| `0x00` | Seconds (Giây) | `00 - 59` | Bit [6:4]: Hàng chục (0-5), Bit [3:0]: Hàng đơn vị (0-9) |
| `0x01` | Minutes (Phút) | `00 - 59` | Bit [6:4]: Hàng chục (0-5), Bit [3:0]: Hàng đơn vị (0-9) |
| `0x02` | Hours (Giờ) | `00 - 23` | Bit 6: Chọn chế độ 12/24h (0 = 24h), Bit [5:4]: Hàng chục, Bit [3:0]: Hàng đơn vị |
| `0x03` | Day (Thứ trong tuần) | `01 - 07` | Bit [2:0]: Thứ trong tuần (1 = Chủ nhật, 2 = Thứ hai, ..., 7 = Thứ bảy) |
| `0x04` | Date (Ngày trong tháng) | `01 - 31` | Bit [5:4]: Hàng chục (0-3), Bit [3:0]: Hàng đơn vị (0-9) |
| `0x05` | Month/Century | `01 - 12` | Bit 7: Thế kỷ Century, Bit 4: Hàng chục (0-1), Bit [3:0]: Hàng đơn vị (0-9) |
| `0x06` | Year (Năm) | `00 - 99` | Bit [7:4]: Hàng chục (0-9), Bit [3:0]: Hàng đơn vị (0-9) |
| `0x11` | Temp MSB | Phần nguyên | Số nguyên có dấu bù hai biểu diễn phần nguyên của nhiệt độ (°C) |
| `0x12` | Temp LSB | Phần thập phân | Bit [7:6]: Phần thập phân (bước $0.25^\circ\text{C}$), Bit [5:0]: Luôn bằng 0 |

### 2.3 Thuật toán giải phóng bus bị kẹt (Bus Recovery 9-Clock Pulse)

Hiện tượng kẹt bus (Bus Lock-up) xảy ra khi STM32 bị reset đột ngột giữa chừng lúc DS3231 đang kéo đường SDA xuống mức 0 để gửi bit dữ liệu. Sau khi STM32 khởi động lại, DS3231 vẫn đang chờ xung nhịp SCL để truyền nốt bit. Master không thể phát điều kiện START mới vì đường SDA bị giữ chặt ở mức 0.

```
       Chuỗi 9 xung nhịp SCL ép Slave nhả đường SDA
       ___     _   _   _   _   _   _   _   _   _       _____
SCL:      \___/ \_/ \_/ \_/ \_/ \_/ \_/ \_/ \_/ \_____/
               1   2   3   4   5   6   7   8   9   STOP
                                              ___
SDA:   _______(Slave giữ mức Thấp)___________/   \__________
                                            (Nhả)
```

Quy trình xử lý khôi phục bus:
1. Tắt ngoại vi I2C (`I2C_CR1_PE = 0`).
2. Tạm chuyển cấu hình chân SCL (`PB8`) sang ngõ ra GPIO Push-Pull, chân SDA (`PB9`) sang ngõ vào GPIO Input Floating.
3. Kiểm tra đường SDA: Nếu SDA đang ở mức Thấp ($0\text{V}$):
   - Tạo vòng lặp tối đa 9 lần: Kéo SCL xuống Thấp ($5\ \mu\text{s}$) $\rightarrow$ Kéo SCL lên Cao ($5\ \mu\text{s}$).
   - Đọc chân SDA. Nếu SDA đã lên mức 1 $\rightarrow$ Slave đã giải phóng đường dây, thoát vòng lặp ngay.
4. Phát điều kiện STOP nhân tạo bằng GPIO: Kéo SDA xuống Thấp khi SCL Thấp $\rightarrow$ Đưa SCL lên Cao $\rightarrow$ Đưa SDA lên Cao.
5. Cấu hình lại chân `PB8`, `PB9` sang Alternate Function Open-Drain (AF4) và bật lại ngoại vi I2C.

---

## 3. SƠ ĐỒ ĐẤU NỐI PHẦN CỨNG KIT STM32F407VET6

###### Bảng 14A.2: Bảng phân công chân kết nối Kit F4VE và Module RTC DS3231
| Tên tín hiệu | Chân STM32F407 | Chân Module DS3231 | Chức năng phần cứng | Ghi chú an toàn |
| :--- | :---: | :---: | :--- | :--- |
| **I2C1_SCL** | `PB8` | **SCL** | Đường xung nhịp nối tiếp (Serial Clock) | Alternate Function AF4, Open-Drain |
| **I2C1_SDA** | `PB9` | **SDA** | Đường dữ liệu hai chiều (Serial Data) | Alternate Function AF4, Open-Drain |
| **VCC** | `3V3` | **VCC** | Nguồn cấp điện áp $3.3\text{V}$ | Lấy từ chân 3V3 của bo mạch F4VE |
| **GND** | `GND` | **GND** | Mass chung hệ thống | Bắt buộc nối chung Mass |
| **USART1_TX**| `PA9` | RX (USB-TTL) | Cổng xuất dữ liệu Log lên máy tính | Tốc độ $115200\text{ bps}$, 8N1 |
| **USART1_RX**| `PA10`| TX (USB-TTL) | Nhận lệnh cấu hình thời gian | Cắm cáp USB-TTL nối máy tính |
| **LED D1** | `PA6` | Onboard LED | Báo trạng thái truyền nhận I2C | Active-LOW (0V = Sáng) |
| **KEY K0** | `PE4` | Onboard KEY | Nhấn để kích hoạt quét Bus / Reset RTC | Active-LOW (Kéo trở lên Pull-up) |

```
  +-------------------+                      +-------------------+
  |   STM32F407VET6   |                      |   Module DS3231   |
  |                   |                      |                   |
  |     PB8 (SCL) ----+----------------------+----> SCL          |
  |     PB9 (SDA) ----+----------------------+<---> SDA          |
  |          3.3V ----+----------------------+----> VCC          |
  |           GND ----+----------------------+----> GND          |
  |                   |                      +-------------------+
  |      PA9 (TX) ----+----> RX (USB-TTL)
  |     PA10 (RX) ----+<---- TX (USB-TTL)    (Theo dõi Serial Terminal 115200 bps)
  +-------------------+
```

---

## 4. HIỆN THỰC MÃ NGUỒN BARE-METAL CMSIS

### 4.1 Hàm khởi tạo và các hàm cơ bản I2C1 Bare-metal

```c
#include "stm32f4xx.h"
#include <stdio.h>

#define DS3231_ADDR 0x68

/* 1. Hàm tạo trễ thô micro-giây phục vụ Bus Recovery */
static void Delay_us(uint32_t us) {
    uint32_t count = us * (168000000 / 4000000);
    while (count--) {
        __NOP();
    }
}

/* 2. Hàm khôi phục bus I2C khi chân SDA bị treo ở mức Thấp */
void I2C1_Bus_Recovery_Baremetal(void) {
    /* Cấp clock cho GPIOB */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;

    /* Tắt ngoại vi I2C1 */
    I2C1->CR1 &= ~I2C_CR1_PE;

    /* Cấu hình PB8 (SCL) là Output Open-Drain, PB9 (SDA) là Input Floating */
    GPIOB->MODER &= ~((3U << (8 * 2)) | (3U << (9 * 2)));
    GPIOB->MODER |= (1U << (8 * 2));   /* PB8: General purpose output mode */
    GPIOB->OTYPER |= (1U << 8);        /* PB8: Open-drain */
    GPIOB->PUPDR |= (1U << (8 * 2)) | (1U << (9 * 2)); /* Pull-up cả 2 chân */

    /* Kiểm tra nếu SDA đang bị kéo xuống 0 thì phát 9 xung SCL */
    if (!(GPIOB->IDR & (1U << 9))) {
        for (int i = 0; i < 9; i++) {
            GPIOB->BSRR = (1U << (8 + 16)); /* SCL = Low */
            Delay_us(5);
            GPIOB->BSRR = (1U << 8);        /* SCL = High */
            Delay_us(5);
            if (GPIOB->IDR & (1U << 9)) {
                break; /* SDA đã được thả tự do lên mức Cao */
            }
        }
        /* Phát điều kiện STOP bằng phần mềm */
        GPIOB->MODER |= (1U << (9 * 2)); /* PB9 sang Output Open-drain */
        GPIOB->OTYPER |= (1U << 9);
        GPIOB->BSRR = (1U << (9 + 16));  /* SDA = Low */
        Delay_us(5);
        GPIOB->BSRR = (1U << 8);         /* SCL = High */
        Delay_us(5);
        GPIOB->BSRR = (1U << 9);         /* SDA = High -> STOP condition */
        Delay_us(5);
    }
}

/* 3. Hàm khởi tạo ngoại vi I2C1 Bare-metal ở tốc độ 100 kHz */
void I2C1_Baremetal_Init(void) {
    /* Khôi phục bus vật lý trước khi cấp clock */
    I2C1_Bus_Recovery_Baremetal();

    /* Bật xung nhịp cho GPIOB và I2C1 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    RCC->APB1ENR |= RCC_APB1ENR_I2C1EN;

    /* Cấu hình PB8, PB9 ở chế độ Alternate Function AF4, Open-Drain */
    GPIOB->MODER &= ~((3U << (8 * 2)) | (3U << (9 * 2)));
    GPIOB->MODER |= (2U << (8 * 2)) | (2U << (9 * 2)); /* Alternate Function */
    GPIOB->OTYPER |= (1U << 8) | (1U << 9);             /* Open-Drain */
    GPIOB->OSPEEDR |= (3U << (8 * 2)) | (3U << (9 * 2));/* High Speed */
    GPIOB->PUPDR |= (1U << (8 * 2)) | (1U << (9 * 2));   /* Pull-Up */

    /* Chọn AF4 cho PB8 và PB9 trong AFRH */
    GPIOB->AFR[1] &= ~((0xFU << ((8 - 8) * 4)) | (0xFU << ((9 - 8) * 4)));
    GPIOB->AFR[1] |= (4U << ((8 - 8) * 4)) | (4U << ((9 - 8) * 4));

    /* Reset mềm module I2C1 */
    I2C1->CR1 |= I2C_CR1_SWRST;
    I2C1->CR1 &= ~I2C_CR1_SWRST;

    /* Cấu hình tần số ngoại vi: APB1 = 42 MHz */
    I2C1->CR2 = 42;

    /* Cấu hình tốc độ Standard 100 kHz: CCR = 210, TRISE = 43 */
    I2C1->CCR = 210;
    I2C1->TRISE = 43;

    /* Kích hoạt ngoại vi I2C1 */
    I2C1->CR1 |= I2C_CR1_PE;
}

/* 4. Các hàm thao tác khung truyền I2C Bare-metal có cơ chế Timeout */
int I2C1_Start(void) {
    uint32_t timeout = 100000;
    I2C1->CR1 |= I2C_CR1_START;
    while (!(I2C1->SR1 & I2C_SR1_SB)) {
        if (--timeout == 0) return -1; /* Lỗi Timeout START */
    }
    return 0;
}

void I2C1_Stop(void) {
    I2C1->CR1 |= I2C_CR1_STOP;
}

int I2C1_SendAddress(uint8_t address, uint8_t is_read) {
    uint32_t timeout = 100000;
    I2C1->DR = (uint8_t)((address << 1) | (is_read ? 1 : 0));
    while (!(I2C1->SR1 & I2C_SR1_ADDR)) {
        if (I2C1->SR1 & I2C_SR1_AF) {
            I2C1->SR1 &= ~I2C_SR1_AF; /* Xóa cờ ACK Failure */
            I2C1_Stop();
            return -2; /* NACK nhận diện */
        }
        if (--timeout == 0) return -1;
    }
    /* Đọc SR1 và SR2 để xóa cờ ADDR */
    (void)I2C1->SR1;
    (void)I2C1->SR2;
    return 0;
}

int I2C1_WriteData(uint8_t data) {
    uint32_t timeout = 100000;
    while (!(I2C1->SR1 & I2C_SR1_TXE)) {
        if (--timeout == 0) return -1;
    }
    I2C1->DR = data;
    while (!(I2C1->SR1 & I2C_SR1_BTF)) {
        if (--timeout == 0) return -1;
    }
    return 0;
}

uint8_t I2C1_ReadData_Ack(void) {
    I2C1->CR1 |= I2C_CR1_ACK;
    while (!(I2C1->SR1 & I2C_SR1_RXNE));
    return (uint8_t)I2C1->DR;
}

uint8_t I2C1_ReadData_Nack(void) {
    I2C1->CR1 &= ~I2C_CR1_ACK;
    while (!(I2C1->SR1 & I2C_SR1_RXNE));
    return (uint8_t)I2C1->DR;
}
```

### 4.2 Lập trình đọc dữ liệu RTC DS3231 Bare-metal

```c
typedef struct {
    uint8_t seconds;
    uint8_t minutes;
    uint8_t hours;
    uint8_t day;
    uint8_t date;
    uint8_t month;
    uint8_t year;
    float   temperature;
} RTC_DateTime_t;

/* Hàm chuyển đổi BCD sang Decimal */
static uint8_t BCD2DEC(uint8_t bcd) {
    return (uint8_t)(((bcd >> 4) * 10) + (bcd & 0x0F));
}

/* Hàm chuyển đổi Decimal sang BCD */
static uint8_t DEC2BCD(uint8_t dec) {
    return (uint8_t)(((dec / 10) << 4) | (dec % 10));
}

/* Hàm đọc thời gian và nhiệt độ hoàn chỉnh từ DS3231 */
int DS3231_ReadDateTime_Baremetal(RTC_DateTime_t *dt) {
    if (I2C1_Start() != 0) return -1;
    if (I2C1_SendAddress(DS3231_ADDR, 0) != 0) return -2; /* Ghi địa chỉ thanh ghi 0x00 */
    if (I2C1_WriteData(0x00) != 0) return -3;

    /* Repeated START để chuyển sang chế độ Đọc */
    if (I2C1_Start() != 0) return -4;
    if (I2C1_SendAddress(DS3231_ADDR, 1) != 0) return -5;

    dt->seconds = BCD2DEC(I2C1_ReadData_Ack() & 0x7F);
    dt->minutes = BCD2DEC(I2C1_ReadData_Ack() & 0x7F);
    dt->hours   = BCD2DEC(I2C1_ReadData_Ack() & 0x3F); /* Chế độ 24 giờ */
    dt->day     = BCD2DEC(I2C1_ReadData_Ack() & 0x07);
    dt->date    = BCD2DEC(I2C1_ReadData_Ack() & 0x3F);
    dt->month   = BCD2DEC(I2C1_ReadData_Ack() & 0x1F);
    dt->year    = BCD2DEC(I2C1_ReadData_Nack());       /* Byte cuối phát NACK */
    I2C1_Stop();

    /* Đọc thêm nhiệt độ nội vi (thanh ghi 0x11 và 0x12) */
    if (I2C1_Start() == 0 && I2C1_SendAddress(DS3231_ADDR, 0) == 0) {
        I2C1_WriteData(0x11);
        if (I2C1_Start() == 0 && I2C1_SendAddress(DS3231_ADDR, 1) == 0) {
            int8_t temp_msb = (int8_t)I2C1_ReadData_Ack();
            uint8_t temp_lsb = I2C1_ReadData_Nack();
            I2C1_Stop();
            dt->temperature = (float)temp_msb + ((temp_lsb >> 6) * 0.25f);
        }
    }
    return 0;
}
```

---

## 5. HIỆN THỰC MÃ NGUỒN STM32CUBE HAL

```c
#include "stm32f4xx_hal.h"
#include <stdio.h>

extern I2C_HandleTypeDef hi2c1;
extern UART_HandleTypeDef huart1;

#define DS3231_I2C_ADDR (0x68 << 1)

/* 1. Hàm quét địa chỉ toàn bộ thiết bị I2C có trên Bus */
void I2C_Scan_Devices_HAL(void) {
    char log_buf[64];
    uint8_t devices_found = 0;
    HAL_UART_Transmit(&huart1, (uint8_t*)"\r\n--- SCANNING I2C BUS (100 kHz) ---\r\n", 38, 100);

    for (uint16_t addr = 0x08; addr <= 0x77; addr++) {
        /* Gửi xung thử kiểm tra phản hồi ACK trong 5ms */
        if (HAL_I2C_IsDeviceReady(&hi2c1, (uint16_t)(addr << 1), 2, 5) == HAL_OK) {
            snprintf(log_buf, sizeof(log_buf), " -> Tim thay thiet bi tai dia chi 7-bit: 0x%02X\r\n", addr);
            HAL_UART_Transmit(&huart1, (uint8_t*)log_buf, strlen(log_buf), 100);
            devices_found++;
        }
    }

    if (devices_found == 0) {
        HAL_UART_Transmit(&huart1, (uint8_t*)" [!] Khong tim thay thiet bi nao tren Bus!\r\n", 44, 100);
    } else {
        snprintf(log_buf, sizeof(log_buf), " Tong cong phat hien: %d thiet bi.\r\n", devices_found);
        HAL_UART_Transmit(&huart1, (uint8_t*)log_buf, strlen(log_buf), 100);
    }
}

/* 2. Cài đặt thời gian cho DS3231 qua hàm HAL_I2C_Mem_Write */
HAL_StatusTypeDef DS3231_SetTime_HAL(uint8_t hour, uint8_t min, uint8_t sec, 
                                     uint8_t day, uint8_t date, uint8_t month, uint8_t year) {
    uint8_t tx_buf[7];
    tx_buf[0] = ((sec / 10) << 4) | (sec % 10);
    tx_buf[1] = ((min / 10) << 4) | (min % 10);
    tx_buf[2] = ((hour / 10) << 4) | (hour % 10); /* Chế độ 24h */
    tx_buf[3] = day & 0x07;
    tx_buf[4] = ((date / 10) << 4) | (date % 10);
    tx_buf[5] = ((month / 10) << 4) | (month % 10);
    tx_buf[6] = ((year / 10) << 4) | (year % 10);

    return HAL_I2C_Mem_Write(&hi2c1, DS3231_I2C_ADDR, 0x00, I2C_MEMADD_SIZE_8BIT, tx_buf, 7, 100);
}

/* 3. Đọc dữ liệu thời gian và nhiệt độ qua hàm HAL_I2C_Mem_Read */
HAL_StatusTypeDef DS3231_GetDateTime_HAL(RTC_DateTime_t *dt) {
    uint8_t rx_buf[7];
    uint8_t temp_buf[2];

    /* Đọc một chùm 7 byte từ thanh ghi 0x00 */
    HAL_StatusTypeDef status = HAL_I2C_Mem_Read(&hi2c1, DS3231_I2C_ADDR, 0x00, 
                                                I2C_MEMADD_SIZE_8BIT, rx_buf, 7, 100);
    if (status != HAL_OK) return status;

    dt->seconds = (((rx_buf[0] >> 4) & 0x07) * 10) + (rx_buf[0] & 0x0F);
    dt->minutes = (((rx_buf[1] >> 4) & 0x07) * 10) + (rx_buf[1] & 0x0F);
    dt->hours   = (((rx_buf[2] >> 4) & 0x03) * 10) + (rx_buf[2] & 0x0F);
    dt->day     = rx_buf[3] & 0x07;
    dt->date    = (((rx_buf[4] >> 4) & 0x03) * 10) + (rx_buf[4] & 0x0F);
    dt->month   = (((rx_buf[5] >> 4) & 0x01) * 10) + (rx_buf[5] & 0x0F);
    dt->year    = ((rx_buf[6] >> 4) * 10) + (rx_buf[6] & 0x0F);

    /* Đọc nhiệt độ từ thanh ghi 0x11 (2 bytes) */
    if (HAL_I2C_Mem_Read(&hi2c1, DS3231_I2C_ADDR, 0x11, I2C_MEMADD_SIZE_8BIT, temp_buf, 2, 50) == HAL_OK) {
        int8_t msb = (int8_t)temp_buf[0];
        dt->temperature = (float)msb + ((temp_buf[1] >> 6) * 0.25f);
    }
    return HAL_OK;
}
```

---

## 6. QUY TRÌNH THỰC HÀNH VÀ KIỂM CHỨNG KẾT QUẢ

### 6.1 Các bước tiến hành thí nghiệm

1. **Bước 1: Kết nối dây:** Đấu nối các chân `PB8`, `PB9`, `3V3`, `GND` của Kit F4VE tới Module DS3231 theo đúng Bảng 14A.2. Cắm cáp USB-TTL nối `PA9`/`PA10` vào máy tính.
2. **Bước 2: Nạp code và mở Terminal:** Mở phần mềm Serial Terminal (Hercules / TeraTerm / PuTTY) ở tham số $115200\text{ bps}$, 8-N-1.
3. **Bước 3: Kiểm tra quét Bus I2C:** Nhấn nút Reset trên kit F4VE. Quan sát dòng thông báo quét địa chỉ I2C. Thiết bị DS3231 phải được phát hiện tại địa chỉ `0x68`. (Nếu module tích hợp thêm EEPROM AT24C32, địa chỉ `0x57` cũng sẽ xuất hiện).
4. **Bước 4: Theo dõi thời gian thực:** Cứ sau mỗi giây, vi điều khiển đọc dữ liệu từ DS3231 và in chuỗi định dạng thời gian và nhiệt độ lên màn hình. Đèn LED D1 (`PA6`) nhấp nháy nhịp nhàng.
5. **Bước 5: Thí nghiệm ngắt nguồn và mô phỏng lỗi treo Bus:**
   - Dùng dây cắm chạm tắt đường SDA (`PB9`) xuống mass GND trong 1 giây để giả lập hiện tượng kẹt bus.
   - Quan sát hàm khôi phục bus tự động kích hoạt, xuất log `[RECOVERY] Phat 9 xung SCL giai phong bus thanh cong` và hệ thống tiếp tục đọc giờ bình thường mà không bị treo vĩnh viễn.

### 6.2 Dữ liệu đầu ra mẫu trên Serial Terminal

```text
======================================================
   BÀI THỰC HÀNH LAB 14A: GIAO TIẾP I2C & RTC DS3231
   Sinh viên thực hiện: .............................
======================================================
[INFO] Khoi tao he thong: SYSCLK = 168 MHz, APB1 = 42 MHz
[INFO] I2C1 Standard Mode (100 kHz): CCR = 210, TRISE = 43

--- SCANNING I2C BUS (100 kHz) ---
 -> Tim thay thiet bi tai dia chi 7-bit: 0x57 (EEPROM AT24C32)
 -> Tim thay thiet bi tai dia chi 7-bit: 0x68 (RTC DS3231)
 Tong cong phat hien: 2 thiet bi.

[RTC] Khoi tao thoi gian mac dinh thanh cong: 2026-10-19 16:30:00
[LOG 0001] 2026-10-19 16:30:01 (Thu Hai) | Nhiet do: 28.50 C | Bus: OK
[LOG 0002] 2026-10-19 16:30:02 (Thu Hai) | Nhiet do: 28.50 C | Bus: OK
[LOG 0003] 2026-10-19 16:30:03 (Thu Hai) | Nhiet do: 28.50 C | Bus: OK
[WARNING] Phat hien loi giao tiep I2C! Trang thai: HAL_BUSY
[RECOVERY] Kich hoat phat 9 xung SCL tren PB8...
[RECOVERY] Slave da nha duong SDA ve muc 1 sau xung thu 3!
[RECOVERY] Phat STOP condition thanh cong. Tai khoi tao I2C1.
[LOG 0004] 2026-10-19 16:30:04 (Thu Hai) | Nhiet do: 28.50 C | Bus: RECOVERED
```

---

## 7. CHẨN ĐOÁN VÀ XỬ LÝ LỖI THƯỜNG GẶP

###### Bảng 14A.3: Bảng chẩn đoán và khắc phục sự cố Lab 14A
| STT | Hiện tượng lỗi | Nguyên nhân gốc rễ | Biện pháp khắc phục |
| :---: | :--- | :--- | :--- |
| **1** | Quét bus I2C không tìm thấy bất kỳ thiết bị nào | Quên cấp nguồn 3.3V/GND, hoặc nối chéo chân SDA/SCL, hoặc module thiếu điện trở kéo lên Pull-up | Dùng đồng hồ VOM đo điện áp trên cả 2 chân SCL/SDA khi rảnh rỗi phải đạt xấp xỉ $3.3\text{V}$. Kiểm tra lại sơ đồ chân PB8/PB9. |
| **2** | Hàm `HAL_I2C_Mem_Read` luôn trả về `HAL_ERROR` | Truyền địa chỉ 7-bit `0x68` trực tiếp mà không dịch trái 1 bit (`0x68 << 1 = 0xD0`) | Luôn nhân đôi địa chỉ hoặc dùng toán tử dịch bit `(DEV_ADDR << 1)` khi gọi các hàm API của STM32Cube HAL. |
| **3** | Đọc thời gian ra các số kỳ dị (như Giây = 89, Phút = 75) | Đọc trực tiếp byte BCD mà quên giải mã sang hệ thập phân Decimal | Áp dụng công thức giải mã: `dec = ((bcd >> 4) * 10) + (bcd & 0x0F)`. |
| **4** | Hệ thống bị treo vĩnh viễn ở cờ `BUSY` sau khi nạp code | Vi điều khiển bị reset giữa chùm truyền làm cờ `I2C_SR2_BUSY` bị khóa | Gọi hàm `I2C1_Bus_Recovery_Baremetal()` trước khi cấp clock và cấu hình thanh ghi I2C1. |
| **5** | Nhiệt độ đọc về luôn bằng 0.00°C | Thanh ghi nhiệt độ của DS3231 nằm ở địa chỉ `0x11` và `0x12`, cập nhật mỗi 64 giây | Kiểm tra hàm đọc thanh ghi `0x11`, kết hợp byte MSB và 2 bit cao của byte LSB (`temp_lsb >> 6`) nhân với $0.25^\circ\text{C}$. |

---

## 8. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ THỰC HÀNH (RUBRIC)

###### Bảng 14A.4: Rubric chấm điểm bài thực hành Lab 14A
| Tiêu chí | Trọng số | Mức Đạt (5.0 - 6.9) | Mức Khá (7.0 - 8.4) | Mức Xuất sắc (8.5 - 10.0) |
| :--- | :---: | :--- | :--- | :--- |
| **Đấu nối phần cứng & Cấu hình** | 20% | Nối đúng dây, chạy được ví dụ mẫu, còn nhầm lẫn địa chỉ | Nối dây gọn gàng, tính đúng CCR và TRISE trên giấy | Nối dây hoàn hảo, đo kiểm xung 100 kHz trên máy hiện sóng đạt chuẩn |
| **Lập trình I2C Bare-metal** | 30% | Hiểu được cờ START, còn phụ thuộc mã mẫu | Tự viết được quy trình đọc ghi thanh ghi có xử lý timeout | Tự hiện thực hóa thành công module Bare-metal độc lập không lỗi cờ ADDR |
| **Lập trình ứng dụng DS3231 HAL** | 30% | Chạy được hàm đọc giờ cơ bản | Đọc và giải mã đầy đủ ngày giờ, thứ và nhiệt độ | Đóng gói thành thư viện chuẩn, hỗ trợ cài đặt giờ qua phím bấm hoặc UART |
| **Xử lý sự cố Bus Recovery** | 20% | Nắm được nguyên lý 9 xung | Viết được hàm phát xung bằng GPIO khi SDA kẹt | Tự động hóa hoàn toàn cơ chế tự cứu bus khi có ngoại lực ngắt kết nối |

---

## 9. CÂU HỎI VÀ BÀI TẬP MỞ RỘNG

1. **Bài tập 1:** Nâng cấp chương trình cho phép người dùng nhập chuỗi ký tự qua cổng Serial Terminal theo cú pháp `SET:2026-10-19 16:45:00` để cập nhật lại thời gian cho chip DS3231.
2. **Bài tập 2:** Module DS3231 thường gắn kèm chip nhớ EEPROM AT24C32 (địa chỉ `0x57`). Hãy viết hàm lưu trữ nhiệt độ đo được mỗi phút một lần vào EEPROM và cho phép đọc lại lịch sử 60 phút gần nhất.
3. **Bài tập 3:** Khảo sát sự khác biệt khi chuyển ngoại vi I2C1 từ Standard Mode ($100\text{ kHz}$) sang Fast Mode ($400\text{ kHz}$): Tính toán lại thông số `CCR` và `TRISE` với `DUTY = 0` và đo lại dạng sóng trên máy hiện sóng.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 14 - Giao tiếp I2C|📖 Lý thuyết Chương 14]] | [[Lab 13A - Luu tru cau hinh thiet bi vao bo nho Flash noi vi STM32F4|← Lab 13A (Flash Lưu trữ)]] | [[Lab 15A - Giao tiep SPI doc Flash W25Qxx va Quet LED MAX7219|Bài tiếp: Lab 15A (SPI Flash & LED) →]]
