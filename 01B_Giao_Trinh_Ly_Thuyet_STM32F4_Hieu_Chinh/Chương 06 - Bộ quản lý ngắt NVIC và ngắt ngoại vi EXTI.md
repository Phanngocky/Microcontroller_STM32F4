> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 05 - Bộ định thời System Tick Timer SysTick|← Chương 5: Bộ định thời System Tick Timer (SysTick)]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 07 - Bộ định thời Timers cơ bản và đa năng|Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter) →]]

---

# Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này tạo bước chuyển từ tư duy định thời (Chương 5) sang tư duy **xử lý sự kiện bất đồng bộ (Event-driven)** trên STM32F407. Nội dung trình bày trọn vẹn đường đi của một yêu cầu ngắt từ chân GPIO qua **SYSCFG**, **EXTI**, **NVIC** tới lõi **ARM Cortex-M4**: phân biệt rõ ngoại lệ lõi (`Exception`) với ngắt ngoại vi (`IRQ`), cơ chế Stacking/Unstacking (`MSP`/`PSP`), tách bạch trạng thái Pending của **EXTI** (`EXTI->PR`) với Pending/Active của **NVIC** (`ISPR`/`IABR`), cấu hình thanh ghi CMSIS và thư viện `my_exti.h/.c`, 5 bài khảo sát Debugger (`Q6.1–Q6.5`), lập trình HAL Callback, chống dội xác nhận ổn định và kiến trúc ứng dụng **`ISR → Event → main()`** trên Kit F4VE.

> [!NOTE] **Mục tiêu học tập cốt lõi**
> Sau khi học xong chương này, sinh viên phải hiểu rõ vì sao một biến đổi điện áp tại chân GPIO có thể làm CPU chuyển từ chương trình chính sang hàm phục vụ ngắt (`ISR`), tự cấu hình được toàn bộ đường đi đó và tổ chức đưa sự kiện về vòng lặp chính:
> 1. Phân biệt **Polling** với **Interrupt**; phân biệt **Reset**, **System Exception** và **External Interrupt**; giải thích Vector Table, Hardware Stacking/Unstacking (cả `MSP`/`PSP` qua `EXC_RETURN`) và điều kiện của độ trễ lý tưởng `12` / `6` chu kỳ.
> 2. Phân tích 5 khối chức năng của **NVIC** (`Enable`, `Pending`, `Active`, `Priority`, `Arbiter`), hiểu trạng thái `Active` và `Pending` có thể đồng thời tồn tại, phân biệt rõ `EXTI->PR` với `NVIC->ISPR` / `IABR`, và bảo toàn trạng thái `PRIMASK` trong Critical Section.
> 3. Phân tích 6 khối chức năng **EXTI** theo **RM0090 Rev 21** (`SYSCFG → RTSR/FTSR → OR/SWIER → IMR → PR (W1C) → NVIC` và nhánh sự kiện `EMR`), hiểu giới hạn một cổng trên mỗi đường `EXTIx` và quy tắc ghi trực tiếp W1C (`EXTI->PR = mask;`, không dùng `|=`).
> 4. Cấu hình được `GPIO → SYSCFG → EXTI → NVIC` theo đúng quy trình 8 bước ở mức thanh ghi CMSIS, xây dựng thư viện `my_exti.h/.c` có kiểm tra tham số và hỗ trợ cả vector gộp (`EXTI9_5`, `EXTI15_10`), đồng thời hoàn thành 5 bài khảo sát Debugger (`Q6.1–Q6.5`).
> 5. Triển khai ngắt ngoài bằng STM32CubeMX + HAL (`HAL_GPIO_EXTI_IRQHandler()`, `HAL_GPIO_EXTI_Callback()`), phân biệt lọc chặn thời gian với chống dội xác nhận ổn định, xử lý an toàn cờ/bộ đếm sự kiện và phòng tránh Deadlock với `SysTick`.
> 6. Thiết kế được chương trình hướng sự kiện theo mô hình **`ISR → Event → main()`** (tách module `button`, `led`, `event`, `app`) điều khiển bộ đếm sự kiện đa nút nhấn trên Kit F4VE.

> [!NOTE] **Kiến thức kế thừa**
> - **Chương 3:** Con trỏ, từ khóa `volatile`, thao tác bit, cấu trúc thanh ghi CMSIS và tổ chức module `.h/.c`.
> - **Chương 4:** Cấu hình GPIO ngõ vào/ngõ ra, cực tính Kit F4VE (`LED1 = PA6`, `LED2 = PA7` Active-Low; `WK_UP = PA0` Active-High; `K0 = PE4`, `K1 = PE3` Active-Low) và chống dội nút nhấn.
> - **Chương 5:** `SysTick`, `HAL_GetTick()`, tư duy Non-Blocking và lý do không gọi `HAL_Delay()` trong ISR.

---

> [!NOTE] **Kiến thức tiên quyết và liên kết chương (Buổi 08):**
> - **Kế thừa từ Chương 03–05:** Biến `volatile` và chia sẻ dữ liệu an toàn (Chương 03); cực tính và chế độ kéo trở của 3 nút nhấn `PA0`, `PE3`, `PE4` (Chương 04); cơ sở thời gian không chặn `HAL_GetTick()` và lý do không gọi `HAL_Delay()` trong ISR (Chương 05).
> - **Câu hỏi trung tâm:** *Làm thế nào để CPU phản ứng tức thời với sự kiện bên ngoài mà không phải liên tục thăm dò (Polling)?* Phân biệt rạch ròi: **Polling** và **Interrupt** là hai phương pháp xử lý sự kiện (không phải hai loại ngoại vi); **EXTI** ghi nhận sự kiện chân, **NVIC** quản lý ưu tiên, **Cortex-M4** chuyển ngữ cảnh.
> - **Chuẩn bị cho chương sau:** Nguyên tắc *ISR chỉ ghi nhận sự kiện → `main()` xử lý* và cấu hình NVIC sẽ áp dụng trực tiếp cho ngắt Timer ở Chương 07–09.

## 6.1 Kiến trúc hệ thống ngắt NVIC và khối ngắt ngoài EXTI

### 6.1.1 Khái niệm Polling, Interrupt, Exception và ISR

Xét một tình huống thực tế trên **Kit F4VE**: chương trình chính đang điều khiển LED trong vòng lặp `while (1)`, đồng thời cần phát hiện khi người dùng nhấn nút **`K1` (`PE3`)**:
- Với **thăm dò (Polling)**, CPU chủ động đọc trạng thái chân `PE3` trong vòng lặp chính. Phương pháp này có thể bỏ lỡ sự kiện ngắn nếu thời điểm kiểm tra không trùng với lúc tín hiệu tồn tại — mức độ bỏ lỡ phụ thuộc vào chu kỳ kiểm tra, thời gian xử lý các công việc khác và việc ngoại vi có chốt trạng thái hay không (không nên khẳng định tuyệt đối rằng Polling luôn bỏ lỡ mọi xung ngắn).
- Với **ngắt (Interrupt)**, phần cứng chuyên dụng phát hiện cạnh tín hiệu và phát sinh yêu cầu ngắt. Nếu yêu cầu được chấp nhận, CPU tạm dừng luồng chính để chạy **hàm phục vụ ngắt (ISR – Interrupt Service Routine)** rồi quay lại tiếp tục đúng câu lệnh đã bị gián đoạn (Hình 6.1 và Hình 6.2).

<div align="center">

![Luồng chuyển hướng thực thi từ chương trình chính sang hàm phục vụ ngắt ISR](../images/ch06/fig_06_1_interrupt_flow.png)

*Hình 6.1 – Luồng chuyển hướng thực thi từ chương trình chính sang hàm phục vụ ngắt (ISR) và quay trở lại (Minh họa giáo trình STM32F4).*

</div>

<div align="center">

![So sánh phương pháp thăm dò Polling và phương pháp sử dụng ngắt Interrupt](../images/ch06/fig_06_2_polling_vs_interrupt.png)

*Hình 6.2 – So sánh phương pháp thăm dò (Polling) và phương pháp ngắt (Interrupt) (Minh họa giáo trình STM32F4).*

</div>

Bảng 6.1 đối chiếu hai cơ chế trên sáu tiêu chí kỹ thuật:

| Tiêu chí | Thăm dò (Polling) | Ngắt (Interrupt) |
| :--- | :--- | :--- |
| **Cách phát hiện sự kiện** | CPU chủ động đọc trạng thái chân/cờ | Phần cứng ngoại vi phát hiện và gửi yêu cầu |
| **Hoạt động của CPU** | Liên tục kiểm tra lặp trong vòng lặp chính | Chuyển sang ISR khi yêu cầu được chấp nhận |
| **Khả năng đáp ứng** | Phụ thuộc chu kỳ lặp của vòng `while (1)` | Đáp ứng nhanh, phụ thuộc ưu tiên và độ trễ vào ISR |
| **Chi phí tài nguyên CPU** | Tốn thời gian kiểm tra lặp lại | Có chi phí lưu/phục hồi ngữ cảnh và thực thi ISR |
| **Khả năng mở rộng** | Vòng lặp dễ phức tạp khi có nhiều nguồn sự kiện | Thuận lợi khi hệ thống có nhiều nguồn sự kiện bất đồng bộ |
| **Hạn chế chính** | Có thể bỏ lỡ sự kiện ngắn nếu chu kỳ quét chậm | Phát sinh bài toán ưu tiên, lồng ngắt và tranh chấp dữ liệu chia sẻ |

*Bảng 6.1 – So sánh phương pháp thăm dò (Polling) và ngắt (Interrupt).*

> [!NOTE] **Không đồng nhất Interrupt với "luôn nhanh hơn":**
> Sử dụng ngắt không tự động làm chương trình chạy nhanh hơn trong mọi trường hợp. Nếu tín hiệu vào phát sinh ngắt quá dày đặc (ví dụ bão ngắt do nhiễu/dội phím), ISR xử lý quá dài hoặc nhiều ngắt ưu tiên cao liên tiếp xảy ra, CPU vẫn có thể bị chiếm phần lớn thời gian cho việc vào/ra và phục vụ ngắt.

#### Phân biệt `Exception`, `System Exception` và `External Interrupt`

Trên kiến trúc **ARM Cortex-M4**, **ngoại lệ (Exception)** là khái niệm tổng quát chỉ mọi sự kiện làm thay đổi luồng thực thi bình thường của bộ xử lý. Cần phân biệt rạch ròi ba nhóm như Bảng 6.2:
- **Reset:** Nằm ở vị trí mở đầu của Bảng Vector (`Reset_Handler`) để khởi động hệ thống, **không phải là một ISR thông thường** và không có quá trình quay về ngữ cảnh trước đó.
- **System Exceptions (Ngoại lệ hệ thống):** Phát sinh bên trong lõi Cortex-M4 (`IRQn` mang giá trị âm theo quy ước CMSIS, từ `-14` đến `-1`), gồm `NMI`, `HardFault`, `MemManage`, `BusFault`, `UsageFault`, `SVCall`, `PendSV` và `SysTick`. Trong đó, **`HardFault`** là ngoại lệ lỗi nghiêm trọng (có thể phát sinh trực tiếp hoặc do một ngoại lệ lỗi khác không được bật/xử lý nên bị nâng cấp thành HardFault), không nên hiểu đơn giản là bất kỳ lỗi đọc/ghi phần cứng nào.
- **External Interrupts (Ngắt ngoại vi):** Phát sinh từ các khối ngoại vi trên chip STM32F407 (`IRQn` không âm từ `0` đến `81`, tổng cộng 82 kênh) và được quản lý trực tiếp bởi **NVIC**.

| Nhóm ngoại lệ | Ví dụ tên hàm Vector | Số hiệu `Exception` / `IRQn` | Đặc điểm cốt lõi |
| :--- | :--- | :-: | :--- |
| **Reset** | `Reset_Handler` | Exception #1 | Khởi động vi điều khiển; không phải ISR thông thường |
| **System Exception** | `NMI_Handler`, `HardFault_Handler` | Exception #2, #3 (`IRQn = -14, -13`) | Ngoại lệ thuộc lõi Cortex-M4 (lỗi nghiêm trọng / không che được) |
| **System Exception** | `SysTick_Handler` | Exception #15 (`IRQn = -1`) | Ngoại lệ định thời của lõi (đã học ở Chương 5) |
| **External Interrupt** | `EXTI3_IRQHandler` | Exception #25 (`IRQn = 9`) | Ngắt ngoại vi EXTI3, quản lý bởi NVIC |
| **External Interrupt** | `TIM2_IRQHandler` | Exception #44 (`IRQn = 28`) | Ngắt từ Timer ngoại vi (Chương 7) |
| **External Interrupt** | `USART1_IRQHandler` | Exception #53 (`IRQn = 37`) | Ví dụ ngắt ngoại vi truyền thông *(học phần Ghép nối ngoại vi)* |

*Bảng 6.2 – Phân biệt Reset, System Exception và External Interrupt trên ARM Cortex-M4 / STM32F407.*

### 6.1.2 Vector Table, Hardware Stacking/Unstacking và Exception Return

Mỗi ngoại lệ tương ứng với một mục 32-bit trong **Bảng Vector (Vector Table)** nằm ở đầu bộ nhớ Flash (địa chỉ gốc lưu trong thanh ghi `SCB->VTOR`, mặc định `0x0800 0000`). Quan hệ giữa số hiệu ngoại lệ và địa chỉ vector là:

$$
\text{Exception Number} = 16 + \text{IRQn}, \qquad \text{Offset Vector} = 4 \times \text{Exception Number} = \text{0x40} + 4 \times \text{IRQn} \quad (\text{với } \text{IRQn} \geq 0)
$$

| `Exception #` | `IRQn` | Offset Vector | Tên hàm Vector chuẩn CMSIS | Nguồn sự kiện tiêu biểu |
| :-: | :-: | :-: | :--- | :--- |
| `1` | `—` | `0x0000 0004` | `Reset_Handler` | Khởi động lại hệ thống |
| `2` | `-14` | `0x0000 0008` | `NMI_Handler` | Ngắt không che được (ví dụ sự cố CSS mất HSE) |
| `3` | `-13` | `0x0000 000C` | `HardFault_Handler` | Ngoại lệ lỗi nghiêm trọng (trực tiếp hoặc nâng cấp) |
| `15` | `-1` | `0x0000 003C` | `SysTick_Handler` | Ngoại lệ định thời lõi `1 ms` (Chương 5) |
| `22..26` | `6..10` | `0x0058–0x0068` | `EXTI0_IRQHandler` … `EXTI4_IRQHandler` | 5 đường ngắt ngoài riêng lẻ `EXTI0` đến `EXTI4` |
| `39` | `23` | `0x009C` | `EXTI9_5_IRQHandler` | Vector gộp cho 5 đường `EXTI5` đến `EXTI9` |
| `56` | `40` | `0x00E0` | `EXTI15_10_IRQHandler` | Vector gộp cho 6 đường `EXTI10` đến `EXTI15` |
| `44, 53` | `28, 37` | `0x00B0, 0x00D4` | `TIM2_IRQHandler`, `USART1_IRQHandler` | Timer ngoại vi (Chương 7) và ví dụ UART *(học phần Ghép nối ngoại vi)* |
| `47, 51` | `31, 35` | `0x00BC, 0x00CC` | `I2C1_EV_IRQHandler`, `SPI1_IRQHandler` | Ví dụ bus truyền thông *(học ở học phần ghép nối)* |

*Bảng 6.3 – Các mục tiêu biểu trong Bảng Vector của STM32F407 (Phỏng theo RM0090 Rev 21, Chapter 12, Table 62).*

