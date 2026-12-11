> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 8: Điều chế độ rộng xung (PWM) và Ứng dụng →](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md)

---

# Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)

> [!NOTE]
> **Tóm tắt nội dung chương:**
> Chương này trình bày hệ thống 14 bộ định thời (**Timers**) trên STM32F407 theo lộ trình **Bản đồ Timer (Vùng A & B) → phân rã 5 khối Basic Timer (`TIM6`) → mở rộng sang General-Purpose (`TIM2–TIM5`) và đọc thêm Advanced (`TIM1`, `TIM8`)**. Trọng tâm gồm cơ chế nhân đôi xung nhịp (`84 MHz` APB1 / `168 MHz` APB2), khối cơ sở thời gian Time-Base Unit (`PSC`, `CNT`, `ARR`, tầng đệm Shadow, bit `ARPE`), công thức chu kỳ $T_{\text{UEV}}$, lập trình Bare-metal kèm đóng gói thư viện `my_tim.h/.c`, thư viện STM32Cube HAL, chế độ đếm sự kiện ngoài (External Event Counter), bộ lọc số ngõ vào và 6 bài khảo sát Debugger (`Q7.1–Q7.6`) trên Kit STM32F407VET6 (F4VE).

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, người học có thể:
> 1. Phân loại ba nhóm Timer của STM32F407, định vị đúng Vùng A và Vùng B trên Bản đồ Timer và nêu phạm vi ứng dụng của từng nhóm.
> 2. Tính giá trị thanh ghi Prescaler (`PSC`) và Auto-Reload (`ARR`) theo chu kỳ hoặc tần số yêu cầu, với xung nhịp Timer là $84\text{ MHz}$ (APB1) hoặc $168\text{ MHz}$ (APB2).
> 3. Lập trình tạo trễ và ngắt chu kỳ bằng TIM6 theo hai cách: thao tác thanh ghi CMSIS và dùng thư viện HAL; tra cứu hàm API, macro theo 5 khối chức năng và nhận biết các lỗi thường gặp.
> 4. Cấu hình Timer ở chế độ đếm sự kiện ngoài (External Counter Mode) bằng thanh ghi và bằng HAL: chọn nguồn xung, cực tính và bộ lọc số; ứng dụng đếm xung từ chân `PA0` hoặc từ cảm biến.
> 5. Quan sát trên debugger (Keil MDK: *Watch / System Viewer*; STM32CubeIDE: *Live Expressions / SFRs*) trạng thái các thanh ghi `CNT`, `PSC`, `ARR`, `SR`, `DBGMCU->APB1FZ` của TIM6 và `CCMR1`, `SMCR` của TIM2.

> [!NOTE] **Kiến thức cần có**
> - Chương 2: Quản lý xung nhịp hệ thống RCC, tần số bus APB1 ($42\text{ MHz}$) và APB2 ($84\text{ MHz}$).
> - Chương 3: Kỹ thuật thao tác thanh ghi CMSIS, con trỏ cấu trúc, biến volatile và mặt nạ bit.
> - Chương 4: Cấu hình GPIO ngõ ra điều khiển LED (PA6, PA7) và chế độ Alternate Function (AF).
> - Chương 6: Bộ quản lý ngắt NVIC, mức ưu tiên ngắt và quy trình phục vụ ngắt ISR trong STM32F4.

---

## 7.1 Giới thiệu chung về hệ thống Timers trên vi điều khiển STM32F407

STM32F407 có 14 bộ định thời (Timer) phần cứng hoạt động độc lập với nhau. Mỗi Timer là một bộ đếm số điều khiển bởi xung nhịp. Khi bộ đếm đạt giá trị đã đặt trước, phần cứng tạo sự kiện hoặc gửi yêu cầu ngắt đến CPU và kênh DMA. Nhờ vậy Timer thực hiện các việc sau mà CPU không phải chạy vòng lặp chờ: tạo khoảng trễ, đo chu kỳ và độ rộng xung ngõ vào, xuất xung điều chế độ rộng (PWM), kích hoạt chuyển đổi cho ADC, DAC. Độ chính xác định thời phụ thuộc vào nguồn dao động của kit (thạch anh), thường sai lệch cỡ vài chục phần triệu (ppm).

Để học hệ thống Timer xuyên suốt ba chương (Chương 07, Chương 08 và Chương 09) mà không bị quá tải bởi sơ đồ mạch chi tiết, toàn bộ kiến trúc của một Timer đa năng được chia thành **4 vùng chức năng A, B, C, D** trên **Bản đồ Timer** (Hình 7.1). Chương 07 tập trung vào **Vùng A và Vùng B**; hai chương kế tiếp mở rộng sang **Vùng C** và **Vùng D** trên cùng bản đồ này:

<div align="center">

![Bản đồ tổng thể hệ thống Timer đa năng chia 4 vùng A, B, C, D](assets/ch07/fig_07_0_timer_roadmap.png)

*Hình 7.1 – Bản đồ tổng thể hệ thống Timer đa năng chia 4 vùng A–B–C–D. Chương 07 học Vùng A và B; Vùng C học ở Chương 08, Vùng D học ở Chương 09 (Phỏng theo RM0090 Rev 21, Figure 134 – General-purpose timer block diagram).*

</div>

| Vùng trên Hình 7.1 | Nội dung phần cứng chính | Phạm vi học |
| :---: | :--- | :---: |
| **Vùng A** | Nguồn xung và bộ chia: xung nội `CK_INT`, nguồn ngoài (`TIx`, `ETR`, `ITRx`), bộ chia `PSC` | **Chương 07** |
| **Vùng B** | Khối cơ sở thời gian: bộ đếm `CNT`, thanh ghi nạp lại `ARR`, sự kiện cập nhật `UEV`, cờ `UIF`, ngắt | **Chương 07** |
| **Vùng C** | Nhánh ngõ ra Capture/Compare: thanh ghi `CCRx`, bộ so sánh, `OCxM`, chân ngõ ra, điều chế PWM | Chương 08 |
| **Vùng D** | Nhánh ngõ vào Capture/Compare: bộ lọc `ICxF`, phát hiện cạnh, bộ chia `ICxPS`, chốt `CNT` vào `CCRx`, Encoder | Chương 09 |

### 7.1.1 Phân bổ tài nguyên 14 bộ Timers độc lập
STM32F407VET6 có 14 Timer, ký hiệu TIM1 đến TIM14. Mỗi Timer có khối cơ sở thời gian (Time-Base Unit) và các thanh ghi cấu hình riêng. Các Timer chia thành ba nhóm theo chức năng (xem mục 7.2) và nối với hai bus APB1, APB2.

### 7.1.2 Xung nhịp của Timer và cơ chế nhân đôi tần số
Timer không nhận xung trực tiếp từ thạch anh. Xung nhịp của Timer lấy từ bus APB, mà bus APB lấy từ SYSCLK qua bộ chia. STM32F407 có hai bus: APB1 (tốc độ thấp, tối đa 42 MHz) và APB2 (tốc độ cao, tối đa 84 MHz). Từ bus APB đến Timer có mạch nhân đôi tần số tự động (Clock Doubler) theo quy tắc của khối RCC:
- Nếu hệ số chia bus APB bằng 1 ($\text{Prescaler} = 1$), xung nhịp cấp cho Timer bằng chính tần số bus APB ($F_{\text{TIMCLK}} = F_{\text{PCLK}}$).
- Nếu hệ số chia bus APB lớn hơn 1 ($\text{Prescaler} > 1$, cụ thể là /2, /4, /8, /16), mạch nhân tần tự động kích hoạt, nhân đôi tần số xung cấp cho Timer ($F_{\text{TIMCLK}} = 2 \times F_{\text{PCLK}}$).

<div align="center">

![Sơ đồ cơ chế Clock Doubler cấp xung nhịp 84 MHz và 168 MHz cho hệ thống Timers STM32F407](assets/ch07/fig_07_1_clock_doubler_tree.png)

*Hình 7.2 – Cơ chế Clock Doubler cấp xung nhịp cho hệ thống Timers trên cây xung nhịp STM32F407 ở cấu hình `HCLK = 168 MHz` (Phỏng theo RM0090 Rev 21, Figure 16 – Clock tree).*

</div>

Cụ thể, khi hệ thống hoạt động ở tần số xung nhịp tối đa ($\text{SYSCLK} = \text{HCLK} = 168\text{ MHz}$):

**Các Timer thuộc Bus APB1 (TIM2, TIM3, TIM4, TIM5, TIM6, TIM7, TIM12, TIM13, TIM14):**
- Tần số bus APB1 là $42\text{ MHz}$ (hệ số chia APB1 Prescaler là $/4 \neq 1$).
- Mạch nhân đôi tự động kích hoạt:

$$F_{\text{TIMCLK(APB1)}} = 2 \times F_{\text{PCLK1}} = 2 \times 42\text{ MHz} = 84\text{ MHz}$$

- Khối Time-Base Unit của các Timer trên bus APB1 nhận xung nhịp cơ sở là $84\text{ MHz}$.

**Các Timer thuộc Bus APB2 (TIM1, TIM8, TIM9, TIM10, TIM11):**
- Tần số bus APB2 là $84\text{ MHz}$ (hệ số chia APB2 Prescaler là $/2 \neq 1$).
- Mạch nhân đôi tự động kích hoạt:

$$F_{\text{TIMCLK(APB2)}} = 2 \times F_{\text{PCLK2}} = 2 \times 84\text{ MHz} = 168\text{ MHz}$$

- Khối Time-Base Unit của các Timer trên bus APB2 nhận xung nhịp tối đa lên tới $168\text{ MHz}$ ($1\text{ tick} \approx 5.95\text{ ns}$).

### 7.1.3 Độ rộng thanh ghi đếm (16-bit và 32-bit)
Mỗi Timer được đặc trưng bởi độ rộng của thanh ghi đếm dữ liệu (TIMx_CNT) và thanh ghi tự động nạp lại (TIMx_ARR):
- **Hệ thống Timer 16-bit (TIM1, TIM3, TIM4, TIM6, TIM7, TIM8, TIM9, TIM10, TIM11, TIM12, TIM13, TIM14):** Thanh ghi CNT và ARR rộng 16-bit, đếm từ $0$ đến $65.535$ ($2^{16} - 1$).
- **Hệ thống Timer 32-bit (TIM2, TIM5):** Thanh ghi CNT và ARR của TIM2 và TIM5 rộng 32-bit, đếm từ $0$ đến $4.294.967.295$ ($2^{32} - 1$). Ở xung nhịp $84\text{ MHz}$ không chia tần, bộ đếm 32-bit tràn sau $51,13\text{ giây}$. Khi chia tần xuống $10\text{ kHz}$ ($\text{PSC} = 8399$), thời gian tràn là $429.496\text{ giây}$, khoảng $4,97\text{ ngày}$. Vì vậy Timer 32-bit phù hợp với việc đo khoảng thời gian dài hoặc đếm số lượng lớn mà không cần xử lý tràn bằng phần mềm.

### 7.1.4 Phân loại kênh và chân I/O vật lý
Số lượng kênh quyết định khả năng giao tiếp của Timer với bên ngoài qua các chân GPIO ở chế độ Alternate Function:
- **Nhóm 4 kênh độc lập (TIM1, TIM2, TIM3, TIM4, TIM5, TIM8):** Mỗi bộ có 4 kênh vật lý riêng (CH1 đến CH4) cho Output Compare, PWM, Input Capture hoặc đếm xung ngoài.
- **Nhóm 2 kênh thu gọn (TIM9, TIM12):** Có 2 kênh độc lập (CH1, CH2), hỗ trợ PWM và Input Capture.
- **Nhóm 1 kênh đơn nhiệm (TIM10, TIM11, TIM13, TIM14):** Có 1 kênh (CH1), chuyên phát xung hoặc đo xung đơn.
- **Nhóm không có kênh (TIM6, TIM7):** Không có chân I/O ra ngoài chip. Dùng để định thời nội bộ hoặc phát tín hiệu kích hoạt TRGO cho DAC.

> [!TIP] **Tóm lại mục 7.1**
> STM32F407 có 14 Timer. Các Timer trên bus APB1 nhận xung nhịp $84\text{ MHz}$, các Timer trên bus APB2 nhận xung nhịp $168\text{ MHz}$ (nhờ mạch Clock Doubler). TIM2 và TIM5 là hai Timer 32-bit duy nhất, phù hợp cho việc đo thời gian dài mà không lo tràn bộ đếm.

---

## 7.2 Phân cấp cấu trúc phần cứng hệ thống Timers

Dựa trên cấu trúc mạch logic, mức độ phức tạp và phạm vi ứng dụng, 14 bộ định thời trên STM32F407 được chia thành 3 nhóm. Theo lộ trình từ đơn giản đến phức tạp, mục này đi sâu vào **Basic Timer (TIM6, TIM7)** làm mẫu cốt lõi, còn cấu trúc chi tiết của General-Purpose và Advanced-Control Timer sẽ được mở rộng sau khi nắm vững khối Time-Base Unit.

### 7.2.1 Khối định thời cơ bản (Basic Timers: TIM6, TIM7)
Khối định thời cơ bản (Basic Timers) gồm hai bộ định thời TIM6 và TIM7 trên bus APB1 ($F_{\text{TIMCLK}} = 84\text{ MHz}$). Đây là phân cấp Timer có cấu trúc phần cứng đơn giản nhất trong toàn bộ hệ thống, thiết kế chuyên biệt cho hai nhiệm vụ:
1. **Định thời cơ bản (Time-Base Generator):** Tạo khoảng trễ chính xác hoặc phát ngắt định kỳ chu kỳ cố định (Update Interrupt – UI) cho CPU.
2. **Kích hoạt phần cứng cho DAC (TRGO):** Phát tín hiệu TRGO sang bộ DAC mỗi khi bộ đếm tràn để xuất mẫu đều đặn, không phụ thuộc độ trễ ngắt của CPU.

<div align="center">

![Sơ đồ khối phần cứng Basic Timer TIM6 và TIM7 phỏng theo RM0090 Rev 21 Figure 203](assets/ch07/fig_07_2a_basic_timer_block.png)

*Hình 7.3 – Sơ đồ khối phần cứng của bộ định thời cơ bản Basic Timer TIM6/TIM7 (Phỏng theo RM0090 Rev 21, Figure 203 – Basic timer block diagram).*

</div>

Để làm rõ đường đi của xung nhịp và cơ chế sinh ngắt trên Hình 7.3, sơ đồ Basic Timer được phân rã đơn giản hóa thành **5 khối cốt lõi ①–⑤** trên **Hình 7.4** (tách riêng nhánh phụ `TRGO` sang DAC để học ở Chương 11):

<div align="center">

![Sơ đồ phân rã Basic Timer TIM6/TIM7 thành 5 khối cốt lõi 1 đến 5](assets/ch07/fig_07_2b_basic_timer_5blocks.png)

*Hình 7.4 – Sơ đồ phân rã đơn giản hóa Basic Timer (TIM6/TIM7) thành 5 khối chức năng ①–⑤ và khối phụ TRGO (Phỏng theo RM0090 Rev 21, Figure 203).*

</div>

#### Nguyên lý hoạt động và chức năng 5 khối cốt lõi (Hình 7.4):
1. **Khối ① – Nguồn xung nhịp nội bộ (*Internal Clock* – `CK_INT`):** Nhận xung nhịp từ bus APB1 đã nhân đôi lên $84\text{ MHz}$ qua mạch Clock Doubler (xem mục 7.1.2). Xung `CK_INT` đi vào đầu vào khối chia tần (`CK_PSC`) khi bit cấp xung `RCC->APB1ENR.TIM6EN` được bật.
2. **Khối ② – Bộ chia tần số Prescaler (`TIMx_PSC`):** Gồm bộ đếm chia tần 16-bit cùng hai tầng thanh ghi Preload (CPU ghi) và Shadow (phần cứng đang dùng). Khối chia tần số `CK_PSC` theo tỷ lệ nguyên từ 1 đến $65.536$ ($\text{Hệ số chia} = \text{PSC} + 1$), tạo dòng xung nhịp đếm `CK_CNT` đưa sang bộ đếm.
3. **Khối ③ – Bộ đếm Counter (`TIMx_CNT`):** Là thanh ghi 16-bit chỉ đếm lên (Up-counting). Mỗi sườn tích cực của xung `CK_CNT`, giá trị `TIMx_CNT` tăng thêm 1 đơn vị. Bộ đếm được mở cổng hoạt động khi bit `CEN = 1` trong thanh ghi `TIMx_CR1`.
4. **Khối ④ – Thanh ghi tự động nạp lại (`TIMx_ARR`) và bộ so sánh:** `TIMx_ARR` chứa giá trị trần quy định chu kỳ đếm. Mạch so sánh liên tục đối chiếu `TIMx_CNT` với thanh ghi ARR Shadow. Khi `CNT = ARR`, bộ đếm reset về 0 và phát sinh sự kiện cập nhật `UEV`. Bit `ARPE` trong `TIMx_CR1` quản lý tầng đệm: `ARPE = 0` nạp ngay vào Shadow; `ARPE = 1` giữ ở Preload chờ `UEV` kế tiếp.
5. **Khối ⑤ – Sự kiện cập nhật `UEV`, cờ `UIF` và ngắt NVIC:** Khi xảy ra `UEV`, phần cứng đặt cờ `UIF = 1` trong thanh ghi `TIMx_SR` và nạp lại các thanh ghi Shadow. Nếu `DIER.UIE = 1`, Timer gửi yêu cầu ngắt tới NVIC (vector `TIM6_DAC_IRQn`); nếu `DIER.UDE = 1`, Timer kích hoạt yêu cầu DMA. Thanh ghi `TIMx_EGR` (bit `UG`) cho phép phần mềm chủ động ép tạo `UEV` để đồng bộ Shadow ngay lập tức.

*(Khối phụ ngoài 5 khối ①–⑤: **Master Mode / `TRGO`** cấu hình qua `TIMx_CR2.MMS[2:0]` phát tín hiệu kích hoạt trực tiếp cho bộ DAC — học chi tiết ở Chương 11.)*

### 7.2.2 Khối định thời đa năng (General-Purpose Timers: TIM2–TIM5, TIM9–TIM14)
Khối định thời đa năng (General-Purpose Timers) là nhóm ngoại vi phổ biến và linh hoạt nhất trên STM32F407, mở rộng trực tiếp từ lõi 5 khối của Basic Timer để tương tác thời gian thực với chân vật lý bên ngoài:
- **Nhóm đa năng tiêu chuẩn 4 kênh (TIM2 đến TIM5, bus APB1 – $84\text{ MHz}$):** Có 4 kênh I/O độc lập (`CH1`–`CH4`), hỗ trợ đếm đa hướng (Up, Down, Center-aligned), nhận xung ngoài (`TI1`, `TI2`, `ETR`) và tích hợp bộ giải mã phần cứng Quadrature Encoder. Riêng TIM2 và TIM5 có bộ đếm 32-bit; TIM3 và TIM4 là 16-bit.
- **Nhóm đa năng thu gọn (TIM9 đến TIM14):** TIM9, TIM12 có 2 kênh; TIM10, TIM11, TIM13, TIM14 có 1 kênh và chỉ đếm lên. Các bộ TIM9–TIM11 nằm trên bus APB2 ($168\text{ MHz}$), phù hợp đo xung đơn hoặc xuất 1–2 kênh PWM độ mịn cao.

