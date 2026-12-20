> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 06: Bộ định thời Timer cơ bản và đa năng](Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 08: Input Capture và Đo lường Tín hiệu →](Chương%2008%20(Mới)%20-%20Input%20Capture%20và%20Đo%20lường%20Tín%20hiệu.md)

---

# Chương 7: Output Compare và Điều chế độ rộng xung (PWM)

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Kế thừa trực tiếp khối **Time-Base Unit** của Chương 06, chương này trình bày nhánh điều khiển tín hiệu đầu ra (**Vùng C – Output Compare & PWM**) của khối Capture/Compare Unit (**CCU**) trên **STM32F407VET6** theo tuyến: **Compare Match (`CNT = CCRx`) → Output Compare (`OC Toggle`) → Nguyên lý PWM căn cạnh (`Edge-aligned`, đếm lên) → `PWM Mode 1/2` & cực tính `CCxP` → Tính toán `PSC`/`ARR`/`CCR` → Lập trình CMSIS & HAL → Ứng dụng LED, Servo SG90 và đo kiểm Oscilloscope**. Các nội dung mở rộng (`OPM`, `Center-aligned`, `MOE/BDTR`, `OC Toggle đa tần số`, `LED RGB`, `Động cơ DC`, `Buzzer`) được tách riêng vào **Mục 7.11 (Đọc thêm)**.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có khả năng:
> 1. Giải thích cấu trúc kênh **Capture/Compare Unit (CCU)**, sự kiện phần cứng **Compare Match (`CNT = CCRx`)** và cấu hình chế độ **OC Toggle** tạo sóng vuông `50%` bằng Timer.
> 2. Tính đúng `PSC`, `ARR`, `CCR` theo tần số và **Duty Cycle** cho **PWM căn cạnh, đếm lên**, kèm điều kiện giới hạn phần cứng cho `0%` và `100%`.
> 3. Tách bạch hai tầng **`PWM Mode 1/2` (`OCxM`)** và **cực tính (`CCxP`)**, phân biệt mức tích cực (`Active Level`) với mức điện áp `HIGH`/`LOW` để cấu hình đúng LED đấu kiểu Sink (`PA6`, `PA7`) trên Kit F4VE.
> 4. Lập trình xuất xung PWM bằng **thanh ghi/CMSIS** (đối chiếu trạng thái thanh ghi trước/sau khởi tạo) và **STM32CubeMX / HAL** (phương pháp chính, kèm cấu hình GPIO AF và kiểm tra trạng thái trả về).
> 5. Triển khai hai ứng dụng trọng tâm: **điều khiển độ sáng LED** (`Fade LED` / nút nhấn) và **điều khiển góc Servo SG90 (`50 Hz`)**, đồng thời đo kiểm tần số và độ rộng xung trên **Oscilloscope / Logic Analyzer**.

> [!NOTE] **Kiến thức tiên quyết và Phân bổ 2 buổi học (Buổi 10–11):**
> - **Kế thừa từ Chương 03 & 06:** GPIO ở chế độ **Alternate Function (`MODER`, `AFR`)** (Chương 03); khối **Time-Base Unit** (`TIMCLK = 84 MHz` trên APB1, `PSC = 83`, `ARR = 999` → `f_CNT = 1 MHz`, `T_UEV = 1 ms`) từ Chương 06.
> - **Phân bổ 2 buổi học:**
>   - **Buổi 10 (Output Compare – `Lab7a`):** Cấu trúc CCU, `Compare Match`, cấu hình `OC Toggle` trên `TIM3_CH1` (`PA6`) tạo sóng vuông và đo tần số đối chiếu công thức.
>   - **Buổi 11 (PWM – `Lab7b`):** Nguyên lý PWM, `PWM Mode 1/2`, `CCxP`, tính `PSC/ARR/CCR`, lập trình CMSIS/HAL điều khiển LED D1 và Servo SG90 (`PC7`, `50 Hz`).
> - **Chuẩn bị cho Chương 08:** Cơ chế `CCRx` theo chiều xuất tín hiệu ở chương này đối xứng với chiều thu/chụp (`Input Capture`) ở Chương 08.

---

## 7.1 Cấu trúc Capture/Compare Unit và nguyên lý hoạt động

Các Timer đa năng (`TIM2–TIM5`, `TIM9–TIM14`) và nâng cao (`TIM1`, `TIM8`) tích hợp `1–4` kênh **Capture/Compare Unit (CCU)** gắn với thanh ghi `TIMx_CCRx`. Một kênh CCU đảm nhiệm 3 chức năng theo hướng cấu hình:
1. **Input Capture (`CCxS ≠ 00b`):** Chốt `CNT → CCRx` khi có cạnh tín hiệu vào (học chuyên sâu ở **Chương 08**).
2. **Output Compare (`CCxS = 00b`):** So sánh `CNT == CCRx` để tạo sự kiện hoặc đổi trạng thái ngõ ra (**Mục 7.2–7.3**).
3. **PWM Generation:** Là chế độ chuyên biệt của Output Compare dùng kết quả so sánh `CNT` và `CCRx` trong suốt chu kỳ `ARR` để tạo chuỗi xung vuông điều chỉnh được Duty Cycle (**Mục 7.4–7.8**).

