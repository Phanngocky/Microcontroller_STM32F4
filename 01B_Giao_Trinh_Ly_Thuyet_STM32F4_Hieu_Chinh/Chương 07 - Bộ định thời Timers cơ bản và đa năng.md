> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 06 - Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI|← Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 08 - Điều chế độ rộng xung PWM và Ứng dụng|Chương 8: Output Compare và Điều chế độ rộng xung (PWM) →]]

---

# Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này trang bị năng lực thiết kế và điều khiển bộ định thời phần cứng (**Timer**) trên **STM32F407VET6** theo lộ trình **Bản đồ Timer (Vùng A & B) → Basic Timer mẫu (`TIM6`) → mở rộng sang General-Purpose Timer (`TIM2–TIM5`) và đọc thêm Advanced Timer (`TIM1`, `TIM8`)**. Trọng tâm gồm quy tắc cấp xung nhịp `TIMCLK` từ bus APB, khối cơ sở thời gian **Time-Base Unit** (`CK_PSC`, `CK_CNT`, `PSC`, `CNT`, `ARR`, tầng đệm Shadow, `ARPE`, `UEV/UIF/UIE`), lập trình Polling & Interrupt mức thanh ghi CMSIS (`my_tim.h/.c`), lập trình STM32Cube HAL, chế độ đếm sự kiện ngoài (**External Event Counter**), bộ lọc số ngõ vào và 7 bài khảo sát Debugger (`Q7.1–Q7.7`) trên Kit F4VE.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, sinh viên có thể:
> 1. Phân biệt rõ Delay bằng vòng lặp phần mềm, `SysTick` và **Timer ngoại vi**; phân loại 3 nhóm Timer trên STM32F407VET6 và định vị đúng **Vùng A, B** trên Bản đồ Timer.
> 2. Xác định chính xác tần số xung nhịp Timer (`TIMCLK`) theo cấu hình RCC thực tế (`APB Prescaler`) và tính đúng `PSC`, `ARR` cho yêu cầu thời gian hoặc tần số cập nhật `UEV`.
> 3. Phân biệt `UEV`, `UIF`, `UIE` và yêu cầu ngắt `NVIC`; giải thích cơ chế Preload/Shadow của `PSC` và `ARR` (`ARPE = 0` và `ARPE = 1`) và kiểm chứng trực tiếp bằng Debugger (`Q7.1–Q7.7`).
> 4. Lập trình tạo khoảng trễ Polling và ngắt chu kỳ bằng `TIM6` theo cả hai cách **Bare-metal/CMSIS** (`my_tim.h/.c`) và **STM32Cube HAL**, hiểu rõ giới hạn của `ARR = 0`, `UIF` 1 bit và `t_us <= ARR`.
> 5. Cấu hình `TIM2` ở chế độ **External Event Counter** (Mode 1 và Mode 2) bằng thanh ghi và HAL, hiểu vai trò của `PSC` và bộ lọc số ngõ vào, biết kiểm chứng số xung và tách biệt chu kỳ ngắt với chu kỳ tín hiệu GPIO.

> [!NOTE] **Kiến thức kế thừa**
> - **Chương 2:** Hệ thống xung nhịp RCC, `HCLK`, `PCLK1`, `PCLK2` và cách kiểm tra `RCC->CFGR`.
> - **Chương 3:** Con trỏ cấu trúc CMSIS, từ khóa `volatile`, thao tác bit và tổ chức module `.h/.c`.
> - **Chương 4:** Cấu hình GPIO ngõ ra Push-Pull (`PA6 = LED1`, `PA7 = LED2` Active-Low trên Kit F4VE) và chế độ Alternate Function (`AF`).
> - **Chương 5 & 6:** `SysTick`, tư duy Non-Blocking, NVIC, ưu tiên ngắt và mô hình **`ISR → Event → main()`**.

---

> [!NOTE] **Kiến thức tiên quyết và liên kết chương (Buổi 09–10):**
> - **Kế thừa từ Chương 02–06:** Quy tắc nhân đôi xung nhịp Timer `TIMCLK` trên APB1 (`84 MHz`) và APB2 (`168 MHz`) từ Chương 02; thao tác thanh ghi CMSIS từ Chương 03; phân biệt SysTick với Timer ngoại vi từ Chương 05; cơ chế ngắt NVIC từ Chương 06.
> - **Vai trò trong cụm Timer (Chương 07–09):** Chương 07 xây dựng nền tảng **Time-Base** (`TIMCLK`, `PSC`, `f_CNT`, `CNT`, `ARR`, `UEV`, `UIF`, `UIE`, Preload) và đếm sự kiện ngoài đủ sâu để Chương 08–09 chỉ vận dụng mà không giảng lại từ đầu.

## 7.1 Giới thiệu chung về hệ thống Timers trên vi điều khiển STM32F407

Sau Chương 5 (`SysTick`) và Chương 6 (`NVIC/EXTI`), sinh viên đã nắm được cách tạo nhịp phần mềm và cách CPU phản ứng với sự kiện ngoài. Chương 7 phát triển năng lực tiếp theo: **sử dụng một bộ đếm phần cứng độc lập với vòng lặp phần mềm** để tạo khoảng thời gian, đếm xung sự kiện và phát sinh sự kiện định kỳ. **Timer không đơn thuần là bộ tạo Delay** — nó là khối phần cứng đếm xung và phát sinh sự kiện/tín hiệu theo điều kiện cấu hình. Bảng 7.1 phân biệt rõ ba khái niệm nền tảng:

| Khái niệm | Bản chất phần cứng / phần mềm | Ví dụ điển hình |
| :--- | :--- | :--- |
| **Delay bằng vòng lặp** | CPU tự chạy lệnh `for` / `while` để tiêu tốn thời gian (phụ thuộc tối ưu biên dịch và ngắt) | Vòng lặp `for (volatile uint32_t i = 0; i < N; i++)` |
| **`SysTick`** | Bộ định thời 24-bit tích hợp trong lõi Cortex-M4, thường dùng tạo nhịp thời gian hệ thống | Tạo tick `1 ms` nuôi `HAL_GetTick()`, Soft Timer |
| **Timer ngoại vi (`TIMx`)** | Bộ đếm phần cứng độc lập trên bus APB, tạo sự kiện, ngắt, đếm xung ngoài hoặc xuất tín hiệu | `TIM6` tạo ngắt `1 s`; `TIM2` đếm xung cảm biến ngoài |

*Bảng 7.1 – Phân biệt vòng lặp trễ phần mềm, bộ định thời lõi `SysTick` và Timer ngoại vi.*

Để học xuyên suốt hệ thống Timer qua ba chương (**Chương 7, Chương 8, Chương 9**) mà không bị quá tải, kiến trúc của một Timer đa năng được chia thành **4 vùng chức năng A, B, C, D** trên **Bản đồ Timer** (Hình 7.1 và Bảng 7.2). Chương 7 tập trung vào **Vùng A và Vùng B**; Chương 8 (PWM) và Chương 9 (Input Capture/Output Compare) mở rộng sang **Vùng C** và **Vùng D** trên cùng phần cứng này:

<div align="center">

![Bản đồ tổng thể hệ thống Timer đa năng chia 4 vùng A, B, C, D](../images/ch07/fig_07_0_timer_roadmap.png)

*Hình 7.1 – Bản đồ tổng thể hệ thống Timer đa năng chia 4 vùng A–B–C–D. Chương 7 học Vùng A và B; Vùng C học ở Chương 8, Vùng D học ở Chương 9 (Phỏng theo RM0090 Rev 21, Figure 134 – General-purpose timer block diagram).*

</div>

| Vùng trên Hình 7.1 | Thành phần phần cứng trọng tâm | Phạm vi học |
| :---: | :--- | :---: |
| **Vùng A** | Nguồn xung và bộ chia: xung nội `CK_INT`, nguồn ngoài (`TIx`, `ETR`, `ITRx`), bộ chia `PSC` | **Chương 7** |
| **Vùng B** | Khối cơ sở thời gian: bộ đếm `CNT`, thanh ghi nạp lại `ARR`, sự kiện cập nhật `UEV`, cờ `UIF`, ngắt | **Chương 7** |
| **Vùng C** | Nhánh ngõ ra Capture/Compare: thanh ghi `CCRx`, bộ so sánh, `OCxM`, chân ngõ ra, PWM | Chương 8 |
| **Vùng D** | Nhánh ngõ vào Capture/Compare: bộ lọc `ICxF`, phát hiện cạnh, chốt `CNT` vào `CCRx`, Encoder | Chương 9 |

*Bảng 7.2 – Phân chia 4 vùng chức năng trên Bản đồ Timer xuyên suốt Chương 7, Chương 8 và Chương 9.*

### 7.1.1 Phân bổ tài nguyên 14 bộ Timers độc lập

Vi điều khiển **STM32F407VET6** tích hợp **14 bộ Timer** độc lập (`TIM1` đến `TIM14`), nối trên hai bus APB1 và APB2. Thay vì học thuộc toàn bộ thông số của cả 14 bộ, sinh viên cần nắm cách phân 3 nhóm chức năng để chọn đúng Timer cho từng bài toán (Bảng 7.3):

| Nhóm Timer | Các Timer thuộc nhóm | Đặc điểm phần cứng cốt lõi | Vai trò trong học phần |
| :--- | :--- | :--- | :--- |
| **Basic** | `TIM6`, `TIM7` | Bộ đếm cơ sở 16-bit, không có kênh Capture/Compare ra chân GPIO; có thể tạo `UEV` và tín hiệu kích `TRGO` | **Trọng tâm Chương 7:** học sâu `PSC`, `CNT`, `ARR`, `UEV`, `UIF` |
| **General-Purpose** | `TIM2–TIM5`, `TIM9–TIM14` | Kế thừa khối Time-Base và bổ sung `1–4` kênh Capture/Compare cùng ngõ vào xung ngoài | Học External Counter (Ch. 7), PWM (Ch. 8), Input Capture (Ch. 9) |
| **Advanced-Control** | `TIM1`, `TIM8` | Kế thừa General-Purpose, bổ sung kênh bù đối xứng, Dead-time, Break, `MOE`, `RCR` | **Đọc thêm** ở Ch. 7; liên hệ điều khiển công suất ở Ch. 8 |

*Bảng 7.3 – Phân nhóm 14 bộ Timer trên STM32F407VET6 và phạm vi học tập.*

Lưu ý: Không nên xem **Basic Timer (`TIM6`, `TIM7`)** là loại Timer *"chỉ dùng để tạo Delay"*. Ngoài việc tạo khoảng trễ và ngắt định kỳ, `TIM6/TIM7` còn tạo sự kiện cập nhật `UEV` và tín hiệu đồng bộ `TRGO` để kích hoạt các ngoại vi khác (ví dụ kích hoạt chuyển đổi ở học phần ghép nối ngoại vi).

### 7.1.2 Xung nhịp của Timer (`TIMCLK`) và quy tắc theo hệ số chia APB

Xác định sai tần số xung nhịp cấp cho Timer (`TIMCLK`) là nguyên nhân phổ biến nhất khiến mọi phép tính `PSC`, `ARR` phía sau bị sai lệch gấp đôi. Timer nhận xung nhịp từ khối RCC theo **quy tắc lựa chọn xung nhịp Timer trên bus APB** (RM0090 Rev 21, Chapter 7, Figure 16 – Clock tree):
- **Khi hệ số chia bus APB bằng `1` (`APB Prescaler = /1`):** Timer nhận đúng tần số bus APB (`TIMCLK = PCLK`).
- **Khi hệ số chia bus APB khác `1` (`APB Prescaler = /2, /4, /8, /16`):** RCC cấp cho Timer tần số gấp đôi bus APB (`TIMCLK = 2 × PCLK`).

Không nên hiểu cơ chế này như một bộ nhân đôi luôn hoạt động trong mọi cấu hình, mà là **quy tắc chọn nhánh xung của RCC phụ thuộc vào hệ số chia APB**. Đường đi xung nhịp ở cấu hình chuẩn của giáo trình (`HSE = 8 MHz`, `SYSCLK = HCLK = 168 MHz`, `APB1 Prescaler = /4`, `APB2 Prescaler = /2`) được minh họa trên Hình 7.2:

<div align="center">

![Sơ đồ đường đi xung nhịp và quy tắc cấp TIMCLK cho hệ thống Timers STM32F407](../images/ch07/fig_07_1_clock_doubler_tree.png)

*Hình 7.2 – Đường đi xung nhịp và quy tắc cấp `TIMCLK` cho hệ thống Timers trên STM32F407 ở cấu hình chuẩn `HCLK = 168 MHz` (Phỏng theo RM0090 Rev 21, Chapter 7, Figure 16 – Clock tree).*

</div>

Với cấu hình chuẩn của giáo trình (`SYSCLK = HCLK = 168 MHz`):
- **Nhóm Timer trên bus APB1 (`TIM2–TIM7`, `TIM12–TIM14`):** `APB1 Prescaler = /4` (`≠ 1`) → `PCLK1 = 168 / 4 = 42 MHz` →

$$
\text{TIMCLK}_{\text{APB1}} = 2 \times \text{PCLK1} = 2 \times 42\text{ MHz} = 84\text{ MHz}
$$

- **Nhóm Timer trên bus APB2 (`TIM1`, `TIM8`, `TIM9–TIM11`):** `APB2 Prescaler = /2` (`≠ 1`) → `PCLK2 = 168 / 2 = 84 MHz` →

$$
\text{TIMCLK}_{\text{APB2}} = 2 \times \text{PCLK2} = 2 \times 84\text{ MHz} = 168\text{ MHz}
$$

Để thấy rõ sự phụ thuộc vào hệ số chia APB, Bảng 7.4 minh họa quy tắc trên với một bus giả định có `HCLK = 84 MHz`:

| Hệ số chia APB (`APB Prescaler`) | Tần số bus `PCLK` (với `HCLK = 84 MHz`) | Quy tắc RCC áp dụng | Tần số cấp cho Timer (`TIMCLK`) |
| :-: | :-: | :--- | :-: |
| `/1` | `84 MHz` | Prescaler `= 1` → `TIMCLK = PCLK` | **`84 MHz`** |
| `/2` | `42 MHz` | Prescaler `> 1` → `TIMCLK = 2 × PCLK` | **`84 MHz`** |
| `/4` | `21 MHz` | Prescaler `> 1` → `TIMCLK = 2 × PCLK` | **`42 MHz`** |

*Bảng 7.4 – Minh họa quy tắc xác định `TIMCLK` theo hệ số chia APB trên một bus có `HCLK = 84 MHz` (giá trị chỉ để minh họa quy tắc, không cố định cho mọi cấu hình).*

> [!WARNING] **Không mặc định `TIMCLK` luôn bằng `84 MHz` hoặc `168 MHz`:**
> Quy tắc nhân đôi trên áp dụng cho cấu hình hệ số chia APB tương ứng trên **STM32F407**, **không phải quy tắc phổ quát cho mọi dòng STM32 hay mọi cấu hình clock**. Các giá trị `84 MHz` (APB1) và `168 MHz` (APB2) chỉ đúng khi hệ thống đã cấu hình PLL lên `168 MHz` với `PPRE1 = /4` và `PPRE2 = /2`. Nếu dự án đang chạy `HSI = 16 MHz` mặc định sau Reset hoặc dùng cấu hình clock khác, `TIMCLK` sẽ khác hoàn toàn. Trước khi tính `PSC`/`ARR`, sinh viên **bắt buộc kiểm tra `RCC->CFGR`**, giao diện *Clock Configuration* trên CubeMX hoặc hàm `HAL_RCC_GetPCLK1Freq()` / `HAL_RCC_GetPCLK2Freq()`.

### 7.1.3 Độ rộng thanh ghi đếm (`CNT`) và thanh ghi nạp lại (`ARR`)

Cần tách biệt hai thông số thường đi đôi với nhau: **độ rộng thanh ghi đếm (`TIMx_CNT`)** và **độ rộng thanh ghi nạp lại (`TIMx_ARR`)**:
- **Nhóm 16-bit (`TIM1`, `TIM3`, `TIM4`, `TIM6–TIM14`):** Cả `CNT` và `ARR` rộng `16-bit`, biểu diễn từ `0` đến `65 535` (`0xFFFF`).
- **Nhóm 32-bit (`TIM2`, `TIM5`):** Cả `CNT` và `ARR` rộng `32-bit`, biểu diễn từ `0` đến `4 294 967 295` (`0xFFFF FFFF`).

So sánh trực tiếp chu kỳ quay vòng tối đa khi chạy không chia tần (`PSC = 0`) tại `TIMCLK = 84 MHz`:
- **Timer 16-bit (`PSC = 0`, `ARR = 65 535`):** `T = 65 536 / 84 000 000 ≈ 780,2 µs`.
- **Timer 32-bit (`PSC = 0`, `ARR = 0xFFFFFFFF`):** `T = 2³² / 84 000 000 ≈ 51,13 s` *(lưu ý: `51,13 s` là thời gian quay vòng ở cấu hình `PSC = 0` và `ARR` tối đa, không phải thời gian tràn của mọi cấu hình `TIM2`/`TIM5`)*. Khi đặt `PSC = 8399` (`f_CNT = 10 kHz`), chu kỳ cực đại lên tới ≈ `4,97` ngày mà không cần đếm tràn bằng phần mềm.

### 7.1.4 Phân loại kênh và chân I/O vật lý

