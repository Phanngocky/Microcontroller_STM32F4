> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 05: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI](Chương%2005%20(Mới)%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 07: Output Compare và Điều chế độ rộng xung (PWM) →](Chương%2007%20(Mới)%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md)

---

# Chương 6: Bộ định thời Timer cơ bản và đa năng

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này trang bị kiến thức và kỹ năng sử dụng bộ định thời phần cứng (**Timer**) trên **STM32F407VET6** theo lộ trình **Bản đồ Timer (Vùng A & B) → Basic Timer mẫu (`TIM6`) → General-Purpose Timer (`TIM2–TIM5`)**. Trọng tâm của chương gồm: xác định đúng tần số xung nhịp `TIMCLK` từ cấu hình RCC thực tế, tính toán `PSC` và `ARR`, hiểu cơ chế Preload/Shadow và `UEV`/`UIF`/`UIE` (kèm `UDIS`/`URS`), định thời bằng Polling, tạo ngắt chu kỳ bằng **STM32CubeMX / HAL** (đối chiếu thanh ghi **CMSIS**), và cấu hình **External Event Counter** đếm sự kiện ngoài trên Kit F4VE.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, sinh viên có khả năng:
> 1. Phân biệt rõ Delay vòng lặp phần mềm, `SysTick` và **Timer ngoại vi**; định vị **Vùng A, B** trên Bản đồ Timer (chỉ giới thiệu Vùng C cho Chương 07 và Vùng D cho Chương 08).
> 2. Xác định chính xác `TIMCLK` từ cấu hình RCC thực tế (`APB Prescaler`), tính đúng `PSC` và `ARR` (phân biệt giá trị thanh ghi tối đa `ARR` với số bước đếm `ARR + 1`).
> 3. Giải thích cơ chế `PSC` (luôn có tầng đệm), `ARR` (`ARPE = 0/1`), chuỗi `UEV → UIF → UIE → NVIC → ISR` (kèm vai trò `UDIS`, `URS`) và xóa cờ `rc_w0` an toàn.
> 4. Lập trình tạo khoảng trễ Polling và ngắt chu kỳ `1 s` bằng `TIM6` với **STM32CubeMX / HAL** (phương pháp chính) và đối chiếu thanh ghi **CMSIS**, phân biệt chu kỳ ngắt với chu kỳ đảo LED.
> 5. Cấu hình `TIM2` ở chế độ **External Event Counter** (Mode 1 làm chính) bằng thanh ghi và HAL, đọc `CNT`, kiểm chứng số xung bằng bộ phát xung chuẩn và thực hiện quy trình chẩn đoán Timer 7 bước trên **Debugger**.

> [!NOTE] **Kiến thức tiên quyết và Phân bổ 2 buổi học (Buổi 08–09):**
> - **Kế thừa theo khung mới:** **Chương 01** (Clock Tree, `RCC->CFGR`), **Chương 02** (C nhúng/CMSIS, `volatile`), **Chương 03** (GPIO `PA6 = LED1`, `PA7 = LED2` Active-Low; `AF`), **Chương 04** (`SysTick` vs Timer ngoại vi), **Chương 05** (NVIC, ưu tiên ngắt, mô hình `ISR → Event → main()`).
> - **Phân bổ 2 buổi học:**
>   - **Buổi 08 (`Lab6a`):** Giới thiệu Timer, `TIMCLK`, khối Time-Base (`PSC`, `CNT`, `ARR`, `UEV/UIF`, Preload), tính toán `PSC/ARR`, Polling `UIF`, ngắt chu kỳ `TIM6` và khảo sát Debugger (`Q6.1–Q6.4`).
>   - **Buổi 09 (`Lab6b`):** External Event Counter (`TIM2` Mode 1), lọc số `IC1F`, đọc `CNT`, kiểm chứng xung và quy trình chẩn đoán (`Q6.5–Q6.6`).
> - **Mạch cụm Timer (Chương 06–08):** **Chương 06** (*Time-Base & External Counter*) → **Chương 07** (*Output Compare & PWM*) → **Chương 08** (*Input Capture*).
> - **Liên kết thực hành:** **Lab6a** (Định thời Timer ngắt `1 s`) và **Lab6b** (Đếm sự kiện ngoài Counter Event).

---

## 6.1 Giới thiệu chung về hệ thống Timers trên STM32F407

Timer không chỉ là công cụ tạo trễ; nó là khối đếm phần cứng **có thể hoạt động độc lập với luồng lệnh CPU**, trong khi việc xử lý sự kiện phát sinh vẫn cần CPU (qua Polling/Interrupt) hoặc cơ chế truyền dữ liệu tự động phù hợp (DMA ở học phần sau).

| Khái niệm | Bản chất phần cứng / phần mềm | Ví dụ điển hình |
| :--- | :--- | :--- |
| **Delay bằng vòng lặp** | CPU tự chạy lệnh `for`/`while` tiêu tốn thời gian (phụ thuộc tối ưu biên dịch và ngắt) | Vòng lặp `for (volatile uint32_t i = 0; i < N; i++)` |
| **`SysTick`** | Bộ đếm 24-bit trong lõi Cortex-M4, thường dùng tạo trục thời gian hệ thống `1 ms` | Nuôi `HAL_GetTick()`, Soft Timer |
| **Timer ngoại vi (`TIMx`)** | Bộ đếm phần cứng độc lập trên bus APB, hoạt động song song CPU; xử lý sự kiện qua CPU/DMA | `TIM6` tạo ngắt `1 s`; `TIM2` đếm xung cảm biến ngoài |

*Bảng 6.1 – Phân biệt Delay vòng lặp phần mềm, `SysTick` và Timer ngoại vi.*

Để học xuyên suốt cụm 3 chương Timer, kiến trúc Timer đa năng được chia thành **4 vùng A, B, C, D** (**Hình 6.1**, **Bảng 6.2**):

<div align="center">

![Bản đồ tổng thể hệ thống Timer đa năng chia 4 vùng A, B, C, D](images/ch06/fig_6_1_timer_roadmap.png)

*Hình 6.1 – Bản đồ hệ thống Timer đa năng chia 4 vùng A–B–C–D (Phỏng theo RM0090 Rev 21, Figure 134).*

</div>

| Vùng | Thành phần phần cứng trọng tâm | Phạm vi học |
| :---: | :--- | :---: |
| **Vùng A** | Nguồn xung (`CK_INT`, `TIx`, `ETR`, `ITRx`) và bộ chia `PSC` | **Chương 06** |
| **Vùng B** | Khối cơ sở thời gian (`CNT`, `ARR`, `UEV`, `UIF`, ngắt) | **Chương 06** |
| **Vùng C** | Nhánh ngõ ra Capture/Compare (`CCRx`, `OCxM`, PWM) | Chương 07 |
| **Vùng D** | Nhánh ngõ vào Capture/Compare (`ICxF`, chốt `CNT → CCRx`) | Chương 08 |

*Bảng 6.2 – Phân chia 4 vùng chức năng xuyên suốt Chương 06, Chương 07 và Chương 08.*

### 6.1.1 Phân bổ tài nguyên 14 bộ Timers độc lập

