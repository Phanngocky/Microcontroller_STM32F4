> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 04 - Cổng vào ra đa năng GPIO và Điều khiển cơ bản|← Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 06 - Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI|Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI →]]

---

# Chương 5: Bộ định thời System Tick Timer (SysTick)

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này trình bày cách xây dựng và quản lý một trục thời gian chuẩn cho hệ thống nhúng dựa trên bộ định thời lõi 24-bit **SysTick** của ARM Cortex-M4. Nội dung được tổ chức theo ba tầng kiến thức rõ ràng: **Tầng 1 (Bắt buộc)** gồm kiến trúc 5 khối **①–⑤**, 4 thanh ghi CMSIS (`CTRL`, `LOAD`, `VAL`, `CALIB`), công thức tính `LOAD` kèm kiểm tra giới hạn 24-bit, phân biệt SysTick với Timer ngoại vi và lập trình Polling/Interrupt mức CMSIS; **Tầng 2 (Vận dụng)** gồm cơ chế **HAL Time-Base**, `HAL_GetTick()`, `HAL_Delay()`, khảo sát Debugger (`Q5.1–Q5.9`), an toàn tràn 32-bit và định thời không chặn (**Non-Blocking**); **Tầng 3 (Mở rộng)** gồm module **Soft Timer** (`One-Shot` và `Auto-Reload`) cùng **Cooperative Scheduler** trên Kit F4VE.

> [!NOTE] **Mục tiêu học tập và phân tầng kiến thức**
> Sau khi hoàn thành chương này, sinh viên có thể:
> - **Tầng 1 – Kiến thức bắt buộc *(Hiểu phần cứng và lập trình CMSIS)*:**
>   1. Phân biệt rõ **SysTick** (bộ định thời tích hợp trong lõi Cortex-M4) với **Timer ngoại vi** (`TIMx`), giải thích kiến trúc 5 khối **①–⑤** và phân biệt 3 sự kiện: dựng cờ `COUNTFLAG`, phát yêu cầu ngoại lệ và CPU thực thi `SysTick_Handler()`.
>   2. Giải thích chức năng và quyền truy cập từng bit của 4 thanh ghi `CTRL`, `LOAD`, `VAL`, `CALIB` tại vùng địa chỉ SCS (`0xE000 E010` – `0xE000 E01C`), đặc biệt hiệu ứng tự xóa `COUNTFLAG` khi đọc `CTRL`.
>   3. Tính giá trị `LOAD` theo `T = (LOAD + 1) / F_SysTick`, kiểm tra điều kiện nguyên và giới hạn 24-bit (`1 ≤ N ≤ 2²⁴`), đồng thời viết được chương trình SysTick Polling, Interrupt và thư viện `my_systick.h/.c` ở mức CMSIS.
> - **Tầng 2 – Kiến thức vận dụng *(HAL Time-Base, Debugger và Non-Blocking)*:**
>   4. Giải thích luồng khởi tạo và vận hành của **HAL Time-Base**, sử dụng đúng `HAL_GetTick()` / `HAL_Delay()`, nhận diện và xử lý các lỗi thường gặp (Deadlock do ưu tiên ngắt, tràn biến `uint32_t`, mất `HAL_IncTick()`).
>   5. Sử dụng Debugger (*System Viewer / SFRs*, *Watch / Live Expressions*) kiểm chứng giá trị thanh ghi, biến `g_msTick` / `uwTick` và giải thích được ảnh hưởng của Breakpoint hay thao tác đọc thanh ghi lên trạng thái phần cứng.
>   6. Phân biệt **Blocking** và **Non-Blocking**, thiết kế chương trình điều khiển đồng thời ít nhất hai tác vụ độc lập bằng máy trạng thái `switch-case` và phép trừ không dấu an toàn qua điểm tràn 32-bit.
> - **Tầng 3 – Kiến thức mở rộng *(Định thời nhiều tác vụ chưa cần RTOS)*:**
>   7. Đóng gói và vận dụng module **Soft Timer** hỗ trợ hai chế độ `One-Shot` và `Auto-Reload` (có kiểm tra tham số và chống trôi chu kỳ), đồng thời hiểu nguyên lý hoạt động và giới hạn của **Cooperative Scheduler**.

> [!NOTE] **Kiến thức cần có**
> - Chương 2: Hệ thống xung nhịp RCC, PLL, `HCLK = 168 MHz` và nhánh cấp xung tới lõi Cortex-M4.
> - Chương 3: Con trỏ, ánh xạ cấu trúc thanh ghi CMSIS, từ khóa `volatile`, phạm vi biến `static` và tổ chức module `.h/.c`.
> - Chương 4: Cấu hình GPIO ngõ ra Push-Pull, quy ước Active-Low cho LED1 (`PA6` – D1), LED2 (`PA7` – D3), nút `K1` (`PE3`), `K0` (`PE4`) và Active-High cho `WK_UP` (`PA0`) trên Kit F4VE.
> - Chương 6 sẽ phân tích chuyên sâu về NVIC và quản lý ưu tiên ngắt; Chương 7 sẽ đi sâu vào Timer ngoại vi (`TIMx`).

---

> [!NOTE] **Kiến thức tiên quyết và liên kết chương (Buổi 07):**
> - **Kế thừa từ Chương 02–04:** Tần số hệ thống `HCLK = 168 MHz` (Chương 02), từ khóa `volatile` cho biến dùng chung với ngắt (Chương 03) và điều khiển LED/nút nhấn GPIO (Chương 04).
> - **Câu hỏi trung tâm:** *Làm thế nào tạo ra cơ sở thời gian chính xác cho chương trình mà không chặn CPU?* Lưu ý phân biệt rõ **SysTick** (Timer lõi Cortex-M), **Timer ngoại vi** (Chương 07) và **Soft Timer** (cơ chế phần mềm, không phải Timer phần cứng hay RTOS).
> - **Chuẩn bị cho chương sau:** Cơ sở thời gian `HAL_GetTick()` và tư duy *Non-Blocking* của chương này được dùng ngay ở Chương 06 để chống dội nút nhấn trong mô hình xử lý sự kiện bằng ngắt.

## 5.1 Kiến trúc phần cứng và hệ thống thanh ghi SysTick

### 5.1.1 Tổng quan và nguyên lý hoạt động của SysTick

Mọi lõi vi xử lý ARM Cortex-M đều tích hợp sẵn bộ định thời hệ thống **System Tick Timer (SysTick)**. Khối này nằm trực tiếp bên trong lõi xử lý và kết nối thẳng vào bộ quản lý ngắt **NVIC** để phát sinh ngoại lệ hệ thống **Exception #15** (`SysTick_IRQn = -1`). Điểm quan trọng cần nắm ngay từ đầu là **SysTick không phải là một Timer ngoại vi của STM32F407**. Khác với các Timer ngoại vi (`TIM1`, `TIM2`,...) nằm trên bus APB và thay đổi theo từng dòng vi điều khiển, SysTick có bản đồ thanh ghi đồng nhất trên mọi vi điều khiển Cortex-M, nhờ đó rất thích hợp để tạo trục thời gian (tick) cho thư viện nền như STM32Cube HAL hoặc nhân RTOS.

<div align="center">

![Vị trí bộ định thời SysTick tích hợp trong lõi ARM Cortex-M4 kết nối trực tiếp NVIC](../images/ch05/fig_05_1_systick_in_cortex_m4.png)

*Hình 5.1 – Vị trí của bộ định thời SysTick tích hợp trực tiếp bên trong lõi ARM Cortex-M4 và kết nối tới NVIC (Phỏng theo kiến trúc ARM Cortex-M4 / ST PM0214).*

</div>

Về bản chất phần cứng, SysTick là một **bộ đếm lùi 24-bit có khả năng tự động nạp lại (24-bit Auto-Reload Down Counter)**, hoạt động với nguồn xung `HCLK` hoặc `HCLK/8` trên STM32F407. Để thuận tiện đối chiếu giữa phần cứng, thanh ghi và mã nguồn xuyên suốt cả chương, cấu trúc của SysTick được phân tách thành 5 khối chức năng **①–⑤** như trên Hình 5.2:

<div align="center">

![Sơ đồ khối kiến trúc và luồng tín hiệu của bộ định thời SysTick với 5 khối đánh số 1 đến 5](../images/ch05/fig_05_2_systick_block_diagram.png)

*Hình 5.2 – Sơ đồ phân khối chức năng **①–⑤** và luồng tín hiệu của bộ định thời SysTick trên STM32F407 (Phỏng theo ST PM0214, Mục 4.5 và ARM DUI 0553A, Mục 4.4).*

</div>

> [!NOTE] **Lưu ý về cách phân chia 5 khối trên Hình 5.2:**
> Các khối **③** (`SysTick->LOAD`) và **④** (`SysTick->VAL`) là các thanh ghi cấu hình và trạng thái gắn trực tiếp với hoạt động của bộ đếm **②**; cách phân chia 5 khối nhằm phục vụ việc đối chiếu chức năng với thanh ghi và API, không có nghĩa là năm mạch phần cứng độc lập hoàn toàn. Ngoài 5 khối trên, thanh ghi chỉ đọc `SysTick->CALIB` (Hình 5.4) cung cấp thông số hiệu chuẩn tham chiếu `10 ms`.

#### 1. Vai trò của 5 khối chức năng trên Hình 5.2

1. **Khối ① – Khối lựa chọn nguồn clock (`MUX`):** Chọn nguồn xung nhịp cấp cho bộ đếm thông qua bit `CTRL.CLKSOURCE` (Bit 2). Khi `CLKSOURCE = 1`, khối chọn xung lõi **Processor Clock (`HCLK`, tối đa `168 MHz`)**. Khi `CLKSOURCE = 0`, khối chọn xung tham chiếu **Reference Clock (`HCLK/8`, tối đa `21 MHz`)**.
2. **Khối ② – Bộ đếm lùi 24-bit:** Thực hiện phép đếm lùi `1` đơn vị sau mỗi xung clock hợp lệ khi `CTRL.ENABLE = 1` và tự động nạp lại giá trị đầu chu kỳ khi hoàn tất chu kỳ đếm.
3. **Khối ③ – Thanh ghi giá trị nạp lại (`SysTick->LOAD`, 24-bit):** Lưu giá trị `RELOAD [23:0]` trong dải `0` đến `16 777 215` (`0x00FF FFFF`) để bộ đếm **②** nạp lại ở mỗi chu kỳ mới.
4. **Khối ④ – Thanh ghi giá trị đếm hiện tại (`SysTick->VAL`, 24-bit):** Cho phép quan sát giá trị đếm tức thời `CURRENT [23:0]` hoặc xóa trạng thái bộ đếm (ghi bất kỳ giá trị nào đều xóa `VAL` về `0` và xóa `COUNTFLAG`).
5. **Khối ⑤ – Khối điều khiển, trạng thái và yêu cầu ngắt (`SysTick->CTRL`):** Chứa các bit điều khiển (`ENABLE`, `TICKINT`, `CLKSOURCE`), cờ trạng thái (`COUNTFLAG`) và đường kết nối gửi yêu cầu ngoại lệ **Exception #15** tới **NVIC**.

#### 2. Trình tự vận hành và phân biệt 3 sự kiện cuối chu kỳ

Khi khởi tạo và vận hành SysTick, cần hiểu chặt chẽ trình tự thao tác phần mềm và phản ứng phần cứng (không giả định rằng vừa bật `ENABLE` là phần mềm lập tức đọc thấy `VAL == LOAD`):

1. Phần mềm tắt hoặc bảo đảm cấu hình an toàn, sau đó ghi giá trị mốc chu kỳ vào thanh ghi `SysTick->LOAD` (Khối ③).
2. Phần mềm ghi một giá trị bất kỳ (thường ghi `0U`) vào `SysTick->VAL` (Khối ④) để xóa giá trị đếm hiện tại về `0` và xóa cờ `COUNTFLAG`.
3. Phần mềm chọn nguồn xung (`CLKSOURCE`), bật hoặc tắt ngắt (`TICKINT`) và đặt `ENABLE = 1` (Khối ①, ②, ⑤). Khi được cho phép hoạt động, bộ đếm vận hành theo cơ chế tự nạp lại và đếm lùi tuần hoàn của phần cứng.
4. Khi bộ đếm đạt điều kiện kết thúc chu kỳ (chuyển `1 → 0`), phần cứng dựng cờ `COUNTFLAG = 1` (Khối ⑤).
5. Nếu `TICKINT = 1`, phần cứng đồng thời phát sinh **yêu cầu ngoại lệ SysTick (`Exception #15`)** tới NVIC. Ở xung nhịp kế tiếp, bộ đếm tự nạp lại giá trị `LOAD` để bắt đầu chu kỳ mới (vì vậy một chu kỳ hoàn chỉnh gồm đúng `LOAD + 1` xung nhịp).

> [!IMPORTANT] **Phân biệt rõ 3 sự kiện có liên quan nhưng không đồng nhất:**
> 1. **Thời điểm dựng cờ `COUNTFLAG`:** Xảy ra ngay tại phần cứng khi bộ đếm kết thúc chu kỳ (`1 → 0`).
> 2. **Thời điểm phát sinh yêu cầu ngoại lệ:** Xảy ra đồng thời với việc kết thúc chu kỳ nếu `TICKINT = 1`.
> 3. **Thời điểm CPU thực thi `SysTick_Handler()`:** Xảy ra **sau một độ trễ `Δt`**, phụ thuộc vào trạng thái hiện tại của CPU (lệnh đang thực thi, trạng thái cấm ngắt `PRIMASK`), mức ưu tiên của SysTick và các ngắt có ưu tiên cao hơn đang được phục vụ.

Mối quan hệ thời gian giữa giá trị đếm `SysTick->VAL`, cờ `COUNTFLAG` và thời điểm CPU vào thực thi `SysTick_Handler()` được minh họa trên Hình 5.3:

<div align="center">

![Giản đồ thời gian 3 đường tín hiệu SysTick VAL, cờ COUNTFLAG và thời điểm CPU chạy SysTick Handler](../images/ch05/fig_05_5_systick_counting_timing.png)

*Hình 5.3 – Giản đồ thời gian minh họa quan hệ giữa bộ đếm `SysTick->VAL`, cờ `COUNTFLAG`, yêu cầu ngoại lệ và thời điểm CPU thực thi `SysTick_Handler()` sau độ trễ `Δt` (Phỏng theo ST PM0214, Mục 4.5).*

</div>

### 5.1.2 Bản đồ bộ nhớ và các thanh ghi SysTick

Do thuộc lõi Cortex-M4, bốn thanh ghi của SysTick nằm trong vùng **System Control Space (SCS)**, bắt đầu từ địa chỉ cơ sở `SysTick_BASE = 0xE000 E010`. Tham chiếu chính thức nằm trong **ST PM0214 (Mục 4.5)** và **ARM DUI 0553A (Mục 4.4)**. Bản đồ 32-bit được trình bày trên Hình 5.4 và Bảng 5.1:

<div align="center">

![Bản đồ 4 thanh ghi 32-bit CTRL, LOAD, VAL, CALIB của bộ định thời SysTick](../images/ch05/fig_05_3_systick_register_map.png)

*Hình 5.4 – Bản đồ 4 thanh ghi 32-bit (`CTRL`, `LOAD`, `VAL`, `CALIB`) của SysTick tại vùng địa chỉ SCS (Phỏng theo ST PM0214, Mục 4.5.6).*

</div>

