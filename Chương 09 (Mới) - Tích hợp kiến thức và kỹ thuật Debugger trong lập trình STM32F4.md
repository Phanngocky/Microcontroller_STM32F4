> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 08: Input Capture và Đo lường Tín hiệu](Chương%2008%20(Mới)%20-%20Input%20Capture%20và%20Đo%20lường%20Tín%20hiệu.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Phụ lục B - Ngân hàng Đáp án và Hướng dẫn Giải bài tập|Phụ lục B: Ngân hàng Đáp án →]]

---

# Chương 9: Tích hợp kiến thức và kỹ thuật Debugger trong lập trình STM32F4

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Là chương tổng hợp kết thúc học phần **Cơ sở Vi điều khiển STM32F4** trong thời lượng **Buổi 12 (3 giờ)**, chương này được tổ chức theo **hai trục gắn kết chặt chẽ với một sản phẩm học tập thống nhất**:
> 1. **Trục 1 – Thiết kế và triển khai ứng dụng tích hợp:** Phân tích yêu cầu, phân rã chức năng, thiết kế máy trạng thái hữu hạn (**FSM**) và tổ chức chương trình mô-đun phối hợp **GPIO, EXTI/NVIC, Timer (`TIM6`) và PWM (`TIM3`)** chạy ổn định trên **Kit F4VE (`STM32F407VET6`)**.
> 2. **Trục 2 – Kiểm chứng và phân tích lỗi bằng Debugger:** Sử dụng **Debugger** để kiểm chứng thanh ghi, quan sát luồng thực thi và thực hiện **quy trình phân tích lỗi 6 bước dựa trên giả thuyết và bằng chứng**, hoàn thành **Báo cáo phân tích lỗi Debugger** trên chính ứng dụng FSM đã xây dựng.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có thể:
> 1. Phân tích bài toán nhúng đa ngoại vi, phân rã chức năng, thiết kế **sơ đồ máy trạng thái (FSM)**, xác định luồng dữ liệu/sự kiện và tổ chức chương trình theo kiến trúc mô-đun không chặn trước khi viết mã.
> 2. Phối hợp chính xác **GPIO, EXTI/NVIC, Timer và PWM** trên Kit F4VE; áp dụng đúng `volatile`, bảo vệ đoạn găng bằng `PRIMASK` và xử lý cờ sự kiện không mất mẫu.
> 3. Phân biệt rạch ròi **Build – Download/Flash – Debug**, sử dụng thành thạo công cụ Debugger ở **Cấp độ 1 (mã nguồn)** và **Cấp độ 2 (thanh ghi CPU/ngoại vi & bộ nhớ)**, đồng thời bước đầu thực hiện **Cấp độ 3 (phân tích lỗi phối hợp hệ thống)**.
> 4. Vận dụng **quy trình phân tích lỗi 6 bước dựa trên giả thuyết và bằng chứng thanh ghi**, **giải thích được vì sao hệ thống hoạt động sai dựa trên bằng chứng quan sát được** thay vì chỉ sửa cho chương trình chạy.
> 5. Hoàn thành ứng dụng FSM điều khiển LED trên Kit F4VE và lập **báo cáo phân tích lỗi Debugger** có đầy đủ minh chứng cho các bài tập cài lỗi đại diện (`DBG-01` đến `DBG-08`).

> [!NOTE] **Kiến thức kế thừa từ Chương 01 đến Chương 08 (Buổi 13–14):**
> - **Chương 01–02:** Kiến trúc hệ thống, cơ chế khởi động, Clock Tree chuẩn `168 MHz` (`APB1 TIMCLK = 84 MHz`), bản đồ bộ nhớ `Base + Offset`, con trỏ thanh ghi CMSIS, `volatile` và tổ chức mô-đun `.h/.c`.
> - **Chương 03–05:** Cấu hình GPIO trên Kit F4VE (`LED D1 = PA6`, `LED D3 = PA7` Active-Low; `K0 = PE4`, `K1 = PE3` Active-Low; `WK_UP = PA0` Active-High), trục thời gian không chặn `SysTick`, mô hình *ISR ghi nhận sự kiện → `main()` xử lý* của NVIC/EXTI.
> - **Chương 06–08:** Timer định thời `TIM6`, Output Compare/PWM (`TIM3`, cực tính `CCxP`, Preload `OCxPE`) và kỹ thuật đo kiểm Input Capture.

> [!IMPORTANT] **Quy ước phần cứng và gán chân chuẩn của Board Kit STM32F407VET6 (F4VE)**
> Toàn bộ mã nguồn, ví dụ minh họa, bài thực hành tổng hợp và bộ bài tập Debugger (`DBG-01` đến `DBG-08`) trong Chương 09 sử dụng thống nhất cấu hình phần cứng của **Kit F4VE (`STM32F407VET6`, LQFP100)**:
> - **Nguồn xung nhịp chuẩn:** Thạch anh ngoài `HSE = 8 MHz`, xung hệ thống `SYSCLK = HCLK = 168 MHz`, `PCLK1 = 42 MHz` → **`TIMCLK (APB1) = 84 MHz`** (`TIM3`, `TIM6`); `PCLK2 = 84 MHz` → **`TIMCLK (APB2) = 168 MHz`**.
> - **Lưu ý chân ngoại vi onboard cần tránh xung đột khi mở rộng:** `PB0`, `PB3–PB5` (Flash W25Q16); `PB1` (đèn nền TFT); `PB6–PB8` (header nRF24L01); nhóm Port D/E (bus FSMC khi cắm màn hình TFT). Luôn kiểm tra sơ đồ phiên bản bo mạch thực tế trước khi đấu nối ngoại vi ngoài.

| Chân MCU | Linh kiện / Giao tiếp trên Kit F4VE | Cấu hình điện & Chế độ | Vai trò trong ứng dụng & Debug Chương 09 |
| :-: | :--- | :--- | :--- |
| **`PA6`** | **LED D1** (Onboard) | Active-Low (Sink, `0 V` sáng), `AF2` (`TIM3_CH1`) | Ngõ ra **PWM `1 kHz`** điều khiển độ sáng (`CC1P = 1`) |
| **`PA7`** | **LED D3** (Onboard) | Active-Low (Sink, `0 V` sáng), GPIO Output | Đèn báo trạng thái hệ thống (`RUN`: sáng, `STOP`: tắt) |
| **`PE4`** | **Nút nhấn `K0`** (Onboard) | Active-Low (`Pull-up`), `EXTI4` sườn xuống | Chuyển đổi trạng thái **`RUN ↔ STOP`** |
| **`PE3`** | **Nút nhấn `K1`** (Onboard) | Active-Low (`Pull-up`), `EXTI3` sườn xuống | Chuyển đổi chế độ **`MODE 1 ↔ MODE 2`** |
| **`PA0`** | **Nút nhấn `WK_UP`** (Onboard) | Active-High (`Pull-down`), `EXTI0` sườn lên | Dùng cho bài tập mở rộng (`Bài 9.2`: đổi tốc độ Fade) |
| **`PA13`, `PA14`** | **Cổng Debug SWD** (`SWDIO`, `SWCLK`) | Mặc định `AF0` kết nối **ST-LINK V2** | **Tuyệt đối không cấu hình đè làm GPIO thường** khi Debug |

*Bảng 9.1 – Quy ước gán chân chuẩn của Board Kit STM32F407VET6 (F4VE) áp dụng xuyên suốt Chương 09.*

---

## 9.1 Tổng quan về tích hợp hệ thống nhúng

### 9.1.1 Phân biệt tích hợp ngoại vi và tích hợp chương trình

Trong các chương trước, từng thành phần của vi điều khiển STM32F4 — từ kiến trúc lõi, xung nhịp, C nhúng, GPIO, SysTick, NVIC/EXTI đến Timer, PWM và Input Capture — đều được khảo sát qua cấu trúc phần cứng và các ví dụ trọng tâm. Khi ghép nhiều ngoại vi vào một ứng dụng hoàn chỉnh, sinh viên cần phân biệt rõ hai khía cạnh:
- **Tích hợp ngoại vi (Phần cứng):** Cho phép nhiều ngoại vi (GPIO, EXTI, `TIM6`, `TIM3`) cùng hoạt động trên một chip mà không xung đột chân, xung đột Timer hay sai nguồn xung nhịp.
- **Tích hợp chương trình (Phần mềm):** Thách thức cốt lõi nằm ở việc **quản lý trạng thái dùng chung**, **quản lý sự kiện không đồng bộ**, **tổ chức thứ tự xử lý**, **đồng bộ dữ liệu giữa ISR và chương trình chính** và **bảo đảm các tác vụ không chặn lẫn nhau**.

### 9.1.2 Các thành phần tham gia và tổng kết cụm Timer (`Chương 06–08`)

Bảng 9.2 tóm tắt vai trò phối hợp của các thành phần cốt lõi trong ứng dụng tích hợp:

