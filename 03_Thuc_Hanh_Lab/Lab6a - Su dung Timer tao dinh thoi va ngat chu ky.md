> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 7)**
> [← Lab5 – Ngắt ngoại vi EXTI và NVIC](Lab5%20-%20Ngat%20ngoai%20EXTI%20va%20quan%20ly%20ngat%20NVIC.md) | [📖 Lý thuyết Chương 06](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2006%20%28Mới%29%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | [Bài tiếp: Lab6b – Đếm sự kiện ngoài bằng Timer →](Lab6b%20-%20Dem%20su%20kien%20ben%20ngoai%20bang%20Timer%20Counter.md)

---

# Bài Thực hành Lab6a: Định thời Timer bằng Polling và Interrupt (Bare-metal và HAL)

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 7** (`Chương 06` – Bộ định thời Timer cơ bản và đa năng; `Phần A: TIM6 Polling` và `Phần B: TIM6 Update Interrupt` là nội dung trọng tâm, `Phần C: TIM2 32-bit` là phần mở rộng không bắt buộc trong 90 phút).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 06 (Mới)** (Timers cơ bản và đa năng) và hoàn thành **Lab4a**, **Lab5**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát và làm chủ khối tạo cơ sở thời gian (Time-Base Generator) trên vi điều khiển STM32F407VET6 thông qua bộ định thời cơ bản TIM6 ($16\text{-bit}$) và mở rộng với TIM2 ($32\text{-bit}$). Nội dung thực hành gồm lập trình tạo khoảng thời gian trễ chính xác và ngắt định kỳ chu kỳ $1.0\text{ giây}$ để đảo trạng thái LED1 Onboard (**PA6**) và LED2 Onboard (**PA7**) bằng hai phương pháp: **Bare-metal CMSIS** (can thiệp trực tiếp các thanh ghi `RCC`, `TIMx_PSC`, `TIMx_ARR`, `TIMx_DIER`, `TIMx_SR`, `TIMx_CR1` và `NVIC`) và **Thư viện chuẩn HAL** (`HAL_TIM_Base_Init`, `HAL_TIM_Base_Start_IT`, `HAL_TIM_PeriodElapsedCallback`). Đo đạc, phân tích độ chính xác và jitter bằng Keil C Watch Window và máy hiện sóng Oscilloscope.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. **Hiểu rõ cấu trúc Time-Base Unit:** Nắm vững nguyên lý hoạt động của bộ chia tần Prescaler (PSC), thanh ghi tự động nạp lại Auto-Reload Register (ARR), bộ đếm Counter (CNT) và cơ chế bộ đệm hai tầng Shadow Registers.
> 2. **Làm chủ Clock Tree cho hệ thống Timers:** Giải thích chính xác cơ chế mạch nhân đôi tần số tự động (*Clock Doubler / Multiplier*) trên bus APB1/APB2 và tính toán chính xác tần số xung nhịp cơ sở $F_{\text{TIMCLK}} = 84\text{ MHz}$ (khi bus APB1 chạy $42\text{ MHz}$).
> 3. **Thiết kế cơ sở thời gian chuẩn:** Tính toán chính xác giá trị $PSC = 8399$ và $ARR = 9999$ để tạo ra nhịp đếm $10\text{ kHz}$ và chu kỳ ngắt chính xác $1.0\text{ s}$ ($1000\text{ ms}$).
> 4. **Phân biệt cơ chế xóa cờ ngắt:** Hiểu sâu sắc sự khác biệt giữa cơ chế **rc_w0** (Read / Clear by writing 0) trên thanh ghi trạng thái Timer `TIMx->SR` và cơ chế **W1C** (Write 1 to Clear) của ngắt ngoài `EXTI->PR`.
> 5. **Nắm vững quy trình cấu hình Bare-metal 6 bước:** Cấp Clock ngoại vi $\rightarrow$ Nạp PSC/ARR $\rightarrow$ Tạo sự kiện đồng bộ Shadow Register và "Khóa đuôi" cờ rác $\rightarrow$ Cấu hình cho phép ngắt (DIER) $\rightarrow$ Kích hoạt NVIC $\rightarrow$ Bật bộ đếm (CEN).
> 6. **Lập trình thành thạo với thư viện HAL:** Cấu hình Time-Base bằng STM32CubeMX, khởi tạo ngắt với `HAL_TIM_Base_Start_IT()`, xử lý phân luồng trong callback `HAL_TIM_PeriodElapsedCallback()`.
> 7. **Đo kiểm thực nghiệm:** Sử dụng Keil C Watch Window để giám sát thanh ghi thời gian thực và dùng Oscilloscope đo đạc chu kỳ sóng vuông ngõ ra, kiểm chứng sai số thời gian $< 0.1\%$ và độ ổn định tần số.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn LED1 (PA6 Pin 31), LED2 (PA7 Pin 32), thạch anh HSE 8 MHz |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Cáp bus nạp SWD nối Header P1 |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số kênh đôi (băng thông $\ge 20\text{ MHz}$) | 01 | Đo kiểm chu kỳ xung vuông ngõ ra tại PA6 |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp nguồn 5V DC | 01 | Cấp nguồn nuôi bo mạch qua cổng USB |
| 5 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt driver ST-Link USB |

### 1.2 Sơ đồ kết nối phần cứng và thiết bị đo kiểm

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                    STM32F407VET6 (LQFP100)                              │
│                                                                         │
│  [NGOẠI VI NỘI BỘ]                                                      │
│  APB1 = 42 MHz → xung Timer ×2 = 84 MHz ──► TIM6 (Basic Timer)          │
│                                              │                          │
│                                              └──► Update Event mỗi 1.0s │
│                                                    │                    │
│                                                    └──► NVIC IRQ 54     │
│                                                                         │
│  [NGÕ RA CHỈ THỊ ONBOARD]                                               │
│  3.3V ───[ LED1 (D1) Onboard ]───[ R 1kΩ ]─── PA6 (Pin 31)              │ ──► Active-Low (LOW: Sáng, HIGH: Tắt)
│  3.3V ───[ LED2 (D3) Onboard ]───[ R 1kΩ ]─── PA7 (Pin 32)              │ ──► Active-Low (LOW: Sáng, HIGH: Tắt)
│  → Lưu ý: TIM6 là Basic Timer KHÔNG có chân xuất xung trực tiếp;        │
│    mức PA6 do chương trình trong main() (hoặc ISR) thay đổi mỗi 1.0s.   │
└─────────────────────────────────────────────────────────────────────────┘
          │ (PA6)                               │ (GND chung)
          ▼                                     ▼
   ┌─────────────┐                       ┌─────────────┐
   │ Que đo CH1  │ (Oscilloscope)        │ Kẹp mass ⏚  │
   └─────────────┘                       └─────────────┘

    MẠCH NẠP ST-LINK V2 RỜI ──► CẮM VÀO HEADER P1 TRÊN BO MẠCH F4VE:
    ┌──────────────────────────┐             ┌─────────────────────────┐
    │  Chân ST-Link V2         │             │  Header P1 trên Kit     │
    ├──────────────────────────┤             ├─────────────────────────┤
    │  VTref / 3.3V (Tùy chọn) │ - - - - - - │  3V3 (Chỉ nối nếu cần)  │
    │  SWDIO                   │ ──────────► │  PA13 (SWDIO)           │
    │  SWCLK                   │ ──────────► │  PA14 (SWCLK)           │
    │  GND                     │ ──────────► │  GND (Mass chung)       │
    └──────────────────────────┘             └─────────────────────────┘
```
*(Lưu ý: Kit cấp nguồn riêng qua Micro-USB; không mặc định chân `VCC` của mọi ST-Link là ngõ cấp nguồn cho Kit. Số thứ tự chân phụ thuộc loại mạch ST-Link và đầu cáp — đối chiếu đúng nhãn `SWDIO`, `SWCLK`, `GND`, `VTref` trên thiết bị thực tế.)*

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI

### 2.1 Cấu trúc Clock cấp cho Timer trên Bus APB1

Trên vi điều khiển STM32F407 cấu hình hoạt động ở tần số cực đại $168\text{ MHz}$:
- Xung nhịp hệ thống $\text{SYSCLK} = \text{HCLK} = 168\text{ MHz}$.
- Trục bus ngoại vi **APB1** có tần số tối đa $42\text{ MHz}$ (Hệ số chia $\text{APB1 Prescaler} = /4$).
- Quy tắc cấp xung Timer trên STM32F407:
  - Khi **APB Prescaler $= 1$**, xung Timer bằng `PCLK` ($F_{\text{TIMCLK}} = F_{\text{PCLK}}$).
  - Khi **APB Prescaler $\neq 1$** (ở đây $\text{PPRE1} = /4$), xung Timer bằng **2 lần `PCLK`**:
  $$F_{\text{TIMCLK(APB1)}} = 2 \times F_{\text{PCLK1}} = 2 \times 42\text{ MHz} = 84\text{ MHz}$$

| Thông số | Giá trị |
|---|---|
| `SYSCLK` | `168 MHz` |
| `HCLK` | `168 MHz` |
| `PCLK1` | `42 MHz` |
| `TIMCLK APB1` | `84 MHz` |
- Toàn bộ các bộ định thời thuộc bus APB1 (**TIM2, TIM3, TIM4, TIM5, TIM6, TIM7, TIM12, TIM13, TIM14**) đều nhận xung nhịp nội cấp vào khối Time-Base là **$84\text{ MHz}$**.

```text
[HSE 8MHz / HSI 16MHz] ──► [PLL] ──► SYSCLK (168 MHz)
                                          │
                                          ▼ [AHB Prescaler /1]
                                     HCLK (168 MHz)
                                          │
                                          ▼ [APB1 Prescaler /4]
                                     PCLK1 (42 MHz)
                                          │
                         [Bộ nhân đôi: nếu Div > 1 → x2]
                                          │
                                          ▼
                      F_TIMCLK = 84 MHz  (Cấp cho TIM6, TIM2, TIM3...)
```

### 2.2 Công thức tính toán thông số Time-Base Unit ($PSC = 8399, ARR = 9999$)

Khối cơ sở thời gian hoạt động theo nguyên lý đếm tiến:
- **`PSC` (Prescaler):** Chia tần số clock đầu vào trước khi đưa vào bộ đếm `CNT`.
- **`ARR` (Auto-Reload Register):** Xác định giá trị đếm cực đại.
- **`CNT` (Counter):** Chứa giá trị đếm hiện thời. Khi `CNT` đếm từ `0` đến `ARR` rồi quay về `0`, Timer tạo **Update Event (`UEV`)** — tổng số nhịp đếm là **`ARR + 1`**, không phải `ARR`.
1. **Tần số nhịp đếm của bộ đếm CNT ($f_{\text{CNT}}$ — tín hiệu CK_CNT):**
   $$f_{\text{CNT}} = \frac{F_{\text{TIMCLK}}}{PSC + 1}$$
   *Chu kỳ của 1 bước nhảy (tick):* $T_{\text{tick}} = \frac{1}{f_{\text{CNT}}} = \frac{PSC + 1}{F_{\text{TIMCLK}}}$

2. **Chu kỳ sự kiện cập nhật tràn bộ đếm (Update Event - UEV):**
   Bộ đếm $CNT$ đếm tăng từ $0$ lên đến $ARR$, sau đó tràn về $0$ và sinh cờ tràn $UIF$. Tổng số bước đếm trong một chu kỳ là $(ARR + 1)$.
   $$T_{\text{overflow}} = (ARR + 1) \times T_{\text{tick}} = \frac{(PSC + 1) \times (ARR + 1)}{F_{\text{TIMCLK}}}$$
   $$f_{\text{overflow}} = \frac{F_{\text{TIMCLK}}}{(PSC + 1) \times (ARR + 1)}$$

> [!TIP] **Giải thích chi tiết vì sao chọn $PSC = 8399$ và $ARR = 9999$:**
> - Nguồn xung cấp cho TIM6 là $F_{\text{TIMCLK}} = 84\text{ MHz} = 84\,000\,000\text{ Hz}$.
> - Yêu cầu bộ đếm chạy ở tần số nhịp đếm tròn $10\text{ kHz}$ ($10\,000\text{ xung/giây}$, mỗi tick ứng với $T_{tick} = 0.1\text{ ms} = 100\text{ }\mu\text{s}$):
>
$$PSC + 1 = \frac{84\,000\,000}{10\,000} = 8400 \implies PSC = 8400 - 1 = 8399$$
>
> - Để tạo chu kỳ ngắt chính xác $T = 1.0\text{ giây} = 1000\text{ ms}$:
>
$$ARR + 1 = \frac{T}{T_{tick}} = \frac{1000\text{ ms}}{0.1\text{ ms}} = 10\,000 \implies ARR = 10\,000 - 1 = 9999$$
> - Giá trị $9999 \le 65535$ nằm gọn trong thanh ghi $16\text{-bit}$ của TIM6!

### 2.3 Bản đồ thanh ghi bộ định thời TIM6 (Địa chỉ tuyệt đối trên STM32F407)

Khối Basic Timer TIM6 có địa chỉ cơ sở tại `0x4000 1000` trên bus APB1:

| Tên thanh ghi | Địa chỉ tuyệt đối | Ký hiệu CMSIS | Kiểu truy xuất | Chức năng chi tiết |
|:--------------|:-----------------:|:--------------|:--------------:|:-------------------|
| **RCC_APB1ENR** | `0x4002 3840` | `RCC->APB1ENR` | R/W | Bit 4 (`TIM6EN`): Cấp xung Clock cho TIM6 |
| **TIM6_CR1** | `0x4000 1000` | `TIM6->CR1` | R/W | Bit 0 (`CEN`): Bật/Tắt bộ đếm; Bit 7 (`ARPE`): Đệm ARR |
| **TIM6_CR2** | `0x4000 1004` | `TIM6->CR2` | R/W | Bit [6:4] (`MMS`): Chọn tín hiệu kích TRGO (kết nối DAC/ADC) |
| **TIM6_DIER** | `0x4000 100C` | `TIM6->DIER` | R/W | Bit 0 (`UIE`): Cho phép ngắt cập nhật tràn (Update Interrupt) |
| **TIM6_SR** | `0x4000 1010` | `TIM6->SR` | **rc_w0** | Bit 0 (`UIF`): Cờ ngắt tràn. **Xóa bằng cách ghi 0!** |
| **TIM6_EGR** | `0x4000 1014` | `TIM6->EGR` | W (Chỉ ghi) | Bit 0 (`UG`): Ép sinh sự kiện cập nhật để nạp Shadow Register |
| **TIM6_CNT** | `0x4000 1024` | `TIM6->CNT` | R/W | Thanh ghi chứa giá trị đếm hiện thời (16-bit) |
| **TIM6_PSC** | `0x4000 1028` | `TIM6->PSC` | R/W | Thanh ghi hệ số chia tần số Prescaler (16-bit) |
| **TIM6_ARR** | `0x4000 102C` | `TIM6->ARR` | R/W | Thanh ghi nạp lại chu kỳ tự động (16-bit) |
| **NVIC_ISER[1]** | `0xE000 E104` | `NVIC->ISER[1]` | R/W | Bit 22: Kích hoạt kênh ngắt số 54 (`TIM6_DAC_IRQn`) |
| **NVIC_IP[54]** | `0xE000 E436` | `NVIC->IP[54]` | R/W | Byte quy định độ ưu tiên ngắt của `TIM6_DAC_IRQn` |

> [!CAUTION] **ĐIỂM NHẤN CỐT LÕI: Phân biệt cơ chế xóa cờ rc_w0 và W1C**
> - **EXTI->PR (Ngắt ngoài):** Cơ chế **W1C** (Write 1 to Clear) $\rightarrow$ Ghi bit `1` vào để xóa cờ: `EXTI->PR = (1UL << 0);`.
> - **TIMx->SR (Bộ định thời Timer):** Cơ chế **rc_w0** (Read / Clear by software writing 0) $\rightarrow$ Ghi bit `0` để xóa cờ: **`TIM6->SR = ~TIM_SR_UIF;`** *(tránh dùng `&=` đọc–sửa–ghi trên các Timer đa năng có nhiều cờ thay đổi đồng thời)*.
>   Nếu viết `TIM6->SR |= TIM_SR_UIF;` (ghi 1) thì cờ `UIF` **không hề bị xóa**, dẫn đến việc CPU vừa thoát khỏi ISR sẽ bị kéo quay ngược lại ISR vô hạn lần làm **treo hệ thống**!

---

## 3. PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

> [!IMPORTANT] **Giả thiết xung nhịp cho Phần 1:**
> Các giá trị `PSC = 83` (Polling) và `PSC = 8399` (Interrupt) được tính cho cấu hình chuẩn **`SYSCLK = 168 MHz` (`APB1 TIMCLK = 84 MHz`)**. Trong mã nguồn Bare-metal bên dưới, **bắt buộc gọi `SystemClock_Config()`** *(được cung cấp trong tệp cấu hình clock dùng chung từ `Lab00`/CubeMX)* trước khi khởi tạo `TIM6`; nếu bỏ qua bước này, chip chạy `HSI 16 MHz` mặc định và `PSC = 83` sẽ không tạo tick `1 µs`.

### 3.1 Phần A (Buổi 7): Delay phần cứng bằng kỹ thuật Polling cờ `UIF`

Phương pháp Polling giúp xây dựng hàm trễ sử dụng Timer phần cứng với độ phân giải `1 µs` theo clock và `PSC/ARR` *(lưu ý tổng thời gian trễ thực tế còn phụ thuộc thời gian thực thi lệnh cấu hình, vòng lặp kiểm tra cờ và độ chính xác nguồn clock; đây là hàm **blocking**, lặp lại thiết lập Timer cho từng mili-giây nên làm tăng overhead phần mềm)*.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB6A – PHẦN 1.1: BARE-METAL CMSIS (POLLING DELAY)
 * Ngoại vi: TIM6 (Basic Timer) trên Bus APB1 (84 MHz)
 * Mục tiêu: Xây dựng hàm trễ phần cứng chính xác TIM6_Delay_ms() bằng Polling UIF
 * Kit: STM32F407VET6 (F4VE) – LED1: PA6 (Active-Low)
 * ============================================================================== */

#include "stm32f4xx.h"

/* Cấu hình chân LED1 (PA6) Onboard */
static void GPIO_LED_Init(void) {
    /* 1. Cấp xung clock cho GPIOA qua bus AHB1 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* 2. Cấu hình PA6 làm Output Push-Pull, Low speed */
    GPIOA->MODER &= ~(3UL << (6 * 2));
    GPIOA->MODER |=  (1UL << (6 * 2));    // 01: Output
    GPIOA->OTYPER &= ~(1UL << 6);         // Push-Pull
    GPIOA->OSPEEDR &= ~(3UL << (6 * 2));  // Low speed
    GPIOA->PUPDR &= ~(3UL << (6 * 2));    // No pull

    /* Trạng thái ban đầu: Kéo HIGH để TẮT LED1 (Active-Low) */
    GPIOA->BSRR = (1UL << 6);
}

/* Khởi tạo TIM6 cơ sở thời gian 1 tick = 1 microsecond (1 us) */
static void TIM6_Polling_Init(void) {
    /* 1. Cấp clock cho TIM6 trên bus APB1 (F_TIMCLK = 84 MHz) */
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;

    /* 2. Cấu hình Prescaler để tần số đếm f_CNT = 1 MHz (chu kỳ 1 tick = 1 us)
     * PSC = (84 MHz / 1 MHz) - 1 = 84 - 1 = 83 */
    TIM6->PSC = 83;

    /* 3. Không dùng ngắt, tắt chế độ đệm ARR */
    TIM6->CR1 = 0;
}

/* Hàm delay millisecond chính xác dựa trên TIM6 */
void TIM6_Delay_ms(uint16_t ms) {
    for (uint16_t i = 0; i < ms; i++) {
        /* Cần đếm 1000 us = 1 ms -> nạp ARR = 1000 - 1 = 999 */
        TIM6->ARR = 999;
        
        /* Reset bộ đếm CNT về 0 */
        TIM6->CNT = 0;
        
        /* Ép nạp ngay cấu hình vào Shadow Register */
        TIM6->EGR = TIM_EGR_UG;
        
        /* QUAN TRỌNG: Lệnh UG tự động bật cờ UIF lên 1!
         * Ta phải xóa cờ UIF ngay lập tức theo cơ chế rc_w0 (ghi 0) */
        TIM6->SR = ~TIM_SR_UIF;

        /* Bật bộ đếm chạy (CEN = 1) */
        TIM6->CR1 |= TIM_CR1_CEN;

        /* Chờ đến khi cờ Update Interrupt Flag (UIF) bật lên 1 (đủ 1 ms) */
        while (!(TIM6->SR & TIM_SR_UIF)) {
            // Chờ phần cứng đếm xong...
        }

        /* Tắt bộ đếm và xóa cờ tràn */
        TIM6->CR1 &= ~TIM_CR1_CEN;
        TIM6->SR   = ~TIM_SR_UIF;
    }
}

int main(void) {
    SystemClock_Config();   /* Bắt buộc cấu hình HCLK = 168 MHz (TIMCLK = 84 MHz) trước khi dùng TIM6 */

    GPIO_LED_Init();
    TIM6_Polling_Init();

    while (1) {
        /* Đảo trạng thái LED1 (PA6) (có thể dùng BSRR theo chuẩn Lab3a nếu cần tránh đọc-sửa-ghi ODR) */
        GPIOA->ODR ^= (1UL << 6);

        /* Trễ dùng TIM6 Polling (1000 ms) */
        TIM6_Delay_ms(1000);
    }
}
```

---

### 3.2 Phần B (Buổi 8): Định thời Ngắt định kỳ chu kỳ 1s (Update Interrupt) bằng TIM6

Đây là phương pháp chuẩn mực trong hệ thống thời gian thực. CPU không phải đứng chờ (blocking) trong vòng lặp `while`, mà được giải phóng hoàn toàn để thực thi các tác vụ khác. Khi hết 1 giây, phần cứng Timer tự động ngắt CPU để đảo trạng thái LED.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB6A – PHẦN 1.2: BARE-METAL CMSIS (UPDATE INTERRUPT)
 * Ngoại vi: TIM6 (Basic Timer) phát ngắt chu kỳ 1.0 giây
 * F_TIMCLK: 84 MHz  |  PSC: 8399  |  ARR: 9999  |  T_INT = 1.0s
 * Kit: STM32F407VET6 (F4VE) – Điều khiển LED1 Onboard (PA6)
 * ============================================================================== */

#include "stm32f4xx.h"

/* Cờ sự kiện và biến đếm dùng chung giữa ISR và main() */
static volatile uint8_t  g_evt_tim6_1s    = 0U;
volatile uint32_t        cnt_tim6_overflow = 0U;

/* Khởi tạo GPIO cho LED1 (PA6) và LED2 (PA7) */
static void GPIO_LED_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* PA6 và PA7 Output Push-pull, Low speed */
    GPIOA->MODER &= ~((3UL << (6 * 2)) | (3UL << (7 * 2)));
    GPIOA->MODER |=  ((1UL << (6 * 2)) | (1UL << (7 * 2)));
    GPIOA->OTYPER &= ~((1UL << 6) | (1UL << 7));
    GPIOA->OSPEEDR &= ~((3UL << (6 * 2)) | (3UL << (7 * 2)));
    GPIOA->PUPDR  &= ~((3UL << (6 * 2)) | (3UL << (7 * 2)));

    /* Ban đầu kéo HIGH để TẮT cả 2 LED (Active-Low) */
    GPIOA->BSRR = (1UL << 6) | (1UL << 7);
}

