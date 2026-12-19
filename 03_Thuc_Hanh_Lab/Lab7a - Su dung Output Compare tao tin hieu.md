> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 9)**
> [← Lab6b – Đếm sự kiện ngoài bằng Timer](Lab6b%20-%20Dem%20su%20kien%20ben%20ngoai%20bang%20Timer%20Counter.md) | [📖 Lý thuyết Chương 07](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2007%20%28Mới%29%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [Bài tiếp: Lab7b – PWM điều khiển LED và Servo →](Lab7b%20-%20Dieu%20che%20PWM%20dieu%20khien%20LED%20va%20Servo.md)

---

# Bài Thực hành Lab7a: Output Compare (`OC Toggle`) và Tạo Tín hiệu Bằng Timer

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 9** (`Chương 07` – Output Compare; tiền đề trực tiếp cho bài PWM ở **Buổi 10**).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 07 (Mới)** (Mục `7.1–7.2`) và hoàn thành **Lab6a – Định thời Timer** và **Lab6b – Đếm sự kiện ngoài bằng Timer**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát nhánh đầu ra **Output Compare (`CCxS = 00b`)** trước khi học PWM: cấu hình **`TIM3_CH1` (`PA6`, `AF2`)** ở chế độ **`OC Toggle` (`OC1M = 011b`)** để phần cứng tự động đảo trạng thái chân mỗi khi xảy ra sự kiện **Compare Match (`CNT == CCR1`)**. Trong chế độ OC Toggle, phần cứng Timer tự thay đổi trạng thái đầu ra tại mỗi lần Compare Match; CPU chỉ cần cấu hình Timer ban đầu, không cần thực hiện lệnh đảo GPIO trong vòng lặp chính hoặc ISR. Triển khai cả **Bare-metal/CMSIS** và **STM32CubeMX/HAL**, kiểm chứng `TIM3->SR.CC1IF` trên Debugger và đo tần số sóng vuông trên Oscilloscope.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
> 1. Giải thích bản chất sự kiện **Compare Match (`CNT == CCRx`)** là phép so sánh phần cứng độc lập với CPU; phân biệt rõ `CC1IF` (cờ báo sự kiện), `CC1E` (cho phép tín hiệu ra chân) và `OC1M = 011b` (chọn chế độ Toggle).
> 2. Phân biệt rõ chức năng `ARR` (chu kỳ quay vòng `CNT`) và `CCRx` (mốc so sánh đầu ra) làm nền tảng trực tiếp cho bài PWM (**Lab7b**).
> 3. Cấu hình **`TIM3_CH1` (`PA6`, `AF2`)** ở chế độ **OC Toggle (`OC1M = 011b`)** bằng cả **CMSIS-Device** và **HAL** (`HAL_TIM_OC_Start()`).
> 4. Tính đúng tần số sóng vuông đầu ra $f_{\text{out}} = \frac{f_{\text{CNT}}}{2 \times (\text{ARR} + 1)}$ khi có một lần Compare Match mỗi chu kỳ Timer.
> 5. Kiểm chứng `TIM3->CNT`, `TIM3->CCR1`, `TIM3->SR.CC1IF` trên Debugger và đo tần số trên Oscilloscope.

---

## 1. YÊU CẦU THIẾT BỊ & KẾT NỐI PHẦN CỨNG

| STT | Thiết bị | Thông số chuẩn | Ghi chú |
|:---:|:---|:---|:---|
| 1 | Kit STM32F407VET6 (F4VE) + ST-Link V2 | `HSE = 8 MHz`, `SYSCLK = 168 MHz`, `APB1 TIMCLK = 84 MHz` | Đầu ra kiểm chứng: **`PA6`** (`LED D1`, `TIM3_CH1`, `AF2`) |
| 2 | Máy hiện sóng (Oscilloscope) | Kẹp CH1 vào **`PA6`**, mass vào `GND` | Quan sát sóng vuông `50%` và đo tần số |

> [!NOTE] **Lưu ý phần cứng & đo kiểm:**
> - **Đặc tính Active-Low của LED D1 (`PA6`):** `PA6` được dùng đồng thời làm đầu ra `TIM3_CH1` và nối với LED D1 (`LOW` = LED sáng, `HIGH` = LED tắt). Khi dùng `OC Toggle` với cực tính mặc định, chân `PA6` vẫn tạo sóng vuông `50%` (trạng thái sáng/tắt luân phiên mỗi nửa chu kỳ, không cần đảo cực tính).
> - **An toàn Oscilloscope:** Dùng chế độ đầu đo phù hợp mức logic `3,3 V`; **không kẹp mass máy hiện sóng vào `PA6`**; khi đo sóng `1 Hz`, chọn `Time/Div` đủ lớn (ví dụ `500 ms/div`) để quan sát được vài chu kỳ.

---

## 2. CƠ SỞ TÍNH TOÁN (RM0090 REV 21)

Với `TIM3` (`TIMCLK = 84 MHz`), đặt `PSC = 8399` ($f_{\text{CNT}} = 10\text{ kHz}$, $0,1\text{ ms/tick}$) và `ARR = 4999` (chu kỳ Timer $T_{\text{ARR}} = 5000 \times 0,1\text{ ms} = 0,5\text{ s}$):
- Đặt `CCR1 = 2500` (nằm trong `[0, ARR]`), chế độ **`OC1M = 011b` (Toggle)**:
  - `ARR` quyết định chu kỳ quay vòng của `CNT`; `CCR1` xác định thời điểm xảy ra `Compare Match` bên trong chu kỳ đếm.
  - Với **một** `Compare Match` trong mỗi chu kỳ Timer ở chế độ Toggle, thay đổi `CCR1` (ví dụ từ `2500` thành `1000`) **không làm thay đổi tần số đầu ra**, mà chỉ dịch thời điểm đảo mức bên trong chu kỳ.
- Mỗi chu kỳ Timer (`0,5 s`), `CNT` chạm `CCR1` đúng 1 lần làm chân `PA6` đảo mức → **1 chu kỳ sóng vuông cần 2 lần đảo (`1,0 s`)**:
$$f_{\text{out}} = \frac{f_{\text{CNT}}}{2 \times (\text{ARR} + 1)} = \frac{10\,000}{2 \times 5000} = 1{,}0\text{ Hz} \quad (\text{Duty} = 50\%)$$
*(Điều kiện áp dụng công thức: Timer đếm lên, `CCR1` nằm trong `[0, ARR]`, có đúng 1 lần Compare Match mỗi chu kỳ Timer và kênh đang ở chế độ `OC Toggle`.)*

*(Ghi chú: Để quan sát nhanh trên Oscilloscope ở dải kHz, đổi `PSC = 83`, `ARR = 499`, `CCR1 = 250` → $f_{\text{CNT}} = 1\text{ MHz}$, $T_{\text{ARR}} = 500\ \mu\text{s} \Rightarrow f_{\text{out}} = 1\text{ kHz}$.)*

---

## 3. PHẦN 1: BARE-METAL / CMSIS-DEVICE (`OC TOGGLE`, KHÔNG DÙNG NGẮT)

```c
#include "stm32f4xx.h"

/* Giả định SystemClock_Config() đã chạy -> TIM3 TIMCLK = 84 MHz */
void TIM3_OC_Toggle_CMSIS_Init(void) {
    /* 1. Bật clock GPIOA và TIM3 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    /* 2. Cấu hình PA6 -> Alternate Function AF2 (TIM3_CH1), Low speed, No pull */
    GPIOA->MODER   = (GPIOA->MODER   & ~(3UL << (6U * 2U))) | (2UL << (6U * 2U));
    GPIOA->OSPEEDR &= ~(3UL << (6U * 2U));
    GPIOA->PUPDR   &= ~(3UL << (6U * 2U));
    GPIOA->AFR[0]  = (GPIOA->AFR[0]  & ~(0xFUL << (6U * 4U))) | (2UL << (6U * 4U));

    /* 3. Khối Time-Base: f_CNT = 10 kHz, T_ARR = 0.5 s -> f_out = 1 Hz */
    TIM3->CR1  = 0U;
    TIM3->PSC  = 8399U;
    TIM3->ARR  = 4999U;
    TIM3->CCR1 = 2500U;

    /* 4. Kênh 1 Output (CC1S = 00b), Toggle on match (OC1M = 011b) */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_OC1M);
    TIM3->CCMR1 |=  (3UL << TIM_CCMR1_OC1M_Pos);

    /* 5. Bật ngõ ra Kênh 1 (CC1E chỉ đưa tín hiệu ra chân AF2, không tạo Compare Match),
     *    nạp UG để cập nhật giá trị, xóa cờ SR (= 0 theo rc_w0) và bật CEN */
    TIM3->CCER  = TIM_CCER_CC1E;
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = 0U;
    TIM3->CR1  |= TIM_CR1_CEN;
}

int main(void) {
    /* BẮT BUỘC gọi SystemClock_Config() (từ project mẫu STM32F407VET6_F4VE_BASE)
     * để cấu hình HSE 8 MHz -> SYSCLK 168 MHz -> APB1 TIMCLK = 84 MHz trước khi init Timer */
    SystemClock_Config();
    TIM3_OC_Toggle_CMSIS_Init();
    while (1) {
        /* CPU hoàn toàn rảnh; PA6 tự động chớp 1 Hz bằng phần cứng! */
    }
}
```

---

## 4. PHẦN 2: STM32CUBEMX VÀ HAL (`HAL_TIM_OC_Start`)

1. **Cấu hình Clock & GPIO trên STM32CubeMX:**
   - `System Core → RCC`: `HSE = Crystal/Ceramic Resonator (8 MHz)`; `Clock Configuration`: `SYSCLK = 168 MHz`, `APB1 Timer Clocks = 84 MHz` (tạo `SystemClock_Config()`).
   - `Timers → TIM3 → Channel 1`: Chọn `Output Compare CH1` (CubeMX tự định tuyến chân `PA6` sang `TIM3_CH1`, `AF2`).
   - **Lưu ý NVIC & DIER:** Không bật NVIC cho TIM3 và không bật `CC1IE` trong `DIER` vì bài không dùng ngắt.
2. **Tham số Timer & Kênh OC (`Parameter Settings`):**
   - `Prescaler = 8399`, `Counter Mode = Up`, `Counter Period (ARR) = 4999`.
   - `Output Compare Channel 1`: `Mode = Toggle on match`, `Pulse = 2500`, `CH Polarity = High`.
3. **Mã nguồn khởi động trong `main.c`** *(các hàm `MX_GPIO_Init()`, `MX_TIM3_Init()`, `SystemClock_Config()` do CubeMX sinh sẵn trong dự án)*:
```c
int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();     /* Cấu hình PA6 AF2 */
    MX_TIM3_Init();     /* Cấu hình Time-Base và kênh Output Compare */

    /* Kích hoạt kênh Output Compare (không dùng _IT vì không sử dụng ngắt) */
    if (HAL_TIM_OC_Start(&htim3, TIM_CHANNEL_1) != HAL_OK) {
        Error_Handler();
    }

    while (1) {
        /* Có thể thử __HAL_TIM_SET_AUTORELOAD(&htim3, 2499U); để đổi tần số sóng vuông */
    }
}
```
4. **Kiểm tra trên Oscilloscope:** Kẹp CH1 vào `PA6`, mass vào `GND`; quan sát sóng vuông `1 Hz` (`T = 1 s`, `Duty = 50%`), hoặc đổi `PSC = 83`, `ARR = 499`, `CCR1 = 250` để đo sóng vuông `1 kHz` (`T = 1 ms`, `Duty = 50%`).

**Đối chiếu hai cách triển khai (`HAL` không biến OC Toggle thành tác vụ phần mềm — phần cứng Timer vẫn trực tiếp điều khiển đầu ra):**

| Nội dung | Bare-metal / CMSIS | STM32Cube HAL |
|---|---|---|
| Chọn chế độ Toggle | `TIM3->CCMR1.OC1M` (`011b`) | `TIM_OCMODE_TOGGLE` |
| Cấu hình mốc so sánh | `TIM3->CCR1` | `Pulse` hoặc `__HAL_TIM_SET_COMPARE()` |
| Cho phép đầu ra | `TIM3->CCER.CC1E` | `HAL_TIM_OC_Start()` |
| Dùng ngắt | Không | Không |
| Đảo trạng thái chân | Phần cứng Timer | Phần cứng Timer |

---

## 5. KIỂM CHỨNG DEBUGGER, ĐO KIỂM & BÀI TẬP MỞ RỘNG

1. **Debugger:** Quan sát `TIM3->CNT`, `TIM3->CCR1 = 2500`, `TIM3->SR.CC1IF`. Lưu ý: `CC1IF` được phần cứng đặt lên `1` khi xảy ra Compare Match; nếu không bật ngắt và không xóa cờ, giá trị này **duy trì ở mức `1`** (không tự về `0` sau khi `CNT` đi qua `CCR1`). Sinh viên xóa cờ trước khi kiểm tra hoặc bước qua Compare Match để quan sát sự kiện.
2. **Đo kiểm Oscilloscope:** Chuyển `PSC = 83`, `ARR = 499`, `CCR1 = 250`, đo trên `PA6` xác nhận sóng vuông $1\text{ kHz}$, `Duty = 50%`.
3. **Thử thách mở rộng *(Đọc thêm)*:** Dùng ngắt **`HAL_TIM_OC_Start_IT(&htim3, TIM_CHANNEL_1)`** và `HAL_TIM_OC_DelayElapsedCallback()` cộng dồn mốc `CCR1 += 250` trên `ARR = 0xFFFF` để tạo sóng vuông `2 kHz` từ `f_CNT = 1 MHz` ($T_{\text{toggle}} = 250\ \mu\text{s} \Rightarrow f_{\text{out}} = \frac{1}{2 \times 250\ \mu\text{s}} = 2\text{ kHz}$) mà không thay đổi `ARR`. *(Lưu ý: Đây là cách lập lịch Compare Match kế tiếp bằng phần mềm; CPU phải xử lý ISR trước khi `CNT` vượt qua mốc mới, nếu ISR trễ quá lâu sẽ bỏ lỡ mốc so sánh và sai tần số.)*

| Tiêu chí | Đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Cấu hình OC Toggle** | Chạy đúng cả CMSIS và HAL (`PA6` tự đảo không cần CPU), phân biệt được Toggle phần cứng không ngắt và Toggle dùng ngắt | Chỉ chạy được một phương pháp | Sai `AF2` hoặc `OC1M` |
| **Tính tần số & Đo kiểm** | Tính đúng công thức $f_{\text{out}} = f_{\text{CNT}} / (2(\text{ARR}+1))$ và đo khớp | Nhầm hệ số `2` khi tính tần số Toggle | Không đo được sóng |
| **Kiểm chứng Debugger** | Quan sát và giải thích đúng ý nghĩa `CC1IF`, `CC1E` và sự kiện `CNT == CCR1` | Xem được biến nhưng chưa phân biệt được `CC1IF` và `CC1E` | Không kiểm chứng Debugger |

> [!TIP] **Chuyển tiếp sang `Lab7b`:**
> Trong `Lab7a`, sinh viên đã sử dụng chế độ **Output Compare Toggle** để tạo tín hiệu vuông bằng phần cứng Timer. Tuy nhiên, chế độ Toggle chỉ đảo trạng thái tại các thời điểm so sánh, chưa cho phép điều khiển linh hoạt thời gian mức tích cực trong từng chu kỳ. Trong **`Lab7b`**, sinh viên tiếp tục sử dụng khối Output Compare nhưng chuyển sang chế độ **PWM**, thay đổi `CCRx` để điều khiển độ rộng xung và Duty Cycle cho LED và động cơ Servo.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 9)**
> [← Lab6b – Đếm sự kiện ngoài bằng Timer](Lab6b%20-%20Dem%20su%20kien%20ben%20ngoai%20bang%20Timer%20Counter.md) | [📖 Lý thuyết Chương 07](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2007%20%28Mới%29%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [Bài tiếp: Lab7b – PWM điều khiển LED và Servo →](Lab7b%20-%20Dieu%20che%20PWM%20dieu%20khien%20LED%20va%20Servo.md)
