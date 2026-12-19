> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 12 - Truyền thông nối tiếp UART và USART|📖 Lý thuyết Chương 12]] | [[Lab 11A - Chuyen doi ADC da kenh dung DMA va Phat song DAC|← Lab 11A (ADC DMA & DAC)]] | [[Lab 13A - Luu tru cau hinh thiet bi vao bo nho Flash noi vi STM32F4|Bài tiếp: Lab 13A (Flash Lưu trữ) →]]

---

# Bài Thực hành Lab 12A: Giao tiếp UART Truyền nhận và Ring Buffer

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Thời lượng thực hành:** 2 tiết (90 phút).
> - **Hình thức thực hiện:** Thực hành trên Kit vi điều khiển STM32F407VET6 (F4VE Black Board LQFP100).
> - **Điều kiện tiên quyết:**
>   - Đã học Chương 12: Truyền thông nối tiếp UART và USART (Mục 12.2, 12.4 & 12.8).
>   - Đã hoàn thành Lab 04A (GPIO Cơ bản) và Lab 06A (Ngắt ngoài EXTI và NVIC).

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát và làm chủ ngoại vi truyền thông nối tiếp bất đồng bộ **USART1 (PA9: TX, PA10: RX)** trên vi điều khiển STM32F407VET6 ở tốc độ chuẩn công nghiệp **$115200\text{ bps}$ (8N1)**. Nội dung thực hành gồm thiết kế và lập trình 3 ứng dụng truyền thông cốt lõi:
> 1. **Chuyển hướng (Retarget) hàm `printf()` chuẩn C:** Tái định nghĩa hàm `__io_putchar()` và `fputc()` để xuất toàn bộ thông tin gỡ lỗi, tham số hệ thống, trạng thái ngoại vi lên máy tính qua phần mềm Serial Terminal (Tera Term, PuTTY, Hercules).
> 2. **Trình thông dịch dòng lệnh điều khiển thiết bị (CLI Shell):** Lập trình nhận dạng chuỗi ký tự kết thúc bằng ký tự xuống dòng Enter (`\r\n`) để phân tích và thực thi các câu lệnh tương tác trực tiếp với các tài nguyên trên kit: `LED D1 ON`, `LED D1 OFF`, `LED D1 TOGGLE`, `LED D3 ON`, `LED D3 OFF`, `STATUS`, `HELP`.
> 3. **Hệ thống thu thập dữ liệu an toàn bằng Hàng đợi vòng (Ring Buffer):** Xây dựng cấu trúc dữ liệu Ring Buffer $128\text{ bytes}$ chạy ngầm trong ngắt `USART1_IT_RXNE`, xử lý triệt để bài toán tràn bộ đệm (Overrun Error — `ORE`) khi máy tính truyền dữ liệu liên tục ở tốc độ cao.
> 
> Triển khai bài toán bằng hai phương pháp song song: **Bare-metal CMSIS** (tính toán thanh ghi tốc độ `USART_BRR`, cấu hình `CR1`, `CR2`, `SR`, `DR`) và **Thư viện chuẩn HAL** kết hợp phần mềm STM32CubeMX.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. **Làm chủ cấu trúc khung truyền UART (8N1):** Giải thích cặn kẽ vai trò của Start bit, 8 bit dữ liệu truyền từ LSB đến MSB, và Stop bit ở mức logic High.
> 2. **Tính toán chính xác thanh ghi Baudrate `USART_BRR`:** Nắm vững công thức chia tần số bus APB2 ($84\text{ MHz}$), tính toán phần nguyên `DIV_Mantissa` và phần thập phân `DIV_Fraction` cho các tốc độ $9600, 115200\text{ bps}$ với sai số $< 0.1\%$.
> 3. **Hiểu bản chất cấu trúc đệm kép (Double-Buffering - RM0090):** Phân biệt rạch ròi sự khác nhau giữa cờ `TXE` (bộ đệm phát rỗng) và cờ `TC` (truyền hoàn tất trên chân vật lý); cờ `RXNE` (bộ đệm nhận sẵn sàng) và cờ lỗi tràn `ORE`.
> 4. **Thành thạo kỹ thuật chuyển hướng `printf`:** Tái định nghĩa hàm cấp thấp xuất ký tự trên môi trường Keil MDK (bật MicroLIB) và GCC/STM32CubeIDE.
> 5. **Làm chủ cấu trúc dữ liệu Hàng đợi vòng (Ring Buffer):** Thiết kế bộ nhớ đệm an toàn với 2 con trỏ `head` và `tail`, giải phóng CPU khỏi sự chờ đợi polling thời gian thực.
> 6. **Điều khiển và giám sát Kit F4VE qua giao diện dòng lệnh CLI:** Điều khiển đèn LED D1 Onboard (**PA6** — Active-Low), LED D3 Onboard (**PA7** — Active-Low) và phản hồi trạng thái nút bấm **WK_UP** (**PA0** — Active-High).
> 7. **Lập trình Bare-metal CMSIS và HAL chuyên nghiệp:** Cấu hình chân GPIO Alternate Function `AF7`, thiết lập thanh ghi `USART1->CR1`, cho phép ngắt trong NVIC và viết hàm phục vụ ngắt `USART1_IRQHandler`.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn nút WK_UP (PA0), LED D1 (PA6), LED D3 (PA7) |
| 2 | Module nạp & giao tiếp UART | Module USB-to-UART TTL (chip CH340G, CP2102 hoặc FT232) | 01 | **Chọn jumper mức logic 3.3V** |
| 3 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Kết nối qua header SWD P1 |
| 4 | Cáp kết nối | Cáp Micro-USB, cáp bus cái - cái nhiều màu | 01 bộ | Cấp nguồn và nối tín hiệu TX/RX/GND |
| 5 | Phần mềm Serial Terminal | Tera Term, PuTTY, Hercules hoặc RealTerm | 01 | Cấu hình: `115200 8N1`, không điều khiển luồng |
| 6 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt driver ST-Link và driver USB-TTL |

