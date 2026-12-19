> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 15 - Giao tiếp SPI|📖 Lý thuyết Chương 15]] | [[Lab 14A - Giao tiep I2C doc RTC DS3231 va Khoi phuc Bus|← Lab 14A (I2C & RTC)]] | [[Lab 16A - Giao tiep 1-Wire doc cam bien nhiet do DS18B20|Bài tiếp: Lab 16A (1-Wire & DS18B20) →]]

---

# Bài Thực hành Lab 15A: Giao tiếp SPI Đọc Ghi Bộ nhớ Flash W25Qxx và Quét Hiển thị LED 7 Đoạn MAX7219 — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát và làm chủ ngoại vi giao tiếp nối tiếp tốc độ cao **SPI (Serial Peripheral Interface)** hoạt động ở chế độ song công toàn phần (Full-Duplex) trên vi điều khiển STM32F407VET6 kết nối với hai thiết bị ngoại vi công nghiệp tiêu biểu:
> 1. **Quy chuẩn chân phần cứng chống xung đột (Hardware Anti-Conflict):** Sử dụng khối ngoại vi **SPI2 trên các chân PB12 (CS_FLASH), PB13 (SCK), PB14 (MISO), PB15 (MOSI)** và chân mở rộng **PB11 (CS_LED)**; giải quyết triệt để vấn đề xung đột chân SPI1 với đèn LED onboard (PA6/PA7) và bộ chuyển đổi DAC.
> 2. **Giao tiếp bộ nhớ Flash SPI W25Q64 (64 M-bit / 8 Mbytes):** Hiện thực hóa tập lệnh SPI chuẩn: Đọc mã nhận dạng quốc tế JEDEC ID (`0x9F`), kích hoạt cho phép ghi (`0x06`), xóa Sector 4 Kbytes (`0x20`), lập trình trang 256 bytes (`0x02`), và đọc dữ liệu tốc độ cao (`0x03`).
> 3. **Điều khiển vi mạch quét LED 7 đoạn MAX7219:** Ghép nối chuỗi điều khiển 8 chữ số LED 7 đoạn theo giao thức SPI Mode 0, cài đặt độ sáng điều chế số (Intensity), giới hạn quét (Scan Limit) và chế độ giải mã BCD Code-B.
> 4. **Quản lý đa thiết bị Slave (Multi-Slave Management):** Thiết lập cơ chế chọn chip bằng phần mềm (Software Chip Select Management) bảo đảm độc lập tuyệt đối giữa các thiết bị trên cùng một bus SPI.
> 
> Triển khai bài toán đồng bộ qua hai phương pháp: **Bare-metal CMSIS** (thao tác trực tiếp thanh ghi bitmask `SPI_CR1`, `SPI_CR2`, `SPI_SR`, `SPI_DR`) và **Thư viện chuẩn STM32Cube HAL** (`HAL_SPI_Transmit`, `HAL_SPI_Receive`, `HAL_SPI_TransmitReceive`).

**Liên kết lý thuyết:** Chương 15: Giao tiếp SPI (Mục 15.2, 15.3, 15.5 & 15.7)

---

## 1. MỤC TIÊU BÀI LAB

Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
1. **Phân tích bản chất vật lý của giao tiếp SPI:** Hiểu rõ cơ chế dịch bit vòng giữa hai thanh ghi dịch 8-bit của Master và Slave qua hai đường MOSI và MISO dưới sự dẫn nhịp của xung SCK.
2. **Nắm vững quy tắc Byte giả (Dummy Byte):** Giải thích vì sao muốn nhận được 1 byte dữ liệu từ Slave, Master bắt buộc phải phát đi một byte giả (`0xFF` hoặc `0x00`) để kích hoạt chuỗi 8 xung SCK.
3. **Phân biệt và cấu hình 4 chế độ SPI:** Xác định chính xác cực tính xung nhịp `CPOL` và pha xung nhịp `CPHA` cho từng thiết bị ngoại vi dựa vào giản đồ thời gian trong datasheet.
4. **Giải quyết triệt để xung đột chân trên Kit F4VE:** Nắm vững lý do không sử dụng SPI1 trên cổng PA và thành thạo định tuyến ngoại vi SPI2 sang cổng GPIOB (Alternate Function AF5).
5. **Tính toán tốc độ truyền SCK bám sát bus APB1:** Xác định hệ số chia tần số `BR[2:0]` từ tần số bus $f_{\text{PCLK1}} = 42\text{ MHz}$ để đạt hiệu năng tối ưu mà không vượt quá ngưỡng cho phép của linh kiện ngoại vi.
6. **Lập trình SPI Bare-metal CMSIS:** Làm chủ trình tự giám sát cờ phần cứng: Chờ cờ đệm phát rỗng `TXE = 1` $\rightarrow$ Ghi thanh ghi `DR` $\rightarrow$ Chờ cờ đệm thu đầy `RXNE = 1` $\rightarrow$ **Bắt buộc đọc `DR`** để xóa cờ và chống lỗi tràn `OVR` $\rightarrow$ Chờ cờ bận `BSY = 0` trước khi ngắt chân chọn chip CS.
7. **Lập trình điều khiển thiết bị với HAL:** Sử dụng thành thạo hàm song công `HAL_SPI_TransmitReceive()` và kết hợp linh hoạt các hàm GPIO điều khiển chân CS độc lập.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ TÍNH TOÁN THIẾT KẾ