#### Cơ chế chuyển chế độ CPU, Hardware Stacking và Unstacking

Khi một yêu cầu ngắt được chấp nhận, lõi Cortex-M4 tự động chuyển từ **Thread Mode** (chạy `main()`) sang **Handler Mode** (chạy ISR) và thực hiện **Hardware Stacking** lưu 8 thanh ghi cơ bản vào Stack trước khi nhảy tới địa chỉ đọc từ Vector Table (Hình 6.3).

<div align="center">

![Quá trình chuyển chế độ CPU Exception Entry Return và cấu trúc Exception Stack Frame 8 từ 32-bit](../images/ch06/fig_06_exception_stack_frame.png)

*Hình 6.3 – Quá trình chuyển chế độ CPU (`Thread Mode ↔ Handler Mode`, trái) và cấu trúc khung ngữ cảnh cơ bản **Exception Stack Frame** gồm 8 từ 32-bit (phải) (Phỏng theo ARM DUI 0553A, Mục 2.3).*

</div>

Những điểm kỹ thuật bắt buộc hiểu chính xác về **Stack Frame** và **Exception Return**:
- **Khung cơ bản (Basic Frame):** Gồm đúng 8 từ 32-bit (`32 byte`) xếp theo thứ tự tăng dần địa chỉ: `R0`, `R1`, `R2`, `R3`, `R12`, `LR`, `PC`, `xPSR` (có thể có thêm 1 từ đệm căn chỉnh 8-byte nếu cần). Ngoài 8 thanh ghi phần cứng tự lưu, trình biên dịch C vẫn có thể sinh thêm lệnh `PUSH` các thanh ghi khác (`R4–R11`) ở đầu ISR nếu thân hàm sử dụng chúng. Nếu FPU đang hoạt động, lõi Cortex-M4F có khung mở rộng kèm cơ chế **Lazy Stacking** để tối ưu chi phí lưu thanh ghi dấu phẩy động.
- **Con trỏ Stack `MSP` và `PSP`:** Lõi Cortex-M4 có hai con trỏ ngăn xếp là **MSP (Main Stack Pointer)** và **PSP (Process Stack Pointer)**. Khi vào **Handler Mode**, CPU luôn dùng **MSP** để chạy ISR; tuy nhiên, **khung ngữ cảnh của luồng bị ngắt có thể nằm trên `MSP` (thường gặp trong Bare-metal đơn giản) hoặc trên `PSP` (thường gặp trong hệ thống RTOS)**.
- **Mã đặc biệt `EXC_RETURN` trong `LR`:** Khi vào ISR, phần cứng nạp một mã `EXC_RETURN` vào `LR` để ghi nhớ chế độ và con trỏ Stack cần quay về. Ví dụ `0xFFFFFFF9` chỉ là **một trường hợp cụ thể** (quay về Thread Mode, dùng MSP, khung cơ bản không FPU), không phải giá trị cố định cho mọi ISR. Khi thoát ISR (`BX LR` với mã `EXC_RETURN`), phần cứng tự thực hiện **Unstacking** khôi phục ngữ cảnh và tiếp tục tại địa chỉ `PC` đã lưu.

#### Độ trễ vào ngắt và hai cơ chế tối ưu *(Tail-Chaining, Late Arrival – Mở rộng)*

| Cơ chế phần cứng Cortex-M4 | Ý nghĩa hoạt động | Độ trễ lý tưởng (ARM) |
| :--- | :--- | :-: |
| **Exception Entry** *(Bắt buộc)* | Từ lúc yêu cầu ngắt được xác nhận đến khi lệnh đầu tiên của ISR bắt đầu chạy | **12 chu kỳ** |
| **Tail-Chaining** *(Mở rộng)* | Chuyển thẳng từ ISR vừa kết thúc sang ISR đang chờ kế tiếp mà bỏ qua Unstacking–Stacking thừa | **6 chu kỳ** |
| **Late Arrival** *(Mở rộng)* | Ngắt ưu tiên cao đến trong lúc đang Stacking cho ngắt thấp hơn thì được phục vụ trước | Tùy thời điểm đến |

*Bảng 6.4 – Độ trễ vào ngắt và cơ chế tối ưu chuyển tiếp của lõi ARM Cortex-M4 (Tham chiếu ARM DUI 0553A).*

> [!IMPORTANT] **Hiểu đúng ý nghĩa con số `12` chu kỳ và `6` chu kỳ:**
> Con số `12` chu kỳ (Exception Entry) và `6` chu kỳ (Tail-Chaining) là **độ trễ lý tưởng do ARM công bố** trong điều kiện giả định: bộ nhớ không có Wait State, không có ngắt ưu tiên cao hơn đang chặn, không có trễ truyền dẫn mức hệ thống và phù hợp điều kiện FPU/Lazy Stacking. **Không dùng con số này để khẳng định thời gian đáp ứng thực tế cố định trên Kit F4VE ở `168 MHz`**, vì thực tế còn phụ thuộc 5 Flash Wait State, cấu trúc bus, lệnh đang chạy dở và mã mở đầu ISR.

### 6.1.3 Kiến trúc NVIC: Enable, Pending, Active, Priority và Arbitration

**NVIC (Nested Vectored Interrupt Controller)** nằm trực tiếp trong lõi Cortex-M4 (vùng SCS từ `0xE000 E100`). Để hiểu từ đơn giản đến tổng quát, ta xét sơ đồ 5 khối NVIC trên Hình 6.4 cùng bảng đối chiếu CMSIS/HAL tại Bảng 6.5:

<div align="center">

![Sơ đồ phân rã 5 khối chức năng của bộ quản lý ngắt NVIC trên Cortex-M4](../images/ch06/fig_06_nvic_5blocks.png)

*Hình 6.4 – Sơ đồ phân rã 5 khối chức năng **①–⑤** của bộ quản lý ngắt NVIC trên STM32F407 (Phỏng theo ST PM0214, Mục 4.3 và ARM DUI 0553A, Mục 4.2).*

</div>

| Khối (Hình 6.4) | Thanh ghi phần cứng NVIC / SCB | Quyền & Thao tác ghi | Hàm CMSIS (`core_cm4.h`) | Hàm STM32Cube HAL |
| :---: | :--- | :--- | :--- | :--- |
| **① Cho phép / cấm** | `NVIC->ISER[0..2]` / `ICER[0..2]` | Ghi `1` để Enable / Disable | `NVIC_EnableIRQ()`, `NVIC_DisableIRQ()` | `HAL_NVIC_EnableIRQ()`, `HAL_NVIC_DisableIRQ()` |
| **② Chờ (Pending)** | `NVIC->ISPR[0..2]` / `ICPR[0..2]` | Ghi `1` để đặt / xóa Pending | `NVIC_SetPendingIRQ()`, `NVIC_ClearPendingIRQ()` | `HAL_NVIC_SetPendingIRQ()`, `HAL_NVIC_ClearPendingIRQ()` |
| **③ Đang phục vụ (Active)** | `NVIC->IABR[0..2]` | **Chỉ đọc** (không ghi để xóa) | `NVIC_GetActive()` | `HAL_NVIC_GetActive()` |
| **④ Mức ưu tiên & nhóm** | `NVIC->IP[0..81]`, `SCB->AIRCR` | 4 bit cao `[7:4]` (0..15) | `NVIC_SetPriority()`, `NVIC_SetPriorityGrouping()` | `HAL_NVIC_SetPriority()`, `HAL_NVIC_SetPriorityGrouping()` |
| **⑤ Bộ phân xử (Arbiter)** | Mạch phân xử phần cứng NVIC | *Tự động bằng phần cứng* | *Tự động bằng phần cứng* | *Tự động bằng phần cứng* |

*Bảng 6.5 – Đối chiếu 5 khối kiến trúc NVIC (**①–⑤**) với tính chất thanh ghi, CMSIS và HAL.*

#### Công thức xác định thanh ghi và vị trí bit NVIC

Với mọi **ngắt ngoại vi có `IRQn ≥ 0`** (không áp dụng cho System Exception có `IRQn < 0` như `SysTick`, vì SysTick không bật/tắt qua `NVIC->ISER[]`), chỉ số thanh ghi và vị trí bit được tính bằng:

$$
\text{Index} = \left\lfloor \frac{\text{IRQn}}{32} \right\rfloor, \qquad \text{Bit} = \text{IRQn} \bmod 32
$$

- Ví dụ `EXTI3_IRQn = 9`: `Index = 0`, `Bit = 9` → quản lý tại bit `9` của `ISER[0]`, `ICER[0]`, `ISPR[0]`, `ICPR[0]`, `IABR[0]`.
- Ví dụ `EXTI15_10_IRQn = 40`: `Index = 1`, `Bit = 8` → quản lý tại bit `8` của `ISER[1]`, `ICER[1]`, `ISPR[1]`, `ICPR[1]`, `IABR[1]`.

Do các thanh ghi `ISER`, `ICER`, `ISPR`, `ICPR` dùng cơ chế **ghi `1` để tác động (ghi `0` không có tác dụng)**, thao tác chuẩn là gán trực tiếp `NVIC->ISER[idx] = (1UL << bit);` (chính hàm `NVIC_EnableIRQ()` trong CMSIS dùng phép gán `=`), không dùng phép `|=` một cách máy móc cho mọi thanh ghi.

#### Phân biệt `Enable`, `Pending`, `Active` và hai lớp Pending (`EXTI->PR` vs `NVIC->ISPR`)

Ba trạng thái cơ bản của một kênh NVIC gồm:
- **`Enable`:** Cho phép NVIC tiếp nhận và phục vụ kênh ngắt đó.
- **`Pending`:** Đang có yêu cầu ngắt chờ được CPU phục vụ.
- **`Active`:** CPU đã chấp nhận yêu cầu và đang thực thi ISR tương ứng.

> [!IMPORTANT] **Hai nhận thức phần cứng cực kỳ quan trọng cần nắm vững:**
> 1. **Trạng thái `Active` và `Pending` có thể đồng thời tồn tại:** Chuỗi `Enable → Pending → Active` không phải lúc nào cũng tuyến tính một chiều. Ví dụ: nút `K1` nhấn → CPU vào `EXTI3_IRQHandler()` (`Active = 1`); trong khi ISR chưa kết thúc, một cạnh nhấn/dội mới lại xuất hiện → yêu cầu mới được chốt tiếp thành `Pending = 1` để chờ phục vụ ngay sau khi ISR hiện tại kết thúc.
> 2. **Hai lớp cờ Pending nằm ở hai khối phần cứng khác nhau (`EXTI->PR` ≠ `NVIC->ISPR`):** Khi CPU chấp nhận ngắt `EXTI3`, phần cứng NVIC chuyển `NVIC->ISPR[0]` (bit 9) về `0` và dựng `NVIC->IABR[0]` (bit 9) lên `1`. **Tuy nhiên, cờ `EXTI->PR` (bit 3) ở khối ngoại vi EXTI vẫn giữ nguyên bằng `1`** cho tới khi phần mềm tự xóa bằng lệnh W1C (`EXTI->PR = (1UL << 3);`). Nếu quên xóa `EXTI->PR`, ngay khi thoát ISR, EXTI lập tức phát lại yêu cầu sang NVIC làm CPU quay lại ISR liên tục!

Quan hệ giữa hai khối phần cứng và diễn biến của 3 cờ qua 4 thời điểm được minh họa trực quan trên Hình 6.5 và tóm tắt tại Bảng 6.6:

<div align="center">

![Phân biệt cờ EXTI PR với NVIC ISPR và NVIC IABR qua hai khối phần cứng và bốn thời điểm thực thi](../images/ch06/fig_06_pending_exti_vs_nvic.png)

*Hình 6.5 – Phân biệt ba trạng thái nằm ở hai khối phần cứng khác nhau: `EXTI->PR` (bit 3, khối EXTI), `NVIC->ISPR[0]` (bit 9, NVIC Pending) và `NVIC->IABR[0]` (bit 9, NVIC Active) qua 4 thời điểm thực thi.*

</div>

| Thanh ghi & Bit (ví dụ `PE3 / EXTI3`) | Thuộc khối phần cứng | Ý nghĩa & Cách xóa |
| :--- | :-: | :--- |
| `EXTI->PR` (bit `3`) | **Khối ngoại vi EXTI** | Ghi nhận yêu cầu ngắt từ đường `EXTI3`; **phần mềm phải xóa bằng W1C** (`EXTI->PR = 1UL << 3`) |
| `NVIC->ISPR[0]` (bit `9`) | **Khối lõi NVIC** | Yêu cầu kênh `EXTI3_IRQn = 9` đang chờ CPU; tự chuyển sang Active khi CPU vào ISR (hoặc xóa qua `ICPR`) |
| `NVIC->IABR[0]` (bit `9`) | **Khối lõi NVIC** | Kênh `EXTI3_IRQn = 9` đang thực thi trong ISR (**chỉ đọc**, tự về `0` khi thoát ISR) |

*Bảng 6.6 – Đối chiếu ba cờ trạng thái giữa khối EXTI và khối NVIC cho kênh `EXTI3` (`IRQn = 9`).*

### 6.1.4 Priority Grouping, Preemption và Sub-priority

Trên STM32F407, mỗi kênh ngắt triển khai **4 bit ưu tiên** nằm ở nửa cao `[7:4]` của byte `NVIC->IP[IRQn]`, tạo thành **16 mức ưu tiên logic (`0` đến `15`)**, trong đó **giá trị số càng nhỏ thì mức độ khẩn cấp càng cao** (`0` cao nhất, `15` thấp nhất). Bốn bit này được chia làm hai phần thông qua trường `PRIGROUP [10:8]` trong `SCB->AIRCR` (Hình 6.7 và Bảng 6.7):
- **Preemption Priority (Ưu tiên tiền nhiệm):** Quyết định một ngắt mới có được phép **chen ngang (lồng ngắt – Nested Interrupt)** ISR đang chạy hay không (Hình 6.6). Hai ngắt cùng mức Preemption không bao giờ chen ngang nhau.
- **Sub-priority (Ưu tiên phụ):** Dùng để bộ phân xử (Khối ⑤) chọn thứ tự phục vụ khi nhiều ngắt **cùng mức Preemption** đang đồng thời ở trạng thái Pending (nếu Sub-priority vẫn bằng nhau, kênh có số `IRQn` nhỏ hơn chạy trước).

<div align="center">

![Cơ chế lồng ngắt Nested Interrupt giữa các mức ưu tiên trong NVIC](../images/ch06/fig_06_4_nested_interrupt.png)

*Hình 6.6 – Cơ chế lồng ngắt (Nested Interrupt) khi có hai nguồn ngắt khác mức Preemption Priority (Minh họa giáo trình STM32F4).*

</div>

<div align="center">

![Cấu trúc byte ưu tiên NVIC IP dùng 4 bit cao và phân nhóm PRIGROUP](../images/ch06/fig_06_5_nvic_ip_prigroup.png)

*Hình 6.7 – Cấu trúc byte ưu tiên `NVIC->IP[IRQn]` (4 bit cao `[7:4]`) và cơ chế phân nhóm `PRIGROUP` (Phỏng theo ST PM0214, Mục 4.3).*

</div>

| Macro HAL (`PriorityGroup`) | `PRIGROUP` | Bit Preemption | Bit Sub-priority | Số mức Preemption × Sub | Ghi chú |
| :--- | :-: | :-: | :-: | :-: | :--- |
| `NVIC_PRIORITYGROUP_0` | `0x7` | `0` | `4` | `1 × 16` | Không lồng ngắt |
| `NVIC_PRIORITYGROUP_1` | `0x6` | `1` | `3` | `2 × 8` | 2 mức chen ngang |
| `NVIC_PRIORITYGROUP_2` | `0x5` | `2` | `2` | `4 × 4` | Cân bằng 4 × 4 |
| `NVIC_PRIORITYGROUP_3` | `0x4` | `3` | `1` | `8 × 2` | 8 mức chen ngang |
| `NVIC_PRIORITYGROUP_4` | `0x3` | `4` | `0` | `16 × 1` | Mặc định do `HAL_Init()` đặt trong STM32CubeF4 |

