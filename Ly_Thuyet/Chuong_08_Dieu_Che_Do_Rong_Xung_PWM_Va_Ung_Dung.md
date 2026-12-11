> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 9: Khối Input Capture và Output Compare →](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md)

# Chương 8: Điều chế độ rộng xung (PWM) và Ứng dụng

> [!NOTE]
> **Tóm tắt nội dung chương:**
> - Khối Capture/Compare (CCU) của Timer STM32F407 và bốn chế độ vận hành.
> - Nguyên lý PWM: quan hệ giữa CNT, ARR và CCR; tần số, chu kỳ, hệ số đầy (Duty Cycle), độ phân giải và các giá trị CCR đặc biệt (0%, 100%).
> - PWM Mode 1, PWM Mode 2 và cực tính ngõ ra CCxP (Active High, Active Low); PWM căn cạnh (Edge-aligned) và PWM căn giữa (Center-aligned).
> - Lập trình bằng thanh ghi CMSIS: cấu hình GPIO Alternate Function, các thanh ghi CCMRx, CCER, CCRx, EGR và bit MOE của TIM1/TIM8.
> - Lập trình bằng HAL: 10 hàm API PWM, cấu trúc TIM_OC_InitTypeDef, các macro thông dụng và các lỗi thường gặp.
> - Sáu bài ứng dụng trên kit F4VE: Fade LED D1, PWM nhiều kênh, LED RGB, servo SG90, động cơ DC qua cầu H và còi buzzer.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, người học có thể:
> 1. Giải thích nguyên lý PWM và vì sao thay đổi hệ số đầy làm thay đổi độ sáng LED hoặc tốc độ động cơ.
> 2. Tính PSC, ARR, CCR theo tần số và hệ số đầy yêu cầu.
> 3. Phân biệt PWM Mode 1, Mode 2, cực tính CCxP và PWM căn giữa; chọn cấu hình cho LED sink (D1, D3) của kit.
> 4. Dùng các hàm API và macro HAL cho PWM; nhận biết các lỗi thường gặp.
> 5. Xuất PWM bằng thanh ghi và bằng HAL; biết khi nào cần bật bit MOE (TIM1, TIM8).
> 6. Làm sáu bài ứng dụng PWM, chọn chân phù hợp trên kit F4VE.

> [!NOTE] **Kiến thức cần có**
> - Chương 1: Kiến trúc bus APB1/APB2 và xung nhịp phân phối tới các ngoại vi.
> - Chương 2: Quản lý nguồn xung Clock Tree và cơ chế nhân đôi tần số Timer Clock Doubler ($84\text{ MHz}$ / $168\text{ MHz}$).
> - Chương 4: Cấu hình chân GPIO ở chế độ chức năng thay thế Alternate Function (AF).
> - Chương 7: Nguyên lý hoạt động của khối Time-Base Unit (CNT, PSC, ARR) và sự kiện cập nhật Update Event (UEV).

---

## 8.1 Cấu tạo của khối Capture/Compare (CCU)

Ở chế độ Time Base (Chương 7), bộ đếm `TIMx_CNT` đếm theo xung nhịp và tạo sự kiện cập nhật (Update Event - UEV) khi chạm giá trị `TIMx_ARR`. Ở chế độ này Timer chỉ hoạt động bên trong chip, chưa tác động lên các chân I/O.

Để điều khiển chân I/O, các Timer đa năng (TIM2 đến TIM5, TIM9 đến TIM14) và Timer nâng cao (TIM1, TIM8) có thêm khối Capture/Compare Unit (CCU).

### 8.1.1 Bốn chế độ vận hành chính của khối CCU

Một kênh Capture/Compare có thể hoạt động ở một trong bốn chế độ, tùy cấu hình thanh ghi:

1. **So sánh ngõ ra (Output Compare - OC):** Mạch so sánh phần cứng đối chiếu `TIMx_CNT` với giá trị trong `TIMx_CCRx`. Khi hai giá trị bằng nhau (Compare Match), phần cứng đổi trạng thái chân ngõ ra (Set lên High, Clear về Low hoặc Toggle) và đặt cờ `CCxIF`. Chế độ này dùng để phát xung có tần số xác định hoặc tạo khoảng trễ theo mốc thời gian.
2. **Điều chế độ rộng xung (PWM Generation):** Một biến thể đặc biệt của Output Compare. Bộ so sánh liên tục giám sát tương quan giữa `CNT` và `CCR`, tạo ra tín hiệu sóng vuông có chu kỳ cố định (xác định bởi `ARR`) và độ rộng xung tích cực biến thiên (xác định bởi `CCR`).
3. **Bắt giữ tín hiệu ngõ vào (Input Capture - IC):** Kênh được đặt làm ngõ vào. Khi có sườn xung (lên hoặc xuống) trên chân I/O, phần cứng chép (latch) giá trị `TIMx_CNT` vào `TIMx_CCRx` và đặt cờ báo. Chế độ này dùng để đo tần số, chu kỳ và độ rộng xung (xem Chương 9).
4. **Chế độ một xung (One-Pulse Mode - OPM):** Timer phát ra duy nhất một xung có độ rộng và thời gian trễ xác định sau khi nhận được một tín hiệu kích hoạt Trigger từ bên ngoài, sau đó tự động dừng bộ đếm.

> [!NOTE] **Lưu ý:**
> PWM không phải là ngoại vi riêng. PWM là một chế độ ngõ ra của khối Capture/Compare Unit.

### 8.1.2 Cấu trúc phần cứng của một kênh Capture/Compare

Về mặt vật lý, mỗi kênh Capture/Compare bao gồm:
- **Thanh ghi `TIMx_CCRx`:** Có hai tầng: thanh ghi Preload (phần mềm ghi vào) và thanh ghi Shadow (mạch so sánh phần cứng đang dùng).
- **Bộ so sánh số học (Digital Comparator):** Liên tục đối chiếu từng bước nhảy của `CNT` với giá trị `CCR` trong từng chu kỳ xung nhịp của Timer.
- **Mạch điều khiển logic ngõ ra (Output Control Logic):** Bật/tắt kênh (`CCxE`), chọn cực tính (`CCxP`) và đưa tín hiệu ra chân GPIO ở chế độ Alternate Function.

<div align="center">

![fig_160_capture_compare_channel1_main_circuit.png](assets/ch08/fig_160_capture_compare_channel1_main_circuit.png)

*Hình 8.1 – Mạch chính của kênh Capture/Compare số 1 (Nguồn: RM0090, Figure 160).*

</div>

Bộ so sánh và việc đảo chân ngõ ra đều do mạch phần cứng làm. CPU không tốn lệnh nào, nên xung không bị lệch vì chương trình đang chạy chậm hay đang trong hàm ngắt.

> [!TIP] **Tóm lại mục 8.1**
> Khối CCU cho phép Timer tương tác trực tiếp với các chân GPIO. Tín hiệu PWM được tạo hoàn toàn bằng phần cứng mà không tốn tài nguyên xử lý của CPU.

---

## 8.2 Nguyên lý PWM

Phương pháp điều chế độ rộng xung (PWM - Pulse Width Modulation) là kỹ thuật điều khiển mức công suất trung bình cung cấp cho tải bằng cách đóng/ngắt điện áp nguồn liên tục ở tần số cao. Nhờ quán tính quang học của mắt người (đối với đèn LED) hoặc quán tính cơ học/điện cảm của cuộn dây (đối với động cơ), tải chỉ phản ứng với giá trị điện áp hiệu dụng trung bình thay vì điện áp tức thời. Biên độ điện áp cấp không đổi, chỉ có tỷ lệ giữa thời gian bật (dẫn dòng) và tổng chu kỳ sóng được điều chỉnh. Tỷ lệ phần trăm này được gọi là hệ số đầy (Duty Cycle).

### 8.2.1 Cơ chế so sánh phần cứng giữa bộ đếm CNT và thanh ghi CCR

Trong chế độ tạo xung PWM đếm lên (Up-counting mode):
1. Bộ đếm `TIMx_CNT` đếm tăng tuần tự từ $0$ lên đến giá trị tự nạp lại `TIMx_ARR`.
2. Đồng thời, bộ so sánh số học liên tục so sánh giá trị tức thời của `TIMx_CNT` với ngưỡng nạp trước trong thanh ghi `TIMx_CCRx`:
   - Khi $\text{CNT} < \text{CCR}$: Phần cứng giữ chân ngõ ra ở mức logic tích cực (**Active Level**).
   - Khi $\text{CNT} \ge \text{CCR}$: Phần cứng đưa chân ngõ ra sang mức không tích cực (**Inactive Level**).
3. Khi `CNT` đạt `ARR`, xung nhịp kế tiếp đưa `CNT` về $0$ và tạo Sự kiện Cập nhật (UEV). Ngõ ra trở lại mức tích cực và chu kỳ PWM mới bắt đầu.

<div align="center">

![fig_164_edge_aligned_pwm_waveforms.png](assets/ch08/fig_164_edge_aligned_pwm_waveforms.png)

*Hình 8.2 – Dạng sóng PWM căn cạnh (Edge-aligned), $ARR = 8$, với các giá trị $CCR = 4$, $8$, lớn hơn $8$ và $0$ (Nguồn: RM0090, Figure 164).*

</div>

#### Nguyên lý hoạt động và chức năng các khối bên trong kênh PWM Output Compare:
Sơ đồ khối ngõ ra (Hình 8.3) cho thấy một kênh PWM gồm năm khối chức năng phối hợp đồng bộ:
1. **Bộ đếm (TIMx_CNT) và thanh ghi nạp lại (TIMx_ARR):** Bộ đếm `TIMx_CNT` nhận xung nhịp `CK_CNT` từ bộ chia Prescaler và đếm tuần tự (từ 0 lên ARR trong chế độ Up-counting, hoặc đếm đối xứng tâm trong chế độ Center-aligned). Thanh ghi `TIMx_ARR` quy định chu kỳ và tần số của sóng PWM ($f_{\text{PWM}} = \frac{F_{\text{TIMCLK}}}{(PSC+1)(ARR+1)}$).
2. **Khối thanh ghi so sánh bắt giữ kênh (TIMx_CCRx):** Có hai tầng: thanh ghi Preload (CPU hoặc DMA ghi vào) và thanh ghi Shadow (mạch so sánh đang dùng). Bit `OCxPE` (Output Compare Preload Enable) trong `TIMx_CCMRx` quyết định thời điểm nạp. Khi `OCxPE = 1`, giá trị CCR mới chỉ chép sang Shadow khi có UEV, nên chu kỳ đang chạy không bị thay đổi giữa chừng.
3. **Mạch so sánh (Comparator):** So sánh giá trị `TIMx_CNT` với giá trị trong thanh ghi Shadow của `CCRx`. Kết quả là một trong ba trường hợp: bằng nhau (`CNT == CCR`), nhỏ hơn (`CNT < CCR`), lớn hơn hoặc bằng (`CNT >= CCR`).
4. **Khối chọn chế độ ngõ ra (OCxM[2:0]):** Được cấu hình bởi 3 bit `OCxM[2:0]` trong thanh ghi `TIMx_CCMRx`:
   - *PWM Mode 1 (`110b`):* Ngõ ra tích cực khi $\text{CNT} < \text{CCR}$, không tích cực khi $\text{CNT} \ge \text{CCR}$.
   - *PWM Mode 2 (`111b`):* Ngõ ra không tích cực khi $\text{CNT} < \text{CCR}$, tích cực khi $\text{CNT} \ge \text{CCR}$.
5. **Khối chọn cực tính và bộ đệm tầng ngõ ra (Output Polarity & Buffer Stage):** Bit `CCxP` trong thanh ghi `TIMx_CCER` chọn cực tính: thiết lập `CCxP = 0` quy định mức tích cực là mức cao (Active-High, 3.3V); thiết lập `CCxP = 1` quy định mức tích cực là mức thấp (Active-Low, 0V - phù hợp khi điều khiển LED đấu kiểu Sink trên kit). Bit `CCxE` trong `TIMx_CCER` đóng vai trò cổng cho phép xuất tín hiệu ra chân vật lý GPIO (Alternate Function). Với TIM1 và TIM8, tín hiệu ngõ ra còn đi qua khối bảo vệ công suất. Khi lập trình bằng thanh ghi phải đặt `MOE = 1` (Main Output Enable trong `TIMx_BDTR`) thì chân mới xuất xung.

<div align="center">

![fig_161_output_stage_capture_compare.png](assets/ch08/fig_161_output_stage_capture_compare.png)

*Hình 8.3 – Khối ngõ ra của kênh Capture/Compare (Nguồn: RM0090, Figure 161).*

</div>

### 8.2.2 Các thông số đặc trưng của tín hiệu PWM

Tín hiệu PWM được mô tả bằng bốn đại lượng:

1. **Chu kỳ xung ($T_{\text{PWM}}$):** Khoảng thời gian để tín hiệu hoàn thành một chu kỳ sóng đầy đủ (gồm cả thời gian mức cao và mức thấp):
   $$T_{\text{PWM}} = (ARR + 1) \times T_{\text{tick}} = \frac{(PSC + 1) \times (ARR + 1)}{F_{\text{TIMCLK}}}$$

2. **Tần số xung ($f_{\text{PWM}}$):** Số chu kỳ PWM xuất hiện trong 1 giây:
   $$f_{\text{PWM}} = \frac{1}{T_{\text{PWM}}} = \frac{F_{\text{TIMCLK}}}{(PSC + 1) \times (ARR + 1)}$$

3. **Thời gian xung tích cực ($T_{\text{on}}$):** Khoảng thời gian tín hiệu duy trì ở mức tích cực trong một chu kỳ:
   $$T_{\text{on}} = CCRx \times T_{\text{tick}} = \frac{CCRx \times (PSC + 1)}{F_{\text{TIMCLK}}}$$

4. **Hệ số đầy (Duty Cycle - $D$):** Tỷ lệ phần trăm thời gian mức tích cực chiếm trong toàn bộ chu kỳ:
   $$\text{Duty Cycle } (\%) = \frac{T_{\text{on}}}{T_{\text{PWM}}} \times 100\% = \frac{CCRx}{ARR + 1} \times 100\%$$

> [!WARNING] **Lỗi hay gặp: quên cộng 1**
> Thanh ghi ARR bắt đầu đếm từ 0, nên tổng số bước đếm là $ARR + 1$. Ví dụ $ARR = 999$, $CCR = 250$ cho hệ số đầy $250 / (999 + 1) = 250 / 1000 = 25\%$, không phải $250 / 999$.

**Ví dụ tính toán tần số và Duty Cycle:**

Giả sử cần cấu hình bộ định thời TIM3 (nằm trên bus APB1, có $F_{\text{TIMCLK}} = 84\text{ MHz}$) phát xung PWM có tần số $f_{\text{PWM}} = 1\text{ kHz}$ và hệ số đầy $\text{Duty Cycle} = 25\%$:
- **Bước 1:** Chọn $PSC = 83 \Rightarrow f_{\text{CNT}} = \frac{84\text{ MHz}}{83 + 1} = 1\text{ MHz}$ (mỗi tick của Timer có độ dài thời gian $T_{\text{tick}} = 1\text{ }\mu\text{s}$).
- **Bước 2:** Để có tần số xung $f_{\text{PWM}} = 1\text{ kHz}$ (chu kỳ $T_{\text{PWM}} = 1000\text{ }\mu\text{s}$), giá trị nạp lại được tính theo công thức:
  $$ARR = \frac{f_{\text{CNT}}}{f_{\text{PWM}}} - 1 = \frac{1.000.000}{1.000} - 1 = 999$$
- **Bước 3:** Để đạt $\text{Duty Cycle} = 25\%$, giá trị ngưỡng nạp vào thanh ghi so sánh được xác định bởi:
  $$CCRx = (ARR + 1) \times 25\% = 1000 \times 0.25 = 250$$

### 8.2.3 Mối quan hệ tương hỗ giữa ba thanh ghi PSC, ARR và CCR

| Thanh ghi | Tên gọi | Chức năng quyết định trong PWM | Khi thay đổi tham số |
|:---|:---|:---|:---|
| `TIMx_PSC` | Prescaler | Quyết định tốc độ đếm $f_ {\text{CNT}}$ và độ phân giải thời gian của 1 tick ($T_ {\text{tick}}$) | Thay đổi tần số PWM toàn dải |
| `TIMx_ARR` | Auto-Reload | Quyết định tổng số bước đếm trong 1 chu kỳ $\rightarrow$ Quyết định tần số $f_ {\text{PWM}}$ | Thay đổi chu kỳ và tần số của tất cả các kênh trên cùng Timer |
| `TIMx_CCRx` | Capture/Compare | Quyết định số bước đếm duy trì mức tích cực $\rightarrow$ Quyết định Duty Cycle | **Chỉ thay đổi Duty Cycle của riêng kênh đó**, giữ nguyên tần số hệ thống |

### 8.2.4 Lựa chọn tần số PWM theo yêu cầu ứng dụng thực tế

Tần số PWM ($f_{\text{PWM}}$) cần chọn theo tải. Tần số quyết định độ mượt, tiếng ồn và hiệu suất của cơ cấu chấp hành:

| Ứng dụng thực tế | Tần số thường dùng ($f_ {\text{PWM}}$) | Lý do |
|:---|:---|:---|
| **LED đơn / LED RGB** | $\ge 100\text{ Hz}$ để không thấy nháy; thường chọn $1\text{ kHz}$ | Mắt người không phân biệt được các xung nhanh hơn khoảng $100\text{ Hz}$ nên chỉ cảm nhận độ sáng trung bình. Chọn $1\text{ kHz}$ để tránh nháy khi quay camera. |
| **Động cơ RC Servo (SG90, MG996R)** | **$50\text{ Hz}$ cố định** ($T = 20\text{ ms}$) | Chuẩn giao thức điều khiển góc của servo cơ điện ($1.0\text{ ms} - 2.0\text{ ms}$). |
| **Động cơ DC (qua cầu H)** | $1\text{ kHz}$ đến $20\text{ kHz}$ (ưu tiên $\ge 20\text{ kHz}$) | Dòng qua cuộn dây liên tục hơn. Tần số trên $20\text{ kHz}$ nằm ngoài dải nghe của tai người nên động cơ không phát tiếng rít. Một số mạch cầu H chậm (ví dụ L298N) nên dùng tần số thấp hơn, xem datasheet mạch. |
| **Còi chíp thụ động (Passive Buzzer)** | Bằng tần số âm thanh ($100\text{ Hz} - 5\text{ kHz}$) | Tần số PWM quyết định trực tiếp tần số rung màng loa, tạo nên cao độ nốt nhạc (ví dụ nốt La $A4 = 440\text{ Hz}$). |

### 8.2.5 Độ phân giải của PWM và các giá trị CCR đặc biệt

#### Độ phân giải
Số bước điều chỉnh duty bằng $ARR + 1$. Số bit tương đương là $\log_2(ARR + 1)$. Tần số PWM và số bước liên hệ với nhau qua xung nhịp đếm:
$$ARR + 1 = \frac{F_{\text{TIMCLK}}}{(PSC + 1) \times f_{\text{PWM}}}$$

Số bước lớn nhất đạt được khi $PSC = 0$. Tần số PWM càng cao thì số bước càng ít.

*Bảng 8.1 – Số bước PWM ở $F_{\text{TIMCLK}} = 84\text{ MHz}$ khi $PSC = 0$*

| $f_ {\text{PWM}}$ | $ARR + 1$ | Số bit tương đương |
|:---|:---|:---|
| $1\text{ kHz}$ | $84.000$ (vượt $65.536$, Timer 16-bit không đạt được) | — |
| $20\text{ kHz}$ | $4.200$ | Khoảng 12 bit |
| $100\text{ kHz}$ | $840$ | Khoảng 9,7 bit |

Timer 16-bit chỉ nhận $ARR \le 65.535$. Với $f_{\text{PWM}}$ thấp, tăng PSC để $ARR + 1$ nằm trong giới hạn.

#### Các giá trị CCR đặc biệt (PWM Mode 1, đếm lên)

*Bảng 8.2 – Hệ số đầy theo giá trị CCR*

| Giá trị CCR | Ngõ ra | Duty |
|:---|:---|:---|
| $0$ | Luôn ở mức không tích cực | $0\%$ |
| $1$ đến $ARR$ | Tích cực trong $CCR$ bước đếm | $\dfrac{CCR}{ARR + 1}$ |
| $\ge ARR + 1$ | Luôn ở mức tích cực | $100\%$ |

Vì vậy, muốn có duty $100\%$ phải nạp $CCR \ge ARR + 1$. Nếu giới hạn $CCR$ tối đa bằng $ARR$ thì duty cao nhất chỉ bằng $\dfrac{ARR}{ARR + 1}$ (ví dụ $99{,}9\%$ khi $ARR = 999$). Hình 8.2 minh họa các trường hợp này.

> [!TIP] **Ghi nhớ mục 8.2**
> - Hệ số đầy: $\text{Duty} = \frac{\text{CCRx}}{\text{ARR} + 1} \times 100\%$.
> - Tần số xung: $f_{\text{PWM}} = \frac{F_{\text{TIMCLK}}}{(\text{PSC} + 1)(\text{ARR} + 1)}$.
> - Giá trị trong ARR và CCR đều tính từ 0.
> - Chọn tần số theo tải: LED từ $100\text{ Hz}$ (thường $1\text{ kHz}$), Servo đúng $50\text{ Hz}$, động cơ DC ưu tiên $\ge 20\text{ kHz}$, Buzzer bằng tần số nốt nhạc.

---

## 8.3 So sánh chế độ PWM Mode 1 và PWM Mode 2

Mục này so sánh PWM Mode 1 và PWM Mode 2 khi kết hợp với cực tính Active High hoặc Active Low.

Hai chế độ khác nhau ở quy tắc xác định mức ngõ ra khi so sánh `TIMx_CNT` với `TIMx_CCRx`:

```
Dạng sóng ngõ ra của PWM Mode 1 và Mode 2 theo cực tính CCxP:

  CNT
  ARR ┌- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - ┐
      |                                              /|                        |
      |                                            /  |                        |
  CCR |- - - - - - - - - - - - - - - - - - - - - /    |                        |
      |                                        /      |                        |
    0 └──────────────────────────────────────/────────┴────────────────────────┘
      |<────────────── CNT < CCR ───────────>|<────── CNT >= CCR ─────────────>|

      ┌──────────────────────────────────────┐
1.    │ Mức tích cực (HIGH - 3.3V)           │ Mức không tích cực (LOW - 0V)   │ PWM Mode 1, CCxP = 0
   ───┘                                      └─────────────────────────────────┘ (Active High)

      ┌──────────────────────────────────────┐
2.    │ Mức tích cực (LOW - 0V)              │ Mức không tích cực (HIGH - 3.3V)│ PWM Mode 1, CCxP = 1
   ───┴──────────────────────────────────────┘                                 └─ (Active Low)

                                             ┌─────────────────────────────────┐
3.    │ Mức không tích cực (LOW - 0V)        │ Mức tích cực (HIGH - 3.3V)      │ PWM Mode 2, CCxP = 0
   ───┴──────────────────────────────────────┘                                 └─ (Active High)

                                             ┌─────────────────────────────────┐
4.    │ Mức không tích cực (HIGH - 3.3V)     │ Mức tích cực (LOW - 0V)         │ PWM Mode 2, CCxP = 1
   ───┘                                      └─────────────────────────────────┘ (Active Low)
```

<div align="center">

*Hình 8.4 – Dạng sóng ngõ ra của PWM Mode 1 và Mode 2 với cực tính Active High và Active Low (theo Bảng 8.3, cùng trục CNT, CCR và ARR).*

</div>

### 8.3.1 Chế độ PWM Mode 1 (`OCxM[2:0] = 110b`)
- Khi $\text{CNT} < \text{CCR}$: Đầu ra ở mức **Tích cực (Active Level)**.
- Khi $\text{CNT} \ge \text{CCR}$: Đầu ra chuyển sang mức **Không tích cực (Inactive Level)**.
- *Ứng dụng:* Là chế độ thông dụng nhất, dùng cho điều khiển độ sáng LED, tốc độ động cơ DC và góc quay servo.

### 8.3.2 Chế độ PWM Mode 2 (`OCxM[2:0] = 111b`)
- Khi $\text{CNT} < \text{CCR}$: Đầu ra ở mức **Không tích cực (Inactive Level)**.
- Khi $\text{CNT} \ge \text{CCR}$: Đầu ra chuyển sang mức **Tích cực (Active Level)**.
- *Ứng dụng:* Dùng khi cần dạng sóng ngược pha với Mode 1 mà không đổi cực tính (ví dụ hai kênh PWM ngược nhau trên cùng bộ đếm).

### 8.3.3 Tác động của cực tính ngõ ra (`CCxP`)

Mức logic thực tế xuất hiện tại chân vật lý phụ thuộc đồng thời vào Chế độ PWM và Cực tính ngõ ra (`CCxP` trên thanh ghi `TIMx_CCER`):
- `CCxP = 0`: Mức tích cực là mức cao (**Active High** — $3.3\text{ V}$).
- `CCxP = 1`: Mức tích cực là mức thấp (**Active Low** — $0\text{ V}$).

### 8.3.4 Bảng tổng hợp trạng thái logic ngõ ra (Đếm lên - Up-counting)

*Bảng 8.3 – Trạng thái ngõ ra theo chế độ PWM và cực tính (đếm lên).*