### 2.1 Tính toán thông số xung nhịp ngoại vi SPI2 trên STM32F407

Ngoại vi SPI2 được nối vào bus ngoại vi APB1 với tần số hoạt động cực đại $f_{\text{PCLK1}} = 42\text{ MHz}$.

###### Bảng 15A.1: Bảng tra cứu tốc độ xung nhịp SCK của SPI2 theo trường bit BR[2:0]
| Giá trị `BR[2:0]` | Tỷ lệ chia xung (Prescaler) | Tần số xung nhịp SCK ($f_ {\text{PCLK1}} = 42\text{ MHz}$) | Thiết bị ngoại vi phù hợp |
| :---: | :---: | :---: | :--- |
| `000b` | $f_ {\text{PCLK1}} / 2$ | $21.00\text{ MHz}$ | Chip nhớ Flash tốc độ cao W25Qxx (Max $104\text{ MHz}$) |
| `001b` | $f_ {\text{PCLK1}} / 4$ | $10.50\text{ MHz}$ | Chế độ an toàn cho Flash W25Qxx khi nối dây cắm testboard |
| `010b` | $f_ {\text{PCLK1}} / 8$ | $5.25\text{ MHz}$ | Driver quét LED MAX7219 (Tần số SCK cực đại $10\text{ MHz}$) |
| `011b` | $f_ {\text{PCLK1}} / 16$ | $2.625\text{ MHz}$ | Cảm biến môi trường, IC mở rộng I/O |
| `100b` | $f_ {\text{PCLK1}} / 32$ | $1.3125\text{ MHz}$ | Giao tiếp khoảng cách xa hoặc phân tích logic xung chậm |
| `111b` | $f_ {\text{PCLK1}} / 256$| $164.06\text{ kHz}$ | Chế độ gỡ rối tín hiệu mức thấp |

Đối với bài thực hành trên dây cắm breadboard:
- Chọn **$\text{Prescaler} = /4$ ($10.5\text{ MHz}$, `BR[2:0] = 001b`)** cho Flash W25Qxx để bảo đảm sườn xung vuông vắn, chống suy hao đường truyền.
- Chọn **$\text{Prescaler} = /8$ ($5.25\text{ MHz}$, `BR[2:0] = 010b`)** cho Driver MAX7219 để nằm gọn trong giới hạn $10\text{ MHz}$ của nhà sản xuất.

### 2.2 Tập lệnh điều khiển vi mạch Flash SPI W25Qxx

Chip W25Q64 có dung lượng 64 M-bit ($8\text{ Mbytes}$), được chia thành 128 Block ($64\text{ KB}$/Block), mỗi Block gồm 16 Sector ($4\text{ KB}$/Sector), và mỗi Sector gồm 16 Page ($256\text{ bytes}$/Page).

###### Bảng 15A.2: Tập lệnh cơ bản của chip nhớ Flash SPI W25Qxx
| Tên lệnh | Mã lệnh Hex | Byte địa chỉ tiếp theo | Số byte dữ liệu trao đổi | Mô tả chức năng |
| :--- | :---: | :---: | :---: | :--- |
| **Write Enable** | `0x06` | Không có | 0 | Kích hoạt bit `WEL` trong thanh ghi trạng thái trước khi Xóa/Ghi |
| **Write Disable**| `0x04` | Không có | 0 | Vô hiệu hóa quyền ghi, khóa an toàn bộ nhớ |
| **Read Status-1** | `0x05` | Không có | 1 byte nhận về | Đọc bit 0 (`BUSY`) và bit 1 (`WEL`) |
| **Read JEDEC ID**| `0x9F` | Không có | 3 bytes nhận về | Đọc mã NSX (`0xEF`), Loại bộ nhớ (`0x40`), Dung lượng (`0x17`) |
| **Read Data** | `0x03` | 3 bytes địa chỉ (`A23-A0`) | 1 đến $N$ bytes đọc về | Đọc liên tục dữ liệu từ địa chỉ bắt đầu |
| **Page Program** | `0x02` | 3 bytes địa chỉ (`A23-A0`) | 1 đến 256 bytes ghi vào | Ghi dữ liệu vào 1 trang (bắt buộc ô nhớ đã được xóa về 0xFF) |
| **Sector Erase** | `0x20` | 3 bytes địa chỉ (`A23-A0`) | 0 | Xóa trắng toàn bộ 4 Kbytes của Sector về giá trị `0xFF` |