### 1.2 Sơ đồ kết nối phần cứng và phân định chân

| Tín hiệu kết nối | Chân STM32 | Chức năng UART | Chân Module USB-TTL | Ghi chú kỹ thuật |
|:---|:---|:---|:---|:---|
| **Đường truyền phát TX** | **PA9 (Pin 68)** | `USART1_TX` (AF7) | **Chân RXD** | **Phải đấu chéo:** TX vi điều khiển nối vào RXD máy tính |
| **Đường tiếp nhận RX** | **PA10 (Pin 69)**| `USART1_RX` (AF7) | **Chân TXD** | **Phải đấu chéo:** RX vi điều khiển nối vào TXD máy tính |
| **Mass chung (GND)** | **GND Kit** | Mass hệ thống | **Chân GND** | **Phải nối chung cực âm mass GND** |
| **Đèn LED D1 trên kit** | **PA6 (Pin 31)** | GPIO Output | LED D1 trên kit | Active-Low, điều khiển qua lệnh `LED D1 ON` / `LED D1 OFF` |
| **Đèn LED D3 trên kit** | **PA7 (Pin 32)** | GPIO Output | LED D3 trên kit | Active-Low, điều khiển qua lệnh `LED D3 ON` / `LED D3 OFF` |
| **Nút bấm WK_UP Onboard**| **PA0 (Pin 23)** | GPIO Input | Nút WK_UP | Active-High, đọc trạng thái phản hồi qua lệnh `STATUS` |

```text
                       SƠ ĐỒ ĐẤU DÂY GIAO TIẾP VỚI MÁY TÍNH
 ┌───────────────────────────┐                     ┌───────────────────────────┐
 │   KIT STM32F407VET6       │                     │    MODULE USB-TO-TTL      │
 │                           │                     │    (CH340 / CP2102)       │
 │   PA9  (USART1_TX) ───────┼────────────────────►│ RXD (Đầu nhận máy tính)   │
 │   PA10 (USART1_RX) ◄──────┼─────────────────────┼ TXD (Đầu phát máy tính)   │
 │   GND  (Mass chung) ──────┼─────────────────────┤ GND (Tiếp địa chung)      │
 │                           │                     └─────────────┬─────────────┘
 │   PA6  (LED D1 Onboard) ──┼──► [Active-Low]                   │ Cổng cắm USB
 │   PA7  (LED D3 Onboard) ──┼──► [Active-Low]                   ▼
 │   PA0  (WK_UP Onboard)────┼──► [Active-High]         MÁY TÍNH (PC / LAPTOP)
 └───────────────────────────┘                          Mở Terminal (Tera Term / PuTTY)
                                                        Cấu hình: 115200 bps, 8N1
```

> [!IMPORTANT] **HAI NGUYÊN TẮC AN TOÀN CỐT LÕI KHI ĐẤU NỐI UART:**
> 1. **Phải đấu chéo cặp tín hiệu thu phát:** Chân phát của bên này phải đưa vào chân nhận của bên kia (`TX của STM32 → RXD của Module USB-TTL` và `RX của STM32 ← TXD của Module USB-TTL`). Nếu cắm thẳng song song (TX nối TX, RX nối RX), hai ngõ ra sẽ xung đột và không thể truyền nhận dữ liệu.
> 2. **Tuyệt đối không nối chân 5V của module USB-TTL vào kit:** Kit STM32F407VET6 đã được cấp nguồn qua cổng Micro-USB độc lập. Do đó, giữa kit và module USB-TTL **chỉ được nối đúng 3 dây: TX, RX và GND**. Nếu nối thêm dây 5V, hai nguồn USB từ máy tính sẽ đấu song song gây chênh áp, có thể làm cháy cổng USB của máy tính hoặc nổ diode cách ly trên bo mạch! Jumper trên module USB-TTL phải đặt ở nấc **3.3V**.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI (RM0090)

### 2.1 Xung nhịp và Phân bổ Bus ngoại vi

Khối ngoại vi `USART1` nằm trên trục bus ngoại vi tốc độ cao **APB2**. Khi vi điều khiển vận hành ở cấu hình chuẩn HSE $8\text{ MHz}$ với $\text{SYSCLK} = 168\text{ MHz}$, tần số bus APB2 là:
$$F_{\text{PCLK2}} = 84\text{ MHz} = 84.000.000\text{ Hz}$$

### 2.2 Sơ đồ khối chức năng ngoại vi USART (RM0090 Figure 296)

![Sơ đồ khối chức năng ngoại vi USART RM0090](../images/lab12a/fig_296_usart_block_diagram.png)

