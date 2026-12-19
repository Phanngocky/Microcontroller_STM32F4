> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 07 - Bộ định thời Timers cơ bản và đa năng|← Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 09 - Input Capture và Đo lường Tín hiệu|Chương 9: Input Capture và Đo lường Tín hiệu →]]

---

# Chương 8: Output Compare và Điều chế độ rộng xung (PWM)

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Kế thừa trực tiếp khối **Time-Base Unit** của Chương 7, chương này trình bày trọn vẹn nhánh **điều khiển tín hiệu đầu ra (Vùng C – Output Compare & PWM)** của khối Capture/Compare Unit (**CCU**) trên STM32F407VET6 theo tuyến: **Nhắc lại Time-Base → Compare Match & các chế độ Output Compare (`Frozen`, `Active`, `Inactive`, `Toggle`, mở rộng `One-Pulse Mode`) → Điều chế độ rộng xung PWM (`PWM Mode 1/2`, `CCxP`, phân biệt `Active time`/`HIGH time`/`LED ON time`, mở rộng `Center-aligned`) → Bare-metal CMSIS & HAL → Kiểm chứng Oscilloscope → Ứng dụng phân tầng trên Kit F4VE**.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có thể thực hiện trọn vẹn một bài toán PWM từ yêu cầu ứng dụng đến đo kiểm thực tế:
> 1. Giải thích cấu trúc kênh **Capture/Compare Unit (CCU)** nhìn từ đầu ra, hiểu sự kiện phần cứng **Compare Match (`CNT = CCRx`)**, cấu hình các chế độ **Output Compare** (như **OC Toggle** tạo xung vuông `50%` và đa tần số độc lập) và phân biệt rõ **One-Pulse Mode (`OPM`)** là chế độ cấp Timer.
> 2. Tính đúng `PSC`, `ARR`, `CCR` theo tần số, độ phân giải và hệ số đầy (`Duty Cycle`) cho PWM căn cạnh (`Edge-aligned`) và căn giữa (`Center-aligned`), kèm điều kiện giới hạn phần cứng cho `0%` và `100%`.
> 3. Tách bạch hoàn toàn hai tầng **PWM Mode 1/2 (`OCxM`)** và **cực tính (`CCxP`)**, phân biệt mức tích cực (`Active Level`) với mức điện áp `HIGH`/`LOW` để cấu hình đúng LED đấu kiểu Sink (`PA6`, `PA7`) trên Kit F4VE.
> 4. Tự cấu hình xuất xung PWM bằng thanh ghi **CMSIS** (`GPIO AF`, `PSC`, `ARR`, `CCMRx`, `CCER`, `CCRx`, `EGR`, `SR`, `CR1`) và đối chiếu trực tiếp với thư viện **STM32Cube HAL** (nhận biết vai trò `MOE` trên `TIM1`/`TIM8`).
> 5. Triển khai các ứng dụng thực hành trọng tâm (Fade LED, PWM nhiều kênh dùng chung Timer, Servo SG90 có hiệu chỉnh xung) cùng các ứng dụng mở rộng (LED RGB, động cơ DC qua cầu H, Passive Buzzer) và **đo kiểm đối chiếu dạng sóng trên Oscilloscope / Logic Analyzer**.

> [!NOTE] **Kiến thức kế thừa và liên kết Chương 7 – Chương 8 – Chương 9**
> - **Chương 3 & 4:** Truy cập thanh ghi CMSIS và cấu hình chân GPIO ở chế độ **Alternate Function (`MODER`, `AFR`, `OTYPER`, `OSPEEDR`, `PUPDR`)**.
> - **Chương 7 (Nền tảng Time-Base):** `TIMCLK → PSC → CNT → ARR → UEV`.
> - **Nhắc lại kiến thức nền (Chương 7 – không giảng lại):** Với cấu hình chuẩn `TIM3` (`TIMCLK = 84 MHz`), đặt `PSC = 83` và `ARR = 999` → tần số đếm `f_CNT = 1 MHz` (`1 tick = 1 µs`), chu kỳ Timer `T_UEV = 1 ms` (`1 kHz`). Xem chi tiết công thức `TIMCLK`, `PSC`, `ARR`, `UEV` ở Chương 7 (Mục 7.1.2 & 7.3.6).
> - **Chương 8 (Điều khiển đầu ra – Output Compare & PWM, Vùng C):** Phần mềm ghi `CCRx`, phần cứng so sánh `CNT = CCRx` → tạo sự kiện/đảo mức **Output Compare** hoặc xung **PWM** ra chân `GPIO AF`.
> - **Chương 9 (Đo tín hiệu Input Capture – Vùng D):** Cạnh tín hiệu ngoài → chốt `CNT` vào `CCR` → đo chu kỳ, tần số, độ rộng xung.
> - **Điểm thống nhất:** **PWM và Input Capture không phải hai ngoại vi độc lập** mà là hai hướng khai thác (xuất và thu) của **cùng một khối Capture/Compare Unit**.

---

> [!NOTE] **Kiến thức tiên quyết và liên kết chương (Buổi 11–12):**
> - **Kế thừa từ Chương 07:** Nguồn xung `TIMCLK`, bộ chia `PSC`, tần số đếm `f_CNT`, thanh ghi `CNT`, `ARR`, `Update Event (UEV)` và cơ chế Preload. Chương này **không giảng lại Time-Base**, chỉ vận dụng trực tiếp để điều khiển nhánh đầu ra.
> - **Vai trò trong cụm Timer (Chương 07–09):** Phân tích chiều **Output Compare (OC)** (`phần mềm nạp CCRx → phần cứng so sánh CNT = CCRx → tạo sự kiện/xung PWM`). Hai ứng dụng cốt lõi bắt buộc là **Fade LED** và **Servo SG90**; LED RGB, động cơ DC qua cầu H và Buzzer là phần mở rộng.
> - **Chuẩn bị cho chương sau:** Cơ chế thanh ghi `CCRx` theo chiều xuất tín hiệu ở đây đối xứng trực tiếp với chiều thu/chụp tín hiệu (`Input Capture`) ở Chương 09.

## 8.1 Cấu tạo của khối Capture/Compare Unit (CCU)

Ở chế độ Time-Base (Chương 7), `TIMx_CNT` chỉ đếm nội bộ để tạo mốc thời gian hoặc ngắt `UEV`. Để trực tiếp tương tác tín hiệu với chân vật lý của vi điều khiển, các Timer đa năng (`TIM2–TIM5`, `TIM9–TIM14`) và Timer nâng cao (`TIM1`, `TIM8`) tích hợp từ 1 đến 4 kênh **Capture/Compare Unit (CCU)** (mỗi kênh gắn với thanh ghi `TIMx_CCRx`).

### 8.1.1 Ba chức năng chính của một kênh Capture/Compare

Về mặt kiến trúc phần cứng, một kênh Capture/Compare đảm nhiệm **ba chức năng chính** tùy theo hướng tín hiệu và cấu hình thanh ghi:
1. **Bắt giữ tín hiệu ngõ vào (`Input Capture – IC`, Chương 9):** Kênh cấu hình làm ngõ vào (`CCxS ≠ 00b`). Khi có cạnh tín hiệu hợp lệ trên chân Timer Input, phần cứng chốt giá trị tức thời của `TIMx_CNT` vào `TIMx_CCRx` để đo chu kỳ, tần số, độ rộng xung hoặc khoảng thời gian giữa hai sự kiện.
2. **So sánh ngõ ra (`Output Compare – OC`, Trọng tâm Chương 8 – Mục 8.2):** Kênh cấu hình làm ngõ ra (`CCxS = 00b`). Bộ so sánh liên tục đối chiếu `TIMx_CNT` với `TIMx_CCRx`; khi khớp giá trị, phần cứng tạo sự kiện hoặc đổi trạng thái ngõ ra (Set, Clear, Toggle) tại mốc thời gian xác định.
3. **Điều chế độ rộng xung (`PWM Generation`, Trọng tâm Chương 8 – Mục 8.3–8.7):** **PWM là một chế độ hoạt động chuyên biệt của Output Compare.** Thay vì chỉ đổi trạng thái một lần tại mốc khớp, phần cứng dùng kết quả so sánh `CNT` với `CCR` xuyên suốt mỗi chu kỳ đếm để tạo chuỗi xung vuông tuần hoàn có chu kỳ cố định (`ARR`) và thời gian tích cực điều chỉnh được (`CCR`).

> [!NOTE] **Phân biệt với chế độ Một xung (`One-Pulse Mode – OPM`):**
> **One-Pulse Mode (`OPM`) không phải là chế độ thứ tư ngang hàng với Input Capture, Output Compare và PWM của riêng một kênh CCU.** `OPM` là chế độ hoạt động ở cấp **toàn bộ bộ định thời**, được bật bằng bit `OPM` trong `TIMx_CR1` (thường phối hợp với Trigger/Slave Mode) để Timer phát một xung đơn rồi tự dừng bộ đếm.

### 8.1.2 Cấu trúc phần cứng của kênh Capture/Compare và cơ chế Preload

Sơ đồ phần cứng kênh Capture/Compare số 1 trích từ RM0090 được trình bày trên Hình 8.1:

<div align="center">

![Mạch chính của kênh Capture/Compare số 1 theo RM0090 Figure 160](../images/ch08/fig_160_capture_compare_channel1_main_circuit.png)

*Hình 8.1 – Mạch chính của kênh Capture/Compare số 1 trên General-Purpose Timer, tô sáng nhánh Output Compare / PWM (Phỏng theo RM0090 Rev 21, Figure 160).*

</div>

Cần hiểu chính xác vai trò hai tầng Preload/Shadow của `TIMx_CCRx` — **không phải mọi chế độ hay cấu hình đều dùng Preload giống nhau** (Bảng 8.1):

| Chế độ / Cấu hình kênh | Vai trò thực tế của thanh ghi `TIMx_CCRx` |
| :--- | :--- |
| **Input Capture (`CCxS ≠ 00b`)** | Chốt và lưu giá trị `CNT` tại thời điểm có cạnh tín hiệu đầu vào *(không dùng cơ chế Preload kiểu PWM)* |
| **Output Compare (`CCxS = 00b`)** | Lưu mốc so sánh đối chiếu với `CNT` để tạo sự kiện / đổi mức ngõ ra |
| **PWM với `OCxPE = 1`** *(Khuyến nghị)* | Bật đệm Preload: giá trị mới ghi vào `CCRx` tạm giữ ở Preload và chỉ chuyển sang tầng hoạt động khi có `UEV`, tránh méo xung giữa chu kỳ |
| **PWM với `OCxPE = 0`** | Giá trị ghi vào `CCRx` tác động trực tiếp vào mạch so sánh ngay trong chu kỳ đang chạy (dễ gây xung méo nếu `CNT` đã vượt `CCR` mới) |

*Bảng 8.1 – Vai trò và hành vi Preload của `TIMx_CCRx` theo từng chế độ hoạt động.*

#### Bản chất tạo xung bằng phần cứng của PWM

Sau khi cấu hình xong Timer và kênh PWM, **việc tạo các cạnh chuyển mức trong từng chu kỳ do mạch phần cứng Timer đảm nhiệm**. CPU không cần chạy lệnh để đảo chân ở từng chu kỳ, nên thời điểm chuyển mức không chịu ảnh hưởng trực tiếp từ tốc độ vòng lặp chính hay độ trễ của ISR (khác hẳn tạo xung bằng vòng lặp phần mềm). Tuy nhiên, CPU vẫn tham gia khi khởi tạo, khi thay đổi Duty Cycle hoặc tần số PWM; còn độ chính xác thực tế của tín hiệu vẫn phụ thuộc nguồn clock, cấu hình Timer, đặc tính chân I/O và mạch tải ngoài.

Chuỗi tạo tín hiệu xuyên suốt từ bộ đếm đến chân vật lý (`CNT ↔ CCR → OCxM → CCxP → CCxE → GPIO AF`) cùng ví dụ số minh họa được thể hiện trên Hình 8.2:

<div align="center">

![Chuỗi tạo tín hiệu PWM từ TIMx_CNT qua CCR, OCxM, CCxP, CCxE tới GPIO AF và minh họa số ARR bằng 9, CCR bằng 4](../images/ch08/fig_08_pwm_signal_pipeline_and_cnt.png)

*Hình 8.2 – Chuỗi tạo tín hiệu PWM xuyên suốt từ `TIMx_CNT` đến chân `GPIO AF` (trên) và minh họa số PWM Mode 1 đếm lên với `ARR = 9`, `CCR = 4` cho thấy tổng số bước là `ARR + 1 = 10` và `D = 40%` (dưới).*

</div>

---

## 8.2 Chế độ So sánh ngõ ra (Output Compare – OC)

Trước khi đi vào điều chế độ rộng xung (PWM), sinh viên cần nắm bản chất **So sánh ngõ ra (Output Compare – OC)** — đây là nguyên lý tổng quát của nhánh đầu ra Timer, còn PWM là một chế độ ứng dụng cụ thể của nguyên lý này.

### 8.2.1 Nguyên lý Compare Match (`TIMx_CNT = TIMx_CCRx`)

