> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 9)**
> [📖 Lý thuyết Chương 07: Output Compare & PWM](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2007%20(Mới)%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [[Lab 07B - Dem su kien ngoai Counter Event dung Timer|← Lab6b / Lab 07B (External Counter)]] | [[Lab 08A - Phat xung PWM dieu khien LED va Servo SG90|Bài tiếp: Lab7b / Lab 08A (PWM LED & Servo) →]]

---

# Bài Thực hành Lab7a: Output Compare (`OC Toggle`) và Tạo Tín hiệu Bằng Timer

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 9** (`Chương 07` – Output Compare; tiền đề trực tiếp cho bài PWM ở **Buổi 10**).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 07 (Mới)** (Mục `7.1–7.2`) và hoàn thành **Lab 07A** (`Timer Time-Base`).

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát nhánh đầu ra **Output Compare (`CCxS = 00b`)** trước khi học PWM: cấu hình **`TIM3_CH1` (`PA6`, `AF2`)** ở chế độ **`OC Toggle` (`OC1M = 011b`)** để phần cứng tự động đảo trạng thái chân mỗi khi xảy ra sự kiện **Compare Match (`CNT == CCR1`)** — tạo sóng vuông chuẩn `Duty = 50%` mà **không cần CPU vào ngắt**. Triển khai cả **Bare-metal/CMSIS** và **STM32CubeMX/HAL**, kiểm chứng cờ `TIM3->SR.CC1IF` trên Debugger và đo tần số sóng vuông trên Oscilloscope.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
> 1. Giải thích bản chất sự kiện **Compare Match (`CNT == CCRx`)** là phép so sánh phần cứng độc lập với CPU.
> 2. Phân biệt rõ chức năng `ARR` (chu kỳ quay vòng `CNT`) và `CCRx` (mốc so sánh đầu ra) làm nền tảng trực tiếp cho bài PWM (`Lab7b / Lab 08A`).
> 3. Cấu hình **`TIM3_CH1` (`PA6`, `AF2`)** ở chế độ **OC Toggle (`OC1M = 011b`)** bằng cả **CMSIS-Device** và **HAL** (`HAL_TIM_OC_Start()`).
> 4. Tính đúng tần số sóng vuông đầu ra $f_{\text{out}} = \frac{f_{\text{CNT}}}{2 \times (\text{ARR} + 1)}$ khi có một lần Compare Match mỗi chu kỳ Timer.
> 5. Kiểm chứng `TIM3->CNT`, `TIM3->CCR1`, `TIM3->SR.CC1IF` trên Debugger và đo tần số trên Oscilloscope.

---

## 1. YÊU CẦU THIẾT BỊ & KẾT NỐI PHẦN CỨNG

| STT | Thiết bị | Thông số chuẩn | Ghi chú |
|:---:|:---|:---|:---|
| 1 | Kit STM32F407VET6 (F4VE) + ST-Link V2 | `HSE = 8 MHz`, `SYSCLK = 168 MHz`, `APB1 TIMCLK = 84 MHz` | Đầu ra kiểm chứng: **`PA6`** (`LED D1`, `TIM3_CH1`, `AF2`) |
| 2 | Máy hiện sóng (Oscilloscope) | Kẹp CH1 vào **`PA6`**, mass vào `GND` | Quan sát sóng vuông `50%` và đo tần số |

---

## 2. CƠ SỞ TÍNH TOÁN (RM0090 REV 21)

Với `TIM3` (`TIMCLK = 84 MHz`), đặt `PSC = 8399` ($f_{\text{CNT}} = 10\text{ kHz}$, $0,1\text{ ms/tick}$) và `ARR = 4999` (chu kỳ Timer $T_{\text{ARR}} = 5000 \times 0,1\text{ ms} = 0,5\text{ s}$):
- Đặt `CCR1 = 2500` (nằm trong `[0, ARR]`), chế độ **`OC1M = 011b` (Toggle)**.
- Mỗi chu kỳ Timer (`0,5 s`), `CNT` chạm `CCR1` đúng 1 lần làm chân `PA6` đảo mức → **1 chu kỳ sóng vuông cần 2 lần đảo (`1,0 s`)**:
$$f_{\text{out}} = \frac{1}{2 \times 0,5\text{ s}} = 1{,}0\text{ Hz} \quad (\text{Duty} = 50\%)$$
*(Ghi chú: Để quan sát nhanh trên Oscilloscope ở dải kHz, đổi `PSC = 83`, `ARR = 499`, `CCR1 = 250` → $T_{\text{ARR}} = 500\ \mu\text{s} \Rightarrow f_{\text{out}} = 1\text{ kHz}$.)*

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

    /* 2. Cấu hình PA6 -> Alternate Function AF2 (TIM3_CH1) */
    GPIOA->MODER  = (GPIOA->MODER  & ~(3UL << (6U * 2U))) | (2UL << (6U * 2U));
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~(0xFUL << (6U * 4U))) | (2UL << (6U * 4U));

    /* 3. Khối Time-Base: f_CNT = 10 kHz, T_ARR = 0.5 s -> f_out = 1 Hz */
    TIM3->CR1  = 0U;
    TIM3->PSC  = 8399U;
    TIM3->ARR  = 4999U;
    TIM3->CCR1 = 2500U;

    /* 4. Kênh 1 Output (CC1S = 00b), Toggle on match (OC1M = 011b) */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_OC1M);
    TIM3->CCMR1 |=  (3UL << TIM_CCMR1_OC1M_Pos);

    /* 5. Bật ngõ ra Kênh 1 (CC1E = 1), nạp UG, xóa cờ và khởi chạy */
    TIM3->CCER  = TIM_CCER_CC1E;
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = 0U;
    TIM3->CR1  |= TIM_CR1_CEN;
}

