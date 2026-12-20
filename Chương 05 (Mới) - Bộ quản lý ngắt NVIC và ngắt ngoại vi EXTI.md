> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 04: Bộ định thời hệ thống SysTick](Chương%2004%20(Mới)%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 06: Bộ định thời Timers cơ bản và đa năng →](Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md)

---

# Chương 5: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này tạo bước chuyển từ tư duy định thời (Chương 4) sang tư duy **xử lý sự kiện bất đồng bộ** trên STM32F407. Trọng tâm của chương là hiểu trọn vẹn **đường đi của một yêu cầu ngắt** từ chân GPIO qua **SYSCFG**, **EXTI**, **NVIC** tới lõi **ARM Cortex-M4**, cấu hình đúng bằng **STM32CubeMX / HAL** (phương pháp triển khai chính), đối chiếu thanh ghi **CMSIS**, kiểm chứng trên **Keil Debugger** và tổ chức xử lý sự kiện an toàn theo mô hình **`ISR → Event → main()`** trên Kit F4VE. Các nội dung nâng cao (`Tail-Chaining`, `Late Arrival`, `FPU Lazy Stacking`, `Event Queue`, thư viện `my_exti` tổng quát) được tách riêng thành phần đọc thêm/mở rộng.

> [!NOTE] **Mục tiêu học tập (Phân theo 3 tầng)**
> - **1. Kiến thức phải hiểu *(Bắt buộc)*:**
>   - Phân biệt Polling với Interrupt; phân biệt Reset, System Exception và External Interrupt (`Exception #` vs `IRQn`).
>   - Hiểu nguyên lý hoạt động 5 khối của **NVIC** (`Enable`, `Pending`, `Active`, `Priority`, `Arbiter`), phân biệt cờ **`EXTI->PR`** với **`NVIC->ISPR`/`IABR`**, và hiểu Priority Grouping.
>   - Hiểu cấu trúc **SYSCFG + EXTI** 6 khối theo RM0090 Rev 21, quy tắc mỗi đường `EXTIx` chỉ chọn 1 cổng và cơ chế **Write-1-to-Clear (`W1C`)** của `EXTI->PR`.
> - **2. Kỹ năng phải thực hiện được *(Bắt buộc)*:**
>   - Cấu hình và lập trình ngắt ngoài bằng **STM32CubeMX + HAL** (`HAL_GPIO_EXTI_IRQHandler()`, `HAL_GPIO_EXTI_Callback()`), đối chiếu thanh ghi CMSIS theo quy trình 8 bước.
>   - Viết ISR cực ngắn, xóa cờ đúng chuẩn, bảo toàn biến chia sẻ và chuyển sự kiện về `main()` xử lý chống dội cơ bản, phòng tránh Deadlock với `SysTick`.
>   - Sử dụng Debugger kiểm chứng `EXTICR`, `FTSR/RTSR`, `IMR`, `PR`, `ISER`, `IP`.
> - **3. Nội dung mở rộng *(Giới thiệu / Tự học)*:**
>   - Vector Table & Hardware Stacking (`MSP`/`PSP`, `EXC_RETURN`), `PRIMASK` Critical Section, vector ngắt gộp (`EXTI9_5`, `EXTI15_10`), `EMR/WFE`, `Tail-Chaining`/`Late Arrival`, `FPU Lazy Stacking`, `Event Counter`/`Event Queue` và thư viện `my_exti.h/.c` tổng quát.

> [!NOTE] **Kiến thức tiên quyết và Phạm vi Buổi 07:**
> - **Kế thừa theo khung mới:** **Chương 02** (C nhúng, `volatile`, con trỏ), **Chương 03** (GPIO Kit F4VE: `LED1 = PA6`, `LED2 = PA7` Active-Low; `WK_UP = PA0` Active-High; `K0 = PE4`, `K1 = PE3` Active-Low), **Chương 04** (`SysTick`, `HAL_GetTick()`, tư duy Non-Blocking và lý do cấm gọi `HAL_Delay()` trong ISR).
> - **Chuẩn bị cho chương sau:** Nguyên tắc *ISR ghi nhận sự kiện → `main()` xử lý* và cấu hình NVIC được dùng trực tiếp cho ngắt Timer ở **Chương 06 (Timers)**.
> - **Liên kết thực hành:** Kiểm chứng qua **Lab5** (Ngắt ngoài EXTI và NVIC).

---

## 5.1 Kiến trúc hệ thống ngắt NVIC và khối ngắt ngoài EXTI

### 5.1.1 Khái niệm Polling, Interrupt, Exception và ISR

Xét bài toán trên **Kit F4VE**: `main()` đang điều khiển LED trong `while (1)` và cần phát hiện khi nhấn nút **`K1` (`PE3`)**:
- **Polling (Thăm dò):** CPU **chủ động** đọc lặp trạng thái chân `PE3`. Lưu ý: Polling không phải lúc nào cũng bỏ lỡ xung ngắn — khả năng bắt kịp phụ thuộc vào chu kỳ quét của vòng lặp, thời gian xử lý các tác vụ khác và việc ngoại vi có chốt trạng thái hay không.
- **Interrupt (Ngắt):** Là **cơ chế phần cứng thông báo sự kiện**. Khi có cạnh hợp lệ, phần cứng gửi yêu cầu; nếu được chấp nhận, CPU tạm dừng luồng chính để chạy **ISR (Interrupt Service Routine)** rồi quay lại đúng lệnh bị gián đoạn (**Hình 5.1**, **Hình 5.2**).

<div align="center">

![Luồng chuyển hướng thực thi từ chương trình chính sang hàm phục vụ ngắt ISR](images/ch05/fig_5_1_5_2_interrupt_flow.png) &nbsp;&nbsp; ![So sánh phương pháp thăm dò Polling và phương pháp sử dụng ngắt Interrupt](images/ch06/fig_06_2_polling_vs_interrupt.png)

*Hình 5.1 & Hình 5.2 – Luồng chuyển hướng thực thi sang ISR và so sánh bản chất Polling với Interrupt (Minh họa giáo trình STM32F4).*

</div>

| Tiêu chí | Thăm dò (Polling) | Ngắt (Interrupt) |
| :--- | :--- | :--- |
| **Bản chất** | CPU chủ động kiểm tra trạng thái lặp lại | Phần cứng ngoại vi chủ động thông báo sự kiện |
| **Độ đáp ứng** | Phụ thuộc chu kỳ lặp của `while (1)` | Phản ứng nhanh theo mức ưu tiên và độ trễ vào ISR |
| **Chi phí CPU** | Tốn thời gian kiểm tra lặp lại | Tốn chi phí lưu/phục hồi ngữ cảnh và thực thi ISR |
| **Hạn chế chính** | Dễ bỏ sót xung ngắn nếu vòng lặp chậm | Phát sinh bài toán ưu tiên, lồng ngắt và tranh chấp dữ liệu chia sẻ |

*Bảng 5.1 – So sánh Polling và Interrupt *(Interrupt không đồng nghĩa với "luôn nhanh hơn" hay "luôn tiết kiệm CPU hơn" nếu xảy ra bão ngắt hoặc ISR quá dài)*.*

#### Phân biệt `Exception`, `System Exception` và `External Interrupt`

Trên **ARM Cortex-M4**, mọi sự kiện ngắt quãng luồng lệnh bình thường gọi chung là **Exception**, có **Exception Number** là số thứ tự trong Bảng Vector (`1..255`). Trong chuẩn CMSIS, **IRQn** là quy ước đánh số kênh ngắt (`< 0` cho System Exception, `≥ 0` cho External Interrupt; riêng `Reset` không có `IRQn` theo cách đánh số kênh ngắt):