STM32F407VET6 có **14 bộ Timer** (`TIM1–TIM14`), chia thành 3 nhóm (**Bảng 6.3**, không yêu cầu học thuộc cả 14 bộ):

| Nhóm Timer | Các Timer | Đặc điểm phần cứng cốt lõi | Vai trò trong học phần |
| :--- | :--- | :--- | :--- |
| **Basic** | `TIM6`, `TIM7` | Đếm lên 16-bit, không có chân I/O; tạo `UEV` và `TRGO` | **Trọng tâm Chương 06:** học sâu Time-Base |
| **General-Purpose** | `TIM2–TIM5`, `TIM9–TIM14` | Kế thừa Time-Base + `1–4` kênh Capture/Compare + xung ngoài | External Counter (Ch. 06), PWM (Ch. 07), IC (Ch. 08) |
| **Advanced-Control** | `TIM1`, `TIM8` | Thêm kênh bù, Dead-time, Break, `MOE`, `RCR` | **Đọc thêm** ở Ch. 06; liên hệ PWM ở Ch. 07 |

*Bảng 6.3 – Phân nhóm 14 bộ Timer trên STM32F407VET6.*

### 6.1.2 Xung nhịp Timer (`TIMCLK`) và quy tắc theo hệ số chia APB

Timer nhận xung từ RCC theo quy tắc chọn nhánh theo hệ số chia APB (RM0090 Rev 21, Figure 16 – **Hình 6.2**):
- **Nếu `APB Prescaler = /1`:** `TIMCLK = PCLK`.
- **Nếu `APB Prescaler > 1` (`/2, /4, /8, /16`):** `TIMCLK = 2 × PCLK`.

<div align="center">

![Sơ đồ đường đi xung nhịp và quy tắc cấp TIMCLK cho hệ thống Timers STM32F407](images/ch06/fig_6_2_clock_doubler_tree.png)

*Hình 6.2 – Đường đi xung nhịp và quy tắc cấp `TIMCLK` trên STM32F407 ở cấu hình chuẩn `HCLK = 168 MHz` (Phỏng theo RM0090 Rev 21, Figure 16).*

</div>

Ở cấu hình chuẩn của giáo trình (`SYSCLK = HCLK = 168 MHz`, `PPRE1 = /4`, `PPRE2 = /2`):
- **Timer APB1 (`TIM2–TIM7`, `TIM12–TIM14`):** `PCLK1 = 42 MHz` → **`TIMCLK_APB1 = 2 × 42 = 84 MHz`**.
- **Timer APB2 (`TIM1`, `TIM8–TIM11`):** `PCLK2 = 84 MHz` → **`TIMCLK_APB2 = 2 × 84 = 168 MHz`**.

> [!WARNING] **Xác định `TIMCLK` từ cấu hình RCC thực tế:**
> Không mặc nhiên mọi dự án đều chạy `168 MHz` (`84 MHz` / `168 MHz`). Nếu dự án chạy `HSI = 16 MHz` hoặc đổi bộ chia `PPRE1/PPRE2`, `TIMCLK` sẽ khác. Trước khi tính `PSC`/`ARR`, luôn kiểm tra `RCC->CFGR` hoặc `HAL_RCC_GetPCLK1Freq()` / `GetPCLK2Freq()`.

### 6.1.3 Độ rộng thanh ghi `CNT`/`ARR` và số bước đếm `ARR + 1`

- **Timer 16-bit (`TIM1, TIM3, TIM4, TIM6–TIM14`):** Giá trị tối đa của thanh ghi là `65 535` (`0xFFFF`), tương ứng **số bước đếm tối đa trong 1 chu kỳ là `ARR + 1 = 65 536` bước**.
- **Timer 32-bit (`TIM2`, `TIM5`):** Giá trị tối đa của thanh ghi là `4 294 967 295` (`0xFFFF FFFF`), tương ứng **số bước đếm tối đa là `2³²` bước**.

*(Đọc thêm — Ví dụ thời gian quay vòng tối đa ở `TIMCLK = 84 MHz`, `PSC = 0`: Timer 16-bit đạt tối đa `65 536 / 84 MHz ≈ 780,2 µs`, còn Timer 32-bit đạt `2³² / 84 MHz ≈ 51,13 s`.)*

### 6.1.4 Chân GPIO và Alternate Function cho ví dụ

Không yêu cầu học thuộc toàn bộ bảng chân AF của 14 Timer (tra đúng chân `TIx`/`ETR` trong Datasheet DS8626 khi cần, không suy luận `ETR` chỉ từ kênh `CH1`). Trong Chương 06 chỉ cần nắm các chân phục vụ ví dụ trên **Kit F4VE**:
- **`PA0`:** Hỗ trợ **`TIM2_CH1_ETR` ở `AF1`** (nối sẵn nút `WK_UP`, dùng thử nghiệm External Counter); lưu ý trên cùng chân `PA0`, `AF2` là `TIM5_CH1` và `AF3` là `TIM8_ETR` — không gộp nhầm các lựa chọn AF này.
- **`PC6` (`AF2`):** `TIM3_CH1` (chân trống ưu tiên cho PWM/IC ở Chương 07–08, tránh `PA6` có LED1).

---

## 6.2 Phân cấp cấu trúc phần cứng hệ thống Timers

### 6.2.1 Basic Timer (`TIM6`, `TIM7`) — Trọng tâm nguyên lý phần cứng

`TIM6` và `TIM7` (bus APB1) có cấu trúc tối giản nhất (**Hình 6.3**), được phân rã thành **5 khối chức năng ①–⑤** trên **Hình 6.4**:

<div align="center">

![Sơ đồ khối phần cứng Basic Timer TIM6 và TIM7 phỏng theo RM0090 Rev 21 Figure 203](images/ch06/fig_6_3_6_4_basic_timer_block.png) &nbsp;&nbsp; ![Sơ đồ phân rã Basic Timer TIM6/TIM7 thành 5 khối cốt lõi 1 đến 5](images/ch07/fig_07_2b_basic_timer_5blocks.png)

*Hình 6.3 & Hình 6.4 – Sơ đồ gốc Basic Timer `TIM6`/`TIM7` và phân rã 5 khối **①–⑤** (Phỏng theo RM0090 Rev 21, Figure 203).*

</div>

