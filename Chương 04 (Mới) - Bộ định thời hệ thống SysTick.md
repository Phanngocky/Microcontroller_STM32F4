> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 03: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản](Chương%2003%20(Mới)%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 05: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI →](Chương%2005%20(Mới)%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md)

---

# Chương 4: Bộ định thời hệ thống (SysTick)

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này trình bày cách xây dựng và quản lý trục thời gian chuẩn cho hệ thống nhúng dựa trên bộ định thời lõi 24-bit **SysTick** của ARM Cortex-M4 theo ba tầng kiến thức rõ ràng:
> - **Tầng 1 – Nền tảng phần cứng & CMSIS (Bắt buộc):** Kiến trúc 5 khối **①–⑤**, 4 thanh ghi (`CTRL`, `LOAD`, `VAL`, `CALIB`), công thức tính `LOAD` kèm kiểm tra giới hạn 24-bit, phân biệt SysTick với Timer ngoại vi và lập trình Polling/Interrupt mức CMSIS.
> - **Tầng 2 – Vận dụng chính trên lớp (Bắt buộc):** Cơ chế **HAL Time-Base** (`HAL_InitTick`, `HAL_IncTick`, `HAL_GetTick`, `HAL_Delay`), kiểm chứng thanh ghi và chẩn đoán lỗi trên **Debugger**, tư duy **Non-Blocking** an toàn tràn `uint32_t` và module **Soft Timer** cơ bản (`One-Shot`, `Auto-Reload`).
> - **Tầng 3 – Mở rộng *(Đọc thêm / Tự học)*:** Bộ điều phối **Cooperative Scheduler** trên Kit F4VE (chỉ dùng LED và nút nhấn).

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có khả năng:
> 1. Phân biệt rõ **SysTick** (bộ định thời tích hợp trong lõi Cortex-M4) với **Timer ngoại vi** (`TIMx` ở Chương 6) và **Soft Timer** (cơ chế phần mềm).
> 2. Giải thích kiến trúc 5 khối **①–⑤**, 4 thanh ghi (`CTRL`, `LOAD`, `VAL`, `CALIB`) và phân biệt 3 sự kiện cuối chu kỳ: dựng `COUNTFLAG`, phát yêu cầu ngoại lệ và CPU vào `SysTick_Handler()`.
> 3. Tính `LOAD` theo `T = (LOAD + 1) / F_SysTick` có kiểm tra số nguyên dương và giới hạn 24-bit (`1 ≤ N ≤ 2²⁴`), triển khai được Polling và Interrupt mức CMSIS.
> 4. Giải thích luồng **HAL Time-Base**, sử dụng đúng `HAL_GetTick()` / `HAL_Delay()`, tránh Deadlock trong ISR và kiểm chứng thanh ghi SysTick trên **Keil Debugger**.
> 5. Chuyển đổi tư duy từ **Blocking** sang **Non-Blocking** với phép trừ không dấu `(uint32_t)(now - prev_tick) >= period` và vận dụng module **Soft Timer** (`One-Shot`, `Auto-Reload`) điều khiển nhiều tác vụ LED/nút nhấn độc lập.

> [!NOTE] **Kiến thức tiên quyết và Phạm vi 1 buổi học (Buổi 06):**
> - **Kế thừa theo khung mới:** **Chương 01** cung cấp Clock Tree chuẩn (`HCLK = 168 MHz`); **Chương 02** cung cấp C nhúng (`volatile`, `static`, con trỏ); **Chương 03** cung cấp cấu hình GPIO, LED1 (`PA6`), LED2 (`PA7`) Active-Low và nút nhấn `WK_UP` (`PA0`), `K0` (`PE4`), `K1` (`PE3`) trên Kit F4VE.
> - **Giới hạn phạm vi:** Chỉ giới thiệu SysTick phát sinh System Exception và kết nối NVIC ở mức cần thiết; quản lý ưu tiên ngắt chuyên sâu học ở **Chương 05 (NVIC/EXTI)** và Timer ngoại vi học ở **Chương 06 (Timers)**.
> - **Hai phương án tách biệt:** **HAL Time-Base** là phương pháp triển khai ứng dụng chính trên lớp; phần CMSIS tự viết (`my_systick.h/.c`) dùng để minh họa nguyên lý thanh ghi trong một project độc lập — **tuyệt đối không chạy đồng thời cả hai trong cùng một project**.
> - **Liên kết thực hành:** Kiểm chứng qua **Lab4a** (Delay chính xác & đo chu kỳ) và **Lab4b** (Non-Blocking & Soft Timer).

---

## 4.1 Kiến trúc phần cứng và hệ thống thanh ghi SysTick

### 4.1.1 Tổng quan và nguyên lý hoạt động của SysTick

Mọi lõi ARM Cortex-M đều tích hợp sẵn bộ định thời hệ thống **System Tick Timer (SysTick)** nằm ngay bên trong lõi xử lý và kết nối tới **NVIC** (**Hình 4.1**). Trong kiến trúc Cortex-M4, SysTick phát sinh ngoại lệ hệ thống **Exception #15**; trong chuẩn CMSIS, nó được biểu diễn bằng hằng số **`SysTick_IRQn = -1`** (số âm vì đây là **System Exception**, không phải ngắt ngoại vi `IRQn ≥ 0`).

Điểm cốt lõi cần nắm: **SysTick không phải là một Timer ngoại vi (`TIMx`) của STM32F407**. Nhờ bản đồ thanh ghi đồng nhất trên mọi vi điều khiển Cortex-M, SysTick là nguồn tạo trục thời gian (tick) lý tưởng cho HAL hoặc RTOS.

<div align="center">

![Vị trí bộ định thời SysTick tích hợp trong lõi ARM Cortex-M4 kết nối trực tiếp NVIC](images/ch04/fig_4_1_systick_in_cortex_m4.png)

*Hình 4.1 – Vị trí bộ định thời SysTick bên trong lõi ARM Cortex-M4 và kết nối tới NVIC (Phỏng theo kiến trúc ARM Cortex-M4 / ST PM0214).*

</div>

Về phần cứng, SysTick là **bộ đếm lùi 24-bit tự động nạp lại (24-bit Auto-Reload Down Counter)**. Để đối chiếu giữa phần cứng, thanh ghi và mã nguồn, cấu trúc SysTick được phân tách thành 5 khối chức năng **①–⑤** trên **Hình 4.2** *(lưu ý: `LOAD` và `VAL` là các thanh ghi gắn trực tiếp với bộ đếm ②; việc tách 5 khối phục vụ đối chiếu chức năng, không phải 5 mạch phần cứng độc lập hoàn toàn)*:

<div align="center">

![Sơ đồ khối kiến trúc và luồng tín hiệu của bộ định thời SysTick với 5 khối đánh số 1 đến 5](images/ch04/fig_4_2_systick_block_diagram.png)

*Hình 4.2 – Sơ đồ phân khối chức năng **①–⑤** và luồng tín hiệu của SysTick trên STM32F407 (Phỏng theo ST PM0214, Mục 4.5 và ARM DUI 0553A, Mục 4.4).*

</div>

