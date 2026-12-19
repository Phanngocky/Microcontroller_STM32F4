> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 2)**
> [📖 Lý thuyết Chương 02: C Bare-metal](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2002%20(Mới)%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md) | [[Lab 00 - Cai dat moi truong va Lam quen Kit F4VE|← Lab00 (Làm quen Kit)]] | [[Lab 04A - Dieu khien nhap nhay LED PA6 Bare-metal va HAL|Bài tiếp: Lab3a / Lab 04A (GPIO Output) →]]

---

# Bài Thực hành Lab2: Cơ sở Ngôn ngữ C nhúng, Con trỏ, Thao tác Bit và CMSIS-Device

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 2** (`Chương 02` – Cơ sở ngôn ngữ C trong lập trình Bare-metal).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Keil MDK-ARM + Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã hoàn thành **Lab 00** và đọc **Chương 02 (Mới)**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Chuyển hóa kiến thức C cơ bản thành kỹ năng thao tác bộ nhớ và thanh ghi phần cứng trước khi bước sang lập trình ngoại vi. Sinh viên thực hành 4 nội dung trọng tâm trên **Keil Debugger**: **(1)** Kiểm chứng bố trí **Little-Endian** và con trỏ trên SRAM (`Memory` & `Watch`); **(2)** Thí nghiệm tối ưu hóa `-O0` vs `-O2` với từ khóa **`volatile`** trên cửa sổ *Disassembly*; **(3)** Cập nhật trường 2-bit an toàn trên cấu trúc giả lập `MY_GPIO_TypeDef` (kèm `offsetof` / `_Static_assert`) mà bảo toàn nguyên vẹn bit SWD; **(4)** Truy cập thanh ghi thật `GPIOA` bằng **CMSIS-Device** (`stm32f4xx.h`) để bật/tắt `LED1` (`PA6`).

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
> 1. Giải thích được mối liên hệ giữa biểu thức C, địa chỉ bộ nhớ mà biểu thức truy cập và tác động lên phần cứng.
> 2. Quan sát và giải thích thứ tự byte **Little-Endian** của biến `uint32_t` trên cửa sổ *Memory* của Debugger.
> 3. Chứng minh được tác dụng và giới hạn của `volatile` (không atomic) khi so sánh mức tối ưu `-O0` và `-O2` trên *Disassembly*.
> 4. Viết đúng biểu thức mặt nạ trường 2-bit (`&= ~(3U << pos)`, `|= (mode << pos)`) bảo toàn 30 bit còn lại và kiểm chứng bằng `offsetof` / `_Static_assert`.
> 5. Phân biệt được **tự ánh xạ thanh ghi** với **CMSIS-Device** (`stm32f4xx.h`) và quan sát `GPIOA->MODER`/`ODR` trên *System Viewer / SFRs*.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ

| STT | Thiết bị / Công cụ | Quy cách | Ghi chú |
|:---:|:---|:---|:---|
| 1 | Kit vi điều khiển | STM32F407VET6 (F4VE) + ST-Link V2 | Nối SWD (`SWDIO`, `SWCLK`, `GND`) + USB nguồn |
| 2 | Phần mềm | Keil MDK-ARM v5.x (`Project mẫu STM32F407VET6_F4VE_BASE`) | Dùng *Watch*, *Memory*, *Disassembly*, *SFRs* |

---

## 2. NỘI DUNG THỰC HÀNH (4 BÀI THỰC NGHIỆM CỐT LÕI)

### 2.1 Thí nghiệm 1 — Địa chỉ biến, Little-Endian và Con trỏ (`C3-06`, `C3-07`, `C3-10`)
1. Tạo đoạn mã trong `main()` (trước vòng lặp `while (1)`):
```c
#include <stdint.h>

volatile uint32_t g_val = 0x12345678U;
uint32_t x = 10U;
uint32_t *ptr = &x;

/* Thực hiện trong main(): */
uintptr_t addr = (uintptr_t)&g_val;
*ptr = 55U;
```
2. Vào *Debug (`Ctrl + F5`)*, chạy qua các dòng trên, mở cửa sổ **`Watch 1`** và **`Memory 1`**:
   - Nhập `addr` vào *Memory 1* ở chế độ xem *Byte (8-bit)* và *Unsigned Long (32-bit)*.
   - **Yêu cầu ghi nhận:** Phân biệt rõ giá trị của `g_val`, địa chỉ `&g_val` và giá trị địa chỉ lưu trong `addr`; ghi lại 4 byte liên tiếp từ `&g_val` đến `&g_val + 3` theo thứ tự Little-Endian (byte `0x78` nằm ở địa chỉ thấp nhất, thứ tự bit bên trong `0x78` không bị đảo).