| Offset | Địa chỉ vật lý | Thành viên CMSIS-Core | Tên trong ST PM0214 / ARM DUI 0553A | Khối (Hình 5.2) | Chức năng chính |
| :-: | :-: | :-: | :--- | :-: | :--- |
| `+0x00` | `0xE000 E010` | `SysTick->CTRL` | `STK_CTRL` / `SYST_CSR` | **①, ②, ⑤** | Điều khiển hoạt động, chọn clock, bật ngắt và cờ trạng thái `COUNTFLAG` |
| `+0x04` | `0xE000 E014` | `SysTick->LOAD` | `STK_LOAD` / `SYST_RVR` | **③** | Giá trị nạp lại 24-bit `[23:0]` |
| `+0x08` | `0xE000 E018` | `SysTick->VAL` | `STK_VAL` / `SYST_CVR` | **④** | Giá trị đếm tức thời `[23:0]` (ghi bất kỳ xóa về `0`) |
| `+0x0C` | `0xE000 E01C` | `SysTick->CALIB` | `STK_CALIB` / `SYST_CALIB` | *Ngoài ①–⑤* | Thông tin hiệu chuẩn `10 ms` (chỉ đọc) |

*Bảng 5.1 – Bản đồ 4 thanh ghi SysTick trong vùng địa chỉ SCS (`0xE000 E010` – `0xE000 E01C`).*

> [!NOTE] **Thống nhất cách gọi tên thanh ghi giữa CMSIS, ST và ARM:**
> Các ký hiệu `CTRL`, `LOAD`, `VAL`, `CALIB` là **tên thành viên cấu trúc `SysTick_Type` của chuẩn CMSIS-Core** (`core_cm4.h`). Các ký hiệu `STK_CTRL`, `STK_LOAD`, `STK_VAL`, `STK_CALIB` (trong ST PM0214) và `SYST_CSR`, `SYST_RVR`, `SYST_CVR`, `SYST_CALIB` (trong ARM DUI 0553A) chỉ là tên gọi khác nhau trong tài liệu kiến trúc cho **cùng bốn thanh ghi vật lý** tại địa chỉ `0xE000 E010` – `0xE000 E01C`, không phải các thanh ghi tách biệt.

Bảng 5.2 đối chiếu trực tiếp 5 khối **①–⑤** trên Hình 5.2 với bit thanh ghi, thao tác CMSIS và hàm STM32Cube HAL tương ứng:

| Khối (Hình 5.2) | Tên theo kiến trúc (PM0214 / DUI 0553A) | Thanh ghi và bit điều khiển | Thao tác / Hàm CMSIS | Hàm STM32Cube HAL tương ứng |
| :---: | :--- | :--- | :--- | :--- |
| **① Chọn nguồn clock** | Clock source (`HCLK` / `HCLK/8`) | `CTRL.CLKSOURCE` (Bit 2): `1` = `HCLK`, `0` = `HCLK/8` | `SysTick->CTRL \|= SysTick_CTRL_CLKSOURCE_Msk` | `HAL_SYSTICK_CLKSourceConfig()` |
| **② Bộ đếm lùi 24-bit** | 24-bit down counter | `CTRL.ENABLE` (Bit 0) | `SysTick->CTRL \|= SysTick_CTRL_ENABLE_Msk` | `HAL_SYSTICK_Config()` (tự bật `ENABLE`) |
| **③ Giá trị nạp lại** | Reload value (`STK_LOAD` / `SYST_RVR`) | `LOAD[23:0]` (`0` đến `0xFFFFFF`) | `SysTick->LOAD = ticks - 1U` | `HAL_SYSTICK_Config(ticks)` |
| **④ Giá trị đếm hiện tại** | Current value (`STK_VAL` / `SYST_CVR`) | `VAL[23:0]` (ghi bất kỳ xóa về `0` và xóa cờ) | `SysTick->VAL = 0U` / đọc `SysTick->VAL` | Không có hàm bọc riêng; đọc trực tiếp `SysTick->VAL` |
| **⑤ Điều khiển & yêu cầu ngắt** | Control, status & SysTick exception | `CTRL.TICKINT` (Bit 1), `CTRL.COUNTFLAG` (Bit 16) | `SysTick_Config()`, `SysTick_Handler()`, `SysTick_IRQn` | `HAL_InitTick()`, `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()` |

*Bảng 5.2 – Đối chiếu 5 khối chức năng SysTick (**①–⑤**) với thanh ghi phần cứng, CMSIS và STM32Cube HAL.*

Theo nguyên lý ánh xạ `struct` ở Chương 3, tệp `core_cm4.h` của CMSIS-Core định nghĩa sẵn cấu trúc `SysTick_Type` và con trỏ `SysTick`:

```c
#define SCS_BASE     (0xE000E000UL)                  /* Địa chỉ gốc System Control Space */
#define SysTick_BASE (SCS_BASE + 0x0010UL)           /* 0xE000 E010: Địa chỉ cơ sở SysTick */
#define SysTick      ((SysTick_Type *) SysTick_BASE) /* Con trỏ cấu trúc chuẩn CMSIS */

typedef struct {
    __IOM uint32_t CTRL;   /* Offset: 0x00 (R/W) Control and Status Register */
    __IOM uint32_t LOAD;   /* Offset: 0x04 (R/W) Reload Value Register       */
    __IOM uint32_t VAL;    /* Offset: 0x08 (R/W) Current Value Register      */
    __IM  uint32_t CALIB;  /* Offset: 0x0C (R/ ) Calibration Register        */
} SysTick_Type;
```

#### 1. Thanh ghi điều khiển và trạng thái `SysTick->CTRL` (`0xE000 E010`, Khối ①, ②, ⑤)

Cấu trúc 32-bit, trạng thái sau Reset và mặt nạ bit CMSIS của `SysTick->CTRL` được minh họa trên Hình 5.5:

<div align="center">

![Cấu trúc 32-bit thanh ghi điều khiển và trạng thái SysTick CTRL](../images/ch05/fig_05_4_systick_ctrl_register.png)

*Hình 5.5 – Cấu trúc 32-bit, giá trị sau Reset và mặt nạ bit CMSIS của thanh ghi `SysTick->CTRL` (thuộc Khối ①, ②, ⑤; Phỏng theo ST PM0214, Mục 4.5.1).*

</div>

Quyền truy cập và ý nghĩa từng trường bit của 4 thanh ghi SysTick:
- **`CTRL.ENABLE` (Bit 0 – Đọc/Ghi – `SysTick_CTRL_ENABLE_Msk`):** Ghi `1` để cho phép bộ đếm chạy tuần hoàn; ghi `0` để dừng bộ đếm.
- **`CTRL.TICKINT` (Bit 1 – Đọc/Ghi – `SysTick_CTRL_TICKINT_Msk`):** Ghi `0` nếu chỉ thăm dò cờ `COUNTFLAG` (Polling); ghi `1` để phát sinh yêu cầu ngoại lệ `Exception #15` khi bộ đếm kết thúc chu kỳ.
- **`CTRL.CLKSOURCE` (Bit 2 – Đọc/Ghi – `SysTick_CTRL_CLKSOURCE_Msk`):** Ghi `0` chọn `HCLK/8` (tối đa `21 MHz` trên STM32F407); ghi `1` chọn trực tiếp `HCLK` (tối đa `168 MHz`).
- **`CTRL.COUNTFLAG` (Bit 16 – Chỉ đọc – `SysTick_CTRL_COUNTFLAG_Msk`):** Phần cứng đặt lên `1` khi bộ đếm đếm tới `0`. Bit này có cơ chế **tự xóa về `0` khi đọc `SysTick->CTRL`** hoặc khi ghi bất kỳ giá trị nào vào `SysTick->VAL`.
- **`LOAD[23:0]` (`0xE000 E014` – Đọc/Ghi – Khối ③):** Chỉ 24 bit thấp có ý nghĩa (dải `0` đến `0x00FF FFFF = 16 777 215`); các bit `[31:24]` là Reserved.
- **`VAL[23:0]` (`0xE000 E018` – Đọc/Ghi – Khối ④):** Đọc trả về giá trị đếm tức thời `[23:0]`. **Ghi bất kỳ giá trị nào vào `VAL` sẽ xóa bộ đếm về `0` và xóa cờ `COUNTFLAG`** (không nạp giá trị vừa ghi vào bộ đếm).
- **`CALIB` (`0xE000 E01C` – Chỉ đọc):** Chứa thông số hiệu chuẩn mốc `10 ms` gồm `TENMS[23:0]`, `SKEW[30]` và `NOREF[31]`. Trên STM32F407, chương trình thực tế luôn tính `LOAD` trực tiếp từ `SystemCoreClock` (`HCLK`) để khớp đúng cấu hình PLL của dự án.

> [!WARNING] **Hiệu ứng phụ khi quan sát `COUNTFLAG` trên Debugger (Bài học thực hành cốt lõi):**
> Không phải mọi thao tác đọc thanh ghi phần cứng đều vô hại. Do `COUNTFLAG` tự xóa về `0` mỗi khi `SysTick->CTRL` bị đọc, việc mở cửa sổ **System Viewer / SFRs** của IDE để xem thanh ghi SysTick có thể khiến Debugger tự gửi lệnh đọc `CTRL` qua cổng SWD và **vô tình xóa mất cờ `COUNTFLAG`** trước khi mã nguồn kịp kiểm tra (tùy phiên bản IDE và cách Debugger làm mới thanh ghi).
> - **Thí nghiệm kiểm chứng bắt buộc (gắn với Q5.1):** Trong bài Polling, sinh viên chạy hai lượt: (a) đọc `uint32_t ctrl_val = SysTick->CTRL;` lưu vào biến cục bộ rồi quan sát `ctrl_val` trong *Watch* (đóng cửa sổ SFRs); (b) mở đồng thời cửa sổ *System Viewer / SFRs* khi chạy từng bước rồi so sánh giá trị `COUNTFLAG` thu được và giải thích nguyên nhân khác biệt.

### 5.1.3 Cơ sở toán học và tính giá trị `LOAD`

Do bộ đếm đi qua cả giá trị `LOAD` lẫn giá trị `0`, một chu kỳ hoàn chỉnh gồm đúng `N = LOAD + 1` xung nhịp. Gọi `T` là chu kỳ định thời mong muốn (giây) và `F_SysTick` là tần số xung cấp cho SysTick (Hz):

$$
N = T \cdot F_{\text{SysTick}}, \qquad T = \frac{\text{LOAD} + 1}{F_{\text{SysTick}}} \quad \Longleftrightarrow \quad \text{LOAD} = N - 1 = T \cdot F_{\text{SysTick}} - 1
$$

**Điều kiện hợp lệ bắt buộc của thanh ghi 24-bit:**

$$
1 \leq N \leq 2^{24} \quad \Longleftrightarrow \quad 0 \leq \text{LOAD} \leq 2^{24} - 1 = 16\,777\,215\ (\text{0x00FF\,FFFF})
$$

Giá trị `LOAD = N - 1` chỉ hợp lệ khi thỏa mãn đồng thời hai điều kiện: **(1) số xung cần đếm `N` là số nguyên dương** và **(2) `N` không vượt quá `2²⁴ = 16 777 216`**. Nếu chu kỳ mong muốn `T` không tạo ra số xung nguyên `N`, SysTick không thể tạo ra chu kỳ chính xác tuyệt đối chỉ bằng một giá trị `LOAD` cố định (khi đó phải chọn chu kỳ gần nhất hoặc dùng kỹ thuật phân phối sai số; ở mức học phần cơ sở, sinh viên cần nhận biết rõ giới hạn này).

Nguồn tần số `F_SysTick` được lấy từ nhánh *to Cortex System timer* của cây xung nhịp STM32F407 (Hình 5.6): `F_SysTick = HCLK` khi `CLKSOURCE = 1`, hoặc `F_SysTick = HCLK / 8` khi `CLKSOURCE = 0`.

<div align="center">

![Trích sơ đồ cây xung nhịp RM0090 Rev 21 Figure 21 nhánh AHB Prescaler và bộ chia 8 tới Cortex System timer](../images/ch05/fig_05_6_systick_clock_branch.png)

*Hình 5.6 – Nhánh cấp xung nhịp từ `HCLK` và bộ chia `/8` (*to Cortex System timer*) tới SysTick trên STM32F407 (Phỏng theo RM0090 Rev 21, Figure 21 – "Clock tree", trang 218).*

</div>

Bảng 5.3 tổng hợp giá trị `LOAD` cho nhịp chuẩn `1 ms` và chu kỳ cực đại 24-bit ở ba cấu hình phổ biến trên Kit F4VE:

| Nguồn clock của SysTick (Khối ①) | Tần số `F_SysTick` | `LOAD` cho chu kỳ `1 ms` | Chu kỳ tối đa (`2²⁴ / F_SysTick`) |
| :--- | :---: | :---: | :---: |
| HSI mặc định sau Reset (`HCLK = 16 MHz`, `CLKSOURCE = 1`) | `16 MHz` | `15 999` (`0x003E7F`) | ≈ `1,0486 s` |
| PLL chuẩn Kit F4VE (`HCLK = 168 MHz`, `CLKSOURCE = 1`) | `168 MHz` | `167 999` (`0x02903F`) | ≈ `99,86 ms` |
| PLL chia 8 (`HCLK = 168 MHz`, `CLKSOURCE = 0` → `HCLK/8`) | `21 MHz` | `20 999` (`0x005207`) | ≈ `798,92 ms` |

*Bảng 5.3 – Giá trị `LOAD` cho nhịp `1 ms` và chu kỳ cực đại 24-bit trên STM32F407.*

Khi tính toán thiết kế, sinh viên không chỉ thay số vào công thức mà **bắt buộc kiểm tra điều kiện giới hạn 24-bit**, như minh họa qua 5 trường hợp (gồm cả hợp lệ và vượt giới hạn) tại Bảng 5.4:

| STT | Cấu hình nguồn xung | Yêu cầu định thời `T` | Số xung `N = T × F_SysTick` | Đánh giá điều kiện `1 ≤ N ≤ 16 777 216` & Kết quả `LOAD` |
| :-: | :--- | :-: | :-: | :--- |
| 1 | `HCLK = 168 MHz`, `CLKSOURCE = 1` | `1 ms` | `168 000` | **Hợp lệ** → `LOAD = 167 999` (`0x02903F`) |
| 2 | `HCLK = 168 MHz`, `CLKSOURCE = 0` (`HCLK/8 = 21 MHz`) | `10 ms` | `210 000` | **Hợp lệ** → `LOAD = 209 999` (`0x03344F`) |
| 3 | `HCLK = 16 MHz`, `CLKSOURCE = 1` | `100 ms` | `1 600 000` | **Hợp lệ** → `LOAD = 1 599 999` (`0x1869FF`) |
| 4 | `HCLK = 168 MHz`, `CLKSOURCE = 1` | Chu kỳ tối đa | `16 777 216` | **Cực đại** → `LOAD = 16 777 215` (`0xFFFFFF`), `T_max ≈ 99,86 ms` |
| 5 | `HCLK = 168 MHz`, dùng `HCLK` hoặc `HCLK/8` | `1 s` | `168 000 000` (hoặc `21 000 000`) | **Không hợp lệ** (đều vượt `16 777 216`) → Không tạo trực tiếp `1 s` bằng 1 chu kỳ SysTick; phải đếm `1 000` nhịp `1 ms` bằng biến phần mềm |

*Bảng 5.4 – Năm bài toán tính `LOAD` minh họa quy trình kiểm tra giới hạn 24-bit của SysTick.*

### 5.1.4 Phân biệt SysTick, Timer ngoại vi và Soft Timer

Để tránh nhầm lẫn giữa phần cứng lõi, ngoại vi độc lập và cơ chế phần mềm, sinh viên cần phân biệt rạch ròi **ba khái niệm** ở Bảng 5.5:

