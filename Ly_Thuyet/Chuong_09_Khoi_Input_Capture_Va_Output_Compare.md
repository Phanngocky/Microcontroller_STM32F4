> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 8: Điều chế độ rộng xung (PWM) và Ứng dụng](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 10: Bộ chuyển đổi tương tự - số (ADC) và DAC →](Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md)

---

# Chương 9: Khối Input Capture và Output Compare


> [!NOTE]
> **Tóm tắt nội dung chương:**
> - Khối Capture/Compare (CCU) hai chiều: thanh ghi `TIMx_CCRx` làm mốc so sánh (Output Compare) hoặc chốt thời điểm (Input Capture).
> - Tám chế độ ngõ ra `OCxM`, trong đó PWM Mode 1 và Mode 2 đã học ở Chương 8; tạo xung vuông 50% bằng OC Toggle; One-Pulse Mode (OPM).
> - Input Capture: bốn tầng xử lý ngõ vào (bộ lọc số, chọn sườn, bộ chia, chốt dữ liệu); đo chu kỳ, tần số và độ rộng xung; sai số và phạm vi đo.
> - PWM Input Mode đo đồng thời chu kỳ và độ rộng xung bằng phần cứng; Encoder Interface Mode đo vị trí và vận tốc.
> - Lập trình bằng thanh ghi CMSIS và bằng HAL; bốn bài ứng dụng trên kit F4VE: đo tần số và duty, đo khoảng cách HC-SR04, đọc encoder, phát hai tần số bằng OC Toggle.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, người học có thể:
> 1. Phân biệt hai chức năng của một kênh Timer: phát xung đúng thời điểm (Output Compare) và ghi lại thời điểm có xung (Input Capture).
> 2. Tạo xung vuông 50% và nhiều tần số độc lập bằng OC Toggle.
> 3. Đo tần số và độ rộng xung bằng Input Capture, xử lý được khi bộ đếm tràn.
> 4. Dùng các hàm API và macro HAL cho Input Capture, Output Compare, PWM Input và Encoder; nhận biết các lỗi thường gặp.
> 5. Dùng PWM Input Mode để đo tần số và duty bằng phần cứng.
> 6. Đọc encoder bằng Encoder Mode, tính được góc và tốc độ quay.
> 7. Đo khoảng cách bằng cảm biến HC-SR04 và xác định nguyên nhân khi không có ngắt Capture.

> [!NOTE] **Kiến thức cần có**
> - Chương 1: Bản đồ bộ nhớ ngoại vi và các bus APB1 ($42\text{ MHz}$ / Timer $84\text{ MHz}$), APB2 ($84\text{ MHz}$ / Timer $168\text{ MHz}$).
> - Chương 4: Cấu hình chân GPIO chức năng thay thế Alternate Function (AF).
> - Chương 6: Bộ quản lý ngắt NVIC và quy trình phục vụ ngắt ngõ vào/ngõ ra.
> - Chương 7: Khối cơ sở thời gian Time-Base Unit (CNT, PSC, ARR, sự kiện UEV) và bộ lọc số ngõ vào (mục 7.8.3).
> - Chương 8: Khái niệm về xung PWM và thanh ghi so sánh CCR.

---

## 9.1 Tổng quan: một kênh, hai việc

Mỗi kênh Capture/Compare của bộ định thời đảm nhiệm hai chức năng đối ngẫu: Chức năng thứ nhất là phát tín hiệu điều khiển ra chân ngoại vi tại các mốc thời gian chính xác định trước (chế độ So sánh ngõ ra - Output Compare). Chức năng thứ hai là giám sát chân ngoại vi và ghi nhận chính xác thời điểm xuất hiện sườn xung tín hiệu (chế độ Bắt giữ ngõ vào - Input Capture). Cả hai chế độ đều vận hành trên cùng bộ đếm số `TIMx_CNT` và thanh ghi dữ liệu `TIMx_CCRx`; điểm khác biệt nằm ở chiều chuyển giao dữ liệu: trong chế độ Output Compare, phần mềm ghi giá trị mốc so sánh vào CCRx; trong chế độ Input Capture, phần cứng tự động chép giá trị tức thời của bộ đếm vào CCRx và phần mềm thực hiện đọc dữ liệu ra.

### 9.1.1 Bảng so sánh đặc tính kỹ thuật 4 chế độ hoạt động của Timer

| Tiêu chí so sánh | Định thời cơ sở (Time-Base) | So sánh ngõ ra (Output Compare) | Băm xung (PWM Generation) | Bắt giữ ngõ vào (Input Capture) |
|:---|:---|:---|:---|:---|
| **Hướng dòng tín hiệu** | Nội bộ (Không xuất/nhập) | Đầu ra (CPU $\rightarrow$ Chân I/O) | Đầu ra (CPU $\rightarrow$ Chân I/O) | Đầu vào (Chân I/O $\rightarrow$ CPU) |
| **Vai trò thanh ghi CCRx** | Không sử dụng | Chứa ngưỡng so sánh thời gian | Chứa thời điểm lật trạng thái Duty | Chứa mốc thời gian (Timestamp) phần cứng vừa chụp |
| **Thao tác CPU với CCRx** | Không can thiệp | Ghi (Write) mốc so sánh | Ghi (Write) độ rộng xung | Đọc (Read) mốc chụp (phần mềm chỉ đọc dữ liệu do phần cứng tự động chốt ghi) |
| **Tính chất hoạt động** | Tăng/giảm đếm tuần tự | Kích hoạt hành vi tại mốc $CNT = CCR$ | Tuần hoàn liên tục theo chu kỳ $ARR$ | Lưu vết tức thời khi gặp sườn xung ngoại vi |
| **Tải xử lý của CPU** | Trung bình (ngắt tràn UEV) | Rất thấp (phần cứng tự lái chân I/O) | Bằng 0 (phần cứng chạy tự động hoàn toàn) | Rất thấp (chỉ đọc kết quả khi có ngắt bắt sườn) |
| **Ứng dụng tiêu biểu** | Delay, System Tick, ngắt 1s | Xung nhịp Toggle, phát trễ phần cứng | Điều tốc động cơ, dimmer LED, Servo | Đo tần số xung, đo siêu âm, đọc Encoder |

### 9.1.2 Vai trò kép của thanh ghi TIMx_CCRx (Capture/Compare Register)

Mỗi kênh Capture/Compare đều tích hợp một thanh ghi dữ liệu chuyên dụng ký hiệu là `TIMx_CCRx` (với $x \in \{1, 2, 3, 4\}$ tương ứng Kênh 1 đến Kênh 4). Điểm đặc biệt trong thiết kế của STMicroelectronics là chỉ có duy nhất một địa chỉ vùng nhớ vật lý cho CCRx trên mỗi kênh, nhưng chức năng của nó đảo chiều hoàn toàn dựa vào cấu hình của các bit `CCxS[1:0]` trong thanh ghi `TIMx_CCMRx`:

```text
1. KHI CẤU HÌNH Ở CHẾ ĐỘ XUẤT (OUTPUT COMPARE / PWM - CCxS = 00):
   CPU ──► [Thao tác GHI] ──► TIMx_CCRx ──► Digital Comparator ◄── TIMx_CNT
                                                   │
                                            (Khi CNT == CCRx)
                                                   ▼
                                         Lật trạng thái chân I/O

2. KHI CẤU HÌNH Ở CHẾ ĐỘ NHẬN (INPUT CAPTURE - CCxS != 00):
   Chân I/O ──► Edge Detector ──► [Phần cứng chép tự động]
                                             │
                                TIMx_CNT ─┘──► TIMx_CCRx ──► [Thao tác ĐỌC] ──► CPU
```

- **Trong chế độ Output Compare / PWM (`CCxS = 00`):** CCRx hoạt động như một thanh ghi tham chiếu đích (Comparator Target Register). Phần mềm nạp giá trị mốc thời gian cần lật chân vào CCRx. Bộ so sánh số học phần cứng liên tục đối chiếu `TIMx_CNT` với CCRx để kích hoạt tín hiệu logic ra ngoài chân chip.
- **Trong chế độ Input Capture (`CCxS = 01, 10, 11`):** CCRx hoạt động như một thanh ghi đệm chốt dữ liệu (Capture Buffer Register). Phần mềm chỉ thực hiện thao tác đọc CCRx do phần cứng tự động chốt ghi dữ liệu. Khi phát hiện sườn xung hợp lệ trên chân I/O, mạch logic phần cứng lập tức chốt giữ giá trị hiện tại của bộ đếm `TIMx_CNT` và chép tự động vào CCRx trong đúng $1$ chu kỳ clock, đồng thời bật cờ ngắt `CCxIF`. CPU chỉ việc đọc giá trị này ra RAM để tính toán.

<div align="center">

![fig_159_cc_input_stage.png](assets/ch09/fig_159_cc_input_stage.png)

*Hình 9.1 – Sơ đồ tầng tiền xử lý ngõ vào Kênh 1 của khối Capture/Compare [RM0090, Figure 159].*

</div>

<div align="center">

![fig_160_cc_main_circuit.png](assets/ch09/fig_160_cc_main_circuit.png)

*Hình 9.2 – Sơ đồ mạch chính Kênh 1 của khối Capture/Compare với bộ so sánh và thanh ghi đệm CCR1 [RM0090, Figure 160].*

</div>

#### Nguyên lý hoạt động và chức năng các khối bên trong kênh Capture/Compare:

Dựa trên sơ đồ kiến trúc chuẩn trong tài liệu kỹ thuật Reference Manual RM0090 (Hình 9.1 và Hình 9.2), kênh Capture/Compare tích hợp hai tầng mạch chức năng phối hợp chặt chẽ:

**Tầng tiền xử lý tín hiệu ngõ vào (Input Stage - Hình 9.1):**
- **Chân ngõ vào vật lý TI1 (Timer Input 1):** Tiếp nhận tín hiệu điện áp từ chân GPIO tương ứng ở chế độ chức năng thay thế (Alternate Function).
- **Bộ lọc số (Digital Filter, `IC1F[3:0]` trong `TIMx_CCMR1`):** Lấy mẫu tín hiệu ở tần số $f_{\text{SAMPLING}}$ (lấy từ xung nhịp $f_{\text{DTS}}$ hoặc xung nhịp nội bộ `CK_INT`). Mức logic mới chỉ được công nhận khi giữ nguyên qua $N$ lần lấy mẫu liên tiếp. Bộ lọc loại các gai nhiễu rất hẹp (cỡ micro giây). Bảng giá trị đầy đủ ở mục 7.8.3 (Chương 7).
- **Mạch chọn cực tính và phát hiện sườn (Polarity Selection):** Điều khiển bởi bit `CC1P` (và `CC1NP`). Cho phép cấu hình bắt sườn lên (Rising Edge khi CC1P = 0), bắt sườn xuống (Falling Edge khi CC1P = 1), hoặc bắt cả hai sườn (Both Edges phục vụ các giao thức một dây).
- **Bộ chia tần số bắt giữ (Input Prescaler):** Cấu hình qua `IC1PSC[1:0]`, cho phép chia tần số sườn kích (bắt mỗi sườn, chia 2, chia 4 hoặc chia 8 sườn) nhằm giảm tần số ngắt cho CPU khi đo tín hiệu tần số cao.
- **Bộ chọn ngõ vào (Input Mapping Multiplexer):** Điều khiển bởi trường `CC1S[1:0]`. Kênh 1 nhận tín hiệu từ chân của nó (TI1FP1 khi CC1S = 01b) hoặc từ chân của kênh 2 (TI2FP1 khi CC1S = 10b). Đây là cơ sở phần cứng của chế độ PWM Input Mode.

**Mạch chính kênh Capture/Compare (Main Circuit - Hình 9.2):**
- **Thanh ghi dữ liệu `TIMx_CCR1` (Preload và Shadow):** Trong chế độ Output Compare, thanh ghi Preload nhận giá trị so sánh từ CPU/DMA; khi có bit `OC1PE = 1`, giá trị được nạp vào thanh ghi Shadow tại sự kiện UEV.
- **Trong chế độ Input Capture:** Giá trị tức thời của bộ đếm `TIMx_CNT` được chốt (latched) vào thanh ghi `TIMx_CCR1` ngay khi có sườn xung hợp lệ.
- **Mạch so sánh số học (Digital Comparator):** Liên tục đối chiếu theo thời gian thực giá trị đếm tức thời `TIMx_CNT` với giá trị mốc trong `TIMx_CCR1` Shadow để điều khiển trạng thái ngõ ra (Set, Clear, Toggle, hoặc PWM).
- **Mạch điều khiển cờ trạng thái và ngắt/DMA:** Khi có sự kiện bắt giữ sườn xung hoặc so sánh trùng khớp, phần cứng tự động thiết lập cờ `CC1IF` lên mức 1 trong thanh ghi `TIMx_SR`. Nếu cờ `CC1IF` đã ở mức 1 mà tiếp tục có một sườn xung mới xuất hiện trước khi phần mềm kịp đọc, phần cứng sẽ bật cờ báo tràn dữ liệu bắt giữ `CC1OF` (Overcapture Flag) để cảnh báo mất dữ liệu.