| Thành phần | Vai trò trong hệ thống tích hợp |
| :--- | :--- |
| **GPIO** | Tiếp nhận tín hiệu nút nhấn (`PE4`, `PE3`), điều khiển đèn báo (`PA7`), ánh xạ chân `AF` cho PWM (`PA6`) |
| **EXTI** | Phát hiện cạnh chuyển mức bất đồng bộ từ chân nút nhấn (`EXTI4`, `EXTI3`) |
| **NVIC** | Quản lý mức ưu tiên và điều phối chuyển CPU vào trình phục vụ ngắt (`ISR`) |
| **Timer (`TIM6`, `TIM3`)** | Tạo mốc thời gian định kỳ (`TIM6`, `20 ms`) và phát xung điều khiển (`TIM3_CH1` PWM `1 kHz`) |
| **CPU & `main()`** | Quản lý máy trạng thái (**FSM**), tiếp nhận cờ sự kiện đồng bộ và điều phối cập nhật đầu ra |

*Bảng 9.2 – Vai trò phối hợp của các thành phần phần cứng và phần mềm trong ứng dụng tích hợp STM32F4.*

**Tổng kết vai trò ba chức năng Timer đã học (`Chương 06 – Chương 08`):** Dù ứng dụng FSM chính trong chương này chỉ dùng trực tiếp *Time-Base* (`TIM6`) và *PWM* (`TIM3`), toàn bộ cụm Timer của học phần gồm ba chức năng bổ trợ lẫn nhau:

| Chức năng Timer | Chương học | Vai trò cốt lõi trong hệ thống nhúng |
| :--- | :---: | :--- |
| **Time-Base** | Chương 06 | Tạo mốc thời gian định kỳ bằng phần cứng (`PSC`, `CNT`, `ARR`, `UIF`) |
| **Output Compare / PWM** | Chương 07 | Tạo sự kiện so khớp hoặc tín hiệu đầu ra (`OCxM`, `CCxP`, `CCRx`) |
| **Input Capture** | Chương 08 | Ghi nhận chính xác thời điểm xuất hiện cạnh tín hiệu đầu vào (`CNT → CCRx`) |

*Bảng 9.3 – Tổng kết vai trò ba chức năng Timer trong cụm Chương 06–08.*

### 9.1.3 Mô hình hoạt động ba lớp của ứng dụng tích hợp

Một ứng dụng nhúng có thể được tổ chức mạch lạc theo **ba lớp chức năng** (Hình 9.1):
- **Lớp 1 – Tiếp nhận sự kiện:** `GPIO/EXTI` và `Timer` tạo sự kiện phần cứng, gửi yêu cầu ngắt qua `NVIC`. `NVIC` chỉ đóng vai trò điều phối CPU thực thi `ISR`, **không trực tiếp xử lý logic hay điều khiển PWM**.
- **Lớp 2 – Xử lý và điều phối:** `ISR` xác nhận nguồn ngắt, xóa cờ phần cứng và ghi nhận sự kiện; `main()` đọc sự kiện an toàn, xử lý **FSM** và quyết định thông số mới.
- **Lớp 3 – Điều khiển đầu ra và kiểm chứng:** FSM cập nhật thông số PWM (`TIM3->CCR1`) và trạng thái GPIO (`LED D3`), đồng thời kiểm chứng song song bằng SWD Debugger và Oscilloscope/Logic Analyzer.

<div align="center">

![Sơ đồ khối ba lớp của ứng dụng tích hợp GPIO, EXTI, NVIC, Timer và PWM trên Kit F4VE](images/ch09/fig_9_1_integrated_system_architecture.png)

*Hình 9.1 – Sơ đồ khối tổng quát ba lớp của ứng dụng tích hợp GPIO, EXTI/NVIC, Timer và PWM trên Kit F4VE.*

</div>

---

## 9.2 Phân tích yêu cầu và thiết kế FSM

### 9.2.1 Bài toán điều khiển độ sáng LED theo trạng thái hệ thống

Xét bài toán tích hợp tiêu chuẩn trên **Kit F4VE (`STM32F407VET6`)** sử dụng `K0` (`PE4`), `K1` (`PE3`), `LED D1` (`PA6 = TIM3_CH1`, PWM Active-Low), `LED D3` (`PA7`, GPIO Output Active-Low) và `TIM6` (`20 ms`):

1. **Trạng thái khởi tạo an toàn sau Reset:** Hệ thống mặc định ở trạng thái **`STOP`**; cả **LED D1 và LED D3 đều tắt**. Phải cấu hình PWM ở trạng thái an toàn (`CCR1 = 0`, `CC1P = 1`) và đặt `PA7 = HIGH` (`BSRR = 1 << 7`) trước khi cho phép đầu ra để **không làm LED lóe sáng trong quá trình khởi tạo**.
2. Nút nhấn **`K0` (`PE4`)** chuyển đổi giữa trạng thái **`RUN`** và **`STOP`**.
3. Nút nhấn **`K1` (`PE3`)** chuyển đổi chế độ điều khiển LED khi hệ thống đang chạy (`RUN_MODE1 ↔ RUN_MODE2`).
4. Ở trạng thái **`STOP`**: LED D1 (`PA6`) tắt (`Duty = 0%`) và LED D3 (`PA7`) tắt.
5. Ở trạng thái **`RUN_MODE1`**: LED D1 sáng ổn định (`Duty = 50%`), LED D3 sáng.
6. Ở trạng thái **`RUN_MODE2`**: độ sáng LED D1 biến thiên tuần hoàn mượt `0% → 100% → 0%` theo nhịp `20 ms` của `TIM6`, LED D3 sáng.
7. Sinh viên sử dụng **Debugger** để kiểm chứng chuyển trạng thái, đối chiếu thanh ghi ngoại vi và phân tích bộ lỗi cài sẵn.

### 9.2.2 Phân rã chức năng

Yêu cầu tổng thể được phân rã thành 5 mô-đun độc lập (Bảng 9.4), phân tách rõ hai khái niệm:
- **Event Processing (*Xử lý sự kiện*):** Tiếp nhận cờ sự kiện từ `K0`, `K1`, `TIM6` và chống dội nút nhấn.
- **Output Update (*Cập nhật đầu ra*):** Chỉ cập nhật phần cứng (`TIM3->CCR1` và `GPIOA->BSRR`) sau khi **FSM** đã xác định trạng thái mới. **ISR không trực tiếp quyết định trạng thái hoạt động của hệ thống.**

| Chức năng | Nhóm | Đầu vào | Xử lý cốt lõi | Đầu ra |
| :--- | :---: | :--- | :--- | :--- |
| **1. Chuyển RUN / STOP** | Event / FSM | Cờ `K0` (`EXTI4`) | Đảo trạng thái giữa `STOP` và `RUN_MODE1` | `g_state` |
| **2. Đổi chế độ điều khiển** | Event / FSM | Cờ `K1` (`EXTI3`) | Đổi qua lại `RUN_MODE1 ↔ RUN_MODE2` (chỉ khi đang `RUN`) | `g_state` |
| **3. Cập nhật nhịp độ sáng** | Event / FSM | Cờ `TIM6` (`20 ms`) | Tăng/giảm `g_duty` theo bước `±2%` trong dải `0..100%` | `g_duty` |
| **4. Điều khiển LED PWM** | Output Update | `g_state`, `g_duty` | Quy đổi an toàn sang `CCR1` và ghi `TIM3->CCR1` | PWM trên `PA6` |
| **5. Hiển thị trạng thái** | Output Update | `g_state` | Ghi nguyên tử `GPIOA->BSRR` bật/tắt LED D3 (Active-Low) | Mức logic `PA7` |

*Bảng 9.4 – Phân rã năm chức năng theo hướng Event Processing, FSM và Output Update.*

### 9.2.3 Xây dựng sơ đồ máy trạng thái hữu hạn (FSM)

Hệ thống giữ gọn 3 trạng thái: `STOP`, `RUN_MODE1` và `RUN_MODE2` (Bảng 9.5 và Hình 9.2). Khi hai nút `K0` và `K1` được nhấn gần như đồng thời trong cùng một vòng lặp, `main()` áp dụng **thứ tự ưu tiên cố định: kiểm tra `K0` (`RUN/STOP`) trước `K1` (đổi chế độ)** để tránh chuyển nhầm trạng thái.

| Trạng thái hiện tại | Sự kiện đầu vào | Trạng thái kế tiếp | Hành động kèm theo |
| :--- | :--- | :--- | :--- |
| **`STOP`** | Nhấn `K0` (`PE4`) | **`RUN_MODE1`** | Đặt `g_duty = 50%`, bật LED D3 |
| **`STOP`** | Nhấn `K1` (`PE3`) | **`STOP`** *(giữ nguyên)* | Không thay đổi trạng thái |
| **`STOP`** | Sự kiện `TIM6` (`20 ms`) | **`STOP`** *(giữ nguyên)* | Không thực hiện Fade; giảm bộ đếm khóa chống dội |
| **`RUN_MODE1`** | Nhấn `K0` (`PE4`) | **`STOP`** | Đặt `g_duty = 0%`, tắt LED D3 |
| **`RUN_MODE1`** | Nhấn `K1` (`PE3`) | **`RUN_MODE2`** | Khởi chạy biến thiên độ sáng tuần hoàn |
| **`RUN_MODE1`** | Sự kiện `TIM6` (`20 ms`) | **`RUN_MODE1`** *(giữ nguyên)* | Không thay đổi độ sáng (`g_duty = 50%`) |
| **`RUN_MODE2`** | Nhấn `K0` (`PE4`) | **`STOP`** | Đặt `g_duty = 0%`, tắt LED D3 |
| **`RUN_MODE2`** | Nhấn `K1` (`PE3`) | **`RUN_MODE1`** | Giữ cố định `g_duty = 50%` |
| **`RUN_MODE2`** | Sự kiện `TIM6` (`20 ms`) | **`RUN_MODE2`** *(giữ nguyên)* | Cập nhật `g_duty ± 2%` (đảo chiều tại `0%` và `100%`) |

