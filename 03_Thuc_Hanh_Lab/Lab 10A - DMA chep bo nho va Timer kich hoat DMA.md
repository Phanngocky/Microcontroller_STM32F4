> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 10 - Bộ điều khiển DMA|📖 Lý thuyết Chương 10]] | [[Lab 09A - Input Capture do tan so va do rong xung HC-SR04|← Lab 09A (Input Capture & HC-SR04)]] | [[Lab 11A - Chuyen doi ADC da kenh dung DMA va Phat song DAC|Lab 11A (ADC DMA & DAC) →]]

---

# Bài Thực hành Lab 10A: DMA chép bộ nhớ và Timer kích hoạt DMA

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Thời lượng thực hành:** 2 tiết (90 phút).
> - **Hình thức thực hiện:** Thực hành trên kit vi điều khiển STM32F407VET6 (F4VE Black Board), dùng bộ nạp và gỡ lỗi (ST-Link V2 hoặc tương đương).
> - **Điều kiện tiên quyết:**
>   - Đã học Chương 10: Bộ điều khiển DMA (mục 10.2 đến 10.6).
>   - Đã học Chương 7: Timer (sự kiện cập nhật UEV, bit `UDE`).
>   - Đã hoàn thành Lab 04A (GPIO) và Lab 07A (Timer).
> - **Linh kiện:** Không cần linh kiện ngoài. Chỉ dùng các tài nguyên tích hợp sẵn trên bo mạch kit F4VE: LED D1 (`PA6`), LED D3 (`PA7`), nút nhấn WK_UP (`PA0`) và nút nhấn K1 (`PE3`).

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Bài thực hành gồm hai nội dung kỹ thuật trọng tâm:
> 1. **Chép mảng bộ nhớ sang bộ nhớ bằng DMA2 (Memory-to-Memory):** Đo đạc và so sánh trực quan số chu kỳ xung nhịp CPU giữa hàm phần mềm chuẩn `memcpy()` và phần cứng DMA2 bằng bộ đếm chu kỳ `DWT->CYCCNT`; đồng thời khảo sát cơ chế bắt lỗi phần cứng `TEIF` khi cố ý truy cập vào vùng nhớ cấm CCM RAM.
> 2. **Timer kích hoạt DMA điều khiển GPIO:** Bộ định thời TIM1 phát sinh yêu cầu DMA định kỳ mỗi $0.5\text{ s}$ để DMA2 Stream 5 ghi tuần hoàn các mẫu bit vào thanh ghi `GPIOA->BSRR`, giúp hai đèn LED D1 (PA6) và LED D3 (PA7) nhấp nháy luân phiên nhịp nhàng khi CPU hoàn toàn nghỉ trong chế độ `__WFI()`.
>
> Mỗi phần đều được hướng dẫn triển khai bằng cả hai phương pháp: Lập trình thanh ghi Bare-metal CMSIS và sử dụng Thư viện chuẩn HAL.

---

## 1. MỤC TIÊU VÀ CHUẨN BỊ

### 1.1 Mục tiêu học tập

Sau khi hoàn thành bài Lab này, sinh viên có khả năng:
1. Cấu hình thành thạo một Stream của bộ điều khiển DMA2 ở chế độ Memory-to-Memory bằng cả hai phương pháp: thanh ghi CMSIS và thư viện HAL.
2. Sử dụng bộ đếm chu kỳ lệnh `DWT->CYCCNT` để đo đạc chính xác thời gian thực thi; giải thích rõ sự khác biệt bản chất giữa thời gian CPU chép dữ liệu (`cycles_cpu`) và thời gian CPU khởi động DMA (`cycles_start`).
3. Khai thác sự kiện cập nhật Timer (UEV) kết hợp bit `UDE` để kích hoạt DMA ghi vào thanh ghi `GPIOx_BSRR`; giải thích nguyên nhân kiến trúc Bus Matrix bắt buộc phải sử dụng DMA2 thay vì DMA1.
4. Tái hiện, quan sát và xử lý thành công cờ báo lỗi truyền dữ liệu `TEIF` khi bộ đệm DMA bị đặt sai vào vùng nhớ cấm CCM RAM.

---

### 1.2 Thiết bị và Phần mềm yêu cầu