---

## 9.2 Chế độ So sánh ngõ ra (Output Compare - OC)

Mục này trình bày nguyên lý và phương pháp vận hành của Timer ở chế độ Output Compare để điều khiển mức logic chân ngoại vi đúng theo từng nhịp đếm.

### 9.2.1 Nguyên lý vận hành của bộ so sánh số học (Digital Comparator)

Trong chế độ Output Compare, bộ đếm `TIMx_CNT` tăng dần theo nhịp đếm của Timer. Mạch so sánh số học liên tục thực hiện phép đối chiếu bit để xác định điều kiện so khớp (Compare Match):

$$\mathrm{TIMx\_CNT} = \mathrm{TIMx\_CCRx}$$

Khi điều kiện khớp xảy ra (Compare Match Event):
1. Tín hiệu nội bộ `OCxREF` (Output Compare Reference) thay đổi trạng thái logic theo chế độ đã chọn.
2. Tín hiệu `OCxREF` được đưa qua khối Output Control để điều khiển chân vật lý `TIMx_CHx`.
3. Cờ trạng thái `CCxIF` (Capture/Compare x Interrupt Flag) trong thanh ghi `TIMx_SR` tự động được kéo lên $1$.
4. Nếu bit cho phép ngắt tương ứng `CCxIE` trong thanh ghi `TIMx_DIER` được bật, một yêu cầu ngắt phần cứng (Interrupt Request) sẽ được gửi đến bộ quản lý ngắt NVIC.

<div align="center">

![fig_161_cc_output_stage.png](assets/ch09/fig_161_cc_output_stage.png)

*Hình 9.3 – Sơ đồ tầng điều khiển ngõ ra Output Stage của kênh Capture/Compare [RM0090, Figure 161].*

</div>

```text
       CNT
        ▲
        │                                  ARR (Tràn bộ đếm)
        │                             ┌───┐
        │                        ┌────┘   │
        │                   ┌────┘        │
CCR ────┼───────────────────* Compare     │
        │              ┌────┘ Match       │
        │         ┌────┘                  │
        │    ┌────┘                       │
        │┌───┘                            │
      0 └───┴─────────────────────────────┴──────────► Thời gian
        ◄───────────────►
          Khoảng trễ t_delay
```

### 9.2.2 Tám chế độ cấu hình ngõ ra (OCxM[2:0])

Hành vi của tín hiệu ngõ ra `OCxREF` tại thời điểm xảy ra sự kiện so sánh được quy định bởi 3 bit `OCxM[2:0]` (Output Compare x Mode) trong thanh ghi chế độ `TIMx_CCMR1` (cho Kênh 1, 2) hoặc `TIMx_CCMR2` (cho Kênh 3, 4):

| Mã bit OCxM[2:0] | Tên chế độ chuẩn RM0090 | Hành vi chân ngõ ra khi $CNT = CCRx$ | Ứng dụng tiêu biểu |
|:---|:---|:---|:---|
| `000` | Frozen | Ngõ ra OCxREF giữ nguyên trạng thái cũ, không thay đổi. Sự kiện so sánh chỉ bật cờ CCxIF và sinh ngắt. | Tạo đồng hồ bấm giờ phần mềm, bộ định thời đa mốc thời gian không cần xuất chân I/O. |
| `001` | Set Channel to Active | Ép OCxREF lên mức tích cực (High nếu cực tính chuẩn). | Tạo sườn lên xung kích sau một khoảng trễ phần cứng chính xác. |
| `010` | Set Channel to Inactive | Ép OCxREF về mức không tích cực (Low nếu cực tính chuẩn). | Tạo sườn xuống xung kích, ngắt khóa van bán dẫn. |
| `011` | Toggle | Đảo trạng thái ngõ ra (High $\rightarrow$ Low hoặc Low $\rightarrow$ High). | Tạo xung vuông đối xứng (Duty = 50%), bộ chia tần số. |
| `100` | Forced Inactive | Ép OCxREF về mức Low ngay lập tức bằng phần mềm, bỏ qua bộ so sánh $CNT = CCRx$. | Chế độ ngắt nguồn khẩn cấp, khóa an toàn thiết bị ngoại vi. |
| `101` | Forced Active | Ép OCxREF lên mức High ngay lập tức bằng phần mềm, bỏ qua bộ so sánh $CNT = CCRx$. | Khởi tạo trạng thái ban đầu, kiểm tra đường truyền tín hiệu. |
| `110` / `111` | PWM Mode 1 / Mode 2 | So sánh tuần hoàn liên tục theo vùng đếm ($CNT < CCRx$ vs $CNT \ge CCRx$). | Điều chế độ rộng xung (đã phân tích chi tiết tại Chương 08). |

### 9.2.3 Tạo xung vuông Duty 50% bằng chế độ OC Toggle

Chế độ OC Toggle (`OCxM = 011`) tạo sóng vuông có hệ số đầy $50\%$ và không phụ thuộc vào độ trễ ngắt của CPU:

```text
            ◄────── Chu kỳ T ─────►
             Chu kỳ ngắt   Chu kỳ ngắt
               Match 1       Match 2
     CNT:      0 ──► CCR      0 ──► CCR
               ▲              ▲
               │              │
OCxREF:  ──────┘              └──────────────  (Lật trạng thái liên tục mỗi lần Match)
         ◄──── Ton ───►◄──── Toff ───►
             (Ton == Toff -> Duty = 50.0%)
```

- Mỗi lần xảy ra sự kiện $CNT = CCRx$, chân ngõ ra đảo trạng thái 1 lần.
- Cần 2 lần so sánh khớp để hoàn thành một chu kỳ sóng vuông đầy đủ ($T = 2 \times T_{\text{match}}$).
- Tần số ngõ ra:

$$f_{\text{Toggle}} = \frac{F_{\text{TIMCLK}}}{2 \times (PSC + 1) \times (ARR + 1)}$$

*(Với điều kiện bộ đếm reset tại mốc $ARR$).*

**Kỹ thuật thay đổi tần số linh hoạt không đổi pha:** Nếu giữ Timer chạy tự do ở chế độ liên tục ($ARR = 0xFFFF$), trong trình phục vụ ngắt của kênh, chương trình cộng dồn giá trị CCRx thêm một khoảng $\Delta_{\text{ticks}}$:

$$\mathrm{TIMx\_CCR1} \leftarrow \mathrm{TIMx\_CCR1} + \Delta_{\text{ticks}}$$

Cách này cho phép mỗi kênh trên cùng một Timer phát ra một tần số riêng biệt. Khi chạy tự do ($ARR = 0xFFFF$) và cộng dồn $\Delta_{\text{ticks}}$ sau mỗi lần so sánh khớp, ngõ ra đảo trạng thái mỗi $\Delta_{\text{ticks}}$ bước đếm nên chu kỳ sóng vuông bằng $2 \times \Delta_{\text{ticks}}$ bước:

$$f_{\text{Toggle}} = \frac{F_{\text{TIMCLK}}}{2 \times (PSC + 1) \times \Delta_{\text{ticks}}}$$

Phép cộng trên thanh ghi CCRx 16-bit tự quay vòng khi vượt $65535$ nên không cần xử lý tràn.

### 9.2.4 Chế độ phát một xung (One-Pulse Mode - OPM)

Chế độ One-Pulse Mode (OPM) được bật bằng bit `OPM = 1` trong `TIMx_CR1`. Chế độ này kết hợp Slave Mode (chế độ Trigger) với Output Compare. Cấu hình thường dùng: kênh ở PWM Mode 2 (`OCxM = 111`), nguồn kích chọn bằng TS (ví dụ TI2FP2) và `SMS = 110` (Trigger Mode):

```text
Tín hiệu Trigger (TIx / ETR):
 ──────────┐
           └─────────────────────────────────────────────────── (Phát xung kích từ ngoài)

Bộ đếm CNT:
           0 ──► ──► CCR ──► ──► ARR (Dừng đếm tự động)
                     ▲           ▲
                     │           │
Ngõ ra OCx:          │           │
 ────────────────────┌───────────┐──────────────────────────── (Phát đúng 1 xung duy nhất)
                     │◄─ t_pulse─►│
           ◄─t_delay─►
```

**Nguyên lý hoạt động:**
1. Ban đầu, bộ đếm dừng (`CEN = 0`), chân ngõ ra ở mức tĩnh.
2. Khi có một sườn kích hoạt xuất hiện trên ngõ vào Trigger (TI1FP1, TI2FP2 hoặc chân ngoài ETR), Slave Mode Controller tự động đặt `CEN = 1`, bộ đếm bắt đầu tăng từ $0$.
3. Khi $CNT < CCRx$: Ngõ ra duy trì mức không tích cực $\rightarrow$ Tạo khoảng trễ $t_{\text{delay}}$.
4. Khi $CNT = CCRx$: Ngõ ra lật sang mức tích cực $\rightarrow$ Bắt đầu xung.
5. Khi $CNT$ đạt $ARR$ và tràn, xảy ra Update Event. Do `OPM = 1`, phần cứng tự xóa CEN, bộ đếm dừng và ngõ ra quay về mức tĩnh.

**Công thức tính tham số xung OPM:**
- Thời gian trễ phát xung:

$$t_{\text{delay}} = CCRx \times T_{\text{tick}} = \frac{CCRx \times (PSC + 1)}{F_{\text{TIMCLK}}}$$

- Độ rộng xung phát ra:

$$t_{\text{pulse}} = (ARR - CCRx + 1) \times T_{\text{tick}} = \frac{(ARR - CCRx + 1) \times (PSC + 1)}{F_{\text{TIMCLK}}}$$

---

## 9.3 Chế độ Bắt giữ ngõ vào (Input Capture - IC)

Nếu Output Compare xuất tín hiệu ra chân chip thì Input Capture lắng nghe tín hiệu từ bên ngoài đưa vào. Khi phát hiện sườn xung hợp lệ, Timer chốt ngay giá trị bộ đếm CNT vào thanh ghi CCRx. Dưới đây là cấu tạo tầng tiền xử lý và nguyên lý bắt xung.

### 9.3.1 Kiến trúc tầng tiền xử lý tín hiệu ngõ vào (Input Stage)

Tín hiệu vật lý từ chân chip không đi thẳng vào thanh ghi mà trải qua bốn bước xử lý phần cứng nhằm đảm bảo độ tin cậy và chống nhiễu:

```text
 Chân I/O      TẦNG 1: LỌC SỐ        TẦNG 2: CHỌN SƯỜN      TẦNG 3: CHIA TẦN     TẦNG 4: CHỐT DỮ LIỆU
TIMx_CH1 ──►┌─────────────────┐──►┌───────────────────┐──►┌────────────────┐──► Latch Signal
            │  Input Filter   │   │   Edge Detector   │   │ Input Prescaler│         │
            │   (Bit IC1F)    │   │(Bit CC1P, CC1NP)  │   │  (Bit IC1PSC)  │         ▼
            └─────────────────┘   └───────────────────┘   └────────────────┘   ┌──────────────┐
                     ▲                                                         │  TIMx_CCR1   │
                     │ Tần số lấy mẫu f_DTS                                    └──────────────┘
                     │ (Khử nhiễu gai)                                                ▲
                                                                                      │
                                                          TIMx_CNT ───────────────────┘
```

#### Tầng 1: Bộ lọc số ngõ vào (Digital Input Filter - `ICxF[3:0]`)
- Tín hiệu từ môi trường ngoài có thể mang gai nhiễu điện rất hẹp. Bộ lọc số lấy mẫu mức logic chân tín hiệu với tần số $f_{\text{SAMPLING}}$ (từ xung nhịp $f_{\text{DTS}}$, chia bởi `TIMx_CR1->CKD`).
- Mức logic mới phải duy trì liên tục qua $N$ chu kỳ lấy mẫu liên tiếp, với $N \in \{2, 4, 5, 6, 8\}$ tùy giá trị ICxF (bảng 7.3, Chương 7).
- Tín hiệu thay đổi ngắn hơn $N$ chu kỳ lấy mẫu bị loại. Thời gian lọc tối đa chỉ khoảng $12\ \mu\text{s}$ ở $84\text{ MHz}$ nên bộ lọc phù hợp với gai nhiễu điện, không thay thế debounce (chống dội phím) cho nút nhấn cơ khí.

#### Tầng 2: Mạch chọn sườn kích hoạt (Edge Detector - `CCxP`, `CCxNP`)
Quy định loại sự kiện điện áp nào sẽ kích hoạt hành vi chốt giá trị bộ đếm:
- **Rising Edge (`CCxP = 0`, `CCxNP = 0`):** Bắt khi tín hiệu chuyển từ $0\text{ V} \rightarrow 3.3\text{ V}$.
- **Falling Edge (`CCxP = 1`, `CCxNP = 0`):** Bắt khi tín hiệu chuyển từ $3.3\text{ V} \rightarrow 0\text{ V}$.
- **Both Edges (`CCxP = 1`, `CCxNP = 1`):** Bắt tại cả sườn lên và sườn xuống (hỗ trợ trên STM32F4).

