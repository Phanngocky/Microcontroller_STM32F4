> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 2)**
> [← Lab00](Lab00%20-%20Cai%20dat%20moi%20truong%20va%20lam%20quen%20Kit%20STM32F407.md) | [📖 Lý thuyết Chương 02](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2002%20%28Mới%29%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md) | [Bài tiếp: Lab3a – GPIO Output →](Lab3a%20-%20Dieu%20khien%20LED%20bang%20GPIO%20Output.md)

---

# Bài Thực hành Lab2: Cơ sở Ngôn ngữ C nhúng, Con trỏ, Thao tác Bit và CMSIS-Device

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 2** (`Chương 02` – Cơ sở ngôn ngữ C trong lập trình Bare-metal).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Keil MDK-ARM + Kit **STM32F407VET6 (F4VE)**.
> - **Chuẩn bị trước buổi học:** Sinh viên chuẩn bị sẵn project Keil và kiểm tra kết nối Kit F4VE từ **Lab00** để dành đủ thời gian cho 4 thí nghiệm.
> - **Phạm vi triển khai:** Giữ nguyên cả 4 thí nghiệm; trong đó **Thí nghiệm 3** có thể thực hiện hoàn toàn trên Debugger (không cần nạp chạy phần cứng), **Thí nghiệm 4** là nội dung thực hành phần cứng trọng tâm; các câu hỏi phân tích sâu là phần quan sát mở rộng.
> - **Điều kiện tiên quyết:** Đã hoàn thành **Lab00** và đọc **Chương 02 (Mới)**.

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

## 1. YÊU CẦU THIẾT BỊ VÀ PHÂN BỔ THỜI GIAN

| STT | Thiết bị / Công cụ | Quy cách | Ghi chú |
|:---:|:---|:---|:---|
| 1 | Kit vi điều khiển | STM32F407VET6 (F4VE) + ST-Link V2 | Nối SWD (`SWDIO`, `SWCLK`, `GND`) + USB nguồn |
| 2 | Phần mềm | Keil MDK-ARM v5.x (`Project mẫu STM32F407VET6_F4VE_BASE`) | Dùng *Watch*, *Memory*, *Disassembly*, *SFRs* |

**Bảng phân bổ thời gian dự kiến (90 phút):**

| Hoạt động | Thời lượng dự kiến | Hình thức thực hiện |
|---|---|---|
| Kiểm tra project & **Thí nghiệm 1** (Little-Endian, con trỏ) | 15 phút | Keil Debugger (*Watch*, *Memory*) |
| **Thí nghiệm 2** (`volatile` ở `-O0` và `-O2`) | 20 phút | Keil Debugger (*Disassembly*) |
| **Thí nghiệm 3** (`MY_GPIO_TypeDef`, `_Static_assert`, trường 2-bit) | 20 phút | Hoàn toàn trên Debugger (*Watch*) |
| **Thí nghiệm 4** (Truy cập `GPIOA` thật qua CMSIS-Device) | 25 phút | Nạp Kit F4VE + *System Viewer* |
| Tổng kết, đối chiếu Rubric & giao bài tự học | 10 phút | Thảo luận tại lớp |

---

## 2. NỘI DUNG THỰC HÀNH (4 BÀI THỰC NGHIỆM CỐT LÕI)

### 2.1 Thí nghiệm 1 — Địa chỉ biến, Little-Endian và Con trỏ (`C3-06`, `C3-07`, `C3-10`)
1. Đặt chỉ thị tiền xử lý `#include <stdint.h>` ở đầu tệp, khai báo biến toàn cục `g_val` bên ngoài `main()`, và đặt các biến cục bộ `x`, `ptr`, `addr` trong `main()` trước vòng lặp `while (1)`:
```c
#include <stdint.h>

/* Biến toàn cục đặt ngoài hàm main() */
volatile uint32_t g_val = 0x12345678U;

int main(void) {
    /* Biến cục bộ đặt trong main(), trước vòng lặp while (1) */
    uint32_t x = 10U;
    uint32_t *ptr = &x;
    volatile uintptr_t addr = (uintptr_t)&g_val; /* Dùng volatile để dễ theo dõi khi Debug */
    *ptr = 55U;

    while (1) { }
}
```
*(Lưu ý: Thực hiện thí nghiệm này ở mức tối ưu **`-O0`** để trình biên dịch không tối ưu mất biến cục bộ `addr` và dễ quan sát địa chỉ trên Debugger.)*

