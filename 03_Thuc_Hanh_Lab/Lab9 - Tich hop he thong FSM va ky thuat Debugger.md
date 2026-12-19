> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 12)**
> [← Lab8 – Input Capture đo tần số, chu kỳ và Duty Cycle](Lab8%20-%20Su%20dung%20Input%20Capture%20do%20tan%20so%20chu%20ky%20va%20Duty%20Cycle.md) | [📖 Lý thuyết Chương 09 – Tích hợp kiến thức và kỹ thuật Debugger](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2009%20%28Mới%29%20-%20Tích%20hợp%20kiến%20thức%20và%20Kỹ%20thuật%20Debugger%20trong%20Lập%20trình%20STM32F4.md) | [🏠 Khung đề cương Chương 00](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2000%20%28Mới%29%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md)

---

# Bài Thực hành Lab9: Tích hợp Hệ thống FSM và Kỹ thuật Debugger (`DBG-01` – `DBG-08`)

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 12** (`Chương 09` – Tổng kết học phần Cơ sở vi điều khiển STM32F4).
> - **Thời lượng thực hành:** 3 tiết (180 phút — theo khung Buổi 12) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Hoàn thành chuỗi bài thực hành **`Lab00`, `Lab2`, `Lab3a`, `Lab3b`, `Lab4a`, `Lab4b`, `Lab5`, `Lab6a`, `Lab6b`, `Lab7a`, `Lab7b`, `Lab8`** và học xong **Chương 09 (Mới)**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Thực hiện **quy trình kỹ thuật hoàn chỉnh** gồm **2 giai đoạn liên tiếp**:
> - **Giai đoạn 1 (Thiết kế & Triển khai ứng dụng tích hợp):** Xây dựng hệ thống **FSM 3 trạng thái (`SYS_STOP`, `SYS_RUN_MODE1`, `SYS_RUN_MODE2`)** phối hợp GPIO (`PA7` LED D3), EXTI/NVIC (`K0 = PE4`, `K1 = PE3`), Timer định kỳ (`TIM6 = 20 ms`) và PWM (`TIM3_CH1 = PA6`, `1 kHz`, `CC1P = 1`), bảo vệ đoạn găng bằng `PRIMASK` và khởi tạo an toàn sau Reset.
> - **Giai đoạn 2 (Phân tích lỗi bằng Debugger):** Nhận 1–2 bài cài lỗi đại diện từ danh mục chuẩn hóa `DBG-01`–`DBG-08` (nhóm bắt buộc: `DBG-01`, `DBG-02`, `DBG-04`, `DBG-05`, `DBG-08`), áp dụng **quy trình 7 bước dựa trên giả thuyết** để tìm nguyên nhân gốc và nộp **Báo cáo phân tích lỗi Debugger 7 mục có bằng chứng**.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
> 1. Thiết kế FSM, phân rã `Process_Events()` → `Update_State()` → `Update_Outputs()` và triển khai hệ thống đa ngoại vi không chặn trên Kit F4VE.
> 2. Áp dụng đúng bảo vệ đoạn găng `PRIMASK`, phân biệt biến `volatile` dùng chung với ISR và biến nội bộ trong `main()`, phân biệt `W1C` (`EXTI->PR`) và `W0C` (`TIM6->SR`).
> 3. Vận dụng Debugger Cấp độ 1 (*Breakpoint*, *Watch*, *Call Stack*) và Cấp độ 2 (*RCC*, *GPIO*, *SYSCFG*, *EXTI*, *NVIC*, *TIM3/6* SFRs) kết hợp Oscilloscope để **giải thích được vì sao hệ thống hoạt động sai dựa trên bằng chứng thanh ghi**, thay vì sửa mò.

---

## 1. YÊU CẦU THIẾT BỊ, QUY ƯỚC CHÂN KIT F4VE & LUỒNG TÍN HIỆU