| Tiêu chí | **SysTick** | **Timer ngoại vi (`TIMx` – Chương 07)** | **Soft Timer (Mục 5.5)** |
| :--- | :--- | :--- | :--- |
| **Bản chất** | Bộ định thời phần cứng **bên trong lõi Cortex-M4** | Bộ định thời phần cứng **độc lập trên bus APB1/APB2** | **Cơ chế phần mềm** dùng chung một mốc thời gian (ví dụ `uwTick`), *không phải Timer phần cứng hay RTOS* |
| **Độ rộng & cấu trúc** | Cố định `24-bit`, chỉ đếm lùi; không có `PSC` | `16-bit` hoặc `32-bit`, có `PSC`, `ARR`, kênh OC/IC/PWM | Mảng cấu trúc `struct` trong SRAM lưu mốc hết hạn |
| **Nguồn clock / nhịp** | `HCLK` (`168 MHz`) hoặc `HCLK/8` | `TIMCLK` (`84 MHz` / `168 MHz`) qua bộ chia `PSC` | Phụ thuộc nhịp tăng của SysTick (`1 ms`) hoặc Timer gốc |
| **Vùng thanh ghi / ngắt** | Lõi SCS (`0xE000 E010`), `Exception #15` | Ngoại vi (`0x4000 0000+`), `IRQn ≥ 0` qua NVIC | Không có thanh ghi phần cứng; kiểm tra trong `while(1)` |
| **Mục đích điển hình** | Tạo trục thời gian hệ thống (`1 ms`), `HAL_GetTick()` | Định thời µs/s chính xác, đếm xung ngoài, PWM, Input Capture | Quản lý nhiều tác vụ định kỳ tốc độ thấp (LED, quét phím, timeout) bằng một nguồn thời gian |

*Bảng 5.5 – Phân biệt ba khái niệm: SysTick (lõi), Timer ngoại vi (`TIMx`) và Soft Timer (phần mềm).*

SysTick rất gọn và hiệu quả để xây dựng trục thời gian hệ thống ở mức mili-giây, nhưng **không thay thế được các Timer ngoại vi** trong các bài toán tạo xung PWM, đo chu kỳ/tần số hay định thời micro-giây chính xác.

---

## 5.2 Lập trình SysTick bằng CMSIS

Để chuyển từ việc hiểu bản đồ thanh ghi sang viết chương trình điều khiển phần cứng thực tế, ta triển khai bài toán tạo nhịp chuẩn `1 ms` theo thứ tự: Polling → Interrupt → đóng gói thư viện `my_systick.h/.c` → kiểm chứng trên Debugger → so sánh hai phương pháp qua cùng một bài toán LED.

### 5.2.1 Cấu hình và sử dụng Polling

Ở chế độ Polling, chương trình đặt `TICKINT = 0` và để CPU liên tục đọc bit `COUNTFLAG` trong `SysTick->CTRL`. Khi bộ đếm kết thúc một chu kỳ `1 ms`, cờ `COUNTFLAG` lên `1` giúp vòng lặp thoát ra đồng thời chính thao tác đọc `SysTick->CTRL` tự xóa cờ về `0` cho vòng lặp kế tiếp:

```c
/* Hàm tạo trễ chặn theo cơ chế Polling dùng trực tiếp thanh ghi CMSIS */
void Delay_ms_Polling(uint32_t ms) {
    SysTick->CTRL = 0U;                              /* Bước 1: Dừng SysTick trước khi cấu hình */
    SysTick->LOAD = (SystemCoreClock / 1000U) - 1U;  /* Bước 2: Nạp mốc 1 ms (167 999 @ 168 MHz) */
    SysTick->VAL  = 0U;                              /* Bước 3: Xóa bộ đếm hiện tại và COUNTFLAG */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_ENABLE_Msk;         /* Bước 4: Chọn HCLK và cho phép đếm (0x05) */

    while (ms > 0U) {                                /* Bước 6: Lặp đủ số mili-giây yêu cầu */
        while ((SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk) == 0U) {
            /* Bước 5: CPU chờ trực tiếp cho tới khi COUNTFLAG = 1 */
        }
        ms--;
    }

    SysTick->CTRL = 0U;                              /* Bước 7: Dừng SysTick sau khi chờ xong */
}
```

Trình tự tác động xuống phần cứng của 7 bước trong hàm `Delay_ms_Polling()` được tổng hợp tại Bảng 5.6:

| Bước | Câu lệnh C (CMSIS) | Khối tác động | Ý nghĩa phần cứng |
| :-: | :--- | :-: | :--- |
| 1 | `SysTick->CTRL = 0U;` | **②, ⑤** | Tắt SysTick để tránh xung đột khi đang thay đổi giá trị nạp |
| 2 | `SysTick->LOAD = (SystemCoreClock / 1000U) - 1U;` | **③** | Nạp số xung cho chu kỳ `1 ms` (`15 999` ở `16 MHz`; `167 999` ở `168 MHz`) |
| 3 | `SysTick->VAL = 0U;` | **④, ⑤** | Xóa bộ đếm tức thời về `0` và xóa sạch cờ `COUNTFLAG` cũ |
| 4 | `SysTick->CTRL = CLKSOURCE \| ENABLE;` | **①, ②, ⑤** | Chọn nguồn `HCLK`, không bật ngắt (`TICKINT = 0`), bắt đầu đếm lùi |
| 5 | `while ((SysTick->CTRL & COUNTFLAG_Msk) == 0U)` | **⑤** | CPU đọc lặp `CTRL` chờ `COUNTFLAG = 1`; thao tác đọc tự xóa cờ |
| 6 | `while (ms > 0U) { ... ms--; }` | *CPU* | Đếm đủ số chu kỳ `1 ms` theo tham số đầu vào |
| 7 | `SysTick->CTRL = 0U;` | **②, ⑤** | Dừng hẳn bộ đếm SysTick khi hoàn tất |

*Bảng 5.6 – Phân tích 7 bước cấu hình và chờ cờ `COUNTFLAG` trong chế độ Polling.*

> [!NOTE] **Bản chất Busy-Wait của chế độ Polling:**
> Cần tránh hiểu nhầm rằng Polling là phương pháp không chiếm CPU. Dù bộ đếm phần cứng SysTick tự giảm độc lập, trong suốt vòng `while` ở Bước 5, **CPU liên tục thực hiện lệnh đọc thanh ghi** và bị giữ kín (cơ chế **Busy-Wait**), không thể giải phóng để thực hiện công việc khác. So sánh cách CPU sử dụng thời gian giữa hai cơ chế:

```c
/* Cách 1: Polling (Busy-Wait) – CPU bị giữ kín trong vòng đọc cờ COUNTFLAG */
while ((SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk) == 0U) {
    /* Không thể xử lý nút nhấn hay truyền dữ liệu tại đây */
}

/* Cách 2: Interrupt – CPU tiếp tục xử lý ứng dụng chính, ISR chỉ cập nhật tick */
while (1) {
    App_Process();   /* Kiểm tra nút nhấn, LED, truyền thông theo mốc thời gian */
}
```

> [!WARNING] **Bốn nguyên tắc giới hạn khi dùng `Delay_ms_Polling()`:**
> 1. **Chỉ sử dụng khi chương trình độc quyền SysTick**, không có module nào khác dùng chung bộ đếm này.
> 2. **Tuyệt đối không gọi trong dự án đang dùng HAL Time-Base dựa trên SysTick** (lệnh `SysTick->CTRL = 0U` sẽ tắt hẳn nguồn nhịp của `HAL_GetTick()`).
> 3. **Không gọi lồng nhau** hoặc gọi từ nhiều thành phần cùng can thiệp `LOAD`, `VAL`, `CTRL`.
> 4. **Không dùng làm cơ chế chờ chính** trong các ứng dụng có nhiều tác vụ cần phản hồi thời gian thực. Ngoài ra, luôn bảo đảm `SystemCoreClock` khớp với tần số thực tế (nếu nạp `167 999` khi chip còn chạy `HSI = 16 MHz`, thời gian chờ sẽ chậm hơn khoảng `10,5` lần).

### 5.2.2 Cấu hình và sử dụng Interrupt

Để giải phóng CPU khỏi vòng lặp chờ cờ, chế độ Interrupt bật bit `TICKINT = 1` (Khối ⑤). Mỗi khi bộ đếm kết thúc chu kỳ (`1 → 0`), phần cứng phát sinh ngoại lệ hệ thống **Exception #15** (`SysTick_IRQn = -1`). Cần nhấn mạnh rằng **SysTick là một System Exception của lõi Cortex-M4**, không phải ngắt ngoại vi GPIO hay Timer thông thường (Chương 6 sẽ phân tích sâu hơn về bảng vector và quản lý ưu tiên NVIC). Chuỗi luồng sự kiện từ phần cứng tới hàm xử lý ngắt và liên kết xuống ngoại vi được minh họa trên Hình 5.7:

<div align="center">

![Luồng phát sinh ngoại lệ SysTick qua NVIC tới SysTick Handler và liên kết thư viện my_systick tới GPIOA BSRR](../images/ch05/fig_05_interrupt_flow_cmsis.png)

*Hình 5.7 – Luồng xử lý sự kiện ngắt SysTick (Phần cứng → `TICKINT` → NVIC → `SysTick_Handler()`) và sự tách biệt vai trò giữa tạo nhịp thời gian (`g_msTick`) với điều khiển LED (`GPIOA->BSRR`).*

</div>

#### 1. Vai trò và quy tắc viết hàm `SysTick_Handler()`

```c
void SysTick_Handler(void) {
    g_msTick++;   /* Chỉ thực hiện tác vụ cực ngắn: tăng trục thời gian 1 ms */
}
```

Khi lập trình hàm phục vụ ngắt này, sinh viên phải ghi nhớ bốn điểm cốt lõi:
- **`SysTick_Handler` là tên hàm cố định theo quy ước của tệp Startup và bảng Vector ngắt** (`startup_stm32f407xx.s`).
- Khi ngoại lệ SysTick được phát sinh và CPU chấp nhận theo quy tắc ưu tiên, phần cứng tự động chuyển điều khiển tới hàm này.
- **Không bao giờ gọi trực tiếp `SysTick_Handler()`** bên trong vòng lặp `main()`.
- **Không đặt xử lý nặng, vòng chờ dài hay lệnh chờ chặn** bên trong `SysTick_Handler()`.

> [!TIP] **Câu hỏi suy luận kỹ thuật:**
> *Nếu chu kỳ ngắt SysTick là `1 ms`, nhưng thân hàm `SysTick_Handler()` thực hiện một công việc kéo dài `5 ms` thì điều gì sẽ xảy ra?*
> - **Phân tích:** Trong suốt `5 ms` đó, CPU bị giữ trong ngữ cảnh ngắt SysTick, các sự kiện ngắt kế tiếp của SysTick bị bỏ lỡ (cờ chờ không tích lũy số lần lỡ), trục thời gian `g_msTick` chạy chậm sai lệch nghiêm trọng, các tác vụ trong `main()` và các ngắt có ưu tiên thấp hơn bị đình trệ, làm mất tính đáp ứng của toàn hệ thống.

#### 2. Hàm khởi tạo chuẩn `SysTick_Config(uint32_t ticks)` của CMSIS

Tệp `core_cm4.h` cung cấp sẵn hàm nội tuyến **`SysTick_Config(uint32_t ticks)`**. Điểm dễ nhầm cần lưu ý là **tham số `ticks` là số xung cần đếm trong một chu kỳ, không phải giá trị ghi trực tiếp vào `LOAD`**; bên trong hàm tự tính `LOAD = ticks - 1U`. Hàm thực hiện trọn gói: kiểm tra giới hạn 24-bit (`(ticks - 1UL) > SysTick_LOAD_RELOAD_Msk`), nạp `LOAD`, gọi `NVIC_SetPriority(SysTick_IRQn, (1UL << __NVIC_PRIO_BITS) - 1UL)` để đặt mức ưu tiên thấp nhất theo số bit ưu tiên được triển khai trên vi điều khiển, xóa `VAL = 0U` và bật `CTRL = 0x07` (`HCLK + TICKINT + ENABLE`). Hàm trả về `0U` nếu thành công và `1U` nếu `ticks` vượt giới hạn 24-bit:

```c
/* Khởi tạo ngắt SysTick chu kỳ 1 ms bằng hàm chuẩn CMSIS-Core */
if (SysTick_Config(SystemCoreClock / 1000U) != 0U) {
    while (1) { }   /* Bẫy lỗi nếu số xung vượt quá giới hạn 24-bit (16 777 216) */
}
```

> [!NOTE] **Về mức ưu tiên do `SysTick_Config()` thiết lập:**
> Hàm luôn đặt ưu tiên SysTick ở **mức thấp nhất theo số bit ưu tiên phần cứng được triển khai (`__NVIC_PRIO_BITS`)**, không phải lúc nào cũng mang cùng một con số cố định trên mọi chip Cortex-M. Trên STM32F407 (`__NVIC_PRIO_BITS = 4`), mức thấp nhất là `15` (`0x0F`, ghi ở 4 bit cao của byte ưu tiên thành `0xF0`).

### 5.2.3 Xây dựng thư viện `my_systick.h/.c`

Kế thừa kỹ năng tổ chức module `.h/.c` từ Chương 3, khi triển khai các bài tập thuần CMSIS (không dùng HAL), ta đóng gói logic điều khiển SysTick thành cặp tệp `my_systick.h` và `my_systick.c`.

Hai yêu cầu kỹ thuật bắt buộc trong thiết kế thư viện này gồm:
1. **Quy tắc độc quyền SysTick:** `MySysTick_Init()` độc quyền quản lý thanh ghi SysTick và định nghĩa `SysTick_Handler()`. **Không dùng chung thư viện này với HAL Time-Base hay tệp `stm32f4xx_it.c` của CubeMX** để tránh xung đột cấu hình và lỗi trùng định nghĩa khi liên kết (*multiple definition of SysTick_Handler*).
2. **Kiểm tra tham số đầu vào và đặt tên chuẩn:** Tham số tần số đổi thành `systick_clk_hz` (phản ánh đúng tần số thực tế cấp vào bộ đếm) và hàm trả về `uint8_t` (`1U`: thành công, `0U`: tham số không hợp lệ hoặc vượt giới hạn 24-bit) thay vì `void`:

```c
/* ==================== FILE: my_systick.h ==================== */
#ifndef MY_SYSTICK_H
#define MY_SYSTICK_H

#include "stm32f4xx.h"

/* Khởi tạo nhịp chuẩn 1 ms (độc quyền SysTick); trả về 1 nếu OK, 0 nếu tham số vượt 24-bit */
uint8_t  MySysTick_Init(uint32_t systick_clk_hz);

/* Đọc số mili-giây đã trôi qua kể từ lúc khởi tạo */
uint32_t MySysTick_GetTick(void);

/* Tạo trễ chặn (Blocking) dựa trên biến g_msTick do ISR cập nhật */
void     MySysTick_DelayMs(uint32_t ms);

#endif /* MY_SYSTICK_H */
```

```c
/* ==================== FILE: my_systick.c ==================== */
#include "my_systick.h"

/* Biến cục bộ phạm vi file (static), chia sẻ giữa ISR và main() nên bắt buộc dùng volatile */
static volatile uint32_t g_msTick = 0U;

uint8_t MySysTick_Init(uint32_t systick_clk_hz) {
    uint32_t ticks = systick_clk_hz / 1000U;

    /* Kiểm tra điều kiện hợp lệ của thanh ghi 24-bit: 1 <= ticks <= 2^24 (0x01000000) */
    if ((ticks == 0U) || (ticks > 0x01000000U)) {
        return 0U;   /* Khởi tạo thất bại */
    }

    SysTick->CTRL = 0U;                   /* Tắt SysTick trước khi cấu hình lại */
    SysTick->LOAD = ticks - 1U;           /* Nạp mốc chu kỳ 1 ms */
    SysTick->VAL  = 0U;                   /* Xóa bộ đếm hiện tại và cờ COUNTFLAG */
    g_msTick      = 0U;                   /* Đặt lại trục thời gian về 0 */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk; /* 0x07: HCLK + Interrupt + Enable */
    return 1U;
}

uint32_t MySysTick_GetTick(void) {
    return g_msTick;
}

void MySysTick_DelayMs(uint32_t ms) {
    uint32_t start = g_msTick;
    /* Phép trừ không dấu uint32_t vẫn chính xác khi g_msTick quay vòng sau 49,7 ngày */
    while ((uint32_t)(g_msTick - start) < ms) {
        /* Chờ chặn CPU cho đến khi đủ khoảng thời gian ms */
    }
}

void SysTick_Handler(void) {
    g_msTick++;                           /* Tăng trục thời gian mỗi 1 ms */
}
```

