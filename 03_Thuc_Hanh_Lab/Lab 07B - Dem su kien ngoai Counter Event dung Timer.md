> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 06: Timer cơ bản và đa năng](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | [[Lab 07A - Dinh thoi Timer tao ngat chu ky 1s Bare-metal va HAL|← Lab 07A (Timer ngắt 1s)]] | [[Lab 08A - Phat xung PWM dieu khien LED va Servo SG90|Bài tiếp: Lab 08A (PWM & Servo SG90) →]]

---

# Bài Thực hành Lab 07B: Đếm sự kiện ngoài với Timer — Bare-metal và HAL

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 8** (`Chương 06` – Timer Interrupt và External Counter).
> - **Thời lượng thực hành:** 2 tiết (90 phút).
> - **Hình thức thực hiện:** Thực hành trên Kit vi điều khiển STM32F407VET6 (F4VE).
> - **Điều kiện tiên quyết:**
>   - Đã học **Chương 06 (Mới)**: Bộ định thời Timer cơ bản và đa năng.
>   - Đã hoàn thành **Lab 06A** (Ngắt EXTI & NVIC) và **Lab 07A** (Timer Polling & Interrupt).

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát và làm chủ chế độ **Bộ đếm sự kiện ngoài (External Event Counter — External Clock Mode 1)** trên vi điều khiển STM32F407VET6 thông qua bộ định thời đa năng TIM2 Kênh 1 nối với nút nhấn Onboard **WK_UP (PA0 — TIM2_CH1)**. Nội dung thực hành gồm thiết kế hệ thống đếm sản phẩm cơ khí hoặc số lần nhấn nút độc lập với CPU. Mạch tích hợp bộ lọc số phần cứng (Digital Filter `IC1F`) chống rung tiếp điểm cơ khí, cấu hình bộ đếm tràn kích hoạt ngắt khi đủ mốc định lượng ($ARR = 9$, đếm 10 sự kiện từ 0 đến 9). Triển khai bằng hai phương pháp: **Bare-metal CMSIS** (can thiệp trực tiếp các thanh ghi `RCC`, `GPIOx_MODER`, `GPIOx_AFR`, `TIMx_CCMR1`, `TIMx_CCER`, `TIMx_SMCR`, `TIMx_ARR`, `TIMx_CR1`) và **Thư viện chuẩn HAL** kết hợp cấu hình Slave Mode trên STM32CubeMX. Hệ thống báo trạng thái đủ mốc bằng đèn LED Onboard (**PA6 / PA7** — Active-Low), hiển thị giá trị đếm tức thời dưới dạng mã nhị phân 4-bit qua hàng rào header mở rộng PD12–PD15 và đo kiểm tín hiệu bằng Logic Analyzer / Keil C Watch Window.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. **Phân biệt sâu sắc cơ chế Timer vs Counter:** Hiểu rõ bản chất mạch logic đếm số nhịp kỹ thuật số. Phân biệt nguồn xung nhịp nội tuần hoàn (`CK_INT = 84 MHz` trên APB1) và nguồn xung nhịp ngẫu nhiên từ thế giới vật lý bên ngoài (External Clock).
> 2. **Làm chủ luồng tín hiệu phần cứng của External Clock Mode 1:** Nắm vững đường truyền tín hiệu từ chân vật lý $\rightarrow$ Chức năng thay thế AF $\rightarrow$ Mạch lọc số phần cứng (`IC1F`) $\rightarrow$ Chọn cực tính (`CC1P`) $\rightarrow$ Nguồn kích Trigger (`TS = 101b` cho `TI1FP1`) $\rightarrow$ Bộ đếm Slave Mode (`SMS = 111b`).
> 3. **Khử rung phím hoàn toàn bằng phần cứng (Hardware Debounce):** Vận hành bộ lọc số tích hợp trong thanh ghi `CCMR1`. Tính toán chu kỳ lấy mẫu để triệt tiêu toàn bộ sóng gai nảy tiếp điểm cơ khí mà không cần tốn chu kỳ trễ CPU.
> 4. **Cấu hình Bare-metal CMSIS chính xác:** Thao tác trên đúng hệ thống thanh ghi STM32F4 (dùng `RCC_AHB1ENR`, `GPIOA_MODER`, `GPIOA_AFR`), đồng bộ tầng Shadow Register và "khóa đuôi" cờ rác an toàn.
> 5. **Cấu hình trực quan với STM32CubeMX và HAL:** Thiết lập Timer Slave Mode, khởi động chế độ ngắt sự kiện bằng `HAL_TIM_Base_Start_IT()`, đọc giá trị tức thời bằng macro `__HAL_TIM_GET_COUNTER()`.
> 6. **Xây dựng ứng dụng công nghiệp hoàn chỉnh:** Báo đủ mốc bằng đèn LED Onboard (`PA6`/`PA7`, Active-Low), kết hợp hiển thị số lượng sản phẩm đếm được theo mã nhị phân, kích hoạt ngắt đóng ngắt tải khi đạt đủ lô hàng 10 sản phẩm.
> 7. **Đo kiểm thực nghiệm:** Sử dụng Keil C Watch Window để theo dõi biến đếm `TIMx->CNT` và Logic Analyzer để kiểm tra độ tin cậy của bộ lọc xung gai.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn nút WK_UP (PA0 Pin 23), LED1 (PA6 Pin 31), LED2 (PA7 Pin 32) |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Cáp nạp SWD nối Header P1 |
| 3 | Máy phân tích logic / Oscilloscope | Logic Analyzer hoặc Oscilloscope 2 kênh | 01 | Đo kiểm xung gai nút nhấn và xung ngõ ra |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp nguồn 5V DC | 01 | Cấp nguồn nuôi bo mạch qua cổng USB |
| 5 | Module 4 LED mở rộng (Tùy chọn) | Module 4 LED đơn kèm điện trở $330\,\Omega$ | 01 | Cắm vào header PD12–PD15 (hoặc theo dõi qua Watch Window) |
| 6 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt driver ST-Link USB |

### 1.2 Bảng kết nối phần cứng trên Kit STM32F407VET6

| Thiết bị / Ngoại vi | Chân STM32 | Chức năng chân | Chế độ GPIO | Ghi chú kỹ thuật |
|:---|:---|:---|:---|:---|
| **Nút nhấn WK_UP Onboard** | **PA0 (Pin 23)** | `TIM2_CH1` | Alternate Function `AF1`, Pull-down | Nút Onboard, Active-High (nhấn = 3.3V, nhả = 0V) |
| **Đèn LED1 Onboard (D1)** | **PA6 (Pin 31)** | GPIO Output | Output Push-Pull | Active-Low (0 = Sáng, 1 = Tắt). Đảo trạng thái mỗi khi đủ 10 lần nhấn |
| **Đèn LED2 Onboard (D3)** | **PA7 (Pin 32)** | GPIO Output | Output Push-Pull | Active-Low. Sáng báo hiệu hệ thống đang sẵn sàng đếm |
| **Header mở rộng Bit 0** | **PD12** | GPIO Output | Output Push-Pull | Hiển thị bit $2^0$ của giá trị đếm tức thời `CNT` (0..9) |
| **Header mở rộng Bit 1** | **PD13** | GPIO Output | Output Push-Pull | Hiển thị bit $2^1$ của giá trị đếm tức thời `CNT` |
| **Header mở rộng Bit 2** | **PD14** | GPIO Output | Output Push-Pull | Hiển thị bit $2^2$ của giá trị đếm tức thời `CNT` |
| **Header mở rộng Bit 3** | **PD15** | GPIO Output | Output Push-Pull | Hiển thị bit $2^3$ của giá trị đếm tức thời `CNT` |

```text
                       KIT STM32F407VET6 (F4VE)
                     ┌───────────────────────────┐
     [Nút WK_UP Onb] ──► PA0 (Pin 23 - TIM2_CH1) │
                     │                           │
                     │   PA6 (Pin 31 - LED1 D1)  ├──► [Active-Low] Đảo mỗi khi đủ 10 lần nhấn (ARR tràn)
                     │   PA7 (Pin 32 - LED2 D3)  ├──► [Active-Low] Sáng báo hệ thống sẵn sàng
                     │                           │
                     │   PD12 (Header mở rộng)   ├──► [Bit 0] (x1) ┐
                     │   PD13 (Header mở rộng)   ├──► [Bit 1] (x2) │ Tùy chọn cắm LED rời
                     │   PD14 (Header mở rộng)   ├──► [Bit 2] (x4) │ Hiển thị nhị phân 0 - 9
                     │   PD15 (Header mở rộng)   ├──► [Bit 3] (x8) ┘ (hoặc theo dõi qua Watch Window)
                     └───────────────────────────┘
```

> [!TIP] **Ưu thế khi dùng nút WK_UP (PA0) và TIM2 trên kit F4VE:**
> Có thể nạp code và bấm trực tiếp nút `WK_UP` trên kit STM32F407VET6 để kiểm tra chức năng đếm xung ngoài mà **không cần đấu nối bất kỳ dây rời nào**. Đèn LED1 (`PA6`) trên bo mạch sẽ tự động đảo trạng thái cứ sau mỗi 10 lần bấm.

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI (RM0090)

### 2.1 So sánh chế độ Timer và Chế độ Counter

| Tiêu chí | Chế độ Timer (Định thời) | Chế độ Counter (Đếm sự kiện ngoài) |
|:---|:---|:---|
| **Nguồn cấp nhịp** | Xung clock nội từ RCC (`CK_INT = 84 MHz` trên APB1) | Tín hiệu điện từ bên ngoài đưa vào chân GPIO (`PA0 — TIM2_CH1`) |
| **Tính chất nhịp đếm** | Liên tục, tuần hoàn tuyệt đối, chu kỳ cách đều | Ngẫu nhiên, phụ thuộc vào tốc độ di chuyển của sản phẩm / người bấm phím |
| **Vai trò bộ chia PSC** | Chia tần số clock thạch anh xuống mức mong muốn | Đặt $\text{PSC} = 0$ để đếm trực tiếp từng xung ngoài đơn lẻ |
| **Ý nghĩa thanh ghi CNT** | Đo khoảng thời gian trôi qua ($t = CNT \times T_ {tick}$) | Đếm tích lũy số lượng sự kiện vật lý đã xảy ra |
| **Ý nghĩa thanh ghi ARR** | Giới hạn chu kỳ thời gian (Time Base) | Đích đếm mục tiêu (Số lượng sản phẩm đủ một lô/thùng hàng, ví dụ 10) |

### 2.2 Sơ đồ khối dòng dữ liệu External Clock Mode 1 (RM0090 Figure 155 & 156)

![Sơ đồ kết nối xung ngoài TI2/TI1 RM0090](../images/lab07b/fig_155_ti2_external_clock.png)

*Hình 7B.1: Sơ đồ khối kết nối tín hiệu xung ngoài từ chân TIx qua bộ lọc số ICxF và mạch phát hiện cạnh vào bộ đếm Slave Controller (Trích xuất từ RM0090 Figure 155).*

![Mạch điều khiển External Clock Mode 1 RM0090](../images/lab07b/fig_156_control_circuit_external_clock_mode1.png)

*Hình 7B.2: Giản đồ thời gian mạch điều khiển trong chế độ External Clock Mode 1: Bộ đếm CNT tăng nhịp đồng bộ theo từng sườn xung ngoài TI1 (Trích xuất từ RM0090 Figure 156).*

![Khối nhận Trigger ngoài ETR/TIx RM0090](../images/lab07b/fig_157_external_trigger_input_block.png)

*Hình 7B.3: Khối tiếp nhận Trigger ngoài (External trigger input block) với các tùy chọn bộ chia tần số ETPS và bộ lọc số ETF (Trích xuất từ RM0090 Figure 157).*

### 2.3 Luồng tín hiệu chi tiết từ nút bấm ngoài vào thanh ghi CNT

```text
[Nút bấm WK_UP trên kit F4VE / Cảm biến phát xung ngoài]
       │
       ▼
Chân vật lý PA0 (Pin 23 - Alternate Function AF1: TIM2_CH1)
       │
       ▼
Khối chọn kênh ngõ vào (CC1S = 01b trên TIM2_CCMR1) ──► Nối chân PA0 vào đường TI1
       │
       ▼
Bộ lọc số chống rung gai (IC1F = 1111b trên TIM2_CCMR1) ──► Tín hiệu lọc TI1F
       │
       ▼
Mạch chọn cực tính cạnh kích (CC1P = 0 trên TIM2_CCER) ──► Cạnh lên (TI1FP1)
       │
       ▼
Định tuyến nguồn kích Trigger (TS = 101b trên TIM2_SMCR) ──► Chọn đường TI1FP1
       │
       ▼
Chế độ hoạt động Slave (SMS = 111b trên TIM2_SMCR) ──► External Clock Mode 1
       │
       ▼
Cấp nhịp trực tiếp: Cứ mỗi lần nhấn nút WK_UP làm TIM2->CNT tăng 1 đơn vị!
```

### 2.4 Hiện tượng dội phím cơ học và Nguyên lý bộ lọc số phần cứng (IC1F)

Khi người dùng nhấn nút bấm cơ khí (như nút `WK_UP`), tiếp điểm kim loại va đập liên tiếp sinh ra hàng loạt xung gai dao động cơ học (Mechanical Chattering / Bouncing) kéo dài từ **$5\text{ ms}$ đến $20\text{ ms}$**. Nếu đưa trực tiếp tín hiệu này vào bộ đếm phần cứng tốc độ cao, thanh ghi `CNT` sẽ tăng vọt từ 2 đến 5 đơn vị chỉ sau một lần bấm phím.

STM32F4 tích hợp bộ lọc số bằng phần cứng trong thanh ghi `TIMx_CCMR1` kết hợp với hệ số chia `CKD[1:0]` trong `TIMx_CR1`:
- Khi cấu hình **`TIM2_CR1.CKD = 10b` (`/4`)** với `TIMCLK = 84 MHz`, tần số đồng hồ lọc là $f_{\text{DTS}} = 84\text{ MHz} / 4 = 21\text{ MHz}$.
- Với **`IC1F = 1111b` (`0x0F`)**, bộ lọc lấy mẫu ở tần số $f_{\text{SAMPLING}} = f_{\text{DTS}} / 32 \approx 0{,}656\text{ MHz}$ và chỉ công nhận cạnh hợp lệ sau **$N = 8$ lần lấy mẫu liên tiếp**, cho thời gian lọc xấp xỉ:
$$t_{\text{filter}} \approx \frac{8}{0{,}656\text{ MHz}} \approx 12{,}2\ \mu\text{s}$$

> [!WARNING] **Phân định rõ vai trò nguồn xung sạch và nút nhấn cơ khí:**
> Thời gian lọc tối đa của `IC1F` ($\approx 12{,}2\ \mu\text{s}$) được thiết kế để lọc **nhiễu xung ngắn trên đường truyền**, **không thể lọc hết dội phím cơ khí** kéo dài $5 - 20\text{ ms}$.
> 1. **Để kiểm chứng khả năng đếm chính xác của `TIM2`:** Bắt buộc dùng **nguồn xung điện tử sạch** (từ máy phát xung hoặc một chân Timer khác trên kit — cần kiểm tra tránh xung đột mạch onboard trước khi đấu dây).
> 2. **Nút nhấn `WK_UP` (`PA0`) chỉ dùng để khảo sát hiện tượng dội phím và giới hạn của `IC1F`**, **không dùng kết quả đếm trực tiếp từ nút cơ khí làm minh chứng số lần nhấn hợp lệ**.

### 2.5 Bản đồ các thanh ghi cấu hình chính (TIM2 Kênh 1 — Chân PA0)

| Tên thanh ghi | Địa chỉ offset | Các bit trọng tâm | Giá trị cấu hình | Chức năng chi tiết |
|:---|:---|:---|:---|:---|
| `RCC_AHB1ENR` | `0x30` | `GPIOAEN` (Bit 0) | `1` | Cấp clock cho GPIO Port A |
| `RCC_APB1ENR` | `0x40` | `TIM2EN` (Bit 0) | `1` | Cấp clock cho ngoại vi TIM2 |
| `GPIOA_MODER` | `0x00` | `MODER0[1:0]` | `10b` (2U) | Cấu hình PA0 sang Alternate Function |
| `GPIOA_AFR[0]` | `0x20` | `AFRL0[3:0]` | `0001b` (1U) | Ánh xạ chân PA0 vào đường `AF1` (`TIM2_CH1`) |
| `GPIOA_PUPDR` | `0x0C` | `PUPDR0[1:0]` | `10b` (2U) | Kéo trở Pull-down nội cho nút WK_UP (nhấn = 3.3V) |
| `TIM2_CCMR1` | `0x18` | `CC1S[1:0]`<br>`IC1F[3:0]` | `01b` (1U)<br>`1111b` (`0x0F`) | Kênh 1 là Ngõ vào map vào TI1<br>Bật bộ lọc số chống rung mức tối đa ($N=8$) |
| `TIM2_CCER` | `0x20` | `CC1P` (Bit 1) | `0` | Cực tính: Cạnh lên (Rising Edge khi nhấn nút WK_UP) |
| `TIM2_SMCR` | `0x08` | `TS[2:0]`<br>`SMS[2:0]` | `101b` (5U)<br>`111b` (7U) | Nguồn Trigger: `TI1FP1`<br>Chế độ Slave: `External Clock Mode 1` |
| `TIM2_PSC` | `0x28` | `PSC[15:0]` | `0` | Không chia tần số nhịp ngoài |
| `TIM2_ARR` | `0x2C` | `ARR[31:0]` | `9` ($10 - 1$) | Giới hạn mốc đếm: 10 sự kiện (0 đến 9) |
| `TIM2_EGR` | `0x14` | `UG` (Bit 0) | `1` | Tạo sự kiện cập nhật ép đồng bộ Preload vào Shadow |
| `TIM2_SR` | `0x10` | `UIF` (Bit 0) | `0` | **Khóa đuôi:** Xóa cờ ngắt giả sinh ra sau lệnh UG (rc_w0) |
| `TIM2_DIER` | `0x0C` | `UIE` (Bit 0) | `1` | Cho phép sinh yêu cầu ngắt khi tràn mốc đếm ARR |
| `TIM2_CR1` | `0x00` | `CEN` (Bit 0) | `1` | Bật bộ đếm chính thức hoạt động |

---

## 3. THỰC HÀNH PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

### Mã nguồn Bare-metal CMSIS hoàn chỉnh:

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 07B – PHẦN 1: BARE-METAL CMSIS
 * Ngoại vi: TIM2 (External Clock Mode 1) đếm xung nút nhấn WK_UP (PA0)
 * Báo hiệu: Đảo LED1 (PA6) mỗi khi đếm đủ 10 sự kiện (ARR = 9 tràn)
 * Kit: STM32F407VET6 (F4VE)
 * ============================================================================== */

#include "stm32f4xx.h"

/* Bộ đếm sự kiện chờ dùng chung giữa ISR và main() (tránh mất sự kiện nếu tràn liên tiếp) */
static volatile uint32_t g_pending_batches = 0U;
/* Biến đếm số lô hàng quản lý trong main() */
static uint32_t s_batch_count = 0U;

/**
 * @brief Khởi tạo các chân LED báo trạng thái (PA6, PA7 onboard và PD12..PD15 mở rộng)
 */
void LED_Init(void) {
    /* 1. Cấp xung nhịp cho GPIOA và GPIOD */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIODEN;

    /* 2. Cấu hình PA6, PA7 là Output Push-Pull (MODER = 01b) */
    GPIOA->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOA->MODER |=  ((1U << (6 * 2)) | (1U << (7 * 2)));
    GPIOA->OTYPER &= ~((1U << 6) | (1U << 7));
    GPIOA->OSPEEDR |= ((2U << (6 * 2)) | (2U << (7 * 2)));

    /* 3. Cấu hình PD12..PD15 là Output Push-Pull (hiển thị nhị phân 4-bit) */
    GPIOD->MODER &= ~(0xFFU << (12 * 2));
    GPIOD->MODER |=  (0x55U << (12 * 2)); // 01 01 01 01b cho PD15..PD12

    /* 4. Trạng thái ban đầu:
       - Tắt LED1 (PA6 = 1, Active-Low)
       - Bật LED2 (PA7 = 0, Active-Low) báo hệ thống sẵn sàng
       - Xóa 4 chân PD12..PD15 về 0 */
    GPIOA->BSRR = (1U << 6);           // Tắt LED1 PA6
    GPIOA->BSRR = (1U << (7 + 16));    // Bật LED2 PA7
    GPIOD->BSRR = (0xFU << (12 + 16)); // Tắt PD12..PD15
}

/**
 * @brief Cấu hình chân PA0 (Nút WK_UP) làm ngõ vào External Counter cho TIM2 Kênh 1
 */
void TIM2_Counter_GPIO_Init(void) {
    /* 1. Cấp clock cho GPIOA */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* 2. Cấu hình PA0 sang Alternate Function (MODER0 = 10b) */
    GPIOA->MODER &= ~(3U << (0 * 2));
    GPIOA->MODER |=  (2U << (0 * 2));

    /* 3. Cấu hình Pull-down nội cho nút WK_UP (nhấn = mức 1, nhả = mức 0) */
    GPIOA->PUPDR &= ~(3U << (0 * 2));
    GPIOA->PUPDR |=  (2U << (0 * 2)); // 10b: Pull-down

    /* 4. Ánh xạ PA0 vào Alternate Function AF1 (TIM2_CH1) */
    GPIOA->AFR[0] &= ~(0xFU << (0 * 4));
    GPIOA->AFR[0] |=  (1U << (0 * 4)); // AF1 = 0001b
}

/**
 * @brief Khởi tạo TIM2 ở chế độ External Clock Mode 1 (Đếm sự kiện ngoài từ PA0)
 */
void TIM2_Counter_Init(void) {
    /* 1. Cấp xung nhịp cho TIM2 (bus APB1) */
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;

    /* 1b. Cấu hình CKD = 10b (/4) trong CR1 để f_DTS = 84 MHz / 4 = 21 MHz (khớp tính toán IC1F) */
    TIM2->CR1 = (2U << TIM_CR1_CKD_Pos);

    /* 2. Cấu hình kênh 1 làm Input và bật bộ lọc số khử nhiễu */
    TIM2->CCMR1 &= ~TIM_CCMR1_CC1S;
    TIM2->CCMR1 |=  (1U << TIM_CCMR1_CC1S_Pos);    // 01b: Map CC1 vào ngõ vào TI1

    TIM2->CCMR1 &= ~TIM_CCMR1_IC1F;
    TIM2->CCMR1 |=  (0xFU << TIM_CCMR1_IC1F_Pos);  // 1111b: Bộ lọc số phần cứng tối đa (N=8)

    /* 3. Chọn cực tính: Đếm theo sườn lên (Nút WK_UP tích cực mức cao: CC1P = 0) */
    TIM2->CCER &= ~TIM_CCER_CC1P;

    /* 4. Cấu hình Slave Mode: External Clock Mode 1 nhận xung từ TI1FP1 */
    TIM2->SMCR &= ~TIM_SMCR_TS;
    TIM2->SMCR |=  (5U << TIM_SMCR_TS_Pos);        // 101b: Nguồn Trigger là TI1FP1

    TIM2->SMCR &= ~TIM_SMCR_SMS;
    TIM2->SMCR |=  (7U << TIM_SMCR_SMS_Pos);       // 111b: External Clock Mode 1

    /* 5. Cấu hình Prescaler và Giới hạn đếm mốc (ARR) */
    TIM2->PSC = 0;                                 // Đếm trực tiếp từng xung bấm phím
    TIM2->ARR = 10 - 1;                            // Đếm 10 xung (từ 0 đến 9), xung thứ 10 gây tràn

    /* 6. Đồng bộ tầng Shadow Register và "Khóa đuôi" cờ rác */
    TIM2->EGR = TIM_EGR_UG;                        // Ghi trực tiếp EGR (chỉ ghi), KHÔNG dùng |=
    TIM2->SR  = ~TIM_SR_UIF;                       // Xóa cờ ngắt giả theo cơ chế rc_w0

    /* 7. Kích hoạt ngắt tràn UEV và cấp quyền trên NVIC */
    TIM2->DIER |= TIM_DIER_UIE;                    // Bật ngắt Update Interrupt
    NVIC_SetPriority(TIM2_IRQn, 2);                // Ưu tiên ngắt mức 2
    NVIC_EnableIRQ(TIM2_IRQn);                     // Bật kênh ngắt TIM2 trên NVIC

    /* 8. Kích hoạt bộ đếm bắt đầu nhận xung */
    TIM2->CR1 |= TIM_CR1_CEN;
}

/**
 * @brief Trình phục vụ ngắt TIM2: Chỉ xóa cờ UIF và ghi nhận sự kiện tràn về main()
 */
void TIM2_IRQHandler(void) {
    if ((TIM2->SR & TIM_SR_UIF) != 0U) {
        TIM2->SR = ~TIM_SR_UIF;                    // Xóa cờ UIF theo chuẩn rc_w0
        g_pending_batches++;                       // Tăng bộ đếm sự kiện chờ; xử lý ở main()
    }
}

int main(void) {
    uint8_t led1_state = 0U;
    LED_Init();
    TIM2_Counter_GPIO_Init();
    TIM2_Counter_Init();

    while (1) {
        /* Xử lý hết các sự kiện tràn đang chờ trong main() */
        uint32_t pending = 0U;
        if (g_pending_batches != 0U) {
            uint32_t primask = __get_PRIMASK();
            __disable_irq();
            pending           = g_pending_batches;
            g_pending_batches = 0U;
            __set_PRIMASK(primask);
        }
        while (pending > 0U) {
            pending--;
            s_batch_count++;
            led1_state ^= 1U;
            if (led1_state != 0U) {
                GPIOA->BSRR = (1U << (6U + 16U));  // Bật LED1 PA6
            } else {
                GPIOA->BSRR = (1U << 6U);          // Tắt LED1 PA6
            }
        }

        /* Đọc giá trị bộ đếm tức thời (từ 0 đến 9) */
        uint32_t current_count = TIM2->CNT;

        /* Hiển thị giá trị nhị phân 4-bit lên chân header mở rộng PD12..PD15 */
        GPIOD->BSRR = (0xFU << (12 + 16));
        GPIOD->BSRR = ((current_count & 0x0F) << 12);
    }
}
```

---

## 4. THỰC HÀNH PHẦN 2: LẬP TRÌNH VỚI STM32CUBEMX VÀ HAL

### 4.1 Các bước cấu hình trên STM32CubeMX

1. **Cấu hình xung nhịp Clock:**
   - Thạch anh ngoài HSE $8\text{ MHz}$, PLL $M=4, N=168, P=2 \rightarrow \text{SYSCLK} = 168\text{ MHz}$, $\text{APB1} = 42\text{ MHz} \rightarrow F_{\text{TIMCLK}} = 84\text{ MHz}$.
2. **Cấu hình chân GPIO:**
   - Đặt `PA6, PA7` làm `GPIO_Output` (LED Onboard, mặc định PA6 High = Tắt, PA7 Low = Bật).
   - Đặt `PD12, PD13, PD14, PD15` làm `GPIO_Output` (Hiển thị nhị phân mở rộng).
3. **Cấu hình ngoại vi TIM2 (Counter Mode):**
   - Mở nhóm `Timers` $\rightarrow$ Chọn `TIM2`.
   - **Slave Mode:** Chọn `External Clock Mode 1`.
   - **Trigger Source:** Chọn `TI1FP1`.
   - **Clock Source:** Chọn `Disable` (vì nhịp đếm lấy hoàn toàn từ nguồn Slave Mode TI1FP1).
   - **Channel 1:** Tự động định tuyến vào chân `PA0` (nút `WK_UP`).
   - Trong tab **Configuration $\rightarrow$ Parameter Settings**:
     - `Prescaler`: `0`
     - `Counter Mode`: `Up`
     - `Counter Period (ARR)`: `9` ($10 - 1$)
     - `Input Filter (kênh 1)`: `15` (Bộ lọc số chống rung phím tối đa $0x0F$)
     - `Polarity Selection`: `Rising Edge` (Nút WK_UP tích cực mức cao).
   - Trong tab **NVIC Settings**:
     - Tích chọn `TIM2 global interrupt` $\rightarrow$ `Enabled`.

### 4.2 Mã nguồn hoàn chỉnh trong Keil C (Thư viện HAL)

Trong file `main.c`:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
/* USER CODE END Includes */

/* USER CODE BEGIN PV */
extern TIM_HandleTypeDef htim2;
static volatile uint32_t g_hal_pending_batches = 0U;
static uint32_t s_hal_batches = 0U;
/* USER CODE END PV */

/* USER CODE BEGIN 2 */
/* 1. Tắt LED1 (PA6 = 1, Active-Low) và Bật LED2 (PA7 = 0, Active-Low) */
HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);
HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET);

/* 2. Khởi động Timer 2 ở chế độ ngắt sự kiện ngoài */
HAL_TIM_Base_Start_IT(&htim2);
/* USER CODE END 2 */

/* Infinite loop */
/* USER CODE BEGIN WHILE */
while (1) {
    /* Xử lý toàn bộ sự kiện tràn đang chờ do ISR gửi lên */
    uint32_t hal_pending = 0U;
    if (g_hal_pending_batches != 0U) {
        uint32_t primask = __get_PRIMASK();
        __disable_irq();
        hal_pending           = g_hal_pending_batches;
        g_hal_pending_batches = 0U;
        __set_PRIMASK(primask);
    }
    while (hal_pending > 0U) {
        hal_pending--;
        s_hal_batches++;
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
    }

    /* Đọc giá trị tức thời của bộ đếm phần cứng CNT */
    uint32_t count = __HAL_TIM_GET_COUNTER(&htim2);

    /* Cập nhật hiển thị nhị phân lên 4 chân mở rộng PD12..PD15 */
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_12, (count & 0x01) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_13, (count & 0x02) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, (count & 0x04) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOD, GPIO_PIN_15, (count & 0x08) ? GPIO_PIN_SET : GPIO_PIN_RESET);

    HAL_Delay(10); // Polling hiển thị mượt mà
}
/* USER CODE END WHILE */

/* USER CODE BEGIN 4 */
/**
 * @brief Trình phục vụ Callback khi Timer đếm đủ 10 sự kiện và tràn chu kỳ
 */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM2) {
        g_hal_pending_batches++;                   /* Chỉ ghi nhận sự kiện; xử lý ở main() */
    }
}
/* USER CODE END 4 */
```

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Giám sát giá trị bằng Keil C Watch Window

Trong phiên gỡ lỗi Keil MDK (`Ctrl + F5`), mở cửa sổ **`Watch 1`** và nhập các biểu thức kiểm tra:

| Biểu thức quan sát | Kiểu dữ liệu | Giá trị ghi nhận | Phân tích trạng thái phần cứng |
|:---|:---:|:---:|:---|
| `TIM2->CNT` | `uint32_t` | `0 → 9` | Giá trị đếm tức thời tăng đúng 1 đơn vị mỗi lần bấm nút WK_UP |
| `TIM2->ARR` | `uint32_t` | `9` | Mốc đếm tràn (10 sự kiện) đã nạp chính xác |
| `s_batch_count` (hoặc `s_hal_batches`) | `uint32_t` | Tăng $1$ sau mỗi $10$ xung sạch | Số lô hàng 10 sự kiện hoàn thành |
| `GPIOA->ODR` | `uint32_t` | Bit 6 đảo trạng thái | LED1 (PA6) đảo trạng thái báo đủ lô |

### 5.2 Bảng kiểm thử thực nghiệm trên Kit F4VE

Thực hiện kiểm thử trên Kit phần cứng và ghi nhận kết quả:

**Bảng 1: Kiểm thử bộ lọc số và xử lý dội tiếp điểm cơ khí**

| Nguồn tín hiệu đưa vào PA0 | Cấu hình `IC1F` | Hiện tượng quan sát trên Watch Window / LED | Đánh giá kỹ thuật |
|:---|:---:|:---|:---:|
| **Nút bấm WK_UP trần** | `0x00` (Không lọc) | Bộ đếm nhảy loạn xạ (tăng 3..6 đơn vị sau 1 lần bấm) | ❌ Không đạt (Nhiễu tiếp điểm cơ học nghiêm trọng) |
| **Nút WK_UP trần** | `0x0F` | Đếm dư $2..4$ đơn vị/lần bấm | ⚠️ Dùng để quan sát giới hạn $t_{\text{filter}} \approx 12{,}2\ \mu\text{s} \ll t_{\text{bounce}}$ (không dùng làm nguồn đếm chuẩn) |
| **Nguồn xung sạch (từ Timer khác / máy phát xung)** | `0x0F` | Bộ đếm tăng chính xác 100% theo từng xung | ✅ Đạt chuẩn kiểm chứng Counter phần cứng |

**Bảng 2: Kiểm thử tràn chu kỳ khi cấp nguồn xung sạch 10 xung/lô (`ARR = 9`)**

| Số xung sạch đưa vào `PA0` | Giá trị `TIM2->CNT` | Trạng thái 4 bit PD15..PD12 | Trạng thái LED1 PA6 (Báo đủ 10) |
|:---:|:---:|:---:|:---:|
| Khởi động | `0` | `0 0 0 0` | TẮT (Mức High) |
| 3 xung | `3` | `0 0 1 1` | TẮT |
| 7 xung | `7` | `0 1 1 1` | TẮT |
| 9 xung | `9` | `1 0 0 1` | TẮT |
| **Xung thứ 10** | **`0` (Tràn về 0)** | **`0 0 0 0`** | **SÁNG (Đã sinh ngắt UEV, tăng `s_batch_count`)** |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Bấm nút 1 lần nhưng bộ đếm tăng 2-4 đơn vị** | • Rung nảy cơ khí của tiếp điểm nút bấm `WK_UP` kéo dài $5 - 20\text{ ms}$, vượt xa khả năng lọc tối đa của bộ lọc số phần cứng `IC1F` ($t_ {\text{filter}} \approx 12{,}2\ \mu\text{s}$). | • Dùng **nguồn xung điện tử sạch** (máy phát xung hoặc Timer khác) để kiểm chứng chức năng đếm chính xác của `TIM2`; chỉ dùng nút `WK_UP` để quan sát giới hạn bộ lọc `IC1F`. |
| **2. Bấm nút nhưng bộ đếm `TIM2->CNT` không tăng** | • Chưa cấu hình chân PA0 sang chức năng thay thế `AF1` (`TIM2_CH1`).<br>• Chưa chọn chế độ Slave `SMS = 111b` (External Clock Mode 1) hoặc nguồn Trigger `TS = 101b`.<br>• Chưa bật bit cho phép bộ đếm `CEN = 1` trong `TIM2->CR1`. | • Kiểm tra thanh ghi: `GPIOA->MODER` bit 1:0 phải là `10b`, `GPIOA->AFR[0]` bit 3:0 phải là `0001b`.<br>• Kiểm tra `TIM2->SMCR`: `TS = 5`, `SMS = 7`. |
| **3. Ngắt UEV kích hoạt ngay khi vừa chạy xong hàm Init** | • Lệnh `TIM2->EGR = TIM_EGR_UG;` tự động set cờ `UIF = 1`.<br>• Chưa xóa cờ rác trước khi bật ngắt NVIC. | • Luôn xóa ngay cờ rác bằng cơ chế `rc_w0` trước khi bật NVIC:<br>`TIM2->EGR = TIM_EGR_UG;`<br>`TIM2->SR = ~TIM_SR_UIF;`. |
| **4. Bộ đếm tăng khi THẢ nút thay vì khi NHẤN nút** | • Cấu hình sai cực tính cạnh kích: bit `CC1P = 1` (Falling Edge) trong khi nút WK_UP là Active-High. | • Đảm bảo `CC1P = 0` trong `TIM2->CCER` để bộ đếm chỉ tăng khi có sườn lên (Rising Edge). |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Tại sao trong chế độ đếm xung ngoài `External Clock Mode 1`, thường thiết lập thanh ghi Prescaler `TIM2->PSC = 0`? Nếu nạp $\text{PSC} = 1$ thì hiện tượng gì sẽ xảy ra?
   - *Gợi ý trả lời:* Thiết lập `PSC = 0` đồng nghĩa với việc không chia tần số xung ngõ vào, giúp mỗi một xung từ nút bấm/cảm biến sẽ làm bộ đếm tăng đúng 1 đơn vị. Nếu nạp `PSC = 1`, hệ số chia sẽ là $PSC + 1 = 2$, nghĩa là phải bấm nút 2 lần thì bộ đếm mới tăng 1 đơn vị.
2. **Câu 2:** Phân tích sự khác biệt giữa hai nguồn kích `TI1FP1` (`TS = 101b`) và `TI1ED` (`TS = 100b`) trong thanh ghi `TIMx_SMCR`. Nguồn kích nào cho phép đi qua bộ lọc số chống nhiễu `IC1F`?
   - *Gợi ý trả lời:* `TI1FP1` (TI1 Filtered and Polarity-selected) cho phép tín hiệu đi qua cả khối lọc số chống rung phím `IC1F` và khối chọn cực tính `CC1P`. Ngược lại, `TI1ED` (TI1 Edge Detector) lấy tín hiệu bắt cả 2 sườn (Edge Detector) mà không áp dụng bộ chọn cực tính độc lập. Nguồn `TI1FP1` là nguồn chuẩn mực cho bài toán đếm xung ngoài có lọc chống dội.
3. **Câu 3:** So sánh ưu nhược điểm giữa phương pháp đếm xung bằng ngắt ngoài EXTI (Chương 06) và đếm xung bằng Timer Counter Mode (Chương 07). Khi tín hiệu có tần số cao ($> 100\text{ kHz}$), phương pháp nào tối ưu hơn cho CPU? Vì sao?
   - *Gợi ý trả lời:* Đếm bằng EXTI buộc CPU phải nhảy vào ngắt sau mỗi xung, gây quá tải CPU nếu tần số cao ($100\text{ kHz}$ ngắt/giây sẽ chiếm trọn $100\%$ CPU). Ngược lại, Timer Counter Mode đếm hoàn toàn bằng phần cứng mà không làm tiêu tốn chu kỳ lệnh nào của CPU; CPU chỉ nhận duy nhất một ngắt khi bộ đếm đã gom đủ lô hàng ($ARR$ tràn), do đó tối ưu vượt trội ở tần số cao.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Kiểm thử đếm xung tần số cao từ máy phát hàm):**
   - Đưa xung vuông tần số cao ($10\text{ kHz}$ đến $100\text{ kHz}$, biên độ $3.3\text{ V}$) từ máy phát sóng (Function Generator) hoặc từ một chân PWM (ví dụ TIM3 PA6) vào chân ngõ vào PA0.
   - Quan sát giá trị `TIM2->CNT` tăng tốc độ cực nhanh trong Watch Window và xác nhận CPU vẫn hoàn toàn rảnh rỗi thực thi vòng lặp chính.