Khi kênh cấu hình làm ngõ ra (`CCxS = 00b`), phần mềm ghi một mốc thời gian mục tiêu vào thanh ghi `TIMx_CCRx`. Trong lúc bộ đếm `TIMx_CNT` tăng đều theo nhịp `f_CNT` đã thiết lập ở Chương 7, bộ so sánh số học phần cứng liên tục kiểm tra điều kiện so khớp (**Compare Match**):

$$
\mathrm{TIMx\_CNT} = \mathrm{TIMx\_CCRx}
$$

Tại đúng nhịp đồng hồ thỏa điều kiện so khớp:
1. Tín hiệu tham chiếu nội bộ **`OCxREF`** thay đổi trạng thái theo chế độ đã chọn trong trường `OCxM[2:0]`.
2. Tín hiệu `OCxREF` đi qua tầng cực tính (`CCxP`) và công tắc cho phép (`CCxE`) để lái chân vật lý `TIMx_CHx`.
3. Cờ trạng thái **`CCxIF`** trong `TIMx_SR` tự động dựng lên `1` (và gửi yêu cầu ngắt tới NVIC nếu bit `CCxIE` trong `TIMx_DIER` đang bật).

> [!IMPORTANT] **Compare Match là sự kiện phần cứng:**
> Mạch so sánh của Timer kiểm tra `CNT == CCRx` ở mọi nhịp đồng hồ mà **không cần CPU chạy vòng lặp đọc `CNT`**. Nhờ vậy, thời điểm phát cạnh xung ra chân không phụ thuộc độ trễ vòng lặp phần mềm.

### 8.2.2 Tám chế độ cấu hình ngõ ra (`OCxM[2:0]`)

Ba bit `OCxM[2:0]` trong `TIMx_CCMR1` (Kênh 1, 2) hoặc `TIMx_CCMR2` (Kênh 3, 4) quy định hành vi của `OCxREF` khi xảy ra Compare Match (Bảng 8.2 và Hình 8.3):

| Mã `OCxM[2:0]` | Tên chế độ (RM0090) | Hành vi của `OCxREF` khi `CNT = CCRx` | Vai trò / Ứng dụng tiêu biểu |
| :-: | :--- | :--- | :--- |
| `000b` | **Frozen** *(Timing)* | Giữ nguyên trạng thái ngõ ra, chỉ dựng cờ `CCxIF` (sinh ngắt nếu `CCxIE = 1`) | Tạo nhiều mốc định thời độc lập không cần xuất chân GPIO |
| `001b` | **Set Active** | Đưa `OCxREF` lên mức tích cực (`Active`) | Tạo sườn kích sau khoảng trễ phần cứng xác định |
| `010b` | **Set Inactive** | Đưa `OCxREF` về mức không tích cực (`Inactive`) | Kết thúc xung / ngắt mạch đúng thời điểm |
| `011b` | **Toggle** | Đảo trạng thái `OCxREF` (`LOW ↔ HIGH`) mỗi lần khớp | **Tạo xung vuông Duty `50%`**, phát đa tần số độc lập |
| `100b` | **Forced Inactive** | Ép ngay `OCxREF` về mức không tích cực (bỏ qua so sánh) | Tắt khẩn cấp ngõ ra bằng phần mềm |
| `101b` | **Forced Active** | Ép ngay `OCxREF` lên mức tích cực (bỏ qua so sánh) | Đặt mức khởi đầu hoặc kiểm tra mạch tải |
| `110b` / `111b` | **PWM Mode 1 / Mode 2** | So sánh liên tục theo vùng đếm (`CNT < CCRx` so với `CNT ≥ CCRx`) | **Điều chế độ rộng xung PWM** (trình bày từ Mục 8.3) |

*Bảng 8.2 – Tám chế độ ngõ ra `OCxM[2:0]` của kênh Capture/Compare theo RM0090 Rev 21.*

<div align="center">

![Nguyên lý Compare Match, chế độ OC Toggle tạo sóng vuông 50 phần trăm và mở rộng One-Pulse Mode](../images/ch08/fig_08_oc_compare_match_and_toggle.png)

*Hình 8.3 – Cơ chế Compare Match và chế độ **OC Toggle** tạo xung vuông Duty `50%` (trên), cùng giản đồ thời gian chế độ mở rộng **One-Pulse Mode (`OPM`)** cấp toàn Timer (dưới).*

</div>

### 8.2.3 Ví dụ Output Compare không tạo PWM: Chế độ OC Toggle tạo sóng vuông `50%` và hai tần số độc lập

Ví dụ này cho thấy rõ **Output Compare là cơ chế tổng quát**, khác với PWM: với chế độ **OC Toggle (`OCxM = 011b`)**, ngõ ra tự đảo mức mỗi khi `CNT == CCRx`, nên cần **2 lần so khớp** để hoàn thành 1 chu kỳ sóng vuông (Duty luôn đúng **`50%`**):

- **Trường hợp 1 – Reset theo `ARR` cố định:** Một chu kỳ `T_UEV` có đúng 1 lần khớp →

$$
f_{\text{Toggle}} = \frac{\text{TIMCLK}}{2 \times (\text{PSC} + 1) \times (\text{ARR} + 1)}
$$

- **Trường hợp 2 – Phát đa tần số độc lập trên cùng một Timer (`ARR = 0xFFFF` chạy tự do):** Trong ISR của từng kênh, ta cộng dồn `TIMx->CCRx += Δ_ticks` (phép cộng 16-bit không dấu tự quay vòng khi vượt `65 535`). Khi đó mỗi kênh tạo một tần số riêng biệt mà không ảnh hưởng kênh khác:

$$
f_{\text{Toggle}} = \frac{\text{TIMCLK}}{2 \times (\text{PSC} + 1) \times \Delta_{\text{ticks}}}
$$

**Ví dụ CMSIS trên Kit F4VE (`TIM3`, `TIMCLK = 84 MHz`, `PSC = 8399` → `f_CNT = 10 kHz`, `1 tick = 0,1 ms`):** Kênh 1 (`PA6` – LED D1) đặt `Δ₁ = 5 000` (`0,5 s` đảo một lần → nháy **`1 Hz`**) và Kênh 2 (`PA7` – LED D3) đặt `Δ₂ = 2 500` (`0,25 s` đảo một lần → nháy **`2 Hz`**) trên cùng một `TIM3`:

```c
#include "stm32f4xx.h"

static volatile uint16_t s_delta_ch1 = 5000U;      /* Đảo mỗi 0,5 s -> LED D1 nháy 1 Hz */
static volatile uint16_t s_delta_ch2 = 2500U;      /* Đảo mỗi 0,25 s -> LED D3 nháy 2 Hz */

void TIM3_OC_Toggle_Init(void) {
    /* 1. Bật clock GPIOA và TIM3 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    /* 2. PA6 (TIM3_CH1) và PA7 (TIM3_CH2): Alternate Function AF2 */
    GPIOA->MODER  = (GPIOA->MODER  & ~((3UL << 12U) | (3UL << 14U))) | ((2UL << 12U) | (2UL << 14U));
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~((0xFUL << 24U) | (0xFUL << 28U))) | ((2UL << 24U) | (2UL << 28U));

    /* 3. Time-Base: 84 MHz / 8400 = 10 kHz, ARR = 0xFFFF chạy tự do */
    TIM3->CR1 = 0U;
    TIM3->PSC = 8399U;
    TIM3->ARR = 0xFFFFU;

    /* 4. Kênh 1 & Kênh 2: Output (CCxS=00), OCxM = 011b (Toggle), không dùng Preload */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_OC1M | TIM_CCMR1_OC1PE |
                     TIM_CCMR1_CC2S | TIM_CCMR1_OC2M | TIM_CCMR1_OC2PE);
    TIM3->CCMR1 |=  (3UL << TIM_CCMR1_OC1M_Pos) | (3UL << TIM_CCMR1_OC2M_Pos);
    TIM3->CCER  |=  TIM_CCER_CC1E | TIM_CCER_CC2E;
    TIM3->CCR1   =  s_delta_ch1;
    TIM3->CCR2   =  s_delta_ch2;

    /* 5. Nạp PSC qua UG, xóa cờ thừa, bật ngắt so sánh CC1IE & CC2IE */
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = 0U;
    TIM3->CNT   = 0U;
    TIM3->DIER |= TIM_DIER_CC1IE | TIM_DIER_CC2IE;
    NVIC_SetPriority(TIM3_IRQn, 2U);
    NVIC_EnableIRQ(TIM3_IRQn);

    TIM3->CR1  |= TIM_CR1_CEN;
}

void TIM3_IRQHandler(void) {
    if ((TIM3->SR & TIM_SR_CC1IF) != 0U) {
        TIM3->SR   = ~TIM_SR_CC1IF;                /* Xóa cờ CC1IF (ghi 0) */
        TIM3->CCR1 = (uint16_t)(TIM3->CCR1 + s_delta_ch1);
    }
    if ((TIM3->SR & TIM_SR_CC2IF) != 0U) {
        TIM3->SR   = ~TIM_SR_CC2IF;                /* Xóa cờ CC2IF (ghi 0) */
        TIM3->CCR2 = (uint16_t)(TIM3->CCR2 + s_delta_ch2);
    }
}
```

*(Lưu ý kỹ thuật: Với `PSC = 83` và `Δ₁ = 500`, `Δ₂ = 250`, hai kênh phát ngay `1 kHz` và `2 kHz` đo được trên Oscilloscope; cần bảo đảm ISR hoàn tất cập nhật `CCRx` trước khi `CNT` đi hết `Δ_ticks` bước. Trong thư viện HAL, nhóm hàm tương ứng là `HAL_TIM_OC_Init()`, `HAL_TIM_OC_ConfigChannel()` với `TIM_OCMODE_TOGGLE`, `HAL_TIM_OC_Start_IT()` và Callback `HAL_TIM_OC_DelayElapsedCallback()`.)*

### 8.2.4 Mở rộng *(Đọc thêm)*: Chế độ phát một xung (`One-Pulse Mode – OPM`)

Như đã lưu ý ở Mục 8.1.1, **One-Pulse Mode (`OPM`)** là chế độ hoạt động ở cấp **toàn bộ Timer** (bật bằng bit `TIMx_CR1.OPM = 1`), không phải một chế độ trong `OCxM[2:0]`. Khi phối hợp **Slave Trigger Mode (`SMS = 110b`)** với kênh ở **PWM Mode 2 (`OCxM = 111b`)** (Hình 8.3 – dưới):
1. Ban đầu bộ đếm dừng (`CEN = 0`); khi nhận sườn kích tại ngõ vào Trigger (`TI2` hoặc `ETR`), phần cứng tự đặt `CEN = 1`.
2. Trong khoảng `0 ≤ CNT < CCR`: ngõ ra giữ mức không tích cực tạo thời gian trễ **`t_delay = CCR × T_tick`**.
3. Trong khoảng `CCR ≤ CNT ≤ ARR`: ngõ ra lên mức tích cực tạo độ rộng xung **`t_pulse = (ARR − CCR + 1) × T_tick`**.
4. Khi xảy ra sự kiện cập nhật `UEV` tại `ARR`, phần cứng **tự xóa `CEN = 0`** để dừng hẳn bộ đếm sau đúng một xung duy nhất.

---

## 8.3 Nguyên lý Điều chế độ rộng xung (PWM)

**Điều chế độ rộng xung (PWM – Pulse Width Modulation)** điều khiển công suất trung bình cấp cho tải bằng cách đóng/ngắt nguồn điện áp ở tần số cao, giữ nguyên biên độ nhưng thay đổi tỷ lệ thời gian mức tích cực trong mỗi chu kỳ (**Duty Cycle**).

### 8.3.1 Cơ chế so sánh `CNT`, `ARR`, `CCR` và phân biệt mức tích cực với mức điện áp

Trong chế độ **PWM Mode 1, đếm lên (Up-counting)**:
- `TIMx_CNT` tăng lần lượt từ `0` đến `ARR` (tổng cộng `ARR + 1` bước đếm), sau đó quay về `0` và tạo sự kiện cập nhật `UEV`.
- Khi `CNT < CCR`: ngõ ra ở **mức tích cực (`Active Level`)**.
- Khi `CNT ≥ CCR`: ngõ ra ở **mức không tích cực (`Inactive Level`)**.

**Ví dụ số minh họa (Hình 8.2 – dưới):** Với `ARR = 9` và `CCR = 4`, bộ đếm đi qua đúng `10` trạng thái `0, 1, 2, 3, 4, 5, 6, 7, 8, 9`. Có `4` tick thỏa `CNT < 4` (`0, 1, 2, 3` → mức tích cực) và `6` tick thỏa `CNT ≥ 4` (`4..9` → mức không tích cực). Vì vậy tổng chu kỳ là `ARR + 1 = 10` tick và hệ số đầy là `D = 4 / 10 × 100% = 40%`. Hình 8.4 và Hình 8.5 trình bày dạng sóng chuẩn và tầng ngõ ra trích từ RM0090:

<div align="center">

![Dạng sóng PWM căn cạnh Edge-aligned theo RM0090 Figure 164](../images/ch08/fig_164_edge_aligned_pwm_waveforms.png)