| `Exception #` | `IRQn` (CMSIS) | Tên hàm Vector / Ngoại lệ | Đặc điểm cốt lõi |
| :-: | :-: | :--- | :--- |
| `1` | `—` | `Reset_Handler` | Khởi động chip; không phải ISR thông thường |
| `2` | `-14` | `NMI_Handler` | Ngắt không che được (ví dụ sự cố CSS) |
| `3` | `-13` | `HardFault_Handler` | Lỗi nghiêm trọng (trực tiếp hoặc nâng cấp từ Fault khác) |
| `4, 5, 6` | `-12, -11, -10` | `MemManage`, `BusFault`, `UsageFault` | Các ngoại lệ lỗi bộ nhớ, bus và tập lệnh |
| `7–10` | `-9` .. `-6` | *Reserved* | Các vị trí dành riêng trong kiến trúc ARMv7E-M |
| `11` | `-5` | `SVC_Handler` | Gọi dịch vụ hệ thống (`SVCall`) |
| `12` | `-4` | `DebugMonitor` | Ngoại lệ hỗ trợ gỡ lỗi (`DebugMon_Handler`) |
| `13` | `-3` | *Reserved* | Vị trí dành riêng |
| `14, 15` | `-2, -1` | `PendSV_Handler`, `SysTick_Handler` | Chuyển ngữ cảnh RTOS & định thời lõi SysTick (Chương 4) |
| `16..97` | `0..81` | **External Interrupts** (`EXTI3`, `TIM2`,...) | 82 kênh ngắt ngoại vi STM32F407 do NVIC quản lý |

*Bảng 5.2 – Phân loại Reset, System Exception (gồm cả các vị trí `Reserved` và `DebugMonitor`) và External Interrupt.*

### 5.1.2 Vector Table và Hardware Stacking *(Mức giới thiệu)*

Sau Reset, lõi CPU lấy vector theo vùng nhớ được ánh xạ tại địa chỉ **`0x0000 0000`**; trong cấu hình chạy từ Flash thông thường trên STM32F407, mã khởi tạo hệ thống (`SystemInit()`) có thể thiết lập `SCB->VTOR = 0x0800 0000` *(không coi `0x0800 0000` là giá trị mặc định tại mọi thời điểm ngay sau Reset)*.

Với **ngắt ngoại vi có `IRQn ≥ 0`**:

$$
\text{Exception Number} = 16 + \text{IRQn}, \qquad \text{Offset Vector} = \text{0x40} + 4 \times \text{IRQn} \quad (\text{chỉ áp dụng cho } \text{IRQn} \geq 0)
$$

*(Các ngoại lệ hệ thống có `Exception # = 1..15` nằm cố định tại offset `4 × Exception #` từ `0x04` đến `0x3C`.)*

| `Exception #` | `IRQn` | Offset Vector | Tên hàm Vector chuẩn CMSIS | Nguồn sự kiện |
| :-: | :-: | :-: | :--- | :--- |
| `15` | `-1` | `0x003C` | `SysTick_Handler` | Định thời lõi `1 ms` (Chương 4) |
| `22..26` | `6..10` | `0x0058–0x0068` | `EXTI0_IRQHandler` … `EXTI4_IRQHandler` | 5 đường ngắt ngoài riêng lẻ `EXTI0–4` |
| `39` | `23` | `0x009C` | `EXTI9_5_IRQHandler` | Vector gộp cho `EXTI5–EXTI9` |
| `56` | `40` | `0x00E0` | `EXTI15_10_IRQHandler` | Vector gộp cho `EXTI10–EXTI15` |
| `44` | `28` | `0x00B0` | `TIM2_IRQHandler` | Timer ngoại vi (Chương 6) |
| `53` *(Mở rộng)* | `37` | `0x00D4` | `USART1_IRQHandler` | Ví dụ ngắt truyền thông *(học phần Ghép nối ngoại vi)* |

*Bảng 5.3 – Các mục tiêu biểu trong Bảng Vector STM32F407 (Phỏng theo RM0090 Rev 21, Table 62).*

#### Cơ chế chuyển chế độ và Hardware Stacking (**Hình 5.3**)
Khi vào ISR, CPU chuyển từ `Thread Mode` sang `Handler Mode` và tự động thực hiện **Hardware Stacking** đẩy 8 thanh ghi cơ bản (`R0, R1, R2, R3, R12, LR, PC, xPSR` — `32 byte`) lên Stack của luồng bị ngắt.
- **Lưu ý `MSP` và `PSP`:** Trong **Handler Mode**, CPU **luôn dùng `MSP`** để chạy ISR; còn **Stack Frame của luồng bị ngắt trước đó** có thể nằm trên `MSP` (Bare-metal/HAL) hoặc trên `PSP` (nếu dùng RTOS).
- **Mã `EXC_RETURN` trong `LR`:** Ví dụ `0xFFFFFFF9` chỉ là **một trường hợp cụ thể** (quay về `Thread Mode`, dùng `MSP`, khung cơ bản không FPU), không phải hằng số cố định cho mọi tình huống.
- *(Đọc thêm / Nâng cao)*: Với FPU, Cortex-M4F hỗ trợ khung mở rộng và **Lazy Stacking**; khi chuyển tiếp giữa các ngắt có **Tail-Chaining** (độ trễ lý tưởng `6` chu kỳ) và **Late Arrival** (so với `12` chu kỳ lý tưởng của Exception Entry trong điều kiện không wait-state). Thời gian đáp ứng thực tế trên Kit F4VE phụ thuộc cấu hình hệ thống, Flash Latency và tình trạng bus.

<div align="center">

![Quá trình chuyển chế độ CPU Exception Entry Return và cấu trúc Exception Stack Frame 8 từ 32-bit](images/ch05/fig_5_3_exception_stack_frame.png)

*Hình 5.3 – Chuyển chế độ `Thread Mode ↔ Handler Mode` và khung ngữ cảnh cơ bản 8 từ 32-bit (Phỏng theo ARM DUI 0553A, Mục 2.3).*

</div>

### 5.1.3 Kiến trúc NVIC: Enable, Pending, Active, Priority và Arbitration

**NVIC** nằm trong lõi Cortex-M4 (`0xE000 E100`), được phân rã thành **5 khối ①–⑤** trên **Hình 5.4**:

<div align="center">

![Sơ đồ phân rã 5 khối chức năng của bộ quản lý ngắt NVIC trên Cortex-M4](images/ch05/fig_5_4_nvic_5blocks.png)

*Hình 5.4 – Sơ đồ phân rã 5 khối chức năng **①–⑤** của NVIC trên STM32F407 (Phỏng theo ST PM0214, Mục 4.3 và ARM DUI 0553A, Mục 4.2).*

</div>

**Nguyên lý 5 khối và đường đi yêu cầu ngắt trên Hình 5.4:** Yêu cầu ngắt từ ngoại vi đi vào khối **② Pending (`ISPR`)**, được giữ nếu kênh đã mở ở khối **① Enable (`ISER`)**. Khối **⑤ Arbiter** liên tục so sánh mức ưu tiên từ khối **④ Priority (`IP`, `PRIGROUP`)** với mức hiện tại của CPU; nếu hợp lệ và ưu tiên cao hơn, Arbiter chuyển trạng thái sang khối **③ Active (`IABR`)**, xóa Pending trong NVIC và đưa CPU vào ISR.

| Khối | Thanh ghi phần cứng NVIC | Quyền & Thao tác ghi | CMSIS-Core (lõi Cortex-M) | API ST HAL (`stm32f4xx_hal_cortex.c`) |
| :-: | :--- | :--- | :--- | :--- |
| **①** | `ISER[0..2]` / `ICER[0..2]` | Ghi `1` để Enable/Disable | `NVIC_EnableIRQ()` / `DisableIRQ()` | `HAL_NVIC_EnableIRQ()` / `DisableIRQ()` |
| **②** | `ISPR[0..2]` / `ICPR[0..2]` | Ghi `1` đặt/xóa Pending | `NVIC_SetPendingIRQ()` / `ClearPendingIRQ()` | `HAL_NVIC_SetPendingIRQ()` / `ClearPendingIRQ()` |
| **③** | `IABR[0..2]` | **Chỉ đọc** (tự về `0` khi thoát ISR) | `NVIC_GetActive()` | `HAL_NVIC_GetActive()` |
| **④** | `IP[0..81]`, `SCB->AIRCR` | 4 bit cao `[7:4]` (`0..15`) | `NVIC_SetPriority()`, `SetPriorityGrouping()` | `HAL_NVIC_SetPriority()`, `SetPriorityGrouping()` |
| **⑤** | Bộ phân xử phần cứng | *Tự động* | *Tự động* | *Tự động* |