1. **Khối ① – Chọn nguồn clock (`MUX`):** Chọn qua bit `CTRL.CLKSOURCE` (Bit 2). Với cấu hình STM32F407 của giáo trình: `CLKSOURCE = 1` chọn xung lõi **`HCLK` (`168 MHz`)**, `CLKSOURCE = 0` chọn **`HCLK/8` (`21 MHz`)** *(đây là thông số cấu hình trên STM32F407 đang dùng, không phải giới hạn chung cho mọi chip Cortex-M4)*.
2. **Khối ② – Bộ đếm lùi 24-bit:** Giảm `1` mỗi xung clock hợp lệ khi `CTRL.ENABLE = 1`.
3. **Khối ③ – Thanh ghi nạp lại (`SysTick->LOAD`, 24-bit):** Lưu giá trị `RELOAD [23:0]` (`0` đến `0x00FF FFFF`) để bộ đếm nạp lại tự động bằng phần cứng ở đầu chu kỳ mới.
4. **Khối ④ – Thanh ghi giá trị đếm hiện tại (`SysTick->VAL`, 24-bit):** Đọc giá trị đếm tức thời `[23:0]`; ghi bất kỳ giá trị nào vào `VAL` đều xóa `VAL = 0` và xóa `COUNTFLAG`.
5. **Khối ⑤ – Khối điều khiển, trạng thái và yêu cầu ngắt (`SysTick->CTRL`):** Chứa `ENABLE`, `TICKINT`, `CLKSOURCE`, `COUNTFLAG` và đường gửi yêu cầu `Exception #15` tới NVIC.

#### Trình tự phần cứng cuối chu kỳ và phân biệt 3 sự kiện

Khi `ENABLE = 1`, bộ đếm lùi tuần hoàn: tại xung nhịp chuyển `1 → 0`, phần cứng **kết thúc chu kỳ**, **dựng cờ `COUNTFLAG = 1`**, đồng thời **phát yêu cầu ngoại lệ `Exception #15`** nếu `TICKINT = 1`; ở xung nhịp kế tiếp, bộ đếm **tự nạp lại giá trị `LOAD` theo cơ chế phần cứng** (nên 1 chu kỳ gồm đúng `LOAD + 1` xung). Cần phân biệt rạch ròi (**Hình 4.3**):
- **Dựng `COUNTFLAG` & Phát yêu cầu ngoại lệ:** Xảy ra ngay tại phần cứng ở sườn kết thúc chu kỳ.
- **CPU thực thi `SysTick_Handler()`:** Xảy ra **sau độ trễ `Δt`**, phụ thuộc lệnh đang chạy, cờ cấm ngắt `PRIMASK` và các ngắt ưu tiên cao hơn.

<div align="center">

![Giản đồ thời gian 3 đường tín hiệu SysTick VAL, cờ COUNTFLAG và thời điểm CPU chạy SysTick Handler](images/ch04/fig_4_3_systick_counting_timing.png)

*Hình 4.3 – Giản đồ thời gian phân biệt bộ đếm `SysTick->VAL`, cờ `COUNTFLAG`, yêu cầu ngoại lệ và thời điểm CPU vào `SysTick_Handler()` sau độ trễ `Δt` (Phỏng theo ST PM0214, Mục 4.5).*

</div>

### 4.1.2 Bản đồ bộ nhớ và các thanh ghi SysTick

Bốn thanh ghi SysTick nằm trong vùng **System Control Space (SCS)** từ `0xE000 E010` đến `0xE000 E01C` (**Hình 4.4**, **Bảng 4.1**). Các tên `CTRL/LOAD/VAL/CALIB` (CMSIS `core_cm4.h`), `STK_*` (ST PM0214) và `SYST_*` (ARM DUI 0553A) đều chỉ **cùng bốn thanh ghi vật lý**:

<div align="center">

![Bản đồ 4 thanh ghi 32-bit CTRL, LOAD, VAL, CALIB của bộ định thời SysTick](images/ch04/fig_4_4_systick_register_map.png)

*Hình 4.4 – Bản đồ 4 thanh ghi 32-bit (`CTRL`, `LOAD`, `VAL`, `CALIB`) của SysTick tại vùng địa chỉ SCS (Phỏng theo ST PM0214, Mục 4.5.6).*

</div>

| Offset | Địa chỉ vật lý | CMSIS-Core | ST PM0214 / ARM DUI 0553A | Khối | Chức năng chính |
| :-: | :-: | :-: | :--- | :-: | :--- |
| `+0x00` | `0xE000 E010` | `SysTick->CTRL` | `STK_CTRL` / `SYST_CSR` | **①, ②, ⑤** | Bật đếm (`ENABLE`), bật ngắt (`TICKINT`), chọn clock (`CLKSOURCE`), cờ `COUNTFLAG` |
| `+0x04` | `0xE000 E014` | `SysTick->LOAD` | `STK_LOAD` / `SYST_RVR` | **③** | Giá trị nạp lại 24-bit `[23:0]` (`0` đến `0x00FF FFFF`) |
| `+0x08` | `0xE000 E018` | `SysTick->VAL` | `STK_VAL` / `SYST_CVR` | **④** | Giá trị đếm tức thời `[23:0]` (ghi bất kỳ xóa về `0` và xóa `COUNTFLAG`) |
| `+0x0C` | `0xE000 E01C` | `SysTick->CALIB` | `STK_CALIB` / `SYST_CALIB` | *Ngoài ①–⑤* | Thông tin hiệu chuẩn `10 ms` (`TENMS`, `SKEW`, `NOREF` – chỉ đọc) |

*Bảng 4.1 – Bản đồ 4 thanh ghi SysTick trong vùng địa chỉ SCS.*

> [!NOTE] **Lưu ý về thanh ghi `CALIB`:** Chỉ sử dụng `TENMS` khi phần cứng thực sự cung cấp giá trị hợp lệ (phải kiểm tra cờ `NOREF` và `SKEW`); không mặc định đây là nguồn thời gian chuẩn trên mọi chip. Trên STM32F407, luôn tính `LOAD` từ `SystemCoreClock`.

| Khối | Thanh ghi & Bit | Hàm/Thao tác CMSIS-Core | Hàm bọc HAL (`stm32f4xx_hal_cortex.h`) / Time-Base |
| :---: | :--- | :--- | :--- |
| **①** | `CTRL.CLKSOURCE` (Bit 2) | `SysTick->CTRL \|= SysTick_CTRL_CLKSOURCE_Msk` | `HAL_SYSTICK_CLKSourceConfig()` |
| **②** | `CTRL.ENABLE` (Bit 0) | `SysTick->CTRL \|= SysTick_CTRL_ENABLE_Msk` | Được bật tự động bên trong `HAL_SYSTICK_Config()` |
| **③** | `LOAD[23:0]` | `SysTick->LOAD = ticks - 1U` | `HAL_SYSTICK_Config(ticks)` *(bọc quanh `SysTick_Config`)* |
| **④** | `VAL[23:0]` | `SysTick->VAL = 0U` | Không có hàm bọc riêng; đọc trực tiếp `SysTick->VAL` |
| **⑤** | `CTRL.TICKINT` (Bit 1), `COUNTFLAG` (Bit 16) | `SysTick_Config()`, `SysTick_Handler()`, `SysTick_IRQn` | `HAL_InitTick()`, `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()` |