| Cấu hình Chế độ | Cực tính `CCxP` | Trạng thái khi $\text{CNT} < \text{CCRx}$ | Trạng thái khi $\text{CNT} \ge \text{CCRx}$ | Dạng sóng ngõ ra |
|:---|:---:|:---:|:---:|:---|
| **PWM Mode 1** | `0` (Active High) | **HIGH** ($3.3\text{ V}$) | **LOW** ($0\text{ V}$) | Bắt đầu ở mức HIGH, chuyển sang LOW |
| **PWM Mode 1** | `1` (Active Low) | **LOW** ($0\text{ V}$) | **HIGH** ($3.3\text{ V}$) | Bắt đầu ở mức LOW, chuyển sang HIGH |
| **PWM Mode 2** | `0` (Active High) | **LOW** ($0\text{ V}$) | **HIGH** ($3.3\text{ V}$) | Bắt đầu ở mức LOW, chuyển sang HIGH |
| **PWM Mode 2** | `1` (Active Low) | **HIGH** ($3.3\text{ V}$) | **LOW** ($0\text{ V}$) | Bắt đầu ở mức HIGH, chuyển sang LOW |

### 8.3.5 PWM căn giữa (Center-aligned)

Ở chế độ căn giữa, bộ đếm đếm lên từ $0$ đến $ARR$ rồi đếm xuống về $0$. Chế độ này chọn bằng trường `CMS[1:0]` trong `TIMx_CR1` (TIM1, TIM8 và TIM2 đến TIM5). Xung PWM đối xứng quanh thời điểm $\text{CNT} = 0$.

*Bảng 8.4 – So sánh PWM căn cạnh và PWM căn giữa*

| Tiêu chí | Căn cạnh (Edge-aligned) | Căn giữa (Center-aligned) |
|:---|:---|:---|
| **Hướng đếm** | Chỉ đếm lên (DIR = 0, CMS = 00b) | Lên rồi xuống (CMS = 01b, 10b hoặc 11b) |
| **Chu kỳ PWM** | $(ARR + 1)$ bước đếm | $2 \times ARR$ bước đếm |
| **Tần số** | $f_ {\text{PWM}} = \dfrac{F_ {\text{TIMCLK}}}{(PSC + 1)(ARR + 1)}$ | $f_ {\text{PWM}} = \dfrac{F_ {\text{TIMCLK}}}{(PSC + 1) \times 2 \times ARR}$ |
| **Duty** | $\dfrac{CCR}{ARR + 1}$ | $\dfrac{CCR}{ARR}$ |
| **Dạng xung** | Các kênh cùng bắt đầu ở một cạnh | Các kênh đối xứng quanh $\text{CNT} = 0$ |
| **Ứng dụng** | LED, servo, động cơ DC thông thường | Điều khiển động cơ ba pha, biến tần |

Ba giá trị `CMS = 01b, 10b, 11b` cho cùng dạng sóng PWM. Chúng chỉ khác nhau ở thời điểm đặt cờ `CCxIF` (khi đếm xuống, khi đếm lên, hoặc cả hai).

<div align="center">

![fig_165_center_aligned_pwm_waveforms.png](assets/ch08/fig_165_center_aligned_pwm_waveforms.png)

*Hình 8.5 – Dạng sóng PWM căn giữa, $ARR = 8$ (Nguồn: RM0090, Figure 165).*

</div>

**Cấu hình bằng thanh ghi và bằng HAL:**

```c
/* Thanh ghi: PWM căn giữa, CMS = 01b (Ngắt so sánh đếm xuống) */
TIM3->CR1 &= ~TIM_CR1_CMS;
TIM3->CR1 |=  TIM_CR1_CMS_0;

/* Thư viện HAL */
htim3.Init.CounterMode = TIM_COUNTERMODE_CENTERALIGNED1;
```

Khi chuyển sang PWM căn giữa, tính lại ARR theo công thức mới. Ví dụ $F_{\text{TIMCLK}} = 168\text{ MHz}$ (TIM1), $PSC = 0$, $f_{\text{PWM}} = 20\text{ kHz}$ thì:
$$ARR = \frac{168.000.000}{2 \times 20.000} = 4200$$

> [!TIP] **Tóm lại mục 8.3**
> - PWM Mode 1 (chuẩn): $\text{CNT} < \text{CCR}$ ngõ ra tích cực, $\text{CNT} \ge \text{CCR}$ ngõ ra không tích cực.
> - Cực tính `CCxP` quyết định mức tích cực là 3.3V (Active High, `CCxP = 0`) hay 0V (Active Low, `CCxP = 1`).
> - Với LED sink trên kit (D1 trên PA6, D3 trên PA7), dùng `CCxP = 1` (hoặc Mode 2) để CCR càng lớn thì LED càng sáng.

---

## 8.4 Lập trình PWM bằng thanh ghi

Mục này trình bày cấu hình các thanh ghi CCMRx, CCER, CCRx, EGR bằng CMSIS và vai trò của bit MOE trên TIM1, TIM8.

Để xuất PWM bằng thanh ghi, cấu hình bốn nhóm thanh ghi chính:

### 8.4.1 Thanh ghi chế độ ngõ ra `TIMx_CCMR1` / `TIMx_CCMR2`

Thanh ghi `CCMR1` quản lý Kênh 1 và Kênh 2; `CCMR2` quản lý Kênh 3 và Kênh 4. Với Kênh 1:
- `CC1S[1:0]` (Bits 1:0): Chọn hướng kênh. Ghi `00b` để cấu hình kênh làm Ngõ ra (Output Compare / PWM).
- `OC1PE` (Bit 3): Output Compare 1 Preload Enable. Ghi `1` để bật Preload cho CCR1. Khi đó giá trị mới ghi vào CCR1 chỉ chép sang thanh ghi Shadow khi có UEV, nên chu kỳ đang chạy không bị méo.
- `OC1M[2:0]` (Bits 6:4): Output Compare 1 Mode:
  - `110b` (0x06): Chọn PWM Mode 1.
  - `111b` (0x07): Chọn PWM Mode 2.

<div align="center">

![fig_124.png](assets/ch08/fig_124.png)

*Hình 8.6 – Thanh ghi TIMx_CCMR1 (Nguồn: RM0090, mục 18.4.7).*

</div>

**Ví dụ cấu hình thanh ghi CCMR1 (Bare-Metal):**

```c
/* Cấu hình TIM3 Kênh 1: Ngõ ra PWM Mode 1 có đệm Preload */
TIM3->CCMR1 &= ~TIM_CCMR1_CC1S;               // CC1S = 00b: Channel 1 là Output
TIM3->CCMR1 &= ~TIM_CCMR1_OC1M;               // Xóa cấu hình mode cũ
TIM3->CCMR1 |=  (6U << TIM_CCMR1_OC1M_Pos);   // OC1M = 110b: PWM Mode 1
TIM3->CCMR1 |=  TIM_CCMR1_OC1PE;              // Bật Preload cho CCR1
```

### 8.4.2 Thanh ghi cho phép và cực tính `TIMx_CCER`

Quản lý việc kết nối ngõ ra logic tới chân vật lý của vi điều khiển:
- `CC1E` (Bit 0): Capture/Compare 1 Output Enable. Ghi `1` để nối ngõ ra PWM vào chân GPIO tương ứng.
- `CC1P` (Bit 1): Capture/Compare 1 Output Polarity:
  - `0`: Tích cực mức cao (Active High).
  - `1`: Tích cực mức thấp (Active Low).

**Ví dụ cấu hình thanh ghi CCER (Bare-Metal):**

```c
/* Bật xuất xung Kênh 1 với cực tính Active High */
TIM3->CCER |=  TIM_CCER_CC1E;                 // CC1E = 1: Bật xuất xung ra chân vật lý
TIM3->CCER &= ~TIM_CCER_CC1P;                 // CC1P = 0: Active High
```

### 8.4.3 Thanh ghi giá trị so sánh `TIMx_CCRx`

Thanh ghi 16-bit (hoặc 32-bit trên TIM2/TIM5) chứa mốc so sánh xác định độ rộng xung:

**Ví dụ thiết lập Duty Cycle bằng thanh ghi CCRx:**

```c
TIM3->CCR1 = 250; // Với ARR = 999, thiết lập Duty Cycle = 25%
```

### 8.4.4 Thanh ghi đặc biệt `TIMx_BDTR` trên Advanced Timer (TIM1 / TIM8)

Đối với hai bộ định thời cao cấp TIM1 và TIM8, mạch điều khiển ngõ ra được trang bị thêm khối bảo vệ công suất.

> [!IMPORTANT] **Bật bit MOE cho Timer nâng cao (TIM1 và TIM8)**
> Trên TIM1 và TIM8 có khối bảo vệ tầng công suất, nên chỉ đặt `CCxE = 1` là chưa đủ. Phải đặt thêm `MOE = 1` (Main Output Enable) trong thanh ghi `TIMx_BDTR`. Khi `MOE = 0`, các ngõ ra của Timer bị vô hiệu hóa và tín hiệu PWM không ra chân chip dù các tham số khác đã đúng. Khi dùng HAL, hàm `HAL_TIM_PWM_Start()` đã tự bật MOE cho TIM1 và TIM8. Chỉ cần ghi MOE bằng tay khi lập trình bằng thanh ghi, hoặc khi MOE bị xóa do tín hiệu Break.
>
> ```c
> TIM1->BDTR |= TIM_BDTR_MOE; // Bắt buộc cho TIM1/TIM8 xuất xung bằng Bare-Metal
> ```

### 8.4.5 Chương trình Bare-Metal mẫu: Xuất xung PWM 1kHz trên chân PA6 (`TIM3_CH1`)

Chân PA6 của STM32F407 nối với Kênh 1 của TIM3 qua chức năng thay thế AF2. Trên kit F4VE, PA6 nối với LED D1 (sáng khi chân ở mức thấp).

**Ví dụ thực thi Bare-Metal: Cấu hình ngoại vi TIM3 xuất xung PWM tần số 1 kHz trên chân PA6:**

```c
#include "stm32f4xx.h"

/**
 * @brief  Khởi tạo TIM3_CH1 phát xung PWM 1 kHz, Duty Cycle ban đầu 50%
 * @note   SYSCLK = 168 MHz -> APB1 Timer Clock = 84 MHz
 *         Chân PA6 cấu hình AF2 (TIM3_CH1)
 */
void TIM3_PWM_BareMetal_Init(void) {
    /* 1. Cấp xung Clock cho Port A và ngoại vi TIM3 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;        // Cấp clock cho GPIOA (Bus AHB1)
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;         // Cấp clock cho TIM3 (Bus APB1)

    /* 2. Cấu hình chân PA6 sang chế độ Alternate Function (MODER = 10b) */
    GPIOA->MODER &= ~(3U << (6 * 2));
    GPIOA->MODER |=  (2U << (6 * 2));           // 10b: Alternate Function

    /* Cấu hình tốc độ cao cho chân PA6 */
    GPIOA->OSPEEDR |= (3U << (6 * 2));          // 11b: High Speed

    /* 3. Ánh xạ chân PA6 vào đường chức năng AF2 (TIM3_CH1) */
    GPIOA->AFR[0] &= ~(0xFU << (6 * 4));        // Xóa cấu hình AF cũ tại Pin 6
    GPIOA->AFR[0] |=  (2U << (6 * 4));          // Nạp mã 2 (AF2 = TIM3_CH1)

    /* 4. Thiết lập khối Time-Base cho tần số PWM = 1 kHz */
    // f_CK_CNT = 84 MHz / (83 + 1) = 1 MHz (1 tick = 1 us)
    TIM3->PSC = 84 - 1;                         // PSC = 83
    // Chu kỳ T_PWM = (ARR + 1) * 1 us = 1000 us -> f_PWM = 1 kHz
    TIM3->ARR = 1000 - 1;                       // ARR = 999

    /* 5. Cấu hình Kênh 1: Ngõ ra PWM Mode 1 có đệm Preload */
    TIM3->CCMR1 &= ~TIM_CCMR1_CC1S;             // 00b: Output
    TIM3->CCMR1 &= ~TIM_CCMR1_OC1M;
    TIM3->CCMR1 |=  (6U << TIM_CCMR1_OC1M_Pos); // 110b: PWM Mode 1
    TIM3->CCMR1 |=  TIM_CCMR1_OC1PE;            // Bật đệm Preload cho CCR1

    /* 6. Bật xuất xung Kênh 1 ra chân vật lý (LED D1 trên kit sáng khi mức thấp) */
    TIM3->CCER |=  TIM_CCER_CC1E;               // Bật ngõ ra Channel 1
    // Đặt CC1P = 1 (Active Low): CCR1 càng lớn, thời gian ở mức 0 V càng dài, LED càng sáng
    TIM3->CCER |=  TIM_CCER_CC1P;

    /* 7. Duty ban đầu 50% (CCR1 = 500) */
    TIM3->CCR1 = 500;

    /* 8. Bật Preload cho ARR, nạp PSC, ARR, CCR1 sang thanh ghi Shadow rồi chạy */
    TIM3->CR1 |= TIM_CR1_ARPE;                  // Bật Auto-reload Preload
    TIM3->EGR  = TIM_EGR_UG;                    // Tạo UEV để nạp các thanh ghi Preload sang Shadow
    TIM3->CR1 |= TIM_CR1_CEN;                   // Bật bộ đếm
}
```

