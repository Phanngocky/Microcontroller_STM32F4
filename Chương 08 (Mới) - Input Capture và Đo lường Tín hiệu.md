> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 07: Output Compare và Điều chế độ rộng xung PWM](Chương%2007%20(Mới)%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 09: Tích hợp Kiến thức và Kỹ thuật Debugger trong Lập trình STM32F4 →](Chương%2009%20(Mới)%20-%20Tích%20hợp%20kiến%20thức%20và%20Kỹ%20thuật%20Debugger%20trong%20Lập%20trình%20STM32F4.md)

---

# Chương 8: Input Capture và Đo lường Tín hiệu

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Hoàn thiện mảnh ghép cuối cùng của cụm mô-đun **Timer (Chương 06 – Chương 07 – Chương 08)** trong thời lượng **Buổi 12**, chương này tập trung vào nhánh đầu vào **Input Capture** của khối Capture/Compare trên **STM32F407VET6**. Nội dung trọng tâm trả lời câu hỏi xuyên suốt: *vi điều khiển xác định chính xác thời điểm xuất hiện cạnh tín hiệu bên ngoài như thế nào và sử dụng các mốc bộ đếm chốt được để đo chu kỳ, tần số, độ rộng xung (`T_HIGH`) và `Duty Cycle` ra sao?* Chương bao gồm cấu trúc 4 tầng tiền xử lý ngõ vào (`ICxF`, `CCxP/CCxNP`, `ICxPSC`, chốt `CCRx` và cờ `CCxIF`/`CCxOF`), thuật toán đo và xử lý tràn bộ đếm (tối đa 1 lần tràn cho cả `ARR = 65 535` và `ARR` tùy chỉnh), kỹ thuật đổi cực tính đo `Duty Cycle`, ước lượng sai số lượng tử hóa, lập trình thống nhất bằng **CMSIS** và **HAL** trên bài toán chuẩn **`TIM3_CH1` (`PC6`)**, kiểm chứng **Debugger (`D8.1–D8.6`)** và **bài tập tích hợp cuối cụm Timer (`TIM4` phát PWM → `TIM3` đo lại)**. Các nội dung nâng cao như **xử lý tràn nhiều lần (`≥ 2`)** và **PWM Input Mode** được bố trí ở mục đọc thêm cuối chương.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có thể:
> 1. Giải thích bản chất **Input Capture** (ghi nhận thời điểm cạnh tín hiệu số bằng phần cứng) và phân biệt rõ chiều dòng dữ liệu của `TIMx_CCRx` giữa **Output Compare** (Chương 07) và **Input Capture** (Chương 08).
> 2. Trình bày vai trò 4 tầng xử lý ngõ vào (`ICxF`, `CCxP/CCxNP`, `ICxPSC`, chốt `CCRx`), phân biệt rõ **`PSC` – `ICxPSC` – `ICxF`** và phân biệt **Timer Overflow (`UIF`)** với **Input Overcapture (`CCxOF`)**.
> 3. Tính đúng chu kỳ, tần số, độ rộng xung (`T_HIGH`) và `Duty Cycle` từ các mốc chụp `CCRx` (bao gồm trường hợp không tràn và tràn tối đa 1 lần với `ARR = 65 535` hoặc `ARR` tùy chỉnh); nhận biết giới hạn đo và ước lượng sai số lượng tử hóa.
> 4. Tự cấu hình Input Capture bằng **STM32Cube HAL** (cả Polling có timeout và Interrupt) làm phương pháp triển khai chính, đối chiếu thanh ghi **CMSIS** (`CCMR1`, `CCER`, `CCR1`, `SR`, `DIER`) và kiểm chứng trên **Debugger (`D8.1–D8.6`)**.
> 5. Thực hiện bài tích hợp **hai Timer (`TIM4` phát PWM → `TIM3` đo bằng Input Capture)** trên Kit F4VE; hiểu ở mức mở rộng nguyên lý **PWM Input Mode** và phương án xử lý tràn nhiều lần.

> [!NOTE] **Kiến thức tiên quyết và liên kết chương (Buổi 12):**
> - **Kế thừa từ Chương 06 & 07:** Khối Time-Base (`TIMCLK = 84 MHz` trên `APB1`, `PSC = 83 → f_CNT = 1 MHz`, `1 tick = 1 µs`, `CNT`, `ARR`, `UEV/UIF`) từ Chương 06 và kiến trúc kênh Capture/Compare (`CNT`–`CCRx`) cùng tín hiệu PWM `1 kHz` (`TIM4`) từ Chương 07.
> - **Kế thừa từ Chương 03 & 05:** Cấu hình chân GPIO ở chế độ **Alternate Function (`AF2`)** và nguyên tắc xử lý ngắt NVIC (giữ ISR ngắn gọn, xử lý chia sẻ dữ liệu an toàn và đẩy tính toán/hiển thị về `main()`).
> - **Chuẩn bị cho chương sau:** Toàn bộ kỹ năng đo kiểm và Debugger Timer khép lại cụm ngoại vi cơ sở để bước sang bài toán tích hợp hệ thống ở **Chương 09**.

---

## 8.1 Tổng quan về Input Capture

### 8.1.1 Nguyên lý Input Capture

Trong nhiều bài toán kỹ thuật điện tử — như đo tốc độ quay, đo tần số nguồn xung, giải mã độ rộng xung điều khiển hay kiểm tra dạng sóng PWM — vi điều khiển cần biết **khoảng thời gian giữa các lần chuyển trạng thái của một tín hiệu số đưa vào từ bên ngoài**.

Nếu dùng CPU chạy vòng lặp phần mềm liên tục đọc chân GPIO để ghi nhận thời điểm tín hiệu đổi mức, kết quả đo sẽ chịu sai lệch lớn do thời gian thực thi lệnh, mức tối ưu trình biên dịch và các ngắt khác chen ngang. **Input Capture** giải quyết triệt để vấn đề này bằng phần cứng: bộ đếm `TIMx_CNT` chạy đều như một đồng hồ bấm giờ chuẩn, và ngay khi xuất hiện cạnh tín hiệu hợp lệ trên chân ngõ vào `TIx`, mạch phần cứng tự động chốt giá trị tức thời của `TIMx_CNT` vào thanh ghi `TIMx_CCRx`.

**Ví dụ số minh họa nhanh:** Giả sử `TIM3` được cấu hình đếm với tần số `f_CNT = 1 MHz` (`1 tick = 1 µs`). Hai lần Capture sườn lên liên tiếp ghi nhận `CCR1` lần lượt bằng `1 200` và `2 200`. Hiệu số bước đếm `ΔN = 2 200 − 1 200 = 1 000` ticks tương ứng với chu kỳ `T = 1 000 × 1 µs = 1 ms`, suy ra tần số tín hiệu là `f = 1 / 1 ms = 1 kHz`.

> [!IMPORTANT] **Input Capture đo thời gian sự kiện, không đo điện áp:**
> Input Capture chỉ tiếp nhận **tín hiệu số logic (`0 V` / `3,3 V`)** qua bộ đệm Schmitt Trigger của chân GPIO để ghi nhận **thời điểm xuất hiện cạnh chuyển mức**. Khối này không đo trực tiếp biên độ điện áp tương tự (việc đo điện áp tương tự là chức năng của bộ chuyển đổi **ADC**, thuộc học phần **Ghép nối ngoại vi**).

### 8.1.2 Vai trò của `TIMx_CNT` và `TIMx_CCRx`

Trên General-Purpose Timer (`TIM2–TIM5`), mỗi kênh đều có duy nhất một thanh ghi vật lý `TIMx_CCRx`, nhưng chiều chuyển giao dữ liệu đảo ngược hoàn toàn tùy theo cấu hình 2 bit `CCxS[1:0]` trong `TIMx_CCMRx`:
- Khi kênh cấu hình làm ngõ ra (`CCxS = 00b`, **Chương 07**): CPU ghi mốc so sánh vào `CCRx`; mạch so sánh liên tục đối chiếu `CNT` với `CCRx` để điều khiển chân I/O.
- Khi kênh cấu hình làm ngõ vào (`CCxS ≠ 00b`, **Chương 08**): phần cứng **tự động chốt giá trị `TIMx_CNT` vào `TIMx_CCRx`** khi sự kiện Capture hợp lệ được nhận diện sau chuỗi đồng bộ, lọc số và phát hiện cạnh. Lưu ý hai điểm kỹ thuật quan trọng:
  1. **Không khẳng định độ trễ vật lý luôn đúng 1 chu kỳ clock:** Do tín hiệu từ chân vật lý phải đi qua tầng đồng bộ hóa với xung clock Timer, bộ lọc số `ICxF` và mạch phát hiện cạnh trước khi kích hoạt chốt dữ liệu, độ trễ từ cạnh vật lý tới thời điểm chốt phụ thuộc vào cấu hình lọc và tần số lấy mẫu.
  2. **Không gọi `CCRx` là thanh ghi chỉ đọc một cách tuyệt đối:** Ở chế độ Input Capture, phần mềm thông thường chỉ đọc giá trị phần cứng đã chốt ra RAM; ý nghĩa và quyền thao tác trên `TIMx_CCRx` phụ thuộc hoàn toàn vào cấu hình hướng kênh (`CCxS`).

### 8.1.3 So sánh Input Capture và Output Compare

Chương 07 và Chương 08 cùng khai thác `TIMx_CNT` và `TIMx_CCRx`, nhưng là **hai hướng hoạt động ngược nhau** của khối Capture/Compare (Bảng 8.1 và Hình 8.1 – phần trên):

| Thành phần / Tiêu chí | Output Compare – Chương 07 (`CCxS = 00b`) | Input Capture – Chương 08 (`CCxS ≠ 00b`) |
| :--- | :--- | :--- |
| **Nguồn gây sự kiện** | Bộ đếm `TIMx_CNT` tăng đạt mốc so khớp `CCRx` | Cạnh chuyển mức hợp lệ của tín hiệu đầu vào `TIx` |
| **Vai trò của `CCRx`** | Chứa ngưỡng so sánh thời gian (do phần mềm đặt) | Chứa dấu thời gian (*timestamp*) thời điểm bắt giữ cạnh |
| **Thao tác chính lên `CCRx`** | Phần mềm (CPU) **ghi** vào `CCRx` | Phần cứng **ghi** `CNT → CCRx`; CPU **đọc** ra để tính |
| **Hướng dòng tín hiệu** | Nội bộ MCU → chân vật lý I/O | Chân vật lý I/O → thanh ghi `CCRx` → CPU |
| **Mục đích ứng dụng** | Phát tín hiệu (OC Toggle, tạo xung trễ, PWM) | Đo tín hiệu (chu kỳ, tần số, độ rộng xung, Duty Cycle) |

*Bảng 8.1 – Đối chiếu hai hướng hoạt động của kênh Capture/Compare giữa Chương 07 và Chương 08.*

---

## 8.2 Cấu trúc và nguyên lý hoạt động của Input Capture

### 8.2.1 Sơ đồ khối Input Capture

Tín hiệu số từ chân vật lý `TIx` (cấu hình GPIO ở chế độ Alternate Function) không kích hoạt chốt bộ đếm ngay lập tức mà đi qua **4 tầng xử lý phần cứng tuần tự** (Hình 8.1 – phần dưới):

<div align="center">

![Đối chiếu hai hướng thanh ghi CCRx và chuỗi 4 tầng xử lý phần cứng của Input Capture](images/ch08/fig_8_1_ic_4stage_pipeline.png)

*Hình 8.1 – Hai hướng hoạt động ngược nhau của thanh ghi `TIMx_CCRx` giữa Chương 07 và Chương 08 (trên) và chuỗi 4 tầng tiền xử lý phần cứng của nhánh Input Capture từ chân `TIx` đến `TIMx_CCRx` (dưới).*

</div>

Để đối chiếu chính xác với tài liệu phần cứng gốc **RM0090 Rev 21**, Hình 8.2 và Hình 8.3 trình bày tầng ngõ vào và mạch chính của Kênh 1. Khi đọc hai sơ đồ đầy đủ này, sinh viên **chỉ cần lần theo đúng nhánh Input Capture**:
- Trên **Hình 8.2**: đi từ trái sang phải `TI1` → *Input Filter & Edge Detector* (`IC1F`, `CC1P/CC1NP`) → `TI1FP1` / `TI1FP2` → *Input Mux* (`CC1S`) → *Prescaler* (`IC1PSC`) → tín hiệu kích chốt `IC1PS`.
- Trên **Hình 8.3**: theo nhánh tín hiệu `IC1PS` đi vào khối *Capture/Compare 1 Register* để chép giá trị từ bus `Counter` (`TIMx_CNT`) vào `CCR1`, đồng thời dựng cờ `CC1IF` (hoặc `CC1OF` nếu xảy ra mất mẫu) và bỏ qua nhánh *Output Control* (đã học ở Chương 07).