*Bảng 6.7 – Năm nhóm phân chia độ ưu tiên (`Priority Grouping`) trên STM32F407.*

**Ví dụ tính byte ưu tiên:** Ở nhóm 2 (`NVIC_PRIORITYGROUP_2`: 2 bit Preemption, 2 bit Sub), chọn `Preemption = 1` và `Sub = 3`:

$$
\text{Priority} = (1 \ll 2) \mid 3 = 7 = \text{0b0111} \quad \Longrightarrow \quad \text{NVIC->IP}[\text{IRQn}] = \text{0x70}
$$

> [!NOTE] **Quy tắc cấu hình `Priority Grouping`:**
> `PRIGROUP` là cấu hình dùng chung cho toàn bộ NVIC, ảnh hưởng đến cách diễn giải mọi mức ưu tiên trong hệ thống. Vì vậy chỉ cấu hình **một lần duy nhất ở pha khởi tạo hệ thống** (trong STM32CubeF4, `HAL_Init()` đặt sẵn `NVIC_PRIORITYGROUP_4` — đây là quy ước của phiên bản HAL đang dùng, không phải mặc định phần cứng chung của mọi chip Cortex-M); không gọi `NVIC_SetPriorityGrouping()` rải rác trong từng module con.

#### Bảo vệ đoạn mã găng (Critical Section) bằng `PRIMASK` *(Giới thiệu – liên kết Chương 3)*

Khi cần bảo vệ thao tác truy cập biến chia sẻ giữa `main()` và ISR, không nên chỉ gọi đơn thuần `__disable_irq(); ... __enable_irq();` vì nếu trước đó ngắt vốn đang bị tắt thì `__enable_irq()` sẽ vô tình bật lại ngắt ngoài ý muốn. Cách viết an toàn là **lưu và khôi phục trạng thái `PRIMASK` ban đầu**:

```c
uint32_t primask = __get_PRIMASK();   /* Lưu trạng thái khóa ngắt trước đó */
__disable_irq();                      /* Tạm che các ngoại lệ có thể che (maskable) */

/* Critical Section: chỉ đặt thao tác cực ngắn (đọc/xóa cờ, sao chép biến chia sẻ) */

__set_PRIMASK(primask);               /* Khôi phục đúng trạng thái ban đầu */
```

Lưu ý: `PRIMASK` chỉ che các ngoại lệ che được (không vô hiệu hóa `NMI` và `HardFault`). Đoạn Critical Section phải thật ngắn và tuyệt đối không chứa hàm chờ hay xử lý dài.

### 6.1.5 Kiến trúc EXTI và ánh xạ GPIO qua SYSCFG

STM32F407VET6 (gói LQFP100 trên Kit F4VE) có 82 chân I/O khả dụng, nhưng không cấp 82 kênh NVIC riêng. Thay vào đó, chip dùng khối ghép kênh **SYSCFG** kết hợp khối điều khiển ngắt/sự kiện ngoài **EXTI** gồm **23 đường**: 16 đường `EXTI0–EXTI15` cho GPIO và 7 đường `EXTI16–EXTI22` cho nguồn nội bộ (PVD, RTC, USB, Ethernet).

Cấu trúc phần cứng chính thức theo **RM0090 Rev 21, Figure 41** được trình bày trên Hình 6.8, và phân rã thành **6 khối ①–⑥** gắn với đường đi một ngắt cụ thể trên Kit F4VE (`K1 / PE3 → EXTI3 → NVIC → LED1 / PA6`) trên Hình 6.9:

<div align="center">

![Sơ đồ khối phần cứng bộ điều khiển ngắt và sự kiện ngoài EXTI phỏng theo RM0090 Rev 21 Figure 41](../images/ch06/fig_06_6_exti_block_diagram.png)

*Hình 6.8 – Sơ đồ khối phần cứng bộ điều khiển ngắt và sự kiện ngoài EXTI (Phỏng theo RM0090 Rev 21, Chapter 12, Figure 41 – "External interrupt/event controller block diagram").*

</div>

<div align="center">

![Sơ đồ phân rã 6 khối EXTI và đường đi một ngắt từ chân PE3 qua EXTI3 tới NVIC và LED PA6](../images/ch06/fig_06_exti_6blocks.png)

*Hình 6.9 – Sơ đồ phân rã 6 khối **①–⑥** và đường đi trọn vẹn của một yêu cầu ngắt trên Kit F4VE (`PE3 → SYSCFG → EXTI3 → NVIC → PA6`) (Phỏng theo RM0090 Rev 21, Figure 41 & 42).*

</div>

#### Khối ① – Bộ ghép kênh SYSCFG (`SYSCFG->EXTICR[0..3]`)

Mỗi đường `EXTI0` đến `EXTI15` tương ứng với **số thứ tự chân GPIO** (không gắn cố định một cổng nào). Bộ ghép kênh trong `SYSCFG` quyết định cổng nào (`PA`..`PI`) được nối vào đường `EXTIx` tương ứng (Hình 6.10). Do đó, **một đường `EXTIx` chỉ chọn được duy nhất một chân `Px` từ một cổng tại một thời điểm** — ví dụ không thể dùng đồng thời `PA3` và `PE3` làm hai ngắt độc lập trên `EXTI3`.

<div align="center">

![Bản đồ bit thanh ghi ghép kênh SYSCFG_EXTICR1 ánh xạ cổng GPIO vào EXTI0 đến EXTI3](../images/ch06/fig_06_8_syscfg_exticr1.png)

*Hình 6.10 – Cấu trúc thanh ghi ghép kênh `SYSCFG_EXTICR1` thuộc Khối ① (Phỏng theo RM0090 Rev 21, Chapter 9, Mục 9.2.3).*

</div>

Mã cổng 4-bit trong `SYSCFG->EXTICR[pin / 4]` tại vị trí dịch `(pin % 4) * 4`: `0000 = PA`, `0001 = PB`, `0010 = PC`, `0011 = PD`, `0100 = PE`, `0101 = PF`, `0110 = PG`, `0111 = PH`, `1000 = PI`. Với **`PE3`** (`pin = 3`, Port E = `0x4`):

```c
/* Chọn Port E (0x4) cho EXTI3 tại SYSCFG->EXTICR[0], trường bit [15:12] */
SYSCFG->EXTICR[0] = (SYSCFG->EXTICR[0] & ~(0xFUL << 12)) | (0x4UL << 12);
```

> [!WARNING] **Bật clock SYSCFG không thay thế cấu hình GPIO:**
> Trước khi ghi `SYSCFG->EXTICR`, bắt buộc bật xung nhịp `RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN;`. Tuy nhiên, thao tác này **không** thay thế việc bật clock cổng GPIO (`RCC->AHB1ENR`) và cấu hình chân tương ứng ở chế độ Input kèm trở kéo (`MODER`, `PUPDR`).

### 6.1.6 Các thanh ghi EXTI: `RTSR`, `FTSR`, `IMR`, `EMR`, `SWIER` và `PR`

Bảng 6.8 tổng hợp 6 khối EXTI (Hình 6.9) đối chiếu với thanh ghi CMSIS và hàm/macro HAL:

| Khối (Hình 6.9) | Thanh ghi và bit liên quan | Hàm / Macro STM32Cube HAL |
| :---: | :--- | :--- |
| **① Ghép kênh SYSCFG** | `SYSCFG->EXTICR[0..3]`; cần `RCC->APB2ENR` (`SYSCFGEN`) | `HAL_GPIO_Init()` với `GPIO_MODE_IT_*` |
| **② Dò sườn** | `EXTI->RTSR` (`+0x08`), `EXTI->FTSR` (`+0x0C`) | `GPIO_MODE_IT_RISING`, `_FALLING`, `_RISING_FALLING` |
| **③ OR & Ngắt phần mềm** | `EXTI->SWIER` (`+0x10`) | `__HAL_GPIO_EXTI_GENERATE_SWIT(line)` |
| **④ Mặt nạ ngắt** | `EXTI->IMR` (`+0x00`) | `HAL_GPIO_Init()` (mở `IMR`), `HAL_GPIO_DeInit()` (tắt `IMR`) |
| **⑤ Cờ chờ ngắt (W1C)** | `EXTI->PR` (`+0x14`, `rc_w1`) | `__HAL_GPIO_EXTI_GET_IT()`, `__HAL_GPIO_EXTI_CLEAR_IT()`, `HAL_GPIO_EXTI_IRQHandler()` |
| **⑥ Nhánh sự kiện *(Mở rộng)*** | `EXTI->EMR` (`+0x04`) | `GPIO_MODE_EVT_RISING`, `_FALLING`, `_RISING_FALLING` |

*Bảng 6.8 – Đối chiếu 6 khối chức năng EXTI (**①–⑥**) với thanh ghi CMSIS và HAL.*

- **Khối ② – Phát hiện sườn (`RTSR`, `FTSR`):** `RTSR = 0, FTSR = 0` (không phát hiện); `1, 0` (sườn lên); `0, 1` (sườn xuống); `1, 1` (cả hai sườn). Trên Kit F4VE, nút **`K1` (`PE3`, Active-Low, Pull-up)** bình thường giữ mức cao (`3,3 V`); khi nhấn kéo xuống `0 V` tạo **sườn xuống** và khi nhả trở lại `3,3 V` tạo sườn lên → chọn **Falling Edge (`FTSR` bit 3 = `1`)**.
- **Khối ③ – Ngắt phần mềm (`SWIER`):** Để kích hoạt yêu cầu ngắt bằng phần mềm trên đường đã mở mặt nạ `IMR`, nên dùng phép gán trực tiếp **`EXTI->SWIER = (1UL << 3);`** (tránh thói quen Read-Modify-Write `|=` trên thanh ghi điều khiển có hiệu ứng phụ). Lưu ý: ghi `SWIER` chỉ tạo yêu cầu phần mềm qua cổng OR của khối EXTI, **không mô phỏng một mức điện áp vật lý tại chân `PE3`**.
- **Khối ④ & ⑥ – Quan hệ `IMR`, `EMR` và `PR`:** Theo đúng **RM0090 Rev 21, Figure 41**, cổng `AND(IMR)` nằm **trước** thanh ghi chờ `PR`, còn nhánh `EMR` đi sang bộ phát xung sự kiện độc lập:
  - *Trigger đã bật, `IMR = 0`:* Đường ngắt bị che (mask); không tạo yêu cầu ngắt hợp lệ đưa sang NVIC.
  - *Trigger đã bật, `IMR = 1`, có cạnh phù hợp:* Cờ `EXTI->PR` được dựng lên `1` và yêu cầu ngắt được gửi sang NVIC.
  - *`EMR = 1`, có cạnh phù hợp (Mở rộng):* Tạo xung sự kiện đánh thức lõi dùng lệnh `WFE` mà **không đặt cờ Pending `PR`** và không nhảy vào ISR.
- **Khối ⑤ – Thanh ghi cờ chờ `EXTI->PR` (`+0x14`, cơ chế Write-1-to-Clear – Hình 6.11):**

<div align="center">

![Bản đồ bit thanh ghi cờ chờ ngắt EXTI PR cơ chế Write-1-to-Clear rc_w1](../images/ch06/fig_06_9_exti_pr.png)

*Hình 6.11 – Cấu trúc thanh ghi cờ chờ ngắt `EXTI_PR` (`rc_w1`) thuộc Khối ⑤ (Phỏng theo RM0090 Rev 21, Chapter 12, Mục 12.3.6).*

</div>

> [!CAUTION] **Quy tắc W1C bắt buộc trên `EXTI->PR`:**
> Luôn xóa cờ bằng phép gán trực tiếp **`EXTI->PR = (1UL << 3);`**, **tuyệt đối không dùng `EXTI->PR |= (1UL << 3);`**.
> - *Bài tập ngắn kiểm chứng:* Giả sử `EXTI->PR` đang mang giá trị `0x0000 0028` (cả **bit 3** và **bit 5** đang bằng `1`). Nếu dùng `EXTI->PR = (1UL << 3);`, chỉ bit 3 nhận giá trị `1` nên bị xóa, bit 5 nhận `0` nên **vẫn giữ nguyên `1`** (`0x0000 0020`). Ngược lại, nếu dùng `EXTI->PR |= (1UL << 3);`, CPU đọc ra `0x28`, OR với `0x08` vẫn ra `0x28` rồi ghi lại `0x28` → **xóa oan luôn cả cờ bit 5 đang chờ phục vụ!**

#### Tổng kết ranh giới trách nhiệm giữa 7 lớp phần cứng

Bảng 6.9 giúp tách bạch hoàn toàn vai trò của từng khối phần cứng trên đường đi của một ngắt ngoài:

| Lớp phần cứng | Câu hỏi kỹ thuật mà lớp này giải quyết |
| :--- | :--- |
| **1. GPIO** | Tín hiệu điện tại chân vật lý đang ở mức cao (`3,3 V`) hay thấp (`0 V`), có trở kéo nào? |
| **2. SYSCFG** | Chân của cổng GPIO nào (`PA..PI`) đang được nối vào đường `EXTIx`? |
| **3. RTSR / FTSR** | Loại chuyển mức nào (sườn lên, sườn xuống, cả hai) được xem là sự kiện hợp lệ? |
| **4. EXTI IMR** | Nhánh yêu cầu ngắt của đường `EXTIx` có đang được mở mặt nạ hay bị che? |
| **5. EXTI PR** | Đường `EXTIx` hiện có đang giữ cờ Pending chưa được phần mềm xóa W1C không? |
| **6. NVIC** | Kênh `IRQn` đã Enable chưa, trạng thái Pending/Active thế nào, ưu tiên ra sao so với các ngắt khác? |
| **7. Lõi Cortex-M4** | CPU thực hiện lưu/phục hồi ngữ cảnh (Stacking/Unstacking) và nhảy tới hàm ISR như thế nào? |

*Bảng 6.9 – Phân định trách nhiệm của 7 lớp phần cứng từ chân GPIO tới lõi Cortex-M4.*

---

## 6.2 Lập trình NVIC và EXTI bằng thanh ghi/CMSIS

### 6.2.1 Cấu hình và điều khiển ngắt ngoài bằng thanh ghi

**Nguyên tắc vàng khi cấu hình ngắt:** Luôn **hoàn tất cấu hình nguồn ngắt tại ngoại vi trước (`GPIO → SYSCFG → EXTI`), sau đó mới đặt ưu tiên, xóa Pending và Enable kênh trong `NVIC`**. Nếu bật NVIC quá sớm khi ngoại vi chưa ổn định, yêu cầu ngắt giả có thể phát sinh ngay trong quá trình khởi tạo. Quy trình chuẩn 8 bước được minh họa trên Hình 6.12 (cũng được dùng lại ở Mục 6.3 để đối chiếu với HAL):

<div align="center">

![Quy trình chuẩn 8 bước cấu hình ngắt ngoài từ GPIO, SYSCFG, EXTI tới NVIC](../images/ch06/fig_06_exti_init_8steps.png)

*Hình 6.12 – Quy trình chuẩn 8 bước cấu hình ngắt ngoài: hoàn tất cấu hình ngoại vi (Bước 1–6) trước khi kích hoạt kênh NVIC (Bước 7–8).*

</div>