*(Lưu ý: `One-Pulse Mode – OPM` là chế độ ở cấp toàn Timer bật bằng `TIMx_CR1.OPM`, không phải chế độ thứ tư của riêng CCU — xem Mục 7.11.)*

### Cấu trúc phần cứng và luồng tín hiệu kênh Capture/Compare

<div align="center">

![Mạch chính của kênh Capture/Compare số 1 theo RM0090 Figure 160](images/ch07/fig_7_1_capture_compare_channel1_main_circuit.png)

*Hình 7.1 – Mạch chính của kênh Capture/Compare số 1, tô sáng nhánh Output Compare / PWM (Phỏng theo RM0090 Rev 21, Figure 160).*

</div>

<div align="center">

![Chuỗi tạo tín hiệu PWM từ TIMx_CNT qua CCR, OCxM, CCxP, CCxE tới GPIO AF và minh họa số ARR bằng 9, CCR bằng 4](images/ch07/fig_7_2_pwm_signal_pipeline_and_cnt.png)

*Hình 7.2 – Chuỗi tạo tín hiệu từ `TIMx_CNT` đến `GPIO AF` (trên) và minh họa số PWM Mode 1 đếm lên với `ARR = 9`, `CCR = 4` (`10` bước, `D = 40%`, dưới).*

</div>

**Phân tích luồng tín hiệu trên Hình 7.1 và Hình 7.2:**
1. **Khối so sánh (`TIMx_CNT` & `TIMx_CCRx`):** Thanh ghi `CCRx` lưu ngưỡng so sánh (khi bật `OCxPE = 1`, giá trị mới nằm ở Preload và chỉ sang tầng hoạt động tại `UEV` để tránh méo xung giữa chu kỳ).
2. **Bộ tạo tín hiệu tham chiếu (`OCxM[2:0]`):** Quyết định trạng thái logic nội bộ **`OCxREF`** (`Active` hay `Inactive`) dựa trên kết quả so sánh.
3. **Tầng cực tính & công tắc đầu ra (`CCxP` & `CCxE`):** `CCxP` chọn mức điện áp cho trạng thái Active (`0`: `HIGH`, `1`: `LOW`); `CCxE` đóng/mở đường xuất ra chân vật lý.
4. **Chân `GPIO AF`:** Chân GPIO cấu hình `Alternate Function` nhận tín hiệu từ Timer (mạch phần cứng tự tạo từng cạnh xung, CPU không phải đảo chân bằng phần mềm mỗi chu kỳ).

---

## 7.2 Nguyên lý Output Compare và Compare Match

Khi kênh cấu hình Output (`CCxS = 00b`), phần mềm nạp mốc mục tiêu vào `TIMx_CCRx`. Trong lúc `TIMx_CNT` tăng đều theo `f_CNT`, mạch so sánh phần cứng liên tục kiểm tra:

$$
\mathrm{TIMx\_CNT} = \mathrm{TIMx\_CCRx}
$$

Tại nhịp đồng hồ thỏa điều kiện (**Compare Match**):
1. Tín hiệu nội bộ `OCxREF` đổi trạng thái theo `OCxM[2:0]`, đi qua `CCxP` và `CCxE` ra chân `TIMx_CHx`.
2. Cờ `TIMx_SR.CCxIF` tự dựng lên `1` (và phát yêu cầu ngắt sang NVIC nếu `TIMx_DIER.CCxIE = 1`).

> [!IMPORTANT] **Compare Match là sự kiện phần cứng:**
> Mạch so sánh đối chiếu `CNT == CCRx` ở mọi nhịp `f_CNT` mà **không cần CPU chạy vòng lặp kiểm tra `CNT`**.

---

## 7.3 Các chế độ Output Compare, trọng tâm OC Toggle

Ba bit `OCxM[2:0]` trong `TIMx_CCMR1` (CH1, CH2) / `TIMx_CCMR2` (CH3, CH4) quy định hành vi của `OCxREF` (**Bảng 7.1**, **Hình 7.3**):

| Mã `OCxM[2:0]` | Tên chế độ | Hành vi của `OCxREF` trong chế độ được chọn | Ứng dụng tiêu biểu |
| :-: | :--- | :--- | :--- |
| `000b` | **Frozen** *(Timing)* | Giữ nguyên ngõ ra; chỉ dựng cờ `CCxIF` khi `CNT = CCRx` | Tạo mốc định thời nội bộ |
| `001b` | **Set Active** | Đưa `OCxREF` lên `Active` khi `CNT = CCRx` | Tạo sườn kích sau trễ xác định |
| `010b` | **Set Inactive** | Đưa `OCxREF` về `Inactive` khi `CNT = CCRx` | Kết thúc xung đúng thời điểm |
| `011b` | **Toggle** | Đảo trạng thái `OCxREF` (`LOW ↔ HIGH`) mỗi khi `CNT = CCRx` | **Tạo sóng vuông Duty `50%`** *(Trọng tâm Buổi 9)* |
| `100b` | **Forced Inactive** | **Ép ngay** `OCxREF` về `Inactive` *(không phụ thuộc Compare Match `CNT = CCRx`)* | Tắt khẩn cấp ngõ ra bằng phần mềm |
| `101b` | **Forced Active** | **Ép ngay** `OCxREF` lên `Active` *(không phụ thuộc Compare Match `CNT = CCRx`)* | Đặt mức khởi đầu / kiểm tra tải |
| `110b` / `111b` | **PWM Mode 1 / 2** | So sánh liên tục theo vùng đếm (`CNT < CCRx` vs `CNT ≥ CCRx`) | **Điều chế độ rộng xung PWM** (Mục 7.4–7.8) |