<div align="center">

![Tầng tiền xử lý ngõ vào Kênh 1 khối Capture/Compare theo RM0090 Figure 159](images/ch08/fig_8_2_cc_input_stage.png)

*Hình 8.2 – Sơ đồ tầng tiền xử lý ngõ vào Kênh 1 (`TI1 → IC1F → Edge Detector → CC1S → IC1PSC → IC1PS`) (Phỏng theo RM0090 Rev 21, Figure 159).*

</div>

<div align="center">

![Mạch chính Kênh 1 khối Capture/Compare theo RM0090 Figure 160](images/ch08/fig_8_3_cc_main_circuit.png)

*Hình 8.3 – Sơ đồ mạch chính Kênh 1, tô sáng nhánh Input Capture chốt `CNT → CCR1` khi có xung `IC1PS` và quản lý cờ `CC1IF`/`CC1OF` (Phỏng theo RM0090 Rev 21, Figure 160).*

</div>

### 8.2.2 Tầng 1 – Bộ lọc số ngõ vào (`ICxF[3:0]`)

Tín hiệu từ dây dẫn hoặc cảm biến ngoài thường lẫn các gai nhiễu điện rất hẹp. Bộ lọc số lấy mẫu chân đầu vào theo tần số `f_sampling` (dẫn xuất từ xung nhịp nội `f_CK_INT` hoặc từ xung `f_DTS = f_CK_INT / CKD` trong `TIMx_CR1`) và chỉ công nhận sự chuyển trạng thái khi mức logic mới **duy trì ổn định liên tục qua `N` lần lấy mẫu**:

$$
T_{\text{filter}} \approx \frac{N}{f_{\text{sampling}}}
$$

Trong đó `N` là số mẫu liên tiếp yêu cầu và `f_sampling` là tần số lấy mẫu do mã 4 bit `ICxF[3:0]` (trong `TIMx_CCMRx`) cùng `CKD[1:0]` (trong `TIMx_CR1`) quy định theo bảng trong **RM0090 Rev 21 (Mục 18.4.7)**. Lưu ý đây là **thời gian lọc xấp xỉ**, không phải độ trễ chính xác tuyệt đối từ cạnh vật lý đến thời điểm chốt `CCRx`. Sinh viên **không cần học thuộc toàn bộ 16 mã `ICxF`**, chỉ cần biết cách tra bảng trong Reference Manual và lựa chọn theo đặc tính nhiễu thực tế (ví dụ: `IC1F = 0011b` ứng với `f_sampling = f_CK_INT`, `N = 8` mẫu liên tiếp; tại `84 MHz` cho thời gian lọc xấp xỉ `8 / 84 MHz ≈ 95 ns`).

Cần phân biệt rạch ròi giữa **bộ lọc số Input Capture** và **chống dội phím cơ khí** (Bảng 8.2):

| Đặc điểm | Bộ lọc số Input Capture (`ICxF`) | Chống dội phím (*Debounce*) |
| :--- | :--- | :--- |
| **Mục đích** | Loại bỏ các biến động / gai nhiễu điện ngắn trên đường tín hiệu | Xác nhận trạng thái ổn định của tiếp điểm cơ khí |
| **Cách thực hiện** | Phần cứng lấy mẫu số và kiểm tra chuỗi `N` mẫu liên tiếp | Thường dùng phần mềm (trì hoãn/máy trạng thái) hoặc mạch RC ngoài |
| **Khoảng thời gian** | Rất ngắn, phụ thuộc `ICxF`, `CKD` và `TIMCLK` (thường từ chục ns đến vài chục µs) | Dài hơn nhiều (thường `10–50 ms` tùy thiết kế nút nhấn) |
| **Ứng dụng phù hợp** | Tín hiệu xung số, cảm biến, đường truyền dây dẫn | Nút nhấn cơ khí (`WK_UP`, `K0`, `K1`) |

*Bảng 8.2 – Phân biệt bộ lọc số Input Capture (`ICxF`) và kỹ thuật chống dội nút nhấn cơ khí.*

### 8.2.3 Tầng 2 – Mạch chọn sườn kích hoạt (`CCxP`, `CCxNP`) và Ánh xạ ngõ vào (`CCxS`)

Sau bộ lọc số, tín hiệu đi vào mạch chọn cực tính cạnh và bộ ghép kênh ánh xạ ngõ vào:
- **Ánh xạ ngõ vào (`CCxS[1:0]` trong `TIMx_CCMRx`):**
  - `01b` (**Direct**): Kênh 1 nhận trực tiếp từ chân `TI1` (`TI1FP1`), Kênh 2 nhận từ `TI2` (`TI2FP2`).
  - `10b` (**Indirect**): Kênh 1 nhận chéo từ chân `TI2` (`TI2FP1`), Kênh 2 nhận chéo từ chân `TI1` (`TI1FP2`).
  - Lưu ý quan trọng: **Direct và Indirect không phải hai loại chân vật lý khác nhau**, mà là **cách bộ ghép kênh nội bộ định tuyến tín hiệu** từ chân `TI1`/`TI2` vào các kênh Capture. Đây là cơ sở phần cứng cho **PWM Input Mode** (Mục 8.8.2).
- **Chọn sườn kích hoạt (`CCxP`, `CCxNP` trong `TIMx_CCER`):** Bảng 8.3 áp dụng cho nhóm General-Purpose Timer `TIM2–TIM5` theo **RM0090 Rev 21 (Mục 18.4.9)** *(cần tra lại đúng bảng thanh ghi `CCER` nếu chuyển sang nhóm Timer khác như `TIM9–TIM14`)*:

| `CCxNP` | `CCxP` | Sườn tín hiệu được chọn | Ý nghĩa chuyển mức điện áp |
| :-: | :-: | :--- | :--- |
| `0` | `0` | **Rising Edge** (Sườn lên) | Chuyển từ `LOW` (`0 V`) → `HIGH` (`3,3 V`) |
| `0` | `1` | **Falling Edge** (Sườn xuống) | Chuyển từ `HIGH` (`3,3 V`) → `LOW` (`0 V`) |
| `1` | `1` | **Both Edges** (Cả hai sườn) | Kích hoạt tại cả sườn lên và sườn xuống |

*Bảng 8.3 – Cấu hình chọn sườn Input Capture trên `TIM2–TIM5` (Nguồn: RM0090 Rev 21, Mục 18.4.9).*

> [!NOTE] **Liên hệ Chương 07 – Phân biệt cực tính điện áp và trạng thái thiết bị:**
> Sườn lên luôn là chuyển mức điện áp `LOW → HIGH` và sườn xuống luôn là `HIGH → LOW`. Tuy nhiên, cực tính điện áp này **không đồng nghĩa với trạng thái bật/tắt của thiết bị**. Ví dụ với LED D1 Active-Low trên Kit F4VE (Chương 07): thời gian LED sáng tương ứng khoảng điện áp ở mức **`LOW`** (từ sườn xuống tới sườn lên kế tiếp), không phải mức `HIGH`.

### 8.2.4 Tầng 3 – Bộ chia sự kiện đầu vào (`ICxPSC[1:0]`)

Trường `ICxPSC[1:0]` trong `TIMx_CCMRx` cho phép bỏ qua một số cạnh tín hiệu hợp lệ trước khi chốt `CNT` vào `CCRx`:
- `00b` (`DIV1`): Bắt giữ ở **mỗi** sườn hợp lệ (mặc định).
- `01b` (`DIV2`): Bắt giữ `1` lần sau mỗi **`2`** sườn hợp lệ.
- `10b` (`DIV4`): Bắt giữ `1` lần sau mỗi **`4`** sườn hợp lệ.
- `11b` (`DIV8`): Bắt giữ `1` lần sau mỗi **`8`** sườn hợp lệ.

Tuyệt đối không đánh đồng ba bộ phận dễ nhầm lẫn là **`PSC`**, **`ICxPSC`** và **`ICxF`** (Bảng 8.4):

| Thông số | Thanh ghi | Tác động thực tế trong phần cứng | Ví dụ minh họa (`TIMCLK = 84 MHz`, `f_in = 10 kHz`) |
| :-: | :-: | :--- | :--- |
| **`PSC`** | `TIMx_PSC` | Chia xung nhịp cấp cho **bộ đếm `TIMx_CNT`** (đổi độ phân giải `Δt`) | `PSC = 83` → `f_CNT = 1 MHz` (`1 tick = 1 µs`) |
| **`ICxPSC`** | `TIMx_CCMRx` | Chỉ định **số sự kiện đầu vào cần bỏ qua** trước mỗi lần Capture | `ICxPSC = DIV4` → chỉ chốt sau mỗi `4` chu kỳ vào (`ΔN` gấp `4` lần) |
| **`ICxF`** | `TIMx_CCMRx` | **Lọc nhiễu** các biến động ngắn để quyết định cạnh hợp lệ | `ICxF = 0011b` → cạnh phải ổn định qua `8` lần lấy mẫu mới hợp lệ |

*Bảng 8.4 – Phân biệt ba thông số `PSC`, `ICxPSC` và `ICxF` trong Input Capture.*

> [!WARNING] **Quy đổi chu kỳ khi dùng `ICxPSC > DIV1`:**
> Khi dùng hệ số chia đầu vào `K ∈ {1, 2, 4, 8}` (ví dụ `ICxPSC = DIV4`), hai lần Capture liên tiếp cách nhau **`K` sự kiện đầu vào hợp lệ**. Do đó hiệu số đếm `ΔN` giữa hai lần Capture tương ứng với **`K` chu kỳ** của tín hiệu vào (không phải 1 chu kỳ), nên tần số thực là `f_x = (K · f_CNT) / ΔN`.

### 8.2.5 Tầng 4 – Thanh ghi Capture (`TIMx_CCRx`) và các cờ trạng thái (`CCxIF`, `CCxOF`)

Khi có sườn kích hoạt hợp lệ sau `ICxPSC` (và bit cho phép kênh `CCxE = 1`):
1. Phần cứng tự động chép giá trị hiện tại của `TIMx_CNT` sang `TIMx_CCRx`.
2. Cờ **`CCxIF`** trong `TIMx_SR` được kéo lên `1` (và yêu cầu ngắt gửi tới NVIC nếu `CCxIE = 1`). Khi CPU **đọc thanh ghi `TIMx_CCRx`**, phần cứng tự động xóa cờ `CCxIF` về `0` (hoặc phần mềm xóa bằng cách ghi `0` vào bit `CCxIF`).
3. Nếu cờ **`CCxIF` vẫn đang bằng `1`** (CPU chưa kịp đọc dữ liệu mẫu trước) mà lại xuất hiện một sự kiện Capture mới, phần cứng ghi đè giá trị mới vào `TIMx_CCRx` và đồng thời dựng cờ báo mất mẫu **`CCxOF` (Capture/Compare Overcapture Flag)** trong `TIMx_SR` (`CCxOF` chỉ được xóa bằng phần mềm ghi `0` vào bit tương ứng).

> [!CAUTION] **Phân biệt hai hiện tượng hoàn toàn khác nhau: Timer Overflow (`UIF`) và Input Overcapture (`CCxOF`):**
> - **Timer Overflow (`TIMx_SR.UIF = 1`):** Bộ đếm `TIMx_CNT` đếm chạm giới hạn `ARR` rồi quay về `0` (xảy ra khi chu kỳ đo dài hơn một chu kỳ tràn của Timer).
> - **Input Overcapture (`TIMx_SR.CCxOF = 1`):** Phần mềm xử lý chậm hơn tốc độ xuất hiện cạnh tín hiệu đầu vào khiến mẫu `CCRx` cũ chưa kịp đọc đã bị sự kiện Capture mới ghi đè.

---

## 8.3 Phương pháp đo chu kỳ, tần số, độ rộng xung và Duty Cycle

Timer không trực tiếp đo "giây" hay "Hz" mà chỉ đếm **số bước xung nhịp (`ticks`)** của `TIMx_CNT`. Để chuyển các con số chốt được từ `TIMx_CCRx` thành thông số vật lý chính xác, ta đi theo 6 bước dưới đây.

### 8.3.1 Độ phân giải thời gian

Từ công thức Time-Base (Chương 06), tần số đếm và khoảng thời gian ứng với `1` bước đếm (`Δt`) là:

$$
f_{\text{CNT}} = \frac{F_{\text{TIMCLK}}}{\text{PSC} + 1}, \qquad \Delta t = \frac{1}{f_{\text{CNT}}} = \frac{\text{PSC} + 1}{F_{\text{TIMCLK}}}
$$