*Bảng 9.5 – Bảng chuyển trạng thái FSM đầy đủ của ứng dụng điều khiển LED.*

<div align="center">

![Sơ đồ máy trạng thái hữu hạn FSM của ứng dụng điều khiển LED theo nút nhấn K0, K1 và nhịp TIM6](images/ch09/fig_9_2_led_fsm_and_events.png)

*Hình 9.2 – Sơ đồ máy trạng thái hữu hạn (FSM) minh họa sự kiện chuyển trạng thái (`K0`, `K1`) và sự kiện thực hiện hành động trong trạng thái (`TIM6 20 ms`).*

</div>

### 9.2.4 Thiết kế cấu trúc chương trình mô-đun

Vòng lặp `main()` tổ chức có chủ đích thành 3 bước tách biệt trách nhiệm (không chia nhỏ tùy ý):
- **`Process_Events()`:** Lấy các cờ sự kiện từ ISR trong đoạn găng ngắn và xử lý chống dội nút nhấn.
- **`Update_State()`:** Cập nhật máy trạng thái FSM dựa trên các sự kiện hợp lệ vừa thu được.
- **`Update_Outputs()`:** Cập nhật `TIM3->CCR1` (PWM) và `GPIOA->BSRR` (LED D3) theo trạng thái mới.

```c
int main(void) {
    System_Init();                                 /* Clock 168 MHz, nhóm ưu tiên NVIC */
    GPIO_Init();                                   /* K0 (PE4), K1 (PE3), LED D3=HIGH (PA7), PA6 AF2 */
    EXTI_Init();                                   /* SYSCFG + EXTI3/EXTI4 sườn xuống + NVIC */
    TIM6_Init_20ms();                              /* Nhịp cập nhật 20 ms (UIF/UIE) */
    TIM3_PWM_Init_1kHz();                          /* PWM 1 kHz trên PA6, CCR1=0, CC1P=1, OC1PE=1 */

    while (1) {
        Process_Events();                          /* Thu thập cờ an toàn từ ISR, chống dội nút */
        Update_State();                            /* Cập nhật máy trạng thái FSM */
        Update_Outputs();                          /* Ghi TIM3->CCR1 và LED D3 PA7 */
    }
}
```

---

## 9.3 Tổ chức chương trình và quản lý sự kiện

### 9.3.1 Phân biệt chương trình chính và trình phục vụ ngắt (ISR)

Trên lõi đơn ARM Cortex-M4, **ISR không chạy song song về mặt vật lý với `main()`**. Khi có yêu cầu ngắt hợp lệ được NVIC chấp nhận: CPU tạm dừng `main()`, phần cứng cất ngữ cảnh (*Stacking*), thực thi ISR ngắn gọn để xóa cờ ngoại vi và ghi nhận sự kiện, sau đó khôi phục ngữ cảnh (*Unstacking*) để quay lại `main()`.

### 9.3.2 `volatile`, bảo vệ đoạn găng bằng `PRIMASK` và chống mất sự kiện

Nguyên tắc thiết kế là giữ ISR cực ngắn (chỉ xác nhận cờ nguồn, xóa cờ phần cứng đúng quy ước và ghi nhận sự kiện), còn logic trạng thái nằm ở `main()`:

```c
static volatile uint8_t g_evt_k0  = 0U;
static volatile uint8_t g_evt_k1  = 0U;
static volatile uint8_t g_evt_tim = 0U;

void EXTI4_IRQHandler(void) {
    if ((EXTI->PR & EXTI_PR_PR4) != 0U) {
        EXTI->PR = EXTI_PR_PR4;                    /* W1C: ghi 1 để xóa cờ pending EXTI4 */
        g_evt_k0 = 1U;
    }
}

void EXTI3_IRQHandler(void) {
    if ((EXTI->PR & EXTI_PR_PR3) != 0U) {
        EXTI->PR = EXTI_PR_PR3;                    /* W1C: ghi 1 để xóa cờ pending EXTI3 */
        g_evt_k1 = 1U;
    }
}
```

> [!WARNING] **Bốn lưu ý kỹ thuật bắt buộc về `volatile`, đồng bộ và cờ sự kiện:**
> 1. **`volatile` không bảo đảm tính nguyên tử (*atomicity*):** `volatile` chỉ ngăn trình biên dịch tối ưu hóa bỏ qua việc đọc/ghi bộ nhớ; **không phải mọi biến trong chương trình đều cần `volatile`** (chỉ dùng cho biến được ISR cập nhật hoặc dùng chung giữa ISR và `main()`). Một phép đọc/ghi đơn biến 8-bit căn chỉnh tự nhiên trên Cortex-M4 có thể nguyên tử ở mức truy cập đơn, nhưng chuỗi **đọc rồi xóa (`if (g_evt_k1) { g_evt_k1 = 0; }`) vẫn có thể mất sự kiện** nếu ISR ghi lại cờ đúng giữa hai thao tác đọc và xóa của `main()`.
> 2. **Bảo vệ đoạn găng bằng cách lưu và khôi phục `PRIMASK`:** Khi `main()` lấy và xóa các cờ sự kiện dùng chung với ISR, phải lưu trạng thái ngắt hiện tại rồi mới tắt tạm thời, sau đó khôi phục đúng trạng thái ban đầu — **không mặc định gọi `__enable_irq()`** vì có thể làm bật ngắt ngoài ý muốn nếu trước đó hệ thống đang tắt ngắt.
> 3. **Giới hạn của cờ nhị phân `0/1`:** Cờ nhị phân có thể gộp nhiều sự kiện `TIM6` thành một nếu `main()` xử lý chậm hơn `20 ms`, làm chậm tốc độ Fade. **Phương án 1** (cờ nhị phân) chỉ hợp lệ khi bảo đảm vòng lặp chính xử lý nhanh hơn `20 ms`; **Phương án 2** (dùng biến đếm sự kiện hoặc mốc `HAL_GetTick()`) dùng khi cần không bỏ qua nhịp cập nhật.
> 4. **Phân biệt cơ chế xóa cờ:** `EXTI->PR` theo cơ chế **W1C (ghi `1` để xóa)**; `TIMx->SR` theo cơ chế **W0C (ghi `0` để xóa)**. Không dùng `|=` tùy tiện lên thanh ghi trạng thái.

Hàm lấy cờ sự kiện an toàn trong đoạn găng ngắn:

```c
static void App_FetchEvents(uint8_t *k0, uint8_t *k1, uint8_t *tim) {
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    *k0  = g_evt_k0;  g_evt_k0  = 0U;
    *k1  = g_evt_k1;  g_evt_k1  = 0U;
    *tim = g_evt_tim; g_evt_tim = 0U;
    __set_PRIMASK(primask);                        /* Khôi phục đúng trạng thái ngắt ban đầu */
}
```

### 9.3.3 Quản lý sự kiện định kỳ từ Timer

Với `TIM6` trên APB1 (`TIMCLK = 84 MHz`), chọn `PSC = 8399` (`10 kHz`, `0,1 ms/tick`) và `ARR = 199` (`200` bước) để phát sự kiện định kỳ đúng **`20 ms`**. Điều kiện bắt buộc: ISR chỉ xóa `UIF` và ghi nhận sự kiện (không thực hiện Fade trong ISR), đồng thời `main()` phải xử lý xong mỗi lượt vòng lặp trong thời gian nhỏ hơn `20 ms` để không tích tụ/gộp sự kiện:

```c
void TIM6_DAC_IRQHandler(void) {
    if ((TIM6->SR & TIM_SR_UIF) != 0U) {
        TIM6->SR  = ~TIM_SR_UIF;                   /* W0C: ghi 0 xóa đúng bit UIF */
        g_evt_tim = 1U;
    }
}
```

### 9.3.4 Tổ chức vòng lặp chính không chặn

Khái niệm **không chặn (*non-blocking*)** không có nghĩa mọi hàm thực thi tức thời bằng `0 µs`, mà nghĩa là **mọi hàm xử lý trong `main()` đều có thời gian thực thi hữu hạn, ngắn hơn chu kỳ sự kiện và không chứa vòng lặp chờ kéo dài**. Nếu gọi `HAL_Delay(1000)` trong `while (1)`, toàn bộ vòng lặp chính bị đóng băng `1 s`: các sự kiện `TIM6` (`20 ms`) bị gộp mất khiến hiệu ứng Fade giật cục, và phản hồi nút nhấn `K0`/`K1` ở `main()` bị trễ tới `1 s`.

---

## 9.4 Tích hợp GPIO, EXTI, Timer và PWM

### 9.4.1 Công thức PWM áp dụng

Công thức dưới đây áp dụng đúng cho cấu hình **PWM Mode 1, căn cạnh (`Edge-aligned`), đếm lên (`Up-counting`), sử dụng clock Timer nội bộ** (không áp dụng cho chế độ *Center-aligned*):