> [!TIP] **Tóm lại mục 8.4**
> Cấu hình PWM bằng thanh ghi gồm 5 bước: (1) bật clock GPIO và Timer; (2) đặt GPIO ở chế độ Alternate Function; (3) cài PSC, ARR; (4) chọn PWM Mode, bật Preload (OCxPE, ARPE) và CCxE; (5) ghi bit UG để nạp thanh ghi Shadow rồi bật CEN (và bật MOE nếu dùng TIM1/TIM8).

---

## 8.5 Lập trình PWM bằng HAL và các hàm, macro thông dụng

Mục này trình bày cách dùng HAL để cấu hình, phát xung PWM và đổi hệ số đầy (duty cycle) khi chương trình đang chạy. HAL gom các thanh ghi của khối CCU vào các cấu trúc dữ liệu và cung cấp các macro thao tác thanh ghi.

### 8.5.1 Hai cấu trúc dữ liệu chính: TIM_HandleTypeDef và TIM_OC_InitTypeDef

Khởi tạo kênh PWM trong HAL dùng hai cấu trúc dữ liệu:
1. **`TIM_HandleTypeDef` (Quản lý Time Base):** Chứa các tham số chung của bộ đếm (`Instance`, `Prescaler`, `Period`, `CounterMode`, `AutoReloadPreload`). Phần này đã được phân tích chi tiết tại Chương 07 (mục 7.5.2).
2. **`TIM_OC_InitTypeDef` (Quản lý kênh Capture/Compare):** Cấu hình riêng cho từng kênh PWM:

```c
typedef struct {
    uint32_t OCMode;        // Chế độ so sánh ngõ ra: TIM_OCMODE_PWM1 hoặc TIM_OCMODE_PWM2
    uint32_t Pulse;         // Giá trị nạp vào CCRx; từ 0 đến ARR (100% khi Pulse >= ARR + 1)
    uint32_t OCPolarity;    // Cực tính tích cực: TIM_OCPOLARITY_HIGH hoặc TIM_OCPOLARITY_LOW
    uint32_t OCNPolarity;   // Cực tính kênh đảo ngõ ra (chỉ dùng cho Advanced Timers TIM1/TIM8)
    uint32_t OCFastMode;    // Chế độ Fast: TIM_OCFAST_DISABLE hoặc TIM_OCFAST_ENABLE
    uint32_t OCIdleState;   // Trạng thái chân ngõ ra khi ở chế độ Idle (TIM1/TIM8)
    uint32_t OCNIdleState;  // Trạng thái chân đảo ngõ ra khi ở chế độ Idle (TIM1/TIM8)
} TIM_OC_InitTypeDef;
```

### 8.5.2 Bảng tra cứu tổng hợp các hàm HAL cho PWM

*Bảng 8.5 – Các hàm HAL điều khiển PWM.*

| Hàm API | Việc làm / Chức năng | Tham số chính | Kiểu trả về | Tương đương Bare-metal | Lưu ý / Lỗi thường gặp |
|:---|:---|:---|:---:|:---|:---|
| `HAL_TIM_PWM_Init` | Khởi tạo khối Time-Base cho bộ định thời để sẵn sàng hoạt động ở chế độ PWM. | `htim`: Con trỏ tới `TIM_HandleTypeDef`. | `HAL_StatusTypeDef` | Ghi `PSC`, `ARR`, `CR1` và gọi `HAL_TIM_PWM_MspInit()`. | Phải gọi trước khi cấu hình từng kênh PWM qua `ConfigChannel`. |
| `HAL_TIM_PWM_DeInit` | Hủy khởi tạo khối PWM, tắt bộ đếm và đưa các thanh ghi về giá trị mặc định lúc Reset. | `htim`: Con trỏ handle Timer. | `HAL_StatusTypeDef` | Tắt bit `CEN`, ngắt xung RCC trong `MspDeInit`. | Dùng khi cần chuyển chế độ sang Timer thông thường hoặc tiết kiệm điện. |
| `HAL_TIM_PWM_ConfigChannel` | Cấu hình chế độ PWM, độ rộng xung ban đầu và cực tính cho một kênh chỉ định. | `htim`: Con trỏ handle Timer.<br>`sConfig`: Con trỏ `TIM_OC_InitTypeDef`.<br>`Channel`: `TIM_CHANNEL_1..4`. | `HAL_StatusTypeDef` | Ghi `TIMx->CCMRx` (OCxM, OCxPE), `TIMx->CCER` (CCxP), nạp `TIMx->CCRx`. | Đã tự động kích hoạt bit Preload `OCxPE = 1` để chống xung gãy (glitch). |
| `HAL_TIM_PWM_Start` | Bắt đầu phát xung PWM trên kênh chỉ định (không dùng ngắt). | `htim`: Con trỏ handle Timer.<br>`Channel`: Kênh cần bật (`TIM_CHANNEL_x`). | `HAL_StatusTypeDef` | Bật `CCxE` trong `TIMx->CCER` và `CEN` trong `TIMx->CR1`. | Với TIM1/TIM8, hàm này tự bật MOE. Nếu không có xung, kiểm tra tín hiệu Break (BKIN), AF của chân và xung nhịp. |
| `HAL_TIM_PWM_Stop` | Dừng phát xung PWM trên kênh chỉ định. | `htim`: Con trỏ handle Timer.<br>`Channel`: Kênh cần dừng. | `HAL_StatusTypeDef` | Xóa bit `CCxE` trong `TIMx->CCER`. | Sau khi dừng, mức chân do thanh ghi ODR của GPIO quyết định, không hẳn là mức không tích cực. Với LED sink, chân ở mức thấp làm LED sáng. |
| `HAL_TIM_PWM_Start_IT` | Bắt đầu phát xung PWM và bật ngắt Capture/Compare khi $\text{CNT} = \text{CCRx}$. | `htim`: Con trỏ handle Timer.<br>`Channel`: Kênh phát xung. | `HAL_StatusTypeDef` | Bật `CCxIE` trong `DIER`, bật `CCxE` trong `CCER`, bật `CEN` trong `CR1`. | Dùng khi cần xử lý tại thời điểm kết thúc xung. |
| `HAL_TIM_PWM_Stop_IT` | Dừng phát xung PWM và tắt ngắt Capture/Compare. | `htim`: Con trỏ handle Timer.<br>`Channel`: Kênh cần dừng. | `HAL_StatusTypeDef` | Xóa `CCxIE` trong `DIER`, xóa `CCxE` trong `CCER`. | Tắt ngắt trước để tránh ngắt ngoài ý muốn. |
| `HAL_TIM_PWM_Start_DMA` | Bắt đầu phát xung PWM, DMA tự nạp mảng duty vào `CCRx`. | `htim`: Con trỏ handle Timer.<br>`Channel`: Kênh chỉ định.<br>`pData`: Mảng giá trị CCR.<br>`Length`: Số phần tử. | `HAL_StatusTypeDef` | Bật `CCxDE` trong `DIER`, bật kênh DMA Stream, bật `CCxE` và `CEN`. | Dùng khi điều khiển LED WS2812B hoặc phát sóng âm. Cần cấu hình DMA (xem chương DMA). |
| `HAL_TIM_PWM_Stop_DMA` | Dừng truyền DMA và dừng phát xung PWM trên kênh chỉ định. | `htim`: Con trỏ handle Timer.<br>`Channel`: Kênh cần dừng. | `HAL_StatusTypeDef` | Dừng luồng DMA, xóa `CCxDE`, xóa `CCxE`. | Đợi DMA hoàn tất khung dữ liệu hiện tại để tránh lệch dữ liệu. |
| `HAL_TIM_PWM_PulseFinishedCallback` | Hàm Callback do người dùng viết, HAL khai báo dạng `__weak`. Được gọi khi $\text{CNT} = \text{CCRx}$. | `htim`: Con trỏ tới Timer vừa gây ngắt. | `void` | Mã xử lý đặt trong ISR của Timer, khi xảy ra so sánh CCx. | Dùng chung cho mọi kênh. Dùng `htim->Channel` để phân biệt kênh. |

### 8.5.3 Các macro thông dụng cho PWM

Các macro của HAL thao tác trực tiếp lên thanh ghi, nên đổi duty khi chương trình đang chạy không tốn chi phí gọi hàm:

*Bảng 8.6 – Các macro thông dụng cho PWM.*

| Tên Macro HAL | Thao tác thanh ghi | Ý nghĩa kỹ thuật | Ví dụ ứng dụng thực tế |
|:---|:---|:---|:---|
| `__HAL_TIM_SET_COMPARE(__HANDLE__, __CHANNEL__, __COMPARE__)` | Ghi giá trị vào `(__HANDLE__)->Instance->CCRx` | Đổi duty khi đang chạy, không dừng bộ đếm. | `__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, 500);` |
| `__HAL_TIM_GET_COMPARE(__HANDLE__, __CHANNEL__)` | Đọc giá trị từ `(__HANDLE__)->Instance->CCRx` | Đọc lại giá trị so sánh $CCR$ hiện hành của kênh PWM. | `uint32_t duty = __HAL_TIM_GET_COMPARE(&htim3, TIM_CHANNEL_1);` |
| `__HAL_TIM_SET_AUTORELOAD(__HANDLE__, __AUTORELOAD__)` | Ghi `(__HANDLE__)->Instance->ARR` | Thay đổi tần số phát xung PWM lúc runtime. | `__HAL_TIM_SET_AUTORELOAD(&htim3, 1999);` |
| `__HAL_TIM_GET_AUTORELOAD(__HANDLE__)` | Đọc `(__HANDLE__)->Instance->ARR` | Lấy giá trị chu kỳ tràn $ARR$ hiện tại để tính toán tỷ lệ %. | `uint32_t period = __HAL_TIM_GET_AUTORELOAD(&htim3);` |
| `__HAL_TIM_SET_PRESCALER(__HANDLE__, __PRESC__)` | Ghi `(__HANDLE__)->Instance->PSC` | Điều chỉnh động bộ chia tần số Prescaler lúc chương trình đang chạy. | `__HAL_TIM_SET_PRESCALER(&htim3, 83);` |
| `__HAL_TIM_ENABLE_OCxPRELOAD(__HANDLE__, __CHANNEL__)` | Bật bit `OCxPE` trong `TIMx->CCMRx` | Bật thanh ghi Shadow cho CCRx, tránh xung méo khi đổi duty. | Đã được `HAL_TIM_PWM_ConfigChannel` bật sẵn. |
| `__HAL_TIM_DISABLE_OCxPRELOAD(__HANDLE__, __CHANNEL__)` | Xóa bit `OCxPE` trong `TIMx->CCMRx` | Giá trị CCR mới có hiệu lực ngay (không khuyến nghị cho PWM). | Dùng khi cần phản ứng ngay trong cùng chu kỳ. |
| `__HAL_TIM_MOE_ENABLE(__HANDLE__)` | Bật bit `MOE` trong `TIMx->BDTR` | Bật ngõ ra chính (Main Output Enable) của TIM1, TIM8. | `HAL_TIM_PWM_Start()` đã gọi macro này. Gọi lại khi MOE bị xóa (ví dụ do Break). |
| `__HAL_TIM_MOE_DISABLE_UNCONDITIONALLY(__HANDLE__)` | Xóa bit `MOE` trong `TIMx->BDTR` | Tắt tất cả ngõ ra PWM của TIM1, TIM8. | Dùng khi phát hiện sự cố như quá dòng cầu H. |

**Macro quy đổi phần trăm sang giá trị CCR:** Khi lập trình, thường dùng macro đổi phần trăm duty (0% đến 100%) sang giá trị nạp vào CCR:

```c
#define PWM_DUTY_PERCENT(arr, pct)   (((arr) + 1U) * (pct) / 100U) // pct = 100 cho CCR = ARR + 1: duty 100%

/* Ví dụ: Đặt Duty Cycle = 75% cho TIM3 (ARR = 999) */
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, PWM_DUTY_PERCENT(999, 75)); // CCR = 750
```

### 8.5.4 Các lỗi thường gặp khi lập trình PWM với HAL

Các lỗi hay gặp được tóm tắt ở mục 8.8.2. Bảng gỡ rối đầy đủ nằm ở Phụ lục C (mục C.8).

> [!TIP] **Tóm lại mục 8.5**
> Trong HAL, gọi `HAL_TIM_PWM_Start()` để xuất xung (hàm này tự bật MOE cho TIM1, TIM8) và dùng `__HAL_TIM_SET_COMPARE()` để đổi duty khi đang chạy. Duty $100\%$ cần $CCR \ge ARR + 1$.

---

## 8.6 Các bài ứng dụng PWM

Các bài dưới đây dùng LED D1, D3 và các chân còn trống trên header J2, J3 của kit F4VE. Bảng 8.7 tóm tắt chân sử dụng.