#### Tầng 3: Bộ chia tần số ngõ vào (Input Prescaler - `ICxPSC[1:0]`)
Cho phép chia tần số của tín hiệu kích hoạt trước khi đưa vào bộ chốt dữ liệu:
- `00` (`TIM_ICPSC_DIV1`): Bắt tại mỗi sườn tín hiệu hợp lệ (Mặc định).
- `01` (`TIM_ICPSC_DIV2`): Bắt $1$ lần sau mỗi 2 sườn tín hiệu hợp lệ.
- `10` (`TIM_ICPSC_DIV4`): Bắt $1$ lần sau mỗi 4 sườn tín hiệu hợp lệ.
- `11` (`TIM_ICPSC_DIV8`): Bắt $1$ lần sau mỗi 8 sườn tín hiệu hợp lệ.

> [!TIP] **Mẹo giảm tải ngắt**
> Khi đo các nguồn xung ngoại vi tần số rất cao (ví dụ $> 500\text{ kHz}$), việc chia tần $\text{DIV4}$ hoặc $\text{DIV8}$ giúp giảm tần số ngắt gửi tới CPU xuống $4$ hoặc $8$ lần, ngăn chặn hiện tượng CPU bị treo do quá tải ngắt (Interrupt Starvation).

#### Tầng 4: Bộ chốt dữ liệu và Báo hiệu (Data Latch & Flags)
Ngay khi xuất hiện sườn kích hoạt sau bộ chia tần:
1. Giá trị tức thời của bộ đếm `TIMx_CNT` lập tức được chép sang thanh ghi `TIMx_CCRx`.
2. Cờ ngắt `CCxIF` được đặt lên $1$.
3. Nếu cờ `CCxIF` vốn đã đang bằng $1$ mà một sự kiện Capture tiếp theo lại xuất hiện trước khi CPU kịp đọc dữ liệu cũ ra, phần cứng sẽ bật cờ cảnh báo mất mẫu `CCxOF` (Capture/Compare Overcapture Flag) trong thanh ghi `TIMx_SR`.

> [!TIP] **Ghi nhớ khi dùng Input Capture**
> - **Thanh ghi CCRx:** Ở chiều Input Capture, CCRx là thanh ghi chỉ đọc đối với CPU vì phần cứng tự động chép giá trị CNT vào CCRx ngay khi phát hiện sườn xung.
> - **Xóa cờ ngắt:** Việc đọc thanh ghi `TIMx_CCRx` sẽ tự động xóa cờ báo ngắt `CCxIF` trong thanh ghi trạng thái `TIMx_SR`.
> - **Bộ lọc số:** Cấu hình ICxF khi đo tín hiệu từ cảm biến hoặc đường dây dài để loại gai nhiễu điện. Không dùng bộ lọc này để chống dội phím.

---

## 9.4 Phương pháp toán học và Đo lường tham số xung

Để quy đổi các giá trị bước đếm ghi nhận được từ thanh ghi CCRx thành tần số, chu kỳ và độ rộng xung thực tế, hệ thống áp dụng các công thức toán học và kỹ thuật xử lý tràn bộ đếm dưới đây.

### 9.4.1 Độ phân giải và Giới hạn đo của Timer

Độ phân giải thời gian của phép đo ($\Delta t$) là khoảng thời gian tương ứng với $1$ bước đếm của thanh ghi CNT:

$$\Delta t = \frac{1}{f_{\text{CNT}}} = \frac{PSC + 1}{F_{\text{TIMCLK}}}$$

Ví dụ với TIM3 trên bus APB1 ($F_{\text{TIMCLK}} = 84\text{ MHz}$): Nếu cấu hình $PSC = 83$: Tần số đếm $f_{\text{CNT}} = \frac{84\text{ MHz}}{83 + 1} = 1\text{ MHz} \rightarrow \Delta t = 1\ \mu\text{s}$.

Với bộ đếm 16-bit ($ARR = 0xFFFF = 65535$), khoảng thời gian dài nhất đo được mà không bị tràn bộ đếm là:

$$T_{\text{max}} = 65535 \times 1\ \mu\text{s} \approx 65{,}5\text{ ms} \quad (f_{\text{min}} \approx 15{,}26\text{ Hz})$$

Muốn đo xung có chu kỳ dài hơn, tăng $PSC$ hoặc đếm thêm số lần tràn bộ đếm.

### 9.4.2 Thuật toán tính Tần số và Độ rộng xung

#### 1. Đo chu kỳ và Tần số tín hiệu (Đo giữa 2 sườn lên liên tiếp)

Cấu hình kênh Input Capture bắt sườn lên (Rising Edge):
- Sườn lên thứ 1 xuất hiện tại mốc thời gian: $t_1 = CCRx_1$.
- Sườn lên thứ 2 xuất hiện tại mốc thời gian: $t_2 = CCRx_2$.

Khoảng thời gian của một chu kỳ tín hiệu ($T_x$) tính bằng số bước đếm chênh lệch $\Delta \mathrm{Ticks}$:

$$\Delta \mathrm{Ticks} = \begin{cases} t_2 - t_1, & t_2 \ge t_1 \\ (ARR + 1 - t_1) + t_2, & t_2 < t_1 \end{cases}$$

*(Trong đó: trường hợp $t_2 \ge t_1$ là không tràn bộ đếm; trường hợp $t_2 < t_1$ là bộ đếm tràn 1 lần).*

> [!TIP] **Mẹo tính hiệu hai lần chụp khi bộ đếm tràn bằng phép trừ số nguyên không dấu**
> Khi lưu hai mốc chụp bằng kiểu số nguyên không dấu 16-bit (`uint16_t`) và để Timer đếm tự do đến 0xFFFF (`ARR = 0xFFFF`), chương trình chỉ cần thực hiện phép trừ trực tiếp hai số:
> ```c
> uint16_t delta_ticks = (uint16_t)(t2 - t1);
> ```
> Phép trừ số nguyên không dấu tự xử lý việc bộ đếm tràn một lần giữa hai mốc. Ví dụ: $t_1 = 65000$, $t_2 = 100$ (bộ đếm đã tràn qua 65535 về 0):
> 
> $$t_2 - t_1 = 100 - 65000 + 65536 = 636 \quad (\text{ticks})$$
> 
> Kết quả đúng bằng 636 bước đếm mà không cần dùng lệnh điều kiện `if (t2 < t1)`.
> 
> **Điều kiện áp dụng:** Cách tính này chỉ đúng khi bộ đếm tràn tối đa một lần giữa hai mốc chụp. Nếu tín hiệu có chu kỳ quá dài khiến Timer tràn từ hai lần trở lên thì kết quả sẽ sai, khi đó cần tăng hệ số chia PSC hoặc bật ngắt tràn để tích lũy thêm số lần tràn.

Từ đó, chu kỳ và tần số thực tế của tín hiệu ngõ vào:

$$T_x = \Delta \mathrm{Ticks} \times \Delta t = \frac{\Delta \mathrm{Ticks} \times (PSC + 1)}{F_{\text{TIMCLK}}}$$

$$f_x = \frac{1}{T_x} = \frac{F_{\text{TIMCLK}}}{\Delta \mathrm{Ticks} \times (PSC + 1)}$$

#### 2. Đo độ rộng xung dương ($T_{\text{on}}$) và Hệ số đầy (Duty Cycle)

- Sườn lên xuất hiện: Lưu mốc $t_{\text{rise}} = CCRx$, cấu hình kênh đổi sang bắt Sườn xuống.
- Sườn xuống xuất hiện: Lưu mốc $t_{\text{fall}} = CCRx$, cấu hình kênh đổi lại bắt Sườn lên.

Số bước đếm ứng với mức cao (trong mã nguồn C ép kiểu `(uint16_t)(t_fall - t_rise)`):

$$\Delta \mathrm{Ticks}_{\text{high}} = t_{\text{fall}} - t_{\text{rise}}$$

$$T_{\text{on}} = \Delta \mathrm{Ticks}_{\text{high}} \times \Delta t$$

$$\mathrm{Duty\ Cycle\ (\%)} = \frac{T_{\text{on}}}{T_x} \times 100\% = \frac{\Delta \mathrm{Ticks}_{\text{high}}}{\Delta \mathrm{Ticks}_{\text{period}}} \times 100\%$$

### 9.4.3 Sai số lượng tử hóa và phạm vi đo

Mỗi mốc chụp có sai số tối đa một bước đếm. Vì vậy hiệu hai mốc sai lệch khoảng một bước đếm và sai số tương đối của phép đo tần số xấp xỉ:

$$\varepsilon \approx \frac{1}{\Delta\text{Ticks}}$$

Bảng 9.1 – Sai số khi đo tần số với $f_{\text{CNT}} = 1\text{ MHz}$ ($PSC = 83$)

| Tần số vào | $\Delta\text{Ticks}$ | Sai số tương đối |
|:---|:---|:---|
| $100\text{ Hz}$ | $10{,}000$ | khoảng $0{,}01\%$ |
| $1\text{ kHz}$ | $1{,}000$ | khoảng $0{,}1\%$ |
| $10\text{ kHz}$ | $100$ | khoảng $1\%$ |
| $100\text{ kHz}$ | $10$ | khoảng $10\%$ |

**Cách chọn cấu hình:**
- **Tần số thấp (dưới $15\text{ Hz}$ ở $PSC = 83$):** tăng $PSC$ để $\Delta\text{Ticks} < 65{,}536$.
- **Tần số cao (từ khoảng $10\text{ kHz}$):** giảm $PSC$ (ví dụ $PSC = 0$ cho $84\text{ MHz}$) hoặc dùng bộ chia ngõ vào ICxPSC, hoặc dùng chế độ đếm xung ngoài (mục 7.8, Chương 7) rồi lấy số xung trong một khoảng thời gian cố định.

---

## 9.5 Chế độ đo xung nâng cao: PWM Input Mode

Cách đo bằng cách đổi sườn trong hàm ngắt ở mục trên có thể bỏ lỡ xung nếu xung quá hẹp hoặc tần số cao, vì CPU vào ngắt không kịp hoặc bị trễ thời điểm đảo bit cực tính `CCxP`.

STM32F4 có sẵn chế độ PWM Input Mode để đo tần số và duty hoàn toàn bằng phần cứng. Chế độ này chỉ dùng đúng 1 chân tín hiệu ngõ vào vật lý nhưng liên kết tự động tới 2 kênh Capture bên trong: một kênh đo chu kỳ, một kênh đo độ rộng xung.

```text
                    SƠ ĐỒ PHẦN CỨNG CHẾ ĐỘ PWM INPUT MODE

      Chân vật lý TI1 (Ví dụ: PC6 - TIM3_CH1)
         │
         ├───► TI1FP1 (Sườn Lên)   ──► Kênh IC1 (Direct)   ──► Latch CCR1 (Lưu Chu kỳ Period)
         │        │
         │        └───► Trigger Reset ──► Slave Mode Controller ──► Reset CNT = 0
         │
         └───► TI1FP2 (Sườn Xuống) ──► Kênh IC2 (Indirect) ──► Latch CCR2 (Lưu Độ rộng Ton)
```

### 9.5.1 Nguyên lý ánh xạ kép trên một chân vật lý (TI1FP1 & TI1FP2)

Tín hiệu xung từ duy nhất 1 chân vật lý (ví dụ chân `TIMx_CH1`) được nối thông qua mạch phân nhánh nội bộ tới cả hai kênh đo đạc:
- **Kênh IC1 (Kênh trực tiếp - Direct):** Cấu hình bắt Sườn lên (Rising Edge).
- **Kênh IC2 (Kênh gián tiếp - Indirect):** Cấu hình bắt Sườn xuống (Falling Edge).

Tín hiệu sườn lên TI1FP1 đồng thời là nguồn kích cho bộ điều khiển tớ (Slave Mode Controller): chọn `TS = 101b` (TI1FP1) và Reset Mode (`SMS = 100b`):
- Mỗi khi xuất hiện sườn lên, bộ đếm `TIMx_CNT` tự động bị phần cứng xóa ngay lập tức về 0.

**Kết quả đo đạc tức thời:**
- Tại sườn xuống: Thanh ghi `TIMx_CCR2` tự động chốt giá trị của CNT $\rightarrow$ CCR2 chứa đúng số tick của thời gian xung cao $T_{\text{on}}$.
- Tại sườn lên tiếp theo: Thanh ghi `TIMx_CCR1` chốt giá trị của CNT ngay trước khi bộ đếm bị reset về 0 $\rightarrow$ CCR1 chứa đúng số tick của toàn bộ chu kỳ $T_{\text{period}}$.

**Công thức giải mã không cần CPU tính hiệu số:**

- **Chu kỳ xung ($T$, đơn vị giây):**
  $$T = \frac{CCR1 \times (PSC + 1)}{F_{\text{TIMCLK}}}$$

- **Tần số tín hiệu ($f$, đơn vị Hz):**
  $$f = \frac{F_{\text{TIMCLK}}}{CCR1 \times (PSC + 1)}$$

- **Hệ số đầy ($D$, Duty Cycle tính theo %):**
  $$D = \frac{CCR2}{CCR1} \times 100\%$$