Với bộ thông số chuẩn xuyên suốt cụm Timer (`TIM3` trên APB1, `F_TIMCLK = 84 MHz`, `PSC = 83`):
- `f_CNT = 84 MHz / 84 = 1 MHz` → độ phân giải thời gian **`Δt = 1 µs`**.
- Với bộ đếm 16-bit chạy tự do (`ARR = 65 535 = 0xFFFF`), một chu kỳ tràn của Timer dài `T_overflow = 65 536 × 1 µs = 65,536 ms` (tần số thấp nhất đo trực tiếp trong tối đa 1 lần tràn vào khoảng `15,26 Hz`).

### 8.3.2 Đo chu kỳ và tần số

Cấu hình kênh bắt **sườn lên** (`Rising Edge`). Gọi `t₁` và `t₂` là hai giá trị đọc được từ `TIMx_CCRx` ở hai sườn lên liên tiếp (khi `ICxPSC = DIV1`). Số bước đếm `ΔN` giữa hai mốc chụp trong điều kiện bộ đếm tràn tối đa 1 lần là:

$$
\Delta N = (t_2 - t_1) \bmod (\text{ARR} + 1) = \begin{cases} t_2 - t_1, & t_2 \ge t_1 \\ (\text{ARR} + 1 - t_1) + t_2, & t_2 < t_1 \end{cases}
$$

Từ `ΔN`, tính trực tiếp chu kỳ `T_x` và tần số `f_x` của tín hiệu vào:

$$
T_x = \Delta N \times \Delta t = \frac{\Delta N \times (\text{PSC} + 1)}{F_{\text{TIMCLK}}}, \qquad f_x = \frac{1}{T_x} = \frac{F_{\text{TIMCLK}}}{\Delta N \times (\text{PSC} + 1)}
$$

### 8.3.3 Xử lý tràn bộ đếm (Phân biệt `ARR = 65 535` với `ARR` tùy chỉnh)

Đây là điểm rất hay nhầm lẫn khi viết mã C (Hình 8.4):

<div align="center">

![Đo chu kỳ, độ rộng xung, phân biệt tràn ARR 65535 với ARR tùy chỉnh và phân biệt Timer Overflow với Input Overcapture](images/ch08/fig_8_4_ic_overflow_vs_overcapture.png)

*Hình 8.4 – Đo chu kỳ, độ rộng xung và quy tắc tính hiệu `ΔN` khi tràn `CNT` theo `ARR = 65 535` hay `ARR` tùy chỉnh (trên); phân biệt **Timer Overflow (`UIF`)** và **Input Overcapture (`CCxOF`)** (dưới).*

</div>

1. **Trường hợp 1 – Timer 16-bit chạy tự do hết tầm (`ARR = 65 535 = 0xFFFF`) và tràn tối đa 1 lần:** Vì `ARR + 1 = 65 536 = 2¹⁶`, phép trừ số nguyên không dấu 16-bit trong C **tự động thực hiện phép chia lấy dư modulo `65 536`**:
   ```c
   uint16_t delta = (uint16_t)(capture2 - capture1);
   ```
   *Ví dụ:* `capture1 = 65 000`, `capture2 = 100` → `(uint16_t)(100U - 65000U) = 636` ticks (đúng bằng `(65 536 − 65 000) + 100`).
2. **Trường hợp 2 – `ARR` tùy chỉnh (ví dụ `ARR = 9 999`, tràn tối đa 1 lần):** Phép trừ `uint16_t` **KHÔNG còn tự modulo `10 000`** — dùng ép kiểu `(uint16_t)(capture2 - capture1)` sẽ ra kết quả sai hoàn toàn! Bắt buộc viết rõ nhánh kiểm tra theo `ARR`:
   ```c
   uint32_t delta;
   if (capture2 >= capture1) {
       delta = capture2 - capture1;
   } else {
       delta = (arr_value + 1U - capture1) + capture2;
   }
   ```

*(Trường hợp khoảng đo dài hơn một chu kỳ tràn — tràn `≥ 2` lần — được trình bày trong phần đọc thêm ở Mục 8.8.1.)*

### 8.3.4 Đo độ rộng xung (`T_HIGH`) bằng kỹ thuật đổi sườn

Để đo thời gian mức cao của một xung bằng một kênh Capture duy nhất (kỹ thuật đổi cực tính trong phần mềm):
1. Khởi đầu kênh bắt **sườn lên**: khi bắt được sườn lên, lưu `t_rise = CCRx` rồi đổi ngay cực tính kênh sang bắt **sườn xuống** (`CCxP = 1`).
2. Khi bắt được **sườn xuống**, lưu `t_fall = CCRx`, tính `ΔN_HIGH` (áp dụng đúng quy tắc tràn Mục 8.3.3) rồi đổi lại bắt **sườn lên** (`CCxP = 0`) cho chu kỳ kế tiếp:

$$
T_{\text{HIGH}} = \Delta N_{\text{HIGH}} \times \Delta t
$$

*(Tương tự, nếu muốn đo thời gian mức thấp `T_LOW` — ví dụ đo thời gian sáng của LED Active-Low — ta bắt sườn xuống trước rồi đổi sang bắt sườn lên.)*

### 8.3.5 Tính Duty Cycle (Liên kết trực tiếp Chương 07 → Chương 08)

Cần phân biệt rõ ba đại lượng khi đo xung vuông:
- **Chu kỳ tín hiệu (`T_period`):** Khoảng thời gian giữa hai sườn lên liên tiếp.
- **Độ rộng xung mức cao (`T_HIGH`):** Khoảng thời gian từ sườn lên đến sườn xuống kế tiếp.
- **Hệ số đầy mức cao (`Duty Cycle`):** Tỷ lệ thời gian mức cao trên tổng chu kỳ:

$$
D\ (\%) = \frac{T_{\text{HIGH}}}{T_{\text{period}}} \times 100\% = \frac{\Delta N_{\text{HIGH}}}{\Delta N_{\text{period}}} \times 100\%
$$

**Ví dụ nối mạch từ Chương 07:** Dùng `TIM4` (Chương 07) phát xung PWM `1 kHz`, Duty `25%` (`Active High`), tức `T_period = 1 ms`, `T_HIGH = 250 µs`, `T_LOW = 750 µs`. Dùng `TIM3` đếm `1 MHz` (`1 µs/tick`) đo lại tín hiệu đó:
- `ΔN_period = 1 000` ticks, `ΔN_HIGH = 250` ticks → `f = 1 000 000 / 1 000 = 1 000 Hz`, `D = (250 / 1 000) × 100% = 25%`.

### 8.3.6 Sai số và phạm vi đo

Vì bộ đếm rời rạc theo từng nhịp `Δt`, hai mốc chốt liên tiếp có thể sai lệch lượng tử hóa cỡ `±1` tick, dẫn đến mô hình **ước lượng sai số lượng tử hóa tương đối**:

$$
\varepsilon_{\text{quantization}} \approx \frac{1}{\Delta N}
$$

| Tần số tín hiệu vào (`f_CNT = 1 MHz`, `PSC = 83`) | Số bước đếm `ΔN` | Ước lượng sai số lượng tử hóa `≈ 1 / ΔN` | Nhận xét thiết kế |
| :-: | :-: | :-: | :--- |
| `100 Hz` | `10 000` | `≈ 0,01%` | Rất mịn, nằm gọn trong 16-bit (`< 65 536`) |
| `1 kHz` | `1 000` | `≈ 0,1%` | Tốt cho hầu hết bài thí nghiệm PWM |
| `10 kHz` | `100` | `≈ 1%` | Giảm `PSC` (tăng `f_CNT`) nếu cần mịn hơn |
| `100 kHz` | `10` | `≈ 10%` | Quá thô với `1 MHz` → cần giảm `PSC` (ví dụ `PSC = 0` → `84 MHz`) hoặc đo bằng phương pháp đếm xung trong cửa sổ thời gian (Chương 06) |

*Bảng 8.5 – Ước lượng sai số lượng tử hóa khi đo tần số ở nhịp đếm `f_CNT = 1 MHz`.*

> [!WARNING] **Độ phân giải `1 µs` KHÔNG đồng nghĩa độ chính xác tuyệt đối `1 µs`!**
> Công thức `1 / ΔN` chỉ mô tả **riêng sai số lượng tử hóa**, không phải giới hạn sai số tổng thể của phép đo. Sinh viên cần phân biệt **độ phân giải** (bước đếm nhỏ nhất `Δt`), **phạm vi đo** (dải chu kỳ đo được từ `PSC` và độ rộng `ARR`) và **độ chính xác thực tế**, vốn còn phụ thuộc 7 yếu tố:
> 1. Độ chính xác tần số thạch anh **HSE** (`±20–50 ppm`) và bộ tạo xung **PLL**.
> 2. Độ phân giải bước đếm `Δt` của Timer.
> 3. Độ trễ tầng đồng bộ và **bộ lọc số `ICxF`** ở ngõ vào.
> 4. Tần số và độ sạch (nhiễu, độ dốc sườn) của tín hiệu đầu vào.
> 5. Hiện tượng **Overcapture (`CCxOF`)** khi tốc độ cạnh vượt khả năng đáp ứng ISR.
> 6. Số lần tràn bộ đếm `CNT` trong khoảng đo.
> 7. Cách phần mềm thu thập, chia nguyên (làm tròn) và xử lý dữ liệu đo.

---

## 8.4 Các thanh ghi điều khiển Input Capture

Các thanh ghi khối Time-Base (`TIMx_CR1`, `TIMx_PSC`, `TIMx_ARR`, `TIMx_CNT`, `TIMx_EGR`) đã được phân tích chi tiết ở Chương 06; các bit nhánh Output (`OCxM`, `OCxPE`, `OCxFE`) đã học ở Chương 07. Bảng 8.6 tổng hợp gọn **đúng các thanh ghi và trường bit phục vụ Input Capture** theo **RM0090 Rev 21 (Chapter 18)**:

| Thanh ghi | Các bit / trường cốt lõi cho Input Capture | Chức năng phần cứng |
| :--- | :--- | :--- |
| **`TIMx_CR1`** | `CEN`, `CKD[1:0]` | Bật bộ đếm (`CEN`); đặt hệ số chia `CKD` tạo xung `f_DTS` cho bộ lọc số |
| **`TIMx_PSC` / `ARR` / `CNT`** | `PSC[15:0]`, `ARR`, `CNT` | Đặt bước thời gian `Δt` (`PSC = 83 → 1 µs`), giới hạn tràn (`0xFFFF`) và bộ đếm |
| **`TIMx_CCMR1`** *(CH1–CH2)* | `CC1S[1:0]`, `IC1PSC[1:0]`, `IC1F[3:0]` | Chọn hướng ngõ vào (`01` Direct, `10` Indirect), bộ chia sự kiện và bộ lọc số |
| **`TIMx_CCER`** | `CC1E`, `CC1P`, `CC1NP` | Bật mạch chốt kênh (`CC1E = 1`) và chọn sườn kích hoạt (`↑`, `↓`, `↑↓`) |
| **`TIMx_CCR1`** *(..`CCR4`)* | `CCR1` (`16-bit` hoặc `32-bit`) | Lưu giá trị `TIMx_CNT` phần cứng chốt tại sườn hợp lệ; đọc để tự xóa `CC1IF` |
| **`TIMx_SR`** | `CC1IF`, `CC1OF`, `UIF` | Cờ sự kiện Capture (`CC1IF`), cờ mất mẫu Overcapture (`CC1OF`), cờ tràn (`UIF`) |
| **`TIMx_DIER`** | `CC1IE`, `UIE` | Cho phép gửi yêu cầu ngắt Capture (`CC1IE`) và ngắt tràn (`UIE`) tới NVIC |
| **`TIMx_SMCR`** *(Mở rộng)* | `TS[2:0]`, `SMS[2:0]` | Chỉ dùng khi cấu hình **PWM Input Mode** (`TS = 101b`, `SMS = 100b`) |

*Bảng 8.6 – Hệ thống thanh ghi cốt lõi điều khiển chế độ Input Capture trên General-Purpose Timer (`TIM2–TIM5`).*

### 8.4.1 `TIMx_CCMR1` (Chế độ Input Capture)
Khi cấu hình Kênh 1 làm ngõ vào (`CC1S[1:0] ≠ 00b`), 8 bit thấp `[7:0]` của `TIMx_CCMR1` mang ý nghĩa Input Capture:
- `Bits [1:0] – CC1S`: `01b` chọn `TI1` (**Direct**); `10b` chọn `TI2` (**Indirect**); `11b` chọn `TRC`.
- `Bits [3:2] – IC1PSC`: `00b` (`÷1`), `01b` (`÷2`), `10b` (`÷4`), `11b` (`÷8`).
- `Bits [7:4] – IC1F`: Chọn tần số lấy mẫu và số mẫu `N` của bộ lọc số (theo bảng RM0090 Mục 18.4.7). *(8 bit `[15:8]` tương ứng Kênh 2; `TIMx_CCMR2` tương ứng Kênh 3 và Kênh 4).*