*Bảng 5.4 – Đối chiếu 5 khối NVIC với thanh ghi, giao diện CMSIS-Core và lớp API HAL (không phải hai bộ điều khiển ngắt độc lập).*

#### Công thức vị trí bit trong `ISER/ICER/ISPR/ICPR/IABR` (`IRQn ≥ 0`)

$$
\text{Index} = \left\lfloor \frac{\text{IRQn}}{32} \right\rfloor, \qquad \text{Bit} = \text{IRQn} \bmod 32
$$

- **Ví dụ 1 (`EXTI3_IRQn = 9`):** `Index = 0`, `Bit = 9` → bit `9` của `ISER[0]`, `ISPR[0]`, `IABR[0]`.
- **Ví dụ 2 (`EXTI15_10_IRQn = 40`):** `Index = 1`, `Bit = 8` → bit `8` của `ISER[1]`, `ISPR[1]`, `IABR[1]`.
- **Lưu ý phép ghi:** Các thanh ghi `ISER/ICER/ISPR/ICPR` dùng cơ chế **ghi `1` để tác động (ghi `0` không có tác dụng)**, nên luôn dùng phép gán trực tiếp `NVIC->ISER[idx] = (1UL << bit);`, tránh dùng `|=` một cách máy móc.

#### Phân biệt hai lớp Pending (`EXTI->PR` vs `NVIC->ISPR`) và trạng thái `Active + Pending` đồng thời (**Hình 5.5**, **Bảng 5.5**)

1. **`Active` và `Pending` có thể đồng thời bằng `1`:** Khi `EXTI3_IRQHandler()` đang chạy (`IABR` bit 9 = `1`), nếu có cạnh nhấn/dội mới xuất hiện trên `PE3`, yêu cầu mới lập tức được chốt tiếp vào `ISPR` bit 9 = `1` để chờ phục vụ ngay sau khi ISR hiện tại kết thúc.
2. **Hai lớp cờ thuộc hai khối khác nhau:** Khi CPU vào ISR, phần cứng NVIC tự xóa `NVIC->ISPR[0]` bit 9 về `0` và dựng `NVIC->IABR[0]` bit 9 lên `1`, **nhưng cờ `EXTI->PR` (bit 3) thuộc ngoại vi EXTI vẫn bằng `1`** cho tới khi phần mềm xóa bằng `EXTI->PR = (1UL << 3);`. Nếu quên xóa `EXTI->PR`, EXTI sẽ kích lại NVIC liên tục!

<div align="center">

![Phân biệt cờ EXTI PR với NVIC ISPR và NVIC IABR qua hai khối phần cứng và bốn thời điểm thực thi](images/ch05/fig_5_5_pending_exti_vs_nvic.png)

*Hình 5.5 – Phân biệt `EXTI->PR` (bit 3, khối EXTI) với `NVIC->ISPR[0]` và `NVIC->IABR[0]` (bit 9, khối NVIC) qua 4 thời điểm.*

</div>

| Thanh ghi & Bit (`PE3 / EXTI3`) | Thuộc khối phần cứng | Ý nghĩa & Cách xóa |
| :--- | :-: | :--- |
| `EXTI->PR` (bit `3`) | **Ngoại vi EXTI** | Cờ chờ đường `EXTI3`; **phần mềm phải xóa W1C** (`EXTI->PR = 1UL << 3`) |
| `NVIC->ISPR[0]` (bit `9`) | **Lõi NVIC** | Kênh `EXTI3_IRQn = 9` đang chờ CPU; tự về `0` khi vào ISR |
| `NVIC->IABR[0]` (bit `9`) | **Lõi NVIC** | Kênh `EXTI3_IRQn = 9` đang chạy ISR (**chỉ đọc**, tự về `0` khi thoát ISR) |

*Bảng 5.5 – Đối chiếu ba cờ trạng thái giữa khối EXTI và khối NVIC.*

### 5.1.4 Priority Grouping và Critical Section

Trên STM32F407, mỗi kênh dùng **4 bit cao `[7:4]`** của byte `NVIC->IP[IRQn]` (`0..15`, **số nhỏ = ưu tiên cao**). Trường `PRIGROUP [10:8]` trong `SCB->AIRCR` chia 4 bit này thành **Preemption Priority** (được phép lồng ngắt – **Hình 5.6**) và **Sub-priority** (phân xử khi cùng Preemption đang chờ) (**Hình 5.7**, **Bảng 5.6**).

<div align="center">

![Cơ chế lồng ngắt Nested Interrupt giữa các mức ưu tiên trong NVIC](images/ch05/fig_5_6_5_7_nested_interrupt.png) &nbsp;&nbsp; ![Cấu trúc byte ưu tiên NVIC IP dùng 4 bit cao và phân nhóm PRIGROUP](images/ch06/fig_06_5_nvic_ip_prigroup.png)

*Hình 5.6 & Hình 5.7 – Cơ chế lồng ngắt (Nested Interrupt) và cấu trúc byte `NVIC->IP[IRQn]` với `PRIGROUP` (Phỏng theo ST PM0214, Mục 4.3).*

</div>

| Macro HAL (`PriorityGroup`) | `PRIGROUP` | Bit Preemption | Bit Sub | Số mức Preemption × Sub | Ghi chú |
| :--- | :-: | :-: | :-: | :-: | :--- |
| `NVIC_PRIORITYGROUP_0..3` | `0x7..0x4` | `0..3` | `4..1` | `1×16` … `8×2` | Tham khảo khi cần chia nhóm Sub-priority |
| **`NVIC_PRIORITYGROUP_4`** | `0x3` | `4` | `0` | **`16 × 1`** | **Mặc định trong project HAL (`HAL_Init()`/`HAL_MspInit()` của CubeF4)** |

*Bảng 5.6 – Phân nhóm ưu tiên (`Priority Grouping`) trên STM32F407 *(chỉ cần nắm vững nhóm đang dùng trong project và biết tính ví dụ)*.*

- **Ví dụ tính `NVIC->IP[IRQn]`:** Với `NVIC_PRIORITYGROUP_2` (2 bit Preemption, 2 bit Sub), `Preemption = 1`, `Sub = 3` → `(1 << 2) | 3 = 0b0111` → ghi **`0x70` vào byte `NVIC->IP[IRQn]`** *(không phải giá trị thanh ghi `SCB->AIRCR`)*.
- **Quy tắc cấu hình:** `PRIGROUP` là cấu hình toàn cục nên chỉ đặt **1 lần duy nhất ở pha khởi tạo hệ thống** (trong project CubeMX HAL đã có sẵn `NVIC_PRIORITYGROUP_4` khi khởi tạo hệ thống — cần kiểm tra trực tiếp `HAL_Init()`/`HAL_MspInit()` trong project đang dùng); **tuyệt đối không gọi `NVIC_SetPriorityGrouping()` bên trong hàm khởi tạo từng module EXTI**.
- **Critical Section với `PRIMASK` *(Giới thiệu)*:** Khi đọc/xóa biến chia sẻ giữa `main()` và ISR, không gọi `__enable_irq()` tùy tiện mà phải lưu và khôi phục `PRIMASK`:
```c
uint32_t primask = __get_PRIMASK();
__disable_irq();
/* Thao tác đọc/xóa biến chia sẻ cực ngắn */
__set_PRIMASK(primask);
```

### 5.1.5 Kiến trúc EXTI và ánh xạ GPIO qua SYSCFG

STM32F407 có **23 đường EXTI**: 16 đường `EXTI0–EXTI15` cho GPIO và 7 đường nội bộ (`EXTI16–EXTI22`, không thuộc bài thực hành chính — xem Bảng 5.7).

| Đường EXTI nội bộ | Nguồn kích hoạt nội bộ *(Ngoài phạm vi thực hành cơ sở)* |
| :-: | :--- |
| `EXTI16`, `EXTI17` | PVD (Programmable Voltage Detector), RTC Alarm |
| `EXTI18`, `EXTI19`, `EXTI20` | USB OTG FS Wakeup, Ethernet Wakeup, USB OTG HS Wakeup |
| `EXTI21`, `EXTI22` | RTC Tamper/Timestamp, RTC Wakeup |