*Bảng 7.1 – Tám chế độ `OCxM[2:0]` theo RM0090 Rev 21 *(lưu ý hai chế độ `Forced` ép trạng thái ngay, không chờ `CNT = CCRx`)**.*

<div align="center">

![Nguyên lý Compare Match, chế độ OC Toggle tạo sóng vuông 50 phần trăm và mở rộng One-Pulse Mode](images/ch07/fig_7_3_oc_compare_match_and_toggle.png)

*Hình 7.3 – Cơ chế Compare Match, chế độ **OC Toggle** tạo sóng vuông `50%` (trên) và **One-Pulse Mode (`OPM`)** (đọc thêm, dưới).*

</div>

### Ví dụ OC Toggle cơ bản trên `TIM3_CH1` (`PA6`) — Trọng tâm Buổi 9

Cần phân biệt rõ hai trường hợp tạo tần số của chế độ **OC Toggle (`OCxM = 011b`)**:
1. **Một lần Compare Match trong mỗi chu kỳ Timer (dùng `ARR` cố định):** Mỗi chu kỳ `T_UEV` chân ngõ ra đảo 1 lần nên cần 2 chu kỳ Timer mới được 1 chu kỳ sóng vuông (`Duty = 50%`):

$$
f_{\text{Toggle}} = \frac{\text{TIMCLK}}{2 \times (\text{PSC} + 1) \times (\text{ARR} + 1)}
$$

   *(Ví dụ Buổi 9 trên Kit F4VE: `TIM3` với `TIMCLK = 84 MHz`, `PSC = 83`, `ARR = 999`, `CCR1 = 500` → `T_UEV = 1 ms` → `PA6` xuất sóng vuông **`f_Toggle = 500 Hz` (`T = 2 ms`)**, không cần viết ISR!)*

```c
/* Ví dụ CMSIS Buổi 9: OC Toggle tạo sóng vuông 500 Hz trên PA6 (TIM3_CH1) */
void TIM3_CH1_OCToggle_500Hz_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    GPIOA->MODER  = (GPIOA->MODER  & ~(3UL << 12U)) | (2UL << 12U);   /* PA6 = AF */
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~(0xFUL << 24U)) | (2UL << 24U); /* AF2 = TIM3_CH1 */

    TIM3->CR1   = 0U;
    TIM3->PSC   = 83U;                                                /* 1 MHz */
    TIM3->ARR   = 999U;                                               /* Chu kỳ Timer 1 ms */
    TIM3->CCMR1 = (TIM3->CCMR1 & ~(TIM_CCMR1_CC1S | TIM_CCMR1_OC1M))
                | (3UL << TIM_CCMR1_OC1M_Pos);                        /* OC1M = 011b: Toggle */
    TIM3->CCER |= TIM_CCER_CC1E;
    TIM3->CCR1  = 500U;                                               /* Khớp 1 lần/chu kỳ */
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = ~TIM_SR_UIF;
    TIM3->CR1  |= TIM_CR1_CEN;
}
```
2. **Nhiều lần Compare Match cộng dồn (`ARR = 0xFFFF`, `CCRx += Δ_ticks` trong ISR) *(Nâng cao – xem Mục 7.11)*:** Tần số ngõ ra bằng $\frac{\text{TIMCLK}}{2 \times (\text{PSC} + 1) \times \Delta_{\text{ticks}}}$.

---

## 7.4 Nguyên lý PWM, quan hệ `PSC` / `ARR` / `CCR`

> [!NOTE] **Điều kiện áp dụng công thức PWM dưới đây:**
> Chỉ áp dụng cho **PWM căn cạnh (`Edge-aligned`), đếm lên (`Up-counting`), dùng xung nhịp nội `TIMCLK`** (không áp dụng cho Center-aligned hay khi `RCR > 0`):

$$
f_{\text{PWM}} = \frac{\text{TIMCLK}}{(\text{PSC} + 1)(\text{ARR} + 1)}, \qquad D\ (\%) = \frac{\text{CCR}}{\text{ARR} + 1} \times 100\%
$$

<div align="center">

![Dạng sóng PWM căn cạnh Edge-aligned theo RM0090 Figure 164](images/ch07/fig_7_4_7_5_edge_aligned_pwm_waveforms.png) &nbsp;&nbsp; ![Khối tầng ngõ ra của kênh Capture/Compare theo RM0090 Figure 161](images/ch08/fig_161_output_stage_capture_compare.png)