*Bảng 8.7 – Phân bổ chân cho các bài ứng dụng PWM trên kit F4VE*

| Bài | Chân | Timer, kênh | AF | Thiết bị | Ghi chú |
|:---|:---|:---|:---:|:---|:---|
| **8.6.1 Fade LED** | PA6 | TIM3_CH1 | AF2 | LED D1 trên kit | Sáng khi mức thấp |
| **8.6.2 PWM nhiều kênh** | PA6, PA7, PB1 | TIM3_CH1, CH2, CH4 | AF2 | LED D1, LED D3, nền màn TFT | PB0 (CH3) nối /CS của Flash W25Q16, không dùng |
| **8.6.3 LED RGB** | PA1, PA2, PA3 | TIM2_CH2, CH3, CH4 | AF1 | Module LED RGB ngoài | Chân không nối thiết bị nào trên kit |
| **8.6.4 Servo SG90** | PC7 hoặc PA8 | TIM3_CH2 hoặc TIM1_CH1 | AF2 / AF1 | Servo ngoài | Lab 08A dùng PC7 |
| **8.6.5 Cầu H** | PA8 (ENA), PC0, PC1 (IN1, IN2) | TIM1_CH1 | AF1 | Module cầu H ngoài | Chân không nối thiết bị nào trên kit |
| **8.6.6 Buzzer** | PB9 | TIM4_CH4 | AF2 | Passive buzzer ngoài | PB8 nối IRQ của header nRF24L01 nên không dùng |

### 8.6.1 Làm LED sáng dần rồi tối dần (Fade LED trên chân PA6)

Mắt người không phân biệt được các xung sáng có tần số từ khoảng $100\text{ Hz}$ trở lên. Khi đó mắt chỉ cảm nhận độ sáng trung bình, tỉ lệ với hệ số đầy. Ví dụ thời gian dẫn dòng chiếm $25\%$ chu kỳ thì LED sáng bằng khoảng $25\%$ độ sáng tối đa. Bài này dùng tần số $1\text{ kHz}$.

**Yêu cầu:** Dùng chân PA6 (`TIM3_CH1`) phát PWM $1\text{ kHz}$ ($ARR = 999$) để LED D1 trên kit sáng dần từ $0\%$ đến $100\%$ rồi tối dần về $0\%$.

**Phần cứng kit F4VE (LED D1 sáng khi mức thấp):**
- LED D1 có cực Cathode nối chân PA6, cực Anode nối nguồn $3.3\text{ V}$ qua điện trở hạn dòng.
- LED D1 sáng khi PA6 ở mức 0 V (LOW) và tắt khi PA6 ở mức 3.3 V (HIGH).
- Để mức tích cực của PWM tương ứng với LED sáng, đặt cực tính ngõ ra là `TIM_OCPOLARITY_LOW` (bit $CC1P = 1$ trong `TIM3_CCER`).
- Khi đó:
  - Khi $\text{CNT} < \text{CCR1}$: Chân PA6 ở mức $0\text{ V}$ (LED sáng).
  - Khi $\text{CNT} \ge \text{CCR1}$: Chân PA6 ở mức $3.3\text{ V}$ (LED tắt).
- `CCR1` càng lớn thì LED sáng càng lâu trong mỗi chu kỳ, nên LED càng sáng. Với $PSC = 83$ (đếm $1\text{ MHz}$) và $ARR = 999$ (tần số $1\text{ kHz}$), `CCR1` từ $0$ đến $1000$ ứng với độ sáng từ tắt đến sáng tối đa ($CCR1 = 1000$ là duty $100\%$).

**Ví dụ thực tế 8.1: Lập trình hiệu ứng thở LED trên chân PA6:**

```c
/* Khởi động kênh PWM 1 trên TIM3 (đã cấu hình TIM_OCPOLARITY_LOW) */
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);

while (1) {
    /* 1. Pha sáng dần: Tăng Pulse từ 0 lên 1000 (1000 = ARR + 1: duty 100%) */
    for (uint16_t pulse = 0; pulse <= 1000; pulse += 20) {
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, pulse);
        HAL_Delay(15); // Mỗi bước 15 ms
    }

    /* 2. Pha tối dần: Giảm Pulse từ 1000 về 0 */
    for (int16_t pulse = 1000; pulse >= 0; pulse -= 20) {
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, pulse);
        HAL_Delay(15);
    }
}
```

**Kết quả quan sát:**
LED D1 sáng dần rồi tối dần với chu kỳ khoảng $1{,}5\text{ s}$ ($51$ bước, mỗi bước $15\text{ ms}$, mỗi chiều). Trên Oscilloscope, độ rộng xung mức thấp tại PA6 tăng dần từ $0\%$ đến $100\%$ rồi giảm về $0\%$. Mắt người cảm nhận độ sáng theo quy luật phi tuyến nên bước tăng đều trông chưa mịn ở vùng sáng thấp. Có thể dùng bảng hiệu chỉnh (gamma) để cải thiện.

---

### 8.6.2 Phát nhiều kênh PWM độc lập trên TIM3

**Yêu cầu:** Một Timer tạo đồng thời nhiều xung PWM cùng tần số $1\text{ kHz}$ nhưng hệ số đầy khác nhau, độc lập từng kênh:
- Kênh 1 (PA6, LED D1): Duty $= 25\%$ ($CCR1 = 250$)
- Kênh 2 (PA7, LED D3): Duty $= 50\%$ ($CCR2 = 500$)
- Kênh 4 (PB1, đèn nền màn hình TFT): Duty $= 90\%$ ($CCR4 = 900$)

> [!NOTE] **Lưu ý chân trên kit F4VE:**
> - PA6 và PA7 nối LED D1 và D3 (sáng khi mức thấp). Hai kênh này dùng `TIM_OCPOLARITY_LOW` để duty lớn thì LED sáng hơn.
> - PB1 (`TIM3_CH4`) nối đèn nền của màn hình TFT trên header J1. Nếu cắm màn hình, kênh 4 điều chỉnh độ sáng nền. Mức tích cực phụ thuộc mạch nền của module, nếu độ sáng đổi ngược thì đổi `OCPolarity`.
> - PB0 (`TIM3_CH3`) nối chân /CS của Flash W25Q16. Không bật kênh 3 để tránh làm nhiễu chân chọn chip.

**Ví dụ thực tế 8.2: Khởi động và xuất xung 3 kênh TIM3 độc lập:**

```c
/* Khởi động các kênh PWM của TIM3 (kênh 3 không dùng) */
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_2);
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_4);

/* Đặt độ rộng xung độc lập cho từng kênh */
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, 250); // D1: 25%
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, 500); // D3: 50%
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_4, 900); // Nền TFT: 90%
```

**Kết quả quan sát:**
LED D1 sáng yếu hơn LED D3. Đo bằng Oscilloscope trên PA6, PA7, PB1: ba kênh cùng tần số $1\text{ kHz}$, độ rộng xung lần lượt $25\%$, $50\%$, $90\%$.

---

### 8.6.3 Phối màu LED RGB

LED RGB có ba diode Đỏ (Red), Lục (Green) và Lam (Blue). Dùng ba kênh PWM độc lập để trộn màu: mỗi màu 256 mức cho tổng $256 \times 256 \times 256 \approx 16{,}7$ triệu màu.

Bài này dùng TIM2 (CH2: Red, CH3: Green, CH4: Blue) trên các chân PA1, PA2, PA3 (AF1). Ba chân này nằm cạnh nhau trên header J2, không nối thiết bị nào trên kit. Không dùng PA0 (`TIM2_CH1`) vì PA0 là nút WK_UP.

> [!NOTE] **Cực tính của module LED RGB:**
> - **Common Cathode (âm chung):** Ba chân màu tích cực mức HIGH, dùng `TIM_OCPOLARITY_HIGH`.
> - **Common Anode (dương chung):** Ba chân màu tích cực mức LOW, dùng `TIM_OCPOLARITY_LOW`, để giá trị nạp càng lớn thì màu càng sáng.
> - Mỗi chân màu cần điện trở hạn dòng (khoảng $220\ \Omega$ đến $330\ \Omega$ tùy module).

Cấu hình TIM2: $PSC = 83$, $ARR = 999$ (tần số $1\text{ kHz}$, Timer APB1 $84\text{ MHz}$).

**Ví dụ thực tế 8.3: Phối màu LED RGB với dải màu 24-bit:**

```c
/**
 * @brief  Nạp giá trị màu RGB (0 - 255)
 * @note   TIM2: ARR = 999. Giá trị 255 đổi sang CCR = 1000 (duty 100%).
 */
void Set_RGB_Color(uint8_t red, uint8_t green, uint8_t blue) {
    uint32_t pulse_r = ((uint32_t)red   * 1000U) / 255U;
    uint32_t pulse_g = ((uint32_t)green * 1000U) / 255U;
    uint32_t pulse_b = ((uint32_t)blue  * 1000U) / 255U;

    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_2, pulse_r); // Red   (PA1)
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_3, pulse_g); // Green (PA2)
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_4, pulse_b); // Blue  (PA3)
}
```

**Kết quả quan sát:**
LED RGB đổi màu theo giá trị truyền vào. Với $(255, 0, 0)$ LED sáng đỏ, $(255, 255, 0)$ sáng vàng, $(255, 255, 255)$ sáng trắng. Mỗi kênh có 1000 bước nên độ mịn cao hơn 256 mức đầu vào.

---

### 8.6.4 Điều khiển góc quay Servo SG90

Servo RC (SG90, MG996R) quay đến một góc xác định theo độ rộng xung điều khiển:
- **Chu kỳ tín hiệu:** $T = 20\text{ ms}$ (tần số $50\text{ Hz}$).
- **Độ rộng xung mức cao ($T_{\text{on}}$):**
  - $1{,}0\text{ ms}$ ($1000\ \mu\text{s}$): góc $0^\circ$.
  - $1{,}5\text{ ms}$ ($1500\ \mu\text{s}$): góc $90^\circ$ (vị trí giữa).
  - $2{,}0\text{ ms}$ ($2000\ \mu\text{s}$): góc $180^\circ$.

```
Xung điều khiển Servo (T = 20 ms / 50 Hz):
   ┌──────┐
   │ 1 ms │
───┘      └─────────────────────────────────  Góc 0 độ
   ┌────────────┐
   │   1.5 ms   │
───┘            └───────────────────────────  Góc 90 độ
   ┌──────────────────┐
   │       2 ms       │
───┘                  └─────────────────────  Góc 180 độ
```

> [!NOTE] **Lưu ý dải xung của Servo:**
> Khoảng độ rộng xung ứng với góc quay khác nhau giữa các hãng. Một số servo SG90 dùng $0{,}5\text{ ms}$ đến $2{,}5\text{ ms}$ cho $0^\circ$ đến $180^\circ$. Nên kiểm tra servo thực tế và hiệu chỉnh hai hằng số `SERVO_MIN_US`, `SERVO_MAX_US` trong mã.

#### Chọn chân trên kit F4VE
PA6 và PA7 nối LED D1, D3 nên không dùng cho servo. Hai phương án chân tự do:

| Phương án | Chân | Timer, kênh | AF | Có cần bit MOE | Dùng ở |
|:---:|:---|:---|:---:|:---:|:---|
| **A** | PC7 (J3, chân 38) | TIM3_CH2 | AF2 | Không | Lab 08A |
| **B** | PA8 (J3, chân 35) | TIM1_CH1 | AF1 | Có (HAL tự bật) | Minh họa Timer nâng cao |

#### Tham số Timer
Mục tiêu: mỗi tick $= 1\ \mu\text{s}$ và $ARR = 19.999$ để chu kỳ $= 20.000\ \mu\text{s}$. Khi đó giá trị CCR bằng độ rộng xung tính bằng $\mu\text{s}$.

| Tham số | Phương án A: TIM3 (APB1, $84\text{ MHz}$) | Phương án B: TIM1 (APB2, $168\text{ MHz}$) |
|:---|:---:|:---:|
| $PSC$ | $83$ | $167$ |
| $ARR$ | $19.999$ | $19.999$ |
| $CCR = 1000$ | $0^\circ$ | $0^\circ$ |
| $CCR = 1500$ | $90^\circ$ | $90^\circ$ |
| $CCR = 2000$ | $180^\circ$ | $180^\circ$ |

> [!WARNING] **Lưu ý phần cứng:**
> 1. **Nguồn cho Servo:** SG90 khi quay hoặc bị kẹt có thể tiêu thụ dòng từ vài trăm mA đến khoảng $1\text{ A}$. Cấp nguồn $5\text{ V}$ ngoài riêng cho servo, không lấy từ chân $3.3\text{ V}$ của kit. Trên kit F4VE, các chân 5V ở header nối trực tiếp với chân 5 V của cổng USB và không có mạch bảo vệ. Không nối nguồn ngoài vào các chân 5V của kit khi kit đang cấp nguồn bằng USB.
> 2. **Nối chung GND:** Nối GND của nguồn ngoài với GND của kit để có chung mức tham chiếu.
> 3. **Phương án B (TIM1):** Khi lập trình bằng thanh ghi phải đặt `TIM1->BDTR |= TIM_BDTR_MOE;`. Khi dùng HAL, `HAL_TIM_PWM_Start()` đã bật MOE.