*Bảng 5.7 – Bảy đường EXTI nội bộ trên STM32F407 (RM0090 Rev 21, Mục 12.2.5).*

Theo **RM0090 Rev 21, Figure 41** (**Hình 5.8**), tín hiệu đi qua: **Khối dò cạnh (`RTSR`/`FTSR`) → cổng OR với `SWIER` → tách 2 nhánh: nhánh Interrupt (`AND(IMR) → EXTI->PR → NVIC`) và nhánh Event (`AND(EMR) → xung đánh thức WFE`)**. Cấu trúc này được đơn giản hóa thành **6 khối ①–⑥** trên **Hình 5.9** gắn với đường đi `K1 (PE3) → EXTI3 → NVIC → LED1 (PA6)`:

<div align="center">

![Sơ đồ khối phần cứng bộ điều khiển ngắt và sự kiện ngoài EXTI phỏng theo RM0090 Rev 21 Figure 41](images/ch05/fig_5_8_exti_block_diagram.png)

*Hình 5.8 – Sơ đồ khối phần cứng bộ điều khiển EXTI (Phỏng theo RM0090 Rev 21, Figure 41).*

</div>

<div align="center">

![Sơ đồ phân rã 6 khối EXTI và đường đi một ngắt từ chân PE3 qua EXTI3 tới NVIC và LED PA6](images/ch05/fig_5_9_exti_6blocks.png)

*Hình 5.9 – Phân rã 6 khối **①–⑥** của đường đi ngắt `PE3 → SYSCFG → EXTI3 → NVIC → PA6` (Phỏng theo RM0090 Rev 21, Figure 41 & 42).*

</div>

#### Khối ① – Bộ ghép kênh `SYSCFG->EXTICR[0..3]` (**Hình 5.10**)
Mỗi đường `EXTIx` (`x = 0..15`) **chỉ chọn được tối đa một chân cùng số thứ tự từ một cổng GPIO tại một thời điểm** (ví dụ không thể dùng đồng thời `PA3` và `PE3` làm 2 ngắt độc lập trên `EXTI3`). Để ghi `SYSCFG->EXTICR`, phải bật clock `RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN;` (độc lập với việc bật clock GPIO để cấu hình chân Input + Pull). Với **`PE3`** (Port E = `0x4`, chân `3`): ghi `0x4` vào `SYSCFG->EXTICR[0]` bit `[15:12]`.

<div align="center">

![Bản đồ bit thanh ghi ghép kênh SYSCFG_EXTICR1 ánh xạ cổng GPIO vào EXTI0 đến EXTI3](images/ch05/fig_5_10_syscfg_exticr1.png)

*Hình 5.10 – Thanh ghi `SYSCFG_EXTICR1` thuộc Khối ① (Phỏng theo RM0090 Rev 21, Mục 9.2.3).*

</div>

### 5.1.6 Các thanh ghi EXTI: `RTSR`, `FTSR`, `IMR`, `EMR`, `SWIER` và `PR`

| Khối (Hình 5.9) | Thanh ghi & Bit | Hàm / Macro HAL tương ứng |
| :-: | :--- | :--- |
| **① Ghép kênh** | `SYSCFG->EXTICR[0..3]` (`SYSCFGEN`) | `HAL_GPIO_Init()` với `GPIO_MODE_IT_*` |
| **② Dò sườn** | `EXTI->RTSR`, `EXTI->FTSR` | `GPIO_MODE_IT_RISING`, `_FALLING`, `_RISING_FALLING` |
| **③ Ngắt phần mềm** | `EXTI->SWIER` | `__HAL_GPIO_EXTI_GENERATE_SWIT(line)` |
| **④ Mặt nạ ngắt** | `EXTI->IMR` | `HAL_GPIO_Init()` (mở `IMR`), `HAL_GPIO_DeInit()` (tắt `IMR`) |
| **⑤ Cờ chờ (W1C)** | `EXTI->PR` (`rc_w1`) | `__HAL_GPIO_EXTI_GET_IT()`, `_CLEAR_IT()`, `HAL_GPIO_EXTI_IRQHandler()` |
| **⑥ Sự kiện *(Đọc thêm)*** | `EXTI->EMR` | `GPIO_MODE_EVT_*` (tạo xung `WFE`, **không đặt cờ `PR`**) |

*Bảng 5.8 – Đối chiếu 6 khối EXTI (**①–⑥**) với thanh ghi CMSIS và HAL.*

- **Trạng thái chân `K1 (PE3, Active-Low, Pull-up)` theo thời gian:**
  - *Trước khi nhấn:* chân ở `3,3 V` (mức `1`) → không có cạnh.
  - *Lúc nhấn:* `3,3 V → 0 V` (**sườn xuống / Falling Edge**) → khớp `FTSR[3] = 1` → kích ngắt.
  - *Lúc nhả:* `0 V → 3,3 V` (sườn lên) → bỏ qua nếu chỉ bật `FTSR`.
- **`SWIER` (Khối ③):** Ghi `EXTI->SWIER = (1UL << 3);` chỉ tạo yêu cầu ngắt nội bộ qua cổng OR của EXTI (khi `IMR[3] = 1`), **không tạo xung điện áp vật lý trên chân `PE3`**.
- **`IMR` & `PR` (Khối ④, ⑤ – RM0090 Mục 12.2.3 & 12.3.6):** Theo Hình 5.8, cổng `AND(IMR)` nằm **trước** `EXTI->PR`: cạnh hợp lệ chỉ dựng cờ `PR` và gửi IRQ tới NVIC khi `IMR = 1`.
- **Quy tắc W1C bắt buộc trên `EXTI->PR` (**Hình 5.11**):** Luôn xóa cờ bằng phép gán **`EXTI->PR = (1UL << 3);`**, **cấm dùng `EXTI->PR |= (1UL << 3);`**. *(Ví dụ: nếu `PR = 0x28` — bit 3 và bit 5 cùng bằng `1` — dùng `=` chỉ xóa bit 3 còn bit 5 giữ nguyên `1` (`0x20`), còn dùng `|=` sẽ ghi lại `0x28` và xóa oan cả cờ bit 5!)*

<div align="center">

![Bản đồ bit thanh ghi cờ chờ ngắt EXTI PR cơ chế Write-1-to-Clear rc_w1](images/ch05/fig_5_11_exti_pr.png)

*Hình 5.11 – Thanh ghi `EXTI_PR` (`rc_w1`) thuộc Khối ⑤ (Phỏng theo RM0090 Rev 21, Mục 12.3.6).*

</div>

#### Tổng hợp luồng 7 lớp phần cứng (**Bảng 5.9**)
Khi `PE3` chuyển từ `3,3 V` xuống `0 V`: tầng **GPIO** đưa mức áp vào mạch → **SYSCFG** dẫn `PE3` tới `EXTI3` → **RTSR/FTSR** phát hiện sườn xuống → cổng **IMR** cho phép yêu cầu đi qua → **EXTI->PR** chốt cờ Pending (bit 3) → **NVIC** đặt `ISPR[0][9]`, kiểm tra `ISER`/`IP[9]` và chấp nhận ngắt → lõi **Cortex-M4** thực hiện Stacking và nhảy tới `EXTI3_IRQHandler()`.

| Lớp phần cứng | Câu hỏi kỹ thuật giải quyết |
| :--- | :--- |
| **1. GPIO** | Mức điện áp tại chân và cấu hình trở kéo? |
| **2. SYSCFG** | Chân của cổng nào (`PA..PI`) nối vào đường `EXTIx`? |
| **3. RTSR / FTSR** | Sườn chuyển mức nào được coi là hợp lệ? |
| **4. EXTI IMR** | Nhánh ngắt của đường `EXTIx` có đang mở mặt nạ? |
| **5. EXTI PR** | Đường `EXTIx` có đang giữ cờ Pending chưa xóa W1C? |
| **6. NVIC** | Kênh `IRQn` đã Enable chưa, trạng thái Pending/Active và ưu tiên? |
| **7. Lõi Cortex-M4** | Lưu/phục hồi Stack Frame và nhảy tới ISR như thế nào? |

