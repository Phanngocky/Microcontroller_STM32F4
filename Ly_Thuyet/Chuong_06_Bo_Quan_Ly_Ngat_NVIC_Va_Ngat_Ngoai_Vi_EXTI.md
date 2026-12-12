> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 5: Bộ định thời System Tick Timer (SysTick)](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter) →](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md)

---

# Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Chương này trình bày hệ thống ngắt trên STM32F407 theo lộ trình **tổng quát → phân rã → từ riêng đến chung**. Nội dung gồm cơ chế ngắt ARM Cortex-M4, kiến trúc 5 khối **NVIC** (từ một nguồn ngắt đơn đến lồng ngắt), sơ đồ gốc **RM0090 Rev 21** và phân rã 6 khối **EXTI** theo đường đi một ngắt (`PE3 → EXTI3 → NVIC → PA6`). Phần thực thi trình bày lập trình Bare-metal cùng thư viện `my_exti.h/.c`, 5 bài khảo sát Debugger (`Q6.1–Q6.5`), cấu hình STM32CubeMX/HAL, bảng tra cứu theo khối và ứng dụng đa nút nhấn trên Kit F4VE.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, người học có thể:
> 1. Phân biệt thăm dò (Polling) với ngắt (Interrupt); trình bày cơ chế Stacking/Unstacking (tối thiểu 12 chu kỳ ở điều kiện lý tưởng), Tail-Chaining và cách tra Bảng Vector trên Cortex-M4.
> 2. Phân tích 5 khối chức năng của **NVIC** từ một nguồn ngắt đơn (`Enable → Pending → Active`) đến cơ chế lồng ngắt và 5 nhóm ưu tiên (`NVIC_PRIORITYGROUP_0..4`).
> 3. Phân tích 6 khối chức năng **EXTI** theo RM0090 Rev 21, giải thích thứ tự `EXTI_IMR` trước `EXTI_PR` và quy tắc xóa cờ **W1C** (`EXTI->PR = (1UL << x)`, không dùng `|=`).
> 4. Viết chương trình ngắt ngoài bằng thanh ghi CMSIS, đóng gói thư viện `my_exti.h/.c` và thực hiện 5 bài khảo sát Debugger (`Q6.1–Q6.5`) trên Kit F4VE.
> 5. Sử dụng các hàm API HAL (`HAL_GPIO_EXTI_IRQHandler()`, `HAL_GPIO_EXTI_Callback()`, `HAL_NVIC_*`), tránh Deadlock với `SysTick` và kiểm chứng thanh ghi trên SFR View.
> 6. Nhận diện các lỗi thường gặp (Deadlock `HAL_Delay()`, quên `HAL_NVIC_EnableIRQ()`, quên clock `SYSCFGEN`, trùng số chân, sai tên ISR rơi vào `Default_Handler`) và chọn mô hình xử lý ngắt phù hợp.

> [!NOTE] **Kiến thức cần có**
> - Chương 1 & 2: Bản đồ bộ nhớ, Bảng Vector đầu Flash, cấp xung nhịp `AHB1` (GPIO) và `APB2` (`SYSCFG`).
> - Chương 3 & 4: Con trỏ cấu trúc CMSIS, từ khóa `volatile`, thao tác bit, `BSRR` và quy ước cực tính Kit F4VE (`PA6`/`PA7` Active-Low; `PA0` Active-High; `PE3`/`PE4` Active-Low).
> - Chương 5 (Mục 5.3.1 – 5.3.2): Ngắt `SysTick` (`TICK_INT_PRIORITY = 15`), `HAL_GetTick()` và quy tắc không gọi `HAL_Delay()` trong ISR.

---

## 6.1 Kiến trúc hệ thống ngắt NVIC và khối ngắt ngoài EXTI

### 6.1.1 Khái niệm ngắt, Bảng Vector và cơ chế Stacking trên Cortex-M4

Trong phương pháp **thăm dò (Polling)**, CPU liên tục kiểm tra cờ hoặc trạng thái chân trong vòng lặp `while (1)`, gây lãng phí thời gian xử lý và dễ bỏ sót xung ngắn. Với cơ chế **ngắt (Interrupt)**, khi phần cứng phát hiện sự kiện hợp lệ, lõi xử lý tạm dừng luồng chính để chạy hàm phục vụ ngắt **ISR (Interrupt Service Routine)** rồi quay lại đúng lệnh bị gián đoạn (Hình 6.1 và Hình 6.2).

<div align="center">

![Luồng chuyển hướng thực thi từ chương trình chính sang hàm phục vụ ngắt ISR](assets/ch06/fig_06_1_interrupt_flow.png)

*Hình 6.1 – Khái niệm ngắt (Interrupt) và luồng chuyển hướng thực thi sang hàm phục vụ ngắt (ISR) (Minh họa giáo trình STM32F4).*

</div>

<div align="center">

![So sánh phương pháp thăm dò Polling và phương pháp sử dụng ngắt Interrupt](assets/ch06/fig_06_2_polling_vs_interrupt.png)

*Hình 6.2 – So sánh trực quan phương pháp thăm dò (Polling) và phương pháp ngắt (Interrupt) (Minh họa giáo trình STM32F4).*

</div>

Trên ARM Cortex-M4, mọi sự kiện cắt ngang CPU gọi chung là **ngoại lệ (Exception)** gồm hai nhóm. Nhóm **Ngoại lệ hệ thống** phát sinh trong lõi (`IRQn` từ `-15` đến `-1` như `Reset`, `NMI`, `HardFault`, `SysTick`). Nhóm **Ngắt ngoại vi** phát sinh từ các khối ngoại vi trên chip (`IRQn` từ `0` đến `81` trên STM32F407, gồm 82 kênh ngắt).

Khi chấp nhận một ngắt, phần cứng lõi thực hiện tự động 4 bước (tham chiếu **ARM DUI 0553A, Mục 2.3** và **ST PM0214**):
1. **Lưu ngữ cảnh phần cứng (Hardware Stacking):** Đẩy 8 thanh ghi (`R0–R3`, `R12`, `LR`, `PC`, `xPSR`) vào Stack với độ trễ **tối thiểu 12 chu kỳ xung nhịp** trong điều kiện lý tưởng (bộ nhớ không wait state). Trên thực tế khi đo ở `168 MHz` (5 Flash wait state, lệnh nhiều chu kỳ đang chạy dở hoặc có ngữ cảnh FPU), độ trễ vào ISR sẽ lớn hơn 12 chu kỳ.
2. **Tra Bảng Vector ngắt (Vector Table):** Đọc địa chỉ hàm ISR tại ô nhớ `VTOR + 4 × Exception_Number` ở đầu Flash (`Offset = 0x40 + 4 × IRQn` với ngắt ngoại vi) rồi nạp vào thanh ghi `PC`.
3. **Khôi phục ngữ cảnh (Unstacking):** Khi gặp lệnh thoát ISR (`BX LR` với mã đặc biệt `EXC_RETURN`, ví dụ `0xFFFFFFF9` khi ngắt Thread dùng MSP không có FPU), phần cứng tự lấy lại 8 thanh ghi từ Stack để quay về `main()`.
4. **Tối ưu chuyển tiếp (Tail-Chaining & Late Arrival):** Nếu một ngắt khác đã chờ sẵn ngay khi ISR hiện tại kết thúc, **Tail-Chaining** bỏ qua bước Unstacking–Stacking thừa để chuyển sang ISR kế tiếp trong khoảng **6 chu kỳ** (lý tưởng). Nếu một ngắt ưu tiên cao hơn đến trong lúc đang Stacking cho ngắt thấp hơn, **Late Arrival** cho phép phục vụ ngắt ưu tiên cao trước.

| `IRQn` | Offset Vector | Tên hàm ISR chuẩn CMSIS | Nguồn sự kiện tiêu biểu |
| :-: | :-: | :--- | :--- |
| `-15` | `0x0000 0004` | `Reset_Handler` | Khởi động lại hệ thống |
| `-14` | `0x0000 0008` | `NMI_Handler` | Ngắt không che được (ví dụ sự cố CSS mất HSE) |
| `-13` | `0x0000 000C` | `HardFault_Handler` | Lỗi truy cập phần cứng / ngoại lệ nghiêm trọng |
| `-1` | `0x0000 003C` | `SysTick_Handler` | Ngắt định thời lõi `1 ms` (HAL Time-Base, Chương 5) |
| `6..10` | `0x0058–0x0068` | `EXTI0_IRQHandler` … `EXTI4_IRQHandler` | 5 đường ngắt ngoài riêng lẻ `EXTI0` đến `EXTI4` |
| `23` | `0x009C` | `EXTI9_5_IRQHandler` | Vector gộp cho 5 đường `EXTI5` đến `EXTI9` |
| `40` | `0x00E0` | `EXTI15_10_IRQHandler` | Vector gộp cho 6 đường `EXTI10` đến `EXTI15` |
| `28, 37` | `0x00B0, 0x00D4` | `TIM2_IRQHandler`, `USART1_IRQHandler` | Ví dụ Timer (Ch. 7) và UART (Ch. 12) |
| `31, 35` | `0x00BC, 0x00CC` | `I2C1_EV_IRQHandler`, `SPI1_IRQHandler` | Ví dụ bus truyền thông *(học ở học phần ghép nối)* |