**Ví dụ thực tế 8.4: Điều khiển servo từ $0^\circ$ đến $180^\circ$ (phương án A: TIM3_CH2, PC7):**

```c
#define SERVO_MIN_US   1000U // Độ rộng xung ứng với 0 độ (us)
#define SERVO_MAX_US   2000U // Độ rộng xung ứng với 180 độ (us)

/* Khởi động TIM3 kênh 2 phát PWM 50 Hz (PSC = 83, ARR = 19999) */
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_2);

/**
 * @brief  Đặt góc quay Servo (0 đến 180 độ)
 */
void Servo_SetAngle(uint8_t angle) {
    if (angle > 180U) angle = 180U;

    /* Nội suy tuyến tính theo độ rộng xung */
    uint32_t pulse_us = SERVO_MIN_US + ((uint32_t)angle * (SERVO_MAX_US - SERVO_MIN_US)) / 180U;

    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, pulse_us);
}
```

Với phương án B, thay `htim3` bằng `htim1`, kênh `TIM_CHANNEL_1`, đặt $PSC = 167$ và cấu hình PA8 ở `GPIO_AF1_TIM1`.

**Kết quả quan sát:**
Cần servo quay đến góc truyền vào hàm `Servo_SetAngle()`. Trên Oscilloscope, chu kỳ xung ổn định $20\text{ ms}$ ($50\text{ Hz}$), độ rộng xung mức cao thay đổi từ $1{,}0\text{ ms}$ đến $2{,}0\text{ ms}$.

---

### 8.6.5 Điều tốc và đảo chiều động cơ DC qua cầu H

PWM điều chỉnh điện áp trung bình đặt lên cuộn dây động cơ, từ đó điều chỉnh tốc độ quay:
$$V_{\text{motor}} = V_{\text{nguồn}} \times \text{Duty Cycle}$$

Mạch cầu H (như L298N hay L9110S) sử dụng 2 chân logic chọn chiều (`IN1`, `IN2`) và 1 chân băm xung điều tốc (`ENA`):
- **Quay thuận:** `IN1 = HIGH`, `IN2 = LOW`, `ENA = PWM` (Duty biến thiên $0 - 100\%$).
- **Quay nghịch:** `IN1 = LOW`, `IN2 = HIGH`, `ENA = PWM`.
- **Hãm phanh:** `IN1 = HIGH`, `IN2 = HIGH` (hoặc `LOW`/`LOW`), `ENA = HIGH`.
- **Thả trôi (Dừng):** `ENA = 0` (Duty = $0\%$).

#### Sơ đồ nối chân trên kit F4VE
- Chân PWM điều tốc (ENA): PA8 (`TIM1_CH1`, AF1, header J3).
- Chân chọn chiều: PC0 nối IN1 và PC1 nối IN2 (header J2).
- Các chân này không nối thiết bị nào trên kit. Không dùng PE9, PD0, PD1 vì chúng là chân dữ liệu FSMC của màn hình TFT.

**Tham số Timer:** TIM1 ($168\text{ MHz}$), $PSC = 7$, $ARR = 999$ cho:
$$f_{\text{PWM}} = \frac{168.000.000}{8 \times 1000} = 21\text{ kHz}$$
Với module cầu H chuyển mạch chậm (ví dụ L298N) có thể tăng $PSC$ để dùng tần số thấp hơn.

> [!CAUTION] **Lưu ý an toàn phần cứng và nguồn công suất động cơ:**
> 1. **Nguồn động cơ riêng:** Động cơ DC tiêu thụ dòng lớn ($0{,}5\text{ A}$ đến $2\text{ A}$) và sinh sức điện động ngược (Back-EMF). Cấp nguồn ngoài riêng ($5\text{ V}$ đến $12\text{ V}$) cho module cầu H, không lấy từ kit STM32.
> 2. **Nối chung GND:** Bắt buộc phải nối chân GND của bộ nguồn ngoài và GND của module cầu H về chân GND của kit STM32. Nếu thiếu đường GND chung, tín hiệu logic PWM và tín hiệu điều khiển chiều sẽ không có điện thế tham chiếu 0V, khiến mạch cầu H nhận sai hoặc hoạt động chập chờn.

**Ví dụ thực tế 8.5: Điều tốc và đảo chiều động cơ DC qua cầu H:**

```c
/**
 * @brief  Điều khiển động cơ DC qua cầu H L298N
 * @param  direction: 1 (Thuận), 2 (Nghịch), 0 (Dừng)
 * @param  speed_percent: Tốc độ từ 0 đến 100%
 */
void Motor_SetSpeed(uint8_t direction, uint8_t speed_percent) {
    if (speed_percent > 100) speed_percent = 100;

    /* Quy đổi % sang dải Compare: TIM1 với ARR = 999 (ARR + 1 = 1000) */
    uint32_t pulse = ((uint32_t)speed_percent * 1000U) / 100U; // 100% -> CCR = 1000: duty 100%

    if (direction == 1) { // Quay thuận
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0, GPIO_PIN_SET);   // IN1 = 1
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_1, GPIO_PIN_RESET); // IN2 = 0
    } else if (direction == 2) { // Quay nghịch
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0, GPIO_PIN_RESET); // IN1 = 0
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_1, GPIO_PIN_SET);   // IN2 = 1
    } else { // Dừng quay
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_1, GPIO_PIN_RESET);
        pulse = 0;
    }

    /* PWM điều tốc tại chân ENA (PA8 - TIM1_CH1) */
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, pulse);
}
```

**Kết quả quan sát:**
Động cơ khởi động êm, tốc độ tăng giảm theo `speed_percent`. Khi đổi chiều giữa 1 và 2, hai chân PC0, PC1 đổi trạng thái và động cơ đảo chiều quay. Nên giảm tốc về 0 trước khi đổi chiều để tránh dòng đỉnh lớn.

---

### 8.6.6 Điều khiển còi buzzer phát nốt nhạc

Với còi thụ động (Passive Buzzer), tần số PWM quyết định cao độ nốt nhạc, còn duty cố định:
- **Phân biệt Active Buzzer và Passive Buzzer:**
  - *Active Buzzer (còi chủ động):* Có sẵn mạch dao động bên trong. Cấp điện áp DC là còi kêu ở một tần số cố định. Không đổi được nốt nhạc bằng PWM.
  - *Passive Buzzer (còi thụ động):* Không có mạch dao động. Phải đưa xung sóng vuông vào thì màng loa mới rung và phát âm.
- **Tần số PWM ($f_{\text{PWM}}$):** Quyết định **Cao độ nốt nhạc** (Pitch).
- **Hệ số đầy (Duty Cycle):** Cố định $50\%$ để tạo sóng vuông đối xứng.

#### Kết nối chân trên kit F4VE
- Dùng chân PB9 (`TIM4_CH4`, AF2, header J3) nối vào chân tín hiệu của module Passive Buzzer. Không dùng PB8 vì PB8 nối chân IRQ của header nRF24L01.
- Cấp nguồn $3.3\text{ V} / 5\text{ V}$ cho module và nối chung chân GND với kit STM32.

**Ví dụ cao độ nốt nhạc tiêu chuẩn:** Nốt La chuẩn $A4 = 440\text{ Hz}$, nốt Đô $C5 = 523\text{ Hz}$, nốt Rê $D5 = 587\text{ Hz}$, nốt Mi $E5 = 659\text{ Hz}$.

Để thay đổi tần số (cao độ) nốt nhạc, chương trình cập nhật giá trị thanh ghi tự nạp `TIMx_ARR`:
$$ARR = \frac{f_{\text{CNT}}}{f_{\text{tone}}} - 1 = \frac{1.000.000\text{ Hz}}{f_{\text{tone}}} - 1$$

**Ví dụ thực tế 8.6: Phát nốt nhạc trên Passive Buzzer (TIM4_CH4, PB9):**

```c
/**
 * @brief  Phát một tần số âm thanh trên Passive Buzzer
 * @param  freq_hz: Tần số nốt nhạc (Hz), truyền 0 để tắt âm
 * @note   TIM4: PSC = 83 (đếm 1 MHz)
 */
void Buzzer_PlayTone(uint32_t freq_hz) {
    if (freq_hz == 0) {
        __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_4, 0); // Duty 0%: tắt âm
        return;
    }

    uint32_t arr_val = (1000000U / freq_hz) - 1U;

    __HAL_TIM_SET_AUTORELOAD(&htim4, arr_val);
    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_4, arr_val / 2U); // Duty 50%
    __HAL_TIM_SET_COUNTER(&htim4, 0); // Tránh trường hợp CNT lớn hơn ARR mới
}
```

**Kết quả quan sát:**
Còi phát âm với cao độ thay đổi theo tần số truyền vào. Khi truyền `freq_hz = 0`, duty bằng $0\%$ và còi im lặng.

---

## 8.7 Bài thực hành

> [!NOTE]
> Xem [Lab 08A: Phát xung PWM điều khiển LED và servo SG90](../Thuc_Hanh/Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md) để thực hành PWM điều khiển độ sáng LED D1 và góc quay servo SG90 (xung $50\text{ Hz}$).

---

## 8.8 Tổng kết và lỗi thường gặp

### 8.8.1 Tóm tắt chương

1. **Công thức PWM căn cạnh:**
   - Tần số: $f_{\text{PWM}} = \dfrac{F_{\text{TIMCLK}}}{(PSC + 1)(ARR + 1)}$.
   - Hệ số đầy: $\text{Duty} = \dfrac{CCR}{ARR + 1} \times 100\%$. Duty đạt $100\%$ khi $CCR \ge ARR + 1$.
2. **Xung nhịp Timer:** Timer trên APB1 nhận $84\text{ MHz}$, Timer trên APB2 nhận $168\text{ MHz}$ (khi hệ số chia bus khác 1 nhờ mạch nhân đôi tần số Timer Clock Doubler).
3. **PWM Mode và cực tính:** Mode 1: $\text{CNT} < \text{CCR}$ tích cực. Cực tính `CCxP` chọn mức tích cực. LED sink (D1, D3) dùng `CCxP = 1` để CCR lớn thì LED sáng hơn.
4. **Preload:** Bật `OCxPE` và `ARPE`; ghi bit `UG` trước khi chạy để nạp thanh ghi Shadow, chống hiện tượng xung gai méo dạng (glitch).
5. **PWM căn giữa:** $f_{\text{PWM}} = \dfrac{F_{\text{TIMCLK}}}{(PSC + 1) \times 2 \times ARR}$, $\text{duty} = \dfrac{CCR}{ARR}$.
6. **Bit MOE:** TIM1, TIM8 cần `MOE = 1` trong thanh ghi `BDTR`. Hàm `HAL_TIM_PWM_Start()` tự bật MOE.
7. **Độc lập kênh:** Các kênh cùng Timer dùng chung ARR nên cùng tần số, chỉ khác duty. Muốn hai tần số khác nhau phải dùng hai Timer.
8. **Chọn chân trên kit F4VE:** Ưu tiên LED D1 (PA6), D3 (PA7), nút WK_UP (PA0), K0 (PE4), K1 (PE3) có sẵn; tránh chân đã nối Flash (PB0), TFT (FSMC, PB1), thẻ SD, nRF24L01.

### 8.8.2 Lỗi thường gặp

*Bảng 8.8 – Các lỗi thường gặp khi lập trình PWM và cách khắc phục.*

| Hiện tượng | Nguyên nhân | Cách khắc phục |
|:---|:---|:---|
| **Không có xung trên chân PWM** | Chưa gọi `HAL_TIM_PWM_Start()`; chưa cấp clock; sai mã AF; TIM1/TIM8 bị Break hoặc chưa bật MOE. | Kiểm tra `MspInit`, mã AF (ví dụ PA6 là AF2 cho TIM3), tín hiệu BKIN và bật MOE (`TIM1->BDTR \|= TIM_BDTR_MOE;`). |
| **Tần số đo được lệch gấp đôi** | Dùng $42\text{ MHz}$ thay cho $84\text{ MHz}$ khi tính PSC, ARR. | Dùng $F_ {\text{TIMCLK}} = 84\text{ MHz}$ (APB1) hoặc $168\text{ MHz}$ (APB2) do mạch Timer Clock Doubler. |
| **Xung méo khi đổi duty** | `OCxPE = 0`, giá trị CCR mới có hiệu lực ngay giữa chu kỳ khi CNT đã vượt quá CCR mới. | Bật `OCxPE` (HAL bật sẵn trong `ConfigChannel`). |
| **Duty không đạt $100\%$** | Giới hạn CCR tối đa bằng ARR. | Cho phép $CCR = ARR + 1$. |
| **Servo rung hoặc nóng** | Chu kỳ khác $20\text{ ms}$; độ rộng xung ngoài khoảng của servo; nguồn $5\text{ V}$ sụt áp. | Đặt $f = 50\text{ Hz}$, giới hạn độ rộng xung ($1000 - 2000\ \mu\text{s}$), dùng nguồn riêng, nối chung GND. |
| **LED sáng mạnh khi duty $0\%$, tắt khi duty $100\%$** | Quên cực tính của LED sink trên kit F4VE. | Đặt `OCPolarity = TIM_OCPOLARITY_LOW`, hoặc đổi duty thành $ARR + 1 - CCR$. |
| **Động cơ phát tiếng rít** | $f_ {\text{PWM}}$ nằm trong dải nghe được của tai người ($20\text{ Hz} - 20\text{ kHz}$). | Dùng $f_ {\text{PWM}} \ge 20\text{ kHz}$ nếu mạch cầu H cho phép. |
| **Chân PWM tác động đến thiết bị khác trên kit** | Dùng chân đã nối Flash, TFT, SD, nRF24L01. | Chọn chân theo Bảng 8.7 (tránh PB0, PB8, các chân FSMC). |