Các tính năng mở rộng của nhóm này gồm: điều chế độ rộng xung (PWM, Chương 08), bắt giữ tín hiệu ngõ vào (Input Capture, Chương 09), so sánh ngõ ra (Output Compare, Chương 09), đếm sự kiện ngoài (mục 7.8) và giao tiếp Encoder. **Cấu trúc khối chi tiết của General-Purpose Timer xem mục 7.3.8** (sau khi nắm vững khối Time-Base Unit).

### 7.2.3 Timer nâng cao (Advanced-Control Timers: TIM1 và TIM8)
Bộ định thời nâng cao gồm hai bộ TIM1 và TIM8 trên bus APB2 ($F_{\text{TIMCLK}} = 168\text{ MHz}$). Kế thừa toàn bộ tính năng của General-Purpose Timer, nhóm này bổ sung các mạch phần cứng chuyên dụng cho điều khiển động cơ (BLDC, PMSM) và bộ biến đổi công suất (Inverter, SMPS): bộ đếm lặp chu kỳ (`TIMx_RCR`), 3 cặp kênh ngõ ra bù đối xứng (`CH1N`–`CH3N`), mạch chèn thời gian chết (`DTG`), ngõ vào ngắt sự cố khẩn cấp (`BKIN`) và bit cho phép ngõ ra chính `MOE` trong thanh ghi `TIMx_BDTR`. **Cấu trúc khối chi tiết của Advanced-Control Timer xem mục 7.9.5 (Đọc thêm).**

### 7.2.4 Bảng so sánh tổng hợp tính năng 14 bộ Timers trên STM32F407
Bảng đối chiếu dưới đây tóm tắt thông số kỹ thuật của 14 bộ Timer giúp lựa chọn tài nguyên phần cứng phù hợp cho từng bài toán:

| Tên Timer | Phân cấp Timer | Tuyến Bus | Xung nhịp Max | Độ rộng bộ đếm | Hướng đếm | Số kênh I/O | Kênh đối xứng & Dead-time | Chân Break ngắt an toàn | Encoder Interface | Ứng dụng trọng tâm |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TIM6, TIM7** | Basic | APB1 | 84 MHz | 16-bit | Đếm lên (Up) | 0 | Không | Không | Không | Định thời cơ bản, Delay, Ngắt chu kỳ, kích hoạt DAC qua TRGO |
| **TIM2, TIM5** | General-Purpose | APB1 | 84 MHz | 32-bit | Đa hướng (Up/Down/Center) | 4 | Không | Không | Có | Định thời dài, đếm xung ngoài tần số cao, PWM 4 kênh, đọc Encoder |
| **TIM3, TIM4** | General-Purpose | APB1 | 84 MHz | 16-bit | Đa hướng (Up/Down/Center) | 4 | Không | Không | Có | Điều chế PWM động cơ/LED, Input Capture, Output Compare, đọc Encoder |
| **TIM9, TIM12** | General-Purpose (Thu gọn) | APB2 (TIM9)<br>APB1 (TIM12) | 168 MHz (TIM9)<br>84 MHz (TIM12) | 16-bit | Đếm lên (Up) | 2 | Không | Không | Không | Đo độ rộng xung cảm biến, xuất 2 kênh PWM độc lập |
| **TIM10, TIM11** | General-Purpose (Thu gọn) | APB2 | 168 MHz | 16-bit | Đếm lên (Up) | 1 | Không | Không | Không | Đo tín hiệu xung đơn tần số cao (168MHz), phát xung PWM đơn lẻ |
| **TIM13, TIM14** | General-Purpose (Thu gọn) | APB1 | 84 MHz | 16-bit | Đếm lên (Up) | 1 | Không | Không | Không | Đo đạc cảm biến đơn kênh, điều khiển tốc độ quạt PWM |
| **TIM1, TIM8** | Advanced-Control | APB2 | 168 MHz | 16-bit | Đa hướng (Up/Down/Center) | 4 (+3 bù) | Có (BDTR) | Có (BKIN) | Có | Điều khiển truyền động động cơ BLDC/PMSM, biến tần 3 pha, nguồn xung SMPS |

> [!TIP] **Tóm lại mục 7.2**
> - **Basic Timer (TIM6, TIM7):** chỉ đếm lên, không có chân I/O, dùng định thời cơ bản hoặc kích hoạt DAC qua TRGO.
> - **General-Purpose Timer (TIM2–5, TIM9–14):** đa hướng, có kênh I/O cho PWM, Input Capture và đọc Encoder.
> - **Advanced Timer (TIM1, TIM8):** có ngõ ra bù đối xứng, chèn dead-time bảo vệ cầu công suất và ngắt khẩn cấp BKIN.

---

## 7.3 Cấu trúc khối cơ sở thời gian (Time-Base Unit) và Lập trình Bare-Metal

Mục này phân tích từng thành phần của khối cơ sở thời gian gồm bộ chia tần số Prescaler (`PSC`), thanh ghi bộ đếm (`CNT`) và thanh ghi tự động nạp lại (`ARR`). Từ đó, mục trình bày công thức tính chu kỳ định thời, lập trình Bare-metal CMSIS trên TIM6, bài quan sát Debugger và bước mở rộng sang General-Purpose Timer.

### 7.3.1 Khối Time-Base Unit và Xung nhịp CK_PSC, CK_CNT
*(Khối ① và ② trên Hình 7.4)*

Xung nhịp gốc chưa chia `CK_PSC` đi qua bộ chia với hệ số đặt trước để chia tần. Ngõ ra bộ chia là tín hiệu `CK_CNT`, đóng vai trò xung kích hoạt trực tiếp cho bộ đếm Counter (`TIMx_CNT`).

<div align="center">

![Khối cơ sở thời gian Time-Base Unit và cơ chế tầng đệm Preload sang Shadow của PSC và ARR](assets/ch07/fig_07_3_timebase_shadow.png)

*Hình 7.5 – Sơ đồ khối cơ sở thời gian (Time-Base Unit), cơ chế tầng đệm Preload → Shadow của `PSC`, `ARR` và so sánh hai chế độ `ARPE = 0` với `ARPE = 1` (Phỏng theo RM0090 Rev 21, Figure 134 và Mục 20.3.1).*

</div>

Tín hiệu `CK_PSC` (*Timer Prescaler Clock*) là xung cơ sở đi vào đầu khối Time-Base trước khi qua bộ chia tần `TIMx_PSC`. Tùy cấu hình mạch chọn nguồn, `CK_PSC` có thể là xung nội `CK_INT` từ bus APB sau mạch nhân đôi tần số (xem mục 7.1.2) hoặc xung từ chân ngoài.

**Ví dụ tính tần số gốc:** Khi hệ thống chạy ở cấu hình chuẩn $\text{SYSCLK} = \text{HCLK} = 168\text{ MHz}$, bus APB1 dùng hệ số chia $/4$ nên $F_{\text{PCLK1}} = 42\text{ MHz}$. Theo quy tắc nhân đôi tại mục 7.1.2, tần số xung gốc cấp vào đầu khối cơ sở Timer trên APB1 là:

$$F_{\text{TIMCLK}} = F_{\text{PCLK1}} \times 2 = 42\text{ MHz} \times 2 = 84\text{ MHz}$$

### 7.3.2 Bộ chia tần số Prescaler (TIMx_PSC) và Tầng đệm Shadow
*(Khối ② trên Hình 7.4)*

Khối chia tần số (Prescaler) có nhiệm vụ giảm tần số xung nhịp gốc `CK_PSC` xuống tần số đếm `CK_CNT` mong muốn, cho phép bộ định thời đo đạc các khoảng thời gian linh hoạt từ microsecond đến hàng giây.

#### Cấu trúc phần cứng của khối Prescaler
Bộ chia tần số Prescaler trên STM32F4 gồm 3 thành phần liên kết chặt chẽ:
1. **Thanh ghi Preload (`TIMx_PSC`):** Thanh ghi 16-bit người lập trình có thể đọc/ghi trực tiếp qua bus nội bộ, nhận giá trị từ $0$ đến $65.535$.
2. **Thanh ghi Shadow (*Active Prescaler Register*):** Thanh ghi chứa hệ số chia mà phần cứng đang dùng.
3. **Bộ đếm chia tần 16-bit (*Prescaler Counter*):** Mạch đếm phần cứng nhận xung `CK_PSC`, đếm tăng từ $0$ đến giá trị trong Shadow. Khi đạt đỉnh, bộ đếm này reset về $0$ và phát một xung `CK_CNT` đưa sang bộ đếm `TIMx_CNT` (như minh họa luồng Preload → Shadow trên Hình 7.5).

<div align="center">

![Cấu trúc thanh ghi bộ chia tần TIMx_PSC trên TIM6/TIM7 theo RM0090 Rev 21 Mục 20.4.7](assets/ch07/fig_07_6_tim_psc.png)

*Hình 7.6 – Cấu trúc thanh ghi bộ chia tần `TIMx_PSC` trên TIM6/TIM7 (Phỏng theo RM0090 Rev 21, Mục 20.4.7 – TIM6 and TIM7 prescaler).*

</div>

#### Công thức tính tần số đếm và độ phân giải thời gian

Tín hiệu ngõ ra CK_CNT sau khi qua bộ chia tần có tần số được xác định theo công thức:

$$f_{\text{CNT}} = \frac{F_{\text{TIMCLK}}}{\text{PSC} + 1}$$

Chu kỳ của mỗi bước đếm (độ phân giải thời gian $\Delta t_{\text{tick}}$ của Timer):

$$\Delta t_{\text{tick}} = \frac{1}{f_{\text{CNT}}} = \frac{\text{PSC} + 1}{F_{\text{TIMCLK}}}$$

Hệ số chia luôn bằng $(\text{PSC} + 1)$ vì bộ đếm chia tần bắt đầu đếm từ $0$. Khi $\text{PSC} = 0$, xung nhịp không bị chia ($f_{\text{CNT}} = F_{\text{TIMCLK}}$). Tần số của CK_CNT chính là đại lượng quyết định độ phân giải của bộ định thời.

#### Cơ chế hoạt động của tầng đệm Shadow
Khác với thanh ghi TIMx_ARR (chỉ có tầng đệm khi bật bit ARPE), thanh ghi Prescaler luôn có tầng đệm (buffered) theo thiết kế phần cứng:
- Khi CPU ghi một giá trị mới vào thanh ghi TIMx_PSC, giá trị đó chỉ được lưu tạm tại thanh ghi Preload.
- Thanh ghi Shadow vẫn tiếp tục duy trì hệ số chia hiện tại để hoàn thành chu kỳ làm việc mà không làm gián đoạn dòng xung đếm CK_CNT.
- Chỉ khi xuất hiện Sự kiện cập nhật (Update Event - UEV) — sinh ra do bộ đếm TIMx_CNT bị tràn (Overflow/Underflow) hoặc do phần mềm kích hoạt bit `UG = 1` trong thanh ghi `TIMx_EGR` — giá trị mới từ Preload mới được chuyển giao sang thanh ghi Shadow.

Cơ chế đệm Shadow này bảo đảm xung nhịp CK_CNT không bao giờ bị méo dạng (glitch) hoặc sinh xung dị hình khi thay đổi hệ số chia trong lúc Timer đang vận hành (On-the-fly).

**Ví dụ thiết lập độ phân giải 1 µs:** Giả sử bộ định thời (Timer) nằm trên bus APB1 với tần số xung gốc $F_{\text{TIMCLK}} = 84\text{ MHz}$. Muốn bộ đếm đếm theo nhịp $1\text{ MHz}$ (mỗi bước đếm ứng với đúng 1 µs), giá trị hệ số chia nạp vào thanh ghi Prescaler được tính theo công thức:

$$PSC = \frac{F_{\text{TIMCLK}}}{f_{\text{CNT}}} - 1 = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 83$$

```c
TIM6->PSC = 83; // Hệ số chia thực tế = 83 + 1 = 84. Tần số đếm = 84 MHz / 84 = 1 MHz (1 tick = 1 µs)
```

### 7.3.3 Thanh ghi bộ đếm (TIMx_CNT) và Các chế độ đếm
*(Khối ③ trên Hình 7.4)*

Bit `CEN` (Counter Enable) nằm tại Bit 0 của thanh ghi điều khiển tổng `TIMx_CR1`:
- Khi $\text{CEN} = 0$: xung `CK_CNT` bị chặn (giữ mức thấp), bộ đếm dừng và giữ nguyên giá trị.
- Khi $\text{CEN} = 1$: mạch mở cổng; tại sườn lên tiếp theo của xung gốc `CK_PSC`, tín hiệu `CK_CNT` được giải phóng điều khiển bộ đếm hoạt động.

<div align="center">

![Cấu trúc thanh ghi điều khiển TIMx_CR1 với bit ARPE và CEN theo RM0090 Rev 21 Mục 20.4.1](assets/ch07/fig_07_7_tim_cr1.png)

*Hình 7.7 – Cấu trúc thanh ghi điều khiển `TIMx_CR1` cùng bit `ARPE` và bit kích hoạt bộ đếm `CEN` trên TIM6/TIM7 (Phỏng theo RM0090 Rev 21, Mục 20.4.1 – TIM6 and TIM7 control register 1).*

</div>

```c
/* Bật/Tắt bộ đếm TIM6 */
TIM6->CR1 |= TIM_CR1_CEN;  // Set CEN = 1: Cho phép Timer chạy
TIM6->CR1 &= ~TIM_CR1_CEN; // Clear CEN = 0: Dừng bộ đếm
```

#### Phân loại hướng đếm trên STM32F407:
Ngoại trừ Basic Timer (TIM6, TIM7) chỉ hỗ trợ duy nhất chế độ đếm lên, các Timer đa năng (TIM2–TIM5) và cao cấp (TIM1, TIM8) hỗ trợ cả 3 chế độ đếm độc lập (cấu hình qua bit `CMS[1:0]` và `DIR` trên `TIMx_CR1`):
1. **Chế độ đếm lên (Up-counting mode):** CNT đếm tăng dần từ $0$ lên đến giá trị của thanh ghi ARR. Tại mốc đỉnh, xuất hiện sự kiện tràn bộ đếm (Counter Overflow), CNT reset về $0$ và sinh yêu cầu ngắt nếu được cho phép.
```c
TIM3->CR1 &= ~TIM_CR1_CMS; // CMS[1:0] = 00: Chế độ đếm biên (Edge-aligned)
TIM3->CR1 &= ~TIM_CR1_DIR; // DIR = 0: Đếm lên (Up-counting)
```
2. **Chế độ đếm xuống (Down-counting mode):** CNT đếm lùi từ giá trị ARR về $0$. Khi chạm mốc $0$, xuất hiện sự kiện tràn dưới (Counter Underflow), CNT tự động nạp lại giá trị ARR và sinh ngắt.
```c
TIM3->CR1 &= ~TIM_CR1_CMS; // CMS[1:0] = 00: Chế độ đếm biên (Edge-aligned)
TIM3->CR1 |= TIM_CR1_DIR;  // DIR = 1: Đếm xuống (Down-counting)
```
3. **Chế độ đếm đối xứng trung tâm (Center-aligned mode):** CNT đếm lên từ $0$ đến $(\text{ARR} - 1)$ rồi sinh cờ tràn, sau đó đếm lùi từ $\text{ARR}$ về $1$ rồi sinh cờ tràn dưới trước khi về lại $0$. Chế độ này thường dùng để tạo xung PWM đối xứng tâm, giúp giảm sóng hài của dòng điện động cơ.
```c
TIM3->CR1 &= ~TIM_CR1_CMS;
TIM3->CR1 |= (1U << TIM_CR1_CMS_Pos); // CMS[1:0] = 01: Center-aligned Mode 1
```

Dạng sóng đếm `TIMx_CNT` và vị trí phát sinh sự kiện cập nhật `UEV` của cả ba chế độ được đối chiếu trực quan trên **Hình 7.8**:

<div align="center">

![Giản đồ dạng sóng 3 chế độ đếm Up-counting, Down-counting và Center-aligned của TIMx_CNT](assets/ch07/fig_07_5b_counting_modes_timing.png)

*Hình 7.8 – Giản đồ dạng sóng của bộ đếm `TIMx_CNT` và mốc sự kiện cập nhật `UEV` ở ba chế độ đếm lên, đếm xuống và đối xứng tâm (Phỏng theo RM0090 Rev 21, Mục 18.3.2).*

</div>

### 7.3.4 Thanh ghi tự nạp lại (TIMx_ARR), Bộ đệm Preload và Bit ARPE
*(Khối ④ trên Hình 7.4)*

Ở đầu ra của thanh ghi đếm `TIMx_CNT`, mạch so sánh số học (*Digital Comparator*) liên tục đối chiếu giá trị bộ đếm với giới hạn biên trong thanh ghi tự động nạp lại `TIMx_ARR`.

Mạch so sánh phần cứng đọc thanh ghi Shadow (bản sao đang hoạt động) chứ không đọc trực tiếp thanh ghi Preload `TIMx_ARR`. Bit `ARPE` (*Auto-Reload Preload Enable*, bit 7 của `TIMx_CR1`) quyết định thời điểm chép giá trị từ Preload sang Shadow:
- **Khi $\text{ARPE} = 0$ (Mặc định – Vô hiệu hóa đệm Preload):** Giá trị mới ghi vào `TIMx_ARR` chép ngay sang thanh ghi Shadow. Dùng khi cần đổi chu kỳ đếm ngay lập tức.
- **Khi $\text{ARPE} = 1$ (Kích hoạt đệm Preload):** Giá trị mới ghi vào `TIMx_ARR` nằm ở thanh ghi Preload. Mạch so sánh vẫn dùng giá trị cũ ở Shadow cho đến khi xảy ra sự kiện cập nhật `UEV` kế tiếp, giúp chu kỳ đang chạy không bị méo.

<div align="center">

![Cấu trúc thanh ghi tự nạp lại TIMx_ARR kèm ghi chú khóa bộ đếm khi ARR bằng 0 theo RM0090 Rev 21 Mục 20.4.8](assets/ch07/fig_07_9_tim_arr.png)

*Hình 7.9 – Cấu trúc thanh ghi tự nạp lại `TIMx_ARR` trên TIM6/TIM7, lưu ý ghi chú phần cứng khóa bộ đếm khi `ARR = 0` (Phỏng theo RM0090 Rev 21, Mục 20.4.8 – TIM6 and TIM7 auto-reload register).*

</div>

### 7.3.5 Sự kiện cập nhật (Update Event - UEV) và Cờ ngắt UIF
*(Khối ⑤ trên Hình 7.4)*

Khi bộ đếm chạm điều kiện biên (chạm `ARR` khi đếm lên, hoặc chạm `0` khi đếm xuống), mạch so sánh phát sinh xung nội bộ gọi là Sự kiện Cập nhật (*Update Event* – `UEV`).

Xung `UEV` thực hiện đồng thời 4 tác vụ phần cứng:
1. Đưa bộ đếm `TIMx_CNT` về `0` (hoặc nạp lại giá trị `ARR` khi đếm xuống) để bắt đầu chu kỳ mới.
2. Kích hoạt mạch chốt chuyển toàn bộ dữ liệu từ Preload xuống Shadow (cho cả `ARR` và `PSC`).
3. Đặt bit 0 trong thanh ghi trạng thái `TIMx_SR` lên `1` — đây là cờ ngắt cập nhật `UIF` (*Update Interrupt Flag*, loại `rc_w0`).
4. Nếu bit `UIE = 1` trong `TIMx_DIER`, tín hiệu ngắt được gửi tới NVIC để CPU thực thi ISR.