| STT | Tên thiết bị / Phần mềm | Chức năng & Ghi chú kỹ thuật |
|:---:|:---|:---|
| 1 | Kit STM32F407VET6 (F4VE Black Board) | Tích hợp sẵn LED D1 (PA6), LED D3 (PA7) Active-Low; nút K1 (PE3) Active-Low, nút WK_UP (PA0) Active-High |
| 2 | Mạch nạp và gỡ lỗi ST-Link V2 | Nạp firmware và giám sát biến thời gian thực qua cửa sổ `Live Expressions` |
| 3 | Môi trường lập trình STM32CubeIDE / Keil MDK | Trình biên dịch mã nguồn C và công cụ gỡ lỗi phần cứng |
| 4 | Máy hiện sóng Oscilloscope (Tùy chọn) | Đo kiểm giản đồ dạng sóng xung điều khiển trên chân PA6 và PA7 |

```
                       SƠ ĐỒ BỐ TRÍ LINH KIỆN TRÊN KIT F4VE
      ┌──────────────────────────────────────────────────────────────────┐
      │ [RESET]                            [WK_UP: PA0] (Active HIGH)    │
      │                                    [K1:    PE3] (Active LOW)     │
      │                                                                  │
      │   ┌──────────────┐         ┌────────────────────────┐            │
      │   │ Thạch anh    │         │                        │            │
      │   │ HSE: 8.0 MHz │         │     STM32F407VET6      │            │
      │   └──────────────┘         │       (LQFP100)        │            │
      │                            │                        │            │
      │   [LED D1: PA6] (Active LOW)                                     │
      │   [LED D3: PA7] (Active LOW)                                     │
      │                                                                  │
      │  [Cổng nạp SWD]             [Cổng USART1: PA9/PA10]  [Nguồn 5V] │
      └──────────────────────────────────────────────────────────────────┘
```

> [!NOTE] **Quy chuẩn Cây xung nhịp hệ thống:**
> Toàn bộ các bài thực hành sử dụng xung nhịp hệ thống $SYSCLK = 168\text{ MHz}$ (dựa trên thạch anh ngoài $HSE = 8\text{ MHz}$, nhân tần qua Main PLL). Bus APB2 có bộ chia 2 ($PCLK2 = 84\text{ MHz}$), do đó các Timer trên bus APB2 (bao gồm TIM1) nhận xung nhịp nhân đôi đúng $168\text{ MHz}$.

---

## 2. CƠ SỞ LÝ THUYẾT TÓM TẮT

1. **Chế độ Bộ nhớ sang Bộ nhớ (Memory-to-Memory - M2M):**
   - Chỉ được hỗ trợ độc quyền trên bộ điều khiển **DMA2** (DMA1 không có đường kết nối M2M).
   - Địa chỉ nguồn được nạp vào thanh ghi `DMA_SxPAR`, địa chỉ đích nạp vào `DMA_SxM0AR`.
   - **Bắt buộc phải bật bộ đệm FIFO** (`DMDIS = 1` trong `DMA_SxFCR`).
   - Tuyệt đối không sử dụng chế độ xoay vòng (`Mode = DMA_NORMAL`).
2. **Timer kích hoạt yêu cầu DMA:**
   - Kích hoạt bit `UDE` (Update DMA request Enable) trong thanh ghi `TIMx_DIER` để biến mỗi sự kiện tràn/cập nhật bộ đếm (Update Event - UEV) thành một xung kích hoạt DMA Request phần cứng.
   - Tín hiệu `TIM1_UP` được ánh xạ cố định vào **DMA2 Stream 5, Channel 6**.
3. **Thanh ghi đảo trạng thái nguyên tử `GPIOx_BSRR`:**
   - Bit $0 \dots 15$: Kéo chân lên mức Cao (`BSy`).
   - Bit $16 \dots 31$: Kéo chân xuống mức Thấp (`BRy`).
   - Do LED D1 (PA6) và LED D3 (PA7) trên kit F4VE tích cực mức Thấp (Cathode nối vào chân MCU, Anode nối lên 3.3V qua trở hạn dòng), nên ghi bit `BRy` làm đèn SÁNG và ghi bit `BSy` làm đèn TẮT.
   - Thao tác ghi 32-bit (Word) vào `BSRR` cho phép đảo trạng thái đồng thời cả hai chân PA6 và PA7 trong đúng một chu kỳ bus duy nhất.
4. **Quy tắc an toàn phân vùng bộ nhớ:**
   - Mọi mảng đệm DMA phải được cấp phát trong phân vùng **SRAM1** (`0x2000 0000`) hoặc **SRAM2** (`0x2001 C000`).
   - **CCM RAM (`0x1000 0000`) hoàn toàn không nối với Bus Matrix**, nếu DMA truy cập vào đây sẽ gây ra lỗi `TEIF` ngay lập tức.

---

## 3. PHẦN 1: CHÉP BỘ NHỚ BẰNG DMA2 VÀ ĐO HIỆU NĂNG

### 3.1 Cách 1: Lập trình thanh ghi Bare-metal (CMSIS)