/* Quy trình 6 bước chuẩn Bare-metal cấu hình Time-Base và Ngắt TIM6 */
static void TIM6_Interrupt_1s_Init(void) {
    /* -------------------------------------------------------------
     * BƯỚC 1: Cấp xung Clock cho TIM6 trên bus APB1
     * ------------------------------------------------------------- */
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;

    /* Dừng Timer trước khi cấu hình để bảo đảm trạng thái ban đầu sạch */
    TIM6->CR1 &= ~TIM_CR1_CEN;

    /* -------------------------------------------------------------
     * BƯỚC 2: Thiết lập hệ số chia Prescaler (PSC), ARR và bật ARPE
     * F_TIMCLK = 84 MHz -> PSC = 8399 (10 kHz), ARR = 9999 (1.0 s)
     * ------------------------------------------------------------- */
    TIM6->PSC  = 8399;
    TIM6->ARR  = 9999;
    TIM6->CNT  = 0;
    TIM6->CR1 |= TIM_CR1_ARPE;     /* ARPE = 1: ARR sử dụng tầng Preload Register */

    /* -------------------------------------------------------------
     * BƯỚC 3: Đồng bộ Shadow Register và Kỹ thuật "KHÓA ĐUÔI"
     * Ghi UG = 1 tạo Update Event phần mềm: PSC (có đệm nội bộ) và ARR (khi ARPE=1)
     * được nạp vào tầng hoạt động. Lệnh UG bật UIF=1, phải xóa ngay trước khi mở ngắt!
     * ------------------------------------------------------------- */
    TIM6->EGR = TIM_EGR_UG;        // Ghi trực tiếp vào thanh ghi chỉ ghi EGR (không dùng |=)
    TIM6->SR  = ~TIM_SR_UIF;       // Xóa cờ ngắt giả theo cơ chế rc_w0

    /* -------------------------------------------------------------
     * BƯỚC 4 & 5: Xóa Pending cũ trong NVIC, đặt ưu tiên, bật IRQ rồi mở UIE
     * ------------------------------------------------------------- */
    NVIC_ClearPendingIRQ(TIM6_DAC_IRQn);
    NVIC_SetPriority(TIM6_DAC_IRQn, 5);
    NVIC_EnableIRQ(TIM6_DAC_IRQn);

    TIM6->DIER |= TIM_DIER_UIE;

    /* -------------------------------------------------------------
     * BƯỚC 6: Bắt đầu kích hoạt bộ đếm chạy (CEN = 1)
     * ------------------------------------------------------------- */
    TIM6->CR1 |= TIM_CR1_CEN;
}