2. **Thử thách 2 (Chế tạo Tần số kế điện tử Digital Frequency Meter):**
   - Ghép tầng song song hai bộ định thời:
     - **TIM3 (Time Base):** Định thời tạo cửa sổ thời gian chuẩn chính xác đúng $1.000\text{ s}$ (Gate Time).
     - **TIM2 (Counter):** Đếm tích lũy số lượng xung ngoài đưa vào chân PA0 trong suốt khoảng thời gian $1\text{ giây}$ này.
     - Khi TIM3 phát ngắt $1\text{ s}$: Đọc giá trị `TIM2->CNT`, gán giá trị này chính là tần số tín hiệu $f\text{ (Hz)}$, sau đó reset `TIM2->CNT = 0` cho chu kỳ đo tiếp theo.
3. **Thử thách 3 (Bộ đếm bao bì tự động có nút Reset K1 trên chân PE3):**
   - Bổ sung nút nhấn có sẵn trên kit `K1` tại chân `PE3` (cấu hình ngắt ngoài EXTI3, Active-Low).
   - Khi nhấn nút `PE3`, cưỡng chế xóa bộ đếm `__HAL_TIM_SET_COUNTER(&htim2, 0)` và tắt còi/LED cảnh báo.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Cấu hình Alternate Function & Slave Mode** | Định tuyến đúng PA0 sang AF1 (`TIM2_CH1`), cấu hình chuẩn `TS = 101b` và `SMS = 111b` (External Clock Mode 1) | Cấu hình thiếu Slave Mode khiến bộ đếm không nhận nhịp ngoài | Không cấu hình được chân GPIO hoặc sai chế độ Timer |
