> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 16 - Giao tiếp 1-Wire|📖 Lý thuyết Chương 16]] | [[Lab 15A - Giao tiep SPI doc Flash W25Qxx va Quet LED MAX7219|← Lab 15A (SPI Flash & LED)]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]]

---

# Bài Thực hành Lab 16A: Giao tiếp Chuẩn 1-Wire và Cảm biến Nhiệt độ Số DS18B20 — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát và làm chủ chuẩn truyền thông nối tiếp đơn tuyến **1-Wire (Dallas/Maxim)** trên vi điều khiển STM32F407VET6 kết nối với cảm biến nhiệt độ số công nghiệp **DS18B20**:
> 1. **Kỹ thuật điều khiển Bus 1-Wire bằng Bit-Banging chính xác:** Sử dụng một chân GPIO duy nhất (**PB0**) cấu hình ở chế độ ngõ ra cực máng hở (Open-Drain) kết hợp điện trở kéo lên ngoài $4.7\text{ k}\Omega$; kết hợp bộ định thời cơ bản **TIM6 tạo trễ vi sai chuẩn xác $1\ \mu\text{s}/\text{tick}$** trên nền xung nhịp hệ thống 168 MHz.
> 2. **Bảo toàn thời gian thực tế bằng khóa ngắt vi sai:** Ứng dụng thanh ghi mặt nạ ngắt `PRIMASK` (`__get_PRIMASK()`, `__disable_irq()`, `__set_PRIMASK()`) để bảo vệ các khe thời gian nhạy cảm (Time Slots $15\ \mu\text{s}$) không bị trôi do ngắt hệ thống chen ngang.
> 3. **Giải mã bộ nhớ nháp Scratchpad 9 byte và Kiểm tra toàn vẹn CRC8:** Hiện thực thuật toán mã dư thừa tuần hoàn Dallas/Maxim ($x^8 + x^5 + x^4 + 1$) loại bỏ 100% dữ liệu nhiễu đường truyền; chuyển đổi giá trị bù hai 16-bit sang nhiệt độ độ C với độ phân giải $0.0625^\circ\text{C}$ (12-bit).
> 4. **Giám sát cảnh báo và Xuất dữ liệu thời gian thực:** Truyền dữ liệu nhiệt độ và mã ROM 64-bit qua cổng `USART1` ($115200\text{ bps}$, 8N1) lên máy tính; điều khiển đèn LED D1 (`PA6`) cảnh báo quá nhiệt với trễ trễ Hysteresis.
> 
> Triển khai bài toán đồng bộ qua hai phương pháp: **Bare-metal CMSIS** (thao tác trực tiếp thanh ghi `GPIOB_BSRR`, `GPIOB_IDR`, `TIM6_PSC`, `TIM6_CNT`) và **Thư viện chuẩn STM32Cube HAL** (`HAL_GPIO_WritePin`, `HAL_GPIO_ReadPin`, `HAL_TIM_Base_Start`).

**Liên kết lý thuyết:** Chương 16: Giao tiếp 1-Wire và Cảm biến nhiệt độ DS18B20 (Mục 16.2, 16.4, 16.6 & 16.8)

---

## 1. MỤC TIÊU BÀI LAB

Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
1. **Phân tích bản chất vật lý của Bus 1-Wire:** Hiểu rõ cấu trúc bus 1 dây hai chiều (DQ) cực máng hở Open-Drain kết hợp điện trở kéo lên $4.7\text{ k}\Omega$, phân biệt giữa chế độ cấp nguồn ngoài độc lập (3 dây) và nguồn ký sinh Parasitic Power (2 dây).
2. **Cấu hình bộ định thời cơ bản TIM6 làm Time-Base micro-giây:** Tính toán giá trị nạp vào bộ chia tần `TIM6->PSC` từ xung Timer $84\text{ MHz}$ trên bus APB1 để tạo bộ đếm thời gian thực $1\ \mu\text{s}/\text{tick}$.
3. **Hiện thực hóa chuẩn xác 4 loại khe thời gian 1-Wire:** Tạo xung Reset ($\ge 480\ \mu\text{s}$), phát hiện xung nhận diện Presence ($60 - 240\ \mu\text{s}$), khe ghi bit 1 ($1 - 15\ \mu\text{s}$), khe ghi bit 0 ($60 - 120\ \mu\text{s}$) và khe đọc bit (lấy mẫu tại thời điểm $12 - 15\ \mu\text{s}$).
4. **Hiểu và ứng dụng cơ chế khóa ngắt nguyên tử:** Giải thích lý do bắt buộc phải khóa ngắt tạm thời trong từng khe thời gian ngắn và khôi phục lại trạng thái ngắt cũ để bảo toàn tính toàn vẹn của hệ điều hành hoặc các tác vụ đa nhiệm.
5. **Thành thạo thuật toán tính mã kiểm tra CRC8 Dallas:** Viết hàm kiểm tra tính toàn vẹn của 9 byte dữ liệu Scratchpad DS18B20 theo đa thức sinh $G(x) = x^8 + x^5 + x^4 + 1$.
6. **Lập trình đọc nhiệt độ hoàn chỉnh:** Xử lý đầy đủ chu trình: Reset $\rightarrow$ Skip ROM (`0xCC`) $\rightarrow$ Convert T (`0x44`) $\rightarrow$ Chờ chuyển đổi $\ge 750\text{ ms}$ $\rightarrow$ Reset $\rightarrow$ Skip ROM $\rightarrow$ Read Scratchpad (`0xBE`) $\rightarrow$ Tính toán nhiệt độ bù hai sang số thực float.
7. **Chẩn đoán các lỗi kinh điển của DS18B20:** Giải thích và xử lý triệt để hiện tượng cảm biến luôn trả về giá trị $85^\circ\text{C}$ (giá trị mặc định khi chưa kịp đo) hoặc $-127^\circ\text{C}$ (mất kết nối phần cứng).