#### 1. Phân tích `static volatile uint32_t g_msTick` (kết nối Chương 3)

- **`static` ở phạm vi file:** Đóng gói biến bên trong `my_systick.c`, ngăn các module khác sửa trực tiếp `g_msTick` mà phải đọc thông qua hàm giao diện `MySysTick_GetTick()`.
- **`volatile`:** Do `g_msTick` được thay đổi trong `SysTick_Handler()` (ngữ cảnh ngắt) và đọc trong vòng `while` ở `main()`, từ khóa `volatile` yêu cầu trình biên dịch không loại bỏ hoặc lưu giữ bản sao cũ trong thanh ghi CPU mà phải thực hiện phép đọc thực sự từ bộ nhớ ở mỗi vòng lặp.
- **Giới hạn của `volatile`:** `volatile` không tự bảo đảm tính nguyên tử (atomic) cho mọi phép toán đồng thời trong chuẩn ngôn ngữ C. Trên Cortex-M4, một phép đọc/ghi đơn trên `uint32_t` căn chỉnh 4 byte thường thực hiện bằng một lệnh CPU đơn (`LDR`/`STR`), nhưng không nên khái quát hóa điều đó cho mọi nền tảng hoặc cho các phép toán đọc–sửa–ghi nhiều bước (như biến 64-bit hay cấu trúc nhiều trường).

> [!TIP] **Câu hỏi tự kiểm tra:**
> *Tại sao `g_msTick` bắt buộc khai báo `volatile`, nhưng không nên khai báo `volatile` cho mọi biến trong chương trình?*
> (Gợi ý: Các biến cục bộ hoặc biến chỉ thay đổi theo luồng tuần tự trong `main()` nếu gán `volatile` sẽ cản trở trình biên dịch tối ưu thanh ghi, làm tăng kích thước mã máy và giảm tốc độ thực thi không cần thiết.)

#### 2. Lưu ý về hàm `MySysTick_DelayMs()` và ví dụ điều khiển LED1/LED2

Dù dùng cơ chế ngắt để cập nhật `g_msTick` và phép trừ không dấu để chống tràn 32-bit, **`MySysTick_DelayMs()` vẫn là hàm chờ chặn CPU** có cùng bản chất với `HAL_Delay()` (Mục 5.3.2). Cần tuân thủ 4 cảnh báo:
1. Không gọi bên trong bất kỳ ISR nào.
2. Không gọi khi ngắt SysTick (`TICKINT`) hoặc ngắt toàn cục đang bị vô hiệu hóa.
3. Không gọi khi SysTick đã được giao cho HAL hoặc RTOS quản lý.
4. Không sử dụng trong các tác vụ đòi hỏi độ đáp ứng thời gian thực cao.

Đoạn mã sau kết nối Chương 4 (GPIO) và Chương 5 (SysTick) để chớp tuần tự LED1 (`PA6` – D1) và LED2 (`PA7` – D3, đều **Active-Low**) trên Kit F4VE. Quan sát rõ chuỗi tách biệt vai trò trên Hình 5.7: **Phần cứng SysTick → `SysTick_Handler()` → `g_msTick` → `MySysTick_DelayMs()` → `GPIOA->BSRR`** — SysTick chỉ tạo nhịp thời gian, còn chính thanh ghi `GPIOA->BSRR` mới trực tiếp điều khiển mức điện áp chân LED:

```c
/* ==================== FILE: main.c (Thuần CMSIS trên Kit F4VE) ==================== */
#include "stm32f4xx.h"
#include "my_systick.h"

int main(void) {
    /* Giả định đã cấu hình PLL HCLK = 168 MHz (truyền 16000000U nếu chạy HSI mặc định) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;

    /* Nạp sẵn mức HIGH (TẮT cả 2 LED Active-Low) trước khi chuyển PA6, PA7 sang Output */
    GPIOA->BSRR    = (1U << 6) | (1U << 7);
    GPIOA->MODER  &= ~(0xFU << 12);       /* Xóa MODER6[13:12] và MODER7[15:14] */
    GPIOA->MODER  |=  (0x5U << 12);       /* 0101b: PA6 = Output, PA7 = Output */
    GPIOA->OTYPER &= ~(0x3U << 6);        /* Push-Pull */
    GPIOA->OSPEEDR &= ~(0xFU << 12);      /* Low speed */
    GPIOA->PUPDR  &= ~(0xFU << 12);       /* No pull */

    if (MySysTick_Init(168000000U) == 0U) {
        while (1) { }                     /* Dừng an toàn nếu tần số cấu hình không hợp lệ */
    }

    while (1) {
        GPIOA->BSRR = (1U << (6 + 16));      MySysTick_DelayMs(500U);  /* Bật LED1 (PA6 = 0) */
        GPIOA->BSRR = (1U << 6) | (1U << (7 + 16));                    /* Tắt LED1, bật LED2 */
        MySysTick_DelayMs(500U);
        GPIOA->BSRR = (1U << 6) | (1U << 7); MySysTick_DelayMs(1000U); /* Tắt cả hai LED */
    }
}
```

### 5.2.4 Thực hành Debugger `Q5.1–Q5.4`

Trước khi chuyển sang HAL, sinh viên thực hiện 4 bài khảo sát ở Bảng 5.7 trên **Keil MDK** (*Watch, System Viewer → Core Peripherals → SysTick*) hoặc **STM32CubeIDE** (*Live Expressions, SFRs → SysTick / SCB*). Lưu ý phân biệt trạng thái phần cứng thực tế với ảnh hưởng do thao tác dừng/đọc của Debugger:

| Bài | Khối quan sát | Thiết lập & Các bước thực hiện trên Debugger | Giá trị mong đợi, Lưu ý kỹ thuật & Yêu cầu giải thích |
| :-: | :-: | :--- | :--- |
| **Q5.1** | **①–⑤** | Chạy `Delay_ms_Polling()` (Mục 5.2.1); đặt breakpoint trước và sau khi bật `ENABLE`; đọc `CTRL`, `LOAD`, `VAL`. Thử nghiệm hai lượt với `COUNTFLAG`: (a) đóng cửa sổ SFRs, đọc `ctrl_val = SysTick->CTRL;` vào biến cục bộ; (b) mở cửa sổ SFRs khi bước từng lệnh. | Ở `168 MHz`: `CTRL = 0x0000 0005`, `LOAD = 0x0002 903F` (`167 999`). **`VAL` thay đổi liên tục** nên ghi lại *khoảng giá trị* quan sát được (`0` đến `167 999`) thay vì kỳ vọng một con số cố định. So sánh giá trị `COUNTFLAG` giữa lượt (a) và (b) để chứng minh hiệu ứng tự xóa khi đọc `CTRL`. |
| **Q5.2** | **②, ⑤** | Chạy `MySysTick_Init(SystemCoreClock)`; đưa `g_msTick` vào *Watch / Live Expressions*; đặt breakpoint trong `SysTick_Handler()` và nhấn *Run (F5)* nhiều lần. | `CTRL = 0x0000 0007`; `g_msTick` tăng `1` sau mỗi lần chạy qua ISR. *Lưu ý quan trọng:* Khoảng thời gian thực (wall-clock) giữa hai lần nhấn *Run* **không bằng `1 ms`** vì CPU bị dừng bởi breakpoint. Giải thích sự khác biệt giữa thời gian chạy tự do của phần cứng với thời gian quan sát khi dừng Debugger, và vai trò của `volatile`. |
| **Q5.3** | **③, ⑤** | Gọi `SysTick_Config(SystemCoreClock / 1000U)` ở `168 MHz`; đặt breakpoint ngay sau hàm và đọc `SysTick->LOAD`, `SysTick->CTRL` cùng `SCB->SHPR[11]` (byte `[31:24]` của `SHPR3` tại `0xE000 ED23`). | `LOAD = 0x0002 903F`, `CTRL = 0x0000 0007`, `SCB->SHPR[11] = 0xF0`. *Giải thích cấu trúc thanh ghi:* `SysTick_IRQn = -1` là số hiệu CMSIS cho System Exception #15; STM32F407 triển khai `4` bit ưu tiên nằm ở nửa cao `[7:4]` của byte ưu tiên, nên mức ưu tiên thấp nhất `15` (`0b1111`) dịch trái 4 bit hiển thị là `0xF0`. |
| **Q5.4** | **①, ②** | Đảm bảo không có module nào khác cấu hình lại SysTick. Thực hiện 5 bước: (1) giữ nguyên `LOAD`; (2) đo chu kỳ đảo LED1 (`PA6`) khi `CLKSOURCE = 1` (`HCLK`); (3) đổi sang `CLKSOURCE = 0` (`HCLK/8`); (4) đo lại chu kỳ; (5) tính tỷ lệ hai phép đo. | Chu kỳ đo được khi dùng `HCLK/8` dài gấp `8` lần so với `HCLK`. *Giải thích:* Vì sao chọn `HCLK/8` kéo dài chu kỳ tối đa 24-bit từ ≈ `99,86 ms` lên ≈ `798,92 ms` nhưng giảm độ phân giải bước đếm 8 lần? |

*Bảng 5.7 – Bốn bài khảo sát thanh ghi SysTick mức CMSIS trên Debugger (`Q5.1–Q5.4`).*

### 5.2.5 So sánh Polling và Interrupt qua ứng dụng LED

Bảng 5.8 tổng hợp sự khác biệt cốt lõi giữa hai cơ chế lập trình SysTick:

| Tiêu chí | Chế độ Polling (`TICKINT = 0`) | Chế độ Interrupt (`TICKINT = 1`) |
| :--- | :--- | :--- |
| **Phụ thuộc NVIC** | Độc lập hoàn toàn, không cần viết ISR | Phụ thuộc NVIC, trạng thái cấm ngắt và mức ưu tiên |
| **Hiệu suất sử dụng CPU** | Chiếm 100% CPU trong vòng chờ (Busy-Wait) | CPU rảnh giữa các ngắt để xử lý nhiều công việc khác |
| **Khả năng mở rộng đa tác vụ** | Rất khó mở rộng, dễ bỏ sót sự kiện nút nhấn | Nền tảng xây dựng HAL Time-Base, Non-Blocking, Soft Timer, RTOS |
| **Phạm vi áp dụng phù hợp** | Trễ ngắn lúc khởi tạo phần cứng đơn lẻ | Trục thời gian dùng chung cho toàn bộ chương trình |

*Bảng 5.8 – So sánh chế độ Polling và Interrupt của SysTick.*

> [!TIP] **Bài tập phân tích so sánh (Áp dụng cùng một bài toán):**
> Xét yêu cầu **đảo trạng thái LED1 (`PA6`) mỗi `500 ms`** triển khai theo hai cách: **Cách A** dùng Polling (`Delay_ms_Polling(500)`), **Cách B** dùng ngắt SysTick cập nhật `g_msTick` để `main()` kiểm tra mốc `500 ms` và đảo LED1. Sinh viên hãy trả lời 4 câu hỏi:
> 1. Cách nào chiếm thời gian CPU nhiều hơn trong suốt `500 ms`?
> 2. Cách nào dễ mở rộng để đọc thêm nút nhấn `K1` (`PE3`) mà không bị chậm phản hồi?
> 3. Nếu trong lúc chờ đảo LED cần nhận dữ liệu UART hoặc kiểm tra cảm biến, phương pháp nào phù hợp hơn?
> 4. Cách nào dễ gây xung đột nhất khi nhiều module phần mềm cùng cần sử dụng bộ định thời SysTick?

---

## 5.3 Cơ chế HAL Time-Base

Khi chuyển sang sử dụng STM32CubeMX và thư viện HAL, phần cứng SysTick vẫn hoạt động theo đúng nguyên lý ở Mục 5.1; thư viện HAL chỉ xây dựng sẵn một lớp quản lý trục thời gian (**HAL Time-Base**, mặc định `1 ms`, lưu trong biến `uwTick`) dựa trên SysTick để phục vụ `HAL_Delay()`, cơ chế timeout của các ngoại vi và các ứng dụng định thời không chặn.

### 5.3.1 Khởi tạo SysTick trong HAL

Trên giao diện **Clock Configuration** của STM32CubeMX, sau khi cấu hình thạch anh HSE `8 MHz` qua PLL đạt `HCLK = 168 MHz`, nhánh **To Cortex System timer** cấp trực tiếp `168 MHz` cho SysTick (Hình 5.8). Nguồn mặc định tại *System Core → SYS → Timebase Source* là `SysTick`.

<div align="center">

![Cấu hình nhánh xung nhịp To Cortex System timer đạt 168 MHz trên giao diện Clock Configuration của STM32CubeMX](../images/ch05/cubemx_systick_168mhz.png)

*Hình 5.8 – Nhánh cấp xung nhịp `168 MHz` (`To Cortex System timer`) cho SysTick trên giao diện Clock Configuration (Nguồn: Chụp giao diện STM32CubeMX v6.x).*

</div>

Luồng ánh xạ từ tầng HAL xuống CMSIS và các thanh ghi phần cứng (`LOAD`, `VAL`, `CTRL`, `SHPR3`), cùng pha vận hành ngắt `1 ms` cập nhật `uwTick`, được minh họa trên Hình 5.9:

<div align="center">

![Luồng ánh xạ 3 lớp HAL Time-Base, CMSIS và thanh ghi SysTick](../images/ch05/fig_05_8_hal_systick_timebase_flow.png)

*Hình 5.9 – Luồng ánh xạ 3 lớp của cơ chế HAL Time-Base trên STM32F407 trong cấu hình minh họa chuẩn của CubeMX (Tự vẽ theo mã nguồn STM32CubeF4 HAL).*

</div>

> [!NOTE] **Phạm vi áp dụng của trình tự khởi tạo 2 lần:**
> Không nên khẳng định mọi dự án STM32F4 đều luôn cấu hình SysTick đúng hai lần. Với **cấu hình minh họa phổ biến do STM32CubeMX sinh ra** (trong đó `HAL_Init()` chạy trước `SystemClock_Config()` và HAL Time-Base dùng SysTick với tần số `1 kHz`), trình tự diễn ra như sau (sinh viên cần mở mã nguồn dự án thực tế để xác nhận):
> 1. **Lần 1 trong `HAL_Init()`:** Khởi tạo Flash Prefetch/Cache, đặt `NVIC_PRIORITYGROUP_4` và gọi `HAL_InitTick(TICK_INT_PRIORITY)`. Lúc này `SystemClock_Config()` chưa chạy nên hệ thống đang dùng `HSI = 16 MHz`; hàm nạp tạm `SysTick->LOAD = 15 999` (`0x3E7F`).
> 2. **Lần 2 trong `SystemClock_Config()` → `HAL_RCC_ClockConfig()`:** Sau khi PLL nâng xung hệ thống lên `168 MHz`, HAL cập nhật `SystemCoreClock = 168 000 000` và gọi lại `HAL_InitTick(uwTickPrio)`. Lần này, `SysTick->LOAD` được cập nhật thành `167 999` (`0x2903F`), `VAL = 0`, `CTRL = 0x07` và byte ưu tiên `SHPR3[31:24] = 0xF0` (mức `15`).

Mã tham chiếu hàm `__weak HAL_InitTick()` trong `stm32f4xx_hal.c`:

```c
__weak HAL_StatusTypeDef HAL_InitTick(uint32_t TickPriority) {
    /* 1. Cấu hình SysTick theo uwTickFreq (mặc định HAL_TICK_FREQ_1KHZ = 1U -> 1 ms) */
    if (HAL_SYSTICK_Config(SystemCoreClock / (1000U / uwTickFreq)) > 0U) {
        return HAL_ERROR;
    }

    /* 2. Thiết lập mức ưu tiên NVIC cho SysTick và lưu vào uwTickPrio */
    if (TickPriority < (1UL << __NVIC_PRIO_BITS)) {
        HAL_NVIC_SetPriority(SysTick_IRQn, TickPriority, 0U);
        uwTickPrio = TickPriority;
    } else {
        return HAL_ERROR;
    }
    return HAL_OK;
}
```