*Hình 8.4 – Dạng sóng PWM căn cạnh (Edge-aligned), `ARR = 8`, với đầy đủ bốn trường hợp `CCR = 4`, `8`, `> 8` và `0` (Phỏng theo RM0090 Rev 21, Figure 164).*

</div>

<div align="center">

![Khối tầng ngõ ra của kênh Capture/Compare theo RM0090 Figure 161](../images/ch08/fig_161_output_stage_capture_compare.png)

*Hình 8.5 – Sơ đồ tầng ngõ ra kênh Capture/Compare điều khiển bởi `OCxM`, `CCxP` và `CCxE` (Phỏng theo RM0090 Rev 21, Figure 161).*

</div>

> [!IMPORTANT] **Không đồng nhất `Active Level` với mức `HIGH` (`3,3 V`)!**
> Mức điện áp thực tế trên chân GPIO phụ thuộc vào bit cực tính **`CCxP`** trong thanh ghi `TIMx_CCER` (Bảng 8.3):
> - Công thức **Duty Cycle** luôn tính theo tỷ lệ thời gian ở **mức tích cực (`T_active`)**.
> - Khi đo bằng **Oscilloscope** và đọc tỷ lệ thời gian mức `HIGH`, kết quả hiển thị có thể là **`Duty`** (nếu `CCxP = 0`) hoặc **`100% − Duty`** (nếu `CCxP = 1`, như khi điều khiển LED D1/D3 đấu kiểu Sink trên Kit F4VE).

| Cấu hình cực tính (`TIMx_CCER`) | Mức tích cực (`Active Level`) | Mức không tích cực (`Inactive Level`) | Khi `CNT < CCR` (PWM Mode 1) |
| :-: | :-: | :-: | :-: |
| `CCxP = 0` (`Active High`) | `HIGH` (`3,3 V`) | `LOW` (`0 V`) | Chân ra **`HIGH`** |
| `CCxP = 1` (`Active Low`) | `LOW` (`0 V`) | `HIGH` (`3,3 V`) | Chân ra **`LOW`** |

*Bảng 8.3 – Phân biệt mức tích cực (`Active Level`) và mức điện áp thực tế theo cực tính `CCxP`.*

> [!TIP] **Phân biệt ba khoảng thời gian không phải lúc nào cũng trùng nhau (Kit F4VE):**
> 1. **`Active time` (`T_active`):** Khoảng thời gian ngõ ra nội bộ ở trạng thái tích cực theo `OCxM` (`D = CCR / (ARR + 1)`).
> 2. **`HIGH time` (`T_HIGH`):** Khoảng thời gian điện áp chân vật lý ở mức `3,3 V` (đo trực tiếp trên Oscilloscope).
> 3. **`LED ON time` (`T_LED_ON`):** Khoảng thời gian LED D1/D3 thực sự sáng (đấu Sink nên sáng khi chân ở mức `0 V`).
> Với LED D1 cấu hình `PWM Mode 1` + `CC1P = 1` (`Active Low`), ta có `T_LED_ON = T_active = T_LOW`, còn `T_HIGH = T_PWM − T_active`!

### 8.3.2 Các thông số đặc trưng và điều kiện áp dụng công thức

> [!NOTE] **Điều kiện áp dụng bộ công thức dưới đây:**
> Các công thức sau áp dụng cho **PWM căn cạnh (`Edge-aligned`), đếm lên (`Up-counting`), dùng xung nhịp nội `TIMCLK`** và không dùng các chế độ làm đổi chu kỳ như Center-aligned hay Repetition Counter (`RCR`):

$$
T_{\text{PWM}} = \frac{(\text{PSC} + 1)(\text{ARR} + 1)}{\text{TIMCLK}}, \qquad f_{\text{PWM}} = \frac{\text{TIMCLK}}{(\text{PSC} + 1)(\text{ARR} + 1)}
$$

$$
T_{\text{active}} = \frac{\text{CCR}}{\text{TIMCLK} / (\text{PSC} + 1)} = \text{CCR} \times T_{\text{tick}}, \qquad D\ (\%) = \frac{T_{\text{active}}}{T_{\text{PWM}}} \times 100\% = \frac{\text{CCR}}{\text{ARR} + 1} \times 100\%
$$

Trong đó `0 ≤ CCR ≤ ARR + 1` (khi độ rộng thanh ghi `CCR` cho phép biểu diễn `ARR + 1`), và `T_active` là **thời gian ở mức tích cực** (không mặc nhiên là thời gian mức `HIGH`).

**Ví dụ tính toán (`TIM3`, `TIMCLK = 84 MHz` ở cấu hình chuẩn, `f_PWM = 1 kHz`, `D = 25%`):**
- Chọn `PSC = 83` → `f_CNT = 84 MHz / 84 = 1 MHz` (`T_tick = 1 µs`).
- `ARR = (1 000 000 / 1 000) - 1 = 999` (tổng `1 000` bước).
- `CCR1 = 1 000 × 25% = 250` (`T_active = 250 µs`).

### 8.3.3 Quan hệ tương hỗ giữa `PSC`, `ARR` và `CCR`

Bảng 8.4 tóm tắt vai trò ba thanh ghi và Bảng 8.5 minh họa tác động khi thay đổi từng thông số từ cấu hình gốc `TIMCLK = 84 MHz`, `PSC = 83`, `ARR = 999`, `CCR1 = 250` (`f_PWM = 1 kHz`, `D_1 = 25%`):

| Thanh ghi | Vai trò trong PWM | Phạm vi ảnh hưởng |
| :--- | :--- | :--- |
| `TIMx_PSC` | Quy định tần số đếm `f_CNT` và bước `T_tick` | Toàn bộ các kênh dùng chung Timer |
| `TIMx_ARR` | Quy định tổng số bước `ARR + 1` → chu kỳ/tần số `f_PWM` | Toàn bộ các kênh dùng chung Timer |
| `TIMx_CCRx` | Quy định số bước mức tích cực → Duty Cycle kênh `x` | **Chỉ ảnh hưởng riêng kênh `x`**, không đổi tần số chung |

*Bảng 8.4 – Quan hệ vai trò của `PSC`, `ARR` và `CCRx` trong PWM.*

| Thao tác thay đổi từ cấu hình gốc (`PSC=83, ARR=999, CCR1=250`) | Kết quả đầu ra |
| :--- | :--- |
| Đổi `PSC = 167` (giữ `ARR = 999`, `CCR1 = 250`) | `f_CNT` giảm còn `500 kHz` → `f_PWM` giảm còn **`500 Hz`**, `D_1` vẫn `25%` |
| Đổi `ARR = 1999` (giữ `PSC = 83`, `CCR1 = 250`) | `f_PWM` giảm còn **`500 Hz`**, đồng thời `D_1 = 250 / 2000 = 12,5%` |
| Đổi `CCR1 = 500` (giữ `PSC = 83`, `ARR = 999`) | `f_PWM` giữ nguyên `1 kHz`, riêng `D_1` tăng lên **`50%`** |
| Đặt thêm `CCR2 = 750` trên Kênh 2 cùng Timer | Kênh 2 chạy cùng tần số **`1 kHz`** nhưng có `D_2 = 75%` độc lập với Kênh 1 |

*Bảng 8.5 – Minh họa định lượng tác động khi thay đổi từng thanh ghi `PSC`, `ARR`, `CCRx`.*

> [!IMPORTANT] **Nguyên tắc dùng chung Timer:**
> Mọi kênh PWM trên cùng một Timer dùng chung `PSC` và `ARR`, vì vậy **luôn có cùng tần số PWM** nhưng có thể đặt **Duty Cycle hoàn toàn độc lập** qua các thanh ghi `CCR1..CCR4`. Nếu muốn hai tải chạy ở hai tần số PWM khác nhau, phải dùng **hai Timer riêng biệt**.

### 8.3.4 Lựa chọn tần số PWM theo ứng dụng thực tế

| Ứng dụng | Dải tần số thường chọn | Lưu ý kỹ thuật thực tế |
| :--- | :--- | :--- |
| **LED đơn / LED RGB** | Từ vài trăm Hz đến vài kHz *(giáo trình chọn `1 kHz`)* | Cảm nhận nhấp nháy phụ thuộc độ sâu điều chế, cường độ sáng, chuyển động mắt và tốc độ màn trập camera (*rolling shutter*). Độ sáng cảm nhận **không tuyến tính** theo Duty (cần Gamma Correction nếu muốn chuyển mượt). |
| **Servo hobby (`SG90`)** | Khoảng **`50 Hz`** (`T = 20 ms`), xung tham chiếu quanh `1–2 ms` | Dải xung và giới hạn góc thực tế thay đổi theo từng lô sản phẩm; cần kiểm tra datasheet hoặc hiệu chỉnh trực tiếp, không ép quá giới hạn cơ khí. |
| **Động cơ DC (qua cầu H)** | Vài kHz đến vài chục kHz | Tần số cao giảm tiếng rít nghe được nhưng tăng tổn hao chuyển mạch; chọn cụ thể theo **datasheet mạch cầu H** và đặc tính động cơ (không mặc định mọi driver đều chạy `≥ 20 kHz`). |
| **Passive Buzzer** | Bằng tần số âm thanh (`100 Hz – 5 kHz`) | Tần số PWM tạo cao độ nốt nhạc; cần kiểm tra loại module, dòng tải và mạch khuếch đại/transistor trước khi nối vào chân GPIO. |

*Bảng 8.6 – Định hướng chọn tần số PWM theo đặc tính tải và linh kiện thực tế.*

### 8.3.5 Độ phân giải PWM và điều kiện giới hạn cho `0%` / `100%`

Tổng số bước điều chỉnh Duty bằng `N = ARR + 1`, tương ứng độ phân giải lý thuyết `Resolution = log₂(N)` bit (là số bit tương đương theo số bước, không phải lúc nào cũng là số nguyên). Vì `ARR + 1 = TIMCLK / ((PSC + 1) · f_PWM)`, luôn tồn tại sự **đánh đổi giữa tần số PWM và độ phân giải** (Bảng 8.7):

| Tần số `f_PWM` (`TIMCLK = 84 MHz`, `PSC = 0`) | Số bước `ARR + 1` lý thuyết | Đánh giá trên Timer 16-bit (`ARR ≤ 65 535`) |
| :-: | :-: | :--- |
| `1 kHz` | `84 000` | **Vượt giới hạn 16-bit** → tăng `PSC = 1` (`f_CNT = 42 MHz`) → `ARR = 41 999` (`42 000` bước ≈ `15,36` bit) |
| `20 kHz` | `4 200` | Hợp lệ → `ARR = 4 199` (≈ `12,04` bit) |
| `100 kHz` | `840` | Hợp lệ → `ARR = 839` (≈ `9,71` bit) |

*Bảng 8.7 – Sự đánh đổi giữa tần số PWM, `PSC` và độ phân giải trên Timer 16-bit tại `TIMCLK = 84 MHz`.*

#### Các giá trị `CCR` đặc biệt và giới hạn thanh ghi 16-bit (PWM Mode 1, đếm lên)

| Giá trị `CCR` | Trạng thái ngõ ra | Duty Cycle tích cực |
| :-: | :--- | :-: |
| `0` | Luôn ở mức không tích cực | `0%` |
| `1 .. ARR` | Tích cực trong `CCR` bước đếm | `CCR / (ARR + 1)` |
| `≥ ARR + 1` *(nếu biểu diễn được)* | Luôn ở mức tích cực | **`100%`** |

*Bảng 8.8 – Các mốc giá trị `CCR` đặc biệt trong PWM Mode 1 đếm lên.*

> [!WARNING] **Giới hạn biểu diễn Duty `100%` trên Timer 16-bit:**
> Nếu cấu hình `ARR = 65 535` (cực đại 16-bit), thì giá trị `ARR + 1 = 65 536` **không thể biểu diễn được trong thanh ghi `CCR` 16-bit** (bị cắt tràn về `0`!). Do đó, khi muốn đạt trọn dải `0%` đến `100%` bằng cách ghi `CCR = 0` và `CCR = ARR + 1`, phải chọn `ARR < 65 535` (ví dụ `ARR = 999` → `CCR = 1000` hợp lệ; hoặc dùng Timer 32-bit `TIM2`/`TIM5`).

---

## 8.4 PWM Mode 1, PWM Mode 2, Cực tính và PWM căn giữa

### 8.4.1 Phân tách logic `OCxM` (PWM Mode 1 và Mode 2)

Không nên đơn giản hóa PWM Mode 2 thành *"PWM ngược pha"*. Hãy tách bạch **hai tầng độc lập**: **(1) `OCxM[2:0]`** quyết định khi nào logic nội bộ ở trạng thái `Active` hay `Inactive` (Bảng 8.9); **(2) `CCxP`** mới quyết định trạng thái `Active` xuất ra điện áp `3,3 V` hay `0 V`.

| Chế độ (`OCxM[2:0]` trong `TIMx_CCMRx`) | Khi `CNT < CCR` | Khi `CNT ≥ CCR` |
| :--- | :-: | :-: |
| **PWM Mode 1 (`110b`)** | **Active** | **Inactive** |
| **PWM Mode 2 (`111b`)** | **Inactive** | **Active** |

*Bảng 8.9 – Logic nội bộ tầng 1 (`OCxM`) của PWM Mode 1 và PWM Mode 2 trong chế độ đếm lên.*