Chương trình Bare-metal hoàn chỉnh dưới đây thực hiện đúng 8 bước trên Kit F4VE: nhấn **`K1` (`PE3`, Active-Low, Pull-up, Falling Edge)** kích `EXTI3_IRQn` (`Preemption = 1`) đảo **LED1 (`PA6`, Active-Low)**. Thay vì đọc `ODR` rồi ghi `BSRR`, hàm `LED1_Toggle_State()` dùng biến trạng thái logic `s_led1_is_on` để thể hiện rõ quan hệ giữa trạng thái LED và mức điện áp chân:

```c
#include "stm32f4xx.h"

volatile uint32_t g_exti3_count = 0U;        /* Đếm số lần vào ISR (dùng quan sát Debugger) */
static   uint8_t  s_led1_is_on  = 0U;        /* Trạng thái logic của LED1 (0: Tắt, 1: Sáng) */

static void LED1_Toggle_State(void) {
    if (s_led1_is_on == 0U) {
        GPIOA->BSRR  = (1UL << (6U + 16U));  /* PA6 = 0 V -> Bật LED1 (Active-Low) */
        s_led1_is_on = 1U;
    } else {
        GPIOA->BSRR  = (1UL << 6U);          /* PA6 = 3,3 V -> Tắt LED1 */
        s_led1_is_on = 0U;
    }
}

static void EXTI3_BareMetal_Init(void) {
    /* Bước 1: Cấp clock GPIOA, GPIOE (AHB1) và SYSCFG (APB2) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOEEN;
    RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN;
    (void)RCC->APB2ENR;

    /* Khởi tạo PA6 (LED1 Active-Low): nạp sẵn mức TẮT qua BSRR trước khi sang Output */
    GPIOA->BSRR    = (1UL << 6U);
    GPIOA->MODER   = (GPIOA->MODER & ~(0x3UL << 12U)) | (0x1UL << 12U);
    GPIOA->OTYPER &= ~(1UL << 6U);
    GPIOA->OSPEEDR &= ~(0x3UL << 12U);

    /* Bước 2: Cấu hình PE3 (Nút K1 Active-Low) = Input (00) + Pull-up nội (01) */
    GPIOE->MODER  &= ~(0x3UL << 6U);
    GPIOE->PUPDR   = (GPIOE->PUPDR & ~(0x3UL << 6U)) | (0x1UL << 6U);

    /* Bước 3: Ánh xạ Port E (mã 0x4) vào EXTI3 (SYSCFG->EXTICR[0], bit [15:12]) */
    SYSCFG->EXTICR[0] = (SYSCFG->EXTICR[0] & ~(0xFUL << 12U)) | (0x4UL << 12U);

    /* Bước 4, 5, 6: Chọn sườn xuống, xóa cờ PR cũ (W1C) rồi mở mặt nạ IMR */
    EXTI->RTSR &= ~(1UL << 3U);
    EXTI->FTSR |=  (1UL << 3U);
    EXTI->PR    =  (1UL << 3U);              /* W1C: gán trực tiếp, KHÔNG dùng |= */
    EXTI->IMR  |=  (1UL << 3U);

    /* Bước 7, 8: Đặt nhóm ưu tiên 4, Preemption = 1, xóa Pending NVIC rồi Enable */
    NVIC_SetPriorityGrouping(3U);
    NVIC_SetPriority(EXTI3_IRQn, NVIC_EncodePriority(3U, 1U, 0U));
    NVIC_ClearPendingIRQ(EXTI3_IRQn);
    NVIC_EnableIRQ(EXTI3_IRQn);
}

/* Phiên bản A (Minh họa trực tiếp cơ chế ngắt thanh ghi) */
void EXTI3_IRQHandler(void) {
    if ((EXTI->PR & (1UL << 3U)) != 0U) {
        EXTI->PR = (1UL << 3U);              /* Bắt buộc xóa cờ W1C tránh quay lại ISR liên tục */
        g_exti3_count++;
        LED1_Toggle_State();
    }
}
```

> [!WARNING] **Hai lưu ý kỹ thuật quan trọng về Phiên bản A ở trên:**
> 1. **Chưa xử lý chống dội nút nhấn:** Tiếp điểm cơ khí của nút `K1` tạo nhiều sườn liên tiếp trong `5–20 ms`, nên một lần nhấn có thể khiến `g_exti3_count` tăng nhiều lần và LED1 đảo nhiều lần. Đây là ví dụ minh họa đường đi phần cứng mức thanh ghi, **chưa phải chương trình ứng dụng hoàn chỉnh** (cơ chế chống dội sẽ được triển khai ở Mục 6.3.3 và 6.5).
> 2. **Về thao tác đảo chân:** Lưu ý rằng nếu dùng cách đọc `GPIOA->ODR` rồi ghi `GPIOA->BSRR` thì dù `BSRR` tránh sửa trực tiếp `ODR`, **cả chuỗi "đọc ODR rồi ghi BSRR" vẫn gồm hai thao tác riêng biệt, không phải thao tác Toggle nguyên tử** (nếu ngữ cảnh khác cùng điều khiển `PA6` xen giữa sẽ gây sai lệch). Chỉ khi có một nơi duy nhất quản lý chân LED (hoặc bọc trong Critical Section) thì thao tác đảo mới bảo đảm nhất quán.

### 6.2.2 Xây dựng ISR và chuyển sự kiện về `main()`

Để không giữ CPU lâu trong ISR và dễ kết hợp chống dội, truyền thông hay điều khiển nhiều thiết bị, cách tổ chức được khuyến nghị (**Phiên bản B**) là **ISR chỉ xóa cờ và ghi nhận sự kiện; `main()` đọc sự kiện và xử lý ứng dụng**:

```c
/* Phiên bản B (Khuyến nghị): ISR chỉ ghi nhận sự kiện, main() thực hiện xử lý */
volatile uint8_t g_exti3_event = 0U;

void EXTI3_IRQHandler(void) {
    if ((EXTI->PR & (1UL << 3U)) != 0U) {
        EXTI->PR = (1UL << 3U);
        g_exti3_event = 1U;                  /* Chỉ đặt cờ rồi thoát ISR ngay */
    }
}

/* Trong vòng lặp chính while (1) của main() */
static void Main_HandleEXTI3(void) {
    uint8_t ev;

    /* volatile KHÔNG bảo đảm cặp "đọc rồi xóa cờ" nguyên tử -> bảo vệ bằng PRIMASK */
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    ev = g_exti3_event;
    g_exti3_event = 0U;
    __set_PRIMASK(primask);

    if (ev != 0U) {
        LED1_Toggle_State();                 /* Xử lý ứng dụng an toàn ngoài ISR */
    }
}
```

Lưu ý: Một biến cờ 1 bit (`g_exti3_event`) chỉ báo *"đã có ít nhất một sự kiện"* nên nhiều lần ngắt liên tiếp trước khi `main()` kịp xử lý sẽ bị **gộp thành một**. Khi bài toán yêu cầu đếm chính xác mọi lần nhấn, cần chuyển sang **Event Counter** hoặc **Event Queue** (Mục 6.3.3 và 6.5.2).

### 6.2.3 Đóng gói thư viện `my_exti.h/.c`

Phục vụ bài tập Mức 3 xây dựng thư viện mức CMSIS không phụ thuộc HAL, cặp tệp `my_exti.h/.c` được thiết kế theo **4 nguyên tắc chuẩn kỹ thuật**:
1. **Phân tách trách nhiệm rõ ràng (Phương án khuyến nghị):** `MyEXTI_Init()` **chỉ cấu hình `SYSCFG`, `EXTI` và `NVIC`**; người gọi phải bật clock GPIO và cấu hình chân ở chế độ Input + Pull-up/Pull-down trước. Cách tách này giúp phân biệt rạch ròi vai trò của GPIO với EXTI.
2. **Kiểm tra đầy đủ tham số đầu vào:** Kiểm tra `port != NULL`, mã cổng hợp lệ `GPIOA..GPIOI` (trả về `0xFFU` nếu sai, **không mặc định cổng lạ thành `GPIOE`**), `pin <= 15U`, `edge` hợp lệ và mức ưu tiên logic `prio < (1UL << __NVIC_PRIO_BITS)` (là giá trị ưu tiên logic chưa dịch bit, ví dụ `0..15` ở nhóm ưu tiên 4). Hàm trả về `uint8_t` (`1U`: thành công, `0U`: lỗi tham số).
3. **Hỗ trợ đầy đủ cả vector riêng (`EXTI0..4`) lẫn vector gộp (`EXTI9_5`, `EXTI15_10`):** Dùng hàm phân phối chung `MyEXTI_Dispatch(first, last)` kiểm tra đồng thời `EXTI->PR` và `EXTI->IMR` rồi xóa W1C từng bit hợp lệ.
4. **Quy tắc sở hữu vector và ngữ cảnh Callback:** Mỗi vector ngắt chỉ có **một nơi định nghĩa duy nhất** (không dùng chung tệp này với các hàm `EXTI*_IRQHandler` trong `stm32f4xx_it.c` của CubeMX). Mọi hàm Callback lưu trong `s_callbacks[16]` đều **chạy trong ngữ cảnh ISR** nên phải cực ngắn và không gọi hàm chờ chặn.

> [!NOTE] **Lộ trình thực hành 2 giai đoạn cho sinh viên:**
> Ở học phần cơ sở, sinh viên có thể triển khai theo 2 giai đoạn: **Giai đoạn 1** hoàn thiện thư viện cho 3 nút có sẵn trên Kit F4VE (`EXTI0`, `EXTI3`, `EXTI4`); **Giai đoạn 2 (Mở rộng)** kích hoạt đầy đủ `EXTI9_5_IRQHandler` và `EXTI15_10_IRQHandler` xử lý nhiều cờ Pending trên cùng một vector gộp.

```c
/* ==================== FILE: my_exti.h ==================== */
#ifndef MY_EXTI_H
#define MY_EXTI_H

#include <stddef.h>
#include "stm32f4xx.h"

typedef enum {
    MY_EXTI_RISING  = 1,
    MY_EXTI_FALLING = 2,
    MY_EXTI_BOTH    = 3
} MyExtiEdge_t;

typedef void (*MyExtiCallback_t)(uint8_t pin);

/* Lưu ý: Người gọi phải bật clock GPIO và cấu hình chân Input + Pull trước khi gọi hàm này.
 * Tham số prio là mức ưu tiên logic chưa dịch bit (0..15 với Priority Group 4).
 * Trả về: 1U nếu cấu hình thành công, 0U nếu tham số không hợp lệ.
 */
uint8_t MyEXTI_Init(GPIO_TypeDef *port, uint8_t pin, MyExtiEdge_t edge,
                    uint32_t prio, MyExtiCallback_t cb);

#endif /* MY_EXTI_H */
```

```c
/* ==================== FILE: my_exti.c ==================== */
#include "my_exti.h"

static MyExtiCallback_t s_callbacks[16] = {NULL};

static uint8_t MyEXTI_GetPortCode(GPIO_TypeDef *port) {
    if (port == GPIOA) return 0U;
    if (port == GPIOB) return 1U;
    if (port == GPIOC) return 2U;
    if (port == GPIOD) return 3U;
    if (port == GPIOE) return 4U;
    if (port == GPIOF) return 5U;
    if (port == GPIOG) return 6U;
    if (port == GPIOH) return 7U;
    if (port == GPIOI) return 8U;
    return 0xFFU;                            /* Con trỏ không hợp lệ -> báo lỗi */
}

static IRQn_Type MyEXTI_GetIrqn(uint8_t pin) {
    if (pin == 0U) return EXTI0_IRQn;
    if (pin == 1U) return EXTI1_IRQn;
    if (pin == 2U) return EXTI2_IRQn;
    if (pin == 3U) return EXTI3_IRQn;
    if (pin == 4U) return EXTI4_IRQn;
    return (pin <= 9U) ? EXTI9_5_IRQn : EXTI15_10_IRQn;
}

uint8_t MyEXTI_Init(GPIO_TypeDef *port, uint8_t pin, MyExtiEdge_t edge,
                    uint32_t prio, MyExtiCallback_t cb) {
    uint8_t port_code = MyEXTI_GetPortCode(port);

    if ((port == NULL) || (port_code == 0xFFU) || (pin > 15U)) {
        return 0U;
    }
    if ((edge != MY_EXTI_RISING) && (edge != MY_EXTI_FALLING) && (edge != MY_EXTI_BOTH)) {
        return 0U;
    }
    if (prio >= (1UL << __NVIC_PRIO_BITS)) {
        return 0U;                           /* Vượt miền ưu tiên hợp lệ (0..15 trên F407) */
    }

    s_callbacks[pin] = cb;                   /* Cho phép cb == NULL nếu chỉ cần xóa cờ phần cứng */

    RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN;
    (void)RCC->APB2ENR;

    uint8_t  idx   = pin / 4U;
    uint32_t shift = (uint32_t)(pin % 4U) * 4U;
    SYSCFG->EXTICR[idx] = (SYSCFG->EXTICR[idx] & ~(0xFUL << shift))
                        | ((uint32_t)port_code << shift);

    uint32_t mask = (1UL << pin);
    EXTI->RTSR = ((edge & MY_EXTI_RISING)  != 0) ? (EXTI->RTSR | mask) : (EXTI->RTSR & ~mask);
    EXTI->FTSR = ((edge & MY_EXTI_FALLING) != 0) ? (EXTI->FTSR | mask) : (EXTI->FTSR & ~mask);
    EXTI->PR   = mask;                       /* Xóa cờ cũ theo chuẩn W1C */
    EXTI->IMR |= mask;                       /* Mở mặt nạ ngắt */

    IRQn_Type irqn = MyEXTI_GetIrqn(pin);
    NVIC_SetPriority(irqn, prio);            /* Giá trị logic chưa dịch bit */
    NVIC_ClearPendingIRQ(irqn);
    NVIC_EnableIRQ(irqn);
    return 1U;
}

static void MyEXTI_Dispatch(uint8_t first, uint8_t last) {
    for (uint8_t pin = first; pin <= last; pin++) {
        uint32_t mask = (1UL << pin);
        if (((EXTI->PR & mask) != 0U) && ((EXTI->IMR & mask) != 0U)) {
            EXTI->PR = mask;                 /* W1C: xóa riêng từng cờ hợp lệ */
            if (s_callbacks[pin] != NULL) {
                s_callbacks[pin](pin);       /* Thực thi trong ngữ cảnh ISR -> phải cực ngắn */
            }
        }
    }
}

void EXTI0_IRQHandler(void)     { MyEXTI_Dispatch(0U,  0U);  }
void EXTI1_IRQHandler(void)     { MyEXTI_Dispatch(1U,  1U);  }
void EXTI2_IRQHandler(void)     { MyEXTI_Dispatch(2U,  2U);  }
void EXTI3_IRQHandler(void)     { MyEXTI_Dispatch(3U,  3U);  }
void EXTI4_IRQHandler(void)     { MyEXTI_Dispatch(4U,  4U);  }
void EXTI9_5_IRQHandler(void)   { MyEXTI_Dispatch(5U,  9U);  }
void EXTI15_10_IRQHandler(void) { MyEXTI_Dispatch(10U, 15U); }
```

### 6.2.4 Khảo sát NVIC và EXTI bằng Debugger (`Q6.1–Q6.5`)

Sinh viên thực hiện đủ 5 bài khảo sát tại Bảng 6.10 trên **Keil MDK** (*Watch, System Viewer → SYSCFG / EXTI / NVIC*, *Memory*) hoặc **STM32CubeIDE** (*Live Expressions, SFRs, Memory*). Lưu ý: các ký hiệu như `bit 14` hay `[15:12]` là **ký hiệu vị trí trường bit để đọc tài liệu**, không phải cú pháp mảng C; khi kiểm tra trong biểu thức C hoặc cửa sổ *Watch*, luôn dùng phép AND bit như `(EXTI->FTSR & (1UL << 3U)) != 0U`:

| Bài | Khối quan sát | Thiết lập & Các bước thực hiện | Giá trị mong đợi & Yêu cầu phân tích |
| :-: | :-: | :--- | :--- |
| **Q6.1** | **EXTI ①, ②, ④; NVIC ①** | Bước từng dòng `EXTI3_BareMetal_Init()` (Mục 6.2.1); kiểm tra biểu thức AND trong *Watch* và trên *SFRs*: `(RCC->APB2ENR & RCC_APB2ENR_SYSCFGEN)`, `((SYSCFG->EXTICR[0] >> 12) & 0xFU)`, `(EXTI->FTSR & (1UL << 3))`, `(EXTI->RTSR & (1UL << 3))`, `(EXTI->IMR & (1UL << 3))`, `(NVIC->ISER[0] & (1UL << 9))`. | Các biểu thức lần lượt khác `0`, `0x4` (Port E), khác `0`, `0`, khác `0`, khác `0`. Giải thích ý nghĩa từng bước trong quy trình 8 bước (Hình 6.12). |
| **Q6.2** | **EXTI ⑤; NVIC ②, ③** | Đặt breakpoint dòng đầu `EXTI3_IRQHandler()`; nhấn `K1` (`PE3`); quan sát đồng thời `EXTI->PR`, `SCB->ICSR` (`VECTACTIVE`) và `NVIC->IABR[0]`, sau đó bước qua dòng `EXTI->PR = (1UL << 3U);`. | Khi vừa dừng ở đầu ISR: `(EXTI->PR & (1UL << 3)) != 0`, `VECTACTIVE = 25` (`16 + 9`), `(NVIC->IABR[0] & (1UL << 9)) != 0` (trong khi `ISPR[0]` bit 9 đã chuyển sang Active). Sau dòng W1C: bit 3 của `PR` về `0` nhưng `IABR[0]` bit 9 vẫn bằng `1` cho tới khi thoát ISR — chứng minh EXTI và NVIC có cờ riêng (Hình 6.5). |
| **Q6.3** | **EXTI ③, ④, ⑤ (`IMR`, `PR`, `SWIER`)** | Tách riêng **3 tình huống độc lập** (không trộn nhấn nút vật lý với ghi `SWIER` trong cùng lần đo): **(A)** đặt `IMR` bit 3 = `0` rồi nhấn `K1`, quan sát `PR` và NVIC; **(B)** đặt `IMR` bit 3 = `1` rồi nhấn `K1`, quan sát `PR` và NVIC; **(C)** giữ `IMR` bit 3 = `1`, ghi `EXTI->SWIER = (1UL << 3U);` quan sát `PR` rồi xóa `PR` bằng W1C và quan sát `SWIER`. | **(A)** không phát sinh yêu cầu hợp lệ sang NVIC; **(B)** `PR` bit 3 lên `1` và vào ISR khi NVIC bật; **(C)** `SWIER` tạo yêu cầu phần mềm đặt `PR` bit 3 = `1`, và khi xóa `PR` bằng W1C thì `SWIER` bit 3 tự về `0` (khớp RM0090 Rev 21 Figure 41). |
| **Q6.4** | **Lõi Cortex-M4 (Stacking & `EXC_RETURN`)** | Đặt breakpoint đầu `EXTI3_IRQHandler()`. Thực hiện đúng 5 bước: (1) đọc thanh ghi `LR` (`EXC_RETURN`); (2) phân tích bit 2 của `EXC_RETURN` để biết khung ngữ cảnh nằm trên `MSP` hay `PSP` *(ghi rõ giả định chương trình Bare-metal không RTOS dùng MSP)*; (3) mở cửa sổ *Memory* tại con trỏ Stack xác định được; (4) đọc 8 từ 32-bit; (5) đối chiếu từ thứ 7 (`PC`) với địa chỉ lệnh tiếp theo trong `main()`. | 8 từ xếp đúng thứ tự `R0, R1, R2, R3, R12, LR, PC, xPSR` (Hình 6.3). Giải thích: `0xFFFFFFF9` chỉ là trường hợp Thread/MSP/Basic (không mặc định mọi hệ thống đều luôn cho `0xFFFFFFF9`), và vì sao `PC` lưu trên Stack là điểm CPU sẽ quay về tiếp tục chạy. |
| **Q6.5** | **NVIC ④, ⑤ (Thí nghiệm phân tích lỗi Deadlock)** | *(Lưu ý: đây là thí nghiệm phân tích lỗi, không phải thiết kế ứng dụng khuyến nghị).* Trên dự án HAL gọi tạm `HAL_Delay(100)` trong `HAL_GPIO_EXTI_Callback()` cho `PE3`; thử 3 cặp `(SysTick, EXTI3)` = `(0, 1)`, `(0, 0)`, `(1, 0)`; theo dõi `uwTick` và `NVIC->IABR[0]`. | `(0, 1)`: SysTick ưu tiên cao hơn nên chen ngang tăng `uwTick`, chương trình chạy tiếp. `(0, 0)` (cùng Preemption) và `(1, 0)` (EXTI3 ưu tiên cao hơn): SysTick bị chặn, `uwTick` đứng yên và hệ thống **treo vĩnh viễn** trong `HAL_Delay()`. |

*Bảng 6.10 – Năm bài khảo sát thực nghiệm thanh ghi NVIC và EXTI trên Debugger (`Q6.1–Q6.5`).*

---

## 6.3 Cấu hình CubeMX và lập trình NVIC/EXTI bằng HAL

### 6.3.1 Cấu hình GPIO EXTI và NVIC trên CubeMX

Trên STM32CubeMX, cấu hình nút `K1` (`PE3`, Kit F4VE) làm ngắt ngoài gồm hai bước chính:
1. **Pinout & GPIO (`PE3 = GPIO_EXTI3`):** Chọn *External Interrupt Mode with Falling edge trigger detection* và *Pull-up* (Hình 6.13).
2. **NVIC (`System Core → NVIC`):** Tích **Enabled** cho `EXTI line3 interrupt` và đặt `Preemption Priority = 1, Sub Priority = 0` (Hình 6.14).

<div align="center">

![Cấu hình chân PE3 chế độ GPIO_EXTI3 bắt sườn xuống và trở kéo lên trên STM32CubeMX](../images/ch06/cubemx_exti3_pin.png)

*Hình 6.13 – Cấu hình chân `PE3` (`GPIO_EXTI3`, Falling Edge, Pull-up) trên STM32CubeMX (Nguồn: Chụp giao diện STM32CubeMX v6.x).*

</div>

<div align="center">

![Kích hoạt kênh ngắt EXTI line3 interrupt và đặt mức ưu tiên trong bảng NVIC trên STM32CubeMX](../images/ch06/cubemx_exti3_nvic.png)

*Hình 6.14 – Kích hoạt kênh ngắt và thiết lập mức ưu tiên `EXTI line3 interrupt` trong bảng NVIC (Nguồn: Chụp giao diện STM32CubeMX v6.x).*

</div>

Bảng 6.11 và Bảng 6.12 đối chiếu vai trò từng thành phần cấu hình của CubeMX/HAL với quy trình 8 bước Bare-metal ở Hình 6.12:

| Thành phần cấu hình CubeMX/HAL | Công việc phần cứng tương ứng |
| :--- | :--- |
| **Pinout & `HAL_GPIO_Init()`** | Cấu hình chân `PE3` làm ngõ vào, Pull-up, tự bật `SYSCFGEN`, ánh xạ `EXTICR`, chọn `FTSR` và mở `IMR` |
| **Bảng NVIC (`HAL_NVIC_*`)** | Đặt mức ưu tiên (`NVIC->IP`) và mở kênh ngắt (`NVIC->ISER`) — **`HAL_GPIO_Init()` KHÔNG tự làm bước này!** |
| **Startup / Vector Table** | Cung cấp địa chỉ hàm `EXTI3_IRQHandler` trong tệp `stm32f4xx_it.c` |
| **Tầng xử lý HAL** | `HAL_GPIO_EXTI_IRQHandler()` kiểm tra cờ `PR`, xóa W1C và gọi `__weak HAL_GPIO_EXTI_Callback()` |

*Bảng 6.11 – Phân công nhiệm vụ giữa các thành phần cấu hình của STM32CubeMX và thư viện HAL.*

| Cấu hình thử nghiệm cho `PE3` | Trạng thái thanh ghi & Kết quả quan sát |
| :--- | :--- |
| 1. Chỉ cấu hình `GPIO_MODE_INPUT` | Đọc được mức chân bằng Polling; `EXTI->IMR[3] = 0`, không có ngắt |
| 2. Cấu hình `GPIO_MODE_IT_FALLING`, **chưa** bật NVIC | Nhấn `K1` thấy `EXTI->PR[3]` lên `1` nhưng `NVIC->ISER[0]` bit 9 = `0` → CPU **không** vào ISR |
| 3. Cấu hình `GPIO_MODE_IT_FALLING` **và** bật NVIC | Đủ cả 8 bước (Hình 6.12): nhấn `K1` phát sinh ngắt, CPU nhảy vào `EXTI3_IRQHandler()` |

*Bảng 6.12 – Đối chiếu ba mức cấu hình chân `PE3` giúp nhận diện ngay lỗi quên bật kênh NVIC.*

### 6.3.2 Luồng xử lý HAL Handler và Callback

Luồng ánh xạ từ pha khởi tạo đến pha vận hành Callback của STM32CubeF4 HAL được tổng hợp trên Hình 6.15:

<div align="center">

![Luồng ánh xạ 3 lớp HAL EXTI và NVIC trên STM32F407](../images/ch06/fig_06_hal_exti_callback_flow.png)

*Hình 6.15 – Luồng ánh xạ 3 lớp của cơ chế ngắt ngoài HAL EXTI/NVIC trên STM32F407: pha khởi tạo và pha vận hành Callback (Tự vẽ theo mã nguồn STM32CubeF4 HAL).*

</div>

Khi xảy ra ngắt trên `PE3`, chuỗi gọi diễn ra theo đúng 3 tầng:
1. CPU nhảy theo Vector Table vào `EXTI3_IRQHandler()` trong `stm32f4xx_it.c` (do CubeMX sinh ra; **không định nghĩa thêm bản thứ hai** trong tệp ứng dụng):
```c
/* Trong stm32f4xx_it.c */
void EXTI3_IRQHandler(void) {
    HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_3);
}
```
2. Hàm `HAL_GPIO_EXTI_IRQHandler(uint16_t GPIO_Pin)` kiểm tra `EXTI->PR & GPIO_Pin`, xóa cờ theo đúng chuẩn W1C (`EXTI->PR = GPIO_Pin;`) rồi gọi hàm phản hồi yếu `__weak HAL_GPIO_EXTI_Callback(GPIO_Pin)`.
3. Người dùng ghi đè `HAL_GPIO_EXTI_Callback()` trong tệp ứng dụng để ghi nhận sự kiện ngắn gọn theo đúng `GPIO_Pin`.

### 6.3.3 Chống dội nút nhấn và xử lý sự kiện

#### 1. Từ lọc chặn thời gian sang chống dội xác nhận trạng thái ổn định

Một lỗi nhận thức phổ biến khi mới học EXTI là chỉ viết `if ((now - t_pe3) >= 20U) { t_pe3 = now; flag = 1U; }` trong Callback rồi gọi đó là chống dội hoàn chỉnh. Thực chất cách này chỉ là **chặn thời gian (time-based lockout / blanking interval)** — nó bỏ qua các cạnh đến gần nhau nhưng **chưa xác nhận trạng thái chân đã thực sự ổn định** sau khoảng dội, đồng thời mắc một lỗi tinh vi: nếu khởi tạo `t_pe3 = 0U`, người dùng nhấn nút trong `20 ms` đầu tiên sau khi bật nguồn sẽ bị bỏ qua sự kiện đầu tiên!

Cách tổ chức chuẩn sư phạm cho học phần cơ sở là: **Callback chỉ ghi nhận ứng viên sự kiện và mốc `HAL_GetTick()`; vòng lặp `main()` đợi hết khoảng ổn định `20 ms` rồi đọc lại trạng thái vật lý của chân GPIO để xác nhận**:

```c
/* Biến chia sẻ giữa Callback và main(): chỉ ghi nhận ứng viên cạnh xuống của K1 (PE3) */
static volatile uint8_t  s_k1_candidate = 0U;
static volatile uint32_t s_k1_irq_tick  = 0U;

void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
    if (GPIO_Pin == GPIO_PIN_3) {            /* K1 (PE3 – Active-Low, Falling Edge) */
        s_k1_irq_tick  = HAL_GetTick();
        s_k1_candidate = 1U;
    }
}

/* Gọi liên tục trong while (1) của main() — xác nhận trạng thái ổn định sau 20 ms */
uint8_t K1_Debounce_PollConfirmed(void) {
    static uint8_t  s_has_confirmed = 0U;    /* Tránh lỗi bỏ qua lần nhấn đầu khi tick < 20 ms */
    static uint32_t s_last_confirm  = 0U;
    uint8_t  cand;
    uint32_t irq_t;

    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    cand  = s_k1_candidate;
    irq_t = s_k1_irq_tick;
    __set_PRIMASK(primask);

    if (cand == 0U) {
        return 0U;
    }

    uint32_t now = HAL_GetTick();
    if ((uint32_t)(now - irq_t) < 20U) {
        return 0U;                           /* Chưa đủ 20 ms ổn định -> thoát ngay (Non-Blocking) */
    }

    /* Xóa trạng thái ứng viên một cách an toàn rồi đọc lại mức điện áp thực tế tại PE3 */
    primask = __get_PRIMASK();
    __disable_irq();
    s_k1_candidate = 0U;
    __set_PRIMASK(primask);

    if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
        if ((s_has_confirmed == 0U) || ((uint32_t)(now - s_last_confirm) >= 20U)) {
            s_has_confirmed = 1U;
            s_last_confirm  = now;
            return 1U;                       /* Đã xác nhận sự kiện nhấn K1 hợp lệ */
        }
    }
    return 0U;
}
```

Lưu ý: Đoạn mã trên minh họa cơ chế xác nhận ổn định cho cạnh nhấn; nếu ứng dụng cần xác nhận tách bạch cả nhấn lẫn nhả từng lần, nên kết hợp **máy trạng thái nút nhấn** (Chương 4, Mục 4.4).

#### 2. Phân biệt `Event Flag`, `Event Counter`, `Event Queue` và giới hạn của `volatile`

Nếu dùng biến cờ 1 bit (`volatile uint8_t g_k1_event`) mà người dùng nhấn nhanh `3` lần trước khi `main()` xử lý, cả `3` lần sẽ bị gộp thành `1`. Bảng 6.13 giúp chọn đúng cấu trúc trao đổi sự kiện:

| Cơ chế trao đổi sự kiện | Đặc điểm kỹ thuật | Trường hợp nên sử dụng |
| :--- | :--- | :--- |
| **Event Flag** *(Bắt buộc)* | Biến cờ `0/1` báo có ít nhất một sự kiện; có thể gộp nhiều sự kiện | Bật/tắt chế độ, báo trạng thái không cần đếm từng xung |
| **Event Counter** *(Mở rộng)* | Biến đếm `volatile uint32_t` tăng thêm `1` mỗi lần có sự kiện | Cần bảo toàn đủ số lần nhấn hoặc số xung xảy ra |
| **Event Queue** *(Mở rộng)* | Hàng đợi vòng (Ring Buffer) lưu nhiều mã sự kiện theo đúng thứ tự | Hệ thống nhiều loại sự kiện cần bảo toàn thứ tự (nền tảng cho RTOS) |