```
Trình tự đọc JEDEC ID (Lệnh 0x9F):
CS:    \____________________________________________________________________/
SCK:   ___/---\___/---\___/---\___/---\___/---\___/---\___/---\___/---\___
MOSI:  ---[   Lệnh 0x9F   ]---[ 0xFF (Dummy) ]---[ 0xFF (Dummy) ]---[ 0xFF ]
MISO:  -----------------------[ Manufacturer ]---[ Memory Type  ]---[ Cap. ]
                              (Winbond: 0xEF)     (SPI: 0x40)      (64Mb: 0x17)
```

### 2.3 Bản đồ thanh ghi điều khiển vi mạch quét LED MAX7219

MAX7219 nhận chuỗi dữ liệu 16-bit (gồm 8-bit địa chỉ thanh ghi theo sau là 8-bit dữ liệu) trong mỗi khung chọn chip CS. Tín hiệu được chốt ra các thanh ghi điều khiển nội vi tại sườn lên của chân CS.

###### Bảng 15A.3: Bản đồ thanh ghi điều khiển MAX7219
| Địa chỉ Hex | Tên thanh ghi | Dải giá trị nạp | Chức năng cấu hình |
| :---: | :--- | :---: | :--- |
| `0x00` | No-Op | Bất kỳ | Không thực hiện thao tác (dùng cho ghép chuỗi Daisy Chain) |
| `0x01 .. 0x08`| Digit 0 đến Digit 7| `0x00 .. 0xFF` | Dữ liệu hiển thị của từng chữ số từ 0 đến 7 |
| `0x09` | Decode Mode | `0x00` hoặc `0xFF`| `0x00`: Không giải mã (hiển thị ma trận); `0xFF`: Giải mã BCD Code-B |
| `0x0A` | Intensity | `0x00 .. 0x0F` | Điều chỉnh độ sáng màn hình từ mức tối nhất ($1/32$) đến sáng nhất ($31/32$) |
| `0x0B` | Scan Limit | `0x00 .. 0x07` | Số lượng chữ số hiển thị quét liên tục (nạp `0x07` để quét đủ 8 số) |
| `0x0C` | Shutdown | `0x00` hoặc `0x01`| `0x00`: Chế độ ngủ tiết kiệm điện; `0x01`: Hoạt động bình thường (Normal Operation) |
| `0x0F` | Display Test | `0x00` hoặc `0x01`| `0x01`: Bật sáng toàn bộ tất cả các đoạn LED để kiểm tra bóng hỏng |

---

## 3. SƠ ĐỒ ĐẤU NỐI PHẦN CỨNG KIT STM32F407VET6

###### Bảng 15A.4: Bảng phân công chân kết nối Kit F4VE và các Module SPI
| Tên tín hiệu | Chân STM32F407 | Chân trên Module | Chức năng phần cứng | Chế độ cấu hình GPIO |
| :--- | :---: | :---: | :--- | :--- |
| **SPI2_SCK** | `PB13` | **CLK / SCK** | Đường xung nhịp SPI dùng chung cho cả 2 thiết bị | Alternate Function AF5, Push-Pull, High Speed |
| **SPI2_MISO**| `PB14` | **DO / MISO** | Đường dữ liệu từ Flash W25Qxx trả về STM32 | Alternate Function AF5, Input Floating / Pull-Up |
| **SPI2_MOSI**| `PB15` | **DI / MOSI / DIN**| Đường dữ liệu Master phát tới Flash và MAX7219 | Alternate Function AF5, Push-Pull, High Speed |
| **CS_FLASH** | `PB12` | **CS (Flash)** | Chân chọn chip bộ nhớ Flash SPI W25Qxx | GPIO Output Push-Pull (Mặc định mức Cao) |
| **CS_LED** | `PB11` | **CS / LOAD (MAX7219)**| Chân chọn chip và chốt dữ liệu hiển thị MAX7219 | GPIO Output Push-Pull (Mặc định mức Cao) |
| **VCC** | `3V3` / `5V` | **VCC** | Nguồn cấp: W25Q dùng 3.3V, MAX7219 khuyên dùng 5V | Chú ý kiểm tra nguồn trước khi cắm |
| **GND** | `GND` | **GND** | Nối chung Mass toàn bộ hệ thống | Bắt buộc nối chung Mass |
| **USART1_TX**| `PA9` | RX (USB-TTL) | Xuất kết quả kiểm tra lên Serial Terminal | $115200\text{ bps}$, 8N1 |
| **USART1_RX**| `PA10`| TX (USB-TTL) | Nhận lệnh điều khiển kiểm tra | Cắm cáp USB-TTL nối máy tính |