Số lượng kênh Capture/Compare quyết định khả năng ghép nối chân GPIO ở chế độ Alternate Function (không đồng nhất rằng mọi Timer cùng số kênh có toàn bộ tính năng giống hệt nhau — luôn tra Datasheet của đúng biến thể **STM32F407VET6**):
- **4 kênh (`TIM1`, `TIM2`, `TIM3`, `TIM4`, `TIM5`, `TIM8`):** Có `CH1`–`CH4` cho Output Compare, PWM, Input Capture, đếm xung ngoài (riêng `TIM1`/`TIM8` có thêm 3 kênh bù `CH1N`–`CH3N`).
- **2 kênh (`TIM9`, `TIM12`):** Có `CH1`, `CH2` hỗ trợ PWM và Input Capture.
- **1 kênh (`TIM10`, `TIM11`, `TIM13`, `TIM14`):** Có 1 kênh `CH1` cho đo hoặc tạo xung đơn kênh.
- **Không có kênh I/O (`TIM6`, `TIM7`):** Không đưa chân ra ngoài chip; tập trung cho Time-Base nội bộ và tín hiệu `TRGO`.

**Lưu ý ánh xạ chân trên Kit F4VE (STM32F407VET6):** Một chân vật lý có thể đảm nhiệm nhiều chức năng Timer khác nhau tùy mã Alternate Function. Ví dụ chân **`PA0`** (gắn nút `WK_UP`) có thể làm `TIM2_CH1` hoặc `TIM2_ETR` khi chọn **`AF1`**, hoặc `TIM5_CH1` khi chọn **`AF2`**; chân `PA6`/`PA7` đã nối sẵn LED D1/D3 nên khi cần kênh `TIM3_CH1` trên Kit F4VE ta ưu tiên **`PC6` (`AF2`)**. Không bao giờ chỉ nhìn tên chân mà kết luận chức năng khi chưa kiểm tra `MODER` và `AFR`.

---

## 7.2 Phân cấp cấu trúc phần cứng hệ thống Timers

Theo nguyên tắc sư phạm từ đơn giản đến mở rộng, mục này lấy **Basic Timer (`TIM6`, `TIM7`)** làm mẫu cốt lõi để phân tích đầy đủ 5 khối phần cứng, còn General-Purpose và Advanced-Control Timer được giới thiệu ngắn gọn ở mức kiến trúc (phân tích sâu kênh Capture/Compare và công suất sẽ học ở Chương 8 và Chương 9).

### 7.2.1 Khối định thời cơ bản (`Basic Timers: TIM6, TIM7`) — Trọng tâm

Trước hết cần phân biệt hai thuật ngữ dùng xuyên suốt phần còn lại của chương: **Timer** là bộ đếm nhận xung nhịp từ **nguồn clock nội** để đo thời gian; **Counter** là bộ đếm nhận **xung sự kiện từ bên ngoài** để đếm số lần xuất hiện sự kiện. Cả hai dùng chung mạch đếm phần cứng, chỉ khác nhau ở nguồn xung đưa vào bộ đếm.

Hai bộ `TIM6` và `TIM7` nằm trên bus APB1, có cấu trúc tinh gọn nhất gồm lõi Time-Base 16-bit đếm lên và ngõ ra đồng bộ `TRGO` (Hình 7.3). *Trong phạm vi học phần cơ sở, sinh viên chỉ cần nhận biết `TRGO` dùng để kích hoạt đồng bộ một số ngoại vi khác; việc ghép nối `TRGO` với DAC/DMA sẽ học ở học phần ghép nối và ứng dụng ngoại vi.*

<div align="center">

![Sơ đồ khối phần cứng Basic Timer TIM6 và TIM7 phỏng theo RM0090 Rev 21 Figure 203](../images/ch07/fig_07_2a_basic_timer_block.png)

*Hình 7.3 – Sơ đồ khối phần cứng của bộ định thời cơ bản Basic Timer `TIM6`/`TIM7` (Phỏng theo RM0090 Rev 21, Chapter 20, Figure 203 – Basic timer block diagram).*

</div>

Để làm trục liên hệ xuyên suốt từ phần cứng sang thanh ghi và thư viện HAL, sơ đồ Basic Timer được phân rã thành **5 khối cốt lõi ①–⑤** theo đúng dòng tín hiệu trên Hình 7.4:

<div align="center">

![Sơ đồ phân rã Basic Timer TIM6/TIM7 thành 5 khối cốt lõi 1 đến 5](../images/ch07/fig_07_2b_basic_timer_5blocks.png)

*Hình 7.4 – Sơ đồ phân rã 5 khối chức năng cốt lõi **①–⑤** của Basic Timer `TIM6`/`TIM7` theo đúng dòng tín hiệu (Phỏng theo RM0090 Rev 21, Figure 203).*

</div>

Dòng tín hiệu đi tuần tự qua 5 khối trên Hình 7.4:
1. **Khối ① – Nguồn xung nhịp Timer (`CK_INT`):** Cấp từ bus APB1 qua quy tắc RCC (`TIMCLK = 84 MHz` ở cấu hình chuẩn `168 MHz`) khi bật `RCC->APB1ENR.TIM6EN`.
2. **Khối ② – Bộ chia tần số Prescaler (`TIMx_PSC`):** Chia tần xung đầu vào `CK_PSC` theo hệ số nguyên `(PSC + 1)` từ `1` đến `65 536` để tạo xung đếm `CK_CNT`.
3. **Khối ③ – Bộ đếm Counter (`TIMx_CNT`):** Thanh ghi đếm lên 16-bit, tăng `1` đơn vị mỗi xung `CK_CNT` khi bit `TIMx_CR1.CEN = 1`.
4. **Khối ④ – Thanh ghi giới hạn tự nạp lại (`TIMx_ARR`) và bộ so sánh:** Lưu mốc tràn quy định chu kỳ đếm; liên tục so sánh `CNT` với giá trị hoạt động của `ARR` (chịu điều khiển đệm Preload bởi bit `ARPE`).
5. **Khối ⑤ – Sự kiện cập nhật (`UEV`), cờ trạng thái (`UIF`) và đường ngắt NVIC:** Khi `CNT` đạt điều kiện tràn (hoặc phần mềm ghi `TIMx_EGR.UG`), khối tạo `UEV`, đặt `TIMx_SR.UIF = 1`, và gửi yêu cầu ngắt sang NVIC nếu `TIMx_DIER.UIE = 1`.

### 7.2.2 Khối định thời đa năng (`General-Purpose Timers: TIM2–TIM5, TIM9–TIM14`)

Ở mức Chương 7, sinh viên chỉ cần nắm ba đặc trưng cốt lõi của General-Purpose Timer:
1. **Kế thừa trọn vẹn khối Time-Base (`PSC`, `CNT`, `ARR`, `UEV`, `UIF`)** của Basic Timer (riêng `TIM2`, `TIM5` có `CNT`/`ARR` 32-bit; `TIM2–TIM5` hỗ trợ thêm đếm xuống và đối xứng tâm).
2. **Bổ sung `1` đến `4` kênh Capture/Compare** để tương tác tín hiệu với chân GPIO (chi tiết thanh ghi `CCMR`, `CCER`, `CCR` sẽ phân tích sâu ở Chương 8 – PWM và Chương 9 – Input Capture/Output Compare).
3. **Có khả năng nhận xung từ nguồn ngoài (`TI1`, `TI2`, `ETR`)** để hoạt động như bộ đếm sự kiện **External Event Counter** (Mục 7.8).

### 7.2.3 Timer nâng cao (`Advanced-Control Timers: TIM1, TIM8`) *(Giới thiệu – Đọc thêm)*

Hai bộ `TIM1` và `TIM8` (bus APB2) kế thừa General-Purpose Timer và bổ sung các mạch chuyên dụng cho điều khiển động cơ và mạch công suất: kênh ngõ ra bù đối xứng (`CH1N`–`CH3N`), mạch chèn thời gian chết (`Dead-time`), ngõ vào ngắt sự cố (`Break`), bit cho phép ngõ ra chính (`MOE`) và bộ đếm lặp (`RCR`). *Trong Chương 7, nội dung này chỉ ở mức nhận biết kiến trúc (xem thêm Mục 7.9.5); không yêu cầu tính Dead-time hay cấu hình Break ở bài tập bắt buộc.*

### 7.2.4 Bảng tra cứu 14 bộ Timers trên STM32F407VET6

Bảng 7.5 dùng để **tra cứu khi chọn tài nguyên** (không yêu cầu học thuộc cả 14 bộ). Các cột đánh dấu **`*`** là thông số cốt lõi cần biết tra cứu ngay ở Chương 7; các cột còn lại phục vụ Chương 8, 9 và đọc thêm:

| Tên Timer `*` | Phân cấp `*` | Bus `*` | `TIMCLK` tối đa *(cấu hình `168 MHz`)* `*` | Độ rộng `CNT`/`ARR` `*` | Hướng đếm | Số kênh I/O `*` | Kênh bù / Break *(Đọc thêm)* | Encoder *(Ch. 9)* |
| :--- | :--- | :-: | :-: | :-: | :--- | :-: | :-: | :-: |
| **`TIM6`, `TIM7`** | Basic | APB1 | `84 MHz` | `16-bit` | Chỉ đếm lên (Up) | `0` | Không | Không |
| **`TIM2`, `TIM5`** | General-Purpose | APB1 | `84 MHz` | **`32-bit`** | Up / Down / Center | `4` | Không | Có |
| **`TIM3`, `TIM4`** | General-Purpose | APB1 | `84 MHz` | `16-bit` | Up / Down / Center | `4` | Không | Có |
| **`TIM9`** | General-Purpose (thu gọn) | APB2 | `168 MHz` | `16-bit` | Chỉ đếm lên (Up) | `2` | Không | Không |
| **`TIM12`** | General-Purpose (thu gọn) | APB1 | `84 MHz` | `16-bit` | Chỉ đếm lên (Up) | `2` | Không | Không |
| **`TIM10`, `TIM11`** | General-Purpose (thu gọn) | APB2 | `168 MHz` | `16-bit` | Chỉ đếm lên (Up) | `1` | Không | Không |
| **`TIM13`, `TIM14`** | General-Purpose (thu gọn) | APB1 | `84 MHz` | `16-bit` | Chỉ đếm lên (Up) | `1` | Không | Không |
| **`TIM1`, `TIM8`** | Advanced-Control | APB2 | `168 MHz` | `16-bit` | Up / Down / Center | `4` (+3 bù) | Có (`BDTR`, `BKIN`) | Có |

*Bảng 7.5 – Bảng tra cứu tài nguyên 14 bộ Timer trên STM32F407VET6 (Phỏng theo RM0090 Rev 21 và Datasheet STM32F407xx; tần số tối đa theo cấu hình chuẩn `HCLK = 168 MHz` và giới hạn Datasheet).*

---

## 7.3 Cấu trúc khối cơ sở thời gian (Time-Base Unit) và Lập trình Bare-Metal

Đây là phần trọng tâm nhất của Chương 7, đi sâu từng khối **①–⑤** trên Hình 7.4 để sinh viên vận dụng vững chắc cơ chế đếm, tính toán thanh ghi, viết mã CMSIS và kiểm chứng trên Debugger.

### 7.3.1 Khối Time-Base Unit và phân biệt `TIMCLK`, `CK_PSC`, `CK_CNT`
*(Khối ① và ② trên Hình 7.4)*

Cần dùng thống nhất ba ký hiệu xung nhịp trong khối Time-Base:
- **`TIMCLK`** (hay `CK_INT` khi dùng xung nội): xung nhịp cấp từ RCC vào ngoại vi Timer.
- **`CK_PSC`:** xung nhịp đưa vào đầu vào của bộ chia tần số Prescaler (bằng `CK_INT` ở chế độ Timer, hoặc bằng xung ngoài ở chế độ Counter).
- **`CK_CNT`:** xung nhịp **sau bộ chia `PSC`**, trực tiếp điều khiển thanh ghi bộ đếm `TIMx_CNT`.

**Ví dụ minh họa trên `TIM6`:** Với `TIMCLK = 84 MHz` và `PSC = 83`, tần số xung đếm là `f_CNT = 84 MHz / (83 + 1) = 1 MHz`, tương ứng mỗi bước đếm `T_tick = 1 µs`. **Điểm cần nhấn mạnh:** Trong chế độ đếm lên, **mỗi xung `CK_CNT` mới làm `TIMx_CNT` tăng thêm `1` đơn vị**, không phải mỗi xung `TIMCLK` (`CK_PSC`)!

Quan hệ thời gian giữa `CK_PSC`, `CK_CNT`, giá trị `TIMx_CNT`, mốc tràn `ARR`, sự kiện `UEV`, cờ `SR.UIF` và yêu cầu ngắt `UIE → NVIC → ISR` được thể hiện trực quan trên Hình 7.5:

<div align="center">

![Giản đồ thời gian quan hệ CK_PSC, CK_CNT, TIMx_CNT, ARR, UEV, SR.UIF và đường ngắt NVIC](../images/ch07/fig_07_psc_cnt_arr_uev_timing.png)

*Hình 7.5 – Giản đồ thời gian cốt lõi của khối Time-Base (minh họa `PSC = 1` chia 2, `ARR = 3` đếm lên): phân biệt rõ `CK_PSC` với `CK_CNT`, mốc tràn `CNT = ARR`, sự kiện `UEV`, cờ `UIF` và điều kiện phát yêu cầu ngắt sang NVIC.*

</div>

Cấu trúc tầng đệm Preload và Shadow của `TIMx_PSC` và `TIMx_ARR` cùng so sánh hai chế độ `ARPE = 0` / `ARPE = 1` được tổng hợp trên Hình 7.6:

<div align="center">

![Khối cơ sở thời gian Time-Base Unit và cơ chế tầng đệm Preload sang Shadow của PSC và ARR](../images/ch07/fig_07_3_timebase_shadow.png)

*Hình 7.6 – Sơ đồ khối cơ sở thời gian (Time-Base Unit), tầng đệm Preload → Shadow của `TIMx_PSC`, `TIMx_ARR` và so sánh chế độ `ARPE = 0` với `ARPE = 1` (Phỏng theo RM0090 Rev 21, Figure 134 và Mục 20.3.1).*

</div>

### 7.3.2 Bộ chia tần số Prescaler (`TIMx_PSC`) và tầng đệm Shadow
*(Khối ② trên Hình 7.4)*

Thanh ghi `TIMx_PSC` rộng 16-bit (nhận giá trị `0` đến `65 535`, Hình 7.7), chia tần số `CK_PSC` theo hệ số `(PSC + 1)` vì bộ đếm chia tần bắt đầu từ `0`:

$$
f_{\text{CNT}} = \frac{\text{TIMCLK}}{\text{PSC} + 1}, \qquad T_{\text{tick}} = \frac{1}{f_{\text{CNT}}} = \frac{\text{PSC} + 1}{\text{TIMCLK}}
$$

<div align="center">

![Cấu trúc thanh ghi bộ chia tần TIMx_PSC trên TIM6/TIM7 theo RM0090 Rev 21 Mục 20.4.7](../images/ch07/fig_07_6_tim_psc.png)

*Hình 7.7 – Cấu trúc thanh ghi bộ chia tần `TIMx_PSC` trên `TIM6`/`TIM7` (Phỏng theo RM0090 Rev 21, Mục 20.4.7).*

</div>

#### Cơ chế tầng đệm của `TIMx_PSC`

Cần hiểu đúng khái niệm **Shadow Register**: đây không phải là một thanh ghi phần mềm riêng có địa chỉ để CPU truy cập trực tiếp, mà là cách biểu diễn logic cho **tầng hoạt động nội bộ của phần cứng**, tách biệt với giá trị **Preload** mà CPU vừa ghi vào `TIMx_PSC`:
- `TIMx_PSC` **luôn luôn có tầng đệm** theo thiết kế phần cứng (không phụ thuộc `ARPE`).
- Khi CPU ghi giá trị mới vào `TIMx_PSC` (ví dụ `TIM6->PSC = 83;`), giá trị đó nằm ở tầng Preload; bộ chia phần cứng vẫn dùng hệ số cũ để tránh sinh xung `CK_CNT` méo dạng.
- Giá trị mới chỉ được nạp sang tầng hoạt động khi xảy ra **Update Event (`UEV`)** (do tràn bộ đếm hoặc do phần mềm chủ động ghi `TIM6->EGR = TIM_EGR_UG;`).

> [!TIP] **Thí nghiệm thực hành nhỏ về tầng đệm `PSC`:**
> Cho `TIM6` dừng tại trạng thái xác định (`CEN = 0`, `CNT = 0`, `ARR = 999`, `UIF = 0`) với `PSC = 83` (đã nạp bằng `UG`), sau đó bật chạy và dừng breakpoint ghi `TIM6->PSC = 839;` (chưa phát `UG`). Quan sát chu kỳ tràn hiện tại vẫn chạy theo hệ số cũ (`84`), và chỉ khi phát `UG` hoặc kết thúc chu kỳ cập nhật thì hệ số chia mới (`840`) mới có hiệu lực (kiểm soát đồng thời `CNT`, `ARR`, `UIF`, `CEN` để kết quả rõ ràng).

### 7.3.3 Thanh ghi bộ đếm (`TIMx_CNT`) và các chế độ đếm
*(Khối ③ trên Hình 7.4)*

Bit `CEN` (Bit 0 trong `TIMx_CR1`, Hình 7.8) đóng/mở cổng cho xung `CK_CNT` đi vào bộ đếm `TIMx_CNT`: `CEN = 0` dừng và giữ nguyên giá trị `CNT`; `CEN = 1` cho phép đếm.

<div align="center">

![Cấu trúc thanh ghi điều khiển TIMx_CR1 với bit ARPE và CEN theo RM0090 Rev 21 Mục 20.4.1](../images/ch07/fig_07_7_tim_cr1.png)

*Hình 7.8 – Cấu trúc thanh ghi điều khiển `TIMx_CR1` gồm bit `ARPE` và bit kích hoạt bộ đếm `CEN` trên `TIM6`/`TIM7` (Phỏng theo RM0090 Rev 21, Mục 20.4.1).*

</div>