### 8.4.2 Tác động của cực tính `CCxP` (Ví dụ thực tế với LED D1 trên Kit F4VE)

Xét LED D1 (`PA6`, `TIM3_CH1`, đấu kiểu Sink — **sáng khi `PA6 = 0 V`**) với `PWM Mode 1`, `ARR = 999`, `CCR1 = 250`:
- Nếu `CC1P = 0` (`Active High`): `CNT < 250` → `PA6 = 3,3 V` (LED tắt `25%`), `CNT ≥ 250` → `PA6 = 0 V` (LED sáng `75%`). Khi tăng `CCR1` lên `500`, LED lại tối đi!
- Nếu `CC1P = 1` (`Active Low`): `CNT < 250` → `PA6 = 0 V` (LED sáng `25%`), `CNT ≥ 250` → `PA6 = 3,3 V` (LED tắt `75%`). Khi tăng `CCR1` lên `500`, thời gian `PA6 = 0 V` tăng lên `50%` → **LED sáng hơn thuận theo `CCR1`**.

Do đó, đối với LED sink trên Kit F4VE, ta chọn **`PWM Mode 1` kết hợp `CCxP = 1` (`TIM_OCPOLARITY_LOW`)** (hoặc một tổ hợp Mode + cực tính khác tạo cùng mức điện áp vật lý; luôn xác định điện áp thực tế tại chân GPIO thay vì chỉ dựa vào tên Mode).

### 8.4.3 Dạng sóng và bảng trạng thái 4 tổ hợp (Up-counting)

Hình 8.6 và Bảng 8.10 đối chiếu đầy đủ cả 4 tổ hợp giữa `OCxM` và `CCxP` trên cùng trục thời gian `TIMx_CNT` *(chỉ áp dụng cho chế độ đếm lên chuẩn, chưa xét trạng thái Idle/Break trên Advanced Timer)*:

<div align="center">

![Dạng sóng 4 tổ hợp của PWM Mode 1, PWM Mode 2 và cực tính CCxP trên cùng trục TIMx_CNT](../images/ch08/fig_08_pwm_modes_polarity.png)

*Hình 8.6 – So sánh trực quan 4 tổ hợp giữa `PWM Mode 1/2` (`OCxM`) và cực tính `CCxP = 0 / 1` trên cùng trục bộ đếm `TIMx_CNT` (đếm lên).*

</div>

| Chế độ (`OCxM`) | Cực tính (`CCxP`) | Mức chân khi `CNT < CCR` | Mức chân khi `CNT ≥ CCR` | Ứng dụng điển hình |
| :--- | :-: | :-: | :-: | :--- |
| **PWM Mode 1** | `0` (`Active High`) | **`HIGH` (`3,3 V`)** | `LOW` (`0 V`) | Tải tích cực mức cao (Servo, cầu H ENA, LED Common Cathode) |
| **PWM Mode 1** | `1` (`Active Low`) | **`LOW` (`0 V`)** | `HIGH` (`3,3 V`) | **LED D1/D3 (Active-Low) trên Kit F4VE**, LED Common Anode |
| **PWM Mode 2** | `0` (`Active High`) | `LOW` (`0 V`) | **`HIGH` (`3,3 V`)** | Tín hiệu đảo pha so với PWM Mode 1 Active High |
| **PWM Mode 2** | `1` (`Active Low`) | `HIGH` (`3,3 V`) | **`LOW` (`0 V`)** | Tín hiệu đảo pha so với PWM Mode 1 Active Low |

*Bảng 8.10 – Bảng trạng thái điện áp vật lý của 4 tổ hợp Mode và Cực tính trong chế độ đếm lên.*

### 8.4.4 Mở rộng: PWM căn giữa (`Center-aligned`) *(Nguyên lý và công thức)*

Trong chế độ **Center-aligned** (hỗ trợ trên **`TIM1`, `TIM8`, `TIM2–TIM5`** — **không** có trên `TIM9–TIM14`), bộ đếm tăng từ `0` lên `ARR` rồi giảm ngược từ `ARR` về `0` (Hình 8.7). Do tín hiệu tạo ra từ cùng ngưỡng so sánh `CCR` ở cả hai chiều đếm, dạng sóng có **tính đối xứng theo chu kỳ** (vị trí vùng tích cực nằm quanh đáy `0` hay quanh đỉnh `ARR` tùy thuộc PWM Mode và cực tính `CCxP`).

<div align="center">

![Dạng sóng PWM căn giữa Center-aligned ARR bằng 8 theo RM0090 Figure 165](../images/ch08/fig_165_center_aligned_pwm_waveforms.png)

*Hình 8.7 – Dạng sóng PWM căn giữa (`Center-aligned`), `ARR = 8` (Phỏng theo RM0090 Rev 21, Figure 165).*

</div>

Với điều kiện **`ARR > 0`** và không xét các yếu tố đặc biệt như `RCR`:

$$
T_{\text{PWM}} = \frac{2 \times \text{ARR} \times (\text{PSC} + 1)}{\text{TIMCLK}}, \qquad f_{\text{PWM}} = \frac{\text{TIMCLK}}{2 \times \text{ARR} \times (\text{PSC} + 1)}, \qquad D_{\text{cơ bản}} = \frac{\text{CCR}}{\text{ARR}} \times 100\%
$$

| Tiêu chí | Căn cạnh (`Edge-aligned`, `CMS = 00b`) | Căn giữa (`Center-aligned`, `CMS = 01b/10b/11b`) |
| :--- | :--- | :--- |
| **Hướng đếm** | Chỉ đếm lên (`DIR = 0`) hoặc xuống (`DIR = 1`) | Đếm lên `0 → ARR` rồi đếm xuống `ARR → 0` |
| **Số bước 1 chu kỳ** | `ARR + 1` | `2 × ARR` (với `ARR > 0`) |
| **Tần số `f_PWM`** | `TIMCLK / ((PSC + 1)(ARR + 1))` | `TIMCLK / (2 · ARR · (PSC + 1))` |
| **Duty Cycle cơ bản** | `CCR / (ARR + 1)` | `CCR / ARR` |
| **Ứng dụng chính** | LED, Servo, động cơ DC thông thường | Biến tần, điều khiển động cơ 3 pha giảm sóng hài |

*Bảng 8.11 – Đối chiếu PWM căn cạnh (`Edge-aligned`) và PWM căn giữa (`Center-aligned`).*

Ba giá trị `CMS[1:0]` trong `TIMx_CR1` tạo **cùng tần số và dạng sóng PWM**, chỉ khác nhau ở thời điểm dựng cờ ngắt so sánh `CCxIF` (Bảng 8.12):

| `CMS[1:0]` | Ý nghĩa thời điểm dựng cờ `CCxIF` |
| :-: | :--- |
| `01b` (`CENTERALIGNED1`) | Dựng cờ Capture/Compare khi bộ đếm đang **đếm xuống** |
| `10b` (`CENTERALIGNED2`) | Dựng cờ Capture/Compare khi bộ đếm đang **đếm lên** |
| `11b` (`CENTERALIGNED3`) | Dựng cờ Capture/Compare khi **đếm lên hoặc đếm xuống** |

*Bảng 8.12 – Sự khác biệt giữa 3 chế độ `CMS[1:0]` của PWM căn giữa.*

**Ví dụ tính toán Center-aligned (`TIM1`, `TIMCLK = 168 MHz`, `PSC = 0`, `f_PWM = 20 kHz`, `D = 25%`):** `ARR = 168 000 000 / (2 × 20 000) = 4 200`; `CCR = 4 200 × 25% = 1 050`. *(Ở học phần cơ sở, Center-aligned học ở mức nguyên lý và tính toán; phần ứng dụng công suất chuyên sâu sẽ mở rộng ở học phần sau.)*

---

## 8.5 Lập trình PWM bằng thanh ghi/CMSIS

Kế thừa cách truy cập thanh ghi CMSIS (Chương 3) và cấu hình Alternate Function (Chương 4), để xuất PWM bằng thanh ghi ta cấu hình lần lượt 4 nhóm thanh ghi sau khối Time-Base.

### 8.5.1 Thanh ghi chế độ kênh `TIMx_CCMR1` và `TIMx_CCMR2`

`TIMx_CCMR1` quản lý Kênh 1 và Kênh 2; `TIMx_CCMR2` quản lý Kênh 3 và Kênh 4 (Hình 8.8 và Bảng 8.13). Lưu ý: đặt `CCxS = 00b` để chọn chế độ **Output** (cấu trúc trường bit của `CCMR1`/`CCMR2` sẽ mang nghĩa khác khi chuyển sang Input Capture ở Chương 9, nên luôn tra đúng bảng thanh ghi tương ứng).

<div align="center">

![Bản đồ bit thanh ghi TIMx_CCMR1 chế độ Output Compare theo RM0090 Mục 18.4.7](../images/ch08/fig_124.png)

*Hình 8.8 – Bản đồ 16-bit thanh ghi `TIMx_CCMR1` trong hai ngữ cảnh Output Compare / PWM và Input Capture (Phỏng theo RM0090 Rev 21, Mục 18.4.7).*

</div>

| Thanh ghi | Kênh | Trường chọn hướng (`00b` = Output) | Bit bật Preload | Trường chọn Mode (`110b` = PWM1, `111b` = PWM2) |
| :-: | :-: | :-: | :-: | :-: |
| `TIMx_CCMR1` | **CH1** | `CC1S[1:0]` | `OC1PE` | `OC1M[2:0]` |
| `TIMx_CCMR1` | **CH2** | `CC2S[1:0]` | `OC2PE` | `OC2M[2:0]` |
| `TIMx_CCMR2` | **CH3** | `CC3S[1:0]` | `OC3PE` | `OC3M[2:0]` |
| `TIMx_CCMR2` | **CH4** | `CC4S[1:0]` | `OC4PE` | `OC4M[2:0]` |

*Bảng 8.13 – Ánh xạ các trường bit cấu hình PWM cho cả 4 kênh trong `TIMx_CCMR1` và `TIMx_CCMR2`.*

### 8.5.2 Thanh ghi cho phép và cực tính `TIMx_CCER`

- **`CCxE`:** Cho phép đưa tín hiệu của kênh `x` ra chân vật lý.
- **`CCxP`:** Chọn cực tính mức tích cực (`0` = Active High, `1` = Active Low).
- *(Trên Advanced Timer `TIM1`/`TIM8` có thêm `CCxNE` và `CCxNP` cho ngõ ra bù đối xứng).*

**Tránh nhầm `CCxE` với `CEN`:** `CCxE` bật đường xuất tín hiệu của riêng kênh `x`, còn `TIMx_CR1.CEN` bật bộ đếm Timer. Muốn có xung PWM trên chân chip, phải bật **cả hai** (cùng cấu hình chân `GPIO AF`, và `MOE` nếu dùng `TIM1`/`TIM8`).

### 8.5.3 Thanh ghi so sánh `TIMx_CCRx`

Thanh ghi 16-bit (hoặc 32-bit trên `TIM2`/`TIM5`) quy định trực tiếp số bước mức tích cực của riêng kênh đó. Với `ARR = 999` (`1 kHz`, PWM Mode 1): `CCR1 = 0` (`0%`), `250` (`25%`), `500` (`50%`), `750` (`75%`), `1000` (`100%`) — thay đổi `CCR1` **không làm thay đổi tần số chung** của Timer.

### 8.5.4 Thanh ghi `TIMx_BDTR`, bit `MOE` và bảo vệ Break *(Giới thiệu / Đọc thêm)*

Trên hai Advanced-Control Timer (`TIM1`, `TIM8`), đường xuất tín hiệu đi qua khối bảo vệ công suất (`TIMx_BDTR`). Bit **`MOE` (Main Output Enable)** cho phép tầng ngõ ra chính hoạt động. Khi `MOE = 0` hoặc khi tín hiệu sự cố `Break (BKIN)` được kích hoạt, ngõ ra chính bị vô hiệu hóa theo cấu hình bảo vệ của Timer (trạng thái điện áp cụ thể của chân phụ thuộc vào các bit `MOE`, `OSSI`, `OSSR`, `OISx` và mạch ngoài — không mặc định mọi trường hợp đều ở `Hi-Z`). Khi lập trình Bare-metal `TIM1`/`TIM8`, ngoài `CCxE` và `CEN` cần đặt `TIM1->BDTR |= TIM_BDTR_MOE;`, đồng thời không bỏ qua chức năng bảo vệ Break trong các mạch công suất thực tế.

### 8.5.5 Ví dụ chuẩn Bare-metal: Xuất PWM `1 kHz` trên `PA6` (`TIM3_CH1`, LED D1)

Chương trình dưới đây cấu hình đầy đủ `GPIOA` (`Push-Pull`, `No-pull`, **tốc độ vừa phải `Medium`** phù hợp tần số `1 kHz` để hạn chế nhiễu EMI), `TIM3` (`PSC = 83`, `ARR = 999`), phát `EGR.UG` nạp Shadow, **xóa sạch cờ `UIF` thừa và đặt `CNT = 0`** trước khi chạy. Do phần cứng tự phát xung nên **không cần viết ISR**:

```c
#include "stm32f4xx.h"

void TIM3_PWM_BareMetal_Init(void) {
    /* 1. Bật clock GPIOA (AHB1) và TIM3 (APB1) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    /* 2. Cấu hình PA6: Alternate Function (10b), Push-Pull, No-pull, Medium Speed, AF2 */
    GPIOA->MODER   = (GPIOA->MODER   & ~(3UL << (6U * 2U))) | (2UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6U);
    GPIOA->PUPDR  &= ~(3UL << (6U * 2U));
    GPIOA->OSPEEDR = (GPIOA->OSPEEDR & ~(3UL << (6U * 2U))) | (1UL << (6U * 2U));
    GPIOA->AFR[0]  = (GPIOA->AFR[0]  & ~(0xFUL << (6U * 4U))) | (2UL << (6U * 4U));

    /* 3. Cấu hình Time-Base (TIMCLK = 84 MHz chuẩn -> f_CNT = 1 MHz, f_PWM = 1 kHz) */
    TIM3->CR1  = 0U;
    TIM3->PSC  = 83U;
    TIM3->ARR  = 999U;

    /* 4. Cấu hình Kênh 1: Output (CC1S=00), PWM Mode 1 (OC1M=110b), bật Preload (OC1PE=1) */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_OC1M);
    TIM3->CCMR1 |=  (6UL << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;

    /* 5. Cực tính Active-Low (CC1P=1 cho LED D1 Sink) và cho phép ngõ ra (CC1E=1) */
    TIM3->CCER |= TIM_CCER_CC1P | TIM_CCER_CC1E;

    /* 6. Nạp Duty ban đầu 50% (CCR1 = 500) và bật ARR Preload */
    TIM3->CCR1  = 500U;
    TIM3->CR1  |= TIM_CR1_ARPE;

    /* 7. Phát UEV nạp Shadow, xóa cờ UIF thừa (ghi 0) và đưa CNT về 0 */
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = ~TIM_SR_UIF;
    TIM3->CNT   = 0U;

    /* 8. Khởi động bộ đếm Timer */
    TIM3->CR1  |= TIM_CR1_CEN;
}

/* Hàm cập nhật Duty Cycle lúc đang chạy mà không cần dừng Timer */
void TIM3_PWM_SetDuty(uint16_t ccr_value) {
    if (ccr_value > 1000U) { ccr_value = 1000U; }  /* 0: Tắt -> 1000 (ARR+1): Sáng 100% */
    TIM3->CCR1 = ccr_value;
}
```

---

## 8.6 Lập trình Output Compare và PWM bằng HAL

### 8.6.1 Hai cấu trúc dữ liệu `TIM_HandleTypeDef` và `TIM_OC_InitTypeDef`

Thư viện HAL tách rõ cấu hình chung của Timer (`TIM_HandleTypeDef`, đã học ở Chương 7) với cấu hình riêng của từng kênh PWM (`TIM_OC_InitTypeDef`) (Bảng 8.14). Lưu ý: **`TIM_OC_InitTypeDef` không tự cấu hình chân GPIO Alternate Function** — phần chân vật lý phải được cấu hình riêng trong `HAL_TIM_MspPostInit()` hoặc mã khởi tạo GPIO.

| Cấu trúc dữ liệu HAL | Phạm vi quản lý | Các trường chính |
| :--- | :--- | :--- |
| `TIM_HandleTypeDef` | Toàn bộ Timer | `Instance` (`TIM3`), `Init.Prescaler` (`PSC`), `Init.Period` (`ARR`), `CounterMode`, `AutoReloadPreload` |
| `TIM_OC_InitTypeDef` | Một kênh CCU cụ thể | `OCMode` (`TIM_OCMODE_PWM1`/`2`), `Pulse` (`CCR`), `OCPolarity` (`HIGH`/`LOW`), `OCFastMode` |

*Bảng 8.14 – Phân định vai trò hai cấu trúc cấu hình PWM trong STM32CubeF4 HAL.*

```c
TIM_HandleTypeDef  htim3     = {0};
TIM_OC_InitTypeDef sConfigOC = {0};

htim3.Instance               = TIM3;
htim3.Init.Prescaler         = 83U;                /* PSC = 83 -> 1 MHz */
htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
htim3.Init.Period            = 999U;               /* ARR = 999 -> 1 kHz */
htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
HAL_TIM_PWM_Init(&htim3);

sConfigOC.OCMode     = TIM_OCMODE_PWM1;            /* Chọn chế độ PWM Mode 1 */
sConfigOC.Pulse      = 500U;                       /* CCR1 ban đầu = 500 (50%) */
sConfigOC.OCPolarity = TIM_OCPOLARITY_LOW;         /* Cực tính Active-Low (không phải tên Mode!) */
sConfigOC.OCFastMode = TIM_OCFAST_DISABLE;
HAL_TIM_PWM_ConfigChannel(&htim3, &sConfigOC, TIM_CHANNEL_1);
```

### 8.6.2 Các hàm HAL cho PWM (phân 3 nhóm)

Bảng 8.15 chuẩn hóa nhóm hàm API PWM trong phạm vi học phần cơ sở *(hai hàm `HAL_TIM_PWM_Start_DMA()` và `HAL_TIM_PWM_Stop_DMA()` dùng cho ứng dụng DMA cập nhật chuỗi `CCR` thuộc học phần ứng dụng ngoại vi nên không đưa vào kiến thức bắt buộc)*:

| Nhóm | Hàm API HAL | Chức năng & Lưu ý kỹ thuật chính xác |
| :---: | :--- | :--- |
| **A – Khởi tạo** | `HAL_TIM_PWM_Init(&htim)` | Khởi tạo khối Time-Base và gọi `HAL_TIM_PWM_MspInit()` |
| **A – Khởi tạo** | `HAL_TIM_PWM_ConfigChannel(&htim, &sCfg, ch)` | Ghi `OCxM`, bật `OCxPE = 1`, chọn `CCxP` và nạp `Pulse` vào `CCRx` |
| **A – Khởi tạo** | `HAL_TIM_PWM_DeInit(&htim)` | Hủy khởi tạo Timer và giải phóng tài nguyên ở `MspDeInit` |
| **B – Chạy/Dừng** | `HAL_TIM_PWM_Start(&htim, ch)` | Bật `CCxE` và `CEN`; trên `TIM1`/`TIM8` tự bật `MOE` nếu không bị Break chặn |
| **B – Chạy/Dừng** | `HAL_TIM_PWM_Stop(&htim, ch)` | Tắt kênh `CCxE`; trạng thái chân sau khi dừng phụ thuộc cấu hình ngõ ra Timer, trạng thái Idle và mạch ngoài *(không mặc định chân lấy mức từ `ODR`)* |
| **B – Chạy/Dừng** | `HAL_TIM_PWM_Start_IT(&htim, ch)` / `_Stop_IT()` | Bật/tắt thêm ngắt so sánh `CCxIE`; **không làm PWM chính xác hơn** và không bắt buộc để phát PWM |
| **C – Callback** | `HAL_TIM_PWM_PulseFinishedCallback(&htim)` | *(Giới thiệu)* Hàm `__weak` chạy khi xảy ra sự kiện ngắt PWM `CNT == CCRx` |
| **D – Output Compare** | `HAL_TIM_OC_Init()` / `_ConfigChannel()` / `_Start_IT()` & `HAL_TIM_OC_DelayElapsedCallback()` | Nhóm API cho chế độ Output Compare (`TIM_OCMODE_TOGGLE`, `TIMING`, `ACTIVE`, `INACTIVE`); Callback dùng để nạp mốc `CCRx += Δ_ticks` |

*Bảng 8.15 – Ba nhóm hàm API HAL cốt lõi cho PWM trong STM32CubeF4 (UM1725).*

### 8.6.3 Macro điều khiển PWM và hàm quy đổi Duty an toàn

| Macro HAL (`stm32f4xx_hal_tim.h`) | Thao tác thanh ghi | Công dụng thực tế |
| :--- | :--- | :--- |
| `__HAL_TIM_SET_COMPARE(&htim, ch, val)` | Ghi `TIMx->CCRx = val` | Cập nhật Duty Cycle lúc đang chạy mà không dừng Timer |
| `__HAL_TIM_GET_COMPARE(&htim, ch)` | Đọc `TIMx->CCRx` | Đọc mốc so sánh hiện thời |
| `__HAL_TIM_SET_AUTORELOAD(&htim, val)` / `_GET_AUTORELOAD()` | Ghi/Đọc `TIMx->ARR` | Thay đổi hoặc tra cứu chu kỳ/tần số PWM lúc chạy |
| `__HAL_TIM_SET_PRESCALER(&htim, val)` | Ghi `TIMx->PSC` | Đổi bộ chia tần (có hiệu lực sau `UEV`) |
| `__HAL_TIM_ENABLE_OCxPRELOAD()` / `_DISABLE_OCxPRELOAD()` | Bật/tắt `OCxPE` | Bật/tắt đệm Shadow cho `CCRx` |

*Bảng 8.16 – Các macro HAL thông dụng khi điều khiển PWM lúc runtime.*

Thay vì dùng macro tính trực tiếp dễ tràn 32-bit hoặc thiếu kiểm tra biên, nên đóng gói hai hàm quy đổi an toàn (lưu ý giá trị trả về phải biểu diễn được trong thanh ghi `CCR` của Timer; kiểm tra riêng nếu dùng Timer 16-bit với `ARR = 65 535`):

```c
/* Quy đổi Duty (%) -> CCR an toàn (dùng trung gian uint64_t chống tràn phép nhân) */
uint32_t PWM_DutyToCCR(uint32_t arr, uint32_t duty_percent) {
    if (duty_percent > 100U) { duty_percent = 100U; }
    return (uint32_t)(((uint64_t)(arr + 1U) * duty_percent) / 100U);
}

/* Quy đổi ngược CCR -> Duty (%) gần đúng nguyên */
uint32_t PWM_CCRToDuty(uint32_t arr, uint32_t ccr) {
    if (ccr >= (arr + 1U)) { return 100U; }
    return (uint32_t)(((uint64_t)ccr * 100U) / (arr + 1U));
}
```

### 8.6.4 Tra cứu nhanh 10 lỗi thường gặp khi lập trình PWM

| STT | Hiện tượng quan sát | Nguyên nhân cần kiểm tra |
| :-: | :--- | :--- |
| 1 | **PWM không ra chân** | Sai `MODER`/`AFR`, chưa bật `CCxE`, `CEN` hoặc thiếu `MOE` (`TIM1`/`TIM8`) |
| 2 | **Có PWM nhưng không đổi Duty** | Ghi nhầm kênh `TIM_CHANNEL_x` hoặc chưa bật `OCxPE` / chưa nạp `UG` |
| 3 | **Đúng tần số nhưng sai Duty** | Quên chia cho `(ARR + 1)`, sai cực tính `CCxP` hoặc nhầm Active với `HIGH` |
| 4 | **Đổi `ARR` gây xung bất thường** | Chưa bật `ARPE` hoặc không đồng bộ thời điểm cập nhật `ARR`/`CCR`/`CNT` |
| 5 | **Các kênh không độc lập tần số** | Dùng chung một Timer (chung `PSC` và `ARR`) |
| 6 | **LED D1/D3 sáng ngược với Duty** | Dùng `TIM_OCPOLARITY_HIGH` thay vì `TIM_OCPOLARITY_LOW` cho LED Sink |
| 7 | **PWM không đạt trọn `100%`** | Chặn `CCR <= ARR` (tối đa `99,9%`) hoặc `ARR = 65 535` trên Timer 16-bit |
| 8 | **`TIM1`/`TIM8` không xuất xung** | `MOE = 0`, chân `Break` đang kích hoạt, hoặc sai mã `AF1` |
| 9 | **Buzzer sai cao độ nốt nhạc** | `ARR` sai hoặc không đồng bộ `ARR`, `CCR`, `CNT` khi chuyển nốt |
| 10 | **Servo rung hoặc giật** | Nguồn 5 V yếu/sụt áp, thiếu GND chung, hoặc độ rộng xung vượt giới hạn cơ khí |

*Bảng 8.17 – Tra cứu nhanh 10 lỗi thực hành phổ biến với PWM (chi tiết khắc phục xem Mục 8.9.2 và Phụ lục C).*

---

## 8.7 Các ứng dụng PWM trên Kit F4VE

Bảng 8.18 tổng hợp phân bổ chân cho 6 bài ứng dụng trên **Kit F4VE (STM32F407VET6)**; lưu ý kiểm tra đúng sơ đồ mạch của phiên bản kit đang dùng (đặc biệt `PB1` nối mạch đèn nền TFT trên header J1 — không xem là chân trống; `PB0` nối `/CS` của Flash W25Q16; `PB8` nối `IRQ` của header nRF24L01):