```
         +-------------------+
         |   STM32F407VET6   |
         |                   |
         |    PB13 (SCK) ----+----+----> CLK (W25Q64)
         |                   |    +----> CLK (MAX7219)
         |    PB15 (MOSI) ---+----+----> DI  (W25Q64)
         |                   |    +----> DIN (MAX7219)
         |    PB14 (MISO) <--+---------- DO  (W25Q64)
         |                   |
         |    PB12 (CS1) ----+---------> CS  (W25Q64 Flash)
         |    PB11 (CS2) ----+---------> CS  (MAX7219 LED Driver)
         |                   |
         |     PA9 (TX) -----+---------> RX  (USB-TTL Terminal 115200)
         +-------------------+
```

> [!CAUTION] Cảnh báo an toàn điện áp
> Module bộ nhớ Flash W25Qxx hoạt động ở điện áp chuẩn **$3.3\text{V}$**. Tuyệt đối không cắm chân VCC của module W25Qxx vào nguồn 5V vì sẽ gây cháy chip vĩnh viễn. Module LED MAX7219 có thể cấp nguồn $5\text{V}$, và các chân ngõ vào của nó tương thích tốt với mức logic $3.3\text{V}$ xuất ra từ STM32F407.

---

## 4. HIỆN THỰC MÃ NGUỒN BARE-METAL CMSIS

### 4.1 Khởi tạo ngoại vi SPI2 và hàm truyền nhận song công

```c
#include "stm32f4xx.h"
#include <stdio.h>
#include <string.h>

#define CS_FLASH_LOW()   (GPIOB->BSRR = (1U << (12 + 16)))
#define CS_FLASH_HIGH()  (GPIOB->BSRR = (1U << 12))

#define CS_LED_LOW()     (GPIOB->BSRR = (1U << (11 + 16)))
#define CS_LED_HIGH()    (GPIOB->BSRR = (1U << 11))

/* 1. Hàm khởi tạo ngoại vi SPI2 Bare-metal */
void SPI2_Baremetal_Init(void) {
    /* Cấp xung nhịp cho GPIOB và SPI2 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    RCC->APB1ENR |= RCC_APB1ENR_SPI2EN;

    /* Cấu hình PB11 (CS_LED) và PB12 (CS_FLASH) là General Purpose Output Push-Pull */
    GPIOB->MODER &= ~((3U << (11 * 2)) | (3U << (12 * 2)));
    GPIOB->MODER |= (1U << (11 * 2)) | (1U << (12 * 2));
    GPIOB->OTYPER &= ~((1U << 11) | (1U << 12));       /* Push-Pull */
    GPIOB->OSPEEDR |= (3U << (11 * 2)) | (3U << (12 * 2)); /* High Speed */

    /* Kéo 2 chân CS lên mức Cao ngay từ đầu để vô hiệu hóa các Slave */
    CS_FLASH_HIGH();
    CS_LED_HIGH();

    /* Cấu hình PB13 (SCK), PB14 (MISO), PB15 (MOSI) sang Alternate Function AF5 */
    GPIOB->MODER &= ~((3U << (13 * 2)) | (3U << (14 * 2)) | (3U << (15 * 2)));
    GPIOB->MODER |= (2U << (13 * 2)) | (2U << (14 * 2)) | (2U << (15 * 2));
    GPIOB->OSPEEDR |= (3U << (13 * 2)) | (3U << (14 * 2)) | (3U << (15 * 2));
    GPIOB->PUPDR |= (1U << (14 * 2)); /* Kéo điện trở Pull-up trên chân MISO */

    /* Định tuyến chức năng AF5 (SPI2) vào thanh ghi AFRH (PB13, PB14, PB15) */
    GPIOB->AFR[1] &= ~((0xFU << ((13 - 8) * 4)) | (0xFU << ((14 - 8) * 4)) | (0xFU << ((15 - 8) * 4)));
    GPIOB->AFR[1] |= (5U << ((13 - 8) * 4)) | (5U << ((14 - 8) * 4)) | (5U << ((15 - 8) * 4));

    /* Cấu hình thanh ghi điều khiển SPI_CR1:
     * - MSTR = 1: Master Mode
     * - SSI = 1, SSM = 1: Quản lý chân NSS bằng phần mềm
     * - BR[2:0] = 001b: Bộ chia /4 -> SCK = 42MHz / 4 = 10.5MHz
     * - CPOL = 0, CPHA = 0: SPI Mode 0
     * - DFF = 0: Khung dữ liệu 8-bit
     * - LSBFIRST = 0: Truyền bit MSB trước
     */
    SPI2->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI | (1U << 3);

    /* Bật ngoại vi SPI2 */
    SPI2->CR1 |= SPI_CR1_SPE;
}

/* 2. Hàm truyền nhận song công 1 byte Bare-metal chuẩn mực */
uint8_t SPI2_TransferByte_Baremetal(uint8_t tx_data) {
    /* Chờ bộ đệm truyền rỗng (TXE = 1) */
    while (!(SPI2->SR & SPI_SR_TXE));

    /* Ghi dữ liệu vào thanh ghi dữ liệu để phát xung nhịp truyền */
    SPI2->DR = tx_data;

    /* Chờ nhận hoàn tất byte từ Slave (RXNE = 1) */
    while (!(SPI2->SR & SPI_SR_RXNE));

    /* Bắt buộc đọc thanh ghi DR để lấy dữ liệu và xóa cờ RXNE */
    return (uint8_t)SPI2->DR;
}

/* 3. Hàm chờ ngoại vi hoàn toàn rảnh rỗi (BSY = 0) */
void SPI2_WaitIdle_Baremetal(void) {
    while (SPI2->SR & SPI_SR_BSY);
}
```