### 7.3.6 Công thức toán học tổng quát và Bảng đối chiếu 5 khối (TIM6)
*(Liên kết cả 5 khối ①–⑤ trên Hình 7.4)*

Với tần số xung nhịp Timer $F_{\text{TIMCLK}}$ đã xác định theo quy tắc Clock Doubler (mục 7.1.2: $84\text{ MHz}$ trên APB1, $168\text{ MHz}$ trên APB2), quan hệ định lượng giữa `PSC`, `ARR` và chu kỳ tràn `UEV` được tính tuần tự như sau:

1. **Tần số nhịp đếm của Counter ($f_{\text{CNT}}$):**

$$f_{\text{CNT}} = \frac{F_{\text{TIMCLK}}}{PSC + 1}$$

2. **Chu kỳ của một bước nhảy tick ($T_{\text{tick}}$):**

$$T_{\text{tick}} = \frac{1}{f_{\text{CNT}}} = \frac{PSC + 1}{F_{\text{TIMCLK}}}$$

3. **Chu kỳ ngắt tràn toàn phần ($T_{\text{UEV}}$):**

$$T_{\text{UEV}} = (ARR + 1) \times T_{\text{tick}} = \frac{(PSC + 1) \times (ARR + 1)}{F_{\text{TIMCLK}}}$$

4. **Tần số ngắt tràn chu kỳ ($f_{\text{UEV}}$):**

$$f_{\text{UEV}} = \frac{1}{T_{\text{UEV}}} = \frac{F_{\text{TIMCLK}}}{(PSC + 1) \times (ARR + 1)}$$

Bảng đối chiếu dưới đây ánh xạ trực tiếp **5 khối cốt lõi ①–⑤** trên Hình 7.4 xuống thanh ghi CMSIS, câu lệnh Bare-metal và hàm/macro HAL cho TIM6:

| Khối (Hình 7.4) | Thanh ghi / bit phần cứng | Lập trình Bare-metal (CMSIS) | Thư viện STM32Cube HAL |
| :---: | :--- | :--- | :--- |
| **① Xung `CK_INT`** | `RCC_APB1ENR.TIM6EN`; hệ số chia APB1 (`RCC_CFGR.PPRE1`) | `RCC->APB1ENR \|= RCC_APB1ENR_TIM6EN;` | `__HAL_RCC_TIM6_CLK_ENABLE()` |
| **② Prescaler** | `TIM6_PSC` (luôn có đệm Shadow, hiệu lực sau UEV) | `TIM6->PSC = 83;` | `htim6.Init.Prescaler`, `__HAL_TIM_SET_PRESCALER()` |
| **③ Bộ đếm** | `TIM6_CNT`, `TIM6_CR1.CEN` | `TIM6->CR1 \|= TIM_CR1_CEN;` | `HAL_TIM_Base_Start()`, `__HAL_TIM_GET_COUNTER()` |
| **④ `ARR` + So sánh** | `TIM6_ARR`, `TIM6_CR1.ARPE` | `TIM6->ARR = n - 1;` | `htim6.Init.Period`, `AutoReloadPreload`, `__HAL_TIM_SET_AUTORELOAD()` |
| **⑤ `UEV`, `UIF`, Ngắt** | `TIM6_EGR.UG`, `TIM6_SR.UIF`, `TIM6_DIER.UIE`; NVIC `TIM6_DAC_IRQn` | `TIM6->EGR = TIM_EGR_UG;`<br>`TIM6->SR &= ~TIM_SR_UIF;` | `HAL_TIM_Base_Start_IT()`, `HAL_TIM_PeriodElapsedCallback()`, `__HAL_TIM_CLEAR_FLAG()` |

### 7.3.7 Mã nguồn Bare-metal CMSIS tạo hàm Delay chính xác bằng Polling
Mã nguồn dưới đây dùng thanh ghi CMSIS để tạo hàm trễ chính xác theo microsecond và millisecond bằng kỹ thuật Polling cờ `UIF` trên TIM6:

```c
#include "stm32f4xx.h"

/**
 * @brief Khởi tạo TIM6 bằng thanh ghi (1 tick = 1 us)
 * @note Xung nhịp Timer trên APB1 = 84 MHz
 */
void TIM6_BareMetal_Init(void) {
    /* 1. Khối ①: Cấp xung nhịp cho TIM6 và đọc đồng bộ bus */
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;
    (void)RCC->APB1ENR;

    /* 2. Khối ②: Hệ số chia: f_CNT = 84 000 000 / (83 + 1) = 1 MHz (1 tick = 1 us) */
    TIM6->PSC = 83;

    /* 3. Khối ④: Tắt đệm Preload cho ARR để giá trị ARR mới có hiệu lực ngay */
    TIM6->CR1 &= ~TIM_CR1_ARPE;

    /* 4. Khối ⑤: Tạo sự kiện cập nhật để nạp PSC vào thanh ghi Shadow, rồi xóa cờ UIF */
    TIM6->EGR = TIM_EGR_UG;
    TIM6->SR &= ~TIM_SR_UIF;

    /* 5. Dừng bộ đếm TIM6 khi CPU dừng tại breakpoint trên Debugger */
    DBGMCU->APB1FZ |= DBGMCU_APB1_FZ_DBG_TIM6_STOP;
}

/**
 * @brief Tạo trễ theo đơn vị microsecond (us) bằng Polling cờ UIF
 * @param us: Số microsecond cần trễ (tối thiểu 2 us, tối đa 65535 us)
 * @note Theo RM0090 Rev 21 (Mục 20.4.8 – TIMx_ARR): "The counter is blocked while
 *       the auto-reload value is null". Nếu us = 1 thì ARR = 0 làm bộ đếm bị khóa cứng
 *       và vòng while treo vĩnh viễn. Cần chặn tối thiểu us = 2 (hoặc dùng cách đọc CNT ở 7.7.1).
 */
void Delay_us(uint16_t us) {
    if (us == 0) return;
    if (us < 2) us = 2;  /* Tránh ARR = 0 làm phần cứng khóa bộ đếm (RM0090 Rev 21, Mục 20.4.8) */

    /* 1. Khối ④: Đặt giới hạn đếm: CNT đếm từ 0 đến us - 1, cờ UIF lên sau us tick */
    TIM6->ARR = us - 1;

    /* 2. Khối ③ & ⑤: Đưa bộ đếm về 0 và xóa cờ UIF (bit rc_w0: ghi 0 để xóa) */
    TIM6->CNT = 0;
    TIM6->SR &= ~TIM_SR_UIF;

    /* 3. Khối ③: Bật bộ đếm (CEN = 1) */
    TIM6->CR1 |= TIM_CR1_CEN;

    /* 4. Khối ⑤: Chờ cờ UIF */
    while (!(TIM6->SR & TIM_SR_UIF)) {
    }

    /* 5. Tắt bộ đếm và xóa cờ */
    TIM6->CR1 &= ~TIM_CR1_CEN;
    TIM6->SR &= ~TIM_SR_UIF;
}

/**
 * @brief Tạo trễ theo đơn vị millisecond (ms)
 * @param ms: Số millisecond cần trễ
 * @note Bộ đếm chạy liên tục với chu kỳ 1 ms (ARR = 999), sai số không tích lũy qua từng ms
 */
void Delay_ms(uint16_t ms) {
    if (ms == 0) return;
    TIM6->ARR = 1000 - 1; /* Chu kỳ tràn 1 ms (1000 ticks x 1 us) */
    TIM6->CNT = 0;
    TIM6->SR &= ~TIM_SR_UIF;
    TIM6->CR1 |= TIM_CR1_CEN;

    while (ms--) {
        while (!(TIM6->SR & TIM_SR_UIF)) {
        }
        TIM6->SR &= ~TIM_SR_UIF; /* Qua 1 ms */
    }

    TIM6->CR1 &= ~TIM_CR1_CEN;
}
```

> [!NOTE]
> **Lưu ý về Shadow và giới hạn `ARR = 0`:**
> - Thanh ghi `PSC` luôn có tầng đệm nên hàm khởi tạo phải ghi bit `UG` trong `TIM6->EGR` để nạp ngay `PSC` xuống Shadow, rồi xóa cờ `UIF` do `UG` sinh ra. Nếu bỏ lệnh `UG`, lần đếm đầu tiên sẽ dùng `PSC = 0` làm sai thời gian trễ.
> - Theo **RM0090 Rev 21 (Mục 20.4.8 – `TIMx_ARR`)**, bộ đếm bị khóa cứng khi `ARR = 0` (*"The counter is blocked while the auto-reload value is null"*). Vì vậy hàm `Delay_us()` dùng cờ `UIF` cần chặn `us < 2` (nếu cần trễ $1\ \mu\text{s}$ chính xác, dùng phương pháp đọc `CNT` liên tục như mục 7.7.1 hoặc giữ `ARR = 0xFFFF` và đo hiệu `CNT`).

#### Đóng gói thư viện định thời Bare-metal mức CMSIS (`my_tim.h` / `my_tim.c`)
Tương tự mô hình đóng gói `my_gpio.h/.c` (Chương 4), `my_systick.h/.c` (Chương 5) và `my_exti.h/.c` (Chương 6), ta gom các thao tác thanh ghi TIM6 vào cặp tệp thư viện độc lập không phụ thuộc HAL để tái sử dụng cho các chương sau (ví dụ tạo xung Trigger $10\ \mu\text{s}$ cho HC-SR04 ở Chương 9):

```c
/* ==================== FILE: my_tim.h ==================== */
#ifndef MY_TIM_H
#define MY_TIM_H

#include "stm32f4xx.h"

void MyTIM6_Init_1MHz(void);
void MyTIM6_DelayUs(uint16_t us);
void MyTIM6_DelayMs(uint16_t ms);

#endif /* MY_TIM_H */
```

```c
/* ==================== FILE: my_tim.c ==================== */
#include "my_tim.h"

void MyTIM6_Init_1MHz(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;
    (void)RCC->APB1ENR;                            /* Đọc giả đồng bộ bus APB1 */
    TIM6->PSC     = 83U;                           /* 84 MHz / (83 + 1) = 1 MHz (1 tick = 1 us) */
    TIM6->CR1    &= ~TIM_CR1_ARPE;                 /* ARR mới có hiệu lực ngay khi gọi DelayUs */
    TIM6->EGR     = TIM_EGR_UG;                    /* Nạp PSC vào Shadow */
    TIM6->SR     &= ~TIM_SR_UIF;                   /* Xóa cờ UIF do UG tạo ra */
    DBGMCU->APB1FZ |= DBGMCU_APB1_FZ_DBG_TIM6_STOP;/* Dừng TIM6 khi CPU dừng tại breakpoint */
}

void MyTIM6_DelayUs(uint16_t us) {
    if (us == 0U) return;
    if (us < 2U)  us = 2U;                         /* Tránh ARR = 0 khóa bộ đếm (RM0090 20.4.8) */
    TIM6->ARR  = us - 1U;
    TIM6->CNT  = 0U;
    TIM6->SR  &= ~TIM_SR_UIF;
    TIM6->CR1 |= TIM_CR1_CEN;
    while ((TIM6->SR & TIM_SR_UIF) == 0U) { }
    TIM6->CR1 &= ~TIM_CR1_CEN;
    TIM6->SR  &= ~TIM_SR_UIF;
}

void MyTIM6_DelayMs(uint16_t ms) {
    if (ms == 0U) return;
    TIM6->ARR  = 999U;                             /* 1000 tick * 1 us = 1 ms */
    TIM6->CNT  = 0U;
    TIM6->SR  &= ~TIM_SR_UIF;
    TIM6->CR1 |= TIM_CR1_CEN;
    while (ms--) {
        while ((TIM6->SR & TIM_SR_UIF) == 0U) { }
        TIM6->SR &= ~TIM_SR_UIF;
    }
    TIM6->CR1 &= ~TIM_CR1_CEN;
}
```

#### Bài tập quan sát trên Debugger (Q7.1 – Q7.3)
Sử dụng **Keil MDK** (*Watch / System Viewer → TIM6, DBGMCU*) hoặc **STM32CubeIDE** (*Live Expressions / SFRs*) để thực hiện 3 bài khảo sát thanh ghi sau trên Kit F4VE:

| Bài | Khối quan sát | Thao tác trên Debugger | Giá trị mong đợi và Câu hỏi phân tích |
| :---: | :---: | :--- | :--- |
| **Q7.1** | **②, ⑤** | Chạy từng bước (Step Over) hàm `TIM6_BareMetal_Init()`. Quan sát `TIM6->PSC`, `TIM6->EGR` và `TIM6->SR` ngay sau `EGR = UG`, rồi ngay sau `SR &= ~UIF`. | `PSC = 83` sau khi ghi; ngay sau `EGR = UG`, bit 0 (`UIF`) của `SR` chuyển sang `1`; sau `SR &= ~UIF`, `UIF = 0`. Giải thích vì sao ghi `UG` lại đặt `UIF = 1` và vì sao cần lệnh này với thanh ghi Shadow của `PSC`. |
| **Q7.2** | **③, ⑤** | Đặt `PSC = 8399`, `ARR = 9999`, bật `CEN = 1`. Theo dõi `TIM6->CNT` và `TIM6->SR` trên *Watch / Live Expressions*. Thử hai trường hợp: `DBGMCU->APB1FZ` bit 4 (`DBG_TIM6_STOP`) bằng `1` và bằng `0`, rồi dừng tại breakpoint. | `CNT` tăng từ `0` đến `9999` ($10\text{ kHz}$, chu kỳ $1\text{ s}$); `UIF = 1` mỗi $1\text{ s}$. Khi `DBG_TIM6_STOP = 1`, `CNT` **đứng yên** lúc CPU dừng tại breakpoint; khi bằng `0`, `CNT` vẫn tiếp tục chạy và tự tràn lúc đang gỡ lỗi. |
| **Q7.3** | **④** | Khi TIM6 đang chạy với `ARR = 9999`, tại thời điểm `CNT` khoảng `7000`, ghi giá trị mới `ARR = 4999`: lần 1 đặt `ARPE = 0`, lần 2 đặt `ARPE = 1`. Quan sát diễn biến `CNT` và chu kỳ cờ `UIF`. | Khi `ARPE = 0`: `ARR = 4999` có hiệu lực ngay, mà `CNT` đã lớn hơn `4999` nên bộ đếm chạy tiếp tới `65535` mới tràn (sinh chu kỳ dài bất thường). Khi `ARPE = 1`: chu kỳ hiện tại vẫn kết thúc đúng tại `9999`, từ chu kỳ kế tiếp mới áp dụng `4999`. |

> [!TIP] **Ghi nhớ mục 7.3.1 – 7.3.7**
> - Chu kỳ tràn: $T_{\text{UEV}} = \frac{(\text{PSC} + 1)(\text{ARR} + 1)}{F_{\text{TIMCLK}}}$; `PSC` và `ARR` đều đếm từ `0` nên luôn cộng `1` khi tính toán, và không đặt `ARR = 0` khi chờ tràn.
> - Đặt `ARPE = 1` khi cần đổi `ARR` lúc Timer đang chạy liên tục; đặt `ARPE = 0` khi cần `ARR` mới có hiệu lực ngay.
> - `PSC` luôn có tầng đệm Shadow: ghi `EGR.UG = 1` rồi xóa `SR.UIF` để nạp ngay trước khi chạy.

### 7.3.8 Mở rộng từ Basic Timer lên General-Purpose Timer (TIM2 đến TIM5)
Sau khi nắm vững 5 khối lõi của Basic Timer (Hình 7.4), ta mở rộng sang nhóm **General-Purpose Timer tiêu chuẩn (TIM2–TIM5)**. Thay vì học lại từ đầu, cần nhìn nhận kiến trúc của TIM2–TIM5 gồm **nguyên vẹn 5 khối Time-Base ①–⑤** kết hợp với **3 phân hệ mở rộng chính** (Hình 7.10 và Hình 7.11):

<div align="center">

![Sơ đồ khối phần cứng General-Purpose Timer TIM2 đến TIM5 trích từ RM0090 Rev 21 Figure 134](assets/ch07/fig_07_10_general_timer_block.png)

*Hình 7.10 – Sơ đồ khối phần cứng của bộ định thời đa năng tiêu chuẩn TIM2–TIM5 (Phỏng theo RM0090 Rev 21, Figure 134 – General-purpose timer block diagram).*

</div>

<div align="center">

![Mở rộng từ lõi Basic Timer 5 khối lên General-Purpose Timer với 3 phân hệ mở rộng](assets/ch07/fig_07_9b_general_timer_extension.png)

*Hình 7.11 – Mở rộng kiến trúc từ lõi 5 khối của Basic Timer lên General-Purpose Timer TIM2–TIM5 (Phỏng theo RM0090 Rev 21, Figure 134 và Figure 203).*

</div>

#### Năm phân hệ chức năng phối hợp trên General-Purpose Timer (Hình 7.10):
1. **Khối lựa chọn nguồn xung nhịp và điều khiển Slave (*Clock Selection & Slave Controller*, `TIMx_SMCR`):** Quyết định nguồn xung đưa vào bộ chia `PSC` qua bộ dồn kênh với 4 nguồn độc lập:
   - *Xung nội (`CK_INT`):* Từ bus APB sau mạch Clock Doubler (mục 7.1.2).
   - *External Clock Mode 1:* Nhận xung từ chân `TI1` hoặc `TI2` qua bộ lọc số và mạch chọn sườn.
   - *External Clock Mode 2:* Nhận xung từ chân `ETR` qua mạch đảo cực tính (`ETP`), bộ chia (`ETPS`) và bộ lọc số (`ETF`).
   - *Internal Trigger Inputs (`ITR0`–`ITR3`):* Nhận tín hiệu `TRGO` từ các Timer khác để ghép tầng hoặc đồng bộ.
2. **Khối cơ sở thời gian mở rộng (*Time-Base Unit*):** Gồm `TIMx_PSC` (16-bit), `TIMx_CNT` và `TIMx_ARR` (16-bit trên TIM3/TIM4; **32-bit trên TIM2/TIM5**). Khối hỗ trợ cả 3 hướng đếm (Up, Down, Center-aligned) qua các bit `DIR` và `CMS[1:0]` trong `TIMx_CR1`.
3. **Khối 4 kênh Capture/Compare độc lập (`CH1`–`CH4`):** Mỗi kênh chọn hướng hoạt động qua trường `CCxS[1:0]` trong `TIMx_CCMRx`:
   - *Nhánh ngõ vào Input Capture (Vùng D – Chương 09):* Tín hiệu từ chân `TIMx_CHx` đi qua bộ lọc `ICxF[3:0]` (xem mục 7.8.3), bộ phát hiện sườn (`CCxP`) và bộ chia `ICxPSC[1:0]`. Khi có sườn hợp lệ, phần cứng chốt giá trị `TIMx_CNT` vào `TIMx_CCRx` và dựng cờ `CCxIF`.
   - *Nhánh ngõ ra Output Compare & PWM (Vùng C – Chương 08):* Mạch so sánh đối chiếu liên tục `TIMx_CNT` với `TIMx_CCRx`. Khi trùng khớp, bộ điều khiển ngõ ra đổi mức chân vật lý (Set, Clear, Toggle hoặc xuất PWM Mode 1/2 theo `OCxM[2:0]`).
