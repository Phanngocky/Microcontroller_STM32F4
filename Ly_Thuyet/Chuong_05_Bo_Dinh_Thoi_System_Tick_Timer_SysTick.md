> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI →](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md)

---

# Chương 5: Bộ định thời System Tick Timer (SysTick)


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Chương này trình bày bộ định thời lõi 24-bit **SysTick** của ARM Cortex-M4 theo trình tự từ phần cứng đến ứng dụng. Trọng tâm gồm kiến trúc 5 khối **①–⑤** cùng 4 thanh ghi CMSIS (`CTRL`, `LOAD`, `VAL`, `CALIB`), lập trình thanh ghi (Polling, ngắt Exception #15, `my_systick.h/.c`) và 4 bài khảo sát Debugger (`Q5.1–Q5.4`). Chương cũng phân tích HAL Time-Base `1 ms`, bảng tra cứu theo khối, định thời không chặn (Non-Blocking), `Soft Timer` và Bộ điều phối tác vụ hợp tác trên Kit F4VE.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, người học có thể:
> 1. Phân tích kiến trúc 5 khối **①–⑤** của bộ đếm lùi 24-bit, luồng cờ `COUNTFLAG` và tính giá trị `LOAD` theo `T = (LOAD + 1) / F_SysTick` cho `HSI 16 MHz`, `HCLK 168 MHz` và `HCLK/8`.
> 2. Giải thích chức năng từng bit của 4 thanh ghi `SysTick->CTRL`, `LOAD`, `VAL`, `CALIB` trong vùng địa chỉ SCS (`0xE000 E010` – `0xE000 E01C`).
> 3. Viết và đóng gói thư viện tạo trễ mức CMSIS (Polling và Interrupt) không phụ thuộc HAL, chạy đúng trên Kit F4VE.
> 4. Giải thích luồng ánh xạ từ `HAL_Init()` / `HAL_InitTick()` xuống thanh ghi phần cứng và kiểm chứng `LOAD`, `CTRL`, `SHPR3`, `uwTick` trên Debugger (SFR View).
> 5. Nhận diện và xử lý các lỗi thường gặp khi dùng HAL SysTick (Deadlock trong ISR, tràn `uint32_t` sau 49,7 ngày, xung đột FreeRTOS, đánh thức CPU trong Sleep Mode).
> 6. Phân biệt định thời chặn (Blocking) và không chặn (Non-Blocking); triển khai module `Soft Timer` và bộ điều phối tác vụ hợp tác điều khiển đồng thời nhiều ngoại vi.

> [!NOTE] **Kiến thức cần có**
> - Chương 2: Hệ thống xung nhịp RCC, PLL, `HCLK = 168 MHz` và nhánh cấp xung cho lõi Cortex-M4.
> - Chương 3 (Mục 3.5 – 3.8): Con trỏ cấu trúc chuẩn CMSIS, từ khóa `volatile` và thao tác bit (`|=`, `&= ~`).
> - Chương 4: Cấu hình chân GPIO ngõ ra Push-Pull và quy ước Active-Low cho LED1 (`PA6`), LED2 (`PA7`) trên Kit F4VE.
> - Chương 6 sẽ phân tích sâu hơn về NVIC và mức ưu tiên ngắt; chương này chỉ nêu các quy tắc ưu tiên thiết yếu của SysTick.

---

## 5.1 Kiến trúc phần cứng và hệ thống thanh ghi SysTick

### 5.1.1 Tổng quan và nguyên lý hoạt động của SysTick

Mọi lõi ARM Cortex-M đều tích hợp sẵn bộ định thời lõi **System Tick Timer (SysTick)**. Khối này nối trực tiếp vào bộ điều khiển ngắt **NVIC** để phát sinh ngoại lệ hệ thống **Exception #15** (`SysTick_IRQn = -1`). Khác với các Timer ngoại vi (`TIM1`, `TIM2`,...) nằm trên bus APB, SysTick có bản đồ thanh ghi đồng nhất trên mọi vi điều khiển Cortex-M. Nhờ đó, hệ điều hành thời gian thực (RTOS) và thư viện nền như STM32Cube HAL dễ dàng chuyển đổi giữa các dòng chip.

<div align="center">

![Vị trí bộ định thời SysTick tích hợp trong lõi ARM Cortex-M4 kết nối trực tiếp NVIC](assets/ch05/fig_05_1_systick_in_cortex_m4.png)

*Hình 5.1 – Vị trí của bộ định thời SysTick tích hợp trực tiếp bên trong lõi vi xử lý ARM Cortex-M (Phỏng theo kiến trúc ARM Cortex-M4 / ST PM0214).*

</div>

Về bản chất phần cứng, SysTick là bộ **đếm lùi 24-bit tự động nạp lại (24-bit Auto-Reload Down Counter)**. Sơ đồ khối kiến trúc được phân rã thành 5 khối đánh số **①–⑤** trên Hình 5.2:

<div align="center">

![Sơ đồ khối kiến trúc và luồng tín hiệu của bộ định thời SysTick với 5 khối đánh số 1 đến 5](assets/ch05/fig_05_2_systick_block_diagram.png)

*Hình 5.2 – Sơ đồ phân rã 5 khối chức năng **①–⑤** và luồng tín hiệu của bộ định thời SysTick trên STM32F407 (Phỏng theo ST PM0214, Mục 4.5 và ARM DUI 0553A, Mục 4.4).*

</div>

#### 1. Năm khối chức năng cốt lõi trên Hình 5.2

Quan sát Hình 5.2, bộ định thời SysTick gồm 5 khối đánh số **①–⑤** phối hợp trực tiếp với **NVIC**. Ngoài ra, thanh ghi chỉ đọc `SysTick->CALIB` (Hình 5.3) cung cấp thông số hiệu chuẩn `10 ms`:

1. **Khối ① – Bộ chọn nguồn xung nhịp (`MUX`):** Chọn nguồn cấp cho bộ đếm thông qua bit `CTRL[2]` (`CLKSOURCE`). Khi `CLKSOURCE = 1`, khối chọn xung lõi **Processor Clock (`HCLK`, tối đa 168 MHz)**. Khi `CLKSOURCE = 0`, khối chọn xung tham chiếu **Reference Clock (`HCLK/8`, tối đa 21 MHz)**.
2. **Khối ② – Bộ đếm lùi 24-bit (Down Counter):** Tự động giảm `1` đơn vị sau mỗi xung `CLK` khi `ENABLE = 1` theo trình tự `LOAD → ... → 1 → 0`. Khi bộ đếm chuyển `1 → 0`, cờ `COUNTFLAG` dựng lên `1`. Ở xung nhịp kế tiếp, phần cứng tự động nạp lại giá trị `LOAD` vào bộ đếm (vì vậy một chu kỳ gồm đúng `LOAD + 1` xung nhịp).
3. **Khối ③ – Thanh ghi giá trị nạp lại (`SysTick->LOAD`, 24-bit):** Lưu mốc khởi đầu `RELOAD [23:0]` trong dải `0` đến `16 777 215` (`0x00FF FFFF`) để tự động nạp lại cho Khối ② mỗi khi bắt đầu chu kỳ mới.
4. **Khối ④ – Thanh ghi giá trị đếm hiện tại (`SysTick->VAL`, 24-bit):** Phản ánh giá trị tức thời `CURRENT [23:0]` của bộ đếm lùi. Ghi bất kỳ giá trị nào vào thanh ghi này đều xóa bộ đếm về `0` và xóa cờ `COUNTFLAG`.
5. **Khối ⑤ – Khối điều khiển & trạng thái (`SysTick->CTRL`) kết nối NVIC:** Chứa 3 bit điều khiển (`ENABLE`, `TICKINT`, `CLKSOURCE`) và cờ `COUNTFLAG`. Khi `TICKINT = 1` và bộ đếm chuyển `1 → 0`, Khối ⑤ gửi yêu cầu ngắt **Exception #15** tới **NVIC** để gọi `SysTick_Handler()`.

#### 2. Trình tự 5 bước hoạt động tuần hoàn

Khi được cấu hình và cho phép chạy (`ENABLE = 1`), SysTick vận hành tự động bằng phần cứng theo 5 bước lặp liên tục:
1. **Chọn nguồn xung (Khối ①):** Bit `CLKSOURCE = 1` chọn `HCLK` (độ phân giải cao), còn `CLKSOURCE = 0` chọn `HCLK/8` (kéo dài chu kỳ tối đa của bộ đếm 24-bit).
2. **Nạp mốc khởi đầu (Khối ③, ④):** Phần mềm ghi mốc chu kỳ vào `SysTick->LOAD` (ví dụ `LOAD = 999`) và ghi xóa `SysTick->VAL = 0`.
3. **Đếm lùi theo xung nhịp (Khối ②):** Ở xung nhịp hợp lệ đầu tiên sau khi bật `ENABLE`, phần cứng nạp `LOAD` vào `VAL` rồi giảm dần `1` đơn vị sau mỗi xung (`999 → 998 → ... → 1 → 0`).
4. **Sự kiện tại sườn `1 → 0` (Khối ②, ⑤):** Khi bộ đếm chuyển từ `1` về `0`, phần cứng dựng cờ `COUNTFLAG = 1` và gửi yêu cầu ngắt `Exception #15` tới NVIC nếu `TICKINT = 1`. Ở xung nhịp kế tiếp, bộ đếm tự động nạp lại giá trị `LOAD` vào `VAL`.
5. **Lặp chu kỳ kế tiếp:** Chu trình đếm lùi tiếp diễn liên tục không làm gián đoạn trục thời gian chừng nào `ENABLE` còn bằng `1`.

### 5.1.2 Bản đồ bộ nhớ, 4 thanh ghi SysTick và bảng đối chiếu theo khối

Do SysTick thuộc lõi Cortex-M4, 4 thanh ghi điều khiển nằm trong vùng **System Control Space (SCS)** bắt đầu từ địa chỉ `SysTick_BASE = 0xE000 E010`. Tham chiếu gốc nằm ở **ST PM0214 (Mục 4.5)** và **ARM DUI 0553A (Mục 4.4)**. Bản đồ 32-bit được minh họa trên Hình 5.3 và tổng hợp tại Bảng 5.1:

<div align="center">

![Bản đồ 4 thanh ghi 32-bit CTRL, LOAD, VAL, CALIB của bộ định thời SysTick](assets/ch05/fig_05_3_systick_register_map.png)

*Hình 5.3 – Bản đồ 4 thanh ghi 32-bit (`CTRL`, `LOAD`, `VAL`, `CALIB`) của bộ định thời SysTick trên STM32F407 (Phỏng theo ST PM0214, Mục 4.5.6).*

</div>

| Offset | Địa chỉ vật lý | Ký hiệu CMSIS-Core | Tên trong ST PM0214 / ARM DUI 0553A | Khối (Hình 5.2) | Chức năng chính |
| :-: | :-: | :-: | :--- | :-: | :--- |
| `+0x00` | `0xE000 E010` | `SysTick->CTRL` | `STK_CTRL` / `SYST_CSR` | **①, ②, ⑤** | Bật/tắt, chọn clock, bật ngắt và cờ `COUNTFLAG` |
| `+0x04` | `0xE000 E014` | `SysTick->LOAD` | `STK_LOAD` / `SYST_RVR` | **③** | Giá trị nạp lại 24-bit `[23:0]` |
| `+0x08` | `0xE000 E018` | `SysTick->VAL` | `STK_VAL` / `SYST_CVR` | **④** | Giá trị đếm tức thời `[23:0]` (ghi bất kỳ xóa về `0`) |
| `+0x0C` | `0xE000 E01C` | `SysTick->CALIB` | `STK_CALIB` / `SYST_CALIB` | *Ngoài ①–⑤* | Thông số hiệu chuẩn `10 ms` (chỉ đọc) |

*Bảng 5.1 – Bản đồ 4 thanh ghi của SysTick trong vùng địa chỉ SCS (`0xE000 E010` – `0xE000 E01C`).*

Bảng 5.2 ánh xạ trực tiếp 5 khối **①–⑤** trên Hình 5.2 xuống bit thanh ghi, mã CMSIS và hàm STM32Cube HAL tương ứng để đối chiếu xuyên suốt cả chương:

| Khối (Hình 5.2) | Tên trong tài liệu gốc (PM0214 / DUI 0553A) | Thanh ghi và bit điều khiển | Thao tác / Hàm CMSIS | Hàm STM32Cube HAL tương ứng |
| :---: | :--- | :--- | :--- | :--- |
| **① Chọn nguồn xung** | Clock source (`HCLK` / `HCLK/8`) | `CTRL.CLKSOURCE` (bit 2): `1` = `HCLK`, `0` = `HCLK/8` | `SysTick->CTRL \|= SysTick_CTRL_CLKSOURCE_Msk` | `HAL_SYSTICK_CLKSourceConfig(SYSTICK_CLKSOURCE_HCLK` / `_HCLK_DIV8)` |
| **② Bộ đếm lùi 24-bit** | 24-bit down counter | `CTRL.ENABLE` (bit 0) | `SysTick->CTRL \|= SysTick_CTRL_ENABLE_Msk` | `HAL_SYSTICK_Config()` (tự bật `ENABLE`) |
| **③ Giá trị nạp lại** | Reload value (`STK_LOAD` / `SYST_RVR`) | `LOAD[23:0]` (`0` đến `0xFFFFFF`) | `SysTick->LOAD = n - 1U` | `HAL_SYSTICK_Config(ticks)` |
| **④ Giá trị hiện tại** | Current value (`STK_VAL` / `SYST_CVR`) | `VAL[23:0]` (ghi bất kỳ xóa về `0` và xóa cờ) | `SysTick->VAL = 0U` / đọc `SysTick->VAL` | Không có hàm bọc riêng; đọc trực tiếp `SysTick->VAL` |
| **⑤ Điều khiển & yêu cầu ngắt** | Control, status & SysTick exception | `CTRL.TICKINT` (bit 1), `CTRL.COUNTFLAG` (bit 16) | `SysTick_Config()`, `SysTick_Handler()`, `SysTick_IRQn` | `HAL_InitTick()`, `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()`, `HAL_SYSTICK_IRQHandler()` |

*Bảng 5.2 – Bảng đối chiếu 5 khối kiến trúc SysTick (**①–⑤**) với thanh ghi phần cứng, CMSIS và STM32Cube HAL.*

> [!NOTE] **Về thanh ghi `SysTick->CALIB`:**
> Thanh ghi hiệu chuẩn `SysTick->CALIB` (`0xE000 E01C`, chỉ đọc) không nằm trong 5 khối **①–⑤** của vòng đếm chính mà chỉ cung cấp giá trị tham chiếu `10 ms` (xem Hình 5.3 và Bảng 5.1).

Theo nguyên lý ánh xạ `struct` ở Chương 3 (Mục 3.6 – 3.7), thay vì viết địa chỉ thô `*(volatile uint32_t *)0xE000E010`, chuẩn **ARM CMSIS** trong `core_cm4.h` định nghĩa sẵn `SysTick_Type` và con trỏ `SysTick`:

```c
#define SCS_BASE     (0xE000E000UL)                  /* Gốc vùng System Control Space */
#define SysTick_BASE (SCS_BASE + 0x0010UL)           /* 0xE000 E010: Địa chỉ cơ sở SysTick */
#define SysTick      ((SysTick_Type *) SysTick_BASE) /* Con trỏ cấu trúc CMSIS */

typedef struct {
    __IOM uint32_t CTRL;   /* Offset: 0x00 (R/W) Control and Status Register */
    __IOM uint32_t LOAD;   /* Offset: 0x04 (R/W) Reload Value Register       */
    __IOM uint32_t VAL;    /* Offset: 0x08 (R/W) Current Value Register      */
    __IM  uint32_t CALIB;  /* Offset: 0x0C (R/ ) Calibration Register        */
} SysTick_Type;
```

#### 1. Thanh ghi điều khiển và trạng thái `SysTick->CTRL` (`0xE000 E010`, Khối ①, ②, ⑤)

Thanh ghi `SysTick->CTRL` dùng 4 bit chức năng gồm `ENABLE` (Bit 0), `TICKINT` (Bit 1), `CLKSOURCE` (Bit 2) và `COUNTFLAG` (Bit 16). Tất cả đều có giá trị sau Reset bằng `0` như trên Hình 5.4:

<div align="center">

![Cấu trúc 32-bit thanh ghi điều khiển và trạng thái SysTick->CTRL](assets/ch05/fig_05_4_systick_ctrl_register.png)

*Hình 5.4 – Cấu trúc 32-bit, giá trị sau Reset và mặt nạ bit CMSIS của `SysTick->CTRL` (thuộc Khối ①, ②, ⑤; Phỏng theo ST PM0214, Mục 4.5.1).*

</div>

Quan hệ theo thời gian giữa bộ đếm `SysTick->VAL` (Khối ②, ④), cờ `COUNTFLAG` và yêu cầu ngắt `SysTick_Handler()` (Khối ⑤) khi `ENABLE = 1` được thể hiện trên Hình 5.5:

<div align="center">

![Giản đồ thời gian chu kỳ đếm lùi SysTick->VAL, cờ COUNTFLAG và ngắt SysTick](assets/ch05/fig_05_5_systick_counting_timing.png)

*Hình 5.5 – Giản đồ thời gian chu kỳ đếm lùi `SysTick->VAL`, thời điểm dựng/tự xóa cờ `COUNTFLAG` và xung kích hoạt ngắt `SysTick_Handler()` (Phỏng theo ST PM0214, Mục 4.5).*

</div>

- **`ENABLE` (Bit 0 – Khối ② – `SysTick_CTRL_ENABLE_Msk`):** Ghi `1` để cho phép bộ đếm chạy tuần hoàn; ghi `0` để dừng bộ đếm.
- **`TICKINT` (Bit 1 – Khối ⑤ – `SysTick_CTRL_TICKINT_Msk`):** Ghi `0` nếu chỉ thăm dò cờ `COUNTFLAG` (Polling); ghi `1` để gửi yêu cầu ngắt `Exception #15` tới NVIC mỗi khi bộ đếm chuyển `1 → 0`.
- **`CLKSOURCE` (Bit 2 – Khối ① – `SysTick_CTRL_CLKSOURCE_Msk`):** Ghi `0` chọn `HCLK/8` (tối đa `21 MHz` trên STM32F407); ghi `1` chọn trực tiếp `HCLK` (tối đa `168 MHz`).
- **`COUNTFLAG` (Bit 16 – Khối ⑤ – `SysTick_CTRL_COUNTFLAG_Msk`, chỉ đọc):** Phần cứng dựng lên `1` tại đúng sườn `1 → 0`. Bit này **tự xóa về `0` khi đọc `SysTick->CTRL`** (Read-to-Clear) hoặc khi ghi bất kỳ giá trị nào vào `SysTick->VAL`.

#### 2. Thanh ghi giá trị nạp lại `SysTick->LOAD` (`0xE000 E014`, Khối ③)

Chỉ sử dụng 24 bit thấp `[23:0]` (dải `0` đến `0x00FF FFFF = 16 777 215`), các bit `[31:24]` là Reserved. Để tạo đúng `N` chu kỳ xung nhịp, ta nạp `LOAD = N - 1`. Ví dụ ở `HCLK = 168 MHz` và `CLKSOURCE = 1`, nhịp `1 ms` cần `LOAD = 168 000 - 1 = 167 999` (`0x0002903F`).

#### 3. Thanh ghi giá trị đếm hiện tại `SysTick->VAL` (`0xE000 E018`, Khối ④)

Chứa giá trị đếm tức thời `[23:0]` đang giảm dần về `0`. **Ghi bất kỳ giá trị nào vào `SysTick->VAL` đều ngay lập tức xóa `VAL` về `0` và xóa cờ `COUNTFLAG` về `0`** (không nạp giá trị vừa ghi vào bộ đếm). Do đó khi khởi tạo, ta luôn ghi `SysTick->VAL = 0;` trước khi bật `ENABLE` để chu kỳ đầu tiên có độ dài đúng bằng `LOAD + 1` xung.

#### 4. Thanh ghi hiệu chuẩn `SysTick->CALIB` (`0xE000 E01C`, chỉ đọc)

Thanh ghi này chứa thông số tham chiếu mốc `10 ms` do nhà sản xuất nạp sẵn gồm `TENMS [23:0]`, `SKEW [30]` (`0` = chính xác, `1` = có sai số làm tròn) và `NOREF [31]` (`0` = có nguồn Reference clock). Trên thực tế với STM32F407, ta luôn tính `LOAD` trực tiếp từ `SystemCoreClock` (`HCLK`) theo Bảng 5.3 để khớp cấu hình PLL của dự án.

### 5.1.3 Cơ sở toán học tính giá trị nạp `LOAD` và chọn nguồn xung

Do bộ đếm đi qua cả giá trị `LOAD` lẫn giá trị `0`, một chu kỳ hoàn chỉnh gồm đúng `LOAD + 1` xung nhịp. Khoảng thời gian định thời `T` (giây) được tính theo công thức:

$$
T = \frac{\text{LOAD} + 1}{F_{\text{SysTick}}} \quad \Longleftrightarrow \quad \text{LOAD} = T \cdot F_{\text{SysTick}} - 1
$$

Trong đó `0 ≤ LOAD ≤ 2²⁴ - 1 = 16 777 215` (`0xFFFFFF`). Tần số `F_SysTick` lấy từ nhánh *to Cortex System timer* của cây xung nhịp (Hình 5.6): `F_SysTick = HCLK` khi `CLKSOURCE = 1`, hoặc `F_SysTick = HCLK / 8` khi `CLKSOURCE = 0`.

<div align="center">

![Trích sơ đồ cây xung nhịp RM0090 Rev 21 Figure 21 nhánh AHB Prescaler và bộ chia 8 tới Cortex System timer](assets/ch05/fig_05_6_systick_clock_branch.png)

*Hình 5.6 – Nhánh cấp xung nhịp từ `HCLK` và bộ chia `/8` (*to Cortex System timer*) trên cây xung nhịp STM32F407 (Phỏng theo RM0090 Rev 21, Figure 21 – "Clock tree", trang 218).*

</div>

Bảng 5.3 tổng hợp giá trị `LOAD` cho nhịp chuẩn `1 ms` (`1 000 Hz`) và chu kỳ cực đại 24-bit ứng với các cấu hình xung nhịp phổ biến trên Kit F4VE:

| Nguồn clock của SysTick (Khối ①) | Tần số cấp cho SysTick | `LOAD` cho chu kỳ `1 ms` | Chu kỳ tối đa (24-bit) |
| :--- | :---: | :---: | :---: |
| HSI mặc định sau Reset (`HCLK = 16 MHz`, `CLKSOURCE = 1`) | `16 MHz` | `15 999` | ≈ `1,05 s` |
| PLL chuẩn Kit F4VE (`HCLK = 168 MHz`, `CLKSOURCE = 1`) | `168 MHz` | `167 999` | ≈ `99,9 ms` |
| PLL chia 8 (`HCLK = 168 MHz`, `CLKSOURCE = 0` → `HCLK/8`) | `21 MHz` | `20 999` | ≈ `799 ms` |

*Bảng 5.3 – Giá trị `LOAD` cho nhịp `1 ms` và chu kỳ tối đa của SysTick (chu kỳ tối đa = 2<sup>24</sup> / F<sub>SysTick</sub>).*

---

## 5.2 Lập trình SysTick bằng thanh ghi và đóng gói thư viện CMSIS

Để hiểu rõ bản chất vận hành trước khi dùng HAL, ta triển khai bài toán lõi **tạo nhịp chuẩn `1 ms`** theo hai cơ chế Polling và Interrupt bằng thanh ghi CMSIS. Sau đó, ta đóng gói mã nguồn thành cặp tệp thư viện riêng `my_systick.h/.c` làm mẫu cho bài tập mức thấp.

### 5.2.1 Chế độ thăm dò cờ (Polling) bằng thanh ghi CMSIS

Ở chế độ Polling, ta đặt `TICKINT = 0` và để CPU liên tục đọc bit `COUNTFLAG` (Khối ⑤) trong `SysTick->CTRL`. Ngay khi bộ đếm (Khối ②) chạm `0`, vòng lặp thoát ra đồng thời phép đọc `SysTick->CTRL` tự xóa `COUNTFLAG` về `0` cho chu kỳ kế tiếp:

```c
/* Trình tự chuẩn: Ghi LOAD (Khối 3) -> Xóa VAL (Khối 4) -> Bật CTRL (Khối 1, 2, 5) */
void Delay_ms_Polling(uint32_t ms) {
    SysTick->LOAD = (SystemCoreClock / 1000U) - 1U;  /* 167 999 @ 168 MHz; 15 999 @ 16 MHz */
    SysTick->VAL  = 0U;                              /* Xóa giá trị cũ và cờ COUNTFLAG */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_ENABLE_Msk;         /* 0x05: HCLK + ENABLE, không ngắt */

    while (ms--) {
        while ((SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk) == 0U) {
            /* Chờ cờ COUNTFLAG dựng lên 1; phép đọc CTRL tự xóa cờ cho vòng kế tiếp */
        }
    }
    SysTick->CTRL = 0U;                              /* Dừng SysTick sau khi chờ xong */
}
```

> [!WARNING] **Hai lưu ý quan trọng khi dùng `Delay_ms_Polling()`:**
> 1. **Không dùng chung với HAL Time-Base:** Hàm kết thúc bằng `SysTick->CTRL = 0U` nên chiếm toàn quyền và tắt hẳn SysTick. Nếu dự án dùng HAL, lệnh này sẽ làm `HAL_GetTick()` ngừng tăng.
> 2. **Biến `SystemCoreClock`:** Sau Reset, STM32F407 chạy `HSI = 16 MHz` (`LOAD = 15 999`). Chỉ sau khi cấu hình PLL lên `168 MHz` và cập nhật `SystemCoreClock`, hàm mới nạp `167 999`. Nếu nạp cứng `167 999` khi chip còn chạy `16 MHz`, thời gian trễ sẽ chậm hơn thực tế khoảng `10,5` lần.

### 5.2.2 Chế độ ngắt SysTick và hàm chuẩn `SysTick_Config()`

Thay vì khóa CPU trong vòng lặp chờ cờ, chế độ Interrupt bật bit `TICKINT = 1` (Khối ⑤). Mỗi khi bộ đếm chuyển `1 → 0`, phần cứng tự động gọi `SysTick_Handler()` để tăng biến đếm thời gian toàn cục, giúp `main()` xử lý các công việc khác.

Chuẩn ARM CMSIS trong `core_cm4.h` cung cấp sẵn hàm nội tuyến **`SysTick_Config(uint32_t ticks)`**. Hàm đóng gói đủ 4 bước: kiểm tra giới hạn 24-bit, nạp `LOAD = ticks - 1`, gán mức ưu tiên ngắt thấp nhất (`15`), xóa `VAL = 0` và ghi `CTRL = 0x07`. Hàm trả về `0` nếu thành công và `1` nếu `ticks - 1` vượt quá `0x00FF FFFF`:

```c
/* Ví dụ khởi tạo ngắt SysTick 1 ms bằng hàm CMSIS chuẩn */
if (SysTick_Config(SystemCoreClock / 1000U) != 0U) {
    while (1) { }   /* Bẫy lỗi nếu giá trị nạp vượt quá 24 bit */
}
```

| Tiêu chí | Chế độ Polling (`TICKINT = 0`) | Chế độ Interrupt (`TICKINT = 1`) |
| :--- | :--- | :--- |
| **Độc lập với NVIC** | Hoàn toàn độc lập, không cần viết ISR | Phụ thuộc NVIC và mức ưu tiên ngắt |
| **Hiệu suất sử dụng CPU** | Chiếm 100% CPU trong suốt lúc chờ | CPU rảnh giữa các ngắt, phục vụ được nhiều tác vụ |
| **Phạm vi ứng dụng** | Tạo trễ ngắn, đoạn khởi tạo phần cứng đơn giản | Làm trục thời gian hệ thống (HAL Tick, Soft Timer, RTOS) |

*Bảng 5.4 – So sánh chế độ Polling và Interrupt của bộ định thời SysTick.*

### 5.2.3 Đóng gói thư viện SysTick mức CMSIS

Khi làm bài tập nâng cao yêu cầu **tự phát triển thư viện không dùng HAL**, ta nên đóng gói mã thanh ghi thành cặp tệp giao diện `.h` và cài đặt `.c` thay vì viết rải rác trong `main.c`. Lưu ý không dùng chung `SysTick_Handler()` tự viết với tệp `stm32f4xx_it.c` của CubeMX để tránh lỗi trùng định nghĩa khi liên kết:

```c
/* ==================== FILE: my_systick.h ==================== */
#ifndef MY_SYSTICK_H
#define MY_SYSTICK_H

#include "stm32f4xx.h"

void     MySysTick_Init(uint32_t hclk_hz);
uint32_t MySysTick_GetTick(void);
void     MySysTick_DelayMs(uint32_t ms);

#endif /* MY_SYSTICK_H */
```

```c
/* ==================== FILE: my_systick.c ==================== */
#include "my_systick.h"

static volatile uint32_t g_msTick = 0U;   /* Biến đếm ms dùng chung với ISR -> bắt buộc volatile */

void MySysTick_Init(uint32_t hclk_hz) {
    SysTick->CTRL = 0U;                   /* Tắt SysTick trước khi cấu hình lại */
    SysTick->LOAD = (hclk_hz / 1000U) - 1U;
    SysTick->VAL  = 0U;                   /* Xóa bộ đếm hiện tại và cờ COUNTFLAG */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk; /* 0x07: HCLK + Interrupt + Enable */
}

uint32_t MySysTick_GetTick(void) {
    return g_msTick;
}

void MySysTick_DelayMs(uint32_t ms) {
    uint32_t start = g_msTick;
    while ((g_msTick - start) < ms) { }   /* Phép trừ không dấu an toàn khi tràn 32-bit */
}

void SysTick_Handler(void) {
    g_msTick++;                           /* Tăng trục thời gian mỗi 1 ms */
}
```

Ứng dụng thư viện `my_systick` để chớp tuần tự LED1 (`PA6` – D1) và LED2 (`PA7` – D3, đều là **Active-Low**) trên Kit F4VE (nạp sẵn mức tắt `HIGH` qua `BSRR` trước khi chuyển sang Output):

```c
/* ==================== FILE: main.c (Thuần CMSIS) ==================== */
#include "stm32f4xx.h"
#include "my_systick.h"

int main(void) {
    /* Giả định đã cấu hình PLL HCLK = 168 MHz (hoặc truyền 16000000U nếu dùng HSI mặc định) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;

    /* Nạp sẵn mức HIGH (TẮT cả 2 LED Active-Low) trước khi chuyển PA6, PA7 sang Output */
    GPIOA->BSRR    = (1U << 6) | (1U << 7);
    GPIOA->MODER  &= ~(0xFU << 12);       /* Xóa MODER6[13:12] và MODER7[15:14] */
    GPIOA->MODER  |=  (0x5U << 12);       /* 0101b: PA6 = Output, PA7 = Output */
    GPIOA->OTYPER &= ~(0x3U << 6);        /* Push-Pull */
    GPIOA->OSPEEDR &= ~(0xFU << 12);      /* Low speed hạn chế EMI */
    GPIOA->PUPDR  &= ~(0xFU << 12);       /* No pull */

    MySysTick_Init(168000000U);           /* Khởi tạo nhịp chuẩn 1 ms bằng thư viện tự tạo */

    while (1) {
        GPIOA->BSRR = (1U << (6 + 16));      MySysTick_DelayMs(500);  /* Bật LED1 (PA6 = 0) */
        GPIOA->BSRR = (1U << (7 + 16));      MySysTick_DelayMs(500);  /* Bật LED2 (PA7 = 0) */
        GPIOA->BSRR = (1U << 6) | (1U << 7); MySysTick_DelayMs(1000); /* Tắt cả hai LED */
    }
}
```

### 5.2.4 Khảo sát thanh ghi SysTick Bare-metal trên Debugger (`Q5.1–Q5.4`)

Trước khi chuyển sang HAL, người học thực hiện 4 bài khảo sát ở Bảng 5.5 trực tiếp trên **Keil MDK** (*Watch, System Viewer → Core Peripherals → SysTick*) hoặc **STM32CubeIDE** (*Live Expressions, SFRs → SysTick / SCB*):

| Bài | Khối quan sát | Thiết lập & Các bước thực hiện trên Debugger | Giá trị mong đợi & Câu hỏi giải thích |
| :-: | :-: | :--- | :--- |
| **Q5.1** | **①, ②, ③, ④, ⑤** | Đặt breakpoint trong `Delay_ms_Polling()` (Mục 5.2.1); đọc `SysTick->CTRL`, `LOAD`, `VAL` trước khi bật `ENABLE` và khi chạy từng bước. | Sau khi bật ở `168 MHz`: `CTRL = 0x0000 0005`, `LOAD = 0x0002 903F`; `VAL` giảm dần về `0`. Khi đếm qua `0`, `COUNTFLAG` lên `1` (`CTRL = 0x0001 0005`). *Lưu ý quan sát:* ghi lại xem cửa sổ *System Viewer / SFRs* của IDE có vô tình đọc và xóa cờ `COUNTFLAG` hay không. |
| **Q5.2** | **②, ⑤** | Gọi `SysTick_Config(SystemCoreClock / 1000U)` (hoặc `MySysTick_Init`); thêm `g_msTick` vào *Watch / Live Expressions*; đặt breakpoint trong `SysTick_Handler()`. | `CTRL = 0x0000 0007`; `g_msTick` tăng `1` sau mỗi lần dừng; hai lần dừng liên tiếp cách nhau `1 ms`. *Giải thích:* Vì sao `g_msTick` bắt buộc khai báo `volatile`? |
| **Q5.3** | **③, ⑤** | Đặt breakpoint ngay sau `SysTick_Config()` ở `168 MHz`; mở *System Viewer / SFRs* đọc `SysTick->LOAD`, `SysTick->CTRL` và `SCB->SHPR[11]`. | `LOAD = 0x0002 903F`, `CTRL = 0x0000 0007`, `SCB->SHPR[11] = 0xF0` (mức ưu tiên `15`, thấp nhất). *Giải thích:* Vì sao `SysTick_Config()` đặt mức ưu tiên thấp nhất? |
| **Q5.4** | **①, ②** | Giữ nguyên `LOAD`, đổi bit `CLKSOURCE` giữa `1` (`HCLK`) và `0` (`HCLK/8`); đo chu kỳ đảo LED1 (`PA6`) bằng Logic Analyzer hoặc đếm số lần vào `SysTick_Handler()`. | Chu kỳ dài gấp `8` lần khi chọn `HCLK/8`. *Giải thích:* Tính chu kỳ định thời tối đa của bộ đếm 24-bit ở hai nguồn xung `168 MHz` và `21 MHz`. |

*Bảng 5.5 – Bốn bài khảo sát thanh ghi SysTick Bare-metal trên Debugger (`Q5.1–Q5.4`).*

---

## 5.3 Cơ chế Time-Base của SysTick trong STM32Cube HAL

Khi triển khai đồ án bằng STM32CubeMX + HAL, ta không cần viết lại `my_systick.c`. Thư viện HAL xây dựng sẵn trục thời gian **HAL Time-Base** (mặc định chu kỳ `1 ms`, lưu trong `uwTick`) dựa trên SysTick để nuôi `HAL_Delay()`, cơ chế Timeout của UART/ADC và các bộ định thời phần mềm. Hiểu rõ cách HAL ánh xạ xuống thanh ghi SysTick là điều kiện cần để gỡ lỗi trên Debugger.

### 5.3.1 Cấu hình trên STM32CubeMX và luồng khởi tạo `HAL_Init()` → `HAL_InitTick()`

Trên giao diện **Clock Configuration** của STM32CubeMX, sau khi cấu hình HSE `8 MHz` qua PLL đạt `HCLK = 168 MHz`, nhánh **To Cortex System timer** cấp trực tiếp `168 MHz` vào SysTick (Hình 5.7). Mục mặc định *System Core → SYS → Timebase Source* là `SysTick`:

<div align="center">

![Cấu hình nhánh xung nhịp To Cortex System timer đạt 168 MHz trên giao diện Clock Configuration của STM32CubeMX](assets/ch05/cubemx_systick_168mhz.png)

*Hình 5.7 – Nhánh xung nhịp cấp trực tiếp `168 MHz` (`To Cortex System timer`) cho SysTick trên Clock Configuration (Nguồn: Chụp giao diện STM32CubeMX v6.x).*

</div>

Luồng ánh xạ 3 lớp từ `main()` của HAL xuống CMSIS và các thanh ghi phần cứng (`LOAD`, `VAL`, `CTRL`, `SHPR3`), cùng vòng lặp ngắt `1 ms` cập nhật `uwTick`, được tổng hợp trên Hình 5.8:

<div align="center">

![Luồng ánh xạ 3 lớp HAL Time-Base, CMSIS và thanh ghi SysTick](assets/ch05/fig_05_8_hal_systick_timebase_flow.png)

*Hình 5.8 – Luồng ánh xạ 3 lớp của cơ chế HAL Time-Base trên STM32F407: pha khởi tạo 2 lần và pha vận hành ngắt `1 ms` cập nhật `uwTick` (Tự vẽ theo mã nguồn STM32CubeF4 HAL).*

</div>

Quan sát pha khởi tạo trên Hình 5.8, thứ tự gọi trong `main()` dẫn đến 2 lần cấu hình `LOAD` (Khối ③):
1. **Lần gọi 1 (`HAL_Init()`):** Là lệnh đầu tiên trong `main()`, khởi tạo Flash Prefetch/Cache, đặt `NVIC_PRIORITYGROUP_4`, gọi `HAL_InitTick(TICK_INT_PRIORITY)` và `HAL_MspInit()`. Lúc này `SystemClock_Config()` chưa chạy nên chip còn dùng `HSI = 16 MHz`; hàm `HAL_InitTick()` nạp tạm `SysTick->LOAD = 15 999`.
2. **Lần gọi 2 (`SystemClock_Config()` → `HAL_RCC_ClockConfig()`):** Sau khi PLL nâng xung hệ thống lên `168 MHz`, HAL cập nhật `SystemCoreClock = 168 000 000` và gọi lại `HAL_InitTick(uwTickPrio)`. Lần này, hàm nạp `SysTick->LOAD = 167 999` (`0x0002903F`), xóa `VAL = 0`, ghi `CTRL = 0x07` và đặt ưu tiên `TICK_INT_PRIORITY = 15`. Do STM32F4 đặt 4 bit ưu tiên ở nửa cao byte, thanh ghi `SHPR3` (`0xE000 ED20`, bit `[31:24]`) mang giá trị `0xF0`.

Mã triển khai hàm `__weak HAL_InitTick()` trong tệp `stm32f4xx_hal.c` cho thấy rõ bản chất lớp bọc này:

```c
__weak HAL_StatusTypeDef HAL_InitTick(uint32_t TickPriority) {
    /* 1. Cấu hình SysTick theo uwTickFreq (mặc định HAL_TICK_FREQ_1KHZ = 1U -> 1 ms) */
    if (HAL_SYSTICK_Config(SystemCoreClock / (1000U / uwTickFreq)) > 0U) {
        return HAL_ERROR;
    }

    /* 2. Thiết lập mức ưu tiên NVIC cho SysTick (lưu vào uwTickPrio để tái sử dụng) */
    if (TickPriority < (1UL << __NVIC_PRIO_BITS)) {
        HAL_NVIC_SetPriority(SysTick_IRQn, TickPriority, 0U);
        uwTickPrio = TickPriority;
    } else {
        return HAL_ERROR;
    }
    return HAL_OK;
}
```

> [!NOTE] **Ý nghĩa thực tế của từ khóa `__weak` trên `HAL_InitTick()`:**
> Khi tích hợp **FreeRTOS**, nhân hệ điều hành độc chiếm SysTick để chuyển ngữ cảnh giữa các Task. Khi đó trên STM32CubeMX (*System Core → SYS → Timebase Source*), ta chuyển nguồn Timebase của HAL sang `TIM6` hoặc `TIM7`; CubeMX sẽ sinh hàm `HAL_InitTick()` mới ghi đè bản `__weak` để nhường trọn SysTick cho FreeRTOS.

### 5.3.2 Các hàm lõi quản lý thời gian: `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()` và `HAL_SYSTICK_Callback()`

Ở pha vận hành trên Hình 5.8, cứ mỗi `1 ms` khi `SysTick->VAL` chuyển `1 → 0`, CPU nhảy vào `SysTick_Handler()` trong `stm32f4xx_it.c` và gọi `HAL_IncTick()` để cộng `uwTickFreq` (mặc định `1`) vào `uwTick`. Hai hàm `HAL_GetTick()` và `HAL_Delay()` đọc trực tiếp biến này:

```c
/* Trong stm32f4xx_it.c (do CubeMX sinh ra) */
void SysTick_Handler(void) {
    HAL_IncTick();
    /* Nếu muốn dùng HAL_SYSTICK_Callback(), bổ sung dòng sau trong vùng USER CODE: */
    /* HAL_SYSTICK_IRQHandler(); */
}

/* Trong stm32f4xx_hal.c (đều khai báo __weak) */
__weak void HAL_IncTick(void) {
    uwTick += (uint32_t)uwTickFreq;       /* Mặc định uwTickFreq = 1U (bước tăng 1 ms) */
}

__weak uint32_t HAL_GetTick(void) {
    return uwTick;                        /* Đọc uint32_t căn chỉnh 4 byte trên Cortex-M4 */
}

__weak void HAL_Delay(uint32_t Delay) {
    uint32_t tickstart = HAL_GetTick();
    uint32_t wait = Delay;

    /* Cộng thêm 1 chu kỳ tick để đảm bảo thời gian trễ thực tế không bao giờ thiếu */
    if (wait < HAL_MAX_DELAY) {
        wait += (uint32_t)(uwTickFreq);
    }
    while ((HAL_GetTick() - tickstart) < wait) {
        /* Vòng lặp chặn CPU cho tới khi đủ thời gian chờ */
    }
}
```

> [!WARNING] **Lỗi thường gặp: Gọi `HAL_Delay()` bên trong hàm ngắt (ISR) gây treo hệ thống (Deadlock)**
> Mặc định ngắt SysTick có mức ưu tiên thấp nhất (`TICK_INT_PRIORITY = 15`). Nếu gọi `HAL_Delay()` trong một ngắt ngoại vi có ưu tiên cao hơn hoặc bằng SysTick, hay trong `HAL_SYSTICK_Callback()`, ngắt SysTick không thể xen vào để gọi `HAL_IncTick()`. Biến `uwTick` đứng yên và vòng lặp `while` trong `HAL_Delay()` **treo vĩnh viễn**.
> - **Cách xử lý đúng:** Trong ISR hoặc `HAL_SYSTICK_Callback()` chỉ đặt cờ báo (flag) và xử lý nhanh, tuyệt đối không gọi `HAL_Delay()`. Chỉ nâng ưu tiên SysTick khi nắm chắc thứ tự ưu tiên NVIC (xem Chương 6).

### 5.3.3 Kiểm chứng thanh ghi SysTick của HAL trên Debugger (SFR View)

Để đối chiếu mã HAL với thanh ghi phần cứng khi vấn đáp, ta đặt breakpoint sau `HAL_Init()` và sau `SystemClock_Config()`. Mở **Keil MDK** (*System Viewer → Core Peripherals → SysTick*) hoặc **STM32CubeIDE** (*SFRs → SysTick / SCB*) để kiểm chứng 5 thông số:
1. **Sau `HAL_Init()` (HSI 16 MHz):** `SysTick->LOAD = 0x0000 3E7F` (`15 999`), `SysTick->CTRL = 0x0000 0007`.
2. **Sau `SystemClock_Config()` (PLL 168 MHz):** `SysTick->LOAD = 0x0002 903F` (`167 999`), khẳng định `HAL_InitTick()` đã nạp lại `LOAD` (Khối ③).
3. **Quan sát `SysTick->VAL` (Khối ④):** Giá trị thay đổi liên tục trong khoảng `0` đến `167 999` sau mỗi lần tạm dừng.
4. **Quan sát ưu tiên hệ thống (Khối ⑤):** Thanh ghi `SCB->SHPR[11]` (byte `[31:24]` của `SHPR3` tại `0xE000 ED23`) hiển thị `0xF0` (ưu tiên `15` dịch lên 4 bit cao).
5. **Cửa sổ *Watch / Live Expressions*:** Biến toàn cục `uwTick` tăng đều khoảng `1 000` đơn vị mỗi giây.

---

## 5.4 Tra cứu nhanh API, Macro và Chẩn đoán lỗi HAL SysTick

### 5.4.1 Bảng tra cứu hàm HAL SysTick và các hàm mở rộng

Bảng 5.6 hệ thống hóa các hàm HAL SysTick thường dùng kèm **Khối (①–⑤)** và thanh ghi tương đương để tra cứu nhanh:

| Hàm API HAL | Khối (①–⑤) | Chức năng chính | Tham số / Trả về | Tương đương mức thanh ghi | Lưu ý kỹ thuật quan trọng |
| :--- | :-: | :--- | :--- | :--- | :--- |
| `HAL_Init()` | **①–⑤** | Khởi tạo Flash, NVIC group 4 và gọi `HAL_InitTick()` | `void` → `HAL_StatusTypeDef` | `FLASH->ACR`, `SCB->AIRCR` + SysTick | Bắt buộc gọi đầu tiên trong `main()` |
| `HAL_InitTick(prio)` | **①–⑤** | Thiết lập `LOAD`, `VAL`, `CTRL` và ưu tiên SysTick | `uint32_t` → `HAL_StatusTypeDef` | `SysTick_Config(...)` + `SHPR3` | Hàm `__weak`; đổi sang `TIM6/7` khi dùng FreeRTOS |
| `HAL_IncTick()` | **⑤** | Tăng biến `uwTick` thêm `uwTickFreq` | `void` → `void` | `uwTick += uwTickFreq;` | Đặt trong `SysTick_Handler()`; mất lệnh này sẽ treo `HAL_Delay()` |
| `HAL_GetTick()` | **⑤** | Đọc mốc thời gian hệ thống hiện tại (ms) | `void` → `uint32_t` | Trả về `uwTick` | Nền tảng cho Non-blocking, Soft Timer và đo thời gian |
| `HAL_Delay(ms)` | **⑤** | Tạo trễ chặn `ms` mili-giây | `uint32_t` → `void` | Chờ `HAL_GetTick() - start` | Không gọi trong ISR; cộng bù `uwTickFreq` |
| `HAL_SuspendTick()` | **⑤** | Tạm tắt ngắt SysTick (xóa `TICKINT`) | `void` → `void` | `SysTick->CTRL &= ~SysTick_CTRL_TICKINT_Msk;` | Gọi trước khi vào Sleep Mode (`WFI`) |
| `HAL_ResumeTick()` | **⑤** | Bật lại ngắt SysTick (đặt `TICKINT`) | `void` → `void` | `SysTick->CTRL \|= SysTick_CTRL_TICKINT_Msk;` | Gọi ngay sau khi CPU thức giấc khỏi Sleep Mode |
| `HAL_SetTickFreq(f)` | **③, ⑤** | Đổi tần số tick (`10 Hz`, `100 Hz`, `1 kHz`) | `HAL_TickFreqTypeDef` → `HAL_StatusTypeDef` | Đổi `uwTickFreq`, gọi `HAL_InitTick()` | Giảm tần suất ngắt để tiết kiệm năng lượng |
| `HAL_GetTickFreq()` / `HAL_GetTickPrio()` | **⑤** | Đọc bước tăng tick và mức ưu tiên hiện thời | `void` → `HAL_TickFreqTypeDef` / `uint32_t` | Đọc `uwTickFreq` / `uwTickPrio` | Kiểm tra tương quan ưu tiên tránh Deadlock |
| `HAL_SYSTICK_Config(n)` | **①–⑤** | Lớp bọc HAL gọi `SysTick_Config(n)` | `uint32_t` → `uint32_t` (`0`: OK, `1`: lỗi) | `SysTick_Config(n)` trong `core_cm4.h` | Giá trị `n - 1` tối đa `0xFFFFFF` |
| `HAL_SYSTICK_CLKSourceConfig(src)` | **①** | Chọn nguồn clock `HCLK` hoặc `HCLK/8` | `SYSTICK_CLKSOURCE_*` → `void` | Ghi `CLKSOURCE` trong `SysTick->CTRL` | Mặc định HAL dùng `HCLK` |
| `HAL_SYSTICK_IRQHandler()` / `HAL_SYSTICK_Callback()` | **⑤** | Gọi hàm phản hồi `__weak` trong ngắt SysTick | `void` → `void` | Gọi hàm người dùng ngay trong ISR | CubeMX **không** tự gọi `IRQHandler`; giữ thân hàm thật ngắn |

*Bảng 5.6 – Bảng tra cứu hàm HAL điều khiển SysTick phân theo Khối **①–⑤**.*

Ứng dụng thực tế của cặp `HAL_SuspendTick()` / `HAL_ResumeTick()` là đưa chip vào chế độ ngủ **Sleep Mode (`WFI`)**. Vì bất kỳ ngắt nào (kể cả SysTick mỗi `1 ms`) đều đánh thức CPU ngay lập tức, ta phải tạm dừng ngắt SysTick trước khi ngủ và bật lại sau khi thức giấc bởi ngắt ngoài EXTI:

```c
HAL_SuspendTick();                                                    /* Tắt TICKINT để không bị đánh thức mỗi 1 ms */
HAL_PWR_EnterSLEEPMode(PWR_MAINREGULATOR_ON, PWR_SLEEPENTRY_WFI);     /* Ngủ chờ ngắt ngoài EXTI */
HAL_ResumeTick();                                                     /* Bật lại TICKINT sau khi thức giấc */
```

### 5.4.2 Hệ thống Macro HAL và CMSIS thường dùng

- **Hằng số & Macro HAL (`stm32f4xx_hal.h`, `stm32f4xx_hal_cortex.h`):**
  - `HAL_MAX_DELAY` (`0xFFFFFFFFU`): Giá trị Timeout chờ vô hạn truyền cho các hàm ngoại vi (`HAL_UART_Transmit`, `HAL_ADC_PollForConversion`,...).
  - `TICK_INT_PRIORITY` (`0x0FU` = `15`): Mức ưu tiên mặc định thấp nhất của ngắt SysTick trong `stm32f4xx_hal_conf.h`.
  - `HAL_TICK_FREQ_1KHZ` (`1U`), `HAL_TICK_FREQ_100HZ` (`10U`), `HAL_TICK_FREQ_10HZ` (`100U`): Bước tăng theo mili-giây (`uwTickFreq`) mỗi lần ngắt.
  - `SYSTICK_CLKSOURCE_HCLK` (`0x00000004U`) và `SYSTICK_CLKSOURCE_HCLK_DIV8` (`0x00000000U`): Chọn nguồn clock (Khối ①) trong `HAL_SYSTICK_CLKSourceConfig()`.
- **Macro bitmask chuẩn CMSIS (`core_cm4.h`):** Quy ước hậu tố `_Pos` là vị trí dịch bit và `_Msk` là mặt nạ bit đã dịch sẵn (Bảng 5.7):

| Thanh ghi | Khối (①–⑤) | Macro CMSIS (`_Pos` / `_Msk`) | Giá trị mặt nạ | Ví dụ thao tác chuẩn |
| :--- | :-: | :--- | :---: | :--- |
| `SysTick->CTRL` | **②** | `SysTick_CTRL_ENABLE_Pos` / `_Msk` | `1UL << 0` (`0x01`) | `SysTick->CTRL \|= SysTick_CTRL_ENABLE_Msk;` |
| `SysTick->CTRL` | **⑤** | `SysTick_CTRL_TICKINT_Pos` / `_Msk` | `1UL << 1` (`0x02`) | `SysTick->CTRL &= ~SysTick_CTRL_TICKINT_Msk;` |
| `SysTick->CTRL` | **①** | `SysTick_CTRL_CLKSOURCE_Pos` / `_Msk` | `1UL << 2` (`0x04`) | `SysTick->CTRL \|= SysTick_CTRL_CLKSOURCE_Msk;` |
| `SysTick->CTRL` | **⑤** | `SysTick_CTRL_COUNTFLAG_Pos` / `_Msk` | `1UL << 16` (`0x10000`) | `while (!(SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk));` |
| `SysTick->LOAD` | **③** | `SysTick_LOAD_RELOAD_Msk` | `0x00FFFFFFUL` | `SysTick->LOAD = val & SysTick_LOAD_RELOAD_Msk;` |
| `SysTick->VAL` | **④** | `SysTick_VAL_CURRENT_Msk` | `0x00FFFFFFUL` | `uint32_t cur = SysTick->VAL & SysTick_VAL_CURRENT_Msk;` |

*Bảng 5.7 – Hệ thống macro bitmask chuẩn CMSIS cho thanh ghi SysTick theo Khối **①–⑤**.*

### 5.4.3 Chẩn đoán các lỗi thường gặp khi lập trình SysTick

| STT | Hiện tượng quan sát | Nguyên nhân khả dĩ | Cách kiểm tra trên Debugger và khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | **`HAL_Delay()` treo đứng chương trình** | Gọi `HAL_Delay()` trong ISR có ưu tiên ≥ SysTick (Deadlock), hoặc mất `HAL_IncTick()` trong `SysTick_Handler()` | Xem *Watch* biến `uwTick` không tăng; chuyển logic chờ ra `main()` và giữ đúng `HAL_IncTick()` |
| 2 | **Thời gian trễ chậm hơn khoảng `10,5` lần** | Chip chạy HSI `16 MHz` (chưa cấu hình PLL) nhưng nạp `LOAD = 167 999` của `168 MHz` | Kiểm tra `SystemCoreClock` và `SysTick->LOAD`; gọi `SystemClock_Config()` hoặc tính lại `LOAD` theo Bảng 5.3 |
| 3 | **`SysTick_Config()` trả về `1` (không chạy)** | Giá trị `ticks - 1` vượt giới hạn 24-bit (`> 16 777 215`) | Giảm chu kỳ yêu cầu hoặc chọn `CLKSOURCE = 0` (`HCLK/8`) |
| 4 | **`HAL_SYSTICK_Callback()` không bao giờ chạy** | CubeMX mặc định chỉ gọi `HAL_IncTick()`, không gọi `HAL_SYSTICK_IRQHandler()` | Bổ sung `HAL_SYSTICK_IRQHandler();` vào vùng `USER CODE` trong `SysTick_Handler()` |
| 5 | **Lỗi liên kết *multiple definition of SysTick_Handler*** | Vừa có `stm32f4xx_it.c` (CubeMX) vừa tự định nghĩa `SysTick_Handler()` ở file khác | Giữ một định nghĩa duy nhất; nếu dùng HAL thì chèn mã trong `stm32f4xx_it.c` hoặc dùng Callback |
| 6 | **CPU vào Sleep Mode nhưng lập tức thức giấc** | Chưa tạm tắt ngắt SysTick trước `WFI` nên bị đánh thức mỗi `1 ms` | Gọi `HAL_SuspendTick()` trước khi vào Sleep và `HAL_ResumeTick()` sau khi thức giấc |
| 7 | **Xung đột hoặc treo khi chạy FreeRTOS** | Cả FreeRTOS Scheduler và HAL cùng dùng chung SysTick ở mức ưu tiên `15` | Trong CubeMX (*SYS → Timebase Source*), chuyển HAL Timebase sang `TIM6` hoặc `TIM7` |
| 8 | **Sai chu kỳ sau `49,7` ngày chạy liên tục** | So sánh trực tiếp `HAL_GetTick() >= next_tick` bị lỗi khi `uwTick` quay vòng về `0` | Luôn dùng phép trừ không dấu `(HAL_GetTick() - start) >= period` |

*Bảng 5.8 – Tổng hợp chẩn đoán các lỗi thường gặp khi lập trình SysTick.*

---

## 5.5 Ứng dụng mở rộng: Định thời không chặn, Soft Timer và Bộ điều phối tác vụ

Phân biệt rõ trễ chặn và trễ không chặn giúp điều khiển song song nhiều ngoại vi (LED, nút nhấn, UART, ADC) trên một lõi Cortex-M4 mà chưa cần tới RTOS.

### 5.5.1 Delay chặn, Delay micro-giây và Delay không chặn (Non-Blocking)

- **Delay chặn (Blocking):** Gồm `HAL_Delay()` và `Delay_ms_Polling()`. Cú pháp tuyến tính đơn giản, phù hợp lúc khởi tạo phần cứng (chờ ổn định nguồn, giữ xung reset). Nhược điểm là khóa cứng CPU suốt khoảng chờ, làm liệt thao tác quét phím và bỏ sót sự kiện thời gian thực.
- **Delay micro-giây (`Delay_us`, chặn) dựa vào `SysTick->VAL` (Khối ④):** HAL mặc định chỉ cấp độ phân giải `1 ms`. Khi cần tạo trễ cỡ chục micro-giây (ví dụ phát xung kích `10 µs` cho cảm biến siêu âm HC-SR04), ta đọc trực tiếp `SysTick->VAL` đang chạy nền (`1 µs` ứng với `168` bước đếm ở `168 MHz`) mà không làm sai lệch `uwTick`:

```c
void Delay_us(uint32_t us) {
    uint32_t ticks_per_us  = SystemCoreClock / 1000000U; /* Đúng khi CLKSOURCE = HCLK */
    uint32_t total_ticks   = us * ticks_per_us;
    uint32_t start_tick    = SysTick->VAL;
    uint32_t elapsed_ticks = 0U;

    while (elapsed_ticks < total_ticks) {
        uint32_t current_tick = SysTick->VAL;
        /* Xử lý trường hợp VAL vừa đếm qua 0 và nạp lại LOAD */
        if (current_tick > start_tick) {
            elapsed_ticks += (SysTick->LOAD - current_tick) + start_tick + 1U;
        } else {
            elapsed_ticks += (start_tick - current_tick);
        }
        start_tick = current_tick;
    }
}
```

> [!WARNING] **Điều kiện áp dụng của `Delay_us()`:**
> 1. Công thức `ticks_per_us = SystemCoreClock / 1 000 000` chỉ đúng khi `CLKSOURCE = 1` (`HCLK`); nếu chọn `HCLK/8` phải chia thêm `8`.
> 2. Phép bù tràn phụ thuộc giá trị `SysTick->LOAD` đang chạy (mặc định `1 ms` của HAL) và yêu cầu thời gian một vòng `while` ngắn hơn chu kỳ nạp lại `LOAD`.
> 3. Với trễ vài micro-giây, chi phí vòng lặp gây sai số vài trăm nano-giây; nếu có ngắt xen vào, độ trễ thực tế sẽ kéo dài thêm. Khi cần định thời micro-giây chính xác, dùng Timer phần cứng (Chương 7).

- **Delay không chặn (Non-Blocking) bằng `HAL_GetTick()`:** Ta lưu mốc `prevTick` rồi kiểm tra `(HAL_GetTick() - prevTick) >= interval` trong vòng lặp `while (1)`. Do cả hai biến đều là `uint32_t`, phép trừ theo số học Modulo 2<sup>32</sup> vẫn cho kết quả đúng ngay cả khi `uwTick` tràn sau `49,7` ngày (ví dụ `0x00000005U - 0xFFFFFFFBU = 10U`).

Ví dụ sau triển khai lại **chính kịch bản chớp tuần tự LED1 (`PA6`) và LED2 (`PA7`) ở Mục 5.2.3** bằng HAL theo cơ chế **không chặn**:

```c
/* Ví dụ HAL Non-Blocking trên Kit F4VE (LED1 = PA6, LED2 = PA7, Active-Low) */
static void App_LedNonBlocking_Demo(void) {
    const uint16_t led[2]  = {GPIO_PIN_6, GPIO_PIN_7};
    const uint32_t wait[3] = {500U, 500U, 1000U};
    uint8_t  step     = 0U;
    uint32_t prevTick = HAL_GetTick();

    /* Nạp trạng thái ban đầu: tắt cả 2 LED rồi bật LED1 (PA6) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);

    while (1) {
        if ((HAL_GetTick() - prevTick) >= wait[step]) {
            prevTick += wait[step];       /* Cộng dồn giúp chu kỳ trung bình không bị trôi */
            step = (step + 1U) % 3U;
            /* Tắt cả 2 LED trước, sau đó chỉ bật LED tương ứng ở bước 0 (PA6) hoặc bước 1 (PA7) */
            HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);
            if (step < 2U) {
                HAL_GPIO_WritePin(GPIOA, led[step], GPIO_PIN_RESET);
            }
        }
        /* CPU hoàn toàn rảnh để quét nút nhấn WK_UP (PA0), K0/K1 hoặc xử lý UART ở đây */
    }
}
```

| Tiêu chí | Delay chặn (`HAL_Delay`) | Delay không chặn (`HAL_GetTick`) |
| :--- | :--- | :--- |
| **Cấu trúc mã nguồn** | Rất ngắn, tuyến tính | Cần thêm biến lưu mốc thời gian và trạng thái |
| **Mức chiếm dụng CPU** | 100% trong lúc chờ | CPU rảnh xử lý song song các tác vụ khác |
| **Đáp ứng thời gian thực** | Dễ bỏ sót nút nhấn, sự kiện | Giữ đáp ứng nhanh cho nhiều tác vụ khác chu kỳ |
| **Trường hợp nên dùng** | Khởi tạo thiết bị, trễ rất ngắn | Hệ thống nhiều tác vụ (LED + phím + cảm biến + UART) |

*Bảng 5.9 – So sánh phương pháp Delay chặn và Delay không chặn.*

### 5.5.2 Xây dựng module Soft Timer (`soft_timer.h` / `soft_timer.c`)

Khi số tác vụ độc lập tăng lên, quản lý nhiều biến `prevTick` rời rạc sẽ làm mã rối rắm. Ta đóng gói phép so sánh mốc thời gian thành module **Soft Timer** tái sử dụng. Để dùng được cho cả HAL lẫn bài tập Mức 3 thuần CMSIS, nguồn lấy tick được trừu tượng hóa qua macro `SOFT_TIMER_GET_TICK()`:

```c
/* ==================== FILE: soft_timer.h ==================== */
#ifndef SOFT_TIMER_H
#define SOFT_TIMER_H

#include <stdint.h>

/* Dùng với HAL (mặc định). Với bài tập Mức 3 thuần CMSIS, đổi 2 dòng dưới thành:
 * #include "my_systick.h"
 * #define SOFT_TIMER_GET_TICK()  MySysTick_GetTick()
 */
#include "stm32f4xx_hal.h"
#define SOFT_TIMER_GET_TICK()     HAL_GetTick()

typedef struct {
    uint32_t start_tick;   /* Mốc thời gian bắt đầu (ms) */
    uint32_t period;       /* Chu kỳ cần đợi (ms) */
    uint8_t  enable;       /* 1: Đang chạy, 0: Đang dừng */
    uint8_t  expired;      /* 1: Đã hết hạn, 0: Chưa hết hạn */
} SoftTimer_Type;

void SoftTimer_Start(SoftTimer_Type *timer, uint32_t period);
void SoftTimer_Check(SoftTimer_Type *timer);
void SoftTimer_Restart(SoftTimer_Type *timer);
void SoftTimer_Stop(SoftTimer_Type *timer);

#endif /* SOFT_TIMER_H */
```

```c
/* ==================== FILE: soft_timer.c ==================== */
#include "soft_timer.h"

void SoftTimer_Start(SoftTimer_Type *timer, uint32_t period) {
    timer->period     = period;
    timer->start_tick = SOFT_TIMER_GET_TICK();
    timer->enable     = 1U;
    timer->expired    = 0U;
}

void SoftTimer_Check(SoftTimer_Type *timer) {
    if (timer->enable == 0U || timer->expired == 1U) {
        return;
    }
    if ((SOFT_TIMER_GET_TICK() - timer->start_tick) >= timer->period) {
        timer->expired = 1U;
    }
}

void SoftTimer_Restart(SoftTimer_Type *timer) {
    uint32_t now = SOFT_TIMER_GET_TICK();
    timer->start_tick += timer->period;   /* Cộng dồn mốc chuẩn để chu kỳ trung bình không trôi */
    if ((now - timer->start_tick) >= timer->period) {
        timer->start_tick = now;          /* Đồng bộ lại nếu vòng lặp chính bị trễ quá nhiều chu kỳ */
    }
    timer->expired = 0U;
}

void SoftTimer_Stop(SoftTimer_Type *timer) {
    timer->enable = 0U;
}
```

### 5.5.3 Bộ điều phối tác vụ hợp tác *(Nội dung mở rộng – Cooperative Task Scheduler)*

Trong học phần cơ sở, **Soft Timer (Mục 5.5.2)** là kiến thức bắt buộc; phần **Bộ điều phối tác vụ hợp tác** dưới đây thuộc tầng mở rộng nhằm nối kết giữa vòng lặp `while (1)` với tư duy đa nhiệm. Kết hợp `SoftTimer_Type` với **con trỏ hàm (`void (*Task_Handler)(void)`)** vào một mảng tác vụ, ta quản lý nhiều tác vụ định kỳ gọn gàng trên cùng một luồng thực thi:

```c
typedef struct {
    SoftTimer_Type timer;          /* Bộ định thời mềm của từng tác vụ */
    void (*Task_Handler)(void);    /* Con trỏ hàm tới hàm xử lý tác vụ */
} Task_Multi_Type;

void Task_BlinkLED1(void) { HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); } /* Chớp LED1 mỗi 500 ms */
void Task_BlinkLED2(void) { HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7); } /* Chớp LED2 mỗi 1000 ms */
void Task_ScanButton(void) { /* Đọc & chống dội nút WK_UP (PA0) hoặc K1 (PE3) mỗi 20 ms */ }

#define TOTAL_TASKS 3
static Task_Multi_Type My_Tasks[TOTAL_TASKS];

void Task_System_Init(void) {
    SoftTimer_Start(&My_Tasks[0].timer, 500U);  My_Tasks[0].Task_Handler = Task_BlinkLED1;
    SoftTimer_Start(&My_Tasks[1].timer, 1000U); My_Tasks[1].Task_Handler = Task_BlinkLED2;
    SoftTimer_Start(&My_Tasks[2].timer, 20U);   My_Tasks[2].Task_Handler = Task_ScanButton;
}

void Task_Scheduler_Run(void) {
    for (int i = 0; i < TOTAL_TASKS; i++) {
        SoftTimer_Check(&My_Tasks[i].timer);
        if (My_Tasks[i].timer.expired && My_Tasks[i].Task_Handler != NULL) {
            SoftTimer_Restart(&My_Tasks[i].timer);  /* Cập nhật mốc chuẩn trước khi chạy tác vụ */
            My_Tasks[i].Task_Handler();
        }
    }
}
```

> [!NOTE] **Phân biệt Soft Timer – Cooperative Scheduler – RTOS và 4 tình huống biên cần lưu ý:**
> - **Phân biệt 3 cấp độ:** *Soft Timer* chỉ quản lý từng bộ định thời độc lập; *Cooperative Scheduler* gom nhiều Soft Timer kèm con trỏ hàm thành bảng tác vụ chạy tuần tự trên **một Stack duy nhất** (tác vụ tự nhường CPU khi hàm kết thúc); còn *RTOS* (như FreeRTOS) cấp Stack riêng và có thể **cắt ngang (Preemptive)** tác vụ đang chạy theo độ ưu tiên.
> - **Bốn tình huống biên khi vận hành thực tế:**
>   1. *Hai tác vụ hết hạn cùng một mốc tick:* Scheduler chạy tuần tự theo thứ tự chỉ số mảng `i = 0, 1, 2...`; tác vụ đứng sau sẽ bị trễ đúng bằng thời gian thực thi của tác vụ đứng trước.
>   2. *Một tác vụ chạy quá lâu:* Do không có cơ chế ngắt chiếm quyền (non-preemptive), một hàm chứa `HAL_Delay()` dài sẽ làm trễ toàn bộ các tác vụ còn lại.
>   3. *Trễ vượt nhiều chu kỳ:* Trong `SoftTimer_Restart()`, điều kiện `if ((now - timer->start_tick) >= timer->period)` tự đồng bộ lại `start_tick = now` để tránh hiện tượng chạy bù dồn liên tiếp.
>   4. *Tràn bộ đếm 32-bit sau 49,7 ngày:* Phép trừ không dấu `(now - start_tick)` vẫn bảo đảm chính xác qua điểm tràn `0xFFFFFFFF → 0x00000000`, với điều kiện chu kỳ `period < 2^31 ms` (khoảng `24,8` ngày).

---

## 5.6 Tổng kết chương, Câu hỏi vấn đáp và Bài tập phân tầng

### 5.6.1 Tóm tắt kiến thức cốt lõi

1. **Kiến trúc 5 khối ①–⑤:** SysTick là bộ đếm lùi 24-bit tự động nạp lại trong lõi Cortex-M4 (vùng SCS `0xE000 E010` – `0xE000 E01C`), chọn nguồn `HCLK` (≤ `168 MHz`) hoặc `HCLK/8` (≤ `21 MHz`), chu kỳ `T = (LOAD + 1) / F_SysTick`.
2. **Bốn thanh ghi CMSIS:** `CTRL` (`ENABLE`, `TICKINT`, `CLKSOURCE`, `COUNTFLAG` tự xóa khi đọc), `LOAD` (tối đa `0xFFFFFF`), `VAL` (ghi bất kỳ xóa về `0` và xóa cờ), `CALIB` (hiệu chuẩn `10 ms` chỉ đọc).
3. **Ba mức triển khai đồng nhất:** Đối chiếu trực tiếp từ thanh ghi CMSIS (`Polling`, `Interrupt`, `SysTick_Config()`, thư viện `my_systick.h/.c`) sang lớp bọc **STM32Cube HAL** (`HAL_InitTick`, `HAL_IncTick`, `HAL_GetTick`, `HAL_Delay`).
4. **Kiểm chứng trên Debugger:** Thực hiện đủ 4 bài khảo sát Bare-metal (`Q5.1–Q5.4`) và kiểm chứng HAL ở `168 MHz` (`LOAD = 0x2903F`, `CTRL = 0x07`, `SHPR[11] = 0xF0`, `uwTick` tăng đều `1 ms`).
5. **Phòng tránh lỗi thường gặp:** Không gọi `HAL_Delay()` trong ISR; dùng phép trừ không dấu `(HAL_GetTick() - start) >= period` tránh lỗi tràn 32-bit; gọi `HAL_SuspendTick()` trước khi ngủ; chuyển Timebase sang `TIM6/7` khi chạy FreeRTOS.
6. **Tư duy không chặn và tách module:** Dùng `Soft Timer` (tách rời nguồn tick qua `SOFT_TIMER_GET_TICK()`) và `Task Scheduler` với con trỏ hàm để điều khiển nhiều ngoại vi song song.

### 5.6.2 Câu hỏi ôn tập và vấn đáp chấm bài

1. **Câu 1 (Tính toán thanh ghi):** Với `HCLK = 168 MHz` và `CLKSOURCE = 0`, hãy tính giá trị nạp `SysTick->LOAD` để tạo ngắt chu kỳ `10 ms`. Giá trị này có vượt giới hạn 24-bit không?
2. **Câu 2 (Cơ chế cờ phần cứng):** Cờ `COUNTFLAG` (Bit 16 của `SysTick->CTRL`) được xóa bằng những cách nào? Giải thích vì sao vòng lặp `while (!(SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk));` không cần thêm lệnh xóa cờ thủ công.
3. **Câu 3 (Vấn đáp HAL ↔ Debugger):** Trong `main()` do CubeMX sinh ra, `HAL_Init()` chạy **trước** `SystemClock_Config()`. Giải thích vì sao khi đặt Breakpoint ở `HAL_InitTick()` ta thấy hàm chạy **2 lần** với hai giá trị `SysTick->LOAD` khác nhau (`15 999` rồi `167 999`).
4. **Câu 4 (Chẩn đoán Deadlock):** Vì sao gọi `HAL_Delay(100)` bên trong hàm ngắt nút nhấn `EXTI0_IRQHandler()` thường làm chip treo cứng? Nêu 2 cách khắc phục và chỉ rõ cách nào được khuyến nghị.
5. **Câu 5 (An toàn tràn số):** Biến `uwTick` kiểu `uint32_t` tràn sau bao lâu (với nhịp `1 ms`)? Giả sử `start = 0xFFFFFFFAU` và hiện tại `HAL_GetTick() = 0x00000004U`, biểu thức `(HAL_GetTick() - start)` cho kết quả bao nhiêu?
6. **Câu 6 (Thiết kế module):** Hãy đề xuất cách mở rộng `SoftTimer_Type` (Mục 5.5.2) để hỗ trợ cả hai chế độ `One-Shot` (chạy 1 lần rồi dừng) và `Auto-Reload` (tự lặp lại).

> [!TIP] **Gợi ý trả lời nhanh (dùng đối chiếu khi tự học và vấn đáp):**
> 1. `CLKSOURCE = 0` → `F_SysTick = 168 MHz / 8 = 21 MHz`. Với `T = 0,01 s`: `LOAD = 0,01 × 21 000 000 - 1 = 209 999` (`0x03344F`), nhỏ hơn nhiều so với giới hạn 24-bit `16 777 215` (`0xFFFFFF`).
> 2. `COUNTFLAG` tự xóa khi (a) CPU **đọc** `SysTick->CTRL` hoặc (b) ghi bất kỳ giá trị nào vào `SysTick->VAL`. Vòng `while` tự đọc `SysTick->CTRL` ở điều kiện kiểm tra nên ngay khi thoát vòng lặp, cờ đã tự về `0`.
> 3. Lần 1 trong `HAL_Init()`, chip còn chạy `HSI = 16 MHz` nên nạp `LOAD = 15 999`. Lần 2 trong `HAL_RCC_ClockConfig()` sau khi chuyển sang PLL `168 MHz`, HAL cập nhật `SystemCoreClock` và gọi lại `HAL_InitTick()` để nạp `LOAD = 167 999`.
> 4. Mặc định SysTick ưu tiên thấp nhất (`15`), không thể chen vào khi CPU đang ở trong ISR ngoại vi có ưu tiên cao hơn nên `uwTick` ngừng tăng → `HAL_Delay()` chờ vô hạn. Cách khuyến nghị: chỉ bật cờ trong ISR và xử lý trễ ở `main()`; cách 2 (ít khuyến nghị): nâng mức ưu tiên `SysTick_IRQn` cao hơn ngắt đó.
> 5. Tràn sau `2³² ms ≈ 49,7 ngày`. Phép trừ không dấu 32-bit: `0x00000004U - 0xFFFFFFFAU = 0x0000000AU = 10 ms` (chính xác).
> 6. Thêm trường `uint8_t mode` (`ONE_SHOT` / `AUTO_RELOAD`) vào `SoftTimer_Type`; trong `SoftTimer_Check()`, khi hết hạn nếu `mode == ONE_SHOT` thì đặt `timer->enable = 0U`.

### 5.6.3 Bài tập thực hành phân tầng 3 mức

1. **Mức 1 – Triển khai nhanh bằng HAL (Cơ bản):**
   Dùng STM32CubeMX + HAL cấu hình hệ thống chạy `168 MHz` và dùng `HAL_GetTick()` (không dùng `HAL_Delay()`). Điều khiển song song LED1 (`PA6`, Active-Low) đảo mỗi `300 ms` và LED2 (`PA7`, Active-Low) đảo mỗi `700 ms`. Nhấn nút `K1` (`PE3`, Active-Low, chống dội `20 ms`) sẽ tạm dừng hoặc chạy tiếp LED2.
   - *Tiêu chí kiểm chứng:* Nhấn `K1` phản hồi tức thời không bị trễ theo chu kỳ LED; hai LED giữ đúng chu kỳ độc lập.

2. **Mức 2 – Đối chiếu Bare-metal / HAL và Thanh ghi trên Debugger (Kiểm chứng vấn đáp):**
   - Hoàn thành đủ 4 bài khảo sát Bare-metal **`Q5.1–Q5.4`** ở Bảng 5.5 (Mục 5.2.4).
   - Trên dự án Mức 1 (HAL), chạy Debug trên *System Viewer / SFRs* để ghi bảng giá trị `SysTick->CTRL`, `LOAD`, `VAL`, `SCB->SHPR[11]` và `uwTick` tại 2 thời điểm: sau `HAL_Init()` và sau `SystemClock_Config()`. Giải thích ý nghĩa từng bit bằng `1` trong `CTRL` và lý do `SHPR[11] = 0xF0`.

3. **Mức 3 – Tự phát triển thư viện mức CMSIS (Nâng cao – Phân loại):**
   Không dùng `HAL_Delay()` hay `HAL_GetTick()`. Hãy xây dựng cặp tệp `my_timer.h` / `my_timer.c` kết hợp Mục 5.2.3 và Mục 5.5.2 (đổi `SOFT_TIMER_GET_TICK()` sang `MySysTick_GetTick()`), bổ sung 2 chế độ `One-Shot` và `Auto-Reload`. Viết ứng dụng trên Kit F4VE: nhấn `WK_UP` (`PA0`, Active-High) bật LED1 (`PA6`) sáng đúng `3 s` rồi tự tắt (`One-Shot`), trong khi LED2 (`PA7`) nhấp nháy liên tục mỗi `500 ms` (`Auto-Reload`).
   - *Tiêu chí kiểm chứng:* Biên dịch sạch không gọi hàm định thời HAL nào; chứng minh kết quả trên Debugger và Kit F4VE.

### 5.6.4 Tài liệu tham khảo

1. STMicroelectronics, *PM0214 Programming Manual: STM32 Cortex-M4 MCUs and MPUs programming manual*, Section 4.5 (SysTick timer, STK).
2. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 7 (RCC for STM32F405xx/07xx – Figure 21: Clock tree, trang 218).
3. ARM Limited, *Cortex-M4 Devices Generic User Guide (ARM DUI 0553A)*, Section 4.4 (System timer, SysTick).
4. Sơ đồ nguyên lý phần cứng Kit STM32F407VET6 (F4VE): LED1 (`D1 – PA6`), LED2 (`D3 – PA7`) Active-Low; nút `WK_UP` (`PA0`) Active-High; nút `K0` (`PE4`), `K1` (`PE3`) Active-Low.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[Lab 05A: Delay chính xác dùng SysTick Bare-metal và HAL](../Thuc_Hanh/Lab_05A_Delay_Chinh_Xac_Dung_SysTick_Bare_Metal_Va_HAL.md)** để so sánh cấu hình thanh ghi CMSIS với HAL và đo chu kỳ trên Logic Analyzer.
> - Xem **[Lab 05B: Non-blocking Soft Timer và Đa nhiệm](../Thuc_Hanh/Lab_05B_Non_Blocking_Soft_Timer_Va_Da_Nhiem.md)** để thực hành xây dựng bộ định thời mềm không chặn và điều phối nhiều tác vụ song song trên Kit F4VE.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI →](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_05 #systick #cmsis #hal_tick #soft_timer #debugger