2. Vào *Debug (`Ctrl + F5`)*, chạy qua các dòng trên, mở cửa sổ **`Watch 1`** và **`Memory 1`**:
   - Nhập `addr` vào *Memory 1* ở chế độ xem *Byte (8-bit)* và *Unsigned Long (32-bit)*.
   - **Yêu cầu ghi nhận:** Phân biệt rõ giá trị của `g_val`, địa chỉ `&g_val` và giá trị địa chỉ lưu trong `addr`; đối chiếu 4 ô nhớ byte liên tiếp trong bảng sau:

| Địa chỉ | Giá trị byte | Ghi chú |
|---|---|---|
| `&g_val + 0` *(tính theo byte)* | `0x78` | Byte thấp nhất (LSB) |
| Địa chỉ kế tiếp (`+1 byte`) | `0x56` | |
| Địa chỉ kế tiếp (`+2 byte`) | `0x34` | |
| Địa chỉ kế tiếp (`+3 byte`) | `0x12` | Byte cao nhất (MSB) |

   - **Lưu ý quan trọng:** Các địa chỉ trên là địa chỉ **byte liên tiếp**, *không phải* phép cộng con trỏ `uint32_t *` với `1` (vì phép cộng con trỏ kiểu `uint32_t *` sẽ tăng thêm `4 byte`).
   - **Câu hỏi giải thích:** Vì sao Little-Endian chỉ quy định thứ tự lưu các **byte** trong bộ nhớ mà không đảo thứ tự **bit** bên trong từng byte?

<p align="center"><img src="../images/lab02/fig_lab2_01_little_endian.svg" alt="Bố trí Little-Endian với giá trị 0x12345678 trong SRAM" width="780"/></p>
<p align="center"><em>Hình 2.1: Minh họa bố trí Little-Endian của biến <code>uint32_t g_val = 0x12345678U</code> trong SRAM.</em></p>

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
   - **Quan sát 1:** Ở `-O2`, trình biên dịch có thể tối ưu vòng lặp `Wait_Normal()` theo hướng không tiếp tục đọc lại `flag_normal` từ bộ nhớ, khác với `Wait_Volatile()` *(kết quả Assembly cụ thể phụ thuộc trình biên dịch và phiên bản công cụ, không áp đặt một chuỗi lệnh cố định)*.
   - **Quan sát 2:** Cho chạy lệnh `g_vol_cnt++;` — đây là phép tăng biến thông thường, có thể được biên dịch thành chuỗi *đọc – cộng – ghi* (không suy luận mọi phép toán `volatile` đều có cùng một chuỗi lệnh Assembly cố định).
3. **Ba nguyên tắc cốt lõi về `volatile`:**
   - `volatile` yêu cầu trình biên dịch thực hiện các thao tác đọc/ghi đối với đối tượng theo ngữ nghĩa `volatile`, thay vì loại bỏ hoặc giữ giá trị trong thanh ghi CPU theo cách không phù hợp.
   - `volatile` **không bảo đảm** thao tác đọc – sửa – ghi là nguyên tử (*atomic*).
   - `volatile` **không thay thế** cơ chế đồng bộ giữa các ngữ cảnh thực thi.
4. **Câu hỏi kết nối sang `Lab5` (EXTI & NVIC):** *Vì sao khi một biến được cập nhật trong chương trình phục vụ ngắt (ISR), biến dùng chung với chương trình chính thường cần khai báo `volatile`, nhưng vẫn có trường hợp cần thêm cơ chế bảo vệ nguyên tử?*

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