1. **Khối ① – Nguồn xung `CK_INT`:** Nhận `TIMCLK` từ APB1 sau khi bật clock bằng cú pháp chuẩn **`RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;`**.
2. **Khối ② – Prescaler (`TIMx_PSC`):** Chia `CK_PSC` theo hệ số `(PSC + 1)` (`1..65 536`) tạo `CK_CNT`.
3. **Khối ③ – Bộ đếm (`TIMx_CNT`):** Đếm lên 16-bit khi `TIMx_CR1.CEN = 1`.
4. **Khối ④ – Giới hạn `TIMx_ARR` & Bộ so sánh:** So sánh `CNT` với giá trị hoạt động của `ARR` (chịu đệm `ARPE`).
5. **Khối ⑤ – `UEV`, cờ `UIF` và ngõ phát yêu cầu ngắt:** Khối ⑤ bên trong Timer chỉ gồm **Update Event (`UEV`)**, cờ **`TIMx_SR.UIF`** và ngõ phát yêu cầu ngắt (khi `TIMx_DIER.UIE = 1`). **Lưu ý: `NVIC` là bộ điều khiển ngắt thuộc lõi Cortex-M4, nằm ngoài ngoại vi Timer**, theo đúng luồng:
```text
[Timer (UEV → UIF → UIE)] ──► [Update Request] ──► [NVIC (lõi Cortex-M4)] ──► [CPU] ──► [ISR]
```
- **Vai trò của `UDIS` và `URS` trong `TIMx_CR1`:** Không phải mọi thao tác tạo `UEV` đều sinh cờ/ngắt giống nhau:
  - `UDIS = 1` (*Update Disable*): Cấm sinh `UEV` (bộ đếm vẫn chạy nhưng không nạp Shadow và không dựng `UIF`).
  - `URS = 1` (*Update Request Source*): Chỉ khi bộ đếm tràn mới dựng `UIF`/phát yêu cầu ngắt; còn lệnh phần mềm ghi `EGR.UG = 1` chỉ nạp Preload → Shadow mà **không** dựng `UIF`/ngắt.

### 6.2.2 General-Purpose & Advanced-Control Timer *(Mức kiến trúc)*

- **General-Purpose (`TIM2–TIM5`, `TIM9–TIM14`):** Kế thừa trọn vẹn khối Time-Base của `TIM6`, bổ sung `1–4` kênh Capture/Compare và ngõ vào xung ngoài (External Counter).
- **Advanced-Control (`TIM1`, `TIM8`) *(Giới thiệu – Đọc thêm)*:** Bổ sung kênh bù, Dead-time, Break (`BKIN`), `MOE` và `RCR` cho điều khiển động cơ/công suất (không yêu cầu cấu hình chi tiết ở Chương 06).

| Nhóm / Tên Timer | Bus | `TIMCLK` chuẩn (`168 MHz`) | Độ rộng `CNT/ARR` | Số kênh I/O | Phạm vi sử dụng |
| :--- | :-: | :-: | :-: | :-: | :--- |
| **`TIM6`, `TIM7`** (Basic) | APB1 | `84 MHz` | `16-bit` | `0` | **Chương 06** (Time-Base chuẩn) |
| **`TIM2`, `TIM5`** (GP) | APB1 | `84 MHz` | **`32-bit`** | `4` | **Chương 06** (Counter/Stopwatch), Ch. 07–08 |
| **`TIM3`, `TIM4`** (GP) | APB1 | `84 MHz` | `16-bit` | `4` | Giới thiệu `TIM3` (Ch. 06), trọng tâm **Ch. 07–08** |
| **`TIM9–TIM14`** (GP thu gọn) | APB1/2 | `84 / 168 MHz` | `16-bit` | `1–2` | Mở rộng kênh PWM / IC |
| **`TIM1`, `TIM8`** (Advanced) | APB2 | `168 MHz` | `16-bit` | `4` (+3 bù) | *Đọc thêm Ch. 06*; liên hệ Ch. 07 |

*Bảng 6.4 – Bảng tra cứu gọn 14 bộ Timer trên STM32F407VET6.*

---

## 6.3 Khối cơ sở thời gian (Time-Base Unit) và đối chiếu CMSIS

### 6.3.1 Phân biệt `TIMCLK`, `CK_PSC`, `CK_CNT` và giản đồ thời gian

Trên **Hình 6.5**, tín hiệu đi theo đúng trình tự: **Nguồn clock (`CK_PSC`) → Bộ chia `PSC` tạo `CK_CNT` → Bộ đếm `TIMx_CNT` tăng mỗi sườn `CK_CNT` → Chạm `ARR` tạo `UEV` → Dựng cờ `SR.UIF` → Nếu `DIER.UIE = 1` (và `UDIS = 0`) thì phát yêu cầu ngắt sang `NVIC`**.

<div align="center">

![Giản đồ thời gian quan hệ CK_PSC, CK_CNT, TIMx_CNT, ARR, UEV, SR.UIF và đường ngắt NVIC](images/ch06/fig_6_5_psc_cnt_arr_uev_timing.png)

*Hình 6.5 – Giản đồ thời gian cốt lõi khối Time-Base (`PSC = 1` chia 2, `ARR = 3` đếm lên).*

</div>

<div align="center">

![Khối cơ sở thời gian Time-Base Unit và cơ chế tầng đệm Preload sang Shadow của PSC và ARR](images/ch06/fig_6_6_timebase_shadow.png)

*Hình 6.6 – Tầng đệm Preload → Shadow của `PSC` và `ARR` (`ARPE = 0` vs `ARPE = 1`) (Phỏng theo RM0090 Rev 21).*

</div>

### 6.3.2 Prescaler (`TIMx_PSC`), Bộ đếm (`TIMx_CNT`) và `ARR` (`ARPE`)

- **`TIMx_PSC` (16-bit, Hình 6.7):** Chia tần theo `(PSC + 1)`. **`PSC` luôn có tầng đệm Preload → Shadow** (không phụ thuộc `ARPE`): giá trị mới chỉ có hiệu lực sau khi có `UEV` (tràn hoặc ghi `TIMx->EGR = TIM_EGR_UG;`). *(Thí nghiệm thay đổi `PSC` khi Timer đang chạy xem phần bài tập vận dụng/đọc thêm).*
- **`TIMx_CNT` & `TIMx_CR1` (Hình 6.8, Hình 6.9):** Bit `CEN` bật/tắt đếm. Giáo trình tập trung chế độ **đếm lên (`Up-counting`)**; chế độ đếm xuống và đối xứng tâm (`Center-aligned`) chỉ giới thiệu ở mức nhận biết.
- **`TIMx_ARR` & `ARPE` (Hình 6.10):** Khi `ARPE = 0`, giá trị `ARR` mới tác động ngay vào tầng hoạt động; khi `ARPE = 1`, giá trị mới nằm ở Preload và chỉ chuyển sang tầng hoạt động khi xảy ra `UEV` thích hợp (chú ý: trên Basic Timer, `ARR = 0` khóa bộ đếm theo RM0090 Mục 20.4.8).

<div align="center">

![Cấu trúc thanh ghi bộ chia tần TIMx_PSC trên TIM6/TIM7 theo RM0090 Rev 21 Mục 20.4.7](images/ch06/fig_6_7_6_8_tim_psc.png) &nbsp;&nbsp; ![Cấu trúc thanh ghi điều khiển TIMx_CR1 với bit ARPE và CEN theo RM0090 Rev 21 Mục 20.4.1](images/ch07/fig_07_7_tim_cr1.png)

*Hình 6.7 & Hình 6.8 – Thanh ghi `TIMx_PSC` và `TIMx_CR1` trên `TIM6`/`TIM7` (Phỏng theo RM0090 Rev 21, Mục 20.4.7 & 20.4.1).*

</div>

<div align="center">