| Chân MCU | Linh kiện Kit F4VE | Cấu hình & Vai trò |
| :-: | :--- | :--- |
| **`PA6`** | LED D1 (Active-Low) | `TIM3_CH1` (`AF2`), PWM `1 kHz`, `CC1P = 1` (`PSC = 83`, `ARR = 999`) |
| **`PA7`** | LED D3 (Active-Low) | GPIO Output (`SYS_STOP`: tắt `HIGH`; `RUN`: sáng `LOW`) |
| **`PE4`** | Nút `K0` (Active-Low, Pull-up) | `EXTI4` sườn xuống — chuyển **`RUN ↔ SYS_STOP`** |
| **`PE3`** | Nút `K1` (Active-Low, Pull-up) | `EXTI3` sườn xuống — chuyển **`SYS_RUN_MODE1 ↔ SYS_RUN_MODE2`** |
| **`PA13/14`** | Cổng `SWD` | Kết nối ST-Link V2 — **không cấu hình đè** |

### 1.1 Luồng tín hiệu phần cứng và quy ước mức logic
- **Luồng tín hiệu:** `Nút K0 (PE4) / K1 (PE3) → EXTI4 / EXTI3 (Falling) → NVIC → ISR đặt cờ sự kiện → main() [App_FetchEvents() + Chống dội 200 ms + FSM] → TIM3_CH1 PWM (PA6) & GPIO (PA7)`, phối hợp với `TIM6 (20 ms)` làm nhịp thời gian cho bộ chống dội.
- **Quy ước mức logic:**
  - `K0 (PE4)`, `K1 (PE3)`: trạng thái nghỉ ở mức `HIGH` nhờ điện trở Pull-up nội; khi nhấn kéo xuống `LOW` (Active-Low), kích hoạt ngắt sườn xuống (`FTSR`).
  - `LED D1 (PA6)` và `LED D3 (PA7)`: đấu **Active-Low** (`LOW` = sáng, `HIGH` = tắt).
  - Với `TIM3_CH1` (`PA6`, `ARR = 999`, `PWM Mode 1`, `CC1P = 1`), giá trị `CCR1` tỷ lệ thuận với **độ rộng xung mức `LOW`** (thời gian LED D1 sáng trong mỗi chu kỳ `1 ms`).

---

## 2. GIAI ĐOẠN 1 — TRIỂN KHAI ỨNG DỤNG FSM TÍCH HỢP

### 2.1 Đặc tả FSM 3 trạng thái, đầu ra PWM và LED D3 (`PA7`)

| Trạng thái hiện tại | Sự kiện | Trạng thái kế tiếp | Hoạt động đầu ra (`PA6` PWM & `PA7` LED D3) |
| :--- | :--- | :--- | :--- |
| **`SYS_STOP`** | Nhấn `K0` | **`SYS_RUN_MODE1`** | Bật PWM `50%` (`TIM3->CCR1 = 500`), D1 sáng `50%`, `PA7 = LOW` (D3 sáng) |
| **`SYS_STOP`** | Nhấn `K1` | **`SYS_STOP`** | Không đổi (giữ `TIM3->CCR1 = 0`, D1 tắt, `PA7 = HIGH`, D3 tắt) |
| **`SYS_RUN_MODE1`** | Nhấn `K0` | **`SYS_STOP`** | Tắt PWM (`TIM3->CCR1 = 0`), D1 tắt, `PA7 = HIGH` (D3 tắt) |
| **`SYS_RUN_MODE1`** | Nhấn `K1` | **`SYS_RUN_MODE2`** | Đổi PWM `75%` (`TIM3->CCR1 = 750`), D1 sáng `75%`, giữ `PA7 = LOW` (D3 sáng) |
| **`SYS_RUN_MODE2`** | Nhấn `K0` | **`SYS_STOP`** | Tắt PWM (`TIM3->CCR1 = 0`), D1 tắt, `PA7 = HIGH` (D3 tắt) |
| **`SYS_RUN_MODE2`** | Nhấn `K1` | **`SYS_RUN_MODE1`** | Đổi PWM `50%` (`TIM3->CCR1 = 500`), D1 sáng `50%`, giữ `PA7 = LOW` (D3 sáng) |