*Bảng 4.2 – Đối chiếu 5 khối SysTick với thanh ghi, CMSIS-Core (`SysTick_Config`) và hàm bọc HAL (`HAL_SYSTICK_Config` – không đồng nhất hai API này).*

<div align="center">

![Cấu trúc 32-bit thanh ghi điều khiển và trạng thái SysTick CTRL](images/ch04/fig_4_5_systick_ctrl_register.png)

*Hình 4.5 – Cấu trúc 32-bit và mặt nạ bit CMSIS của thanh ghi `SysTick->CTRL` (Phỏng theo ST PM0214, Mục 4.5.1).*

</div>

> [!WARNING] **Hiệu ứng phụ của `COUNTFLAG` khi Debug:**
> Bit `COUNTFLAG` (Bit 16) **tự xóa về `0` khi đọc `SysTick->CTRL`** (hoặc ghi vào `SysTick->VAL`). Khi mở cửa sổ *System Viewer / SFRs* trên Debugger, tùy cách IDE và probe debug truy cập thanh ghi mà thao tác làm mới cửa sổ có thể đọc `CTRL` qua SWD và vô tình xóa mất `COUNTFLAG` trước khi lệnh C kịp kiểm tra (không khẳng định mọi IDE luôn xóa cờ giống nhau).

### 4.1.3 Cơ sở toán học, tính `LOAD` và ví dụ từng bước

Một chu kỳ SysTick gồm đúng `N = LOAD + 1` xung nhịp. Với chu kỳ `T` (giây) và tần số xung `F_SysTick` (Hz) lấy từ nhánh *to Cortex System timer* (**Hình 4.6**):

$$
N = T \cdot F_{\text{SysTick}}, \qquad \text{LOAD} = N - 1 = T \cdot F_{\text{SysTick}} - 1
$$

**Điều kiện hợp lệ bắt buộc:** `N` phải là **số nguyên dương** và thỏa **`1 ≤ N ≤ 2²⁴ = 16 777 216`** (`0 ≤ LOAD ≤ 0x00FF FFFF`). Nếu `T · F_SysTick` không chia hết thành số nguyên, SysTick sẽ có sai số làm tròn (cần chọn lại tần số hoặc chu kỳ phù hợp).

<div align="center">

![Trích sơ đồ cây xung nhịp RM0090 Rev 21 Figure 21 nhánh AHB Prescaler và bộ chia 8 tới Cortex System timer](images/ch04/fig_4_6_systick_clock_branch.png)

*Hình 4.6 – Nhánh cấp xung `HCLK` và `HCLK/8` (*to Cortex System timer*) tới SysTick (Phỏng theo RM0090 Rev 21, Figure 21, trang 218).*

</div>

#### Ví dụ quy trình 5 bước tính `LOAD` cho nhịp `1 ms` trên Kit F4VE:
1. **Xác định nguồn clock:** Chọn `CLKSOURCE = 1` (`HCLK`).
2. **Xác định tần số `F_SysTick`:** Theo Chương 1, `HCLK = 168 MHz = 168 000 000 Hz`.
3. **Tính số xung `N`:** $N = 0{,}001\text{ s} \times 168\,000\,000\text{ Hz} = 168\,000$ (số nguyên dương).
4. **Kiểm tra giới hạn 24-bit:** `1 ≤ 168 000 ≤ 16 777 216` → **Hợp lệ**.
5. **Xác định giá trị ghi `LOAD`:** $\text{LOAD} = 168\,000 - 1 = 167\,999$ (`0x02903F`).

| Nguồn clock SysTick | Tần số `F_SysTick` | `LOAD` cho `1 ms` | Chu kỳ tối đa tại `LOAD = 0xFFFFFF` *(giới hạn thanh ghi, không phải mặc định)* |
| :--- | :---: | :---: | :---: |
| `HSI` mặc định (`16 MHz`, `CLKSOURCE = 1`) | `16 MHz` | `15 999` (`0x003E7F`) | ≈ `1,0486 s` |
| `PLL` chuẩn Kit F4VE (`168 MHz`, `CLKSOURCE = 1`) | `168 MHz` | `167 999` (`0x02903F`) | ≈ `99,86 ms` |
| `PLL` chia 8 (`168 MHz`, `CLKSOURCE = 0`) | `21 MHz` | `20 999` (`0x005207`) | ≈ `798,92 ms` |

*Bảng 4.3 – Giá trị `LOAD` chuẩn `1 ms` và giới hạn chu kỳ tối đa 24-bit trên STM32F407.*

*(Lưu ý: Không thể tạo trực tiếp `T = 1 s` bằng 1 chu kỳ SysTick ở `168 MHz` hay `21 MHz` vì `N` đều vượt `16 777 216`; phải tạo nhịp `1 ms` rồi đếm `1 000` lần bằng biến phần mềm.)*

### 4.1.4 Phân biệt SysTick, Timer ngoại vi và Soft Timer

| Tiêu chí | **SysTick** | **Timer ngoại vi (`TIMx` – Chương 6)** | **Soft Timer (Mục 4.5)** |
| :--- | :--- | :--- | :--- |
| **Bản chất** | Bộ định thời phần cứng **trong lõi Cortex-M4** | Bộ định thời phần cứng **trên bus APB1/APB2** | **Cơ chế phần mềm** dùng chung mốc thời gian (`uwTick`), *không có bộ đếm phần cứng riêng* |
| **Độ rộng** | `24-bit` đếm lùi, không có `PSC` | `16-bit` / `32-bit`, có `PSC`, `ARR`, kênh OC/IC/PWM | Mảng `struct` trong SRAM |
| **Mục đích** | Trục thời gian hệ thống (`1 ms`), `HAL_GetTick()` | Định thời µs/s, đếm xung, PWM, Input Capture | Quản lý nhiều tác vụ định kỳ tốc độ thấp |

*Bảng 4.4 – Phân biệt SysTick (lõi), Timer ngoại vi (`TIMx`) và Soft Timer (phần mềm).*

---

## 4.2 Tính toán `LOAD`, Polling và Interrupt bằng CMSIS

### 4.2.1 Chế độ Polling (Busy-Wait)

Ở chế độ Polling (`TICKINT = 0`), CPU đọc lặp `COUNTFLAG` trong `SysTick->CTRL` cho tới khi đủ số chu kỳ `ms`. Hàm dưới đây chỉ sử dụng khi SysTick lấy clock từ `HCLK` (`CLKSOURCE = 1`), `SystemCoreClock` phản ánh đúng `HCLK` thực tế, và **độc quyền quản lý SysTick** *(tuyệt đối không gọi trong dự án dùng HAL Time-Base)*:

```c
uint8_t Delay_ms_Polling(uint32_t ms) {
    uint32_t ticks = SystemCoreClock / 1000U;        /* Giả thiết CLKSOURCE = HCLK và chia hết 1000 */
    if ((ticks == 0U) || (ticks > 0x01000000U)) {
        return 0U;                                   /* Lỗi: vượt giới hạn 24-bit */
    }
    SysTick->CTRL = 0U;                              /* Chiếm quyền và dừng SysTick */
    SysTick->LOAD = ticks - 1U;
    SysTick->VAL  = 0U;
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_ENABLE_Msk;

    while (ms > 0U) {
        while ((SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk) == 0U) {
            /* Busy-Wait: CPU bị giữ kín tại đây */
        }
        ms--;
    }
    SysTick->CTRL = 0U;
    return 1U;
}
```