> [!NOTE] **Ý nghĩa của từ khóa `__weak` trên `HAL_InitTick()` khi dùng RTOS:**
> Trong cấu hình phổ biến, nhân **FreeRTOS** thường sử dụng SysTick làm nguồn tick của kernel. Khi dự án cần hai nguồn tick tách biệt cho RTOS và HAL, ta đổi *SYS → Timebase Source* trên STM32CubeMX sang một Timer ngoại vi (ví dụ `TIM6` hoặc `TIM7`); CubeMX sẽ sinh hàm `HAL_InitTick()` mới ghi đè bản `__weak` trên để nhường SysTick cho RTOS.

### 5.3.2 `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()`

Bốn hàm cốt lõi quản lý thời gian trong HAL được phân mức yêu cầu học tập tại Bảng 5.9:

| Hàm HAL | Chức năng chính | Mức độ yêu cầu |
| :--- | :--- | :---: |
| `HAL_IncTick()` | Cập nhật biến trục thời gian `uwTick` thêm `uwTickFreq` | Bắt buộc hiểu |
| `HAL_GetTick()` | Đọc giá trị mốc thời gian hiện tại (ms) | Bắt buộc sử dụng |
| `HAL_Delay()` | Tạo trễ chặn (Blocking) dựa trên `HAL_GetTick()` | Bắt buộc hiểu bản chất và hạn chế |
| `HAL_SYSTICK_Callback()` | Hàm phản hồi người dùng khi có gọi `HAL_SYSTICK_IRQHandler()` | Biết cách kiểm tra và sử dụng |

*Bảng 5.9 – Bốn hàm trọng tâm quản lý thời gian của HAL Time-Base.*

Triển khai chuẩn (khai báo `__weak`) trong `stm32f4xx_hal.c`:

```c
__weak void HAL_IncTick(void) {
    uwTick += (uint32_t)uwTickFreq;       /* Mặc định uwTickFreq = 1U (bước tăng 1 ms) */
}

__weak uint32_t HAL_GetTick(void) {
    return uwTick;                        /* Trả về giá trị trục thời gian hiện tại */
}

__weak void HAL_Delay(uint32_t Delay) {
    uint32_t tickstart = HAL_GetTick();
    uint32_t wait = Delay;

    /* Cộng thêm 1 bước tick để bảo đảm thời gian trễ thực tế không ngắn hơn Delay */
    if (wait < HAL_MAX_DELAY) {
        wait += (uint32_t)(uwTickFreq);
    }
    while ((HAL_GetTick() - tickstart) < wait) {
        /* Vòng lặp chặn CPU (Blocking), không chuyển tác vụ như RTOS */
    }
}
```

> [!IMPORTANT] **Bản chất của `HAL_Delay()`:**
> `HAL_Delay()` đơn thuần là một **vòng lặp chờ chặn CPU** dựa trên `HAL_GetTick()`, có cùng bản chất với `MySysTick_DelayMs()` ở Mục 5.2.3. Việc dùng thư viện HAL **không** tự động mang lại cơ chế đa nhiệm hay chuyển tác vụ như RTOS.

### 5.3.3 Callback, ưu tiên ngắt và các lưu ý

#### 1. Kiểm tra `SysTick_Handler()` và quan hệ `HAL_SYSTICK_IRQHandler()` → `HAL_SYSTICK_Callback()`

Mã nguồn hàm `SysTick_Handler()` trong tệp `stm32f4xx_it.c` do CubeMX sinh ra **có thể khác nhau tùy phiên bản STM32CubeF4 và cấu hình dự án**: có phiên bản chỉ gọi `HAL_IncTick()`, có phiên bản gọi thêm `HAL_SYSTICK_IRQHandler()`. Do đó, sinh viên luôn cần mở trực tiếp tệp `stm32f4xx_it.c` trong dự án của mình để kiểm tra:

```c
/* Ví dụ trong stm32f4xx_it.c (kiểm tra thực tế theo phiên bản CubeMX/HAL của dự án) */
void SysTick_Handler(void) {
    HAL_IncTick();
    /* Nếu dự án cần dùng HAL_SYSTICK_Callback() mà CubeMX chưa gọi sẵn,
     * có thể bổ sung HAL_SYSTICK_IRQHandler() vào vùng USER CODE: */
    /* HAL_SYSTICK_IRQHandler(); */
}
```

Cơ chế vận hành: `HAL_SYSTICK_IRQHandler()` là hàm xử lý mức HAL có nhiệm vụ gọi hàm phản hồi `__weak HAL_SYSTICK_Callback()` để người dùng ghi đè bổ sung tác vụ định kỳ rất ngắn (ví dụ cập nhật bộ đếm cờ phần mềm). Tuyệt đối không đặt tác vụ nặng, truyền thông chậm hoặc vòng chờ thời gian trong `HAL_SYSTICK_Callback()`.

#### 2. Ưu tiên ngắt và lỗi treo hệ thống (Deadlock) khi gọi `HAL_Delay()` trong ISR

Trên ARM Cortex-M4, **giá trị số ưu tiên càng nhỏ thì mức độ khẩn cấp càng cao** (Bảng 5.10 với cấu hình 4 bit ưu tiên `NVIC_PRIORITYGROUP_4` mặc định của HAL):

| Giá trị số ưu tiên (Preemption Priority) | Mức độ khẩn cấp thực tế |
| :-: | :--- |
| `0` | **Cao nhất** (có thể chen ngang các ngắt số lớn hơn) |
| `1` | Thấp hơn `0` |
| `...` | Giảm dần khi giá trị số tăng |
| `15` (`TICK_INT_PRIORITY` mặc định) | **Thấp nhất** (trong cấu hình 4 bit ưu tiên) |

*Bảng 5.10 – Quy ước giá trị số và mức ưu tiên thực tế trên STM32F407 (cấu hình 4 bit Preemption Priority).*

Xét ví dụ cụ thể gây **Deadlock**:
- Ngắt **SysTick** có ưu tiên mặc định là **`15`** (thấp nhất).
- Ngắt nút nhấn **EXTI** có ưu tiên là **`5`** (cao hơn `15`).
- Khi CPU đang thực thi bên trong `EXTI_IRQHandler()`, ngắt SysTick **không thể chen ngang (preempt)** để gọi `HAL_IncTick()`. Nếu bên trong ISR EXTI gọi `HAL_Delay(100)`, biến `uwTick` đứng yên và vòng `while` trong `HAL_Delay()` **treo vĩnh viễn**.
- Ngay cả khi hai ngắt có **cùng mức ưu tiên tiền nhiệm (Preemption Priority)**, chúng cũng không chen ngang nhau theo cơ chế preemption thông thường (chi tiết ở Chương 6). Vì vậy cần xét mức ưu tiên tiền nhiệm thực tế, không chỉ nhìn một con số đơn lẻ.

> [!WARNING] **Quy tắc thiết kế ISR an toàn:**
> Trong mọi hàm ngắt (ISR) và `HAL_SYSTICK_Callback()`, chỉ ghi nhận sự kiện bằng **biến cờ (`volatile`)** hoặc dữ liệu ngắn gọn rồi thoát ngay; mọi xử lý cần chờ thời gian phải thực hiện trong `main()` hoặc tầng ứng dụng.

### 5.3.4 Kiểm chứng HAL trên Debugger

Để đối chiếu mã nguồn HAL với thanh ghi phần cứng, sinh viên đặt breakpoint tại ba thời điểm như Bảng 5.11 trên **Keil MDK** (*System Viewer → SysTick / SCB*, *Watch*) hoặc **STM32CubeIDE** (*SFRs → SysTick / SCB*, *Live Expressions*):

| Thời điểm dừng Debugger | `SystemCoreClock` | `SysTick->LOAD` dự kiến | `CTRL` / `SHPR[11]` & Nội dung cần giải thích |
| :--- | :-: | :-: | :--- |
| **1. Ngay sau `HAL_Init()`** | `16 MHz` | `15 999` (`0x003E7F`) | `CTRL = 0x07`, `SHPR[11] = 0xF0`. Giải thích: HAL khởi tạo Time-Base tạm theo nguồn `HSI` mặc định sau Reset. |
| **2. Ngay sau `SystemClock_Config()`** | `168 MHz` | `167 999` (`0x02903F`) | `CTRL = 0x07`, `SHPR[11] = 0xF0`. Giải thích: `HAL_RCC_ClockConfig()` đã gọi lại `HAL_InitTick()` để nạp `LOAD` mới khớp tần số `168 MHz`. |
| **3. Khi chương trình đang chạy** | `168 MHz` | Không đổi (`167 999`) | `SysTick->VAL` thay đổi liên tục trong `[0 .. 167 999]`; biến `uwTick` tăng đều khoảng `1 000` đơn vị mỗi giây. |

*Bảng 5.11 – Ba mốc quan sát thanh ghi SysTick của HAL trên Debugger (áp dụng cho cấu hình minh họa dùng SysTick làm HAL Time-Base `1 kHz` với nguồn `HCLK`; nếu cấu hình khác, sinh viên phải tự tính lại `LOAD`).*

> [!TIP] **Bài tập đọc mã nguồn thư viện HAL (Bắt buộc trước giờ Lab):**
> Mở dự án CubeMX trên IDE và dùng chức năng *Go to Definition (F12 / F3)* lần theo đầy đủ chuỗi định nghĩa:
> `stm32f4xx_it.c` → `SysTick_Handler()` → `HAL_IncTick()` (trong `stm32f4xx_hal.c`) → khai báo biến `__IO uint32_t uwTick;` và kiểu `uwTickFreq`. Ghi lại tên tệp và số dòng tìm thấy vào báo cáo thực hành.

---

## 5.4 API và chẩn đoán lỗi

### 5.4.1 Bảng tra cứu API và Macro

Bảng 5.12 chuẩn hóa chữ ký các hàm lõi của HAL Time-Base theo đúng tệp tiêu đề `stm32f4xx_hal.h` của **STM32CubeF4** (tách biệt với các hàm Cortex/CMSIS như `HAL_SYSTICK_Config()`, `HAL_SYSTICK_CLKSourceConfig()` trong `stm32f4xx_hal_cortex.h`):

| Hàm API HAL (`stm32f4xx_hal.h`) | Tham số | Kiểu trả về | Khối (①–⑤) | Vai trò chính |
| :--- | :--- | :--- | :-: | :--- |
| `HAL_Init()` | `void` | `HAL_StatusTypeDef` | **①–⑤** | Khởi tạo Flash, NVIC Priority Group 4 và gọi `HAL_InitTick()` |
| `HAL_InitTick()` | `uint32_t TickPriority` | `HAL_StatusTypeDef` | **①–⑤** | Cấu hình HAL Time-Base (`LOAD`, `VAL`, `CTRL` và ưu tiên ngắt) |
| `HAL_IncTick()` | `void` | `void` | **⑤** | Tăng biến `uwTick` thêm `uwTickFreq` (gọi trong `SysTick_Handler`) |
| `HAL_GetTick()` | `void` | `uint32_t` | **⑤** | Đọc giá trị trục thời gian `uwTick` hiện tại (đơn vị ms) |
| `HAL_Delay()` | `uint32_t Delay` | `void` | **⑤** | Tạo trễ chặn CPU theo `uwTick` (không gọi trong ISR) |
| `HAL_SuspendTick()` | `void` | `void` | **⑤** | Tạm vô hiệu hóa yêu cầu ngắt tick của HAL (xóa `TICKINT`) |
| `HAL_ResumeTick()` | `void` | `void` | **⑤** | Khôi phục yêu cầu ngắt tick của HAL (đặt lại `TICKINT`) |
| `HAL_SetTickFreq()` | `HAL_TickFreqTypeDef Freq` | `HAL_StatusTypeDef` | **③, ⑤** | Thay đổi tần số HAL Time-Base (`1 kHz`, `100 Hz`, `10 Hz`) |
| `HAL_GetTickFreq()` | `void` | `HAL_TickFreqTypeDef` | **⑤** | Đọc cấu hình tần số tick hiện tại (`uwTickFreq`) |

*Bảng 5.12 – Bảng tra cứu chuẩn chữ ký API HAL Time-Base trong `stm32f4xx_hal.h` (STM32CubeF4).*

Ngoài bảng trên, tệp `stm32f4xx_hal_cortex.h` cung cấp ba hàm bọc trực tiếp xuống lớp CMSIS: `HAL_SYSTICK_Config(uint32_t TicksNumb)` (trả về `uint32_t`: `0` thành công, `1` lỗi), `HAL_SYSTICK_CLKSourceConfig(uint32_t CLKSource)` (Khối ①, nhận `SYSTICK_CLKSOURCE_HCLK` hoặc `SYSTICK_CLKSOURCE_HCLK_DIV8`) và `HAL_SYSTICK_IRQHandler(void)` gọi `HAL_SYSTICK_Callback(void)`.

> [!IMPORTANT] **Phân biệt `HAL_SuspendTick()` với việc dừng hoàn toàn SysTick:**
> Không nên mô tả `HAL_SuspendTick()` là "tắt hoàn toàn bộ định thời SysTick". Trên STM32CubeF4, hàm này chỉ **xóa bit `CTRL.TICKINT`** để tạm ngừng yêu cầu ngắt SysTick của HAL:
> - Bộ đếm phần cứng SysTick **vẫn có thể tiếp tục đếm** (do `ENABLE` không bị xóa).
> - Cờ `COUNTFLAG` vẫn có thể được dựng lên khi đếm hết chu kỳ.
> - CPU không nhận ngắt SysTick định kỳ, do đó **`uwTick` ngừng cập nhật** trong thời gian tạm dừng.

> [!NOTE] **Ghi chú mở rộng về chế độ ngủ (Sleep Mode):**
> Trong các hệ thống tiết kiệm năng lượng dùng lệnh `WFI`, người ta thường gọi `HAL_SuspendTick()` trước `HAL_PWR_EnterSLEEPMode(...)` để tránh bị ngắt SysTick đánh thức mỗi `1 ms`, rồi gọi `HAL_ResumeTick()` sau khi thức giấc bởi ngắt ngoài EXTI. Tuy nhiên, cần lưu ý trong thời gian `uwTick` tạm dừng, biến thời gian của HAL **không phản ánh khoảng thời gian thực đã ngủ**, nên các cơ chế timeout dựa trên `HAL_GetTick()` sẽ bị lệch thời gian thực nếu không có nguồn RTC bù trừ. Nội dung quản lý năng lượng chuyên sâu sẽ được khảo sát ở học phần hệ thống nhúng nâng cao.

#### Hệ thống hằng số HAL và Macro bitmask CMSIS

- **Hằng số HAL (`stm32f4xx_hal.h`, `stm32f4xx_hal_conf.h`):** `HAL_MAX_DELAY` (`0xFFFFFFFFU`), `TICK_INT_PRIORITY` (`0x0FU` = `15`), `HAL_TICK_FREQ_1KHZ` (`1U`), `HAL_TICK_FREQ_100HZ` (`10U`), `HAL_TICK_FREQ_10HZ` (`100U`), `SYSTICK_CLKSOURCE_HCLK` (`0x00000004U`), `SYSTICK_CLKSOURCE_HCLK_DIV8` (`0x00000000U`).
- **Macro bitmask CMSIS (`core_cm4.h`):** Quy ước `_Pos` là vị trí dịch bit, `_Msk` là mặt nạ bit đã dịch sẵn (Bảng 5.13):