### 4.2 Lập trình điều khiển bộ nhớ Flash W25Qxx Bare-metal

```c
/* Đọc mã nhận dạng JEDEC ID (0x9F) của Flash W25Qxx */
uint32_t W25Q_ReadJEDEC_ID_Baremetal(void) {
    uint8_t mfg, mem_type, cap;

    CS_FLASH_LOW();
    SPI2_TransferByte_Baremetal(0x9F); /* Lệnh đọc JEDEC ID */
    mfg      = SPI2_TransferByte_Baremetal(0xFF); /* Gửi byte giả đọc NSX */
    mem_type = SPI2_TransferByte_Baremetal(0xFF); /* Gửi byte giả đọc Type */
    cap      = SPI2_TransferByte_Baremetal(0xFF); /* Gửi byte giả đọc Capacity */
    SPI2_WaitIdle_Baremetal();
    CS_FLASH_HIGH();

    return ((uint32_t)mfg << 16) | ((uint32_t)mem_type << 8) | cap;
}

/* Chờ Flash hoàn thành thao tác ghi/xóa nội bộ (bit BUSY = 0) */
void W25Q_WaitBusy_Baremetal(void) {
    uint8_t status;
    do {
        CS_FLASH_LOW();
        SPI2_TransferByte_Baremetal(0x05); /* Lệnh đọc thanh ghi Status-1 */
        status = SPI2_TransferByte_Baremetal(0xFF);
        SPI2_WaitIdle_Baremetal();
        CS_FLASH_HIGH();
    } while (status & 0x01); /* Kiểm tra bit BUSY (bit 0) */
}

/* Gửi lệnh cho phép ghi (Write Enable) */
void W25Q_WriteEnable_Baremetal(void) {
    CS_FLASH_LOW();
    SPI2_TransferByte_Baremetal(0x06);
    SPI2_WaitIdle_Baremetal();
    CS_FLASH_HIGH();
}

/* Xóa 1 Sector 4 Kbytes tại địa chỉ chỉ định */
void W25Q_EraseSector_Baremetal(uint32_t sector_addr) {
    W25Q_WriteEnable_Baremetal();

    CS_FLASH_LOW();
    SPI2_TransferByte_Baremetal(0x20); /* Lệnh Sector Erase */
    SPI2_TransferByte_Baremetal((sector_addr >> 16) & 0xFF);
    SPI2_TransferByte_Baremetal((sector_addr >> 8) & 0xFF);
    SPI2_TransferByte_Baremetal(sector_addr & 0xFF);
    SPI2_WaitIdle_Baremetal();
    CS_FLASH_HIGH();

    W25Q_WaitBusy_Baremetal(); /* Chờ xóa hoàn tất (~30-400ms) */
}

/* Ghi một khối dữ liệu (tối đa 256 bytes trong 1 Page) */
void W25Q_PageProgram_Baremetal(uint32_t page_addr, const uint8_t *data, uint16_t size) {
    if (size > 256) size = 256;
    W25Q_WriteEnable_Baremetal();

    CS_FLASH_LOW();
    SPI2_TransferByte_Baremetal(0x02); /* Lệnh Page Program */
    SPI2_TransferByte_Baremetal((page_addr >> 16) & 0xFF);
    SPI2_TransferByte_Baremetal((page_addr >> 8) & 0xFF);
    SPI2_TransferByte_Baremetal(page_addr & 0xFF);

    for (uint16_t i = 0; i < size; i++) {
        SPI2_TransferByte_Baremetal(data[i]);
    }
    SPI2_WaitIdle_Baremetal();
    CS_FLASH_HIGH();

    W25Q_WaitBusy_Baremetal(); /* Chờ ghi xong (~0.4-3ms) */
}

/* Đọc liên tục N byte từ Flash */
void W25Q_ReadData_Baremetal(uint32_t addr, uint8_t *buffer, uint16_t size) {
    CS_FLASH_LOW();
    SPI2_TransferByte_Baremetal(0x03); /* Lệnh Read Data */
    SPI2_TransferByte_Baremetal((addr >> 16) & 0xFF);
    SPI2_TransferByte_Baremetal((addr >> 8) & 0xFF);
    SPI2_TransferByte_Baremetal(addr & 0xFF);

    for (uint16_t i = 0; i < size; i++) {
        buffer[i] = SPI2_TransferByte_Baremetal(0xFF); /* Gửi byte giả để nhận */
    }
    SPI2_WaitIdle_Baremetal();
    CS_FLASH_HIGH();
}
```