Ba chế độ đếm trên STM32F407 (riêng `TIM6`/`TIM7` chỉ đếm lên; `TIM2–TIM5`, `TIM1`, `TIM8` hỗ trợ cả ba chế độ qua `CMS[1:0]` và `DIR` — Hình 7.9):
1. **Đếm lên (`Up-counting`):** `CNT` tăng từ `0` đến `ARR`, đạt đỉnh thì quay về `0` và tạo sự kiện tràn trên (Overflow).
2. **Đếm xuống (`Down-counting`):** `CNT` giảm từ `ARR` về `0`, chạm `0` thì nạp lại `ARR` và tạo sự kiện tràn dưới (Underflow).
3. **Đếm đối xứng tâm (`Center-aligned`) *(Giới thiệu nguyên lý — phân tích dạng sóng chi tiết ở Chương 8 PWM)*:** `CNT` tăng từ `0` lên gần `ARR` rồi quay đầu giảm về `0` tạo chu kỳ đối xứng. Thời điểm phát sinh sự kiện cập nhật `UEV` có thể xảy ra tại mốc tràn trên, tràn dưới hoặc cả hai tùy cấu hình chế độ và loại Timer (không khái quát mọi trường hợp thành một dạng sóng `UEV` duy nhất).

<div align="center">

![Giản đồ dạng sóng 3 chế độ đếm Up-counting, Down-counting và Center-aligned của TIMx_CNT](../images/ch07/fig_07_5b_counting_modes_timing.png)

*Hình 7.9 – Minh họa dạng sóng của `TIMx_CNT` ở ba chế độ đếm lên, đếm xuống và đối xứng tâm (Phỏng theo RM0090 Rev 21, Mục 18.3.2; dạng sóng `UEV` chi tiết của Center-aligned xem Chương 8).*

</div>

### 7.3.4 Thanh ghi tự nạp lại (`TIMx_ARR`), bộ đệm Preload và bit `ARPE`
*(Khối ④ trên Hình 7.4)*

Mạch so sánh liên tục đối chiếu `TIMx_CNT` với giá trị đang hoạt động của `TIMx_ARR` (Hình 7.10). Khác với `PSC` luôn có đệm, thanh ghi `TIMx_ARR` được điều khiển tầng đệm bởi bit **`ARPE`** (Bit 7 của `TIMx_CR1`):
- **`ARPE = 0` (Tắt đệm Preload):** Giá trị mới ghi vào `TIMx_ARR` tác động ngay vào tầng hoạt động.
- **`ARPE = 1` (Bật đệm Preload):** Giá trị mới tạm giữ ở Preload và chỉ chuyển sang tầng hoạt động khi có sự kiện cập nhật `UEV` thích hợp (do kết thúc chu kỳ đếm hoặc do phần mềm chủ động phát `EGR.UG`).

**Ví dụ minh họa trực quan:** Giả sử `TIM6` đang chạy đếm lên với `ARR = 999`, `ARPE = 1`, tại lúc `CNT = 400` CPU ghi `TIM6->ARR = 1999;`. Nhờ `ARPE = 1`, chu kỳ hiện tại vẫn tiếp tục kết thúc gọn tại `999` mà không làm biến dạng chu kỳ đang chạy; từ chu kỳ sau khi xảy ra `UEV`, giới hạn mới `1999` mới được áp dụng (nếu CPU muốn ép áp dụng ngay thì chủ động ghi `TIM6->EGR = TIM_EGR_UG;`).

<div align="center">

![Cấu trúc thanh ghi tự nạp lại TIMx_ARR kèm ghi chú khóa bộ đếm khi ARR bằng 0 theo RM0090 Rev 21 Mục 20.4.8](../images/ch07/fig_07_9_tim_arr.png)

*Hình 7.10 – Cấu trúc thanh ghi tự nạp lại `TIMx_ARR` trên `TIM6`/`TIM7` kèm ghi chú phần cứng khóa bộ đếm khi `ARR = 0` (Phỏng theo RM0090 Rev 21, Mục 20.4.8).*

</div>

### 7.3.5 Sự kiện cập nhật (`UEV`), cờ `UIF`, bit `UIE` và yêu cầu ngắt `NVIC`
*(Khối ⑤ trên Hình 7.4 — liên kết trực tiếp Chương 6)*

Một lỗi nhận thức phổ biến là đồng nhất sự kiện tràn với việc CPU chắc chắn sẽ nhảy vào hàm ngắt ISR. Cần phân biệt rạch ròi bốn thành phần độc lập tại Bảng 7.6:

| Thành phần | Vị trí thanh ghi | Vai trò chính xác |
| :--- | :--- | :--- |
| **`UEV` (Update Event)** | Xung sự kiện nội bộ Timer | Sự kiện cập nhật nội bộ khi `CNT` đạt điều kiện tràn (hoặc khi phần mềm ghi `EGR.UG = 1`); kích hoạt nạp Preload → Shadow |
| **`UIF` (Update Interrupt Flag)** | `TIMx_SR` (Bit 0, loại `rc_w0`) | Cờ trạng thái báo đã xảy ra `UEV`; phần cứng đặt lên `1`, phần mềm **ghi `0` để xóa** |
| **`UIE` (Update Interrupt Enable)** | `TIMx_DIER` (Bit 0) | Cổng cho phép Timer phát tín hiệu yêu cầu ngắt cập nhật ra ngoài ngoại vi |
| **`NVIC`** | `NVIC->ISER`, `NVIC->IP` | Khối lõi Cortex-M4 tiếp nhận, xét mức ưu tiên và quyết định cho CPU thực thi ISR (Chương 6) |

*Bảng 7.6 – Phân biệt 4 lớp sự kiện và điều khiển ngắt từ khối Timer đến CPU.*

**Chuỗi điều kiện để CPU thực thi ISR:** `CNT` đạt điều kiện tràn → Timer tạo `UEV` → phần cứng dựng cờ `TIMx_SR.UIF = 1` → **nếu `TIMx_DIER.UIE = 1`**, Timer phát yêu cầu ngắt sang NVIC → **nếu kênh NVIC đã Enable và không bị che bởi ưu tiên hay `PRIMASK`**, CPU mới nhảy vào `TIMx_IRQHandler()` (minh họa ở dải dưới của Hình 7.5).

> [!NOTE] **Về cơ chế xóa cờ ghi `0` (`rc_w0`) trên `TIMx_SR`:**
> Trên `TIMx_SR`, các bit cờ mang thuộc tính `rc_w0`: **ghi `0` để xóa bit đó, còn ghi `1` không có tác dụng**. Trong mã CMSIS cho `TIM6` (chỉ có duy nhất bit `UIF` tại vị trí 0), thao tác `TIM6->SR = ~TIM_SR_UIF;` (hoặc `TIM6->SR = 0U;`) ghi trực tiếp không qua đọc–sửa–ghi; còn trên các Timer đa năng có nhiều cờ (`UIF`, `CC1IF`..`CC4IF`), phép đọc–sửa–ghi `TIMx->SR &= ~TIM_SR_UIF;` có thể vô tình xóa nhầm cờ khác vừa xuất hiện giữa lúc đọc và ghi. Khi dùng HAL, luôn gọi macro `__HAL_TIM_CLEAR_FLAG(&htimx, TIM_FLAG_UPDATE)` (thực thi `TIMx->SR = ~flag;`).

### 7.3.6 Công thức toán học Time-Base, bài toán thiết kế ngược và bảng đối chiếu 5 khối

Với chế độ **đếm lên (hoặc đếm xuống) đếm biên chuẩn** *(không áp dụng trực tiếp khi dùng Center-aligned hoặc Repetition Counter `RCR > 0`)*:

$$
f_{\text{CNT}} = \frac{\text{TIMCLK}}{\text{PSC} + 1}, \qquad T_{\text{tick}} = \frac{\text{PSC} + 1}{\text{TIMCLK}}
$$

$$
T_{\text{UEV}} = (\text{ARR} + 1) \times T_{\text{tick}} = \frac{(\text{PSC} + 1)(\text{ARR} + 1)}{\text{TIMCLK}}, \qquad f_{\text{UEV}} = \frac{\text{TIMCLK}}{(\text{PSC} + 1)(\text{ARR} + 1)}
$$

#### Bộ thông số nền tảng xuyên suốt cụm Chương 7 – Chương 8 – Chương 9 (`TIM3`, mốc thời gian `1 ms`)

Ngoài `TIM6`, sinh viên cần ghi nhớ một **bộ thông số mẫu xuyên suốt cho cả ba chương Timer** với `TIM3` (bus APB1, `TIMCLK = 84 MHz`): chọn `PSC = 83` và `ARR = 999`. Khi đó:
- Tần số đếm `f_CNT = 84 MHz / (83 + 1) = 1 MHz` → mỗi bước tăng của `CNT` ứng với đúng **`1 µs`**.
- Tổng số bước mỗi chu kỳ là `ARR + 1 = 1 000` bước → chu kỳ sự kiện cập nhật **`T_UEV = 1 000 × 1 µs = 1 ms`** (`f_UEV = 1 kHz`).
- **Quy trình 6 bước kiểm chứng trên Kit F4VE:** (1) Tính `PSC`/`ARR` → (2) Cấu hình `TIM3` bằng CMSIS → (3) Quan sát `TIM3->CNT` tăng trên Debugger → (4) Quan sát cờ `TIM3->SR.UIF` → (5) Bật `UIE` kiểm tra ISR → (6) Nếu đảo một chân GPIO trong ISR để đo bằng Oscilloscope, luôn phân biệt **thời điểm Timer phát sinh `UEV` bằng phần cứng** với **thời điểm CPU thực thi lệnh đảo chân** (vốn chịu thêm độ trễ vào ngắt, lệnh phần mềm và các ngắt mức ưu tiên cao hơn).
- Chính cặp thông số `TIM3` (`84 MHz`, `PSC = 83` → `1 µs/tick`, `ARR = 999` → `1 ms`) sẽ được kế thừa trực tiếp trong **Chương 8** (phát PWM `1 kHz`) và **Chương 9** (đo tín hiệu bằng Input Capture độ phân giải `1 µs`) mà không cần giảng lại cách tính Time-Base từ đầu.

#### Quy trình giải bài toán thiết kế ngược (mẫu bắt buộc trước khi lập trình)

**Bài toán:** Cấu hình `TIM6` (`TIMCLK = 84 MHz` ở cấu hình chuẩn) để tạo ngắt chu kỳ **`10 ms`**.
1. **Bước 1 – Chọn tần số đếm thuận tiện (`f_CNT`):** Chọn `f_CNT = 10 kHz` → `PSC = (84 000 000 / 10 000) - 1 = 8399` (nằm trong dải 16-bit `0..65 535`).
2. **Bước 2 – Tính chu kỳ 1 tick:** `T_tick = 1 / 10 000 = 100 µs`.
3. **Bước 3 – Tính số bước đếm cần có:** `N = 10 ms / 100 µs = 100` bước.
4. **Bước 4 – Tính `ARR` và kiểm tra ngược:** `ARR = N - 1 = 99` (`0..65 535`). Kiểm tra theo Bảng 7.7:

| Đại lượng | `TIMCLK` | `PSC` | Hệ số chia `PSC + 1` | `f_CNT` | `T_tick` | `ARR` | Số bước `ARR + 1` | Chu kỳ `T_UEV` |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **Giá trị** | `84 MHz` | `8399` | `8400` | `10 kHz` | `100 µs` | `99` | `100` | **`10 ms`** |

*Bảng 7.7 – Bảng kiểm tra kết quả thiết kế ngược bộ thông số `TIM6` cho chu kỳ `10 ms`.*

Bảng 7.8 đối chiếu trực tiếp 5 khối **①–⑤** (Hình 7.4) giữa thanh ghi CMSIS và STM32Cube HAL cho `TIM6`:

| Khối (Hình 7.4) | Thanh ghi / bit phần cứng | Lập trình Bare-metal (CMSIS) | Thư viện STM32Cube HAL |
| :---: | :--- | :--- | :--- |
| **① Xung `CK_INT`** | `RCC_APB1ENR.TIM6EN`, `RCC_CFGR.PPRE1` | `RCC->APB1ENR \|= RCC_APB1ENR_TIM6EN;` | `__HAL_RCC_TIM6_CLK_ENABLE()` |
| **② Prescaler** | `TIM6_PSC` (luôn đệm Shadow) | `TIM6->PSC = 83U;` | `htim6.Init.Prescaler`, `__HAL_TIM_SET_PRESCALER()` |
| **③ Bộ đếm** | `TIM6_CNT`, `TIM6_CR1.CEN` | `TIM6->CR1 \|= TIM_CR1_CEN;` | `HAL_TIM_Base_Start()`, `__HAL_TIM_GET_COUNTER()` |
| **④ `ARR` + So sánh** | `TIM6_ARR`, `TIM6_CR1.ARPE` | `TIM6->ARR = n - 1U;` | `htim6.Init.Period`, `AutoReloadPreload`, `__HAL_TIM_SET_AUTORELOAD()` |
| **⑤ `UEV`, `UIF`, Ngắt** | `TIM6_EGR.UG`, `TIM6_SR.UIF`, `TIM6_DIER.UIE`; `TIM6_DAC_IRQn` | `TIM6->EGR = TIM_EGR_UG;`<br>`TIM6->SR = ~TIM_SR_UIF;` | `HAL_TIM_Base_Start_IT()`, `__HAL_TIM_CLEAR_FLAG()`, `HAL_TIM_PeriodElapsedCallback()` |

*Bảng 7.8 – Đối chiếu 5 khối cốt lõi của `TIM6` giữa phần cứng, CMSIS và HAL.*

### 7.3.7 Lập trình tạo khoảng trễ bằng Timer theo phương pháp Polling và thư viện `my_tim.h/.c`

Dù bộ đếm phần cứng chạy theo xung nhịp thạch anh ổn định hơn nhiều so với vòng `for` phần mềm, **không nên gọi hàm Delay kiểu Polling là "chính xác tuyệt đối"**. Cần phân biệt hai đại lượng: **(1) chu kỳ phần cứng của Timer** do `TIMCLK`, `PSC`, `ARR` quyết định; và **(2) thời gian thực tế hàm chiếm giữ CPU**, vốn có thể dài hơn một lượng nhỏ do lệnh ghi thanh ghi, độ trễ truy cập bus APB, vòng kiểm tra `UIF`, sai số thạch anh HSE và khả năng có ngắt chen ngang trong lúc đang chờ.

Đoạn mã dưới đây đóng gói hoàn chỉnh thư viện tạo khoảng trễ Polling dùng `TIM6` mức CMSIS (`my_tim.h` / `my_tim.c`, giả định cấu hình chuẩn `TIMCLK = 84 MHz`), kèm bảng giao diện và các điều kiện sử dụng bắt buộc:

| Hàm trong `my_tim.h` | Trách nhiệm | Tham số & Giới hạn |
| :--- | :--- | :--- |
| `MyTIM6_Init_1MHz()` | Cấp clock APB1, đặt `PSC = 83` (`1 tick = 1 µs`), nạp Shadow qua `UG`, bật dừng khi Debug | Cần kiểm chứng `TIMCLK = 84 MHz` |
| `MyTIM6_DelayUs(uint16_t us)` | Tạo khoảng trễ ngắn theo µs bằng Polling cờ `UIF` | `2 <= us <= 65 535` (tránh `ARR = 0`) |
| `MyTIM6_DelayMs(uint16_t ms)` | Tạo khoảng trễ theo ms bằng lặp chu kỳ tràn `1 ms` (`ARR = 999`) | Phù hợp khi CPU không bị trì hoãn quá `1 ms` |

*Bảng 7.9 – Giao diện và giới hạn sử dụng của thư viện `my_tim.h/.c` quản lý độc quyền `TIM6`.*

```c
/* ==================== FILE: my_tim.h ==================== */
#ifndef MY_TIM_H
#define MY_TIM_H

#include "stm32f4xx.h"

/* Lưu ý quyền sở hữu: Thư viện này độc quyền quản lý TIM6.
 * Không dùng chung TIM6 cho tác vụ khác, không gọi từ ISR và không gọi lồng nhau.
 */
void MyTIM6_Init_1MHz(void);
void MyTIM6_DelayUs(uint16_t us);
void MyTIM6_DelayMs(uint16_t ms);

#endif /* MY_TIM_H */
```