$$
f_{\text{PWM}} = \frac{f_{\text{TIM}}}{(\text{PSC} + 1)(\text{ARR} + 1)}, \qquad D\ (\%) = \frac{\text{CCR}}{\text{ARR} + 1} \times 100\%
$$

Trên Kit F4VE, LED D1 tại `PA6` (`TIM3_CH1`, `AF2`) là **Active-Low**. Đặt `PSC = 83`, `ARR = 999` (`f_PWM = 1 kHz`), `OC1M = 110b`, `OC1PE = 1` và **`CC1P = 1`** để giá trị `duty` (`0..100%`) tỷ lệ thuận với thời gian LED sáng.

### 9.4.2 Điều khiển PWM theo trạng thái và mã chương trình hoàn chỉnh

Bảng 9.6 quy định đầu ra theo từng trạng thái FSM, và đoạn mã dưới đây thống nhất nguyên tắc: **chỉ các biến `g_evt_*` dùng chung với ISR mới khai báo `volatile`**; các biến chỉ dùng trong `main()` (`s_state`, `s_duty`, `s_fade_step`, `s_lock_k0_cnt`, `s_lock_k1_cnt`) không khai báo `volatile`:

| Trạng thái FSM | Duty mục tiêu LED D1 (`PA6`) | Trạng thái LED D3 (`PA7`) |
| :--- | :--- | :--- |
| **`STOP`** | `0%` (`CCR1 = 0`) | Tắt (`BSRR = 1 << 7` → `HIGH`) |
| **`RUN_MODE1`** | Cố định `50%` (`CCR1 = 500`) | Sáng (`BSRR = 1 << (7 + 16)` → `LOW`) |
| **`RUN_MODE2`** | Biến thiên tuần hoàn `0% → 100% → 0%` (bước `2%` mỗi `20 ms`) | Sáng (`BSRR = 1 << (7 + 16)` → `LOW`) |

*Bảng 9.6 – Bảng ánh xạ đầu ra LED D1 (PWM) và LED D3 (GPIO) theo trạng thái FSM.*

```c
typedef enum {
    SYS_STOP      = 0U,
    SYS_RUN_MODE1 = 1U,
    SYS_RUN_MODE2 = 2U
} SystemState_t;

/* Các biến nội bộ chỉ dùng trong main() -> KHÔNG cần volatile */
static SystemState_t s_state       = SYS_STOP;
static uint8_t       s_duty        = 0U;
static int8_t        s_fade_step   = 2;
static uint8_t       s_lock_k0_cnt = 0U;           /* Khóa chống dội: 10 * 20 ms = 200 ms */
static uint8_t       s_lock_k1_cnt = 0U;
static uint8_t       s_req_k0      = 0U;
static uint8_t       s_req_k1      = 0U;
static uint8_t       s_req_tim     = 0U;

void Set_PWM_Duty(uint8_t duty_percent) {
    uint32_t arr = TIM3->ARR;
    if (duty_percent > 100U) { duty_percent = 100U; }

    /* Trên Timer 16-bit, để biểu diễn 100% cần CCR1 = ARR + 1 (yêu cầu ARR < 0xFFFF).
     * Nếu tái sử dụng với ARR == 0xFFFF, kẹp giá trị cực đại về 0xFFFF. */
    uint32_t ccr = (uint32_t)(((uint64_t)(arr + 1U) * duty_percent) / 100U);
    if (ccr > 0xFFFFU) { ccr = 0xFFFFU; }
    TIM3->CCR1 = ccr;
}

void Process_Events(void) {
    uint8_t raw_k0 = 0U, raw_k1 = 0U, raw_tim = 0U;
    App_FetchEvents(&raw_k0, &raw_k1, &raw_tim);

    if (raw_tim != 0U) {
        if (s_lock_k0_cnt > 0U) { s_lock_k0_cnt--; }
        if (s_lock_k1_cnt > 0U) { s_lock_k1_cnt--; }
        s_req_tim = 1U;
    }
    if ((raw_k0 != 0U) && (s_lock_k0_cnt == 0U)) {
        s_lock_k0_cnt = 10U;
        s_req_k0      = 1U;
    }
    if ((raw_k1 != 0U) && (s_lock_k1_cnt == 0U)) {
        s_lock_k1_cnt = 10U;
        s_req_k1      = 1U;
    }
}

void Update_State(void) {
    /* Ưu tiên xử lý K0 (RUN/STOP) trước K1 nếu nhấn đồng thời */
    if (s_req_k0 != 0U) {
        s_req_k0 = 0U;
        if (s_state == SYS_STOP) {
            s_state = SYS_RUN_MODE1;
            s_duty  = 50U;
        } else {
            s_state = SYS_STOP;
            s_duty  = 0U;
        }
    }
    if (s_req_k1 != 0U) {
        s_req_k1 = 0U;
        if (s_state == SYS_RUN_MODE1) {
            s_state     = SYS_RUN_MODE2;
            s_duty      = 0U;
            s_fade_step = 2;
        } else if (s_state == SYS_RUN_MODE2) {
            s_state = SYS_RUN_MODE1;
            s_duty  = 50U;
        }
    }
    if (s_req_tim != 0U) {
        s_req_tim = 0U;
        if (s_state == SYS_RUN_MODE2) {
            int16_t next = (int16_t)s_duty + s_fade_step;
            if (next >= 100) {
                next        = 100;
                s_fade_step = -2;
            } else if (next <= 0) {
                next        = 0;
                s_fade_step = 2;
            }
            s_duty = (uint8_t)next;
        }
    }
}

void Update_Outputs(void) {
    if (s_state == SYS_STOP) {
        Set_PWM_Duty(0U);
        GPIOA->BSRR = (1UL << 7U);                 /* PA7 = HIGH -> Tắt LED D3 (Active-Low) */
    } else {
        Set_PWM_Duty(s_duty);
        GPIOA->BSRR = (1UL << (7U + 16U));         /* PA7 = LOW  -> Bật LED D3 (Active-Low) */
    }
}
```

### 9.4.3 Thanh ghi Preload / Shadow (`OC1PE`) và 9.4.4 Kiểm chứng kết quả

Khi `OC1PE = 1`, giá trị mới ghi vào `TIM3->CCR1` đi vào **thanh ghi Preload** và được chuyển sang **thanh ghi hoạt động (Shadow)** tại sự kiện cập nhật `UEV` tương ứng (tùy thuộc cấu hình `ARPE`, `UDIS`, `URS` của Timer), giúp tránh méo xung đột ngột giữa chu kỳ đang phát.

Để khẳng định hệ thống chạy đúng, phải kết hợp kiểm chứng thanh ghi trên **Debugger** và đo thực tế trên **Oscilloscope / Logic Analyzer** (Bảng 9.7). Lưu ý khi đo trên chân `PA6` với cực tính `CC1P = 1` (Active-Low), khoảng thời gian tín hiệu ở mức **`LOW` (`0 V`)** chính là khoảng thời gian LED D1 sáng.

| Trạng thái | Duty thiết lập | Tần số PWM | Kết quả quan sát trên Kit F4VE & Oscilloscope |
| :--- | :---: | :---: | :--- |
| **`STOP`** | `0%` | `1 kHz` | LED D1 và D3 đều tắt; chân `PA6` giữ mức `HIGH` (`3,3 V`) |
| **`RUN_MODE1`** | `50%` | `1 kHz` | LED D1 sáng ổn định, D3 sáng; `PA6` có xung vuông `1 kHz`, mức `LOW` rộng `500 µs` |
| **`RUN_MODE2`** | `0–100%` | `1 kHz` | Độ sáng LED D1 tăng giảm tuần hoàn, D3 sáng; độ rộng mức `LOW` biến thiên mượt `0 ↔ 1 000 µs` |

*Bảng 9.7 – Bảng kết quả mong đợi khi kiểm chứng ứng dụng FSM trên Kit F4VE.*

---

## 9.5 Kỹ thuật Debugger trong phát triển STM32F4

### 9.5.1 Phân biệt Build – Download/Flash – Debug

| Hoạt động | Mục đích | Điều hoạt động này CHƯA chứng minh được |
| :--- | :--- | :--- |
| **Build** | Biên dịch mã C thành mã máy và liên kết thành `.elf`/`.hex` | **Không chứng minh** chương trình chạy đúng logic hay cấu hình phần cứng đúng |
| **Download / Flash** | Nạp mã máy vào bộ nhớ Flash của STM32F407 qua ST-LINK | **Chỉ xác nhận nạp mã hoàn tất**, chưa chứng minh ngoại vi hay mạch điện đúng |
| **Debug** | Kiểm soát CPU (Halt/Step/BP), đọc biến, thanh ghi và bộ nhớ | Cần kết hợp đo kiểm thực tế với các lỗi thời gian thực |

*Bảng 9.8 – Phân biệt ba hoạt động Build, Download/Flash và Debug.*

### 9.5.2 Cấu trúc hệ thống Debug (SWD) và Ba cấp độ kỹ thuật Debugger