---

## 2. CƠ SỞ LÝ THUYẾT VÀ TÍNH TOÁN THIẾT KẾ

### 2.1 Cấu hình bộ định thời TIM6 tạo trễ micro-giây chuẩn xác

Ngoại vi TIM6 là bộ định thời cơ bản (Basic Timer) 16-bit nằm trên bus APB1.
Tần số bus APB1 là $f_{\text{PCLK1}} = 42\text{ MHz}$. Vì bộ chia APB1 Prescaler là $/4$ (khác $/1$), khối nhân xung Timer nội bộ tự động nhân đôi tần số cấp cho các Timer trên APB1:
$$f_{\text{TIM-CLK}} = f_{\text{PCLK1}} \times 2 = 42\text{ MHz} \times 2 = 84\text{ MHz}$$
Để bộ đếm `TIM6->CNT` đếm tăng 1 đơn vị sau mỗi đúng $1\ \mu\text{s}$ (tần số đếm $1\text{ MHz}$), giá trị nạp vào thanh ghi Prescaler `TIM6->PSC` là:
$$\text{PSC} = \frac{f_{\text{TIM-CLK}}}{1\text{ MHz}} - 1 = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 84 - 1 = 83$$
Thanh ghi tự động nạp lại `TIM6->ARR` được đặt ở giá trị cực đại `0xFFFF` ($65535\ \mu\text{s}$).
Hàm tạo trễ `Delay_us(uint16_t us)` được hiện thực bằng cách xóa `TIM6->CNT = 0` và chờ vòng lặp `while (TIM6->CNT < us)`.

```
Xung nhịp Timer nội vi APB1 = 84 MHz
        +------------------+         +------------------+
84 MHz  |  TIM6 Prescaler  |  1 MHz  |   TIM6 Counter   |
------->|    PSC = 83      |-------->|   CNT (1 us/tick)|
        +------------------+         +------------------+
```

### 2.2 Các khe thời gian chuẩn 1-Wire (Timing Specifications)

###### Bảng 16A.1: Bảng thông số thời gian chuẩn của giao thức 1-Wire ở chế độ chuẩn (Standard Speed)
| Tên khe thời gian | Ký hiệu | Giá trị tối thiểu | Giá trị khuyến nghị | Giá trị tối đa | Thao tác của Master |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Xung Reset Thấp** | $t_ {\text{RSTL}}$ | $480\ \mu\text{s}$ | **$500\ \mu\text{s}$** | $960\ \mu\text{s}$ | Kéo chân DQ xuống mức Thấp ($0\text{V}$) |
| **Chờ xung Presence** | $t_ {\text{PDH}}$ | $15\ \mu\text{s}$ | **$30\ \mu\text{s}$** | $60\ \mu\text{s}$ | Thả DQ lên Cao và chờ Slave phản hồi |
| **Độ rộng Presence** | $t_ {\text{PDL}}$ | $60\ \mu\text{s}$ | **$120\ \mu\text{s}$**| $240\ \mu\text{s}$ | Slave giữ DQ ở mức Thấp báo có mặt |
| **Khe ghi bit 1** | $t_ {\text{LOW1}}$ | $1\ \mu\text{s}$ | **$3\ \mu\text{s}$** | $15\ \mu\text{s}$ | Kéo DQ xuống Thấp ngắn rồi thả nổi |
| **Khe ghi bit 0** | $t_ {\text{LOW0}}$ | $60\ \mu\text{s}$ | **$65\ \mu\text{s}$** | $120\ \mu\text{s}$ | Giữ DQ ở mức Thấp trong suốt chu kỳ |
| **Khe đọc (Lấy mẫu)** | $t_ {\text{RDV}}$ | $1\ \mu\text{s}$ | **$2\ \mu\text{s}$ kéo, lấy mẫu tại $12\ \mu\text{s}$** | $15\ \mu\text{s}$ | Kéo DQ xuống $2\ \mu\text{s}$, thả nổi, đọc trạng thái tại $12\ \mu\text{s}$ |
| **Thời gian hồi phục** | $t_ {\text{REC}}$ | $1\ \mu\text{s}$ | **$5\ \mu\text{s}$** | - | Thời gian thả DQ nghỉ giữa các khe |

