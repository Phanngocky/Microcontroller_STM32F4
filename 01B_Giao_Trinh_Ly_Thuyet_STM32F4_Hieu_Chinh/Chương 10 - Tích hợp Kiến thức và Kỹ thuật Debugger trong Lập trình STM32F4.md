> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 09 - Input Capture và Đo lường Tín hiệu|← Chương 9: Input Capture và Đo lường Tín hiệu]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Phụ lục B - Ngân hàng Đáp án và Hướng dẫn Giải bài tập|Phụ lục B: Ngân hàng Đáp án →]]

---

# Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger trong Lập trình STM32F4

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Là chương tổng hợp kết thúc học phần **Cơ sở Vi điều khiển STM32F4**, chương này được xây dựng theo **hai trục kiến thức song song** (khoảng 50% thiết kế hệ thống tích hợp và 50% kỹ thuật Debugger & phân tích lỗi):
> 1. **Trục Tích hợp hệ thống:** Phân tích yêu cầu, phân rã chức năng, thiết kế máy trạng thái hữu hạn (**FSM**), tổ chức chương trình mô-đun phối hợp **GPIO, EXTI/NVIC, Timer, Output Compare và PWM** trên **Kit F4VE (`STM32F407VET6`)** theo cơ chế sự kiện không chặn.
> 2. **Trục Kỹ thuật Debugger và Phân tích lỗi:** Từ kiến trúc phần cứng **SWD / ST-LINK**, thiết lập môi trường gỡ lỗi, ba cấp độ Debug (*mã nguồn → phần cứng → hệ thống*), quan sát **Watch, CPU Registers, Peripheral SFRs, Memory Browser, Call Stack**, đến quy trình **gỡ lỗi 6 bước dựa trên giả thuyết**, bộ **8 bài tập cài lỗi chủ đích (`DBG-01` đến `DBG-08`)** và **mẫu báo cáo Debugger bắt buộc**.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có thể:
> 1. Phân tích bài toán nhúng đa ngoại vi, phân rã chức năng, xây dựng **sơ đồ trạng thái (FSM)** và tổ chức chương trình theo kiến trúc mô-đun không chặn (`ISR` ghi nhận sự kiện → `main()` xử lý trạng thái và cập nhật đầu ra).
> 2. Phối hợp chính xác **GPIO, EXTI/NVIC, Timer và PWM** trên Kit F4VE; hiểu đúng ngữ nghĩa `volatile`, giới hạn của cờ nhị phân, cơ chế xóa cờ **`W1C` (ghi `1`)** của `EXTI->PR` so với **`W0C` (ghi `0`)** của `TIMx->SR`.
> 3. Phân biệt rạch ròi **Build – Download/Flash – Debug**, sử dụng thành thạo công cụ Debugger ở **Cấp độ 1 (mã nguồn)**, **Cấp độ 2 (thanh ghi CPU/ngoại vi & bộ nhớ)** và bước đầu triển khai **Cấp độ 3 (phân tích lỗi phối hợp hệ thống)**.
> 4. Vận dụng **quy trình phân tích lỗi 6 bước dựa trên giả thuyết và bằng chứng thanh ghi**, tránh sửa mã nguồn theo cảm tính; hiểu rõ các giới hạn của Debugger (ảnh hưởng Breakpoint trong ISR, tối ưu hóa trình biên dịch Debug/Release, Debug Freeze và tác dụng phụ khi đọc/ghi thanh ghi).
> 5. Hoàn thành ứng dụng tích hợp điều khiển LED theo trạng thái và lập **báo cáo phân tích lỗi Debugger** có đầy đủ bằng chứng cho các bài tập cài lỗi `DBG-01` đến `DBG-08`.

> [!NOTE] **Kiến thức kế thừa từ Chương 1 đến Chương 9**
> - **Chương 1–3:** Bản đồ bộ nhớ `Base + Offset`, xung nhịp hệ thống `168 MHz` (`APB1 TIMCLK = 84 MHz`), con trỏ thanh ghi CMSIS và từ khóa `volatile`.
> - **Chương 4–6:** Cấu hình chân GPIO (`MODER`, `PUPDR`, `AFR`, `ODR`/`BSRR`), cực tính Kit F4VE (`LED D1 = PA6`, `LED D3 = PA7` Active-Low; `K0 = PE4`, `K1 = PE3` Active-Low), `SysTick`, `NVIC` và ngắt ngoài `EXTI`.
> - **Chương 7–9:** Khối Time-Base (`TIM6`, `TIM3`), Output Compare, PWM Mode 1/2, cực tính `CCxP`, Preload `OCxPE` và kiểm chứng tín hiệu thực tế.


> [!IMPORTANT] **Quy ước phần cứng và gán chân chuẩn của Board Kit STM32F407VET6 (F4VE)**
> Toàn bộ mã nguồn, ví dụ minh họa, bài thực hành tổng hợp (`10.1–10.4`) và bộ bài tập cài lỗi Debugger (`DBG-01` đến `DBG-08`) trong Chương 10 sử dụng thống nhất cấu hình phần cứng của **Kit F4VE (`STM32F407VET6`, LQFP100)**:
> - **Nguồn xung nhịp chuẩn:** Thạch anh ngoài `HSE = 8 MHz`, xung hệ thống `SYSCLK = HCLK = 168 MHz`, `PCLK1 = 42 MHz` → **`TIMCLK (APB1) = 84 MHz`** (`TIM3`, `TIM6`); `PCLK2 = 84 MHz` → **`TIMCLK (APB2) = 168 MHz`**.
> - **Lưu ý chân ngoại vi onboard cần tránh xung đột khi mở rộng:** `PB0`, `PB3–PB5` (Flash W25Q16); `PB1` (đèn nền TFT); `PB6–PB8` (header nRF24L01); nhóm Port D/E (bus FSMC khi cắm màn hình TFT). Luôn kiểm tra sơ đồ phiên bản bo mạch thực tế trước khi đấu nối ngoại vi ngoài.

| Chân MCU | Linh kiện / Giao tiếp trên Kit F4VE | Cấu hình điện & Chế độ | Vai trò trong ứng dụng & Debug Chương 10 |
| :-: | :--- | :--- | :--- |
| **`PA6`** | **LED D1** (Onboard) | Active-Low (Sink, `0 V` sáng), `AF2` (`TIM3_CH1`) | Ngõ ra **PWM `1 kHz`** điều khiển độ sáng (`CC1P = 1`) |
| **`PA7`** | **LED D3** (Onboard) | Active-Low (Sink, `0 V` sáng), GPIO Output | Đèn báo trạng thái hệ thống (`RUN`: sáng, `STOP`: tắt) |
| **`PE4`** | **Nút nhấn `K0`** (Onboard) | Active-Low (`Pull-up`), `EXTI4` sườn xuống | Chuyển đổi trạng thái **`RUN ↔ STOP`** |
| **`PE3`** | **Nút nhấn `K1`** (Onboard) | Active-Low (`Pull-up`), `EXTI3` sườn xuống | Chuyển đổi chế độ **`MODE 1 ↔ MODE 2`** |
| **`PA0`** | **Nút nhấn `WK_UP`** (Onboard) | Active-High (`Pull-down`), `EXTI0` sườn lên | Dùng cho bài tập mở rộng (`Bài 10.2`: đổi tốc độ Fade) |
| **`PA13`, `PA14`** | **Cổng Debug SWD** (`SWDIO`, `SWCLK`) | Mặc định `AF0` kết nối **ST-LINK V2** | **Tuyệt đối không cấu hình đè làm GPIO thường** khi Debug |

*Bảng 10.1 – Quy ước gán chân chuẩn của Board Kit STM32F407VET6 (F4VE) áp dụng xuyên suốt Chương 10.*

---

> [!NOTE] **Kiến thức tiên quyết và vai trò tổng kết (Buổi 14):**
> - **Kế thừa toàn học phần (`Chương 01–09`):** Bản đồ bộ nhớ & Clock Tree (Ch.01–02); con trỏ, `volatile`, tổ chức mô-đun `.h/.c` (Ch.03); GPIO Kit F4VE (Ch.04); trục thời gian không chặn (Ch.05); mô hình *ISR ghi nhận sự kiện → `main()` xử lý* của NVIC/EXTI (Ch.06); Timer Time-Base và PWM (Ch.07–08).
> - **Mục tiêu kép:** Tổng hợp các ngoại vi đã học thành một hệ thống FSM hoàn chỉnh **và** hệ thống hóa kỹ thuật Debugger (3 cấp độ, quy trình phân tích lỗi 6 bước, bộ 8 bài cài lỗi `DBG-01–DBG-08`) đã rèn luyện rải rác ở các chương trước.

## 10.1 Tổng quan về tích hợp hệ thống nhúng

### 10.1.1 Vai trò của tích hợp kiến thức trong lập trình vi điều khiển

Trong các chương trước, từng thành phần của vi điều khiển STM32F4 — từ kiến trúc ARM Cortex-M4, hệ thống xung nhịp, ngôn ngữ C nhúng, GPIO, SysTick, NVIC, EXTI đến Timer, Output Compare, PWM và Input Capture — đều được khảo sát qua cấu trúc phần cứng, bản đồ thanh ghi và các ví dụ trọng tâm.

Tuy nhiên, một sản phẩm nhúng thực tế hiếm khi chỉ sử dụng một ngoại vi đơn lẻ. Một hệ thống điều khiển hoàn chỉnh thường đồng thời tiếp nhận nút nhấn qua GPIO/EXTI, duy trì nhịp thời gian bằng Timer, điều khiển tải công suất hoặc độ sáng bằng PWM và quản lý trạng thái hoạt động trong chương trình chính. Khi ghép nhiều ngoại vi vào cùng một ứng dụng, thách thức không còn dừng ở việc cấu hình đúng từng thanh ghi riêng lẻ mà chuyển sang **tổ chức luồng thực thi, quản lý dữ liệu dùng chung, xử lý các sự kiện không đồng bộ và tìm nguyên nhân gốc khi hệ thống hoạt động sai khác**.