/* ==============================================================================
 * TRÌNH PHỤC VỤ NGẮT (ISR) — TIM6_DAC_IRQHandler
 * Ngoại vi TIM6 dùng chung đường ngắt với DAC (TIM6_DAC_IRQn, IRQ số 54)
 * ============================================================================== */
void TIM6_DAC_IRQHandler(void) {
    /* 1. Kiểm tra cờ ngắt cập nhật tràn (UIF) */
    if ((TIM6->SR & TIM_SR_UIF) != 0U) {
        /* 2. Xóa cờ UIF (rc_w0) và ghi nhận sự kiện về main() */
        TIM6->SR = ~TIM_SR_UIF;
        cnt_tim6_overflow++;
        g_evt_tim6_1s = 1U;
    }
}

int main(void) {
    SystemClock_Config();   /* Bắt buộc cấu hình HCLK = 168 MHz (TIMCLK = 84 MHz) */
    GPIO_LED_Init();
    TIM6_Interrupt_1s_Init();

    while (1) {
        if (g_evt_tim6_1s != 0U) {
            uint32_t primask = __get_PRIMASK();
            __disable_irq();
            g_evt_tim6_1s = 0U;
            __set_PRIMASK(primask);

            GPIOA->ODR ^= (1UL << 6);              /* Xử lý đảo LED1 ở main() */
        }
        /* Không dùng __WFI() ở bài cơ bản để tránh ngủ khi ngắt vừa xảy ra ngay trước lệnh __WFI() */
    }
}
```
*(Lưu ý: Cờ Boolean `g_evt_tim6_1s` chỉ có 2 trạng thái `0/1` — nếu nhiều sự kiện xảy ra trước khi `main()` xử lý thì chúng bị gộp thành 1 lần xử lý; trong bài chu kỳ `1 s` này cách dùng cờ Boolean là phù hợp, nếu cần bảo toàn số lượng sự kiện thì dùng bộ đếm sự kiện chờ. So với `Lab5`: `Lab5` dùng sự kiện ngoài qua `EXTI`, `Lab6a` dùng sự kiện nội từ `Timer` đạt `ARR` — cả hai đều qua `NVIC`, giữ ISR ngắn và xử lý ứng dụng ở `main()`.)*

---

### 3.3 Phần C (Mở rộng — không bắt buộc trong 90 phút): Sử dụng Timer 32-bit (TIM2)

Các Timer 16-bit như TIM6 chỉ đếm tối đa $ARR = 65535$. Do đó, với tần số nhịp đếm $10\text{ kHz}$, thời gian tối đa mà TIM6 tạo ra được là:
$$T_{\max} = \frac{65535 + 1}{10\,000} \approx 6.55\text{ giây}$$
Nếu muốn tạo ngắt định kỳ **$60\text{ giây}$ (1 phút)** hoặc **$1\text{ giờ}$**, lập trình viên thường phải dùng thêm biến đếm phần mềm phụ. 

Tuy nhiên, trên STM32F407, **TIM2 và TIM5 sở hữu thanh ghi đếm 32-bit mở rộng**, cho phép đếm tối đa $4\,294\,967\,295$ nhịp *(đoạn mã dưới đây minh họa cấu hình TIM2 32-bit; khi chạy độc lập cần gọi `SystemClock_Config()` và `GPIO_LED_Init()` ở Mục 3.2 để cấp clock `168 MHz` và cấu hình chân `PA7`)*:

```c
static volatile uint8_t g_evt_tim2_60s = 0U;