4. **Khối giao tiếp cảm biến Encoder phần cứng (*Quadrature Encoder Interface*):** Giám sát quan hệ góc pha của hai tín hiệu vuông góc đưa vào `TI1` và `TI2`. Phần cứng tự động điều chỉnh chiều tăng/giảm của `TIMx_CNT` theo tỷ lệ nhân phân giải x1, x2 hoặc x4 mà không tốn chu kỳ CPU.
5. **Khối quản lý ngắt và yêu cầu DMA:** Cung cấp 6 nguồn yêu cầu ngắt/DMA gồm ngắt tràn `UEV` (`UIE`), 4 kênh Capture/Compare (`CC1IE`–`CC4IE`) và ngắt Trigger (`TIE`).

---

## 7.4 Lập trình Timer với Thư viện chuẩn HAL

Mục này trình bày cách thư viện HAL quản lý ngoại vi Timer qua cấu trúc điều khiển `TIM_HandleTypeDef` và hàm khởi tạo tầng phần cứng MSP. Đồng thời, mục làm rõ cơ chế gọi hàm xử lý sự kiện (Callback) khi phát sinh ngắt tràn chu kỳ.

### 7.4.1 Cấu trúc quản lý ngoại vi TIM_HandleTypeDef
Khác với phương pháp lập trình trực tiếp trên thanh ghi (Bare-metal), các hàm của thư viện HAL không thao tác trực tiếp với tên ngoại vi như TIM2, TIM3 hay TIM6. Thay vào đó, toàn bộ trạng thái hoạt động của một bộ Timer được quản lý thông qua một biến cấu trúc gọi là Handle, có kiểu dữ liệu `TIM_HandleTypeDef`. Mỗi bộ định thời trong hệ thống sẽ tương ứng với một biến Handle riêng:

```c
TIM_HandleTypeDef htim2;
TIM_HandleTypeDef htim3;
TIM_HandleTypeDef htim6;
```

Biến Handle lưu giữ toàn bộ thông tin cần thiết để HAL quản lý ngoại vi, bao gồm địa chỉ vùng nhớ thanh ghi, các tham số cấu hình và trạng thái hoạt động.

Thành phần quan trọng nhất của Handle là trường con trỏ `Instance`, dùng để xác định Timer cụ thể mà Handle đang quản lý:
```c
htim2.Instance = TIM2; // Trỏ tới địa chỉ cơ sở của TIM2 (0x4000 0000)
```

Nhờ cơ chế hướng đối tượng này, cùng một hàm điều khiển của HAL có thể vận hành nhiều bộ định thời khác nhau:
```c
HAL_TIM_Base_Start(&htim2); // Khởi động TIM2
HAL_TIM_Base_Start(&htim3); // Khởi động TIM3
```

### 7.4.2 Khởi tạo cấu hình Driver: HAL_TIM_Base_Init() và HAL_TIM_Base_MspInit()
Quá trình khởi tạo một bộ định thời trong HAL gồm hai giai đoạn phối hợp:
1. **Khởi tạo logic hoạt động ở tầng Driver (`HAL_TIM_Base_Init()`):** Hàm nhận vào con trỏ biến `TIM_HandleTypeDef`, nạp các tham số cấu hình như bộ chia tần (Prescaler), giá trị nạp lại (Period), chế độ đếm (CounterMode) và hệ số chia clock (ClockDivision):
```c
TIM_HandleTypeDef htim2;
htim2.Instance = TIM2;
htim2.Init.Prescaler = 8399;                       // Hệ số chia tần
htim2.Init.Period = 9999;                          // Giá trị nạp lại ARR
htim2.Init.CounterMode = TIM_COUNTERMODE_UP;       // Đếm lên
htim2.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1; // Không chia xung lấy mẫu bộ lọc (f_DTS = f_CK_INT)
htim2.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
HAL_TIM_Base_Init(&htim2);
```

2. **Khởi tạo tài nguyên phần cứng mức thấp MSP (`HAL_TIM_Base_MspInit()`):** Được `HAL_TIM_Base_Init()` tự động gọi để cấp xung nhịp bus và cấu hình bộ quản lý ngắt NVIC (thường được STM32CubeMX sinh tự động trong file `stm32f4xx_hal_msp.c`):
```c
void HAL_TIM_Base_MspInit(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM2) {
        /* 1. Cấp xung nhịp cho ngoại vi TIM2 */
        __HAL_RCC_TIM2_CLK_ENABLE();

        /* 2. Cấu hình độ ưu tiên và bật ngắt NVIC */
        HAL_NVIC_SetPriority(TIM2_IRQn, 1, 0);
        HAL_NVIC_EnableIRQ(TIM2_IRQn);
    }
}
```

| Hàm khởi tạo | Cấp độ | Trách nhiệm chính |
| :--- | :--- | :--- |
| `HAL_TIM_Base_Init()` | Tầng Driver | Cấu hình tham số logic thanh ghi (PSC, ARR, CR1) |
| `HAL_TIM_Base_MspInit()` | Tầng Phần cứng (MSP) | Cấp Clock (RCC_APBxENR), cấu hình chân GPIO và kênh ngắt NVIC |

### 7.4.3 Nhóm hàm điều khiển: Polling vs Interrupt
Sau khi khởi tạo xong, bộ đếm vẫn ở trạng thái dừng. Để bắt đầu hoặc dừng quá trình đếm, HAL cung cấp hai nhóm hàm điều khiển:
- **Chế độ không dùng ngắt (Polling):** Dùng cho các ứng dụng đơn giản không yêu cầu ngắt.
  - Bắt đầu chạy bộ đếm (bật bit CEN trên `TIMx_CR1`): `HAL_TIM_Base_Start(&htim6);`
  - Dừng bộ đếm (xóa bit CEN): `HAL_TIM_Base_Stop(&htim6);`
- **Chế độ ngắt (Interrupt, non-blocking):** Dùng cho các tác vụ định kỳ. Non-blocking (không chặn) nghĩa là CPU không phải chờ, Timer báo bằng ngắt. Ngược lại, Polling là blocking (chặn): CPU đứng chờ trong vòng lặp cho đến khi xong.
  - Bắt đầu bộ đếm và cho phép ngắt cập nhật (bật cả CEN và UIE): `HAL_TIM_Base_Start_IT(&htim6);`
  - Dừng bộ đếm và khóa ngắt: `HAL_TIM_Base_Stop_IT(&htim6);`

### 7.4.4 Cơ chế Callback xử lý ngắt: HAL_TIM_PeriodElapsedCallback()
Khi Timer hoạt động ở chế độ ngắt, mỗi lần bộ đếm đạt giá trị tự nạp (ARR), phần cứng tạo ra Update Event và gửi yêu cầu ngắt tới NVIC. Sau khi CPU chuyển quyền điều khiển vào ISR (`TIMx_IRQHandler()`), hàm `HAL_TIM_IRQHandler()` sẽ tự động kiểm tra cờ trạng thái, xóa cờ ngắt và gọi hàm Callback:

```c
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim);
```

> [!IMPORTANT]
> **Nguyên tắc phân luồng Callback dùng chung:** Trong thư viện HAL, tất cả các bộ Timer đều dùng chung một hàm Callback `HAL_TIM_PeriodElapsedCallback()`. Do đó, bắt buộc phải kiểm tra con trỏ `htim->Instance` để nhận diện Timer phát sinh sự kiện:

```c
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM6) {
        /* Xử lý tác vụ chu kỳ của TIM6: đảo LED D1 (PA6 Onboard kit F4VE) */
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
    } else if (htim->Instance == TIM2) {
        /* Xử lý tác vụ chu kỳ của TIM2: đảo LED D3 (PA7 Onboard kit F4VE) */
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7);
    }
}
```

> [!WARNING]
> **Lưu ý về biến đếm trong Callback:** Hàm Callback chạy trong ngữ cảnh ngắt (Interrupt Context). Nếu dùng biến đếm để tích lũy thời gian, biến phải khai báo là `static` hoặc biến toàn cục `volatile`. Không dùng biến cục bộ thông thường vì giá trị bị xóa sau mỗi lần thoát hàm.

```c
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM6) {
        static uint16_t cnt_callback_tim6 = 0; // Bắt buộc phải là static hoặc toàn cục
        cnt_callback_tim6++;
        if (cnt_callback_tim6 >= 1000) {
            cnt_callback_tim6 = 0;
            HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); // Đảo trạng thái sau 1000 lần (1 giây)
        }
    }
}
```

### 7.4.5 Bảng các hàm Callback thường gặp của Timer trong HAL

| Tên hàm Callback | Sự kiện kích hoạt | Phạm vi ứng dụng |
| :--- | :--- | :--- |
| `HAL_TIM_PeriodElapsedCallback()` | Bộ đếm tràn chu kỳ (CNT = ARR) | Time Base hệ thống, Định thời định kỳ |
| `HAL_TIM_OC_DelayElapsedCallback()` | So sánh khớp ngưỡng (CNT = CCRx) | Output Compare trễ pha |
| `HAL_TIM_PWM_PulseFinishedCallback()` | Giá trị bộ đếm bằng giá trị so sánh CCRx (xem Chương 8) | Điều khiển đèn mờ, xuất xung DMA |
| `HAL_TIM_IC_CaptureCallback()` | Bắt được sườn xung ngoại | Đo tần số, chu kỳ và độ rộng xung |
| `HAL_TIM_TriggerCallback()` | Có xung kích Trigger ngoài | Đồng bộ Master/Slave giữa các Timer |
| `HAL_TIM_ErrorCallback()` | Lỗi vận hành phần cứng Timer | Báo lỗi và an toàn hệ thống |
| `HAL_TIMEx_BreakCallback()` | Tín hiệu ngắt sự cố khẩn cấp (BKIN) | Bảo vệ mạch công suất động cơ (TIM1/8) |

### 7.4.6 Sơ đồ luồng ánh xạ 3 lớp và xử lý ngắt Timer trong thư viện HAL
Luồng phối hợp giữa pha khởi tạo an toàn (`HAL_TIM_Base_Init()` → xóa cờ `UIF` thừa → `HAL_TIM_Base_Start_IT()`) và pha vận hành ngắt chu kỳ (phần cứng `TIMx` → NVIC → `HAL_TIM_IRQHandler()` → `HAL_TIM_PeriodElapsedCallback()`) được tổng hợp trên **Hình 7.12**:

<div align="center">

![Luồng ánh xạ 3 lớp khởi tạo an toàn và xử lý ngắt chu kỳ Timer trong thư viện STM32Cube HAL](assets/ch07/fig_07_hal_timer_irq_flow.png)

*Hình 7.12 – Luồng ánh xạ 3 lớp pha khởi tạo an toàn và pha xử lý ngắt chu kỳ Timer trong thư viện STM32Cube HAL (Phỏng theo RM0090 Rev 21 và mã nguồn STM32CubeF4 HAL).*

</div>

> [!TIP] **Tóm lại mục 7.4**
> Tất cả các Timer phát sinh ngắt tràn chu kỳ trong HAL đều gọi chung hàm `HAL_TIM_PeriodElapsedCallback()`. Cần luôn kiểm tra trường con trỏ `htim->Instance` để phân luồng chính xác tác vụ cho từng Timer.

---

## 7.5 Các hàm và macro HAL thường dùng cho Timer

Mục 7.4 đã trình bày kiến trúc quản lý của thư viện HAL thông qua con trỏ cấu trúc `TIM_HandleTypeDef` và cơ chế xử lý ngắt Callback. Trong thực tế phát triển phần mềm nhúng, thư viện HAL cung cấp các hàm API và macro để cấu hình, kích hoạt, dừng và can thiệp giá trị bộ đếm trong thời gian thực thi (runtime). Bảng tra cứu dưới đây tổng hợp các hàm API chính, đối chiếu với thao tác thanh ghi Bare-metal tương đương và phân tích các lỗi thường gặp trong quá trình lập trình.

### 7.5.1 Các hàm Timer của HAL

| Hàm | Khối (Hình 7.4) | Việc làm | Tham số chính | Trả về | Tương đương Bare-metal | Lưu ý / Lỗi phần cứng cần tránh |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `HAL_TIM_Base_Init` | **①–⑤** | Khởi tạo khối Time-Base (`PSC`, `ARR`, `CounterMode`, `Preload`...) theo cấu hình trong `htim->Init`. | `htim`: Con trỏ tới `TIM_HandleTypeDef` (`&htim6`, `&htim2`...). | `HAL_StatusTypeDef` (`HAL_OK`, `HAL_ERROR`) | Ghi `TIMx->PSC`, `TIMx->ARR`, `TIMx->CR1` (`DIR`, `CMS`, `ARPE`). Ghi `TIMx->EGR \|= TIM_EGR_UG` để nạp Shadow. | Gọi `HAL_TIM_Base_MspInit()` để bật clock RCC. Lưu ý: bit `UG` sinh cờ `UIF = 1` trong `TIMx->SR` ngay sau khi Init. |
| `HAL_TIM_Base_DeInit` | **①–⑤** | Hủy khởi tạo Timer, đưa các thanh ghi về trạng thái mặc định lúc Reset. | `htim`: Con trỏ tới handle Timer. | `HAL_StatusTypeDef` | Tắt `TIMx->CR1 &= ~TIM_CR1_CEN;`, gọi `MspDeInit` tắt xung RCC và ngắt NVIC. | Dùng khi cần chuyển chế độ hoạt động hoặc trước khi chip vào chế độ tiết kiệm điện (Low-Power). |
| `HAL_TIM_Base_Start` | **③** | Khởi động bộ đếm Timer ở chế độ Polling (không sinh ngắt). | `htim`: Con trỏ tới handle Timer. | `HAL_StatusTypeDef` | `TIMx->CR1 \|= TIM_CR1_CEN;` | Chỉ bật bộ đếm chạy. Để định thời, chương trình tự đọc thanh ghi `CNT` hoặc thăm dò cờ tràn `UIF`. |
| `HAL_TIM_Base_Stop` | **③** | Dừng bộ đếm Timer ở chế độ Polling. | `htim`: Con trỏ tới handle Timer. | `HAL_StatusTypeDef` | `TIMx->CR1 &= ~TIM_CR1_CEN;` | Thanh ghi `CNT` dừng tại giá trị hiện tại (không tự về `0`). Muốn đặt về `0` phải dùng `__HAL_TIM_SET_COUNTER()`. |
| `HAL_TIM_Base_Start_IT` | **③, ⑤** | Khởi động bộ đếm và cho phép ngắt tràn chu kỳ (Update Interrupt). | `htim`: Con trỏ tới handle Timer. | `HAL_StatusTypeDef` | `TIMx->DIER \|= TIM_DIER_UIE;`<br>`TIMx->CR1 \|= TIM_CR1_CEN;` | Lỗi thường gặp: phải bật ngắt trong NVIC trước. Nếu cờ `UIF` còn sót từ hàm Init, CPU sẽ nhảy vào Callback ngay. |
| `HAL_TIM_Base_Stop_IT` | **③, ⑤** | Tắt ngắt tràn chu kỳ và dừng bộ đếm Timer. | `htim`: Con trỏ tới handle Timer. | `HAL_StatusTypeDef` | `TIMx->DIER &= ~TIM_DIER_UIE;`<br>`TIMx->CR1 &= ~TIM_CR1_CEN;` | Tắt nguồn ngắt trước khi dừng counter để tránh ngắt còn treo dở dang trong hàng đợi. |
| `HAL_TIM_Base_Start_DMA` | **③, ⑤** | Bắt đầu đếm và kích hoạt yêu cầu DMA mỗi khi xảy ra sự kiện tràn (`UEV`). | `htim`: Con trỏ handle.<br>`pData`: Bộ đệm dữ liệu.<br>`Length`: Số phần tử truyền. | `HAL_StatusTypeDef` | `TIMx->DIER \|= TIM_DIER_UDE;`<br>Bật kênh DMA Stream,<br>`TIMx->CR1 \|= TIM_CR1_CEN;` | Tự động kích hoạt ADC/DAC quét dữ liệu tuần hoàn theo nhịp Timer mà không cần CPU can thiệp từng mẫu. |
| `HAL_TIM_Base_Stop_DMA` | **③, ⑤** | Dừng truyền DMA và dừng bộ đếm Timer. | `htim`: Con trỏ handle Timer. | `HAL_StatusTypeDef` | `TIMx->DIER &= ~TIM_DIER_UDE;`<br>Dừng DMA Stream,<br>`TIMx->CR1 &= ~TIM_CR1_CEN;` | Kiểm tra kênh DMA đã truyền xong khối dữ liệu hiện thời để tránh lỗi lệch khung (*data misalignment*). |
| `HAL_TIM_IRQHandler` | **⑤** | Trình xử lý ngắt trung tâm của HAL. Xác định nguồn ngắt, tự động xóa cờ `UIF` và gọi Callback. | `htim`: Con trỏ tới Timer gây ngắt. | `void` | Đọc `SR`, kiểm tra `DIER`, xóa cờ bằng `TIMx->SR = ~TIM_SR_UIF;` rồi gọi mã xử lý. | Đặt trong `stm32f4xx_it.c` bên trong `TIMx_IRQHandler()`. Không viết mã ứng dụng trực tiếp tại đây. |
| `HAL_TIM_PeriodElapsedCallback` | **⑤** | Hàm Callback ứng dụng (định nghĩa dạng `__weak`), được HAL gọi khi Timer tràn chu kỳ (`CNT = ARR`). | `htim`: Con trỏ tới Timer vừa tràn chu kỳ. | `void` | Khối thuật toán nghiệp vụ đặt bên trong ISR ngắt Timer. | Dùng chung cho tất cả các Timer trong dự án. Bắt buộc dùng `if (htim->Instance == TIMx)` để phân luồng. |

### 7.5.2 Cấu trúc cấu hình TIM_Base_InitTypeDef và TIM_HandleTypeDef
Khác với cấu hình thanh ghi trực tiếp, HAL đóng gói toàn bộ tham số của bộ đếm cơ sở thời gian vào cấu trúc `TIM_Base_InitTypeDef`:

```c
typedef struct {
    uint32_t Prescaler;         // Hệ số chia tần số (0x0000 - 0xFFFF)
    uint32_t CounterMode;       // Chế độ đếm (Lên, Xuống, Căn giữa)
    uint32_t Period;            // Chu kỳ tràn ARR (16-bit hoặc 32-bit)
    uint32_t ClockDivision;     // Hệ số phân chia xung lọc nhiễu t_DTS
    uint32_t RepetitionCounter; // Bộ đếm lặp lại (chỉ có trên TIM1 / TIM8)
    uint32_t AutoReloadPreload; // Kích hoạt bộ đệm Shadow cho ARR (bit ARPE)
} TIM_Base_InitTypeDef;
```

#### Ý nghĩa chi tiết từng trường cấu hình:
- **Prescaler (Bộ chia tần số):** Giá trị nạp từ 0 đến 65535 ($2^{16}-1$).
  - Tần số xung nhịp thực tế cấp cho bộ đếm: $f_{\text{CNT}} = \frac{F_{\text{TIMCLK}}}{\text{Prescaler} + 1}$.
  - Quy tắc nạp giá trị: Luôn lấy giá trị Hệ số chia mong muốn - 1. Ví dụ: Để chia tần số $84\text{ MHz}$ xuống $1\text{ MHz}$ (chia 84 lần), giá trị nạp là `Prescaler = 84 - 1 = 83`.