- **Quy chuẩn đầu ra PWM trên `PA6` (`TIM3_CH1`, `APB1 Timer Clock = 84 MHz`, `PSC = 83`, `ARR = 999`, `f = 1 kHz`, `CC1P = 1`):**
  - `SYS_STOP`: Duty `0%` (`CCR1 = 0`), `PA6` giữ `HIGH` (D1 tắt), `PA7 = HIGH` (D3 tắt).
  - `SYS_RUN_MODE1`: Duty `50%` (`CCR1 = 500`, mức `LOW` rộng `500 µs`), D1 sáng `50%`, `PA7 = LOW` (D3 sáng).
  - `SYS_RUN_MODE2`: Duty `75%` (`CCR1 = 750`, mức `LOW` rộng `750 µs`), D1 sáng `75%`, `PA7 = LOW` (D3 sáng).
  - *Lưu ý:* Hàm `Set_PWM_Duty()` cho phép `CCR1 = 0..1000` (`CCR1 = 1000 = ARR + 1` biểu diễn mức tác động `100%` giúp ngõ ra giữ trạng thái tích cực suốt toàn bộ chu kỳ). **LED D3 (`PA7`) chỉ báo trạng thái tổng thể `RUN` (sáng) hoặc `STOP` (tắt)**, không dùng để phân biệt `SYS_RUN_MODE1` với `SYS_RUN_MODE2` — hai chế độ này được phân biệt qua Duty Cycle PWM trên `PA6` (LED D1).

### 2.2 Trình tự khởi tạo an toàn và kiến trúc vòng lặp `main()`

- **Luồng thực thi tổng thể:**
  `Reset MCU → SystemClock_Config() → GPIO (PA6, PA7, PE3, PE4) → TIM3 PWM / TIM6 20 ms / EXTI3 & EXTI4 + NVIC → Trạng thái an toàn (SYS_STOP, CCR1 = 0, PA7 = HIGH) → Vòng lặp main() [Process_Events() → Update_State() → Update_Outputs()]`
- **Vòng lặp `main()` không chặn:** Tuyệt đối không dùng `HAL_Delay()` hay vòng chờ bận trong `main()`.
- **Trình tự khởi tạo an toàn cho từng ngoại vi:**
  1. **`PA6` & `TIM3` PWM (tránh lóe LED D1 lúc khởi động):** Cấu hình `PA6` làm GPIO Output và xuất mức `HIGH` (tắt LED) trước → cấu hình `TIM3` (`PSC = 83`, `ARR = 999`, `PWM Mode 1`, `CC1P = 1`, `OC1PE = 1`), đặt `TIM3->CCR1 = 0` và kích hoạt `UG` (`EGR`) → chuyển `PA6` sang `AF2` (`TIM3_CH1`), bật `CC1E` và `TIM3->CR1.CEN`.
  2. **`TIM6` (`20 ms`, `APB1 Timer Clock = 84 MHz`):** Bật xung nhịp `TIM6` qua `RCC->APB1ENR` → đặt `PSC = 8399`, `ARR = 199` (`20 ms`), tạo `UG` và **xóa cờ `UIF` (`TIM6->SR = ~TIM_SR_UIF`, cơ chế `W0C`)** trước khi bật ngắt → bật `DIER.UIE`, `TIM6_DAC_IRQn` và `CR1.CEN`.
  3. **`EXTI3` (`K1 = PE3`) & `EXTI4` (`K0 = PE4`):** Bật clock `GPIOE` (`AHB1ENR`) và **`SYSCFG` (`APB2ENR`)**, cấu hình `PE3`/`PE4` là Input Pull-up → ánh xạ cổng E vào `SYSCFG->EXTICR` (**`EXTI3` dùng `EXTICR[0]` bits `[15:12]`**, **`EXTI4` dùng `EXTICR[1]` bits `[3:0]`**) → chọn sườn xuống (`FTSR`), bật `IMR`, **xóa cờ `EXTI->PR` (`W1C`)** trước khi bật `EXTI3_IRQn` và `EXTI4_IRQn` trên `NVIC`.
  4. **Phân biệt xóa cờ:** `EXTI->PR` xóa bằng **`W1C`** (ghi `1` vào bit cần xóa, ví dụ `EXTI->PR = (1U << 4)`), còn `TIM6->SR` xóa bằng **`W0C` (`rc_w0`)** (ghi `0` vào bit `UIF`: `TIM6->SR = ~TIM_SR_UIF`).

### 2.3 Tách biệt ISR, bảo vệ `PRIMASK`, chống dội `200 ms` và ưu tiên `K0`/`K1`

1. **ISR ngắn gọn:**
   - `EXTI4_IRQHandler()` (`K0`), `EXTI3_IRQHandler()` (`K1`): kiểm tra `EXTI->PR`, xóa cờ `EXTI->PR` (`W1C`), chỉ đặt cờ `g_evt_k0 = 1U` / `g_evt_k1 = 1U`.
   - `TIM6_DAC_IRQHandler()`: xóa `TIM6->SR = ~TIM_SR_UIF` (`W0C`) và đặt `g_evt_tim = 1U`.