/* Cấu hình TIM2 (32-bit) ngắt định kỳ chính xác 60 GIÂY (1 Phút) hoàn toàn bằng phần cứng */
void TIM2_32Bit_Interrupt_60s_Init(void) {
    /* 1. Cấp xung nhịp cho TIM2 (Bus APB1: 84 MHz) */
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;
    TIM2->CR1    &= ~TIM_CR1_CEN;

    /* 2. Cấu hình PSC (10 kHz) và ARR = 599,999 (60 giây, vừa trong 32-bit) */
    TIM2->PSC  = 8399;
    TIM2->ARR  = 599999;
    TIM2->CNT  = 0;
    TIM2->CR1 |= TIM_CR1_ARPE;

    /* 3. Đồng bộ và xóa cờ rác */
    TIM2->EGR = TIM_EGR_UG;
    TIM2->SR  = ~TIM_SR_UIF;

    /* 4. Xóa Pending NVIC, cho phép ngắt TIM2 và kích hoạt NVIC */
    NVIC_ClearPendingIRQ(TIM2_IRQn);
    NVIC_SetPriority(TIM2_IRQn, 6);
    NVIC_EnableIRQ(TIM2_IRQn);
    TIM2->DIER |= TIM_DIER_UIE;

    /* 5. Bật bộ đếm TIM2 */
    TIM2->CR1 |= TIM_CR1_CEN;
}