*Bảng 5.9 – Phân định trách nhiệm 7 lớp phần cứng từ chân GPIO tới lõi Cortex-M4.*

---

## 5.2 Lập trình NVIC và EXTI bằng thanh ghi/CMSIS

### 5.2.1 Cấu hình ngắt ngoài theo quy trình 8 bước (**Hình 5.12**)

**Nguyên tắc vàng:** Hoàn tất cấu hình ngoại vi (`GPIO → SYSCFG → EXTI`) trước khi đặt ưu tiên, xóa Pending và Enable trong `NVIC`. Không gọi `NVIC_SetPriorityGrouping()` bên trong hàm khởi tạo EXTI riêng lẻ (nhóm ưu tiên được cấu hình 1 lần ở pha khởi tạo hệ thống).

<div align="center">

![Quy trình chuẩn 8 bước cấu hình ngắt ngoài từ GPIO, SYSCFG, EXTI tới NVIC](images/ch05/fig_5_12_exti_init_8steps.png)

*Hình 5.12 – Quy trình chuẩn 8 bước cấu hình ngắt ngoài.*

</div>

```c
#include "stm32f4xx.h"

volatile uint32_t g_exti3_count = 0U;        /* Lưu ý: có thể tràn uint32_t nếu đếm vô hạn */
static   uint8_t  s_led1_is_on  = 0U;        /* Chỉ duy nhất module này quản lý LED1 */

static void LED1_Toggle_State(void) {
    if (s_led1_is_on == 0U) {
        GPIOA->BSRR  = (1UL << (6U + 16U));  /* PA6 = 0 V -> LED1 SÁNG */
        s_led1_is_on = 1U;
    } else {
        GPIOA->BSRR  = (1UL << 6U);          /* PA6 = 3,3 V -> LED1 TẮT */
        s_led1_is_on = 0U;
    }
}

/* Giả thiết nhóm ưu tiên hệ thống (ví dụ Group 4) đã được thiết lập 1 lần lúc khởi tạo */
static void EXTI3_BareMetal_Init(void) {
    /* Bước 1: Cấp clock GPIOA, GPIOE (AHB1) và SYSCFG (APB2) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOEEN;
    RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN;
    (void)RCC->APB2ENR;

    /* Khởi tạo PA6 (LED1 Active-Low): nạp sẵn mức TẮT, Push-Pull, Low speed, No pull */
    GPIOA->BSRR    = (1UL << 6U);
    GPIOA->MODER   = (GPIOA->MODER & ~(0x3UL << 12U)) | (0x1UL << 12U);
    GPIOA->OTYPER &= ~(1UL << 6U);
    GPIOA->OSPEEDR &= ~(0x3UL << 12U);
    GPIOA->PUPDR  &= ~(0x3UL << 12U);

    /* Bước 2: Cấu hình PE3 (K1 Active-Low) = Input (00) + Pull-up (01) */
    GPIOE->MODER  &= ~(0x3UL << 6U);
    GPIOE->PUPDR   = (GPIOE->PUPDR & ~(0x3UL << 6U)) | (0x1UL << 6U);

    /* Bước 3: Ánh xạ Port E (0x4) vào EXTI3 (SYSCFG->EXTICR[0][15:12]) */
    SYSCFG->EXTICR[0] = (SYSCFG->EXTICR[0] & ~(0xFUL << 12U)) | (0x4UL << 12U);

    /* Bước 4, 5, 6: Chọn sườn xuống, xóa cờ PR cũ (W1C) rồi mở mặt nạ IMR */
    EXTI->RTSR &= ~(1UL << 3U);
    EXTI->FTSR |=  (1UL << 3U);
    EXTI->PR    =  (1UL << 3U);
    EXTI->IMR  |=  (1UL << 3U);

    /* Bước 7, 8: Đặt ưu tiên logic cho EXTI3 (mức 1), xóa Pending rồi Enable */
    NVIC_SetPriority(EXTI3_IRQn, 1U);
    NVIC_ClearPendingIRQ(EXTI3_IRQn);
    NVIC_EnableIRQ(EXTI3_IRQn);
}

/* Phiên bản A (Chỉ minh họa đường đi ngắt ban đầu — chưa chống dội, không khuyến nghị cho ứng dụng) */
void EXTI3_IRQHandler(void) {
    if ((EXTI->PR & (1UL << 3U)) != 0U) {
        EXTI->PR = (1UL << 3U);              /* Xóa cờ W1C */
        g_exti3_count++;
        LED1_Toggle_State();
    }
}
```

### 5.2.2 Chuyển sự kiện về `main()` *(Bắt buộc)*

Kiến trúc chuẩn trong lập trình nhúng là tách rạch ròi:
```text
[EXTI] ──► [ISR (xóa W1C + đặt Event Flag)] ──► [main() (đọc-xóa an toàn bằng PRIMASK + xử lý ứng dụng)]
```

Lưu ý quan trọng: từ khóa `volatile` **không** làm cho cặp thao tác *"đọc `g_exti3_event` rồi xóa về `0`"* trở thành nguyên tử; ngoài ra một biến cờ 1 bit sẽ **gộp nhiều sự kiện đến liên tiếp** thành một lần xử lý nếu `main()` chưa kịp đọc:

```c
volatile uint8_t g_exti3_event = 0U;

void EXTI3_IRQHandler(void) {
    if ((EXTI->PR & (1UL << 3U)) != 0U) {
        EXTI->PR = (1UL << 3U);
        g_exti3_event = 1U;                  /* Chỉ ghi nhận sự kiện rồi thoát ISR ngay */
    }
}

static void Main_HandleEXTI3(void) {
    uint8_t ev;
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    ev = g_exti3_event;
    g_exti3_event = 0U;
    __set_PRIMASK(primask);

    if (ev != 0U) { LED1_Toggle_State(); }
}
```

### 5.2.3 Thư viện `my_exti.h/.c` *(Đọc thêm / Nâng cao)*

> [!NOTE] **Phạm vi yêu cầu:** Sinh viên **không bắt buộc** phải tự xây dựng thư viện tổng quát hỗ trợ toàn bộ `EXTI0–EXTI15` trong buổi học cơ sở. Đoạn mã dưới đây là tài liệu tham khảo cho bài tập nâng cao (Mục 5.6.4), minh họa cách kiểm tra tham số và phân phối vector gộp (`EXTI9_5_IRQHandler()`, `EXTI15_10_IRQHandler()`). Điều kiện sử dụng: gọi ở pha khởi tạo (trước khi bật sự kiện), người gọi phải bật clock GPIO và cấu hình Input+Pull trước, nhóm ưu tiên đã được đặt sẵn, và không dùng chung với `stm32f4xx_it.c` của CubeMX.

```c
/* ==================== Trích my_exti.h / my_exti.c (Tham khảo nâng cao) ==================== */
typedef enum { MY_EXTI_RISING = 1, MY_EXTI_FALLING = 2, MY_EXTI_BOTH = 3 } MyExtiEdge_t;
typedef void (*MyExtiCallback_t)(uint8_t pin);

/* MyEXTI_Init(): Kiểm tra port != NULL (GPIOA..I), pin <= 15, edge hợp lệ, prio < (1 << __NVIC_PRIO_BITS).
 * Lưu s_callbacks[pin] = cb, bật SYSCFGEN, ghi EXTICR, RTSR/FTSR, PR=mask, IMR|=mask, NVIC_SetPriority/EnableIRQ.
 * Vector gộp: MyEXTI_Dispatch(first, last) lặp pin từ first..last, kiểm tra đồng thời (PR & mask) && (IMR & mask),
 * xóa PR = mask rồi gọi s_callbacks[pin](pin) (chạy trong ngữ cảnh ISR -> phải cực ngắn). */
```

### 5.2.4 Khảo sát NVIC và EXTI bằng Debugger (`Q5.1–Q5.5`)