2. **Bảo vệ đoạn găng bằng `PRIMASK` trong `App_FetchEvents()`:**
   - Lưu và khôi phục trạng thái ngắt bằng mẫu chuẩn:
     `uint32_t primask = __get_PRIMASK(); __disable_irq(); /* đọc & xóa g_evt_k0, g_evt_k1, g_evt_tim */ __set_PRIMASK(primask);`
   - **Không dùng `__enable_irq()`** để tránh bật ngắt ngoài ý muốn khi gọi trong ngữ cảnh ngắt đang bị khóa sẵn; tuyệt đối không đặt logic FSM hay cập nhật PWM bên trong đoạn găng.
3. **Thuật toán chống dội `200 ms` (tách biệt với `App_FetchEvents()`):**
   - Bước 1: Ngắt `EXTI` chỉ đặt cờ `g_evt_k0` / `g_evt_k1`; ngắt `TIM6` đặt `g_evt_tim`.
   - Bước 2: `Process_Events()` gọi `App_FetchEvents()` để đọc và xóa nguyên tử các cờ sự kiện; mỗi lần nhận `g_evt_tim`, tăng biến đếm nhịp `20 ms` (`s_tick_20ms`, trong đó `10 tick = 200 ms`).
   - Bước 3: Khi có sự kiện nút nhấn, tính thời gian đã trôi qua kể từ lần nhấn hợp lệ gần nhất của nút đó (`s_tick_20ms - s_last_press_tick`).
   - Bước 4: Chỉ chấp nhận sự kiện hợp lệ khi khoảng thời gian **`>= 200 ms` (`>= 10 tick`)**; nếu nhỏ hơn `200 ms` thì bỏ qua.
   - Bước 5: Chuyển sự kiện hợp lệ sang `Update_State()` và cập nhật `s_last_press_tick`.
   - *Lưu ý kỹ thuật:* Do `g_evt_tim` là cờ 1-bit nên nếu `main()` bị trễ quá `20 ms`, nhiều tick có thể gộp thành một lần báo; ngoài ra, đây là bộ **lọc sự kiện theo khoảng thời gian khóa phần mềm**, không kiểm tra liên tục độ ổn định mức điện áp chân GPIO.
4. **Quy tắc ưu tiên khi `K0` và `K1` cùng phát sinh sự kiện:**
   - Luôn xử lý `K0` trước `K1`.
   - Nếu `K0` chuyển hệ thống sang `SYS_STOP`, **bỏ qua `K1`** trong cùng chu kỳ xử lý đó.
   - Khi đang ở `SYS_STOP`, sự kiện `K1` không làm thay đổi trạng thái; mọi cờ sự kiện đã đọc trong chu kỳ phải được xử lý dứt điểm, không giữ sót sang chu kỳ sau.

### 2.4 Kiểm chứng phần cứng và dạng sóng
- Quan sát `s_state`, `s_duty`, `TIM3->CCR1` trên cửa sổ *Watch/SFRs*.
- Đo sóng trên `PA6` bằng **Oscilloscope** và đối chiếu với `TIM3->ARR`, `TIM3->CCR1`, `TIM3->CCER` trên Debugger:
  - `SYS_STOP`: `PA6` giữ mức `HIGH` (`0%`), `PA7 = HIGH`.
  - `SYS_RUN_MODE1`: `f = 1 kHz`, xung mức `LOW` rộng `500 µs` (`50%`), `PA7 = LOW`.
  - `SYS_RUN_MODE2`: `f = 1 kHz`, xung mức `LOW` rộng `750 µs` (`75%`), `PA7 = LOW`.

---

## 3. GIAI ĐOẠN 2 — PHÂN TÍCH LỖI BẰNG DEBUGGER (`DBG-01` – `DBG-08`)

> [!NOTE] **Phạm vi thực hiện**
> Bảng dưới đây là **danh mục lỗi chuẩn hóa** của học phần. Trong buổi thực hành, giảng viên giao **1–2 bài cài lỗi đại diện** (ưu tiên nhóm bắt buộc: `DBG-01`, `DBG-02`, `DBG-04`, `DBG-05`, `DBG-08`). **Sinh viên không được sửa mã nguồn trước khi hoàn thành Bước 1–5 của quy trình phân tích lỗi 7 bước:**