void TIM2_IRQHandler(void) {
    if ((TIM2->SR & TIM_SR_UIF) != 0U) {
        TIM2->SR = ~TIM_SR_UIF;
        g_evt_tim2_60s = 1U;                       /* Chỉ ghi nhận sự kiện; đảo PA7 trong main() */
    }
}
```

---

## 4. PHẦN 2: LẬP TRÌNH THỰC HÀNH VỚI THƯ VIỆN CHUẨN HAL

### 4.1 Cấu hình dự án bằng STM32CubeMX

1. **Khởi tạo chân GPIO:**
   - Chân `PA6`: Cấu hình `GPIO_Output`, gán Label `LED1` (LED Onboard Pin 31 LQFP100).
   - Chân `PA7`: Cấu hình `GPIO_Output`, gán Label `LED2` (LED Onboard Pin 32 LQFP100).
2. **Cấu hình Clock Tree:**
   - Chọn thạch anh ngoài `HSE` = 8 MHz.
   - Thiết lập `PLLCLK` $\rightarrow$ `SYSCLK` = 168 MHz.
   - `APB1 Prescaler` = /4 $\rightarrow$ `APB1 peripheral clocks` = 42 MHz $\rightarrow$ **`APB1 Timer clocks` = 84 MHz**.
3. **Cấu hình Bộ định thời TIM6:**
   - Nhóm `Timers` $\rightarrow$ Chọn `TIM6`.
   - Tích chọn mục `Activated`.
   - Tại tab **Parameter Settings**:
     - `Prescaler (PSC - 16 bits value)`: `8399`
     - `Counter Mode`: `Up`
     - `Counter Period (AutoReload Register - 16 bits value)`: `9999`
     - `auto-reload preload`: `Enable`
   - Tại tab **NVIC Settings**:
     - Tích chọn `TIM6 DAC global interrupt` $\rightarrow$ `Enabled`.
     - `Preemption Priority`: `5`, `Sub Priority`: `0`.
4. **Sinh mã nguồn (Generate Code):** Nhấn **GENERATE CODE** để tạo project cho Keil MDK-ARM.

![Cấu hình TIM6 trên STM32CubeMX](../images/lab07a/fig_cubemx_tim6.png)

---

### 4.2 Mã nguồn hoàn chỉnh phía HAL

Trong file `main.c`:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
/* USER CODE END Includes */

/* Khai báo biến xử lý cấu hình Timer của HAL */
TIM_HandleTypeDef htim6;

/* Biến đếm ngắt và cờ sự kiện dùng chung giữa Callback và main() */
volatile uint32_t hal_tim6_ticks = 0U;
static volatile uint8_t g_hal_evt_tim6 = 0U;

void SystemClock_Config(void);
static void MX_GPIO_Init(void);
static void MX_TIM6_Init(void);

int main(void)
{
  HAL_Init();
  SystemClock_Config();
  MX_GPIO_Init();
  MX_TIM6_Init();

  /* Kích hoạt Timer trong chế độ ngắt và kiểm tra kết quả trả về */
  if (HAL_TIM_Base_Start_IT(&htim6) != HAL_OK)
  {
    Error_Handler();
  }

  while (1)
  {
    /* Đồng bộ mô hình với Bare-metal & Lab5: Callback ghi nhận sự kiện -> main() xử lý LED */
    if (g_hal_evt_tim6 != 0U)
    {
      uint32_t primask = __get_PRIMASK();
      __disable_irq();
      g_hal_evt_tim6 = 0U;
      __set_PRIMASK(primask);

      HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
    }
  }
}

static void MX_TIM6_Init(void)
{
  TIM_MasterConfigTypeDef sMasterConfig = {0};

  htim6.Instance = TIM6;
  htim6.Init.Prescaler = 8399;
  htim6.Init.CounterMode = TIM_COUNTERMODE_UP;
  htim6.Init.Period = 9999;
  htim6.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
  if (HAL_TIM_Base_Init(&htim6) != HAL_OK)
  {
    Error_Handler();
  }
  sMasterConfig.MasterOutputTrigger = TIM_TRGO_RESET;
  sMasterConfig.MasterSlaveMode = TIM_MASTERSLAVEMODE_DISABLE;
  if (HAL_TIMEx_MasterConfigSynchronization(&htim6, &sMasterConfig) != HAL_OK)
  {
    Error_Handler();
  }
}

static void MX_GPIO_Init(void)
{
  GPIO_InitTypeDef GPIO_InitStruct = {0};

  __HAL_RCC_GPIOA_CLK_ENABLE();

  /* Ban đầu kéo HIGH để TẮT cả 2 LED (Active-Low) */
  HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);

  GPIO_InitStruct.Pin = GPIO_PIN_6 | GPIO_PIN_7;
  GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
  HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
}

/* ==============================================================================
 * CALLBACK XỬ LÝ SỰ KIỆN TRÀN CHU KỲ CỦA CÁC BỘ TIMER TRONG THƯ VIỆN HAL
 * Chuỗi thực thi: TIM6 → NVIC → TIM6_DAC_IRQHandler() (stm32f4xx_it.c)
 *                 → HAL_TIM_IRQHandler(&htim6) [kiểm tra & xóa cờ UIF bằng phần mềm]
 *                 → HAL_TIM_PeriodElapsedCallback()
 * ============================================================================== */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
  /* BẮT BUỘC: Kiểm tra con trỏ ngoại vi để nhận diện đúng Timer gọi ngắt */
  if (htim->Instance == TIM6)
  {
    hal_tim6_ticks++;
    g_hal_evt_tim6 = 1U;
  }
}
```