```c
/* ==================== FILE: my_tim.c ==================== */
#include "my_tim.h"

void MyTIM6_Init_1MHz(void) {
    /* 1. Khối ①: Cấp clock TIM6 trên APB1 và đọc đồng bộ bus */
    RCC->APB1ENR |= RCC_APB1ENR_TIM6EN;
    (void)RCC->APB1ENR;

    /* 2. Khối ②: Với cấu hình chuẩn TIMCLK = 84 MHz -> f_CNT = 1 MHz (1 tick = 1 us) */
    TIM6->PSC  = 83U;
    TIM6->CR1 &= ~TIM_CR1_ARPE;                    /* ARR mới tác động ngay khi dừng/nạp */

    /* 3. Khối ⑤: Phát UG nạp PSC xuống tầng hoạt động rồi xóa cờ UIF (ghi 0) */
    TIM6->EGR  = TIM_EGR_UG;
    TIM6->SR   = ~TIM_SR_UIF;

    /* 4. Dừng bộ đếm TIM6 khi CPU dừng tại breakpoint trên Debugger */
    DBGMCU->APB1FZ |= DBGMCU_APB1_FZ_DBG_TIM6_STOP;
}

void MyTIM6_DelayUs(uint16_t us) {
    if (us == 0U) { return; }
    if (us < 2U)  { us = 2U; }                     /* Tránh ARR = 0 khóa bộ đếm Basic Timer */

    TIM6->CR1 &= ~TIM_CR1_CEN;
    TIM6->ARR  = us - 1U;
    TIM6->CNT  = 0U;
    TIM6->SR   = ~TIM_SR_UIF;
    TIM6->CR1 |= TIM_CR1_CEN;

    while ((TIM6->SR & TIM_SR_UIF) == 0U) { }      /* Busy-wait chờ cờ UIF */

    TIM6->CR1 &= ~TIM_CR1_CEN;
    TIM6->SR   = ~TIM_SR_UIF;
}

void MyTIM6_DelayMs(uint16_t ms) {
    if (ms == 0U) { return; }

    TIM6->CR1 &= ~TIM_CR1_CEN;
    TIM6->ARR  = 999U;                             /* 1000 tick * 1 us = 1 ms */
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

> [!WARNING] **Ba giới hạn kỹ thuật cốt lõi cần nắm khi dùng hàm Delay Polling bằng `TIM6`:**
> 1. **Giới hạn `us >= 2` (`ARR = 0`):** Theo **RM0090 Rev 21 (Mục 20.4.8)**, trên Basic Timer bộ đếm bị khóa cứng khi `ARR = 0`, nên nếu ghi `ARR = 1 - 1 = 0` rồi chờ `UIF` thì vòng lặp sẽ treo vĩnh viễn. *Lưu ý:* Đây là giới hạn của cách cài đặt chờ `UIF` thay đổi `ARR` từng lần gọi, **không có nghĩa Timer nói chung không tạo được khoảng `1 µs`** (ta vẫn có thể cho Timer chạy tự do với `ARR` lớn rồi đo chênh lệch `CNT` như Mục 7.7.1).
> 2. **Rủi ro mất lần tràn trong `MyTIM6_DelayMs()`:** Cờ `UIF` chỉ là **1 bit trạng thái, không phải bộ đếm số lần tràn**. Nếu trong lúc chờ có một ISR nặng chiếm CPU lâu hơn `1 ms` khiến `TIM6` tràn `2–3` lần liên tiếp trước khi CPU kịp xóa `UIF`, tất cả các lần tràn đó bị gộp thành một trạng thái `UIF = 1` và thời gian trễ thực tế sẽ kéo dài sai lệch.
> 3. **Quy tắc độc quyền tài nguyên `TIM6`:** Giao riêng `TIM6` cho thư viện Delay này; không dùng `TIM6` đồng thời cho tác vụ định thời khác, không gọi từ trong ISR và không gọi lồng nhau.

*(Bài tập nâng cao gợi ý: Cải tiến `my_tim.h/.c` để trả về mã trạng thái kiểm tra tham số, kiểm tra `TIM6` có đang bận hay không, tách phần khởi tạo phần cứng khỏi phần tạo trễ và kiểm chứng độ chính xác bằng GPIO + Oscilloscope/Logic Analyzer.)*

#### Bài tập khảo sát thanh ghi trên Debugger (`Q7.1–Q7.3` và `Q7.7`)

Sử dụng **Keil MDK** (*Watch / System Viewer → TIM6, DBGMCU*) hoặc **STM32CubeIDE** (*Live Expressions / SFRs*) thực hiện 4 bài khảo sát ở Bảng 7.10:

| Bài | Khối quan sát | Thao tác trên Debugger / Thiết bị đo | Giá trị mong đợi và Yêu cầu giải thích |
| :-: | :-: | :--- | :--- |
| **Q7.1** | **②, ⑤** | Bước từng dòng `MyTIM6_Init_1MHz()`; quan sát `TIM6->PSC`, `TIM6->EGR` và `TIM6->SR` ngay sau `EGR = UG` và ngay sau `SR = ~UIF`. | Sau `EGR = UG`, bit 0 (`UIF`) của `SR` chuyển lên `1`; sau lệnh xóa, `UIF = 0`. Giải thích vì sao phải phát `UG` để nạp `PSC` xuống tầng hoạt động. |
| **Q7.2** | **③, ⑤** | Đặt `PSC = 8399`, `ARR = 9999`, bật `CEN = 1`; theo dõi `TIM6->CNT` và `TIM6->SR`. Thử `DBGMCU->APB1FZ` bit `DBG_TIM6_STOP = 1` và `= 0` rồi dừng tại breakpoint. | `CNT` đếm `0..9999` (`10 kHz`, chu kỳ `1 s`). Khi `DBG_TIM6_STOP = 1`, `CNT` đứng yên lúc dừng breakpoint; khi `= 0`, `CNT` tiếp tục chạy và tự tràn khi CPU đang dừng. |
| **Q7.3** | **④** | *(Khảo sát trường hợp đếm lên `Up-counting`)*: Cho `TIM6` chạy với `ARR = 9999`; lúc `CNT ≈ 7000`, đổi `ARR` xuống `4999` ở hai lần thử: `ARPE = 0` và `ARPE = 1`. | Với `ARPE = 0`: `ARR = 4999` có hiệu lực ngay trong khi `CNT > 4999`, nên bộ đếm tiếp tục đếm lên tới `65 535` mới quay vòng (tạo chu kỳ dài bất thường). Với `ARPE = 1`: chu kỳ hiện tại kết thúc tại `9999`, chu kỳ kế tiếp mới áp dụng `4999`. |
| **Q7.7** | **①–⑤ + GPIO** | Cấu hình `TIM6` tạo ngắt định kỳ **`1 ms`** (`PSC = 83, ARR = 999`); trong ISR đảo trạng thái một chân GPIO; đo dạng sóng bằng **Oscilloscope / Logic Analyzer** (Hình 7.13). | Chu kỳ sóng vuông đo được là **`2 ms`** (tần số **`500 Hz`**), không phải `1 ms` (`1 kHz`). Giải thích sự khác nhau giữa chu kỳ ngắt `T_UEV` và chu kỳ tín hiệu đầu ra khi Toggle GPIO. |

*Bảng 7.10 – Bốn bài khảo sát khối Time-Base của `TIM6` trên Debugger và thiết bị đo (`Q7.1–Q7.3`, `Q7.7`).*

### 7.3.8 Mở rộng kiến trúc sang General-Purpose Timer (`TIM2–TIM5`) *(Giới thiệu)*

Thay vì học lại từ đầu, sinh viên nhìn nhận kiến trúc **General-Purpose Timer** (`TIM2–TIM5`, Hình 7.11 và Hình 7.12) gồm **nguyên vẹn khối Time-Base 5 khối đã học ở `TIM6`** mở rộng thêm 3 thành phần:
1. **Khối Time-Base giữ nguyên công thức:** Vẫn có `PSC`, `CNT`, `ARR`, `UEV`, `UIF` (riêng `TIM2`, `TIM5` mở rộng `CNT` và `ARR` lên 32-bit và bổ sung đếm xuống/đối xứng tâm).
2. **Bốn kênh Capture/Compare (`CH1–CH4`):** Gồm các thanh ghi `CCMRx`, `CCER`, `CCRx` cho ba ứng dụng chính học ở hai chương sau: **Output Compare** (so sánh `CNT` với `CCRx` tạo sự kiện), **PWM** (chế độ điều chế độ rộng xung thuộc nhánh Output Compare — Chương 8) và **Input Capture** (chốt giá trị `CNT` vào `CCRx` tại cạnh tín hiệu — Chương 9).
3. **Ngõ vào chọn xung ngoài (`TIMx_SMCR`):** Cho phép nhận xung từ chân `TI1`, `TI2` hoặc `ETR` để chạy ở chế độ đếm sự kiện ngoài **External Event Counter** (trình bày ở Mục 7.8; giao tiếp Encoder phần cứng chỉ giới thiệu khái niệm, học chi tiết ở Chương 9).

<div align="center">

![Sơ đồ khối phần cứng General-Purpose Timer TIM2 đến TIM5 trích từ RM0090 Rev 21 Figure 134](../images/ch07/fig_07_10_general_timer_block.png)

*Hình 7.11 – Sơ đồ khối phần cứng của bộ định thời đa năng `TIM2–TIM5` (Phỏng theo RM0090 Rev 21, Figure 134 – General-purpose timer block diagram).*

</div>

<div align="center">

![Mở rộng từ lõi Basic Timer 5 khối lên General-Purpose Timer với 3 phân hệ mở rộng](../images/ch07/fig_07_9b_general_timer_extension.png)

*Hình 7.12 – Mở rộng kiến trúc từ lõi 5 khối Basic Timer lên General-Purpose Timer `TIM2–TIM5` (Phỏng theo RM0090 Rev 21, Figure 134 & 203).*

</div>

---

## 7.4 Lập trình Timer với Thư viện chuẩn HAL

### 7.4.1 Bản chất cấu trúc quản lý `TIM_HandleTypeDef`

Cần phân biệt rõ: **`TIM_HandleTypeDef` không phải thanh ghi phần cứng**, mà là một **cấu trúc dữ liệu phần mềm** dùng để quản lý trạng thái và tham số của một ngoại vi Timer (liên hệ trực tiếp con trỏ cấu trúc ở Chương 3 và `GPIO_InitTypeDef` ở Chương 4). Bảng 7.11 đối chiếu rõ ranh giới phần mềm và phần cứng:

| Thành phần trong mã C | Bản chất | Ý nghĩa cụ thể |
| :--- | :--- | :--- |
| `TIM6` | Con trỏ địa chỉ phần cứng (`TIM_TypeDef *`) | Ngoại vi Timer 6 thực tế trong STM32F407 |
| `TIM6->PSC`, `TIM6->ARR` | Thanh ghi phần cứng | Tác động trực tiếp xuống mạch chia tần và giới hạn đếm |
| `htim6` | Biến cấu trúc phần mềm (`TIM_HandleTypeDef`) | Đối tượng quản lý trạng thái `TIM6` của thư viện HAL |
| `htim6.Instance` | Trường con trỏ trong cấu trúc phần mềm | Xác định Timer phần cứng mà `htim6` đang quản lý (`TIM6`) |
| `htim6.Init` | Cấu trúc tham số cấu hình (`TIM_Base_InitTypeDef`) | Nơi chứa `Prescaler`, `Period`, `CounterMode`... để HAL nạp xuống thanh ghi |

*Bảng 7.11 – Phân biệt ngoại vi phần cứng, thanh ghi CMSIS và cấu trúc quản lý `TIM_HandleTypeDef` của HAL.*

### 7.4.2 Trách nhiệm của `HAL_TIM_Base_Init()` và `HAL_TIM_Base_MspInit()`

Quá trình khởi tạo một Timer trong HAL chia làm hai lớp (Bảng 7.12). Lưu ý: **`HAL_TIM_Base_MspInit()` không mặc nhiên tự cấu hình NVIC trong mọi dự án** — việc bật clock, cấu hình chân GPIO hay bật NVIC phụ thuộc vào nội dung mã trong `HAL_TIM_Base_MspInit()` (do CubeMX sinh theo cấu hình tích chọn hoặc do người lập trình viết tay):

| Bước / Hàm khởi tạo | Tầng | Trách nhiệm chính |
| :--- | :--- | :--- |
| 1. Khai báo `htim6` và gán `Instance`, `Init` | Ứng dụng | Chuẩn bị tham số `Prescaler`, `Period`, `CounterMode`, `AutoReloadPreload` |
| 2. `HAL_TIM_Base_Init(&htim6)` | Driver HAL | Gọi `HAL_TIM_Base_MspInit()`, sau đó ghi các thanh ghi Time-Base (`PSC`, `ARR`, `CR1`, `EGR`) |
| 3. `HAL_TIM_Base_MspInit(&htim6)` | Phần cứng (MSP) | Cấp clock RCC, cấu hình chân GPIO AF (nếu có) và bật NVIC (tùy ứng dụng có dùng ngắt hay không) |
| 4. `HAL_TIM_Base_Start()` / `Start_IT()` | Điều khiển chạy | Kích hoạt `CEN` (và bật `UIE` nếu dùng ngắt) để bộ đếm bắt đầu hoạt động |

*Bảng 7.12 – Chuỗi khởi tạo 4 bước và phân định trách nhiệm giữa tầng Driver và tầng MSP trong HAL.*

### 7.4.3 Phân biệt Polling cờ `UIF`, đọc `CNT` và Interrupt

Cần tránh đồng nhất tuyệt đối mọi thao tác Polling với Blocking: thăm dò cờ trong một vòng lặp vẫn xử lý việc khác là không chặn, còn đứng chờ `UIF` trong vòng `while` (như hàm Delay) là **Blocking**. Bảng 7.13 và Hình 7.13 đối chiếu rõ ba cách vận hành Timer:

| Phương pháp | Cách hoạt động | Mức chiếm giữ CPU | Hàm HAL tiêu biểu |
| :--- | :--- | :--- | :--- |
| **Polling cờ `UIF`** | CPU chờ kiểm tra cờ `TIMx_SR.UIF` trong vòng lặp | Bận kín (Blocking) nếu đứng chờ trong `while` | `HAL_TIM_Base_Start()` + `__HAL_TIM_GET_FLAG()` |
| **Đọc trực tiếp `CNT`** | Bộ đếm chạy tự do; CPU đọc giá trị `TIMx_CNT` để tính hiệu thời gian | Không cần chờ cờ tràn; linh hoạt đo thời gian ngắn | `HAL_TIM_Base_Start()` + `__HAL_TIM_GET_COUNTER()` |
| **Ngắt chu kỳ (Interrupt)** | Timer tự đếm và phát yêu cầu ngắt sang NVIC khi tràn | CPU rảnh làm tác vụ khác giữa các lần ngắt | `HAL_TIM_Base_Start_IT()` + Callback |

*Bảng 7.13 – Phân biệt ba phương pháp khai thác Timer: Polling cờ `UIF`, đọc `CNT` và Interrupt.*

<div align="center">

![So sánh Polling cờ UIF với Ngắt định kỳ TIM6 và kiểm chứng dạng sóng GPIO 2 ms ở bài Q7.7](../images/ch07/fig_07_polling_vs_interrupt_tim.png)

*Hình 7.13 – So sánh Polling cờ `UIF` với Ngắt định kỳ `TIM6 → NVIC → Event → main()` (trên) và minh họa kiểm chứng chu kỳ bằng GPIO & Oscilloscope ở bài `Q7.7`: ngắt `1 ms` đảo chân tạo sóng vuông `2 ms` (`500 Hz`) (dưới).*

</div>

### 7.4.4 Cơ chế Callback `HAL_TIM_PeriodElapsedCallback()` và nguyên tắc viết ISR

Mọi bộ Timer dùng ngắt tràn chu kỳ trong HAL đều gọi chung một hàm `__weak HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)`, nên **bắt buộc kiểm tra `htim->Instance`** để phân luồng. Tuy nhiên, vì Callback chạy **trong ngữ cảnh ngắt (ISR)**, cần tuân thủ nguyên tắc Chương 6: giữ thật ngắn, tuyệt đối không gọi `HAL_Delay()` hay thao tác blocking, và chuyển tác vụ xử lý dài về vòng lặp chính qua cờ/bộ đếm sự kiện:

```c
/* Cách 1 (Minh họa nhanh — tác vụ rất ngắn): đảo LED trực tiếp */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM6) {
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);     /* Đảo LED1 (PA6) */
    }
}

/* Cách 2 (Khuyến nghị cho hệ thống nhiều tác vụ): Callback chỉ đặt cờ sự kiện, main() xử lý */
static volatile uint8_t s_tim6_event = 0U;

void HAL_TIM_PeriodElapsedCallback_App(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM6) {
        s_tim6_event = 1U;                         /* Lưu ý: cờ 1 bit có thể gộp nhiều lần tràn */
    }
}