*Hình 7.4 & Hình 7.5 – Dạng sóng PWM căn cạnh (`ARR = 8`, RM0090 Fig. 164) và tầng ngõ ra `OCxM`/`CCxP`/`CCxE` (RM0090 Fig. 161).*

</div>

- **Ví dụ chuẩn & độ phân giải PWM:** Với `TIM3` (`TIMCLK = 84 MHz`), `PSC = 83` (`1 MHz`), `ARR = 999` → **`f_PWM = 1 kHz`**. Số bước điều chỉnh bằng `ARR + 1 = 1 000` bước, **mỗi bước `CCR` tương ứng `0,1%`** (độ phân giải lý thuyết $\log_2(1000) \approx 9{,}97$ bit).
- **Quan hệ dùng chung Timer:** Các kênh trên cùng một Timer dùng chung `PSC` và `ARR` nên **luôn cùng tần số `f_PWM`**, nhưng mỗi kênh có `CCR1..CCR4` riêng nên đặt **Duty Cycle độc lập**.
- **Điều kiện `0%` và `100%` (PWM Mode 1, đếm lên):**
  - `CCR = 0`: Không có khoảng tích cực → **`0%`**.
  - `CCR = ARR + 1` *(nếu giá trị này biểu diễn được trong thanh ghi `CCR`)*: Ngõ ra giữ trạng thái tích cực suốt chu kỳ → **`100%`**.
  - **Giới hạn Timer 16-bit:** Nếu đặt `ARR = 65 535`, giá trị `ARR + 1 = 65 536` vượt quá `16-bit` (tràn về `0` khi ghi vào `CCR`) → muốn đạt trọn `0%..100%` trên Timer 16-bit phải chọn `ARR < 65 535`.

---

## 7.5 `PWM Mode 1/2` và cực tính `CCxP`

Cần tách bạch hai tầng (**Hình 7.6**, **Bảng 7.2**):
1. **Tầng 1 (`OCxM`):** Quyết định logic `Active` / `Inactive` theo `CNT` và `CCR`:
   - **PWM Mode 1 (`110b`):** `CNT < CCR` → `Active`; `CNT ≥ CCR` → `Inactive`.
   - **PWM Mode 2 (`111b`):** `CNT < CCR` → `Inactive`; `CNT ≥ CCR` → `Active`.
2. **Tầng 2 (`CCxP`):** Quyết định điện áp vật lý của trạng thái `Active`: `CCxP = 0` (`Active High` = `3,3 V`), `CCxP = 1` (`Active Low` = `0 V`).

<div align="center">

![Dạng sóng 4 tổ hợp của PWM Mode 1, PWM Mode 2 và cực tính CCxP trên cùng trục TIMx_CNT](images/ch07/fig_7_6_pwm_modes_polarity.png)

*Hình 7.6 – Bốn tổ hợp giữa `PWM Mode 1/2` (`OCxM`) và cực tính `CCxP = 0 / 1` trên trục `TIMx_CNT` (đếm lên).*

</div>

| `OCxM` | `CCxP` | Mức chân khi `CNT < CCR` | Mức chân khi `CNT ≥ CCR` | Ứng dụng trên Kit F4VE |
| :--- | :-: | :-: | :-: | :--- |
| **PWM Mode 1** | `0` (`Active High`) | **`HIGH` (`3,3 V`)** | `LOW` (`0 V`) | Servo SG90 (`PC7`), tải tích cực cao |
| **PWM Mode 1** | `1` (`Active Low`) | **`LOW` (`0 V`)** | `HIGH` (`3,3 V`) | **LED D1/D3 (`PA6`/`PA7`, Active-Low)** |
| **PWM Mode 2** | `0` / `1` | `LOW` / `HIGH` | `HIGH` / `LOW` | Đảo pha logic so với Mode 1 |

*Bảng 7.2 – Trạng thái điện áp của 4 tổ hợp `OCxM` và `CCxP` (chế độ đếm lên).*

**Ví dụ LED D1 (`PA6`, Active-Low) với `PWM Mode 1`, `CC1P = 1`, `ARR = 999`, `CCR1 = 250`:**
- Trong `CNT = 0..249` (`CNT < CCR1`): `PA6 = LOW (0 V)` → **LED sáng (`25%`)**.
- Trong `CNT = 250..999` (`CNT ≥ CCR1`): `PA6 = HIGH (3,3 V)` → **LED tắt (`75%`)**.
- Do đó, trên Oscilloscope, tỷ lệ thời gian mức `HIGH` là `75%` còn `Duty` tích cực (thời gian LED sáng) là `25%` — **Duty Cycle không đồng nghĩa với tỷ lệ thời gian mức `HIGH`**!

---

## 7.6 Lập trình PWM bằng thanh ghi/CMSIS

Các thanh ghi cốt lõi nhánh Output Compare/PWM trên `TIM3`:
- **`TIMx_CCMR1` / `CCMR2` (**Hình 7.7**):** Đặt `CCxS = 00b` (Output), `OCxM = 110b` (PWM1) hoặc `111b` (PWM2), bật `OCxPE = 1` (Preload `CCRx`).
- **`TIMx_CCER`:** `CCxE` cho phép xuất tín hiệu ra chân; `CCxP` chọn cực tính (`0` High / `1` Low). *(Phải bật cả `CCxE` và `CR1.CEN` mới có xung).*
- **`TIMx_CCRx`:** Nạp giá trị Duty (`0 .. ARR + 1`).