Sinh viên triển khai hàm sao chép bộ nhớ sang bộ nhớ `DMA2_M2M_Copy_BareMetal()` sử dụng `DMA2_Stream0`:

```c
#include "stm32f4xx.h"
#include <string.h>

#define BUF_SIZE 256

/* Hai mảng đệm cấp phát trong SRAM1 */
static uint32_t src[BUF_SIZE];
static uint32_t dst[BUF_SIZE];

void DMA2_M2M_Copy_BareMetal(void)
{
    /* 1. Cấp xung nhịp cho DMA2 */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    /* 2. Tắt Stream 0 và chờ EN về 0 */
    DMA2_Stream0->CR &= ~DMA_SxCR_EN;
    while (DMA2_Stream0->CR & DMA_SxCR_EN) { }

    /* 3. Xóa cờ trạng thái cũ của Stream 0 (Mặt nạ 0x3D) */
    DMA2->LIFCR = (DMA_LIFCR_CTCIF0  | 
                   DMA_LIFCR_CHTIF0  | 
                   DMA_LIFCR_CTEIF0  | 
                   DMA_LIFCR_CDMEIF0 | 
                   DMA_LIFCR_CFEIF0);

    /* 4. Thiết lập địa chỉ nguồn (PAR), đích (M0AR) và số phần tử (NDTR) */
    DMA2_Stream0->PAR  = (uint32_t)src;
    DMA2_Stream0->M0AR = (uint32_t)dst;
    DMA2_Stream0->NDTR = BUF_SIZE;

    /* 5. Cấu hình: M2M (DIR=10b), tăng địa chỉ cả 2 phía, dữ liệu 32-bit Word, ưu tiên Medium */
    DMA2_Stream0->CR = (2U << DMA_SxCR_DIR_Pos)   |
                       DMA_SxCR_PINC              |
                       DMA_SxCR_MINC              |
                       (2U << DMA_SxCR_PSIZE_Pos) |
                       (2U << DMA_SxCR_MSIZE_Pos) |
                       (1U << DMA_SxCR_PL_Pos);

    /* 6. Bật FIFO mode (DMDIS = 1) và đặt ngưỡng Full (FTH = 11b) */
    DMA2_Stream0->FCR = DMA_SxFCR_DMDIS | (3U << DMA_SxFCR_FTH_Pos);

    /* 7. Kích hoạt Stream bắt đầu chép dữ liệu */
    DMA2_Stream0->CR |= DMA_SxCR_EN;

    /* 8. Chờ cờ hoàn tất khối TCIF0 */
    while (!(DMA2->LISR & DMA_LISR_TCIF0)) { }

    /* 9. Xóa cờ TCIF0 */
    DMA2->LIFCR = DMA_LIFCR_CTCIF0;
}

int main(void)
{
    /* Khởi tạo chân PA6 (LED D1) và PA7 (LED D3) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    GPIOA->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOA->MODER |=  ((1U << (6 * 2)) | (1U << (7 * 2)));
    GPIOA->BSRR   = (1U << 6) | (1U << 7); // Mặc định tắt 2 LED

    /* Nạp dữ liệu mẫu vào mảng nguồn */
    for (int i = 0; i < BUF_SIZE; i++)
    {
        src[i] = 0xA5000000U + i;
        dst[i] = 0;
    }

    /* Thực hiện sao chép bằng DMA2 Bare-metal */
    DMA2_M2M_Copy_BareMetal();

    /* Kiểm chứng dữ liệu: LED D1 sáng nếu đúng, LED D3 sáng nếu sai */
    if (memcmp(dst, src, sizeof(src)) == 0)
    {
        GPIOA->BSRR = (1U << (6 + 16)); // Kéo PA6 xuống thấp: LED D1 BẬT (ĐÚNG)
    }
    else
    {
        GPIOA->BSRR = (1U << (7 + 16)); // Kéo PA7 xuống thấp: LED D3 BẬT (SAI)
    }

    while (1) { }
}
```

**Thao tác kiểm tra trên phần mềm gỡ lỗi:**
- Đặt một Breakpoint tại dòng kiểm tra `memcmp()`.
- Nhấn **Resume (F8)** để chương trình dừng tại điểm dừng.
- Mở cửa sổ **Memory Browser**, nhập địa chỉ biến `&dst` để quan sát toàn bộ các phần tử từ `0xA5000000` đến `0xA50000FF` đã được chép đầy đủ. Đèn LED D1 trên bo mạch phát sáng.

---

### 3.2 Cách 2: Lập trình bằng Thư viện chuẩn HAL có ngắt