| Bài | Mức độ | Thao tác thực hiện trên Debugger | Giá trị mong đợi & Nội dung phân tích |
| :-: | :-: | :--- | :--- |
| **Q5.1** | **Bắt buộc** | Bước qua `EXTI3_BareMetal_Init()`; kiểm tra `RCC->APB2ENR[14]`, `SYSCFG->EXTICR[0][15:12]`, `EXTI->FTSR[3]`, `EXTI->IMR[3]`, `NVIC->ISER[0][9]`. | Lần lượt bằng `1`, `0x4`, `1`, `1`, `1`. Giải thích thứ tự 8 bước (**Hình 5.12**). |
| **Q5.2** | **Bắt buộc** | Đặt breakpoint đầu `EXTI3_IRQHandler()`; nhấn `K1`; quan sát `EXTI->PR[3]`, `NVIC->ISPR[0][9]`, `NVIC->IABR[0][9]` trước và sau dòng `EXTI->PR = (1UL << 3U);`. | Đầu ISR: `PR=1, ISPR=0, IABR=1`. Sau dòng W1C: `PR=0` nhưng `IABR=1` tới khi thoát ISR — chứng minh hai lớp cờ riêng (**Hình 5.5**). |
| **Q5.3** | **Bắt buộc** | Hai tình huống độc lập: **(A)** nhấn `K1` khi `IMR[3] = 1`; **(B)** giữ `IMR[3] = 1`, ghi `EXTI->SWIER = (1UL << 3U);` rồi xóa `PR` bằng W1C. | **(A)** vào ISR; **(B)** `SWIER` tạo yêu cầu phần mềm dựng `PR[3] = 1`, khi xóa `PR` bằng W1C thì `SWIER[3]` tự về `0`. |
| **Q5.4** | *Tự học* | Đặt breakpoint đầu `EXTI3_IRQHandler()`, đọc `LR` (`EXC_RETURN`) và xem 8 từ `Stack Frame` tại địa chỉ `MSP` trong cửa sổ *Memory*. | Đúng thứ tự `R0..R3, R12, LR, PC, xPSR` (**Hình 5.3**). |
| **Q5.5** | *Phân tích lỗi* | *(Thí nghiệm lỗi)* Gọi tạm `HAL_Delay(100)` trong Callback `PE3` khi `EXTI3` ưu tiên `0`, `SysTick` ưu tiên `15`; quan sát `uwTick`. | `uwTick` đứng yên và hệ thống **Deadlock** vì SysTick không chen ngang được. |

*Bảng 5.10 – Năm bài khảo sát Debugger (`Q5.1–Q5.3` bắt buộc; `Q5.4–Q5.5` tự học/phân tích lỗi).*

---

## 5.3 Cấu hình CubeMX và lập trình NVIC/EXTI bằng HAL

### 5.3.1 Cấu hình GPIO EXTI và NVIC trên CubeMX

1. **Pinout & GPIO (`PE3 = GPIO_EXTI3`):** Chọn *External Interrupt Mode with Falling edge trigger detection*, *Pull-up* (**Hình 5.13**). Trước khi sinh mã, kiểm tra lại đúng chế độ Input + Pull-up + Falling Edge.
2. **Bảng NVIC (`System Core → NVIC`):** Tích **Enabled** cho `EXTI line3 interrupt` và đặt `Preemption Priority = 1` (**Hình 5.14**). Nhấn mạnh: **`HAL_GPIO_Init()` chỉ cấu hình GPIO/SYSCFG/EXTI, không tự bật kênh IRQ trong NVIC** (**Bảng 5.11**).

<div align="center">

![Cấu hình chân PE3 chế độ GPIO_EXTI3 bắt sườn xuống và trở kéo lên trên STM32CubeMX](images/ch05/fig_5_13_5_14_cubemx_exti3_pin.png) &nbsp;&nbsp; ![Kích hoạt kênh ngắt EXTI line3 interrupt và đặt mức ưu tiên trong bảng NVIC trên STM32CubeMX](images/ch06/cubemx_exti3_nvic.png)

*Hình 5.13 & Hình 5.14 – Cấu hình `PE3 = GPIO_EXTI3` và bật `EXTI line3 interrupt` trong bảng NVIC trên STM32CubeMX.*

</div>

| Thành phần cấu hình CubeMX/HAL | Công việc phần cứng tương ứng |
| :--- | :--- |
| `HAL_GPIO_Init()` (`GPIO_MODE_IT_*`) | Cấu hình Input/Pull, bật `SYSCFGEN`, ghi `EXTICR`, `RTSR/FTSR` và `IMR` |
| `HAL_NVIC_SetPriority()` & `EnableIRQ()` | Đặt mức ưu tiên `NVIC->IP` và bật `NVIC->ISER` (**bắt buộc làm riêng**) |
| `stm32f4xx_it.c` | Chứa `EXTI3_IRQHandler()` gọi `HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_3)` |

*Bảng 5.11 – Phân công nhiệm vụ giữa `HAL_GPIO_Init()` và `HAL_NVIC_*`.*

### 5.3.2 Luồng xử lý HAL Handler và Callback (**Hình 5.15**)

Không định nghĩa trùng `EXTI3_IRQHandler()` nếu CubeMX đã sinh hàm này trong `stm32f4xx_it.c`. Luồng chuẩn: `EXTI3_IRQHandler()` → `HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_3)` (kiểm tra & xóa W1C `EXTI->PR`) → `HAL_GPIO_EXTI_Callback(GPIO_PIN_3)`.

<div align="center">

![Luồng ánh xạ 3 lớp HAL EXTI và NVIC trên STM32F407](images/ch05/fig_5_15_hal_exti_callback_flow.png)

*Hình 5.15 – Luồng ánh xạ 3 lớp của cơ chế ngắt ngoài HAL EXTI/NVIC (Tự vẽ theo STM32CubeF4 HAL).*

</div>

### 5.3.3 Chống dội nút nhấn an toàn không tranh chấp dữ liệu

#### Sửa lỗi tranh chấp ở `K1_Debounce_PollConfirmed()`
Trong kỹ thuật xác nhận trạng thái ổn định `20 ms`, nếu `main()` đọc ứng viên ở Critical Section 1, kiểm tra thời gian, rồi mới vào Critical Section 2 để xóa `s_k1_candidate = 0U`, một ngắt mới chen vào giữa hai Critical Section sẽ bị **xóa nhầm**. Cách sửa an toàn là dùng **biến đếm phiên bản `s_k1_seq`** và chỉ xóa khi `s_k1_seq` không đổi trong **một** Critical Section ngắn:

```c
static volatile uint8_t  s_k1_candidate = 0U;
static volatile uint32_t s_k1_irq_tick  = 0U;
static volatile uint32_t s_k1_seq       = 0U; /* Bộ đếm phiên bản tránh xóa nhầm ngắt mới */

void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
    if (GPIO_Pin == GPIO_PIN_3) {
        s_k1_irq_tick  = HAL_GetTick();
        s_k1_candidate = 1U;
        s_k1_seq++;
    }
}

/* Ví dụ xác nhận cạnh nhấn ổn định sau 20 ms (nếu cần cả nhấn & nhả, dùng FSM nút nhấn Chương 3) */
uint8_t K1_Debounce_PollConfirmed(void) {
    static uint8_t  s_has_confirmed = 0U;
    static uint32_t s_last_confirm  = 0U; /* Chính sách lockout bổ sung sau mỗi lần xác nhận */
    uint8_t  cand;
    uint32_t irq_t, seq_snap;

    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    cand     = s_k1_candidate;
    irq_t    = s_k1_irq_tick;
    seq_snap = s_k1_seq;
    __set_PRIMASK(primask);

    if (cand == 0U) { return 0U; }

    uint32_t now = HAL_GetTick();
    if ((uint32_t)(now - irq_t) < 20U) { return 0U; }

    /* Chỉ xóa ứng viên nếu không có ngắt mới nào cập nhật lại s_k1_seq trong lúc kiểm tra */
    primask = __get_PRIMASK();
    __disable_irq();
    if (s_k1_seq == seq_snap) {
        s_k1_candidate = 0U;
    }
    __set_PRIMASK(primask);

    if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
        if ((s_has_confirmed == 0U) || ((uint32_t)(now - s_last_confirm) >= 20U)) {
            s_has_confirmed = 1U;
            s_last_confirm  = now;
            return 1U;
        }
    }
    return 0U;
}
```