Giao tiếp **SWD (*Serial Wire Debug*)** kết nối mạch nạp **ST-LINK** với khối **CoreSight / Debug Access Port** bên trong lõi Cortex-M4 qua hai đường tín hiệu **`SWDIO`** và **`SWCLK`** (cùng `GND`, tùy chọn `NRST`) để điều khiển CPU và truy cập thanh ghi ngoại vi (Hình 9.3). Năng lực Debugger được phân thành **ba cấp độ**:
- **Cấp độ 1 – Debug mã nguồn *(bắt buộc thành thạo)*:** Breakpoint, Step Into/Over/Return (Out), Watch và Call Stack.
- **Cấp độ 2 – Debug phần cứng *(bắt buộc thành thạo)*:** CPU Registers, SFRs (`RCC`, `GPIO`, `TIM`, `EXTI`, `NVIC`) và Memory Browser.
- **Cấp độ 3 – Debug hệ thống *(phân tích lỗi phối hợp)*:** Ngắt, thời gian, đồng bộ ISR–`main()`, FSM và đối chiếu đo kiểm thực tế.

<div align="center">

![Cấu trúc hệ thống Debug SWD qua ST-LINK và Mô hình 3 cấp độ kỹ thuật Debugger trên STM32F4](images/ch09/fig_9_3_debug_system_swd_3levels.png)

*Hình 9.3 – Kiến trúc hệ thống gỡ lỗi phần cứng qua giao tiếp SWD (trên) và mô hình 3 cấp độ kỹ thuật Debugger (dưới).*

</div>

### 9.5.3 Thiết lập môi trường Debug (STM32CubeIDE chính & bảng đối chiếu Keil MDK)

Quy trình khởi chạy Debug minh họa trên **STM32CubeIDE**:
1. Kết nối Kit F4VE qua **ST-LINK (SWD)** (`SWDIO = PA13`, `SWCLK = PA14`), chọn cấu hình **Debug (`-O0 -g`)** và **Build** sạch lỗi.
2. Trong *Debug Configurations*, chọn đầu dò **ST-LINK (SWD)** và bật tải ảnh `.elf`.
3. Nhấn biểu tượng **Debug** để nạp Flash và đưa CPU dừng tại đầu `main()`.
4. Mở các cửa sổ cần thiết (*Expressions*, *SFRs*, *Registers*, *Memory Browser*, *Call Stack*) theo mục tiêu kiểm chứng.

| Cửa sổ / Thao tác Debug | Tên trong STM32CubeIDE | Tên tương ứng trong Keil MDK-ARM |
| :--- | :--- | :--- |
| Khởi chạy / Dừng Debug | *Debug (`F11`)* / *Terminate* | *Start/Stop Debug Session (`Ctrl+F5`)* |
| Chạy tiếp / Tạm dừng | *Resume (`F8`)* / *Suspend* | *Run (`F5`)* / *Stop* |
| Chạy từng bước | *Step Into (`F5`)*, *Over (`F6`)*, *Return (`F7`)* | *Step (`F11`)*, *Step Over (`F10`)*, *Step Out (`Ctrl+F11`)* |
| Quan sát biến | *Expressions / Live Expressions* | *Watch 1 / 2* |
| Quan sát thanh ghi ngoại vi | *SFRs* | *System Viewer → Peripherals* |
| Thanh ghi lõi CPU & Bộ nhớ | *Registers* / *Memory Browser* | *Registers* / *Memory 1–4* |

*Bảng 9.9 – Đối chiếu cửa sổ và thao tác Debugger giữa STM32CubeIDE và Keil MDK-ARM.*

### 9.5.4 Breakpoint và kỹ thuật đặt điểm dừng

- **Line Breakpoint:** Dừng tại dòng mã nguồn cụ thể (ví dụ sau `GPIO_Init()`, `TIM3_PWM_Init_1kHz()`).
- **Conditional Breakpoint:** Chỉ dừng khi điều kiện đúng (ví dụ `s_duty > 80`).
- **Hardware Breakpoint:** Sử dụng bộ so sánh địa chỉ phần cứng trong khối Debug của từng vi điều khiển. **Số lượng Hardware Breakpoint bị giới hạn bởi phần cứng Debug của từng chip**; khi vượt quá số lượng hỗ trợ, IDE sẽ không cho phép thêm Breakpoint mới hoặc phải chuyển sang cơ chế khác, vì vậy cần xóa bớt Breakpoint cũ không còn dùng.

### 9.5.5 Điều khiển luồng thực thi

| Thao tác | Chức năng | Tình huống sử dụng hợp lý |
| :--- | :--- | :--- |
| **Continue / Resume** | Chạy tiếp đến Breakpoint kế tiếp | Chờ sự kiện nút nhấn hoặc Timer |
| **Suspend / Pause** | Dừng tức thời CPU đang chạy | Kiểm tra CPU có bị treo trong `while` hay `HardFault_Handler` |
| **Step Into** | Đi sâu vào bên trong hàm được gọi | Khi nghi ngờ lỗi bên trong `Update_State()` hay `Set_PWM_Duty()` |
| **Step Over** | Chạy trọn hàm con, dừng ở dòng kế tiếp | Khi đã tin tưởng hàm con và chỉ muốn xem kết quả sau lời gọi |
| **Step Return / Step Out** | Chạy tiếp đến khi thoát khỏi hàm hiện tại | Quay nhanh về hàm gọi sau khi kiểm tra xong hàm con |
| **Reset** | Đưa MCU về trạng thái sau Reset | Tái hiện lại chuỗi khởi tạo từ đầu |

*Bảng 9.10 – Các thao tác điều khiển luồng thực thi trong Debugger (lưu ý: Step Into/Over/Out không phải công cụ để đo thời gian thực của Timer/PWM).*

### 9.5.6 Quan sát biến bằng Watch (*Expressions / Watch*)

Đưa các biến trạng thái và cờ (`s_state`, `s_duty`, `g_evt_k0`, `g_evt_k1`, `g_evt_tim`) vào *Expressions / Watch*. Lưu ý quan trọng: **không phải biến nào cũng luôn quan sát được chính xác khi bật tối ưu hóa trình biên dịch** — trình biên dịch có thể loại bỏ biến hoặc giữ biến trong thanh ghi CPU. Không nên giải quyết mọi trường hợp bằng cách khai báo tất cả biến là `volatile`.

### 9.5.7 Quan sát thanh ghi lõi CPU

| Thanh ghi CPU | Chức năng cốt lõi khi Debug |
| :--- | :--- |
| **`R0 – R12`** | Thanh ghi đa dụng chứa tham số hàm, biến trung gian và kết quả trả về (`R0`) |
| **`SP` (`R13`)** | Con trỏ ngăn xếp (`MSP`/`PSP`) — phát hiện nguy cơ tràn ngăn xếp (*Stack Overflow*) |
| **`LR` (`R14`)** | Lưu địa chỉ quay về khi gọi hàm; khi đang ở trong ISR chứa mã **`EXC_RETURN`** *(ví dụ `0xFFFFFFF9` là một trường hợp quay về Thread Mode dùng MSP và Basic Frame; giá trị cụ thể phụ thuộc chế độ ngăn xếp và trạng thái trở về)* |
| **`PC` (`R15`)** | Bộ đếm chương trình — chỉ thẳng địa chỉ lệnh máy đang chuẩn bị thực thi |
| **`xPSR`** | Thanh ghi trạng thái (`N/Z/C/V` và số hiệu ngoại lệ đang chạy trong `IPSR`) |

*Bảng 9.11 – Năm nhóm thanh ghi lõi ARM Cortex-M4 thường quan sát trên cửa sổ Registers.*

### 9.5.8 Quan sát thanh ghi ngoại vi (*SFRs / System Viewer*)

| Nhóm ngoại vi | Các thanh ghi bắt buộc quan sát | Nội dung kiểm chứng |
| :--- | :--- | :--- |
| **RCC & GPIO** | `RCC->AHB1ENR`, `GPIOx_MODER`, `OTYPER`, `PUPDR`, `IDR`, `ODR`, `AFR[0..1]` | Đã bật clock port chưa? Đúng chế độ Input/Output/AF (`AF2`) chưa? |
| **Timer & PWM** | `RCC->APB1ENR/2ENR`, `TIMx_CR1`, `PSC`, `CNT`, `ARR`, `SR`, `DIER`, `CCMR1/2`, `CCER`, `CCRx` | Clock Timer bật chưa? `CEN = 1`, `CNT` tăng? Đúng `OCxM`, `OCxPE`, `CCxE`, `CCxP`? *(Ghi chú mở rộng: chỉ kiểm tra thêm `BDTR.MOE` khi dùng Advanced Timer `TIM1`/`TIM8`)* |
| **EXTI & NVIC** | `RCC->APB2ENR` (`SYSCFGEN`), `SYSCFG_EXTICR1..4`, `EXTI_IMR`, `RTSR/FTSR`, `PR`; `NVIC_ISER/ISPR/IABR` | Đúng ánh xạ `PE3/PE4` chưa? Đúng sườn xuống? Đã mở `IMR` và bật kênh trên `NVIC_ISER`? |

*Bảng 9.12 – Các thanh ghi ngoại vi cốt lõi cần kiểm tra ở Cấp độ 2 (luôn kiểm tra `RCC` trước khi kiểm tra thanh ghi ngoại vi).*

### 9.5.9 Quan sát bộ nhớ bằng Memory Browser