![Giản đồ dạng sóng 3 chế độ đếm Up-counting, Down-counting và Center-aligned của TIMx_CNT](images/ch06/fig_6_9_6_10_counting_modes_timing.png) &nbsp;&nbsp; ![Cấu trúc thanh ghi tự nạp lại TIMx_ARR kèm ghi chú khóa bộ đếm khi ARR bằng 0 theo RM0090 Rev 21 Mục 20.4.8](images/ch07/fig_07_9_tim_arr.png)

*Hình 6.9 & Hình 6.10 – Ba chế độ đếm và thanh ghi `TIMx_ARR` kèm ghi chú `ARR = 0` (Phỏng theo RM0090 Rev 21).*

</div>

### 6.3.3 `UEV`, `UIF`, `UIE` và xóa cờ `rc_w0`

| Thành phần | Vị trí | Vai trò chính xác |
| :--- | :--- | :--- |
| `UEV` | Nội bộ Timer | Sự kiện cập nhật khi tràn (hoặc `EGR.UG = 1` nếu `UDIS = 0`) |
| `UIF` | `TIMx_SR[0]` (`rc_w0`) | Cờ báo đã có `UEV` (phụ thuộc `UDIS`/`URS`); **ghi `0` để xóa** |
| `UIE` | `TIMx_DIER[0]` | Mở cổng phát yêu cầu ngắt cập nhật sang `NVIC` |

*Bảng 6.5 – Phân biệt `UEV`, `UIF` và `UIE`.*

**Xóa cờ `UIF` (`rc_w0`):** Trên `TIM6`, dùng gán trực tiếp **`TIM6->SR = ~TIM_SR_UIF;`** (hoặc `__HAL_TIM_CLEAR_FLAG(&htim6, TIM_FLAG_UPDATE)`). **Không nên dùng `TIMx->SR &= ~TIM_SR_UIF;`** trên Timer đa năng có nhiều cờ (`CC1IF..CC4IF`), vì thao tác đọc–sửa–ghi có thể xóa nhầm cờ khác vừa phát sinh giữa lúc đọc và ghi.

### 6.3.4 Công thức Time-Base, bài toán mẫu và đối chiếu CMSIS

Với chế độ đếm biên chuẩn:

$$
f_{\text{CNT}} = \frac{\text{TIMCLK}}{\text{PSC} + 1}, \qquad T_{\text{UEV}} = \frac{(\text{PSC} + 1)(\text{ARR} + 1)}{\text{TIMCLK}}, \qquad f_{\text{UEV}} = \frac{\text{TIMCLK}}{(\text{PSC} + 1)(\text{ARR} + 1)}
$$

- **Ví dụ thiết kế ngược (`TIM6`, `TIMCLK = 84 MHz`, tạo `T_UEV = 10 ms`):** Chọn `f_CNT = 10 kHz` → `PSC = (84 000 000 / 10 000) - 1 = 8399` (`T_tick = 100 µs`). Số bước `N = 10 ms / 100 µs = 100` → `ARR = 99`.
- **Bộ thông số mẫu `TIM3` *(giới thiệu cho Chương 07–08)*:** Với `TIMCLK = 84 MHz`, chọn `PSC = 83` (`1 µs/tick`) và `ARR = 999` (`1 000` bước) → `T_UEV = 1 ms` (`1 kHz`).

#### Ví dụ CMSIS minh họa cấu hình `TIM6` và Polling (`1 µs/tick`)
*(Lưu ý: Hệ thống phải cấu hình Clock Tree `TIMCLK = 84 MHz` trước khi gọi; hàm chiếm quyền quản lý độc quyền `TIM6` — không dùng chung `TIM6` cho tác vụ khác trong cùng project.)*

```c
void MyTIM6_Init_1MHz(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;
    (void)RCC->APB1ENR;
    TIM6->PSC  = 83U;                              /* 84 MHz / 84 = 1 MHz (1 tick = 1 us) */
    TIM6->CR1 &= ~TIM_CR1_ARPE;
    TIM6->EGR  = TIM_EGR_UG;                       /* Phát UG để nạp ngay PSC xuống tầng hoạt động */
    TIM6->SR   = ~TIM_SR_UIF;                      /* Xóa cờ UIF vừa sinh ra do UG */
    DBGMCU->APB1FZ |= DBGMCU_APB1_FZ_DBG_TIM6_STOP;
}

/* Giới hạn trên Basic Timer chờ UIF: 2 <= us <= 65535 (vì ARR = 0 khóa bộ đếm).
 * Trả về 1U nếu thành công, 0U nếu tham số không hợp lệ (< 2). Không gọi trong ISR! */
uint8_t MyTIM6_DelayUs(uint16_t us) {
    if (us < 2U) { return 0U; }                    /* Giới hạn của cách chờ UIF trên Basic Timer */
    TIM6->CR1 &= ~TIM_CR1_CEN;
    TIM6->ARR  = us - 1U;
    TIM6->CNT  = 0U;
    TIM6->SR   = ~TIM_SR_UIF;
    TIM6->CR1 |= TIM_CR1_CEN;
    while ((TIM6->SR & TIM_SR_UIF) == 0U) { }      /* Thời gian thực tế gồm thêm trễ bus/lệnh */
    TIM6->CR1 &= ~TIM_CR1_CEN;
    TIM6->SR   = ~TIM_SR_UIF;
    return 1U;
}

/* Lưu ý: UIF chỉ là 1 bit trạng thái (không đếm số lần tràn). Nếu CPU bị ngắt/bận lâu hơn 1 ms,
 * nhiều lần tràn sẽ bị gộp -> không dùng hàm này cho hệ thống nhiều tác vụ thời gian thực. */
void MyTIM6_DelayMs(uint16_t ms) {
    if (ms == 0U) { return; }
    TIM6->CR1 &= ~TIM_CR1_CEN;
    TIM6->ARR  = 999U;
    TIM6->CNT  = 0U;
    TIM6->SR   = ~TIM_SR_UIF;
    TIM6->CR1 |= TIM_CR1_CEN;
    while (ms > 0U) {
        while ((TIM6->SR & TIM_SR_UIF) == 0U) { }
        TIM6->SR = ~TIM_SR_UIF;
        ms--;
    }
    TIM6->CR1 &= ~TIM_CR1_CEN;
}
```

### 6.3.5 Mở rộng kiến trúc sang General-Purpose Timer (`TIM2–TIM5`) *(Giới thiệu)*

`TIM2–TIM5` (**Hình 6.11**, **Hình 6.12**) giữ nguyên khối Time-Base của `TIM6` (riêng `TIM2/5` là `32-bit`) và mở rộng thêm 4 kênh Capture/Compare (`CH1–CH4`) cùng bộ chọn xung ngoài `TIMx_SMCR` (dùng cho External Counter ở Mục 6.7).

<div align="center">

![Sơ đồ khối phần cứng General-Purpose Timer TIM2 đến TIM5 trích từ RM0090 Rev 21 Figure 134](images/ch06/fig_6_11_6_12_general_timer_block.png) &nbsp;&nbsp; ![Mở rộng từ lõi Basic Timer 5 khối lên General-Purpose Timer với 3 phân hệ mở rộng](images/ch07/fig_07_9b_general_timer_extension.png)