/* Trong vòng lặp while (1) của main(): kiểm tra s_tim6_event rồi xử lý nghiệp vụ dài */
```

Lưu ý tương tự Chương 6: biến cờ `uint8_t` 1 bit chỉ báo đã có ít nhất một lần tràn (nếu `main()` bận lâu hơn chu kỳ Timer, nhiều lần tràn sẽ gộp thành một). Khi cần đếm đủ mọi chu kỳ đã trôi qua, dùng **biến đếm sự kiện `volatile uint32_t`** và đọc–xóa an toàn bằng Critical Section `PRIMASK`.

### 7.4.5 Bảng các hàm Callback Timer thường gặp trong HAL

| Tên hàm Callback | Sự kiện kích hoạt | Phạm vi học tập |
| :--- | :--- | :--- |
| `HAL_TIM_PeriodElapsedCallback()` | Bộ đếm tràn chu kỳ (`UEV`) | **Trọng tâm Chương 7** (Time-Base, Counter tràn) |
| `HAL_TIM_OC_DelayElapsedCallback()` | So sánh khớp `CNT == CCRx` | Chương 9 (Output Compare) |
| `HAL_TIM_PWM_PulseFinishedCallback()` | Khớp cạnh xung PWM `CCRx` | Chương 8 (PWM) |
| `HAL_TIM_IC_CaptureCallback()` | Bắt được cạnh tín hiệu vào | Chương 9 (Input Capture) |
| `HAL_TIM_TriggerCallback()` | Có xung kích Trigger | Đồng bộ Master/Slave |
| `HAL_TIMEx_BreakCallback()` | Tín hiệu sự cố `BKIN` (`TIM1`/`TIM8`) | Đọc thêm / Chương 8 |

*Bảng 7.14 – Các hàm Callback chính của thư viện HAL Timer.*

> [!IMPORTANT] **Năm điều kiện bắt buộc để một Callback Timer thực sự được gọi:**
> Không chỉ đơn giản định nghĩa thân hàm Callback là nó tự chạy. Hệ thống phải thỏa đủ 5 điều kiện: (1) đã cấu hình đúng chế độ Timer; (2) đã khởi động Timer bằng hàm `*_Start_IT()` tương ứng; (3) bit cho phép ngắt trong `TIMx_DIER` đã bật; (4) kênh ngắt tương ứng trong **NVIC** đã được Enable; và (5) hàm vector `TIMx_IRQHandler()` trong `stm32f4xx_it.c` đã gọi `HAL_TIM_IRQHandler(&htimx)`.

### 7.4.6 Sơ đồ luồng ánh xạ 3 lớp và xử lý ngắt Timer trong HAL

Hình 7.14 tổng hợp pha khởi tạo an toàn và pha vận hành ngắt chu kỳ qua đúng **3 tầng** (liên hệ Chương 6: **NVIC không gọi trực tiếp Callback**; NVIC chỉ đưa CPU vào `TIMx_IRQHandler()`, còn Callback là cơ chế phần mềm của thư viện HAL được gọi từ bên trong `HAL_TIM_IRQHandler()`):

<div align="center">

![Luồng ánh xạ 3 lớp khởi tạo an toàn và xử lý ngắt chu kỳ Timer trong thư viện STM32Cube HAL](../images/ch07/fig_07_hal_timer_irq_flow.png)

*Hình 7.14 – Luồng ánh xạ 3 lớp pha khởi tạo an toàn và pha vận hành ngắt chu kỳ Timer trong STM32CubeF4 HAL (Phỏng theo RM0090 Rev 21 và mã nguồn STM32CubeF4 HAL).*

</div>

---

## 7.5 Các hàm và macro HAL thường dùng cho Timer

### 7.5.1 Bảng tra cứu hàm Timer HAL (phạm vi học phần cơ sở)

Bảng 7.15 chuẩn hóa nhóm hàm lõi của `stm32f4xx_hal_tim.h` (STM32CubeF4 `v1.27.x / v1.28.x`, đối chiếu UM1725; các hàm `HAL_TIM_Base_Start_DMA` / `Stop_DMA` thuộc học phần ghép nối ngoại vi nên không đưa vào phần bắt buộc):

| Hàm API HAL | Khối (Hình 7.4) | Chức năng & Tương đương thanh ghi | Lưu ý kỹ thuật quan trọng |
| :--- | :-: | :--- | :--- |
| `HAL_TIM_Base_Init(&htim)` | **①–⑤** | Gọi `MspInit`, nạp `PSC`, `ARR`, `CR1` và phát `EGR.UG` | Trả về `HAL_StatusTypeDef`; bước khởi tạo có thể dựng cờ `UIF` |
| `HAL_TIM_Base_DeInit(&htim)` | **①–⑤** | Dừng `CEN`, gọi `MspDeInit` giải phóng tài nguyên | Dùng khi đổi chế độ hoặc tắt ngoại vi |
| `HAL_TIM_Base_Start(&htim)` | **③** | Bật `TIMx_CR1.CEN = 1` (chạy Polling / đọc `CNT`) | Không bật ngắt `UIE` |
| `HAL_TIM_Base_Stop(&htim)` | **③** | Xóa `TIMx_CR1.CEN = 0` | `CNT` giữ nguyên giá trị lúc dừng (không tự về `0`) |
| `HAL_TIM_Base_Start_IT(&htim)` | **③, ⑤** | Bật `TIMx_DIER.UIE = 1` rồi bật `TIMx_CR1.CEN = 1` | **Không tự cấu hình NVIC**; phải Enable NVIC riêng và xóa `UIF` trước |
| `HAL_TIM_Base_Stop_IT(&htim)` | **③, ⑤** | Tắt `UIE` rồi tắt `CEN` | Ngăn phát sinh thêm ngắt cập nhật |
| `HAL_TIM_IRQHandler(&htim)` | **⑤** | Kiểm tra và xử lý **nhiều nguồn ngắt Timer** (Update, Capture/Compare, Trigger...), tự xóa cờ và gọi Callback tương ứng | Gọi bên trong `TIMx_IRQHandler()` tại `stm32f4xx_it.c` |
| `HAL_TIM_PeriodElapsedCallback(&htim)` | **⑤** | Hàm `__weak` được gọi khi xảy ra ngắt tràn chu kỳ (`UIF`) | Dùng chung cho mọi Timer; bắt buộc kiểm tra `htim->Instance` |

*Bảng 7.15 – Bảng tra cứu các hàm API cốt lõi của HAL Time-Base (STM32CubeF4).*

### 7.5.2 Cấu trúc `TIM_Base_InitTypeDef` và ánh xạ xuống thanh ghi

```c
typedef struct {
    uint32_t Prescaler;         /* Bộ chia tần 16-bit (0..65535) -> chia (Prescaler + 1) */
    uint32_t CounterMode;       /* TIM_COUNTERMODE_UP / DOWN / CENTERALIGNED1..3 */
    uint32_t Period;            /* Giá trị ARR (16-bit hoặc 32-bit trên TIM2/TIM5) */
    uint32_t ClockDivision;     /* Chia xung lọc f_DTS (KHÔNG chia tốc độ đếm CNT!) */
    uint32_t RepetitionCounter; /* Chỉ tồn tại trên Advanced Timer TIM1 / TIM8 (0..255) */
    uint32_t AutoReloadPreload; /* TIM_AUTORELOAD_PRELOAD_ENABLE / DISABLE (bit ARPE) */
} TIM_Base_InitTypeDef;
```

Hai điểm kỹ thuật thường bị hiểu sai:
- **`ClockDivision` (`CKD[1:0]`):** Chỉ chia tần số `f_DTS` cấp cho bộ lọc số ngõ vào (Mục 7.8.3) và mạch Dead-time; **hoàn toàn không chia tần số đếm `f_CNT`** (và không có tác dụng trên `TIM6`/`TIM7`).
- **`RepetitionCounter` (`RCR`):** Chỉ tồn tại trên `TIM1` và `TIM8`; các Basic và General-Purpose Timer không có thanh ghi này (luôn để `0`).

Đối chiếu trực tiếp cách ghi bằng HAL với cách ghi trực tiếp thanh ghi (cùng hướng đến một phần cứng `TIM6`):

```c
/* Cách viết qua HAL */                        /* Tương đương mức thanh ghi CMSIS */
htim6.Init.Prescaler = 8399U;                  TIM6->PSC = 8399U;
htim6.Init.Period    = 9999U;                  TIM6->ARR = 9999U;
```

Sơ đồ ánh xạ đầy đủ từ `TIM_Base_InitTypeDef`, các hàm và macro HAL xuống tập thanh ghi phần cứng được thể hiện trên Hình 7.15:

<div align="center">

![Ánh xạ cấu trúc TIM_Base_InitTypeDef cùng các hàm và macro HAL Timer xuống thanh ghi phần cứng](../images/ch07/fig_07_hal_tim_register_map.png)

*Hình 7.15 – Ánh xạ trực tiếp từ `TIM_Base_InitTypeDef`, hàm và macro HAL Timer xuống các thanh ghi CMSIS (Phỏng theo RM0090 Rev 21 và STM32CubeF4 HAL).*

</div>

### 7.5.3 Các macro HAL thường dùng cho Timer

Bảng 7.16 tổng hợp các macro lõi trong `stm32f4xx_hal_tim.h` (loại bỏ nhóm DMA khỏi phần bắt buộc):

| Nhóm | Macro HAL | Khối | Tác động thanh ghi & Ghi chú kỹ thuật |
| :--- | :--- | :-: | :--- |
| **Clock** | `__HAL_RCC_TIMx_CLK_ENABLE()` / `_DISABLE()` | **①** | Bật/tắt xung bus APB cho Timer `x` |
| **Chạy/Dừng** | `__HAL_TIM_ENABLE(&htim)` / `_DISABLE(&htim)` | **③** | Bật/tắt bit `TIMx_CR1.CEN` trực tiếp |
| **Bộ đếm** | `__HAL_TIM_GET_COUNTER(&htim)` / `_SET_COUNTER(&htim, v)` | **③** | Đọc/ghi trực tiếp `TIMx_CNT` |
| **Chu kỳ** | `__HAL_TIM_GET_AUTORELOAD(&htim)` / `_SET_AUTORELOAD(&htim, v)` | **④** | Đọc/ghi trực tiếp `TIMx_ARR` |
| **Chia tần** | `__HAL_TIM_SET_PRESCALER(&htim, v)` | **②** | Ghi `TIMx_PSC` (có hiệu lực sau `UEV`) |
| **Cờ & Ngắt** | `__HAL_TIM_GET_FLAG(&htim, f)` / `__HAL_TIM_CLEAR_FLAG(&htim, f)` | **⑤** | Kiểm tra cờ / ghi trực tiếp `TIMx->SR = ~(f);` theo cơ chế `rc_w0` *(không phải phép đọc–sửa–ghi thông thường)* |
| **Bật ngắt** | `__HAL_TIM_ENABLE_IT(&htim, it)` / `_DISABLE_IT(&htim, it)` | **⑤** | Bật/tắt bit tương ứng trong `TIMx_DIER` |
| **Sự kiện** | `__HAL_TIM_GENERATE_EVENT(&htim, ev)` | **⑤** | Ghi `TIMx_EGR` (ví dụ `TIM_EVENTSOURCE_UPDATE` nạp ngay Shadow) |

*Bảng 7.16 – Hệ thống macro HAL cốt lõi thao tác trực tiếp thanh ghi Timer.*

### 7.5.4 Tra cứu nhanh 8 lỗi thường gặp khi thực hành HAL Timer

| STT | Hiện tượng quan sát | Nguyên nhân phổ biến | Hướng kiểm tra nhanh trên Debugger |
| :-: | :--- | :--- | :--- |
| 1 | **`CNT` luôn bằng `0` (không chạy)** | Chưa bật clock RCC hoặc chưa bật `CEN` | Kiểm tra `RCC->APBxENR` và `TIMx->CR1.CEN` |
| 2 | **Chu kỳ sai lệch gấp 2 lần** | Dùng nhầm `PCLK` thay vì `TIMCLK = 2 × PCLK` | Kiểm tra `RCC->CFGR` (`PPRE1`/`PPRE2`) |
| 3 | **Chu kỳ lệch 1 tick** | Quên quy tắc `PSC + 1` hoặc `ARR + 1` | Kiểm tra `Prescaler = div - 1`, `Period = N - 1` |
| 4 | **Không vào Callback** | Quên `UIE`, quên Enable NVIC, hoặc sai tên ISR Handler | Kiểm tra `TIMx->DIER`, `NVIC->ISER` và `stm32f4xx_it.c` |
| 5 | **Callback chạy ngay khi vừa `Start_IT()`** | Cờ `UIF` vẫn đang bằng `1` từ pha Init | Gọi `__HAL_TIM_CLEAR_FLAG(&htim, TIM_FLAG_UPDATE)` trước `Start_IT()` |
| 6 | **Đếm xung ngoài nhưng `CNT` không tăng** | Sai `AF`, sai `CC1S`, sai `TS`/`SMS` hoặc `ECE` | Kiểm tra `MODER`, `AFR`, `CCMR1`, `SMCR` |
| 7 | **Hàm Delay bị treo đứng** | `ARR = 0` (chờ `UIF`) hoặc `t_us > ARR` (đọc `CNT`) | Đảm bảo `ARR >= 1` và `t_us <= ARR` |
| 8 | **Thời gian đo không ổn định** | Ngắt chen vào lúc Polling hoặc sai cấu hình clock | Kiểm chứng `SystemCoreClock` và đo sóng trên Oscilloscope |

*Bảng 7.17 – Tra cứu nhanh 8 lỗi thực hành phổ biến nhất với Timer (chi tiết mở rộng xem Mục 7.10.2 và Phụ lục C).*

### 7.5.5 Ví dụ chuẩn HAL: `TIM6` tạo ngắt `1 s` điều khiển LED1 (`PA6`)

Trình tự khởi tạo an toàn gồm 5 bước rõ ràng: **(1) GPIO → (2) Timer (`HAL_TIM_Base_Init`) → (3) NVIC → (4) Xóa cờ `UIF` → (5) `HAL_TIM_Base_Start_IT()`**. Lưu ý: trong mã nguồn STM32CubeF4 hiện hành, quá trình `HAL_TIM_Base_Init()` phát sinh `UEV` để nạp `PSC` nên có thể dựng `UIF = 1` (sinh viên luôn nên kiểm chứng trực tiếp trên phiên bản HAL dự án đang dùng qua bài `Q7.4` thay vì giả định mặc nhiên mọi phiên bản giống nhau):

```c
#include "stm32f4xx_hal.h"

TIM_HandleTypeDef htim6;
static volatile uint8_t s_tim6_1s_flag = 0U;

static void GPIO_LED1_Init(void) {
    __HAL_RCC_GPIOA_CLK_ENABLE();
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET); /* Nạp sẵn mức TẮT (LED1 Active-Low) */

    GPIO_InitTypeDef g = {0};
    g.Pin   = GPIO_PIN_6;
    g.Mode  = GPIO_MODE_OUTPUT_PP;
    g.Pull  = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &g);
}

static void TIM6_1s_Init(void) {
    __HAL_RCC_TIM6_CLK_ENABLE();
    htim6.Instance               = TIM6;
    htim6.Init.Prescaler         = 8400U - 1U;          /* 84 MHz / 8400 = 10 kHz (0,1 ms/tick) */
    htim6.Init.Period            = 10000U - 1U;         /* 10 000 tick * 0,1 ms = 1,0 s */
    htim6.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim6.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
    if (HAL_TIM_Base_Init(&htim6) != HAL_OK) {
        Error_Handler();
    }

    HAL_NVIC_SetPriority(TIM6_DAC_IRQn, 1U, 0U);
    HAL_NVIC_EnableIRQ(TIM6_DAC_IRQn);
}

int main(void) {
    HAL_Init();
    SystemClock_Config();                               /* Cấu hình chuẩn: TIMCLK(APB1) = 84 MHz */
    GPIO_LED1_Init();
    TIM6_1s_Init();

    __HAL_TIM_CLEAR_FLAG(&htim6, TIM_FLAG_UPDATE);      /* Bước 4: Xóa cờ UIF trước khi bật ngắt */
    if (HAL_TIM_Base_Start_IT(&htim6) != HAL_OK) {      /* Bước 5: Kích hoạt ngắt và bộ đếm */
        Error_Handler();
    }

    while (1) {
        if (s_tim6_1s_flag != 0U) {
            s_tim6_1s_flag = 0U;
            HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);      /* Đảo mỗi 1 s -> chu kỳ chớp LED là 2 s */
        }
    }
}

/* Kiểm tra stm32f4xx_it.c do CubeMX sinh trước khi thêm để tránh trùng định nghĩa vector! */
void TIM6_DAC_IRQHandler(void) {
    HAL_TIM_IRQHandler(&htim6);
}

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM6) {
        s_tim6_1s_flag = 1U;
    }
}
```

> [!NOTE] **Vector dùng chung `TIM6_DAC_IRQn` (RM0090 Rev 21, Table 62 – Position 54):**
> `TIM6` dùng chung vector ngắt `TIM6_DAC_IRQn` với lỗi tràn dưới của `DAC1`/`DAC2`. Khi dự án CubeMX đã sinh sẵn `TIM6_DAC_IRQHandler()` trong `stm32f4xx_it.c`, không định nghĩa trùng ở tệp khác; khi ghép thêm `DAC` ở **Chương 10**, trình phục vụ cần xử lý cả hai nguồn ngắt tương ứng.

#### Bài tập quan sát trên Debugger (`Q7.4`)

| Bài | Khối quan sát | Thao tác trên Debugger | Giá trị mong đợi & Phân tích |
| :-: | :-: | :--- | :--- |
| **Q7.4** | **⑤** | Bước qua `HAL_TIM_Base_Init(&htim6)` và kiểm tra `TIM6->SR` trên *System Viewer / SFRs*. Thử tạm bỏ dòng `__HAL_TIM_CLEAR_FLAG(...)` và đặt breakpoint đầu `HAL_TIM_PeriodElapsedCallback()`. | Ghi nhận trạng thái bit `UIF` ngay sau Init trên phiên bản STM32CubeF4 đang dùng; xác minh nếu `UIF = 1` mà không xóa trước khi `Start_IT()`, CPU sẽ nhảy vào Callback ngay lập tức 1 lần thay vì chờ đủ `1 s`. |

*Bảng 7.18 – Bài khảo sát trạng thái cờ `UIF` sau `HAL_TIM_Base_Init()` trên Debugger (`Q7.4`).*

---

## 7.6 So sánh SysTick và Timer ngoại vi

Bảng 7.19 đối chiếu hai công cụ định thời đã học ở Chương 5 và Chương 7 kèm cột định hướng chọn công cụ:

| Bài toán / Tiêu chí | `SysTick` (Lõi Cortex-M4) | Timer ngoại vi (`TIM1–TIM14`) | Khi nào nên chọn? |
| :--- | :--- | :--- | :--- |
| **Tạo tick hệ thống `1 ms` & quản lý thời gian phần mềm** | Rất phù hợp (24-bit, chuẩn hóa trên mọi Cortex-M) | Có thể thực hiện (ví dụ dùng `TIM6/7` khi FreeRTOS lấy SysTick) | Ưu tiên **`SysTick`** làm trục thời gian HAL `1 ms` |
| **Đếm xung ngoài (Counter)** | Không hỗ trợ | Hỗ trợ trực tiếp (`TIx`, `ETR`, có bộ lọc số) | Bắt buộc dùng **Timer ngoại vi** |
| **Đo chu kỳ, tần số, độ rộng xung (Input Capture)** | Không hỗ trợ | Hỗ trợ phần cứng (`CCRx`) | Bắt buộc dùng **Timer ngoại vi** |
| **Tạo xung PWM / điều khiển động cơ** | Không hỗ trợ trực tiếp | Hỗ trợ 1–4 kênh (kèm Dead-time trên `TIM1`/`TIM8`) | Bắt buộc dùng **Timer ngoại vi** |
| **Tạo ngắt định kỳ độc lập nhiều chu kỳ** | Chỉ có duy nhất 1 bộ | Tới 14 bộ độc lập (16-bit & 32-bit) | Dùng **Timer ngoại vi** để không đụng vào cấu hình SysTick của HAL |

*Bảng 7.19 – Đối chiếu đặc tính và hướng dẫn lựa chọn giữa `SysTick` và Timer ngoại vi.*

**Tình huống lựa chọn thực tế:** Khi dự án đã dùng `SysTick` làm nhịp `1 ms` cho HAL (`HAL_GetTick()`), nhưng ứng dụng cần thêm một kênh đếm xung cảm biến và một chu kỳ điều khiển độc lập `5 ms`, ta phải **phân công các Timer ngoại vi riêng (`TIM2`, `TIM6`)**, tuyệt đối không sửa cấu hình `SysTick` đang nuôi HAL.

---

## 7.7 Thực hành Delay và ngắt chu kỳ bằng CubeMX và HAL

### 7.7.1 Tạo khoảng trễ ngắn bằng cách đọc trực tiếp `CNT`

Trên STM32CubeMX, cấu hình `TIM6` ở hệ thống chuẩn `TIMCLK = 84 MHz`: `Prescaler = 83` (`1 tick = 1 µs`), `Period (ARR) = 9999` (`CNT` chạy từ `0` đến `9999` rồi quay vòng về `0`). Hàm tạo trễ ngắn đọc trực tiếp thanh ghi `CNT`:

```c
/* Giới hạn bắt buộc với ARR = 9999: t_us <= 9999 (KHÔNG được truyền t_us >= 10000!) */
void delay_us(uint16_t t_us) {
    if (t_us == 0U)    { return; }
    if (t_us > 9999U)  { t_us = 9999U; }       /* Chặn cứng theo giới hạn ARR để tránh treo */

    __HAL_TIM_SET_COUNTER(&htim6, 0U);
    while (__HAL_TIM_GET_COUNTER(&htim6) < t_us) {
        /* Chờ CNT đạt tới t_us */
    }
}