Triển khai cấu hình `DMA2_Stream0` bằng HAL, kích hoạt ngắt hoàn tất khối dữ liệu và gán hàm Callback:

```c
#include "stm32f4xx_hal.h"
#include <string.h>

#define BUF_SIZE 1024

static uint32_t src_buf[BUF_SIZE];
static uint32_t dst_buf[BUF_SIZE];

DMA_HandleTypeDef hdma_m2m;
volatile uint8_t dma_done = 0;

/* Callback xử lý khi ngắt TCIF xuất hiện */
static void DMA_TransferComplete(DMA_HandleTypeDef *hdma)
{
    dma_done = 1;
}

void MX_DMA_M2M_Init(void)
{
    __HAL_RCC_DMA2_CLK_ENABLE();

    hdma_m2m.Instance                 = DMA2_Stream0;
    hdma_m2m.Init.Channel             = DMA_CHANNEL_0;
    hdma_m2m.Init.Direction           = DMA_MEMORY_TO_MEMORY;
    hdma_m2m.Init.PeriphInc           = DMA_PINC_ENABLE;
    hdma_m2m.Init.MemInc              = DMA_MINC_ENABLE;
    hdma_m2m.Init.PeriphDataAlignment = DMA_PDATAALIGN_WORD;
    hdma_m2m.Init.MemDataAlignment    = DMA_MDATAALIGN_WORD;
    hdma_m2m.Init.Mode                = DMA_NORMAL;
    hdma_m2m.Init.Priority            = DMA_PRIORITY_LOW;
    hdma_m2m.Init.FIFOMode            = DMA_FIFOMODE_ENABLE;
    hdma_m2m.Init.FIFOThreshold       = DMA_FIFO_THRESHOLD_FULL;
    hdma_m2m.Init.MemBurst            = DMA_MBURST_SINGLE;
    hdma_m2m.Init.PeriphBurst         = DMA_PBURST_SINGLE;

    HAL_DMA_Init(&hdma_m2m);

    /* Gán hàm Callback sau khi Init */
    hdma_m2m.XferCpltCallback = DMA_TransferComplete;

    /* Cho phép ngắt NVIC */
    HAL_NVIC_SetPriority(DMA2_Stream0_IRQn, 1, 0);
    HAL_NVIC_EnableIRQ(DMA2_Stream0_IRQn);
}

void DMA2_Stream0_IRQHandler(void)
{
    HAL_DMA_IRQHandler(&hdma_m2m);
}
```

---

### 3.3 Đo đạc số chu kỳ xung nhịp và Phân tích hiệu năng

Sinh viên kích hoạt khối `DWT` (Data Watchpoint and Trace) tích hợp trong lõi Cortex-M4 để ghi lại chính xác số chu kỳ xung nhịp thực thi:

```c
/* Bật bộ đếm chu kỳ lệnh DWT */
CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
DWT->CYCCNT = 0;
DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

/* 1. Đo thời gian CPU tự sao chép bằng hàm memcpy() */
uint32_t t0 = DWT->CYCCNT;
memcpy(dst_buf, src_buf, sizeof(src_buf));
uint32_t cycles_cpu = DWT->CYCCNT - t0;

/* 2. Đo thời gian khởi động DMA và tổng thời gian truyền */
memset(dst_buf, 0, sizeof(dst_buf));
t0 = DWT->CYCCNT;
HAL_DMA_Start_IT(&hdma_m2m, (uint32_t)src_buf, (uint32_t)dst_buf, BUF_SIZE);
uint32_t cycles_start = DWT->CYCCNT - t0; // Thời gian CPU khởi động DMA

while (!dma_done) { }
uint32_t cycles_total = DWT->CYCCNT - t0; // Tổng thời gian từ bắt đầu tới khi xong
```

Sinh viên lần lượt thay đổi giá trị `BUF_SIZE` thành $64$, $1024$ và $4096$ từ 32-bit, nạp chương trình và đọc các giá trị trong cửa sổ **Live Expressions** để điền vào Bảng 1:

#### Bảng 1 – Số chu kỳ xung nhịp CPU khi sao chép mảng dữ liệu

| Kích thước mảng (Số từ 32-bit) | `cycles_cpu` (CPU chạy `memcpy`) | `cycles_start` (CPU khởi động DMA) | `cycles_total` (Tổng thời gian DMA chạy) |
|:---:|:---:|:---:|:---:|
| **64 từ (256 byte)** | *(Ghi nhận số liệu)* | *(Ghi nhận số liệu)* | *(Ghi nhận số liệu)* |
| **1024 từ (4 KB)** | *(Ghi nhận số liệu)* | *(Ghi nhận số liệu)* | *(Ghi nhận số liệu)* |
| **4096 từ (16 KB)** | *(Ghi nhận số liệu)* | *(Ghi nhận số liệu)* | *(Ghi nhận số liệu)* |