*Hình 6.11 & Hình 6.12 – Kiến trúc General-Purpose Timer `TIM2–TIM5` mở rộng từ lõi 5 khối Basic Timer (Phỏng theo RM0090 Rev 21, Figure 134).*

</div>

---

## 6.4 Lập trình Timer với CubeMX và STM32Cube HAL *(Phương pháp chính)*

### 6.4.1 `TIM_HandleTypeDef`, `MspInit` và Polling vs Interrupt

- **`TIM_HandleTypeDef` (`htim6`):** Là cấu trúc phần mềm quản lý ngoại vi (`htim6.Instance = TIM6`, `htim6.Init` chứa `Prescaler`, `Period`, `CounterMode`, `AutoReloadPreload`, `ClockDivision` chia `f_DTS` chứ không chia `f_CNT`).
- **`HAL_TIM_Base_Init()` vs `HAL_TIM_Base_MspInit()`:** `Base_Init()` gọi `MspInit()` (bật clock RCC, cấu hình chân AF/NVIC nếu được chọn trong CubeMX — **MSP không mặc nhiên bật NVIC trong mọi dự án**) rồi ghi `PSC`, `ARR`, `CR1`.
- **Polling UIF vs Kiểm tra cờ không chặn vs Interrupt (**Hình 6.13**):** Đứng chờ `while (__HAL_TIM_GET_FLAG(...) == RESET)` là Polling Blocking; kiểm tra `if (__HAL_TIM_GET_FLAG(...))` trong `while (1)` là thăm dò không chặn; dùng `HAL_TIM_Base_Start_IT()` là ngắt chu kỳ.

<div align="center">

![So sánh Polling cờ UIF với Ngắt định kỳ TIM6 và kiểm chứng dạng sóng GPIO 2 ms](images/ch06/fig_6_13_polling_vs_interrupt_tim.png)

*Hình 6.13 – So sánh Polling `UIF` với Ngắt định kỳ `TIM6` và dạng sóng đo GPIO `2 ms` (`500 Hz`) khi ngắt `1 ms` đảo chân.*

</div>

### 6.4.2 Cơ chế Callback HAL chuẩn và luồng ánh xạ 3 lớp

Mọi Timer trong HAL đều dùng chung một hàm phản hồi **`HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)`** (được gọi từ `HAL_TIM_IRQHandler(&htimx)` bên trong `TIMx_IRQHandler()` — **NVIC chỉ đưa CPU tới IRQ Handler; HAL IRQ Handler mới gọi Callback**, **Hình 6.14**).

> [!CAUTION] **Quy tắc Callback HAL:**
> Chỉ định nghĩa **duy nhất một** hàm `HAL_TIM_PeriodElapsedCallback()` và kiểm tra `if (htim->Instance == TIM6)`. Không đặt tên hàm khác như `..._App()` vì HAL chỉ gọi đúng tên chuẩn `__weak` của nó.

```c
static volatile uint8_t s_tim6_event = 0U;

/* Chọn MỘT trong hai cách xử lý bên trong HAL_TIM_PeriodElapsedCallback(): */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM6) {
        /* Phương án A (tác vụ cực ngắn): HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); */
        /* Phương án B (khuyến nghị): đặt cờ rồi xử lý nghiệp vụ dài trong main()
         * Lưu ý: cờ 1 bit có thể gộp nhiều lần tràn nếu main() bận lâu hơn chu kỳ Timer */
        s_tim6_event = 1U;
    }
}
```

<div align="center">

![Luồng ánh xạ 3 lớp khởi tạo an toàn và xử lý ngắt chu kỳ Timer trong thư viện STM32Cube HAL](images/ch06/fig_6_14_6_15_hal_timer_irq_flow.png) &nbsp;&nbsp; ![Ánh xạ cấu trúc TIM_Base_InitTypeDef cùng các hàm và macro HAL Timer xuống thanh ghi phần cứng](images/ch07/fig_07_hal_tim_register_map.png)

*Hình 6.14 & Hình 6.15 – Luồng ánh xạ 3 lớp xử lý ngắt Timer và ánh xạ `TIM_Base_InitTypeDef` xuống thanh ghi (Phỏng theo RM0090 Rev 21 & STM32CubeF4).*

</div>

| Hàm / Macro HAL Timer (Trọng tâm Chương 06) | Tác động thanh ghi & Lưu ý kỹ thuật |
| :--- | :--- |
| `HAL_TIM_Base_Init(&htim)` / `DeInit()` | Gọi `MspInit()`, nạp `PSC`, `ARR`, `CR1`, phát `UG` (có thể dựng `UIF`) |
| `HAL_TIM_Base_Start(&htim)` / `Stop()` | Bật/tắt `TIMx_CR1.CEN` |
| `HAL_TIM_Base_Start_IT(&htim)` / `Stop_IT()` | Bật/tắt `DIER.UIE` và `CEN` (**không tự bật NVIC**) |
| `HAL_TIM_IRQHandler(&htim)` | Kiểm tra nhiều cờ ngắt trong `TIMx_IRQHandler()`, xóa cờ và gọi Callback |
| `HAL_TIM_PeriodElapsedCallback(&htim)` | **Callback trọng tâm Chương 06** khi tràn (`UIF`) *(các Callback OC/PWM/IC thuộc Ch. 07–08)* |
| `__HAL_TIM_GET_COUNTER()` / `_SET_COUNTER()` | Đọc/ghi trực tiếp `TIMx_CNT` |
| `__HAL_TIM_CLEAR_FLAG(&htim, TIM_FLAG_UPDATE)` | Ghi `TIMx->SR = ~TIM_FLAG_UPDATE` (`rc_w0`, tránh `&=`) |

*Bảng 6.6 – Bảng tra cứu gọn API và Macro HAL Timer cho Chương 06.*

### 6.4.3 Ví dụ chuẩn HAL: `TIM6` tạo ngắt `1 s` trên CubeMX & Kit F4VE

Trên **STM32CubeMX** (kế thừa `STM32F407VET6_F4VE_BASE` có `TIMCLK_APB1 = 84 MHz`): bật `TIM6` (*Activated*), đặt `Prescaler = 8399`, `Counter Mode = Up`, `Period = 9999`, `Auto-reload preload = Enable`; vào tab **NVIC Settings** tích `TIM6 global interrupt, DAC1 and DAC2 underrun error interrupts`.

```c
TIM_HandleTypeDef htim6;
static volatile uint8_t s_tim6_1s_flag = 0U;

int main(void) {
    HAL_Init();
    SystemClock_Config();                               /* TIMCLK(APB1) = 84 MHz */
    MX_GPIO_Init();                                     /* Đã nạp sẵn LED1 (PA6) = HIGH (Tắt) */
    MX_TIM6_Init();                                     /* PSC = 8399, ARR = 9999, NVIC Enabled */

    __HAL_TIM_CLEAR_FLAG(&htim6, TIM_FLAG_UPDATE);      /* Xóa cờ UIF trước khi bật ngắt */
    if (HAL_TIM_Base_Start_IT(&htim6) != HAL_OK) {
        Error_Handler();
    }

    while (1) {
        if (s_tim6_1s_flag != 0U) {
            s_tim6_1s_flag = 0U;
            HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);      /* Ngắt 1 s -> chu kỳ sáng-tắt LED là 2 s */
        }
    }
}
```
*(Kiểm chứng Debugger `Q6.4`: đặt breakpoint sau `HAL_TIM_Base_Init(&htim6)` xem `TIM6->SR.UIF`; xác nhận nếu không gọi `__HAL_TIM_CLEAR_FLAG()` trước `Start_IT()`, Callback có thể chạy ngay lập tức 1 lần.)*