```
Giản đồ xung Reset và Presence:
Master:  \____ Kéo Thấp (500 us) ____/
                                      \___ Thả nổi ___
Slave:   -----------------------------\__ Presence (120 us) __/------
                                         ^ Đọc mẫu Presence tại đây (~70 us)

Giản đồ khe ghi Bit 1:
Master:  \_ (3 us) _/---------------------------------------- (60 us)

Giản đồ khe ghi Bit 0:
Master:  \_________________ Kéo Thấp (65 us) ________________/-- (5 us)

Giản đồ khe đọc Bit (Read Slot):
Master:  \_ (2 us) _/-------------------------------------------------
Slave:   ...........[ Giữ 0 hoặc thả 1 ]......................
                             ^ Master đọc mẫu tại thời điểm 12 us
```

### 2.3 Cấu trúc bộ nhớ nháp Scratchpad DS18B20 và Công thức tính nhiệt độ

###### Bảng 16A.2: Cấu trúc 9 byte bộ nhớ nháp (Scratchpad) của DS18B20
| Byte thứ tự | Tên trường | Mô tả chi tiết | Giá trị mặc định sau Reset |
| :---: | :--- | :--- | :---: |
| **Byte 0** | **Temperature LSB** | 8 bit thấp của giá trị nhiệt độ | `0x50` ($85^\circ\text{C}$) |
| **Byte 1** | **Temperature MSB** | 8 bit cao của giá trị nhiệt độ (kèm dấu) | `0x05` ($85^\circ\text{C}$) |
| **Byte 2** | Th Register / User Byte 1 | Ngưỡng nhiệt độ cảnh báo cao (User EEPROM) | `0x4B` ($75^\circ\text{C}$) |
| **Byte 3** | Tl Register / User Byte 2 | Ngưỡng nhiệt độ cảnh báo thấp (User EEPROM)| `0x46` ($70^\circ\text{C}$) |
| **Byte 4** | Configuration Register | Cấu hình độ phân giải (Bit [6:5]: 9, 10, 11, 12-bit) | `0x7F` (12-bit) |
| **Byte 5** | Reserved | Dự trữ nội vi | `0xFF` |
| **Byte 6** | Reserved | Dự trữ nội vi | `0x0C` |
| **Byte 7** | Reserved | Dự trữ nội vi | `0x10` |
| **Byte 8** | **CRC** | Mã kiểm tra toàn vẹn CRC8 tính trên 8 byte đầu | Mã tính toán |

Giá trị thô 16-bit nhận được: `raw = (Byte1 << 8) | Byte0`.
Công thức chuyển đổi sang nhiệt độ thực tế độ C ở độ phân giải 12-bit (bước nhảy $0.0625^\circ\text{C}$):
$$T(^\circ\text{C}) = \frac{\text{raw}}{16.0} = \text{raw} \times 0.0625$$
Nếu bit 15 mang giá trị 1 (nhiệt độ âm), công thức bù hai trong số nguyên có dấu `int16_t` của ngôn ngữ C sẽ tự động xử lý chính xác giá trị số âm mà không cần tách riêng bit dấu.

---

## 3. SƠ ĐỒ ĐẤU NỐI PHẦN CỨNG KIT STM32F407VET6