*Memory Browser* hiển thị trực tiếp nội dung tại địa chỉ bộ nhớ (`Base + Offset`, ví dụ `GPIOA` tại `0x4002 0000`).

> [!CAUTION] **Cảnh báo tác dụng phụ khi đọc/ghi thanh ghi ngoại vi trong Debugger:**
> Trong chế độ Input Capture, **việc đọc `TIMx_CCRx` có thể làm xóa cờ `CCxIF`** theo cơ chế phần cứng của Timer; việc đọc hoặc ghi các thanh ghi khác cũng có thể có tác dụng phụ tùy loại ngoại vi. **Không tùy tiện đọc/ghi thanh ghi qua *Memory Browser* / *SFRs* khi chưa kiểm tra quy định trong Reference Manual (RM0090).**

### 9.5.10 Call Stack và 9.5.11 Debug chương trình có ngắt

- **Call Stack** hiển thị chuỗi lời gọi hàm đang xếp trên ngăn xếp (ví dụ `main() → Update_Outputs() → Set_PWM_Duty()`); khi dừng trong ISR sẽ thấy khung ngắt nối về hàm bị gián đoạn.
- **Ba nguyên tắc khi Debug chương trình có ngắt (`TIM3` và `TIM6`):**
  1. Breakpoint trong ISR làm gián đoạn thời gian thực và khiến các ngắt định kỳ (như `TIM6 20 ms`) tích tụ ở trạng thái *Pending*.
  2. `TIM3` và `TIM6` có thể tiếp tục chạy hoặc bị dừng khi CPU dừng tại Breakpoint tùy thuộc bit **Debug Freeze** (`DBGMCU->APB1FZ` cho `DBG_TIM3_STOP` và `DBG_TIM6_STOP`).
  3. Không dùng thao tác `Step` để đánh giá chu kỳ `TIM6` hay độ rộng xung PWM `TIM3`.

### 9.5.12 Ảnh hưởng tối ưu hóa (`Debug` vs `Release`) và 9.5.13 Bảng tra cứu nhanh

Luôn phân tích lỗi ở cấu hình **Debug (`-O0 -g`)**, sau đó kiểm chứng lại trên **Release (`-O2`/`-Os`)** để phát hiện lỗi quên `volatile` ở biến dùng chung với ISR. Bảng 9.13 tóm tắt công cụ tra cứu nhanh:

| Khi cần kiểm tra | Công cụ Debugger phù hợp | Dữ liệu mục tiêu |
| :--- | :--- | :--- |
| Chuỗi hàm đã đi qua / đang bị treo ở đâu? | **Pause** + **Call Stack** | Vị trí dừng hiện tại (`PC`), hàm đang kẹt |
| Giá trị biến trạng thái thay đổi thế nào? | **Expressions / Watch** | `s_state`, `s_duty`, `g_evt_*` |
| Đã cấp clock & cấu hình đúng chân GPIO chưa? | **SFRs / System Viewer** | `RCC->AHB1ENR`, `MODER`, `PUPDR`, `AFR` |
| Timer & PWM có chạy đúng thông số không? | **SFRs / System Viewer** | `RCC->APB1ENR`, `CR1.CEN`, `CNT`, `PSC`, `ARR`, `CCMR1`, `CCER`, `CCR1` |
| Ngắt EXTI/NVIC có phát sinh và được phục vụ? | **SFRs / System Viewer** | `RCC->APB2ENR`, `SYSCFG_EXTICR`, `EXTI_IMR/PR`, `NVIC_ISER/ISPR` |
| Lỗi chỉ xuất hiện tại một ngưỡng dữ liệu? | **Conditional Breakpoint** | Điều kiện dừng (ví dụ `s_duty > 80`) |

*Bảng 9.13 – Bảng tra cứu nhanh công cụ Debugger.*

---

## 9.6 Quy trình phân tích và gỡ lỗi

### 9.6.1 Phân biệt sáu loại lỗi trong lập trình nhúng

| Loại lỗi | Biểu hiện điển hình | Công cụ phát hiện chính |
| :--- | :--- | :--- |
| **Lỗi cú pháp** | Trình biên dịch báo lỗi, không tạo file đối tượng | Compiler |
| **Lỗi liên kết** | Báo `undefined reference` (thiếu hàm/biến hoặc sai tên) | Linker |
| **Lỗi cấu hình phần cứng** | Build & nạp xong nhưng ngoại vi im lặng hoặc sai cực tính | Debugger **SFRs / System Viewer** |
| **Lỗi logic** | Ngoại vi chạy nhưng FSM/tính toán ra kết quả sai | **Breakpoint, Watch, Call Stack** |
| **Lỗi thời gian** | Tần số, chu kỳ hoặc độ rộng xung sai lệch (ví dụ sai `2` lần) | Debugger + **Oscilloscope / Logic Analyzer** |
| **Lỗi đồng bộ** | Mất sự kiện nút nhấn, ghi đè cờ, biến bị sửa giữa chừng bởi ISR | Debugger + phân tích **ISR và biến dùng chung** |

*Bảng 9.14 – Phân loại sáu nhóm lỗi thường gặp khi phát triển phần mềm nhúng.*

### 9.6.2 Quy trình phân tích lỗi sáu bước theo giả thuyết

Tuân thủ **quy trình 6 bước dựa trên bằng chứng** (Hình 9.4): *(1) Xác định hiện tượng → (2) Đưa ra giả thuyết → (3) Chọn điểm quan sát → (4) Thu thập bằng chứng → (5) Xác định nguyên nhân gốc → (6) Sửa lỗi và kiểm chứng*. **Mỗi giả thuyết bắt buộc gắn với một phép kiểm tra cụ thể** (Bảng 9.15):

| Giả thuyết (Ví dụ: *"Không có xung PWM trên `PA6`"*) | Điểm kiểm tra | Kết quả mong đợi |
| :--- | :--- | :--- |
| **Timer chưa chạy** | `RCC->APB1ENR.TIM3EN`, `TIM3->CR1.CEN`, `TIM3->CNT` | `TIM3EN = 1`, `CEN = 1`, `CNT` thay đổi |
| **Sai chế độ kênh PWM** | `TIM3->CCMR1`, `TIM3->CCER` | `CC1S = 00`, `OC1M = 110b`, `CC1E = 1` |
| **Chân GPIO sai AF** | `RCC->AHB1ENR.GPIOAEN`, `GPIOA->MODER`, `GPIOA->AFR[0]` | `GPIOAEN = 1`, `PA6 = 10b` (`AF2`) |
| **Sai tần số PWM** | `RCC->CFGR`, `TIM3->PSC`, `TIM3->ARR` | `TIMCLK = 84 MHz`, tính được `1 kHz` |

*Bảng 9.15 – Bảng gắn kết giả thuyết với điểm kiểm tra và kết quả mong đợi.*

**Thứ tự kiểm tra chuẩn cho lỗi không có xung PWM trên `PA6`:** **`Clock → CNT → CCMR/CCER → GPIO AF → tín hiệu vật lý`**. Lưu ý khi kiểm tra `TIM3->CNT`: không chỉ dựa vào hai lần bấm Pause nếu Timer có thể đang bị dừng bởi bit **Debug Freeze (`DBG_TIM3_STOP`)**; đồng thời luôn phân biệt rõ việc Timer đếm đúng (`CNT` tăng) với việc kênh PWM được kết nối đúng ra chân vật lý `PA6`.

<div align="center">

![Lưu đồ quy trình gỡ lỗi 6 bước theo giả thuyết và ví dụ kiểm chứng lỗi không có xung PWM trên PA6](images/ch09/fig_9_4_debug_6step_hypothesis_flow.png)

*Hình 9.4 – Quy trình phân tích và gỡ lỗi 6 bước dựa trên giả thuyết (trên) và chuỗi kiểm chứng cho lỗi không có xung PWM trên `PA6` (dưới).*

</div>

### 9.6.3 Bảng tra cứu checklist kiểm tra lỗi theo từng ngoại vi

| Nhóm lỗi | Thứ tự thanh ghi & điều kiện cần kiểm tra |
| :--- | :--- |
| **Lỗi GPIO** | `RCC->AHB1ENR` → `GPIOx_MODER` (`01b` Output) → `OTYPER` → `ODR`/`BSRR` → cực tính Active-Low LED D1/D3 trên Kit F4VE |
| **Lỗi EXTI & NVIC** | GPIO Input + Pull-up → `RCC->APB2ENR.SYSCFGEN` → `SYSCFG->EXTICR` (Port E) → `EXTI->FTSR` → `EXTI->IMR` → nhấn nút xem `EXTI->PR` → `NVIC->ISER` → khớp chính xác tên `EXTI3_IRQHandler` / `EXTI4_IRQHandler` |
| **Lỗi Timer** | Xác định đúng `TIMCLK` từ `RCC->CFGR` (không mặc định `TIMCLK = PCLK`) → `PSC`, `ARR`, `CR1.CEN`, `SR.UIF`, `DIER.UIE`, `NVIC->ISER` → kiểm tra đã phát `EGR.UG` nạp `PSC` xuống tầng Shadow chưa |
| **Lỗi PWM** | Clock GPIO & TIM3 → `MODER = 10b` → `AFR` (`AF2`) → `PSC`, `ARR` → `CCMR1` (`CC1S=00`, `OC1M=110b`, `OC1PE`) → `CCER` (`CC1P`, `CC1E=1`) → `CCR1` → chân vật lý *(mở rộng `BDTR.MOE = 1` nếu dùng `TIM1`/`TIM8`)* |
| **Lỗi phối hợp ISR – `main()`** | Bảo vệ đoạn găng bằng `PRIMASK`; kiểm tra xóa cờ `W1C`/`W0C` đúng cơ chế; `main()` không có `HAL_Delay()` dài hơn `20 ms`; FSM đổi trạng thái phải gọi `Update_Outputs()`; không dùng đè chân/Timer |