*Bảng 6.13 – Phân biệt ba cơ chế trao đổi sự kiện từ ISR sang vòng lặp chính `main()`.*

> [!IMPORTANT] **Không nhầm lẫn `volatile` với tính nguyên tử (Atomicity):**
> Từ khóa `volatile` chỉ yêu cầu trình biên dịch không tối ưu bỏ phép đọc/ghi biến dùng chung; nó **không** biến cặp lệnh *"đọc cờ/bộ đếm rồi xóa về `0`"* thành một thao tác nguyên tử. Nếu ISR xảy ra đúng vào khoảng giữa lệnh đọc và lệnh xóa cờ trong `main()`, sự kiện mới sẽ bị xóa mất. Do đó, khi đọc và đặt lại cờ/bộ đếm sự kiện trong `main()`, luôn bảo vệ bằng đoạn **Critical Section ngắn với `PRIMASK`** như trong `K1_Debounce_PollConfirmed()` ở trên.

### 6.3.4 Deadlock với SysTick và quy tắc viết ISR an toàn

Ở cấu hình mặc định của STM32CubeF4 HAL, `TICK_INT_PRIORITY = 15` (thấp nhất). Khi một ngắt ngoại vi như `EXTI3` (`Preemption = 0` hoặc bất kỳ mức nào `0..15`) đang chạy ở Handler Mode mà gọi `HAL_Delay()`, ngắt `SysTick` không thể chen ngang để tăng `uwTick`, dẫn đến vòng chờ trong `HAL_Delay()` **treo vĩnh viễn (Deadlock)** (Hình 6.16):

<div align="center">

![Minh họa dòng thời gian xảy ra Deadlock khi gọi HAL_Delay bên trong EXTI3_IRQHandler](../images/ch06/fig_06_13_deadlock_timeline.png)

*Hình 6.16 – Dòng thời gian lỗi treo cứng (Deadlock) khi `EXTI3_IRQHandler()` (`Preemption = 0`) gọi `HAL_Delay()` khiến `SysTick` (`Preemption = 15`) bị chặn ở trạng thái Pending.*

</div>

> [!WARNING] **Quy tắc thiết kế ISR chuẩn:**
> Ngay cả khi có thể nâng ưu tiên `SysTick` cao hơn `EXTI3` (ví dụ trong thí nghiệm phân tích lỗi `Q6.5`: gọi `HAL_SYSTICK_Config()` trước rồi mới gọi `HAL_NVIC_SetPriority(SysTick_IRQn, 0U, 0U)` để tránh bị `SysTick_Config()` ghi đè về `15`), **tuyệt đối không xem việc nâng ưu tiên SysTick là cách giải quyết chuẩn để gọi `HAL_Delay()` trong ISR**. Thiết kế đúng là luôn đưa toàn bộ công việc cần chờ thời gian ra khỏi ISR về `main()`.

### 6.3.5 Kiểm chứng thanh ghi bằng Debugger

Đặt breakpoint ngay sau `MX_GPIO_Init()` trên **Keil MDK (*System Viewer*)** hoặc **STM32CubeIDE (*SFRs*)** cho cấu hình `PE3 → EXTI3` (Falling Edge, nhóm ưu tiên 4, `Preemption = 1`) và đối chiếu đủ 8 thông số tại Bảng 6.14:

| Thanh ghi | Giá trị mong đợi | Ý nghĩa kiểm chứng |
| :--- | :-: | :--- |
| `RCC->APB2ENR` | Bit 14 (`SYSCFGEN`) = `1` | Đã cấp clock cho khối SYSCFG |
| `SYSCFG->EXTICR[0]` | Trường `[15:12]` = `0x4` (`0x0000 4000`) | Ánh xạ Port E vào đường `EXTI3` |
| `EXTI->FTSR` | Bit 3 = `1` | Bật phát hiện sườn xuống trên `EXTI3` |
| `EXTI->RTSR` | Bit 3 = `0` | Không bật phát hiện sườn lên |
| `EXTI->IMR` | Bit 3 = `1` | Mở mặt nạ nhánh ngắt `EXTI3` |
| `NVIC->ISER[0]` | Bit 9 = `1` (`0x0000 0200`) | Đã Enable kênh `EXTI3_IRQn = 9` |
| `NVIC->IP[9]` | `0x10` | Mức ưu tiên logic `1` dịch lên 4 bit cao `[7:4]` |
| `SCB->AIRCR` | `PRIGROUP [10:8]` = `0x3` | Đang dùng `NVIC_PRIORITYGROUP_4` |

*Bảng 6.14 – Bảng kiểm chứng 8 thanh ghi cấu hình HAL EXTI/NVIC trên Debugger cho chân `PE3`.*

> [!TIP] **Thao tác kiểm tra trực quan (1 phút trên CubeMX + Debugger):**
> Đổi cấu hình `PE3` từ *Falling edge* sang *Rising edge*, sinh lại mã và chạy Debug dừng sau `MX_GPIO_Init()`. Quan sát `EXTI->FTSR` bit 3 chuyển về `0` và `EXTI->RTSR` bit 3 lên `1` để khẳng định trực tiếp ánh xạ giữa giao diện CubeMX và thanh ghi phần cứng.

---

## 6.4 Tra cứu API, Macro và chẩn đoán lỗi

### 6.4.1 Bảng tra cứu API và Macro HAL/CMSIS

Bảng 6.15 hệ thống hóa các API và Macro thường dùng theo đúng **3 nhóm chức năng** trong **STM32CubeF4 (v1.27.x / v1.28.x)** (`stm32f4xx_hal_gpio.h`, `stm32f4xx_hal_cortex.h`, `stm32f4xx_hal_rcc.h`):

| Nhóm | Hàm API / Macro HAL | Khối (EXTI / NVIC) | Tương đương thanh ghi & Lưu ý kỹ thuật |
| :---: | :--- | :-: | :--- |
| **A – GPIO & EXTI** | `HAL_GPIO_Init(GPIOx, &init)` | **EXTI ①, ②, ④, ⑥** | Cấu hình chân, bật `SYSCFGEN`, ghi `EXTICR`, `RTSR/FTSR`, `IMR/EMR`; **chưa** bật NVIC |
| **A – GPIO & EXTI** | `HAL_GPIO_DeInit(GPIOx, pin)` | **EXTI ①, ②, ④, ⑥** | Đưa chân về mặc định và xóa cấu hình EXTI tương ứng |
| **A – GPIO & EXTI** | `__HAL_RCC_SYSCFG_CLK_ENABLE()` | **EXTI ①** | Bật bit `SYSCFGEN` trong `RCC->APB2ENR` |
| **B – Xử lý EXTI** | `HAL_GPIO_EXTI_IRQHandler(pin)` | **EXTI ⑤** | Kiểm tra `EXTI->PR`, xóa cờ W1C (`EXTI->PR = pin`) và gọi Callback |
| **B – Xử lý EXTI** | `HAL_GPIO_EXTI_Callback(pin)` | **EXTI ⑤** | Hàm `__weak` người dùng ghi đè; phân luồng theo `GPIO_Pin`, giữ cực ngắn |
| **B – Xử lý EXTI** | `__HAL_GPIO_EXTI_GET_IT(line)` | **EXTI ⑤** | `(EXTI->PR & (line))` — kiểm tra cờ Pending |
| **B – Xử lý EXTI** | `__HAL_GPIO_EXTI_CLEAR_IT(line)` | **EXTI ⑤** | `EXTI->PR = (line);` — xóa cờ W1C an toàn |
| **B – Xử lý EXTI** | `__HAL_GPIO_EXTI_GENERATE_SWIT(line)` | **EXTI ③** | Kích hoạt yêu cầu ngắt EXTI bằng phần mềm qua `EXTI->SWIER` |
| **C – Quản lý NVIC** | `HAL_NVIC_SetPriorityGrouping(grp)` | **NVIC ④** | Ghi `SCB->AIRCR[10:8]` (`NVIC_PRIORITYGROUP_0..4`); chỉ đặt 1 lần khi khởi tạo |
| **C – Quản lý NVIC** | `HAL_NVIC_SetPriority(irq, p, s)` | **NVIC ④** | Ghi 4 bit cao `[7:4]` vào `NVIC->IP[irq]`; số nhỏ = ưu tiên cao |
| **C – Quản lý NVIC** | `HAL_NVIC_EnableIRQ(irq)` / `DisableIRQ(irq)` | **NVIC ①** | Ghi `1` vào `NVIC->ISER` / `NVIC->ICER` |
| **C – Quản lý NVIC** | `HAL_NVIC_SetPendingIRQ(irq)` / `ClearPendingIRQ(irq)` | **NVIC ②** | Ghi `1` vào `NVIC->ISPR` / `NVIC->ICPR` |
| **C – Quản lý NVIC** | `HAL_NVIC_GetActive(irq)` | **NVIC ③** | Đọc trạng thái Active từ `NVIC->IABR` (chỉ đọc) |

*Bảng 6.15 – Bảng tra cứu chuẩn 3 nhóm API và Macro HAL cho SYSCFG, EXTI và NVIC (STM32CubeF4).*

### 6.4.2 Chẩn đoán lỗi NVIC và EXTI

Bảng 6.16 tổng hợp **13 lỗi thực tế** hay gặp nhất khi lập trình ngắt ngoài và hướng khoanh vùng nhanh trên Debugger:

| STT | Hiện tượng quan sát | Nguyên nhân khả dĩ | Cách kiểm tra trên Debugger và khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | **Treo cứng (Deadlock) khi gọi `HAL_Delay()` trong ISR** | EXTI có ưu tiên cao hơn hoặc bằng SysTick (`15`) nên `uwTick` đứng yên | Xem `uwTick` không tăng; chuyển logic chờ ra `main()`, không gọi `HAL_Delay()` trong ISR |
| 2 | **Nhấn nút không có phản hồi nào** | Đã cấu hình EXTI nhưng quên `HAL_NVIC_EnableIRQ()` | Kiểm tra `NVIC->ISER` trên SFR View; gọi đủ `SetPriority` và `EnableIRQ` |
| 3 | **Hai nút cùng số chân khác cổng (`PA3`, `PE3`) không chạy chung** | Mỗi đường `EXTIx` chỉ ánh xạ tối đa **1 cổng** tại một thời điểm | Đổi sang các chân có số thứ tự khác nhau (`PA0`, `PE3`, `PE4` trên Kit F4VE) |
| 4 | **CPU kẹt liên tục trong ISR, không về `main()`** | Bare-metal quên xóa cờ `EXTI->PR` | Thêm lệnh W1C `EXTI->PR = (1UL << x);` hoặc gọi `HAL_GPIO_EXTI_IRQHandler()` |
| 5 | **Xóa mất ngắt của đường EXTI khác đang chờ** | Dùng `EXTI->PR \|= (1UL << x);` trên thanh ghi W1C | Sửa thành phép gán trực tiếp `EXTI->PR = (1UL << x);` |
| 6 | **Nhấn 1 lần nhưng biến đếm tăng nhiều lần** | Dội tiếp điểm cơ khí (`5–20 ms`) tạo nhiều sườn liên tiếp | Chuyển sang cơ chế xác nhận trạng thái ổn định `20 ms` trong `main()` (Mục 6.3.3) |
| 7 | **Ghi `SYSCFG->EXTICR` nhưng đọc lại bằng `0`** | Quên bật clock `RCC->APB2ENR` (`SYSCFGEN`) trước khi ghi | Bật `SYSCFGEN` trước rồi mới cấu hình `EXTICR` |
| 8 | **Thứ tự chen ngang bị đảo ngược dự kiến** | Nhầm quy ước ưu tiên ARM hoặc `SysTick_Config()` ghi đè lại ưu tiên `15` | Nhớ: **số nhỏ = ưu tiên cao**; đặt ưu tiên sau `HAL_SYSTICK_Config()` |
| 9 | **Breakpoint trong ISR không dừng, nhấn Pause thấy kẹt tại `Default_Handler`** | Viết sai tên hàm ISR nên Bảng Vector trỏ tới bản yếu `Default_Handler` trong tệp Startup *(tùy cấu trúc startup file của dự án)* | Đối chiếu đúng chính tả tên hàm ISR với tệp `startup_stm32f407xx.s` và Bảng 6.3 |
| 10 | **Vào được `EXTI*_IRQHandler()` nhưng Callback không chạy** | Không gọi `HAL_GPIO_EXTI_IRQHandler(pin)`, sai mã `GPIO_Pin`, hoặc cờ `PR` chưa hợp lệ | Đặt breakpoint bước vào `HAL_GPIO_EXTI_IRQHandler()` và đối chiếu bit `EXTI->PR` |
| 11 | **Một sự kiện làm nhiều module cùng phản ứng bất thường** | Trùng số đường EXTI hoặc nhiều tệp cùng can thiệp chung một vector | Kiểm tra `SYSCFG->EXTICR` và bảo đảm quy tắc 1 nơi sở hữu duy nhất mỗi vector |
| 12 | **Nhấn nút lần đầu ngay sau bật nguồn không có tác dụng** | Biến dấu thời gian debounce khởi tạo bằng `0` nên `(now - 0) < 20` trong `20 ms` đầu | Dùng thêm cờ `s_has_confirmed` như Mục 6.3.3 để không bỏ qua lần nhấn đầu |
| 13 | **Mất bớt sự kiện khi nhấn nút nhanh liên tiếp** | Dùng cờ 1 bit (`Event Flag`) làm nhiều sự kiện bị gộp thành một trước khi `main()` xử lý | Chuyển sang **Event Counter** hoặc **Event Queue** kèm đọc/xóa an toàn bằng `PRIMASK` |

*Bảng 6.16 – Danh mục chẩn đoán 13 lỗi thường gặp khi lập trình NVIC và EXTI.*

---

## 6.5 Mô hình xử lý ngắt và ứng dụng

### 6.5.1 Các mô hình xử lý ngắt

Bảng 6.17 tổng hợp bốn mô hình tổ chức kiến trúc phần mềm cho hệ thống dùng ngắt (từ cơ bản đến mở rộng hướng RTOS), và Bảng 6.18 đối chiếu bốn kỹ thuật chống dội thường gặp:

| Mô hình kiến trúc | Thành phần thực hiện | Đánh giá & Khuyến nghị áp dụng |
| :--- | :--- | :--- |
| **1. Xử lý trực tiếp trong ISR** | ISR thực hiện cả phát hiện lẫn xử lý đầu ra | Chỉ dùng minh họa công việc cực ngắn; không dùng `HAL_Delay()`, khó mở rộng |
| **2. ISR đặt cờ + `main()` xử lý** | ISR ghi nhận sự kiện ngắn gọn; `main()` xử lý logic | **Mô hình cơ bản chuẩn** cho lập trình Bare-metal/CMSIS |
| **3. HAL Callback + Tầng Event** | HAL xử lý hạ tầng W1C; Callback đẩy sự kiện về ứng dụng | **Mô hình khuyến nghị** cho dự án dùng STM32Cube HAL |
| **4. `ISR → Event Queue → Scheduler`** *(Mở rộng)* | EXTI, Timer, UART cùng đẩy sự kiện vào hàng đợi; vòng lặp chính lấy ra tuần tự | Dành cho hệ thống nhiều nguồn sự kiện; cầu nối tư duy sang RTOS |

*Bảng 6.17 – Bốn mô hình tổ chức kiến trúc phần mềm xử lý ngắt.*