*Bảng 6.1 – Các vector ngoại lệ hệ thống và vector ngắt ngoại vi tiêu biểu trên STM32F407 (Phỏng theo RM0090 Rev 21, Chapter 12, Table 62). Chi tiết 23 đường EXTI trình bày ở Mục 6.1.3.*

### 6.1.2 Kiến trúc 5 khối NVIC: từ một nguồn ngắt đơn đến lồng ngắt

**NVIC (Nested Vectored Interrupt Controller)** nằm ngay trong lõi Cortex-M4 (vùng SCS từ `0xE000 E100`). Để đi từ đơn giản đến phức tạp, ta xét trường hợp **chỉ có một nguồn ngắt và một mức ưu tiên** (ví dụ `EXTI3_IRQn = 9`, `Preemption = 1`). Nguồn ngắt này đi qua 3 trạng thái trên sơ đồ 5 khối NVIC (Hình 6.3):

1. **Cho phép (`Enable` – Khối ①):** Ghi `1` vào bit `9` của `NVIC->ISER[0]` (`IRQn / 32 = 0`, `IRQn % 32 = 9`) để mở kênh ngắt; muốn đóng lại ghi `1` vào `NVIC->ICER[0]`.
2. **Chờ phục vụ (`Pending` – Khối ②):** Khi ngoại vi gửi yêu cầu (hoặc phần mềm ghi `NVIC->ISPR[0]`), cờ Pending của kênh `9` dựng lên `1` để chờ CPU tiếp nhận.
3. **Đang phục vụ (`Active` – Khối ③):** Ngay khi CPU nhảy vào `EXTI3_IRQHandler()`, cờ Pending tự xóa và bit `9` của thanh ghi chỉ đọc `NVIC->IABR[0]` dựng lên `1` cho tới khi thoát ISR.

<div align="center">

![Sơ đồ phân rã 5 khối chức năng của bộ quản lý ngắt NVIC trên Cortex-M4](assets/ch06/fig_06_nvic_5blocks.png)

*Hình 6.3 – Sơ đồ phân rã 5 khối chức năng **①–⑤** của bộ quản lý ngắt NVIC trên STM32F407 (Phỏng theo ST PM0214, Mục 4.3 và ARM DUI 0553A, Mục 4.2).*

</div>

Bảng 6.2 đối chiếu trực tiếp 5 khối **①–⑤** trên Hình 6.3 xuống thanh ghi CMSIS và hàm HAL tương ứng:

| Khối (Hình 6.3) | Thanh ghi phần cứng NVIC / SCB | Hàm CMSIS (`core_cm4.h`) | Hàm STM32Cube HAL |
| :---: | :--- | :--- | :--- |
| **① Cho phép / cấm** | `NVIC->ISER[0..2]`, `NVIC->ICER[0..2]` | `NVIC_EnableIRQ()`, `NVIC_DisableIRQ()` | `HAL_NVIC_EnableIRQ()`, `HAL_NVIC_DisableIRQ()` |
| **② Chờ (Pending)** | `NVIC->ISPR[0..2]`, `NVIC->ICPR[0..2]` | `NVIC_SetPendingIRQ()`, `NVIC_ClearPendingIRQ()` | `HAL_NVIC_SetPendingIRQ()`, `HAL_NVIC_ClearPendingIRQ()` |
| **③ Đang phục vụ (Active)** | `NVIC->IABR[0..2]` (chỉ đọc) | `NVIC_GetActive()` | `HAL_NVIC_GetActive()` |
| **④ Mức ưu tiên & nhóm** | `NVIC->IP[0..81]` (bit `[7:4]`), `SCB->AIRCR.PRIGROUP` | `NVIC_SetPriority()`, `NVIC_EncodePriority()`, `NVIC_SetPriorityGrouping()` | `HAL_NVIC_SetPriority()`, `HAL_NVIC_SetPriorityGrouping()` |
| **⑤ Bộ phân xử (Arbiter)** | Mạch phần cứng nội vi NVIC | *Tự động bằng phần cứng* | *Tự động bằng phần cứng* |

*Bảng 6.2 – Bảng đối chiếu 5 khối kiến trúc NVIC (**①–⑤**) với thanh ghi phần cứng, CMSIS và HAL.*

**Mở rộng sang nhiều nguồn ngắt (Khối ④ và Khối ⑤):** Trên STM32F407, mỗi kênh dùng **4 bit cao `[7:4]`** trong `NVIC->IP[IRQn]` tạo `16` mức ưu tiên (`0` đến `15`). Quy tắc cốt lõi là **số càng nhỏ thì ưu tiên càng cao** (`0` cao nhất, `15` thấp nhất).

- **Hai ngắt cùng Preemption:** Không bao giờ chen ngang nhau. Nếu hai ngắt cùng đang Pending, bộ phân xử (Khối ⑤) chọn ngắt có **Sub-priority** nhỏ hơn; nếu vẫn bằng nhau, ngắt có số `IRQn` nhỏ hơn chạy trước.
- **Hai ngắt khác Preemption (Lồng ngắt – Nested Interrupt):** Khi một ISR ưu tiên thấp đang chạy mà có ngắt có Preemption nhỏ hơn đến, Khối ⑤ cho ngắt ưu tiên cao **chen ngang** ngay. Xong ISR ưu tiên cao, CPU quay lại hoàn tất ISR cũ (Hình 6.4).

<div align="center">

![Cơ chế lồng ngắt Nested Interrupt giữa các mức ưu tiên trong NVIC](assets/ch06/fig_06_4_nested_interrupt.png)

*Hình 6.4 – Cơ chế lồng ngắt (Nested Interrupt) khi có hai nguồn ngắt khác mức Preemption Priority (Minh họa giáo trình STM32F4).*

</div>

Trường `PRIGROUP [10:8]` trong thanh ghi `SCB->AIRCR` chia 4 bit ưu tiên thành hai phần (Hình 6.5 và Bảng 6.3). Ví dụ ở nhóm 2 (`PRIGROUP = 0x5`, 2 bit Preemption và 2 bit Sub), mức `Preemption = 1, Sub = 3` tạo thành `0b0111` dịch lên 4 bit cao → ghi `0x70` vào `NVIC->IP[IRQn]`. Khi cần khóa tạm mọi ngắt che được cho đoạn mã găng (Critical Section), dùng cặp lệnh tác động cờ `PRIMASK`: `__disable_irq()` và `__enable_irq()`.

<div align="center">

![Cấu trúc byte ưu tiên NVIC->IP dùng 4 bit cao và phân nhóm PRIGROUP](assets/ch06/fig_06_5_nvic_ip_prigroup.png)

*Hình 6.5 – Cấu trúc byte ưu tiên `NVIC->IP[IRQn]` (4 bit cao `[7:4]`) và cơ chế phân nhóm `PRIGROUP` (Phỏng theo ST PM0214, Mục 4.3).*

</div>

| Macro HAL (`PriorityGroup`) | `PRIGROUP` | Bit Preemption | Bit Sub-priority | Số mức Preemption × Sub | Ghi chú |
| :--- | :-: | :-: | :-: | :-: | :--- |
| `NVIC_PRIORITYGROUP_0` | `0x7` | `0` | `4` | `1 × 16` | Không lồng ngắt |
| `NVIC_PRIORITYGROUP_1` | `0x6` | `1` | `3` | `2 × 8` | 2 mức chen ngang |
| `NVIC_PRIORITYGROUP_2` | `0x5` | `2` | `2` | `4 × 4` | Cân bằng 4 × 4 |
| `NVIC_PRIORITYGROUP_3` | `0x4` | `3` | `1` | `8 × 2` | 8 mức chen ngang |
| `NVIC_PRIORITYGROUP_4` | `0x3` | `4` | `0` | `16 × 1` | **Mặc định của `HAL_Init()`** (Chương 5, Mục 5.3.1) |

*Bảng 6.3 – Năm nhóm phân chia độ ưu tiên (Priority Grouping) trên STM32F407.*

### 6.1.3 Kiến trúc khối EXTI, đường đi một ngắt và hệ thống thanh ghi