*Bảng 9.16 – Bảng tra cứu nhanh kiểm tra lỗi theo từng ngoại vi và phối hợp hệ thống.*

---

## 9.7 Thực hành tổng hợp và Bộ bài tập Debugger cài lỗi chủ đích

### 9.7.1 Bài thực hành tổng hợp hai giai đoạn *(Buổi 13 – Buổi 14, xem `Lab9`)*

Sinh viên thực hiện **bài thực hành tổng hợp gồm 2 giai đoạn trên 2 buổi độc lập (90 phút/buổi)**:

| Giai đoạn | Nội dung thực hiện trên Kit F4VE | Sản phẩm đầu ra |
| :-: | :--- | :--- |
| **Giai đoạn 1 (Buổi 13)** | Xây dựng hoàn chỉnh ứng dụng **FSM 3 trạng thái** (`SYS_STOP`, `SYS_RUN_MODE1`, `SYS_RUN_MODE2`) tích hợp GPIO (`K0`, `K1`, `LED D3`), EXTI/NVIC (`EXTI4`, `EXTI3`), `TIM6` (`20 ms`) và PWM `TIM3_CH1` (`PA6`, `1 kHz`). | Sơ đồ FSM, mã nguồn chạy đúng trên Kit F4VE, kiểm chứng PWM & bảng kiểm thử nút nhấn. |
| **Giai đoạn 2 (Buổi 14)** | Nhận dự án **cài lỗi** từ bộ `DBG-01`–`DBG-08`; sử dụng Debugger theo **quy trình 7 bước** để tìm nguyên nhân gốc (không sửa mò trước khi có bằng chứng). | **Báo cáo phân tích lỗi Debugger 7 mục** (Bảng 9.18) có ảnh chú thích, mã sửa và minh chứng sau sửa. |

*Bảng 9.17 – Tổ chức bài thực hành tổng hợp hai giai đoạn cho Buổi 13 và Buổi 14 ([[Lab9 - Tich hop he thong FSM va ky thuat Debugger|Lab9]]).*

### 9.7.2 Bộ tám bài tập Debugger có lỗi cài đặt trước (`DBG-01` – `DBG-08`)

Trong **Buổi 14**, giảng viên chọn **1–2 lỗi đại diện ở nhóm Bắt buộc** để sinh viên phân tích và lập báo cáo tại lớp; các bài còn lại dùng cho tự học, kiểm tra bổ sung hoặc ngân hàng đánh giá:

| Mã bài | Nhóm lỗi được cài đặt chủ đích | Cấp độ | Mức độ (Buổi 14) |
| :-: | :--- | :-: | :-: |
| **`DBG-01`** | Lỗi cấu hình GPIO (`MODER` hoặc thiếu clock `GPIOA`) | Cấp 2 | **Bắt buộc** |
| **`DBG-02`** | Lỗi ánh xạ `EXTI/SYSCFG` (`SYSCFG_EXTICR` hoặc thiếu `SYSCFGEN`) | Cấp 2 | **Bắt buộc** |
| **`DBG-03`** | Lỗi `NVIC` (chưa bật `NVIC_ISER`) hoặc sai tên hàm `ISR` | Cấp 2 | Mở rộng *(tự học)* |
| **`DBG-04`** | Sai xung nhịp `TIMCLK` (`42 MHz` thay vì `84 MHz`) hoặc quên phát `UG` | Cấp 2 | **Bắt buộc** |
| **`DBG-05`** | Sai cấu hình kênh PWM (`OC1M`, `CC1E`, `CC1P`) hoặc `GPIOA->AFR[0]` | Cấp 2 | **Bắt buộc** |
| **`DBG-06`** | Lỗi biến trạng thái FSM hoặc thiếu `volatile` khi chuyển sang Release | Cấp 1–3 | Mở rộng *(tự học)* |
| **`DBG-07`** | ISR xử lý quá nhiều việc (gọi trễ chặn trong ISR gây treo/trễ hệ thống) | Cấp 3 | Mở rộng *(tự học)* |
| **`DBG-08`** | Lỗi mất sự kiện và đồng bộ (`\|=` lên `TIMx->SR` / mất cờ giữa `ISR ↔ main()`) | Cấp 3 | **Bắt buộc** |

*Bảng 9.18 – Phân loại 8 bài tập Debugger cài lỗi chủ đích (`DBG-01` đến `DBG-08`).*

### 9.7.3 Mẫu báo cáo phân tích Debugger bắt buộc (7 mục)

> [!IMPORTANT] **Quy chuẩn chấm điểm Báo cáo phân tích lỗi:**
> Không chấp nhận báo cáo chỉ dán ảnh chụp màn hình Debugger. Mỗi báo cáo phải đáp ứng đủ 5 điều kiện: **(1)** mỗi ảnh phải có chú thích chỉ rõ thanh ghi/biến đang quan sát; **(2)** ghi rõ **giá trị mong đợi** và **giá trị thực tế**; **(3)** giải thích vì sao dữ liệu quan sát chứng minh được nguyên nhân gốc; **(4)** nêu chính xác chỗ sửa; **(5)** có **minh chứng sau khi sửa lỗi**.

| Mục báo cáo | Yêu cầu minh chứng bắt buộc |
| :--- | :--- |
| **1. Hiện tượng** | Mô tả chính xác biểu hiện lỗi quan sát được trên Kit F4VE và điều kiện tái hiện |
| **2. Giả thuyết** | Liệt kê 2–3 nguyên nhân khả dĩ theo đúng tầng phần cứng / phần mềm |
| **3. Điểm kiểm tra** | Chỉ rõ dòng đặt Breakpoint, biến theo dõi trong *Watch* và tên thanh ghi đọc trong *SFRs* |
| **4. Dữ liệu quan sát** | Ghi nguyên văn giá trị thực tế đọc được (Hex/Bin) đặt cạnh giá trị mong đợi |
| **5. Phân tích** | Giải thích rõ vì sao dữ liệu quan sát chứng minh đúng nguyên nhân gốc và loại trừ giả thuyết khác |
| **6. Sửa lỗi** | Nêu chính xác dòng mã / mặt nạ bit đã thay đổi |
| **7. Kiểm chứng** | Bằng chứng sau khi sửa: ảnh thanh ghi mới, hành vi FSM và kết quả đo dạng sóng |

*Bảng 9.19 – Mẫu báo cáo phân tích lỗi Debugger 7 mục bắt buộc cho Chương 09.*

---

## 9.8 Tổng kết chương và tổ chức giảng dạy

### 9.8.1 Tám nguyên tắc kỹ thuật cốt lõi cần ghi nhớ

1. **Breakpoint trong ISR** làm gián đoạn thời gian thực và thay đổi hành vi tích tụ ngắt/ngoại vi.
2. **`volatile`** ngăn trình biên dịch tối ưu hóa sai việc đọc/ghi biến, nhưng **không bảo đảm tính nguyên tử** — phải dùng `PRIMASK` khi đọc–xóa dữ liệu dùng chung.
3. **Phân biệt cơ chế xóa cờ:** `EXTI->PR` dùng **W1C (ghi `1`)**, `TIMx->SR` dùng **W0C (ghi `0`)** — không dùng `|=` tùy tiện lên thanh ghi trạng thái.
4. **Kiểm tra PWM theo cả hai phía:** luôn kiểm tra đủ cấu hình kênh Timer (`CCMR`, `CCER`, `CCR`) lẫn `GPIO Alternate Function` (`MODER`, `AFR`).
5. **Xung nhịp Timer:** luôn xác định `TIMCLK` từ `RCC->CFGR` thực tế, không mặc định bằng `PCLK`.
6. **Debug vs Release:** hiểu tác động của tối ưu hóa trình biên dịch lên khả năng quan sát biến và luồng mã nguồn.
7. **Thận trọng khi thao tác thanh ghi trong Debugger:** không đọc/ghi bừa bãi thanh ghi có tác dụng phụ phần cứng (như đọc `CCRx` xóa `CCxIF`).
8. **Không đo thời gian bằng thao tác Step:** luôn dùng Oscilloscope, Logic Analyzer hoặc bộ đếm phần cứng chạy tự do để kiểm chứng chu kỳ Timer/PWM.

### 9.8.2 Khung tham khảo tổ chức Buổi 13 & Buổi 14 (`2 × 90 phút = 180 phút`)