<div align="center">

![Bản đồ bit thanh ghi TIMx_CCMR1 chế độ Output Compare theo RM0090 Mục 18.4.7](images/ch07/fig_7_7_diagram.png)

*Hình 7.7 – Bản đồ 16-bit thanh ghi `TIMx_CCMR1` (Phỏng theo RM0090 Rev 21, Mục 18.4.7).*

</div>

```c
/* Ví dụ CMSIS hoàn chỉnh: Xuất PWM 1 kHz trên PA6 (TIM3_CH1, LED D1 Active-Low) */
void TIM3_PWM_BareMetal_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    GPIOA->MODER   = (GPIOA->MODER   & ~(3UL << 12U)) | (2UL << 12U);   /* PA6 = AF */
    GPIOA->OTYPER &= ~(1UL << 6U);
    GPIOA->PUPDR  &= ~(3UL << 12U);
    GPIOA->OSPEEDR = (GPIOA->OSPEEDR & ~(3UL << 12U)) | (1UL << 12U);   /* Medium speed */
    GPIOA->AFR[0]  = (GPIOA->AFR[0]  & ~(0xFUL << 24U)) | (2UL << 24U); /* AF2 = TIM3_CH1 */

    TIM3->CR1   = 0U;
    TIM3->PSC   = 83U;                                                  /* 1 MHz */
    TIM3->ARR   = 999U;                                                 /* 1 kHz */
    TIM3->CCMR1 = (TIM3->CCMR1 & ~(TIM_CCMR1_CC1S | TIM_CCMR1_OC1M))
                | (6UL << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;        /* PWM1 + Preload */
    TIM3->CCER |= TIM_CCER_CC1P | TIM_CCER_CC1E;                        /* Active-Low + Enable CH1 */
    TIM3->CCR1  = 500U;                                                 /* Duty 50% */
    TIM3->CR1  |= TIM_CR1_ARPE;

    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = ~TIM_SR_UIF;
    TIM3->CNT   = 0U;
    TIM3->CR1  |= TIM_CR1_CEN;
}

/* Giới hạn 1000 là giá trị ARR + 1 (đạt 100% khi ARR = 999), không phải cực đại 65535 của ARR */
void TIM3_PWM_SetDuty(uint16_t ccr_value) {
    if (ccr_value > 1000U) { ccr_value = 1000U; }
    TIM3->CCR1 = ccr_value;
}
```

#### Bảng đối chiếu trạng thái thanh ghi trước và sau khi khởi tạo PWM (`TIM3_CH1` trên `PA6`)

| Thanh ghi | Trước khởi tạo (Reset) | Sau `TIM3_PWM_BareMetal_Init()` | Tác động vào chuỗi tạo xung |
| :--- | :-: | :-: | :--- |
| `GPIOA->MODER` (`[13:12]`) | `00b` (Input) | `10b` (AF) | Giao quyền điều khiển chân `PA6` cho ngoại vi |
| `GPIOA->AFR[0]` (`[27:24]`) | `0x0` | `0x2` (`AF2`) | Nối `PA6` vào ngõ ra `TIM3_CH1` |
| `TIM3->PSC` / `TIM3->ARR` | `0` / `0` | `83` / `999` | Tạo nhịp đếm `1 MHz` và chu kỳ PWM `1 ms` (`1 kHz`) |
| `TIM3->CCMR1` | `0x0000` | `CC1S=00, OC1M=110, OC1PE=1` | Chọn Output, PWM Mode 1 và bật Preload `CCR1` |
| `TIM3->CCER` | `0x0000` | `CC1E=1, CC1P=1` | Mở đường xuất kênh 1 với cực tính Active-Low |
| `TIM3->CCR1` | `0` | `500` | Đặt Duty Cycle ban đầu `500 / 1000 = 50%` |
| `TIM3->CR1` | `0x0000` | `ARPE=1, CEN=1` | Bật Preload `ARR` và cho phép bộ đếm chạy |

*Bảng 7.3 – Đối chiếu thanh ghi trước và sau khởi tạo PWM `1 kHz` trên `PA6`.*

---

## 7.7 Lập trình PWM bằng HAL *(Phương pháp triển khai chính)*

Hai cấu trúc HAL: **`TIM_HandleTypeDef`** (quản lý Timer: `PSC`, `ARR`, `ARPE`) và **`TIM_OC_InitTypeDef`** (quản lý kênh: `OCMode`, `Pulse`, `OCPolarity`). **Lưu ý:** `HAL_TIM_PWM_Init()` và `HAL_TIM_PWM_ConfigChannel()` **không tự cấu hình chân GPIO AF** — phải cấu hình `PA6` (`AF2`) trong `HAL_TIM_MspPostInit()` (do CubeMX sinh) hoặc hàm khởi tạo GPIO trước khi chạy:

```c
TIM_HandleTypeDef htim3 = {0};

void TIM3_PWM_HAL_Init(void) {
    /* 1. Cấp clock và cấu hình chân PA6 (AF2 - TIM3_CH1) tương đương HAL_TIM_MspPostInit() */
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_TIM3_CLK_ENABLE();
    GPIO_InitTypeDef g = {0};
    g.Pin = GPIO_PIN_6; g.Mode = GPIO_MODE_AF_PP; g.Pull = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_MEDIUM; g.Alternate = GPIO_AF2_TIM3;
    HAL_GPIO_Init(GPIOA, &g);

    /* 2. Cấu hình Time-Base (1 kHz) và kiểm tra giá trị trả về HAL_OK */
    htim3.Instance               = TIM3;
    htim3.Init.Prescaler         = 83U;
    htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim3.Init.Period            = 999U;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
    if (HAL_TIM_PWM_Init(&htim3) != HAL_OK) { Error_Handler(); }

    /* 3. Cấu hình kênh PWM Mode 1, Active-Low cho LED D1 */
    TIM_OC_InitTypeDef sConfigOC = {0};
    sConfigOC.OCMode     = TIM_OCMODE_PWM1;
    sConfigOC.Pulse      = 500U;
    sConfigOC.OCPolarity = TIM_OCPOLARITY_LOW;
    sConfigOC.OCFastMode = TIM_OCFAST_DISABLE;
    if (HAL_TIM_PWM_ConfigChannel(&htim3, &sConfigOC, TIM_CHANNEL_1) != HAL_OK) { Error_Handler(); }

    /* 4. Bắt đầu phát PWM phần cứng */
    if (HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1) != HAL_OK) { Error_Handler(); }
}
```

| Hàm / Macro HAL PWM trọng tâm | Tác động phần cứng & Ghi chú |
| :--- | :--- |
| `HAL_TIM_PWM_Init(&htim)` / `_ConfigChannel()` | Khởi tạo Time-Base, ghi `OCxM`, `OCxPE`, `CCxP`, `CCRx` |
| `HAL_TIM_PWM_Start(&htim, ch)` / `_Stop()` | Bật/tắt `CCxE` và `CEN` *(phát PWM phần cứng không bắt buộc dùng `Start_IT()`)* |
| `__HAL_TIM_SET_COMPARE(&htim, ch, val)` | Ghi trực tiếp `TIMx->CCRx = val` lúc đang chạy |

*Bảng 7.4 – Các hàm và macro HAL PWM trọng tâm.*

#### Hai hàm quy đổi Duty/CCR an toàn (tránh tràn phép cộng `arr + 1U`)

```c
/* Ép kiểu uint64_t TRƯỚC phép cộng + 1ULL để không bị tràn 32-bit nếu arr = 0xFFFFFFFF */
uint32_t PWM_DutyToCCR(uint32_t arr, uint32_t duty_percent) {
    if (duty_percent > 100U) { duty_percent = 100U; }
    return (uint32_t)((((uint64_t)arr + 1ULL) * duty_percent) / 100ULL);
}

uint32_t PWM_CCRToDuty(uint32_t arr, uint32_t ccr) {
    uint64_t period_steps = (uint64_t)arr + 1ULL;
    if ((uint64_t)ccr >= period_steps) { return 100U; }
    return (uint32_t)(((uint64_t)ccr * 100ULL) / period_steps);
}
```
*(Lưu ý kiểm tra giới hạn `CCR` theo độ rộng Timer: nếu dùng Timer 16-bit và `ARR = 65 535`, giá trị `65 536` trả về không thể ghi vừa thanh ghi `CCR` 16-bit.)*

---

## 7.8 Ứng dụng PWM điều khiển LED và Servo *(Hai ứng dụng trọng tâm)*

### 7.8.1 Fade LED D1 (`PA6`) và PWM 2 kênh LED onboard (`PA6`, `PA7`)

**Hình 7.8** minh họa 5 mức Duty `0%–100%` (`1 kHz`, `ARR = 999`) khi đo kiểm trên Oscilloscope.
- **Cách 1 (Minh họa đơn giản dùng `HAL_Delay()` — có chặn CPU):** tăng/giảm `pulse` từ `0` đến `1000` mỗi `15 ms` bằng `__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, pulse);`.
- **Cách 2 (Khuyến nghị — Non-Blocking dùng `HAL_GetTick()`):** kiểm tra `(uint32_t)(HAL_GetTick() - prev_tick) >= 15U` để vừa Fade LED mượt vừa quét nút nhấn đồng thời.
- **PWM nhiều kênh trên `TIM3`:** Bật đồng thời `TIM_CHANNEL_1` (`PA6`, LED D1 = `250` → `25%`) và `TIM_CHANNEL_2` (`PA7`, LED D3 = `500` → `50%`) để kiểm chứng hai kênh **cùng tần số `1 kHz` nhưng Duty độc lập**.

<div align="center">

![Dạng sóng PWM 1 kHz ở 5 mức Duty từ 0 đến 100 phần trăm và hướng dẫn đo Oscilloscope](images/ch07/fig_7_8_pwm_duty_levels_0_100.png)