###### Bảng 16A.3: Bảng phân công chân kết nối Kit F4VE và Cảm biến DS18B20
| Tên tín hiệu | Chân STM32F407 | Chân Cảm biến DS18B20 | Màu dây thông dụng | Chế độ cấu hình GPIO |
| :--- | :---: | :---: | :---: | :--- |
| **1-WIRE DQ**| `PB0` | **DQ / DATA** | Dây Vàng / Trắng | GPIO Output Open-Drain + Trở kéo lên $4.7\text{ k}\Omega$ |
| **VCC** | `3V3` | **VDD** | Dây Đỏ | Cấp nguồn $3.3\text{V}$ ổn định từ kit |
| **GND** | `GND` | **GND** | Dây Đen | Nối chung Mass toàn mạch |
| **USART1_TX**| `PA9` | RX (USB-TTL) | Dây Trắng / Xanh | Xuất log nhiệt độ lên Serial Terminal |
| **USART1_RX**| `PA10`| TX (USB-TTL) | Dây Xanh lá | Cổng nhận lệnh điều khiển |
| **LED D1** | `PA6` | Onboard LED | - | Bật sáng khi nhiệt độ vượt ngưỡng báo động |

```
                 +-------------------+
                 |   STM32F407VET6   |
                 |                   |
                 |          3.3V ----+----+----> VDD (Dây Đỏ)
                 |                   |    |
                 |                   |   [4.7k Pull-up]
                 |                   |    |
                 |     PB0 (DQ) -----+----+----> DQ  (Dây Vàng/Trắng)
                 |                   |
                 |           GND ----+---------> GND (Dây Đen)
                 |                   |
                 |      PA9 (TX) ----+---------> RX (USB-TTL Serial 115200)
                 |      PA6 (LED)----+---------> LED D1 Cảnh báo quá nhiệt
                 +-------------------+
```

> [!IMPORTANT] Bắt buộc có điện trở kéo lên Pull-up
> Giao tiếp 1-Wire là cấu hình cực máng hở (Open-Drain). Bắt buộc phải gắn một điện trở kéo lên $R_P = 4.7\text{ k}\Omega$ (trong khoảng $2.2\text{ k}\Omega \dots 4.7\text{ k}\Omega$) từ chân DQ (`PB0`) lên nguồn $3.3\text{V}$. Nếu thiếu điện trở này, đường dây sẽ bị kẹt vĩnh viễn ở mức 0 và hệ thống báo lỗi không tìm thấy cảm biến!

---

## 4. HIỆN THỰC MÃ NGUỒN BARE-METAL CMSIS

### 4.1 Khởi tạo TIM6 và Lớp vật lý 1-Wire trên chân PB0