| Buổi / Thời lượng | Nội dung triển khai | Phương pháp |
| :-: | :--- | :--- |
| **Buổi 13 (90 phút)** | Phân tích yêu cầu, thiết kế FSM (`Process_Events / Update_State / Update_Outputs`), tích hợp GPIO, EXTI/NVIC, `TIM6`, PWM `TIM3`, bảo vệ `PRIMASK` và đo kiểm trên Kit F4VE (**Giai đoạn 1**) | Giảng giải, thiết kế và thực hành tích hợp |
| **Buổi 14 (90 phút)** | Trình diễn Debugger (SWD, SFRs, Watch, Call Stack), thực hành **phân tích 1–2 lỗi `DBG` đại diện (Giai đoạn 2)** theo quy trình 7 bước, trình bày bằng chứng và tổng kết học phần | Thực hành chẩn đoán lỗi & báo cáo |

*Bảng 9.20 – Phân bổ thời lượng tham khảo cho Buổi 13 và Buổi 14 (Chương 09 – [[Lab9 - Tich hop he thong FSM va ky thuat Debugger|Lab9]]).*

---

## 9.9 Câu hỏi và bài tập

### A. Câu hỏi lý thuyết (14 câu)

1. Phân biệt **tích hợp ngoại vi** và **tích hợp chương trình** trong lập trình hệ thống nhúng.
2. Phân biệt rõ chức năng của **GPIO**, **EXTI** và **NVIC** trong chuỗi xử lý sự kiện nút nhấn.
3. Vì sao nên dùng sự kiện định kỳ từ **Timer (`TIM6 20 ms`)** thay cho `HAL_Delay()` trong chương trình đa chức năng?
4. Trình bày trách nhiệm phân công giữa **ISR** và ba hàm `Process_Events()`, `Update_State()`, `Update_Outputs()` trong `main()`.
5. Vì sao biến dùng chung giữa ISR và `main()` cần xem xét đồng thời **`volatile`**, **tính nguyên tử** và **lưu/khôi phục `PRIMASK`**?
6. Trình bày nguyên lý điều khiển độ rộng xung PWM theo trạng thái FSM (nêu rõ khởi tạo an toàn và cực tính Active-Low trên Kit F4VE).
7. Phân biệt ba hoạt động **Build**, **Download/Flash** và **Debug**.
8. Trình bày chức năng và tình huống sử dụng của **Breakpoint**, **Watch** và **Memory Browser**.
9. Phân biệt ba thao tác điều khiển luồng thực thi: **Step Into**, **Step Over** và **Step Return / Step Out**.
10. Vì sao phải quan sát **thanh ghi ngoại vi (`SFRs`)** khi phân tích lỗi thay vì chỉ xem biến C trong *Watch*?
11. Trình bày chức năng của **Call Stack** và giải thích vì sao `LR = 0xFFFFFFF9` chỉ là một trường hợp ví dụ của `EXC_RETURN`.
12. Vì sao một chương trình có thể chạy khác nhau khi **Debug (`-O0`)** và khi chạy độc lập ở chế độ **Release (`-O2`/`-Os`)**?
13. Trình bày **quy trình 7 bước** phân tích và gỡ lỗi dựa trên giả thuyết bằng Debugger.
14. Phân biệt **lỗi cấu hình phần cứng**, **lỗi logic** và **lỗi đồng bộ** kèm một ví dụ cụ thể cho mỗi loại.

### B. Câu hỏi trắc nghiệm nhanh

**Câu 1.** Để xóa cờ chờ ngắt `EXTI3` trong `EXTI->PR` và cờ tràn `UIF` trong `TIM6->SR`, cặp lệnh đúng theo RM0090 là:  
A. `EXTI->PR &= ~(1U << 3);` và `TIM6->SR |= TIM_SR_UIF;`  
B. `EXTI->PR = (1U << 3);` và `TIM6->SR = ~TIM_SR_UIF;`  
C. `EXTI->PR |= (1U << 3);` và `TIM6->SR |= TIM_SR_UIF;`  
D. `EXTI->PR = 0;` và `TIM6->SR = 1;`

**Câu 2.** Khi dừng tại dòng gọi hàm `Update_Outputs()`, thao tác nào cho phép đi vào từng dòng lệnh **bên trong** `Update_Outputs()`?  
A. Step Over | B. Step Into | C. Step Return / Step Out | D. Suspend

**Câu 3.** Phát biểu nào sau đây về từ khóa `volatile` trong C nhúng là **chính xác**?  
A. `volatile` tự động biến mọi phép toán trên biến thành thao tác nguyên tử (*atomic*)  
B. `volatile` ngăn trình biên dịch tối ưu hóa sai việc đọc/ghi biến, nhưng không bảo đảm tính nguyên tử khi đọc–xóa  
C. Cần khai báo mọi biến cục bộ là `volatile` để chạy nhanh hơn  
D. `volatile` thay thế hoàn toàn nhu cầu bảo vệ đoạn găng bằng `PRIMASK`

**Câu 4.** Để chương trình chỉ dừng tại dòng cập nhật PWM khi `s_duty` vượt quá `80`, công cụ phù hợp nhất là:  
A. Memory Browser | B. Conditional Breakpoint (`s_duty > 80`) | C. Step Out | D. Reset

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

### C. Bài tập vận dụng (`Bài 9.1 – Bài 9.7`)

1. **Bài 9.1 *(Bắt buộc)*:** Xây dựng hoàn chỉnh ứng dụng FSM 3 trạng thái điều khiển LED D1 (`PA6`, PWM `1 kHz`), LED D3 (`PA7`), nút `K0` (`PE4`), `K1` (`PE3`) và `TIM6` (`20 ms`) với trạng thái khởi tạo an toàn sau Reset.
2. **Bài 9.2 *(Mở rộng)*:** Bổ sung nút `WK_UP` (`PA0`, Active-High, `EXTI0`) để đảo nhanh tốc độ Fade ở `RUN_MODE2` (`1%`/bước ↔ `5%`/bước).
3. **Bài 9.3:** Phân tích lỗi cấu hình GPIO (`DBG-01`) khiến LED D3 không bật khi chuyển sang `RUN`; lập bảng giá trị `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->ODR` trước và sau khi sửa.
4. **Bài 9.4:** Phân tích lỗi cấu hình EXTI/NVIC (`DBG-02` và `DBG-03`) khiến nhấn `K1` không vào `EXTI3_IRQHandler()`; chứng minh bằng ảnh chụp `SYSCFG->EXTICR1`, `EXTI->IMR`, `EXTI->PR` và `NVIC->ISER`.
5. **Bài 9.5:** Phân tích lỗi xung nhịp Timer (`DBG-04`) khiến chu kỳ Fade thực tế sai gấp `2` lần so với tính toán; kiểm chứng `RCC->CFGR`, `TIM6->PSC`, `TIM6->ARR` và đo lại bằng Oscilloscope.
6. **Bài 9.6:** Phân tích lỗi cấu hình PWM (`DBG-05`) khiến LED D1 sáng ngược hoặc không xuất xung trên `PA6` theo thứ tự `Clock → CNT → CCMR/CCER → GPIO AF → tín hiệu vật lý`.
7. **Bài 9.7 *(Đánh giá tổng hợp)*:** Lập **Báo cáo phân tích Debugger** đúng theo **Mẫu Bảng 9.19** cho ít nhất **hai lỗi** (một lỗi phần cứng Cấp độ 2 và một lỗi phối hợp/đồng bộ Cấp độ 3), nêu đầy đủ 7 mục và 5 yêu cầu minh chứng bắt buộc.

### 9.9.1 Đáp án trắc nghiệm nhanh

`1-B`, `2-B`, `3-B`, `4-B`, `5-A`, `6-C`, `7-B`, `8-A`.

---

## 9.10 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual Rev 21 (June 2024)*: Chapter 7 (*RCC*), Chapter 8 (*GPIO*), Chapter 12 (*EXTI & NVIC*), Chapter 18 (*TIM2–TIM5*), Chapter 20 (*TIM6/TIM7*), Chapter 38 (*Debug support – DBGMCU, SWD, CoreSight*).
2. STMicroelectronics, *PM0214 Programming Manual*: Cortex-M4 core registers (`R0–R15`, `xPSR`), Exception entry/return (`EXC_RETURN`), NVIC registers (`ISER`, `ISPR`, `IABR`, `IPR`).
3. STMicroelectronics, *UM2609: STM32CubeIDE User Guide* — Debug perspectives, Breakpoints, Live Expressions, SFRs, Memory Browser, SWD configuration.
4. STMicroelectronics, *STM32F407xx Datasheet* & Sơ đồ nguyên lý **Kit F4VE (`STM32F407VET6`)**: `LED D1 (PA6)`, `LED D3 (PA7)` Active-Low; `K0 (PE4)`, `K1 (PE3)` Active-Low; `WK_UP (PA0)` Active-High; cổng nạp gỡ lỗi `SWD` (`SWDIO = PA13`, `SWCLK = PA14`).

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 08: Input Capture và Đo lường Tín hiệu](Chương%2008%20(Mới)%20-%20Input%20Capture%20và%20Đo%20lường%20Tín%20hiệu.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Phụ lục B - Ngân hàng Đáp án và Hướng dẫn Giải bài tập|Phụ lục B: Ngân hàng Đáp án →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_09 #tich_hop_he_thong #debugger #swd #fsm #gpio #exti #timer #pwm #bare_metal #hal