Dòng STM32F407 có tối đa **140 chân I/O** (gói LQFP176), riêng vi điều khiển STM32F407VET6 gói **LQFP100** trên Kit F4VE đưa ra **82 chân I/O khả dụng** (xem Chương 4). Thay vì cấp 82 kênh NVIC riêng cho từng chân GPIO, STM32 dùng khối trung gian **SYSCFG** kết hợp bộ điều khiển ngắt/sự kiện ngoài **EXTI** gồm **23 đường** (`EXTI0–EXTI15` cho GPIO và `EXTI16–EXTI22` cho nguồn nội bộ như PVD, RTC, USB, Ethernet).

Cấu trúc phần cứng của khối EXTI được trình bày trên **Hình 6.6** (phỏng theo **RM0090 Rev 21, Figure 41**):

<div align="center">

![Sơ đồ khối phần cứng bộ điều khiển ngắt và sự kiện ngoài EXTI phỏng theo RM0090 Rev 21 Figure 41](assets/ch06/fig_06_6_exti_block_diagram.png)

*Hình 6.6 – Sơ đồ khối phần cứng tổng quát của bộ điều khiển ngắt và sự kiện ngoài EXTI (Phỏng theo RM0090 Rev 21, Chapter 12, Figure 41 – "External interrupt/event controller block diagram").*

</div>

Ta phân rã sơ đồ Hình 6.6 kết hợp bộ ghép kênh SYSCFG thành **6 khối chức năng ①–⑥** trên **Hình 6.7**. Sơ đồ theo dõi trọn đường đi của một ngắt đơn giản nhất trên Kit F4VE: nhấn **`K1` (`PE3`, sườn xuống) → `EXTI3` → `NVIC` → đảo `LED1` (`PA6`)**:

<div align="center">

![Sơ đồ phân rã 6 khối EXTI và đường đi một ngắt từ chân PE3 qua EXTI3 tới NVIC và LED PA6](assets/ch06/fig_06_exti_6blocks.png)

*Hình 6.7 – Sơ đồ phân rã 6 khối **①–⑥** và đường đi một ngắt đơn giản nhất trên Kit F4VE (`K1 / PE3 → EXTI3 → NVIC → LED1 / PA6`) (Phỏng theo RM0090 Rev 21, Figure 41 và Figure 42).*

</div>

Quan sát Hình 6.6 và Hình 6.7, tín hiệu đi tuần tự qua 6 khối có quan hệ chặt chẽ với nhau:
- **Khối ① – Bộ ghép kênh SYSCFG (`SYSCFG->EXTICR[0..3]`):** Chọn đúng 1 cổng (`A..I`) nối vào mỗi đường `EXTI0..15` (4 bit/đường; bắt buộc bật clock `RCC->APB2ENR.SYSCFGEN` trước). Do cơ chế ghép kênh này, **không thể dùng đồng thời hai chân cùng số thứ tự khác cổng** (như `PA3` và `PE3` cùng tranh `EXTI3`). Các đường nội `EXTI16–EXTI22` không qua Khối ①.
- **Khối ② – Mạch dò sườn (`EXTI->RTSR`, `EXTI->FTSR`):** So sánh chuyển mức từ Khối ① để phát xung khi gặp sườn lên (`RTSR`), sườn xuống (`FTSR`) hoặc cả hai. Với nút `K1` Active-Low (`PE3`), ta bật `FTSR[3] = 1`.
- **Khối ③ – Cổng `OR` hợp nhất & `SWIER`:** Hợp nhất sườn phần cứng từ Khối ② với bit kích ngắt phần mềm `EXTI->SWIER`, rồi rẽ sang Khối ④ (ngắt) và Khối ⑥ (sự kiện).
- **Khối ④ – Cổng `AND` mặt nạ ngắt (`EXTI->IMR`):** Theo đúng **RM0090 Rev 21, Figure 41**, cổng `AND` với `EXTI_IMR` nằm **trước** thanh ghi cờ chờ `EXTI_PR`. Khi `IMR[x] = 1`, tín hiệu từ Khối ③ đi qua để chốt vào Khối ⑤; khi `IMR[x] = 0`, nhánh ngắt bị chặn.
- **Khối ⑤ – Thanh ghi cờ chờ `EXTI->PR` (`rc_w1` / W1C):** Chốt bit `PR[x] = 1` và xuất yêu cầu ngắt trực tiếp sang **NVIC** (`EXTI3_IRQn = 9`). Phần mềm phải xóa cờ bằng phép gán trực tiếp `EXTI->PR = (1UL << x);` (tự động xóa luôn bit `SWIER[x]` nếu được kích bằng phần mềm).
- **Khối ⑥ – Nhánh sự kiện (`EXTI->EMR`):** Cổng `AND` với `EXTI_EMR` dẫn tới bộ phát xung sự kiện để đánh thức lõi từ chế độ ngủ `WFE` mà không dựng cờ `PR` và không gọi ISR.

Bảng 6.4 tổng hợp đối chiếu 6 khối EXTI với thanh ghi phần cứng và thư viện HAL:

| Khối (Hình 6.7) | Thanh ghi và bit liên quan | Hàm / Macro STM32Cube HAL |
| :---: | :--- | :--- |
| **① Ghép kênh SYSCFG** | `SYSCFG->EXTICR[0..3]` (`PE3` → `EXTICR[0][15:12] = 0x4`); cần `RCC->APB2ENR.SYSCFGEN` | `HAL_GPIO_Init()` với `GPIO_MODE_IT_*` (tự bật `SYSCFGEN` và ghi `EXTICR`) |
| **② Dò sườn** | `EXTI->RTSR` (`+0x08`), `EXTI->FTSR` (`+0x0C`) | `GPIO_MODE_IT_RISING`, `_FALLING`, `_RISING_FALLING` |
| **③ OR & Ngắt phần mềm** | `EXTI->SWIER` (`+0x10`) | `__HAL_GPIO_EXTI_GENERATE_SWIT(line)` |
| **④ Mặt nạ ngắt** | `EXTI->IMR` (`+0x00`) | `HAL_GPIO_Init()` (mở `IMR`), `HAL_GPIO_DeInit()` (xóa `IMR`) |
| **⑤ Cờ chờ ngắt (W1C)** | `EXTI->PR` (`+0x14`, `rc_w1`) | `__HAL_GPIO_EXTI_GET_IT()`, `__HAL_GPIO_EXTI_CLEAR_IT()`, `HAL_GPIO_EXTI_IRQHandler()` |
| **⑥ Nhánh sự kiện** | `EXTI->EMR` (`+0x04`) | `GPIO_MODE_EVT_RISING`, `_FALLING`, `_RISING_FALLING` |
| **Sang NVIC** | `NVIC->ISER`, `ISPR`, `IABR`, `IP` | `HAL_NVIC_SetPriority()`, `HAL_NVIC_EnableIRQ()` |

*Bảng 6.4 – Bảng đối chiếu 6 khối chức năng EXTI (**①–⑥**) giữa sơ đồ RM0090 Rev 21, thanh ghi CMSIS và HAL.*

#### Chi tiết thanh ghi trọng tâm theo khối (RM0090 Rev 21, Chapter 9 & Chapter 12 – Table 64)

- **Thanh ghi ghép kênh `SYSCFG->EXTICR[0..3]` (Khối ①):** Thanh ghi chứa đường `pin` là `EXTICR[pin / 4]`, nhóm 4 bit tại `(pin % 4) * 4`, mã cổng `0000 = PA`, `0001 = PB`, `0010 = PC`, `0011 = PD`, `0100 = PE` (Hình 6.8). Với `PE3`: `EXTICR[0]`, bit `[15:12] = 0x4`.

<div align="center">

![Bản đồ bit thanh ghi ghép kênh SYSCFG_EXTICR1 ánh xạ cổng GPIO vào EXTI0 đến EXTI3](assets/ch06/fig_06_8_syscfg_exticr1.png)

*Hình 6.8 – Cấu trúc thanh ghi ghép kênh `SYSCFG_EXTICR1` thuộc Khối ① (Phỏng theo RM0090 Rev 21, Chapter 9, Mục 9.2.3).*

</div>

- **Thanh ghi cờ chờ `EXTI->PR` (Khối ⑤, `+0x14`, cơ chế W1C – Hình 6.9):** Đọc ra `1` khi có yêu cầu ngắt hợp lệ trên đường tương ứng; ghi `1` để xóa bit đó về `0` (ghi `0` không làm đổi trạng thái bit).

<div align="center">

![Bản đồ bit thanh ghi cờ chờ ngắt EXTI_PR cơ chế Write-1-to-Clear rc_w1](assets/ch06/fig_06_9_exti_pr.png)