---

## 8.9 Câu hỏi ôn tập và bài tập

### A. Câu hỏi trắc nghiệm

**Câu 1.** Trong PWM Mode 1, cực tính `CCxP = 0`, $ARR = 999$, $CCR = 250$. Tại thời điểm $\text{CNT} = 600$, mức logic ngõ ra trên chân vi điều khiển là:  
A. HIGH  
B. LOW  
C. Hi-Z (Trở kháng cao)  
D. Không xác định  

**Câu 2.** Với cấu hình $ARR = 999$, giá trị nạp vào thanh ghi CCR nhỏ nhất để Duty Cycle đạt đúng $100\%$ (PWM Mode 1, đếm lên) là:  
A. 999  
B. 1000  
C. 500  
D. 0  

**Câu 3.** Bộ định thời TIM3 (nối bus APB1, clock $84\text{ MHz}$), cấu hình $PSC = 83$, $ARR = 19999$. Tần số phát xung PWM là:  
A. 1 kHz  
B. 50 Hz  
C. 100 Hz  
D. 20 Hz  

**Câu 4.** Chân PA6 khi dùng làm kênh phát xung `TIM3_CH1` cần chọn mã chức năng thay thế (Alternate Function) nào?  
A. AF1  
B. AF2  
C. AF3  
D. AF7  

**Câu 5.** Bit `OCxPE = 1` trong thanh ghi `TIMx_CCMRx` có tác dụng kỹ thuật gì?  
A. Giá trị CCRx mới ghi vào có hiệu lực ngay lập tức  
B. Giá trị CCRx mới chỉ chép sang thanh ghi Shadow khi xuất hiện sự kiện cập nhật (UEV)  
C. Cho phép sinh yêu cầu ngắt Capture/Compare  
D. Đảo cực tính ngõ ra  

**Câu 6.** Đèn LED D1 trên kit F4VE sáng khi chân PA6 ở mức thấp. Để giá trị nạp vào CCR càng lớn thì đèn LED càng sáng (PWM Mode 1), cần thiết lập:  
A. `OCPolarity = TIM_OCPOLARITY_HIGH`  
B. `OCPolarity = TIM_OCPOLARITY_LOW`  
C. Tắt bit CCxE  
D. Đặt MOE = 0  

**Câu 7.** Khi sử dụng thư viện HAL, sau khi gọi `HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1)` để xuất xung trên TIM1:  
A. Bắt buộc phải bật bit MOE bằng tay, nếu không sẽ không có xung ra chân  
B. Thư viện HAL đã tự động kích hoạt bit MOE cho TIM1  
C. Chỉ cần bật MOE khi OCPolarity là LOW  
D. Chỉ cần bật MOE khi phát xung kèm ngắt  

**Câu 8.** Cấu hình PWM căn giữa (Center-aligned), giá trị $ARR = 1000$, tần số nhịp đếm $f_{\text{CNT}} = 1\text{ MHz}$. Tần số xung PWM ngõ ra là:  
A. 1 kHz  
B. 500 Hz  
C. 2 kHz  
D. 250 Hz  

---

### B. Câu hỏi lý thuyết

**Câu 9.** Phân tích sự khác biệt bản chất giữa chế độ So sánh ngõ ra (Output Compare) thuần túy và chế độ Điều chế độ rộng xung (PWM Generation) trên vi điều khiển STM32F4.  
**Câu 10.** Dùng ngoại vi TIM4 (bus APB1, $\text{SYSCLK} = 168\text{ MHz}$, APB1 Prescaler $= 4$). Hãy tính giá trị $PSC$ và $ARR$ để tạo tín hiệu PWM tần số $20\text{ kHz}$ với độ phân giải ít nhất $1000$ bước.  
**Câu 11.** Tại thời điểm $\text{CNT} = 100$, thanh ghi $CCR = 200$. Hãy xác định mức logic ngõ ra (HIGH hay LOW) của hai cấu hình sau:  
- Cấu hình (A): PWM Mode 1, `CCxP = 0` (Active High).  
- Cấu hình (B): PWM Mode 2, `CCxP = 1` (Active Low).  
**Câu 12.** Giải thích vai trò của thanh ghi đệm Preload đối với ARR và CCR. Nếu `OCxPE = 0` và thanh ghi CCR bị đổi giữa chu kỳ thì dạng sóng bị méo như thế nào?  
**Câu 13.** Vì sao khi lập trình bằng thanh ghi Bare-metal, với TIM1 và TIM8 chỉ đặt bit `CCxE = 1` là chưa đủ để chân xuất xung? Cần thực hiện thêm thao tác gì?  

---

### C. Bài tập tính toán

**Bài 1.** Tính giá trị $PSC$ và $ARR$ để TIM3 ($F_{\text{TIMCLK}} = 84\text{ MHz}$) xuất xung PWM tần số $1\text{ kHz}$ với độ phân giải đúng $1000$ bước ($0{,}1\%$ mỗi bước).  
**Bài 2.** Với $ARR = 999$, cần tạo xung có hệ số đầy $\text{Duty Cycle} = 30\%$ thì giá trị nạp vào thanh ghi $CCR$ bằng bao nhiêu?  
**Bài 3.** Đèn LED D1 trên kit F4VE mắc kiểu dòng hút (sáng khi chân ở mức thấp 0V). Muốn đèn sáng ở mức $80\%$ công suất, cần cấu hình cực tính `CCxP` và giá trị $CCR$ thế nào trong PWM Mode 1 ($ARR = 999$)?  
**Bài 4.** Động cơ Servo SG90 điều khiển bằng TIM3 ($F_{\text{TIMCLK}} = 84\text{ MHz}$). Hãy tính $PSC$, $ARR$ và $CCR$ để servo quay đến góc $45^\circ$ (xung $1000\ \mu\text{s}$ ứng với $0^\circ$, $2000\ \mu\text{s}$ ứng với $180^\circ$).  
**Bài 5.** Còi chíp thụ động (Passive Buzzer) phát nốt Mi ($E5 = 659\text{ Hz}$), tần số nhịp đếm $f_{\text{CNT}} = 1\text{ MHz}$. Tính giá trị $ARR$ và tần số thực tế còi phát ra.  
**Bài 6.** Module LED RGB loại Common Cathode nối vào TIM2 ($ARR = 999$). Hãy tính giá trị $CCR$ của ba kênh Đỏ, Lục, Lam để tạo màu cam có mã $(R, G, B) = (255, 128, 0)$ theo công thức quy đổi ở mục 8.6.3.  
**Bài 7.** Bộ định thời TIM1 ($F_{\text{TIMCLK}} = 168\text{ MHz}$) tạo xung PWM căn giữa tần số $20\text{ kHz}$, $PSC = 0$. Hãy tính $ARR$ và giá trị $CCR$ để đạt hệ số đầy $25\%$.  

---

### D. Bài tập lập trình

**Bài TK1.** Viết đoạn mã C sử dụng thư viện HAL điều khiển độ sáng LED D1 (PA6, `TIM3_CH1`) và LED D3 (PA7, `TIM3_CH2`): LED D1 sáng dần từ $0\%$ lên $100\%$ thì LED D3 đồng thời tối dần từ $100\%$ về $0\%$, sau đó lặp lại tuần hoàn.  
**Bài TK2.** Dùng hệ thống nút nhấn của kit F4VE để điều chỉnh độ sáng đèn LED D1:  
- Nút K1 (PE3): Tăng duty thêm $10\%$.  
- Nút K0 (PE4): Giảm duty đi $10\%$.  
- Nút WK_UP (PA0): Đặt duty về $50\%$.  
Biết hai nút K0, K1 tích cực mức thấp (cấu hình `GPIO_PULLUP`), nút WK_UP tích cực mức cao (cấu hình `GPIO_PULLDOWN`). Xử lý chống rung phím (debounce) phần mềm $20\text{ ms}$.  
**Bài TK3.** Dùng hai nút nhấn K1 (PE3) và K0 (PE4) điều khiển góc quay động cơ servo SG90 (chân PC7, `TIM3_CH2`):  
- Nhấn K1: Tăng góc quay thêm $10^\circ$ (tối đa $180^\circ$).  
- Nhấn K0: Giảm góc quay đi $10^\circ$ (tối thiểu $0^\circ$).  
- Nhấn WK_UP: Đưa servo về vị trí giữa $90^\circ$.  
**Bài TK4.** Dùng Passive Buzzer trên chân PB9 phát gam Đô trưởng gồm 8 nốt nhạc ($C5, D5, E5, F5, G5, A5, B5, C6$), thời lượng mỗi nốt $300\text{ ms}$. Mỗi lần nhấn nút K1 (PE3), hệ thống phát lại toàn bộ giai điệu một lần.  

*(Bài toán đọc biến trở qua ADC để điều khiển servo sẽ được thực hiện chi tiết tại Chương 10 sau khi học khối ADC).*

---

### 8.9.1 Đáp án và hướng dẫn giải chi tiết

#### Đáp án Phần A: Câu hỏi trắc nghiệm
1. **B** — Trong PWM Mode 1, khi $\text{CNT} \ge \text{CCR}$ ($600 \ge 250$), ngõ ra ở mức không tích cực. Vì cực tính `CCxP = 0` (Active High) nên mức không tích cực là mức **LOW** (0V).
2. **B** — Để đạt $100\%$ duty trong PWM Mode 1 đếm lên, ngõ ra phải duy trì mức tích cực trong toàn bộ chu kỳ, yêu cầu điều kiện $\text{CNT} < \text{CCR}$ luôn đúng với mọi $\text{CNT} \in [0, ARR]$. Do $\text{CNT}_{\max} = ARR = 999$, giá trị nhỏ nhất cần nạp là $CCR = ARR + 1 = 1000$.
3. **B** — $f_{\text{CNT}} = 84\text{ MHz} / (83 + 1) = 1\text{ MHz}$. Tần số PWM: $f_{\text{PWM}} = 1.000.000 / (19999 + 1) = 1.000.000 / 20.000 = 50\text{ Hz}$.
4. **B** — Theo Bảng Alternate Function Mapping trong Datasheet STM32F407, chân PA6 nối với ngoại vi `TIM3_CH1` thông qua mã **AF2**.
5. **B** — `OCxPE = 1` kích hoạt thanh ghi bóng Shadow cho CCRx. Mọi dữ liệu mới ghi vào thanh ghi Preload chỉ được cập nhật xuống bộ so sánh phần cứng khi có sự kiện UEV, loại bỏ hoàn toàn xung gãy (glitch).
6. **B** — Mạch LED D1 trên kit đấu kiểu Sink (Cathode nối chân chip, Anode nối 3.3V). Khi chân ở mức 0V thì LED sáng. Để CCR càng lớn thì thời gian ở mức 0V càng dài (LED càng sáng), cần định nghĩa mức 0V là mức tích cực $\rightarrow$ chọn `OCPolarity = TIM_OCPOLARITY_LOW` (`CC1P = 1`).
7. **B** — Thư viện HAL trong hàm `HAL_TIM_PWM_Start()` đã tự động kiểm tra nếu Timer là TIM1 hoặc TIM8 (Advanced Timer) thì tự động gọi lệnh bật bit MOE trong thanh ghi `BDTR`.
8. **B** — Chu kỳ PWM căn giữa gồm $2 \times ARR$ bước đếm: $f_{\text{PWM}} = f_{\text{CNT}} / (2 \times ARR) = 1.000.000 / (2 \times 1000) = 500\text{ Hz}$.

#### Lời giải chi tiết Phần B: Câu hỏi lý thuyết
- **Câu 9:**
  - *Output Compare (OC):* So sánh CNT với CCR, khi khớp giá trị thì lật trạng thái chân ngõ ra (Set, Clear hoặc Toggle) một lần tại mốc thời gian đó và sinh cờ báo `CCxIF`. Dùng để định thời điểm kích hoạt hoặc tạo trễ chính xác.
  - *PWM Generation:* Là chế độ so sánh liên tục suốt chu kỳ đếm, tạo ra chuỗi xung vuông lặp đi lặp lại tuần hoàn có chu kỳ cố định bởi ARR và thời gian tích cực điều khiển bởi CCR.