### 4.2.2 Chế độ Interrupt (`SysTick_Config`) và thư viện minh họa `my_systick.h/.c`

Để giải phóng CPU, ta bật `TICKINT = 1` (**Hình 4.7**). Khi hết chu kỳ, `SysTick_Handler()` (tên cố định trong bảng vector) được gọi để tăng biến đếm tick. **Quy tắc vàng:** `SysTick_Handler()` phải cực ngắn, tuyệt đối không gọi `HAL_Delay()` hay hàm chờ chặn bên trong ISR.

<div align="center">

![Luồng phát sinh ngoại lệ SysTick qua NVIC tới SysTick Handler và liên kết thư viện my_systick tới GPIOA BSRR](images/ch04/fig_4_7_interrupt_flow_cmsis.png)

*Hình 4.7 – Luồng xử lý ngắt SysTick (`TICKINT → NVIC → SysTick_Handler()`) và tách biệt giữa tạo nhịp (`g_msTick`) với điều khiển LED (`GPIOA->BSRR`).*

</div>

Hàm chuẩn CMSIS-Core **`SysTick_Config(uint32_t ticks)`** nhận **số xung `ticks`** (không phải `LOAD`), kiểm tra giới hạn 24-bit, nạp `LOAD = ticks - 1U`, đặt ưu tiên thấp nhất qua `NVIC_SetPriority(SysTick_IRQn, (1UL << __NVIC_PRIO_BITS) - 1UL)` (`15` trên STM32F407), xóa `VAL = 0` và bật `CTRL = 0x07`.

Khi xây dựng thư viện độc lập **`my_systick.h/.c`** để hiểu cách đóng gói thanh ghi *(chỉ dùng trong project độc lập, không dùng chung với HAL Time-Base)*, tham số tần số cần đặt rõ là `hclk_hz` (vì hàm dùng `CLKSOURCE = HCLK`), kiểm tra khả năng chia hết/giới hạn 24-bit và **chủ động thiết lập `NVIC_SetPriority()`**:

```c
/* ==================== FILE: my_systick.h ==================== */
#ifndef MY_SYSTICK_H
#define MY_SYSTICK_H
#include "stm32f4xx.h"

uint8_t  MySysTick_Init(uint32_t hclk_hz); /* Độc quyền SysTick, CLKSOURCE = HCLK */
uint32_t MySysTick_GetTick(void);
void     MySysTick_DelayMs(uint32_t ms);   /* Lưu ý: vẫn là hàm chờ chặn Blocking/Busy-Wait */
#endif
```

```c
/* ==================== FILE: my_systick.c ==================== */
#include "my_systick.h"

static volatile uint32_t g_msTick = 0U; /* volatile bắt buộc vì ISR ghi, main() đọc */

uint8_t MySysTick_Init(uint32_t hclk_hz) {
    if ((hclk_hz < 1000U) || ((hclk_hz % 1000U) != 0U)) {
        return 0U; /* Tránh sai số chia nguyên nếu hclk_hz không chia hết cho 1000 */
    }
    uint32_t ticks = hclk_hz / 1000U;
    if (ticks > 0x01000000U) { return 0U; }  /* Vượt giới hạn 24-bit */

    SysTick->CTRL = 0U;
    SysTick->LOAD = ticks - 1U;
    SysTick->VAL  = 0U;
    g_msTick      = 0U;
    NVIC_SetPriority(SysTick_IRQn, (1UL << __NVIC_PRIO_BITS) - 1UL); /* Mức ưu tiên 15 */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_TICKINT_Msk | SysTick_CTRL_ENABLE_Msk;
    return 1U;
}

uint32_t MySysTick_GetTick(void) { return g_msTick; }

/* Dù dùng ngắt cập nhật g_msTick, MySysTick_DelayMs() vẫn là Blocking/Busy-Wait */
void MySysTick_DelayMs(uint32_t ms) {
    uint32_t start = g_msTick;
    while ((uint32_t)(g_msTick - start) < ms) { }
}

void SysTick_Handler(void) { g_msTick++; }
```

*(Lưu ý khi gọi trong `main.c`: `MySysTick_Init(168000000U)` chỉ đúng **sau khi** hệ thống đã cấu hình `HCLK = 168 MHz` theo Chương 1; nếu chạy HSI mặc định phải truyền `16000000U`.)*

| Tiêu chí so sánh | `SysTick_Config(uint32_t ticks)` (Chuẩn CMSIS-Core) | `MySysTick_Init(uint32_t hclk_hz)` (Thư viện tự viết) |
| :--- | :--- | :--- |
| **Tham số đầu vào** | Số xung đếm `ticks` (mọi chu kỳ hợp lệ) | Tần số `hclk_hz` (cố định tạo nhịp `1 ms`) |
| **Kiểm tra chia hết `1000`** | Không (người gọi tự tính `ticks`) | Có kiểm tra `(hclk_hz % 1000U) == 0U` |
| **Quản lý biến tick & ISR** | Không tích hợp (tự viết `SysTick_Handler()`) | Tích hợp sẵn `g_msTick`, `MySysTick_GetTick()`, `SysTick_Handler()` |
| **Mức ưu tiên NVIC** | Tự đặt mức thấp nhất `(1 << __NVIC_PRIO_BITS) - 1` | Tự đặt mức thấp nhất tương ứng (`15`) |

*Bảng 4.5 – So sánh hàm chuẩn `SysTick_Config()` và thư viện minh họa `MySysTick_Init()`.*

| Tiêu chí | Chế độ Polling (`TICKINT = 0`) | Chế độ Interrupt (`TICKINT = 1`) |
| :--- | :--- | :--- |
| **Hiệu suất CPU** | Giữ kín CPU 100% (Busy-Wait) | CPU rảnh giữa các ngắt để xử lý tác vụ khác |
| **Mở rộng đa tác vụ** | Khó mở rộng, dễ bỏ sót nút nhấn | Nền tảng cho HAL Time-Base, Non-Blocking, Soft Timer |

*Bảng 4.6 – So sánh nhanh chế độ Polling và Interrupt.*

---

## 4.3 Cơ chế HAL Time-Base (Phương pháp triển khai chính)

Trong dự án **STM32CubeMX / HAL**, thư viện dùng SysTick làm nguồn **HAL Time-Base** mặc định (`1 kHz` = `1 ms`, biến `uwTick`) qua nhánh `168 MHz` (**Hình 4.8** và **Hình 4.9**).

<div align="center">

![Cấu hình nhánh xung nhịp To Cortex System timer đạt 168 MHz trên giao diện Clock Configuration của STM32CubeMX](images/ch04/fig_4_8_4_9_cubemx_systick_168mhz.png) &nbsp;&nbsp; ![Luồng ánh xạ 3 lớp HAL Time-Base, CMSIS và thanh ghi SysTick](images/ch05/fig_05_8_hal_systick_timebase_flow.png)

*Hình 4.8 & Hình 4.9 – Nhánh `168 MHz` cho SysTick trên CubeMX và luồng ánh xạ 3 lớp của HAL Time-Base (Tự vẽ theo STM32CubeF4 HAL).*