*Hình 12A.1: Sơ đồ khối kiến trúc bên trong ngoại vi USART gồm khối điều khiển xung nhịp Baud rate generator, thanh ghi đệm phát TDR/thanh ghi dịch TSR và thanh ghi đệm nhận RDR/thanh ghi dịch RSR (Trích xuất từ RM0090 Figure 296).*

### 2.3 Định dạng khung truyền dữ liệu UART (RM0090 Figure 297)

![Định dạng độ dài từ dữ liệu 8-bit và 9-bit RM0090](../images/lab12a/fig_297_word_length.png)

*Hình 12A.2: Cấu trúc khung truyền dữ liệu UART trong chế độ 8-bit và 9-bit dữ liệu kèm bit chẵn lẻ Parity (Trích xuất từ RM0090 Figure 297).*

Khung truyền chuẩn **8N1** gồm có:
- **1 Start Bit:** Mức logic LOW ($0\text{ V}$), báo hiệu khởi đầu khung truyền.
- **8 Data Bits:** Truyền nối tiếp từ bit có trọng số thấp nhất (LSB — bit 0) tới bit có trọng số cao nhất (MSB — bit 7).
- **No Parity:** Không sử dụng bit kiểm tra chẵn lẻ.
- **1 Stop Bit:** Mức logic HIGH ($3.3\text{ V}$), kết thúc khung truyền và đưa đường dây về trạng thái rỗi (IDLE).

### 2.4 Giản đồ thời gian truyền ký tự và Ý nghĩa cờ TXE / TC (RM0090 Figure 299)

![Giản đồ thời gian truyền ký tự cờ TXE và TC RM0090](../images/lab12a/fig_299_txe_tc_behavior.png)

*Hình 12A.3: Giản đồ thời gian truyền dữ liệu qua UART minh họa thời điểm cờ TXE bật khi dữ liệu chuyển từ TDR vào thanh ghi dịch, và cờ TC bật khi Stop bit truyền xong hoàn toàn (Trích xuất từ RM0090 Figure 299).*

- **Cờ `TXE` (Transmit Data Register Empty):** Bật lên $1$ ngay khi byte dữ liệu từ thanh ghi đệm `TDR` được chuyển sang thanh ghi dịch `TSR`. Lúc này CPU có thể nạp ngay byte tiếp theo vào `TDR` mà không cần đợi byte cũ truyền xong trên chân vật lý (cơ chế đệm kép Double-Buffering).
- **Cờ `TC` (Transmission Complete):** Chỉ bật lên $1$ khi toàn bộ khung truyền (bao gồm cả Stop bit) đã xuất hoàn toàn ra khỏi chân `TX`. Trong truyền thông RS-485 bán song công, **phải chờ cờ `TC = 1`** thì mới được phép đảo chân điều khiển chiều thu phát!

### 2.5 Tính toán thanh ghi `USART1->BRR` ở tốc độ 115200 bps

Với chế độ lấy mẫu mặc định $\text{OVER8} = 0$ (Lấy mẫu dư 16 lần):
$$\text{USARTDIV} = \frac{F_{\text{PCLK2}}}{16 \times \text{Baudrate}} = \frac{84.000.000}{16 \times 115200} = \frac{84.000.000}{1.843.200} \approx 45.572916$$

1. **Phần nguyên (Mantissa):**
   $$\text{DIV-Mantissa} = 45 = 0\text{x}2\text{D}$$
2. **Phần thập phân quy đổi 4-bit (Fraction):**
   $$\text{DIV-Fraction} = \text{round}(0.572916 \times 16) = \text{round}(9.166) = 9 = 0\text{x}9$$
3. **Giá trị nạp vào thanh ghi `USART1->BRR`:**
   $$\text{USART1->BRR} = (45 \ll 4) \mid 9 = 0\text{x}02\text{D}9$$
4. **Sai số tốc độ thực tế:**
   $$\text{Baud}_{\text{thực}} = \frac{84.000.000}{16 \times (45 + 9/16)} = 115226.33\text{ bps} \Longrightarrow \text{Sai số} = +0.022\% \text{ (Rất nhỏ, đảm bảo liên lạc tin cậy)}$$

---

## 3. THỰC HÀNH PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

Trong chương trình Bare-metal:
- Định tuyến PA9 sang `USART1_TX` (AF7) và PA10 sang `USART1_RX` (AF7).
- Cấu hình đèn LED D1 (PA6) và LED D3 (PA7) ở chế độ Active-Low.
- Cấu hình nút nhấn Onboard WK_UP (PA0) ở chế độ Input Pull-down.
- Xây dựng Ring Buffer an toàn và trình xử lý lệnh CLI.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 12A – PHẦN 1: BARE-METAL CMSIS
 * Ngoại vi: USART1 (PA9: TX, PA10: RX), Baud 115200 8N1
 * Kit: STM32F407VET6 (F4VE Black Board LQFP100)
 * ============================================================================== */

#include "stm32f4xx.h"
#include <stdio.h>
#include <string.h>

#define RING_BUF_SIZE 128

/* Cấu trúc dữ liệu Hàng đợi vòng (Ring Buffer) */
typedef struct {
    uint8_t buffer[RING_BUF_SIZE];
    volatile uint16_t head;
    volatile uint16_t tail;
} RingBuffer_t;

RingBuffer_t rx_ring = {{0}, 0, 0};
char cmd_line[64];
uint8_t cmd_pos = 0;

/**
 * @brief Cấu hình Clock hệ thống 168 MHz từ HSE 8 MHz
 */