---

## 6.5 So sánh SysTick và Timer ngoại vi

| Bài toán | Chọn công cụ | Lý do kỹ thuật |
| :--- | :--- | :--- |
| Tạo trục tick hệ thống `1 ms` (`HAL_GetTick`) | **`SysTick`** | Tích hợp sẵn trong lõi Cortex-M4, chuẩn hóa cho HAL/RTOS |
| Tạo ngắt định kỳ độc lập, đếm xung ngoài, PWM, IC | **Timer ngoại vi (`TIMx`)** | Không làm hỏng cấu hình `SysTick` của HAL, có `PSC`, kênh I/O và 16/32-bit |

*Bảng 6.7 – Hướng dẫn chọn `SysTick` và Timer ngoại vi.*

> [!NOTE] **Nguyên tắc chọn Timer trong dự án:** Luôn chọn Timer theo 4 tiêu chí: **(1) chức năng cần dùng** (Time-Base đơn thuần chọn `TIM6/7`, đếm ngoài/PWM/IC chọn `TIM2–5`), **(2) độ rộng bộ đếm** (`16-bit` hay `32-bit`), **(3) nguồn clock** (`APB1 84 MHz` hay `APB2 168 MHz`), và **(4) tài nguyên đang được các module khác sử dụng**.

---

## 6.6 Thực hành Polling và Timer Interrupt (`Buổi 08`)

### 6.6.1 Polling – Tạo khoảng trễ đọc `CNT` (`Buổi 08`)

Trên `TIM6` cấu hình `PSC = 83` (`1 µs/tick`), `ARR = 9999` (`CNT` chạy `0..9999`), đã gọi `HAL_TIM_Base_Start(&htim6)` trước và dành riêng `TIM6` cho hàm Delay này. **Lưu ý:** Không được âm thầm ép `t_us > 9999` về `9999` làm sai lệch yêu cầu thời gian của người gọi; trả về `0U` báo lỗi nếu tham số ngoài `[1 .. 9999]`:

```c
/* Yêu cầu: TIM6 đang chạy (HAL_TIM_Base_Start) ở 1 us/tick, ARR = 9999, không dùng cho việc khác.
 * Trả về: 1U nếu thành công, 0U nếu t_us == 0 hoặc t_us > 9999 (vượt ARR sẽ treo vô hạn). */
uint8_t delay_us(uint16_t t_us) {
    if ((t_us == 0U) || (t_us > 9999U)) { return 0U; }
    __HAL_TIM_SET_COUNTER(&htim6, 0U);
    while (__HAL_TIM_GET_COUNTER(&htim6) < t_us) { }
    return 1U;
}

/* Hàm Delay Blocking: chỉ dùng cho kiểm thử ngắn, không dùng quản lý nhiều tác vụ */
void delay_ms(uint16_t t_ms) {
    while (t_ms > 0U) {
        (void)delay_us(1000U);
        t_ms--;
    }
}
```

### 6.6.2 Timer Interrupt – Tạo ngắt chu kỳ và phân biệt chu kỳ LED (`Buổi 08`)

Nếu `TIM6` ngắt mỗi **`1 s`** và mỗi lần ngắt gọi `HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6)`, LED1 sáng `1 s` rồi tắt `1 s` → **chu kỳ sáng–tắt hoàn chỉnh là `2 s` (`0,5 Hz`)**. Muốn LED chớp chu kỳ `1 s` (`1 Hz`), phải đặt chu kỳ ngắt là `500 ms` (`ARR = 4999` ở `10 kHz`).

---

## 6.7 Chế độ đếm sự kiện ngoài (External Event Counter)

### 6.7.1 Timer vs Counter, vai trò `PSC` và External Clock Mode 1 (**Hình 6.16**)

Timer (đếm xung nội `CK_INT`) và Counter (đếm xung ngoài `TIx` / `ETR`) dùng chung mạch đếm `TIMx_CNT`. Ở chế độ Counter, xung ngoài vẫn đi qua bộ chia `PSC`: $f_{\text{CNT}} = \frac{f_{\text{EXT}}}{\text{PSC} + 1}$ (đặt `PSC = 0` để đếm `1:1`).

Giáo trình lấy **External Clock Mode 1 (`TI1FP1` trên `PA0 - AF1` của `TIM2`)** làm cấu hình chuẩn vì mạch đường tín hiệu rõ ràng trên Kit F4VE *(External Clock Mode 2 dùng chân `ETR` – **Hình 6.17** – xem thêm trong tài liệu RM0090 Mục 18.3.3)*.

<div align="center">

![Đường đi tín hiệu từ chân TIx đến xung nhịp bộ đếm CK_PSC theo RM0090 Rev 21 Figure 155](images/ch06/fig_6_16_6_17_ti2_external_clock.png) &nbsp;&nbsp; ![Khối ngõ vào kích ngoài ETR trích từ RM0090 Rev 21 Figure 157](images/ch07/fig_07_15_etr_input_block.png)

*Hình 6.16 & Hình 6.17 – Đường đi tín hiệu `TIx` (Mode 1, trái) và khối `ETR` (Mode 2 – đọc thêm, phải) (Phỏng theo RM0090 Rev 21, Figure 155 & 157).*

</div>

### 6.7.2 Bộ lọc số ngõ vào (`Digital Filter`)

Bộ lọc số tại ngõ vào `TIx` (`ICxF[3:0]`) hoặc `ETR` (`ETF[3:0]`) yêu cầu tín hiệu ổn định trong `N` mẫu liên tiếp ở tần số `f_SAMPLING` (chia từ `f_DTS = TIMCLK / CKD`) (**Hình 6.18**). Lưu ý: **bộ lọc càng mạnh (giá trị `ICxF`/`ETF` càng lớn) thì đòi hỏi xung đầu vào phải ổn định lâu hơn** — không mặc nhiên chọn mức lọc tối đa `0xF` cho mọi tín hiệu; cần chọn theo tần số và độ rộng xung đầu vào để không lọc mất xung kiểm thử từ bộ phát xung. Bộ lọc số chỉ loại **gai nhiễu điện hẹp cỡ vài µs**, **không thay thế được chống dội nút nhấn cơ khí (`5–20 ms`)** *(bảng tra đầy đủ 16 mức `ICxF`/`ETF` xem Chương 08 hoặc RM0090 Mục 18.4.7)*.

<div align="center">