```c
#include "stm32f4xx.h"
#include <stdio.h>
#include <string.h>

/* 1. Khởi tạo TIM6 tạo trễ 1 micro-giây chuẩn xác */
void TIM6_Microsecond_Init(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN; /* Cấp clock cho TIM6 */

    /* Xung nhịp Timer trên APB1 = 84 MHz
     * PSC = 84 - 1 = 83 -> Tần số đếm = 84MHz / 84 = 1 MHz (1 tick = 1 us)
     */
    TIM6->PSC = 83;
    TIM6->ARR = 0xFFFF;
    TIM6->CR1 |= TIM_CR1_CEN; /* Bật bộ đếm */
}

/* Hàm tạo trễ vi sai micro-giây */
void Delay_us(uint16_t us) {
    TIM6->CNT = 0;
    while (TIM6->CNT < us);
}

/* 2. Khởi tạo chân PB0 ở chế độ GPIO Output Open-Drain */
void OneWire_GPIO_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;

    /* Cấu hình PB0 là General purpose output mode */
    GPIOB->MODER &= ~(3U << (0 * 2));
    GPIOB->MODER |= (1U << (0 * 2));

    /* Cấu hình Output type: Open-Drain */
    GPIOB->OTYPER |= (1U << 0);

    /* Cấu hình tốc độ cực cao High Speed */
    GPIOB->OSPEEDR |= (3U << (0 * 2));

    /* Bật điện trở kéo lên nội Pull-up hỗ trợ thêm */
    GPIOB->PUPDR &= ~(3U << (0 * 2));
    GPIOB->PUPDR |= (1U << (0 * 2));

    /* Mặc định thả đường DQ lên mức Cao */
    GPIOB->BSRR = (1U << 0);
}

/* Điều khiển mức logic chân PB0 bằng thanh ghi nguyên tử BSRR */
#define ONEWIRE_LOW()    (GPIOB->BSRR = (1U << (0 + 16)))
#define ONEWIRE_HIGH()   (GPIOB->BSRR = (1U << 0))
#define ONEWIRE_READ()   ((GPIOB->IDR & (1U << 0)) ? 1 : 0)

/* 3. Phát xung Reset và kiểm tra xung nhận diện Presence */
int OneWire_Reset(void) {
    int presence = 0;
    uint32_t primask = __get_PRIMASK();
    __disable_irq(); /* Khóa ngắt hệ thống để bảo toàn thời gian */

    ONEWIRE_LOW();   /* Kéo DQ xuống mức Thấp */
    Delay_us(500);   /* Giữ tối thiểu 480 us */

    ONEWIRE_HIGH();  /* Thả nổi đường DQ */
    Delay_us(70);    /* Chờ từ 15-60 us để cảm biến kéo xuống */

    if (ONEWIRE_READ() == 0) {
        presence = 1; /* Cảm biến đã phát xung Presence kéo mức 0 */
    }

    Delay_us(430);   /* Chờ hết chu kỳ Reset (tổng 500 us) */
    __set_PRIMASK(primask); /* Khôi phục trạng thái ngắt cũ */

    return presence; /* Trả về 1 nếu có cảm biến, 0 nếu không thấy */
}

/* 4. Thao tác ghi 1 bit */
void OneWire_WriteBit(uint8_t bit) {
    uint32_t primask = __get_PRIMASK();
    __disable_irq();

    if (bit) {
        /* Ghi bit 1: Kéo thấp 2 us rồi thả cao 60 us */
        ONEWIRE_LOW();
        Delay_us(2);
        ONEWIRE_HIGH();
        Delay_us(60);
    } else {
        /* Ghi bit 0: Kéo thấp liên tục 65 us rồi thả cao */
        ONEWIRE_LOW();
        Delay_us(65);
        ONEWIRE_HIGH();
        Delay_us(2);
    }
    Delay_us(2); /* Thời gian hồi phục bus t_REC */
    __set_PRIMASK(primask);
}

/* 5. Thao tác đọc 1 bit */
uint8_t OneWire_ReadBit(void) {
    uint8_t bit = 0;
    uint32_t primask = __get_PRIMASK();
    __disable_irq();

    ONEWIRE_LOW();
    Delay_us(2);      /* Kéo thấp 2 us để kích hoạt khe đọc */
    ONEWIRE_HIGH();   /* Thả nổi để Slave phát dữ liệu */
    Delay_us(10);     /* Chờ lấy mẫu ở thời điểm 12 us */

    bit = ONEWIRE_READ();

    Delay_us(50);     /* Chờ hết khung 60 us */
    __set_PRIMASK(primask);
    return bit;
}

/* 6. Ghi và Đọc 1 byte (truyền bit LSB trước) */
void OneWire_WriteByte(uint8_t byte) {
    for (int i = 0; i < 8; i++) {
        OneWire_WriteBit(byte & 0x01);
        byte >>= 1;
    }
}

uint8_t OneWire_ReadByte(void) {
    uint8_t byte = 0;
    for (int i = 0; i < 8; i++) {
        if (OneWire_ReadBit()) {
            byte |= (1U << i);
        }
    }
    return byte;
}
```

### 4.2 Thuật toán tính CRC8 Dallas và Đọc nhiệt độ hoàn chỉnh

```c
/* Tính mã kiểm tra CRC8 Dallas/Maxim (G(x) = x^8 + x^5 + x^4 + 1) */
uint8_t OneWire_CRC8(const uint8_t *data, uint8_t len) {
    uint8_t crc = 0x00;
    for (uint8_t i = 0; i < len; i++) {
        uint8_t inbyte = data[i];
        for (uint8_t j = 0; j < 8; j++) {
            uint8_t mix = (crc ^ inbyte) & 0x01;
            crc >>= 1;
            if (mix) {
                crc ^= 0x8C; /* 0x8C là dạng đảo bit của đa thức 0x31 */
            }
            inbyte >>= 1;
        }
    }
    return crc;
}

/* Đọc nhiệt độ từ cảm biến DS18B20 có kiểm tra toàn vẹn CRC8 */
int DS18B20_ReadTemperature_Baremetal(float *temperature) {
    uint8_t scratchpad[9];

    /* Bước 1: Khởi động quá trình chuyển đổi nhiệt độ */
    if (!OneWire_Reset()) {
        return -1; /* Lỗi: Không tìm thấy cảm biến trên bus */
    }
    OneWire_WriteByte(0xCC); /* Lệnh Skip ROM (0xCC) */
    OneWire_WriteByte(0x44); /* Lệnh Convert T (0x44) */

    /* Bước 2: Chờ quá trình chuyển đổi ADC 12-bit hoàn tất (~750ms) */
    /* Ở đây có thể dùng delay hoặc vòng lặp thăm dò bit bận */
    for (int wait = 0; wait < 750; wait++) {
        Delay_us(1000); /* Chờ 1ms mỗi vòng */
    }

    /* Bước 3: Đọc 9 byte dữ liệu Scratchpad */
    if (!OneWire_Reset()) {
        return -2; /* Lỗi mất kết nối sau chuyển đổi */
    }
    OneWire_WriteByte(0xCC); /* Lệnh Skip ROM (0xCC) */
    OneWire_WriteByte(0xBE); /* Lệnh Read Scratchpad (0xBE) */

    for (int i = 0; i < 9; i++) {
        scratchpad[i] = OneWire_ReadByte();
    }

    /* Bước 4: Kiểm tra tính toàn vẹn bằng CRC8 */
    uint8_t calc_crc = OneWire_CRC8(scratchpad, 8);
    if (calc_crc != scratchpad[8]) {
        return -3; /* Lỗi sai lệch CRC: dữ liệu bị nhiễu */
    }

    /* Bước 5: Chuyển đổi giá trị thô 16-bit bù hai sang độ C */
    int16_t raw_temp = (int16_t)((scratchpad[1] << 8) | scratchpad[0]);
    *temperature = (float)raw_temp / 16.0f;

    return 0; /* Đọc thành công */
}
```