| Kỹ thuật chống dội | Nguyên lý thực hiện | Ưu điểm | Hạn chế & Phạm vi khuyến nghị |
| :--- | :--- | :--- | :--- |
| **1. Delay chặn (`HAL_Delay`)** | Chờ cứng `20 ms` rồi đọc lại chân | Dễ hiểu bước đầu | **Cấm dùng trong ISR**; khóa CPU trong `main()` |
| **2. Chặn thời gian (`HAL_GetTick`)** | Bỏ qua ngắt nếu `(now - last_t) < 20 ms` | Rất gọn, đáp ứng tức thời | Chưa xác nhận mức ổn định; dễ lỗi `20 ms` đầu nếu khởi tạo `last_t = 0` |
| **3. EXTI + xác nhận ổn định / FSM** | EXTI ghi nhận ứng viên; `main()` đợi `20 ms` rồi đọc lại mức GPIO (hoặc quét FSM định kỳ) | Xác nhận trạng thái ổn định thực sự, chống nhiễu xung gai tốt | **Khuyến nghị cho ứng dụng thực tế** |
| **4. Mạch lọc phần cứng RC** | Tụ `100 nF` + trở kéo + Schmitt Trigger nội | Giảm xung dội ngay từ phần cứng | Tăng linh kiện PCB; hiệu quả nhất khi kết hợp cùng lọc phần mềm |

*Bảng 6.18 – So sánh bốn kỹ thuật chống dội nút nhấn trong hệ thống dùng ngắt ngoài EXTI.*

### 6.5.2 Thiết kế `Event Flag` và `Event Counter`

Khi thiết kế cấu trúc trao đổi dữ liệu giữa ISR và `main()`, cần phân biệt rõ hai nhóm trường dữ liệu:
- **Các biến chia sẻ giữa ISR và `main()`** (như `inc_count`, `rst_flag`, `mode_flag`): bắt buộc khai báo **`volatile`** và đọc/xóa trong đoạn Critical Section `PRIMASK`.
- **Các biến trạng thái ứng dụng chỉ cập nhật trong `main()`** (như `counter`, `mode`): không cần khai báo `volatile` (trừ khi có ISR khác cũng đọc chúng).

Ngoài ra, khi nhiều sự kiện xảy ra đồng thời trong cùng một chu kỳ vòng lặp (ví dụ vừa có `EV_INC` vừa có `EV_RESET`), chương trình **phải quy định rõ thứ tự ưu tiên sự kiện** (ví dụ ưu tiên `EV_RESET` trước `EV_MODE` và `EV_INC`) để hành vi ứng dụng luôn xác định.

### 6.5.3 Xây dựng ứng dụng bộ đếm sự kiện bằng ngắt ngoài

Vận dụng đồng thời kiến thức Chương 3 (module `.h/.c`), Chương 4 (GPIO Kit F4VE), Chương 5 (`HAL_GetTick()` Non-Blocking) và Chương 6 (EXTI/NVIC), ta xây dựng ứng dụng **Bộ đếm sự kiện điều khiển bằng 3 nút nhấn có sẵn trên Kit F4VE** (không dùng màn hình LCD hay LED 7 thanh để giữ đúng phạm vi học phần cơ sở; giá trị bộ đếm quan sát trực tiếp trên *Watch Window* của Debugger hoặc mở rộng gửi UART ở Chương 11):

- **`WK_UP` (`PA0`, Active-High, Rising, `EXTI0`):** Phát sự kiện `EV_INC` (tăng bộ đếm theo bước của chế độ hiện tại, dùng **Event Counter** để không mất xung khi nhấn nhanh).
- **`K1` (`PE3`, Active-Low, Falling, `EXTI3`):** Phát sự kiện `EV_RESET` (đặt bộ đếm về `0`, ưu tiên xử lý cao nhất).
- **`K0` (`PE4`, Active-Low, Falling, `EXTI4`):** Phát sự kiện `EV_MODE` (chuyển chế độ đếm `+1` hoặc `+10`).
- **`LED1` (`PA6`, Active-Low):** Đảo trạng thái báo mỗi khi nhận sự kiện tăng hợp lệ.
- **`LED2` (`PA7`, Active-Low):** Báo chế độ hiện tại (`Tắt` = bước `+1`, `Sáng` = bước `+10`).

Kiến trúc phân tách 3 tầng module và luồng xử lý hướng sự kiện được thể hiện trên Hình 6.17:

<div align="center">

![So sánh xử lý trực tiếp trong ISR với kiến trúc ISR Event main và sơ đồ ứng dụng bộ đếm sự kiện 3 nút nhấn trên Kit F4VE](../images/ch06/fig_06_isr_event_architecture.png)

*Hình 6.17 – Đối chiếu mô hình xử lý trực tiếp trong ISR với kiến trúc khuyến nghị `ISR → Event → main()` (trên) và luồng ứng dụng Bộ đếm sự kiện 3 nút nhấn trên Kit F4VE (dưới).*

</div>

Cấu trúc thư mục module đề xuất giúp tách biệt phần cứng, tầng sự kiện và logic ứng dụng:

```text
Application/
    main.c          /* Khởi tạo hệ thống và gọi lặp vòng xử lý ứng dụng */
    app.h, app.c    /* Logic bộ đếm sự kiện, quy tắc ưu tiên RESET -> MODE -> INC */
Drivers/
    button.h, .c    /* Callback EXTI + xác nhận ổn định 20 ms cho WK_UP, K1, K0 */
    led.h, led.c    /* Điều khiển LED1 (PA6), LED2 (PA7) theo cực tính Active-Low */
Middleware/
    event.h, .c     /* Quản lý Event Counter & Event Flag với Critical Section PRIMASK */
```

Đoạn mã minh họa cốt lõi cho tầng `event.c` và `app.c` (khi `button.c` đã xác nhận ổn định `20 ms` rồi gọi `Event_Post*()`):

```c
/* ==================== Trích Middleware/event.c ==================== */
typedef struct {
    volatile uint32_t inc_count;             /* Event Counter: không mất lần nhấn khi bấm nhanh */
    volatile uint8_t  rst_flag;              /* Event Flag: yêu cầu đặt lại bộ đếm */
    volatile uint8_t  mode_flag;             /* Event Flag: yêu cầu đổi chế độ bước đếm */
} AppEvents_t;

static AppEvents_t s_ev = {0};

void Event_PostInc(void)   { s_ev.inc_count++;  }
void Event_PostReset(void) { s_ev.rst_flag  = 1U; }
void Event_PostMode(void)  { s_ev.mode_flag = 1U; }

/* Đọc và xóa đồng thời toàn bộ sự kiện trong Critical Section ngắn */
void Event_TakeSnapshot(uint32_t *inc_out, uint8_t *rst_out, uint8_t *mode_out) {
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    *inc_out       = s_ev.inc_count;
    *rst_out       = s_ev.rst_flag;
    *mode_out      = s_ev.mode_flag;
    s_ev.inc_count = 0U;
    s_ev.rst_flag  = 0U;
    s_ev.mode_flag = 0U;
    __set_PRIMASK(primask);
}

/* ==================== Trích Application/app.c ==================== */
typedef struct {
    uint32_t counter;                        /* Chỉ sửa trong main() -> không cần volatile */
    uint8_t  step_mode;                      /* 0: bước +1 (LED2 tắt), 1: bước +10 (LED2 sáng) */
} AppState_t;

static AppState_t g_app_state = {0U, 0U};    /* Thêm g_app_state vào Watch Window để quan sát */

void App_Process(void) {
    uint32_t inc_n = 0U;
    uint8_t  rst   = 0U;
    uint8_t  mode  = 0U;

    Event_TakeSnapshot(&inc_n, &rst, &mode);

    /* Quy định rõ thứ tự ưu tiên sự kiện: 1. RESET -> 2. MODE -> 3. INC */
    if (rst != 0U) {
        g_app_state.counter = 0U;
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);   /* Tắt LED1 báo vừa reset */
        return;
    }

    if (mode != 0U) {
        g_app_state.step_mode ^= 1U;
        /* LED2 (PA7 Active-Low): sáng khi step_mode = 1 (+10), tắt khi step_mode = 0 (+1) */
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7,
                          (g_app_state.step_mode != 0U) ? GPIO_PIN_RESET : GPIO_PIN_SET);
    }

    if (inc_n > 0U) {
        uint32_t step = (g_app_state.step_mode != 0U) ? 10U : 1U;
        g_app_state.counter += inc_n * step;
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);                /* Đảo LED1 báo có sự kiện tăng */
    }
}
```

### 6.5.4 Kiểm chứng và đánh giá hoạt động ứng dụng

Sinh viên kiểm chứng ứng dụng trên Kit F4VE và Debugger theo 4 kịch bản:
1. **Kiểm tra chống dội:** Nhấn dứt khoát `WK_UP` 10 lần liên tiếp, kiểm tra `g_app_state.counter` trong *Watch / Live Expressions* tăng đúng `10` đơn vị (chế độ `+1`) hoặc `100` đơn vị (chế độ `+10`).
2. **Kiểm tra đổi chế độ và LED2:** Nhấn `K0` (`PE4`), xác nhận `g_app_state.step_mode` đảo giữa `0` và `1` đồng thời `LED2` (`PA7`) đổi trạng thái tương ứng.
3. **Kiểm tra ưu tiên `RESET`:** Nhấn `K1` (`PE3`), xác nhận `g_app_state.counter` về `0` và `LED1` tắt ngay lập tức.
4. **Kiểm tra bảo toàn sự kiện:** Tạm chèn một tác vụ giả lập bận `100 ms` trong `main()` rồi nhấn `WK_UP` 3 lần; so sánh kết quả khi dùng `Event Counter` (`inc_count`) với khi thay bằng `Event Flag` 1 bit để chứng minh trực tiếp hiện tượng gộp sự kiện.

---

## 6.6 Tổng kết, câu hỏi và bài tập

### 6.6.1 Tổng kết kiến thức

1. **Cơ chế ngoại lệ Cortex-M4:** Phân biệt rõ Reset, System Exception và External Interrupt; địa chỉ vector tại `0x40 + 4 × IRQn` (`IRQn ≥ 0`); độ trễ `12` chu kỳ (Entry) và `6` chu kỳ (Tail-Chaining) là giá trị lý tưởng của ARM; khung ngữ cảnh cơ bản 8 từ (`32 byte`) nằm trên `MSP` hay `PSP` tùy mã `EXC_RETURN` trong `LR`.
2. **NVIC và hai lớp trạng thái Pending:** NVIC quản lý `Enable`, `Pending`, `Active`, `Priority` (`0..15`, số nhỏ = ưu tiên cao) và `Arbiter`. Một kênh có thể vừa `Active` vừa `Pending` mới; đặc biệt, **`EXTI->PR` (khối EXTI) và `NVIC->ISPR` / `IABR` (khối NVIC) là các cờ riêng ở hai khối phần cứng khác nhau**.
3. **EXTI 6 khối và ranh giới Interrupt/Event:** Tín hiệu đi qua `① SYSCFG → ② RTSR/FTSR → ③ OR/SWIER → ④ IMR → ⑤ PR (W1C) → NVIC`. Phân biệt nhánh **Interrupt Request (`IMR` → dựng `PR` → gọi ISR)** với nhánh **Event Request (`EMR` → tạo xung `WFE`, không dựng `PR`)**. Luôn xóa `PR` bằng `EXTI->PR = mask;` (không dùng `|=`).
4. **Tổ chức chương trình hướng sự kiện:** Hoàn tất cấu hình ngoại vi trước khi mở NVIC; giữ ISR cực ngắn; bảo vệ thao tác đọc–xóa biến chia sẻ bằng `PRIMASK`; chống dội theo cơ chế xác nhận ổn định trong `main()` và tổ chức theo mô hình **`ISR → Event → main()`**.

Bảng 6.19 phân định rõ phạm vi **bắt buộc** và **mở rộng** của Chương 6 để tránh quá tải trong học phần cơ sở:

| Nhóm kiến thức | Mức độ yêu cầu | Vai trò trong lộ trình |
| :--- | :-: | :--- |
| Polling vs Interrupt, Exception vs IRQ, Vector Table, nguyên lý Hardware Stacking | **Bắt buộc** | Hiểu bản chất CPU chuyển luồng thực thi |
| NVIC `Enable/Pending/Active`, phân biệt `EXTI->PR` và `NVIC->ISPR/IABR`, Priority & Grouping | **Bắt buộc** | Cấu hình đúng và kiểm chứng trên Debugger |
| `SYSCFG EXTICR`, `RTSR/FTSR/IMR/PR (W1C)`, nhận biết vector gộp, `Event Flag`, chống dội cơ bản | **Bắt buộc** | Tự viết và gỡ lỗi được ngắt ngoài trên Kit F4VE |
| `PRIMASK` Critical Section, `SWIER` (hỗ trợ Debug) | **Giới thiệu / Biết chức năng** | Bảo vệ dữ liệu chia sẻ và thử nghiệm Debugger |
| `Tail-Chaining`, `Late Arrival`, `EXTI EMR & WFE`, `Event Counter/Queue`, thư viện `my_exti` đầy đủ, RTOS | **Mở rộng / Nâng cao** | Nâng cao tư duy kiến trúc cho bài tập phân loại và học phần sau |

*Bảng 6.19 – Phân tầng kiến thức bắt buộc và mở rộng trong Chương 6.*

> [!NOTE] **Tiêu chí hoàn thành Chương 6:**
> Sinh viên đạt chuẩn khi giải thích được đường đi tín hiệu từ chân GPIO đến CPU, phân biệt được `EXTI->PR` với `NVIC->ISPR`/`IABR`, tự cấu hình được EXTI/NVIC bằng cả thanh ghi/CMSIS lẫn HAL, phân tích được Deadlock ưu tiên ngắt, thiết kế được chương trình theo mô hình `ISR → Event → main()` và sử dụng Debugger kiểm chứng lỗi cấu hình.

#### Định hướng chuyển tiếp sang Chương 7 – Bộ định thời Timer ngoại vi

| Tiêu chí | Chương 6 – NVIC và EXTI | Chương 7 – Timer ngoại vi (`TIMx`) |
| :--- | :--- | :--- |
| **Nguồn phát sinh sự kiện** | Chân GPIO và nguồn nội bộ EXTI | Bộ đếm phần cứng `CNT` và các sự kiện Timer |
| **Cơ chế phát hiện** | Sườn lên / sườn xuống điện áp | Tràn bộ đếm (`Update`), So sánh (`Compare`), Bắt sự kiện (`Capture`) |
| **Bộ quản lý ngắt & ISR** | NVIC → `EXTI*_IRQHandler()` | NVIC → `TIMx_IRQHandler()` |
| **Kiến thức kế thừa trực tiếp** | `ISR`, `Pending`, `Priority`, `Callback` | Tổ chức ISR ngắn, `Event Flag/Counter`, xử lý Non-Blocking trong `main()` |

*Bảng 6.20 – Liên kết mạch kiến thức từ Chương 6 (sự kiện ngoài EXTI) sang Chương 7 (sự kiện thời gian từ Timer).*

> [!TIP] **Câu hỏi dẫn nhập sang Chương 7:**
> *Nếu Chương 6 sử dụng biến đổi điện áp tại chân GPIO để phát sinh ngắt bất đồng bộ, vậy làm thế nào để vi điều khiển tự phát sinh ngắt chính xác theo chu kỳ thời gian tùy ý (hoặc đếm xung, đo tần số, phát xung PWM) mà không cần người dùng nhấn nút và không phụ thuộc bộ đếm 24-bit hạn chế của SysTick?* — Chương 7 về **Timer ngoại vi** sẽ trả lời trọn vẹn câu hỏi này.