### 10.1.2 Các thành phần tham gia trong ứng dụng tích hợp

Bảng 10.2 tóm tắt vai trò phối hợp của bảy thành phần cốt lõi trong phạm vi học phần cơ sở STM32F4:

| Thành phần | Vai trò trong hệ thống tích hợp |
| :--- | :--- |
| **GPIO** | Tiếp nhận tín hiệu nút nhấn (`PE4`, `PE3`) và điều khiển đèn báo trạng thái (`PA7`), ánh xạ chân `AF` cho PWM (`PA6`) |
| **EXTI** | Phát hiện cạnh chuyển mức bất đồng bộ từ chân nút nhấn (`EXTI4`, `EXTI3`) |
| **NVIC** | Quản lý mức ưu tiên và điều phối việc chuyển CPU vào trình phục vụ ngắt (`ISR`) |
| **Timer** | Tạo mốc thời gian và sự kiện định kỳ bằng phần cứng (`TIM6` chu kỳ `20 ms`) |
| **Output Compare** | Tạo sự kiện phần cứng khi bộ đếm `TIMx_CNT` đạt mốc so sánh `TIMx_CCRx` |
| **PWM** | Tự động phát chuỗi xung điều khiển có tần số cố định và độ rộng thay đổi (`TIM3_CH1`) |
| **CPU & chương trình chính** | Quản lý máy trạng thái (`FSM`), tiếp nhận cờ sự kiện và điều phối cập nhật đầu ra |

*Bảng 10.2 – Vai trò phối hợp của các thành phần phần cứng và phần mềm trong ứng dụng tích hợp STM32F4.*

Cần phân biệt rạch ròi giữa **hoạt động phần cứng của ngoại vi** và **vai trò điều phối của phần mềm**: Timer tự đếm và phát sự kiện định kỳ mà CPU không phải liên tục đọc `CNT`; PWM tự tạo từng cạnh xung trên chân vật lý mà phần mềm không phải đảo mức GPIO ở mỗi chu kỳ. Chương trình chính giữ vai trò quyết định *khi nào đổi trạng thái* và *nạp thông số mới gì* cho ngoại vi.

### 10.1.3 Mô hình hoạt động ba lớp của ứng dụng tích hợp

Một ứng dụng nhúng có thể được tổ chức rõ ràng theo **ba lớp chức năng** (Hình 10.1):
- **Lớp 1 – Tiếp nhận sự kiện:** GPIO, EXTI và Timer ghi nhận tín hiệu ngoài và mốc thời gian phần cứng, gửi yêu cầu qua NVIC.
- **Lớp 2 – Xử lý và điều phối:** ISR chỉ xác nhận nguồn ngắt, xóa cờ phần cứng và dựng biến cờ `volatile`; vòng lặp chính `while (1)` không chặn xử lý logic trạng thái (FSM).
- **Lớp 3 – Điều khiển đầu ra và kiểm chứng:** Cập nhật `TIM3->CCR1` (PWM cho LED D1 `PA6`) và GPIO (LED D3 `PA7`), đồng thời kiểm chứng song song bằng SWD Debugger và Oscilloscope/Logic Analyzer.

<div align="center">

![Sơ đồ khối ba lớp của ứng dụng tích hợp GPIO, EXTI, NVIC, Timer và PWM trên Kit F4VE](../images/ch10_dbg/fig_10_1_integrated_system_architecture.png)

*Hình 10.1 – Sơ đồ khối tổng quát ba lớp của ứng dụng tích hợp GPIO, EXTI/NVIC, Timer và PWM trên Kit F4VE.*

</div>

---

## 10.2 Phân tích yêu cầu và thiết kế ứng dụng

### 10.2.1 Bài toán điều khiển độ sáng LED theo trạng thái hệ thống

Xét bài toán tích hợp tiêu chuẩn trên **Kit F4VE (`STM32F407VET6`)** sử dụng hai nút nhấn onboard (`K0` trên `PE4`, `K1` trên `PE3`, cùng Active-Low có Pull-up nội), một LED điều khiển độ sáng bằng PWM (`LED D1` trên `PA6` = `TIM3_CH1`, `AF2`, Active-Low) và một LED báo trạng thái (`LED D3` trên `PA7`, GPIO Output, Active-Low):

1. Nút nhấn **`K0` (`PE4`)** dùng để chuyển đổi giữa trạng thái **`RUN`** và **`STOP`**.
2. Nút nhấn **`K1` (`PE3`)** dùng để chuyển đổi chế độ điều khiển LED khi hệ thống đang chạy (`MODE 1 ↔ MODE 2`).
3. Khi hệ thống ở trạng thái **`STOP`**: LED D1 (`PA6`) tắt hoàn toàn (`Duty = 0%`) và LED báo trạng thái D3 (`PA7`) tắt.
4. Khi ở trạng thái **`RUN_MODE1`**: LED D1 sáng ổn định ở độ sáng cố định (`Duty = 50%`), LED D3 sáng báo hiệu đang chạy.
5. Khi ở trạng thái **`RUN_MODE2`**: độ sáng LED D1 thay đổi tuần hoàn mượt từ `0% → 100% → 0%` theo nhịp thời gian của Timer, LED D3 sáng.
6. Bộ định thời **`TIM6`** tạo chu kỳ cập nhật đều `20 ms` (`50 Hz`) cho chương trình (không dùng `HAL_Delay()` chặn vòng lặp chính).
7. Các sự kiện nhấn nút `K0`, `K1` được tiếp nhận thông qua ngắt ngoài **`EXTI4`** và **`EXTI3`**.
8. Sinh viên bắt buộc sử dụng **Debugger** để kiểm tra chuyển trạng thái, đối chiếu thanh ghi ngoại vi và phân tích bộ lỗi được cài sẵn.

### 10.2.2 Phân rã chức năng

Trước khi viết dòng mã đầu tiên, yêu cầu tổng thể được phân rã thành 5 mô-đun chức năng độc lập (Bảng 10.3) giúp dễ kiểm thử và cô lập lỗi:

| Chức năng | Đầu vào | Xử lý cốt lõi | Đầu ra |
| :--- | :--- | :--- | :--- |
| **1. Chuyển RUN / STOP** | Cờ sự kiện `K0` (`EXTI4`) | Đảo trạng thái giữa `STOP` và `RUN_MODE1` | Trạng thái `g_state` |
| **2. Đổi chế độ điều khiển** | Cờ sự kiện `K1` (`EXTI3`) | Đổi qua lại `RUN_MODE1 ↔ RUN_MODE2` (chỉ khi đang `RUN`) | Trạng thái `g_state` |
| **3. Cập nhật nhịp độ sáng** | Cờ sự kiện `TIM6` (`20 ms`) | Tăng/giảm `g_duty` theo bước `±2%` trong dải `0..100%` | Giá trị `g_duty` |
| **4. Điều khiển LED PWM** | `g_state` và `g_duty` | Quy đổi an toàn sang giá trị `CCR1` rồi ghi `TIM3->CCR1` | Tín hiệu PWM trên `PA6` |
| **5. Hiển thị trạng thái** | `g_state` | Ghi nguyên tử `GPIOA->BSRR` bật/tắt LED D3 (Active-Low) | Mức logic chân `PA7` |

*Bảng 10.3 – Phân rã năm chức năng của ứng dụng điều khiển LED theo trạng thái.*

### 10.2.3 Xây dựng sơ đồ máy trạng thái hữu hạn (FSM)

Hệ thống được mô hình hóa bằng **máy trạng thái hữu hạn (Finite State Machine – FSM)** gồm 3 trạng thái: `STOP`, `RUN_MODE1` và `RUN_MODE2` (Bảng 10.4 và Hình 10.2):

| Trạng thái hiện tại | Sự kiện đầu vào | Trạng thái kế tiếp | Hành động kèm theo |
| :--- | :--- | :--- | :--- |
| **`STOP`** | Nhấn `K0` (`PE4`) | **`RUN_MODE1`** | Đặt `g_duty = 50%`, bật LED D3 |
| **`RUN_MODE1`** | Nhấn `K0` (`PE4`) | **`STOP`** | Đặt `g_duty = 0%`, tắt LED D3 |
| **`RUN_MODE1`** | Nhấn `K1` (`PE3`) | **`RUN_MODE2`** | Khởi chạy biến thiên độ sáng tuần hoàn |
| **`RUN_MODE2`** | Nhấn `K1` (`PE3`) | **`RUN_MODE1`** | Giữ cố định `g_duty = 50%` |
| **`RUN_MODE2`** | Nhấn `K0` (`PE4`) | **`STOP`** | Đặt `g_duty = 0%`, tắt LED D3 |
| **`RUN_MODE2`** | Sự kiện `TIM6` (`20 ms`) | **`RUN_MODE2`** *(giữ nguyên)* | Cập nhật `g_duty ± 2%` (đảo chiều tại `0%` và `100%`) |

*Bảng 10.4 – Bảng chuyển trạng thái FSM của ứng dụng điều khiển LED.*

<div align="center">

![Sơ đồ máy trạng thái hữu hạn FSM của ứng dụng điều khiển LED theo nút nhấn K0, K1 và nhịp TIM6](../images/ch10_dbg/fig_10_2_led_fsm_and_events.png)

*Hình 10.2 – Sơ đồ máy trạng thái hữu hạn (FSM) minh họa rõ sự khác biệt giữa sự kiện chuyển trạng thái (`K0`, `K1`) và sự kiện thực hiện hành động trong trạng thái (`TIM6 20 ms`).*

</div>

### 10.2.4 Thiết kế cấu trúc chương trình mô-đun

Thay vì dồn toàn bộ cấu hình thanh ghi, đọc nút nhấn và tính PWM vào một vòng `while (1)` dài khó đọc, chương trình được chia rõ hai giai đoạn **khởi tạo theo lớp** và **vòng lặp điều phối 3 bước**:

```c
int main(void) {
    System_Init();                                 /* Clock 168 MHz, nhóm ưu tiên NVIC */
    GPIO_Init();                                   /* K0 (PE4), K1 (PE3), LED D3 (PA7), PA6 AF2 */
    EXTI_Init();                                   /* SYSCFG + EXTI3/EXTI4 sườn xuống + NVIC */
    TIM6_Init_20ms();                              /* Nhịp cập nhật 20 ms (UIF/UIE) */
    TIM3_PWM_Init_1kHz();                          /* PWM 1 kHz trên PA6, CC1P = 1, OC1PE = 1 */

    while (1) {
        Process_Events();                          /* Thu thập cờ từ ISR, chống dội nút */
        Update_State();                            /* Cập nhật máy trạng thái FSM */
        Update_Outputs();                          /* Ghi TIM3->CCR1 và LED D3 PA7 */
    }
}
```

---

## 10.3 Tổ chức chương trình và quản lý sự kiện

### 10.3.1 Phân biệt chương trình chính và trình phục vụ ngắt (ISR)

Trên lõi đơn ARM Cortex-M4, **ISR không chạy song song về mặt vật lý với `main()`**. Khi có yêu cầu ngắt hợp lệ được NVIC chấp nhận:
1. CPU tạm dừng luồng lệnh đang chạy ở `main()`.
2. Phần cứng tự động cất ngữ cảnh (*Stacking*: `R0–R3`, `R12`, `LR`, `PC`, `xPSR`) lên ngăn xếp.
3. CPU nạp địa chỉ từ bảng vector và thực thi thân hàm ISR.
4. ISR xử lý ngắn gọn sự kiện và xóa cờ yêu cầu ngắt tại ngoại vi.
5. Phần cứng khôi phục ngữ cảnh (*Unstacking*) để CPU tiếp tục `main()` ngay tại lệnh bị gián đoạn.

### 10.3.2 Phối hợp ISR và `main()` qua biến sự kiện dùng chung

Nguyên tắc thiết kế là giữ ISR cực ngắn (chỉ xác nhận cờ nguồn, xóa cờ phần cứng đúng quy ước và ghi nhận sự kiện), còn logic trạng thái nằm ở `main()`:

```c
volatile uint8_t g_evt_k1 = 0U;

void EXTI3_IRQHandler(void) {
    if ((EXTI->PR & EXTI_PR_PR3) != 0U) {
        EXTI->PR = EXTI_PR_PR3;                    /* W1C: ghi 1 để xóa cờ pending EXTI3 */
        g_evt_k1 = 1U;
    }
}
```

> [!WARNING] **Ba lưu ý kỹ thuật bắt buộc về `volatile` và cờ sự kiện:**
> 1. **`volatile` không giải quyết toàn bộ vấn đề đồng bộ:** `volatile` chỉ báo cho trình biên dịch biết giá trị biến có thể thay đổi ngoài luồng lệnh hiện tại (không giữ cố định trong thanh ghi CPU hay tối ưu hóa bỏ qua lần đọc); **`volatile` KHÔNG bảo đảm thao tác đọc–sửa–ghi là nguyên tử (*atomic*)**. Khi `main()` cần đọc và xóa một biến đa byte hoặc bộ đếm dùng chung với ISR, phải bọc đoạn găng ngắn bằng `__disable_irq()` / `__enable_irq()`.
> 2. **Cờ nhị phân có thể gộp sự kiện:** Nếu hai sự kiện xảy ra trước khi `main()` kịp xử lý, cờ `0/1` chỉ báo *"có sự kiện"* chứ không biết đã xảy ra bao nhiêu lần. Khi cần đếm chính xác số sự kiện, phải dùng biến đếm hoặc hàng đợi (*ring buffer*).
> 3. **Phân biệt cơ chế xóa cờ thanh ghi trạng thái:** Thanh ghi `EXTI->PR` theo cơ chế **W1C (*Write-1-to-Clear*)** — ghi `1` vào đúng bit cần xóa (`EXTI->PR = EXTI_PR_PR3;`). Ngược lại, thanh ghi `TIMx->SR` theo cơ chế **W0C (*Write-0-to-Clear*)** — ghi `0` vào bit cần xóa và `1` vào các bit còn lại (`TIM6->SR = ~TIM_SR_UIF;`). **Không sử dụng phép `|=` một cách tùy tiện lên thanh ghi trạng thái** vì thao tác đọc–sửa–ghi có thể xóa nhầm các cờ khác đang dựng.

### 10.3.3 Quản lý sự kiện định kỳ từ Timer

Với `TIM6` trên APB1 (`TIMCLK = 84 MHz` ở cấu hình chuẩn `168 MHz`), chọn `PSC = 8399` (`f_CNT = 10 kHz`, `0,1 ms/tick`) và `ARR = 199` (`200` bước) để phát sự kiện định kỳ đúng **`20 ms`**:

```c
volatile uint8_t g_evt_tim = 0U;

void TIM6_DAC_IRQHandler(void) {
    if ((TIM6->SR & TIM_SR_UIF) != 0U) {
        TIM6->SR  = ~TIM_SR_UIF;                   /* W0C: ghi 0 xóa đúng bit UIF */
        g_evt_tim = 1U;
    }
}
```

### 10.3.4 Tổ chức vòng lặp chính không chặn

Một chương trình đa chức năng **không được gọi hàm trễ chặn dài** kiểu `HAL_Delay(1000)` trong `while (1)`, vì trong suốt `1 s` đó chương trình chính bị đóng băng không xử lý được chuyển trạng thái FSM hay cập nhật mượt độ sáng (dù ngắt phần cứng vẫn ghi nhận được cờ, phản hồi ở `main()` bị chậm rõ rệt). Thay vào đó, mọi tác vụ đều kiểm tra cờ không chặn:

```c
while (1) {
    if (g_evt_k0 != 0U) {
        g_evt_k0 = 0U;
        Handle_K0_ToggleRunStop();
    }
    if (g_evt_k1 != 0U) {
        g_evt_k1 = 0U;
        Handle_K1_SwitchMode();
    }
    if (g_evt_tim != 0U) {
        g_evt_tim = 0U;
        Handle_Periodic_20ms();                    /* Vừa cập nhật Fade, vừa hỗ trợ khóa chống dội */
    }
    Update_Outputs();
}
```

---

## 10.4 Tích hợp Timer, Output Compare và PWM

### 10.4.1 Quan hệ giữa bộ đếm và PWM trong ứng dụng tích hợp

Ở chế độ **PWM Mode 1, căn cạnh (`Edge-aligned`), đếm lên (`Up-counting`)** (đã học chi tiết ở Chương 8):

$$
f_{\text{PWM}} = \frac{f_{\text{TIM}}}{(\text{PSC} + 1)(\text{ARR} + 1)}, \qquad D\ (\%) = \frac{\text{CCR}}{\text{ARR} + 1} \times 100\%
$$

Trên Kit F4VE, LED D1 gắn tại `PA6` (`TIM3_CH1`, `AF2`) theo kiểu **Active-Low (Sink)**. Vì vậy ta cấu hình `PSC = 83`, `ARR = 999` (`f_PWM = 1 kHz`), `OC1M = 110b` (PWM Mode 1), **`OC1PE = 1`** (bật Preload) và **`CC1P = 1`** (Active-Low) để giá trị `duty` (`0..100%`) tỷ lệ thuận trực tiếp với thời gian sáng của LED (không nhầm `Active time` với thời gian mức `HIGH`).

### 10.4.2 Điều khiển PWM theo trạng thái và mã mẫu chạy chuẩn trên Kit F4VE

Bảng 10.5 và hàm `Set_PWM_Duty()` thể hiện cách quy đổi an toàn dùng trung gian `uint64_t` (chống tràn phép nhân khi `ARR` lớn và bảo đảm mốc `100%` ứng với `CCR1 = ARR + 1` khi `ARR < 65 535`):

| Trạng thái FSM | Duty mục tiêu LED D1 (`PA6`) | Trạng thái LED D3 (`PA7`) |
| :--- | :--- | :--- |
| **`STOP`** | `0%` (`CCR1 = 0`) | Tắt (`BSRR = 1 << 7` → `HIGH`) |
| **`RUN_MODE1`** | Cố định `50%` (`CCR1 = 500`) | Sáng (`BSRR = 1 << (7 + 16)` → `LOW`) |
| **`RUN_MODE2`** | Biến thiên tuần hoàn `0% → 100% → 0%` (bước `2%` mỗi `20 ms`) | Sáng (`BSRR = 1 << (7 + 16)` → `LOW`) |

*Bảng 10.5 – Bảng ánh xạ đầu ra LED D1 (PWM) và LED D3 (GPIO) theo trạng thái FSM.*

```c
typedef enum {
    SYS_STOP      = 0U,
    SYS_RUN_MODE1 = 1U,
    SYS_RUN_MODE2 = 2U
} SystemState_t;

static volatile SystemState_t g_state       = SYS_STOP;
static volatile uint8_t       g_duty        = 0U;
static volatile int8_t        g_fade_step   = 2;
static volatile uint8_t       g_evt_k0      = 0U;
static volatile uint8_t       g_evt_k1      = 0U;
static volatile uint8_t       g_evt_tim     = 0U;
static volatile uint8_t       g_lock_k0_cnt = 0U;  /* Khóa chống dội đơn giản: 10 * 20 ms = 200 ms */
static volatile uint8_t       g_lock_k1_cnt = 0U;

void Set_PWM_Duty(uint8_t duty_percent) {
    uint32_t arr = TIM3->ARR;
    if (duty_percent > 100U) { duty_percent = 100U; }
    /* Quy đổi an toàn chống tràn; yêu cầu ARR < 65535 trên Timer 16-bit để biểu diễn 100% */
    TIM3->CCR1 = (uint32_t)(((uint64_t)(arr + 1U) * duty_percent) / 100U);
}

void Update_System_Periodic_20ms(void) {
    if (g_lock_k0_cnt > 0U) { g_lock_k0_cnt--; }
    if (g_lock_k1_cnt > 0U) { g_lock_k1_cnt--; }

    if (g_state == SYS_RUN_MODE2) {
        int16_t next = (int16_t)g_duty + g_fade_step;
        if (next >= 100) {
            next        = 100;
            g_fade_step = -2;
        } else if (next <= 0) {
            next        = 0;
            g_fade_step = 2;
        }
        g_duty = (uint8_t)next;
    }
}

void Update_Outputs(void) {
    if (g_state == SYS_STOP) {
        Set_PWM_Duty(0U);
        GPIOA->BSRR = (1UL << 7U);                 /* PA7 = HIGH -> Tắt LED D3 (Active-Low) */
    } else {
        if (g_state == SYS_RUN_MODE1) {
            g_duty = 50U;
        }
        Set_PWM_Duty(g_duty);
        GPIOA->BSRR = (1UL << (7U + 16U));         /* PA7 = LOW  -> Bật LED D3 (Active-Low) */
    }
}
```