- **Period (Giá trị nạp lại tự động - ARR):** Giới hạn đếm tối đa của thanh ghi CNT trước khi quay vòng và sinh sự kiện tràn (UEV).
  - Trên Timer 16-bit (TIM3, TIM4, TIM6, TIM7...): Giá trị từ 0 đến 65535.
  - Trên Timer 32-bit (TIM2, TIM5): Giá trị từ 0 đến 4294967295 ($2^{32}-1$).
  - Quy tắc nạp giá trị: Luôn lấy giá trị Số bước đếm mong muốn - 1. Ví dụ: Để đếm $10.000$ bước, giá trị nạp là `Period = 10000 - 1 = 9999`.
- **CounterMode (Hướng đếm):**
  - `TIM_COUNTERMODE_UP`: Đếm tiến từ $0 \rightarrow ARR$ rồi tràn về $0$ (thông dụng nhất, Basic Timer chỉ hỗ trợ chế độ này).
  - `TIM_COUNTERMODE_DOWN`: Đếm lùi từ $ARR \rightarrow 0$ rồi nạp lại $ARR$.
  - `TIM_COUNTERMODE_CENTERALIGNED1 / 2 / 3`: Đếm lên từ $0$ đến $(\text{ARR} - 1)$ rồi sinh sự kiện tràn, sau đó đếm lùi từ $\text{ARR}$ về $1$ rồi sinh sự kiện tràn dưới trước khi lặp lại (đối xứng tâm theo RM0090 Rev 21, Mục 18.3.2, dùng tạo PWM giảm sóng hài động cơ).
- **ClockDivision (Hệ số chia xung lấy mẫu bộ lọc nhiễu):** Gồm các giá trị: `TIM_CLOCKDIVISION_DIV1` (không chia), `TIM_CLOCKDIVISION_DIV2` (chia 2), `TIM_CLOCKDIVISION_DIV4` (chia 4). Thiết lập tần số $f_{\text{DTS}}$ cấp cho bộ lọc số ở các ngõ vào Input Capture và ETR (xem mục 7.8.3). Tham số này không ảnh hưởng tới tốc độ tăng của bộ đếm CNT. Với Basic Timer (TIM6/TIM7), trường này không có tác dụng.
- **RepetitionCounter (Bộ đếm lặp chu kỳ):** Giá trị từ 0 đến 255. Chỉ tồn tại trên Advanced Timers (TIM1 và TIM8). Khi cấu hình $RCR = N$, Timer phải tràn đủ $N + 1$ lần mới phát sinh ngắt Update hoặc yêu cầu DMA một lần. Với General và Basic Timers, trường này luôn đặt bằng 0.
- **AutoReloadPreload (Tầng đệm Shadow cho ARR):**
  - `TIM_AUTORELOAD_PRELOAD_ENABLE`: Kích hoạt bit `ARPE = 1` trong thanh ghi `TIMx_CR1`. Khi thay đổi giá trị Period lúc runtime, giá trị mới nằm ở thanh ghi đệm Preload và chỉ nạp vào thanh ghi hoạt động Shadow khi kết thúc chu kỳ đếm hiện tại, tránh hiện tượng xung gãy (glitch).
  - `TIM_AUTORELOAD_PRELOAD_DISABLE`: Ghi trực tiếp giá trị mới vào ARR ngay.

Toàn bộ cấu hình trên được quản lý trong cấu trúc `TIM_HandleTypeDef` *(cấu trúc rút gọn cho mục đích học tập; các trường mở rộng trên bản STM32CubeF4 HAL mới như `ChannelState`, `DMABurstState` xem trong `stm32f4xx_hal_tim.h`)*:
```c
typedef struct {
    TIM_TypeDef            *Instance;       // Địa chỉ gốc phần cứng ngoại vi (TIM1, TIM2, ..., TIM14)
    TIM_Base_InitTypeDef   Init;           // Cấu trúc tham số cấu hình cơ sở thời gian
    HAL_TIM_ActiveChannel  Channel;        // Kênh hoạt động hiện thời (Kênh 1..4)
    DMA_HandleTypeDef      *hdma[7];        // Mảng con trỏ quản lý các luồng DMA liên kết
    HAL_LockTypeDef        Lock;           // Cơ chế khóa tài nguyên chống tranh chấp đồng thời
    __IO HAL_TIM_StateTypeDef State;       // Trạng thái vận hành của Timer (RESET, READY, BUSY...)
} TIM_HandleTypeDef;
```

Mối liên hệ ánh xạ trực tiếp từ lớp thư viện HAL (`__HAL_RCC_TIMx_CLK_ENABLE`, `TIM_Base_InitTypeDef` và các hàm/macro vận hành) xuống từng thanh ghi phần cứng (`RCC`, `PSC`, `ARR`, `CR1`, `EGR`, `DIER`, `SMCR`, `CNT`, `SR`) được tổng hợp trên **Hình 7.13**:

<div align="center">

![Ánh xạ cấu trúc TIM_Base_InitTypeDef cùng các hàm và macro HAL Timer xuống thanh ghi phần cứng](assets/ch07/fig_07_hal_tim_register_map.png)

*Hình 7.13 – Sơ đồ ánh xạ trực tiếp từ cấu trúc `TIM_Base_InitTypeDef`, hàm và macro STM32Cube HAL Timer xuống tập thanh ghi phần cứng CMSIS (Phỏng theo RM0090 Rev 21 và STM32CubeF4 HAL).*

</div>

### 7.5.3 Các macro thường dùng cho Timer
Thư viện HAL cung cấp các macro (định nghĩa bằng chỉ thị tiền xử lý trong `stm32f4xx_hal_tim.h`, đối chiếu UM1725) thao tác trực tiếp lên thanh ghi của Timer, không tốn chi phí gọi hàm:

#### 1. Nhóm cấp và ngắt xung nhịp ngoại vi (RCC)

| Macro | Khối | Công dụng |
| :--- | :---: | :--- |
| `__HAL_RCC_TIMx_CLK_ENABLE()` | **①** | Kích hoạt xung nhịp bus cho Timer x (ví dụ `__HAL_RCC_TIM6_CLK_ENABLE()`). Phải gọi trước khi truy cập bất kỳ thanh ghi nào của Timer. |
| `__HAL_RCC_TIMx_CLK_DISABLE()` | **①** | Ngắt xung nhịp của Timer x nhằm giảm công suất tiêu thụ khi ngoại vi không sử dụng. |

#### 2. Nhóm bật/tắt, đọc/ghi tức thời bộ đếm và chu kỳ (Time-Base Control)

| Macro | Khối | Thao tác thanh ghi | Ý nghĩa thực tiễn |
| :--- | :---: | :--- | :--- |
| `__HAL_TIM_ENABLE(__HANDLE__)` | **③** | Ghi `TIMx->CR1 \|= TIM_CR1_CEN` | Bật bit `CEN = 1` cho phép bộ đếm chạy ngay mà không qua thủ tục kiểm tra trạng thái của hàm HAL. |
| `__HAL_TIM_DISABLE(__HANDLE__)` | **③** | Ghi `TIMx->CR1 &= ~TIM_CR1_CEN` | Xóa bit `CEN = 0` dừng bộ đếm ngay lập tức (khi không có kênh CC nào đang kích hoạt). |
| `__HAL_TIM_GET_COUNTER(__HANDLE__)` | **③** | Đọc `(__HANDLE__)->Instance->CNT` | Lấy giá trị đếm hiện thời. Dùng để đo thời gian thực thi thuật toán, đo độ rộng xung hoặc tạo hàm trễ `delay_us()`. |
| `__HAL_TIM_SET_COUNTER(__HANDLE__, __VAL__)` | **③** | Ghi `(__HANDLE__)->Instance->CNT = (__VAL__)` | Đặt lại bộ đếm về `0` hoặc nạp mốc đếm khởi đầu mới ngay tức khắc. |
| `__HAL_TIM_GET_AUTORELOAD(__HANDLE__)` | **④** | Đọc `(__HANDLE__)->Instance->ARR` | Lấy giá trị chu kỳ tràn `ARR` đang được thiết lập. |
| `__HAL_TIM_SET_AUTORELOAD(__HANDLE__, __VAL__)` | **④** | Ghi `(__HANDLE__)->Instance->ARR = (__VAL__)` | Thay đổi chu kỳ ngắt hoặc chu kỳ phát xung lúc chương trình đang chạy. |
| `__HAL_TIM_SET_PRESCALER(__HANDLE__, __PRESC__)` | **②** | Ghi `(__HANDLE__)->Instance->PSC = (__PRESC__)` | Điều chỉnh động hệ số chia tần số của Timer lúc runtime (có hiệu lực sau `UEV`). |

#### 3. Nhóm quản lý Cờ trạng thái và Ngắt (Flags & Interrupts)

| Macro | Khối | Thao tác thanh ghi | Ý nghĩa thực tiễn |
| :--- | :---: | :--- | :--- |
| `__HAL_TIM_GET_FLAG(__HANDLE__, __FLAG__)` | **⑤** | Kiểm tra bit trong `TIMx->SR` | Kiểm tra cờ sự kiện (ví dụ `TIM_FLAG_UPDATE`, `TIM_FLAG_CC1`). |
| `__HAL_TIM_CLEAR_FLAG(__HANDLE__, __FLAG__)` | **⑤** | Ghi `TIMx->SR = ~(__FLAG__)` | Xóa cờ trạng thái theo cơ chế ghi `0` (`rc_w0`). Dùng để xóa cờ `UIF` thừa trước khi bật ngắt. |
| `__HAL_TIM_CLEAR_IT(__HANDLE__, __IT__)` | **⑤** | Ghi `TIMx->SR = ~(__IT__)` | Xóa cờ ngắt theo hằng định danh nguồn ngắt (ví dụ `TIM_IT_UPDATE`, `TIM_IT_CC1`). |
| `__HAL_TIM_ENABLE_IT(__HANDLE__, __IT__)` | **⑤** | Bật bit trong `TIMx->DIER` | Cho phép một nguồn ngắt cụ thể (ví dụ `TIM_IT_UPDATE` cho ngắt tràn chu kỳ). |
| `__HAL_TIM_DISABLE_IT(__HANDLE__, __IT__)` | **⑤** | Tắt bit trong `TIMx->DIER` | Vô hiệu hóa một nguồn ngắt cụ thể mà không làm dừng bộ đếm. |

#### 4. Nhóm tạo sự kiện phần mềm cưỡng bức (Software Event Generation)

| Macro | Khối | Thao tác thanh ghi | Ý nghĩa thực tiễn |
| :--- | :---: | :--- | :--- |
| `__HAL_TIM_GENERATE_EVENT(__HANDLE__, __EVENT__)` | **⑤** | Ghi `(__HANDLE__)->Instance->EGR = (__EVENT__)` | Tạo sự kiện phần mềm tức thời (ví dụ `TIM_EVENTSOURCE_UPDATE`), ép nạp ngay Preload sang Shadow và reset bộ chia `PSC`. |

### 7.5.4 Các lỗi thường gặp khi lập trình Timer với HAL
Các lỗi hay gặp nhất được tóm tắt ở mục 7.10.2. Bảng gỡ rối đầy đủ cho từng lỗi nằm ở Phụ lục C (mục C.5 – Bảng C.4).

### 7.5.5 Đoạn mã mẫu hoàn chỉnh: Định thời 1 giây điều khiển LED D1 (kit F4VE)
Đoạn mã dưới đây dùng TIM6 tạo ngắt chu kỳ $1\text{ s}$ và đảo LED D1 (`PA6`, sáng khi mức thấp trên kit F4VE). Mã tuân thủ quy trình khởi tạo LED an toàn của Chương 04 (nạp mức tắt trước `HAL_GPIO_Init()`), xóa cờ `UIF` thừa và phân luồng Callback:

```c
#include "stm32f4xx_hal.h"

TIM_HandleTypeDef htim6;

/* Khởi tạo chân PA6 điều khiển LED D1 trên kit F4VE (Active-Low) */
void GPIO_Init(void) {
    __HAL_RCC_GPIOA_CLK_ENABLE();

    /* Nạp sẵn mức tắt (SET = 3,3 V) TRƯỚC HAL_GPIO_Init() để tránh nháy LED giả (Chương 04) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);

    GPIO_InitTypeDef GPIO_InitStruct = {0};
    GPIO_InitStruct.Pin = GPIO_PIN_6;
    GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
    GPIO_InitStruct.Pull = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
}

/* Khởi tạo TIM6: F_TIMCLK = 84 MHz (Bus APB1) -> Chu kỳ ngắt = 1.0 giây */
void TIM6_Init(void) {
    __HAL_RCC_TIM6_CLK_ENABLE();
    htim6.Instance = TIM6;
    htim6.Init.Prescaler = 8400 - 1;               // f_CNT = 84 MHz / 8400 = 10 kHz (1 tick = 0.1 ms)
    htim6.Init.Period = 10000 - 1;                 // 10,000 tick * 0.1 ms = 1.0 s
    htim6.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim6.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
    if (HAL_TIM_Base_Init(&htim6) != HAL_OK) {
        Error_Handler();
    }

    HAL_NVIC_SetPriority(TIM6_DAC_IRQn, 1, 0);
    HAL_NVIC_EnableIRQ(TIM6_DAC_IRQn);
}

int main(void) {
    HAL_Init();
    SystemClock_Config(); // Cấu hình SYSCLK = 168 MHz, APB1 = 42 MHz (TIMCLK = 84 MHz)
    GPIO_Init();
    TIM6_Init();

    /* Xóa cờ UIF thừa do hàm Init sinh ra trước khi bật ngắt (Pha 1, Hình 7.12) */
    __HAL_TIM_CLEAR_FLAG(&htim6, TIM_FLAG_UPDATE);

    /* Kích hoạt Timer 6 ở chế độ Ngắt chu kỳ kèm kiểm tra HAL_StatusTypeDef */
    if (HAL_TIM_Base_Start_IT(&htim6) != HAL_OK) {
        Error_Handler();
    }

    while (1) {
        /* CPU thực hiện các tác vụ khác */
    }
}

/* Trình phục vụ ngắt của TIM6 (trong file stm32f4xx_it.c) */
void TIM6_DAC_IRQHandler(void) {
    HAL_TIM_IRQHandler(&htim6); // Xóa cờ UIF và gọi Callback
}

/* Callback chung khi Timer tràn chu kỳ */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM6) {
        /* Đảo trạng thái LED D1 sau mỗi 1 giây */
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
    }
}
```

> [!NOTE] **Vector ngắt dùng chung `TIM6_DAC_IRQn` (RM0090 Rev 21, Table 62 – Position 54):**
> Trên STM32F407, ngắt toàn cục của `TIM6` dùng chung vector `TIM6_DAC_IRQn` (vị trí 54 trong bảng vector NVIC) với ngắt báo lỗi tràn dưới (*underrun*) của cả hai kênh `DAC1` và `DAC2`. Trong chương này chỉ bật `TIM6`, nhưng khi ghép hợp với `DAC` ở Chương 11, trình phục vụ `TIM6_DAC_IRQHandler()` phải kiểm tra và gọi phân biệt cả `HAL_TIM_IRQHandler(&htim6)` lẫn `HAL_DAC_IRQHandler(&hdac)`.

#### Bài tập quan sát trên Debugger (Q7.4)

| Bài | Khối quan sát | Thao tác trên Debugger | Giá trị mong đợi và Câu hỏi phân tích |
| :---: | :---: | :--- | :--- |
| **Q7.4** | **⑤** | Với dự án HAL ở mục 7.5.5, chạy từng bước qua `HAL_TIM_Base_Init(&htim6)` và đọc `TIM6->SR` trên *System Viewer / SFRs*. Sau đó thử bỏ dòng `__HAL_TIM_CLEAR_FLAG(&htim6, TIM_FLAG_UPDATE);` và đặt breakpoint đầu hàm `HAL_TIM_PeriodElapsedCallback()`. | Ngay sau `HAL_TIM_Base_Init()`, bit 0 (`UIF`) của `TIM6->SR` đã bằng `1` (do hàm Init ghi `EGR.UG` để nạp `PSC`). Khi bỏ dòng xóa cờ, CPU nhảy vào Callback **ngay lập tức 1 lần** sau `HAL_TIM_Base_Start_IT()` thay vì chờ đủ $1\text{ s}$. Giải thích cơ chế của Khối ⑤ gây ra hiện tượng này. |

> [!TIP] **Ghi nhớ khi lập trình Timer với HAL**
> - **Quy tắc trừ 1:** Cả Prescaler và Period trong cấu hình HAL đều bắt buộc phải trừ 1: `PSC = Hệ số chia - 1` và `ARR = Số bước đếm - 1`.
> - **Xóa cờ UIF trước khi Start IT:** Luôn gọi `__HAL_TIM_CLEAR_FLAG(htim, TIM_FLAG_UPDATE)` trước `HAL_TIM_Base_Start_IT()` để tránh ngắt ngoài ý muốn.
> - **Phân luồng Callback:** Mọi Timer tràn chu kỳ đều gọi chung `HAL_TIM_PeriodElapsedCallback()`, luôn dùng `if (htim->Instance == TIMx)` để nhận diện đúng Timer phát ngắt.

---

## 7.6 So sánh đặc tính kỹ thuật giữa SysTick và Timer ngoại vi

| Tiêu chí so sánh | Bộ định thời SysTick | Bộ định thời Timer ngoại vi (TIM1–TIM14) |
| :--- | :--- | :--- |
| **Vị trí phần cứng** | Tích hợp sâu trong lõi ARM Cortex-M4 | Ngoại vi độc lập trên bus APB1 hoặc APB2 |
| **Số lượng** | Duy nhất 1 bộ | Tối đa 14 bộ (trên STM32F407) |
| **Độ rộng bộ đếm** | 24-bit (Đếm lùi) | 16-bit hoặc 32-bit (TIM2, TIM5 – Đa hướng) |
| **Nguồn xung clock** | `HCLK` (`168 MHz`) hoặc `HCLK / 8` | `F_TIMCLK` từ bus APB (`84 MHz` hoặc `168 MHz`) |
| **Các loại ngắt** | Chỉ có duy nhất ngắt tràn Tick | Đa dạng: Update, Capture, Compare, Trigger, Break |
| **Tính năng PWM** | Không hỗ trợ | Hỗ trợ từ 1 đến 4 kênh độc lập; chèn dead-time chỉ có ở TIM1, TIM8 |
| **Đọc xung ngoài** | Không hỗ trợ | Hỗ trợ Input Capture và giải mã Encoder phần cứng |
| **Hàm HAL liên kết** | `HAL_GetTick()`, `HAL_Delay()`, `HAL_IncTick()` | `HAL_TIM_Base_xxx()`, `HAL_TIM_PWM_xxx()` |
| **Ứng dụng chuẩn mực** | Cơ sở nhịp Time-Base cho OS/RTOS, delay mili-giây | Đo đạc cảm biến, phát xung điều khiển động cơ, đếm sự kiện |

---

## 7.7 Ứng dụng Basic Timer từ STM32CubeMX đến Keil C

Mục này hướng dẫn thực hành cấu hình bộ định thời cơ bản TIM6 từ công cụ đồ họa STM32CubeMX sang môi trường Keil C để tạo hàm trễ microsecond bằng phương pháp Polling và tạo ngắt định kỳ chu kỳ 1 giây.