---

## 5. HIỆN THỰC MÃ NGUỒN STM32CUBE HAL

### 5.1 Điều khiển quét hiển thị LED 7 đoạn MAX7219

```c
#include "stm32f4xx_hal.h"
#include <stdio.h>

extern SPI_HandleTypeDef hspi2;
extern UART_HandleTypeDef huart1;

/* Hàm ghi 1 khung lệnh 16-bit tới MAX7219 qua HAL */
void MAX7219_WriteCommand_HAL(uint8_t reg_addr, uint8_t data) {
    uint8_t tx_data[2] = { reg_addr, data };

    /* Kéo chân CS_LED (PB11) xuống mức Thấp để mở khung truyền */
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_11, GPIO_PIN_RESET);

    /* Truyền 2 byte (địa chỉ thanh ghi + dữ liệu) */
    HAL_SPI_Transmit(&hspi2, tx_data, 2, 50);

    /* Kéo chân CS_LED lên mức Cao để chốt dữ liệu nội vi */
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_11, GPIO_PIN_SET);
}

/* Khởi tạo module MAX7219 hiển thị 8 chữ số */
void MAX7219_Init_HAL(void) {
    MAX7219_WriteCommand_HAL(0x0C, 0x01); /* Thoát chế độ Shutdown -> Normal Mode */
    MAX7219_WriteCommand_HAL(0x0F, 0x00); /* Tắt chế độ Display Test */
    MAX7219_WriteCommand_HAL(0x0B, 0x07); /* Quét toàn bộ 8 chữ số (Digit 0-7) */
    MAX7219_WriteCommand_HAL(0x09, 0xFF); /* Bật chế độ giải mã BCD Code-B cho cả 8 số */
    MAX7219_WriteCommand_HAL(0x0A, 0x08); /* Cài đặt độ sáng trung bình (mức 8/15) */

    /* Xóa sạch màn hình ban đầu (hiển thị ký tự trống Blank = 0x0F) */
    for (uint8_t digit = 1; digit <= 8; digit++) {
        MAX7219_WriteCommand_HAL(digit, 0x0F);
    }
}

/* Hiển thị một số nguyên không âm (0 đến 99,999,999) lên màn hình */
void MAX7219_DisplayNumber_HAL(uint32_t number) {
    for (uint8_t digit = 1; digit <= 8; digit++) {
        if (number > 0 || digit == 1) {
            uint8_t val = number % 10;
            MAX7219_WriteCommand_HAL(digit, val);
            number /= 10;
        } else {
            MAX7219_WriteCommand_HAL(digit, 0x0F); /* Tắt các số 0 vô nghĩa ở đầu */
        }
    }
}
```

### 5.2 Chương trình ứng dụng kết hợp kiểm tra Flash W25Q64 và Đồng hồ đếm LED

```c
void Lab15A_Demonstration_HAL(void) {
    char uart_log[128];
    uint8_t write_buffer[64] = "STM32F407VET6 SPI2 Master: Hello W25Q64 Flash!";
    uint8_t read_buffer[64] = {0};

    HAL_UART_Transmit(&huart1, (uint8_t*)"\r\n=== LAB 15A: GIAO TIEP SPI2 MASTER (HAL) ===\r\n", 47, 100);

    /* 1. Đọc và kiểm tra JEDEC ID của Flash */
    uint32_t jedec_id = W25Q_ReadJEDEC_ID_Baremetal();
    snprintf(uart_log, sizeof(uart_log), "[FLASH] JEDEC ID doc duoc: 0x%06X (Ky vong: 0xEF4017)\r\n", (unsigned int)jedec_id);
    HAL_UART_Transmit(&huart1, (uint8_t*)uart_log, strlen(uart_log), 100);

    if ((jedec_id & 0xFF0000) == 0xEF0000) {
        HAL_UART_Transmit(&huart1, (uint8_t*)" -> Nhan dien chinh xac Flash Winbond W25Qxx!\r\n", 48, 100);
    } else {
        HAL_UART_Transmit(&huart1, (uint8_t*)" [!] CANH BAO: Sai ma JEDEC ID! Kiem tra day noi SPI2.\r\n", 57, 100);
    }

    /* 2. Thử nghiệm Xóa và Ghi dữ liệu vào Sector 0 */
    HAL_UART_Transmit(&huart1, (uint8_t*)"[FLASH] Dang xoa Sector 0x000000 (4KB)...\r\n", 44, 100);
    W25Q_EraseSector_Baremetal(0x000000);

    HAL_UART_Transmit(&huart1, (uint8_t*)"[FLASH] Dang ghi chuoi thu nghiem vao Flash...\r\n", 49, 100);
    W25Q_PageProgram_Baremetal(0x000000, write_buffer, strlen((char*)write_buffer));

    HAL_UART_Transmit(&huart1, (uint8_t*)"[FLASH] Dang doc lai du lieu kiem chung...\r\n", 45, 100);
    W25Q_ReadData_Baremetal(0x000000, read_buffer, strlen((char*)write_buffer));

    snprintf(uart_log, sizeof(uart_log), "[FLASH] Ket qua doc: \"%s\"\r\n", read_buffer);
    HAL_UART_Transmit(&huart1, (uint8_t*)uart_log, strlen(uart_log), 100);

    if (strcmp((char*)write_buffer, (char*)read_buffer) == 0) {
        HAL_UART_Transmit(&huart1, (uint8_t*)" -> DU LIEU GHI VA DOC KHOP 100%%! FLASH HOAT DONG TOT.\r\n", 57, 100);
    }

    /* 3. Khởi tạo MAX7219 và chạy đồng hồ đếm */
    MAX7219_Init_HAL();
    HAL_UART_Transmit(&huart1, (uint8_t*)"[MAX7219] Da khoi tao LED. Bat dau chay bo dem giay...\r\n", 57, 100);

    uint32_t counter = 0;
    while (1) {
        MAX7219_DisplayNumber_HAL(counter);
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); /* Nhấp nháy LED D1 */
        HAL_Delay(1000);
        counter++;
    }
}
```