void SystemClock_Config_168MHz(void) {
    RCC->CR |= RCC_CR_HSEON;
    while (!(RCC->CR & RCC_CR_HSERDY));

    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    PWR->CR |= PWR_CR_VOS;

    FLASH->ACR = FLASH_ACR_ICEN | FLASH_ACR_DCEN | FLASH_ACR_LATENCY_5WS;

    /* HCLK = 168 MHz, PCLK1 = 42 MHz, PCLK2 = 84 MHz */
    RCC->CFGR |= RCC_CFGR_HPRE_DIV1 | RCC_CFGR_PPRE1_DIV4 | RCC_CFGR_PPRE2_DIV2;

    /* PLL: M=4, N=168, P=2 (168 MHz) */
    RCC->PLLCFGR = (4U << RCC_PLLCFGR_PLLM_Pos) |
                   (168U << RCC_PLLCFGR_PLLN_Pos) |
                   (0U << RCC_PLLCFGR_PLLP_Pos) |
                   RCC_PLLCFGR_PLLSRC_HSE;

    RCC->CR |= RCC_CR_PLLON;
    while (!(RCC->CR & RCC_CR_PLLRDY));

    RCC->CFGR &= ~RCC_CFGR_SW;
    RCC->CFGR |= RCC_CFGR_SW_PLL;
    while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL);
}

/**
 * @brief Khởi tạo các chân GPIO cho hệ thống
 */
void GPIO_Init_BareMetal(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* 1. PA9 (TX) và PA10 (RX): Alternate Function AF7 (MODER = 10b) */
    GPIOA->MODER &= ~((3U << (9 * 2)) | (3U << (10 * 2)));
    GPIOA->MODER |=  ((2U << (9 * 2)) | (2U << (10 * 2)));
    GPIOA->AFR[1] |= (7U << ((9 - 8) * 4)) | (7U << ((10 - 8) * 4)); // AF7
    GPIOA->OSPEEDR |= (2U << (9 * 2)); // High speed
    GPIOA->PUPDR  |= (1U << (10 * 2)); // Pull-up cho chân RX tránh trôi nổi

    /* 2. PA6 (LED D1) và PA7 (LED D3): Output Push-pull (Active-Low) */
    GPIOA->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOA->MODER |=  ((1U << (6 * 2)) | (1U << (7 * 2)));
    GPIOA->BSRR = (1U << 6) | (1U << 7); // Ban đầu tắt cả hai LED (mức High 3.3V)

    /* 3. PA0 (Nút WK_UP Onboard): Input Pull-down (Active-High) */
    GPIOA->MODER &= ~(3U << (0 * 2));
    GPIOA->PUPDR &= ~(3U << (0 * 2));
    GPIOA->PUPDR |=  (2U << (0 * 2)); // Pull-down
}

/**
 * @brief Khởi tạo USART1 tốc độ 115200 bps
 */
void USART1_Init_BareMetal(void) {
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* Baudrate = 115200 bps (F_PCLK2 = 84 MHz) -> BRR = 0x02D9 */
    USART1->BRR = (45U << USART_BRR_DIV_Mantissa_Pos) | (9U << USART_BRR_DIV_Fraction_Pos);

    /* Cấu hình khung truyền: 8-bit data, 1 Stop, No Parity */
    USART1->CR1 &= ~(USART_CR1_M | USART_CR1_PCE);
    USART1->CR2 &= ~(USART_CR2_STOP);

    /* Bật ngắt nhận dữ liệu RXNE */
    USART1->CR1 |= USART_CR1_RXNEIE;
    NVIC_SetPriority(USART1_IRQn, 1);
    NVIC_EnableIRQ(USART1_IRQn);

    /* Kích hoạt Bộ phát (TE), Bộ nhận (RE) và Bật USART1 (UE) */
    USART1->CR1 |= (USART_CR1_TE | USART_CR1_RE | USART_CR1_UE);
}

void USART1_SendChar(char c) {
    while (!(USART1->SR & USART_SR_TXE)); // Chờ bộ đệm TDR rỗng
    USART1->DR = (uint8_t)c;
}

void USART1_SendString(const char *str) {
    while (*str) {
        USART1_SendChar(*str++);
    }
}

/* Chuyển hướng printf cho môi trường Keil MDK (bật MicroLIB) */
int fputc(int ch, FILE *f) {
    USART1_SendChar((char)ch);
    return ch;
}

/* Chuyển hướng cho GCC / STM32CubeIDE */
int __io_putchar(int ch) {
    USART1_SendChar((char)ch);
    return ch;
}

/**
 * @brief Trình phục vụ ngắt USART1 nhận dữ liệu vào Ring Buffer
 */
void USART1_IRQHandler(void) {
    if (USART1->SR & USART_SR_RXNE) {
        uint8_t data = (uint8_t)USART1->DR;

        uint16_t next_head = (rx_ring.head + 1) % RING_BUF_SIZE;
        if (next_head != rx_ring.tail) {
            rx_ring.buffer[rx_ring.head] = data;
            rx_ring.head = next_head;
        }
        /* Nếu buffer đầy, byte mới bị bỏ qua để bảo vệ dữ liệu cũ */
    }
}

/**
 * @brief Lấy một byte ra khỏi Ring Buffer
 */