| **Khử nhiễu & Đếm chính xác** | Dùng `WK_UP` để minh họa giới hạn `IC1F = 0x0F`, dùng **nguồn xung sạch** để chứng minh đếm đúng từng cạnh | Cấu hình lọc sai hoặc chưa phân biệt nguồn xung sạch với nút cơ khí | Không cấu hình bộ lọc hoặc không giải thích được hiện tượng dội phím |
| **Xử lý tràn chu kỳ & Ngắt UEV** | Nạp đúng $ARR = 9$, ngắt UEV kích hoạt chính xác ở lần bấm thứ 10, đảo LED1 (PA6) ổn định | Đặt sai ARR (ví dụ ARR = 10) dẫn đến đếm 11 lần mới tràn | Không kích hoạt được ngắt hoặc treo chip do quên xóa cờ UIF |
| **Hiểu bản chất kỹ thuật** | Phân biệt rõ ưu thế của Counter Mode so với ngắt EXTI ở tần số cao, giải thích rõ cơ chế hoạt động của bộ lọc số | Chỉ viết code theo mẫu nhưng không giải thích được vai trò của thanh ghi SMCR và CCMR1 | Không nắm được nguyên lý đếm sự kiện ngoài |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Lý thuyết Chương 06: Timer cơ bản và đa năng](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | [[Lab 07A - Dinh thoi Timer tao ngat chu ky 1s Bare-metal va HAL|← Lab 07A (Timer ngắt 1s)]] | [[Lab 08A - Phat xung PWM dieu khien LED va Servo SG90|Bài tiếp: Lab 08A (PWM & Servo SG90) →]]

---
**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_07b #counter #external_clock #timer #bare_metal #hal #stm32f407vet6 #f4ve #debounce #ic1f