### 10.4.3 Kiểm tra cập nhật Preload `OC1PE` và 10.4.4 Hai phương pháp kiểm chứng

Khi `TIM3` đang chạy và `OC1PE = 1`, giá trị mới ghi vào `TIM3->CCR1` tạm nằm ở thanh ghi **Preload** và chỉ chuyển sang tầng **Shadow** tại sự kiện cập nhật `UEV` kế tiếp, nhờ vậy tránh hiện tượng xung méo đột ngột giữa chu kỳ.

Để khẳng định đầu ra hoạt động đúng, sinh viên phải phối hợp **hai phương pháp kiểm chứng độc lập**:
1. **Kiểm chứng bằng Debugger:** Kiểm tra đồng thời `TIM3->PSC`, `ARR`, `CNT`, `CCR1`, `CCMR1` (`OC1M`, `OC1PE`), `CCER` (`CC1E`, `CC1P`), `CR1` (`ARPE`, `CEN`) và cấu hình `GPIOA->MODER`/`AFR[0]`.
2. **Kiểm chứng tín hiệu vật lý (Oscilloscope / Logic Analyzer):** Đo trực tiếp tần số `1 kHz`, chu kỳ `1 ms`, độ rộng mức `LOW` (thời gian LED sáng do `CC1P = 1`) và quan sát độ rộng xung thay đổi liên tục khi chuyển từ `STOP → RUN_MODE1 → RUN_MODE2`. **Giá trị thanh ghi `CCR1` đúng không tự động bảo đảm chân vật lý có xung đúng** (vì có thể sai `GPIOA->AFR`, đứt dây, hoặc xung đột chân).

---

## 10.5 Kỹ thuật Debugger trong phát triển STM32F4

### 10.5.1 Khái niệm và phân biệt Build – Download/Flash – Debug

**Debugger** là công cụ kiểm soát luồng thực thi và quan sát trạng thái bên trong vi điều khiển theo thời gian thực hoặc tại điểm dừng. Trong hệ thống nhúng, nhiều lỗi cấu hình phần cứng (quên cấp clock, sai mã `AF`, sai cực tính, thiếu bật NVIC) hoàn toàn không báo lỗi khi biên dịch. Sinh viên cần phân biệt rõ ba giai đoạn độc lập (Bảng 10.6):

| Hoạt động | Mục đích | Điều hoạt động này CHƯA chứng minh được |
| :--- | :--- | :--- |
| **Build** | Biên dịch mã C thành mã máy và liên kết thành `.elf`/`.hex` | Chưa chứng minh logic đúng hay cấu hình thanh ghi phần cứng đúng |
| **Download / Flash** | Nạp mã máy vào bộ nhớ Flash của STM32F407 qua ST-LINK | Chưa chứng minh ngoại vi hoạt động hay tín hiệu đầu ra đúng |
| **Debug** | Kiểm soát CPU (Halt/Step/BP), đọc biến, thanh ghi và bộ nhớ | Cần kết hợp đo kiểm thực tế với các lỗi thời gian thực |

*Bảng 10.6 – Phân biệt ba hoạt động Build, Download/Flash và Debug.*

### 10.5.2 Cấu trúc hệ thống Debug (SWD) và Ba cấp độ kỹ thuật Debugger

Hệ thống Debug trên STM32F4 gồm năm khối nối tiếp nhau qua giao tiếp **SWD (*Serial Wire Debug*)** sử dụng hai đường tín hiệu chính **`SWDIO`** và **`SWCLK`** (cùng `GND`, tùy chọn `NRST`) (Hình 10.3 – phần 1). Cần phân biệt rõ: **SWD là giao tiếp nạp và gỡ lỗi phần cứng nối trực tiếp vào khối CoreSight của lõi Cortex-M4**, hoàn toàn không phải giao tiếp truyền dữ liệu ứng dụng như UART.

Để không học Debugger như danh sách thao tác rời rạc, năng lực gỡ lỗi trong học phần được phân thành **ba cấp độ tăng dần** (Hình 10.3 – phần 2):
- **Cấp độ 1 – Debug mã nguồn (Bắt buộc tối thiểu):** Breakpoint, Step Into/Over/Return, Watch và Call Stack để biết chương trình đang chạy qua đâu và biến đổi ra sao.
- **Cấp độ 2 – Debug phần cứng (Bắt buộc cốt lõi):** CPU Registers, Peripheral SFRs (`RCC`, `GPIO`, `TIM`, `EXTI`, `NVIC`) và Memory Browser để kiểm chứng cấu hình phần cứng.
- **Cấp độ 3 – Debug hệ thống (Trọng tâm bài thực hành tổng hợp):** Phân tích luồng ngắt, biến dùng chung, lỗi thời gian, ảnh hưởng tối ưu hóa/Debug Freeze và đối chiếu với Oscilloscope/Logic Analyzer.

<div align="center">

![Cấu trúc hệ thống Debug SWD qua ST-LINK và Mô hình 3 cấp độ kỹ thuật Debugger trên STM32F4](../images/ch10_dbg/fig_10_3_debug_system_swd_3levels.png)

*Hình 10.3 – Kiến trúc hệ thống gỡ lỗi phần cứng qua giao tiếp SWD (trên) và lộ trình rèn luyện kỹ thuật Debugger theo 3 cấp độ (dưới).*

</div>

### 10.5.3 Thiết lập môi trường Debug (STM32CubeIDE / Keil MDK)

Quy trình 10 bước chuẩn hóa khi khởi chạy một phiên Debug:
1. Kết nối Kit F4VE với máy tính qua mạch nạp **ST-LINK V2** (`SWDIO`, `SWCLK`, `GND`, `3V3`).
2. Kiểm tra nguồn cấp bo mạch và đèn báo trạng thái ST-LINK.
3. Mở dự án trên **STM32CubeIDE** (hoặc **Keil MDK-ARM**).
4. Kiểm tra đúng mã vi điều khiển `STM32F407VET6` và giao tiếp Debug là **SWD**.
5. Bảo đảm cấu hình biên dịch là **Debug** (sinh đầy đủ thông tin gỡ lỗi `-g` / `Debug Information` và tắt tối ưu hóa mạnh `-O0` khi cần theo dõi từng dòng).
6. Thực hiện **Build** dự án không còn lỗi biên dịch/liên kết.
7. Mở *Debug Configurations*, chọn đầu dò **ST-LINK (SWD)** và bật tải ảnh `.elf`.
8. Nhấn khởi chạy phiên Debug để nạp Flash và đưa lõi CPU về trạng thái dừng đầu `main()`.
9. Xác nhận con trỏ lệnh đang dừng đúng tại dòng đầu `main()` hoặc Breakpoint đã đặt.
10. Mở các cửa sổ cần thiết theo mục tiêu kiểm tra: *Variables / Expressions (Watch)*, *SFRs (Peripheral Registers)*, *Registers (CPU)*, *Memory Browser* và *Call Stack*.

### 10.5.4 Breakpoint và kỹ thuật đặt điểm dừng

**Breakpoint** là điểm dừng gỡ lỗi do công cụ Debug điều khiển (không phải câu lệnh logic của ứng dụng):
- **Line Breakpoint:** Đặt tại một dòng mã nguồn cụ thể (ví dụ đặt lần lượt sau `GPIO_Init()`, `EXTI_Init()`, `TIM3_PWM_Init_1kHz()` để kiểm tra thanh ghi sau từng bước khởi tạo).
- **Conditional Breakpoint:** Chỉ dừng CPU khi biểu thức điều kiện đúng (ví dụ `g_duty > 80` để bắt đúng thời điểm độ sáng vượt ngưỡng dự kiến mà không phải nhấn Resume hàng chục lần).
- **Hardware Breakpoint:** Sử dụng bộ so sánh địa chỉ phần cứng trong khối **FPB (*Flash Patch and Breakpoint*)** của lõi Cortex-M4 (số lượng giới hạn — trên Cortex-M4 thường có tối đa `6` bộ so sánh mã lệnh nên cần quản lý gọn, xóa bớt Breakpoint cũ khi không còn dùng).

### 10.5.5 Điều khiển luồng thực thi

| Thao tác | Chức năng | Tình huống sử dụng hợp lý |
| :--- | :--- | :--- |
| **Continue / Resume (`F8`)** | Cho CPU chạy tiếp đến Breakpoint kế tiếp | Cho hệ thống chạy bình thường để chờ sự kiện nút nhấn hoặc Timer |
| **Suspend / Pause** | Dừng tức thời CPU đang chạy | Kiểm tra chương trình có đang bị treo trong vòng lặp `while` hay `HardFault_Handler` không |
| **Step Into (`F5`)** | Chạy 1 dòng và **đi sâu vào bên trong** hàm được gọi | Khi nghi ngờ lỗi nằm bên trong hàm `Process_State()` hay `Set_PWM_Duty()` |
| **Step Over (`F6`)** | Chạy trọn hàm được gọi và dừng ở **dòng kế tiếp** | Khi đã tin tưởng hàm con (như `HAL_GPIO_Init()`) và chỉ muốn kiểm tra kết quả sau lời gọi |
| **Step Return / Out (`F7`)** | Chạy tiếp đến khi thoát khỏi hàm hiện tại | Khi đã kiểm tra xong bên trong hàm con và muốn quay nhanh về hàm gọi |
| **Reset** | Đưa MCU về trạng thái khởi động lại từ đầu | Tái hiện lại chuỗi khởi tạo từ sau Reset |