![Giản đồ nguyên lý lấy mẫu bộ lọc số ICxF và ETF loại bỏ gai nhiễu hẹp cùng giới hạn chống dội nút nhấn](images/ch06/fig_6_18_digital_filter_waveform.png)

*Hình 6.18 – Nguyên lý lấy mẫu bộ lọc số ngõ vào và so sánh phạm vi lọc nhiễu (µs) với dội phím (ms) (Phỏng theo RM0090 Rev 21).*

</div>

### 6.7.3 Cấu hình `TIM2` đếm xung ngoài (`PA0 - AF1`) bằng CMSIS và HAL

```c
/* ===== CÁCH 1: CMSIS HOÀN CHỈNH (TIM2 External Clock Mode 1 trên PA0 - AF1) ===== */
static void TIM2_Counter_CMSIS_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;
    (void)RCC->APB1ENR;

    GPIOA->MODER  = (GPIOA->MODER  & ~(3UL << 0)) | (2UL << 0);   /* PA0 = Alternate Function */
    GPIOA->PUPDR  = (GPIOA->PUPDR  & ~(3UL << 0)) | (2UL << 0);   /* Pull-down nếu dùng WK_UP */
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~(0xFUL << 0)) | (1UL << 0); /* AF1 = TIM2_CH1 */

    TIM2->CCMR1 = (TIM2->CCMR1 & ~(TIM_CCMR1_CC1S | TIM_CCMR1_IC1F))
                | (1UL << TIM_CCMR1_CC1S_Pos)                     /* CC1S = 01b: chọn TI1 làm đầu vào */
                | (0x3UL << TIM_CCMR1_IC1F_Pos);                  /* Lọc số vừa (8 mẫu CK_INT) để không mất xung nhanh */
    TIM2->CCER &= ~(TIM_CCER_CC1P | TIM_CCER_CC1NP);              /* CC1P/CC1NP = 00b: bắt sườn lên */
    TIM2->SMCR  = (TIM2->SMCR & ~(TIM_SMCR_TS | TIM_SMCR_SMS))
                | (5UL << TIM_SMCR_TS_Pos)                        /* TS = 101b: chọn TI1FP1 */
                | (7UL << TIM_SMCR_SMS_Pos);                      /* SMS = 111b: External Clock Mode 1 */

    TIM2->PSC = 0U;                                               /* Đếm 1:1 từng xung */
    TIM2->ARR = 9U;                                               /* Đếm 0..9 (10 xung) rồi tràn */
    TIM2->EGR = TIM_EGR_UG;
    TIM2->SR  = ~TIM_SR_UIF;
    TIM2->CR1 |= TIM_CR1_CEN;                                     /* CEN = 1: cho phép bộ đếm chạy */
}
```

```c
/* ===== CÁCH 2: HAL ĐẦY ĐỦ (GPIO AF + ConfigClockSource + NVIC + Start_IT) ===== */
TIM_HandleTypeDef htim2;

void TIM2_Counter_HAL_Init(uint8_t use_interrupt) {
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_TIM2_CLK_ENABLE();

    GPIO_InitTypeDef g = {0};
    g.Pin       = GPIO_PIN_0;
    g.Mode      = GPIO_MODE_AF_PP;
    g.Pull      = GPIO_PULLDOWN;
    g.Speed     = GPIO_SPEED_FREQ_LOW;
    g.Alternate = GPIO_AF1_TIM2;                                  /* Bắt buộc gán AF1 cho PA0 */
    HAL_GPIO_Init(GPIOA, &g);

    htim2.Instance               = TIM2;
    htim2.Init.Prescaler         = 0U;
    htim2.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim2.Init.Period            = 10U - 1U;                      /* Đếm đủ 10 xung (0..9) */
    htim2.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim2.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_Base_Init(&htim2) != HAL_OK) { Error_Handler(); }

    TIM_ClockConfigTypeDef sClk = {0};
    sClk.ClockSource   = TIM_CLOCKSOURCE_TI1;
    sClk.ClockPolarity = TIM_CLOCKPOLARITY_RISING;
    sClk.ClockFilter   = 0x0FU;
    if (HAL_TIM_ConfigClockSource(&htim2, &sClk) != HAL_OK) { Error_Handler(); }

    __HAL_TIM_CLEAR_FLAG(&htim2, TIM_FLAG_UPDATE);
    if (use_interrupt != 0U) {
        HAL_NVIC_SetPriority(TIM2_IRQn, 1U, 0U);
        HAL_NVIC_EnableIRQ(TIM2_IRQn);
        if (HAL_TIM_Base_Start_IT(&htim2) != HAL_OK) { Error_Handler(); }
    } else {
        if (HAL_TIM_Base_Start(&htim2) != HAL_OK) { Error_Handler(); } /* Polling CNT */
    }
}
```

> [!IMPORTANT] **Lưu ý về tín hiệu thử nghiệm khi kiểm chứng `TIM2->CNT`:**
> - **Dùng bộ phát xung vuông chuẩn** nối vào `PA0` để kiểm chứng số xung chính xác (ví dụ phát `20` xung thì `CNT` tăng đúng `20`).
> - **Nút nhấn `WK_UP` (`PA0`) chỉ dùng để quan sát hiện tượng dội tiếp điểm cơ khí** — tuyệt đối không lấy kết quả đếm dư do dội phím cơ khí để kết luận cấu hình Timer bị sai!

*(Đọc thêm / Vận dụng nâng cao — Tích lũy tổng số xung `ovf * (ARR + 1) + CNT`: Công thức này chỉ chính xác khi `ovf` được cập nhật đồng bộ với `CNT`. Cần lưu ý các trường hợp biên: Timer vừa tràn nhưng ISR chưa kịp chạy; CPU đang khóa ngắt lúc đọc `CNT`; xảy ra nhiều lần tràn trước khi `UIF` được xử lý; hoặc cờ 1 bit làm mất lần tràn.)*

---

## 6.8 Tổng kết, Quy trình chẩn đoán và Đọc thêm

### 6.8.1 Tóm tắt Vùng A & Vùng B và Liên kết Chương 06–07–08 (**Hình 6.19**)

<div align="center">

![Bản đồ Timer tổng kết Chương 7 tô vùng A và B đã hoàn thành](images/ch06/fig_6_19_summary_roadmap.png)

*Hình 6.19 – Bản đồ Timer tổng kết Chương 06: hoàn thành Vùng A (Nguồn xung & `PSC`) và Vùng B (Time-Base Unit); làm nền cho Chương 07 (Vùng C) và Chương 08 (Vùng D).*

</div>

- **Chương 06 (Buổi 08–09):** Time-Base (`TIMCLK`, `PSC`, `CNT`, `ARR`, `UEV/UIF`, `ARPE`) & External Event Counter.
- **Chương 07:** Output Compare & PWM (Vùng C — `CCRx`, `OCxM`, `CCxP`).
- **Chương 08:** Input Capture & Đo lường tín hiệu (Vùng D — `ICxF`, `CCRx`, đo tần số/Duty).

### 6.8.2 Quy trình chẩn đoán 7 bước khi Timer không hoạt động