void delay_ms(uint16_t t_ms) {
    while (t_ms > 0U) {
        delay_us(1000U);                       /* 1000 <= 9999 -> luôn an toàn */
        t_ms--;
    }
}
```

> [!CAUTION] **Lỗi giới hạn tham số `t_us <= ARR` rất dễ mắc phải:**
> Với `ARR = 9999`, thanh ghi `CNT` chỉ nhận các giá trị từ `0` đến `9999` rồi lập tức quay về `0` — **`CNT` không bao giờ đạt tới `10 000`**! Do đó, điều kiện `while (__HAL_TIM_GET_COUNTER(&htim6) < t_us)` chỉ kết thúc được khi **`t_us <= ARR` (`≤ 9999 µs`)** (truyền `t_us = 10 000` sẽ gây **treo vĩnh viễn**!).
> Ngoài ra, để hàm hoạt động đúng, phải đảm bảo 4 điều kiện: (1) đã gọi `HAL_TIM_Base_Start(&htim6)` trước; (2) `PSC` và `ARR` giữ đúng cấu hình `1 µs/tick`; (3) không có module nào khác thay đổi `CNT`/`ARR` của `TIM6`; và (4) không gọi hàm này bên trong ISR.

### 7.7.2 Tạo ngắt chu kỳ bằng CubeMX và phân biệt chu kỳ LED

Trên STM32CubeMX, cấu hình `TIM6` với `PSC = 8399`, `ARR = 9999` (`T_UEV = 1 s`), tích chọn `TIM6 DAC global interrupt` trong tab **NVIC Settings**, xóa cờ `UIF` rồi gọi `HAL_TIM_Base_Start_IT(&htim6)` như Mục 7.5.5.

> [!IMPORTANT] **Phân biệt chu kỳ ngắt Timer với chu kỳ nhấp nháy của LED:**
> Nếu `TIM6` phát ngắt mỗi **`1 s`** và mỗi lần ngắt ta gọi `HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6)`, thì LED1 sáng `1 s` rồi tắt `1 s` — **chu kỳ sáng–tắt hoàn chỉnh là `2 s` (tần số nhấp nháy `0,5 Hz`)**, không phải `1 Hz`! Muốn LED nhấp nháy chu kỳ `1 s` (`1 Hz`), chu kỳ ngắt đảo trạng thái phải là **`500 ms`** (`ARR = 4999` với `f_CNT = 10 kHz`).

---

## 7.8 Chế độ đếm sự kiện ngoài (External Event Counter)

### 7.8.1 Chế độ Timer, chế độ Counter và vai trò của `PSC`

Timer và Counter dùng chung cùng một mạch đếm `TIMx_CNT`, chỉ khác nhau ở nguồn xung đầu vào `CK_PSC` (Bảng 7.20 và Hình 7.16). **Điểm quan trọng cần bổ sung:** Ở chế độ External Clock, **xung ngoài vẫn có thể đi qua bộ chia tần `TIMx_PSC`** trước khi tăng `TIMx_CNT`:

$$
f_{\text{CNT}} = \frac{f_{\text{EXT}}}{\text{PSC} + 1}
$$

Ví dụ: đưa xung ngoài `1 kHz` vào Timer với `PSC = 9` → cứ mỗi `10` xung đầu vào mới tạo `1` xung `CK_CNT` làm `CNT` tăng thêm `1` (`f_CNT = 100 Hz`). Nếu muốn đếm trực tiếp từng xung `1:1`, đặt `PSC = 0`.

| Tiêu chí | Chế độ Timer | Chế độ Counter (External Clock) |
| :--- | :--- | :--- |
| **Nguồn xung đưa vào `CK_PSC`** | Xung nội `TIMCLK` (`CK_INT`) | Tín hiệu xung từ chân ngoài (`TI1`, `TI2` hoặc `ETR`) |
| **Vai trò bộ chia `PSC`** | Chia `TIMCLK` tạo bước thời gian `T_tick` | Chia số xung ngoài (`PSC = 0` đếm từng xung; `PSC > 0` chia trước) |
| **Ý nghĩa của `TIMx_CNT`** | Thời gian đã trôi qua (`Δt = CNT × T_tick`) | Số xung sự kiện (hoặc nhóm `PSC + 1` xung) đã đếm được |
| **Ứng dụng điển hình** | Tạo trễ, ngắt định kỳ, đo thời gian | Đếm sản phẩm qua cảm biến quang, đo tần số xung ngoài |

*Bảng 7.20 – So sánh chế độ Timer và chế độ Counter (External Clock).*

<div align="center">

![Đường đi tín hiệu từ chân TIx đến xung nhịp bộ đếm CK_PSC theo RM0090 Rev 21 Figure 155](../images/ch07/fig_07_14_ti2_external_clock.png)

*Hình 7.16 – Đường đi của tín hiệu xung ngoài từ chân `TIx` tới đầu vào bộ chia `CK_PSC` (Phỏng theo RM0090 Rev 21, Figure 155 – TI2 external clock connection example, Mục 18.3.3).*

</div>

### 7.8.2 Hai nhóm nguồn xung ngoài: External Clock Mode 1 và Mode 2

Các Timer đa năng (`TIM2–TIM5`) và nâng cao (`TIM1`, `TIM8`) hỗ trợ hai nhóm nhận xung ngoài tách biệt (Bảng 7.21):
- **Nhóm External Clock Mode 1:** Sử dụng bộ điều khiển **Slave Mode (`TIMx_SMCR.SMS = 111b`)** để chọn một trong 4 nguồn `TI1FP1`, `TI2FP2`, `TI1F_ED` (đếm cả hai sườn) hoặc `ETRF`.
- **Nhóm External Clock Mode 2:** Dùng trực tiếp bit **`TIMx_SMCR.ECE = 1`** để chọn chân **`ETR`** làm xung ngoài mà không chiếm các kênh `CH1–CH4` (Hình 7.17).

| Nhóm chế độ | Nguồn xung | Cấu hình `TIMx_SMCR` | Bộ lọc / Chia ngoài | Đặc điểm chính |
| :--- | :--- | :--- | :--- | :--- |
| **External Clock Mode 1** | `TI1FP1` / `TI2FP2` | `SMS = 111b`, `TS = 101b` / `110b` | `IC1F` / `IC2F` | Dùng chân `CH1` / `CH2`; chọn sườn lên hoặc xuống qua `CCxP` |
| **External Clock Mode 1** | `TI1F_ED` | `SMS = 111b`, `TS = 100b` | `IC1F` | Đếm cả sườn lên lẫn sườn xuống (`1` chu kỳ xung tăng `CNT` thêm `2`) |
| **External Clock Mode 1** | `ETRF` | `SMS = 111b`, `TS = 111b` | `ETF`, `ETPS` | Dùng chân `ETR` thông qua khối Slave Mode |
| **External Clock Mode 2** | `ETR` | `ECE = 1` | `ETF`, `ETPS` | Độc lập với 4 kênh `CH1–CH4`; không chiếm kênh Capture/Compare |

*Bảng 7.21 – Phân loại hai nhóm nguồn xung ngoài cho bộ đếm trên STM32F407.*

<div align="center">

![Khối ngõ vào kích ngoài ETR trích từ RM0090 Rev 21 Figure 157](../images/ch07/fig_07_15_etr_input_block.png)

*Hình 7.17 – Khối xử lý ngõ vào kích ngoài `ETR` gồm chọn cực tính `ETP`, bộ chia `ETPS` và bộ lọc số `ETF` (Phỏng theo RM0090 Rev 21, Figure 157, Mục 18.3.3).*

</div>

Cấu hình chân vật lý sang chế độ **Alternate Function (`AF`)** là điều kiện bắt buộc trước khi đếm xung ngoài (Bảng 7.22):

| Timer | Chân `CH1` (`TI1`) | Chân `ETR` | Lưu ý trên Kit F4VE (STM32F407VET6) |
| :--- | :--- | :--- | :--- |
| **`TIM2`** | `PA0` (`AF1`) | `PA0` (`AF1`) hoặc `PA15` (`AF1`) | `PA0` nối sẵn nút `WK_UP` (Active-High), thuận tiện thử nghiệm |
| **`TIM3`** | **`PC6` (`AF2`)** (hoặc `PA6` `AF2`) | `PD2` (`AF2`) | Tránh `PA6` (nối sẵn LED1), chọn **`PC6`** đồng bộ Chương 9 |
| **`TIM4`** | `PB6` (`AF2`) | `PE0` (`AF2`) | Chân mở rộng trên hàng header |
| **`TIM5`** | `PA0` (`AF2`) | Không có | Dùng `AF2` nếu gắn `PA0` sang `TIM5_CH1` |

*Bảng 7.22 – Một số chân ngõ vào xung ngoài tiêu biểu trên Kit F4VE (tra đầy đủ trong Datasheet STM32F407xx).*

### 7.8.3 Bộ lọc số ngõ vào (`Digital Filter`)

Bộ lọc số tại ngõ vào `TIx` (`ICxF[3:0]`) và `ETR` (`ETF[3:0]`) chỉ công nhận mức logic mới khi tín hiệu giữ ổn định trong `N` lần lấy mẫu liên tiếp ở tần số `f_SAMPLING` (tạo từ `f_DTS = TIMCLK / CKD` theo trường `ClockDivision` — Hình 7.18 và Bảng 7.23):

$$
t_{\text{filter}} = \frac{N}{f_{\text{SAMPLING}}}
$$

| `ICxF` / `ETF` | `f_SAMPLING` | `N` | `ICxF` / `ETF` | `f_SAMPLING` | `N` |
| :-: | :--- | :-: | :-: | :--- | :-: |
| `0000` | Không lọc | `—` | `1000` | `f_DTS / 8` | `6` |
| `0001` | `f_CK_INT` | `2` | `1001` | `f_DTS / 8` | `8` |
| `0010` | `f_CK_INT` | `4` | `1010` | `f_DTS / 16` | `5` |
| `0011` | `f_CK_INT` | `8` | `1011` | `f_DTS / 16` | `6` |
| `0100` | `f_DTS / 2` | `6` | `1100` | `f_DTS / 16` | `8` |
| `0101` | `f_DTS / 2` | `8` | `1101` | `f_DTS / 32` | `5` |
| `0110` | `f_DTS / 4` | `6` | `1110` | `f_DTS / 32` | `6` |
| `0111` | `f_DTS / 4` | `8` | `1111` | `f_DTS / 32` | `8` |

*Bảng 7.23 – Bảng tra thông số lấy mẫu của bộ lọc số `ICxF[3:0]` / `ETF[3:0]` (dùng lại ở Chương 9).*

**Điều kiện áp dụng ví dụ thời gian lọc:** Với cấu hình `TIMCLK = 84 MHz` (bus APB1), `CKD = /4` (`f_DTS = 21 MHz`) và mức lọc lớn nhất `1111b` (`f_SAMPLING = 21 MHz / 32 ≈ 0,656 MHz`, `N = 8`), thời gian lọc xấp xỉ **`12,2 µs`**. Thời gian lọc thực tế **phụ thuộc trực tiếp vào `TIMCLK` và `CKD`** (trên Timer APB2 `168 MHz` cùng cài đặt, `t_filter` sẽ ngắn bằng một nửa, khoảng `6,1 µs`).

**Phân biệt bộ lọc số Timer với chống dội nút nhấn:** Bộ lọc số của Timer chỉ dùng để loại bỏ **gai nhiễu điện hẹp cỡ vài µs** (tín hiệu cảm biến, xung số), **không thay thế được debounce nút nhấn cơ khí** (thời gian dội cỡ `5–20 ms`, cần mạch RC + Schmitt Trigger hoặc chống dội phần mềm). Ngoài ra, tần số xung `ETRP` (sau `ETPS`) không được vượt quá `1/4 TIMCLK` theo RM0090 (nếu cao hơn, dùng bộ chia `ETPS` chia 2, 4 hoặc 8 rồi nhân kết quả đếm với hệ số chia).

<div align="center">

![Giản đồ nguyên lý lấy mẫu bộ lọc số ICxF và ETF loại bỏ gai nhiễu hẹp cùng giới hạn chống dội nút nhấn](../images/ch07/fig_07_digital_filter_waveform.png)

*Hình 7.18 – Nguyên lý lấy mẫu `N` lần liên tiếp của bộ lọc số ngõ vào và so sánh phạm vi lọc gai nhiễu (µs) với dội phím cơ khí (ms) (Phỏng theo RM0090 Rev 21, Mục 18.3.3).*

</div>

### 7.8.4 Cấu hình External Counter bằng thanh ghi và bảng kiểm tra 8 bước

Đoạn mã cấu hình `TIM2` (32-bit) nhận xung ngoài trên `PA0` (`AF1`) theo hai cách:

```c
/* Cách 1: External Clock Mode 1 (TI1FP1 trên PA0 - AF1) */
static void TIM2_Counter_Mode1_Init(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;
    (void)RCC->APB1ENR;

    GPIOA->MODER  = (GPIOA->MODER  & ~(3UL << 0)) | (2UL << 0); /* PA0 = Alternate Function (10b) */
    GPIOA->PUPDR &= ~(3UL << 0);                                /* Không kéo nội */
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~(0xFUL << 0)) | (1UL << 0); /* AF1 = TIM2_CH1 */

    TIM2->CCMR1 = (TIM2->CCMR1 & ~(TIM_CCMR1_CC1S | TIM_CCMR1_IC1F))
                | (1UL << TIM_CCMR1_CC1S_Pos)                   /* CC1S = 01b: IC1 nối TI1 */
                | (0xFUL << TIM_CCMR1_IC1F_Pos);                /* Bộ lọc IC1F = 1111b */
    TIM2->CCER &= ~(TIM_CCER_CC1P | TIM_CCER_CC1NP);            /* Bắt sườn lên */
    TIM2->SMCR  = (TIM2->SMCR & ~(TIM_SMCR_TS | TIM_SMCR_SMS))
                | (5UL << TIM_SMCR_TS_Pos)                      /* TS = 101b: TI1FP1 */
                | (7UL << TIM_SMCR_SMS_Pos);                    /* SMS = 111b: External Clock Mode 1 */

    TIM2->PSC = 0U;                                             /* Đếm 1:1 từng xung */
    TIM2->ARR = 0xFFFFFFFFU;                                    /* Tối đa 32-bit */
    TIM2->EGR = TIM_EGR_UG;
    TIM2->SR  = ~TIM_SR_UIF;
    TIM2->CR1 |= TIM_CR1_CEN;
}