**Giới hạn của chế độ PWM Input:**
- Chỉ dùng được với hai kênh CH1 và CH2 của Timer (tín hiệu vào ở TI1 hoặc TI2).
- Giá trị CCR1, CCR2 chỉ hợp lệ sau khi đã đo xong một chu kỳ đầy đủ.
- Khoảng đo và sai số tuân theo mục 9.4.3.

<div align="center">

![fig_162_pwm_input_timing.png](assets/ch09/fig_162_pwm_input_timing.png)

*Hình 9.4 – Giản đồ thời gian đo chu kỳ và độ rộng xung trong chế độ PWM Input Mode [RM0090, Figure 162].*

</div>

---

## 9.6 Chế độ Giao tiếp Bộ mã hóa quay (Encoder Interface Mode)

Trong các hệ thống cơ điện tử và robot công nghiệp, động cơ DC thường gắn kèm bộ mã hóa quay quang học hoặc từ tính (Incremental Optical / Magnetic Encoder) để phản hồi vị trí và vận tốc quay. Bộ mã hóa xuất ra 2 kênh tín hiệu sóng vuông lệch pha nhau $90^\circ$, thường gọi là Kênh A (Phase A - TI1) và Kênh B (Phase B - TI2).

```text
           DẠNG SÓNG CẦU PHƯƠNG CỦA ENCODER (QUADRATURE ENCODER SIGNALS)

QUAY THUẬN (Phase A dẫn trước Phase B):
TI1 (Ch A): ───┌──────┐      ┌──────┐      ┌──────┐
               │      │      │      │      │      │
            ───┘      └──────┘      └──────┘      └──────
TI2 (Ch B): ──────┌──────┐      ┌──────┐      ┌──────┐
                  │      │      │      │      │      │
            ──────┘      └──────┘      └──────┘      └───
Bộ đếm CNT:  0 ──► 1 ──► 2 ──► 3 ──► 4 ──► 5 ──► 6  (ĐẾM TIẾN - UP-COUNTING)

QUAY NGHỊCH (Phase B dẫn trước Phase A):
TI1 (Ch A): ──────┌──────┐      ┌──────┐      ┌──────┐
                  │      │      │      │      │      │
            ──────┘      └──────┘      └──────┘      └───
TI2 (Ch B): ───┌──────┐      ┌──────┐      ┌──────┐
               │      │      │      │      │      │
            ───┘      └──────┘      └──────┘      └──────
Bộ đếm CNT:  6 ──► 5 ──► 4 ──► 3 ──► 2 ──► 1 ──► 0  (ĐẾM LÙI - DOWN-COUNTING)
```

### 9.6.1 Nguyên lý xác định chiều quay và đếm xung phần cứng

Mạch logic bên trong Timer liên tục giám sát mức logic của kênh này tại thời điểm xuất hiện sườn của kênh kia để tự động quyết định chiều đếm của thanh ghi `TIMx_CNT`:
- **Khi Kênh A có sườn lên:** Nếu Kênh B đang ở mức Thấp ($0$) $\rightarrow$ Chiều thuận $\rightarrow$ Đếm tiến (Up). Nếu Kênh B đang ở mức Cao ($1$) $\rightarrow$ Chiều nghịch $\rightarrow$ Đếm lùi (Down).

Ở Encoder Mode, Timer tự giải mã chiều quay và tự cộng hoặc trừ vào CNT, do đó CPU không phải xử lý ngắt cho từng xung. Timer vẫn có thể đếm sai nếu tần số xung vượt quá tần số tối đa mà Timer hỗ trợ hoặc nếu tín hiệu bị nhiễu. Khi đó cần kích hoạt bộ lọc số ICxF và kéo chân Phase A, Phase B bằng điện trở kéo thích hợp.

<div align="center">

![fig_168_encoder_mode.png](assets/ch09/fig_168_encoder_mode.png)

*Hình 9.5 – Nguyên lý đếm xung và tự động đảo hướng đếm trong chế độ Encoder Interface Mode [RM0090, Figure 168].*

</div>

### 9.6.2 Ba chế độ giải mã: X2 (TI1), X2 (TI2) và X4 (TI1 và TI2)

Hệ thống cho phép lựa chọn 3 chế độ giải mã thông qua các bit `SMS[2:0]` trong thanh ghi `TIMx_SMCR`:

| Chế độ Encoder | Cấu hình bit SMS[2:0] | Sườn xung được đếm | Hệ số nhân độ phân giải | Đánh giá kỹ thuật |
|:---|:---|:---|:---|:---|
| **Encoder Mode 1** | `001` | Chỉ đếm trên các sườn của tín hiệu TI1 (dựa vào mức logic của TI2). | $\times 2$ | Bỏ qua sườn của TI2, độ phân giải trung bình. |
| **Encoder Mode 2** | `010` | Chỉ đếm trên các sườn của tín hiệu TI2 (dựa vào mức logic của TI1). | $\times 2$ | Bỏ qua sườn của TI1, độ phân giải trung bình. |
| **Encoder Mode 3** | `011` | Đếm trên cả sườn lên và sườn xuống của hai tín hiệu TI1 và TI2. | $\times 4$ | Độ phân giải cao nhất, được dùng phổ biến nhất. |

### 9.6.3 Công thức tính Vận tốc quay (RPM) và Góc quay vị trí

Gọi $PPR$ (Pulses Per Revolution) là số xung danh định trên một vòng quay của Encoder:
- **Góc quay vị trí hiện tại ($\theta$):** Ở chế độ đếm $\times 4$, tổng số xung trên $1$ vòng trục quay là: $N_{\text{rev}} = 4 \times PPR$.

$$\theta (^\circ) = \frac{CNT}{4 \times PPR} \times 360^\circ$$

- **Vận tốc góc của động cơ ($RPM$ - Vòng/Phút):** Sử dụng một bộ định thời phụ (như SysTick hoặc Basic Timer TIM6) tạo chu kỳ lấy mẫu cố định $T_s$ (ví dụ $T_s = 50\text{ ms} = 0.05\text{ s}$):
  1. Đọc số xung đếm được trong khoảng $T_s$: $\Delta \mathrm{Count} = CNT_{\text{new}} - CNT_{\text{old}}$.
  2. Reset $CNT = 0$ hoặc cập nhật $CNT_{\text{old}} = CNT_{\text{new}}$.

- **Vận tốc theo vòng/giây ($v_{\text{rps}}$):**
  $$v_{\text{rps}} = \frac{\Delta \mathrm{Count}}{(4 \times PPR) \times T_s}$$

- **Vận tốc theo vòng/phút ($\mathrm{RPM}$):**
  $$\mathrm{RPM} = \frac{\Delta \mathrm{Count} \times 60}{(4 \times PPR) \times T_s}$$

---

## 9.7 Hệ thống thanh ghi điều khiển khối Capture/Compare theo RM0090

Để lập trình bằng thanh ghi CMSIS, cần nắm sơ đồ bit của các thanh ghi quản lý khối CCU:

```text
            BẢN ĐỒ THANH GHI QUẢN LÝ KHỐI CAPTURE/COMPARE TRÊN STM32F4
┌──────────────────┬──────────────────────────────────────────────────────────────────┐
│ Tên thanh ghi    │ Chức năng quản lý chính                                          │
├──────────────────┼──────────────────────────────────────────────────────────────────┤
│ TIMx_CR1         │ Bật bộ đếm (CEN), chế độ 1 xung (OPM), bộ chia tần số lọc (CKD)  │
│ TIMx_SMCR        │ Chọn chế độ Slave (SMS), chọn nguồn kích hoạt Trigger (TS)       │
│ TIMx_DIER        │ Bật ngắt Capture/Compare (CC1IE..CC4IE), ngắt tràn (UIE)         │
│ TIMx_SR          │ Chứa cờ ngắt Capture (CC1IF..CC4IF) và cờ Overcapture (CC1OF)    │
│ TIMx_CCMR1       │ Cấu hình chế độ Input/Output cho Kênh 1 và Kênh 2                │
│ TIMx_CCMR2       │ Cấu hình chế độ Input/Output cho Kênh 3 và Kênh 4                │
│ TIMx_CCER        │ Bật kênh xuất/nhập (CCxE), chọn cực tính sườn kích hoạt (CCxP)   │
│ TIMx_CCR1..CCR4  │ Chứa giá trị so sánh (Output) hoặc mốc thời gian chốt (Input)    │
└──────────────────┴──────────────────────────────────────────────────────────────────┘
```

### 9.7.1 Thanh ghi điều khiển chế độ kênh TIMx_CCMR1 (Capture/Compare Mode Register 1)

Thanh ghi này có cấu trúc phân nhánh đặc biệt: các bit từ 0 đến 7 quản lý Kênh 1, các bit từ 8 đến 15 quản lý Kênh 2. Định nghĩa chức năng của các bit phụ thuộc vào 2 bit lựa chọn hướng `CCxS[1:0]`:

**Khi kênh hoạt động ở chế độ OUTPUT (`CC1S[1:0] = 00`):**
- **`OC1M[2:0]` (Bits 6:4):** Chọn chế độ Output Compare trong 8 chế độ của trường 3 bit OCxM (trong đó PWM1 và PWM2 đã học ở Chương 08).
- **`OC1PE` (Bit 3):** Bật bộ đệm Preload cho thanh ghi CCR1 (1: Bật Preload, giá trị mới chỉ cập nhật tại sự kiện Update tiếp theo; 0: Tắt đệm, giá trị ghi vào có hiệu lực tức thì).
- **`OC1FE` (Bit 2):** Fast Enable (Tăng tốc độ phản hồi xung PWM).

**Khi kênh hoạt động ở chế độ INPUT (`CC1S[1:0] != 00`):**
- **`CC1S[1:0]` (Bits 1:0):** Chọn hướng và ngõ vào:
  - `01`: Kênh cấu hình ngõ vào Direct (Tín hiệu lấy trực tiếp từ TI1).
  - `10`: Kênh cấu hình ngõ vào Indirect (Tín hiệu lấy chéo từ chân TI2).
  - `11`: Kênh lấy tín hiệu từ khối TRC.
- **`IC1PSC[1:0]` (Bits 3:2):** Bộ chia tần số ngõ vào (`00`: Chia 1, `01`: Chia 2, `10`: Chia 4, `11`: Chia 8).
- **`IC1F[3:0]` (Bits 7:4):** Cấu hình tần số lấy mẫu và bộ lọc số chống nhiễu (Digital Filter).

### 9.7.2 Thanh ghi cho phép và chọn cực tính TIMx_CCER (Capture/Compare Enable Register)

- **`CC1E` (Bit 0):** Cho phép kích hoạt kênh 1.
  - Chế độ Output: 1 = Xuất tín hiệu ra chân GPIO; 0 = Tắt chân.
  - Chế độ Input: 1 = Bật mạch chốt dữ liệu từ chân vào CCR1; 0 = Khóa mạch chốt.
- **`CC1P` (Bit 1) & `CC1NP` (Bit 3):** Cấu hình cực tính sườn kích hoạt:
  - `CC1NP = 0, CC1P = 0`: Kích hoạt sườn lên (Rising Edge).
  - `CC1NP = 0, CC1P = 1`: Kích hoạt sườn xuống (Falling Edge).
  - `CC1NP = 1, CC1P = 1`: Kích hoạt cả hai sườn (Both Edges).

---

## 9.8 Lập trình bằng thanh ghi (CMSIS) và bằng HAL

Mục này trình bày cấu hình khối CCU bằng thanh ghi CMSIS và bằng các hàm HAL. Các ví dụ dùng chân `PC6` (`TIM3_CH1`) làm ngõ vào, vì `PA6` đã nối với LED D1 trên kit F4VE.

### 9.8.1 Input Capture đo tần số bằng thanh ghi CMSIS

**Mục tiêu:** Cấu hình chân `PC6` (`TIM3_CH1`) ở chế độ Input Capture, bắt sườn lên để đo tần số xung ngoài. Xung nhịp Timer $F_{\text{TIMCLK}} = 84\text{ MHz}$, mỗi bước đếm $1\ \mu\text{s}$.