| Thanh ghi | Khối (①–⑤) | Macro CMSIS (`_Pos` / `_Msk`) | Giá trị mặt nạ | Ví dụ thao tác chuẩn |
| :--- | :-: | :--- | :---: | :--- |
| `SysTick->CTRL` | **②** | `SysTick_CTRL_ENABLE_Pos` / `_Msk` | `1UL << 0` (`0x01`) | `SysTick->CTRL \|= SysTick_CTRL_ENABLE_Msk;` |
| `SysTick->CTRL` | **⑤** | `SysTick_CTRL_TICKINT_Pos` / `_Msk` | `1UL << 1` (`0x02`) | `SysTick->CTRL &= ~SysTick_CTRL_TICKINT_Msk;` |
| `SysTick->CTRL` | **①** | `SysTick_CTRL_CLKSOURCE_Pos` / `_Msk` | `1UL << 2` (`0x04`) | `SysTick->CTRL \|= SysTick_CTRL_CLKSOURCE_Msk;` |
| `SysTick->CTRL` | **⑤** | `SysTick_CTRL_COUNTFLAG_Pos` / `_Msk` | `1UL << 16` (`0x10000`) | `while (!(SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk));` |
| `SysTick->LOAD` | **③** | `SysTick_LOAD_RELOAD_Msk` | `0x00FFFFFFUL` | `SysTick->LOAD = val & SysTick_LOAD_RELOAD_Msk;` |
| `SysTick->VAL` | **④** | `SysTick_VAL_CURRENT_Msk` | `0x00FFFFFFUL` | `uint32_t cur = SysTick->VAL & SysTick_VAL_CURRENT_Msk;` |

*Bảng 5.13 – Hệ thống macro bitmask chuẩn CMSIS cho thanh ghi SysTick theo Khối **①–⑤**.*

### 5.4.2 Các lỗi thường gặp và cách Debug

Bảng 5.14 tổng hợp 10 lỗi thực tế hay gặp nhất khi lập trình SysTick (mức CMSIS và HAL) cùng quy trình khoanh vùng trên Debugger:

| STT | Hiện tượng quan sát | Nguyên nhân khả dĩ | Cách kiểm tra trên Debugger và khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | **`HAL_Delay()` treo đứng chương trình** | Gọi `HAL_Delay()` trong ISR có ưu tiên cao hơn/bằng SysTick (Deadlock), hoặc thiếu `HAL_IncTick()` trong `SysTick_Handler()` | Xem *Watch* thấy `uwTick` không tăng; chuyển logic chờ ra `main()` và giữ đúng `HAL_IncTick()` |
| 2 | **Tick không tăng dù `CTRL.ENABLE = 1`** | Bit `TICKINT = 0`, ngắt toàn cục bị tắt (`PRIMASK = 1`), hoặc tên hàm vector `SysTick_Handler` chưa khớp | Kiểm tra `SysTick->CTRL` (phải có bit `TICKINT = 1`), thanh ghi `PRIMASK` và đặt breakpoint trong `SysTick_Handler()` |
| 3 | **Chu kỳ tick sai sau khi thay đổi clock** | Chuyển nguồn xung/PLL nhưng không tính và nạp lại `SysTick->LOAD` theo tần số mới | Đối chiếu `SystemCoreClock` với `SysTick->LOAD`; gọi lại `HAL_InitTick()` hoặc `MySysTick_Init()` sau khi đổi clock |
| 4 | **Thời gian trễ chậm hơn khoảng `10,5` lần** | Chip còn chạy `HSI = 16 MHz` nhưng nạp cứng `LOAD = 167 999` của `168 MHz` | Kiểm tra `SystemCoreClock` và gọi `SystemClock_Config()` trước khi tính `LOAD` |
| 5 | **`SysTick_Config()` trả về `1` (hoặc `MySysTick_Init()` trả về `0`)** | Số xung cần đếm vượt giới hạn 24-bit (`> 16 777 216`) hoặc bằng `0` | Giảm chu kỳ mỗi nhịp (ví dụ dùng `1 ms` rồi đếm mềm) hoặc chọn `HCLK/8` |
| 6 | **`HAL_SYSTICK_Callback()` không chạy** | `SysTick_Handler()` trong `stm32f4xx_it.c` chưa gọi `HAL_SYSTICK_IRQHandler()` | Mở `stm32f4xx_it.c` kiểm tra và bổ sung `HAL_SYSTICK_IRQHandler();` nếu cần dùng Callback |
| 7 | **Lỗi liên kết *multiple definition of SysTick_Handler*** | Dùng đồng thời thư viện tự viết (`my_systick.c`) và `stm32f4xx_it.c` của CubeMX | Tuân thủ quy tắc độc quyền SysTick: chỉ giữ một định nghĩa duy nhất |
| 8 | **Cờ `COUNTFLAG` luôn đọc bằng `0` khi Debug** | Cửa sổ *System Viewer / SFRs* tự đọc `SysTick->CTRL` nên đã xóa cờ trước lệnh C | Lưu `SysTick->CTRL` vào biến cục bộ để xem trong *Watch* và đóng cửa sổ SFRs khi bước lệnh |
| 9 | **Xung đột nguồn tick khi tích hợp FreeRTOS** | Trong cấu hình mặc định, FreeRTOS thường dùng SysTick làm tick kernel trùng với HAL Time-Base | Khi cần hai nguồn tick tách biệt, đổi *SYS → Timebase Source* của HAL sang `TIM6` hoặc `TIM7` |
| 10 | **Sai chu kỳ sau `49,7` ngày chạy liên tục** | Dùng phép so sánh `HAL_GetTick() >= next_tick` bị lỗi khi `uwTick` quay vòng `0xFFFFFFFF → 0` | Luôn dùng phép trừ không dấu `(uint32_t)(HAL_GetTick() - start) >= period` |

*Bảng 5.14 – Chẩn đoán 10 lỗi thường gặp khi lập trình SysTick và hướng kiểm tra trên Debugger.*

---

## 5.5 Ứng dụng định thời không chặn

Phần này là trọng tâm ứng dụng của Chương 5, giúp sinh viên chuyển từ tư duy viết các lệnh `HAL_Delay()` tuần tự sang tư duy thiết kế chương trình quản lý đồng thời nhiều tác vụ độc lập dựa trên trục thời gian SysTick mà chưa cần đến RTOS.

### 5.5.1 Blocking và Non-Blocking

Xét bài toán quen thuộc nối tiếp từ Chương 4 trên **Kit F4VE**:
- **LED1 (`PA6`)** nhấp nháy theo mốc `500 ms`.
- **LED2 (`PA7`)** nhấp nháy theo mốc `700 ms`.
- **Nút nhấn `K1` (`PE3`)** cho phép tạm dừng hoặc chạy tiếp LED2 bất cứ lúc nào.
- Chương trình phải kiểm tra nút nhấn thường xuyên để phản hồi tức thời.

So sánh hai cách tiếp cận lập trình:

```c
/* Cách 1 – Blocking (cố ý đơn giản hóa để thấy nhược điểm khóa CPU) */
while (1) {
    LED1_Toggle();
    HAL_Delay(500U);     /* CPU bị khóa cứng 500 ms */

    LED2_Toggle();
    HAL_Delay(700U);     /* CPU bị khóa cứng thêm 700 ms */

    Button_Process();    /* Nhấn K1 trong lúc Delay bị trễ tới 1 200 ms hoặc bỏ sót! */
}

/* Cách 2 – Non-Blocking (mỗi tác vụ tự kiểm tra mốc thời gian và thoát ngay nếu chưa đến hạn) */
while (1) {
    Button_Process();    /* Luôn được quét liên tục, chống dội mượt */
    LED1_Process();      /* Kiểm tra mốc 500 ms của LED1 */
    LED2_Process();      /* Kiểm tra mốc 700 ms của LED2 */
}
```

Sự khác biệt về luồng thực thi giữa hai phương pháp được trực quan hóa trên Hình 5.10 và so sánh tại Bảng 5.15:

<div align="center">

![So sánh khái niệm Cách A Blocking khóa CPU trong Delay với Cách B Non-Blocking luân phiên kiểm tra tác vụ](../images/ch05/fig_05_blocking_vs_nonblocking.png)

*Hình 5.10 – So sánh khái niệm luồng thực thi giữa phương pháp Blocking (Cách A) và Non-Blocking (Cách B) trong vòng lặp chính `while (1)`.*

</div>

> [!IMPORTANT] **Hiểu đúng bản chất Non-Blocking:**
> Non-Blocking **không** có nghĩa là CPU đứng yên không làm gì. Nó có nghĩa là **không một tác vụ nào được phép giữ khóa CPU trong một khoảng chờ dài** chỉ để đợi thời gian trôi qua; nếu chưa đến hạn, tác vụ trả quyền ngay để vòng lặp chính phục vụ các công việc khác.

| Tiêu chí | Blocking (`HAL_Delay`) | Non-Blocking (`HAL_GetTick`) |
| :--- | :--- | :--- |
| **Cấu trúc mã nguồn** | Ngắn gọn, tuyến tính | Cần biến lưu mốc thời gian (`prev_tick`) và biến trạng thái |
| **Mức chiếm giữ CPU** | Khóa kín CPU suốt khoảng chờ | Mỗi lần kiểm tra chỉ mất vài micro-giây rồi nhường CPU ngay |
| **Độ đáp ứng sự kiện** | Dễ bỏ sót nút nhấn, gói tin UART | Giữ phản hồi tức thời cho nhiều tác vụ khác chu kỳ nhau |
| **Trường hợp nên dùng** | Khởi tạo nguồn/reset phần cứng một lần lúc bật máy | Toàn bộ vòng lặp ứng dụng nhiều tác vụ (LED + phím + truyền thông) |

*Bảng 5.15 – So sánh phương pháp định thời Blocking và Non-Blocking.*

#### An toàn khi biến thời gian `uint32_t` bị tràn sau `49,7` ngày

Với nhịp `1 ms`, biến `uint32_t uwTick` tăng từ `0` đến `4 294 967 295` (`0xFFFFFFFF`, khoảng `49,71` ngày) rồi quay vòng về `0`. Nếu viết sai `if (HAL_GetTick() >= next_tick)` thì khi `next_tick` vượt quá `0xFFFFFFFF` và tràn về số nhỏ, điều kiện sẽ sai lệch nghiêm trọng. Ngược lại, khi viết theo **phép trừ không dấu Modulo 2³²**:

```c
if ((uint32_t)(HAL_GetTick() - prev_tick) >= period) {
    /* Luôn chính xác qua điểm tràn, với điều kiện period < 2^31 ms (≈ 24,8 ngày) */
}
```

Ví dụ: khi `prev_tick = 0xFFFFFFFAU` và `HAL_GetTick() = 0x00000004U`, phép trừ không dấu 32-bit cho `(uint32_t)(0x00000004U - 0xFFFFFFFAU) = 0x0000000AU = 10U` (`10 ms`), hoàn toàn chính xác.

### 5.5.2 Xây dựng ứng dụng nhiều tác vụ bằng `HAL_GetTick()`

Để minh họa cách tổ chức chuỗi sự kiện không chặn dễ đọc, dễ bảo trì và tránh lỗi quên tắt LED trước khi chuyển bước, ta viết lại bài toán **chớp tuần tự LED1 (`PA6`, sáng `500 ms`) → LED2 (`PA7`, sáng `500 ms`) → Tắt cả hai (`1 000 ms`)** trên Kit F4VE bằng **máy trạng thái `switch-case`** tường minh (kết nối với driver GPIO ở Chương 4, có thể gọi song song với tác vụ quét nút nhấn trong `while (1)`):

```c
/* Macro điều khiển LED Active-Low trên Kit F4VE (PA6 = LED1, PA7 = LED2) */
#define LED1_ON()   HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET)
#define LED1_OFF()  HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET)
#define LED2_ON()   HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET)
#define LED2_OFF()  HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET)

typedef enum {
    LED_STEP_1 = 0,   /* LED1 sáng, LED2 tắt (500 ms) */
    LED_STEP_2,       /* LED1 tắt, LED2 sáng (500 ms) */
    LED_STEP_OFF      /* Cả 2 LED cùng tắt (1 000 ms) */
} LED_Step_t;

static LED_Step_t s_led_step      = LED_STEP_1;
static uint32_t   s_led_prev_tick = 0U;

void LED_Sequence_Init(void) {
    LED1_ON();
    LED2_OFF();
    s_led_step      = LED_STEP_1;
    s_led_prev_tick = HAL_GetTick();
}

void LED_Sequence_Process(void) {
    uint32_t now = HAL_GetTick();

    switch (s_led_step) {
        case LED_STEP_1:
            if ((uint32_t)(now - s_led_prev_tick) >= 500U) {
                LED1_OFF();                 /* Tắt rõ ràng LED1 trước khi bật LED2 */
                LED2_ON();
                s_led_prev_tick = now;
                s_led_step      = LED_STEP_2;
            }
            break;

        case LED_STEP_2:
            if ((uint32_t)(now - s_led_prev_tick) >= 500U) {
                LED2_OFF();
                s_led_prev_tick = now;
                s_led_step      = LED_STEP_OFF;
            }
            break;

        case LED_STEP_OFF:
            if ((uint32_t)(now - s_led_prev_tick) >= 1000U) {
                LED1_ON();
                s_led_prev_tick = now;
                s_led_step      = LED_STEP_1;
            }
            break;

        default:
            LED_Sequence_Init();
            break;
    }
}
```

Cách viết theo `enum` và `switch-case` giúp nhìn thấy ngay điều kiện chuyển trạng thái và trạng thái chính xác của từng chân LED ở mọi thời điểm (Hình 5.11 – bên trái). Sau khi nắm vững tư duy máy trạng thái này, sinh viên có thể rút gọn thêm bằng bảng trạng thái (mảng cấu trúc) khi số bước tăng lên nhiều.

<div align="center">

![Sơ đồ máy trạng thái LED tuần tự và vòng đời Soft Timer hai chế độ One-Shot và Auto-Reload](../images/ch05/fig_05_led_fsm_softtimer.png)

*Hình 5.11 – Máy trạng thái điều khiển LED tuần tự (`LED_Step_t`, trái) và vòng đời bộ định thời mềm `Soft Timer` hỗ trợ hai chế độ `One-Shot` và `Auto-Reload` (phải).*

</div>

> [!NOTE] **Kiến thức mở rộng: Tạo trễ micro-giây bằng đọc `SysTick->VAL` và 5 giới hạn thực tế**
> Do HAL mặc định chỉ cung cấp độ phân giải `1 ms`, một số tài liệu minh họa cách đọc trực tiếp thanh ghi `SysTick->VAL` (Khối ④) để ước lượng trễ cỡ chục micro-giây mà không làm sai lệch `uwTick`:
> ```c
> void Delay_us_Ext(uint32_t us) {
>     uint32_t ticks_per_us  = SystemCoreClock / 1000000U; /* Chỉ đúng khi CLKSOURCE = HCLK */
>     uint32_t total_ticks   = us * ticks_per_us;
>     uint32_t start_tick    = SysTick->VAL;
>     uint32_t elapsed_ticks = 0U;
>
>     while (elapsed_ticks < total_ticks) {
>         uint32_t current_tick = SysTick->VAL;
>         if (current_tick > start_tick) {
>             elapsed_ticks += (SysTick->LOAD - current_tick) + start_tick + 1U;
>         } else {
>             elapsed_ticks += (start_tick - current_tick);
>         }
>         start_tick = current_tick;
>     }
> }
> ```
> **Tuy nhiên, đây chỉ là ví dụ minh họa sự thay đổi của `VAL`, không phải kỹ thuật định thời chính để ứng dụng**, vì 5 lý do: (1) không thể tùy tiện cấu hình lại SysTick đang phục vụ HAL; (2) phải tự bù tràn qua `LOAD` và phụ thuộc `CLKSOURCE` (`HCLK` hay `HCLK/8`); (3) nếu vòng đọc bị chậm có thể bỏ lỡ nhiều chu kỳ nạp lại gây tính sai thời gian; (4) bất kỳ ngắt nào xen vào đều làm kéo dài thời gian trễ; (5) sai số còn phụ thuộc mã máy và mức tối ưu trình biên dịch. Khi cần định thời hoặc tạo xung micro-giây ổn định, **luôn dùng Timer ngoại vi (`TIMx`, Chương 7)**.

### 5.5.3 Xây dựng module Soft Timer