/* Cách 2: External Clock Mode 2 (ETR trên PA0 - AF1, không chiếm kênh CH1..CH4) */
static void TIM2_Counter_Mode2_Init(void) {
    /* Bật clock GPIOA, TIM2 và cấu hình PA0 = AF1 giống Cách 1 */
    TIM2->SMCR &= ~(TIM_SMCR_SMS | TIM_SMCR_TS | TIM_SMCR_ETF | TIM_SMCR_ETPS | TIM_SMCR_ETP);
    TIM2->SMCR |= (0xFUL << TIM_SMCR_ETF_Pos) | TIM_SMCR_ECE;   /* ECE = 1, sườn lên, không chia */

    TIM2->PSC = 0U;
    TIM2->ARR = 0xFFFFFFFFU;
    TIM2->EGR = TIM_EGR_UG;
    TIM2->SR  = ~TIM_SR_UIF;
    TIM2->CR1 |= TIM_CR1_CEN;
}
```

Khi `TIM2->CNT` không tăng, sinh viên đối chiếu lần lượt theo **bảng kiểm tra 8 bước** (Bảng 7.24) thay vì phán đoán cảm tính; đồng thời sử dụng **bộ phát xung vuông chuẩn** để kiểm chứng số xung chính xác (nút `WK_UP` chỉ dùng minh họa hiện tượng dội phím):

| Bước | Thanh ghi / Trường cần kiểm tra | Kết quả mong đợi (Mode 1 – `PA0 / TI1FP1`) |
| :-: | :--- | :--- |
| 1 | `RCC->AHB1ENR` (`GPIOAEN`) & `RCC->APB1ENR` (`TIM2EN`) | Cả hai bit bằng `1` |
| 2 | `GPIOA->MODER` bit `[1:0]` | `10b` (Alternate Function) |
| 3 | `GPIOA->AFR[0]` bit `[3:0]` | `0001b` (`AF1`: `TIM2_CH1`) |
| 4 | `TIM2->CCMR1` bit `[1:0]` (`CC1S`) | `01b` (Kênh 1 nối `TI1`) |
| 5 | `TIM2->SMCR` trường `TS` | `101b` (`TI1FP1`) |
| 6 | `TIM2->SMCR` trường `SMS` | `111b` (External Clock Mode 1) |
| 7 | `TIM2->CR1` bit `0` (`CEN`) | `1` (Bộ đếm đang chạy) |
| 8 | Tín hiệu xung vuông đưa vào `PA0` | `TIM2->CNT` tăng đúng `1` đơn vị mỗi sườn lên |

*Bảng 7.24 – Quy trình kiểm tra 8 bước trên Debugger khi chẩn đoán chế độ External Event Counter.*

### 7.8.5 Cấu hình External Counter bằng thư viện HAL

HAL chọn nguồn xung thông qua `HAL_TIM_ConfigClockSource(&htim2, &sClockSourceConfig)` với cấu trúc `TIM_ClockConfigTypeDef` (Bảng 7.25):

| Trường của `TIM_ClockConfigTypeDef` | Giá trị chính | Ý nghĩa |
| :--- | :--- | :--- |
| `ClockSource` | `TIM_CLOCKSOURCE_INTERNAL`, `_TI1`, `_TI2`, `_TI1ED`, `_ETRMODE1`, `_ETRMODE2` | Chọn xung nội hoặc nguồn xung ngoài Mode 1 / Mode 2 |
| `ClockPolarity` | `_RISING` / `_FALLING` / `_BOTHEDGE` (`TIx`) hoặc `_NONINVERTED` / `_INVERTED` (`ETR`) | Chọn sườn tích cực |
| `ClockPrescaler` | `TIM_CLOCKPRESCALER_DIV1`, `_DIV2`, `_DIV4`, `_DIV8` | Bộ chia `ETPS` (chỉ dùng cho `ETR`) |
| `ClockFilter` | `0x0` đến `0xF` | Mã `ICxF`/`ETF` theo Bảng 7.23 |

*Bảng 7.25 – Các trường cấu hình nguồn xung trong `TIM_ClockConfigTypeDef` (STM32CubeF4).*

```c
TIM_HandleTypeDef htim2;

void TIM2_Counter_HAL_Init(void) {
    TIM_ClockConfigTypeDef sClk = {0};

    htim2.Instance               = TIM2;
    htim2.Init.Prescaler         = 0U;
    htim2.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim2.Init.Period            = 10U - 1U;           /* Đếm đủ 10 xung (0..9) thì tràn */
    htim2.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim2.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_Base_Init(&htim2) != HAL_OK) { Error_Handler(); }

    sClk.ClockSource    = TIM_CLOCKSOURCE_ETRMODE2;    /* Hoặc TIM_CLOCKSOURCE_TI1 */
    sClk.ClockPolarity  = TIM_CLOCKPOLARITY_NONINVERTED;
    sClk.ClockPrescaler = TIM_CLOCKPRESCALER_DIV1;
    sClk.ClockFilter    = 0x0FU;
    if (HAL_TIM_ConfigClockSource(&htim2, &sClk) != HAL_OK) { Error_Handler(); }
}
```

> [!NOTE] **Ghi chú kiểm chứng thanh ghi khi dùng `TIM_CLOCKSOURCE_TI1` trong HAL (gắn với `Q7.6`):**
> Sau khi gọi `HAL_TIM_ConfigClockSource()` cho External Clock Mode 1 (`TI1`), sinh viên nên mở Debugger kiểm tra trực tiếp `CC1S` trong `TIM2->CCMR1` cùng `TS`, `SMS` trong `TIM2->SMCR` (theo Bảng 7.24). Nếu kết quả chưa đúng `CC1S = 01b` trên phiên bản `stm32f4xx_hal_tim.c` cụ thể đang sử dụng, hãy đọc mã nguồn hàm `HAL_TIM_ConfigClockSource()` của đúng phiên bản đó để xác nhận nguyên nhân và bổ sung cấu hình kênh phù hợp — không sửa mã theo kiểu thử–sai mù mờ.

### 7.8.6 Ứng dụng đếm đủ 10 xung đảo LED2 và tích lũy tổng số xung

Cấu hình `TIM2` đếm `10` xung (`Period = 9`) trên `PA0`; mỗi lần tràn bật cờ để `main()` đảo LED2 (`PA7`, Active-Low). **Điểm cần phân biệt rõ:** `pulse_in_cycle = __HAL_TIM_GET_COUNTER(&htim2)` chỉ là **giá trị `CNT` hiện tại trong chu kỳ (`0..9`)**, không phải tổng số xung từ lúc khởi động! Muốn biết **tổng số xung đã tích lũy**, phải kết hợp biến đếm số lần tràn `s_overflow_cnt`:

```c
static volatile uint32_t s_overflow_cnt = 0U;   /* Số lần TIM2 đã tràn (mỗi lần = 10 xung) */
static volatile uint8_t  s_batch_event  = 0U;   /* Cờ báo vừa đủ một lô 10 xung */

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM2) {
        s_overflow_cnt++;
        s_batch_event = 1U;
    }
}