MY_GPIO_TypeDef sim_gpioa = { .MODER = 0xA8002004U }; /* Vùng nhớ mô phỏng trên SRAM (KHÔNG phải thanh ghi GPIO thật): PA13/14 = 10b, PA6 = 10b, PA1 = 01b */
```
> [!IMPORTANT] **Bản chất cấu trúc giả lập:**
> `MY_GPIO_TypeDef` trong thí nghiệm này **chỉ dùng để mô phỏng** bố trí các thanh ghi GPIO trong bộ nhớ. Biến `sim_gpioa` là biến thông thường nằm trong **SRAM**, không ánh xạ đến địa chỉ ngoại vi `GPIOA` thực tế. Vì vậy, thao tác trên `sim_gpioa` chỉ thay đổi dữ liệu mô phỏng, **không điều khiển LED trên Kit**.
>
> *(Ghi chú về `_Static_assert`: kiểm tra điều kiện ngay trong quá trình biên dịch, không phải lúc chạy, nhằm xác nhận `MODER` ở offset `0x00`, `BSRR` ở offset `0x18` và kích thước cấu trúc là `0x28` byte.)*

1. Viết lệnh cập nhật `PA6` và `PA7` sang chế độ Output (`01b`) trên `sim_gpioa.MODER` theo 3 bước: **(1)** Mỗi chân GPIO dùng 2 bit trong `MODER`; **(2)** Tạo mặt nạ xóa đúng 2 bit của `PA6` và `PA7`; **(3)** Ghi giá trị `01b` vào hai trường tương ứng, giữ nguyên các trường còn lại:
```c
sim_gpioa.MODER &= ~((3U << (6U * 2U)) | (3U << (7U * 2U)));
sim_gpioa.MODER |=  ((1U << (6U * 2U)) | (1U << (7U * 2U)));
```

| Chân | Vị trí bit trong `MODER` | Trạng thái ban đầu | Trạng thái sau |
|---|---|---|---|
| `PA6` | `13:12` | `10` | `01` |
| `PA7` | `15:14` | `00` | `01` |
| `PA1` | `3:2` | `01` | `01` |
| `PA13`, `PA14` | `27:26`, `29:28` | `10` | `10` |

2. **Dự đoán trước khi chạy** giá trị Hex mới của `sim_gpioa.MODER` (`0xA8005004U`), chạy Debug và kiểm chứng trên *Watch 1*; giải thích vì sao các bit cấu hình `PA13`/`PA14` và `PA1` không bị thay đổi.

<p align="center"><img src="../images/lab02/fig_lab2_02_gpio_moder.svg" alt="Cấu trúc thanh ghi GPIO MODER và cập nhật trường 2-bit cho PA6, PA7" width="780"/></p>
<p align="center"><em>Hình 2.2: Cấu trúc thanh ghi <code>MODER</code> (32-bit) và quy trình cập nhật trường 2-bit an toàn cho <code>PA6</code>, <code>PA7</code>.</em></p>

### 2.4 Thí nghiệm 4 — Truy cập phần cứng thật `GPIOA` qua CMSIS-Device (`C3-20`, `C3-24`)
**Chuẩn bị project CMSIS-Device trên Keil:**
- Chọn đúng thiết bị **`STM32F407VET6`** trong Keil và cài đặt gói **`STM32F4xx_DFP`**.
- Bảo đảm project có tệp tiêu đề CMSIS-Device (`stm32f4xx.h`), tệp startup (`startup_stm32f407xx.s`) và cấu hình khởi tạo hệ thống (`SystemInit()`).
- Lưu ý: Thí nghiệm này dùng **CMSIS-Device** truy cập trực tiếp thanh ghi, **không** dùng thư viện HAL GPIO.

Sử dụng `#include "stm32f4xx.h"` để bật clock `GPIOA`, cấu hình `PA6` Output Push-Pull và điều khiển LED1 qua `BSRR` *(dùng biểu thức dịch bit chuẩn `(1UL << 6U)` và `(1UL << (6U + 16U))` để tránh khác biệt tên macro giữa các phiên bản DFP)*:
```c
#include "stm32f4xx.h"

int main(void) {
    /* 1. Bật clock GPIOA và đọc lại thanh ghi để bảo đảm clock đã được ghi nhận */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;

    /* 2. Đặt sẵn PA6 = HIGH (Tắt LED1 Active-Low) trước khi chuyển sang Output */
    GPIOA->BSRR   = (1UL << 6U);

    /* 3. Cấu hình PA6 chế độ Output (01b) và ngõ ra Push-Pull */
    GPIOA->MODER  = (GPIOA->MODER & ~(3UL << (6U * 2U))) | (1UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6U);

    /* 4. Kéo PA6 = LOW để bật LED1 sáng liên tục */
    GPIOA->BSRR   = (1UL << (6U + 16U));

    while (1) { }
}
```
> [!NOTE] **Trạng thái LED sau khi chạy:**
> Do LED D1 trên Kit F4VE đấu kiểu **Active-Low**, sau khi thực hiện xong các lệnh trên, chân `PA6` được kéo xuống mức `LOW` nên **LED D1 sáng liên tục** (không nhấp nháy). Thí nghiệm này tập trung vào quan sát quá trình cấu hình và thay đổi thanh ghi; nội dung tạo tín hiệu nhấp nháy sẽ triển khai ở **Lab3a**.