---

## 5. HIỆN THỰC MÃ NGUỒN STM32CUBE HAL VÀ ỨNG DỤNG CẢNH BÁO

```c
#include "stm32f4xx_hal.h"
#include <stdio.h>

extern UART_HandleTypeDef huart1;

/* Chương trình chính theo dõi nhiệt độ và điều khiển cảnh báo */
void Lab16A_Main_App(void) {
    char uart_buf[96];
    float current_temp = 0.0f;
    const float ALARM_HIGH_THRESHOLD = 32.0f; /* Ngưỡng báo động: 32.0 độ C */
    const float ALARM_LOW_THRESHOLD  = 30.0f; /* Ngưỡng hạ nhiệt: 30.0 độ C */
    uint8_t alarm_state = 0;

    /* Khởi tạo phần cứng */
    TIM6_Microsecond_Init();
    OneWire_GPIO_Init();

    HAL_UART_Transmit(&huart1, (uint8_t*)"\r\n==================================================\r\n", 54, 100);
    HAL_UART_Transmit(&huart1, (uint8_t*)"   LAB 16A: GIAO TIEP 1-WIRE & CAM BIEN DS18B20   \r\n", 52, 100);
    HAL_UART_Transmit(&huart1, (uint8_t*)"==================================================\r\n", 52, 100);

    /* Kiểm tra sự có mặt ban đầu của cảm biến */
    if (OneWire_Reset()) {
        HAL_UART_Transmit(&huart1, (uint8_t*)"[INFO] Phat hien cam bien DS18B20 san sang hoat dong!\r\n", 55, 100);
    } else {
        HAL_UART_Transmit(&huart1, (uint8_t*)"[ERROR] Khong tim thay DS18B20! Kiem tra dien tro keo 4.7k tren PB0.\r\n", 71, 100);
    }

    uint32_t log_id = 1;
    while (1) {
        int result = DS18B20_ReadTemperature_Baremetal(&current_temp);

        if (result == 0) {
            /* Kiểm tra thuật toán cảnh báo quá nhiệt có trễ trễ Hysteresis */
            if (current_temp >= ALARM_HIGH_THRESHOLD) {
                alarm_state = 1;
                HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET); /* Bật LED D1 (Active-Low) */
            } else if (current_temp <= ALARM_LOW_THRESHOLD) {
                alarm_state = 0;
                HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);   /* Tắt LED D1 */
            }

            snprintf(uart_buf, sizeof(uart_buf), 
                     "[LOG %04lu] Nhiet do: %.2f C | Canh bao: %s | CRC: OK\r\n",
                     log_id++, current_temp, alarm_state ? "ON (QUA NHIET!)" : "OFF (Binh thuong)");
            HAL_UART_Transmit(&huart1, (uint8_t*)uart_buf, strlen(uart_buf), 100);
        } else if (result == -3) {
            HAL_UART_Transmit(&huart1, (uint8_t*)"[WARN] Phat hien loi CRC! Du lieu nhiet do bi bo qua.\r\n", 56, 100);
        } else {
            HAL_UART_Transmit(&huart1, (uint8_t*)"[ERROR] Mat ket noi cam bien DS18B20! Dang thu lai...\r\n", 56, 100);
        }

        HAL_Delay(1000); /* Chu kỳ đo 1 giây */
    }
}
```

---

## 6. QUY TRÌNH THỰC HÀNH VÀ KIỂM CHỨNG KẾT QUẢ

### 6.1 Các bước tiến hành thí nghiệm