### 7.7.1 Tạo trễ Delay bằng phương pháp Polling với HAL
Khác với vòng lặp NOP phần mềm phụ thuộc tốc độ CPU, hàm trễ phần cứng dùng Timer chạy ổn định theo tần số thạch anh.

#### Cấu hình thông số trên STM32CubeMX:
- Hệ thống: `SYSCLK = 168 MHz`, `APB1 Prescaler = /4` $\rightarrow$ `TIM6CLK = 84 MHz`.
- Prescaler (PSC): `83` ($84 - 1$) $\rightarrow$ Tần số đếm $f_{\text{CNT}} = \frac{84\text{ MHz}}{84} = 1\text{ MHz}$ (1 tick = $1\text{ }\mu\text{s}$).
- Auto-reload Register (ARR): `9999` ($10.000 - 1$) $\rightarrow$ Chu kỳ tràn $10\text{ ms}$.

#### Mã nguồn thực thi trễ microsecond bằng Polling:
```c
/* Hàm tạo trễ microsecond bằng cách đọc trực tiếp thanh ghi CNT của TIM6 */
void delay_us(uint16_t t_us) {
    if (t_us == 0U) return;
    __HAL_TIM_SET_COUNTER(&htim6, 0); // Reset bộ đếm về 0
    while (__HAL_TIM_GET_COUNTER(&htim6) < t_us) {
        // Chờ bộ đếm đạt mốc mong muốn...
    }
}

/* Hàm tạo trễ millisecond bằng cách gọi lặp hàm trễ microsecond */
void delay_ms(uint16_t t_ms) {
    while (t_ms--) {
        delay_us(1000);
    }
}

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_TIM6_Init();

    /* Bật bộ đếm TIM6 chạy ở chế độ Polling */
    HAL_TIM_Base_Start(&htim6);

    while (1) {
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
        delay_ms(500); // Trễ 500 ms: LED nhấp nháy quan sát được bằng mắt
    }
}
```

> [!NOTE]
> **Ghi chú:** Khi tạo trễ bằng cách đọc trực tiếp `__HAL_TIM_GET_COUNTER()`, thời gian truyền vào không được vượt quá chu kỳ tràn của bộ đếm, ở đây là $ARR + 1 = 10000\text{ }\mu\text{s}$. Muốn trễ dài hơn, gọi `delay_us()` nhiều lần trong vòng lặp (như hàm `delay_ms()` ở trên) hoặc dùng ngắt chu kỳ (mục 7.7.2).

### 7.7.2 Tạo ngắt chu kỳ (Update Interrupt) với HAL
Phương pháp ngắt là non-blocking: CPU làm việc khác, Timer báo bằng ngắt khi hết giờ.

#### Cấu hình trên STM32CubeMX:
- Cấu hình `PSC = 8399`, `ARR = 9999` để tạo ngắt chu kỳ $1.0\text{ s}$ ($F_{\text{TIMCLK}} = 84\text{ MHz}$).
- Tab **NVIC Settings**: Tích chọn `TIM6 DAC global interrupt` $\rightarrow$ `Enabled`.

#### Mã nguồn xử lý:
Trong file `stm32f4xx_it.c`:
```c
void TIM6_DAC_IRQHandler(void) {
    HAL_TIM_IRQHandler(&htim6); // Tự động xóa cờ UIF và gọi Callback
}
```

Trong file `main.c`:
```c
int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_TIM6_Init();

    /* Xóa cờ UIF thừa do HAL_TIM_Base_Init() tạo ra, rồi mới bật ngắt */
    __HAL_TIM_CLEAR_FLAG(&htim6, TIM_FLAG_UPDATE);

    /* Bắt đầu Timer với chế độ Ngắt */
    HAL_TIM_Base_Start_IT(&htim6);

    while (1) {
        /* CPU thực thi các tác vụ khác */
    }
}

/* Trình phục vụ Callback khi Timer tràn chu kỳ */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM6) {
        /* Đảo LED D1 (PA6) sau mỗi 1 giây */
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
    }
}
```

> [!TIP] **Tóm lại mục 7.7**
> Dùng Polling đọc trực tiếp CNT thích hợp cho trễ ngắn microsecond; dùng ngắt chu kỳ (Update Interrupt) giúp giải phóng CPU để thực thi các tác vụ khác khi cần định thời dài.

---

## 7.8 Chế độ đếm sự kiện ngoài (External Event Counter)

Mục này trình bày cách dùng Timer để đếm xung từ chân ngoài. Nội dung gồm: nguồn xung ngoài, bộ lọc số ngõ vào, cấu hình bằng thanh ghi, cấu hình bằng HAL và các lỗi thường gặp.

### 7.8.1 Chế độ Timer và chế độ Counter
Timer và Counter dùng chung một mạch đếm. Hai chế độ khác nhau ở nguồn xung đưa vào bộ đếm TIMx_CNT.

| Tiêu chí | Chế độ Timer | Chế độ Counter |
| :--- | :--- | :--- |
| **Nguồn xung** | Xung nội `F_TIMCLK` qua bộ chia `PSC` | Xung từ chân ngoài |
| **Đặc điểm xung** | Tần số cố định, các xung cách đều nhau | Xung xuất hiện không theo chu kỳ, do thiết bị bên ngoài tạo ra |
| **Ý nghĩa của CNT** | Thời gian đã trôi qua: `Δt = CNT × T_tick` | Số sự kiện đã xảy ra |
| **Ví dụ** | Tạo trễ, ngắt chu kỳ | Đếm sản phẩm qua cảm biến, đếm vòng quay, đếm số lần nhấn nút |

Khi chạy ở chế độ Counter, bộ đếm không dùng xung nội `CK_INT`. Mỗi sườn tích cực của tín hiệu ngoài làm `CNT` tăng thêm 1.

<div align="center">

![Đường đi tín hiệu từ chân TIx đến xung nhịp bộ đếm CK_PSC theo RM0090 Rev 21 Figure 155](assets/ch07/fig_07_14_ti2_external_clock.png)

*Hình 7.14 – Đường đi của tín hiệu từ chân TIx đến xung nhịp bộ đếm `CK_PSC` (Phỏng theo RM0090 Rev 21, Figure 155 – TI2 external clock connection example, Mục 18.3.3).*

</div>

### 7.8.2 Các nguồn xung ngoài
Timer đa năng (TIM2–TIM5) và Timer nâng cao (TIM1, TIM8) nhận xung ngoài theo bốn cách. Bảng 7.1 so sánh các cách này.

#### Bảng 7.1 – Các nguồn xung ngoài cho bộ đếm

| Nguồn | Chế độ | Thiết lập thanh ghi | Bộ lọc | Đặc điểm |
| :--- | :--- | :--- | :--- | :--- |
| **TI1FP1 (hoặc TI2FP2)** | External Clock Mode 1 | `SMS = 111b`, `TS = 101b` (TI1FP1) hoặc `110b` (TI2FP2) | IC1F (hoặc IC2F) | Dùng chân CH1 (hoặc CH2). Chọn sườn lên hoặc xuống bằng CC1P. |
| **TI1F_ED** | External Clock Mode 1 | `SMS = 111b`, `TS = 100b` | IC1F | Đếm cả sườn lên và sườn xuống. Mỗi chu kỳ xung làm CNT tăng 2. |
| **ETRF** | External Clock Mode 1 | `SMS = 111b`, `TS = 111b` | ETF, ETPS | Dùng chân ETR làm nguồn kích. |
| **ETR** | External Clock Mode 2 | `ECE = 1` trong `TIMx_SMCR` | ETF, ETPS | Dùng chân ETR. Không chiếm kênh Capture/Compare nào, nên các kênh CH1 đến CH4 vẫn dùng cho chức năng khác. |

Tín hiệu trên chân ETR đi qua ba khối theo thứ tự: bộ chọn cực tính (ETP), bộ chia tần ngoài (ETPS, chia 1, 2, 4 hoặc 8) và bộ lọc số (ETF).

<div align="center">

![Khối ngõ vào kích ngoài ETR trích từ RM0090 Rev 21 Figure 157](assets/ch07/fig_07_15_etr_input_block.png)

*Hình 7.15 – Khối ngõ vào kích ngoài ETR (Phỏng theo RM0090 Rev 21, Figure 157 – External trigger input block, Mục 18.3.3).*

</div>

Chân vật lý phải được cấu hình ở chế độ Alternate Function (AF) trước khi dùng. Bảng 7.2 liệt kê một số chân của kit.

#### Bảng 7.2 – Một số chân ngõ vào xung ngoài (tra đầy đủ trong bảng Alternate function mapping của Datasheet STM32F407)

| Timer | Chân CH1 (TI1) | Chân ETR |
| :--- | :--- | :--- |
| **TIM2** | `PA0` (AF1) | `PA0` (AF1) hoặc `PA15` (AF1) |
| **TIM3** | `PA6` (AF2) hoặc **`PC6` (AF2)** | `PD2` (AF2) |
| **TIM4** | `PB6` (AF2) | `PE0` (AF2) |
| **TIM5** | `PA0` (AF2) | Không có |

> [!NOTE]
> **Lưu ý khi dùng kit F4VE:** `PA0` nối với nút nhấn **`WK_UP`** (Active-High), có thể dùng trực tiếp làm ngõ vào đếm cho `TIM2_CH1` / `TIM2_ETR`. Hai chân `PA6` và `PA7` nối sẵn LED D1, D3 nên khi dùng kênh `TIM3_CH1` trên kit F4VE hãy chọn chân **`PC6` (AF2)** (đồng bộ với Chương 09) để tránh xung đột phần cứng với LED.

### 7.8.3 Bộ lọc số ngõ vào (Digital Filter)
Bộ lọc số loại bỏ các xung nhiễu rất hẹp trên ngõ vào. Bộ lọc có ở ngõ vào TIx (trường `ICxF[3:0]` trong `TIMx_CCMR1/CCMR2`) và ở ngõ vào ETR (trường `ETF[3:0]` trong `TIMx_SMCR`).

#### Nguyên lý

Bộ lọc lấy mẫu tín hiệu ngõ vào với tần số $f_{\text{SAMPLING}}$. Một mức logic chỉ được công nhận khi tín hiệu giữ nguyên mức đó trong $N$ lần lấy mẫu liên tiếp. Xung hẹp hơn thời gian này bị loại bỏ.

$$t_{\text{filter}} = \frac{N}{f_{\text{SAMPLING}}}$$

Tần số lấy mẫu $f_{\text{SAMPLING}}$ lấy từ xung $f_{\text{DTS}}$. Xung $f_{\text{DTS}}$ được chọn bằng trường `CKD[1:0]` trong `TIMx_CR1`. Trong HAL, trường này tương ứng với `ClockDivision`:

| `CKD[1:0]` | `ClockDivision` (HAL) | `f_DTS` |
| :--- | :--- | :--- |
| **00** | `TIM_CLOCKDIVISION_DIV1` | `f_CK_INT` |
| **01** | `TIM_CLOCKDIVISION_DIV2` | `f_CK_INT / 2` |
| **10** | `TIM_CLOCKDIVISION_DIV4` | `f_CK_INT / 4` |

#### Bảng cấu hình bộ lọc

#### Bảng 7.3 – Giá trị ICxF[3:0] / ETF[3:0] và thông số lọc

| Giá trị | `f_SAMPLING` | `N` | Giá trị | `f_SAMPLING` | `N` |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **0000** | Không lọc | – | **1000** | `f_DTS / 8` | 6 |
| **0001** | `f_CK_INT` | 2 | **1001** | `f_DTS / 8` | 8 |
| **0010** | `f_CK_INT` | 4 | **1010** | `f_DTS / 16` | 5 |
| **0011** | `f_CK_INT` | 8 | **1011** | `f_DTS / 16` | 6 |
| **0100** | `f_DTS / 2` | 6 | **1100** | `f_DTS / 16` | 8 |
| **0101** | `f_DTS / 2` | 8 | **1101** | `f_DTS / 32` | 5 |
| **0110** | `f_DTS / 4` | 6 | **1110** | `f_DTS / 32` | 6 |
| **0111** | `f_DTS / 4` | 8 | **1111** | `f_DTS / 32` | 8 |

Giá trị càng lớn thì thời gian lọc càng dài. Khi dùng HAL, trường `ClockFilter` nhận trực tiếp giá trị từ `0x0` đến `0xF` của bảng này. *(Chương 09 – Khối Input Capture dùng lại trực tiếp Bảng 7.3 này khi cấu hình bộ lọc `ICxF`.)*

#### Ví dụ tính thời gian lọc:
Timer trên bus APB1 có $f_{\text{CK-INT}} = 84\text{ MHz}$.
- `CKD = 00`, `ICxF = 1111b`: $f_{\text{DTS}} = 84\text{ MHz}$, $f_{\text{SAMPLING}} = 84/32 = 2{,}625\text{ MHz}$, $N = 8$.

  $$t_{\text{filter}} = \frac{8}{2{,}625\text{ MHz}} \approx 3{,}05\ \mu\text{s}$$

- `CKD = 10` (chia 4), `ICxF = 1111b`: $f_{\text{DTS}} = 21\text{ MHz}$, $f_{\text{SAMPLING}} = 21/32 \approx 0{,}656\text{ MHz}$, $N = 8$.

  $$t_{\text{filter}} = \frac{8}{0{,}656\text{ MHz}} \approx 12{,}2\ \mu\text{s}$$

Như vậy bộ lọc số của Timer loại được xung nhiễu có độ rộng cỡ vài đến hơn mười micro giây.

#### Chọn giá trị bộ lọc:
1. Xác định độ rộng nhỏ nhất của xung hợp lệ ($T_{\text{min}}$) và độ rộng lớn nhất của xung nhiễu ($T_{\text{nhiễu}}$).
2. Chọn $t_{\text{filter}}$ lớn hơn $T_{\text{nhiễu}}$ và nhỏ hơn $T_{\text{min}}$.
3. Chọn giá trị ICxF (hoặc ETF) và CKD cho $t_{\text{filter}}$ gần giá trị đã chọn ở bảng 7.3.
4. Khi bật bộ lọc, tín hiệu sau lọc bị trễ khoảng $N$ chu kỳ lấy mẫu so với tín hiệu vào.

#### Giới hạn của bộ lọc số:
Tiếp điểm cơ khí của nút nhấn bị nảy (bouncing) khi đóng hoặc mở. Thời gian nảy thường từ vài ms đến vài chục ms. Kỹ thuật loại bỏ các xung nảy này gọi là debounce (chống dội phím). Thời gian lọc tối đa của Timer chỉ khoảng 12 µs nên bộ lọc số không thực hiện được debounce cho nút nhấn. Muốn đếm số lần nhấn nút, cần thêm mạch RC kết hợp cổng Schmitt trigger, hoặc dùng phương pháp debounce bằng phần mềm. Bộ lọc số phù hợp với tín hiệu từ cảm biến, encoder hoặc tín hiệu số bị nhiễu điện. Nguyên lý lấy mẫu $N$ lần liên tiếp, độ trễ $t_{\text{filter}}$ và so sánh giới hạn chống dội được minh họa trên **Hình 7.16**:

<div align="center">

![Giản đồ nguyên lý lấy mẫu bộ lọc số ICxF và ETF loại bỏ gai nhiễu hẹp cùng giới hạn chống dội nút nhấn](assets/ch07/fig_07_digital_filter_waveform.png)

*Hình 7.16 – Nguyên lý lấy mẫu của bộ lọc số ngõ vào (`ICxF` / `ETF`, minh họa $N = 4$ mẫu liên tiếp) và so sánh giới hạn $12{,}2\ \mu\text{s}$ với hiện tượng dội phím cơ khí (Phỏng theo RM0090 Rev 21, Mục 18.3.3).*

</div>

#### Giới hạn tần số xung ngoài:
Tần số tín hiệu ETRP (sau bộ chia ETPS) tối đa bằng 1/4 tần số $f_{\text{TIMxCLK}}$ theo mô tả bit ETPS trong RM0090. Khi xung ngoài nhanh hơn giới hạn này, dùng bộ chia ETPS (chia 2, 4 hoặc 8) rồi nhân kết quả đếm với hệ số chia. Với các chế độ còn lại, tra thông số $f_{\text{EXT}}$ trong Datasheet.

### 7.8.4 Cấu hình bộ đếm bằng thanh ghi (Bare-metal)
Ví dụ dùng TIM2 đếm xung trên chân PA0 (nút `WK_UP` hoặc tín hiệu ngoài). TIM2 có bộ đếm 32-bit nên có thể đếm đến $2^{32} - 1$ xung mà không tràn.

#### Bảng 7.4 – Các bước cấu hình

| Bước | Công việc | Thanh ghi |
| :--- | :--- | :--- |
| **1** | Cấp xung nhịp cho GPIOA và TIM2 | RCC->AHB1ENR, RCC->APB1ENR |
| **2** | Đặt PA0 ở chế độ Alternate Function, chọn AF1 | GPIOA->MODER, GPIOA->AFR[0] |
| **3** | Chọn nguồn xung ngoài, cực tính và bộ lọc | TIM2->CCMR1, TIM2->CCER, TIM2->SMCR |
| **4** | Đặt PSC và ARR | TIM2->PSC, TIM2->ARR |
| **5** | Tạo sự kiện cập nhật rồi xóa cờ UIF | TIM2->EGR, TIM2->SR |
| **6** | Bật bộ đếm | TIM2->CR1 |

#### Cách 1: External Clock Mode 1, nguồn TI1FP1
```c
/* 1. Cấp xung nhịp và đọc đồng bộ bus */
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;
(void)RCC->APB1ENR;

/* 2. PA0: Alternate Function, AF1 (TIM2_CH1) */
GPIOA->MODER &= ~(3U << (0 * 2));
GPIOA->MODER |=  (2U << (0 * 2));       // 10b: Alternate Function
GPIOA->PUPDR &= ~(3U << (0 * 2));       // Không kéo trong (nút WK_UP đã có điện trở kéo ngoài)
GPIOA->AFR[0] &= ~(0xFU << (0 * 4));
GPIOA->AFR[0] |=  (1U << (0 * 4));      // AF1: TIM2_CH1

/* 3. Kênh 1 là ngõ vào TI1, bộ lọc IC1F = 1111b, bắt sườn lên */
TIM2->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_IC1F);
TIM2->CCMR1 |= (1U << TIM_CCMR1_CC1S_Pos)   // CC1S = 01: IC1 nối với TI1
             | (0xFU << TIM_CCMR1_IC1F_Pos); // IC1F = 1111b
TIM2->CCER &= ~(TIM_CCER_CC1P | TIM_CCER_CC1NP); // 00: sườn lên

/* 4. Nguồn kích TS = 101b (TI1FP1), chế độ SMS = 111b (External Clock Mode 1) */
TIM2->SMCR &= ~(TIM_SMCR_TS | TIM_SMCR_SMS);
TIM2->SMCR |= (5U << TIM_SMCR_TS_Pos) | (7U << TIM_SMCR_SMS_Pos);

/* 5. PSC = 0, ARR = giá trị đếm tối đa (TIM2 là Timer 32-bit) */
TIM2->PSC = 0;
TIM2->ARR = 0xFFFFFFFFU;

/* 6. Nạp thanh ghi, xóa cờ UIF do UG tạo ra, bật bộ đếm */
TIM2->EGR = TIM_EGR_UG;
TIM2->SR &= ~TIM_SR_UIF;
TIM2->CR1 |= TIM_CR1_CEN;
```