Khi chương trình có nhiều công việc định kỳ độc lập (nhiều LED, quét phím, timeout giao tiếp), việc quản lý hàng loạt biến `prev_tick` rời rạc sẽ khiến mã nguồn khó kiểm soát. Ta đóng gói cơ chế so sánh mốc thời gian thành module **Soft Timer** (`soft_timer.h` / `soft_timer.c`) theo 3 quy tắc tổ chức:
1. **Tách rời nguồn tick qua macro `SOFT_TIMER_GET_TICK()`:** Mặc định dùng `HAL_GetTick()`; khi làm bài tập Mức 3 thuần CMSIS chỉ cần đổi 2 dòng sang `my_systick.h` và `MySysTick_GetTick()`.
2. **Kiểm tra tham số hợp lệ (`NULL` và `period == 0U`):** Nếu `period == 0U`, bộ định thời sẽ hết hạn ngay ở mỗi vòng lặp; do đó `SoftTimer_Start()` kiểm tra tham số và trả về trạng thái `1U` (hợp lệ) hoặc `0U` (lỗi).
3. **Tách rõ trường trạng thái và chế độ:** Gồm `start_tick` (mốc bắt đầu chu kỳ hiện tại), `period` (chu kỳ ms), `mode` (`One-Shot` hoặc `Auto-Reload`), `enable` (`1`: đang chạy, `0`: dừng) và `expired` (`1`: đã đến hạn).

```c
/* ==================== FILE: soft_timer.h ==================== */
#ifndef SOFT_TIMER_H
#define SOFT_TIMER_H

#include <stdint.h>
#include <stddef.h>

/* Mặc định dùng HAL. Với bài tập Mức 3 thuần CMSIS, đổi 2 dòng dưới thành:
 * #include "my_systick.h"
 * #define SOFT_TIMER_GET_TICK()  MySysTick_GetTick()
 */
#include "stm32f4xx_hal.h"
#define SOFT_TIMER_GET_TICK()     HAL_GetTick()

typedef enum {
    SOFT_TIMER_ONESHOT = 0,       /* Hết hạn 1 lần rồi tự dừng (enable = 0) */
    SOFT_TIMER_AUTORELOAD         /* Hết hạn sẽ nạp mốc mới để lặp chu kỳ kế tiếp */
} SoftTimerMode_t;

typedef struct {
    uint32_t        start_tick;   /* Mốc thời gian bắt đầu chu kỳ hiện tại (ms) */
    uint32_t        period;       /* Chu kỳ cần đợi (ms, bắt buộc > 0) */
    SoftTimerMode_t mode;         /* Chế độ One-Shot hoặc Auto-Reload */
    uint8_t         enable;       /* 1: Đang chạy, 0: Đang dừng */
    uint8_t         expired;      /* 1: Đã hết hạn, 0: Chưa hết hạn */
} SoftTimer_Type;

uint8_t SoftTimer_Start(SoftTimer_Type *timer, uint32_t period, SoftTimerMode_t mode);
void    SoftTimer_Check(SoftTimer_Type *timer);
uint8_t SoftTimer_IsExpired(SoftTimer_Type *timer);
void    SoftTimer_Restart(SoftTimer_Type *timer);
void    SoftTimer_Stop(SoftTimer_Type *timer);

#endif /* SOFT_TIMER_H */
```

```c
/* ==================== FILE: soft_timer.c ==================== */
#include "soft_timer.h"

uint8_t SoftTimer_Start(SoftTimer_Type *timer, uint32_t period, SoftTimerMode_t mode) {
    if ((timer == NULL) || (period == 0U)) {
        return 0U;   /* Từ chối con trỏ NULL hoặc chu kỳ bằng 0 */
    }
    timer->period     = period;
    timer->mode       = mode;
    timer->start_tick = SOFT_TIMER_GET_TICK();
    timer->enable     = 1U;
    timer->expired    = 0U;
    return 1U;
}

void SoftTimer_Check(SoftTimer_Type *timer) {
    if ((timer == NULL) || (timer->enable == 0U) || (timer->expired == 1U)) {
        return;
    }
    if ((uint32_t)(SOFT_TIMER_GET_TICK() - timer->start_tick) >= timer->period) {
        timer->expired = 1U;
        if (timer->mode == SOFT_TIMER_ONESHOT) {
            timer->enable = 0U;   /* Tự dừng ngay sau lần hết hạn duy nhất */
        }
    }
}

uint8_t SoftTimer_IsExpired(SoftTimer_Type *timer) {
    if (timer == NULL) {
        return 0U;
    }
    return timer->expired;
}

void SoftTimer_Restart(SoftTimer_Type *timer) {
    if ((timer == NULL) || (timer->period == 0U)) {
        return;
    }
    uint32_t now = SOFT_TIMER_GET_TICK();

    if (timer->mode == SOFT_TIMER_AUTORELOAD) {
        timer->start_tick += timer->period;   /* Cộng dồn mốc chuẩn để chống trôi chu kỳ */
        if ((uint32_t)(now - timer->start_tick) >= timer->period) {
            timer->start_tick = now;          /* Chính sách bỏ chu kỳ lỡ: đồng bộ lại theo now */
        }
        timer->enable = 1U;
    } else {
        timer->start_tick = now;              /* One-Shot: chỉ xóa cờ, muốn chạy lại gọi Start */
    }
    timer->expired = 0U;
}

void SoftTimer_Stop(SoftTimer_Type *timer) {
    if (timer == NULL) {
        return;
    }
    timer->enable  = 0U;
    timer->expired = 0U;
}
```

### 5.5.4 `One-Shot` và `Auto-Reload`

Trước khi đưa Soft Timer vào bộ điều phối tác vụ, cần phân biệt hai chế độ vận hành cơ bản của bộ định thời mềm (Hình 5.11 – bên phải và Bảng 5.16):

| Chế độ | Nguyên lý vận hành | Ví dụ ứng dụng điển hình trên Kit F4VE |
| :--- | :--- | :--- |
| **`SOFT_TIMER_ONESHOT`** | Đếm đủ `period` một lần duy nhất, dựng `expired = 1` rồi tự đặt `enable = 0` để dừng | Nhấn `WK_UP` (`PA0`) bật LED1 (`PA6`) sáng đúng `3 s` rồi tự tắt; hoặc giới hạn timeout chờ khung tin |
| **`SOFT_TIMER_AUTORELOAD`** | Sau mỗi lần hết hạn, gọi `SoftTimer_Restart()` để nạp mốc mới và lặp lại chu kỳ kế tiếp | Đảo trạng thái LED2 (`PA7`) đều đặn mỗi `500 ms`; quét chống dội nút `K1` (`PE3`) mỗi `20 ms` |

*Bảng 5.16 – Phân biệt chế độ `One-Shot` và `Auto-Reload` trong module Soft Timer.*

#### Cơ chế chống trôi chu kỳ và chính sách khi trễ nhiều chu kỳ

Trong `SoftTimer_Restart()` ở chế độ `Auto-Reload`, lệnh `timer->start_tick += timer->period;` cộng dồn theo mốc lý tưởng để tránh trễ phát hiện của vòng `while (1)` tích lũy dần làm trôi chu kỳ trung bình. Tuy nhiên, nếu một sự cố nào đó khiến chương trình xử lý quá chậm vượt quá nhiều chu kỳ `period`, hệ thống phải chọn rõ một trong hai chính sách:
1. **Chạy bù từng chu kỳ bị bỏ lỡ:** Giữ nguyên `start_tick += period`, khiến tác vụ bị gọi dồn dập nhiều lần liên tiếp.
2. **Bỏ qua các chu kỳ đã trễ và đồng bộ lại theo `now`:** Kiểm tra `if ((uint32_t)(now - timer->start_tick) >= timer->period) { timer->start_tick = now; }`.

Với các ứng dụng cơ bản (điều khiển LED, quét phím, gửi trạng thái), **chính sách thứ hai** (đã cài đặt trong `soft_timer.c`) đơn giản, an toàn và tránh hiện tượng tác vụ chạy bù dồn bất thường.

Ví dụ kết hợp cả hai chế độ `One-Shot` và `Auto-Reload` trên Kit F4VE:

```c
static SoftTimer_Type s_led1_oneshot;     /* Tắt LED1 sau 3 000 ms kể từ lúc nhấn WK_UP */
static SoftTimer_Type s_led2_periodic;    /* Đảo LED2 định kỳ mỗi 500 ms */

void App_SoftTimer_DemoInit(void) {
    LED1_OFF();
    LED2_OFF();
    SoftTimer_Start(&s_led2_periodic, 500U, SOFT_TIMER_AUTORELOAD);
}

void App_SoftTimer_DemoLoop(void) {
    /* Nhấn WK_UP (PA0, Active-High): bật LED1 và kích hoạt bộ đếm One-Shot 3 giây */
    if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
        LED1_ON();
        SoftTimer_Start(&s_led1_oneshot, 3000U, SOFT_TIMER_ONESHOT);
    }

    SoftTimer_Check(&s_led1_oneshot);
    if (SoftTimer_IsExpired(&s_led1_oneshot)) {
        LED1_OFF();
        s_led1_oneshot.expired = 0U;      /* Đã xử lý xong sự kiện One-Shot */
    }

    SoftTimer_Check(&s_led2_periodic);
    if (SoftTimer_IsExpired(&s_led2_periodic)) {
        SoftTimer_Restart(&s_led2_periodic);
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7); /* Đảo PA7 mỗi 500 ms -> chu kỳ chớp 1 s */
    }
}
```

### 5.5.5 Cooperative Scheduler *(Nội dung mở rộng – Tầng 3)*

Phần này thuộc **Tầng 3 (Mở rộng)** nhằm giới thiệu cách kết hợp mảng `SoftTimer_Type` với **con trỏ hàm (`void (*Task_Handler)(void)`)** để quản lý gọn nhiều tác vụ định kỳ trong một vòng lặp chính duy nhất (Hình 5.12). Sinh viên cần hoàn thành vững chắc Mục 5.1 – 5.5.4 trước khi mở rộng sang phần này.

<div align="center">

![Kiến trúc Bộ điều phối tác vụ hợp tác Cooperative Scheduler chạy tuần tự trên một Stack duy nhất](../images/ch05/fig_05_cooperative_scheduler.png)

*Hình 5.12 – Mô hình Bộ điều phối tác vụ hợp tác (**Cooperative Scheduler**) duyệt mảng `SoftTimer_Type` và gọi các `Task_Handler()` tuần tự trên một Stack duy nhất.*

</div>

```c
#include <stddef.h>
#include "soft_timer.h"

typedef struct {
    SoftTimer_Type timer;                 /* Bộ định thời mềm gắn với từng tác vụ */
    void (*Task_Handler)(void);           /* Con trỏ hàm tới hàm xử lý tác vụ */
} Task_Multi_Type;

/* Lưu ý chu kỳ LED: đảo trạng thái mỗi 500 ms tạo chu kỳ sáng-tắt hoàn chỉnh là 1 000 ms (1 s) */
static void Task_BlinkLED1(void)  { HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); }
/* Đảo trạng thái mỗi 700 ms tạo chu kỳ sáng-tắt hoàn chỉnh là 1 400 ms (1,4 s) */
static void Task_BlinkLED2(void)  { HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7); }
static void Task_ScanButton(void) { /* Quét và chống dội nút K1 (PE3) mỗi 20 ms */ }

#define TOTAL_TASKS 3U
static Task_Multi_Type s_tasks[TOTAL_TASKS];

void Task_System_Init(void) {
    SoftTimer_Start(&s_tasks[0].timer, 500U, SOFT_TIMER_AUTORELOAD);
    s_tasks[0].Task_Handler = Task_BlinkLED1;

    SoftTimer_Start(&s_tasks[1].timer, 700U, SOFT_TIMER_AUTORELOAD);
    s_tasks[1].Task_Handler = Task_BlinkLED2;

    SoftTimer_Start(&s_tasks[2].timer, 20U,  SOFT_TIMER_AUTORELOAD);
    s_tasks[2].Task_Handler = Task_ScanButton;
}

void Task_Scheduler_Run(void) {
    for (size_t i = 0U; i < TOTAL_TASKS; i++) {
        SoftTimer_Check(&s_tasks[i].timer);
        if (SoftTimer_IsExpired(&s_tasks[i].timer)) {
            SoftTimer_Restart(&s_tasks[i].timer);
            if (s_tasks[i].Task_Handler != NULL) {
                s_tasks[i].Task_Handler();
            }
        }
    }
}
```

> [!IMPORTANT] **Phân biệt chu kỳ đảo trạng thái và chu kỳ chớp hoàn chỉnh của LED:**
> Hàm `HAL_GPIO_TogglePin()` chỉ **đảo trạng thái chân** mỗi lần được gọi (`Sáng → Tắt` hoặc `Tắt → Sáng`). Do đó, nếu `Task_BlinkLED1()` được gọi mỗi `500 ms`, LED1 sáng `500 ms` rồi tắt `500 ms` — **chu kỳ sáng–tắt hoàn chỉnh là `1 000 ms` (`1 s`)**, không phải `500 ms`.

> [!WARNING] **Sáu đặc trưng phân biệt Cooperative Scheduler với RTOS và bốn tình huống biên:**
> - **Bản chất Cooperative Scheduler (không phải RTOS):** (1) Không có chuyển ngữ cảnh bằng phần cứng; (2) mọi tác vụ chạy tuần tự trong `while (1)` trên **một Stack duy nhất**; (3) tác vụ tự trả quyền CPU khi hàm kết thúc; (4) một tác vụ chạy quá lâu sẽ làm trễ toàn bộ các tác vụ đứng sau; (5) **không được đặt `HAL_Delay()` dài** bên trong `Task_Handler()`; (6) **không dùng vòng lặp chờ vô hạn** trong bất kỳ tác vụ nào.
> - **Bốn tình huống biên cần kiểm soát:** (a) *Hai tác vụ hết hạn cùng một mốc tick* sẽ chạy tuần tự theo chỉ số `i = 0, 1, 2...`; (b) *một tác vụ chiếm thời gian dài* kéo lệch thời điểm chạy của các tác vụ sau; (c) *trễ vượt nhiều chu kỳ* được xử lý bằng chính sách đồng bộ `start_tick = now` trong `SoftTimer_Restart()`; (d) *tràn `uint32_t` sau `49,7` ngày* được đảm bảo nhờ phép trừ không dấu với `period < 2³¹ ms`.

---

## 5.6 Tổng kết, câu hỏi và bài tập

### 5.6.1 Kiến thức cốt lõi và định hướng chuyển tiếp

Chương 5 không chỉ trình bày cách tạo trễ, mà trang bị phương pháp **xây dựng và quản lý trục thời gian** cho toàn bộ chương trình nhúng:
1. **Phần cứng và thanh ghi (Tầng 1):** SysTick là bộ đếm lùi 24-bit trong lõi Cortex-M4 (khác với Timer ngoại vi `TIMx`), gồm 4 thanh ghi tại SCS (`0xE000 E010` – `0xE000 E01C`). Công thức `LOAD = T · F_SysTick - 1` chỉ hợp lệ khi `1 ≤ N ≤ 2²⁴`. Cần phân biệt 3 sự kiện: dựng `COUNTFLAG`, phát yêu cầu ngoại lệ và CPU thực thi `SysTick_Handler()`, đồng thời lưu ý hiệu ứng đọc `CTRL` xóa `COUNTFLAG` khi Debug.
2. **CMSIS, HAL Time-Base và Debugger (Tầng 1–2):** Nắm vững cả Polling (Busy-Wait, độc quyền SysTick) lẫn Interrupt (`SysTick_Config()`, `my_systick.h/.c` có kiểm tra giới hạn 24-bit), đối chiếu trực tiếp sang HAL (`HAL_InitTick`, `HAL_IncTick`, `HAL_GetTick`, `HAL_Delay`), tránh Deadlock ưu tiên ngắt và kiểm chứng đầy đủ bằng Debugger.
3. **Tư duy Non-Blocking và Soft Timer (Tầng 2–3):** Dùng mốc thời gian với phép trừ không dấu `(uint32_t)(now - start) >= period`, máy trạng thái `switch-case`, module Soft Timer (`One-Shot` và `Auto-Reload`) và hiểu giới hạn của Cooperative Scheduler.