1. **Bước 1: Nối dây mạch điện:** Cắm chân VDD vào $3.3\text{V}$, GND vào $0\text{V}$, chân DQ vào `PB0`. **Hàn hoặc cắm chắc chắn điện trở kéo lên $4.7\text{ k}\Omega$ giữa chân `PB0` và nguồn `3.3V`**.
2. **Bước 2: Cấu hình cổng nối tiếp:** Cắm USB-TTL vào `PA9`/`PA10` và mở Serial Terminal tốc độ $115200\text{ bps}$, 8-N-1.
3. **Bước 3: Biên dịch và Nạp chương trình:** Quan sát dòng chữ khởi tạo. Hệ thống phải in thông báo `[INFO] Phat hien cam bien DS18B20 san sang hoat dong!`.
4. **Bước 4: Kiểm tra phép đo nhiệt độ:** Quan sát nhiệt độ phòng hiển thị (thường dao động từ $26^\circ\text{C} \dots 30^\circ\text{C}$).
5. **Bước 5: Thử nghiệm gia nhiệt và kích hoạt cảnh báo:**
   - Dùng hai ngón tay áp chặt vào thân cảm biến DS18B20 để truyền nhiệt cơ thể.
   - Quan sát nhiệt độ hiển thị tăng dần vượt ngưỡng $32.0^\circ\text{C} \rightarrow$ Đèn LED D1 (`PA6`) sáng lên và dòng cảnh báo chuyển sang `ON (QUA NHIET!)`.
   - Buông tay ra cho cảm biến nguội dần xuống dưới $30.0^\circ\text{C} \rightarrow$ Đèn LED D1 tự động tắt.
6. **Bước 6: Đo kiểm xung thực tế:** Cắm que đo của máy hiện sóng (Oscilloscope) vào chân `PB0`: Đo độ rộng xung Reset ($500\ \mu\text{s}$) và độ rộng xung phản hồi Presence ($120\ \mu\text{s}$).

### 6.2 Dữ liệu đầu ra mẫu trên Serial Terminal

```text
==================================================
   LAB 16A: GIAO TIEP 1-WIRE & CAM BIEN DS18B20   
==================================================
[INFO] Khoi tao TIM6 Prescaler = 83 (1 tick = 1 us)
[INFO] Phat hien cam bien DS18B20 san sang hoat dong!
[LOG 0001] Nhiet do: 28.56 C | Canh bao: OFF (Binh thuong) | CRC: OK
[LOG 0002] Nhiet do: 28.62 C | Canh bao: OFF (Binh thuong) | CRC: OK
[LOG 0003] Nhiet do: 30.15 C | Canh bao: OFF (Binh thuong) | CRC: OK
[LOG 0004] Nhiet do: 32.25 C | Canh bao: ON (QUA NHIET!) | CRC: OK
[LOG 0005] Nhiet do: 33.50 C | Canh bao: ON (QUA NHIET!) | CRC: OK
[LOG 0006] Nhiet do: 31.25 C | Canh bao: ON (QUA NHIET!) | CRC: OK (Giu trang thai do tro tre)
[LOG 0007] Nhiet do: 29.80 C | Canh bao: OFF (Binh thuong) | CRC: OK (Da ha nhiet an toan)
```

---

## 7. CHẨN ĐOÁN VÀ XỬ LÝ LỖI THƯỜNG GẶP

###### Bảng 16A.4: Bảng chẩn đoán lỗi thường gặp khi giao tiếp DS18B20
| STT | Triệu chứng lỗi | Nguyên nhân gốc rễ | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | Nhiệt độ luôn đọc ra đúng bằng $85.00^\circ\text{C}$ | $85^\circ\text{C}$ là giá trị mặc định của thanh ghi Scratchpad sau khi cấp nguồn. Lập trình viên đọc dữ liệu ngay mà không chờ đủ thời gian chuyển đổi nhiệt độ $750\text{ ms}$ sau lệnh `0x44` | Đảm bảo thời gian trễ sau lệnh `Convert T (0x44)` đạt tối thiểu $750\text{ ms}$ (đối với độ phân giải 12-bit) trước khi phát lệnh đọc `0xBE`. |
| **2** | Nhiệt độ luôn đọc ra giá trị $-127.00^\circ\text{C}$ | Cảm biến bị mất nguồn hoặc đứt dây tín hiệu DQ; đường DQ luôn ở mức Cao do điện trở kéo lên, hàm đọc nhận toàn bit 1 (`0xFFFF`) | Kiểm tra lại cáp nối 3 chân VDD, GND, DQ; đo kiểm điện áp cấp cho cảm biến phải đạt từ $3.0\text{V} \dots 5.0\text{V}$. |
| **3** | Không tìm thấy cảm biến (Hàm `OneWire_Reset` trả về 0) | Thiếu điện trở kéo lên ngoài $4.7\text{ k}\Omega$, hoặc cắm nhầm chân GPIO, hoặc chân GPIO bị cấu hình Push-Pull thay vì Open-Drain | Bắt buộc lắp điện trở $4.7\text{ k}\Omega$ giữa DQ và VDD; kiểm tra thanh ghi `GPIOB->OTYPER` phải bật bit 0 (Open-Drain). |
| **4** | Xuất hiện liên tục thông báo lỗi sai lệch CRC | Thời gian lấy mẫu khe đọc bị trôi do các ngắt khác (SysTick, UART) xen ngang, hoặc lấy mẫu quá muộn (sau $15\ \mu\text{s}$) | Đảm bảo gọi cặp hàm `__disable_irq()` và `__set_PRIMASK()` trong các khe đọc/ghi; lấy mẫu chân DQ tại thời điểm $12\ \mu\text{s}$ tính từ sườn xuống. |
| **5** | Cảm biến DS18B20 bị nóng rát khi vừa cắm nguồn | Cắm ngược chân VDD và GND (chân GND cắm vào 3.3V và chân VDD cắm vào Mass) | Ngắt nguồn khẩn cấp ngay lập tức! Kiểm tra sơ đồ chân nhìn từ mặt dẹt của gói TO-92: Chân 1 = GND, Chân 2 = DQ, Chân 3 = VDD. |