- **Câu 10:**
  - TIM4 nằm trên bus APB1. Vì APB1 Prescaler $= 4 > 1$, tần số cấp cho Timer được nhân đôi: $F_{\text{TIMCLK}} = 2 \times (168 / 4) = 84\text{ MHz}$.
  - Yêu cầu độ phân giải tối thiểu 1000 bước $\rightarrow ARR + 1 \ge 1000 \rightarrow ARR \ge 999$.
  - Công thức tần số: $f_{\text{PWM}} = \frac{F_{\text{TIMCLK}}}{(PSC + 1)(ARR + 1)} = 20.000\text{ Hz}$.
  - Suy ra: $(PSC + 1)(ARR + 1) = \frac{84.000.000}{20.000} = 4200$.
  - Để có độ phân giải đẹp và nguyên bước, chọn $ARR + 1 = 1050 \Rightarrow ARR = 1049$ (đạt 1050 bước $> 1000$). Khi đó: $PSC + 1 = 4200 / 1050 = 4 \Rightarrow PSC = 3$.
- **Câu 11:**
  - Tại $\text{CNT} = 100$, $CCR = 200 \Rightarrow \text{CNT} < \text{CCR}$.
  - *Cấu hình A (PWM Mode 1, CCxP = 0):* $\text{CNT} < \text{CCR} \rightarrow$ ngõ ra ở mức Tích cực. Vì `CCxP = 0` (Active High) nên mức tích cực là mức **HIGH (3.3V)**.
  - *Cấu hình B (PWM Mode 2, CCxP = 1):* $\text{CNT} < \text{CCR} \rightarrow$ ngõ ra ở mức Không tích cực. Vì `CCxP = 1` (Active Low) nên mức không tích cực là mức **HIGH (3.3V)**.
  - Cả hai cấu hình đều xuất mức HIGH (3.3V) trên chân vật lý tại thời điểm này.
- **Câu 12:**
  - Thanh ghi Preload đóng vai trò bộ đệm tạm giữ giá trị cấu hình mới. Khi có UEV (kết thúc chu kỳ đếm), giá trị này mới được chuyển đồng loạt vào thanh ghi Shadow để bộ so sánh sử dụng.
  - Nếu `OCxPE = 0`, giá trị mới ghi vào CCR sẽ tác động trực tiếp lên bộ so sánh ngay giữa chu kỳ. Nếu bộ đếm CNT tại thời điểm đó đã vượt qua giá trị CCR mới, bộ so sánh sẽ bỏ lỡ điểm chuyển trạng thái trong chu kỳ đó, khiến xung PWM bị kéo dài bất thường tới tận khi CNT tràn hết ARR, sinh ra xung méo hoặc xung gai (glitch) phá hỏng mạch công suất.
- **Câu 13:**
  - Trên TIM1 và TIM8 (Advanced-control timers), đường xuất tín hiệu từ lõi Timer ra chân vật lý phải đi qua mạch ngắt an toàn và bảo vệ công suất (Break & Dead-time circuitry).
  - Bit `MOE` (Main Output Enable trong thanh ghi `TIMx_BDTR`) đóng vai trò công tắc chính đóng cắt toàn bộ các ngõ ra. Khi reset, `MOE = 0`, toàn bộ ngõ ra bị ngắt (Hi-Z). Vì vậy bắt buộc phải ghi `TIMx->BDTR |= TIM_BDTR_MOE;` thì xung PWM mới xuất hiện trên chân chip.

#### Lời giải chi tiết Phần C: Bài tập tính toán
- **Bài 1:** TIM3 trên APB1 có $F_{\text{TIMCLK}} = 84\text{ MHz}$. Độ phân giải 1000 bước $\Rightarrow ARR + 1 = 1000 \Rightarrow ARR = 999$.
  $$PSC = \frac{F_{\text{TIMCLK}}}{f_{\text{PWM}} \times (ARR + 1)} - 1 = \frac{84.000.000}{1000 \times 1000} - 1 = 84 - 1 = 83$$
- **Bài 2:** $ARR = 999 \Rightarrow ARR + 1 = 1000$ bước.
  $$CCR = (ARR + 1) \times 30\% = 1000 \times 0.3 = 300$$
- **Bài 3:** Để $CCR$ tăng thì đèn LED D1 sáng hơn (tỷ lệ thuận), cấu hình cực tính `CC1P = 1` (`TIM_OCPOLARITY_LOW`). Khi đó mức 0V (mức LED sáng) là mức tích cực.
  $$CCR = (ARR + 1) \times 80\% = 1000 \times 0.8 = 800$$
- **Bài 4:** TIM3 ($84\text{ MHz}$): chọn $PSC = 83$ để nhịp đếm đạt $1\text{ MHz}$ ($1\text{ tick} = 1\ \mu\text{s}$).
  - Chu kỳ $20\text{ ms} = 20.000\ \mu\text{s} \Rightarrow ARR = 20.000 - 1 = 19.999$.
  - Góc $45^\circ$: nội suy tuyến tính độ rộng xung:
  $$T_{\text{on}} = 1000\ \mu\text{s} + \frac{45^\circ}{180^\circ} \times (2000 - 1000)\ \mu\text{s} = 1000 + 250 = 1250\ \mu\text{s}$$
  - Vậy nạp giá trị: $CCR = 1250$.
- **Bài 5:** Với $f_{\text{CNT}} = 1\text{ MHz} = 1.000.000\text{ Hz}$ và $f_{\text{tone}} = 659\text{ Hz}$:
  $$ARR = \text{round}\left(\frac{1.000.000}{659}\right) - 1 = 1517 - 1 = 1516$$
  Tần số thực tế phát ra:
  $$f_{\text{thực}} = \frac{1.000.000}{1516 + 1} = \frac{1.000.000}{1517} \approx 659{,}19\text{ Hz}$$
  (Độ lệch tần số chưa tới $0{,}03\%$, tai người hoàn toàn không nhận biết được).
- **Bài 6:** $ARR = 999$, quy đổi từ thang 255 sang thang 1000 bước:
  - Kênh Đỏ: $CCR2 = (255 \times 1000) / 255 = 1000$ (Duty $100\%$).
  - Kênh Lục: $CCR3 = (128 \times 1000) / 255 \approx 502$ (Duty $\approx 50{,}2\%$).
  - Kênh Lam: $CCR4 = (0 \times 1000) / 255 = 0$ (Duty $0\%$).
- **Bài 7:** Với TIM1 ($168\text{ MHz}$), PWM căn giữa $20\text{ kHz}$, $PSC = 0$:
  $$ARR = \frac{F_{\text{TIMCLK}}}{(PSC + 1) \times 2 \times f_{\text{PWM}}} = \frac{168.000.000}{1 \times 2 \times 20.000} = 4200$$
  - Với PWM căn giữa, $\text{Duty} = CCR / ARR \Rightarrow CCR = ARR \times 25\% = 4200 \times 0{,}25 = 1050$.

#### Lời giải chi tiết Phần D: Bài tập lập trình

**Bài TK1: Điều khiển hai LED D1 và D3 sáng chéo nhau**

```c
/* Khởi động 2 kênh PWM trên TIM3 (đều cấu hình TIM_OCPOLARITY_LOW) */
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1); // D1 (PA6)
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_2); // D3 (PA7)

while (1) {
    /* D1 sáng dần từ 0 lên 1000, D3 đồng thời tối dần từ 1000 về 0 */
    for (uint16_t step = 0; step <= 1000; step += 20) {
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, step);
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, 1000 - step);
        HAL_Delay(20);
    }
    /* Đảo ngược chiều sáng */
    for (uint16_t step = 0; step <= 1000; step += 20) {
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, 1000 - step);
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, step);
        HAL_Delay(20);
    }
}
```

**Bài TK2: Điều chỉnh độ sáng LED bằng 3 nút nhấn có chống rung**

```c
uint16_t current_duty = 500; // Duty khởi điểm 50%
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, current_duty);

while (1) {
    // 1. Nút K1 (PE3, Active-Low): Tăng 10%
    if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
        HAL_Delay(20); // Chống rung phím
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
            if (current_duty <= 900) current_duty += 100;
            else current_duty = 1000;
            __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, current_duty);
            while (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET); // Chờ nhả phím
        }
    }
    // 2. Nút K0 (PE4, Active-Low): Giảm 10%
    if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) {
        HAL_Delay(20);
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) {
            if (current_duty >= 100) current_duty -= 100;
            else current_duty = 0;
            __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, current_duty);
            while (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET);
        }
    }
    // 3. Nút WK_UP (PA0, Active-High): Đặt về 50%
    if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
        HAL_Delay(20);
        if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
            current_duty = 500;
            __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, current_duty);
            while (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET);
        }
    }
}
```

**Bài TK3: Điều khiển góc Servo SG90 bằng nút nhấn**

```c
uint8_t current_angle = 90;
Servo_SetAngle(current_angle); // Khởi điểm ở vị trí 90 độ

while (1) {
    // K1: Tăng 10 độ
    if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
        HAL_Delay(20);
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
            if (current_angle <= 170) current_angle += 10;
            Servo_SetAngle(current_angle);
            while (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET);
        }
    }
    // K0: Giảm 10 độ
    if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) {
        HAL_Delay(20);
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) {
            if (current_angle >= 10) current_angle -= 10;
            Servo_SetAngle(current_angle);
            while (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET);
        }
    }
    // WK_UP: Về 90 độ
    if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
        HAL_Delay(20);
        if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
            current_angle = 90;
            Servo_SetAngle(current_angle);
            while (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET);
        }
    }
}
```

**Bài TK4: Phát gam âm nhạc Đô trưởng bằng Passive Buzzer**

```c
const uint32_t scale_notes[8] = {
    523, // C5
    587, // D5
    659, // E5
    698, // F5
    784, // G5
    880, // A5
    988, // B5
    1047 // C6
};

HAL_TIM_PWM_Start(&htim4, TIM_CHANNEL_4);

while (1) {
    // Kiểm tra nút K1 (PE3) được nhấn
    if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
        HAL_Delay(20);
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
            // Phát tuần tự 8 nốt nhạc
            for (uint8_t i = 0; i < 8; i++) {
                Buzzer_PlayTone(scale_notes[i]);
                HAL_Delay(300); // Ngân mỗi nốt 300 ms
                Buzzer_PlayTone(0);
                HAL_Delay(20);  // Ngắt quãng nhỏ giữa 2 nốt
            }
            while (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET);
        }
    }
}
```

---

## 8.10 Tài liệu tham khảo

1. **STMicroelectronics RM0090 Reference Manual:**
   - *Section 17.3.10: PWM mode (Advanced-control timers TIM1 and TIM8).*
   - *Section 17.4.18: TIM1/TIM8 break and dead-time register (`TIMx_BDTR`, bit `MOE`).*
   - *Section 18.3.10: PWM mode (General-purpose timers TIM2 to TIM5).*
   - *Capture/compare mode register (`TIMx_CCMR1`/`TIMx_CCMR2`, trường `OCxM`, bit `OCxPE`).*
   - *Capture/compare enable register (`TIMx_CCER`, bit `CCxE`, `CCxP`).*
2. **STMicroelectronics STM32F407xx Datasheet:**
   - *Table 9: Alternate function mapping (TIM1, TIM2, TIM3, TIM4 trên các chân GPIO).*
3. **STMicroelectronics UM1725 User Manual:**
   - *TIM Firmware driver, các hàm `HAL_TIM_PWM_*` và macro `__HAL_TIM_*`.*
4. **Tài liệu phần cứng Kit STM32 F4VE V2.0 (STM32F407VET6):**
   - *Mạch LED D1 (PA6) và LED D3 (PA7) đấu kiểu Sink Active-Low.*
   - *Nút WK_UP (PA0, tích cực mức cao), K0 (PE4), K1 (PE3) (tích cực mức thấp).*
   - *Sơ đồ chân các ngoại vi onboard: Flash W25Q16 (PB0, PB3 đến PB5), nền TFT (PB1), bus FSMC của TFT, thẻ SD, header nRF24L01.*

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> Xem [Lab 08A: Phát xung PWM điều khiển Fade LED và góc quay Servo SG90](../Thuc_Hanh/Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md) để thực hành toàn bộ quy trình thiết kế xung PWM $1\text{ kHz}$ và $50\text{ Hz}$ từ Bare-metal CMSIS đến thư viện HAL, kiểm thử góc quay Servo và đo kiểm dạng sóng trên máy hiện sóng Oscilloscope.

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_08 #pwm #timer #capture_compare #fade_led #servo #motor_control

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 9: Khối Input Capture và Output Compare →](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md)