### 5.3.4 Deadlock với SysTick và Kiểm chứng Debugger (**Hình 5.16**, **Bảng 5.12**)

<div align="center">

![Minh họa dòng thời gian xảy ra Deadlock khi gọi HAL_Delay bên trong EXTI3_IRQHandler](images/ch05/fig_5_16_deadlock_timeline.png)

*Hình 5.16 – Deadlock khi `EXTI3_IRQHandler()` (`Preemption = 0`) gọi `HAL_Delay()` làm `SysTick` (`15`) không thể tăng `uwTick`.*

</div>

| Thông số quan sát sau `MX_GPIO_Init()` (`PE3`) | Giá trị mong đợi | Ý nghĩa |
| :--- | :-: | :--- |
| `SYSCFG->EXTICR[0]` (`[15:12]`) | `0x4` | Ánh xạ Port E vào `EXTI3` |
| `EXTI->FTSR` (bit 3) / `EXTI->IMR` (bit 3) | `1` / `1` | Bật sườn xuống và mở mặt nạ ngắt `EXTI3` |
| `EXTI->PR` (bit 3) | `0` *(khi chưa nhấn)* | Không có cờ Pending tồn đọng |
| `NVIC->ISER[0]` (bit 9) | `1` | Đã Enable kênh `EXTI3_IRQn = 9` |
| `NVIC->IP[9]` | `0x10` | Mức ưu tiên logic `1` dịch lên 4 bit cao |

*Bảng 5.12 – Năm thông số thanh ghi cốt lõi kiểm chứng trên Debugger cho cấu hình HAL `PE3 → EXTI3`.*

---

## 5.4 Tra cứu API và chẩn đoán lỗi

### 5.4.1 Bảng tra cứu API HAL (`STM32CubeF4`)

| Nhóm | Hàm / Macro HAL | Vai trò chính |
| :--- | :--- | :--- |
| **Cấu hình** | `HAL_GPIO_Init()`, `HAL_GPIO_DeInit()`, `__HAL_RCC_SYSCFG_CLK_ENABLE()` | Cấu hình chân, bật `SYSCFGEN`, ghi `EXTICR`, `RTSR/FTSR`, `IMR` |
| **Xử lý EXTI** | `HAL_GPIO_EXTI_IRQHandler()`, `HAL_GPIO_EXTI_Callback()` | Kiểm tra & xóa W1C `EXTI->PR` (chỉ gọi từ ISR), gọi Callback |
| **Quản lý NVIC** | `HAL_NVIC_SetPriority()`, `HAL_NVIC_EnableIRQ()`, `HAL_NVIC_ClearPendingIRQ()` | Đặt ưu tiên, mở kênh và xóa Pending trong NVIC |

*Bảng 5.13 – Tra cứu gọn 3 nhóm API HAL cho SYSCFG, EXTI và NVIC.*

### 5.4.2 Chẩn đoán 8 lỗi thường gặp nhất

| STT | Hiện tượng quan sát | Nguyên nhân gốc | Cách khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | Treo cứng khi gọi `HAL_Delay()` trong ISR | EXTI ưu tiên cao hơn/bằng SysTick (`15`) → Deadlock | Không gọi `HAL_Delay()` trong ISR; đưa xử lý chờ ra `main()` |
| 2 | Nhấn nút không vào ISR | Quên `HAL_NVIC_EnableIRQ()` dù đã cấu hình EXTI | Kiểm tra `NVIC->ISER`; gọi `SetPriority` và `EnableIRQ` |
| 3 | Hai nút cùng số chân (`PA3`, `PE3`) không chạy chung | Mỗi đường `EXTIx` chỉ ánh xạ 1 cổng tại một thời điểm | Chọn các chân khác số thứ tự (`PA0`, `PE3`, `PE4` trên F4VE) |
| 4 | Kẹt liên tục trong ISR, không về `main()` | Bare-metal quên xóa cờ `EXTI->PR` | Thêm `EXTI->PR = (1UL << x);` (W1C) |
| 5 | Xóa mất ngắt của đường EXTI khác | Dùng `EXTI->PR \|= (1UL << x);` | Sửa thành phép gán trực tiếp `EXTI->PR = (1UL << x);` |
| 6 | Nhấn 1 lần nhưng đếm nhiều lần | Dội tiếp điểm cơ khí | Áp dụng xác nhận ổn định `20 ms` ở `main()` (Mục 5.3.3) |
| 7 | Ghi `SYSCFG->EXTICR` không có tác dụng | Quên bật `RCC->APB2ENR` (`SYSCFGEN`) | Bật `SYSCFGEN` trước khi ghi `EXTICR` |
| 8 | Kẹt tại `Default_Handler` khi ngắt xảy ra | Viết sai tên hàm ISR (không khớp bảng vector) | Đối chiếu chính tả với `startup_stm32f407xx.s` |

*Bảng 5.14 – Tám lỗi điển hình khi lập trình NVIC và EXTI.*

---

## 5.5 Mô hình xử lý ngắt và ứng dụng

### 5.5.1 Bốn mô hình tổ chức kiến trúc ngắt

| Mô hình kiến trúc | Đặc điểm & Đánh giá |
| :--- | :--- |
| **1. Xử lý trực tiếp trong ISR** | Chỉ minh họa thao tác cực ngắn; khó mở rộng |
| **2. ISR đặt cờ + `main()` xử lý** *(Trọng tâm CMSIS)* | ISR cực ngắn ghi nhận sự kiện; `main()` xử lý logic |
| **3. HAL Callback + Tầng Event** *(Trọng tâm HAL)* | HAL xử lý hạ tầng W1C; Callback đẩy sự kiện về ứng dụng |
| **4. `ISR → Event Queue → Scheduler`** *(Giới thiệu)* | Dùng hàng đợi vòng bảo toàn thứ tự nhiều sự kiện (cầu nối sang RTOS) |

*Bảng 5.15 – Bốn mô hình xử lý ngắt (trọng tâm là Mô hình 2 và 3).*

### 5.5.2 Ứng dụng bộ đếm sự kiện đa nút nhấn (`ISR → Event → main()`)

Trên **Kit F4VE**, kết hợp 3 nút nhấn (`WK_UP = PA0` tăng, `K1 = PE3` reset, `K0 = PE4` đổi bước `+1`/`+10`) và 2 LED (`LED1 = PA6`, `LED2 = PA7` Active-Low) theo mô hình **Hình 5.17**.

<div align="center">

![So sánh xử lý trực tiếp trong ISR với kiến trúc ISR Event main và sơ đồ ứng dụng bộ đếm sự kiện 3 nút nhấn trên Kit F4VE](images/ch05/fig_5_17_isr_event_architecture.png)

*Hình 5.17 – Kiến trúc khuyến nghị `ISR → Event → main()` và luồng ứng dụng Bộ đếm sự kiện trên Kit F4VE.*

</div>

**Lưu ý kỹ thuật về `Event Counter` và chính sách xử lý:**
- `inc_count` là kiểu `uint32_t` (có giới hạn tràn); mỗi trường sự kiện (`inc_count`, `rst_flag`, `mode_flag`) được cập nhật từ nguồn xác nhận tương ứng và đọc–xóa đồng thời trong Critical Section `PRIMASK` (`Event_TakeSnapshot()`).
- Trong `App_Process()`, chính sách ưu tiên quy định rõ **`RESET` → `MODE` → `INC`**: nếu `RESET` và `INC` cùng xuất hiện trong một chu kỳ, hệ thống đặt `counter = 0` và bỏ qua `inc_n` đã chụp.
- Khi `inc_n > 0U`, lệnh `HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6)` **đảo LED1 một lần để báo *"có một đợt sự kiện tăng vừa được xử lý"*** (không đảo tương ứng từng lần nhấn đơn lẻ nếu nhiều lần nhấn đã được gom trong `inc_n`):