---

## 8. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ THỰC HÀNH (RUBRIC)

###### Bảng 16A.5: Rubric chấm điểm bài thực hành Lab 16A
| Tiêu chí | Trọng số | Mức Đạt (5.0 - 6.9) | Mức Khá (7.0 - 8.4) | Mức Xuất sắc (8.5 - 10.0) |
| :--- | :---: | :--- | :--- | :--- |
| **Đấu nối phần cứng & Cấu hình Timer** | 20% | Nối đúng mạch, có trở kéo lên, tính đúng PSC của TIM6 | Đấu nối chuẩn xác, đo kiểm xung $1\ \mu\text{s}$ trên máy hiện sóng | Nối dây công nghiệp gọn gàng, giải thích sâu sắc về cấu hình APB1 multiplier |
| **Giao thức 1-Wire & Khóa ngắt vi sai** | 30% | Tạo được xung Reset/Presence, còn lỗi khi có ngắt | Hiện thực đầy đủ các khe thời gian có bảo vệ khóa ngắt | Tối ưu hóa chu trình lấy mẫu chuẩn xác đến từng chu kỳ máy nano-giây |
| **Đọc giải mã DS18B20 & Kiểm tra CRC8** | 30% | Đọc được nhiệt độ dương, chưa kiểm tra CRC | Đọc đúng cả nhiệt độ âm và tính mã CRC8 chính xác | Đóng gói thành thư viện điều khiển hoàn chỉnh, hỗ trợ cấu hình độ phân giải |
| **Ứng dụng cảnh báo & Xử lý sự cố** | 20% | Bật tắt được LED theo ngưỡng đơn giản | Xây dựng được thuật toán cảnh báo có trễ trễ Hysteresis | Giải thích và xử lý độc lập mọi trường hợp lỗi (85°C, -127°C, sai CRC) |

---

## 9. CÂU HỎI VÀ BÀI TẬP MỞ RỘNG

1. **Bài tập 1:** Nâng cấp chương trình để đọc và hiển thị mã định danh ROM 64-bit của cảm biến DS18B20 (sử dụng lệnh `Read ROM (0x33)` khi chỉ có 1 cảm biến trên bus). Phân tích mã họ Family Code (byte đầu tiên phải bằng `0x28`) và kiểm tra tính hợp lệ của byte CRC ROM.
2. **Bài tập 2:** Thay đổi độ phân giải đo nhiệt độ của DS18B20 sang chế độ 9-bit (thời gian chuyển đổi chỉ mất tối đa $93.75\text{ ms}$). Đo và so sánh tốc độ cập nhật nhiệt độ giữa chế độ 9-bit và 12-bit.
3. **Bài tập 3 (Nâng cao):** Hiện thực thuật toán **Search ROM (`0xF0`)** để tự động quét và phân biệt 2 cảm biến DS18B20 mắc song song trên cùng một chân `PB0`, sau đó luân phiên đọc nhiệt độ của từng cảm biến theo mã ROM tương ứng.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 16 - Giao tiếp 1-Wire|📖 Lý thuyết Chương 16]] | [[Lab 15A - Giao tiep SPI doc Flash W25Qxx va Quet LED MAX7219|← Lab 15A (SPI Flash & LED)]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]]