```c
#include "stm32f4xx.h"

volatile uint32_t gu32_PeriodTicks = 0;
volatile uint32_t gu32_FrequencyHz = 0;
volatile uint8_t  gu8_IsFirstCaptured = 0;
volatile uint16_t gu16_LastCaptureVal = 0;

/**
 * @brief Khởi tạo TIM3 Channel 1 chế độ Input Capture bằng thanh ghi (chân PC6)
 */
void TIM3_InputCapture_BareMetal_Init(void) {
    /* 1. Cấp xung nhịp cho GPIOC và TIM3 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;

    /* 2. Cấu hình PC6: Alternate Function AF2 (TIM3_CH1), không kéo */
    GPIOC->MODER &= ~(3U << (6 * 2));
    GPIOC->MODER |=  (2U << (6 * 2)); // 10b: Alternate Function
    GPIOC->PUPDR &= ~(3U << (6 * 2)); // Không kéo lên/xuống
    GPIOC->AFR[0] &= ~(0xFU << (6 * 4));
    GPIOC->AFR[0] |=  (2U << (6 * 4)); // AF2

    /* 3. Khối Time-Base: 84 MHz / (83 + 1) = 1 MHz (1 tick = 1 us) */
    TIM3->PSC = 83;
    TIM3->ARR = 0xFFFF; // Đếm tối đa 16-bit rồi tràn

    /* 4. Kênh 1 là ngõ vào TI1; bộ lọc IC1F = 0011b; không chia tần (IC1PSC = 00) */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_IC1F | TIM_CCMR1_IC1PSC);
    TIM3->CCMR1 |= (1U << TIM_CCMR1_CC1S_Pos); // CC1S = 01
    TIM3->CCMR1 |= (3U << TIM_CCMR1_IC1F_Pos); // IC1F = 0011: f_SAMPLING = f_CK_INT, N = 8 (khoảng 95 ns)

    /* 5. Bắt sườn lên (CC1P = 0, CC1NP = 0) và bật kênh */
    TIM3->CCER &= ~(TIM_CCER_CC1P | TIM_CCER_CC1NP);
    TIM3->CCER |= TIM_CCER_CC1E;

    /* 6. Nạp PSC sang thanh ghi Shadow, xóa cờ, bật ngắt Capture */
    TIM3->EGR = TIM_EGR_UG;
    TIM3->SR = 0;
    TIM3->DIER |= TIM_DIER_CC1IE;
    NVIC_SetPriority(TIM3_IRQn, 2);
    NVIC_EnableIRQ(TIM3_IRQn);

    /* 7. Bật bộ đếm */
    TIM3->CR1 |= TIM_CR1_CEN;
}

/**
 * @brief Trình phục vụ ngắt TIM3
 */
void TIM3_IRQHandler(void) {
    if (TIM3->SR & TIM_SR_CC1OF) {
        TIM3->SR &= ~TIM_SR_CC1OF; // Xóa cờ mất mẫu (Overcapture)
    }
    if (TIM3->SR & TIM_SR_CC1IF) {
        uint16_t current_val = (uint16_t)TIM3->CCR1; // Đọc CCR1 tự xóa cờ CC1IF
        if (gu8_IsFirstCaptured == 0) {
            gu16_LastCaptureVal = current_val;
            gu8_IsFirstCaptured = 1;
        } else {
            /* Phép trừ số nguyên không dấu 16-bit tự xử lý tràn một lần */
            gu32_PeriodTicks = (uint16_t)(current_val - gu16_LastCaptureVal);
            if (gu32_PeriodTicks > 0) {
                gu32_FrequencyHz = 1000000U / gu32_PeriodTicks; // f_CNT = 1 MHz
            }
            gu16_LastCaptureVal = current_val;
        }
    }
}
```

> [!NOTE] **Lưu ý:**
> - Ghi bit UG để nạp PSC sang Shadow trước khi đo. Nếu bỏ lệnh này, chu kỳ đếm đầu tiên dùng $PSC = 0$ và kết quả đầu tiên sai.
> - Kết quả chỉ đúng với chu kỳ tín hiệu nhỏ hơn $65{,}5\text{ ms}$ (tần số lớn hơn $15{,}26\text{ Hz}$). Xem mục 9.4.3.
> - Kit F4VE: không dùng PA6 làm ngõ vào vì PA6 nối LED D1. Chân PC6 không nối thiết bị nào trên kit.

### 9.8.2 Input Capture bằng thư viện HAL

HAL cấu hình Input Capture qua cấu trúc `TIM_IC_InitTypeDef` và xử lý sự kiện bằng hàm Callback. Mã dưới đây gồm ba phần: khởi tạo Timer, khởi tạo chân GPIO và ngắt trong `HAL_TIM_IC_MspInit()`, và Callback tính tần số. Handle `htim3` phải là biến toàn cục vì trình phục vụ ngắt cũng dùng đến nó.

```c
#include "stm32f4xx_hal.h"

TIM_HandleTypeDef htim3; // Biến toàn cục

volatile uint16_t u16_IC_Val1 = 0;
volatile uint16_t u16_IC_Val2 = 0;
volatile uint32_t u32_Difference = 0;
volatile uint8_t  u8_CaptureStep = 0;
volatile uint32_t u32_MeasuredFreq = 0;

void SystemClock_Config(void);

/**
 * @brief Cấu hình TIM3 Input Capture bằng HAL (ngõ vào PC6 = TIM3_CH1)
 */
void MX_TIM3_Init(void) {
    TIM_IC_InitTypeDef sConfigIC = {0};

    htim3.Instance = TIM3;
    htim3.Init.Prescaler = 83; // 84 MHz / 84 = 1 MHz
    htim3.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim3.Init.Period = 0xFFFF;
    htim3.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    HAL_TIM_IC_Init(&htim3); // Gọi HAL_TIM_IC_MspInit()

    sConfigIC.ICPolarity = TIM_INPUTCHANNELPOLARITY_RISING;
    sConfigIC.ICSelection = TIM_ICSELECTION_DIRECTTI;
    sConfigIC.ICPrescaler = TIM_ICPSC_DIV1;
    sConfigIC.ICFilter = 0x03; // f_SAMPLING = f_CK_INT, N = 8
    HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_1);
}

/**
 * @brief Cấp xung nhịp, cấu hình chân PC6 và ngắt NVIC cho TIM3
 */
void HAL_TIM_IC_MspInit(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM3) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};

        __HAL_RCC_TIM3_CLK_ENABLE();
        __HAL_RCC_GPIOC_CLK_ENABLE();

        GPIO_InitStruct.Pin = GPIO_PIN_6;
        GPIO_InitStruct.Mode = GPIO_MODE_AF_PP;
        GPIO_InitStruct.Pull = GPIO_NOPULL;
        GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
        GPIO_InitStruct.Alternate = GPIO_AF2_TIM3;
        HAL_GPIO_Init(GPIOC, &GPIO_InitStruct);

        HAL_NVIC_SetPriority(TIM3_IRQn, 2, 0);
        HAL_NVIC_EnableIRQ(TIM3_IRQn);
    }
}

/* Trong stm32f4xx_it.c */
void TIM3_IRQHandler(void) {
    HAL_TIM_IRQHandler(&htim3);
}

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_TIM3_Init();
    HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1); // Bắt đầu Input Capture có ngắt

    while (1) {
        // Vòng lặp chính xử lý dữ liệu
    }
}

/**
 * @brief Callback của HAL khi có sự kiện Capture
 */
void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM3 && htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1) {
        if (u8_CaptureStep == 0) {
            u16_IC_Val1 = (uint16_t)HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
            u8_CaptureStep = 1;
        } else {
            u16_IC_Val2 = (uint16_t)HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
            u32_Difference = (uint16_t)(u16_IC_Val2 - u16_IC_Val1); // Tự xử lý tràn một lần
            if (u32_Difference > 0) {
                u32_MeasuredFreq = 1000000U / u32_Difference;
            }
            u16_IC_Val1 = u16_IC_Val2;
        }
    }
}
```

### 9.8.3 Các cấu trúc cấu hình: TIM_IC_InitTypeDef, TIM_OC_InitTypeDef và TIM_Encoder_InitTypeDef

Để cấu hình ba chế độ của khối Capture/Compare, HAL cung cấp ba cấu trúc riêng:

1. **`TIM_IC_InitTypeDef` (Cấu hình Input Capture):**
```c
typedef struct {
    uint32_t ICPolarity;   // Chọn sườn kích hoạt: RISING, FALLING, BOTHEDGE
    uint32_t ICSelection;  // Nguồn tín hiệu ngõ vào: DIRECTTI, INDIRECTTI, TRC
    uint32_t ICPrescaler; // Bộ chia tần số ngõ vào: DIV1 (mọi sườn), DIV2, DIV4, DIV8
    uint32_t ICFilter;     // Bộ lọc số ngõ vào: giá trị từ 0x0 đến 0xF (bảng 7.3, Chương 7)
} TIM_IC_InitTypeDef;
```

2. **`TIM_OC_InitTypeDef` (Cấu hình Output Compare):** Đã khảo sát ở mục 8.5.1, gồm `OCMode` (`TIM_OCMODE_TOGGLE`, `TIM_OCMODE_TIMING`, `TIM_OCMODE_ACTIVE`), `Pulse`, `OCPolarity`, `OCFastMode`.

3. **`TIM_Encoder_InitTypeDef` (Cấu hình Encoder Interface):**
```c
typedef struct {
    uint32_t EncoderMode; // Chế độ đếm: TIM_ENCODERMODE_TI1 (X2), TI2 (X2), TI12 (X4)
    uint32_t IC1Polarity; // Cực tính kênh TI1: RISING hoặc FALLING (đảo chiều đếm)
    uint32_t IC1Selection;// Ánh xạ nguồn TI1: DIRECTTI
    uint32_t IC1Prescaler;// Chia tần số xung encoder: DIV1
    uint32_t IC1Filter;    // Bộ lọc số (lọc gai nhiễu): 0x0 đến 0xF
    uint32_t IC2Polarity; // Cực tính kênh TI2
    uint32_t IC2Selection;// Ánh xạ nguồn TI2
    uint32_t IC2Prescaler;// Chia tần số xung kênh 2
    uint32_t IC2Filter;    // Bộ lọc số kênh 2
} TIM_Encoder_InitTypeDef;
```

### 9.8.4 Bảng tra cứu tổng hợp các hàm HAL cho Input Capture, Output Compare và Encoder

Bảng 9.2 hệ thống hóa các hàm API điều khiển khối Capture/Compare và Encoder trong HAL:

| Hàm API | Việc làm / Chức năng | Tham số chính | Kiểu trả về | Tương đương Bare-metal | Lưu ý / Lỗi phần cứng cần tránh |
|:---|:---|:---|:---|:---|:---|
| `HAL_TIM_IC_Init` | Khởi tạo ngoại vi Timer ở chế độ Input Capture. | `htim`: Con trỏ handle Timer. | `HAL_StatusTypeDef` | Cấu hình Time-Base và gọi MspInit. | Phải gọi trước khi cấu hình kênh Capture qua ConfigChannel. |
| `HAL_TIM_IC_ConfigChannel` | Cấu hình sườn bắt xung, bộ chia và bộ lọc số cho kênh Capture chỉ định. | `htim`: Con trỏ handle.<br>`sConfig`: Con trỏ `TIM_IC_InitTypeDef`.<br>`Channel`: Kênh 1..4. | `HAL_StatusTypeDef` | Ghi trường `CCxS`, `ICxF`, `ICxPSC` trong `TIMx->CCMRx`, `CCxP` trong `CCER`. | Lọc số `ICFilter = 0x0F` rất hiệu quả để loại bỏ nhiễu cơ học của cảm biến. |
| `HAL_TIM_IC_Start` | Bắt đầu đo Input Capture ở chế độ Polling (không sinh ngắt). | `htim`: Con trỏ handle.<br>`Channel`: Kênh bắt xung. | `HAL_StatusTypeDef` | Bật bit `CCxE` trong `CCER` và `CEN` trong `CR1`. | Người dùng tự đọc giá trị và thăm dò cờ `CCxIF` trong vòng lặp. |
| `HAL_TIM_IC_Start_IT` | Bắt đầu đo Input Capture và kích hoạt ngắt phần cứng mỗi khi có sườn xung. | `htim`: Con trỏ handle.<br>`Channel`: Kênh bắt xung. | `HAL_StatusTypeDef` | Bật `CCxIE` trong `DIER`, bật `CCxE` trong `CCER`, bật `CEN` trong `CR1`. | Thường dùng nhất để đo tần số, độ rộng xung và cảm biến HC-SR04. |
| `HAL_TIM_IC_Stop_IT` | Dừng đo Input Capture và tắt ngắt phần cứng. | `htim`: Con trỏ handle.<br>`Channel`: Kênh bắt xung. | `HAL_StatusTypeDef` | Xóa `CCxIE` trong `DIER`, xóa `CCxE` trong `CCER`. | Dập tắt nguồn ngắt trước khi chuyển chế độ hoạt động. |
| `HAL_TIM_IC_Start_DMA` | Kích hoạt Input Capture kết hợp DMA tự động chốt mảng giá trị CCR vào SRAM. | `htim`: Con trỏ handle.<br>`Channel`: Kênh đo.<br>`pData`: Mảng nhận dữ liệu.<br>`Length`: Số mẫu. | `HAL_StatusTypeDef` | Bật `CCxDE` trong `DIER`, kích hoạt DMA Stream, bật `CCxE` và `CEN`. | Đo liên tục các xung tốc độ cao mà hoàn toàn không làm tiêu tốn CPU. |
| `HAL_TIM_ReadCapturedValue` | Đọc giá trị thời gian chốt tức thời trong thanh ghi CCRx tại thời điểm có sườn xung. | `htim`: Con trỏ handle.<br>`Channel`: Kênh đo. | `uint32_t` | Trả về trực tiếp giá trị của `TIMx->CCRx`. | Đọc thanh ghi `CCRx` sẽ tự động xóa cờ báo `CCxIF` trong `TIMx->SR`. |
| `HAL_TIM_IC_CaptureCallback` | Hàm Callback người dùng dạng `__weak`, được gọi khi có sự kiện bắt sườn xung. | `htim`: Con trỏ Timer gây ngắt. | `void` | Khối thuật toán nghiệp vụ bên trong ISR ngắt Timer. | Phân luồng kênh bằng `htim->Channel == HAL_TIM_ACTIVE_CHANNEL_x`. |
| `HAL_TIM_OC_Init` | Khởi tạo Timer ở chế độ So sánh ngõ ra (Output Compare). | `htim`: Con trỏ handle. | `HAL_StatusTypeDef` | Cấu hình Time-Base và gọi MspInit. | Dùng tạo xung Toggle tần số tùy biến hoặc kích hoạt sự kiện trễ định kỳ. |
| `HAL_TIM_OC_Start_IT` | Bắt đầu phát xung OC và cho phép ngắt khi bộ đếm đạt mốc so sánh ($CNT = CCRx$). | `htim`: Con trỏ handle.<br>`Channel`: Kênh OC. | `HAL_StatusTypeDef` | Bật `CCxIE` trong `DIER`, bật `CCxE` trong `CCER`, bật `CEN`. | Trong Callback người dùng có thể nạp mốc CCR tiếp theo để đổi tần số. |
| `HAL_TIM_OC_DelayElapsedCallback` | Hàm Callback dạng `__weak`, thực thi khi kênh Output Compare so khớp mốc thời gian. | `htim`: Con trỏ handle. | `void` | Đoạn mã thuật toán đặt trong ISR ngắt Timer. | Dùng để cập nhật mốc `CCR += Step` tạo chuỗi xung vuông độc lập. |
| `HAL_TIM_Encoder_Init` | Khởi tạo Timer hoạt động ở chế độ giải mã Bộ mã hóa quay (Encoder Interface). | `htim`: Con trỏ handle.<br>`sConfig`: Con trỏ `TIM_Encoder_InitTypeDef`. | `HAL_StatusTypeDef` | Ghi trường `SMS[2:0]` trong `TIMx->SMCR`, cấu hình bộ lọc và cực tính TI1/TI2. | Chỉ hỗ trợ trên các Timer có đủ 2 kênh TI1 và TI2 (TIM1 đến TIM5, TIM8). |
| `HAL_TIM_Encoder_Start` | Bắt đầu cho phép khối giải mã Encoder tự động đếm tăng/giảm thanh ghi CNT. | `htim`: Con trỏ handle.<br>`Channel`: `TIM_CHANNEL_ALL`. | `HAL_StatusTypeDef` | Bật `CC1E` và `CC2E` trong `CCER`, bật `CEN` trong `CR1`. | Phần cứng tự động tăng hoặc giảm CNT tùy theo chiều quay mà không cần ngắt! |
| `HAL_TIM_Encoder_Stop` | Dừng khối giải mã Encoder, đóng băng giá trị đếm vị trí hiện hành. | `htim`: Con trỏ handle.<br>`Channel`: `TIM_CHANNEL_ALL`. | `HAL_StatusTypeDef` | Tắt bit `CEN` trong `CR1`. | Dùng khi tạm dừng cơ cấu chấp hành hoặc bảo vệ vị trí. |