Chọn `TS = 100b` (`TI1F_ED`) thì bộ đếm tăng ở cả hai sườn của tín hiệu vào. Khi đó mỗi lần nhấn rồi nhả nút làm CNT tăng 2.

#### Cách 2: External Clock Mode 2, nguồn ETR
Cách này không dùng kênh Capture/Compare. Chân PA0 cũng là TIM2_ETR (AF1).

```c
/* Cấp xung nhịp và cấu hình PA0 giống bước 1 và 2 ở trên */

/* Chế độ 2: ECE = 1, ETF = 1111b, ETPS = 00 (không chia), ETP = 0 (không đảo, sườn lên) */
TIM2->SMCR &= ~(TIM_SMCR_SMS | TIM_SMCR_TS | TIM_SMCR_ETF | TIM_SMCR_ETPS | TIM_SMCR_ETP);
TIM2->SMCR |= (0xFU << TIM_SMCR_ETF_Pos) | TIM_SMCR_ECE;

TIM2->PSC = 0;
TIM2->ARR = 0xFFFFFFFFU;
TIM2->EGR = TIM_EGR_UG;
TIM2->SR &= ~TIM_SR_UIF;
TIM2->CR1 |= TIM_CR1_CEN;
```

Đọc số xung đã đếm:
```c
uint32_t pulse_count = TIM2->CNT; // Số xung đã đếm
TIM2->CNT = 0;                    // Xóa bộ đếm khi cần đếm lại từ đầu
```

### 7.8.5 Cấu hình bộ đếm bằng thư viện HAL

#### Cấu trúc TIM_ClockConfigTypeDef
HAL chọn nguồn xung cho Timer bằng hàm `HAL_TIM_ConfigClockSource()`. Hàm này nhận con trỏ tới cấu trúc `TIM_ClockConfigTypeDef`:

```c
typedef struct {
    uint32_t ClockSource;    // Nguồn xung
    uint32_t ClockPolarity;  // Cực tính (sườn tích cực)
    uint32_t ClockPrescaler; // Bộ chia tần ngoài ETPS (chỉ dùng cho nguồn ETR)
    uint32_t ClockFilter;    // Bộ lọc số, giá trị 0x0 đến 0xF
} TIM_ClockConfigTypeDef;
```

#### Bảng 7.5 – Các trường của TIM_ClockConfigTypeDef

| Trường | Giá trị | Ý nghĩa |
| :--- | :--- | :--- |
| **ClockSource** | `TIM_CLOCKSOURCE_INTERNAL` | Xung nội CK_INT (chế độ Timer) |
| | `TIM_CLOCKSOURCE_TI1`, `TIM_CLOCKSOURCE_TI2` | External Clock Mode 1, nguồn TI1FP1, TI2FP2 |
| | `TIM_CLOCKSOURCE_TI1ED` | External Clock Mode 1, nguồn TI1F_ED (hai sườn) |
| | `TIM_CLOCKSOURCE_ETRMODE1` | External Clock Mode 1, nguồn ETRF |
| | `TIM_CLOCKSOURCE_ETRMODE2` | External Clock Mode 2, nguồn ETR |
| | `TIM_CLOCKSOURCE_ITR0` đến `ITR3` | Xung từ Timer khác (ghép tầng) |
| **ClockPolarity** | `TIM_CLOCKPOLARITY_RISING`, `FALLING`, `BOTHEDGE` | Sườn tích cực với nguồn TI1, TI2 |
| | `TIM_CLOCKPOLARITY_NONINVERTED`, `INVERTED` | Cực tính với nguồn ETR (không đảo: sườn lên) |
| **ClockPrescaler** | `TIM_CLOCKPRESCALER_DIV1`, `DIV2`, `DIV4`, `DIV8` | Chia tần tín hiệu ETR |
| **ClockFilter** | `0x0` đến `0xF` | Giá trị ICxF/ETF theo bảng 7.3 |

Trường `ClockDivision` của `TIM_Base_InitTypeDef` (mục 7.5.2) quyết định $f_{\text{DTS}}$ cho bộ lọc.

#### Các bước cấu hình:
1. Khai báo biến Handle và gọi `HAL_TIM_Base_Init()` với `Prescaler = 0`, `Period` là số xung cần đếm trừ 1.
2. Cấu hình chân GPIO ở chế độ Alternate Function trong `HAL_TIM_Base_MspInit()`.
3. Gọi `HAL_TIM_ConfigClockSource()` để chọn nguồn xung ngoài, cực tính và bộ lọc.
4. Gọi `HAL_TIM_Base_Start()` hoặc `HAL_TIM_Base_Start_IT()`.

#### Ví dụ: đếm xung trên PA0 bằng External Clock Mode 2
```c
TIM_HandleTypeDef htim2;

void TIM2_Counter_Init(void) {
    TIM_ClockConfigTypeDef sClockSourceConfig = {0};

    htim2.Instance = TIM2;
    htim2.Init.Prescaler = 0;
    htim2.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim2.Init.Period = 10 - 1;                        // Đếm đủ 10 xung thì tràn
    htim2.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1; // f_DTS = f_CK_INT
    htim2.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_Base_Init(&htim2) != HAL_OK) {
        Error_Handler();
    }

    sClockSourceConfig.ClockSource = TIM_CLOCKSOURCE_ETRMODE2;
    sClockSourceConfig.ClockPolarity = TIM_CLOCKPOLARITY_NONINVERTED; // Sườn lên
    sClockSourceConfig.ClockPrescaler = TIM_CLOCKPRESCALER_DIV1;       // Không chia
    sClockSourceConfig.ClockFilter = 0x0F;                             // Bộ lọc mạnh nhất
    if (HAL_TIM_ConfigClockSource(&htim2, &sClockSourceConfig) != HAL_OK) {
        Error_Handler();
    }
}

/* Cấp clock, cấu hình chân PA0 và bật ngắt NVIC cho TIM2 */
void HAL_TIM_Base_MspInit(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM2) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};
        __HAL_RCC_TIM2_CLK_ENABLE();
        __HAL_RCC_GPIOA_CLK_ENABLE();

        GPIO_InitStruct.Pin = GPIO_PIN_0;
        GPIO_InitStruct.Mode = GPIO_MODE_AF_PP;
        GPIO_InitStruct.Pull = GPIO_NOPULL;
        GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
        GPIO_InitStruct.Alternate = GPIO_AF1_TIM2;
        HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

        HAL_NVIC_SetPriority(TIM2_IRQn, 1, 0);
        HAL_NVIC_EnableIRQ(TIM2_IRQn);
    }
}
```

Với nguồn `TIM_CLOCKSOURCE_TI1`, thay `ClockSource` và `ClockPolarity` như sau:
```c
sClockSourceConfig.ClockSource = TIM_CLOCKSOURCE_TI1;
sClockSourceConfig.ClockPolarity = TIM_CLOCKPOLARITY_RISING;
sClockSourceConfig.ClockFilter = 0x0F;
```

> [!IMPORTANT]
> **Lưu ý kỹ thuật khi dùng `TIM_CLOCKSOURCE_TI1` trong HAL (kiểm chứng qua bài Q7.6):**
> Theo **RM0090 Rev 21 (Mục 18.3.3 – External clock source mode 1)**, để mạch Slave Controller nhận xung từ chân `TI1`, trường `CC1S[1:0]` trong `TIMx_CCMR1` phải đặt bằng `01b` (ánh xạ kênh 1 thành ngõ vào `TI1`). Trên một số phiên bản STM32CubeF4 HAL, hàm nội bộ `TIM_TI1_ConfigInputStage()` chỉ ghi trường bộ lọc `IC1F` và cực tính `CCER` mà không đặt `CC1S`, khiến `CC1S` vẫn giữ giá trị sau Reset là `00b` (Output) và bộ đếm `CNT` không tăng.
> **Cách xử lý và kiểm chứng:** Cần đối chiếu mã nguồn `HAL_TIM_ConfigClockSource()` trong bản `stm32f4xx_hal_tim.c` đang dùng và kiểm tra trực tiếp `TIM2->CCMR1[1:0]` ở bài **Q7.6**. Nếu `CC1S` bằng `00b`, ghi bổ sung ngay sau `HAL_TIM_ConfigClockSource()`:
> ```c
> htim2.Instance->CCMR1 |= TIM_CCMR1_CC1S_0; // Đặt CC1S = 01b (Kênh 1 là ngõ vào TI1)
> ```
> *(hoặc gọi bổ sung hàm cấu hình kênh Input Capture `HAL_TIM_IC_ConfigChannel(&htim2, &sICConfig, TIM_CHANNEL_1)`).*

#### Khởi động, đọc và xóa bộ đếm

| Công việc | Hàm hoặc macro HAL | Thanh ghi tương đương |
| :--- | :--- | :--- |
| **Bắt đầu đếm, không dùng ngắt** | `HAL_TIM_Base_Start(&htim2)` | `CR1 \|= CEN` |
| **Bắt đầu đếm, ngắt khi tràn** | `HAL_TIM_Base_Start_IT(&htim2)` | `DIER \|= UIE`, `CR1 \|= CEN` |
| **Đọc số xung đã đếm** | `__HAL_TIM_GET_COUNTER(&htim2)` | Đọc `CNT` |
| **Xóa bộ đếm** | `__HAL_TIM_SET_COUNTER(&htim2, 0)` | `CNT = 0` |
| **Xóa cờ cập nhật** | `__HAL_TIM_CLEAR_FLAG(&htim2, TIM_FLAG_UPDATE)` | `SR = ~UIF` |

### 7.8.6 Ứng dụng: đếm đủ 10 xung thì đảo LED
Yêu cầu: đếm xung từ cảm biến đưa vào `PA0`. Khi đủ 10 xung, Timer tràn và gọi hàm Callback để đảo LED D3 (`PA7`, Active-Low). Trong vòng lặp chính, chương trình đọc số xung hiện tại.

```c
volatile uint32_t pulse_now = 0; // Số xung đang đếm trong chu kỳ hiện tại

/* Khởi tạo LED D3 (PA7, Active-Low): nạp mức tắt TRƯỚC HAL_GPIO_Init() theo Chương 04 */
void GPIO_LED_Init(void) {
    __HAL_RCC_GPIOA_CLK_ENABLE();
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET); // Tắt LED D3 trước khi chuyển sang Output

    GPIO_InitTypeDef g = {0};
    g.Pin   = GPIO_PIN_7;
    g.Mode  = GPIO_MODE_OUTPUT_PP;
    g.Pull  = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &g);
}

int main(void) {
    HAL_Init();
    SystemClock_Config();
    GPIO_LED_Init();     // PA7 ngõ ra, tắt an toàn ngay khi cấp nguồn
    TIM2_Counter_Init(); // Cấu hình ở mục 7.8.5

    /* Xóa cờ UIF thừa do HAL_TIM_Base_Init() tạo ra, rồi mới bật ngắt */
    __HAL_TIM_CLEAR_FLAG(&htim2, TIM_FLAG_UPDATE);
    HAL_TIM_Base_Start_IT(&htim2);

    while (1) {
        pulse_now = __HAL_TIM_GET_COUNTER(&htim2); // Đọc số xung (0 đến 9)
    }
}

/* Trong stm32f4xx_it.c */
void TIM2_IRQHandler(void) {
    HAL_TIM_IRQHandler(&htim2);
}

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM2) {
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7); // Đã đủ 10 xung
    }
}
```

Với `Period = 9`, bộ đếm đếm từ 0 đến 9. Xung thứ 10 làm CNT tràn về 0 và sinh sự kiện cập nhật. Số xung cần đếm bằng $\text{ARR} + 1$.

Phiên bản thanh ghi của ngắt:
```c
TIM2->DIER |= TIM_DIER_UIE;
NVIC_EnableIRQ(TIM2_IRQn);

void TIM2_IRQHandler(void) {
    if (TIM2->SR & TIM_SR_UIF) {
        TIM2->SR &= ~TIM_SR_UIF;  // Xóa cờ UIF (rc_w0)
        GPIOA->ODR ^= (1U << 7);  // Đảo LED D3 PA7 (ưu tiên BSRR nếu GPIOA dùng chung nhiều ISR)
    }
}
```

#### Bài tập quan sát trên Debugger (Q7.5 – Q7.6)

| Bài | Khối quan sát | Thao tác trên Debugger | Giá trị mong đợi và Câu hỏi phân tích |
| :---: | :---: | :--- | :--- |
| **Q7.5** | **Vùng A, B** (Hình 7.1) | Nạp cấu hình `TIM2` đếm xung ngoài `ETR` trên `PA0` (mục 7.8.4, Cách 2). Nhấn nút **`WK_UP`** nhiều lần và đọc `TIM2->CNT` trên *Watch / Live Expressions*. Sau đó chuyển sang chế độ nguồn `TI1F_ED` (`TS = 100b`) và lặp lại. | Với `ETR` (sườn lên): mỗi lần nhấn lý tưởng tăng `CNT` thêm `1`; với `TI1F_ED` (hai sườn): mỗi lần nhấn rồi nhả tăng `2`. Nếu `CNT` tăng nhiều hơn số lần nhấn thực tế, hiện tượng xảy ra do dội tiếp điểm cơ khí (liên hệ giới hạn bộ lọc số $12{,}2\ \mu\text{s}$ ở mục 7.8.3). |
| **Q7.6** | **Vùng A** (Hình 7.1) | Dùng HAL cấu hình `TIM2` với `TIM_CLOCKSOURCE_TI1` (mục 7.8.5). Đặt breakpoint ngay sau `HAL_TIM_ConfigClockSource()`, đọc `TIM2->CCMR1` bit `[1:0]` (`CC1S`) và `TIM2->SMCR` trên *System Viewer / SFRs*, sau đó kiểm tra lại sau khi thêm dòng `TIM2->CCMR1 \|= TIM_CCMR1_CC1S_0;`. | Ghi nhận giá trị `CC1S` trước và sau dòng bổ sung trên phiên bản `stm32f4xx_hal_tim.c` đang dùng, đồng thời kiểm tra `TIM2->CNT` có tăng khi kích xung vào `PA0` ở từng trường hợp hay không để xác nhận lưu ý ở mục 7.8.5. |

### 7.8.7 Lỗi thường gặp khi dùng chế độ Counter

| Hiện tượng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| **CNT không tăng** | Chưa cấp clock cho GPIO hoặc Timer. Sai mã AF. Chưa đặt `SMS = 111b` hoặc `ECE = 1`. Chưa bật CEN. Với TI1, chưa đặt `CC1S = 01b`. | Kiểm tra lần lượt các bước ở bảng 7.4. |
| **Số xung đếm được nhiều hơn số lần nhấn nút** | Tiếp điểm nút nhấn bị nảy (bouncing). Bộ lọc số chỉ lọc được xung cỡ µs. | Thêm mạch RC và Schmitt trigger hoặc debounce bằng phần mềm. |
| **CNT tăng gấp đôi so với số xung** | Dùng nguồn `TI1F_ED` hoặc `TIM_CLOCKPOLARITY_BOTHEDGE`, Timer đếm cả hai sườn. | Dùng nguồn TI1FP1 và chọn một sườn. |
| **Mất xung khi tần số ngoài cao** | Tần số `ETRP` vượt `1/4 f_TIMxCLK`. Bộ lọc quá dài so với độ rộng xung. | Dùng bộ chia `ETPS`. Giảm giá trị bộ lọc. Kiểm tra độ rộng xung nhỏ nhất. |
| **Ngắt xảy ra ngay khi vừa gọi HAL_TIM_Base_Start_IT()** | Cờ UIF đã bằng 1 do `HAL_TIM_Base_Init()` tạo sự kiện cập nhật. | Gọi `__HAL_TIM_CLEAR_FLAG()` trước khi bật ngắt. |
| **Đếm lệch một xung so với dự kiến** | Quên quy tắc $\text{ARR} + 1$. | Đặt Period bằng số xung cần đếm trừ 1. |

> [!TIP] **Ghi nhớ mục 7.8**
> - Chế độ Counter dùng xung ngoài thay cho xung nội. Có hai cách: External Clock Mode 1 (nguồn TI1, TI2, ETRF) và External Clock Mode 2 (nguồn ETR).
> - Bộ lọc số ICxF/ETF chọn bằng giá trị 0x0 đến 0xF, thời gian lọc $t_{\text{filter}} = N / f_{\text{SAMPLING}}$, tối đa khoảng 12 µs ở 84 MHz.
> - Bộ lọc số loại nhiễu cỡ micro giây, không thay thế debounce cho nút nhấn.
> - HAL dùng `HAL_TIM_ConfigClockSource()` và `TIM_ClockConfigTypeDef` để chọn nguồn xung ngoài.
> - Số xung cần đếm bằng $\text{ARR} + 1$.

---

## 7.9 Các ứng dụng điển hình của Timer

Mục này nêu bốn nhóm ứng dụng thường gặp của Timer kèm tham số tính toán.

### 7.9.1 Tạo trễ chính xác
Để tạo khoảng trễ $500\text{ ms}$ bằng TIM6 ($F_{\text{TIMCLK}} = 84\text{ MHz}$): đặt $\text{PSC} = 8399$ (nhịp đếm $10\text{ kHz}$, mỗi tick $0,1\text{ ms}$) và $\text{ARR} = 4999$ ($5.000$ tick ứng với $500\text{ ms}$). Thời gian trễ phụ thuộc vào nguồn dao động của kit, không phụ thuộc vào các lệnh CPU đang chạy.

### 7.9.2 Ngắt chu kỳ (Periodic Interrupt)
Timer phát ngắt định kỳ theo chu kỳ cố định, CPU xử lý tác vụ trong hàm callback `HAL_TIM_PeriodElapsedCallback()` mà không cần kiểm tra thủ công. Ứng dụng tiêu biểu gồm: quét LED 7 đoạn, đọc định kỳ cảm biến qua ADC và quản lý bộ định thời phần mềm (Software Timer).

### 7.9.3 Đo khoảng thời gian (Stopwatch)
Timer đếm theo xung nhịp ổn định nên đo được:
- Thời gian thực thi một thuật toán tính toán.
- Chu kỳ và tần số của tín hiệu ngõ vào.
- Thời gian nhấn giữ nút bấm điều khiển.
- Thời gian phản hồi thực tế của hệ thống (WCET — Worst Case Execution Time).

### 7.9.4 Chia việc bằng nhiều Timer (Time Base đa tác vụ)
Khi chưa dùng hệ điều hành thời gian thực (RTOS), có thể phân công nhiều Timer với chu kỳ ngắt khác nhau. Ví dụ: TIM6 ngắt mỗi $1\text{ ms}$ để quét LED/phím, TIM7 ngắt mỗi $10\text{ ms}$ để đọc cảm biến và TIM2 đo xung cảm biến siêu âm. Cách chia này giúp chương trình chính gọn và dễ bảo trì.

### 7.9.5 Đọc thêm: Timer nâng cao TIM1 và TIM8
Kế thừa toàn bộ kiến trúc của General-Purpose Timer (Hình 7.10), hai bộ **Advanced-Control Timer (TIM1, TIM8)** trên bus APB2 ($168\text{ MHz}$) bổ sung 4 khối phần cứng chuyên dụng cho điều khiển động cơ ba pha và mạch biến đổi công suất (Hình 7.17):

<div align="center">