</div>

### 4.3.1 Khởi tạo SysTick trong HAL (`HAL_Init()` và `HAL_InitTick()`)

Trong cấu hình phổ biến do CubeMX sinh ra (`HAL_Init()` chạy trước `SystemClock_Config()` và Time-Base dùng SysTick), SysTick được cấu hình 2 lần *(sinh viên cần kiểm tra trực tiếp `stm32f4xx_hal.c` của gói STM32CubeF4 đang dùng vì thao tác bật Prefetch/Cache Flash phụ thuộc các macro trong `stm32f4xx_hal_conf.h`)*:
1. **Trong `HAL_Init()`:** Cấu hình Flash theo `stm32f4xx_hal_conf.h`, đặt `NVIC_PRIORITYGROUP_4` và gọi `HAL_InitTick(TICK_INT_PRIORITY)` khi chip đang chạy `HSI = 16 MHz` (`LOAD = 15 999`).
2. **Trong `SystemClock_Config()` → `HAL_RCC_ClockConfig()`:** Sau khi lên `168 MHz`, HAL gọi lại `HAL_InitTick(uwTickPrio)` để nạp `LOAD = 167 999` (`0x2903F`), `CTRL = 0x07`, `SHPR[11] = 0xF0`.

*(Ghi chú mở rộng: Hàm `HAL_InitTick()` được khai báo `__weak` để khi tích hợp hệ điều hành như FreeRTOS dùng SysTick cho kernel, CubeMX có thể chuyển HAL Timebase Source sang `TIM6`/`TIM7` mà không xung đột.)*

```c
/* Mã tham chiếu rút gọn hàm __weak HAL_InitTick() trong stm32f4xx_hal.c */
__weak HAL_StatusTypeDef HAL_InitTick(uint32_t TickPriority) {
    if (HAL_SYSTICK_Config(SystemCoreClock / (1000U / uwTickFreq)) > 0U) {
        return HAL_ERROR;
    }
    if (TickPriority < (1UL << __NVIC_PRIO_BITS)) {
        HAL_NVIC_SetPriority(SysTick_IRQn, TickPriority, 0U);
        uwTickPrio = TickPriority;
    } else {
        return HAL_ERROR;
    }
    return HAL_OK;
}
```

### 4.3.2 Luồng dữ liệu `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()`

Luồng vận hành chuẩn của HAL Time-Base đi theo một chiều duy nhất:
```text
[Phần cứng SysTick 1 ms] ──► [SysTick_Handler()] ──► [HAL_IncTick()] ──► [biến uwTick] ──► [HAL_GetTick()] ──► [Ứng dụng Non-Blocking / HAL_Delay()]
```

- **`HAL_IncTick()`:** Ở cấu hình mặc định `1 kHz`, `uwTickFreq = 1U` nên `uwTick` tăng `1` mỗi tick (`1 ms`); khi đổi tần số tick, bước tăng `uwTickFreq` đổi tương ứng để giữ nguyên đơn vị mili-giây.
- **`HAL_GetTick()`:** Trả về giá trị `uwTick` hiện tại (đơn vị `ms`).
- **`HAL_Delay(Delay)`:** Cộng thêm `uwTickFreq` vào `wait` để bảo đảm thời gian chờ thực tế **không ngắn hơn** `Delay`, sau đó chạy vòng `while ((HAL_GetTick() - tickstart) < wait)` — **đây vẫn là vòng lặp chờ chặn CPU (Blocking)**.

### 4.3.3 Callback và lỗi Deadlock trong ISR

- **`SysTick_Handler()` trong `stm32f4xx_it.c`:** Tùy phiên bản CubeMX/STM32CubeF4 mà hàm gọi `HAL_IncTick()` hoặc gọi thêm `HAL_SYSTICK_IRQHandler()` (hàm gọi `__weak HAL_SYSTICK_Callback()`). Luôn mở `stm32f4xx_it.c` kiểm tra trước khi dùng `HAL_SYSTICK_Callback()`.
- **Lỗi Deadlock:** Với `NVIC_PRIORITYGROUP_4`, số ưu tiên nhỏ hơn là khẩn cấp hơn. SysTick mặc định ở mức `15` (thấp nhất). Nếu một ngắt `EXTI` có ưu tiên `5` gọi `HAL_Delay(100)`, SysTick không thể chen ngang để tăng `uwTick`, làm vòng `while` treo vĩnh viễn. **Kết luận bắt buộc: Không gọi hàm chờ chặn trong bất kỳ ISR nào, kể cả khi cấu hình ưu tiên hiện tại chưa gây Deadlock.**

---

## 4.4 API, Kiểm chứng Debugger và Chẩn đoán lỗi

### 4.4.1 Bảng tra cứu API HAL Time-Base và CMSIS

| Nhóm API | Hàm tiêu biểu | Vai trò chính |
| :--- | :--- | :--- |
| **HAL Time-Base** (`stm32f4xx_hal.h`) | `HAL_InitTick()`, `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()` | Khởi tạo, cập nhật, đọc trục thời gian `uwTick` và tạo trễ chặn |
| **Tạm dừng Tick** (`stm32f4xx_hal.h`) | `HAL_SuspendTick()`, `HAL_ResumeTick()` | Xóa/bật `CTRL.TICKINT` *(ngừng tăng `uwTick`, bộ đếm phần cứng vẫn chạy; dùng khi vào Sleep Mode – đọc thêm)* |
| **Cortex/CMSIS bọc** (`stm32f4xx_hal_cortex.h`) | `HAL_SYSTICK_Config()`, `HAL_SYSTICK_CLKSourceConfig()`, `HAL_SYSTICK_IRQHandler()` | Hàm bọc trực tiếp xuống thanh ghi lõi SysTick và gọi `HAL_SYSTICK_Callback()` |

*Bảng 4.7 – Phân nhóm API HAL Time-Base và API Cortex/CMSIS *(các hàm mở rộng như `HAL_SetTickFreq`/`HAL_GetTickFreq` tra cứu thêm trong `stm32f4xx_hal.h`)**.*

### 4.4.2 Chẩn đoán 6 lỗi điển hình trên Debugger

| STT | Hiện tượng quan sát | Nguyên nhân gốc | Cách kiểm tra & Khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | `HAL_Delay()` treo cứng | Gọi `HAL_Delay()` trong ISR ưu tiên cao hơn/bằng SysTick, hoặc thiếu `HAL_IncTick()` | Xem *Watch*: `uwTick` đứng yên; chuyển xử lý trễ ra `main()`. |
| 2 | Tick không tăng dù `ENABLE = 1` | `TICKINT = 0`, `PRIMASK = 1`, hoặc `SysTick_Handler()` không khớp vector | Kiểm tra `SysTick->CTRL[1]`, `PRIMASK` và đặt breakpoint trong `SysTick_Handler()`. |
| 3 | Chu kỳ sai sau khi đổi clock | Chuyển `SYSCLK` lên `168 MHz` nhưng quên nạp lại `LOAD` (`15 999` → `167 999`) | Kiểm tra `SystemCoreClock` và `SysTick->LOAD` trên SFRs. |
| 4 | Lỗi *multiple definition* hoặc xung đột cấu hình | Dùng đồng thời `my_systick.c` và HAL Time-Base (`stm32f4xx_it.c`) | Tách thành hai project độc lập; chỉ giữ một bộ quản lý SysTick. |
| 5 | `SysTick_Config()` trả `1` (hoặc `MySysTick_Init()` trả `0`) | Số xung vượt giới hạn 24-bit (`> 16 777 216`) hoặc không chia hết | Dùng nhịp `1 ms` và đếm mềm bằng biến. |
| 6 | Sai chu kỳ sau `49,7` ngày hoặc `Callback` không chạy | So sánh trực tiếp `>=` bị lỗi tràn `uint32_t`; hoặc `stm32f4xx_it.c` chưa gọi `HAL_SYSTICK_IRQHandler()` | Luôn dùng `(uint32_t)(now - start) >= period`; kiểm tra `stm32f4xx_it.c`. |