> [!NOTE] **Tiêu chí hoàn thành Chương 5 và mạch chuyển tiếp sang Chương 6 – Chương 7:**
> - **Tiêu chí đạt chuẩn:** Sinh viên tự cấu hình được SysTick, tính đúng chu kỳ có kiểm tra giới hạn 24-bit, giải thích được hoạt động các thanh ghi, kiểm chứng được bằng Debugger và viết được chương trình điều khiển ít nhất **hai tác vụ độc lập không dùng `HAL_Delay()` trong `while (1)`**.
> - **Mạch kiến thức tiếp theo:** Chương 3 (*C và Bare-Metal*) → Chương 4 (*GPIO*) → Chương 5 (*SysTick và trục thời gian*) → **Chương 6 (*NVIC và EXTI*: quản lý nhiều nguồn ngắt, thứ tự ưu tiên và xử lý sự kiện ngoại vi)** → **Chương 7 (*Timer ngoại vi*: định thời chính xác µs/s, đếm sự kiện, PWM, Input Capture, Output Compare)**.

### 5.6.2 Câu hỏi lý thuyết và tính toán

#### Nhóm A – Bài tập kiến thức và tính toán cơ sở (`BT5.1–BT5.5`)

| Mã bài | Yêu cầu | Năng lực đánh giá |
| :-: | :--- | :--- |
| **BT5.1** | Xác định địa chỉ vật lý, offset và tên gọi tương ứng (CMSIS / PM0214 / DUI 0553A) của bốn thanh ghi SysTick. | Hiểu Memory Map vùng SCS |
| **BT5.2** | Trình bày chức năng và quyền truy cập (R/W, chỉ đọc, tự xóa khi đọc) của 4 bit chức năng trong `SysTick->CTRL`. | Hiểu cấu trúc thanh ghi |
| **BT5.3** | Tính giá trị `LOAD` (hệ thập phân và thập lục phân) cho: (a) `1 ms` tại `168 MHz`; (b) `10 ms` tại `HCLK/8 = 21 MHz`; (c) `100 ms` tại `16 MHz`; (d) kiểm tra khả năng tạo trực tiếp `1 s` tại `168 MHz` và `21 MHz`. | Vận dụng công thức & kiểm tra điều kiện `1 ≤ N ≤ 2²⁴` |
| **BT5.4** | Xác định chu kỳ tối đa của SysTick với `HCLK = 168 MHz` (`CLKSOURCE = 1` và `CLKSOURCE = 0`) và giải thích vì sao cần đếm mềm để tạo khoảng `1 s`. | Hiểu giới hạn 24-bit |
| **BT5.5** | Phân tích ưu/nhược điểm của Polling và Interrupt trong bài toán đảo LED1 `500 ms` kết hợp đọc nút `K1` (`PE3`). | Hiểu phương pháp lập trình |

*Bảng 5.17 – Nhóm bài tập kiến thức và tính toán nền tảng (`BT5.1–BT5.5`).*

#### Câu hỏi vấn đáp kiểm tra độ hiểu sâu

1. **Câu 1 (Ba sự kiện cuối chu kỳ):** Phân biệt thời điểm dựng cờ `COUNTFLAG`, thời điểm phát sinh yêu cầu ngoại lệ SysTick và thời điểm CPU bắt đầu thực thi `SysTick_Handler()`. Vì sao không nên vẽ `SysTick_Handler()` trùng khít với sườn `1 → 0` của `VAL`?
2. **Câu 2 (Hiệu ứng phụ của `COUNTFLAG`):** Cờ `COUNTFLAG` tự xóa trong những trường hợp nào? Vì sao khi mở cửa sổ *System Viewer / SFRs* lúc chạy từng bước ở chế độ Polling, ta có thể không quan sát thấy `COUNTFLAG = 1`?
3. **Câu 3 (Khởi tạo HAL):** Trong cấu hình CubeMX phổ biến có `HAL_Init()` chạy trước `SystemClock_Config()`, vì sao đặt breakpoint tại `HAL_InitTick()` lại thấy hàm chạy 2 lần với hai giá trị `SysTick->LOAD` khác nhau (`15 999` và `167 999`)?
4. **Câu 4 (Chẩn đoán Deadlock):** Giả sử `EXTI3` có ưu tiên `5`, còn SysTick có ưu tiên mặc định `15` (cấu hình 4 bit ưu tiên). Giải thích vì sao gọi `HAL_Delay(100)` trong `EXTI3_IRQHandler()` làm treo hệ thống, và nêu cách thiết kế ISR đúng.
5. **Câu 5 (Tràn `uint32_t`):** Biến `uwTick` kiểu `uint32_t` tràn sau bao lâu (nhịp `1 ms`)? Tính giá trị biểu thức `(uint32_t)(0x00000004U - 0xFFFFFFFAU)` và nêu điều kiện của `period` để phép so sánh không dấu luôn đúng.
6. **Câu 6 (Tách chu kỳ LED và chế độ Soft Timer):** Nếu `HAL_GPIO_TogglePin()` được gọi mỗi `500 ms` thì chu kỳ sáng–tắt hoàn chỉnh của LED là bao nhiêu? Phân biệt chế độ `One-Shot` và `Auto-Reload` của `SoftTimer_Type`.

> [!TIP] **Gợi ý đối chiếu nhanh (tự kiểm tra trước khi vấn đáp):**
> 1. `COUNTFLAG` dựng và yêu cầu ngoại lệ phát sinh ngay tại phần cứng ở sườn `1 → 0`; còn thời điểm CPU vào `SysTick_Handler()` trễ một khoảng `Δt` tùy lệnh đang chạy, trạng thái cấm ngắt và các ISR ưu tiên cao hơn đang thực thi.
> 2. `COUNTFLAG` tự xóa khi đọc `SysTick->CTRL` hoặc ghi bất kỳ giá trị nào vào `SysTick->VAL`. Cửa sổ SFRs đọc `CTRL` qua cổng Debug nên có thể vô tình xóa mất cờ trước khi mã nguồn kiểm tra.
> 3. Lần 1 trong `HAL_Init()`, chip đang chạy `HSI = 16 MHz` (`LOAD = 15 999`); lần 2 trong `HAL_RCC_ClockConfig()` sau khi PLL lên `168 MHz`, HAL cập nhật `SystemCoreClock` và gọi lại `HAL_InitTick()` (`LOAD = 167 999`).
> 4. Số nhỏ là ưu tiên cao hơn nên SysTick (`15`) không thể chen ngang `EXTI3` (`5`) để tăng `uwTick`, làm vòng chờ trong `HAL_Delay()` chạy vô hạn. Cách đúng: chỉ đặt cờ `volatile` trong ISR và xử lý trễ ở `main()`.
> 5. Tràn sau `2³² ms ≈ 49,71` ngày. `0x00000004U - 0xFFFFFFFAU = 10U` (`10 ms`). Điều kiện: `period < 2³¹ ms` (≈ `24,8` ngày).
> 6. Chu kỳ sáng–tắt hoàn chỉnh là `1 000 ms` (`1 s`). `One-Shot` chạy 1 lần rồi tự đặt `enable = 0`; `Auto-Reload` nạp mốc chu kỳ kế tiếp để lặp liên tục.

### 5.6.3 Bài tập Debugger (`Q5.1–Q5.9`)

Sinh viên hoàn thành 4 bài khảo sát cơ bản **`Q5.1–Q5.4`** (Bảng 5.7, Mục 5.2.4) cùng 5 bài khảo sát mở rộng **`Q5.5–Q5.9`** tại Bảng 5.18. **Yêu cầu nộp bài:** Nộp đầy đủ **bảng ghi giá trị đo/quan sát kèm lời giải thích kỹ thuật**, không chỉ nộp ảnh chụp màn hình rời rạc.

| Bài | Đối tượng khảo sát | Thao tác thực hiện trên Keil MDK / STM32CubeIDE | Yêu cầu ghi nhận & Giải thích |
| :-: | :--- | :--- | :--- |
| **Q5.5** | `g_msTick` (CMSIS) | Theo dõi `g_msTick` tại hai vị trí: trong `SysTick_Handler()` và trong `main()` qua *Watch / Live Expressions*. | Ghi giá trị ở 5 lần dừng liên tiếp; chứng minh dữ liệu được truyền từ ngữ cảnh ngắt ra `main()`. |
| **Q5.6** | Ảnh hưởng của Breakpoint | Đặt breakpoint trong `SysTick_Handler()`, đo thời gian thực (bằng đồng hồ ngoài) giữa 5 lần nhấn *Run (F5)* so với mốc `g_msTick`. | Giải thích vì sao dừng CPU bằng breakpoint làm sai lệch thời gian thực tế so với thời gian phần cứng đếm khi chạy tự do. |
| **Q5.7** | Thay đổi `LOAD` | Đổi `LOAD` của `my_systick` lần lượt tương ứng `1 ms`, `2 ms` và `5 ms`; đo chu kỳ đảo LED1 (`PA6`). | Lập bảng so sánh giá trị `LOAD` lý thuyết và chu kỳ LED đo thực tế (chú ý phân biệt thời gian đảo và chu kỳ sáng–tắt). |
| **Q5.8** | `uwTick` và thay đổi clock (HAL) | Đặt breakpoint sau `HAL_Init()`, sau `SystemClock_Config()` và trong `while (1)`; ghi bảng 3 thời điểm theo mẫu Bảng 5.11. | So sánh `SystemCoreClock`, `LOAD` và tốc độ tăng `uwTick`; chứng minh sự thay đổi `LOAD` khi PLL được kích hoạt. |
| **Q5.9** | Đối chiếu CMSIS ↔ HAL | Chạy lần lượt bài `my_systick` (CMSIS) và bài HAL Time-Base ở cùng `168 MHz`; ghi giá trị `CTRL`, `LOAD`, `VAL`, `SHPR[11]`. | Lập bảng đối chiếu 2 cột và giải thích vì sao cấu hình thanh ghi phần cứng cuối cùng giữa hai cách lập trình là tương đồng. |

*Bảng 5.18 – Năm bài tập khảo sát Debugger mở rộng (`Q5.5–Q5.9`), tiếp nối `Q5.1–Q5.4` ở Bảng 5.7.*

### 5.6.4 Bài tập lập trình phân tầng

Các bài tập ứng dụng trên **Kit F4VE** (`LED1 = PA6`, `LED2 = PA7` Active-Low; `K1 = PE3` Active-Low; `WK_UP = PA0` Active-High) được phân làm 4 mức tương ứng với 3 tầng kiến thức:

1. **Mức 1 – Cơ bản *(Tầng 1: Tạo nhịp thời gian và điều khiển LED mức CMSIS)*:**
   - Viết hai phiên bản điều khiển LED1 (`PA6`) và LED2 (`PA7`): (a) dùng `Delay_ms_Polling()` theo cơ chế Polling; (b) dùng ngắt SysTick `1 ms` với thư viện `my_systick.h/.c` (có kiểm tra giới hạn 24-bit trong `MySysTick_Init()`).
   - Kiểm chứng giá trị `CTRL`, `LOAD`, `VAL`, `g_msTick` trên Debugger theo `Q5.1–Q5.5`.

2. **Mức 2 – Vận dụng *(Tầng 2: Điều khiển nhiều tác vụ không chặn bằng `HAL_GetTick()`)*:**
   - Cấu hình hệ thống `168 MHz` bằng STM32CubeMX + HAL, **không sử dụng `HAL_Delay()` trong `while (1)`**.
   - Điều khiển đồng thời: LED1 (`PA6`) đảo trạng thái mỗi `300 ms` (chu kỳ sáng–tắt `600 ms`), LED2 (`PA7`) đảo trạng thái mỗi `700 ms` (chu kỳ sáng–tắt `1 400 ms`), nút `K1` (`PE3`, chống dội `20 ms`) tạm dừng hoặc chạy tiếp LED2.
   - *Tiêu chí kiểm chứng:* Nhấn `K1` phản hồi tức thời bất kể thời điểm sáng/tắt của hai LED; hoàn thành `Q5.8–Q5.9` trên Debugger.

3. **Mức 3 – Nâng cao *(Tầng 3: Xây dựng và kiểm chứng module Soft Timer)*:**
   - Tự hoàn thiện cặp tệp `soft_timer.h` / `soft_timer.c` hỗ trợ đủ `SOFT_TIMER_ONESHOT` và `SOFT_TIMER_AUTORELOAD`, có kiểm tra `NULL` và `period == 0U`, cấu hình `SOFT_TIMER_GET_TICK()` dùng `MySysTick_GetTick()` (không gọi `HAL_GetTick()` hay `HAL_Delay()`).
   - Viết bài kiểm tra mô phỏng tình huống tràn biến 32-bit (khởi tạo giá trị thử nghiệm gần `0xFFFFFFF0U`) và ứng dụng trên Kit F4VE: nhấn `WK_UP` (`PA0`) bật LED1 sáng đúng `3 s` rồi tự tắt (`One-Shot`), trong khi LED2 đảo trạng thái liên tục mỗi `500 ms` (`Auto-Reload`).

4. **Thử thách mở rộng *(Tầng 3: Cooperative Scheduler)*:**
   - Xây dựng `Cooperative Scheduler` quản lý mảng tác vụ bằng con trỏ hàm (`size_t`, có kiểm tra `Task_Handler != NULL`) chạy song song 4 tác vụ không chặn: quét chống dội nút `K1` (`20 ms`), điều khiển LED1 (`500 ms`), điều khiển LED2 (`700 ms`) và một tác vụ gửi chuỗi trạng thái đơn giản qua UART ở mức không chặn mỗi `1 000 ms` (không tích hợp ADC hay DMA ở chương này).
   - *Tiêu chí kiểm chứng:* Chứng minh hệ thống hoạt động ổn định, không có `HAL_Delay()` trong mọi `Task_Handler()` và phân tích độ trễ khi hai tác vụ cùng đến hạn.

### 5.6.5 Tài liệu tham khảo

1. STMicroelectronics, *PM0214 Programming Manual: STM32 Cortex-M4 MCUs and MPUs programming manual*, Section 4.5 (SysTick timer, STK).
2. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 7 (RCC for STM32F405xx/07xx – Figure 21: Clock tree, trang 218).
3. ARM Limited, *Cortex-M4 Devices Generic User Guide (ARM DUI 0553A)*, Section 4.4 (System timer, SysTick).
4. STMicroelectronics, *STM32CubeF4 MCU Package (v1.27.x / v1.28.x)* — `Drivers/STM32F4xx_HAL_Driver` (`stm32f4xx_hal.c`, `stm32f4xx_hal.h`, `stm32f4xx_hal_cortex.h`) và `Drivers/CMSIS/Include/core_cm4.h`.
5. Sơ đồ nguyên lý phần cứng Kit STM32F407VET6 (F4VE): LED1 (`D1 – PA6`), LED2 (`D3 – PA7`) Active-Low; nút `WK_UP` (`PA0`) Active-High; nút `K0` (`PE4`), `K1` (`PE3`) Active-Low.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab 05A - Delay chinh xac dung SysTick Bare-metal va HAL|Lab 05A: Delay chính xác dùng SysTick Bare-metal và HAL]]** để so sánh cấu hình thanh ghi CMSIS với HAL và đo chu kỳ trên Logic Analyzer.
> - Xem **[[Lab 05B - Non-blocking Soft Timer va Da nhiem|Lab 05B: Non-blocking Soft Timer và Đa nhiệm]]** để thực hành xây dựng bộ định thời mềm không chặn và điều phối nhiều tác vụ song song trên Kit F4VE.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 04 - Cổng vào ra đa năng GPIO và Điều khiển cơ bản|← Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 06 - Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI|Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_05 #systick #cmsis #hal_tick #non_blocking #soft_timer #debugger