| Bài ứng dụng | Mức độ | Chân trên Kit F4VE | Timer, kênh & AF | Ghi chú phần cứng cần kiểm chứng |
| :--- | :-: | :--- | :--- | :--- |
| **8.7.1 Fade LED** | Bắt buộc | `PA6` | `TIM3_CH1` (`AF2`) | LED D1 onboard (Active-Low) |
| **8.7.2 PWM nhiều kênh** | Bắt buộc | `PA6`, `PA7`, `PB1` | `TIM3_CH1`, `CH2`, `CH4` (`AF2`) | `PB1` nối đèn nền TFT; không bật `CH3` (`PB0` = Flash `/CS`) |
| **8.7.3 LED RGB** | Bắt buộc / Mở rộng | `PA1`, `PA2`, `PA3` | `TIM2_CH2`, `CH3`, `CH4` (`AF1`) | Module RGB ngoài có trở hạn dòng; tránh `PA0` (`WK_UP`) |
| **8.7.4 Servo SG90** | Bắt buộc | **`PC7`** *(chính)* / `PA8` | `TIM3_CH2` (`AF2`) / `TIM1_CH1` (`AF1`) | Chọn **`PC7` (`TIM3_CH2`)** làm phương án chính cho Lab 08A |
| **8.7.5 Động cơ DC cầu H** | Mở rộng | `PA8` (ENA), `PC0`, `PC1` | `TIM1_CH1` (`AF1`) + GPIO | Nguồn công suất riêng + GND chung; tránh chân FSMC TFT |
| **8.7.6 Passive Buzzer** | Mở rộng | `PB9` | `TIM4_CH4` (`AF2`) | Tránh `PB8` (`IRQ` nRF24L01); kiểm tra dòng tải module |

*Bảng 8.18 – Phân bổ chân và phân tầng mức độ cho 6 bài ứng dụng PWM trên Kit F4VE.*

### 8.7.1 Fade LED D1 trên `PA6` *(Bắt buộc)*

Cấu hình `TIM3_CH1` (`PA6`, `AF2`) ở tần số `1 kHz` (`PSC = 83`, `ARR = 999`), cực tính **`TIM_OCPOLARITY_LOW`** (`CC1P = 1`) phù hợp LED D1 Active-Low. Hình 8.9 minh họa 5 mức Duty tiêu biểu (`0%`, `25%`, `50%`, `75%`, `100%`) kèm hướng dẫn kiểm chứng trên Oscilloscope (Lab 08E):

<div align="center">

![Dạng sóng PWM 1 kHz ở 5 mức Duty từ 0 đến 100 phần trăm và hướng dẫn đo Oscilloscope](../images/ch08/fig_08_pwm_duty_levels_0_100.png)

*Hình 8.9 – Dạng sóng PWM `1 kHz` (`ARR = 999`) ở 5 mức Duty `0%–100%` (Active High) và hướng dẫn kiểm chứng cực tính trên Oscilloscope / Logic Analyzer (Lab 08E).*

</div>

```c
/* Ví dụ 8.1 (Cơ bản – dùng HAL_Delay dễ quan sát): Fade LED D1 trên PA6 */
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);

while (1) {
    for (uint16_t pulse = 0U; pulse <= 1000U; pulse += 20U) {
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, pulse);
        HAL_Delay(15U);                            /* Lưu ý: vòng lặp đang Blocking CPU */
    }
    for (int16_t pulse = 1000; pulse >= 0; pulse -= 20) {
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, (uint32_t)pulse);
        HAL_Delay(15U);
    }
}
```

> [!NOTE] **Hai điểm nâng cao cho bài Fade LED:**
> 1. **Cảm nhận độ sáng phi tuyến *(Đọc thêm)*:** Mắt người cảm nhận độ sáng theo quy luật phi tuyến nên tăng `CCR` đều từng bước thường trông gắt ở vùng sáng thấp. Trong kỹ thuật chiếu sáng, người ta dùng **Gamma Correction** (`D_corrected = D_input^γ`, với `γ` thường quanh `2,2`, tra bằng bảng mẫu đã tính sẵn) để hiệu ứng mịn hơn.
> 2. **Phiên bản Non-Blocking (kết nối Chương 5 & 7):** Thay vòng `for` + `HAL_Delay(15)` bằng kiểm tra `(HAL_GetTick() - prev_tick) >= 15U` kết hợp biến trạng thái tăng/giảm `pulse` để CPU đồng thời quét nút nhấn và chạy các tác vụ khác.

### 8.7.2 Phát PWM nhiều kênh độc lập Duty trên `TIM3` *(Bắt buộc)*

Với cùng một bộ đếm `TIM3` (`PSC = 83`, `ARR = 999` → chung tần số `1 kHz`), ta đặt Duty độc lập cho 3 kênh: `CH1` (`PA6`, LED D1 = `25%`), `CH2` (`PA7`, LED D3 = `50%`) và `CH4` (`PB1`, mạch đèn nền TFT nếu có cắm màn hình = `90%`). **Lưu ý cực tính:** mỗi kênh phải đặt `OCPolarity` theo đúng mạch điện tải của nó (không mặc nhiên dùng chung `TIM_OCPOLARITY_LOW` của LED D1/D3 cho tải ngoài trên `PB1`).

```c
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_2);
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_4);

__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, 250U);  /* 25% @ 1 kHz */
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, 500U);  /* 50% @ 1 kHz */
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_4, 900U);  /* 90% @ 1 kHz */
```

*(Câu hỏi kiểm tra nhanh: Nếu muốn `CH1` chạy `1 kHz` nhưng `CH2` chạy `2 kHz`, có làm được trên duy nhất `TIM3` bằng cách chỉ đổi `CCR` không? — **Không**, vì mọi kênh trên `TIM3` dùng chung `ARR`; phải tách sang một Timer thứ hai.)*

### 8.7.3 Phối màu LED RGB trên `TIM2` *(Mở rộng)*

Dùng `TIM2` (`PSC = 83`, `ARR = 999`, `1 kHz`) với `CH2–CH4` trên `PA1`, `PA2`, `PA3` (`AF1`) điều khiển ba nhánh Red, Green, Blue. **Kiểm tra an toàn mạch trước khi nối:** xác định module là **Common Cathode** (`TIM_OCPOLARITY_HIGH`) hay **Common Anode** (`TIM_OCPOLARITY_LOW`), bảo đảm mỗi nhánh màu có điện trở hạn dòng phù hợp (`220–330 Ω`) và **không nối LED RGB công suất trực tiếp vào chân GPIO** nếu dòng vượt khả năng chịu tải của chân (phải qua transistor/driver). Quy đổi tuyến tính từ thang màu `0..255` sang `0..1000`: `CCR = (Color × 1000) / 255` (ví dụ `255 → 1000`, `128 → 502`, `0 → 0`; thực hành tạo 6 màu cơ bản Đỏ, Xanh lá, Xanh dương, Vàng, Tím, Trắng và hiệu ứng chuyển vòng Đỏ → Xanh lá → Xanh dương).

```c
void Set_RGB_Color(uint8_t red, uint8_t green, uint8_t blue) {
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_2, ((uint32_t)red   * 1000U) / 255U);
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_3, ((uint32_t)green * 1000U) / 255U);
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_4, ((uint32_t)blue  * 1000U) / 255U);
}
```

### 8.7.4 Điều khiển góc quay Servo SG90 *(Bắt buộc)*

Trong **Lab 08A**, ta chọn **`PC7` (`TIM3_CH2`, `AF2`)** làm phương án chính (`PSC = 83`, `ARR = 19 999` → `f_CNT = 1 MHz`, `T_PWM = 20 ms / 50 Hz`, nên `1 đơn vị CCR = 1 µs`). Hình 8.10 (trái) minh họa 3 độ rộng xung tham chiếu (`1,0 ms`, `1,5 ms`, `2,0 ms`). Vì dải xung thực tế có thể thay đổi giữa các servo (một số SG90 chạy `500–2 500 µs`), nên thiết kế hàm cấp thấp **`Servo_SetPulseUs()`** có chốt giới hạn để dễ hiệu chỉnh trước khi ánh xạ tuyến tính sang góc:

<div align="center">

![Xung điều khiển Servo SG90 chu kỳ 20 ms và sơ đồ tách nguồn công suất điều khiển động cơ DC qua cầu H](../images/ch08/fig_08_servo_and_hbridge_apps.png)

*Hình 8.10 – Tín hiệu điều khiển Servo SG90 chu kỳ `20 ms` (`50 Hz`, trái) và sơ đồ điều khiển động cơ DC qua mạch cầu H tách biệt tầng logic `3,3 V` với nguồn công suất ngoài nhưng nối chung GND (phải).*

</div>

```c
#define SERVO_MIN_US  1000U   /* Hiệu chỉnh theo từng servo thực tế (không ép quá giới hạn cơ khí) */
#define SERVO_MAX_US  2000U

void Servo_SetPulseUs(uint16_t pulse_us) {
    if (pulse_us < SERVO_MIN_US) { pulse_us = SERVO_MIN_US; }
    if (pulse_us > SERVO_MAX_US) { pulse_us = SERVO_MAX_US; }
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, pulse_us);
}

/* Ánh xạ tuyến tính giả định 0..180 độ -> SERVO_MIN_US..SERVO_MAX_US */
void Servo_SetAngle(uint8_t angle) {
    if (angle > 180U) { angle = 180U; }
    uint16_t pulse_us = (uint16_t)(SERVO_MIN_US +
                        ((uint32_t)angle * (SERVO_MAX_US - SERVO_MIN_US)) / 180U);
    Servo_SetPulseUs(pulse_us);
}
```

> [!WARNING] **An toàn nguồn điện cho Servo:**
> Cấp nguồn `5 V` ngoài có khả năng đáp ứng dòng đỉnh khởi động riêng cho Servo (không lấy từ chân `3,3 V` của STM32) và **bắt buộc nối chung GND** với Kit F4VE (kiểm tra đúng sơ đồ mạch cấp `5 V` của phiên bản Kit F4VE đang dùng trước khi đấu nối song song nguồn ngoài với cổng USB).

### 8.7.5 Điều tốc và đảo chiều động cơ DC qua cầu H *(Mở rộng)*

Trong mô hình lý tưởng, điện áp trung bình đặt lên động cơ có thể xấp xỉ bằng `V_tb ≈ V_nguồn × Duty Cycle`. Tuy nhiên, **tốc độ quay thực tế không tỷ lệ tuyến tính tuyệt đối với Duty** vì còn phụ thuộc sụt áp trên mạch cầu H, điện trở cuộn dây, sức điện động phản kháng (Back-EMF), tải cơ học, chế độ phanh/thả trôi và tần số PWM.

Sơ đồ nối tách nguồn logic (`3,3 V`: `PA8 / TIM1_CH1` điều tốc `ENA`, `PC0 / PC1` chọn chiều `IN1 / IN2`) với nguồn công suất ngoài được trình bày trên Hình 8.10 (phải). **Lưu ý bắt buộc:** bảng trạng thái `IN1`/`IN2`/`ENA` (Quay thuận, Quay nghịch, Phanh hãm, Thả trôi) và dòng chịu tải phụ thuộc vào **datasheet của từng IC cầu H cụ thể** (như `L298N` hay `L9110S`) và từng loại động cơ. Quy trình đổi chiều an toàn gồm 4 bước: **(1) giảm Duty về `0` → (2) chờ động cơ giảm tốc theo quán tính tải → (3) đổi chân chiều theo datasheet → (4) tăng Duty trở lại**.

```c
typedef enum { MOTOR_DIR_FWD = 0, MOTOR_DIR_REV } MotorDir_t;

void Motor_SetDuty(uint8_t duty_percent) {
    uint32_t arr = __HAL_TIM_GET_AUTORELOAD(&htim1);
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, PWM_DutyToCCR(arr, duty_percent));
}

void Motor_StopCoast(void) {                       /* Dừng thả trôi (theo bảng trạng thái L298N) */
    Motor_SetDuty(0U);
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0 | GPIO_PIN_1, GPIO_PIN_RESET);
}

void Motor_SetDirection(MotorDir_t dir) {          /* Chỉ gọi khi đã dừng hoặc giảm tốc an toàn */
    if (dir == MOTOR_DIR_FWD) {
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0, GPIO_PIN_SET);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_1, GPIO_PIN_RESET);
    } else {
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_1, GPIO_PIN_SET);
    }
}
```

### 8.7.6 Điều khiển Passive Buzzer phát nốt nhạc *(Mở rộng)*

Khác với Active Buzzer (tự dao động cố định khi cấp DC), **Passive Buzzer** cần sóng vuông PWM (`Duty = 50%`) trong đó **tần số PWM quyết định cao độ nốt nhạc** (`A4 = 440 Hz`, `C5 = 523 Hz`, `D5 = 587 Hz`, `E5 = 659 Hz`). Dùng `TIM4_CH4` trên `PB9` (`AF2`, `PSC = 83` → `f_CNT = 1 MHz`). Phiên bản dưới đây làm tròn số bước, **kiểm tra giới hạn 16-bit tránh tràn số** khi `freq_hz` quá cao hoặc quá thấp:

```c
#define TIM4_COUNTER_HZ  1000000U
#define TIM4_MAX_ARR     65535U

/* Giả định TIM4 đã khởi tạo PWM Mode 1, Active High, f_CNT = 1 MHz */
void Buzzer_PlayTone(uint32_t freq_hz) {
    if (freq_hz == 0U) {
        __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_4, 0U);  /* Tắt mức tích cực */
        return;
    }

    uint32_t period_ticks = (TIM4_COUNTER_HZ + (freq_hz / 2U)) / freq_hz;
    if ((period_ticks < 2U) || (period_ticks > (TIM4_MAX_ARR + 1U))) {
        return;                                            /* Bỏ qua tần số ngoài dải 16-bit */
    }

    uint32_t arr_value = period_ticks - 1U;
    uint32_t ccr_value = period_ticks / 2U;                /* Duty ≈ 50% */

    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_4, ccr_value);
    __HAL_TIM_SET_AUTORELOAD(&htim4, arr_value);
    __HAL_TIM_SET_COUNTER(&htim4, 0U);
}
```