*Bảng 4.8 – Sáu lỗi tiêu biểu khi lập trình và gỡ lỗi SysTick.*

---

## 4.5 Ứng dụng định thời không chặn và Soft Timer

### 4.5.1 Blocking, Non-Blocking và an toàn tràn `uint32_t`

Xét bài toán trên Kit F4VE: **LED1 (`PA6`)** nháy mốc `500 ms`, **LED2 (`PA7`)** nháy mốc `700 ms`, nút **`K1` (`PE3`)** tạm dừng/chạy tiếp LED2. Nếu dùng `HAL_Delay(500)` rồi `HAL_Delay(700)` trước khi gọi `Button_Process()`, thời gian phản hồi nút nhấn có thể bị trễ tới **`~1 200 ms`** và các lần nhấn ngắn dễ bị bỏ sót (**Hình 4.10**).

<div align="center">

![So sánh khái niệm Cách A Blocking khóa CPU trong Delay với Cách B Non-Blocking luân phiên kiểm tra tác vụ](images/ch04/fig_4_10_blocking_vs_nonblocking.png)

*Hình 4.10 – So sánh luồng thực thi Blocking (Cách A) và Non-Blocking (Cách B) trong `while (1)`.*

</div>

| Phương pháp | Cơ chế hoạt động | Phản hồi sự kiện & Mở rộng |
| :--- | :--- | :--- |
| **Blocking (`HAL_Delay`)** | CPU chờ đứng trong vòng lặp suốt khoảng trễ | Trễ phản hồi tới tổng các khoảng `Delay`, dễ sót phím |
| **Interrupt Tick (`SysTick`)** | Ngắt định kỳ `1 ms` chỉ tăng biến `uwTick` | Tạo nhịp thời gian nền chính xác cho toàn hệ thống |
| **Non-Blocking (`HAL_GetTick`)** | Mỗi tác vụ tự kiểm tra `(uint32_t)(now - prev) >= period` và trả CPU ngay | Phản hồi tức thời, chạy đồng thời nhiều tác vụ độc lập |

*Bảng 4.9 – Phân biệt Blocking, Interrupt Tick và Non-Blocking.*

**An toàn tràn biến `uint32_t` sau `49,7` ngày:** Biến `uwTick` quay vòng từ `0xFFFFFFFF` về `0`. Phép trừ không dấu `(uint32_t)(HAL_GetTick() - prev_tick) >= period` luôn cho kết quả chính xác qua điểm tràn với **điều kiện bắt buộc `period < 2³¹ ms` (≈ `24,8` ngày)**.

### 4.5.2 Máy trạng thái điều khiển LED không chặn

Ví dụ chuẩn cho tư duy Non-Blocking: `LED_Sequence_Init()` **phải được gọi sau khi GPIO đã khởi tạo**. Lưu ý `s_led_prev_tick` chỉ là **mốc thời gian phần mềm của trạng thái hiện tại** (không phải bộ đếm phần cứng). Với `LED_STEP_1` (`500 ms`) → `LED_STEP_2` (`500 ms`) → `LED_STEP_OFF` (`1 000 ms`), **thời gian giữ mỗi trạng thái** là `500 ms`/`1 000 ms`, còn **chu kỳ hoàn chỉnh** cả chuỗi là `2 000 ms`. Cách gán `s_led_prev_tick = now` lấy thời điểm xử lý thực tế làm mốc mới nên có thể trôi nhẹ nếu vòng lặp chính bị chậm:

```c
typedef enum { LED_STEP_1 = 0, LED_STEP_2, LED_STEP_OFF } LED_Step_t;
static LED_Step_t s_led_step = LED_STEP_1;
static uint32_t   s_led_prev_tick = 0U;

void LED_Sequence_Init(void) { /* Gọi SAU khi đã khởi tạo GPIOA */
    LED1_ON(); LED2_OFF();
    s_led_step = LED_STEP_1;
    s_led_prev_tick = HAL_GetTick();
}

void LED_Sequence_Process(void) {
    uint32_t now = HAL_GetTick();
    switch (s_led_step) {
        case LED_STEP_1:
            if ((uint32_t)(now - s_led_prev_tick) >= 500U) {
                LED1_OFF(); LED2_ON();
                s_led_prev_tick = now; s_led_step = LED_STEP_2;
            }
            break;
        case LED_STEP_2:
            if ((uint32_t)(now - s_led_prev_tick) >= 500U) {
                LED2_OFF();
                s_led_prev_tick = now; s_led_step = LED_STEP_OFF;
            }
            break;
        case LED_STEP_OFF:
            if ((uint32_t)(now - s_led_prev_tick) >= 1000U) {
                LED1_ON();
                s_led_prev_tick = now; s_led_step = LED_STEP_1;
            }
            break;
        default: LED_Sequence_Init(); break;
    }
}
```

### 4.5.3 Module Soft Timer (`One-Shot` và `Auto-Reload`)

Để quản lý nhiều bộ định thời mềm mà không tạo nhiều biến `prev_tick` rời rạc, ta đóng gói thành `soft_timer.h/.c`. Vòng đời trạng thái của mỗi `SoftTimer_Type` (**Hình 4.11**):
- **`Disabled`** → gọi `SoftTimer_Start()` → **`Running`** (`enable = 1, expired = 0`).
- **`Running`** → chưa đủ `period` → tiếp tục **`Running`**.
- **`Running`** → đủ `period` (`One-Shot`) → **`Expired & Disabled`** (`expired = 1, enable = 0`).
- **`Running`** → đủ `period` (`Auto-Reload`) → **`Expired`** (`expired = 1`), sau khi xử lý sự kiện gọi `SoftTimer_Restart()` để nạp chu kỳ kế tiếp.

<div align="center">

![Sơ đồ máy trạng thái LED tuần tự và vòng đời Soft Timer hai chế độ One-Shot và Auto-Reload](images/ch04/fig_4_11_led_fsm_softtimer.png)

*Hình 4.11 – Máy trạng thái LED tuần tự (trái) và vòng đời trạng thái `Soft Timer` (`One-Shot` / `Auto-Reload`, phải).*

</div>