---

### 4.3 So sánh đối chiếu kiến trúc Bare-metal vs HAL

| Tiêu chí phân tích | Bare-metal CMSIS | STM32Cube HAL |
|:-------------------|:-----------------|:--------------|
| **Truy cập thanh ghi** | Trực tiếp | Thông qua API |
| **Cấu hình Timer** | Tự thiết lập từng bit (`PSC`, `ARR`, `ARPE`, `DIER`, `CR1`) | Dùng hàm khởi tạo và cấu trúc cấu hình (`TIM_HandleTypeDef`) |
| **Xử lý ngắt** | Tự viết `TIM6_DAC_IRQHandler()` | `TIM6_DAC_IRQHandler()` gọi `HAL_TIM_IRQHandler()` $\rightarrow$ `HAL_TIM_PeriodElapsedCallback()` |
| **Xóa cờ ngắt (`UIF`)** | Tự xóa bằng `TIM6->SR = ~TIM_SR_UIF;` (`rc_w0`) | `HAL_TIM_IRQHandler()` kiểm tra và xóa cờ bằng thao tác ghi thanh ghi |
| **Mức độ kiểm soát** | Cao | Trừu tượng hóa nhiều hơn |
| **Khả năng bảo trì** | Cần hiểu rõ phần cứng | Dễ quản lý dự án lớn hơn |
| **Overhead** | Thường thấp hơn | Thường cao hơn do lớp trừu tượng |

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Giám sát thanh ghi bằng Keil C Watch Window