**Tính sai số cao độ (ví dụ nốt `E5 = 659 Hz` ở `f_CNT = 1 MHz`):** `period_ticks = round(1 000 000 / 659) = 1 517` → `ARR = 1 516` → tần số thực `f_actual = 1 000 000 / 1 517 ≈ 659,19 Hz` → sai số `|659,19 − 659| / 659 × 100% ≈ 0,03%`. *(Lưu ý: Khi bật Preload cho `ARR`/`CCR`, cần đồng bộ cập nhật theo `UEV` và kiểm chứng chuyển nốt không sinh xung méo bằng Oscilloscope.)*

---

## 8.8 Hệ thống bài thực hành Output Compare & PWM (`Lab 08A – 08E` & Chuỗi `T8.1–T8.5`)

Để đánh giá trọn vẹn từ hiểu thanh ghi đến đo kiểm sóng thực tế, nội dung thực hành được phân cấp theo 5 mô-đun cốt lõi (Bảng 8.19; có thể gộp `08A–08C` trong phòng máy và triển khai chi tiết tại **Lab 08A**):

| Mô-đun Lab | Nội dung thực hành | Phương pháp | Sản phẩm kiểm chứng bắt buộc |
| :-: | :--- | :-: | :--- |
| **Lab 08A** *(T8.1–T8.3)* | **(1)** Chạy **OC Toggle** (`T8.1`) trên `PA6/PA7`; **(2)** PWM `1 kHz` LED D1 (`PA6`) với `CCR = 0, 250, 500, 750, 1000` (`T8.2–T8.3`) | CMSIS + HAL | Bảng tính `PSC/ARR/CCR`, quan sát đồng thời `CCR1`, `CNT`, dạng sóng `PA6` và độ sáng LED |
| **Lab 08B** | Tự viết cấu hình PWM `TIM3_CH1` (`PA6`) bằng thanh ghi (lập Bảng 8.20 trước khi viết mã) | **Bare-metal / CMSIS** | Mã thanh ghi không sao chép mù, đổi Duty lúc chạy không dừng Timer |
| **Lab 08C** *(T8.4–T8.5)* | Fade LED (`T8.4`) và PWM nhiều kênh trên `TIM3` (`D1 = 25%`, `D3 = 75%`, `T8.5`) | HAL | Bắt buộc rút ra kết luận: các kênh cùng Timer dùng chung `PSC`/`ARR` (cùng tần số) nhưng `CCR` độc lập (khác Duty) |
| **Lab 08D** | Điều khiển Servo SG90 (`PC7`, `50 Hz`) bằng 3 nút nhấn trên Kit F4VE | HAL | Nguồn 5 V riêng + GND chung, hiệu chỉnh dải xung an toàn thực tế |
| **Lab 08E** | Đo kiểm PWM trên **Oscilloscope / Logic Analyzer** (`PSC=83, ARR=999, CCR=250`) | Debugger + Thiết bị đo | Đo `T`, `f`, `T_active`, `HIGH`/`LOW` và phân biệt `CCxP = 0` vs `CCxP = 1` (Hình 8.9) |

*Bảng 8.19 – Hệ thống 5 mô-đun thực hành cốt lõi Chương 8 (`Lab 08A–08E`; động cơ DC & Buzzer là mô-đun mở rộng).*

**Bảng chuẩn bị thanh ghi bắt buộc trước khi lập trình Lab 08B (Bare-metal `TIM3_CH1`, `PA6`):**

| Thanh ghi | Bit / Giá trị cấu hình | Mục đích |
| :--- | :--- | :--- |
| `RCC->AHB1ENR` / `APB1ENR` | `GPIOAEN = 1`, `TIM3EN = 1` | Cấp xung nhịp cho `GPIOA` và `TIM3` |
| `GPIOA->MODER` / `AFR[0]` | `PA6 = 10b`, `AF2` (`0010b`) | Kết nối `PA6` sang `TIM3_CH1` |
| `TIM3->PSC` / `TIM3->ARR` | `83` / `999` | Tạo nhịp `1 MHz`, chu kỳ PWM `1 ms` (`1 kHz`) |
| `TIM3->CCMR1` | `CC1S = 00b`, `OC1M = 110b`, `OC1PE = 1` | Output, PWM Mode 1, bật đệm Preload `CCR1` |
| `TIM3->CCER` | `CC1E = 1`, `CC1P = 1` | Bật ngõ ra Kênh 1, cực tính Active-Low cho LED D1 |
| `TIM3->CCR1` / `TIM3->CR1` | `500` / `ARPE = 1`, `CEN = 1` | Duty `50%`, bật Preload `ARR`, phát `UG` → xóa `UIF` → chạy |

*Bảng 8.20 – Bảng lập kế hoạch thanh ghi trước khi viết mã Bare-metal trong Lab 08B.*

> [!NOTE] **Tài liệu Lab tiêu chuẩn:**
> Xem **[[Lab 08A - Phat xung PWM dieu khien LED va Servo SG90|Lab 08A: Phát xung PWM điều khiển LED và Servo SG90]]** để thực hành trọn bộ quy trình thiết kế PWM `1 kHz` và `50 Hz` trên Kit F4VE và đo kiểm trên Oscilloscope.

---

## 8.9 Tổng kết và lỗi thường gặp

### 8.9.1 Tóm tắt kiến thức cốt lõi

1. **Khối CCU có 3 chức năng** (Input Capture, Output Compare, PWM Generation); `One-Pulse Mode` là chế độ cấp Timer (`CR1.OPM`), không phải chế độ thứ tư của CCU.
2. **Công thức PWM căn cạnh (đếm lên):** `f_PWM = TIMCLK / ((PSC + 1)(ARR + 1))`, `D = CCR / (ARR + 1) × 100%`. Muốn đạt `100%` bằng `CCR = ARR + 1`, giá trị `ARR + 1` phải biểu diễn được trong độ rộng thanh ghi `CCR` (tránh `ARR = 65 535` trên Timer 16-bit).
3. **Xung nhịp `TIMCLK`:** Ở cấu hình chuẩn của giáo trình (`HCLK = 168 MHz`), APB1 Timers nhận `84 MHz` và APB2 Timers nhận `168 MHz` — luôn kiểm tra `RCC->CFGR` theo cấu hình thực tế của dự án.
4. **Tách bạch Mode và Cực tính:** `OCxM` chọn khi nào ở mức tích cực (`PWM1`: `CNT < CCR`), `CCxP` chọn mức tích cực là `3,3 V` (`0`) hay `0 V` (`1`). Với LED Sink (`PA6`, `PA7`), chọn `PWM1 + CCxP = 1` để `CCR` lớn thì LED sáng hơn.
5. **Preload chống xung méo:** Bật `OCxPE` và `ARPE`; ở Bare-metal luôn phát `EGR.UG`, xóa `SR.UIF` rồi đặt `CNT = 0` trước khi bật `CEN`.
6. **PWM căn giữa:** Hỗ trợ trên `TIM1`, `TIM8`, `TIM2–TIM5`; với `ARR > 0`, `f_PWM = TIMCLK / (2 · ARR · (PSC + 1))`, `D_cơ bản = CCR / ARR`.
7. **Advanced Timer (`TIM1`, `TIM8`):** Cần kiểm tra `MOE` trong `TIMx_BDTR` và trạng thái bảo vệ `Break`.
8. **Dùng chung Timer:** Các kênh trên cùng một Timer dùng chung `PSC` và `ARR` nên luôn **cùng tần số**, chỉ khác **Duty Cycle**.
9. **Ưu thế PWM phần cứng:** Timer tự tạo từng cạnh xung bằng phần cứng, giảm jitter so với tạo xung bằng vòng lặp phần mềm; CPU chỉ tham gia khi khởi tạo hoặc cập nhật `CCR`/`ARR`.

### 8.9.2 Bảng tổng hợp 10 lỗi thường gặp và cách khắc phục

| Hiện tượng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| **Không có xung PWM trên chân** | Chưa bật clock, sai `MODER`/`AFR`, chưa bật `CCxE`/`CEN`, hoặc `TIM1`/`TIM8` chưa bật `MOE` / bị Break | Kiểm tra `MODER`, `AFR`, `CCER`, `CR1`, `BDTR` trên Debugger |
| **Có xung nhưng LED sáng ngược hoặc không sáng** | Sai cực tính `CCxP` hoặc đấu sai chân LED Sink | Đặt `TIM_OCPOLARITY_LOW` (`CCxP = 1`) cho LED D1/D3 |
| **Duty đo trên Oscilloscope ngược với tính toán** | Nhầm tỷ lệ mức `HIGH` với tỷ lệ mức `Active` khi dùng `CCxP = 1` | Đo thời gian mức `LOW` khi `CCxP = 1` (hoặc tính `100% − %HIGH`) |
| **Tần số đo sai lệch gấp đôi** | Lấy `PCLK` thay vì `TIMCLK = 2 × PCLK` | Kiểm tra `RCC->CFGR` và tính lại `PSC`/`ARR` |
| **Xung bị méo khi đổi Duty lúc chạy** | Chưa bật `OCxPE` nên `CCR` mới tác động ngay giữa chu kỳ | Bật `OCxPE = 1` (và `ARPE = 1` khi đổi `ARR`) |
| **Đổi tần số kênh này làm kênh kia đổi theo** | Hai kênh cùng thuộc một Timer dùng chung `ARR` | Tách hai tải khác tần số sang hai Timer độc lập |
| **Duty không đạt trọn `100%`** | Chặn `CCR <= ARR` hoặc chọn `ARR = 65 535` trên Timer 16-bit | Chọn `ARR < 65 535` và cho phép nạp `CCR = ARR + 1` |
| **Servo rung, giật hoặc nóng** | Nguồn 5 V sụt áp, thiếu GND chung, tần số sai `50 Hz`, vượt giới hạn cơ khí | Cấp nguồn 5 V riêng, nối chung GND, hiệu chỉnh `SERVO_MIN/MAX_US` |
| **Buzzer sai cao độ hoặc im tiếng** | Sai `ARR`/`TIMCLK`, tràn phép chia hoặc chưa đồng bộ `ARR`/`CCR`/`CNT` | Dùng hàm `Buzzer_PlayTone()` có kiểm tra biên và đo lại tần số |
| **Động cơ DC không đảo chiều đúng** | Không khớp bảng trạng thái (Truth Table) của IC cầu H đang dùng | Tra đúng datasheet `L298N`/`L9110S` và giảm Duty về `0` trước khi đổi chiều |

*Bảng 8.21 – Tổng hợp 10 lỗi kỹ thuật thường gặp khi thiết kế, lập trình và đo kiểm PWM.*

---

## 8.10 Câu hỏi ôn tập và bài tập

### A. Câu hỏi trắc nghiệm

**Câu 1.** Trong PWM Mode 1, `CCxP = 0`, `ARR = 999`, `CCR = 250`. Tại thời điểm `CNT = 600`, chân vật lý ở mức:  
A. `HIGH` | B. `LOW` | C. `Hi-Z` | D. Không xác định

**Câu 2.** Với `ARR = 999` (PWM Mode 1, đếm lên), giá trị `CCR` nhỏ nhất để Duty đạt đúng `100%` là:  
A. `999` | B. `1000` | C. `500` | D. `0`

**Câu 3.** `TIM3` (`TIMCLK = 84 MHz`), `PSC = 83`, `ARR = 19 999`. Tần số xung PWM là:  
A. `1 kHz` | B. `50 Hz` | C. `100 Hz` | D. `20 Hz`

**Câu 4.** Chân `PA6` kết nối với `TIM3_CH1` theo mã Alternate Function nào?  
A. `AF1` | B. `AF2` | C. `AF3` | D. `AF7`

**Câu 5.** Bit `OCxPE = 1` trong `TIMx_CCMRx` có tác dụng gì?  
A. `CCR` mới tác động ngay lập tức | B. `CCR` mới giữ ở Preload và chỉ chuyển sang tầng hoạt động khi có `UEV` | C. Bật ngắt CC | D. Đảo cực tính

**Câu 6.** Để LED D1 (Active-Low trên `PA6`) sáng hơn khi `CCR1` tăng (PWM Mode 1), cần đặt:  
A. `TIM_OCPOLARITY_HIGH` | B. `TIM_OCPOLARITY_LOW` | C. `CC1E = 0` | D. `MOE = 0`

**Câu 7.** Khi gọi `HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1)` trên `TIM1` (không bị Break chặn):  
A. Phải tự bật `MOE` bằng tay | B. Thư viện HAL tự động bật `MOE` cho `TIM1` | C. Chỉ bật `MOE` khi Active-Low | D. Chỉ bật `MOE` khi dùng ngắt