![Sơ đồ khối phần cứng Advanced-Control Timer TIM1 và TIM8 trích từ RM0090 Rev 21 Figure 86](assets/ch07/fig_07_17_advanced_timer_block.png)

*Hình 7.17 – Sơ đồ khối phần cứng của bộ định thời nâng cao Advanced-Control Timer TIM1/TIM8 (Phỏng theo RM0090 Rev 21, Figure 86 – Advanced-control timer block diagram).*

</div>

1. **Bộ đếm lặp chu kỳ (`TIMx_RCR` – *Repetition Counter Register*, 8-bit):** Phần cứng chỉ sinh sự kiện cập nhật `UEV` và ngắt sau $N + 1$ lần tràn/thiếu liên tiếp (với $N$ nạp vào `RCR`, từ `0` đến `255`), giúp đồng bộ chu kỳ điều khiển dòng FOC mà không gây quá tải ngắt cho CPU.
2. **Kênh ngõ ra đối xứng bù nhau (*Complementary Outputs*):** Ba kênh đầu (`CH1`–`CH3`) cung cấp cặp tín hiệu chính (`TIMx_CHx`) và bù ngược pha (`TIMx_CHxN`) để lái đồng bộ nhánh van trên (High-Side) và van dưới (Low-Side) trong mạch cầu H hoặc nghịch lưu ba pha.
3. **Mạch chèn thời gian chết (*Dead-Time Generator* – `DTG[7:0]` trong `TIMx_BDTR`):** Tự động chèn khoảng trễ an toàn (cỡ nano-giây đến micro-giây) giữa thời điểm khóa van này và mở van đối diện. Cơ chế phần cứng này ngăn dòng ngắn mạch trùng dẫn (*shoot-through*) bảo vệ MOSFET/IGBT.
4. **Mạch ngắt an toàn khẩn cấp (`TIMx_BKIN`) và bit `MOE` (*Main Output Enable*):** Liên kết trực tiếp với chân sự cố `BKIN` và khối bảo vệ xung nhịp CSS. Khi phát hiện quá dòng hoặc lỗi xung nhịp, mạch Break lập tức xóa bit **`MOE = 0`** trong thanh ghi `TIMx_BDTR` và đưa mọi chân PWM về trạng thái an toàn bằng phần cứng, không chờ CPU. **Lưu ý khi sang Chương 08:** muốn xuất xung PWM trên TIM1 hoặc TIM8, bắt buộc phải đặt bit `MOE = 1` trong `TIMx_BDTR` (hàm `HAL_TIM_PWM_Start()` tự động thực hiện thao tác này, còn lập trình Bare-metal phải tự bật).

> [!TIP] **Tóm lại mục 7.9**
> Dùng nhiều Timer độc lập với chu kỳ ngắt khác nhau giúp tổ chức chương trình thành nhiều tác vụ có thời gian xác định ngay cả khi không có RTOS. Với ứng dụng công suất và động cơ ở Chương 08, TIM1/TIM8 bổ sung thêm `RCR`, kênh bù, `DTG`, `BKIN` và bit `MOE`.

---

## 7.10 Tổng kết và lỗi thường gặp

### 7.10.1 Tóm tắt chương
Chương 07 đã hoàn thiện toàn bộ **Vùng A và Vùng B** trên Bản đồ Timer (Hình 7.18), làm nền tảng trực tiếp cho Chương 08 (Vùng C – PWM) và Chương 09 (Vùng D – Input Capture & Output Compare):

<div align="center">

![Bản đồ Timer tổng kết Chương 7 tô vùng A và B đã hoàn thành](assets/ch07/fig_07_summary_roadmap.png)

*Hình 7.18 – Bản đồ Timer tổng kết Chương 7: đã hoàn thành Vùng A (Nguồn xung & PSC) và Vùng B (Time-Base Unit); chuyển tiếp sang Vùng C (Chương 08) và Vùng D (Chương 09) (Phỏng theo RM0090 Rev 21, Figure 134).*

</div>

- **Xung nhịp Timer:** Khi hệ số chia bus APB khác 1, $F_{\text{TIMCLK}} = 2 \times F_{\text{PCLK}}$. Trên STM32F407: Timer trên bus APB1 (TIM2–TIM7, TIM12–TIM14) nhận xung nhịp $84\text{ MHz}$; Timer trên bus APB2 (TIM1, TIM8, TIM9–TIM11) nhận xung nhịp $168\text{ MHz}$.
- **Khối Time-Base Unit (5 khối ①–⑤):** Hệ số chia thực tế là $\text{PSC} + 1$, số bước đếm là $\text{ARR} + 1$. Chu kỳ tràn: $T_{\text{UEV}} = \frac{(\text{PSC} + 1)(\text{ARR} + 1)}{F_{\text{TIMCLK}}}$. Không đặt `ARR = 0` khi chờ cờ `UIF` (bộ đếm bị khóa cứng theo RM0090 Rev 21, Mục 20.4.8).
- **Preload và Shadow:** `PSC` luôn có tầng đệm; `ARR` có tầng đệm khi `ARPE = 1`. Giá trị mới có hiệu lực sau `UEV`; ghi bit `UG` để nạp ngay rồi xóa cờ `UIF`.
- **HAL:** Mọi Timer dùng chung hàm `HAL_TIM_PeriodElapsedCallback()`, bắt buộc kiểm tra `htim->Instance`. `HAL_TIM_Base_Init()` có thể làm `UIF = 1`, cần xóa cờ trước khi gọi `HAL_TIM_Base_Start_IT()`.
- **Counter:** Dùng xung ngoài qua External Clock Mode 1 (`TI1`, `TI2`, `ETRF`) hoặc Mode 2 (`ETR`). Bộ lọc số `ICxF`/`ETF` loại nhiễu cỡ micro giây, không thay thế debounce cho nút nhấn. HAL dùng `HAL_TIM_ConfigClockSource()` với cấu trúc `TIM_ClockConfigTypeDef`.

### 7.10.2 Lỗi thường gặp

| Hiện tượng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| **CNT luôn bằng 0** | Chưa cấp xung nhịp `RCC->APBxENR` hoặc chưa bật `CEN`. | Bật xung nhịp và gọi `HAL_TIM_Base_Start()` hoặc ghi `CEN = 1`. |
| **Hàm trễ treo vĩnh viễn khi `ARR = 0` (ví dụ `Delay_us(1)`)** | Theo RM0090 Rev 21 (Mục 20.4.8), phần cứng khóa bộ đếm khi `TIMx_ARR = 0` nên cờ `UIF` không bao giờ bật. | Chặn giá trị nhỏ nhất `us = 2` (`ARR >= 1`) hoặc dùng cách đọc `CNT` liên tục (mục 7.7.1). |
| **Tần số ngắt sai lệch gấp 2 lần** | Dùng `F_PCLK` thay cho `2 × F_PCLK` khi tính `PSC`, `ARR`. | Dùng `84 MHz` cho Timer APB1 và `168 MHz` cho Timer APB2. |
| **Chu kỳ lệch 1 tick** | Quên trừ 1 khi gán `Prescaler`, `Period`. | `Prescaler = hệ số chia - 1`, `Period = số bước đếm - 1`. |
| **Callback chạy ngay khi gọi `Start_IT`** | Cờ `UIF` đã bằng 1 do `HAL_TIM_Base_Init()`. | Gọi `__HAL_TIM_CLEAR_FLAG(&htimx, TIM_FLAG_UPDATE)` trước `HAL_TIM_Base_Start_IT()`. |
| **Không vào Callback** | Chưa bật ngắt NVIC hoặc gọi `HAL_TIM_Base_Start()` thay cho `HAL_TIM_Base_Start_IT()`. | Bật ngắt trong NVIC và gọi đúng hàm `Start_IT`. |
| **Biến đếm trong Callback sai** | Biến cục bộ không có `static`, hoặc biến toàn cục thiếu `volatile`. | Dùng `static` hoặc `volatile`. |
| **Hàm trễ bằng thanh ghi sai ở lần gọi đầu** | `PSC` hoặc `ARR` chưa nạp sang Shadow (chưa ghi `UG`). | Ghi `UG` sau khi đặt `PSC`; đặt `ARPE = 0` nếu cần `ARR` có hiệu lực ngay. |
| **Xung ngoài không vào bộ đếm** | Chưa đặt chân ở chế độ Alternate Function, sai mã AF hoặc thiếu `CC1S = 01b`. | Tra bảng Alternate function mapping trong Datasheet; kiểm chứng theo mục 7.8.7 và bài Q7.6. |

> Bảng gỡ rối đầy đủ nằm ở Phụ lục C (mục C.5 – Bảng C.4).

---

## 7.11 Câu hỏi và bài tập ôn tập
*Đáp án và gợi ý nằm ở Phụ lục B (mục B.7).*

### A. Câu hỏi trắc nghiệm (nhận biết và hiểu)

**Câu 1.** Trên STM32F407 với SYSCLK = 168 MHz, APB1 Prescaler = /4, xung nhịp cấp cho TIM6 ($F_{\text{TIMCLK}}$) là bao nhiêu?
- A. 42 MHz
- B. 84 MHz
- C. 168 MHz
- D. 21 MHz

**Câu 2.** Bộ định thời nào sau đây có thanh ghi đếm 32-bit?
- A. TIM1 và TIM8
- B. TIM3 và TIM4
- C. TIM2 và TIM5
- D. TIM6 và TIM7

**Câu 3.** Nếu nạp `TIM6->PSC = 8399` và `TIM6->ARR = 9999` với $F_{\text{TIMCLK}} = 84\text{ MHz}$, chu kỳ tràn $T_{\text{UEV}}$ là:
- A. 0,5 s
- B. 1,0 s
- C. 2,0 s
- D. 0,1 s

**Câu 4.** Điểm khác nhau giữa Basic Timer (TIM6/TIM7) và General-Purpose Timer là gì?
- A. Basic Timer chỉ đếm xuống
- B. Basic Timer không có chân I/O ra ngoài chip
- C. Basic Timer nằm trên bus APB2
- D. Basic Timer có độ phân giải 32-bit

**Câu 5.** Khi bit `ARPE = 1` trong `TIMx_CR1`, giá trị mới ghi vào `TIMx_ARR` có hiệu lực khi nào?
- A. Ngay ở chu kỳ xung nhịp kế tiếp
- B. Khi xảy ra sự kiện cập nhật (Update Event - UEV) kế tiếp
- C. Khi tắt bit CEN
- D. Sau khi vi điều khiển Reset

**Câu 6.** Câu lệnh nào xóa đúng cờ UIF trong `TIM6->SR` bằng thanh ghi CMSIS?
- A. `TIM6->SR = (1U << 0);`
- B. `TIM6->SR &= ~TIM_SR_UIF;`
- C. `TIM6->SR |= TIM_SR_UIF;`
- D. `TIM6->SR = 0xFF;`

**Câu 7.** Sau khi gọi `HAL_TIM_Base_Init()`, cờ UIF có thể đã bằng 1. Nếu gọi ngay `HAL_TIM_Base_Start_IT()` mà không xóa cờ, điều gì xảy ra?
- A. Timer không chạy
- B. Hàm Callback được gọi ngay một lần
- C. Timer chạy nhanh gấp đôi
- D. Chương trình bị Reset

**Câu 8.** Để Timer đếm theo External Clock Mode 1, trường `SMS[2:0]` trong `TIMx_SMCR` nhận giá trị nào?
- A. 100b
- B. 101b
- C. 110b
- D. 111b

**Câu 9.** Trường `ClockDivision` (bit CKD) trong `TIM_Base_InitTypeDef` có tác dụng gì?
- A. Chia tần xung đếm CNT
- B. Chia tần $f_{\text{DTS}}$ dùng cho bộ lọc số ngõ vào và dead-time
- C. Chia tần bus APB
- D. Chia tần của thanh ghi PSC

**Câu 10.** Giá trị mới ghi vào thanh ghi `TIMx_PSC` có hiệu lực khi nào?
- A. Ngay lập tức
- B. Khi xảy ra sự kiện cập nhật (UEV) kế tiếp
- C. Khi bit CEN = 0
- D. Khi gọi `HAL_TIM_Base_Stop()`

**Câu 11.** Bộ lọc số ngõ vào của Timer có loại bỏ được hiện tượng dội tiếp điểm của nút nhấn cơ khí không?
- A. Có, vì thời gian lọc tối đa tới vài chục ms
- B. Không, vì thời gian lọc tối đa chỉ cỡ micro giây
- C. Chỉ khi chọn `ICxF = 0000b`
- D. Chỉ khi dùng nguồn ETR

---

### B. Bài tập tính toán và phân tích (áp dụng)

**Bài 1.** Với thạch anh ngoài HSE 8 MHz nhân lên SYSCLK = 168 MHz:
1. Tính $PSC$ và $ARR$ để TIM7 tạo ngắt định kỳ mỗi $50\text{ ms}$.
2. Tính $PSC$ và $ARR$ cho TIM9 (bus APB2) để đạt chu kỳ cập nhật $10\ \mu\text{s}$, nhận xét khả năng dùng ngắt ở chu kỳ này (số chu kỳ CPU giữa hai ngắt tại $168\text{ MHz}$); sau đó tính lại bộ thông số cho chu kỳ ngắt thực tế $100\ \mu\text{s}$.

**Bài 2.** Phân tích ưu và nhược điểm của Timer 32-bit (TIM2 hoặc TIM5) so với Timer 16-bit khi đếm xung từ cảm biến lưu lượng nước chạy liên tục nhiều ngày.

**Bài 3.** Giải thích vì sao trong hàm `delay_us(uint16_t t_us)` ở mục 7.7.1, giá trị `t_us` không được vượt quá $ARR$. Nếu truyền giá trị lớn hơn $ARR$ thì điều gì xảy ra?

**Bài 4.** Dùng TIM3 (bus APB1, $F_{\text{TIMCLK}} = 84\text{ MHz}$) tạo ngắt chu kỳ $2\text{ s}$. Tìm $PSC$ và $ARR$ (TIM3 là Timer 16-bit).

**Bài 5.** Timer có $F_{\text{CK-INT}} = 84\text{ MHz}$, `CKD = 01b` (chia 2), `ICxF = 1011b`. Tính thời gian lọc $t_{\text{filter}}$ (dùng bảng 7.3). Xung vào rộng $2\text{ }\mu\text{s}$ có được công nhận không?

**Bài 6.** Cảm biến phát xung tần số $30\text{ MHz}$ vào chân ETR của TIM2 ($F_{\text{TIMxCLK}} = 84\text{ MHz}$). Có thể đếm trực tiếp không? Nếu không, chọn hệ số ETPS và nêu cách tính số xung thực.

---

### C. Bài tập lập trình thực hành (vận dụng)

**Bài C1.** Viết chương trình dùng thanh ghi CMSIS, TIM6 tạo hàm `Delay_ms(uint16_t ms)`. Trong `main()`, dùng hàm này để nhấp nháy luân phiên LED D1 (PA6) và LED D3 (PA7), bật 500 ms, tắt 500 ms (LED sáng khi mức thấp).

**Bài C2.** Dùng HAL và STM32CubeMX:
1. Cấu hình TIM2 ngắt chu kỳ $200\text{ ms}$ và TIM3 ngắt chu kỳ $1000\text{ ms}$.
2. Trong hàm `HAL_TIM_PeriodElapsedCallback()`, phân luồng để TIM2 đảo LED D1 (PA6) và TIM3 đảo LED D3 (PA7).

**Bài C3.** Cấu hình TIM2 ở External Clock Mode 1, nguồn TI1FP1, nhận xung từ chân PA0. Đặt $ARR = 4$ và `IC1F = 1111b`. Khi đủ 5 xung, ngắt tràn đảo LED D1 (PA6). Dùng tín hiệu từ bộ phát xung hoặc nút nhấn có mạch chống dội để kiểm tra (xem mục 7.8.3).

**Bài C4.** Dùng HAL, làm tần số kế đơn giản: TIM2 đếm xung trên PA0 theo External Clock Mode 2 với `ClockFilter = 0x0F` và `Period = 0xFFFFFFFF`. TIM3 tạo ngắt mỗi $1\text{ s}$. Trong Callback của TIM3, đọc `__HAL_TIM_GET_COUNTER(&htim2)` để lấy tần số (Hz), sau đó đặt lại bộ đếm TIM2 về 0.

---

## 7.12 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual Rev 21 (STM32F405/415, STM32F407/417, STM32F427/437, STM32F429/439)*:
   - Chương 7 (*Reset and clock control – RCC*): Mục 7.2 (Figure 16 – Clock tree), quy tắc nhân đôi xung nhịp Timer.
   - Chương 12 (*Interrupts and events*): Table 62 (Vector table – Position 54: `TIM6_DAC`).
   - Chương 17 (*Advanced-control timers TIM1 and TIM8*): Figure 86, Mục 17.4 (`TIMx_CR1`, `TIMx_PSC`, `TIMx_ARR`, `TIMx_BDTR`).
   - Chương 18 (*General-purpose timers TIM2 to TIM5*): Figure 134, Mục 18.3.2 (Center-aligned mode), Mục 18.3.3 (Figure 155, Figure 157), Mục 18.4.
   - Chương 19 (*General-purpose timers TIM9 to TIM14*): Figure 180, Figure 181, Mục 19.4–19.5.
   - Chương 20 (*Basic timers TIM6 and TIM7*): Figure 203, Mục 20.4.1 (`TIMx_CR1`), 20.4.7 (`TIMx_PSC`), 20.4.8 (`TIMx_ARR`, ghi chú `ARR = 0`), 20.4.9 (Table 103).
2. STMicroelectronics, *Datasheet STM32F407xx*:
   - Bảng *Alternate function mapping* (`TIMx_CHx`, `TIMx_ETR` trên các chân GPIO).
   - Bảng *Characteristics of TIMx* (thông số $f_{\text{EXT}}$).
3. STMicroelectronics, *UM1725: Description of STM32F4 HAL and Low-layer drivers* (TIM Firmware driver).
4. Sơ đồ nguyên lý kit F4VE (STM32F407VET6):
   - LED D1 (`PA6`), LED D3 (`PA7`), tích cực mức thấp (Active-Low).
   - Nút nhấn `WK_UP` (`PA0`), tích cực mức cao (Active-High), nối được với `TIM2_CH1` / `TIM2_ETR`; chân `PC6` (AF2) dùng cho `TIM3_CH1`.

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem [Lab 07A: Định thời Timer tạo ngắt chu kỳ 1s Bare-metal và HAL](../Thuc_Hanh/Lab_07A_Dinh_Thoi_Timer_Tao_Ngat_Chu_Ky_1s_Bare_Metal_Va_HAL.md) để thực hành tính toán bộ chia PSC/ARR, tạo ngắt chu kỳ chính xác 1s và điều khiển LED Onboard.
> - Xem [Lab 07B: Đếm sự kiện ngoài Counter Event dung Timer](../Thuc_Hanh/Lab_07B_Dem_Su_Kien_Ngoai_Counter_Event_Dung_Timer.md) để cấu hình Timer ở chế độ External Clock đếm sự kiện phần cứng từ nút bấm.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 8: Điều chế độ rộng xung (PWM) và Ứng dụng →](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md)

Thẻ liên kết chủ đề: `#stm32f4` `#arm_cortex_m4` `#giao_trinh` `#chuong_07` `#timer` `#counter` `#time_base` `#hal` `#bare_metal`.