1. Biên dịch chương trình và nạp xuống kit bằng mạch nạp ST-Link (`Ctrl + F5` để vào chế độ Debug).
2. Mở cửa sổ **Watch Window** (`View` $\rightarrow$ `Watch Windows` $\rightarrow$ `Watch 1`).
3. Thêm các biến và biểu thức sau vào danh sách theo dõi:
   - `cnt_tim6_overflow` (hoặc `hal_tim6_ticks`)
   - `TIM6->CNT`
   - `TIM6->ARR`
   - `TIM6->PSC`
   - `TIM6->SR`
4. Nhấn `F5` (Run) và quan sát:
   - Thanh ghi `TIM6->CNT` đếm liên tục từ `0` đến `9999` rồi quay vòng.
   - Cứ mỗi khi `TIM6->CNT` chạm ngưỡng `9999`, biến `cnt_tim6_overflow` tăng lên 1 đơn vị.
   - Đèn LED1 (PA6) trên bo mạch đổi trạng thái nhấp nháy tuần tự mỗi giây một lần.

```text
┌────────────────────────────────────────────────────────────────────────┐
│ Watch 1                                                                │
├─────────────────────┬──────────────┬───────────────┬───────────────────┤
│ Name                │ Value        │ Type          │ Location          │
├─────────────────────┼──────────────┼───────────────┼───────────────────┤
│ cnt_tim6_overflow   │ 42           │ unsigned long │ 0x20000004        │
│ TIM6->CNT           │ 4821         │ unsigned short│ 0x40001024        │
│ TIM6->ARR           │ 9999         │ unsigned short│ 0x4000102C        │
│ TIM6->PSC           │ 8399         │ unsigned short│ 0x40001028        │
│ TIM6->SR            │ 0x0000       │ unsigned short│ 0x40001010        │
└─────────────────────┴──────────────┴───────────────┴───────────────────┘
```

---

### 5.2 Kết quả đo kiểm mong đợi trên Oscilloscope (Sai số < 0.1%)

**Kết nối đo:**
- Que đo CH1 gắn vào chân **PA6 (Pin 31)**. Kẹp mass kẹp vào chân **GND** của kit.
- Chế độ Trigger: Kênh CH1, sườn lên (Rising Edge), Sweep: Auto/Normal.
- Timebase: Cài đặt ở mức **$500\text{ ms/div}$** hoặc **$200\text{ ms/div}$**.
- Voltage: **$1.0\text{ V/div}$** hoặc **$2.0\text{ V/div}$**.

```text
               KẾT QUẢ ĐO KIỂM MONG ĐỢI TRÊN MÁY HIỆN SÓNG (OSCILLOSCOPE)
   Tín hiệu ngõ ra tại PA6 (LED1): Chu kỳ T = 2000 ms, Tần số f = 0.500 Hz
    3.3V ──┐                                   ┌─────────────────────────────────── (LED TẮT)
     0V  ──┴───────────────────────────────────┘ (LED SÁNG - Sink Active-Low)
           ◄───────────── 1000 ms ────────────►◄───────────── 1000 ms ────────────►
           ◄───────────────────────────── 2000 ms ────────────────────────────────►
```

**Bảng so sánh kết quả lý thuyết và đo đạc thực nghiệm:**

| Thông số cần đo | Giá trị lý thuyết | Kết quả đo thực tế | Sai số chấp nhận được |
|:---|:---:|:---:|:---:|
| **Thời gian mức CAO ($T_ {\text{HIGH}}$)** | $1000.0\text{ ms}$ | `............ ms` | $< 0.1\%$ |
| **Thời gian mức THẤP ($T_ {\text{LOW}}$)** | $1000.0\text{ ms}$ | `............ ms` | $< 0.1\%$ |
| **Chu kỳ toàn phần ($T_ {\text{Period}}$)** | $2000.0\text{ ms}$ | `............ ms` | $< 0.1\%$ |
| **Tần số sóng vuông ($f$)** | $0.500\text{ Hz}$ | `............ Hz` | $< 0.1\%$ |
| **Biên độ điện áp ($V_ {OH}$)** | $3.3\text{ V}$ | `............ V` | $\pm 5\%$ |

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Tính toán dùng tần số $42\text{ MHz}$ khiến chu kỳ ngắt nhanh gấp đôi (0.5s thay vì 1s)** | • Quên mạch nhân đôi tần số tự động (Clock Doubler) trên bus APB1.<br>• Khi hệ số chia APB1 $\neq 1$ ($/4$), xung cấp cho Timer tự động nhân đôi: $F_ {\text{TIMCLK}} = 42\text{ MHz} \times 2 = 84\text{ MHz}$. | • Luôn lấy $84\text{ MHz}$ làm cơ sở tính toán cho các Timer thuộc APB1 (TIM2–TIM7, TIM12–TIM14) và $168\text{ MHz}$ cho các Timer thuộc APB2 (TIM1, TIM8–TIM11). |
| **2. Vi điều khiển bị treo cứng ngay khi vào ngắt Timer** | • Xóa cờ ngắt sai quy cách: ghi bit 1 để xóa (nhầm với EXTI) hoặc viết `TIM6->SR \|= TIM_SR_UIF`. | • Luôn xóa cờ theo cơ chế `rc_w0`: `TIM6->SR = ~TIM_SR_UIF;`. |
| **3. Ngắt giả kích hoạt ngay lập tức khi vừa khởi tạo xong Timer** | • Lệnh `TIM6->EGR = TIM_EGR_UG;` đồng thời set bit `UIF = 1`. | • Luôn xóa ngay cờ rác trước khi bật NVIC:<br>`TIM6->EGR = TIM_EGR_UG;`<br>`TIM6->SR = ~TIM_SR_UIF;`. |
| **4. Các Timer khác hoạt động cũng làm đảo trạng thái LED loạn xạ trong HAL** | • Thư viện HAL gom tất cả các ngắt tràn Timer về chung một hàm duy nhất là `HAL_TIM_PeriodElapsedCallback()`. | • Luôn luôn đặt điều kiện lọc con trỏ ngoại vi:<br>`if (htim->Instance == TIM6) { ... }`. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Tại sao tần số cấp cho các khối Timer trên bus APB1 của STM32F407 là $84\text{ MHz}$ trong khi tần số bus ngoại vi APB1 chỉ là $42\text{ MHz}$?
   - *Gợi ý trả lời:* Theo kiến trúc Clock Tree của dòng STM32F4, trên đường cấp xung từ bus APB sang các bộ Timer có một khối mạch nhân đôi tần số tự động (Timer Clock Multiplier). Nếu hệ số chia tần của APB Prescaler khác 1 (trong trường hợp này APB1 chia 4 để đạt $42\text{ MHz}$ từ $168\text{ MHz}$), mạch nhân đôi sẽ tự kích hoạt nhân $2$ tần số $PCLK1$, đưa tần số xung cấp cho Timer lên thành $42 \times 2 = 84\text{ MHz}$.