**Câu 8.** PWM căn giữa (`Center-aligned`), `ARR = 1 000`, `f_CNT = 1 MHz`. Tần số xung PWM là:  
A. `1 kHz` | B. `500 Hz` | C. `2 kHz` | D. `250 Hz`

**Câu 9.** Khi tăng giá trị `CCR1` nhưng giữ nguyên `PSC` và `ARR`, đại lượng nào thay đổi?  
A. Tần số PWM | B. Chu kỳ PWM | C. Duty Cycle của riêng Kênh 1 | D. Tần số `TIMCLK`

**Câu 10.** Hai kênh PWM trên cùng một Timer có thể phát hai tần số khác nhau chỉ bằng cách thay đổi hai giá trị `CCR` không?  
A. Có | B. Không, vì hai kênh dùng chung `PSC` và `ARR` | C. Có nếu bật `OCxPE` | D. Có nếu chọn PWM Mode 2

**Câu 11.** Khi cấu hình `PWM Mode 1` và `CCxP = 1`, trong khoảng `CNT < CCR` chân vật lý ở mức điện áp nào?  
A. `HIGH` (`3,3 V`) | B. `LOW` (`0 V`) | C. Trôi nổi | D. Phụ thuộc `ARR`

**Câu 12.** Trong chương trình phát PWM chuẩn, CPU có phải chạy lệnh đảo GPIO ở từng chu kỳ để tạo cạnh xung không?  
A. Có, trong vòng `while (1)` | B. Có, trong `TIMx_IRQHandler()` | C. Không, mạch phần cứng Timer tự tạo cạnh xung | D. Chỉ khi dùng `TIM1`

**Câu 13 (OC Toggle).** Ở chế độ **OC Toggle (`OCxM = 011b`)**, `TIMCLK = 84 MHz`, `PSC = 83`, `ARR = 999` (đếm lên, mỗi chu kỳ khớp 1 lần). Tần số sóng vuông tại chân ngõ ra là:  
A. `1 kHz` | B. `500 Hz` | C. `250 Hz` | D. `2 kHz`

### B. Câu hỏi lý thuyết

1. **Câu 14:** Phân biệt bản chất **Output Compare** và **PWM Generation**; giải thích vì sao PWM là một chế độ của Output Compare và vì sao `One-Pulse Mode` không phải chế độ thứ tư của CCU.
2. **Câu 15:** Giải thích sự khác biệt giữa **PWM Mode 1/2 (`OCxM`)** và **cực tính (`CCxP`)**. Tại `CNT = 100`, `CCR = 200`, xác định mức điện áp chân cho: (a) `PWM Mode 1, CCxP = 0`; (b) `PWM Mode 2, CCxP = 1`.
3. **Câu 16:** Giải thích tác dụng của Preload cho `ARR` (`ARPE`) và `CCR` (`OCxPE`); điều gì xảy ra nếu đổi `CCR` giữa chu kỳ khi `OCxPE = 0`?
4. **Câu 17:** Giải thích vì sao các kênh trên cùng một Timer luôn có cùng tần số PWM và vì sao PWM phần cứng ít jitter hơn tạo xung bằng vòng lặp phần mềm.
5. **Câu 18:** Trình bày quy trình kiểm tra từng thanh ghi khi `TIM3` hoặc `TIM1` đã bật `CEN = 1` nhưng chân GPIO vẫn không xuất hiện xung PWM.

### C. Bài tập tính toán

1. **Bài 1 (Thiết kế cơ bản):** Tính `PSC` và `ARR` để `TIM3` (`84 MHz`) xuất PWM `1 kHz` với độ phân giải đúng `1 000` bước (`0,1%`/bước).
2. **Bài 2 (Đánh đổi tần số – độ phân giải):** Cho `TIM3` (`84 MHz`), yêu cầu tạo PWM **`20 kHz`** với độ phân giải **ít nhất `1 000` bước**. Tìm một cặp `PSC`, `ARR` phù hợp và tính số bước đạt được.
3. **Bài 3 (Phân biệt thời gian `HIGH`/`LOW` theo cực tính):** Cho `TIM3` (`84 MHz`), `PSC = 83`, `ARR = 999`, `CCR = 300`, `PWM Mode 1`. Tính: `f_PWM`, `T_PWM`, `T_active`, `T_inactive`, thời gian mức `HIGH`/`LOW` khi `CCxP = 0` và khi `CCxP = 1`.
4. **Bài 4 (LED Sink Kit F4VE):** Để LED D1 (`PA6`) sáng `80%` trong `PWM Mode 1` (`ARR = 999`), chọn `CC1P` và giá trị `CCR1` bằng bao nhiêu?
5. **Bài 5 (Servo SG90):** Với `TIM3` (`84 MHz`), tính `PSC`, `ARR` (`50 Hz`) và `CCR` cho góc `45°` (giả định dải tuyến tính `1 000–2 000 µs` cho `0°–180°`).
6. **Bài 6 (Buzzer & sai số tần số):** Với `f_CNT = 1 MHz`, tính `ARR`, tần số thực tế và phần trăm sai số khi phát nốt `E5 = 659 Hz`.
7. **Bài 7 (LED RGB):** Tính `CCR` 3 kênh (`ARR = 999`) để tạo màu cam `(R, G, B) = (255, 128, 0)`.
8. **Bài 8 (OC Toggle đa tần số):** Cho `TIM3` (`84 MHz`), `PSC = 8399`, `ARR = 0xFFFF` ở chế độ OC Toggle. Tính `Δ_ticks` cần cộng dồn sau mỗi lần khớp để kênh xuất xung vuông tần số **`4 Hz`**.
9. **Bài 9 (Center-aligned – Mở rộng):** Với `TIM1` (`168 MHz`), PWM căn giữa `20 kHz`, `PSC = 0`, tính `ARR` và `CCR` cho Duty `25%`.

### D. Bài tập lập trình

1. **Bài TK1 (Hai LED sáng chéo trên `TIM3`):** Điều khiển `LED D1` (`PA6`, `TIM3_CH1`) và `LED D3` (`PA7`, `TIM3_CH2`, cùng cấu hình `TIM_OCPOLARITY_LOW`) sáng chéo ngược nhau (`D1` tăng `0 → 1000`, `D3` giảm `1000 → 0`). Trả lời: khi D1 sáng cực đại thì D3 ở trạng thái nào? Hai kênh có cùng tần số không? Khi đổi `CCR1`/`CCR2`, `ARR` có đổi không?
2. **Bài TK2 (Chỉnh độ sáng bằng 3 nút nhấn):** Nút `K1` (`PE3`) tăng Duty `10%`, `K0` (`PE4`) giảm `10%`, `WK_UP` (`PA0`) đặt `50%`. *(Mức cơ bản: đọc nút Polling + debounce `20 ms`; Mức nâng cao: dùng chống dội Non-Blocking bằng `HAL_GetTick()` và máy trạng thái nhấn/nhả không chặn CPU).*
3. **Bài TK3 (Điều khiển Servo SG90 bằng nút nhấn):** Dùng `K1` (`+10°`), `K0` (`-10°`), `WK_UP` (`90°`) điều khiển Servo trên `PC7` (`TIM3_CH2`), áp dụng hàm `Servo_SetPulseUs()` có hiệu chỉnh giới hạn an toàn trên servo thực tế và kiểm chứng xung bằng Oscilloscope.
4. **Bài TK4 *(Mở rộng / Tự chọn)* – Phát gam Đô trưởng trên Passive Buzzer (`PB9`):** Dùng hàm `Buzzer_PlayTone()` an toàn ở Mục 8.7.6 phát 8 nốt `C5..C6` (`300 ms`/nốt) khi nhấn `K1`, đồng thời đo lại tần số thực tế phát ra trên Oscilloscope.

*(Bài toán đọc chiết áp qua ADC điều khiển độ sáng LED / góc Servo thuộc học phần Ghép nối ngoại vi.)*

### 8.10.1 Đáp án và hướng dẫn giải ngắn gọn

- **Phần A (Trắc nghiệm):** `1-B`, `2-B`, `3-B`, `4-B`, `5-B`, `6-B`, `7-B`, `8-B`, `9-C`, `10-B`, `11-B`, `12-C`, `13-B`.
- **Phần B (Lý thuyết — ý chính):**
  - *Câu 14:* OC tạo sự kiện/đổi mức tại mốc khớp `CNT == CCR`; PWM là chế độ của OC tạo sóng vuông tuần hoàn mỗi chu kỳ `ARR`. `OPM` là chế độ dừng sau 1 xung của toàn Timer (`CR1.OPM`).
  - *Câu 15:* Tại `CNT = 100 < CCR = 200`: (a) `PWM1` → Active → `CCxP = 0` → **`HIGH`**; (b) `PWM2` → Inactive → `CCxP = 1` → **`HIGH`**.
  - *Câu 16:* `OCxPE = 1` và `ARPE = 1` giúp cập nhật đồng bộ tại `UEV`; nếu `OCxPE = 0` và `CNT` đã vượt `CCR` mới, điểm chuyển mức bị bỏ lỡ tạo xung kéo dài bất thường.
  - *Câu 17:* Cùng Timer dùng chung `PSC` và `ARR`. Mạch phần cứng Timer tạo cạnh xung theo clock thạch anh nên không bị lệch pha bởi tải vòng lặp hay độ trễ ISR.
  - *Câu 18:* Kiểm tra tuần tự: `RCC->AHB1ENR/APBxENR`, `GPIO->MODER/AFR`, `TIMx->PSC/ARR`, `CCMRx` (`CCxS=00`, `OCxM=110/111`), `CCER` (`CCxE=1`), `CR1` (`CEN=1`), và với `TIM1/8` kiểm tra `BDTR.MOE = 1` cùng trạng thái chân `Break`.
- **Phần C (Tính toán — kết quả chuẩn):**
  - *Bài 1:* `ARR = 999`, `PSC = 83`.
  - *Bài 2:* `(PSC + 1)(ARR + 1) = 84 000 000 / 20 000 = 4 200`. Chọn `PSC = 3` (`÷ 4`) → `ARR + 1 = 1 050` → **`ARR = 1 049`** (đạt `1 050` bước `≥ 1 000`).
  - *Bài 3:* `f_PWM = 1 kHz`, `T_PWM = 1 ms`, `T_active = 300 µs`, `T_inactive = 700 µs`. Với `CCxP = 0`: `HIGH = 300 µs`, `LOW = 700 µs`; với `CCxP = 1`: **`LOW = 300 µs`, `HIGH = 700 µs`**.
  - *Bài 4:* `CC1P = 1` (`TIM_OCPOLARITY_LOW`), `CCR1 = 800`.
  - *Bài 5:* `PSC = 83`, `ARR = 19 999`, `CCR = 1 250` (`1 250 µs`).
  - *Bài 6:* `ARR = 1 516`, `f_actual = 1 000 000 / 1 517 ≈ 659,19 Hz`, sai số `≈ 0,03%`.
  - *Bài 7:* `CCR2 = 1 000` (Red), `CCR3 = 502` (Green), `CCR4 = 0` (Blue).
  - *Bài 8:* `f_CNT = 10 kHz`; `Δ_ticks = f_CNT / (2 × f_Toggle) = 10 000 / (2 × 4) = 1 250` ticks.
  - *Bài 9:* `ARR = 168 000 000 / (2 × 20 000) = 4 200`; `CCR = 4 200 × 0,25 = 1 050`.

---

## 8.11 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual Rev 21 (June 2024)*: Section 17.3.10 & 17.4.18 (Advanced-control timers `TIM1`/`TIM8` – PWM mode, `TIMx_BDTR`, `MOE`), Section 18.3.10 & 18.4.7–18.4.9 (General-purpose timers `TIM2–TIM5` – PWM mode, `TIMx_CCMR1/2`, `TIMx_CCER`, `TIMx_CCRx`, Figure 160, 161, 164, 165).
2. STMicroelectronics, *STM32F407xx Datasheet (STM32F407VET6, LQFP100)*: Table 9 – *Alternate function mapping*.
3. STMicroelectronics, *UM1725 User Manual* & *STM32CubeF4 MCU Package (`v1.27.x / v1.28.x`)* — `stm32f4xx_hal_tim.c/.h`.
4. Sơ đồ nguyên lý Kit STM32F407VET6 (F4VE): `LED D1` (`PA6`), `LED D3` (`PA7`) Active-Low; `WK_UP` (`PA0`), `K0` (`PE4`), `K1` (`PE3`); chân ngoại vi onboard (`PB0` Flash `/CS`, `PB1` nền TFT, `PB8` nRF24L01 `IRQ`, bus FSMC TFT).

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> Xem **[[Lab 08A - Phat xung PWM dieu khien LED va Servo SG90|Lab 08A: Phát xung PWM điều khiển LED và Servo SG90]]** để thực hành toàn bộ quy trình thiết kế xung PWM `1 kHz` và `50 Hz`, hiệu chỉnh Servo thực tế và đo kiểm dạng sóng trên Oscilloscope.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 07 - Bộ định thời Timers cơ bản và đa năng|← Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 09 - Input Capture và Đo lường Tín hiệu|Chương 9: Input Capture và Đo lường Tín hiệu →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_08 #pwm #timer #capture_compare #fade_led #servo #motor_control