Khi Timer không chạy hoặc ngắt không kích hoạt, kiểm tra tuần tự trên Debugger theo đúng 7 bước:
1. **Kiểm tra clock RCC:** Bit `TIMxEN` trong `RCC->APB1ENR` / `APB2ENR` (và `GPIOxEN` nếu dùng chân ngoài).
2. **Kiểm tra `TIMCLK`:** Kiểm tra `PPRE1`/`PPRE2` trong `RCC->CFGR` để xác nhận có nhân đôi `2 × PCLK` hay không.
3. **Kiểm tra `PSC` và `ARR`:** Đảm bảo `PSC = div - 1`, `ARR = N - 1` và `ARR > 0` (tránh `ARR = 0` trên Basic Timer).
4. **Kiểm tra `CEN`:** Bit 0 của `TIMx->CR1` đã bằng `1` chưa.
5. **Kiểm tra `CNT`:** Quan sát `TIMx->CNT` có thay đổi hay đứng yên.
6. **Kiểm tra `UIF`:** Bit 0 của `TIMx->SR` có lên `1` khi tràn và có được xóa đúng chuẩn `rc_w0` chưa.
7. **Nếu dùng ngắt:** Kiểm tra `TIMx->DIER.UIE = 1`, `NVIC->ISER` đã mở, `TIMx_IRQHandler()` có gọi `HAL_TIM_IRQHandler()` và kiểm tra `htim->Instance` trong Callback.

### 6.8.3 Đọc thêm *(Tự học / Nâng cao)*
- **Stopwatch 32-bit (`TIM2`, `PSC = 83` → `1 µs/tick`):** Đo `(uint32_t)(end - start) * 1 µs`; lưu ý `WCET` là thời gian trường hợp xấu nhất, không kết luận chỉ từ 1 lần đo.
- **Advanced-Control Timer (`TIM1`, `TIM8`, **Hình 6.20**):** Chỉ giới thiệu `RCR`, kênh bù `CH1N–3N`, `Dead-time`, `BKIN` và `MOE` (chi tiết cấu hình liên hệ Chương 07).

<div align="center">

![Sơ đồ khối phần cứng Advanced-Control Timer TIM1 và TIM8 trích từ RM0090 Rev 21 Figure 86](images/ch06/fig_6_20_advanced_timer_block.png)

*Hình 6.20 – Sơ đồ khối Advanced-Control Timer `TIM1`/`TIM8` (Đọc thêm; Phỏng theo RM0090 Rev 21, Figure 86).*

</div>

---

## 6.9 Câu hỏi, Bài tập và Thực hành phân bổ theo 2 buổi

### 6.9.1 Câu hỏi trắc nghiệm & Tính toán trọng tâm (`Buổi 08`)

1. Với `SYSCLK = 168 MHz`, `PPRE1 = /4`, `TIMCLK` cấp cho `TIM6` bằng bao nhiêu? Nếu đổi `PPRE1 = /1` với `HCLK = 42 MHz` thì `TIMCLK` bằng bao nhiêu?
2. Tính `PSC` và `ARR` cho `TIM6` (`TIMCLK = 84 MHz`) tạo chu kỳ `1 ms`, `10 ms`, `100 ms` và `1 s`.
3. Giải thích vì sao `PSC` luôn cần `UEV` (`EGR.UG`) để nạp xuống tầng hoạt động, còn `ARR` phụ thuộc bit `ARPE`.
4. Nếu `TIM6` ngắt `1 s` và trong Callback đảo `PA6`, chu kỳ sáng–tắt hoàn chỉnh của LED1 là bao nhiêu?
5. Với `TIMCLK = 84 MHz`, `CKD = 01b` (`/2` → `f_DTS = 42 MHz`) và bộ lọc ngõ vào `ETF = 1011b` (`f_SAMPLING = f_DTS / 16`, `N = 6`), tính `t_filter` và giải thích vì sao bộ lọc số này không thay thế được debounce nút nhấn cơ khí.

### 6.9.2 Bài tập Thực hành & Debugger theo Buổi 08–09 (`Q6.1–Q6.6`)

| Buổi | Mã bài | Nội dung thực hành & Kiểm chứng bắt buộc |
| :-: | :-: | :--- |
| **Buổi 08** | **TH1 + `Q6.1–Q6.2`** | Tính `PSC`/`ARR`; cấu hình `TIM6` Polling `1 MHz` (`Q6.1`: kiểm tra `EGR.UG` dựng `UIF` rồi xóa `SR = ~UIF`; `Q6.2`: quan sát `CNT`, `DBGMCU_TIM6_STOP`). |
| **Buổi 08** | **TH2 + `Q6.3`** | *(Vận dụng)* Đổi `ARR` từ `9999` xuống `4999` lúc `CNT ≈ 7000` ở `ARPE = 0` và `ARPE = 1` (`Q6.3`). |
| **Buổi 08** | **TH3 + `Q6.4`** | Cấu hình `TIM6` ngắt `1 s` bằng CubeMX + HAL đảo LED1 (`PA6`) qua cờ sự kiện ở `main()`; kiểm tra `UIF` ngay sau `HAL_TIM_Base_Init()` (`Q6.4`). |
| **Buổi 09** | **TH4 + `Q6.5–Q6.6`** | Cấu hình `TIM2` External Clock Mode 1 trên `PA0` (`ARR = 9`, đủ 10 xung đảo LED2 `PA7`). Kiểm chứng `CNT` bằng bộ phát xung chuẩn và quan sát dội phím bằng `WK_UP` (`Q6.5`); kiểm tra `CC1S`, `TS`, `SMS` trên SFRs (`Q6.6`). |
| *Mở rộng* | *Tự học* | Stopwatch `TIM2` 32-bit (`1 µs/tick`); bộ đếm tích lũy `ovf * (ARR + 1) + CNT` có xử lý đồng bộ tràn. |

*Bảng 6.8 – Phân bổ thực hành và khảo sát Debugger theo Buổi 08 và Buổi 09.*

### 6.9.3 Tài liệu tham khảo
1. STMicroelectronics, *RM0090 Reference Manual Rev 21*: Chapter 7 (Clock tree), Chapter 12 (Table 62 `TIM6_DAC`), Chapter 18 (General-purpose Timers, Mục `18.3.3` External Clock Mode 1 & 2), Chapter 20 (Basic Timers `TIM6`/`TIM7`).
2. STMicroelectronics, *Datasheet STM32F407xx (DS8626)* & *STM32CubeF4 MCU Package* *(kiểm tra đúng phiên bản HAL trong project đang dùng trước khi đối chiếu hành vi API)*.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab6a - Su dung Timer tao dinh thoi va ngat chu ky|Lab6a: Sử dụng Timer tạo định thời và ngắt chu kỳ (Buổi 08)]]**
> - Xem **[[Lab6b - Dem su kien ben ngoai bang Timer Counter|Lab6b: Đếm sự kiện bên ngoài bằng Timer Counter (Buổi 09)]]**

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 05: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI](Chương%2005%20(Mới)%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 07: Output Compare và Điều chế độ rộng xung (PWM) →](Chương%2007%20(Mới)%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_06 #timer #counter #time_base #hal #bare_metal #debugger