1. Mô tả **Hiện tượng** quan sát trên Kit F4VE.
2. Liệt kê 2–3 **Giả thuyết** gắn với thanh ghi/biến kiểm tra cụ thể.
3. Chọn **Điểm quan sát** (*Breakpoint*, *Watch*, *SFRs*).
4. Thu thập **Dữ liệu quan sát** (giá trị thực tế vs giá trị mong đợi).
5. Chứng minh **Nguyên nhân gốc** từ dữ liệu.
6. **Sửa lỗi** theo đúng nguyên nhân gốc đã chứng minh.
7. **Kiểm chứng lại** sau khi sửa (ảnh thanh ghi + hành vi FSM / dạng sóng), sau đó tổng hợp thành **Báo cáo phân tích lỗi Debugger 7 mục**.

### 3.1 Danh mục lỗi chuẩn hóa `DBG-01` – `DBG-08`

| Mã lỗi | Tên lỗi | Biểu hiện trên Kit F4VE | Thanh ghi / Biến cần kiểm tra |
| :--- | :--- | :--- | :--- |
| **`DBG-01`** | Lỗi cấu hình GPIO (`RCC` / `MODER` / `PUPDR` / Active-Low) | LED D3 (`PA7`) không sáng hoặc ngược trạng thái; nút `K0`/`K1` luôn đọc `0` | `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->ODR`, `GPIOE->PUPDR`, `GPIOE->IDR` |
| **`DBG-02`** | Lỗi `SYSCFG` / `EXTI` / `NVIC` | Nhấn `K0`/`K1` không vào ISR hoặc nhấn nhầm cổng chân vẫn kích hoạt | `RCC->APB2ENR`, `SYSCFG->EXTICR[0..1]`, `EXTI->IMR/FTSR/PR`, `NVIC->ISER` |
| **`DBG-03`** | Quên xóa cờ `EXTI->PR` (`W1C`) hoặc xóa sai bit | Hệ thống treo cứng trong `EXTI4_IRQHandler`/`EXTI3_IRQHandler`, `main()` không chạy | `EXTI->PR`, *Call Stack*, biến đếm lần vào ISR |
| **`DBG-04`** | Sai `TIMCLK` / `PSC` / `ARR` hoặc thiếu `UG` (`TIM6`) | Thời gian chống dội `200 ms` sai lệch lớn hoặc `TIM6` không tạo tick đầu | `RCC->CFGR`, `TIM6->PSC`, `TIM6->ARR`, `TIM6->CNT`, `TIM6->SR` |
| **`DBG-05`** | Sai kênh PWM / `AFR` / `CCER` / cực tính `CC1P` (`TIM3`) | LED D1 (`PA6`) tắt hẳn, sáng `100%` hoặc ngược sáng khi tăng `CCR1` | `GPIOA->AFR[0]`, `TIM3->CCMR1`, `TIM3->CCER`, `TIM3->CCR1`, `TIM3->CR1` |
| **`DBG-06`** | Thiếu `volatile` hoặc tối ưu hóa `-O2` | Chạy đúng ở `-O0`, nhưng ở `-O2` vòng `main()` không nhận cờ từ ISR | `g_evt_k0`, `g_evt_k1`, `g_evt_tim` (*Watch* & *Disassembly*) |
| **`DBG-07`** | Tranh chấp đọc–xóa cờ không có `PRIMASK` | Thỉnh thoảng mất sự kiện nút nhấn hoặc tick `20 ms` khi ngắt chen giữa `main()` | `App_FetchEvents()`, `PRIMASK`, `g_evt_*`, `s_tick_20ms` |
| **`DBG-08`** | Mất cờ sự kiện / xóa sai `TIM6->SR` (`W0C` dùng `|=` hoặc `&=`) | `TIM6` kẹt ngắt liên tục hoặc mất sự kiện đồng thời `K0`/`K1`/`TIM6` | `TIM6->SR` (`UIF`), `TIM6->DIER`, `g_evt_tim`, `s_state` |

### 3.2 Quy chiếu kiểm tra Debugger Cấp độ 1 và Cấp độ 2