```c
/* ==================== FILE: soft_timer.h ==================== */
#ifndef SOFT_TIMER_H
#define SOFT_TIMER_H

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx_hal.h"

/* Trong dự án HAL chính dùng HAL_GetTick().
 * Chỉ đổi sang MySysTick_GetTick() trong project CMSIS độc lập (không dùng chung HAL). */
#define SOFT_TIMER_GET_TICK()  HAL_GetTick()

typedef enum { SOFT_TIMER_ONESHOT = 0, SOFT_TIMER_AUTORELOAD = 1 } SoftTimerMode_t;

typedef struct {
    uint32_t        start_tick;
    uint32_t        period;
    SoftTimerMode_t mode;
    uint8_t         enable;
    uint8_t         expired;
} SoftTimer_Type;

uint8_t SoftTimer_Start(SoftTimer_Type *timer, uint32_t period, SoftTimerMode_t mode);
void    SoftTimer_Check(SoftTimer_Type *timer);
uint8_t SoftTimer_IsExpired(const SoftTimer_Type *timer);
void    SoftTimer_Restart(SoftTimer_Type *timer); /* Chỉ dùng cho chu kỳ Auto-Reload */
void    SoftTimer_Stop(SoftTimer_Type *timer);
#endif
```

```c
/* ==================== FILE: soft_timer.c ==================== */
#include "soft_timer.h"

uint8_t SoftTimer_Start(SoftTimer_Type *timer, uint32_t period, SoftTimerMode_t mode) {
    /* Kiểm tra NULL, period > 0, period < 2^31 (an toàn tràn) và mode hợp lệ */
    if ((timer == NULL) || (period == 0U) || (period >= 0x80000000UL)) {
        return 0U;
    }
    if ((mode != SOFT_TIMER_ONESHOT) && (mode != SOFT_TIMER_AUTORELOAD)) {
        return 0U;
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
    if ((timer->mode != SOFT_TIMER_ONESHOT) && (timer->mode != SOFT_TIMER_AUTORELOAD)) {
        return;
    }
    if ((uint32_t)(SOFT_TIMER_GET_TICK() - timer->start_tick) >= timer->period) {
        timer->expired = 1U;
        if (timer->mode == SOFT_TIMER_ONESHOT) {
            timer->enable = 0U; /* One-Shot: tự dừng sau 1 lần hết hạn */
        }
    }
}

uint8_t SoftTimer_IsExpired(const SoftTimer_Type *timer) {
    return (timer != NULL) ? timer->expired : 0U;
}

/* Lưu ý ngữ nghĩa: Restart() chỉ dùng cho Auto-Reload; muốn chạy lại One-Shot phải gọi Start() */
void SoftTimer_Restart(SoftTimer_Type *timer) {
    if ((timer == NULL) || (timer->period == 0U) || (timer->mode != SOFT_TIMER_AUTORELOAD)) {
        return;
    }
    uint32_t now = SOFT_TIMER_GET_TICK();
    timer->start_tick += timer->period;
    if ((uint32_t)(now - timer->start_tick) >= timer->period) {
        timer->start_tick = now; /* Chính sách mặc định: bỏ chu kỳ trễ quá nhiều, đồng bộ lại now */
    }
    timer->enable  = 1U;
    timer->expired = 0U;
}

void SoftTimer_Stop(SoftTimer_Type *timer) {
    if (timer == NULL) { return; }
    timer->enable  = 0U;
    timer->expired = 0U;
}
```

### 4.5.4 Ứng dụng `One-Shot` và `Auto-Reload` (khởi động theo sự kiện nhấn)

> [!CAUTION] **Lỗi cần tránh với `One-Shot`:**
> Không được gọi `SoftTimer_Start(..., SOFT_TIMER_ONESHOT)` theo mức logic nút đang giữ (`HAL_GPIO_ReadPin(...) == SET`), vì khi người dùng giữ nút, `start_tick` bị nạp lại liên tục khiến `One-Shot` không bao giờ hết hạn. Phải khởi động theo **cạnh nhấn hợp lệ sau chống dội** (`Button_Update()` từ Chương 3):

```c
static SoftTimer_Type s_led1_oneshot;   /* Sáng LED1 đúng 3 000 ms khi có sự kiện nhấn WK_UP */
static SoftTimer_Type s_led2_periodic;  /* Đảo LED2 mỗi 500 ms (chu kỳ sáng-tắt 1 000 ms) */
static ButtonDeb_t    s_btn_wkup = { GPIOA, GPIO_PIN_0, GPIO_PIN_SET, false, false, 0U };

void App_SoftTimer_DemoInit(void) {
    LED1_OFF();
    LED2_OFF();
    Button_InitState(&s_btn_wkup);
    SoftTimer_Start(&s_led2_periodic, 500U, SOFT_TIMER_AUTORELOAD);
}

void App_SoftTimer_DemoLoop(void) {
    /* Chỉ kích hoạt One-Shot khi phát hiện cạnh nhấn hợp lệ sau chống dội */
    if (Button_Update(&s_btn_wkup, 20U) == BTN_EVT_PRESSED) {
        LED1_ON();
        SoftTimer_Start(&s_led1_oneshot, 3000U, SOFT_TIMER_ONESHOT);
    }

    SoftTimer_Check(&s_led1_oneshot);
    if (SoftTimer_IsExpired(&s_led1_oneshot)) {
        LED1_OFF();
        SoftTimer_Stop(&s_led1_oneshot); /* Xử lý xong One-Shot và xóa cờ expired nhất quán */
    }

    SoftTimer_Check(&s_led2_periodic);
    if (SoftTimer_IsExpired(&s_led2_periodic)) {
        SoftTimer_Restart(&s_led2_periodic);
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7);
    }
}
```

### 4.5.5 Cooperative Scheduler *(Đọc thêm / Mở rộng – Không bắt buộc)*

Bộ điều phối hợp tác (**Cooperative Scheduler**, **Hình 4.12**) kết hợp mảng `SoftTimer_Type` với con trỏ hàm để gọi tuần tự các tác vụ trên **một Stack duy nhất** *(không phải RTOS, không có chuyển ngữ cảnh phần cứng)*.

<div align="center">

![Kiến trúc Bộ điều phối tác vụ hợp tác Cooperative Scheduler chạy tuần tự trên một Stack duy nhất](images/ch04/fig_4_12_cooperative_scheduler.png)

*Hình 4.12 – Mô hình Bộ điều phối tác vụ hợp tác (`Cooperative Scheduler`) chạy tuần tự trên một Stack duy nhất.*

</div>

```c
typedef struct {
    SoftTimer_Type timer;
    void (*Task_Handler)(void);
} Task_Multi_Type;

static void Task_BlinkLED1(void)  { HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); } /* Chu kỳ chớp 1 000 ms */
static void Task_BlinkLED2(void)  { HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7); } /* Chu kỳ chớp 1 400 ms */
static void Task_ScanButton(void) { /* Gọi Button_Update(&s_btn_k1, 20U) xử lý nút K1 */ }

#define TOTAL_TASKS 3U
static Task_Multi_Type s_tasks[TOTAL_TASKS];

void Task_System_Init(void) {
    /* Gọi SAU khi đã khởi tạo GPIO và đặt LED1_OFF(), LED2_OFF() */
    (void)SoftTimer_Start(&s_tasks[0].timer, 500U, SOFT_TIMER_AUTORELOAD); s_tasks[0].Task_Handler = Task_BlinkLED1;
    (void)SoftTimer_Start(&s_tasks[1].timer, 700U, SOFT_TIMER_AUTORELOAD); s_tasks[1].Task_Handler = Task_BlinkLED2;
    (void)SoftTimer_Start(&s_tasks[2].timer, 20U,  SOFT_TIMER_AUTORELOAD); s_tasks[2].Task_Handler = Task_ScanButton;
}

void Task_Scheduler_Run(void) {
    for (size_t i = 0U; i < TOTAL_TASKS; i++) {
        SoftTimer_Check(&s_tasks[i].timer);
        if (SoftTimer_IsExpired(&s_tasks[i].timer)) {
            SoftTimer_Restart(&s_tasks[i].timer);
            if (s_tasks[i].Task_Handler != NULL) { s_tasks[i].Task_Handler(); }
        }
    }
}
```