> [!TIP] **Nhận xét cốt lõi cần rút ra:**
> 1. Thời gian khởi động DMA `cycles_start` gần như là một hằng số cố định (khoảng vài chục chu kỳ xung nhịp), hoàn toàn không phụ thuộc vào độ lớn của mảng dữ liệu.
> 2. Trong khi đó, thời gian `cycles_cpu` tăng tuyến tính tỉ lệ thuận với độ lớn của mảng.
> 3. Với các mảng nhỏ ($< 64$ từ), chi phí gọi hàm khởi động DMA có thể tương đương hoặc lớn hơn `memcpy()`. Tuy nhiên với khối dữ liệu lớn, hoặc khi hệ thống cần CPU xử lý các tác vụ khác trong lúc dữ liệu đang chuyển dịch, **DMA mang lại giá trị giải phóng tải tuyệt đối cho vi điều khiển**.

---

### 3.4 Khảo sát lỗi vi phạm vùng nhớ `TEIF` khi dùng CCM RAM

Sinh viên khai báo một mảng nguồn đặt bên trong phân vùng **CCM RAM**:

```c
/* Khai báo mảng nằm trong vùng CCM RAM (Địa chỉ 0x1000 0000) */
__attribute__((section(".ccmram"))) static uint32_t ccm_buf[256];
```

Sử dụng `DMA2_Stream0` để cố tình chép dữ liệu từ `ccm_buf` sang `dst`:
1. Nạp và chạy chương trình trong chế độ Debug.
2. Mở cửa sổ **SFRs (Special Function Registers)**, tìm đến bộ ngoại vi `DMA2`.
3. **Quan sát hiện tượng:**
   - Cờ lỗi truyền `TEIF0` (bit 3 trong thanh ghi `DMA2->LISR`) lập tức bật lên mức 1.
   - Bit kích hoạt `EN` trong thanh ghi `DMA2_Stream0->CR` tự động bị phần cứng kéo về mức 0 (Stream tự tắt khẩn cấp).
   - Thanh ghi `NDTR` không giảm và dữ liệu trong `dst` hoàn toàn không thay đổi.
   - Nếu dùng thư viện HAL, chương trình sẽ tự động kích hoạt hàm Callback lỗi `XferErrorCallback`.

---

## 4. PHẦN 2: TIMER KÍCH HOẠT DMA NHẤP NHÁY LED KHI CPU NGHỈ

### 4.1 Cách 1: Triển khai bằng thanh ghi Bare-metal

Thiết lập Timer TIM1 tạo sự kiện cập nhật thời gian UEV mỗi $0.5\text{ s}$ ($PSC = 16799, ARR = 4999$). Cứ mỗi chu kỳ $0.5\text{ s}$, Timer kích hoạt DMA2 Stream 5 Channel 6 ghi luân phiên 2 phần tử của mảng `led_pattern[2]` vào thanh ghi `GPIOA->BSRR`:

```c
#include "stm32f4xx.h"

/* Mảng mẫu bit điều khiển thanh ghi GPIOA->BSRR (Word 32-bit) */
static uint32_t led_pattern[2] = {
    (1U << (6 + 16)) | (1U << 7),  // D1 SÁNG (kéo PA6 xuống 0V), D3 TẮT (kéo PA7 lên 3.3V)
    (1U << 6) | (1U << (7 + 16))   // D1 TẮT (kéo PA6 lên 3.3V), D3 SÁNG (kéo PA7 xuống 0V)
};

void DMA_Timer_Blink_Init(void)
{
    /* 1. Bật clock: GPIOA, DMA2, TIM1 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;

    /* 2. Cấu hình chân PA6 và PA7 ngõ ra Push-Pull, mặc định tắt (mức 1) */
    GPIOA->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOA->MODER |=  ((1U << (6 * 2)) | (1U << (7 * 2)));
    GPIOA->BSRR   = (1U << 6) | (1U << 7);

    /* 3. Cấu hình Timer TIM1: 168 MHz / 16800 = 10 kHz, ARR = 4999 (0.5 s) */
    TIM1->PSC = 16799;
    TIM1->ARR = 4999;
    TIM1->EGR = TIM_EGR_UG;
    TIM1->SR  = 0;

    /* 4. Cấu hình DMA2 Stream 5, Channel 6 (TIM1_UP): M->P, Circular */
    DMA2_Stream5->CR &= ~DMA_SxCR_EN;
    while (DMA2_Stream5->CR & DMA_SxCR_EN) { }

    DMA2->HIFCR = (0x3DU << 6); // Xóa sạch cờ Stream 5

    DMA2_Stream5->PAR  = (uint32_t)&GPIOA->BSRR; // Đích là thanh ghi GPIOA->BSRR
    DMA2_Stream5->M0AR = (uint32_t)led_pattern; // Nguồn là mảng mẫu trong SRAM
    DMA2_Stream5->NDTR = 2;                     // Mảng gồm đúng 2 phần tử

    DMA2_Stream5->CR = (6U << DMA_SxCR_CHSEL_Pos)  | // Channel 6 (TIM1_UP)
                       (1U << DMA_SxCR_DIR_Pos)    | // M->P (Bộ nhớ sang ngoại vi)
                       DMA_SxCR_MINC               | // Tăng địa chỉ bộ nhớ
                       DMA_SxCR_CIRC               | // Chế độ xoay vòng Circular
                       (2U << DMA_SxCR_PSIZE_Pos)  | // Ngoại vi rộng 32-bit Word
                       (2U << DMA_SxCR_MSIZE_Pos);   // Bộ nhớ rộng 32-bit Word

    DMA2_Stream5->FCR = 0; // Direct mode
    DMA2_Stream5->CR |= DMA_SxCR_EN;

    /* 5. Cho phép Timer phát yêu cầu DMA khi có sự kiện UEV và khởi động Timer */
    TIM1->DIER |= TIM_DIER_UDE;
    TIM1->CR1  |= TIM_CR1_CEN;
}

int main(void)
{
    DMA_Timer_Blink_Init();

    while (1)
    {
        /* Đưa lõi CPU vào chế độ nghỉ sâu tiết kiệm năng lượng.
           Hai đèn LED vẫn luân phiên chớp tắt chính xác 0.5s! */
        __WFI();
    }
}
```

---

### 4.2 Cách 2: Triển khai bằng Thư viện chuẩn HAL

```c
TIM_HandleTypeDef htim1;
DMA_HandleTypeDef hdma_tim1_up;

void MX_TIM1_DMA_Init(void)
{
    __HAL_RCC_DMA2_CLK_ENABLE();
    __HAL_RCC_TIM1_CLK_ENABLE();

    /* 1. Cấu hình DMA2 Stream 5 Channel 6 */
    hdma_tim1_up.Instance                 = DMA2_Stream5;
    hdma_tim1_up.Init.Channel             = DMA_CHANNEL_6;
    hdma_tim1_up.Init.Direction           = DMA_MEMORY_TO_PERIPH;
    hdma_tim1_up.Init.PeriphInc           = DMA_PINC_DISABLE;
    hdma_tim1_up.Init.MemInc              = DMA_MINC_ENABLE;
    hdma_tim1_up.Init.PeriphDataAlignment = DMA_PDATAALIGN_WORD;
    hdma_tim1_up.Init.MemDataAlignment    = DMA_MDATAALIGN_WORD;
    hdma_tim1_up.Init.Mode                = DMA_CIRCULAR;
    hdma_tim1_up.Init.Priority            = DMA_PRIORITY_HIGH;
    hdma_tim1_up.Init.FIFOMode            = DMA_FIFOMODE_DISABLE;
    HAL_DMA_Init(&hdma_tim1_up);

    /* 2. Cấu hình cơ sở thời gian TIM1 */
    htim1.Instance               = TIM1;
    htim1.Init.Prescaler         = 16799;
    htim1.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim1.Init.Period            = 4999;
    htim1.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim1.Init.RepetitionCounter = 0;
    htim1.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    HAL_TIM_Base_Init(&htim1);

    /* 3. Bắt đầu truyền DMA và cho phép Timer kích hoạt */
    HAL_DMA_Start(&hdma_tim1_up, (uint32_t)led_pattern, (uint32_t)&GPIOA->BSRR, 2);
    __HAL_TIM_ENABLE_DMA(&htim1, TIM_DMA_UPDATE);
    HAL_TIM_Base_Start(&htim1);
}
```

> [!NOTE] **Cảnh báo khi dùng HAL với Timer DMA:**
> Không sử dụng hàm `HAL_TIM_Base_Start_DMA(&htim1, ...)` trong bài thực hành này! Hàm đó được thiết kế mặc định để đổ dữ liệu vào thanh ghi `ARR` của Timer, trong khi mục tiêu của chúng ta là đổ dữ liệu vào thanh ghi `GPIOA->BSRR`.

---

### 4.3 Kiểm chứng tính độc lập tuyệt đối của CPU