### 8.4.2 `TIMx_CCER`
- `Bit 0 – CC1E`: `1` cho phép chốt giá trị `CNT → CCR1` khi có sự kiện; `0` khóa kênh.
- `Bit 1 – CC1P` và `Bit 3 – CC1NP`: chọn sườn bắt theo Bảng 8.3 (`00` = Rising, `01` = Falling, `11` = Both Edges trên `TIM2–TIM5`; kiểm tra đúng mục thanh ghi `CCER` trong RM0090 khi dùng nhóm Timer khác).

### 8.4.3 `TIMx_CCRx`
Thanh ghi nhận bản sao của `TIMx_CNT` tại mỗi sự kiện Capture hợp lệ. Trong lập trình Input Capture, phần mềm đọc `TIMx->CCR1` để lấy mốc thời gian và đồng thời xóa cờ `CC1IF`.

### 8.4.4 `TIMx_SR` và `TIMx_DIER`
- Trong `TIMx_SR`: kiểm tra `CC1OF` trước hoặc đồng thời với `CC1IF`; xóa `CC1OF` và `UIF` theo cơ chế `rc_w0` (ghi `0` vào bit cần xóa, ghi `1` vào các bit còn lại: `TIM3->SR = ~TIM_SR_CC1OF;`, **không dùng `|=`**).
- Trong `TIMx_DIER`: đặt `CC1IE = 1` để bật ngắt Capture Kênh 1; đặt thêm `UIE = 1` nếu cần đếm nhiều lần tràn bộ đếm.

### 8.4.5 Cấu hình liên quan `TIMx_SMCR` *(chỉ dùng cho PWM Input Mode)*
Đặt `TS[2:0] = 101b` (`TI1FP1`) và `SMS[2:0] = 100b` (`Reset Mode`) để mỗi sườn lên trên `TI1` tự động đưa `TIMx_CNT = 0` (xem Mục 8.8.2).

---

## 8.5 Lập trình Input Capture bằng CMSIS và HAL

Để sinh viên so sánh trực tiếp thao tác thanh ghi và thư viện HAL trên cùng một bài toán, cả hai mục `8.5.1` và `8.5.2` cùng giải **một bài toán chuẩn duy nhất**:
- **Bài toán:** Cấu hình **`TIM3_CH1` trên chân `PC6` (`AF2`)** đo tần số một tín hiệu vuông đầu vào bắt sườn lên.
- **Lý do chọn `PC6` trên Kit F4VE:** Không dùng `PA6` vì `PA6` đã nối sẵn LED D1 trên bo mạch; chân `PC6` trống trên header và hỗ trợ `TIM3_CH1` (`AF2`).
- **Điều kiện xung nhịp:** Hệ thống đã cấu hình `SystemClock_Config()` chuẩn (`HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `TIM3 TIMCLK = 84 MHz`). Đặt `PSC = 83` (`1 MHz`, `1 µs/tick`) và `ARR = 65 535` (`0xFFFF`).

### 8.5.1 Cấu hình bằng CMSIS (Thanh ghi trực tiếp)

Đoạn mã dưới đây tách sạch phần ghi nhận mẫu trong `TIM3_IRQHandler()` khỏi phần tính tần số/hiển thị trong `main()`, xử lý rõ trạng thái **Overcapture (`CC1OF`)** bằng cờ lỗi và dùng **`__get_PRIMASK()` / `__set_PRIMASK()`** để bảo toàn trạng thái ngắt khi tạo vùng găng đọc dữ liệu ở `main()`:

```c
#include "stm32f4xx.h"
#include <stdint.h>

/* Biến trao đổi giữa ISR và main() */
static volatile uint16_t g_last_capture   = 0U;
static volatile uint16_t g_period_ticks   = 0U;
static volatile uint8_t  g_has_first_edge = 0U;
static volatile uint8_t  g_ic_data_ready  = 0U;
static volatile uint8_t  g_overcap_error  = 0U;

/* Giả định SystemClock_Config() đã chạy xong -> TIM3 nhận TIMCLK = 84 MHz */
void TIM3_IC_CMSIS_Init(void) {
    /* 1. Bật clock GPIOC (AHB1) và TIM3 (APB1) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    /* 2. Cấu hình PC6: Alternate Function (10b), No-pull, AF2 (TIM3_CH1) */
    GPIOC->MODER  = (GPIOC->MODER  & ~(3UL << (6U * 2U))) | (2UL << (6U * 2U));
    GPIOC->PUPDR &= ~(3UL << (6U * 2U));
    GPIOC->AFR[0] = (GPIOC->AFR[0] & ~(0xFUL << (6U * 4U))) | (2UL << (6U * 4U));

    /* 3. Khối Time-Base: 84 MHz / (83 + 1) = 1 MHz (1 us/tick), ARR = 0xFFFF */
    TIM3->CR1 = 0U;                                /* CKD = 00 -> f_DTS = f_CK_INT */
    TIM3->PSC = 83U;
    TIM3->ARR = 0xFFFFU;

    /* 4. Kênh 1 Input: CC1S = 01b (Direct TI1), IC1PSC = 00b (/1),
     *    IC1F = 0011b (RM0090: f_sampling = f_CK_INT, N = 8 mẫu liên tiếp) */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_IC1PSC | TIM_CCMR1_IC1F);
    TIM3->CCMR1 |=  (1UL << TIM_CCMR1_CC1S_Pos) | (3UL << TIM_CCMR1_IC1F_Pos);

    /* 5. Chọn sườn lên (CC1NP=0, CC1P=0) và bật mạch chốt Kênh 1 (CC1E=1) */
    TIM3->CCER &= ~(TIM_CCER_CC1P | TIM_CCER_CC1NP);
    TIM3->CCER |=  TIM_CCER_CC1E;

    /* 6. Phát UG để nạp PSC xuống tầng Shadow (nếu bỏ qua, chu kỳ đầu dùng PSC=0!),
     *    xóa sạch cờ trạng thái thừa và đặt CNT = 0 */
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = 0U;
    TIM3->CNT   = 0U;

    /* 7. Bật ngắt Capture Kênh 1 và NVIC */
    TIM3->DIER |= TIM_DIER_CC1IE;
    NVIC_SetPriority(TIM3_IRQn, 2U);
    NVIC_EnableIRQ(TIM3_IRQn);

    /* 8. Dừng Timer khi dừng breakpoint Debug và khởi động bộ đếm */
    DBGMCU->APB1FZ |= DBGMCU_APB1_FZ_DBG_TIM3_STOP;
    TIM3->CR1      |= TIM_CR1_CEN;
}

void TIM3_IRQHandler(void) {
    /* Kiểm tra mất mẫu Overcapture trước */
    if ((TIM3->SR & TIM_SR_CC1OF) != 0U) {
        TIM3->SR         = ~TIM_SR_CC1OF;          /* Xóa cờ CC1OF (rc_w0) */
        (void)TIM3->CCR1;                          /* Đọc bỏ mẫu cũ không tin cậy */
        g_overcap_error  = 1U;                     /* Đánh dấu lỗi để main() xử lý */
        g_has_first_edge = 0U;                     /* Bắt đầu lại cặp đo sạch mới */
        return;
    }

    if ((TIM3->SR & TIM_SR_CC1IF) != 0U) {
        uint16_t cur = (uint16_t)TIM3->CCR1;       /* Đọc CCR1 tự động xóa CC1IF */
        if (g_has_first_edge == 0U) {
            g_last_capture   = cur;
            g_has_first_edge = 1U;
        } else {
            /* Hợp lệ vì ARR = 0xFFFF và chu kỳ đo < 65,536 ms (tràn tối đa 1 lần) */
            g_period_ticks  = (uint16_t)(cur - g_last_capture);
            g_last_capture  = cur;
            g_ic_data_ready = 1U;
        }
    }
}

/* Trong vòng lặp main(): đọc mẫu mới và kiểm tra lỗi Overcapture ngoài ISR.
 * Trả về: 1 nếu có tần số mới hợp lệ, 0 nếu chưa có mẫu mới, -1 nếu xảy ra Overcapture. */
int8_t App_ProcessMeasurement(uint32_t *out_freq_hz) {
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    uint8_t  overcap = g_overcap_error;
    uint8_t  ready   = g_ic_data_ready;
    uint16_t ticks   = g_period_ticks;
    if (overcap != 0U) { g_overcap_error = 0U; }
    if (ready   != 0U) { g_ic_data_ready = 0U; }
    __set_PRIMASK(primask);

    if (overcap != 0U) {
        return -1;                                 /* Báo lỗi Overcapture cho tầng ứng dụng */
    }
    if ((ready != 0U) && (ticks > 0U)) {
        *out_freq_hz = 1000000UL / (uint32_t)ticks;
        return 1;
    }
    return 0;
}
```

### 8.5.2 Cấu hình bằng HAL và đối chiếu với CMSIS

Trong **STM32CubeF4 HAL** (phương pháp triển khai ứng dụng chính trên lớp), hàm `TIM3_IRQHandler()` chỉ gọi bộ điều phối ngắt dùng chung `HAL_TIM_IRQHandler(&htim3)`. Bộ điều phối này kiểm tra cờ trong `TIM3->SR`, xóa cờ tương ứng và gọi hàm Callback `HAL_TIM_IC_CaptureCallback(&htim3)` của người dùng. Luôn kiểm tra mã trả về `HAL_StatusTypeDef` (đã học ở Chương 03), theo dõi cờ Overcapture và **tuyệt đối không gọi `HAL_Delay()` hay tính toán dài bên trong Callback**:

```c
#include "stm32f4xx_hal.h"

TIM_HandleTypeDef htim3;

static volatile uint16_t s_ic_last     = 0U;
static volatile uint16_t s_ic_delta    = 0U;
static volatile uint8_t  s_ic_started  = 0U;
static volatile uint8_t  s_ic_ready    = 0U;
static volatile uint8_t  s_ic_overcap  = 0U;

void Error_Handler(void);

HAL_StatusTypeDef MX_TIM3_IC_Init(void) {
    TIM_IC_InitTypeDef sConfigIC = {0};

    htim3.Instance               = TIM3;
    htim3.Init.Prescaler         = 83U;            /* 84 MHz / 84 = 1 MHz (1 us/tick) */
    htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim3.Init.Period            = 0xFFFFU;
    htim3.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_IC_Init(&htim3) != HAL_OK) {
        return HAL_ERROR;
    }

    sConfigIC.ICPolarity  = TIM_INPUTCHANNELPOLARITY_RISING;
    sConfigIC.ICSelection = TIM_ICSELECTION_DIRECTTI;
    sConfigIC.ICPrescaler = TIM_ICPSC_DIV1;
    sConfigIC.ICFilter    = 0x03U;                 /* f_sampling = f_CK_INT, N = 8 */
    if (HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_1) != HAL_OK) {
        return HAL_ERROR;
    }
    return HAL_OK;
}

void HAL_TIM_IC_MspInit(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM3) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};

        __HAL_RCC_TIM3_CLK_ENABLE();
        __HAL_RCC_GPIOC_CLK_ENABLE();

        GPIO_InitStruct.Pin       = GPIO_PIN_6;
        GPIO_InitStruct.Mode      = GPIO_MODE_AF_PP;
        GPIO_InitStruct.Pull      = GPIO_NOPULL;
        GPIO_InitStruct.Speed     = GPIO_SPEED_FREQ_LOW;
        GPIO_InitStruct.Alternate = GPIO_AF2_TIM3;
        HAL_GPIO_Init(GPIOC, &GPIO_InitStruct);

        HAL_NVIC_SetPriority(TIM3_IRQn, 2U, 0U);
        HAL_NVIC_EnableIRQ(TIM3_IRQn);
    }
}

void TIM3_IRQHandler(void) {
    /* Kiểm tra và ghi nhận cờ Overcapture trước khi HAL xử lý CC1IF */
    if (__HAL_TIM_GET_FLAG(&htim3, TIM_FLAG_CC1OF) != RESET) {
        __HAL_TIM_CLEAR_FLAG(&htim3, TIM_FLAG_CC1OF);
        s_ic_overcap = 1U;
        s_ic_started = 0U;
    }
    HAL_TIM_IRQHandler(&htim3);
}