```c
typedef struct {
    volatile uint32_t inc_count;
    volatile uint8_t  rst_flag;
    volatile uint8_t  mode_flag;
} AppEvents_t;

static AppEvents_t s_ev = {0};

void Event_TakeSnapshot(uint32_t *inc_out, uint8_t *rst_out, uint8_t *mode_out) {
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    *inc_out = s_ev.inc_count; *rst_out = s_ev.rst_flag; *mode_out = s_ev.mode_flag;
    s_ev.inc_count = 0U; s_ev.rst_flag = 0U; s_ev.mode_flag = 0U;
    __set_PRIMASK(primask);
}

void App_Process(void) {
    uint32_t inc_n = 0U; uint8_t rst = 0U, mode = 0U;
    Event_TakeSnapshot(&inc_n, &rst, &mode);

    if (rst != 0U) {
        g_app_state.counter = 0U;
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);
        return; /* Chính sách ưu tiên: RESET bỏ qua inc_n cùng chu kỳ */
    }
    if (mode != 0U) {
        g_app_state.step_mode ^= 1U;
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, (g_app_state.step_mode != 0U) ? GPIO_PIN_RESET : GPIO_PIN_SET);
    }
    if (inc_n > 0U) {
        g_app_state.counter += inc_n * ((g_app_state.step_mode != 0U) ? 10U : 1U);
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); /* Báo có một đợt sự kiện tăng được xử lý */
    }
}
```

**3 kịch bản kiểm chứng bắt buộc trên Kit F4VE & Watch Window:** (1) Nhấn `WK_UP` 10 lần → `counter` tăng đúng `10` (chế độ `+1`); (2) Nhấn `K0` → `step_mode` đổi và `LED2` đổi trạng thái; (3) Nhấn `K1` → `counter` về `0` ngay lập tức.

---

## 5.6 Tổng kết, câu hỏi và bài tập

### 5.6.1 Tóm tắt 4 nội dung trọng tâm & Chuyển tiếp sang Chương 6

1. **Exception/IRQ:** Phân biệt Reset, System Exception (`IRQn < 0`) và External Interrupt (`IRQn ≥ 0`); hiểu Vector Table và Hardware Stacking cơ bản.
2. **NVIC:** Quản lý `Enable`, `Pending`, `Active`, `Priority` (`0..15`, số nhỏ = ưu tiên cao); phân biệt **`EXTI->PR`** (khối EXTI) với **`NVIC->ISPR/IABR`** (khối NVIC).
3. **EXTI:** `SYSCFG EXTICR` (mỗi `EXTIx` chọn tối đa 1 cổng), `RTSR/FTSR`, `IMR` và quy tắc **W1C (`EXTI->PR = mask;`, cấm `|=`)**.
4. **Xử lý sự kiện an toàn:** Hoàn tất ngoại vi trước khi mở NVIC; giữ ISR ngắn; không gọi `HAL_Delay()` trong ISR; bảo vệ đọc–xóa biến chia sẻ bằng `PRIMASK` và xử lý trong `main()`.

> [!TIP] **Chuyển tiếp sang Chương 6 – Bộ định thời Timer ngoại vi (`TIMx`):**
> Ngắt ngoài EXTI phản ứng theo biến đổi điện áp ở chân GPIO. Chương 6 sẽ dùng chính mô hình `NVIC + ISR ngắn + Event Flag` của chương này cho các sự kiện thời gian chính xác từ **Timer ngoại vi (`TIMx`)**.

### 5.6.2 Câu hỏi lý thuyết trọng tâm (6 câu)

1. Trình bày đường đi tín hiệu qua 7 lớp phần cứng (**Bảng 5.9**) từ lúc nhấn `K1` (`PE3: 3,3 V → 0 V`) đến khi CPU vào `EXTI3_IRQHandler()`.
2. Phân biệt trạng thái của `EXTI->PR` (bit 3), `NVIC->ISPR[0]` (bit 9) và `NVIC->IABR[0]` (bit 9) tại 4 thời điểm: mới nhấn nút, vừa vào ISR, sau lệnh xóa `PR`, và sau khi thoát ISR.
3. Với `NVIC_PRIORITYGROUP_2`, tính giá trị `NVIC->IP[IRQn]` khi `Preemption = 1, Sub = 3`. Xác định thanh ghi `ISER` và vị trí bit của `EXTI15_10_IRQn = 40`.
4. Cho `EXTI->PR = 0x28` (bit 3 và bit 5 bằng `1`). So sánh kết quả của `EXTI->PR = (1UL << 3);` với `EXTI->PR |= (1UL << 3);`.
5. Giải thích lỗi Deadlock khi `EXTI3` (`Preemption = 0`) gọi `HAL_Delay()` trong Callback khi `SysTick` ở mức `15`.
6. Vì sao biến cờ 1 bit (`Event Flag`) có thể làm gộp nhiều sự kiện nhấn nhanh liên tiếp, và vì sao cần `PRIMASK` khi đọc–xóa cờ trong `main()`?

### 5.6.3 Bài tập Debugger và Lập trình phân tầng

- **Debugger bắt buộc:** Hoàn thành **`Q5.1–Q5.3`** (**Bảng 5.10**) và kiểm chứng 5 thanh ghi HAL (**Bảng 5.12**). (`Q5.4`, `Q5.5` tự học/phân tích lỗi).
- **Lập trình phân tầng (3 mức):**
  - **Mức 1 – Bắt buộc (HAL/CubeMX):** Cấu hình 3 nút `PA0` (Rising, Pull-down), `PE3`, `PE4` (Falling, Pull-up) bằng CubeMX + HAL; Callback ghi nhận sự kiện; `main()` chống dội xác nhận ổn định `20 ms` và điều khiển `LED1`/`LED2` (hoặc ứng dụng đếm sự kiện Mục 5.5.2).
  - **Mức 2 – Vận dụng (Đối chiếu CMSIS ↔ HAL):** Cấu hình `PE3 → EXTI3` bằng CMSIS (Mục 5.2.1), đối chiếu giá trị thanh ghi với bản HAL trên Debugger và hoàn thành `Q5.1–Q5.3`.
  - **Mức 3 – Nâng cao *(Tự học)*:** Hoàn thiện `my_exti.h/.c` hỗ trợ vector gộp `EXTI9_5` / `EXTI15_10` (Mục 5.2.3).

| Tiêu chí đánh giá | Trọng tâm đạt yêu cầu |
| :--- | :--- |
| **Cấu hình & Nguyên lý** | Đúng thứ tự `GPIO → SYSCFG → EXTI → NVIC`; phân biệt đúng `EXTI->PR` và `NVIC->ISPR/IABR` |
| **An toàn ISR & Sự kiện** | ISR cực ngắn, xóa W1C đúng chuẩn, không gọi `HAL_Delay()`, xử lý sự kiện an toàn trong `main()` |
| **Kiểm chứng Debugger** | Quan sát và giải thích được `EXTICR`, `FTSR`, `IMR`, `PR`, `ISER`, `IP` |

*Bảng 5.16 – Rubric đánh giá thực hành và vấn đáp Chương 5.*

### 5.6.4 Tài liệu tham khảo
1. STMicroelectronics, *RM0090 Reference Manual (Rev 21)*, Chapter 9 (`SYSCFG`) & Chapter 12 (`Interrupts and events`).
2. STMicroelectronics, *PM0214* (Section 4.3, 4.4) & ARM *DUI 0553A* (Section 2.3, 4.2).
3. STMicroelectronics, *STM32CubeF4 MCU Package (v1.27.x / v1.28.x)* (`stm32f4xx_hal_gpio.c`, `stm32f4xx_hal_cortex.c`).

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab5 - Ngat ngoai EXTI va quan ly ngat NVIC|Lab5: Ngắt ngoài EXTI và quản lý ngắt NVIC (Buổi 07)]]**

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 04: Bộ định thời hệ thống SysTick](Chương%2004%20(Mới)%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 06: Bộ định thời Timers cơ bản và đa năng →](Chương%2006%20(Mới)%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_05 #nvic #exti #syscfg #event_driven #cmsis #hal_driver #debugger