1. **Đặt Breakpoint:** Đặt một điểm dừng tại dòng `__WFI()` bên trong vòng lặp `while(1)`. Sau khi dừng, thêm thanh ghi `DMA2_Stream5->NDTR` vào cửa sổ **Live Expressions**. Quan sát giá trị `NDTR` luân phiên đổi giữa 2 và 1 theo chu kỳ $0.5\text{ s}$.
2. **Khảo sát chế độ Debug:** Khi CPU bị treo dừng bởi Debugger, quan sát xem hai đèn LED có tiếp tục nhấp nháy không.
   - *Giải thích:* Theo mặc định của STM32, thanh ghi `DBGMCU->APB2FZ` có bit `DBG_TIM1_STOP`. Nếu bit này bằng 1, Timer sẽ tự động đóng băng bộ đếm khi CPU dừng ở Breakpoint. Nếu xóa bit này về 0, Timer và DMA vẫn tiếp tục chạy ngầm độc lập dù CPU đang bị đứng hoàn toàn!

---

### 4.4 Mở rộng: Thay đổi tốc độ nhấp nháy bằng Nút nhấn có chống dội

Bổ sung xử lý hai nút nhấn trên kit F4VE để điều chỉnh chu kỳ nhấp nháy mà không dùng hàm trễ chặn:
- **Nút K1 (`PE3`, Active-Low, cấu hình Pull-up):** Đổi chu kỳ sang mức nhanh $0.25\text{ s}$ (`ARR = 2499`).
- **Nút WK_UP (`PA0`, Active-High, cấu hình Pull-down):** Khôi phục chu kỳ chuẩn $0.5\text{ s}$ (`ARR = 4999`).

```c
void Buttons_Init(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOEEN;

    /* PA0 (WK_UP): Ngõ vào, Pull-down */
    GPIOA->MODER &= ~(3U << (0 * 2));
    GPIOA->PUPDR &= ~(3U << (0 * 2));
    GPIOA->PUPDR |=  (2U << (0 * 2)); // Pull-down

    /* PE3 (K1): Ngõ vào, Pull-up */
    GPIOE->MODER &= ~(3U << (3 * 2));
    GPIOE->PUPDR &= ~(3U << (3 * 2));
    GPIOE->PUPDR |=  (1U << (3 * 2)); // Pull-up
}

/* Hàm đọc và xử lý phím trong main() */
void Process_Buttons(void)
{
    /* Kiểm tra nút K1 (PE3 - Nhấn: mức 0) */
    if (!(GPIOE->IDR & (1U << 3)))
    {
        for (volatile int d = 0; d < 20000; d++) { } // Chống rung phím 20ms
        if (!(GPIOE->IDR & (1U << 3)))
        {
            TIM1->ARR = 2499; // Tốc độ nhanh 0.25s
            TIM1->CNT = 0;    // Reset bộ đếm để áp dụng ngay
            while (!(GPIOE->IDR & (1U << 3))) { } // Chờ nhả phím
        }
    }

    /* Kiểm tra nút WK_UP (PA0 - Nhấn: mức 1) */
    if (GPIOA->IDR & (1U << 0))
    {
        for (volatile int d = 0; d < 20000; d++) { } // Chống rung phím 20ms
        if (GPIOA->IDR & (1U << 0))
        {
            TIM1->ARR = 4999; // Tốc độ chuẩn 0.5s
            TIM1->CNT = 0;    // Reset bộ đếm
            while (GPIOA->IDR & (1U << 0)) { } // Chờ nhả phím
        }
    }
}
```

---

## 5. CÂU HỎI THẢO LUẬN VÀ BÁO CÁO

Sinh viên trả lời các câu hỏi sau vào báo cáo thực hành:
1. Dựa trên sơ đồ kiến trúc Multi-AHB Bus Matrix của STM32F407, hãy giải thích cặn kẽ vì sao trong Phần 2 bắt buộc phải sử dụng bộ điều khiển **DMA2** để ghi vào thanh ghi `GPIOA->BSRR` mà không thể dùng DMA1?
2. Vì sao trong chế độ Memory-to-Memory (Phần 1), phần cứng lại bắt buộc lập trình viên phải kích hoạt bộ đệm FIFO (`DMDIS = 1`)?
3. Nếu cố tình đặt mảng `led_pattern` trong phân vùng CCM RAM thì hiện tượng gì sẽ xảy ra? Đèn LED có nhấp nháy không và cờ ngắt nào sẽ được kích hoạt?
4. Dựa vào Bảng 1 đo đạc thực nghiệm, hãy cho biết: Tổng thời gian truyền `cycles_total` của DMA có nhất thiết phải nhỏ hơn `cycles_cpu` của hàm `memcpy()` không? Kết quả này có mâu thuẫn với nhận định "DMA giúp tăng tốc độ hệ thống" không? Vì sao?
5. Nếu muốn mở rộng thành chuỗi 3 trạng thái LED khác nhau (ví dụ: D1 sáng D3 tắt $\rightarrow$ D1 tắt D3 sáng $\rightarrow$ Cả 2 cùng sáng), ta cần phải thay đổi những thông số cấu hình nào trong bộ điều khiển DMA?