*Bảng 9.2 – Bảng tra cứu các hàm HAL cho Input Capture, Output Compare và Encoder.*

### 9.8.5 Các macro thông dụng cho khối Capture/Compare

Bảng 9.3 tổng hợp các macro thao tác nhanh lên thanh ghi của khối Capture/Compare và Encoder:

| Tên Macro HAL | Thao tác thanh ghi | Ý nghĩa kỹ thuật | Ví dụ ứng dụng thực tế |
|:---|:---|:---|:---|
| `__HAL_TIM_GET_COMPARE(__HANDLE__, __CHANNEL__)` | Đọc `(__HANDLE__)->Instance->CCRx` | Đọc giá trị chốt thời gian Capture hoặc giá trị so sánh Compare hiện tại. | `val = __HAL_TIM_GET_COMPARE(&htim3, TIM_CHANNEL_1);` |
| `__HAL_TIM_SET_COMPARE(__HANDLE__, __CHANNEL__, __COMPARE__)` | Ghi `(__HANDLE__)->Instance->CCRx` | Đặt mốc thời gian so sánh tiếp theo cho chế độ Output Compare Toggle. | `__HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, cur + 500);` |
| `__HAL_TIM_SET_CAPTUREPOLARITY(__HANDLE__, __CHANNEL__, __POLARITY__)` | Ghi trường `CCxP`/`CCxNP` trong `CCER` | Đổi động cực tính bắt sườn xung lúc runtime (chuyển giữa sườn lên và sườn xuống). | `__HAL_TIM_SET_CAPTUREPOLARITY(&htim3, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_FALLING);` |
| `__HAL_TIM_GET_COUNTER(__HANDLE__)` | Đọc `(__HANDLE__)->Instance->CNT` | Đọc trực tiếp vị trí góc quay / số xung Encoder hiện tại. | `int16_t encoder_pos = (int16_t)__HAL_TIM_GET_COUNTER(&htim3);` |
| `__HAL_TIM_SET_COUNTER(__HANDLE__, __VAL__)` | Ghi `(__HANDLE__)->Instance->CNT` | Reset vị trí Encoder về 0 (Home position) hoặc đặt mốc tọa độ ban đầu. | `__HAL_TIM_SET_COUNTER(&htim3, 0);` |
| `__HAL_TIM_CLEAR_FLAG(__HANDLE__, __FLAG__)` | Ghi `TIMx->SR = ~(__FLAG__)` | Xóa cờ trạng thái Capture (`TIM_FLAG_CC1..4`) hoặc cờ tràn chu kỳ (`TIM_FLAG_UPDATE`). | `__HAL_TIM_CLEAR_FLAG(&htim3, TIM_FLAG_CC1);` |
| `__HAL_TIM_IS_TIM_COUNTING_DOWN(__HANDLE__)` | Đọc bit `DIR` trong `TIMx->CR1` | Xác định chiều quay tức thời của Encoder (1: Quay lùi, 0: Quay tiến). | `if (__HAL_TIM_IS_TIM_COUNTING_DOWN(&htim3)) { ... }` |

*Bảng 9.3 – Danh mục các macro thông dụng cho khối Capture/Compare.*

### 9.8.6 Các lỗi thường gặp khi lập trình IC, OC và Encoder với HAL

Các lỗi hay gặp được tóm tắt ở mục 9.10.2. Bảng gỡ rối đầy đủ nằm ở Phụ lục C (mục C.9).

---

## 9.9 Các bài ứng dụng

Các bài dưới đây dùng thư viện HAL trên kit F4VE. Bảng 9.4 tóm tắt chân sử dụng.

*Bảng 9.4 – Phân bổ chân cho các bài ứng dụng của chương*

| Bài | Chân | Timer, kênh | AF | Thiết bị | Ghi chú |
|:---|:---|:---|:---|:---|:---|
| **9.9.1 PWM Input** | `PC6` | TIM3_CH1 (TI1) | AF2 | Nguồn xung ngoài hoặc PD12 (loopback) | PD12 là TIM4_CH1 phát PWM 1 kHz, nối dây sang PC6 |
| **9.9.2 HC-SR04** | `PC6` (Echo), `PB1` (Trig) | TIM3_CH1 | AF2 | Module HC-SR04 | Echo qua cầu phân áp; PB1 nối đèn nền TFT, không cắm màn hình khi làm bài |
| **9.9.3 Encoder** | `PC6`, `PC7` | TIM3_CH1, CH2 | AF2 | Encoder quang | Cần điện trở kéo lên |
| **9.9.4 OC Toggle** | `PA6`, `PA7` | TIM3_CH1, CH2 | AF2 | LED D1, LED D3 trên kit | Sáng khi mức thấp |

### 9.9.1 Ứng dụng 1: Đo đồng thời tần số và hệ số đầy bằng PWM Input Mode

Chân `PC6` (`TIM3_CH1`) là ngõ vào tín hiệu PWM cần đo. Không dùng `PA6` vì `PA6` nối LED D1 trên kit.

> [!NOTE] **Tự kiểm tra không cần thiết bị ngoài:**
> Kit F4VE có chân `PD12` (`TIM4_CH1`). Dùng TIM4 phát PWM $1\text{ kHz}$ trên PD12 (xem Lab 09A), nối một dây từ PD12 sang PC6 rồi đối chiếu kết quả đo.

Handle `htim3` là biến toàn cục. Dùng chung hàm `HAL_TIM_IC_MspInit()` ở mục 9.8.2 để cấu hình chân PC6 và ngắt.

```c
extern TIM_HandleTypeDef htim3;

/**
 * @brief Khởi tạo chế độ PWM Input trên TIM3 (CH1: Period, CH2: Pulse Width)
 */
void PWM_Input_Mode_Init(void) {
    TIM_SlaveConfigTypeDef sSlaveConfig = {0};
    TIM_IC_InitTypeDef sConfigIC = {0};

    htim3.Instance = TIM3;
    htim3.Init.Prescaler = 83; // Nhịp đếm 1 MHz (1 us/tick)
    htim3.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim3.Init.Period = 0xFFFF;
    htim3.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    HAL_TIM_IC_Init(&htim3);

    /* 1. Kênh 1 bắt sườn lên (TI1FP1), đo chu kỳ */
    sConfigIC.ICPolarity = TIM_INPUTCHANNELPOLARITY_RISING;
    sConfigIC.ICSelection = TIM_ICSELECTION_DIRECTTI;
    sConfigIC.ICPrescaler = TIM_ICPSC_DIV1;
    sConfigIC.ICFilter = 0x02;
    HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_1);

    /* 2. Kênh 2 bắt sườn xuống, lấy chéo từ TI1, đo độ rộng xung */
    sConfigIC.ICPolarity = TIM_INPUTCHANNELPOLARITY_FALLING;
    sConfigIC.ICSelection = TIM_ICSELECTION_INDIRECTTI;
    HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_2);

    /* 3. Slave Mode Reset, nguồn kích là sườn lên TI1FP1 */
    sSlaveConfig.SlaveMode = TIM_SLAVEMODE_RESET;
    sSlaveConfig.InputTrigger = TIM_TS_TI1FP1;
    sSlaveConfig.TriggerPolarity = TIM_TRIGGERPOLARITY_RISING;
    sSlaveConfig.TriggerFilter = 0x02;
    HAL_TIM_SlaveConfigSynchro(&htim3, &sSlaveConfig);

    /* 4. Khởi động hai kênh: kênh 1 có ngắt, kênh 2 chạy nền */
    HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1);
    HAL_TIM_IC_Start(&htim3, TIM_CHANNEL_2);
}

volatile uint32_t gu32_Period = 0;
volatile uint32_t gu32_DutyTicks = 0;
volatile float gf_DutyPercent = 0.0f;
volatile uint32_t gu32_PWMFreq = 0;

void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM3 && htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1) {
        gu32_Period = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);    // Chu kỳ (tick)
        gu32_DutyTicks = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_2); // Độ rộng xung (tick)
        if (gu32_Period > 0) {
            gf_DutyPercent = ((float)gu32_DutyTicks * 100.0f) / (float)gu32_Period;
            gu32_PWMFreq = 1000000U / gu32_Period;
        }
    }
}
```

### 9.9.2 Ứng dụng 2: Đo khoảng cách bằng cảm biến siêu âm HC-SR04

Cảm biến HC-SR04 hoạt động như sau:
1. Vi điều khiển phát một xung mức cao tối thiểu $10\ \mu\text{s}$ trên chân Trig.
2. Cảm biến phát chùm sóng siêu âm $40\text{ kHz}$ và kéo chân Echo lên mức cao.
3. Chân Echo giữ mức cao cho đến khi nhận được sóng phản xạ.
4. Thời gian Echo ở mức cao ($T_{\text{echo}}$) tỷ lệ với quãng đường sóng âm đi (đi và về). Khoảng cách $S$ (cm) được tính theo công thức:

$$S\ (\text{cm}) = \frac{T_{\text{echo}}\ (\mu\text{s}) \times 0{,}0343}{2} \approx \frac{T_{\text{echo}}\ (\mu\text{s})}{58}$$

Nối chân trên kit F4VE:

| HC-SR04 | Chân kit | Ghi chú |
|:---|:---|:---|
| **VCC** | 5V (header) | Chân 5V của kit nối trực tiếp với 5 V của cổng USB |
| **GND** | GND | Nối chung |
| **Trig** | PB1 (GPIO ngõ ra) | PB1 cũng nối đèn nền màn hình TFT, không cắm màn hình khi làm bài. Có thể thay bằng chân GPIO khác, ví dụ PC0 |
| **Echo** | PC6 (TIM3_CH1) | Qua cầu phân áp $1\text{ k}\Omega$ và $2\text{ k}\Omega$ (xem Lab 09A, mục 1.3) để hạ $5\text{ V}$ xuống khoảng $3{,}3\text{ V}$ |

Hàm `Delay_us()` dùng TIM6 ở mục 7.3.7 (Chương 7) để tạo xung Trigger $10\ \mu\text{s}$. Vòng lặp `__NOP()` không đủ chính xác vì phụ thuộc xung nhịp và mức tối ưu của trình biên dịch. Cấu hình Timer và chân PC6 giống mục 9.8.2 (`htim3`, Prescaler $= 83$).