*Hình 7.8 – Dạng sóng PWM `1 kHz` ở 5 mức Duty `0%–100%` và hướng dẫn đo kiểm trên Oscilloscope.*

</div>

### 7.8.2 Điều khiển góc quay Servo SG90 (`PC7` – `TIM3_CH2`, `50 Hz`)

Cấu hình `TIM3` trên **`PC7` (`AF2`)**, `TIM_OCPOLARITY_HIGH`: `PSC = 83` (`1 µs/tick`), `ARR = 19 999` → **`f_PWM = 50 Hz` (`T = 20 ms`)**, mỗi đơn vị `CCR2` ứng với `1 µs`. Ba mốc tham chiếu chuẩn (**Hình 7.9** – trái): **`1 ms` (`1000`)**, **`1,5 ms` (`1500`)** và **`2 ms` (`2000`)** *(lưu ý: đây là giá trị tham chiếu, không mặc định mọi Servo đều có cùng dải xung hay giới hạn góc — cần hiệu chỉnh thực tế tránh ép quá giới hạn cơ khí)*.

<div align="center">

![Xung điều khiển Servo SG90 chu kỳ 20 ms và sơ đồ tách nguồn công suất điều khiển động cơ DC qua cầu H](images/ch07/fig_7_9_servo_and_hbridge_apps.png)

*Hình 7.9 – Tín hiệu điều khiển Servo SG90 chu kỳ `20 ms` (`50 Hz`, trái) và sơ đồ tách nguồn công suất nối chung GND (phải).*

</div>

```c
#define SERVO_MIN_US  1000U   /* Hiệu chỉnh theo servo thực tế */
#define SERVO_MAX_US  2000U

void Servo_SetPulseUs(uint16_t pulse_us) {
    if (pulse_us < SERVO_MIN_US) { pulse_us = SERVO_MIN_US; }
    if (pulse_us > SERVO_MAX_US) { pulse_us = SERVO_MAX_US; }
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, pulse_us);
}

void Servo_SetAngle(uint8_t angle) {
    if (angle > 180U) { angle = 180U; }
    uint16_t pulse = (uint16_t)(SERVO_MIN_US + ((uint32_t)angle * (SERVO_MAX_US - SERVO_MIN_US)) / 180U);
    Servo_SetPulseUs(pulse);
}
```

> [!WARNING] **An toàn nguồn điện cho Servo:**
> Cấp **nguồn `5 V` ngoài riêng** cho Servo (không lấy từ chân `3,3 V` của MCU) và **nối chung `GND`** với Kit F4VE; kiểm tra sơ đồ mạch cấp `5 V` của phiên bản Kit F4VE đang dùng trước khi đấu nối song song nguồn ngoài với USB.

---

## 7.9 Tổng kết, Thực hành Buổi 9–10 và Lỗi thường gặp

- **Mạch kiến thức:** `Compare Match (CNT = CCR)` → `OC Toggle` (`50%`) → `PWM Mode 1/2` (`OCxM`) + cực tính (`CCxP`) → Preload (`OCxPE`, `ARPE`) → ứng dụng LED và Servo.
- **Lỗi cần tránh:** Quên `MODER/AFR` hoặc `CCxE`/`CEN`; nhầm `CCxP = 1` khiến `Duty` ngược với tỷ lệ `HIGH`; dùng `PCLK` thay `TIMCLK`; quên `OCxPE` gây méo xung; chọn `ARR = 65 535` trên Timer 16-bit nên không nạp được `CCR = ARR + 1` (`100%`).

| Buổi | Nội dung thực hành cốt lõi | Sản phẩm kiểm chứng bắt buộc |
| :-: | :--- | :--- |
| **Buổi 10** | Cấu hình **OC Toggle** trên `TIM3_CH1` (`PA6`), tạo sóng vuông và đo tần số (`Lab7a`) | Bảng tính `PSC/ARR/CCR`, ảnh/kết quả đo Oscilloscope |
| **Buổi 11** | **PWM** điều khiển LED D1 (`PA6`, đổi Duty), nhiều kênh (`PA6/PA7`) và **Servo SG90** (`PC7`/`PD12`, `50 Hz`) (`Lab7b`) | Chương trình, bảng tính PWM, kết quả đo `f` và độ rộng xung |

*Bảng 7.5 – Tổ chức thực hành Chương 07 theo Buổi 10 (**[[Lab7a - Su dung Output Compare tao tin hieu|Lab7a]]**) và Buổi 11 (**[[Lab7b - Dieu che PWM dieu khien LED va Servo|Lab7b]]**).*

---

## 7.10 Câu hỏi và bài tập trọng tâm