/* Trong main(): đọc số xung trong chu kỳ và tính tổng số xung tích lũy */
static uint32_t TIM2_GetTotalPulses(void) {
    uint32_t ovf, cnt;
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    ovf = s_overflow_cnt;
    cnt = __HAL_TIM_GET_COUNTER(&htim2);
    __set_PRIMASK(primask);
    return (ovf * 10U) + cnt;                   /* Tổng = số lần tràn * (ARR + 1) + CNT */
}
```

> [!TIP] **Câu hỏi vận dụng:**
> *Nếu cần đếm tới `100 000` xung bằng một Timer 16-bit có `ARR = 9999` (mỗi chu kỳ `10 000` xung), hãy viết công thức kết hợp `CNT` và biến đếm số lần tràn để tính tổng số xung chính xác, đồng thời nêu trường hợp biên khi `TIM2` vừa tràn đúng vào thời điểm đọc.*

#### Bài tập khảo sát chế độ Counter trên Debugger (`Q7.5–Q7.6`)

| Bài | Khối quan sát | Thao tác thực hiện trên Debugger | Giá trị mong đợi & Yêu cầu phân tích |
| :-: | :-: | :--- | :--- |
| **Q7.5** | **Vùng A, B** (Hình 7.1) | Nạp cấu hình `TIM2` đếm xung ngoài trên `PA0`, chia làm 2 phần tách biệt: **(Phần A)** đưa tín hiệu từ **bộ phát xung vuông chuẩn** (ví dụ 20 xung) vào `PA0`, so sánh `ETR` (1 sườn) với `TI1F_ED` (2 sườn); **(Phần B)** nhấn nút **`WK_UP`** vật lý và quan sát `TIM2->CNT`. | Phần A cho thấy `CNT` tăng chính xác `20` (với `ETR`) và `40` (với `TI1F_ED`). Phần B cho thấy `CNT` có thể nhảy nhiều hơn số lần nhấn do dội tiếp điểm cơ khí — phân biệt rõ **lỗi cấu hình Timer** với **nhiễu tín hiệu đầu vào**. |
| **Q7.6** | **Vùng A** (Hình 7.1) | Dùng HAL cấu hình `TIM2` với `TIM_CLOCKSOURCE_TI1`; đặt breakpoint ngay sau `HAL_TIM_ConfigClockSource()`, đọc `TIM2->CCMR1` (`CC1S`) và `TIM2->SMCR` (`TS`, `SMS`) trên *SFRs*, rồi kích xung vào `PA0`. | Ghi nhận giá trị thực tế của `CC1S`, `TS`, `SMS` trên phiên bản `stm32f4xx_hal_tim.c` đang sử dụng và kiểm chứng `TIM2->CNT` có tăng theo xung hay không. |

*Bảng 7.26 – Hai bài khảo sát Debugger cho chế độ External Event Counter (`Q7.5–Q7.6`).*

### 7.8.7 Lỗi thường gặp ở chế độ Counter

| Hiện tượng | Nguyên nhân chính | Cách khắc phục |
| :--- | :--- | :--- |
| **`CNT` không tăng** | Sai clock, sai mã AF, chưa đặt `SMS = 111b` / `ECE = 1`, chưa bật `CEN`, hoặc thiếu `CC1S = 01b` | Kiểm tra tuần tự đủ 8 bước ở Bảng 7.24 |
| **Đếm nhiều hơn số lần nhấn nút** | Dội tiếp điểm cơ khí vượt xa thời gian lọc µs của Timer | Dùng bộ phát xung khi kiểm chuẩn; thêm mạch RC + Schmitt Trigger hoặc chống dội phần mềm |
| **`CNT` tăng gấp đôi số xung** | Chọn `TI1F_ED` hoặc `TIM_CLOCKPOLARITY_BOTHEDGE` (đếm 2 sườn) | Đổi sang `TI1FP1` / `ETR` bắt 1 sườn |
| **Mất xung ở tần số ngoài cao** | `f_ETRP > TIMCLK / 4` hoặc thời gian lọc dài hơn độ rộng xung | Bật bộ chia `ETPS` hoặc giảm giá trị `ICxF`/`ETF` |
| **Đếm lệch 1 xung khi tràn** | Quên quy tắc `Period = N - 1` | Đặt `Period = số xung cần đếm - 1` |

*Bảng 7.27 – Chẩn đoán lỗi thường gặp khi cấu hình External Event Counter.*

---

## 7.9 Các ứng dụng điển hình và Đọc thêm

### 7.9.1 Tạo khoảng trễ Polling và định thời bằng ngắt
Để tạo khoảng thời gian `500 ms` với `TIM6` (`TIMCLK = 84 MHz`), đặt `PSC = 8399` (`f_CNT = 10 kHz`) và `ARR = 4999`. Cần phân biệt: dùng Polling (`while (!(SR & UIF))`) làm CPU bị khóa suốt `500 ms`, còn dùng **ngắt chu kỳ** giúp CPU tiếp tục xử lý các công việc khác trong `main()` — không phải bài toán tạo trễ nào cũng nên dùng hàm Delay chặn.

### 7.9.2 Ngắt chu kỳ (Periodic Interrupt) theo mức độ tăng dần
Các bài toán chuẩn trong phạm vi học phần cơ sở (không đưa quét LED 7 đoạn hay đọc ADC thuộc học phần ghép nối vào phần bắt buộc):
1. Đảo LED1 (`PA6`) định kỳ mỗi `500 ms` (chu kỳ sáng–tắt `1 s`).
2. Duy trì bộ đếm thời gian hoạt động (uptime theo giây/phút).
3. Tạo cờ sự kiện định kỳ cho các tác vụ nền trong `main()`.
4. Tổ chức nhiều tác vụ với các chu kỳ khác nhau (ví dụ `10 ms`, `100 ms`, `1 000 ms`).

### 7.9.3 Đo thời gian thực thi (Stopwatch)
Dùng một Timer chạy tự do (ví dụ `TIM2` 32-bit, `PSC = 83` → `T_tick = 1 µs`), đọc giá trị `CNT` trước và sau đoạn mã cần đo:

$$
\Delta \text{CNT} = \text{CNT}_{\text{end}} - \text{CNT}_{\text{start}}, \qquad \Delta t = \Delta \text{CNT} \times T_{\text{tick}}
$$

- Với `TIM2` 32-bit (`ARR = 0xFFFFFFFF`), phép trừ không dấu 32-bit `(uint32_t)(end - start)` tự xử lý chính xác ngay cả khi `CNT` quay vòng qua `0xFFFFFFFF` (miễn khoảng đo nhỏ hơn `2³² µs ≈ 71,5` phút); với Timer 16-bit có tràn phải xử lý theo modulo `(ARR + 1)`.
- Lưu ý: **WCET (*Worst-Case Execution Time*)** là thời gian thực thi trong **trường hợp xấu nhất** (nhánh rẽ dài nhất, tải dữ liệu cực đại, xét cả ảnh hưởng ngắt), nên không thể kết luận WCET chỉ từ một lần đo đơn lẻ.

### 7.9.4 Chia việc bằng nhiều Timer theo mô hình hướng sự kiện
Khi chưa dùng RTOS, ta có thể phân công nhiều Timer độc lập (ví dụ `TIM6` chu kỳ `1 ms` cho quét nút nhấn, `TIM7` chu kỳ `100 ms` cho cập nhật trạng thái LED/tín hiệu, `TIM2` đếm xung ngoài). Tuy nhiên, **kế thừa trực tiếp nguyên tắc Chương 6**, mọi hàm ngắt Timer **chỉ ghi nhận sự kiện hoặc tăng bộ đếm thời gian**, còn toàn bộ logic xử lý nghiệp vụ dài được thực hiện trong vòng lặp `main()`.

### 7.9.5 Đọc thêm: Giới thiệu kiến trúc Advanced-Control Timer (`TIM1`, `TIM8`)

Hai bộ `TIM1` và `TIM8` (bus APB2, Hình 7.19) kế thừa toàn bộ General-Purpose Timer và bổ sung 4 khối phần cứng phục vụ điều khiển động cơ ba pha và biến đổi công suất:
1. **Bộ đếm lặp (`TIMx_RCR`, 8-bit):** Chỉ phát `UEV` sau `RCR + 1` lần tràn liên tiếp.
2. **Ba cặp kênh bù đối xứng (`CH1N`–`CH3N`):** Lái đồng bộ van trên và van dưới trong mạch cầu công suất.
3. **Mạch chèn thời gian chết (`Dead-Time Generator` trong `TIMx_BDTR`):** Chèn khoảng trễ an toàn chống trùng dẫn van công suất.
4. **Ngõ vào sự cố (`BKIN`) và bit cho phép ngõ ra chính (`MOE`):** Khi xảy ra sự cố trên `BKIN`, **phản ứng của ngõ ra được xác định bởi cấu hình Break, trạng thái bit `MOE` và các bit điều khiển mức rỗi (`OSSI`/`OSSR`/`OISx`) tương ứng** trong `TIMx_BDTR`/`CR2`. *(Cách cấu hình chi tiết `MOE`, `DTG` và `BKIN` sẽ được khảo sát trong bối cảnh thực tế ở Chương 8 khi học PWM.)*

<div align="center">

![Sơ đồ khối phần cứng Advanced-Control Timer TIM1 và TIM8 trích từ RM0090 Rev 21 Figure 86](../images/ch07/fig_07_17_advanced_timer_block.png)

*Hình 7.19 – Sơ đồ khối phần cứng của Advanced-Control Timer `TIM1`/`TIM8` (Đọc thêm; Phỏng theo RM0090 Rev 21, Chapter 17, Figure 86).*

</div>

---

## 7.10 Tổng kết và lỗi thường gặp

### 7.10.1 Tóm tắt kiến thức và liên kết Chương 7 → Chương 8 → Chương 9

Chương 7 đã hoàn thiện trọn vẹn **Vùng A và Vùng B** trên Bản đồ Timer (Hình 7.20):

<div align="center">

![Bản đồ Timer tổng kết Chương 7 tô vùng A và B đã hoàn thành](../images/ch07/fig_07_summary_roadmap.png)

*Hình 7.20 – Bản đồ Timer tổng kết Chương 7: hoàn thành Vùng A (Nguồn xung & `PSC`) và Vùng B (Time-Base Unit); làm nền tảng trực tiếp cho Chương 8 (Vùng C) và Chương 9 (Vùng D) (Phỏng theo RM0090 Rev 21, Figure 134).*

</div>

- **Quy tắc `TIMCLK`:** Khi `APB Prescaler = 1` thì `TIMCLK = PCLK`; khi `APB Prescaler > 1` thì `TIMCLK = 2 × PCLK`. Ở **cấu hình chuẩn của giáo trình (`HCLK = 168 MHz`)**, APB1 Timers nhận `84 MHz` và APB2 Timers nhận `168 MHz` — luôn kiểm tra `RCC->CFGR` cho cấu hình thực tế của từng dự án.
- **Time-Base Unit (`PSC`, `CNT`, `ARR`, `UEV`, `UIF`):** Với chế độ đếm biên chuẩn, `T_UEV = (PSC + 1)(ARR + 1) / TIMCLK`. `PSC` luôn có đệm Shadow; `ARR` đệm khi `ARPE = 1`. Trên Basic Timer, đặt `ARR = 0` khi chờ `UIF` sẽ khóa bộ đếm (RM0090 Mục 20.4.8).
- **Phân biệt `UEV → UIF → UIE → NVIC → ISR`:** Cờ `UIF` chỉ là 1 bit trạng thái (ghi `0` để xóa); trong HAL luôn kiểm tra `htim->Instance` trong Callback và tách xử lý dài về `main()`.
- **External Event Counter:** Hỗ trợ Mode 1 (`TIx`, `ETRF`) và Mode 2 (`ETR`); xung ngoài vẫn đi qua `PSC` (`f_CNT = f_EXT / (PSC + 1)`); bộ lọc số loại nhiễu cỡ µs (phụ thuộc `TIMCLK` và `CKD`), không thay thế debounce nút nhấn.

> [!IMPORTANT] **Liên kết xuyên suốt Chương 7 – Chương 8 – Chương 9:**
> **PWM và Input Capture không phải là hai bộ Timer riêng biệt** — chúng là các chức năng xây dựng trực tiếp trên 4 kênh Capture/Compare của cùng một General-Purpose Timer sau khi đã nắm vững khối Time-Base ở Chương 7 (Bảng 7.28):

| Chương | Trọng tâm kỹ thuật (Khung 5 buổi cụm Timer) | Nền tảng phần cứng sử dụng |
| :--- | :--- | :--- |
| **Chương 7** *(Buổi 9–10)* | **Timer cơ bản & đa năng:** `TIMCLK`, `PSC`, `CNT`, `ARR`, `UEV/UIF`, `ARPE` & External Counter | Vùng A & Vùng B (tạo thước đo thời gian / đếm sự kiện) |
| **Chương 8** *(Buổi 11–12)* | **Output Compare & PWM:** `Compare Match`, các chế độ `OCxM` (`Toggle`, `PWM1/2`), `CCxP`, `CCR Preload` | Vùng C — nhánh đầu ra (`CPU → CCRx` so sánh với `CNT`) |
| **Chương 9** *(Buổi 13)* | **Input Capture & Đo lường tín hiệu:** `ICxF`, `CCxP/CCxNP`, `ICxPSC`, `CCxIF/CCxOF`, đo `T`/`f`/Duty & xử lý tràn | Vùng D — nhánh đầu vào (sự kiện ngoài chốt `CNT → CCRx`) |

*Bảng 7.28 – Mạch liên kết kiến thức giữa Chương 7, Chương 8 và Chương 9.*

### 7.10.2 Bảng tổng hợp lỗi thường gặp toàn chương

| STT | Hiện tượng | Nguyên nhân gốc | Cách khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | **`CNT` luôn bằng `0`** | Chưa bật clock `RCC->APBxENR` hoặc chưa bật `CEN` | Bật clock và gọi `HAL_TIM_Base_Start()` hoặc ghi `CEN = 1` |
| 2 | **Treo trong `Delay_us(1)` (Basic Timer chờ `UIF`)** | `ARR = 0` khóa bộ đếm Basic Timer (RM0090 20.4.8) | Giữ `ARR >= 1` (`us >= 2`) hoặc dùng phương pháp đọc `CNT` tự do |
| 3 | **Treo trong `delay_us()` kiểu đọc `CNT`** | Truyền tham số `t_us > ARR` (ví dụ `10 000` khi `ARR = 9999`) | Chặn cứng điều kiện `t_us <= ARR` |
| 4 | **Chu kỳ ngắt sai gấp đôi** | Lấy `PCLK` thay cho `TIMCLK = 2 × PCLK` (khi APB prescaler `> 1`) | Kiểm tra `RCC->CFGR` và tính đúng `TIMCLK` |
| 5 | **Chu kỳ lệch 1 tick** | Quên trừ `1` khi nạp `PSC`, `ARR` | Luôn nạp `PSC = hệ số chia - 1`, `ARR = số bước - 1` |
| 6 | **Callback chạy ngay lúc `Start_IT()`** | Cờ `UIF` vẫn bằng `1` sau `HAL_TIM_Base_Init()` | Xóa cờ `__HAL_TIM_CLEAR_FLAG(&htim, TIM_FLAG_UPDATE)` trước `Start_IT()` |
| 7 | **Mất chu kỳ tràn khi Polling `Delay_ms()`** | Dùng 1 bit `UIF` đại diện cho nhiều lần tràn khi CPU bị trì hoãn lâu hơn `1 ms` | Dùng ngắt Timer + bộ đếm sự kiện thay vì Polling dài |
| 8 | **Hỏng khoảng trễ khi nhiều module dùng chung `TIM6`** | Không quản lý quyền sở hữu độc quyền tài nguyên Timer | Phân công rõ mỗi Timer cho 1 chủ sở hữu duy nhất |
| 9 | **Nhầm tần số LED nhấp nháy gấp đôi thực tế** | Nhầm chu kỳ ngắt `T_UEV` với chu kỳ dạng sóng đầy đủ `T_out = 2 × T_UEV` khi Toggle | Đặt `T_UEV = T_LED / 2` khi dùng lệnh Toggle |
| 10 | **Xung ngoài không tăng `CNT`** | Sai `AF`, sai `CC1S`, sai `TS`/`SMS` hoặc `ECE` | Đối chiếu đủ 8 bước ở Bảng 7.24 và bài `Q7.6` |

*Bảng 7.29 – Tổng hợp 10 lỗi kỹ thuật thường gặp nhất khi lập trình Timer trên STM32F407 (xem thêm Phụ lục C, Bảng C.4).*

---

## 7.11 Câu hỏi và bài tập phân tầng

*Đáp án và gợi ý giải chi tiết nằm ở Phụ lục B (mục B.7).*

### Mức 1 – Kiến thức bắt buộc: Hiểu và tính toán Time-Base

#### A. Câu hỏi trắc nghiệm nhanh

**Câu 1.** Với `SYSCLK = 168 MHz`, `APB1 Prescaler = /4`, tần số xung nhịp cấp cho `TIM6` (`TIMCLK`) là:
- A. `42 MHz` | B. `84 MHz` | C. `168 MHz` | D. `21 MHz`

**Câu 2.** Hai bộ Timer có độ rộng thanh ghi `CNT` và `ARR` bằng `32-bit` trên STM32F407 là:
- A. `TIM1` và `TIM8` | B. `TIM3` và `TIM4` | C. `TIM2` và `TIM5` | D. `TIM6` và `TIM7`

**Câu 3.** Với `TIMCLK = 84 MHz`, nạp `TIM6->PSC = 8399` và `TIM6->ARR = 9999`, chu kỳ tràn `T_UEV` là:
- A. `0,5 s` | B. `1,0 s` | C. `2,0 s` | D. `0,1 s`

**Câu 4.** Nếu `TIM6` ngắt mỗi `1 s` và trong ISR ta đảo trạng thái `PA6`, chu kỳ sáng–tắt hoàn chỉnh của LED1 là:
- A. `0,5 s` | B. `1,0 s` | C. `2,0 s` | D. `4,0 s`

**Câu 5.** Khi `ARPE = 1`, giá trị mới ghi vào `TIMx_ARR` chuyển sang tầng hoạt động khi nào?
- A. Ngay ở xung `CK_PSC` kế tiếp | B. Khi xảy ra sự kiện cập nhật `UEV` | C. Khi tắt `CEN` | D. Khi Reset chip

**Câu 6.** Trong chế độ đếm lên, xung nhịp nào trực tiếp làm thanh ghi `TIMx_CNT` tăng thêm `1` đơn vị?
- A. `HCLK` | B. `PCLK1` | C. `CK_PSC` | D. `CK_CNT` (sau bộ chia `PSC`)

**Câu 7.** Thao tác nào xóa cờ `UIF` theo đúng cơ chế `rc_w0` trong HAL?
- A. `__HAL_TIM_CLEAR_FLAG(&htim6, TIM_FLAG_UPDATE)` | B. `TIM6->SR = TIM_SR_UIF;` | C. `TIM6->SR \|= TIM_SR_UIF;` | D. Đọc `TIM6->CNT`

**Câu 8.** Trong chế độ External Clock Mode 1, trường `SMS[2:0]` của `TIMx_SMCR` đặt bằng:
- A. `100b` | B. `101b` | C. `110b` | D. `111b`

**Câu 9.** Trường `ClockDivision` (`CKD`) trong `TIM_Base_InitTypeDef` có vai trò gì?
- A. Chia tốc độ đếm `f_CNT` | B. Chia xung `f_DTS` cho bộ lọc số ngõ vào và Dead-time | C. Chia tần bus APB | D. Nhân đôi `TIMCLK`

**Câu 10.** Giá trị mới ghi vào `TIMx_PSC` có hiệu lực khi nào?
- A. Ngay lập tức | B. Tại sự kiện cập nhật `UEV` (tràn hoặc `EGR.UG = 1`) | C. Khi `CEN = 0` | D. Khi gọi `HAL_TIM_Base_Stop()`

**Câu 11.** Bộ lọc số ngõ vào của Timer có thay thế được chống dội phím cơ khí không?
- A. Có, lọc được tới `50 ms` | B. Không, vì thời gian lọc chỉ cỡ µs (tùy `TIMCLK` và `CKD`) | C. Chỉ khi `ICxF = 0` | D. Chỉ khi dùng `ETR`

#### B. Bài tập tính toán và phân tích (theo trình tự từ cơ bản đến Counter)

1. **Bài 1 (Xác định `TIMCLK`):** Cho hai cấu hình: (a) `HCLK = 168 MHz`, `PPRE1 = /4`, `PPRE2 = /2`; (b) `HCLK = 84 MHz`, `PPRE1 = /1`, `PPRE2 = /2`. Xác định `PCLK` và `TIMCLK` cho `TIM6`, `TIM2` và `TIM9` ở từng cấu hình.
2. **Bài 2 (Tính `PSC` và `ARR`):** Với `TIM6` (`TIMCLK = 84 MHz`), lập bảng thông số `PSC`, `f_CNT`, `T_tick`, `ARR` cho các chu kỳ `1 ms`, `10 ms`, `100 ms` và `1 s`.
3. **Bài 3 (Phân tích `UEV/UIF/UIE` & `ARPE`):** Giải thích vì sao xảy ra `UEV` không đồng nghĩa CPU chắc chắn vào ISR; phân tích hiện tượng xảy ra khi đổi `ARR` từ `9999` xuống `4999` lúc `CNT = 7000` ở cả hai trường hợp `ARPE = 0` và `ARPE = 1`.
4. **Bài 4 (Giới hạn `delay_us`):** Giải thích vì sao với `ARR = 9999`, truyền `t_us = 10 000` vào hàm `delay_us()` (Mục 7.7.1) làm vòng lặp treo vĩnh viễn.
5. **Bài 5 (Timer 16-bit vs 32-bit):** Tính `PSC` và `ARR` cho `TIM3` (16-bit, `84 MHz`) tạo chu kỳ `2 s`; phân tích lợi thế của `TIM2`/`TIM5` (32-bit) khi đếm xung cảm biến lưu lượng chạy liên tục nhiều ngày.
6. **Bài 6 (Bộ lọc số & `ETPS`):** Với `TIMCLK = 84 MHz`, `CKD = 01b` (`/2`), `ICxF = 1011b` (Bảng 7.23), tính `t_filter` và xét xem xung rộng `2 µs` có được công nhận không. Nếu tín hiệu `30 MHz` đưa vào `TIM2_ETR` (`TIMCLK = 84 MHz`), có đếm trực tiếp được không? Chọn `ETPS` phù hợp.

### Mức 2 – Thực hành lập trình và kiểm chứng Debugger (`TH1–TH7`)

Sinh viên thực hiện tuần tự 7 bài thực hành cốt lõi (Bảng 7.30) trên **Kit F4VE**, kết hợp hoàn thành đủ **`Q7.1–Q7.7`**:

| Mã bài *(Chuỗi `T7`)* | Yêu cầu thực hành | Kết quả & Kiểm chứng bắt buộc |
| :-: | :--- | :--- |
| **TH1** *(T7.1–T7.2)* | Tính `PSC`/`ARR` cho `1 ms`, `10 ms`, `100 ms`; dùng CMSIS cấu hình `TIM3` (`1 ms`) và `TIM6` (`1 MHz`) tạo `Delay_ms()` Polling | Hoàn thành `Q7.1–Q7.2`; giải thích rõ vì sao chọn `PSC`, `ARR` và nhấp nháy LED1 (`PA6`) / LED2 (`PA7`) mỗi `500 ms` |
| **TH2** *(T7.3–T7.5)* | Dùng CMSIS cấu hình `TIM6` tạo ngắt định kỳ `10 ms` (đếm `100` lần đảo LED1 mỗi `1 s`) | Quan sát `CNT` tăng, cờ `UIF`, bit `DIER.UIE` và `NVIC->ISER` trên Debugger |
| **TH3** *(T7.6)* | Dùng STM32CubeMX + HAL cấu hình `TIM6` ngắt `1 s` đảo LED1 (cờ sự kiện xử lý ở `main()`); so sánh Polling và Interrupt | Hoàn thành `Q7.4`; đối chiếu thanh ghi giữa HAL và CMSIS và đánh giá cách lấy sự kiện |
| **TH4** | Khi `TIM6` đang chạy với `ARR = 9999`, đổi `ARR = 4999` tại `CNT ≈ 7000` | Hoàn thành `Q7.3`; nộp bảng so sánh `ARPE = 0` và `ARPE = 1` |
| **TH5** | Dùng `TIM2` (32-bit, `1 µs/tick`) làm Stopwatch đo thời gian thực thi một đoạn mã tính toán | Ghi `CNT_start`, `CNT_end`, `Δt` và giải thích ảnh hưởng của mức tối ưu biên dịch |
| **TH6** | Cấu hình `TIM2` đếm xung ngoài trên `PA0` (`ARR = 9`, đủ 10 xung đảo LED2 `PA7`) | Hoàn thành `Q7.5` (bộ phát xung + nút `WK_UP`) và `Q7.6` (kiểm tra `CC1S`, `SMCR`) |
| **TH7** | Cấu hình `TIM6` / `TIM3` ngắt `1 ms` đảo một chân GPIO trên hàng header | Hoàn thành `Q7.7`: đo sóng trên Oscilloscope/Logic Analyzer xác nhận `T = 2 ms` (`500 Hz`) và nhận xét độ trễ ISR |

*Bảng 7.30 – Bảy bài thực hành lập trình và kiểm chứng Debugger trọng tâm Chương 7 (`TH1–TH7`).*

### Mức 3 – Mở rộng: Phân tích và thiết kế hệ thống

1. **Bài mở rộng 1 – Bộ đếm sản phẩm từ cảm biến quang:** Dùng `TIM2` (External Clock Mode 2 trên `PA0`) đếm xung sản phẩm; cứ đủ `N` sản phẩm (ví dụ `20` xung) phát sự kiện cho `main()` tăng bộ đếm thùng hàng, đảo LED báo và tính tổng số sản phẩm qua `s_overflow_cnt * N + CNT`.
2. **Bài mở rộng 2 – Tần số kế dùng 2 Timer:** Dùng `TIM2` (`PA0`, External Clock Mode 2, `ARR = 0xFFFFFFFF`) đếm xung vào và `TIM3` tạo cửa sổ thời gian chính xác `1 s`. Khi `TIM3` tràn, ghi nhận `TIM2->CNT` (chính là tần số `Hz`), xóa `TIM2->CNT = 0` và đẩy kết quả ra `main()` (xem trên *Watch Window*).
3. **Bài mở rộng 3 – So sánh Stopwatch bằng `SysTick` và `TIM2`:** Đo cùng một hàm tính toán bằng `SysTick->VAL` (Chương 5) và bằng `TIM2->CNT` (`1 µs/tick`), so sánh tầm đo tối đa, độ phân giải và mức độ ảnh hưởng đến HAL Time-Base.
4. **Bài mở rộng 4 – Phân tích đánh đổi độ phân giải và tầm đo:** Phân tích định lượng ảnh hưởng của `TIMCLK` và giá trị `PSC` đến bước phân giải `T_tick` và khoảng đo tối đa `T_max` cho cả Timer 16-bit và 32-bit.

---

## 7.12 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual Rev 21 (June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*:
   - Chapter 7 (*Reset and clock control – RCC*): Figure 16 (Clock tree), quy tắc xung nhịp Timer theo APB Prescaler.
   - Chapter 12 (*Interrupts and events*): Table 62 (Vector table – Position 54: `TIM6_DAC`).
   - Chapter 17 (*Advanced-control timers TIM1 and TIM8*): Figure 86, Mục 17.4.
   - Chapter 18 (*General-purpose timers TIM2 to TIM5*): Figure 134, Mục 18.3.2, Mục 18.3.3 (Figure 155, Figure 157), Mục 18.4.
   - Chapter 19 (*General-purpose timers TIM9 to TIM14*): Mục 19.4–19.5.
   - Chapter 20 (*Basic timers TIM6 and TIM7*): Figure 203, Mục 20.4.1 (`TIMx_CR1`), 20.4.7 (`TIMx_PSC`), 20.4.8 (`TIMx_ARR` – lưu ý `ARR = 0`), 20.4.9.
2. STMicroelectronics, *Datasheet STM32F407xx (biến thể STM32F407VET6, LQFP100)*: Bảng *Alternate function mapping* và *Characteristics of TIMx*.
3. STMicroelectronics, *UM1725: Description of STM32F4 HAL and Low-layer drivers* & *STM32CubeF4 MCU Package (`v1.27.x / v1.28.x`)* — `stm32f4xx_hal_tim.c/.h`.
4. Sơ đồ nguyên lý Kit STM32F407VET6 (F4VE): `LED1` (`D1 – PA6`), `LED2` (`D3 – PA7`) Active-Low; `WK_UP` (`PA0`) Active-High (`TIM2_CH1`/`TIM2_ETR`, `AF1`); chân `PC6` (`AF2`) cho `TIM3_CH1`.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab 07A - Dinh thoi Timer tao ngat chu ky 1s Bare-metal va HAL|Lab 07A: Định thời Timer tạo ngắt chu kỳ 1s Bare-metal và HAL]]** để thực hành tính `PSC`/`ARR`, tạo ngắt chu kỳ `1 s` và kiểm chứng sóng GPIO trên thiết bị đo.
> - Xem **[[Lab 07B - Dem su kien ngoai Counter Event dung Timer|Lab 07B: Đếm sự kiện ngoài Counter Event dùng Timer]]** để cấu hình `TIM2` ở chế độ External Clock đếm xung ngoài và khảo sát `Q7.5–Q7.6`.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 06 - Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI|← Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 08 - Điều chế độ rộng xung PWM và Ứng dụng|Chương 8: Output Compare và Điều chế độ rộng xung (PWM) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_07 #timer #counter #time_base #hal #bare_metal #debugger