int RingBuffer_GetChar(uint8_t *ch) {
    if (rx_ring.head == rx_ring.tail) return 0; // Buffer rỗng
    *ch = rx_ring.buffer[rx_ring.tail];
    rx_ring.tail = (rx_ring.tail + 1) % RING_BUF_SIZE;
    return 1;
}

/**
 * @brief Xử lý chuỗi lệnh điều khiển CLI
 */
void Process_Command(char *cmd) {
    if (strcmp(cmd, "LED D1 ON") == 0) {
        GPIOA->BSRR = (1U << (6 + 16)); // Kéo PA6 xuống 0V (BẬT)
        printf("[OK] Onboard LED D1 (PA6) turned ON.\r\n");
    } else if (strcmp(cmd, "LED D1 OFF") == 0) {
        GPIOA->BSRR = (1U << 6);        // Kéo PA6 lên 3.3V (TẮT)
        printf("[OK] Onboard LED D1 (PA6) turned OFF.\r\n");
    } else if (strcmp(cmd, "LED D1 TOGGLE") == 0) {
        GPIOA->ODR ^= (1U << 6);
        printf("[OK] Onboard LED D1 (PA6) toggled.\r\n");
    } else if (strcmp(cmd, "LED D3 ON") == 0) {
        GPIOA->BSRR = (1U << (7 + 16)); // Kéo PA7 xuống 0V (BẬT)
        printf("[OK] Onboard LED D3 (PA7) turned ON.\r\n");
    } else if (strcmp(cmd, "LED D3 OFF") == 0) {
        GPIOA->BSRR = (1U << 7);        // Kéo PA7 lên 3.3V (TẮT)
        printf("[OK] Onboard LED D3 (PA7) turned OFF.\r\n");
    } else if (strcmp(cmd, "LED D3 TOGGLE") == 0) {
        GPIOA->ODR ^= (1U << 7);
        printf("[OK] Onboard LED D3 (PA7) toggled.\r\n");
    } else if (strcmp(cmd, "STATUS") == 0) {
        uint8_t btn = (GPIOA->IDR & (1U << 0)) ? 1 : 0;
        uint8_t led1 = (GPIOA->ODR & (1U << 6)) ? 0 : 1; // Active-Low: 0V là bật
        uint8_t led2 = (GPIOA->ODR & (1U << 7)) ? 0 : 1;
        printf("[STATUS] Core: 168MHz | LED D1: %s | LED D3: %s | WK_UP Button: %s\r\n",
               led1 ? "ON" : "OFF", led2 ? "ON" : "OFF", btn ? "PRESSED" : "RELEASED");
    } else if (strcmp(cmd, "HELP") == 0) {
        printf("--- DANH SACH LENH CLI HO TRO ---\r\n");
        printf("  LED D1 ON / LED D1 OFF / LED D1 TOGGLE : Bat / tat / dao trang thai LED D1 (PA6)\r\n");
        printf("  LED D3 ON / LED D3 OFF / LED D3 TOGGLE : Bat / tat / dao trang thai LED D3 (PA7)\r\n");
        printf("  STATUS                                 : Xem trang thai LED, Nut bam va CPU\r\n");
        printf("  HELP                                   : Huong dan su dung\r\n");
    } else {
        printf("[ERROR] Lenh '%s' khong hop le! Go 'HELP' de xem huong dan.\r\n", cmd);
    }
}