| Mã lỗi | Cấp độ 1 (*Breakpoint*, *Watch*, *Call Stack*) | Cấp độ 2 (*SFRs*: `RCC`, `GPIO`, `SYSCFG/EXTI`, `NVIC`, `TIM3/TIM6`) |
| :--- | :--- | :--- |
| **`DBG-01`** | Đặt *Breakpoint* sau khởi tạo GPIO; xem `s_state` | Kiểm tra `RCC->AHB1ENR`, `GPIOA->MODER/ODR`, `GPIOE->MODER/PUPDR/IDR` |
| **`DBG-02`** | Đặt *Breakpoint* đầu `EXTI3/4_IRQHandler`; xem *Call Stack* | Kiểm tra `RCC->APB2ENR.SYSCFGEN`, `SYSCFG->EXTICR[0..1]`, `EXTI->IMR/FTSR`, `NVIC->ISER` |
| **`DBG-03`** | Tạm dừng CPU (*Halt*); xem *Call Stack* có kẹt trong `EXTI*_IRQHandler` | Kiểm tra `EXTI->PR` (bit `PR3`/`PR4` có tự về `0` sau lệnh `W1C` không) |
| **`DBG-04`** | Theo dõi `s_tick_20ms` và chu kỳ vào `TIM6_DAC_IRQHandler` | Kiểm tra `RCC->CFGR` (`PPRE1`), `TIM6->PSC`, `TIM6->ARR`, `TIM6->CNT`, `TIM6->CR1` |
| **`DBG-05`** | Xem `s_duty` và `TIM3->CCR1` trong *Watch* khi chuyển `SYS_RUN_MODE1/2` | Kiểm tra `GPIOA->AFR[0]` (`AFRL6 = 2`), `TIM3->CCMR1`, `TIM3->CCER` (`CC1E/CC1P`), `TIM3->CR1` |
| **`DBG-06`** | So sánh hành vi `-O0` và `-O2`; đặt *Breakpoint* tại `Process_Events()` | Đối chiếu *Disassembly* tải biến `g_evt_*` từ RAM với thanh ghi lõi CPU |
| **`DBG-07`** | Theo dõi `g_evt_*` trước/sau `App_FetchEvents()` | Kiểm tra thanh ghi lõi `PRIMASK` khi vào/ra đoạn găng |
| **`DBG-08`** | Đặt *Breakpoint* trong `TIM6_DAC_IRQHandler`; xem `s_tick_20ms` | Kiểm tra `TIM6->SR.UIF` trước và ngay sau lệnh xóa `W0C` |

---

## 4. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC BUỔI 12 — THANG ĐIỂM 10)

| Tiêu chí | Trọng số | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---:|:---|:---|:---|
| **Ứng dụng FSM tích hợp (Giai đoạn 1)** | **4,0 điểm** | Chạy đủ 3 trạng thái (`SYS_STOP`, `SYS_RUN_MODE1`, `SYS_RUN_MODE2`), khởi tạo an toàn không lóe, ISR ngắn + `PRIMASK`, chống dội `200 ms`, đo PWM `1 kHz` (`50%`/`75%`) đúng | Chạy được LED nhưng còn xử lý logic trong ISR, thiếu `PRIMASK` hoặc chưa đúng ưu tiên `K0`/`K1` | Không chuyển trạng thái hoặc sai PWM |
| **Phân tích lỗi bằng Debugger (Giai đoạn 2)** | **4,0 điểm** | Đủ 7 mục báo cáo; ảnh *SFRs/Watch* có chú thích, đối chiếu đúng **mong đợi vs thực tế**, chứng minh được nguyên nhân gốc và có minh chứng sau sửa | Sửa được lỗi chạy đúng nhưng thiếu bằng chứng thanh ghi hoặc thiếu lập luận nguyên nhân gốc | Chỉ nộp ảnh chụp hoặc sửa mò không có báo cáo |
| **Vấn đáp tổng kết** | **2,0 điểm** | Giải thích rõ luồng sự kiện, `W1C` vs `W0C`, `TIMCLK`, `PRIMASK` và tác động tối ưu hóa | Trả lời được một phần, còn nhầm thanh ghi hoặc cơ chế xóa cờ | Không giải thích được mã nguồn |
| **Tổng cộng** | **10,0 điểm** | | | |