*Hình 6.9 – Cấu trúc thanh ghi cờ chờ ngắt `EXTI_PR` (`rc_w1`) thuộc Khối ⑤ (Phỏng theo RM0090 Rev 21, Chapter 12, Mục 12.3.6).*

</div>

> [!CAUTION] **Tuyệt đối không dùng `EXTI->PR |= (1UL << x);` khi xóa cờ ngắt!**
> Phép `|=` đọc tất cả các bit đang bằng `1` trong `EXTI->PR` rồi ghi ngược lại `1`, làm **xóa oan cờ ngắt của các đường EXTI khác đang chờ phục vụ**. Luôn dùng phép gán trực tiếp `EXTI->PR = (1UL << x);`.

---

## 6.2 Lập trình NVIC & EXTI bằng thanh ghi và đóng gói thư viện CMSIS

### 6.2.1 Điều khiển ngắt ngoài EXTI

Vận dụng lập trình Bare-metal hoàn chỉnh để triển khai đường đi 6 khối trên Hình 6.7 cho Kit F4VE: nút nhấn **`K1` (`PE3`, Active-Low, Pull-up, sườn xuống `FTSR`)** kích `EXTI3` (`Preemption = 1, Sub = 0`) đảo **LED1 (`D1 – PA6`, Active-Low)**. Chương trình nạp sẵn `GPIOA->BSRR = (1UL << 6)` trước khi chuyển `PA6` sang Output để tránh lóe sáng LED giả (Chương 4) và dùng `BSRR` khi đảo trạng thái trong ISR:

```c
#include "stm32f4xx.h"

volatile uint32_t g_exti3_count = 0U;        /* Biến chia sẻ với ISR bắt buộc có volatile */

static void EXTI3_BareMetal_Init(void) {
    /* 1. Cấp clock GPIOA, GPIOE (AHB1) và SYSCFG (APB2 — bắt buộc trước khi ghi EXTICR!) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_GPIOEEN;
    RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN;
    (void)RCC->APB2ENR;

    /* 2. PA6 (LED1 Active-Low): nạp sẵn mức TẮT (3,3 V) qua BSRR trước khi sang Output */
    GPIOA->BSRR    = (1UL << 6);
    GPIOA->MODER   = (GPIOA->MODER & ~(0x3UL << 12)) | (0x1UL << 12);
    GPIOA->OTYPER &= ~(1UL << 6);
    GPIOA->OSPEEDR &= ~(0x3UL << 12);

    /* 3. PE3 (Nút K1 Active-Low): Input (00) + Pull-up nội (01) */
    GPIOE->MODER  &= ~(0x3UL << 6);
    GPIOE->PUPDR   = (GPIOE->PUPDR & ~(0x3UL << 6)) | (0x1UL << 6);

    /* 4. Khối ① (SYSCFG): ánh xạ Port E (mã 0x4) vào EXTI3 (EXTICR[0], bit [15:12]) */
    SYSCFG->EXTICR[0] = (SYSCFG->EXTICR[0] & ~(0xFUL << 12)) | (0x4UL << 12);

    /* 5. Khối ②, ④, ⑤ (EXTI3): bắt sườn xuống, xóa cờ cũ (W1C) rồi mở mặt nạ IMR */
    EXTI->RTSR &= ~(1UL << 3);
    EXTI->FTSR |=  (1UL << 3);
    EXTI->PR    =  (1UL << 3);               /* W1C: gán trực tiếp, KHÔNG dùng |= */
    EXTI->IMR  |=  (1UL << 3);

    /* 6. NVIC (Khối ①, ②, ④): nhóm 4 (PRIGROUP = 3), Preemption = 1, mở kênh EXTI3 */
    NVIC_SetPriorityGrouping(3U);
    NVIC_SetPriority(EXTI3_IRQn, NVIC_EncodePriority(3U, 1U, 0U));
    NVIC_ClearPendingIRQ(EXTI3_IRQn);
    NVIC_EnableIRQ(EXTI3_IRQn);
}

void EXTI3_IRQHandler(void) {
    if ((EXTI->PR & (1UL << 3)) != 0U) {
        EXTI->PR = (1UL << 3);               /* Khối ⑤: Xóa cờ W1C tránh lặp ngắt vô hạn */
        g_exti3_count++;
        /* Đảo PA6 bằng BSRR (tránh dùng ODR ^= dễ xung đột nếu nhiều ISR cùng ghi ODR) */
        if ((GPIOA->ODR & (1UL << 6)) != 0U) {
            GPIOA->BSRR = (1UL << (6U + 16U)); /* Kéo PA6 xuống 0 V (Sáng) */
        } else {
            GPIOA->BSRR = (1UL << 6U);         /* Đẩy PA6 lên 3,3 V (Tắt) */
        }
    }
}
```

### 6.2.2 Đóng gói thư viện EXTI mức CMSIS

Phục vụ bài tập Mức 3 tự xây dựng thư viện không dùng HAL, cặp tệp `my_exti.h/.c` dưới đây đóng gói quy trình cấu hình 6 khối EXTI, NVIC và đăng ký hàm phản hồi qua con trỏ hàm:

```c
/* ==================== FILE: my_exti.h ==================== */
#ifndef MY_EXTI_H
#define MY_EXTI_H

#include "stm32f4xx.h"

typedef enum { MY_EXTI_RISING = 1, MY_EXTI_FALLING = 2, MY_EXTI_BOTH = 3 } MyExtiEdge_t;
typedef void (*MyExtiCallback_t)(uint8_t pin);

void MyEXTI_Init(GPIO_TypeDef *port, uint8_t pin, MyExtiEdge_t edge,
                 uint32_t prio, MyExtiCallback_t cb);

#endif /* MY_EXTI_H */
```

```c
/* ==================== FILE: my_exti.c ==================== */
#include "my_exti.h"

static MyExtiCallback_t s_callbacks[16] = {0};

static uint8_t get_port_code(GPIO_TypeDef *port) {
    if (port == GPIOA) return 0U;
    if (port == GPIOB) return 1U;
    if (port == GPIOC) return 2U;
    if (port == GPIOD) return 3U;
    return 4U; /* GPIOE */
}

static IRQn_Type get_exti_irqn(uint8_t pin) {
    if (pin == 0U) return EXTI0_IRQn;
    if (pin == 1U) return EXTI1_IRQn;
    if (pin == 2U) return EXTI2_IRQn;
    if (pin == 3U) return EXTI3_IRQn;
    if (pin == 4U) return EXTI4_IRQn;
    return (pin <= 9U) ? EXTI9_5_IRQn : EXTI15_10_IRQn;
}

void MyEXTI_Init(GPIO_TypeDef *port, uint8_t pin, MyExtiEdge_t edge,
                 uint32_t prio, MyExtiCallback_t cb) {
    if (pin > 15U) { return; }
    s_callbacks[pin] = cb;

    RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN;
    (void)RCC->APB2ENR;

    uint8_t  idx   = pin / 4U;
    uint32_t shift = (uint32_t)(pin % 4U) * 4U;
    SYSCFG->EXTICR[idx] = (SYSCFG->EXTICR[idx] & ~(0xFUL << shift))
                        | ((uint32_t)get_port_code(port) << shift);

    uint32_t mask = (1UL << pin);
    EXTI->RTSR = (edge & MY_EXTI_RISING)  ? (EXTI->RTSR | mask) : (EXTI->RTSR & ~mask);
    EXTI->FTSR = (edge & MY_EXTI_FALLING) ? (EXTI->FTSR | mask) : (EXTI->FTSR & ~mask);
    EXTI->PR   = mask;
    EXTI->IMR |= mask;

    IRQn_Type irqn = get_exti_irqn(pin);
    NVIC_SetPriority(irqn, prio);
    NVIC_ClearPendingIRQ(irqn);
    NVIC_EnableIRQ(irqn);
}

/* Ví dụ vector EXTI3 gọi Callback đã đăng ký (tương tự cho EXTI0..4, 9_5, 15_10) */
void EXTI3_IRQHandler(void) {
    if ((EXTI->PR & (1UL << 3)) != 0U) {
        EXTI->PR = (1UL << 3);
        if (s_callbacks[3] != 0) { s_callbacks[3](3U); }
    }
}
```

### 6.2.3 Năm bài khảo sát NVIC và EXTI trực tiếp trên Debugger (`Q6.1–Q6.5`)

Thực hiện 5 bài khảo sát ở Bảng 6.5 trên **Keil MDK** (*Watch, System Viewer → SYSCFG / EXTI / NVIC*) hoặc **STM32CubeIDE** (*Live Expressions, SFRs / Memory*) để kiểm chứng thực tế từng khối phần cứng:

| Bài | Khối quan sát | Thiết lập & Các bước thực hiện | Giá trị mong đợi & Câu hỏi giải thích |
| :-: | :-: | :--- | :--- |
| **Q6.1** | **EXTI ①, ②, ④; NVIC ①** | Chạy từng bước `EXTI3_BareMetal_Init()` (Mục 6.2.1); sau mỗi bước đọc `RCC->APB2ENR`, `SYSCFG->EXTICR[0]`, `EXTI->RTSR/FTSR/IMR`, `NVIC->ISER[0]`. | `APB2ENR[14] = 1`; `EXTICR[0][15:12] = 0x4`; `FTSR[3] = 1`, `RTSR[3] = 0`; `IMR[3] = 1`; `ISER[0][9] = 1`. |
| **Q6.2** | **EXTI ⑤; NVIC ③** | Đặt breakpoint dòng đầu `EXTI3_IRQHandler()`; nhấn `K1` (`PE3`); đọc `EXTI->PR`, `SCB->ICSR.VECTACTIVE`, `NVIC->IABR[0]`, rồi chạy qua dòng xóa cờ. | Khi vừa vào ISR: `PR[3] = 1`, `VECTACTIVE = 25` (`16 + IRQn 9`), `IABR[0][9] = 1`. Sau `EXTI->PR = (1UL << 3)`: `PR[3]` về `0`. |
| **Q6.3** | **EXTI ③, ④, ⑤** | Đặt `EXTI->IMR[3] = 0` rồi nhấn `K1`; tiếp theo ghi `EXTI->SWIER[3] = 1`; quan sát `EXTI->PR[3]` và `EXTI->SWIER[3]` trước và sau khi bật lại `IMR[3] = 1`. | Đối chiếu trực tiếp với RM0090 Rev 21 Figure 41 (cổng `AND(IMR)` trước `PR`): ghi nhận `PR[3]` khi `IMR = 0` và xác nhận `SWIER[3]` tự xóa về `0` khi xóa `PR[3]`. |
| **Q6.4** | **Lõi Cortex-M4 (Stacking)** | Tại breakpoint đầu `EXTI3_IRQHandler()`, mở cửa sổ *Memory* tại địa chỉ `SP` (`MSP`) đọc 8 từ 32-bit đầu tiên và đọc thanh ghi `LR`. | 8 từ đúng thứ tự: `R0, R1, R2, R3, R12, LR, PC, xPSR`. `LR = 0xFFFFFFF9` (Thread dùng MSP, FPU không hoạt động; hoặc `0xFFFFFFE9` nếu FPU đang hoạt động). |
| **Q6.5** | **NVIC ④, ⑤ (Deadlock)** | Trên dự án HAL gọi `HAL_Delay(100)` trong `HAL_GPIO_EXTI_Callback()` cho `PE3`, thử 3 cặp ưu tiên `(SysTick, EXTI3) = (0, 1)`, `(0, 0)`, `(1, 0)`; theo dõi `uwTick` và `NVIC->IABR[0]`. | `(0, 1)`: `uwTick` tiếp tục tăng, chương trình chạy. `(0, 0)` và `(1, 0)`: `uwTick` đứng yên, treo trong `HAL_Delay()`. Xác nhận bằng `NVIC_GetPriority(SysTick_IRQn)`. |

*Bảng 6.5 – Năm bài khảo sát thực nghiệm thanh ghi NVIC và EXTI trên Debugger (`Q6.1–Q6.5`).*

---

## 6.3 Cấu hình CubeMX và lập trình NVIC/EXTI bằng STM32Cube HAL

### 6.3.1 Cấu hình trên STM32CubeMX và luồng ánh xạ 3 lớp HAL EXTI

Trên STM32CubeMX, cấu hình nút `K1` (`PE3`, Kit F4VE) làm ngắt ngoài gồm đúng 2 bước:
1. **Pinout & GPIO (`PE3 = GPIO_EXTI3`):** Chọn *External Interrupt Mode with Falling edge trigger detection*, *Pull-up* (Hình 6.10).
2. **NVIC (`System Core → NVIC`):** Tích **Enabled** cho `EXTI line3 interrupt` và đặt `Preemption Priority = 1, Sub Priority = 0` (Hình 6.11). Lưu ý: **quên tích Enabled trong bảng NVIC thì ngắt sẽ không chạy dù đã cấu hình chân**.

<div align="center">

![Cấu hình chân PE3 chế độ GPIO_EXTI3 bắt sườn xuống và trở kéo lên trên STM32CubeMX](assets/ch06/cubemx_exti3_pin.png)

*Hình 6.10 – Cấu hình chân `PE3` (`GPIO_EXTI3`, bắt sườn xuống, Pull-up) trên STM32CubeMX (Nguồn: Chụp giao diện STM32CubeMX v6.x).*

</div>

<div align="center">

![Kích hoạt kênh ngắt EXTI line3 interrupt và đặt mức ưu tiên trong bảng NVIC trên STM32CubeMX](assets/ch06/cubemx_exti3_nvic.png)

*Hình 6.11 – Kích hoạt kênh ngắt và phân bổ ưu tiên `EXTI line3 interrupt` trong bảng NVIC (Nguồn: Chụp giao diện STM32CubeMX v6.x).*

</div>

Luồng ánh xạ 3 lớp từ hàm khởi tạo HAL xuống thanh ghi phần cứng (`APB2ENR`, `EXTICR`, `FTSR`, `IMR`, `ISER`) và chuỗi xử lý khi xảy ra ngắt (`EXTI3_IRQHandler` → `HAL_GPIO_EXTI_IRQHandler` → `__weak HAL_GPIO_EXTI_Callback`) được tổng hợp trên Hình 6.12:

<div align="center">

![Luồng ánh xạ 3 lớp HAL EXTI và NVIC trên STM32F407](assets/ch06/fig_06_hal_exti_callback_flow.png)

*Hình 6.12 – Luồng ánh xạ 3 lớp của cơ chế ngắt ngoài HAL EXTI/NVIC trên STM32F407: pha khởi tạo và pha vận hành Callback an toàn (Tự vẽ theo mã nguồn STM32CubeF4 HAL).*

</div>

### 6.3.2 Triển khai `HAL_GPIO_EXTI_Callback()`, chống dội và phòng tránh Deadlock

Trong `stm32f4xx_it.c`, CubeMX gọi `HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_3);`. Hàm này tự kiểm tra `EXTI->PR`, **xóa cờ đúng chuẩn W1C (`EXTI->PR = GPIO_Pin;`)** rồi gọi hàm phản hồi `__weak HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin)`. Vì mọi đường EXTI dùng chung một Callback duy nhất, ta phân luồng bằng `switch (GPIO_Pin)` trên chính 3 nút nhấn có sẵn của Kit F4VE (`WK_UP = PA0`, `K1 = PE3`, `K0 = PE4`) và lọc dội bằng `HAL_GetTick()`:

```c
#define EXTI_DEBOUNCE_MS  20U

volatile uint8_t  g_k1_event  = 0U;          /* Cờ sự kiện trao đổi giữa ISR và main() */
volatile uint8_t  g_k0_event  = 0U;
volatile uint8_t  g_wk_event  = 0U;

void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
    static uint32_t t_pa0 = 0U, t_pe3 = 0U, t_pe4 = 0U;
    uint32_t now = HAL_GetTick();

    switch (GPIO_Pin) {
        case GPIO_PIN_0:                     /* WK_UP (PA0, EXTI0 – Rising) */
            if ((now - t_pa0) >= EXTI_DEBOUNCE_MS) { t_pa0 = now; g_wk_event = 1U; }
            break;
        case GPIO_PIN_3:                     /* K1 (PE3, EXTI3 – Falling) */
            if ((now - t_pe3) >= EXTI_DEBOUNCE_MS) { t_pe3 = now; g_k1_event = 1U; }
            break;
        case GPIO_PIN_4:                     /* K0 (PE4, EXTI4 – Falling) */
            if ((now - t_pe4) >= EXTI_DEBOUNCE_MS) { t_pe4 = now; g_k0_event = 1U; }
            break;
        default:
            break;
    }
}
```