int main(void) {
    SystemClock_Config_168MHz();
    GPIO_Init_BareMetal();
    USART1_Init_BareMetal();

    printf("\r\n==========================================\r\n");
    printf("   STM32F407 BARE-METAL UART CLI READY    \r\n");
    printf("   Baudrate: 115200 bps | Format: 8N1     \r\n");
    printf("==========================================\r\n");
    printf("Nhap lenh ('HELP' de xem huong dan):\r\n> ");

    uint8_t received_byte = 0;

    while (1) {
        if (RingBuffer_GetChar(&received_byte)) {
            /* 1. Echo lại ký tự người dùng vừa gõ lên màn hình */
            USART1_SendChar((char)received_byte);

            /* 2. Kiểm tra phím Enter (\r hoặc \n) */
            if (received_byte == '\r' || received_byte == '\n') {
                USART1_SendString("\r\n");
                if (cmd_pos > 0) {
                    cmd_line[cmd_pos] = '\0';
                    Process_Command(cmd_line);
                    cmd_pos = 0;
                }
                USART1_SendString("> ");
            } else if (cmd_pos < sizeof(cmd_line) - 1) {
                cmd_line[cmd_pos++] = (char)received_byte;
            }
        }
    }
}
```

---

## 4. THỰC HÀNH PHẦN 2: LẬP TRÌNH VỚI STM32CUBEMX VÀ HAL

### 4.1 Các bước cấu hình trên STM32CubeMX

1. **Cấu hình xung nhịp Clock hệ thống:**
   - Thạch anh ngoài HSE $8\text{ MHz}$, PLL $M=4, N=168, P=2 \rightarrow \text{SYSCLK} = 168\text{ MHz}$, $\text{APB2} = 84\text{ MHz}$.
2. **Cấu hình USART1:**
   - Mở mục `Connectivity` $\rightarrow$ Chọn `USART1`.
   - `Mode`: Chọn **Asynchronous** (chân `PA9` tự động gán TX, chân `PA10` tự động gán RX).
   - Trong tab **Parameter Settings**:
     - `Baud Rate`: `115200 Bits/s`.
     - `Word Length`: `8 Bits (including Parity)`.
     - `Parity`: `None`.
     - `Stop Bits`: `1`.
     - `Over Sampling`: `16 Samples`.
   - Trong tab **NVIC Settings**:
     - Tích chọn `USART1 global interrupt` $\rightarrow$ `Enabled`.
3. **Cấu hình chân GPIO trên kit:**
   - `PA6, PA7`: Đặt làm `GPIO_Output`, chế độ `Push-Pull`, mặc định mức `High` (Tắt đèn).
   - `PA0`: Đặt làm `GPIO_Input` với chế độ `Pull-down` (Nút nhấn Onboard `WK_UP`).

### 4.2 Mã nguồn hoàn chỉnh trong Keil C (Thư viện chuẩn HAL)

Trong file `main.c`:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
#include <stdio.h>
#include <string.h>
/* USER CODE END Includes */

/* USER CODE BEGIN PV */
extern UART_HandleTypeDef huart1;
uint8_t rx_temp = 0;
char cli_buffer[64];
uint8_t cli_index = 0;
/* USER CODE END PV */

/* USER CODE BEGIN 0 */
/**
 * @brief Chuyển hướng printf cho HAL
 */
int __io_putchar(int ch) {
    HAL_UART_Transmit(&huart1, (uint8_t *)&ch, 1, 10);
    return ch;
}

/**
 * @brief Xử lý lệnh CLI trong thư viện HAL
 */
void Process_Command_HAL(char *cmd) {
    if (strcmp(cmd, "LED D1 ON") == 0) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET); // BẬT LED D1
        printf("[HAL-OK] Onboard LED D1 (PA6) turned ON.\r\n");
    } else if (strcmp(cmd, "LED D1 OFF") == 0) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);   // TẮT LED D1
        printf("[HAL-OK] Onboard LED D1 (PA6) turned OFF.\r\n");
    } else if (strcmp(cmd, "LED D3 ON") == 0) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET); // BẬT LED D3
        printf("[HAL-OK] Onboard LED D3 (PA7) turned ON.\r\n");
    } else if (strcmp(cmd, "LED D3 OFF") == 0) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET);   // TẮT LED D3
        printf("[HAL-OK] Onboard LED D3 (PA7) turned OFF.\r\n");
    } else if (strcmp(cmd, "STATUS") == 0) {
        GPIO_PinState btn = HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0);
        printf("[HAL-STATUS] Core: 168MHz | WK_UP Button: %s\r\n",
               (btn == GPIO_PIN_SET) ? "PRESSED" : "RELEASED");
    } else {
        printf("[HAL-ERR] Unknown command: '%s'. Type 'HELP' for info.\r\n", cmd);
    }
}

/**
 * @brief Callback ngắt nhận UART hoàn tất của HAL
 */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart) {
    if (huart->Instance == USART1) {
        /* Echo lại ký tự lên màn hình */
        HAL_UART_Transmit(&huart1, &rx_temp, 1, 10);

        if (rx_temp == '\r' || rx_temp == '\n') {
            printf("\r\n");
            if (cli_index > 0) {
                cli_buffer[cli_index] = '\0';
                Process_Command_HAL(cli_buffer);
                cli_index = 0;
            }
            printf("> ");
        } else if (cli_index < sizeof(cli_buffer) - 1) {
            cli_buffer[cli_index++] = (char)rx_temp;
        }

        /* Tiếp tục kích hoạt nhận byte tiếp theo trong ngắt */
        HAL_UART_Receive_IT(&huart1, &rx_temp, 1);
    }
}
/* USER CODE END 0 */

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_USART1_UART_Init();

    /* USER CODE BEGIN 2 */
    /* Mặc định tắt hai LED trên kit (Active-Low: Mức High 3.3V) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET);

    printf("\r\n*** STM32F407 HAL UART CLI STARTED (115200 8N1) ***\r\n> ");
    HAL_UART_Receive_IT(&huart1, &rx_temp, 1);
    /* USER CODE END 2 */

    while (1) {
        /* Vòng lặp chính hoàn toàn rảnh tay */
        HAL_Delay(100);
    }
}
```

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Bài kiểm tra Loopback tự động (Self-Test trước khi nối PC)

Trước khi cắm vào máy tính, có thể tự kiểm tra khối truyền nhận của vi điều khiển bằng cách:
1. Rút module USB-TTL ra.
2. Dùng một dây bus cắm nối tắt chân **PA9 (TX)** sang chân **PA10 (RX)**.
3. Cho vi điều khiển gửi chuỗi ký tự test `"TEST_OK\r\n"`, sau đó đọc lại từ Ring Buffer. Nếu dữ liệu thu được trùng khớp $100\%$, chứng tỏ ngoại vi USART1 và thuật toán Ring Buffer hoạt động chính xác.

### 5.2 Bảng kiểm thử dòng lệnh CLI Serial Terminal

Kết nối module USB-TTL với máy tính, mở phần mềm Tera Term hoặc PuTTY và ghi nhận kết quả:

| Lệnh gửi từ máy tính | Chuỗi phản hồi từ STM32 | Trạng thái phần cứng thực tế | Kết quả đánh giá |
|:---|:---|:---|:---:|
| `LED D1 ON` | `[OK] Onboard LED D1 (PA6) turned ON.` | Đèn LED D1 (D1) trên kit phát sáng | ✅ Đạt |
| `LED D1 OFF` | `[OK] Onboard LED D1 (PA6) turned OFF.` | Đèn LED D1 (D1) trên kit tắt | ✅ Đạt |
| `LED D3 ON` | `[OK] Onboard LED D3 (PA7) turned ON.` | Đèn LED D3 (D3) trên kit phát sáng | ✅ Đạt |
| `STATUS` | `[STATUS] Core: 168MHz...` | Hiển thị đúng trạng thái nút WK_UP khi bấm/nhả | ✅ Đạt |

### 5.3 Đo kiểm dạng sóng UART trên máy hiện sóng Oscilloscope

1. Kẹp que đo Oscilloscope vào chân **PA9** (`USART1_TX`), kẹp Mass vào **GND** của kit.
2. Cho vi điều khiển gửi liên tục ký tự chữ hoa `'U'` (`Mã ASCII 0x55 = 01010101b`). Do xen kẽ các bit 0 và 1, tín hiệu trên chân TX sẽ có dạng sóng vuông tuần hoàn liên tục.
3. Đo độ rộng của một bit trên màn hình Oscilloscope:
   $$T_{\text{bit}} = \frac{1}{115200\text{ bps}} \approx 8.68\text{ }\mu\text{s}$$
   Nếu độ rộng đo được nằm trong khoảng $8.65\text{ }\mu\text{s} - 8.70\text{ }\mu\text{s}$, tốc độ Baudrate của hệ thống hoàn toàn chuẩn xác.

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Màn hình Terminal hiện toàn ký tự lạ, ký tự rác (Mojibake)** | • Cài đặt Baudrate trên Terminal khác với mã nguồn (ví dụ Terminal 9600 trong khi code 115200).<br>• Tính sai `USART_BRR` do cấu hình sai tần số xung nhịp bus APB2 ($84\text{ MHz}$).<br>• Chưa nối chung mass GND giữa module USB-TTL và kit F4VE. | • Cấu hình lại phần mềm Terminal đúng tốc độ **115200**, định dạng **8N1**.<br>• Kiểm tra lại giá trị nạp vào `USART1->BRR = 0x02D9`.<br>• Bắt buộc kiểm tra dây nối mass GND giữa kit và module. |
| **2. Không gửi hoặc nhận được dữ liệu (Màn hình im lặng hoàn toàn)** | • Đấu nối thẳng chân: TX nối TX, RX nối RX thay vì đấu chéo.<br>• Chưa cắm đúng cổng COM trong Device Manager.<br>• Quên kích hoạt bit `TE` và `RE` trong thanh ghi `USART_CR1`. | • Hoán đổi lại 2 dây: `PA9 (TX) → RXD` và `PA10 (RX) ← TXD`.<br>• Kiểm tra lại cổng COM trong Device Manager của Windows.<br>• Xác nhận `USART1->CR1 \|= USART_CR1_TE \| USART_CR1_RE \| USART_CR1_UE`. |
| **3. Bị mất ký tự hoặc lỗi tràn Overrun (`ORE = 1`) khi gửi nhanh** | • CPU xử lý tác vụ khác quá lâu khiến byte mới đến đè lên byte cũ trong khi chưa đọc `DR`.<br>• Kích thước Ring Buffer quá nhỏ so với gói tin gửi đến. | • Tăng kích thước Ring Buffer lên $256\text{ bytes}$.<br>• Đảm bảo ISR chỉ làm nhiệm vụ nạp byte vào Ring Buffer, đẩy việc xử lý chuỗi ra vòng lặp ngoài `main()`. |
| **4. Hàm `printf()` không xuất được dữ liệu ra màn hình** | • Chưa kích hoạt chế độ `Use MicroLIB` trong phần cài đặt Target của Keil MDK.<br>• Chưa cài đặt hàm chuyển hướng `fputc()` hoặc `__io_putchar()`. | • Mở `Options for Target` $\rightarrow$ Tab `Target` $\rightarrow$ Tích chọn ô **Use MicroLIB**.<br>• Đảm bảo mã nguồn đã có định nghĩa hàm `fputc(int ch, FILE *f)`. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Phân biệt sự khác nhau giữa hai cờ trạng thái `TXE` và `TC` trong thanh ghi `USART_SR` (RM0090 Figure 299). Trong bài toán truyền thông bán song công RS-485, tại sao bắt buộc phải đợi cờ `TC = 1` rồi mới được chuyển chân điều khiển chiều sang chế độ nhận?
   - *Gợi ý trả lời:* Cờ `TXE` (Transmit Data Register Empty) báo hiệu thanh ghi đệm `TDR` đã rỗng vì dữ liệu đã được nạp sang thanh ghi dịch `TSR`, nhưng lúc này byte đó vẫn đang được phát ra chân vật lý. Cờ `TC` (Transmission Complete) chỉ bật lên khi toàn bộ byte dữ liệu (kể cả Stop bit) đã hoàn tất xuất ra đường truyền. Trong chuẩn RS-485, nếu đảo chân DE/RE sang chế độ nhận khi mới có `TXE = 1`, các bit cuối cùng của khung truyền sẽ bị ngắt cụt ngay lập tức, làm máy nhận phía đối diện bị lỗi khung (Framing Error).