*Bảng 10.7 – Các thao tác điều khiển luồng thực thi cơ bản trong Debugger.*

### 10.5.6 Quan sát biến và biểu thức bằng Watch (*Expressions / Live Expressions*)

Đưa các biến cốt lõi (`g_state`, `g_duty`, `g_evt_k0`, `g_evt_k1`, `g_evt_tim`) vào cửa sổ *Expressions* (hoặc *Live Expressions* trên STM32CubeIDE / *Watch* trên Keil MDK) để quan sát sự thay đổi khi nhấn `K0`, `K1` và khi `TIM6` phát sự kiện. Lưu ý:
- Biến **toàn cục/tĩnh** tồn tại suốt vòng đời chương trình nên luôn có địa chỉ cố định trong SRAM; biến **cục bộ** chỉ có hiệu lực khi CPU đang dừng bên trong phạm vi hàm chứa nó.
- Không khai báo toàn bộ biến thành `volatile` chỉ để nhìn cho tiện; chỉ dùng `volatile` cho biến thực sự thay đổi bởi ISR, DMA hoặc thanh ghi phần cứng.

### 10.5.7 Quan sát thanh ghi lõi CPU

| Thanh ghi CPU | Chức năng cốt lõi khi Debug |
| :--- | :--- |
| **`R0 – R12`** | Thanh ghi đa dụng chứa tham số hàm, biến trung gian và kết quả trả về (`R0`) |
| **`SP` (`R13`)** | Con trỏ ngăn xếp (*MSP/PSP*) — dùng phát hiện nguy cơ tràn ngăn xếp (*Stack Overflow*) |
| **`LR` (`R14`)** | Lưu địa chỉ quay về khi gọi hàm (hoặc mã đặc biệt `EXC_RETURN` `0xFFFFFFF9` khi đang ở trong ISR) |
| **`PC` (`R15`)** | Bộ đếm chương trình — chỉ thẳng địa chỉ lệnh máy đang chuẩn bị thực thi |
| **`xPSR`** | Thanh ghi trạng thái chương trình (cờ toán học `N/Z/C/V` và số hiệu ngoại lệ đang chạy trong `IPSR`) |

*Bảng 10.8 – Năm nhóm thanh ghi lõi ARM Cortex-M4 thường quan sát trên cửa sổ Registers.*

### 10.5.8 Quan sát thanh ghi ngoại vi (*SFRs / Peripheral View*)

Đây là kỹ năng nền tảng phân biệt người hiểu phần cứng với người chỉ gọi hàm thư viện. Bảng 10.9 hệ thống hóa các thanh ghi mục tiêu cần kiểm tra cho 3 nhóm ngoại vi cốt lõi của học phần:

| Nhóm ngoại vi | Các thanh ghi cần quan sát trong *SFRs / System Viewer* | Nội dung kiểm chứng |
| :--- | :--- | :--- |
| **RCC & GPIO** | `RCC_AHB1ENR`, `GPIOx_MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `IDR`, `ODR`, `AFRL/AFRH` | Đã cấp clock chưa? Đúng chế độ Input/Output/AF chưa? Đúng mã `AF2` chưa? |
| **Timer & PWM** | `RCC_APB1ENR/2ENR`, `TIMx_CR1`, `PSC`, `CNT`, `ARR`, `SR`, `DIER`, `CCMR1/2`, `CCER`, `CCRx`, `BDTR` | Clock bật chưa? `CEN = 1` và `CNT` đang tăng? Đúng `OCxM`, `OCxPE`, `CCxE`, `CCxP` (và `MOE` nếu `TIM1`/`TIM8`)? |
| **EXTI & NVIC** | `RCC_APB2ENR` (`SYSCFGEN`), `SYSCFG_EXTICR1..4`, `EXTI_IMR`, `RTSR`, `FTSR`, `PR`; `NVIC_ISER`, `ISPR`, `IABR`, `IPR` | Đúng cổng ánh xạ `PE3/PE4` chưa? Đúng sườn xuống chưa? Đã mở mặt nạ `IMR` và bật kênh trên `NVIC_ISER` chưa? |

*Bảng 10.9 – Các thanh ghi ngoại vi cốt lõi cần kiểm tra ở Cấp độ 2 (Debug phần cứng).*

### 10.5.9 Quan sát bộ nhớ bằng Memory Browser

**Memory Browser** hiển thị trực tiếp các byte/word tại một địa chỉ bộ nhớ cụ thể (SRAM, Flash hoặc vùng thanh ghi ngoại vi `0x4000 0000 – 0x5FFF FFFF`). Sinh viên có thể nhập trực tiếp địa chỉ cơ sở + độ lệch (ví dụ `GPIOA` tại `0x4002 0000`, `GPIOA->MODER` tại offset `+0x00`) để đối chiếu trực tiếp với giá trị biểu thức C `GPIOA->MODER` của CMSIS-Device.

> [!CAUTION] **Cảnh báo tác dụng phụ khi đọc/ghi thanh ghi ngoại vi trong Debugger:**
> Một số thanh ghi phần cứng thay đổi trạng thái ngay khi bị đọc (ví dụ đọc `TIMx_CCRx` tự xóa cờ `CCxIF`, đọc thanh ghi dữ liệu ngoại vi nối tiếp tự xóa cờ nhận). Không tùy tiện mở rộng hoặc ghi tay vào thanh ghi ngoại vi trong *Memory Browser* / *SFRs* khi chưa tra rõ hành vi trong RM0090.

### 10.5.10 Quan sát Call Stack và luồng gọi hàm

Cửa sổ **Call Stack** hiển thị chuỗi lời gọi hàm đang xếp trên ngăn xếp dẫn tới vị trí CPU dừng (ví dụ `main() → Update_Outputs() → Set_PWM_Duty()`). Khi CPU dừng trong một ISR, Call Stack thể hiện thêm khung ngắt `<signal handler called>` nối ngược về hàm đang chạy lúc bị ngắt, liên kết trực tiếp với cơ chế cất ngữ cảnh bằng **Stack Pointer (`SP`)** của lõi Cortex-M4.

### 10.5.11 Debug chương trình có sử dụng ngắt

Gỡ lỗi chương trình có ngắt đòi hỏi lưu ý khác hẳn chương trình tuần tự:
1. Đặt Breakpoint ở dòng đầu thân ISR (`EXTI4_IRQHandler` hoặc `TIM6_DAC_IRQHandler`) và nhấn **Resume**.
2. Nhấn nút `K0` (hoặc đợi `TIM6` tràn) để kích hoạt ngắt.
3. Quan sát CPU nhảy vào ISR, kiểm tra `xPSR.IPSR` (khác `0`) và cờ `EXTI->PR` / `TIM6->SR`.
4. Nhấn **Step Over** qua lệnh xóa cờ để xác nhận bit pending thực sự về `0`, đồng thời kiểm tra biến `g_evt_*` trên *Watch*.
5. Nhấn **Resume** và xác nhận `main()` khôi phục hoạt động bình thường.

> [!WARNING] **Bốn lưu ý thực tế khi Debug ngắt và ngoại vi thời gian thực:**
> - **Ảnh hưởng thời gian thực:** Giữ CPU dừng tại Breakpoint trong ISR làm gián đoạn toàn bộ mạch thời gian ứng dụng; nhiều yêu cầu ngắt định kỳ có thể tích tụ ở trạng thái *Pending* và chạy dồn ngay khi nhấn Resume.
> - **Debug Freeze (`DBGMCU`):** Nếu không bật bit dừng Timer khi Debug (như `DBGMCU->APB1FZ |= DBGMCU_APB1_FZ_DBG_TIM3_STOP`), bộ đếm Timer vẫn chạy tự do trong lúc CPU dừng tại Breakpoint khiến giá trị `CNT` và cờ `UIF` thay đổi liên tục.
> - **Không dùng thao tác Step để đo thời gian:** Tuyệt đối **không dùng chạy từng bước (`Step Over`) để kết luận chu kỳ Timer hay độ rộng xung PWM** — luôn kiểm chứng thời gian bằng Oscilloscope hoặc Logic Analyzer khi MCU chạy tự do.

### 10.5.12 Các giới hạn và ảnh hưởng của Debugger (Debug vs Release)

- **Ảnh hưởng của tối ưu hóa trình biên dịch (`-O0` ở Debug so với `-O2`/`-Os` ở Release):** Ở mức tối ưu hóa cao, trình biên dịch có thể gộp/xóa biến tạm, đổi thứ tự lệnh, giữ biến hoàn toàn trong thanh ghi `R0–R12` khiến *Watch* báo `<optimized out>` và con trỏ dòng nhảy bất thường khi Step. Do đó luôn dùng cấu hình **Debug (`-O0 -g`)** khi phân tích lỗi, nhưng sau khi sửa xong cần kiểm chứng lại trên cấu hình **Release** (đặc biệt để phát hiện biến dùng chung với ISR bị quên từ khóa `volatile`!).
- **Giới hạn quan sát:** Một số thanh ghi thay đổi ở tốc độ hàng chục MHz (`TIMx->CNT` ở `1 MHz`) không thể đọc chính xác "từng bước" bằng mắt thường trên *Live Watch* vì tốc độ làm tươi giao diện SWD chậm hơn nhiều so với xung nhịp phần cứng.

### 10.5.13 Bảng tra cứu kỹ thuật Debugger xuyên suốt

Bảng 10.10 đóng vai trò sổ tay tra cứu nhanh để sinh viên chọn đúng công cụ tương ứng với từng câu hỏi kiểm chứng:

| Khi cần kiểm tra | Công cụ Debugger phù hợp | Dữ liệu mục tiêu cần quan sát |
| :--- | :--- | :--- |
| Chương trình đã đi qua những hàm nào? | Breakpoint, **Call Stack** | Vị trí dừng hiện tại, chuỗi lời gọi hàm |
| Một biến thay đổi lúc nào và thành giá trị gì? | **Watch / Expressions** | Giá trị biến `g_state`, `g_duty`, `g_evt_*` |
| CPU đang thực thi chính xác lệnh máy nào? | Source, **Disassembly**, CPU Registers | Thanh ghi `PC`, lệnh hợp ngữ Thumb-2 hiện hành |
| Chân GPIO đã cấu hình đúng chế độ chưa? | **SFRs / Register View** | `RCC_AHB1ENR`, `MODER`, `PUPDR`, `AFR`, `IDR`, `ODR` |
| Bộ định thời Timer có thực sự đang chạy không? | **SFRs / Register View** | `RCC_APB1ENR`, `CR1.CEN`, `CNT`, `PSC`, `ARR`, `SR.UIF` |
| Kênh PWM đã được cho phép và đúng cực tính chưa? | **SFRs / Register View** | `CCMR1/2` (`OCxM`, `OCxPE`), `CCER` (`CCxE`, `CCxP`), `CCRx`, `BDTR.MOE` |
| Yêu cầu ngắt có phát sinh và được NVIC phục vụ không? | **SFRs / Register View** | `SYSCFG_EXTICR`, `EXTI_IMR/PR`, `NVIC_ISER/ISPR/IABR` |
| Chương trình đang bị kẹt treo ở đâu? | **Pause** + **Call Stack** | Hàm hiện tại (vòng `while`, `HardFault_Handler`, `Error_Handler`) |
| Nội dung tại địa chỉ bộ nhớ cụ thể có đúng không? | **Memory Browser** | Giá trị 32-bit tại địa chỉ `Base + Offset` |
| Lỗi chỉ xảy ra khi dữ liệu vượt một ngưỡng cụ thể? | **Conditional Breakpoint** | Điều kiện dừng (ví dụ `g_duty > 80`) |

*Bảng 10.10 – Bảng tra cứu kỹ thuật Debugger xuyên suốt học phần STM32F4.*

---

## 10.6 Quy trình phân tích và gỡ lỗi

### 10.6.1 Phân biệt sáu loại lỗi trong lập trình nhúng

| Loại lỗi | Biểu hiện điển hình | Công cụ phát hiện chính |
| :--- | :--- | :--- |
| **Lỗi cú pháp** | Trình biên dịch báo lỗi, không tạo được file đối tượng | Compiler |
| **Lỗi liên kết** | Báo `undefined reference` (thiếu hàm/biến hoặc sai tên) | Linker |
| **Lỗi cấu hình phần cứng** | Build & nạp thành công nhưng ngoại vi im lặng hoặc sai cực tính | Debugger **SFRs / Register View** |
| **Lỗi logic** | Ngoại vi chạy nhưng máy trạng thái/tính toán ra kết quả sai | **Breakpoint, Watch, Call Stack** |
| **Lỗi thời gian** | Tần số, chu kỳ hoặc độ rộng xung sai lệch (ví dụ sai gấp `2` lần) | Debugger + **Oscilloscope / Logic Analyzer** |
| **Lỗi đồng bộ** | Mất sự kiện nút nhấn, ghi đè cờ, biến bị sửa giữa chừng bởi ISR | Debugger + phân tích **ISR và biến dùng chung** |

*Bảng 10.11 – Phân loại sáu nhóm lỗi thường gặp khi phát triển phần mềm nhúng.*

### 10.6.2 Quy trình phân tích lỗi sáu bước theo giả thuyết

Thay vì sửa mò từng dòng mã một cách ngẫu nhiên, sinh viên tuân thủ **quy trình 6 bước dựa trên bằng chứng** (Hình 10.4):
1. **Bước 1 – Xác định hiện tượng:** Mô tả rõ chức năng lỗi, tần suất xảy ra và cách tái hiện.
2. **Bước 2 – Đưa ra giả thuyết:** Liệt kê các nguyên nhân khả dĩ theo đúng luồng tín hiệu phần cứng/phần mềm.
3. **Bước 3 – Chọn điểm quan sát:** Xác định đúng thanh ghi, biến hay Breakpoint để kiểm chứng từng giả thuyết.
4. **Bước 4 – Thu thập bằng chứng:** Đọc và ghi lại giá trị thực tế, so sánh với giá trị tính toán mong đợi.
5. **Bước 5 – Xác định nguyên nhân gốc:** Chỉ ra đúng nguyên nhân trực tiếp thay vì che đậy triệu chứng.
6. **Bước 6 – Sửa lỗi và kiểm chứng:** Sửa đúng điểm gốc và kiểm tra lại cả chức năng bị lỗi lẫn các chức năng liên quan.

#### Ví dụ tư duy giả thuyết: Tình huống *"Không có xung PWM trên chân `PA6` (`TIM3_CH1`)"*

- **Câu hỏi 1 – Có phải Timer chưa chạy?** Quan sát `RCC->APB1ENR.TIM3EN`, `TIM3->CR1.CEN` và xem `TIM3->CNT` có thay đổi giữa hai lần Pause không. Nếu `CNT` đứng yên ở `0` → nguyên nhân ở clock hoặc chưa bật `CEN`.
- **Câu hỏi 2 – Timer đã chạy, vậy cấu hình kênh có sai không?** Quan sát `TIM3->CCMR1` (`CC1S = 00`, `OC1M = 110b`), `TIM3->CCER` (`CC1E = 1`, `CC1P`), `TIM3->ARR`, `TIM3->CCR1` (và `BDTR.MOE = 1` nếu dùng `TIM1`/`TIM8`).
- **Câu hỏi 3 – Kênh Timer đã đúng, vậy tại sao chân `PA6` vẫn không có xung?** Kiểm tra `RCC->AHB1ENR.GPIOAEN`, `GPIOA->MODER` (`PA6 = 10b` Alternate Function), `GPIOA->AFR[0]` (`AF2 = 0010b`) và kiểm tra kết nối vật lý tại chân.
- **Câu hỏi 4 – Làm thế nào xác nhận lỗi đã khắc phục trọn vẹn?** Đọc lại toàn bộ thanh ghi khớp bảng thiết kế và đo thực tế trên **Oscilloscope / Logic Analyzer** (`f_PWM = 1 kHz`, đúng Duty và cực tính) qua đủ ba trạng thái FSM.

<div align="center">

![Lưu đồ quy trình gỡ lỗi 6 bước theo giả thuyết và ví dụ kiểm chứng lỗi không có xung PWM trên PA6](../images/ch10_dbg/fig_10_4_debug_6step_hypothesis_flow.png)

*Hình 10.4 – Quy trình phân tích và gỡ lỗi 6 bước dựa trên giả thuyết (trên) và chuỗi 4 câu hỏi kiểm chứng cho lỗi không có xung PWM trên `PA6` (dưới).*

</div>

### 10.6.3 – 10.6.7 Danh sách kiểm tra lỗi theo từng ngoại vi và hệ thống tích hợp

- **Phân tích lỗi GPIO (LED không sáng/tắt đúng):** Kiểm tra lần lượt `RCC_AHB1ENR` → `GPIOx_MODER` (đúng `01b` Output) → `OTYPER` → `ODR` → kiểm tra cực tính Active-Low của LED D1/D3 trên Kit F4VE và mạch nối vật lý.
- **Phân tích lỗi EXTI và NVIC (nhấn nút không vào ISR — 8 bước):** (1) GPIO đã ở chế độ Input + Pull-up/Pull-down đúng chưa? (2) Đã bật clock `SYSCFG` (`RCC->APB2ENR.SYSCFGEN`) chưa? (3) `SYSCFG->EXTICR` ánh xạ đúng Port E cho `PE3`/`PE4` chưa? (4) `EXTI->FTSR`/`RTSR` chọn đúng sườn chưa? (5) `EXTI->IMR` đã mở mặt nạ chưa? (6) Khi nhấn nút, bit tương ứng trong `EXTI->PR` có lên `1` không? (7) `NVIC->ISER` đã bật đúng `EXTI3_IRQn`/`EXTI4_IRQn` chưa? (8) Tên hàm `EXTI3_IRQHandler` / `EXTI4_IRQHandler` có khớp chính xác bảng vector trong file startup không?
- **Phân tích lỗi Timer (chu kỳ sai):** Luôn kiểm tra nguồn clock hệ thống và hệ số chia APB trong `RCC->CFGR` để xác định đúng **`TIMCLK`** (**không mặc định `TIMCLK = PCLK`**); đối chiếu `PSC`, `ARR`, `CR1.CEN`, `SR.UIF`, `DIER.UIE`, `NVIC_ISER` và kiểm tra có quên phát `EGR.UG` nạp `PSC` xuống tầng Shadow không.
- **Phân tích lỗi PWM (không ra xung hoặc sai Duty — 10 điểm):** (1) Clock GPIO & Timer; (2) `GPIOx_MODER = 10b`; (3) Mã `AFR` đúng Timer/kênh; (4) `PSC` và `ARR`; (5) `CCMRx` (`CCxS = 00`, `OCxM`, `OCxPE`); (6) Cực tính `CCxP` trong `CCER`; (7) Bit cho phép `CCxE = 1`; (8) Bit `BDTR.MOE = 1` nếu dùng `TIM1`/`TIM8`; (9) Giá trị `CCRx` và công thức chia `ARR + 1`; (10) Tình trạng chân vật lý và đầu đo.
- **Phân tích lỗi phối hợp chương trình tích hợp:** Kiểm tra 6 nhóm nguyên nhân hệ thống: (a) ISR sửa biến nhiều byte trong khi `main()` đang đọc dở; (b) cờ sự kiện bị xóa nhầm hoặc ghi đè trước khi `main()` xử lý; (c) `main()` chứa tác vụ quá nặng hoặc `HAL_Delay()` dài; (d) chu kỳ ngắt Timer nhanh hơn thời gian xử lý của `main()`; (e) trạng thái FSM đã đổi nhưng quên gọi cập nhật đầu ra; (f) hai chức năng dùng đè cùng một chân GPIO hoặc cùng một bộ Timer.

---

## 10.7 Thực hành tổng hợp và Bộ bài tập Debugger cài lỗi chủ đích

### 10.7.1 – 10.7.4 Bốn bài thực hành tổng hợp

- **Bài thực hành 10.1 – Xây dựng ứng dụng điều khiển LED theo trạng thái:** Tích hợp hoàn chỉnh GPIO (`K0`, `K1`, `LED D3`), EXTI/NVIC (`EXTI4`, `EXTI3`), `TIM6` (`20 ms`) và `TIM3_CH1` PWM (`PA6`, `1 kHz`) với ba trạng thái `STOP`, `RUN_MODE1`, `RUN_MODE2`. Sản phẩm nộp gồm: sơ đồ khối, sơ đồ FSM, bảng cấu hình ngoại vi, mã nguồn, kết quả chạy thực tế và ảnh chụp cửa sổ *Watch* + *SFRs*.
- **Bài thực hành 10.2 – Debug lỗi GPIO và EXTI:** Nhận dự án cài lỗi phần GPIO/EXTI từ giảng viên; mô tả hiện tượng, đặt Breakpoint, đọc thanh ghi `RCC`, `GPIO`, `SYSCFG`, `EXTI`, `NVIC`, chứng minh nguyên nhân gốc, sửa và kiểm chứng.
- **Bài thực hành 10.3 – Debug lỗi Timer và PWM:** Nhận dự án cài lỗi sai tần số/Duty hoặc không xuất xung PWM; tính lại giá trị lý thuyết, đối chiếu `RCC->CFGR`, `PSC`, `ARR`, `CCMR1`, `CCER`, `CCR1`, đo kiểm tín hiệu thực tế và giải thích.
- **Bài thực hành 10.4 – Phân tích lỗi phối hợp các ngoại vi:** Nhận dự án tích hợp gặp lỗi mất sự kiện hoặc kẹt trạng thái; **không được phép sửa mã nguồn trước khi trình bày đủ giả thuyết và bằng chứng Debugger** chứng minh nguyên nhân gốc.

### 10.7.5 Bộ tám bài tập Debugger có lỗi cài đặt trước (`DBG-01` – `DBG-08`)

Để đánh giá thực chất năng lực phân tích phần cứng và hệ thống, giảng viên giao sinh viên bộ 8 bài tập cài lỗi có chủ đích (Bảng 10.12). Với mỗi bài, bộ học liệu giảng dạy gồm **ba tài liệu tách biệt**: *(1) Mã nguồn có lỗi dành cho sinh viên; (2) Phiếu yêu cầu phân tích và báo cáo; (3) Đáp án thanh ghi & hướng dẫn chấm riêng cho giảng viên (không công khai cùng mã nguồn ban đầu)*:

| Mã bài | Nhóm lỗi được cài đặt chủ đích | Cấp độ Debug | Năng lực cốt lõi được đánh giá |
| :-: | :--- | :-: | :--- |
| **`DBG-01`** | Sai chế độ cấu hình GPIO (`MODER` hoặc thiếu clock `GPIOA`) | Cấp 2 | Quan sát thanh ghi `RCC` và `GPIOx_MODER`/`ODR` |
| **`DBG-02`** | Sai ánh xạ chân nút nhấn vào kênh `EXTI` (`SYSCFG_EXTICR` / `SYSCFGEN`) | Cấp 2 | Phân tích chuỗi ánh xạ `GPIO → SYSCFG → EXTI` |
| **`DBG-03`** | Cấu hình đủ `EXTI` nhưng chưa bật kênh ngắt trên `NVIC_ISER` (hoặc sai tên ISR) | Cấp 2 | Phân biệt cờ `EXTI_PR` với trạng thái cho phép NVIC |
| **`DBG-04`** | Tính sai xung nhịp `TIMCLK` (lấy `42 MHz` thay vì `84 MHz`) hoặc quên phát `UG` | Cấp 2 | Tính toán lý thuyết và đối chiếu `RCC->CFGR`, `PSC`, `ARR` |
| **`DBG-05`** | Sai cấu hình kênh PWM (`OC1M`, `CC1E`, `CC1P` hoặc `GPIOA->AFR[0]`) | Cấp 2 | Kiểm tra đồng thời cả thanh ghi Timer và chân `AF` |
| **`DBG-06`** | Biến trạng thái FSM cập nhật sai hoặc thiếu `volatile` khi chuyển sang mức tối ưu hóa | Cấp 1–3 | Theo dõi *Watch*, *Conditional Breakpoint* và ảnh hưởng tối ưu hóa |
| **`DBG-07`** | ISR xử lý quá nhiều việc (gọi trễ chặn trong ISR gây treo/trễ hệ thống) | Cấp 3 | Phân tích *Call Stack*, độ trễ ngắt và tách việc khỏi ISR |
| **`DBG-08`** | Cờ sự kiện bị mất hoặc xóa sai cơ chế (`\|=` lên `TIMx->SR` / mất sự kiện khi `main()` bận) | Cấp 3 | Phân tích đồng bộ `ISR ↔ main()` và cơ chế `W0C`/`W1C` |

*Bảng 10.12 – Danh mục 8 bài tập Debugger cài lỗi chủ đích (`DBG-01` đến `DBG-08`).*

### 10.7.6 Mẫu báo cáo phân tích Debugger bắt buộc

Sinh viên không chỉ nộp mã nguồn đã sửa mà bắt buộc hoàn thành **Mẫu báo cáo 7 mục** ở Bảng 10.13 (kèm ảnh chụp *Watch / SFRs / Oscilloscope*):

| Mục báo cáo | Yêu cầu minh chứng bắt buộc |
| :--- | :--- |
| **1. Hiện tượng** | Mô tả chính xác biểu hiện lỗi quan sát được trên Kit F4VE và điều kiện tái hiện |
| **2. Giả thuyết** | Liệt kê 2–3 nguyên nhân khả dĩ theo đúng tầng phần cứng / phần mềm |
| **3. Điểm kiểm tra** | Chỉ rõ dòng đặt Breakpoint, biến cần theo dõi trong *Watch* và tên thanh ghi cần đọc trong *SFRs* |
| **4. Dữ liệu quan sát** | Ghi nguyên văn giá trị thực tế đọc được (hệ thập lục phân/nhị phân) đặt cạnh giá trị mong đợi |
| **5. Phân tích** | Giải thích rõ vì sao dữ liệu quan sát chứng minh đúng nguyên nhân gốc và loại trừ giả thuyết khác |
| **6. Sửa lỗi** | Nêu chính xác dòng mã / mặt nạ bit đã thay đổi |
| **7. Kiểm chứng** | Bằng chứng sau khi sửa: giá trị thanh ghi mới, hành vi trạng thái FSM và kết quả đo dạng sóng |

*Bảng 10.13 – Mẫu báo cáo phân tích lỗi Debugger bắt buộc cho Chương 10.*

---

## 10.8 Tổng kết chương và tổ chức giảng dạy

### 10.8.1 Tám nguyên tắc kỹ thuật cốt lõi cần ghi nhớ

1. **Breakpoint trong ISR** làm gián đoạn thời gian thực và thay đổi hành vi tích tụ ngắt/ngoại vi.
2. **`volatile`** ngăn trình biên dịch tối ưu hóa sai việc đọc/ghi biến, nhưng **không tự giải quyết toàn bộ vấn đề đồng bộ và tính nguyên tử**.
3. **Phân biệt cơ chế xóa cờ:** `EXTI->PR` dùng **W1C (ghi `1`)**, `TIMx->SR` dùng **W0C (ghi `0`)** — không dùng `|=` tùy tiện lên thanh ghi trạng thái.
4. **Kiểm tra PWM theo cả hai phía:** luôn kiểm tra đủ cấu hình kênh Timer (`CCMR`, `CCER`, `CCR`, `BDTR`) lẫn cấu hình `GPIO Alternate Function` (`MODER`, `AFR`).
5. **Xung nhịp Timer:** luôn xác định `TIMCLK` từ `RCC->CFGR` thực tế, không mặc định bằng `PCLK`.
6. **Debug vs Release:** hiểu rõ tác động của tối ưu hóa trình biên dịch lên khả năng quan sát biến và luồng mã nguồn.
7. **Thận trọng khi thao tác thanh ghi trong Debugger:** không ghi tùy tiện hoặc đọc bừa bãi thanh ghi có tác dụng phụ phần cứng.
8. **Không đo thời gian bằng thao tác Step:** luôn dùng Oscilloscope, Logic Analyzer hoặc bộ đếm phần cứng chạy tự do để kiểm chứng chu kỳ Timer/PWM.

### 10.8.2 Khung tham khảo tổ chức buổi học Chương 10 (3 giờ trên lớp)

| Thời lượng | Nội dung triển khai | Phương pháp |
| :-: | :--- | :--- |
| **20 phút** | Phân tích bài toán tích hợp đa ngoại vi | Giảng giải, đặt câu hỏi |
| **25 phút** | Thiết kế máy trạng thái FSM và kiến trúc chương trình mô-đun | Hướng dẫn phân tích trực quan |
| **30 phút** | Phối hợp GPIO, EXTI/NVIC, Timer và PWM không chặn | Phân tích mã nguồn mẫu |
| **45 phút** | Thực hành thao tác mẫu 3 cấp độ kỹ thuật Debugger (SWD, SFRs, Watch, Call Stack) | Giảng viên trình diễn trực tiếp trên Kit F4VE |
| **45 phút** | Sinh viên thực hành phân tích lỗi trên bộ bài `DBG-01`–`DBG-08` | Thực hành tại lớp theo nhóm |
| **15 phút** | Báo cáo bằng chứng Debugger, tổng kết & giao nhiệm vụ tự học | Đánh giá năng lực thực tế |

*Bảng 10.14 – Phân bổ thời lượng tham khảo cho buổi học tổng hợp Chương 10.*

---

## 10.9 Câu hỏi và bài tập

### A. Câu hỏi lý thuyết (14 câu)

1. Vì sao trong ứng dụng nhúng thực tế cần tích hợp đồng thời nhiều ngoại vi thay vì vận hành từng ngoại vi riêng lẻ?
2. Phân biệt rõ chức năng của **GPIO**, **EXTI** và **NVIC** trong chuỗi xử lý sự kiện nút nhấn.
3. Vì sao nên sử dụng sự kiện định kỳ từ **Timer** thay cho hàm delay dài (`HAL_Delay()`) trong chương trình có nhiều chức năng?
4. Trình bày vai trò phân công giữa **ISR** và **chương trình chính (`main()`)** trong quản lý sự kiện.
5. Vì sao biến dùng chung giữa ISR và chương trình chính cần được xem xét đồng thời cả **`volatile`** lẫn **tính nguyên tử (*atomicity*)**?
6. Trình bày nguyên lý điều khiển độ rộng xung PWM theo trạng thái của máy trạng thái FSM (nêu rõ xử lý cực tính Active-Low trên Kit F4VE).
7. Phân biệt ba hoạt động **Build**, **Download/Flash** và **Debug**.
8. Trình bày chức năng và tình huống sử dụng của **Breakpoint**, **Watch** và **Memory Browser**.
9. Phân biệt ba thao tác điều khiển luồng thực thi: **Step Into**, **Step Over** và **Step Return**.
10. Vì sao phải quan sát **thanh ghi ngoại vi (`SFRs`)** khi phân tích lỗi thay vì chỉ xem biến C trong *Watch*?
11. Trình bày chức năng của **Call Stack** và mối liên hệ với thanh ghi con trỏ ngăn xếp `SP`.
12. Vì sao một chương trình có thể chạy khác nhau khi **Debug** (có Breakpoint, mức `-O0`) và khi chạy độc lập ở chế độ **Release** (`-O2`/`-Os`)?
13. Trình bày **quy trình 6 bước** phân tích và gỡ lỗi dựa trên giả thuyết bằng Debugger.
14. Phân biệt **lỗi cấu hình phần cứng**, **lỗi logic** và **lỗi đồng bộ** kèm một ví dụ cụ thể cho mỗi loại.

### B. Câu hỏi trắc nghiệm nhanh

**Câu 1.** Để xóa cờ chờ ngắt `EXTI3` trong `EXTI->PR` và cờ tràn `UIF` trong `TIM6->SR`, cặp lệnh đúng theo RM0090 là:  
A. `EXTI->PR &= ~(1U << 3);` và `TIM6->SR |= TIM_SR_UIF;`  
B. `EXTI->PR = (1U << 3);` và `TIM6->SR = ~TIM_SR_UIF;`  
C. `EXTI->PR |= (1U << 3);` và `TIM6->SR |= TIM_SR_UIF;`  
D. `EXTI->PR = 0;` và `TIM6->SR = 1;`

**Câu 2.** Khi dừng tại dòng gọi hàm `Update_PWM()`, thao tác nào cho phép đi vào từng dòng lệnh **bên trong** `Update_PWM()`?  
A. Step Over | B. Step Into | C. Step Return | D. Suspend

**Câu 3.** Phát biểu nào sau đây về từ khóa `volatile` trong C nhúng là **chính xác**?  
A. `volatile` tự động biến mọi phép toán trên biến thành thao tác nguyên tử (*atomic*)  
B. `volatile` ngăn trình biên dịch giữ cố định giá trị biến trong thanh ghi CPU, nhưng không bảo đảm tính nguyên tử khi đọc–sửa–ghi  
C. Cần khai báo mọi biến cục bộ là `volatile` để chạy nhanh hơn  
D. `volatile` thay thế hoàn toàn nhu cầu dùng NVIC

**Câu 4.** Để chương trình chỉ dừng tại dòng cập nhật PWM khi `g_duty` vượt quá `80`, công cụ phù hợp nhất là:  
A. Memory Browser | B. Conditional Breakpoint (`g_duty > 80`) | C. Step Out | D. Reset

**Câu 5.** Khi chương trình bỗng nhiên "treo đứng" trên Kit F4VE, thao tác Debugger nhanh nhất để biết CPU đang kẹt ở hàm nào là:  
A. Nhấn **Pause/Suspend** và xem cửa sổ **Call Stack** cùng thanh ghi `PC`  
B. Biên dịch lại ở chế độ Release  
C. Xóa toàn bộ mã nguồn và viết lại  
D. Tăng tần số thạch anh HSE

**Câu 6.** Giao tiếp **SWD** trên ST-LINK V2 dùng hai dây tín hiệu chính nào?  
A. `TX` và `RX` | B. `SDA` và `SCL` | C. `SWDIO` và `SWCLK` | D. `MOSI` và `MISO`

**Câu 7.** Vì sao **không được** dùng thao tác `Step Over` từng dòng để kiểm chứng độ chính xác chu kỳ `1 ms` của PWM?  
A. Vì IDE không hỗ trợ `Step Over` cho Timer  
B. Vì dừng CPU tại từng bước phá vỡ hoàn toàn trục thời gian thực của hệ thống  
C. Vì `Step Over` làm xóa bộ nhớ Flash  
D. Vì `TIM3` không chạy ở chế độ Debug

**Câu 8.** Trong tình huống `TIM3->CNT` đang tăng bình thường và `CCR1 = 500`, `CC1E = 1`, nhưng chân `PA6` không có xung PWM, hai thanh ghi cần kiểm tra ngay tiếp theo là:  
A. `GPIOA->MODER` và `GPIOA->AFR[0]` (cùng `RCC->AHB1ENR`)  
B. `EXTI->PR` và `NVIC->ISER`  
C. `TIM6->ARR` và `TIM6->PSC`  
D. `SysTick->LOAD` và `SysTick->VAL`

### C. Bài tập vận dụng (`Bài 10.1 – Bài 10.7`)

1. **Bài 10.1:** Thiết kế hoàn chỉnh ứng dụng điều khiển LED D1 (`PA6`) bằng PWM `1 kHz` với hai chế độ hoạt động (`RUN_MODE1`, `RUN_MODE2`) và trạng thái `STOP`, sử dụng nút `K0` (`PE4`), `K1` (`PE3`) qua `EXTI` và LED báo trạng thái D3 (`PA7`).
2. **Bài 10.2:** Mở rộng ứng dụng ở Bài 10.1 bằng cách dùng `TIM6` (`20 ms`) biến thiên độ sáng mượt và bổ sung nút `WK_UP` (`PA0`, Active-High, `EXTI0`) để đảo nhanh tốc độ Fade (chậm `1%`/bước ↔ nhanh `5%`/bước).
3. **Bài 10.3:** Phân tích lỗi cấu hình GPIO (mã `DBG-01`) khiến LED D3 không bật khi chuyển sang `RUN`; lập bảng giá trị `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->ODR` trước và sau khi sửa.
4. **Bài 10.4:** Phân tích lỗi cấu hình EXTI/NVIC (mã `DBG-02` và `DBG-03`) khiến nhấn `K1` không vào `EXTI3_IRQHandler()`; chứng minh bằng ảnh chụp `SYSCFG->EXTICR1`, `EXTI->IMR`, `EXTI->PR` và `NVIC->ISER`.
5. **Bài 10.5:** Phân tích lỗi xung nhịp Timer (mã `DBG-04`) khiến chu kỳ Fade thực tế sai gấp `2` lần so với tính toán; kiểm chứng `RCC->CFGR`, `TIM6->PSC`, `TIM6->ARR` và đo lại bằng Oscilloscope.
6. **Bài 10.6:** Phân tích lỗi cấu hình PWM (mã `DBG-05`) khiến LED D1 sáng ngược hoặc không xuất xung trên `PA6`; kiểm tra đầy đủ 10 điểm ở Mục 10.6.6.
7. **Bài 10.7 *(Bài tập tổng hợp đánh giá)*:** Xây dựng ứng dụng tích hợp hoàn chỉnh và lập **Báo cáo phân tích Debugger** đúng theo **Mẫu Bảng 10.13** cho ít nhất **hai lỗi** (một lỗi phần cứng Cấp độ 2 và một lỗi phối hợp/đồng bộ Cấp độ 3), nêu đầy đủ 7 mục: hiện tượng, giả thuyết, điểm kiểm tra, dữ liệu quan sát, phân tích, sửa lỗi và bằng chứng kiểm chứng sau sửa.

### 10.9.1 Đáp án trắc nghiệm nhanh

`1-B`, `2-B`, `3-B`, `4-B`, `5-A`, `6-C`, `7-B`, `8-A`.

---

## 10.10 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual Rev 21 (June 2024)*: Chapter 7 (*RCC*), Chapter 8 (*GPIO*), Chapter 12 (*EXTI & NVIC*), Chapter 18 (*TIM2–TIM5*), Chapter 20 (*TIM6/TIM7*), Chapter 38 (*Debug support – DBGMCU, SWD, CoreSight*).
2. STMicroelectronics, *PM0214 Programming Manual*: Cortex-M4 core registers (`R0–R15`, `xPSR`), Exception entry/return (`EXC_RETURN`), NVIC registers (`ISER`, `ISPR`, `IABR`, `IPR`).
3. STMicroelectronics, *UM2609: STM32CubeIDE User Guide* — Debug perspectives, Breakpoints, Live Expressions, SFRs, Memory Browser, SWD configuration.
4. STMicroelectronics, *STM32F407xx Datasheet* & Sơ đồ nguyên lý **Kit F4VE (`STM32F407VET6`)**: `LED D1 (PA6)`, `LED D3 (PA7)` Active-Low; `K0 (PE4)`, `K1 (PE3)` Active-Low; `WK_UP (PA0)` Active-High; cổng nạp gỡ lỗi `SWD` (`SWDIO = PA13`, `SWCLK = PA14`).

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 09 - Input Capture và Đo lường Tín hiệu|← Chương 9: Input Capture và Đo lường Tín hiệu]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Phụ lục B - Ngân hàng Đáp án và Hướng dẫn Giải bài tập|Phụ lục B: Ngân hàng Đáp án →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_10 #tich_hop_he_thong #debugger #swd #fsm #gpio #exti #timer #pwm #bare_metal #hal