> [!WARNING] **Cảnh báo Deadlock với `HAL_Delay()` và quy tắc cấu hình ưu tiên `SysTick`:**
> Ở cấu hình mặc định của HAL (Chương 5, Mục 5.3.1), `TICK_INT_PRIORITY = 15` (ưu tiên thấp nhất). Vì vậy **mọi ngắt có Preemption từ `0` đến `15`** (kể cả mức `15`, vì hai ngắt cùng mức không chen ngang nhau) nếu gọi `HAL_Delay()` bên trong ISR đều làm `uwTick` đứng yên và **treo vĩnh viễn** (minh họa trực quan trên **Hình 6.13**).
> - **Cách chuẩn khuyến nghị:** Tuyệt đối không gọi `HAL_Delay()` trong ISR/Callback; chỉ bật cờ `volatile` và xử lý trong `main()`.
> - **Nếu bắt buộc nâng ưu tiên `SysTick` (ví dụ cho thí nghiệm Q6.5):** `SysTick` phải có số Preemption **nhỏ hơn hẳn** ngắt đang gọi (ví dụ `SysTick = 0`, `EXTI3 = 1`). Chỉnh trực tiếp `TICK_INT_PRIORITY` trong `stm32f4xx_hal_conf.h` (hoặc ô *System tick timer* trên CubeMX). Nếu cấu hình bằng mã tay, **không gọi `SysTick_Config()` sau `HAL_NVIC_SetPriority()`** vì `SysTick_Config()` sẽ tự đặt lại ưu tiên về `15` (ghi đè mức `0`); phải gọi `HAL_SYSTICK_Config(...)` **trước**, rồi mới gọi `HAL_NVIC_SetPriority(SysTick_IRQn, 0U, 0U)`.

<div align="center">

![Minh họa dòng thời gian xảy ra Deadlock khi gọi HAL_Delay bên trong EXTI3_IRQHandler](assets/ch06/fig_06_13_deadlock_timeline.png)

*Hình 6.13 – Dòng thời gian minh họa lỗi treo cứng (Deadlock) khi `EXTI3_IRQHandler()` (`Preemption = 0`) gọi `HAL_Delay()` làm ngắt `SysTick` (`Preemption = 15`) bị NVIC chặn ở trạng thái Pending.*

</div>

### 6.3.3 Kiểm chứng thanh ghi SYSCFG, EXTI và NVIC trên Debugger (SFR View)

Đặt breakpoint sau `MX_GPIO_Init()` trên **Keil MDK (*System Viewer*)** hoặc **STM32CubeIDE (*SFRs*)** cho cấu hình `PE3` (`Preemption = 1, Sub = 0`, nhóm 4) để xác nhận 5 thông số:
1. `RCC->APB2ENR[14]` (`SYSCFGEN`) = `1`.
2. `SYSCFG->EXTICR[0][15:12]` (`EXTI3`) = `0x4` (Port E) → giá trị thanh ghi dạng `0x0000 4000`.
3. `EXTI->FTSR[3] = 1`, `EXTI->IMR[3] = 1` (`0x0000 0008`), trong khi `EXTI->RTSR[3] = 0`.
4. `NVIC->ISER[0][9]` (`EXTI3_IRQn = 9`) = `1` (`0x0000 0200`).
5. `NVIC->IP[9] = 0x10` (mức `1` dịch lên 4 bit cao `[7:4]`); `SCB->AIRCR[10:8] = 0x3` (`NVIC_PRIORITYGROUP_4`).

---

## 6.4 Tra cứu nhanh API, Macro và Chẩn đoán lỗi HAL NVIC/EXTI

### 6.4.1 Bảng tra cứu hàm API và Macro HAL theo khối

| Hàm API HAL | Khối (EXTI / NVIC) | Chức năng chính | Tương đương Bare-metal | Lưu ý kỹ thuật quan trọng |
| :--- | :-: | :--- | :--- | :--- |
| `HAL_GPIO_Init(GPIOx, &init)` | **EXTI ①, ②, ④, ⑥** | Cấu hình chân và nhánh EXTI (`GPIO_MODE_IT_*` / `EVT_*`) | Bật `SYSCFGEN`, ghi `EXTICR`, `RTSR/FTSR`, `IMR/EMR` | **Chưa** mở kênh trong NVIC; phải gọi thêm `HAL_NVIC_EnableIRQ()` |
| `HAL_GPIO_EXTI_IRQHandler(pin)` | **EXTI ⑤** | Kiểm tra cờ, xóa W1C và gọi Callback | Kiểm tra & gán `EXTI->PR = pin;` | Đặt trong `stm32f4xx_it.c`; vector gộp (`9_5`, `15_10`) gọi theo từng chân |
| `HAL_GPIO_EXTI_Callback(pin)` | **EXTI ⑤** | Hàm `__weak` xử lý sự kiện ngắt ngoài | Mã người dùng trong ISR | Bắt buộc phân luồng theo `GPIO_Pin`; không gọi `HAL_Delay()` |
| `HAL_NVIC_SetPriorityGrouping(g)` | **NVIC ④** | Chọn nhóm ưu tiên `0..4` | Ghi `SCB->AIRCR[10:8]` kèm khóa `0x05FA` | `HAL_Init()` đặt sẵn `NVIC_PRIORITYGROUP_4` |
| `HAL_NVIC_SetPriority(irq,p,s)` | **NVIC ④** | Gán Preemption & Sub-priority | Ghi 4 bit cao `[7:4]` vào `NVIC->IP[irq]` | Số nhỏ hơn = ưu tiên cao hơn; gọi **sau** `HAL_SYSTICK_Config()` |
| `HAL_NVIC_EnableIRQ(irq)` | **NVIC ①** | Mở kênh ngắt trong NVIC | `NVIC->ISER[irq >> 5] = (1UL << (irq & 31));` | Gọi sau khi cấu hình EXTI và xóa cờ cũ |
| `HAL_NVIC_DisableIRQ(irq)` | **NVIC ①** | Đóng kênh ngắt trong NVIC | `NVIC->ICER[irq >> 5] = (1UL << (irq & 31));` | Giữ nguyên cấu hình EXTI bên dưới |
| `HAL_NVIC_SetPendingIRQ()` / `ClearPendingIRQ()` | **NVIC ②** | Đặt/xóa cờ chờ Pending phần mềm | `NVIC->ISPR` / `NVIC->ICPR` | Dùng giả lập ngắt hoặc dọn cờ trước khi Enable |
| `HAL_NVIC_GetActive(irq)` | **NVIC ③** | Kiểm tra kênh ngắt có đang thực thi | Đọc `NVIC->IABR[irq >> 5]` | Trả về `1` khi ISR đang chạy |
| `HAL_NVIC_SystemReset()` | **SCB** | Ép Reset hệ thống bằng phần mềm | Bật `SYSRESETREQ` trong `SCB->AIRCR` | Khởi động lại toàn bộ MCU |

*Bảng 6.6 – Bảng tra cứu hàm API HAL cho NVIC và EXTI gắn với các khối kiến trúc.*

| Macro HAL | Khối | Thao tác thanh ghi tương đương | Ý nghĩa sử dụng |
| :--- | :-: | :--- | :--- |
| `__HAL_RCC_SYSCFG_CLK_ENABLE()` | **EXTI ①** | `RCC->APB2ENR \|= RCC_APB2ENR_SYSCFGEN;` | Bật xung nhịp khối SYSCFG trước khi ghi `EXTICR` |
| `__HAL_GPIO_EXTI_GET_IT(line)` | **EXTI ⑤** | `(EXTI->PR & (line))` | Kiểm tra cờ ngắt Pending của đường EXTI |
| `__HAL_GPIO_EXTI_CLEAR_IT(line)` | **EXTI ⑤** | `EXTI->PR = (line);` | Xóa cờ ngắt đúng chuẩn W1C |
| `__HAL_GPIO_EXTI_GENERATE_SWIT(line)` | **EXTI ③** | `EXTI->SWIER \|= (line);` | Kích hoạt ngắt EXTI bằng phần mềm |
| `NVIC_PRIORITYGROUP_0` … `_4` | **NVIC ④** | Giá trị `0x7` … `0x3` cho `PRIGROUP` | Hằng chọn nhóm ưu tiên trong `HAL_NVIC_SetPriorityGrouping()` |

*Bảng 6.7 – Các macro chuẩn HAL cho SYSCFG, EXTI và NVIC theo khối.*

### 6.4.2 Chẩn đoán 9 lỗi thường gặp khi lập trình NVIC và EXTI