void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim) {
    if ((htim->Instance == TIM3) && (htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1)) {
        uint16_t cur = (uint16_t)HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
        if (s_ic_started == 0U) {
            s_ic_last    = cur;
            s_ic_started = 1U;
        } else {
            s_ic_delta = (uint16_t)(cur - s_ic_last);
            s_ic_last  = cur;
            s_ic_ready = 1U;
        }
    }
}
```

Bảng 8.7 đối chiếu trực tiếp từng bước cấu hình giữa hai phương pháp, và Bảng 8.8 tổng hợp **chỉ các hàm API / Macro Input Capture** thuộc phạm vi học phần cơ sở *(không đưa các API DMA, Output Compare hay Encoder vào bảng này)*:

| Bước cấu hình | Lập trình CMSIS (Mục 8.5.1) | Thư viện HAL (Mục 8.5.2) | Ý nghĩa phần cứng |
| :--- | :--- | :--- | :--- |
| **1. Cấp clock** | `RCC->AHB1ENR`, `RCC->APB1ENR` | `__HAL_RCC_GPIOC/TIM3_CLK_ENABLE()` | Cấp xung nhịp cho `GPIOC` và `TIM3` |
| **2. Cấu hình chân AF** | `GPIOC->MODER`, `PUPDR`, `AFR[0]` | `HAL_GPIO_Init()` trong `MspInit()` | Nối chân `PC6` vào đường `TIM3_CH1` (`AF2`) |
| **3. Khối Time-Base** | `TIM3->PSC = 83`, `ARR = 0xFFFF`, `EGR = UG` | `HAL_TIM_IC_Init(&htim3)` | Tạo nhịp đếm `1 MHz` (`1 µs/tick`) |
| **4. Cấu hình kênh IC** | `TIM3->CCMR1` (`CC1S/IC1PSC/IC1F`), `CCER` | `HAL_TIM_IC_ConfigChannel()` | Chọn `DIRECTTI`, `DIV1`, lọc `0x3`, sườn lên |
| **5. Bắt đầu đo** | `DIER.CC1IE = 1`, `CCER.CC1E = 1`, `CR1.CEN = 1` | `HAL_TIM_IC_Start_IT(&htim3, CH1)` | Bật mạch chốt, ngắt và khởi chạy bộ đếm |
| **6. Xử lý dữ liệu** | `TIM3_IRQHandler()` → đặt cờ → `main()` | `HAL_TIM_IRQHandler()` → `CaptureCallback()` → `main()` | Đọc `CCR1`, tính `ΔN`, xử lý `CC1OF`, tính `f` ở `main()` |

*Bảng 8.7 – Bảng đối chiếu trực tiếp từng bước cấu hình Input Capture giữa CMSIS và HAL.*

| Hàm API / Macro HAL (`stm32f4xx_hal_tim.h`) | Chức năng & Lưu ý kỹ thuật |
| :--- | :--- |
| `HAL_TIM_IC_Init(&htim)` | Khởi tạo khối Time-Base ở chế độ Input Capture và gọi `HAL_TIM_IC_MspInit()` |
| `HAL_TIM_IC_ConfigChannel(&htim, &sCfg, ch)` | Cấu hình `ICPolarity`, `ICSelection` (`DIRECTTI`/`INDIRECTTI`), `ICPrescaler`, `ICFilter` |
| `HAL_TIM_IC_Start(&htim, ch)` / `_Stop()` | Bật/tắt đo Input Capture kiểu **Polling** (bật `CCxE` và `CEN`, không bật ngắt `CCxIE`) |
| `HAL_TIM_IC_Start_IT(&htim, ch)` / `_Stop_IT()` | Bật/tắt đo Input Capture có **ngắt phần cứng** (`CCxIE`, `CCxE`, `CEN`) |
| `HAL_TIM_ReadCapturedValue(&htim, ch)` | Đọc giá trị `TIMx->CCRx` vừa chốt (đồng thời tự xóa cờ `CCxIF`) |
| `HAL_TIM_IC_CaptureCallback(&htim)` | Hàm `__weak` được gọi từ `HAL_TIM_IRQHandler()`; phân biệt kênh qua `htim->Channel` |
| `__HAL_TIM_SET_CAPTUREPOLARITY(&htim, ch, pol)` | Đổi cực tính bắt sườn (`RISING` ↔ `FALLING`) lúc đang chạy để đo độ rộng xung |
| `__HAL_TIM_GET_FLAG()` / `__HAL_TIM_CLEAR_FLAG()` | Kiểm tra và xóa cờ `TIM_FLAG_CC1`, `TIM_FLAG_CC1OF`, `TIM_FLAG_UPDATE` |

*Bảng 8.8 – Các hàm API và macro HAL cốt lõi cho Input Capture trong phạm vi học phần cơ sở (UM1725).*

### 8.5.3 Xử lý sự kiện Capture bằng Polling

Với các bài thí nghiệm bước đầu (hoặc khi chưa muốn dùng ngắt), có thể dùng `HAL_TIM_IC_Start(&htim3, TIM_CHANNEL_1)` (hoặc bản CMSIS không bật `CC1IE`) rồi thăm dò trực tiếp cờ `CC1IF` trong vòng lặp. Đoạn mã chuẩn dưới đây bổ sung **kiểm tra `timeout`** (tránh treo vĩnh viễn khi mất tín hiệu) và **kiểm tra cờ `CC1OF`** (phát hiện mất mẫu nếu có cạnh chen vào trước khi đọc):

```c
/* Trả về 0 nếu thành công, -1 nếu hết thời gian chờ (timeout), -2 nếu Overcapture */
int8_t TIM3_MeasurePeriod_Polling(uint16_t *out_ticks, uint32_t timeout_ms) {
    uint32_t t_start = HAL_GetTick();
    uint16_t t1, t2;

    /* Chờ sườn lên thứ nhất (có timeout) */
    while ((TIM3->SR & TIM_SR_CC1IF) == 0U) {
        if ((HAL_GetTick() - t_start) >= timeout_ms) { return -1; }
    }
    if ((TIM3->SR & TIM_SR_CC1OF) != 0U) {
        TIM3->SR = ~TIM_SR_CC1OF;
        (void)TIM3->CCR1;
        return -2;
    }
    t1 = (uint16_t)TIM3->CCR1;                     /* Tự xóa CC1IF */

    /* Chờ sườn lên thứ hai (có timeout) */
    t_start = HAL_GetTick();
    while ((TIM3->SR & TIM_SR_CC1IF) == 0U) {
        if ((HAL_GetTick() - t_start) >= timeout_ms) { return -1; }
    }
    if ((TIM3->SR & TIM_SR_CC1OF) != 0U) {
        TIM3->SR = ~TIM_SR_CC1OF;
        (void)TIM3->CCR1;
        return -2;
    }
    t2 = (uint16_t)TIM3->CCR1;                     /* Tự xóa CC1IF */

    *out_ticks = (uint16_t)(t2 - t1);              /* Hợp lệ khi ARR = 0xFFFF, tràn <= 1 lần */
    return 0;
}
```

**Đánh giá:** Polling rất dễ kiểm tra trên Debugger để hiểu cơ chế dựng/xóa `CC1IF` và chốt `CCR1`, nhưng **chặn CPU trong lúc chờ cạnh**. Vì vậy trong ứng dụng thực tế luôn chuyển sang phương pháp **Interrupt**.

### 8.5.4 Xử lý sự kiện Capture bằng Interrupt

Khi dùng Interrupt (`TIM3_IRQHandler()` ở Mục 8.5.1 hoặc `HAL_TIM_IC_CaptureCallback()` ở Mục 8.5.2), CPU rảnh tay thực hiện các tác vụ khác ở `main()` và chỉ vào ISR đúng lúc có cạnh tín hiệu. Luồng xử lý an toàn kiểm tra `CC1OF` → đọc `CCR1` → tính `ΔN` → bật cờ `g_ready` để đẩy phần tính toán/hiển thị về `main()` được minh họa ở phần phải của **Hình 8.5**.

---

## 8.6 Kiểm chứng phần cứng bằng Debugger (`D8.1–D8.6`)

Mở cửa sổ *System Viewer / SFRs → TIM3* (Keil MDK) và *Watch / Live Expressions*, thực hiện đầy đủ 6 bước khảo sát ở Bảng 8.9 và ghi lại ảnh màn hình thanh ghi vào báo cáo thực hành:

| Bài Debug | Thao tác thực hiện trên Debugger | Hiện tượng & Giá trị mong đợi cần giải thích |
| :-: | :--- | :--- |
| **D8.1** | Cho `TIM3` chạy (`CEN = 1`), tạm dừng (*Pause*) vài lần và theo dõi `TIM3->CNT`, `TIM3->PSC`, `TIM3->ARR`. | `PSC = 83`, `ARR = 65 535`; `CNT` tăng đều trong dải `0..65 535` (khi bật `DBG_TIM3_STOP`, `CNT` đứng yên lúc CPU tạm dừng). |
| **D8.2** | Đặt **Breakpoint** ở dòng đầu trong `TIM3_IRQHandler()` (hoặc `HAL_TIM_IC_CaptureCallback()`) khi cấp xung `1 kHz` vào `PC6`. | Chương trình dừng đúng khi xuất hiện sườn lên trên `PC6` (không dừng khi ngắt dây tín hiệu). |
| **D8.3** | Theo dõi `TIM3->CCR1` qua hai lần chạm Breakpoint liên tiếp (hoặc trên *Live Watch*). | `CCR1` thay đổi sau mỗi cạnh lên; với nguồn `1 kHz` chạy liên tục không bị dừng giữa chừng, hiệu `(uint16_t)(t2 - t1) ≈ 1 000` ticks. |
| **D8.4** | Bước từng lệnh (*Step Over*) qua dòng đọc `TIM3->CCR1` và quan sát bit `CC1IF` trong `TIM3->SR`. | Trước khi đọc `CCR1`: `SR.CC1IF = 1`; ngay sau lệnh đọc `TIM3->CCR1`, bit `CC1IF` **tự động về `0`** (không cần lệnh ghi xóa). |
| **D8.5** | Để kiểm chứng Overcapture mà không bị `DBG_TIM3_STOP` làm đóng băng `TIM3`, tạm bỏ bit `DBG_TIM3_STOP` (hoặc giữ CPU chạy nhưng tạo trễ giả lập `2 ms` trong ISR khi cấp xung `1 kHz`) để cạnh mới đến trước khi đọc `CCR1`, quan sát `TIM3->SR`. | Bit **`CC1OF` (Overcapture)** chuyển lên `1`, xác nhận có mất mẫu do CPU xử lý chậm hơn cạnh vào; sau khi xóa `~TIM_SR_CC1OF`, `CC1OF` về `0` (nhớ bỏ trễ giả lập và khôi phục `DBG_TIM3_STOP` sau thí nghiệm). |
| **D8.6** | Thử đổi `IC1F` từ `0x0` (tắt lọc) sang `0x3` hoặc `0xF` khi cấp tín hiệu có nhiễu đường dây. | Khi bật `IC1F`, các gai nhiễu ngắn bị loại và kết quả đo tần số ổn định hơn; ghi nhận rõ cấu hình `CKD` và `IC1F` đã dùng. |

*Bảng 8.9 – Sáu bài khảo sát phần cứng Input Capture trên Debugger (`D8.1–D8.6`).*

---

## 8.7 Bài tập ứng dụng và Bài tập tích hợp (`Bài 8A` & `Bài 8B`)

### 8.7.1 Bài 8A *(Bắt buộc)* – Đo tần số tín hiệu đầu vào bằng Input Capture

- **Mục tiêu:** Tự cấu hình hoàn chỉnh chuỗi đo tần số bằng phần cứng Timer trên chân `PC6` (`TIM3_CH1`, `AF2`).
- **Yêu cầu theo 5 mức tăng dần:**
  - *Mức 1:* Cấu hình `TIM3_CH1` Input Capture bằng **HAL** (`PSC = 83`, `ARR = 65 535`, bắt sườn lên).
  - *Mức 2:* Đọc `CCR1` ở hai cạnh lên liên tiếp và tính chu kỳ theo bước đếm `ΔN`.
  - *Mức 3:* Quy đổi sang tần số `f` (Hz) với nhiều mức nguồn phát khác nhau (ví dụ `100 Hz`, `500 Hz`, `1 kHz`, `5 kHz`), so sánh giá trị đo với giá trị nguồn phát.
  - *Mức 4:* Kiểm tra trường hợp `t₂ < t₁` (tràn bộ đếm 1 lần) trên Debugger và kiểm chứng khi đổi `ARR = 9 999` (bắt buộc dùng công thức nhánh theo `ARR`).
  - *Mức 5:* Viết lại toàn bộ cấu hình bằng thanh ghi **CMSIS** (Mục 8.5.1) và giải thích vì sao đo bằng Input Capture chính xác hơn đếm thời gian bằng vòng lặp phần mềm.

### 8.7.2 Bài 8B *(Bắt buộc – Bài tích hợp cuối cụm Chương 06–07–08)*: Tạo và đo kiểm tín hiệu PWM bằng hai Timer

Đây là **bài tập tổng hợp liên kết toàn bộ 3 chương Timer**: vận dụng **Chương 06** (Time-Base `1 µs/tick`), **Chương 07** (`TIM4` phát PWM `1 kHz`) và **Chương 08** (`TIM3` đo lại chu kỳ và Duty Cycle bằng Input Capture) ngay trên một bo mạch **Kit F4VE** mà không cần máy phát xung ngoài (Hình 8.5):

<div align="center">

![Sơ đồ đấu nối bài tích hợp TIM4 phát PWM trên PD12 sang TIM3 Input Capture trên PC6 và lưu đồ xử lý ngắt an toàn](images/ch08/fig_8_5_loopback_tim4_pwm_to_tim3_ic.png)

*Hình 8.5 – Bài tập tích hợp cuối cụm Timer: nối dây loopback `PD12` (`TIM4_CH1` phát PWM `1 kHz`) sang `PC6` (`TIM3_CH1` đo Input Capture) trên Kit F4VE (trái) và lưu đồ xử lý ngắt `TIM3_IRQHandler()` an toàn có kiểm tra `CC1OF` (phải).*

</div>

> [!WARNING] **Kiểm tra phần cứng Kit F4VE trước khi đấu nối dây loopback:**
> Sơ đồ trên Hình 8.5 thể hiện nguyên lý kết nối giữa hai Timer độc lập (`TIM4_CH1` trên `PD12` → `TIM3_CH1` trên `PC6`, cả hai đều `AF2`, mức logic `3,3 V`). Trước khi cắm dây trên bo mạch thực tế, sinh viên cần kiểm tra: (1) không cắm màn hình TFT (bus FSMC dùng nhóm chân Port D); (2) đối chiếu đúng sơ đồ chân header của phiên bản kit đang dùng để tránh xung đột ngoại vi onboard; (3) tuyệt đối không dùng cùng một chân/kênh vừa phát vừa đo.

**Thông số thiết kế và 7 bước thực hiện bắt buộc:**
1. Cấu hình **`TIM4_CH1` (`PD12`, `AF2`)** phát PWM `1 kHz` (`TIMCLK = 84 MHz`, `PSC = 83`, `ARR = 999`, `PWM Mode 1`, `CC1P = 0` Active High).
2. Nối một dây nối ngắn từ `PD12` sang `PC6` (`TIM3_CH1`, `AF2`).
3. Cấu hình **`TIM3_CH1` (`PC6`)** ở chế độ Input Capture (`PSC = 83`, `ARR = 65 535`, `1 µs/tick`) sử dụng kỹ thuật đổi cực tính trong `HAL_TIM_IC_CaptureCallback()` (sườn lên → lưu `t_rise`, đổi sang sườn xuống → lưu `t_fall`, tính `ΔN_HIGH`, đổi lại sườn lên → lưu `t_rise_next`, tính `ΔN_period`).
4. Lần lượt đổi `TIM4->CCR1` qua các mức **`200` (`20%`) / `250` (`25%`)**, **`500` (`50%`)** và **`750` (`75%`) / `800` (`80%`)**.
5. Đọc `f_measured` và `duty_measured` trên *Live Expressions* (Debugger), lập bảng đối chiếu giữa **giá trị thiết lập trên `TIM4`** và **giá trị đo được trên `TIM3`**.
6. Nếu có sai lệch nhỏ (ví dụ `±1` tick → `±0,1%`), giải thích rõ nguyên nhân từ sai số lượng tử hóa (Mục 8.3.6).
7. Rút ra điểm khác biệt cốt lõi giữa việc dùng `TIM4` để **tạo PWM** (Output Compare) và dùng `TIM3` để **đo PWM** (Input Capture).

---

## 8.8 Nội dung mở rộng và đọc thêm

### 8.8.1 Xử lý tràn nhiều lần (`≥ 2` lần tràn)

Khi chu kỳ tín hiệu cần đo dài hơn một chu kỳ tràn của Timer (`T_x > T_overflow`), công thức modulo một lần tràn không còn đủ vì không biết bộ đếm đã quay vòng bao nhiêu lần. Khi đó có hai hướng giải quyết:
1. **Cách đơn giản (khuyến nghị khi có thể):** Tăng `PSC` (giảm `f_CNT`) hoặc chuyển sang Timer 32-bit (`TIM2`/`TIM5`) để toàn bộ chu kỳ đo nằm gọn trong một chu kỳ tràn.
2. **Cách đếm số lần tràn (`Update Event`):** Bật đồng thời ngắt cập nhật (`TIM_DIER_UIE`) để tăng biến đếm `N_ovf` mỗi khi `CNT` tràn `ARR`. Tổng số tick giữa hai cạnh là:

$$
\Delta N_{\text{total}} = N_{\text{ovf}} \times (\text{ARR} + 1) + t_2 - t_1
$$

*(Lưu ý kỹ thuật khi tự cài đặt: phải xử lý cẩn thận trường hợp cạnh Capture xuất hiện sát thời điểm tràn `UIF = 1` để tránh cộng thiếu hoặc cộng dư 1 chu kỳ `ARR + 1` do thứ tự phục vụ ngắt giữa `CC1IF` và `UIF`.)*

### 8.8.2 Chế độ PWM Input Mode

Phương pháp đổi cực tính `CCxP` trong ngắt (Mục 8.3.4) rất dễ hiểu ở mức nền tảng, nhưng nếu xung quá hẹp hoặc tần số cao, CPU có thể vào ISR trễ hơn độ rộng xung và bỏ lỡ cạnh xuống. **PWM Input Mode** là một cấu hình đặc biệt của Input Capture dùng **đúng 1 chân vật lý** nhưng kết hợp **2 kênh Capture nội bộ** và **Slave Reset Mode** để phần cứng tự động đo đồng thời cả chu kỳ lẫn độ rộng xung.

#### Nguyên lý Direct/Indirect Input và Slave Reset Mode
Trên cặp kênh `CH1`/`CH2` (ví dụ chân vật lý `PC6` = `TIM3_CH1` = `TI1`, Hình 8.7):
- **Kênh IC1 (`CC1S = 01b` – `DIRECTTI`):** Nhận trực tiếp `TI1FP1`, cấu hình bắt **sườn lên** (`Rising Edge`).
- **Kênh IC2 (`CC2S = 10b` – `INDIRECTTI`):** Nhận chéo cùng tín hiệu từ chân `TI1` qua nhánh `TI1FP2`, cấu hình bắt **sườn xuống** (`Falling Edge`).
- **Slave Mode Controller (`TIMx_SMCR`):** Chọn nguồn kích `TS[2:0] = 101b` (`TI1FP1`) và chế độ `SMS[2:0] = 100b` (**Reset Mode**). Tại mỗi sườn lên mới của tín hiệu vào, phần cứng **chốt `CNT → CCR1`** (chu kỳ `T`) ngay trước khi tự động đưa **`TIMx_CNT = 0`**; đến sườn xuống tiếp theo, kênh 2 **chốt `CNT → CCR2`** (độ rộng mức cao `T_HIGH`) (Hình 8.7).

<div align="center">

![Sơ đồ khối ánh xạ kép trên 1 chân vật lý trong chế độ PWM Input Mode](images/ch08/fig_8_6_pwm_input_mode_block.png)

*Hình 8.7 – Sơ đồ khối ánh xạ kép trên một chân vật lý `PC6` (`TIM3_CH1`) trong chế độ **PWM Input Mode** (`IC1 Direct` chốt chu kỳ, `IC2 Indirect` chốt độ rộng `T_HIGH`, `Slave Reset` tự xóa `CNT`).*

</div>

<div align="center">

![Giản đồ thời gian chế độ PWM Input Mode theo RM0090 Figure 162](images/ch08/fig_8_7_pwm_input_timing.png)

*Hình 8.7 – Giản đồ thời gian đo đồng thời chu kỳ (`CCR1`) và độ rộng xung (`CCR2`) trong chế độ PWM Input Mode (Phỏng theo RM0090 Rev 21, Figure 162).*

</div>

#### Công thức và 4 điều kiện an toàn
Nhờ `CNT` tự reset về `0` ở đầu mỗi chu kỳ:

$$
T = \frac{\text{CCR1} \times (\text{PSC} + 1)}{F_{\text{TIMCLK}}}, \qquad f = \frac{F_{\text{TIMCLK}}}{\text{CCR1} \times (\text{PSC} + 1)}, \qquad D\ (\%) = \frac{\text{CCR2}}{\text{CCR1}} \times 100\%
$$

**Bốn điều kiện an toàn bắt buộc khi triển khai PWM Input Mode:**
1. **Chỉ dùng cặp `CH1`/`CH2` (`TI1` hoặc `TI2`):** `TIMx_SMCR` chỉ hỗ trợ `TI1FP1` và `TI2FP2` làm nguồn Trigger Reset, không áp dụng được cho `CH3`/`CH4`.
2. **Chỉ sử dụng kết quả sau khi hoàn thành tối thiểu một chu kỳ đầy đủ:** Giá trị `CCR1`/`CCR2` ở cạnh lên đầu tiên chưa phản ánh chu kỳ thực (do `CNT` trước đó chưa được reset bởi `TI1FP1`), nên cần bỏ qua cạnh đầu tiên trong Callback.
3. **Luôn kiểm tra `CCR1 > 0` trước khi thực hiện phép chia** để tránh lỗi chia cho `0`.
4. **Cần cơ chế Timeout và đọc đồng bộ (critical section) khi tín hiệu vào bị mất:** Khởi tạo `g_last_edge_ms = HAL_GetTick()` khi bắt đầu đo và kiểm tra quá thời gian chờ để đặt lại `f = 0`, `Duty = 0%`.

| Tiêu chí | Đổi cực tính `CCxP` trong ISR (Mục 8.3.4) | PWM Input Mode (Mục 8.8.2) |
| :--- | :--- | :--- |
| **Số kênh Timer tiêu thụ** | `1` kênh (bất kỳ `CH1–CH4`) | **`2` kênh** (`CH1` và `CH2`, nhưng chỉ dùng `1` chân vật lý) |
| **Can thiệp của CPU** | Phải vào ISR ở **cả hai sườn** và đảo bit `CCxP` | Chỉ cần đọc `CCR1`, `CCR2` một lần mỗi chu kỳ (tại sườn lên) |
| **Khả năng đo xung hẹp** | Dễ bỏ lỡ sườn xuống nếu độ rộng xung ngắn hơn độ trễ ISR | **Tốt hơn nhiều** vì hai kênh chốt độc lập bằng phần cứng |
| **Phạm vi học phần** | **Kiến thức bắt buộc** (Buổi 12) | **Kiến thức mở rộng** (tự đọc / Bài 8C) |

*Bảng 8.10 – So sánh phương pháp đo PWM bằng đổi cực tính phần mềm và chế độ PWM Input Mode.*

#### Bài 8C *(Mở rộng)* – Đo PWM bằng chế độ PWM Input Mode

```c
extern TIM_HandleTypeDef htim3;