### A. Câu hỏi & Bài tập tính toán
1. Phân biệt **Output Compare** và **PWM**; phân biệt `Active time`, `HIGH time` và `LED ON time` trên LED D1 (`PA6`) khi `PWM Mode 1`, `CC1P = 1`.
2. Tính `PSC` và `ARR` cho `TIM3` (`TIMCLK = 84 MHz`) tạo PWM `1 kHz` với `1 000` bước (`0,1%`/bước); tính `CCR` cho Duty `25%` và `80%`.
3. Với `TIM3` (`PSC = 83`, `ARR = 999`, `CCR1 = 300`, `PWM Mode 1`), tính `T_active`, `T_inactive`, thời gian `HIGH` và `LOW` trong hai trường hợp `CC1P = 0` và `CC1P = 1`.
4. Thiết kế PWM `50 Hz` (`T = 20 ms`) cho Servo SG90 trên `TIM3` (`84 MHz`); tính `PSC`, `ARR` và `CCR` cho các mốc `1 ms`, `1,5 ms`, `2 ms` (và góc `45°` nếu tuyến tính `1 000–2 000 µs`).
5. Phân tích nguyên nhân khi đo trên Oscilloscope thấy tần số PWM sai gấp đôi hoặc Duty bị lật ngược `100% − D`.

### B. Ba bài lập trình trọng tâm trên Kit F4VE
1. **Bài 1 (Buổi 10):** Dùng **OC Toggle** trên `TIM3_CH1` (`PA6`) tạo sóng vuông `500 Hz`, đo lại chu kỳ `2 ms` trên Oscilloscope.
2. **Bài 2 (Buổi 11):** Dùng PWM `1 kHz` điều khiển độ sáng **LED D1 (`PA6`)** bằng nút nhấn (`K1` tăng `10%`, `K0` giảm `10%`, `WK_UP` về `50%`, chống dội phi khóa `HAL_GetTick()`).
3. **Bài 3 (Buổi 11):** Điều khiển góc **Servo SG90** trên `PC7` (`TIM3_CH2`, `50 Hz`) qua 3 mốc góc (`0°`, `90°`, `180°`) bằng 3 nút nhấn và đo độ rộng xung trên Oscilloscope.

---

## 7.11 Nội dung mở rộng *(Đọc thêm – Không bắt buộc)*

1. **One-Pulse Mode (`OPM`, Hình 7.3 dưới):** Chế độ cấp toàn Timer (`CR1.OPM = 1`) phát 1 xung duy nhất rồi tự xóa `CEN = 0`.
2. **OC Toggle đa tần số cộng dồn (`TIMx->CCRx += Δ` trong ISR):** Mỗi kênh tự tạo một tần số riêng trên cùng Timer (`ARR = 0xFFFF`). *Lưu ý kỹ thuật:* **ISR phải cập nhật xong `CCRx` trước khi `CNT` đi qua mốc so sánh kế tiếp**; nếu ISR xử lý trễ, mốc mới nằm sau `CNT` làm chu kỳ bị kéo dài tới vòng đếm sau.
3. **PWM căn giữa (`Center-aligned`, Hình 7.10):** Hỗ trợ trên `TIM1`, `TIM8`, `TIM2–TIM5` (`CMS = 01b/10b/11b`), với `ARR > 0`: $f_{\text{PWM}} = \frac{\text{TIMCLK}}{2 \cdot \text{ARR} \cdot (\text{PSC} + 1)}$, $D_{\text{cơ bản}} = \frac{\text{CCR}}{\text{ARR}} \times 100\%$.

<div align="center">

![Dạng sóng PWM căn giữa Center-aligned ARR bằng 8 theo RM0090 Figure 165](images/ch07/fig_7_10_center_aligned_pwm_waveforms.png)

*Hình 7.10 – Dạng sóng PWM căn giữa (`Center-aligned`, `ARR = 8`, RM0090 Figure 165) — Đọc thêm.*

</div>

4. **Thanh ghi `TIMx_BDTR`, bit `MOE` và `Break` (`TIM1`/`TIM8`):** Cần bật `MOE` trong `BDTR` khi xuất PWM trên Advanced Timer bằng thanh ghi.
5. **Ứng dụng mở rộng (thuộc học phần ứng dụng / tự chọn):** Phối màu **LED RGB** (`TIM2`), điều tốc/đảo chiều **động cơ DC qua cầu H** (thuộc học phần *Ghép nối ngoại vi và Ứng dụng*) và phát nốt nhạc trên **Passive Buzzer** (`TIM4_CH4`).

### Tài liệu tham khảo
1. STMicroelectronics, *RM0090 Reference Manual Rev 21*: Sections 17.3.10, 18.3.10, 18.4.7–18.4.9, Figures 160, 161, 164, 165.
2. STMicroelectronics, *STM32F407xx Datasheet* & *STM32CubeF4 MCU Package (`stm32f4xx_hal_tim.c/.h`)*.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab7a - Su dung Output Compare tao tin hieu|Lab7a: Sử dụng Output Compare tạo tín hiệu (Buổi 10)]]**
> - Xem **[[Lab7b - Dieu che PWM dieu khien LED va Servo|Lab7b: Điều chế PWM điều khiển LED và Servo (Buổi 11)]]**

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 06: Bộ định thời Timer cơ bản và đa năng](Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 08: Input Capture và Đo lường Tín hiệu →](Chương%2008%20(Mới)%20-%20Input%20Capture%20và%20Đo%20lường%20Tín%20hiệu.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_07 #output_compare #pwm #fade_led #servo #debugger