| STT | Hiện tượng quan sát | Nguyên nhân cốt lõi | Cách kiểm tra trên Debugger và khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | **Treo cứng (Deadlock) khi gọi `HAL_Delay()` trong ISR** | EXTI có ưu tiên cao hơn hoặc bằng SysTick (mặc định `15`) nên `uwTick` đứng yên | Chuyển logic chờ ra `main()` qua cờ `volatile`; không gọi `HAL_Delay()` trong Callback |
| 2 | **Nhấn nút không có phản hồi nào** | Đã gọi `HAL_GPIO_Init()` nhưng quên `HAL_NVIC_EnableIRQ()` | Xem `NVIC->ISER` trên SFR View; gọi đủ `SetPriority` và `EnableIRQ` |
| 3 | **Hai nút cùng số chân khác cổng (`PA0`, `PE0`) không chạy chung** | Mỗi đường `EXTIx` chỉ ánh xạ tối đa **1 cổng** tại một thời điểm | Phân bổ nút nhấn sang các số chân khác nhau (`PA0`, `PE3`, `PE4` trên Kit F4VE) |
| 4 | **CPU kẹt vô hạn trong ISR, không quay về `main()`** | Bare-metal quên xóa cờ `EXTI->PR` | Dùng đúng W1C `EXTI->PR = (1UL << x);` hoặc gọi `HAL_GPIO_EXTI_IRQHandler()` |
| 5 | **Xóa mất ngắt của đường EXTI khác đang chờ** | Dùng `EXTI->PR \|= (1UL << x);` (Read-Modify-Write trên thanh ghi W1C) | Sửa thành phép gán trực tiếp `EXTI->PR = (1UL << x);` |
| 6 | **Nhấn 1 lần nhưng biến đếm tăng nhiều lần** | Dội tiếp điểm cơ khí (`5 ms – 20 ms`) tạo nhiều sườn liên tiếp | Lọc dội bằng `HAL_GetTick()` trong Callback (Mục 6.3.2) hoặc thêm tụ `100 nF` |
| 7 | **Bare-metal ghi `SYSCFG->EXTICR` nhưng đọc lại bằng `0`** | Quên bật xung nhịp SYSCFG (`RCC_APB2ENR_SYSCFGEN`) | Bật `RCC->APB2ENR \|= RCC_APB2ENR_SYSCFGEN;` trước khi ghi `EXTICR` |
| 8 | **Ngắt dự định ưu tiên thấp lại chen ngang ngắt ưu tiên cao** | Hiểu ngược quy ước ARM hoặc bị `SysTick_Config()` ghi đè lại ưu tiên `15` | Nhớ quy tắc: **số nhỏ = ưu tiên cao**; đặt ưu tiên **sau** `HAL_SYSTICK_Config()` |
| 9 | **Đặt breakpoint trong ISR không bao giờ dừng, chip treo đứng** | Viết sai chính tả tên hàm ISR nên Bảng Vector nhảy vào `Default_Handler` (`B .`) trong `startup_stm32f407xx.s` (không phải HardFault) | Nhấn *Pause* trên Debugger thấy PC kẹt tại `Default_Handler`; đối chiếu đúng tên hàm ở Bảng 6.1 |

*Bảng 6.8 – Danh mục chẩn đoán 9 lỗi thường gặp khi lập trình NVIC và EXTI.*

---

## 6.5 Mô hình kiến trúc xử lý ngắt và Ứng dụng

Bảng 6.9 đối chiếu ba mô hình tổ chức phần mềm khi viết ngắt (lưu ý Mô hình 1 thuần thanh ghi chỉ dùng cho dự án Bare-metal độc lập, không ghi đè mất `HAL_IncTick()` trong `stm32f4xx_it.c` của dự án HAL):

| Tiêu chí | Mô hình 1: Xử lý trực tiếp trong ISR (Bare-metal) | Mô hình 2: Ngắt đặt cờ + `main()` xử lý | Mô hình 3: Hướng sự kiện (HAL Callback + Cờ) |
| :--- | :--- | :--- | :--- |
| **Thời gian chiếm ISR** | Dài nếu chứa nhiều phép tính (dễ làm trễ ngắt khác) | Rất ngắn (chỉ dựng biến `volatile flag = 1`) | Rất ngắn, tách biệt rõ lớp HAL và tầng ứng dụng |
| **Gọi `HAL_Delay()` / UART** | Nguy hiểm (dễ Deadlock trong dự án HAL) | An toàn trong vòng lặp `main()` | An toàn khi Callback chỉ đẩy sự kiện ra `main()` |
| **Khả năng mở rộng** | Khó bảo trì khi nhiều nguồn ngắt | Tốt cho dự án Bare-metal và HAL vừa | **Khuyến nghị chuẩn** cho đồ án STM32Cube HAL |

*Bảng 6.9 – So sánh ba mô hình kiến trúc phần mềm xử lý ngắt trên STM32F4.*

Khi thiết kế nút nhấn trên ngắt ngoài EXTI, việc chọn phương pháp chống dội tiếp điểm ảnh hưởng trực tiếp đến độ ổn định của toàn hệ thống. Bảng 6.10 đối chiếu 4 kỹ thuật chống dội thường dùng:

| Phương pháp chống dội | Nguyên lý thực hiện | Ưu điểm | Hạn chế & Trường hợp khuyến nghị |
|:---|:---|:---|:---|
| **1. Delay chặn (`HAL_Delay`)** | Chờ cứng `20 ms` rồi đọc lại chân | Dễ hiểu lúc mới học | **Cấm dùng trong ISR** (gây Deadlock); khóa CPU trong `main()`. Chỉ dùng thử nghiệm đơn giản ngoài ngắt. |
| **2. Dấu thời gian (`HAL_GetTick`)** | Trong EXTI Callback chỉ nhận sự kiện nếu `(now - last_t) >= 25 ms` | Rất gọn, không chặn CPU, đáp ứng tức thời cạnh đầu | Vẫn có thể nhảy vào ISR vài lần trong khoảng dội (dù bị bỏ qua); phù hợp hầu hết ứng dụng nút nhấn EXTI cơ bản. |
| **3. Máy trạng thái + Timer định kỳ** | Tắt ngắt EXTI hoặc quét chân đều đặn mỗi `5–10 ms` bằng SysTick/Timer; xác nhận sau `N` mẫu ổn định | Chống nhiễu xung gai rất tốt, không bị bão ngắt khi nút chập chờn | Nhiều mã trạng thái hơn; **khuyến nghị cho hệ thống công nghiệp** có nhiều nút nhấn. |
| **4. Mạch lọc phần cứng RC (+ Schmitt Trigger)** | Nối tụ `100 nF` song song nút nhấn cùng điện trở kéo (kết hợp tầng Schmitt Trigger nội của GPIO) | Loại bỏ phần lớn xung dội ngay trước khi vào chân MCU, giảm tải CPU | Tăng linh kiện mạch in và diện tích PCB; tốt nhất nên kết hợp cùng lọc phần mềm. |

*Bảng 6.10 – So sánh bốn kỹ thuật chống dội nút nhấn trong hệ thống dùng GPIO và ngắt ngoài EXTI.*

**Ứng dụng tổng hợp (Mô hình 3 trên Kit F4VE):** Kết hợp hai nút gắn sẵn trên board mà không cần dây nối ngoài: **`WK_UP` (`PA0`, Active-High, Rising, `EXTI0`)** tăng bộ đếm và **`K1` (`PE3`, Active-Low, Falling, `EXTI3`)** đặt lại về `0`. Mã nguồn tách lọc dội trong Callback và cập nhật LED (`PA6`/`PA7`) trong `main()`:

```c
#define DEBOUNCE_MS  25U

typedef struct {
    volatile uint8_t  inc_flag;
    volatile uint8_t  rst_flag;
    uint32_t          counter;
} EventCounter_t;

static EventCounter_t g_app = {0};

void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
    static uint32_t last_t0 = 0U, last_t3 = 0U;
    uint32_t now = HAL_GetTick();

    if (GPIO_Pin == GPIO_PIN_0) {                     /* WK_UP (PA0): Rising */
        if ((now - last_t0) >= DEBOUNCE_MS) { last_t0 = now; g_app.inc_flag = 1U; }
    } else if (GPIO_Pin == GPIO_PIN_3) {              /* K1 (PE3): Falling */
        if ((now - last_t3) >= DEBOUNCE_MS) { last_t3 = now; g_app.rst_flag = 1U; }
    }
}

/* Gọi liên tục trong while (1) của main.c */
void App_EventCounter_Run(void) {
    if (g_app.inc_flag != 0U) {
        g_app.inc_flag = 0U;
        g_app.counter++;
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);        /* Nháy LED1 mỗi lần tăng */
    }
    if (g_app.rst_flag != 0U) {
        g_app.rst_flag = 0U;
        g_app.counter = 0U;
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET); /* Tắt cả 2 LED */
    }
}
```

---

## 6.6 Tổng kết chương, Câu hỏi vấn đáp và Bài tập phân tầng

### 6.6.1 Tóm tắt kiến thức cốt lõi