2. **Câu 2:** Giả sử vi điều khiển nhận liên tục một chuỗi $500\text{ bytes}$ dữ liệu ở tốc độ cao $921600\text{ bps}$. Nếu không sử dụng Ring Buffer hay DMA, hiện tượng gì sẽ xảy ra? Hãy giải thích cơ chế sinh lỗi của cờ `ORE`.
   - *Gợi ý trả lời:* Ở tốc độ $921600\text{ bps}$, một byte truyền mất chưa tới $11\text{ }\mu\text{s}$. Nếu không có Ring Buffer hoặc DMA chuyển dữ liệu ngầm, khi byte mới hoàn tất nạp vào thanh ghi `RDR` mà byte trước đó chưa được CPU đọc ra kịp thời, phần cứng sẽ kích hoạt cờ lỗi tràn `ORE` (Overrun Error) và byte mới bị ghi đè làm mất dữ liệu.
3. **Câu 3:** Trình bày nguyên lý hoạt động của ngắt phát hiện đường rỗi (`IDLE Line Interrupt`). Tại sao kỹ thuật IDLE kết hợp DMA lại là giải pháp tối ưu nhất cho bài toán nhận gói tin có độ dài biến đổi?
   - *Gợi ý trả lời:* Khi trên đường truyền RX không có dữ liệu mới trong khoảng thời gian tương đương với độ dài một khung truyền (khoảng 10 bit time), phần cứng tự động bật cờ `IDLE`. Khi phối hợp với DMA nhận dữ liệu vào bộ đệm, CPU không cần ngắt từng byte mà chỉ cần thức giấc một lần duy nhất khi cờ IDLE bật lên để biết một gói tin hoàn chỉnh đã đến, từ đó lấy ra số byte đã nhận mà không cần biết trước chiều dài gói tin.
4. **Câu 4:** Tại sao trên kit STM32F407VET6, đèn LED D1 (PA6) và LED D3 (PA7) cần lệnh kéo xuống mức Low (0V) thì đèn mới phát sáng?
   - *Gợi ý trả lời:* Mạch đèn LED Onboard trên kit STM32F407VET6 được đấu kiểu cực thu hở / kéo dòng (Active-Low): cực Anode của đèn LED được nối lên nguồn $3.3\text{ V}$, còn cực Cathode nối vào chân vi điều khiển. Do đó, chân GPIO phải xuất mức logic LOW ($0\text{ V}$) để tạo ra chênh lệch điện áp làm diode phát quang thông mạch và phát sáng.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Bổ sung lệnh kiểm soát tần số nhấp nháy đèn):**
   - Mở rộng trình thông dịch CLI với câu lệnh: `LED D1 BLINK <T_ms>` (Ví dụ: `LED D1 BLINK 500`).
   - Viết logic phân tích chuỗi (parsing tham số số nguyên) và sử dụng Soft Timer hoặc SysTick để nhấp nháy đèn LED D1 theo chu kỳ người dùng yêu cầu mà không làm treo vòng lặp UART.
2. **Thử thách 2 (Hệ thống bảo mật dòng lệnh bằng mật khẩu):**
   - Thiết lập trạng thái `LOCKED` khi khởi động.
   - Người dùng phải nhập đúng câu lệnh `LOGIN 1234` thì hệ thống mới mở khóa và cho phép thực thi các lệnh điều khiển phần cứng.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Cấu hình USART1 & Baudrate** | Tính đúng $BRR = 0x02D9$ tạo tốc độ $115200\text{ bps}$, định tuyến đúng PA9/PA10 sang AF7, giao tiếp dữ liệu chuẩn xác | Giao tiếp được nhưng bị sai số tốc độ hoặc tính sai thanh ghi BRR | Không giao tiếp được UART, dữ liệu bị rác toàn bộ |
| **Xây dựng Ring Buffer & Ngắt** | Xây dựng mảng đệm vòng an toàn có con trỏ head/tail, ngắt RXNE hoạt động ổn định không mất ký tự | Có làm bộ đệm nhưng chưa xử lý đúng hiện tượng xoay vòng (modulo) | Chưa áp dụng Ring Buffer, đọc dữ liệu bằng polling chặn |
| **Xây dựng CLI & Điều khiển kit** | Nhận diện chuỗi lệnh mượt mà, điều khiển chính xác LED D1 (PA6), LED D3 (PA7) Active-Low và đọc phím WK_UP (PA0) | Thực thi được lệnh nhưng xử lý chuỗi còn lỗi khi gõ sai hoặc bị tràn buffer | Không điều khiển được phần cứng qua dòng lệnh CLI |
| **An toàn phần cứng & Khớp kit F4VE** | Nối đúng 3 dây (TX chéo RX, RX chéo TX, chung GND), không nối nguồn 5V vào kit, cấu hình Terminal chuẩn 115200 8N1 | Đấu nối được nhưng chưa giải thích được lý do an toàn nguồn điện | Đấu sai chân, cắm nhầm nguồn gây chập hoặc làm treo kit |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 12 - Truyền thông nối tiếp UART và USART|📖 Lý thuyết Chương 12]] | [[Lab 11A - Chuyen doi ADC da kenh dung DMA va Phat song DAC|← Lab 11A (ADC DMA & DAC)]] | [[Lab 13A - Luu tru cau hinh thiet bi vao bo nho Flash noi vi STM32F4|Bài tiếp: Lab 13A (Flash Lưu trữ) →]]

---
**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_12a #uart #usart #baudrate #ring_buffer #cli #printf #bare_metal #hal #stm32f407vet6 #f4ve #serial_terminal