### 2.2 Thí nghiệm 2 — Kiểm chứng `volatile` ở `-O0` và `-O2` (`C3-11`, `C3-14`)
1. Khai báo hai hàm kiểm thử:
```c
uint8_t          flag_normal = 0U;
volatile uint8_t flag_vol    = 0U;
volatile uint32_t g_vol_cnt  = 0U;

void Wait_Normal(void)   { while (flag_normal == 0U) { } }
void Wait_Volatile(void) { while (flag_vol == 0U) { } }
```
2. Biên dịch ở **`-O0`** và **`-O2`** (*Options for Target → C/C++ → Optimization*). Vào Debug mở cửa sổ **`Disassembly`**:
   - **Quan sát 1:** Ở `-O2`, kiểm tra số lần đọc `flag_normal` và lệnh đọc có còn nằm trong vòng lặp của `Wait_Normal()` so với `Wait_Volatile()` không *(không ép buộc phải thấy một lệnh Assembly cố định vì phụ thuộc trình biên dịch)*.
   - **Quan sát 2:** Cho chạy lệnh `g_vol_cnt++;` và xem mã máy gồm chuỗi *đọc – cộng – ghi* (chứng minh `volatile` không bảo đảm tính nguyên tử).

### 2.3 Thí nghiệm 3 — Ánh xạ `struct`, `_Static_assert` và cập nhật trường 2-bit an toàn (`C3-17`, `C3-19`)
```c
#include <stddef.h>
#include <stdint.h>

typedef struct {
    volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR, LCKR, AFR[2];
} MY_GPIO_TypeDef;

_Static_assert(offsetof(MY_GPIO_TypeDef, MODER) == 0x00U, "Sai offset MODER!");
_Static_assert(offsetof(MY_GPIO_TypeDef, BSRR)  == 0x18U, "Sai offset BSRR!");
_Static_assert(sizeof(MY_GPIO_TypeDef)          == 0x28U, "Sai sizeof MY_GPIO_TypeDef!");

MY_GPIO_TypeDef sim_gpioa = { .MODER = 0xA8002004U }; /* PA13/14 = 10b (SWD), PA6 = 10b, PA1 = 01b */
```
1. Viết lệnh cập nhật `PA6` và `PA7` sang chế độ Output (`01b`) trên `sim_gpioa.MODER`:
```c
sim_gpioa.MODER &= ~((3U << (6U * 2U)) | (3U << (7U * 2U)));
sim_gpioa.MODER |=  ((1U << (6U * 2U)) | (1U << (7U * 2U)));
```
2. **Dự đoán trước khi chạy** giá trị Hex mới của `sim_gpioa.MODER` (`0xA8005004U`), chạy Debug và kiểm chứng trên *Watch 1* rằng `PA1` và vùng SWD (`0xA800...`) được bảo toàn tuyệt đối.

### 2.4 Thí nghiệm 4 — Truy cập phần cứng thật `GPIOA` qua CMSIS-Device (`C3-20`, `C3-24`)
Sử dụng tệp tiêu đề chuẩn `#include "stm32f4xx.h"` (CMSIS-Device) để bật clock `GPIOA`, cấu hình `PA6` Output và bật/tắt LED1 qua `BSRR`:
```c
#include "stm32f4xx.h"

int main(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;

    GPIOA->BSRR   = GPIO_BSRR_BS6;                  /* Đặt PA6 = HIGH (Tắt LED1) */
    GPIOA->MODER  = (GPIOA->MODER & ~(3UL << (6U * 2U))) | (1UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6U);

    GPIOA->BSRR   = GPIO_BSRR_BR6;                  /* Kéo PA6 = LOW (Bật LED1) */
    while (1) { }
}
```
Mở *System Viewer → GPIOA & RCC*, bước từng dòng (`F10`), ghi lại giá trị `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->ODR` **trước và sau** mỗi thao tác và giải thích sự thay đổi.

---

## 3. BÀI TẬP MỞ RỘNG & TIÊU CHÍ ĐÁNH GIÁ (RUBRIC)

- **Tự học chuẩn bị Buổi 3:** Tách thao tác LED1 (`PA6`) và nút `WK_UP` (`PA0`) thành hai mô-đun `led.h/.c` và `button.h/.c` (`C3-21`–`C3-23`).

| Tiêu chí | Đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Memory & Little-Endian** | Đọc đúng địa chỉ và giải thích 4 byte trên *Memory* | Xem được *Watch* nhưng nhầm thứ tự byte | Không dùng được *Memory/Watch* |
| **Phân tích `volatile`** | So sánh được `-O0` vs `-O2` trên *Disassembly* và nêu giới hạn nguyên tử | Chỉ chạy được ở `-O0`, chưa giải thích `-O2` | Không hiểu vai trò `volatile` |
| **Trường bit & `offsetof`** | `_Static_assert` biên dịch đạt, cập nhật `PA6/PA7` bảo toàn SWD | Đổi được bit nhưng làm sai bit lân cận | Xóa nhầm cấu hình bit khác |
| **Kiểm chứng `SFRs`** | Dự đoán đúng và giải thích sự thay đổi `MODER`/`ODR` sau từng lệnh | Chạy được LED nhưng không đọc *SFRs* | Không chạy trên kit |