1. **Cơ chế ngắt Cortex-M4:** Hardware Stacking/Unstacking mất tối thiểu `12` chu kỳ trong điều kiện lý tưởng (không wait state), Tail-Chaining khoảng `6` chu kỳ; địa chỉ vector ngoại vi tại `0x40 + 4 × IRQn`.
2. **NVIC 5 khối (Hình 6.3):** Một ngắt đi qua `Enable (ISER) → Pending (ISPR) → Active (IABR)`. STM32F407 dùng 4 bit cao `[7:4]` của `NVIC->IP` (16 mức `0..15`, số nhỏ = ưu tiên cao), mặc định `NVIC_PRIORITYGROUP_4`.
3. **EXTI 6 khối (Hình 6.6 & 6.7):** Tín hiệu đi qua `① SYSCFG → ② RTSR/FTSR → ③ OR & SWIER → ④ IMR → ⑤ PR (W1C) → NVIC` (và nhánh ⑥ `EMR` cho `WFE`). Luôn xóa cờ bằng `EXTI->PR = mask;`, tuyệt đối không dùng `|=`.
4. **Quy tắc viết ISR an toàn:** Giữ ISR/Callback thật ngắn, lọc dội bằng `HAL_GetTick()`, tuyệt đối không gọi `HAL_Delay()` trong ISR; đẩy tác vụ nặng ra `main()` qua biến `volatile`.

### 6.6.2 Câu hỏi ôn tập và vấn đáp chấm bài

1. **Câu 1 (Tính toán NVIC):** Với `NVIC_PRIORITYGROUP_2` (2 bit Preemption, 2 bit Sub), nếu đặt `Preemption = 1, Sub = 3`, giá trị hex ghi vào `NVIC->IP[IRQn]` là bao nhiêu? Kênh `EXTI15_10_IRQn` (`IRQn = 40`) nằm ở thanh ghi `ISER` nào và bit thứ mấy?
2. **Câu 2 (Tính toán SYSCFG):** Để nối chân `PE4` (`K0` Kit F4VE) vào `EXTI4`, ta ghi giá trị nào vào `SYSCFG->EXTICR[?]` và dải bit nào? Trước đó phải bật bit clock nào trong `RCC`?
3. **Câu 3 (Quy tắc W1C & thứ tự IMR/PR):** Vì sao `EXTI->PR |= (1UL << 3);` là lỗi nghiêm trọng khi có nhiều đường EXTI? Theo RM0090 Rev 21 Figure 41, cổng `AND(EXTI_IMR)` nằm trước hay sau `EXTI_PR`?
4. **Câu 4 (Xung đột ánh xạ & sai tên ISR):** Vì sao không thể dùng đồng thời `PA3` và `PE3` làm ngắt EXTI? Điều gì xảy ra nếu viết nhầm tên `EXTI3_IRQHander` (thiếu chữ `l`) trong dự án Bare-metal?
5. **Câu 5 (Vấn đáp HAL ↔ Debugger):** Đã cấu hình `PE3 = GPIO_EXTI3` trên CubeMX nhưng nhấn `K1` không vào `HAL_GPIO_EXTI_Callback()`. Nêu 3 thanh ghi đầu tiên cần kiểm tra trên SFR View để tìm nguyên nhân.
6. **Câu 6 (Deadlock & thứ tự SysTick):** Đặt `EXTI3` ở `Preemption = 0`, giữ `SysTick` ở `15` rồi gọi `HAL_Delay(20)` trong Callback sẽ gây hiện tượng gì? Nếu gọi `HAL_NVIC_SetPriority(SysTick_IRQn, 0, 0)` rồi sau đó mới gọi `SysTick_Config(...)` thì ưu tiên thực tế của SysTick bằng bao nhiêu?

> [!TIP] **Gợi ý trả lời nhanh (dùng đối chiếu khi tự học và vấn đáp):**
> 1. `(1 << 2) | 3 = 0b0111` dịch trái 4 bit → `0x70`. Với `IRQn = 40`: `40 / 32 = 1`, `40 % 32 = 8` → bit `8` của `NVIC->ISER[1]`.
> 2. `4 / 4 = 1`, `(4 % 4) * 4 = 0` → `SYSCFG->EXTICR[1]`, bit `[3:0]`, nạp `0x4` (Port E). Phải bật `RCC->APB2ENR[14]` (`SYSCFGEN`) trước.
> 3. `|=` đọc mọi bit cờ đang bằng `1` rồi ghi lại `1`, làm xóa oan cờ của các đường EXTI khác; cách đúng là `EXTI->PR = (1UL << 3);`. Theo RM0090 Rev 21 Figure 41, cổng `AND(IMR)` nằm **trước** `EXTI_PR`.
> 4. `PA3` và `PE3` cùng đi qua bộ ghép kênh `SYSCFG_EXTICR1[15:12]` vào duy nhất đường `EXTI3`. Viết sai tên ISR khiến Bảng Vector trỏ vào `Default_Handler` (`B .`) làm chip **treo trong vòng lặp vô hạn** (không phải HardFault).
> 5. Kiểm tra theo chuỗi: `SYSCFG->EXTICR[0][15:12] == 0x4`; `EXTI->FTSR[3] == 1` và `EXTI->IMR[3] == 1`; `NVIC->ISER[0][9] == 1` (rất hay quên bật trong NVIC).
> 6. Hệ thống bị Deadlock (treo vĩnh viễn) vì `uwTick` ngừng tăng. Nếu gọi `SysTick_Config()` sau `HAL_NVIC_SetPriority()`, ưu tiên của SysTick bị ghi đè về lại **`15`**.

### 6.6.3 Bài tập thực hành phân tầng 3 mức

1. **Mức 1 – Triển khai nhanh bằng HAL (Cơ bản):**
   Dùng STM32CubeMX + HAL cấu hình đồng thời 3 nút nhấn trên Kit F4VE dùng ngắt ngoài: `WK_UP` (`PA0` – Rising, Pull-Down), `K1` (`PE3` – Falling, Pull-Up) và `K0` (`PE4` – Falling, Pull-Up). Lọc dội bằng `HAL_GetTick()` trong `HAL_GPIO_EXTI_Callback()` và xử lý ở `main()` qua cờ `volatile`: nhấn `WK_UP` đảo LED1 (`PA6`), nhấn `K1` đảo LED2 (`PA7`), nhấn `K0` tắt cả hai LED.
2. **Mức 2 – Đối chiếu Bare-metal / HAL và Thanh ghi trên Debugger (Kiểm chứng vấn đáp):**
   - Hoàn thành đủ 5 bài khảo sát **`Q6.1–Q6.5`** ở Bảng 6.5 (Mục 6.2.3).
   - Trên dự án Mức 1 (HAL), đọc trên *System Viewer / SFRs* giá trị của `RCC->APB2ENR`, `SYSCFG->EXTICR[0..1]`, `EXTI->RTSR`, `EXTI->FTSR`, `EXTI->IMR`, `NVIC->ISER[0]` và `NVIC->IP[6]`, `IP[9]`, `IP[10]`, rồi giải thích ánh xạ với 6 khối EXTI và 5 khối NVIC.
3. **Mức 3 – Tự phát triển thư viện mức CMSIS (Nâng cao – Phân loại):**
   Không dùng `HAL_GPIO_EXTI_*` hay `HAL_NVIC_*`, hoàn thiện thư viện `my_exti.h/.c` (Mục 6.2.2) hỗ trợ đủ `EXTI0..4`, `EXTI9_5` và `EXTI15_10` (có giải mã từng bit cờ trên vector gộp). Kết hợp với `my_systick.h/.c` (Chương 5) xây dựng hệ thống đếm số lần nhấn hai nút `PA0` và `PE3` lọc dội `25 ms`, kiểm chứng trên Debugger và Kit F4VE.

### 6.6.4 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 9 (SYSCFG – `EXTICR1..4`) & Chapter 12 (Interrupts and events – Table 62: Vector table, Figure 41: EXTI block diagram, Table 64: EXTI register map).
2. STMicroelectronics, *PM0214 Programming Manual: STM32 Cortex-M4 MCUs and MPUs programming manual*, Section 4.3 (NVIC) & Section 4.4 (SCB – `AIRCR`, `VTOR`).
3. ARM Limited, *Cortex-M4 Devices Generic User Guide (ARM DUI 0553A)*, Section 2.3 (Exception model) & Section 4.2 (NVIC).

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[Lab 06A: Ngắt ngoài EXTI và NVIC (Bare-metal và HAL)](../Thuc_Hanh/Lab_06A_Ngat_Ngoai_EXTI_Va_NVIC_Bare_Metal_Va_HAL.md)** để thực hành cấu hình `GPIO → SYSCFG → EXTI → NVIC`, khảo sát `Q6.1–Q6.5` và chống dội phím phi khóa trên Kit F4VE.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 5: Bộ định thời System Tick Timer (SysTick)](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter) →](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_06 #nvic #exti #syscfg #cmsis #hal_driver #debugger