---

## 6. QUY TRÌNH THỰC HÀNH VÀ KIỂM CHỨNG KẾT QUẢ

### 6.1 Các bước tiến hành thí nghiệm

1. **Bước 1: Kết nối phần cứng:** Nối các chân `PB13` (SCK), `PB14` (MISO), `PB15` (MOSI) với các module theo Bảng 15A.4. Đảm bảo chân `PB12` nối tới CS của Flash và `PB11` nối tới CS của MAX7219.
2. **Bước 2: Mở phần mềm giám sát Serial:** Thiết lập tốc độ $115200\text{ bps}$, 8-N-1 trên Serial Terminal.
3. **Bước 3: Nạp chương trình và theo dõi Log:**
   - Quan sát giá trị JEDEC ID đọc về. Với chip W25Q64, mã đọc về chuẩn là `0xEF4017` (Manufacturer: `0xEF` - Winbond, Memory Type: `0x40`, Dung lượng: `0x17` = 64 M-bit).
   - Kiểm tra kết quả ghi và đọc lại chuỗi ký tự trên Flash: Chuỗi ký tự phải nguyên vẹn từng byte.
4. **Bước 4: Kiểm tra màn hình LED MAX7219:** 8 chữ số LED 7 đoạn hiển thị số đếm tăng dần từng giây một (`0`, `1`, `2`, ...).
5. **Bước 5: Thử nghiệm xung đột CS:** Dùng tay kéo cả 2 chân CS xuống đất cùng lúc $\rightarrow$ Quan sát đường truyền bị nghẽn hoặc sai lệch mã ID để hiểu rõ sự cần thiết của cơ chế tách biệt Chip Select.

### 6.2 Dữ liệu đầu ra mẫu trên Serial Terminal

```text
======================================================
   BÀI THỰC HÀNH LAB 15A: GIAO TIẾP SPI2 VÀ NGOẠI VI
   Sinh viên thực hiện: .............................
======================================================
[INFO] Cau hinh SPI2 Master Mode 0: SCK = 10.5 MHz (Prescaler /4)
[INFO] CS1: PB12 (Flash W25Qxx) | CS2: PB11 (Driver MAX7219)

=== LAB 15A: GIAO TIEP SPI2 MASTER (HAL) ===
[FLASH] JEDEC ID doc duoc: 0xEF4017 (Ky vong: 0xEF4017)
 -> Nhan dien chinh xac Flash Winbond W25Qxx!
[FLASH] Dang xoa Sector 0x000000 (4KB)...
[FLASH] Dang ghi chuoi thu nghiem vao Flash...
[FLASH] Dang doc lai du lieu kiem chung...
[FLASH] Ket qua doc: "STM32F407VET6 SPI2 Master: Hello W25Q64 Flash!"
 -> DU LIEU GHI VA DOC KHOP 100%! FLASH HOAT DONG TOT.
[MAX7219] Da khoi tao LED. Bat dau chay bo dem giay...
```

---

## 7. CHẨN ĐOÁN VÀ XỬ LÝ LỖI THƯỜNG GẶP