---

## 4.6 Tổng kết, câu hỏi và bài tập

### 4.6.1 Tóm tắt 3 nhóm kiến thức cốt lõi

1. **Phần cứng SysTick:** Bộ đếm lùi 24-bit trong lõi Cortex-M4 (khác Timer ngoại vi `TIMx`), gồm `CTRL`, `LOAD`, `VAL`, `CALIB` tại `0xE000 E010+`; công thức `LOAD = T · F_SysTick - 1` với `1 ≤ N ≤ 2²⁴`.
2. **HAL Time-Base:** `HAL_InitTick` → `SysTick_Handler()` → `HAL_IncTick()` → `uwTick` → `HAL_GetTick()`. `HAL_Delay()` vẫn là vòng lặp chặn CPU và **cấm gọi trong ISR**.
3. **Định thời không chặn:** Dùng `(uint32_t)(now - start) >= period` (`period < 2³¹`) và module `SoftTimer_Type` (`One-Shot`, `Auto-Reload`) thay cho `HAL_Delay()` trong `while (1)`.

### 4.6.2 Câu hỏi và Bài tập trọng tâm

#### Bài tập tính toán (`BT4.1–BT4.4`)
- **BT4.1:** Xác định địa chỉ vật lý và ý nghĩa 4 thanh ghi SysTick; phân biệt `Exception #15` với `SysTick_IRQn = -1`.
- **BT4.2:** Tính `LOAD` (thập phân & hex) cho `1 ms` tại `168 MHz` (`CLKSOURCE = 1`) và `10 ms` tại `HCLK/8 = 21 MHz` (`CLKSOURCE = 0`).
- **BT4.3:** Tính chu kỳ tối đa tại `168 MHz` (`CLKSOURCE = 1` và `0`) và giải thích vì sao không tạo trực tiếp `1 s` bằng 1 chu kỳ SysTick.
- **BT4.4:** So sánh Polling và Interrupt qua bài toán đảo LED1 `500 ms` kết hợp đọc nút `K1` (`PE3`).

#### Câu hỏi vấn đáp (5 câu trọng tâm)
1. Vì sao khi mở cửa sổ *SFRs* trên Debugger ở chế độ Polling, ta có thể không thấy `COUNTFLAG = 1`?
2. Trong cấu hình CubeMX chuẩn, vì sao `HAL_InitTick()` nạp `LOAD = 15 999` rồi lại nạp `167 999`?
3. Giải thích lỗi Deadlock khi `EXTI` (ưu tiên `5`) gọi `HAL_Delay(100)` trong khi SysTick có ưu tiên `15`.
4. Tính `(uint32_t)(0x00000004U - 0xFFFFFFFAU)` và nêu điều kiện `period` để phép trừ không dấu đúng qua điểm tràn `49,7` ngày.
5. Phân biệt `One-Shot` và `Auto-Reload`; vì sao không được gọi `SoftTimer_Start(..., ONESHOT)` theo mức nút đang giữ?

#### Bài tập Debugger cốt lõi (`Q4.1–Q4.4`)
- **Q4.1:** Chạy `Delay_ms_Polling()`, quan sát `CTRL = 0x05`, `LOAD = 0x2903F`, `VAL` biến thiên và thử nghiệm hiệu ứng xóa `COUNTFLAG` khi mở/đóng SFRs.
- **Q4.2:** Chạy `MySysTick_Init(168000000U)` ở project CMSIS độc lập, quan sát `g_msTick` và giải thích vì sao thời gian giữa 2 lần nhấn *Run* qua Breakpoint trong `SysTick_Handler()` không bằng `1 ms`.
- **Q4.3:** Trên project HAL, đặt breakpoint sau `HAL_Init()` và sau `SystemClock_Config()` để đối chiếu `SystemCoreClock`, `LOAD` (`15 999` → `167 999`), `uwTick` và `SCB->SHPR[11] = 0xF0`.
- **Q4.4:** Đối chiếu bảng giá trị `CTRL`, `LOAD`, `SHPR[11]` giữa project CMSIS và project HAL ở cùng `168 MHz`.

#### Bài tập lập trình tổng hợp trên Kit F4VE
- **Bài cơ bản (Polling vs Interrupt CMSIS):** Trong project CMSIS độc lập, viết 2 phiên bản nháy LED1 (`PA6`) bằng `Delay_ms_Polling()` và `MySysTick_DelayMs()`.
- **Bài tổng hợp bắt buộc (HAL Non-Blocking):** Trên project HAL `168 MHz`, **không dùng `HAL_Delay()` trong `while (1)`**, điều khiển đồng thời: **LED1 (`PA6`)** đảo mỗi `300 ms`, **LED2 (`PA7`)** đảo mỗi `700 ms`, và nút **`K1` (`PE3`, chống dội `20 ms`)** tạm dừng/chạy tiếp LED2 tức thời.
- **Bài nâng cao *(Tự học)*:** Hoàn thiện `soft_timer.h/.c` thực hiện bài `One-Shot 3 s` (`WK_UP → LED1`) kết hợp `Auto-Reload 500 ms` (`LED2`), và mô phỏng tràn `uint32_t` gần `0xFFFFFFF0U`.

### 4.6.3 Tài liệu tham khảo
1. STMicroelectronics, *PM0214 – STM32 Cortex-M4 MCUs and MPUs Programming Manual*, Section 4.5.
2. STMicroelectronics, *RM0090 Reference Manual (Rev 21)*, Chapter 7 (Figure 21).
3. ARM Limited, *ARM DUI 0553A – Cortex-M4 Devices Generic User Guide*, Section 4.4.
4. STMicroelectronics, *STM32CubeF4 MCU Package (v1.27.x / v1.28.x)* (`stm32f4xx_hal.c`, `stm32f4xx_hal_cortex.h`, `core_cm4.h`).

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab4a - Tao tre va dinh thoi bang SysTick|Lab4a: Tạo trễ và định thời bằng SysTick (Buổi 06 – Phần A)]]**
> - Xem **[[Lab4b - Xay dung Soft Timer va xu ly da nhiem khong chan|Lab4b: Xây dựng Soft Timer và xử lý đa nhiệm không chặn (Buổi 06 – Phần B)]]**

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 03: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản](Chương%2003%20(Mới)%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 05: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI →](Chương%2005%20(Mới)%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_04 #systick #cmsis #hal_tick #non_blocking #soft_timer #debugger