---

## 6. BÀI TẬP THỬ THÁCH MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Điền mảng nhanh giống hàm `memset()` bằng DMA):**
   - Cấu hình DMA2 Stream 0 ở chế độ Memory-to-Memory với `PINC = DISABLE` (không tăng địa chỉ nguồn) và `MINC = ENABLE` (tăng địa chỉ đích).
   - Điền nhanh một hằng số `0x5A5A5A5A` vào toàn bộ mảng gồm $512$ phần tử 32-bit. So sánh số chu kỳ lệnh với hàm `memset()`. Bật sáng LED D1 nếu dữ liệu điền đúng.
2. **Thử thách 2 (Điều khiển 4 hiệu ứng đèn LED tuần tự):**
   - Xây dựng mảng `led_pattern[4]` gồm 4 bước: (1) D1 sáng D3 tắt, (2) D1 tắt D3 sáng, (3) Cả hai LED cùng sáng, (4) Cả hai LED cùng tắt.
   - Cấu hình lại thanh ghi `NDTR = 4` và kiểm chứng hoạt động tuần hoàn mượt mà trên phần cứng.
3. **Thử thách 3 (Đếm số vòng Circular qua ngắt TCIF):**
   - Kích hoạt ngắt `TCIE` cho `DMA2_Stream5`. Mỗi khi DMA chạy hết một chu kỳ vòng tròn (hoàn thành 2 mẫu bit), ngắt `TCIF5` sẽ phát sinh.
   - Trong hàm phục vụ ngắt, tăng một biến đếm toàn cục `volatile uint32_t loop_count` và quan sát giá trị tăng đều đặn trên cửa sổ Live Expressions.

---

## 7. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí đánh giá | Mức đạt xuất sắc (100%) | Cần hoàn thiện thêm (50%) | Chưa đạt yêu cầu (0%) |
|:---|:---|:---|:---|
| **Cấu hình Memory-to-Memory** | Cấu hình đúng DMA2, bật chế độ FIFO, `DIR = 10b`, dữ liệu chép chính xác 100%, LED D1 phát sáng chỉ thị thành công | Chép được dữ liệu nhưng chưa giải thích được bản chất FIFO hoặc chưa kiểm tra tính toàn vẹn | Không cấu hình được luồng truyền DMA M2M hoặc làm sai lệch dữ liệu |
| **Đo đạc và Đánh giá hiệu năng** | Hoàn thành đủ số liệu Bảng 1 cho cả 3 kích thước mảng; rút ra nhận xét chính xác và sâu sắc về vai trò của `cycles_start` | Có bảng số liệu nhưng thiếu nhận xét hoặc nhận xét sai bản chất giải phóng tải của CPU | Không thực hiện đo chu kỳ bằng thanh ghi DWT |
| **Timer kích hoạt DMA điều khiển LED** | LED D1 và D3 nhấp nháy luân phiên chuẩn xác chu kỳ $0.5\text{ s}$; giải thích cặn kẽ vai trò bit `UDE` và lý do bắt buộc dùng DMA2 | LED nhấp nháy được nhưng cấu hình sai độ rộng hoặc không chứng minh được CPU đang ở chế độ `__WFI()` | LED không hoạt động hoặc vi điều khiển bị treo vào HardFault |
| **Xử lý sự cố và An toàn bộ nhớ** | Tái hiện thành công lỗi `TEIF` khi dùng CCM RAM, chỉ rõ vị trí cờ trên thanh ghi và giải thích đúng kiến trúc bus | Tái hiện được lỗi nhưng chưa giải thích được nguyên nhân phần cứng của vùng nhớ CCM | Không thực hiện bài thí nghiệm kiểm tra lỗi |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 10 - Bộ điều khiển DMA|📖 Lý thuyết Chương 10]] | [[Lab 09A - Input Capture do tan so va do rong xung HC-SR04|← Lab 09A (Input Capture & HC-SR04)]] | [[Lab 11A - Chuyen doi ADC da kenh dung DMA va Phat song DAC|Lab 11A (ADC DMA & DAC) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_10a #dma #memory_to_memory #timer_dma #bare_metal #hal #stm32f407vet6 #f4ve