static volatile uint32_t g_pwm_period_ticks = 0U;
static volatile uint32_t g_pwm_high_ticks   = 0U;
static volatile uint32_t g_last_edge_ms     = 0U;
static volatile uint8_t  g_first_edge_seen  = 0U;
static volatile uint8_t  g_pwm_valid_cycle  = 0U;

HAL_StatusTypeDef TIM3_PWM_Input_Init(void) {
    TIM_SlaveConfigTypeDef sSlaveConfig = {0};
    TIM_IC_InitTypeDef     sConfigIC    = {0};

    htim3.Instance               = TIM3;
    htim3.Init.Prescaler         = 83U;            /* 1 MHz (1 us/tick) */
    htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim3.Init.Period            = 0xFFFFU;
    htim3.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_IC_Init(&htim3) != HAL_OK) { return HAL_ERROR; }

    /* Kênh 1 (Direct TI1): bắt sườn lên -> chốt chu kỳ vào CCR1 */
    sConfigIC.ICPolarity  = TIM_INPUTCHANNELPOLARITY_RISING;
    sConfigIC.ICSelection = TIM_ICSELECTION_DIRECTTI;
    sConfigIC.ICPrescaler = TIM_ICPSC_DIV1;
    sConfigIC.ICFilter    = 0x02U;
    if (HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_1) != HAL_OK) { return HAL_ERROR; }

    /* Kênh 2 (Indirect TI1): bắt sườn xuống -> chốt T_HIGH vào CCR2 */
    sConfigIC.ICPolarity  = TIM_INPUTCHANNELPOLARITY_FALLING;
    sConfigIC.ICSelection = TIM_ICSELECTION_INDIRECTTI;
    if (HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_2) != HAL_OK) { return HAL_ERROR; }

    /* Slave Mode Controller: Reset CNT về 0 tại mỗi sườn lên TI1FP1 */
    sSlaveConfig.SlaveMode       = TIM_SLAVEMODE_RESET;
    sSlaveConfig.InputTrigger    = TIM_TS_TI1FP1;
    sSlaveConfig.TriggerPolarity = TIM_TRIGGERPOLARITY_RISING;
    sSlaveConfig.TriggerFilter   = 0x02U;
    if (HAL_TIM_SlaveConfigSynchro(&htim3, &sSlaveConfig) != HAL_OK) { return HAL_ERROR; }

    /* Khởi tạo mốc thời gian timeout trước khi chạy */
    g_first_edge_seen = 0U;
    g_pwm_valid_cycle = 0U;
    g_last_edge_ms    = HAL_GetTick();

    /* Khởi động CH1 (có ngắt) và CH2 (chạy nền) */
    if (HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1) != HAL_OK) { return HAL_ERROR; }
    return HAL_TIM_IC_Start(&htim3, TIM_CHANNEL_2);
}