2. **Câu 2:** Giải thích vai trò của bit `ARPE` (Auto-reload preload enable) trong thanh ghi `TIMx_CR1`. Hiện tượng gì xảy ra khi thay đổi giá trị $ARR$ lúc Timer đang chạy nếu `ARPE = 0` so với `ARPE = 1`?
   - *Gợi ý trả lời:* Khi `ARPE = 0`, giá trị ghi vào `ARR` sẽ có hiệu lực ngay lập tức. Nếu bộ đếm hiện tại $CNT$ đã vượt qua giá trị $ARR$ mới vừa ghi, Timer sẽ buộc phải đếm tiếp tới giá trị cực đại ($0xFFFF$) rồi mới quay về $0$, gây ra một chu kỳ lỗi cực dài. Khi `ARPE = 1`, giá trị mới được giữ ở tầng Preload và chỉ được chuyển vào tầng Shadow khi xảy ra sự kiện tràn kế tiếp, đảm bảo tính liên tục và an toàn của chu kỳ.
3. **Câu 3:** Trình bày sự khác biệt giữa cơ chế xóa cờ **rc_w0** trên `TIMx->SR` và cơ chế **W1C** trên `EXTI->PR`.
   - *Gợi ý trả lời:* Cơ chế `rc_w0` yêu cầu phần mềm ghi giá trị `0` vào vị trí bit để xóa cờ, việc ghi giá trị `1` không làm ảnh hưởng tới trạng thái bit. Ngược lại, cơ chế `W1C` yêu cầu ghi giá trị `1` để kích hoạt mạch logic phần cứng xóa cờ về `0`, còn ghi `0` không có tác dụng.
4. **Câu 4:** Khi dùng TIM6 Polling, CPU phải chờ cờ `UIF`. Khi chuyển sang Update Interrupt, CPU được giải phóng như thế nào? Phân tích sự khác biệt giữa hai phương pháp.
5. **Câu 5:** Vì sao khi đảo LED tại mỗi lần Timer phát ngắt `1 giây`, chu kỳ toàn phần của tín hiệu `PA6` là `2 giây`, không phải `1 giây`?

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Tạo đồng hồ bấm giờ Stopwatch độ phân giải 1 ms):**
   - Cấu hình TIM6 tạo tick `1 ms`; chỉ tăng biến thời gian trong ISR/Callback ở mức tối thiểu, xử lý nhấn/nhả nút `WK_UP (PA0)` trong `main()` và **không gọi hàm delay blocking trong ISR**.
2. **Thử thách 2 (Định thời gian cực lớn 10 phút dùng TIM2 32-bit):**
   - Trình bày trước cách tính $ARR = (600 \times 10\,000) - 1 = 5\,999\,999$ (với $PSC = 8399$) rồi viết chương trình cấu hình TIM2 $32\text{-bit}$ phát ngắt mỗi $10\text{ phút}$ ($600\text{ giây}$) bằng phần cứng.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC — 10 ĐIỂM)

| Tiêu chí | Điểm | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---:|:---|:---|:---|
| **Cấu hình Clock Tree, tính PSC và ARR** | 2,0 | Tính đúng $F_{\text{TIMCLK}} = 84\text{ MHz}$, nạp đúng $PSC = 8399$, $ARR = 9999$ | Tính sai do quên quy tắc nhân 2 của APB1 | Không cấu hình được PSC/ARR |
| **Triển khai Timer Polling** | 2,0 | Xây dựng đúng hàm `TIM6_Delay_ms()` dùng `UIF` và giải thích tính blocking | Chạy được nhưng thiếu xóa `UIF` sau `UG` | Không chạy hoặc lặp vô tận |
| **Triển khai Timer Interrupt & ISR** | 2,5 | Xóa cờ `rc_w0` đúng (`TIM6->SR = ~TIM_SR_UIF;`), bật `ARPE`, ISR ngắn chuyển cờ về `main()` | Quên xóa cờ rác sau `UG` hoặc xử lý nặng trong ISR | Xóa cờ sai gây treo chip |
| **Debugger & kiểm tra thanh ghi** | 1,5 | Quan sát đúng `CNT`, `ARR`, `PSC`, `SR` và phân biệt `rc_w0` vs `W1C` | Đọc được thanh ghi nhưng chưa giải thích được Shadow/ARPE | Không dùng được Watch Window |
| **Đo kiểm, giải thích chu kỳ và sai số** | 2,0 | PA6 nhấp nháy chu kỳ $2\text{ s}$ ($1\text{ s}$ sáng / $1\text{ s}$ tắt), đo kiểm Oscilloscope đạt | LED chớp nhưng chưa giải thích được chu kỳ $2\text{ s}$ | Không đo kiểm được trên kit |

> [!TIP] **Chuyển tiếp sang `Lab6b`:**
> Trong `Lab6a`, sinh viên đã sử dụng clock nội để tạo cơ sở thời gian, tạo trễ và phát sinh ngắt định kỳ. Tuy nhiên, Timer của STM32F407 không chỉ hoạt động như một bộ định thời mà còn có thể đếm các sự kiện từ bên ngoài. Trong **`Lab6b`**, sinh viên sẽ sử dụng `TIM2` ở chế độ **External Clock Mode 1** để đếm xung đầu vào, qua đó tìm hiểu khả năng xử lý sự kiện vật lý bằng phần cứng mà không cần CPU trực tiếp đếm từng xung.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 7)**
> [← Lab5 – Ngắt ngoại vi EXTI và NVIC](Lab5%20-%20Ngat%20ngoai%20EXTI%20va%20quan%20ly%20ngat%20NVIC.md) | [📖 Lý thuyết Chương 06](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2006%20%28Mới%29%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | [Bài tiếp: Lab6b – Đếm sự kiện ngoài bằng Timer →](Lab6b%20-%20Dem%20su%20kien%20ben%20ngoai%20bang%20Timer%20Counter.md)

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #timer #basic_timer #tim6 #tim2 #time_base #update_interrupt #bare_metal #hal #stm32f407vet6 #f4ve #oscilloscope #shadow_register #rc_w0