int main(void) {
    /* SystemClock_Config(); */
    TIM3_OC_Toggle_CMSIS_Init();
    while (1) {
        /* CPU hoàn toàn rảnh; PA6 tự động chớp 1 Hz bằng phần cứng! */
    }
}
```

---

## 4. PHẦN 2: STM32CUBEMX VÀ HAL (`HAL_TIM_OC_Start`)

1. Trong **STM32CubeMX**, chọn `TIM3` → `Channel 1 = Output Compare CH1` (`PA6`).
2. `Prescaler = 8399`, `Counter Period = 4999`, `Mode = Toggle on match`, `Pulse = 2500`.
3. Trong `main.c`, gọi `HAL_TIM_OC_Start(&htim3, TIM_CHANNEL_1);` (và có thể dùng `__HAL_TIM_SET_AUTORELOAD()` để đổi tần số sóng vuông lúc chạy).

---

## 5. KIỂM CHỨNG DEBUGGER, ĐO KIỂM & BÀI TẬP MỞ RỘNG

1. **Debugger:** Quan sát `TIM3->CNT`, `TIM3->CCR1 = 2500`, `TIM3->SR.CC1IF` bật lên `1` khi `CNT` đi qua `2500`.
2. **Đo kiểm Oscilloscope:** Chuyển `PSC = 83`, `ARR = 499`, `CCR1 = 250`, đo trên `PA6` xác nhận sóng vuông $1\text{ kHz}$, `Duty = 50%`.
3. **Thử thách mở rộng *(Đọc thêm)*:** Dùng ngắt `HAL_TIM_OC_DelayElapsedCallback()` cộng dồn mốc `CCR1 += 250` trên `ARR = 0xFFFF` để tạo sóng vuông `2 kHz` từ `f_CNT = 1 MHz` mà không thay đổi `ARR`.

| Tiêu chí | Đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Cấu hình OC Toggle** | Chạy đúng cả CMSIS và HAL (`PA6` tự đảo không cần CPU) | Chỉ chạy được một phương pháp | Sai `AF2` hoặc `OC1M` |
| **Tính tần số & Đo kiểm** | Tính đúng công thức $f_{\text{out}} = f_{\text{CNT}} / (2(\text{ARR}+1))$ và đo khớp | Nhầm hệ số `2` khi tính tần số Toggle | Không đo được sóng |
| **Kiểm chứng Debugger** | Quan sát và giải thích được `CNT == CCR1` dựng cờ `CC1IF` | Xem được biến nhưng chưa giải thích được `CC1IF` | Không kiểm chứng Debugger |