void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim) {
    if ((htim->Instance == TIM3) && (htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1)) {
        uint32_t period = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
        uint32_t high   = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_2);
        g_last_edge_ms  = HAL_GetTick();

        if (g_first_edge_seen == 0U) {
            /* Bỏ qua cạnh lên đầu tiên vì CNT trước đó chưa được Slave Reset */
            g_first_edge_seen = 1U;
            return;
        }
        g_pwm_period_ticks = period;
        g_pwm_high_ticks   = high;
        g_pwm_valid_cycle  = 1U;
    }
}

/* Gọi trong main(): đọc nguyên tử (critical section), kiểm tra CCR1 > 0 và timeout (> 100 ms) */
void App_ReadPWMInput(uint32_t *freq_hz, float *duty_pct) {
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    uint32_t period   = g_pwm_period_ticks;
    uint32_t high     = g_pwm_high_ticks;
    uint32_t last_ms  = g_last_edge_ms;
    uint8_t  valid    = g_pwm_valid_cycle;
    __set_PRIMASK(primask);

    if ((HAL_GetTick() - last_ms) > 100U) {
        *freq_hz  = 0U;
        *duty_pct = 0.0f;
        return;
    }
    if ((valid != 0U) && (period > 0U)) {
        *freq_hz  = 1000000UL / period;
        *duty_pct = ((float)high * 100.0f) / (float)period;
    }
}
```

### 8.8.3 Hướng mở rộng sang học phần Ghép nối ngoại vi

> [!NOTE] **Chuyển tiếp sang Giai đoạn 3 – Học phần Ghép nối ngoại vi và Ứng dụng:**
> Ngoài chế độ Input Capture nền tảng học trong Chương 08, hệ thống Timer STM32F4 còn hỗ trợ các chuyên đề ứng dụng chuyên sâu sẽ được nghiên cứu ở học phần sau:
> - **Encoder Interface Mode:** Một số Timer (`TIM1–TIM5`, `TIM8`) cho phép giải mã trực tiếp tín hiệu hai pha lệch `90°` (`A`/`B`), tự động xác định chiều quay và tăng/giảm `TIMx_CNT` *(khi sử dụng sau này cần kiểm tra kỹ quy ước `PPR`/`CPR` trong datasheet cảm biến, không mặc nhiên nhân 4 nếu chưa xác định định nghĩa của nhà sản xuất)*.
> - **Đo cảm biến siêu âm (`HC-SR04`)** kết hợp cầu phân áp `5 V → 3,3 V` và **Input Capture kết hợp DMA** thu thập chuỗi thời gian tốc độ cao.

---

## 8.9 Tổng kết và lỗi thường gặp

### 8.9.1 Tóm tắt kiến thức cốt lõi và liên kết cụm Chương 06 – Chương 07 – Chương 08

1. **Input Capture (`CCxS ≠ 00b`)** dùng mạch phần cứng chốt giá trị tức thời của `TIMx_CNT` vào `TIMx_CCRx` khi phát hiện cạnh hợp lệ trên chân `TIx` — dùng để **đo thời gian**, không đo biên độ điện áp.
2. **Bốn tầng tiền xử lý ngõ vào:** Bộ lọc số (`ICxF`, `T_filter ≈ N / f_sampling`, khác chống dội nút nhấn) → Chọn sườn (`CCxP`/`CCxNP`) & ánh xạ (`Direct`/`Indirect`) → Bộ chia sự kiện (`ICxPSC`, khác `PSC`!) → Chốt `CNT → CCRx` và dựng cờ `CCxIF`/`CCxOF`.
3. **Phân biệt Overflow và Overcapture:** `UIF` báo bộ đếm `CNT` tràn `ARR`; `CCxOF` báo có cạnh Capture mới đến khi `CCxIF = 1` (CPU chưa kịp đọc `CCRx`, gây mất mẫu).
4. **Xử lý tràn chính xác:** Phép trừ không dấu `(uint16_t)(t2 - t1)` chỉ tự modulo khi **`ARR = 65 535`** trên Timer 16-bit và tràn tối đa 1 lần; với **`ARR` tùy chỉnh** bắt buộc tính nhánh `(ARR + 1 − t1) + t2`.
5. **Độ phân giải ≠ Độ chính xác:** Công thức `ε ≈ 1 / ΔN` chỉ ước lượng sai số lượng tử hóa; độ chính xác tổng phụ thuộc clock HSE/PLL, lọc số `ICxF`, nhiễu tín hiệu, `CCxOF` và xử lý phần mềm.

Bảng 8.11 tổng kết mạch kiến thức thống nhất của toàn bộ cụm **Chương 06 – Chương 07 – Chương 08**:

| Chương | Câu hỏi trung tâm | Vai trò của `CNT` và `CCRx` | Bài toán xương sống (`TIM3`, `84 MHz`, `PSC = 83`) |
| :--- | :--- | :--- | :--- |
| **Chương 06** *(Buổi 08–09)* | Timer đếm thời gian như thế nào? | Tạo thước đo thời gian (`PSC`, `CNT`, `ARR`, `UEV`, `UIF`) | Tạo mốc định thời `1 ms` (`1 µs/tick`, `ARR = 999`) |
| **Chương 07** *(Buổi 10–11)* | Timer tạo sự kiện và tín hiệu đầu ra như thế nào? | Phần mềm ghi `CCRx` → phần cứng so sánh `CNT = CCRx` → xuất chân | Tạo xung OC Toggle và PWM `1 kHz` (`PA6` / `PD12`, Duty `25/50/75%`) |
| **Chương 08** *(Buổi 12)* | Timer ghi nhận thời điểm và đo tín hiệu đầu vào như thế nào? | Cạnh tín hiệu ngoài → phần cứng chốt `CNT → CCRx` → CPU đọc | Đo chu kỳ, tần số và Duty của chính xung PWM `1 kHz` (`PC6`) |

*Bảng 8.11 – Tổng kết liên kết xuyên suốt cụm Timer (Chương 06 – Chương 07 – Chương 08).*

### 8.9.2 Bảng tổng hợp lỗi thường gặp khi lập trình Input Capture

| STT | Hiện tượng quan sát | Nguyên nhân gốc | Cách khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | **Cấp tín hiệu vào `PC6` nhưng không vào ngắt Capture** | Chưa bật clock `GPIOC`/`TIM3`; sai `MODER`/`AFR` (`AF2`); chưa bật `CC1E`/`CC1IE`/`CEN`; thiếu `TIM3_IRQHandler()` hoặc chưa bật NVIC | Kiểm tra lần lượt thanh ghi trên Debugger theo Bảng 8.7 |
| 2 | **Tần số đo sai đúng 2 lần** | Quên quy tắc `TIMCLK = 2 × PCLK1 = 84 MHz` (lấy nhầm `42 MHz`) hoặc chưa kiểm tra `SystemClock_Config()` | Kiểm chứng `RCC->CFGR` và `TIMCLK` thực tế |
| 3 | **Chu kỳ đo đầu tiên bị sai hẳn** | Quên ghi `TIM3->EGR = TIM_EGR_UG` nên `PSC` chưa nạp xuống tầng Shadow ở chu kỳ đầu | Phát `UG`, xóa sạch `TIM3->SR = 0` và `CNT = 0` trước khi bật `CEN` |
| 4 | **Giá trị `ΔN` nhảy vọt hoặc ra số âm khi bộ đếm tràn** | Dùng biến có dấu (`int`) hoặc dùng ép kiểu `(uint16_t)(t2 - t1)` khi `ARR ≠ 65 535` | Dùng `uint16_t` khi `ARR = 0xFFFF`; dùng công thức nhánh theo `ARR` khi `ARR` tùy chỉnh |
| 5 | **Tần số đo chập chờn mạnh** | Gai nhiễu điện trên dây tín hiệu ngoài | Bật bộ lọc số `IC1F` phù hợp (ví dụ `0x3`); không dùng nút nhấn cơ khí chưa chống dội làm nguồn xung |
| 6 | **Cờ `CC1OF` liên tục bật lên `1`** | ISR quá dài (gọi `HAL_Delay()`, tính toán nặng) hoặc tần số tín hiệu vào quá cao | Giữ ISR cực ngắn (chỉ đọc `CCR1` và đặt cờ), đẩy tính toán về `main()`, cân nhắc `IC1PSC` |
| 7 | **PWM Input Mode không ra kết quả hoặc treo chia `0`** | Quên đặt CH2 là `INDIRECTTI`, sai `TS = TI1FP1`/`SMS = RESET`, chưa bỏ qua cạnh đầu hoặc chia khi `CCR1 == 0` | Kiểm tra cấu hình 2 kênh + `SMCR`, bỏ qua cạnh đầu, luôn kiểm tra `CCR1 > 0` và bổ sung timeout mất tín hiệu |
| 8 | **Đo tín hiệu ảnh hưởng LED hoặc thiết bị trên Kit F4VE** | Cắm nhầm chân đã nối LED (`PA6`, `PA7`), nền TFT (`PB1`), Flash (`PB0`, `PB3–PB5`) hoặc cắm đồng thời màn hình TFT khi dùng `PD12` | Dùng `PC6` cho `TIM3_CH1`, kiểm tra sơ đồ bo mạch thực tế trước khi đấu dây |

*Bảng 8.12 – Tổng hợp 8 lỗi kỹ thuật phổ biến nhất khi thiết kế và gỡ rối Input Capture (xem thêm Phụ lục C).*

---

## 8.10 Câu hỏi ôn tập và bài tập

### Nhóm A – Câu hỏi nhận biết, hiểu (`Q8.1–Q8.7`) và Trắc nghiệm nhanh

**1. Câu hỏi khái niệm cốt lõi (`Q8.1–Q8.7`):**
- **Q8.1:** Trình bày nguyên lý hoạt động của Input Capture; giải thích vì sao Input Capture đo thời gian sự kiện chứ không đo trực tiếp điện áp.
- **Q8.2:** Phân biệt Input Capture (Chương 08) và Output Compare (Chương 07) theo chiều truyền dữ liệu của thanh ghi `TIMx_CCRx`.
- **Q8.3:** Giải thích vai trò của thanh ghi `TIMx_CCRx` trong Input Capture; vì sao không nên gọi `CCRx` là thanh ghi chỉ đọc tuyệt đối?
- **Q8.4:** Giải thích chức năng của `ICxF`, `ICxPSC` và `CCxP`; phân biệt rõ ba đại lượng **`PSC`**, **`ICxPSC`** và **`ICxF`**.
- **Q8.5:** Phân biệt ý nghĩa và cơ chế xóa cờ **`CCxIF`** với cờ **`CCxOF`** trong thanh ghi `TIMx_SR`.
- **Q8.6:** Phân biệt **Timer Overflow (`UIF`)** và **Input Overcapture (`CCxOF`)**; nêu nguyên nhân và hướng xử lý từng trường hợp.
- **Q8.7:** Giải thích vì sao chân ngõ vào tín hiệu của Input Capture (`PC6`) bắt buộc cấu hình chế độ **Alternate Function (`AF2`)** thay vì GPIO Input thông thường.

**2. Câu hỏi trắc nghiệm nhanh:**

**Câu 1.** Ở chế độ Input Capture (`CCxS ≠ 00b`), thao tác chính lên `TIMx_CCRx` là:  
A. CPU ghi mốc so sánh vào `CCRx` | B. Phần cứng chốt `TIMx_CNT` vào `CCRx` khi có cạnh hợp lệ, CPU đọc ra để tính | C. Chỉ dùng để xuất PWM | D. Chỉ tồn tại trên `TIM6`/`TIM7`

**Câu 2.** Thao tác nào sau đây tự động xóa cờ `CC1IF` về `0` trong chế độ Input Capture?  
A. Đọc thanh ghi `TIMx->CNT` | B. Đọc thanh ghi `TIMx->CCR1` | C. Ghi `1` vào `TIMx->SR` | D. Đọc `TIMx->PSC`

**Câu 3.** Cờ **`CC1OF`** (Overcapture) được phần cứng bật lên `1` khi nào?  
A. Khi bộ đếm `CNT` đếm chạm `ARR` và quay về `0` | B. Khi có sự kiện Capture mới trong lúc cờ `CC1IF` vẫn bằng `1` (CPU chưa kịp đọc `CCR1`) | C. Khi `IC1F = 0` | D. Khi tắt `CEN`

**Câu 4.** Phép tính `uint16_t d = (uint16_t)(t2 - t1)` tự xử lý đúng `1` lần tràn bộ đếm trong điều kiện nào?  
A. Với mọi giá trị `ARR` bất kỳ | B. Khi Timer 16-bit đặt **`ARR = 65 535` (`0xFFFF`)** và tràn tối đa `1` lần | C. Khi tràn `2` lần trở lên | D. Chỉ khi dùng kiểu `int16_t`

**Câu 5.** Bộ chia **`IC1PSC = DIV4`** tác động trực tiếp lên đại lượng nào?  
A. Chia tần số xung nhịp đưa vào bộ đếm `TIMx_CNT` | B. Chỉ chốt dữ liệu sau mỗi `4` sườn tín hiệu đầu vào hợp lệ | C. Chia xung `f_DTS` của bộ lọc số | D. Chia tần số bus APB1

**Câu 6.** Trong chế độ **PWM Input Mode** dùng chân `TI1`, hai kênh `IC1` và `IC2` được ánh xạ lần lượt là:  
A. Cả hai đều `DIRECTTI` | B. `IC1 = DIRECTTI` (bắt sườn lên, đo chu kỳ), `IC2 = INDIRECTTI` (bắt sườn xuống, đo `T_HIGH`) | C. Cả hai đều `INDIRECTTI` | D. Chỉ dùng một kênh `IC1`

**Câu 7.** Trong **PWM Input Mode**, bộ điều khiển tớ (`TIMx_SMCR`) đặt `SMS[2:0]` bằng:  
A. `001b` | B. `100b` (**Reset Mode**) | C. `110b` (Trigger Mode) | D. `111b` (External Clock Mode 1)

**Câu 8.** Nếu Timer đếm ở `1 MHz` (`1 µs/tick`), khẳng định nào sau đây là **đúng**?  
A. Độ chính xác tuyệt đối của toàn phép đo luôn bằng `1 µs` | B. `1 µs` là **độ phân giải thời gian**; sai số thực tế còn phụ thuộc clock HSE/PLL, bộ lọc `ICxF`, nhiễu tín hiệu và xử lý phần mềm | C. Không bao giờ xảy ra sai số lượng tử hóa | D. Không đo được tín hiệu dưới `1 kHz`

---

### Nhóm B – Bài tập tính toán (`Bài 1 – Bài 5`)

1. **Bài 1 – Tính chu kỳ và tần số:** `TIM3` có `F_TIMCLK = 84 MHz`, `PSC = 83`. Hai lần Capture sườn lên liên tiếp (không tràn) thu được `CCR1_1 = 1 200` và `CCR1_2 = 2 200`. Tính: (a) `f_CNT`; (b) thời gian mỗi tick `Δt`; (c) chu kỳ `T`; (d) tần số `f` của tín hiệu vào.
2. **Bài 2 – Xử lý tràn bộ đếm:** Timer 16-bit chạy tự do (`ARR = 65 535`). Hai mốc chụp liên tiếp là `CCR1_1 = 65 000` và `CCR1_2 = 100` (tràn 1 lần). Tính số tick `ΔN` giữa hai lần Capture, giải thích vì sao phép trừ số nguyên không dấu 16-bit xử lý đúng trường hợp này, và giải thích điều gì xảy ra nếu `ARR` được đổi thành `9 999`.
3. **Bài 3 – Tính Duty Cycle:** Timer đếm `1 MHz` (`1 µs/tick`), kết quả Capture đo được `N_period = 2 000` ticks và `N_HIGH = 500` ticks. Tính chu kỳ, tần số, thời gian mức cao `T_HIGH` và `Duty Cycle`.
4. **Bài 4 – Lựa chọn `PSC` theo phạm vi đo:** Timer 16-bit (`ARR = 65 535`) có `F_TIMCLK = 84 MHz`. Cần đo tín hiệu có tần số thấp nhất **`1 Hz`** sao cho chu kỳ tín hiệu không vượt quá một chu kỳ tràn của Timer (`T_overflow ≥ 1 s`). Tìm giá trị nguyên **`PSC` nhỏ nhất** phù hợp.
5. **Bài 5 – Phân tích sai số lượng tử hóa:** Đo tín hiệu `10 kHz` bằng Input Capture. (a) Với `f_CNT = 1 MHz`, tính `ΔN` và ước lượng sai số lượng tử hóa `1 / ΔN`. (b) Nếu tăng `f_CNT` lên `10 MHz`, tính lại `ΔN` và ước lượng sai số lượng tử hóa; giải thích vì sao đây mới chỉ là sai số lượng tử hóa gần đúng chứ chưa phải sai số tổng của phép đo.

---

### Nhóm C – Bài tập lập trình phân tầng (`L8.1–L8.5`)

| Mã bài | Nội dung lập trình trên Kit F4VE (`TIM3_CH1 / PC6`) | Mức độ |
| :-: | :--- | :-: |
| **L8.1** | Cấu hình `TIM3` Input Capture bằng **HAL** đo chu kỳ và tần số theo phương pháp **Polling có timeout** (`HAL_TIM_IC_Start()`) rồi chuyển sang **Interrupt** (`HAL_TIM_IC_Start_IT()`) | Cơ bản *(Bắt buộc)* |
| **L8.2** | Viết lại hoàn chỉnh bài đo tần số bằng thanh ghi **CMSIS** (Mục 8.5.1), có cờ `g_overcap_error` và dùng vùng găng `__get_PRIMASK()`/`__set_PRIMASK()` | Trung bình *(Bắt buộc)* |
| **L8.3** | Thực hiện xử lý tràn cho cả hai cấu hình: `ARR = 65 535` (tràn 1 lần) và `ARR = 9 999` (tràn 1 lần, dùng công thức nhánh theo `ARR`) | Trung bình *(Bắt buộc)* |
| **L8.4** | **Bài tích hợp 2 Timer (Bài 8B):** Dùng `TIM4_CH1` (`PD12`) phát PWM `1 kHz` ở Duty `20% / 50% / 80%`, nối dây sang `PC6` để `TIM3_CH1` đo tần số và Duty bằng đổi cực tính; lập bảng đối chiếu sai lệch | Khá *(Bắt buộc)* |
| **L8.5** | **Mở rộng (Bài 8C):** Làm lại bài L8.4 bằng **PWM Input Mode** (`CH1` Direct + `CH2` Indirect + `Slave Reset`), bỏ qua cạnh đầu tiên, kiểm tra `CCR1 > 0` và timeout mất tín hiệu | Nâng cao *(Đọc thêm)* |

*Bảng 8.13 – Chuỗi 5 bài tập lập trình phân tầng Chương 08 (`L8.1–L8.5`) liên kết với bài tích hợp cuối cụm Chương 06–07–08.*

---

### Nhóm D – Bài tập kiểm chứng Debugger (`D8.1–D8.6`)

Sinh viên thực hiện trọn vẹn 6 bài kiểm chứng phần cứng **`D8.1` đến `D8.6`** quy định tại **Bảng 8.9 (Mục 8.6)** và đính kèm ảnh chụp cửa sổ *SFRs / Watch* cho các thanh ghi `TIM3->CNT`, `TIM3->CCR1`, `TIM3->SR` (`CC1IF`, `CC1OF`) và `TIM3->CCMR1` (`IC1F`) trong báo cáo thí nghiệm.

---

### 8.10.1 Đáp án và hướng dẫn giải ngắn gọn

- **Trắc nghiệm nhanh:** `1-B`, `2-B`, `3-B`, `4-B`, `5-B`, `6-B`, `7-B`, `8-B`.
- **Nhóm B – Bài tập tính toán:**
  - *Bài 1:* `f_CNT = 84 MHz / 84 = 1 MHz`; `Δt = 1 µs`; `ΔN = 2 200 − 1 200 = 1 000` ticks → **`T = 1 ms`**, **`f = 1 kHz`**.
  - *Bài 2:* **`ΔN = (65 536 − 65 000) + 100 = 636` ticks** (`(uint16_t)(100U - 65000U) = 636`). Vì `uint16_t` thực hiện số học modulo `2¹⁶ = 65 536`, khớp đúng `ARR + 1` khi `ARR = 65 535`. Nếu `ARR = 9 999`, bộ đếm quay vòng ở `10 000` chứ không phải `65 536`, nên bắt buộc tính `(9 999 + 1 − t1) + t2`.
  - *Bài 3:* `T = 2 000 µs = 2 ms`; **`f = 500 Hz`**; **`T_HIGH = 500 µs`**; **`Duty = (500 / 2 000) × 100% = 25%`**.
  - *Bài 4:* Điều kiện `T_overflow = (PSC + 1) × 65 536 / 84 000 000 ≥ 1 s` → `PSC + 1 ≥ 84 000 000 / 65 536 ≈ 1 281,74` → chọn `PSC + 1 = 1 282` → **`PSC = 1 281`** (`T_overflow ≈ 1,0002 s`, `f_min ≈ 0,9998 Hz`).
  - *Bài 5:* (a) Với `1 MHz`: `ΔN = 1 000 000 / 10 000 = 100` ticks → `ε_quantization ≈ 1 / 100 = 1%`. (b) Với `10 MHz`: `ΔN = 1 000` ticks → `ε_quantization ≈ 1 / 1 000 = 0,1%`. Đây chỉ là ước lượng sai số lượng tử hóa; sai số tổng còn chịu ảnh hưởng của thạch anh HSE/PLL, bộ lọc `ICxF`, nhiễu tín hiệu và độ trễ xử lý.

---

## 8.11 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual Rev 21 (June 2024)*: Chapter 18 (*General-purpose timers TIM2 to TIM5*) — Section 18.3.5 (*Input capture mode*), Section 18.3.6 (*PWM input mode*), Section 18.4.3 (`TIMx_SMCR`), 18.4.7 (`TIMx_CCMR1`), 18.4.9 (`TIMx_CCER`), Figure 159, Figure 160, Figure 162.
2. STMicroelectronics, *STM32F407xx Datasheet (STM32F407VET6, LQFP100)*: Table 9 – *Alternate function mapping* (`PC6 = TIM3_CH1 AF2`, `PD12 = TIM4_CH1 AF2`).
3. STMicroelectronics, *UM1725: Description of STM32F4 HAL and Low-layer drivers* & *STM32CubeF4 MCU Package (`v1.27.x / v1.28.x`)* — nhóm hàm `HAL_TIM_IC_*` trong `stm32f4xx_hal_tim.c/.h`.
4. Sơ đồ nguyên lý Kit STM32F407VET6 (F4VE V2.0): chân trống `PC6` (`TIM3_CH1`, `AF2`), `PD12` (`TIM4_CH1`, `AF2` khi không cắm TFT); các chân gắn ngoại vi onboard cần tránh xung đột (`PA6/PA7` LED D1/D3, `PB1` nền TFT, `PB0/PB3–PB5` Flash W25Q16, `PB6–PB8` header nRF24L01, `PA0` nút `WK_UP`).

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> Xem **[[Lab8 - Su dung Input Capture do tan so chu ky va Duty Cycle|Lab8: Input Capture đo tần số, chu kỳ, độ rộng xung và Duty Cycle (Buổi 12)]]** để triển khai đo kiểm tín hiệu loopback trên Kit F4VE *(phần ghép nối cảm biến siêu âm HC-SR04 thuộc học phần Ghép nối ngoại vi)*.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 07: Output Compare và Điều chế độ rộng xung PWM](Chương%2007%20(Mới)%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 09: Tích hợp Kiến thức và Kỹ thuật Debugger trong Lập trình STM32F4 →](Chương%2009%20(Mới)%20-%20Tích%20hợp%20kiến%20thức%20và%20Kỹ%20thuật%20Debugger%20trong%20Lập%20trình%20STM32F4.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_08 #input_capture #pwm_input #timer #do_tan_so #bare_metal #hal #debugger