```c
#define TRIG_PIN  GPIO_PIN_1
#define TRIG_PORT GPIOB

volatile uint16_t echo_start = 0;
volatile uint16_t echo_end = 0;
volatile uint32_t echo_width_us = 0;
volatile float distance_cm = 0.0f;
volatile uint8_t is_measuring = 0;

/**
 * @brief Phát xung Trigger 10 us kích hoạt HC-SR04
 */
void HCSR04_Trigger(void) {
    HAL_GPIO_WritePin(TRIG_PORT, TRIG_PIN, GPIO_PIN_SET);
    Delay_us(10); // Hàm trễ bằng TIM6 (Chương 7)
    HAL_GPIO_WritePin(TRIG_PORT, TRIG_PIN, GPIO_PIN_RESET);
}

/**
 * @brief Callback Input Capture: đo độ rộng xung Echo trên PC6 (TIM3_CH1)
 */
void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM3 && htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1) {
        if (is_measuring == 0) {
            /* 1. Bắt được sườn lên của Echo: lưu mốc, đổi sang bắt sườn xuống */
            echo_start = (uint16_t)HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
            __HAL_TIM_SET_CAPTUREPOLARITY(htim, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_FALLING);
            is_measuring = 1;
        } else {
            /* 2. Bắt được sườn xuống của Echo: tính độ rộng, đổi lại sang bắt sườn lên */
            echo_end = (uint16_t)HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
            echo_width_us = (uint16_t)(echo_end - echo_start);
            distance_cm = (float)echo_width_us / 58.0f;
            __HAL_TIM_SET_CAPTUREPOLARITY(htim, TIM_CHANNEL_1, TIM_INPUTCHANNELPOLARITY_RISING);
            is_measuring = 0;
        }
    }
}

int main(void) {
    /* ... HAL_Init(), SystemClock_Config(), MX_TIM3_Init(), TIM6 cho Delay_us(), GPIO cho PB1 ... */
    HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1);

    while (1) {
        HCSR04_Trigger();
        HAL_Delay(60); // Chu kỳ đo tối thiểu khoảng 60 ms
    }
}
```

> [!NOTE] **Lưu ý:**
> Nếu không có vật cản, Echo có thể không trở về mức thấp trong khoảng thời gian dài và biến `is_measuring` giữ giá trị 1. Nên thêm cơ chế hết thời gian chờ (timeout) khoảng $38\text{ ms}$ để đặt lại `is_measuring` và cực tính bắt sườn lên.

### 9.9.3 Ứng dụng 3: Đọc encoder quay (vị trí và vận tốc động cơ DC)

Cấu hình TIM3 ở Encoder Mode 3 (đếm $\times 4$). Chân `PC6` là Phase A (`TIM3_CH1`) và chân `PC7` là Phase B (`TIM3_CH2`), cả hai ở AF2. Encoder dùng ngõ ra cực góp hở (open-collector) cần điện trở kéo lên, nên cấu hình `GPIO_PULLUP` hoặc dùng điện trở ngoài. Hai chân này không nối thiết bị nào trên kit F4VE.

```c
TIM_HandleTypeDef htim3; // Biến toàn cục

/**
 * @brief Khởi tạo TIM3 chế độ giải mã Encoder x4
 */
void MX_TIM3_Encoder_Init(void) {
    TIM_Encoder_InitTypeDef sConfig = {0};

    htim3.Instance = TIM3;
    htim3.Init.Prescaler = 0; // Không chia tần, nhận từng xung
    htim3.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim3.Init.Period = 0xFFFF; // Đếm tràn tự do 16-bit
    htim3.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;

    sConfig.EncoderMode = TIM_ENCODERMODE_TI12; // Chế độ x4
    sConfig.IC1Polarity = TIM_ICPOLARITY_RISING;
    sConfig.IC1Selection = TIM_ICSELECTION_DIRECTTI;
    sConfig.IC1Prescaler = TIM_ICPSC_DIV1;
    sConfig.IC1Filter = 0x05; // Lọc gai nhiễu điện

    sConfig.IC2Polarity = TIM_ICPOLARITY_RISING;
    sConfig.IC2Selection = TIM_ICSELECTION_DIRECTTI;
    sConfig.IC2Prescaler = TIM_ICPSC_DIV1;
    sConfig.IC2Filter = 0x05;

    HAL_TIM_Encoder_Init(&htim3, &sConfig); // Gọi HAL_TIM_Encoder_MspInit()
    HAL_TIM_Encoder_Start(&htim3, TIM_CHANNEL_ALL);
}

/**
 * @brief Cấp xung nhịp và cấu hình chân PC6, PC7 (AF2, kéo lên)
 */
void HAL_TIM_Encoder_MspInit(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM3) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};

        __HAL_RCC_TIM3_CLK_ENABLE();
        __HAL_RCC_GPIOC_CLK_ENABLE();

        GPIO_InitStruct.Pin = GPIO_PIN_6 | GPIO_PIN_7;
        GPIO_InitStruct.Mode = GPIO_MODE_AF_PP;
        GPIO_InitStruct.Pull = GPIO_PULLUP;
        GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
        GPIO_InitStruct.Alternate = GPIO_AF2_TIM3;
        HAL_GPIO_Init(GPIOC, &GPIO_InitStruct);
    }
}

/* Các biến lưu vị trí và vận tốc */
volatile int32_t s32_TotalPositionTicks = 0;
volatile float gf_MotorRPM = 0.0f;

#define ENCODER_PPR       334    // Số xung danh định của encoder (theo datasheet)
#define GEAR_RATIO        30     // Tỷ số truyền hộp số giảm tốc
#define SAMPLE_TIME_SEC   0.05f  // Thời gian lấy mẫu 50 ms

/**
 * @brief Tính vận tốc, gọi định kỳ 50 ms (ví dụ trong Callback của TIM6, Chương 7)
 */
void Calculate_Motor_Speed_Periodic(void) {
    /* 1. Đọc CNT bằng kiểu có dấu để nhận biết chiều quay */
    int16_t current_cnt = (int16_t)__HAL_TIM_GET_COUNTER(&htim3);

    /* 2. Đưa CNT về 0 cho chu kỳ đo tiếp theo */
    __HAL_TIM_SET_COUNTER(&htim3, 0);

    /* 3. Cộng dồn vị trí */
    s32_TotalPositionTicks += current_cnt;

    /* 4. Vận tốc trục ra hộp số (RPM): số xung mỗi vòng = PPR x 4 x GEAR_RATIO */
    float ticks_per_rev = (float)(ENCODER_PPR * 4 * GEAR_RATIO);
    gf_MotorRPM = ((float)current_cnt / ticks_per_rev) * (60.0f / SAMPLE_TIME_SEC);
}
```

### 9.9.4 Ứng dụng 4: Phát hai tần số độc lập bằng OC Toggle trên LED D1 và LED D3

Dùng Kênh 1 và Kênh 2 của TIM3 ở chế độ OC Toggle để nháy hai LED có sẵn trên kit với hai tần số khác nhau, mà không đổi ARR:
- **Kênh 1 (`PA6`, LED D1):** nháy $1\text{ Hz}$.
- **Kênh 2 (`PA7`, LED D3):** nháy $2\text{ Hz}$.

Chọn $PSC = 8399$ (nhịp đếm $10\text{ kHz}$, mỗi bước $0{,}1\text{ ms}$). Ngõ ra đảo mỗi $\Delta_{\text{ticks}}$ bước nên:
- Kênh 1: $\Delta_1 = 5000$ bước ($0{,}5\text{ s}$), chu kỳ nháy $1\text{ s}$ ($1\text{ Hz}$).
- Kênh 2: $\Delta_2 = 2500$ bước ($0{,}25\text{ s}$), chu kỳ nháy $0{,}5\text{ s}$ ($2\text{ Hz}$).

```c
volatile uint16_t delta_ch1 = 5000; // Đảo mỗi 0,5 s -> nháy 1 Hz
volatile uint16_t delta_ch2 = 2500; // Đảo mỗi 0,25 s -> nháy 2 Hz

void TIM3_OC_Toggle_Init(void) {
    /* 1. Cấp xung nhịp cho GPIOA và TIM3 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;

    /* 2. PA6, PA7: Alternate Function AF2 (TIM3_CH1, TIM3_CH2) */
    GPIOA->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOA->MODER |=  ((2U << (6 * 2)) | (2U << (7 * 2)));
    GPIOA->AFR[0] &= ~((0xFU << (6 * 4)) | (0xFU << (7 * 4)));
    GPIOA->AFR[0] |=  ((2U << (6 * 4)) | (2U << (7 * 4)));

    /* 3. Time-Base: 84 MHz / 8400 = 10 kHz, ARR = 0xFFFF (chạy tự do) */
    TIM3->PSC = 8399;
    TIM3->ARR = 0xFFFF;

    /* 4. Kênh 1 và Kênh 2: OCxM = 011 (Toggle), bật ngõ ra */
    TIM3->CCMR1 &= ~(TIM_CCMR1_OC1M | TIM_CCMR1_OC2M);
    TIM3->CCMR1 |=  (3U << TIM_CCMR1_OC1M_Pos) | (3U << TIM_CCMR1_OC2M_Pos);
    TIM3->CCER  |=  TIM_CCER_CC1E | TIM_CCER_CC2E;
    TIM3->CCR1   = delta_ch1;
    TIM3->CCR2   = delta_ch2;

    /* 5. Nạp PSC, xóa cờ, bật ngắt so sánh cho cả hai kênh */
    TIM3->EGR  = TIM_EGR_UG;
    TIM3->SR   = 0;
    TIM3->DIER |= (TIM_DIER_CC1IE | TIM_DIER_CC2IE);
    NVIC_EnableIRQ(TIM3_IRQn);

    TIM3->CR1 |= TIM_CR1_CEN;
}

void TIM3_IRQHandler(void) {
    if (TIM3->SR & TIM_SR_CC1IF) {
        TIM3->SR &= ~TIM_SR_CC1IF; // Xóa cờ
        TIM3->CCR1 += delta_ch1;   // Mốc đảo kế tiếp của kênh 1
    }
    if (TIM3->SR & TIM_SR_CC2IF) {
        TIM3->SR &= ~TIM_SR_CC2IF;
        TIM3->CCR2 += delta_ch2;   // Mốc đảo kế tiếp của kênh 2
    }
}
```

Với $PSC = 83$ (nhịp đếm $1\text{ MHz}$) và $\Delta$ nhỏ (ví dụ $500$ và $250$) hai kênh phát $1\text{ kHz}$ và $2\text{ kHz}$. Khi đó dùng Oscilloscope, vì tần số này mắt không phân biệt được.

> [!NOTE] **Lưu ý:**
> Ngắt phải cập nhật CCRx trước khi bộ đếm đi hết $\Delta_{\text{ticks}}$ bước. Nếu ISR chậm hơn, xung ngõ ra bị lệch pha.

---

## 9.10 Tổng kết và lỗi thường gặp

### 9.10.1 Tóm tắt chương

- **Khối Capture/Compare hai chiều:** CCRx là mốc so sánh ở chế độ ngõ ra và là thanh ghi chốt (chỉ đọc đối với CPU) ở chế độ ngõ vào.
- **Output Compare:** Tám chế độ OCxM. Chế độ Toggle tạo sóng vuông Duty 50%, $f = \dfrac{F_{\text{TIMCLK}}}{2 (PSC + 1) \Delta_{\text{ticks}}}$. OPM phát một xung sau mỗi lần kích.
- **Input Capture:** Bốn tầng xử lý ngõ vào (lọc số, chọn sườn, chia tần, chốt). Chu kỳ $\Delta\mathrm{Ticks} = t_2 - t_1$ (ép kiểu `uint16_t` trong C) khi tràn tối đa một lần. Sai số khoảng $1/\Delta\mathrm{Ticks}$.
- **Bộ lọc số:** Chỉ loại gai nhiễu cỡ micro giây, không thay thế debounce cho nút nhấn.
- **PWM Input Mode:** Một chân, hai kênh (Direct và Indirect), TS = 101b, SMS = 100b. $f = F_{\text{CNT}} / CCR1$, $D = CCR2 / CCR1$.
- **Encoder:** Ba chế độ giải mã (X2 theo TI1, X2 theo TI2, X4). Đọc CNT bằng kiểu `int16_t` để có dấu. $\mathrm{RPM} = \dfrac{\Delta\mathrm{Count} \times 60}{4 \times PPR \times T_s}$.
- **Chân trên kit F4VE:** PA6, PA7 nối LED D1, D3; PB1 nối đèn nền TFT; PB0, PB3 đến PB5 nối Flash; PB3 đến PB8 nối header nRF24L01. Dùng PC6, PC7 cho ngõ vào Timer.

### 9.10.2 Lỗi thường gặp