###### Bảng 15A.5: Bảng chẩn đoán lỗi thường gặp trong giao tiếp SPI
| STT | Triệu chứng lỗi | Nguyên nhân gốc rễ | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | Đọc mã JEDEC ID luôn ra `0x000000` hoặc `0xFFFFFF` | Mất nguồn module, đứt dây SCK/MISO, hoặc quên kéo chân CS xuống mức Thấp trước khi phát lệnh | Kiểm tra lại dây dẫn bằng đồng hồ thông mạch; đo chân CS phải chuyển xuống $0\text{V}$ trong suốt khung truyền. |
| **2** | Đèn LED D1 (PA6) bị sáng mờ hoặc nhấp nháy loạn khi giao tiếp SPI | Lập trình viên vô tình dùng SPI1 trên chân PA5/PA6/PA7 dẫn tới xung đột chân LED onboard | Luôn tuân thủ quy chuẩn giáo trình: **Chuyển sang dùng ngoại vi SPI2 trên các chân PB12-PB15**. |
| **3** | Ghi dữ liệu vào Flash không thành công (đọc lại toàn `0xFF`) | Quên phát lệnh `Write Enable (0x06)` trước lệnh ghi/xóa, hoặc chưa xóa Sector trước khi ghi | Flash NOR chỉ cho phép đổi bit từ $1 \rightarrow 0$. Bắt buộc phải phát `W25Q_WriteEnable()` và xóa Sector trước khi ghi. |
| **4** | MAX7219 hiển thị rác hoặc không sáng bóng nào | Cấp nguồn 3.3V không đủ áp kích hoạt chip MAX7219 (yêu cầu $5\text{V}$), hoặc chân CS nhả sớm khi dữ liệu chưa dịch xong | Cấp nguồn $5\text{V}$ cho module MAX7219; bảo đảm hàm chờ `SPI2_WaitIdle_Baremetal()` hoàn tất trước khi kéo CS lên Cao. |
| **5** | Xuất hiện cờ lỗi tràn `OVR` (Overrun Error) | Ghi liên tục vào thanh ghi `DR` mà không đọc dữ liệu thu về từ `DR` để xóa cờ `RXNE` | Trong giao tiếp SPI song công, mỗi lần ghi vào `DR` bắt buộc phải kèm theo một thao tác đọc `DR` tương ứng. |

---

## 8. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ THỰC HÀNH (RUBRIC)

###### Bảng 15A.6: Rubric chấm điểm bài thực hành Lab 15A
| Tiêu chí | Trọng số | Mức Đạt (5.0 - 6.9) | Mức Khá (7.0 - 8.4) | Mức Xuất sắc (8.5 - 10.0) |
| :--- | :---: | :--- | :--- | :--- |
| **Đấu nối phần cứng & Tránh xung đột** | 20% | Nối đúng chân SPI2, nhận diện được nguy cơ xung đột LED | Đấu nối gọn gàng, kiểm soát tốt 2 đường CS độc lập | Phân tích sâu sắc dạng sóng SCK trên máy hiện sóng đạt chuẩn |
| **Lập trình Bare-metal W25Qxx** | 30% | Đọc được JEDEC ID, chưa xóa/ghi được | Đọc, xóa và ghi dữ liệu thành công qua hàm Bare-metal | Tối ưu hóa hàm truyền nhận không chặn, kiểm tra kỹ lưỡng bit BUSY |
| **Lập trình điều khiển MAX7219** | 30% | Hiển thị được một vài ký tự đơn giản | Điều khiển đếm số linh hoạt, chỉnh được độ sáng và chế độ giải mã | Xây dựng hiệu ứng chữ cuộn hoặc hiển thị nhiệt độ mượt mà |
| **Tư duy kỹ thuật & Gỡ rối** | 20% | Trả lời được câu hỏi lý thuyết cơ bản | Tự sửa được lỗi cờ OVR hoặc lỗi mất kết nối Flash | Hoàn thành xuất sắc bài tập mở rộng lưu log vào bộ nhớ ngoài |

---

## 9. CÂU HỎI VÀ BÀI TẬP MỞ RỘNG

1. **Bài tập 1:** Viết chương trình lưu trữ số lần khởi động hệ thống (Boot Counter) vào Sector 1 của Flash W25Q64: Cứ mỗi lần bật nguồn, chip đọc số lần khởi động ra, hiển thị lên 8 LED 7 đoạn MAX7219, sau đó tăng lên 1 và ghi ngược lại vào Flash.
2. **Bài tập 2:** Nâng cấp ngoại vi SPI2 lên tần số cực đại $21\text{ MHz}$ (`BR[2:0] = 000b`), đo thời gian đọc một khối dữ liệu $64\text{ KB}$ từ Flash về RAM và so sánh hiệu năng với tốc độ $10.5\text{ MHz}$.
3. **Bài tập 3:** Khảo sát cơ chế ghép nối tiếp Daisy Chain của MAX7219: Mắc nối tiếp 2 module MAX7219 (tổng cộng 16 chữ số LED) dùng chung 1 chân CS duy nhất, viết hàm xuất đồng thời 32-bit dữ liệu để hiển thị thông tin liền mạch.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 15 - Giao tiếp SPI|📖 Lý thuyết Chương 15]] | [[Lab 14A - Giao tiep I2C doc RTC DS3231 va Khoi phuc Bus|← Lab 14A (I2C & RTC)]] | [[Lab 16A - Giao tiep 1-Wire doc cam bien nhiet do DS18B20|Bài tiếp: Lab 16A (1-Wire & DS18B20) →]]