Mở *System Viewer → GPIOA & RCC*, bước từng dòng (`F10`), ghi lại giá trị `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->ODR` **trước và sau** mỗi thao tác và giải thích sự thay đổi.
- **Câu hỏi cầu nối sang `Lab3a`:** Giải thích sự khác nhau giữa **tự ánh xạ thanh ghi** (`MY_GPIO_TypeDef` mô phỏng trên SRAM ở Thí nghiệm 3) và **truy cập thanh ghi thật qua CMSIS-Device** (`GPIOA->...` từ `stm32f4xx.h` ở Thí nghiệm 4).

<p align="center"><img src="../images/lab02/fig_lab2_03_cmsis_vs_sram.svg" alt="Phân biệt cấu trúc mô phỏng trong SRAM và ngoại vi GPIOA thật qua CMSIS-Device" width="780"/></p>
<p align="center"><em>Hình 2.3: Phân biệt cấu trúc mô phỏng <code>sim_gpioa</code> trong SRAM và luồng truy cập ngoại vi thật <code>GPIOA</code> qua CMSIS-Device.</em></p>

---

## 3. NHIỆM VỤ TỰ HỌC CHUẨN BỊ & TIÊU CHÍ ĐÁNH GIÁ (RUBRIC)

- **Bài tập tự học chuẩn bị `Lab3a` và `Lab3b` *(không bắt buộc hoàn thành trong 90 phút tại lớp)*:** Tách thao tác LED1 (`PA6`) và nút `WK_UP` (`PA0`) thành hai mô-đun `led.h/.c` và `button.h/.c` (`C3-21`–`C3-23`). Sinh viên chỉ cần khai báo hàm trong `.h`, định nghĩa trong `.c` và gọi từ `main.c` cho 5 hàm cơ bản: `LED_Init()`, `LED_On()`, `LED_Off()`, `LED_Toggle()`, `Button_Read()` *(chưa yêu cầu chống dội phím hay xây dựng thư viện tổng quát)*.

| Tiêu chí | Đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Memory & Little-Endian** | Đọc đúng địa chỉ và giải thích 4 byte trên *Memory* | Xem được *Watch* nhưng nhầm thứ tự byte | Không dùng được *Memory/Watch* |
| **Phân tích `volatile`** | So sánh được `-O0` vs `-O2` trên *Disassembly* và nêu giới hạn nguyên tử | Chỉ chạy được ở `-O0`, chưa giải thích `-O2` | Không hiểu vai trò `volatile` |
| **Trường bit & `offsetof`** | `_Static_assert` biên dịch đạt, cập nhật `PA6/PA7` bảo toàn SWD | Đổi được bit nhưng làm sai bit lân cận | Xóa nhầm cấu hình bit khác |
| **Kiểm chứng `SFRs`** | Phân biệt được cấu trúc thanh ghi mô phỏng với ngoại vi thật; dự đoán đúng và giải thích sự thay đổi của `RCC->AHB1ENR`, `GPIOA->MODER` và `GPIOA->ODR` khi thực hiện chương trình CMSIS | Chạy được LED nhưng chưa đọc *SFRs* hoặc còn nhầm lẫn giữa biến SRAM và ngoại vi | Không chạy trên kit |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 2)**
> [← Lab00](Lab00%20-%20Cai%20dat%20moi%20truong%20va%20lam%20quen%20Kit%20STM32F407.md) | [📖 Lý thuyết Chương 02](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2002%20%28Mới%29%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md) | [Bài tiếp: Lab3a – GPIO Output →](Lab3a%20-%20Dieu%20khien%20LED%20bang%20GPIO%20Output.md)