| Hiện tượng | Nguyên nhân | Cách khắc phục |
|:---|:---|:---|
| **Cấp tín hiệu vào nhưng không vào ngắt Capture** | Chưa cấp xung nhịp GPIO, Timer; sai mã AF; chưa bật CCxE; chưa gọi `HAL_TIM_IC_Start_IT()`; thiếu `TIMx_IRQHandler()` hoặc chưa bật NVIC. | Kiểm tra lần lượt các mục trên. |
| **Tần số đo chập chờn** | Gai nhiễu điện trên đường tín hiệu. | Bật bộ lọc số ICxF (ví dụ 0x3 hoặc 0x5). Tiếp điểm nút nhấn cần mạch chống dội riêng. |
| **Giá trị đo tăng vọt gần 0xFFFF hoặc âm** | Bộ đếm tràn giữa hai mốc chụp, tính bằng int có dấu. | Dùng `uint16_t` và phép trừ không dấu. |
| **Kết quả đo sai đúng 2 lần** | Quên mạch nhân đôi xung nhịp Timer của bus APB. | Dùng $84\text{ MHz}$ (APB1) hoặc $168\text{ MHz}$ (APB2). |
| **Cờ CCxOF liên tục bật** | ISR chạy lâu hoặc tần số xung quá cao. | Rút gọn ISR, dùng bộ chia ICxPSC hoặc DMA. |
| **HC-SR04 trả về 0 hoặc giá trị cực đại** | Xung Trigger ngắn hơn $10\ \mu\text{s}$; không đổi cực tính sang sườn xuống; Echo 5 V chưa phân áp; chu kỳ đo dưới $60\text{ ms}$. | Dùng `Delay_us(10)`, đổi cực tính trong Callback, thêm cầu phân áp, đo mỗi $60\text{ ms}$. |
| **Encoder: CNT đứng yên, sai chiều hoặc nhảy 65535** | Chưa gọi `HAL_TIM_Encoder_Start()`; hai pha A, B nối ngược; chưa ép kiểu `int16_t`; thiếu điện trở kéo lên. | Gọi Start; đổi dây A, B hoặc cực tính; ép kiểu có dấu; bật `GPIO_PULLUP`. |
| **PWM Input Mode không đo được** | Kênh đo độ rộng không ở chế độ INDIRECTTI; sai TS hoặc SMS. | Kênh 1 DIRECTTI, kênh 2 INDIRECTTI; TS = TI1FP1; SMS = Reset. |
| **Phép đo ảnh hưởng LED hoặc thiết bị khác trên kit** | Dùng chân đã nối thiết bị (PA6, PA7, PB1, PB0, PB3 đến PB8, bus FSMC). | Chọn chân theo bảng 9.4, ví dụ PC6, PC7. |

*Bảng gỡ rối đầy đủ nằm ở Phụ lục C (mục C.9).*

---

## 9.11 Câu hỏi ôn tập và bài tập

*Đáp án và gợi ý nằm ở Phụ lục B (mục B.9).*

### A. Câu hỏi trắc nghiệm

**Câu 1.** Ở chế độ Input Capture, thanh ghi `TIMx_CCRx`:
- A. CPU ghi giá trị mốc so sánh vào
- B. Phần cứng chép CNT vào khi có sườn xung, CPU chỉ đọc
- C. Chỉ dùng được ở chế độ PWM
- D. Chỉ có ở TIM1 và TIM8

**Câu 2.** Với CKD = 00, $F_{\text{CK-INT}} = 84\text{ MHz}$, ICxF = 1111b, thời gian lọc là:
- A. khoảng $3{,}05\ \mu\text{s}$
- B. khoảng $95\text{ ns}$
- C. khoảng $12{,}2\ \mu\text{s}$
- D. khoảng $30\ \mu\text{s}$

**Câu 3.** Chế độ OC Toggle, $F_{\text{TIMCLK}} = 84\text{ MHz}$, $PSC = 83$, $ARR = 999$ (đếm lên, so khớp một lần mỗi chu kỳ). Tần số ngõ ra là:
- A. 1 kHz
- B. 500 Hz
- C. 250 Hz
- D. 2 kHz

**Câu 4.** Trong PWM Input Mode, bộ điều khiển tớ được đặt ở SMS bằng:
- A. 001b
- B. 100b (Reset Mode)
- C. 110b (Trigger Mode)
- D. 111b (External Clock Mode 1)

**Câu 5.** HC-SR04 có $T_{\text{echo}} = 2320\ \mu\text{s}$. Khoảng cách ước tính là:
- A. 20 cm
- B. 40 cm
- C. 80 cm
- D. 2320 cm

**Câu 6.** Encoder $PPR = 500$ ở chế độ $\times 4$, số xung CNT mỗi vòng quay là:
- A. 500
- B. 1000
- C. 2000
- D. 4000

**Câu 7.** Hai mốc chụp `uint16_t` là $t_1 = 65000$ và $t_2 = 100$ (tràn một lần). Phép tính `(uint16_t)(t2 - t1)` cho kết quả:
- A. 64900
- B. 636
- C. 65536
- D. −64900

**Câu 8.** Cờ `CCxOF` (Overcapture) được đặt khi:
- A. Bộ đếm tràn
- B. Có sự kiện Capture mới trong khi cờ CCxIF đang bằng 1 và chưa đọc CCRx
- C. Ngõ ra PWM đạt 100%
- D. Timer bị dừng bởi debug

---

### B. Câu hỏi lý thuyết

**Câu 9.** Phân tích sự khác biệt giữa Output Compare và Input Capture về chiều truyền dữ liệu của thanh ghi `TIMx_CCRx`.

**Câu 10.** Vì sao chế độ OC Toggle (`OCxM = 011`) giữ Duty đúng $50\%$ khi CPU bận nhiều tác vụ, còn PWM thông thường thì không bị ảnh hưởng đến độ rộng xung nhưng cần cập nhật CCR đúng lúc?

**Câu 11.** Trình bày vai trò của bốn tầng xử lý trong khối Input Capture: lọc số (`ICxF`), chọn sườn (`CCxP`/`CCxNP`), bộ chia tần (`ICxPSC`) và chọn kênh (`CCxS`).

**Câu 12.** Giải thích vì sao phép tính `(uint16_t)(t2 - t1)` khử được lỗi tràn khi $t_2 < t_1$. Phép tính này không còn đúng trong trường hợp nào?

**Câu 13.** Vẽ sơ đồ luồng tín hiệu và giải thích cách PWM Input Mode dùng một chân TI1 để đo cả chu kỳ và độ rộng xung mà không cần đổi cực tính trong ngắt.

**Câu 14.** So sánh ba chế độ giải mã của Encoder Interface (Encoder Mode 1, 2, 3). Vì sao chế độ $\times 4$ được ưu tiên khi cần độ phân giải vị trí cao?

**Câu 15.** Nêu các điểm cần lưu ý về chân trên kit F4VE khi dùng Timer: PA6, PA7 (LED D1, D3), PB1 (đèn nền TFT), PB0 và PB3 đến PB5 (Flash W25Q16), PB6 đến PB8 (header nRF24L01), PA0 (nút WK_UP).

**Câu 16.** Vì sao chân Echo của HC-SR04 cần mạch phân áp khi nối vào vi điều khiển STM32F4?

---

### C. Bài tập tính toán

**Bài 1 (Đo tần số bằng Input Capture).** TIM2 trên STM32F407 có $f_{\text{TIMCLK}} = 84\text{ MHz}$, $PSC = 83$. Kênh 1 bắt sườn lên của một tín hiệu sóng vuông. Mốc bắt thứ nhất $t_1 = 1000$ tick, mốc bắt thứ hai $t_2 = 3500$ tick.
- a) Tính tần số đếm $f_{\text{cnt}}$ và thời gian mỗi tick.
- b) Tính chu kỳ $T$ và tần số $f_{\text{in}}$ của tín hiệu vào.

**Bài 2 (Khoảng cách bằng HC-SR04).** Timer đếm $1\ \mu\text{s}$ mỗi tick. Thời gian mức cao của Echo là $t_{\text{echo}} = 2900\ \mu\text{s}$. Vận tốc âm thanh $v = 340\text{ m/s}$.
- a) Tính khoảng cách $S$ theo công thức vật lý.
- b) Kiểm tra bằng công thức $S\ (\text{cm}) = t_{\text{echo}}\ (\mu\text{s}) / 58$.

**Bài 3 (Vận tốc động cơ bằng encoder).** Encoder quang $N = 500$ xung/vòng (PPR), hai kênh A, B vào Timer ở chế độ $\times 4$. Cứ $\Delta t = 50\text{ ms}$ đọc CNT một lần, được $\Delta CNT = 1000$ xung.
- a) Tính số xung đếm trong một vòng quay ở chế độ $\times 4$.
- b) Tính vận tốc quay (RPM).

**Bài 4 (PWM Input Mode).** TIM3 đếm $1\text{ MHz}$. Sau khi đo, $CCR1 = 2000$ và $CCR2 = 500$. Tính chu kỳ, tần số và hệ số đầy của tín hiệu vào.

**Bài 5 (Chọn PSC để đo tần số thấp).** TIM3 ($84\text{ MHz}$, 16-bit) cần đo tín hiệu có tần số thấp nhất $1\text{ Hz}$ bằng Input Capture. Tìm giá trị PSC nhỏ nhất phù hợp và tần số thấp nhất thực tế đo được.

**Bài 6 (Sai số khi đo tần số).** Đo tín hiệu $10\text{ kHz}$ với nhịp đếm $1\text{ MHz}$. Tính sai số tương đối ước tính. Cần nhịp đếm bao nhiêu để sai số nhỏ hơn $0{,}1\%$?

**Bài 7 (OC Toggle).** TIM3 chạy với $PSC = 8399$, $ARR = 0xFFFF$. Tính $\Delta_{\text{ticks}}$ để một kênh nháy $4\text{ Hz}$ (ngõ ra đảo mỗi lần so khớp).

---

### D. Bài tập lập trình

- **Bài L1 (loopback đo tần số và duty):** Dùng TIM4 phát PWM $1\text{ kHz}$, duty $30\%$ trên PD12 (`TIM4_CH1`). Nối dây từ PD12 sang PC6. Dùng TIM3 Input Capture (đổi sườn trong Callback) đo tần số và duty, so sánh với giá trị đã phát.
- **Bài L2 (PWM Input Mode):** Làm lại bài L1 bằng PWM Input Mode (mục 9.9.1). So sánh sai số và tải của CPU với cách đổi sườn.
- **Bài L3 (OC Toggle):** Viết chương trình bằng thanh ghi để LED D1 (PA6) nháy $1\text{ Hz}$ và LED D3 (PA7) nháy $2\text{ Hz}$ (mục 9.9.4). Dùng nút K1 (PE3) để đổi nhanh gấp đôi tần số nháy của cả hai LED. K1 tích cực mức thấp.
- **Bài L4 (HC-SR04 và LED cảnh báo):** Đo khoảng cách bằng HC-SR04 (mục 9.9.2). LED D3 (PA7) sáng khi khoảng cách nhỏ hơn $20\text{ cm}$ (LED sáng khi chân ở mức thấp). Nút WK_UP (PA0) bật hoặc tắt chức năng cảnh báo.

---

## 9.12 Tài liệu tham khảo

1. **STMicroelectronics, RM0090 Reference Manual:** Các chương *General-purpose timers (TIM2 đến TIM5)*, *Advanced-control timers (TIM1 và TIM8)*, *General-purpose timers (TIM9 đến TIM14)*. Các mục *Input capture mode*, *PWM input mode*, *Output compare mode*, *One-pulse mode*, *Encoder interface mode*. Các thanh ghi `TIMx_CCMR1`, `TIMx_CCMR2`, `TIMx_CCER`, `TIMx_SMCR`.
2. **STMicroelectronics, Datasheet STM32F407xx:** Bảng *Alternate function mapping* cho các chân `TIMx_CHy`.
3. **STMicroelectronics, UM1725:** Các hàm `HAL_TIM_IC_*`, `HAL_TIM_OC_*`, `HAL_TIM_Encoder_*`.
4. **Tài liệu cảm biến siêu âm HC-SR04:** Xung Trigger tối thiểu $10\ \mu\text{s}$, khoảng đo 2 cm đến 400 cm.
5. **Tài liệu kit STM32 F4VE V2.0 (STM32F407VET6):** LED D1 (PA6), D3 (PA7); nút WK_UP (PA0), K0 (PE4), K1 (PE3). Chân đã nối thiết bị: Flash W25Q16 (PB0, PB3 đến PB5), nền TFT (PB1), bus FSMC, thẻ SD, header nRF24L01.

---

> [!NOTE]
> Xem [Lab 09A: Input Capture đo tần số, độ rộng xung và khoảng cách HC-SR04](../Thuc_Hanh/Lab_09A_Input_Capture_Do_Tan_So_Va_Do_Rong_Xung_HC_SR04.md) để thực hành đo tần số một xung phát ra từ kit, sau đó đo khoảng cách bằng cảm biến siêu âm HC-SR04.

**Thẻ liên kết chủ đề:** #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_09 #input_capture #output_compare #pwm_input #encoder #hc_sr04 #bare_metal #hal

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 8: Điều chế độ rộng xung (PWM) và Ứng dụng](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 10: Bộ chuyển đổi tương tự - số (ADC) và DAC →](Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md)