### 6.6.2 Câu hỏi lý thuyết và tính toán

1. **Câu 1 (Tính toán NVIC):** Với `NVIC_PRIORITYGROUP_2`, nếu đặt `Preemption = 1, Sub = 3`, giá trị hex ghi vào `NVIC->IP[IRQn]` là bao nhiêu? Kênh `EXTI15_10_IRQn` (`IRQn = 40`) nằm ở thanh ghi `ISER` nào và bit thứ mấy?
2. **Câu 2 (Tính toán SYSCFG):** Để nối chân `PE4` (`K0` Kit F4VE) vào `EXTI4`, cần ghi giá trị nào vào `SYSCFG->EXTICR[?]` và trường bit nào? Phải bật bit clock nào trong `RCC` trước đó?
3. **Câu 3 (Quy tắc W1C & thứ tự `IMR`/`PR`):** Giả sử `EXTI->PR = 0x0000 0028` (bit 3 và bit 5 cùng bằng `1`). So sánh kết quả sau khi chạy `EXTI->PR = (1UL << 3);` với `EXTI->PR |= (1UL << 3);`. Theo RM0090 Rev 21 Figure 41, cổng `AND(IMR)` nằm trước hay sau `PR`?
4. **Câu 4 (Phân biệt `IMR`/`EMR` và `SWIER`):** So sánh sự khác nhau giữa việc bật `IMR` và bật `EMR` khi có cạnh hợp lệ trên chân GPIO. Ghi `EXTI->SWIER = (1UL << 3);` có tạo ra điện áp thay đổi trên chân `PE3` không?
5. **Câu 5 (Vector gộp & sai tên ISR):** Tại sao `EXTI5` đến `EXTI9` dùng chung `EXTI9_5_IRQHandler()`? Trong hàm xử lý vector gộp, tại sao nên kiểm tra đồng thời `EXTI->PR` và `EXTI->IMR` cho từng bit? Điều gì xảy ra nếu viết sai chính tả tên hàm ISR?
6. **Câu 6 (Deadlock & thứ tự SysTick):** Đặt `EXTI3` ở `Preemption = 0`, giữ `SysTick` ở `15` rồi gọi `HAL_Delay(20)` trong Callback sẽ gây hiện tượng gì? Nếu gọi `HAL_NVIC_SetPriority(SysTick_IRQn, 0, 0)` rồi sau đó mới gọi `SysTick_Config(...)` thì ưu tiên thực tế của SysTick là bao nhiêu?
7. **Câu 7 (Phân biệt trạng thái Pending – Active):** Khi nhấn nút `K1` tạo yêu cầu `EXTI3`, hãy giải thích sự khác nhau giữa `EXTI->PR` (bit 3), `NVIC->ISPR[0]` (bit 9) và `NVIC->IABR[0]` (bit 9) tại 4 thời điểm: mới nhấn nút, vừa vào đầu ISR, sau lệnh xóa `PR` và sau khi thoát ISR.
8. **Câu 8 (Phân tích toàn bộ đường đi tín hiệu):** Trình bày đầy đủ chuỗi hoạt động phần cứng qua 7 lớp (Bảng 6.9) từ lúc điện áp chân `PE3` chuyển từ `3,3 V` xuống `0 V` cho đến khi CPU thực thi lệnh đầu tiên của `EXTI3_IRQHandler()`.
9. **Câu 9 (Thiết kế ISR an toàn):** Tại sao không nên gọi `HAL_Delay()` hoặc thực hiện xử lý dài trong ISR? Trình bày cách chuyển công việc sang `main()` và giải thích vì sao cần đoạn Critical Section `PRIMASK` khi đọc–xóa biến chia sẻ.
10. **Câu 10 (Phân tích sự kiện bị mất):** Một chương trình dùng một biến cờ `volatile uint8_t` để ghi nhận sự kiện nút nhấn. Nếu người dùng nhấn nút 3 lần trước khi `main()` xử lý, điều gì xảy ra? Khi nào phải chuyển sang `Event Counter` hoặc `Event Queue`?

> [!TIP] **Gợi ý đối chiếu nhanh (dùng khi tự học và chuẩn bị vấn đáp):**
> 1. `(1 << 2) | 3 = 0b0111` dịch trái 4 bit → `0x70`. Với `IRQn = 40`: `40 / 32 = 1`, `40 % 32 = 8` → bit `8` của `NVIC->ISER[1]`.
> 2. `4 / 4 = 1`, `(4 % 4) * 4 = 0` → `SYSCFG->EXTICR[1]`, bit `[3:0] = 0x4` (Port E). Phải bật `RCC->APB2ENR` bit `14` (`SYSCFGEN`) trước.
> 3. Gán trực tiếp `EXTI->PR = (1UL << 3)` chỉ xóa bit 3 (bit 5 giữ nguyên `1` → `0x20`); còn `|=` ghi lại cả bit 5 nên xóa oan cờ bit 5 (`0x00`). Cổng `AND(IMR)` nằm **trước** `EXTI_PR`.
> 4. `IMR` mở nhánh Interrupt (đặt cờ `PR` và gửi IRQ tới NVIC); `EMR` mở nhánh Event (tạo xung đánh thức `WFE`, không đặt `PR`, không gọi ISR). `SWIER` chỉ kích yêu cầu nội bộ qua cổng OR của EXTI, không đổi điện áp chân vật lý `PE3`.
> 5. Để tiết kiệm số kênh vector NVIC, STM32 gộp các đường `5..9` và `10..15`; kiểm tra đồng thời `PR` và `IMR` giúp xác định đúng đường nào đang phát ngắt hợp lệ. Sai tên ISR làm Vector Table trỏ vào `Default_Handler` (tùy tệp startup).
> 6. Hệ thống bị Deadlock (treo vĩnh viễn) vì `uwTick` ngừng tăng. Gọi `SysTick_Config()` sau sẽ ghi đè ưu tiên SysTick về lại **`15`**.
> 7. Mới nhấn: `(PR=1, ISPR=1, IABR=0)`; vừa vào ISR: `(PR=1, ISPR=0, IABR=1)`; sau lệnh W1C: `(PR=0, ISPR=0, IABR=1)`; sau thoát ISR: `(PR=0, ISPR=0, IABR=0)`.
> 8. `GPIO (PE3: 3,3 V → 0 V)` → `SYSCFG (EXTICR[0][15:12]=0x4)` → `FTSR[3]` bắt sườn xuống → `OR` → `AND(IMR[3])` → chốt `PR[3]=1` → `NVIC` đặt `ISPR[0][9]`, xét `ISER` & `IP[9]` → `Cortex-M4` Stacking 8 thanh ghi, tra Vector `0x64` (`EXTI3_IRQHandler`) và chuyển sang Handler Mode.
> 9. ISR dài làm trễ ngắt khác và gọi `HAL_Delay()` dễ gây Deadlock. Chuyển xử lý sang `main()` qua biến `volatile` và đọc–xóa trong `PRIMASK` để tránh mất sự kiện nếu ISR xen giữa hai thao tác đọc và xóa.
> 10. Cờ 1 bit gộp 3 lần nhấn thành 1 lần xử lý (`2` sự kiện bị mất). Cần `Event Counter` khi cần đếm đủ số lần, và `Event Queue` khi có nhiều loại sự kiện cần giữ đúng thứ tự.

### 6.6.3 Bài tập Debugger

1. Hoàn thành đầy đủ 5 bài khảo sát **`Q6.1–Q6.5`** tại Bảng 6.10 (Mục 6.2.4), nộp kèm **bảng ghi giá trị thanh ghi và giải thích** (không chỉ nộp ảnh chụp màn hình).
2. Thực hiện bài kiểm tra đổi cạnh kích hoạt `PE3` (Falling ↔ Rising) ở Mục 6.3.5 và ghi nhận sự thay đổi giữa `EXTI->FTSR` và `EXTI->RTSR`.
3. Thực hiện thí nghiệm so sánh `Event Flag` và `Event Counter` ở Mục 6.5.4 bằng cách đặt điểm dừng/tác vụ bận ngắn trong `main()` rồi nhấn `WK_UP` 3 lần, quan sát biến trên *Watch Window* để chứng minh hiện tượng gộp sự kiện.

### 6.6.4 Bài tập lập trình phân tầng

#### Bài tập xuyên suốt 5 bước: Lý do chuyển từ Polling sang Interrupt
Để thấy rõ sự tiến hóa kiến trúc qua các Chương 04 → 05 → 06 (không học Polling và Interrupt như hai nội dung rời rạc), sinh viên thực hiện chuỗi 5 bước trên cùng nút nhấn `K0` (`PE4`) và `LED1` (`PA6`):
1. **Bước 1 (Kế thừa Chương 04 – Polling):** Đọc `PE4` trong vòng lặp `while(1)` kèm tác vụ giả lập bận `200 ms`; quan sát hiện tượng **bỏ sót lần nhấn nhanh**.
2. **Bước 2 (Chuyển sang EXTI – Chương 06):** Cấu hình `PE4 → EXTI4` (Falling Edge), bật NVIC để CPU phản ứng ngay khi có sườn xuống.
3. **Bước 3 (Tách ISR ghi nhận sự kiện):** Sửa `EXTI4_IRQHandler()` chỉ xóa cờ `EXTI->PR` (W1C) và cập nhật biến `volatile` (`g_k0_event = 1U;`), tuyệt đối không xử lý dài trong ISR.
4. **Bước 4 (Xử lý sự kiện trong `main()`):** Vòng lặp chính kiểm tra `g_k0_event`, xóa cờ an toàn và đảo trạng thái `LED1`.
5. **Bước 5 (Kết hợp SysTick – Chương 05):** Dùng `HAL_GetTick()` (hoặc `my_systick`) lọc chống dội `20 ms` không chặn ở tầng `main()` và đo thời gian đáp ứng trên Debugger.


1. **Mức 1 – Cơ bản *(Cấu hình ngắt ngoài bằng HAL)*:**
   - **Yêu cầu:** Dùng STM32CubeMX + HAL cấu hình đồng thời 3 nút trên Kit F4VE: `WK_UP` (`PA0` – Rising, Pull-down), `K1` (`PE3` – Falling, Pull-up), `K0` (`PE4` – Falling, Pull-up); bật NVIC đầy đủ; Callback chỉ ghi nhận ứng viên sự kiện; `main()` chống dội xác nhận ổn định `20 ms` và điều khiển `LED1` (`PA6`), `LED2` (`PA7`).
   - **Sản phẩm nộp:** Mã nguồn hoàn chỉnh, sơ đồ cấu hình CubeMX và bảng giải thích các thanh ghi chính (`EXTICR`, `RTSR/FTSR`, `IMR`, `ISER`, `IP`).
2. **Mức 2 – Vận dụng *(Đối chiếu Bare-metal và HAL)*:**
   - **Yêu cầu:** Triển khai cấu hình `PE3 → EXTI3` bằng cả Bare-metal (Mục 6.2.1) lẫn HAL; so sánh giá trị thanh ghi sau khi khởi tạo; hoàn thành `Q6.1–Q6.5`; chủ động tạo và phân tích 1 lỗi thực tế (quên bật NVIC hoặc sai ưu tiên gây Deadlock).
   - **Sản phẩm nộp:** Bảng đối chiếu thanh ghi giữa hai phương pháp, kết quả Debugger có giải thích và báo cáo phân tích lỗi.
3. **Mức 3 – Nâng cao *(Xây dựng thư viện EXTI mức CMSIS & Ứng dụng)*:**
   - **Yêu cầu:** Không dùng `HAL_GPIO_EXTI_*` hay `HAL_NVIC_*`, hoàn thiện thư viện `my_exti.h/.c` (Mục 6.2.3) có kiểm tra đầy đủ tham số, hỗ trợ `EXTI0–EXTI4` và mở rộng vector gộp `EXTI9_5`/`EXTI15_10`; kết hợp `my_systick.h/.c` (Chương 5) chống dội ở tầng ứng dụng để xây dựng bộ đếm sự kiện đa nút nhấn (`WK_UP`, `K1`, `K0`).
   - **Sản phẩm nộp:** Cặp tệp thư viện có kiểm tra lỗi, chương trình ứng dụng tách module và báo cáo kiểm chứng trên Debugger + Kit F4VE.

#### Rubric tiêu chí đánh giá bài thực hành Chương 6

| Tiêu chí đánh giá | Nội dung kiểm tra trọng tâm |
| :--- | :--- |
| **1. Hiểu kiến trúc phần cứng** | Giải thích rõ vai trò `GPIO`, `SYSCFG`, `EXTI`, `NVIC` và phân biệt `EXTI->PR` với `NVIC->ISPR/IABR` |
| **2. Cấu hình thanh ghi** | Đúng thứ tự 8 bước: ánh xạ cổng, dò sườn, xóa cờ W1C, mở mặt nạ và đặt ưu tiên |
| **3. Thiết kế ISR an toàn** | ISR cực ngắn, xóa cờ đúng chuẩn W1C, không gọi `HAL_Delay()` hay vòng chờ dài |
| **4. Xử lý sự kiện & chống dội** | Chuyển xử lý về `main()`, xác nhận ổn định và đọc–xóa biến chia sẻ an toàn với `PRIMASK` |
| **5. Năng lực Debugger *(Trọng số cao)*** | Tự quan sát và giải thích được `Pending`, `Active`, `Priority`, `Stack Frame` và khoanh vùng lỗi |
| **6. Tổ chức mã nguồn** | Biết tách module `.h/.c`, kiểm tra tham số đầu vào và chỉ định nghĩa mỗi vector ISR tại 1 nơi |

*Bảng 6.21 – Tiêu chí đánh giá bài thực hành và vấn đáp Chương 6.*

### 6.6.5 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 9 (SYSCFG – `EXTICR1..4`) & Chapter 12 (Interrupts and events – Table 62: Vector table, Figure 41: EXTI block diagram, Table 64: EXTI register map).
2. STMicroelectronics, *PM0214 Programming Manual: STM32 Cortex-M4 MCUs and MPUs programming manual*, Section 4.3 (NVIC) & Section 4.4 (SCB – `AIRCR`, `VTOR`, `ICSR`).
3. ARM Limited, *Cortex-M4 Devices Generic User Guide (ARM DUI 0553A)*, Section 2.3 (Exception model) & Section 4.2 (NVIC).
4. STMicroelectronics, *STM32CubeF4 MCU Package (v1.27.x / v1.28.x)* — `Drivers/STM32F4xx_HAL_Driver` (`stm32f4xx_hal_gpio.c/.h`, `stm32f4xx_hal_cortex.c/.h`) và `Drivers/CMSIS/Include/core_cm4.h`.
5. Sơ đồ nguyên lý phần cứng Kit STM32F407VET6 (F4VE): `LED1` (`PA6`), `LED2` (`PA7`) Active-Low; `WK_UP` (`PA0`) Active-High; `K0` (`PE4`), `K1` (`PE3`) Active-Low.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab 06A - Ngat ngoai EXTI va NVIC Bare-metal va HAL|Lab 06A: Ngắt ngoài EXTI và NVIC (Bare-metal và HAL)]]** để thực hành cấu hình `GPIO → SYSCFG → EXTI → NVIC`, khảo sát `Q6.1–Q6.5` và xây dựng hệ thống xử lý sự kiện nút nhấn trên Kit F4VE.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 05 - Bộ định thời System Tick Timer SysTick|← Chương 5: Bộ định thời System Tick Timer (SysTick)]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 07 - Bộ định thời Timers cơ bản và đa năng|Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_06 #nvic #exti #syscfg #event_driven #cmsis #hal_driver #debugger
