> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 00: Lời nói đầu & Khung đề cương](Chương%2000%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 02: Cơ sở ngôn ngữ C trong lập trình Bare-Metal →](Chương%2002%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md)

---

# Chương 1: Kiến trúc hệ thống, cơ chế khởi động và quản lý hoạt động của STM32F407

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này hợp nhất và hệ thống hóa hai mảng kiến thức nền tảng của vi điều khiển **STM32F407VET6** theo trình tự vận hành thực tế của phần cứng từ lúc cấp nguồn đến khi chạy ổn định:
> 1. **Kiến trúc lõi ARM Cortex-M4 và cơ chế thực thi:** Kiến trúc Harvard cải tiến, Pipeline, tập lệnh Thumb-2, FPU/DSP tổng quan; tập thanh ghi lõi (`SP/MSP/PSP`, `LR`, `PC`), hai chế độ **`Thread Mode` / `Handler Mode`** và cơ chế vào/ra **Exception** (`Stack Frame`, `EXC_RETURN`).
> 2. **Hệ thống Bus và Bản đồ bộ nhớ 4 GB:** Các bus `I-Code`, `D-Code`, `S-Bus`, Ma trận Bus đa tầng (`8 Masters / 7 Slaves`), trục `AHB`/`APB`, `Flash` (`ART Accelerator`), `SRAM1/2`, `CCM RAM` và vùng thanh ghi ngoại vi.
> 3. **Khởi động, Reset và Quản lý nguồn:** Hai giai đoạn khởi động phần cứng và phần mềm (`BOOT0/1`, `Reset_Handler`, `SystemInit()`, `.data`/`.bss`, `main()`), các nguồn Reset và thanh ghi `RCC_CSR`, cùng 4 chế độ nguồn (`Run`, `Sleep`, `Stop`, `Standby`).
> 4. **Quản lý xung nhịp RCC và Clock Tree chuẩn `168 MHz`:** Cơ chế `Clock Gating`, 4 nguồn xung gốc (`HSI`, `HSE`, `LSI`, `LSE`), `Main PLL`, giám sát `CSS`, phân phối `SYSCLK`/`HCLK`/`PCLK1`/`PCLK2`/`TIMxCLK`, cấu hình chuẩn trên **STM32CubeMX / HAL**, kiểm chứng qua **Keil Debugger** và đối chiếu thanh ghi **CMSIS-Device**.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, sinh viên có khả năng:
> 1. Trình bày được kiến trúc lõi ARM Cortex-M4 (Harvard cải tiến, Pipeline, Thumb-2, FPU/DSP tổng quan) và vai trò của các thanh ghi lõi (`R0–R12`, `MSP/PSP`, `LR`, `PC`, `xPSR`).
> 2. Phân biệt được **`Thread Mode`** và **`Handler Mode`**; mô tả được chuỗi phần cứng khi CPU vào và thoát một **Exception** (`Stack Frame`, `EXC_RETURN`).
> 3. Giải thích được cấu trúc **Bus Matrix**, bản đồ bộ nhớ 4 GB, sự khác biệt giữa `Flash`, `SRAM1/2`, `CCM RAM` và đường đi một lệnh ghi thanh ghi ngoại vi.
> 4. Phân biệt được **Reset** với **Boot**; theo dõi và kiểm chứng được chuỗi khởi động từ `0x00000000` → `Reset_Handler` → `SystemInit()` → `.data`/`.bss` → `main()` trên Debugger.
> 5. Nhận diện được các nguồn Reset qua thanh ghi `RCC_CSR` và phân biệt được 4 chế độ hoạt động của khối `PWR` (`Run`, `Sleep`, `Stop`, `Standby`).
> 6. Tính toán được tham số `Main PLL` (`M=4, N=168, P=2, Q=7` từ `HSE = 8 MHz`), giải thích quy tắc `Clock Gating`, `CSS` và quy tắc nhân đôi xung nhịp Timer trên `APB1`/`APB2`.
> 7. Triển khai và kiểm chứng được cấu hình xung nhịp chuẩn **`168 MHz`** bằng **CubeMX/HAL**, đối chiếu thanh ghi **CMSIS-Device** (`RCC`, `FLASH`, `PWR`) trên **Keil Debugger**.

> [!NOTE] **Quy chuẩn phần cứng và công cụ áp dụng xuyên suốt giáo trình**
> - **Vi điều khiển & Kit chuẩn:** `STM32F407VET6` (LQFP100) trên **Kit F4VE**, thạch anh ngoài **`HSE = 8 MHz`** *(khẳng định lại hằng số `HSE_VALUE = 8000000U` trong dự án)*.
> - **Clock Tree chuẩn:** `SYSCLK = 168 MHz`, `HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `PCLK2 = 84 MHz`, `TIM_APB1 = 84 MHz`, `TIM_APB2 = 168 MHz`, `PLL48CK = 48 MHz`.
> - **Project mẫu gốc:** `STM32F407VET6_F4VE_BASE` (lưu kèm tệp `.ioc` CubeMX và mã nguồn Keil MDK). Tài liệu đối chiếu gốc: **RM0090 Rev 21**, **PM0214**, **ARM DUI 0553A** và **STM32CubeF4 HAL**.

> [!NOTE] **Phân định phạm vi Buổi 1 và Liên kết thực hành (`Lab 00`):**
> - **Kiến thức bắt buộc trên lớp (Buổi 1):** Vai trò lõi ARM Cortex-M4, Ma trận Bus (`AHB`/`APB`), Memory Map tổng quan, luồng khởi động từ Reset đến `main()`, nguồn xung `HSI`/`HSE`, `Main PLL (168 MHz)`, `Clock Gating` và quy tắc nhân đôi `Timer Clock` (`84 MHz` / `168 MHz`).
> - **Nội dung đọc thêm / Tự học:** Chi tiết phân vùng bộ nhớ (Mục 1.3.2), phân tích sâu Startup Code, Linker Script và Vector Table (Mục 1.4.2), hệ thống `CSS` (Mục 1.7.2) và các chế độ tiết kiệm năng lượng `Sleep`/`Stop`/`Standby` (Mục 1.6).
> - **Liên kết thực hành Buổi 1 (`Lab 00` – `B1-01` đến `B1-09`):** Cài đặt Keil MDK, STM32CubeMX và ST-Link Driver; mở, biên dịch và nạp project mẫu `STM32F407VET6_F4VE_BASE` điều khiển LED `PA6` bằng HAL; làm quen Debugger (đặt Breakpoint, quan sát biến và các thanh ghi `RCC`/`GPIO`).

---

Trước khi viết những dòng lệnh đầu tiên để điều khiển chân GPIO, bộ định thời hay ngắt, người học cần nắm được cách vi điều khiển vận hành như một hệ thống hoàn chỉnh. Chương này tiếp cận **STM32F407VET6** theo đúng trình tự hoạt động từ trong ra ngoài: bắt đầu từ lõi xử lý **ARM Cortex-M4** để hiểu CPU nạp và thực thi lệnh như thế nào, tiếp đến là hệ thống bus và bản đồ bộ nhớ nơi chương trình cùng thanh ghi ngoại vi cư trú, rồi đến quá trình khởi động, Reset và quản lý nguồn, và khép lại bằng việc thiết lập, kiểm chứng cây xung nhịp chuẩn `168 MHz` — yếu tố chi phối trực tiếp tốc độ chạy của CPU và mọi ngoại vi trong các chương sau.

## 1.1 Tổng quan kiến trúc vi điều khiển STM32F407

### 1.1.1 Hệ sinh thái STM32 và đặc điểm STM32F407VET6

Hệ sinh thái vi điều khiển STM32 (STMicroelectronics) được chia thành 4 phân khúc chính theo hiệu năng và mức tiêu thụ năng lượng: **High-Performance** (`F2`, `F4`, `F7`, `H7`), **Mainstream** (`F0`, `F1`, `F3`, `G0`, `G4`), **Ultra-Low-Power** (`L0`, `L1`, `L4`, `L5`, `U5`) và **Wireless** (`WB`, `WL`).

<div align="center">

![Bốn phân khúc vi điều khiển trong hệ sinh thái STM32](images/ch01/fig_1_1_diagram.png)

*Hình 1.1 – Bốn phân khúc vi điều khiển trong hệ sinh thái STM32.*

</div>

Trong đó, dòng **STM32F407VET6** (thuộc nhóm High-Performance, họ STM32F405/407 trong tài liệu RM0090) được chọn làm nền tảng chuẩn của giáo trình nhờ tập ngoại vi công nghiệp đầy đủ và tài nguyên cân bằng:

<div align="center">

![Quy tắc giải mã mã định danh STM32](images/ch01/fig_1_2_diagram.png)

*Hình 1.2 – Giải mã tên linh kiện chuẩn `STM32F407VET6` (LQFP100, 512 KB Flash).*

</div>

| Thông số cốt lõi | Giá trị trên `STM32F407VET6` (Kit F4VE) | Ý nghĩa đối với học phần |
| :--- | :--- | :--- |
| **Lõi xử lý** | ARM® 32-bit Cortex®-M4F | Có FPU độ chính xác đơn và tập lệnh DSP |
| **Tần số tối đa** | `168 MHz` (với `PWR Scale 1`, `FLASH 5WS`) | Chuẩn `SYSCLK` toàn giáo trình từ `HSE = 8 MHz` |
| **Flash nội vi** | `512 KB` (Sector 0–7) + `ART Accelerator` | Lưu mã lệnh, hằng số, vector table |
| **SRAM nội vi** | `112 KB` SRAM1 + `16 KB` SRAM2 + `64 KB` CCM RAM | Lưu biến, Stack, Heap; CCM nối thẳng D-Bus |
| **Đóng gói & I/O** | `LQFP100`, 82 chân GPIO khả dụng | Các chân onboard chuẩn: `PA6/PA7` (LED), `PA0/PE4/PE3` (Nút) |

Từ bảng thông số trên, có thể thấy mỗi tài nguyên của `STM32F407VET6` đảm nhận một vai trò cụ thể trong hệ thống nhúng: **`Flash` (`512 KB`)** lưu trữ mã chương trình, hằng số và bảng vector ngắt ổn định khi mất nguồn; **`SRAM1`/`SRAM2` (`128 KB`)** phục vụ dữ liệu động, biến toàn cục, ngăn xếp (`Stack`) và vùng cấp phát (`Heap`) trong quá trình chạy; **`CCM RAM` (`64 KB`)** nối trực tiếp với CPU để truy cập dữ liệu tốc độ cao mà không qua ma trận bus; còn khối **`FPU`** và **`DSP`** tăng tốc các phép toán số thực và xử lý tín hiệu. Nhờ cấu hình phần cứng cân bằng và đầy đủ chuẩn công nghiệp này, `STM32F407VET6` đáp ứng tốt cả phần kiến trúc cơ sở lẫn các bài thực hành đo kiểm thực tế trên Kit F4VE.

---

### 1.1.2 Kiến trúc lõi ARM Cortex-M4 (Harvard cải tiến, Pipeline, Thumb-2)

#### Kiến trúc Harvard cải tiến (Modified Harvard Architecture)
- **Kiến trúc Von-Neumann cổ điển:** Bộ nhớ mã lệnh và bộ nhớ dữ liệu dùng chung một không gian và một trục bus duy nhất, nên CPU không thể vừa nạp lệnh vừa đọc/ghi dữ liệu cùng lúc (*Điểm nghẽn Von-Neumann*).
- **Kiến trúc Harvard cải tiến trên Cortex-M4:** Lõi CPU tách biệt đường nạp lệnh (**I-Code Bus**) và đường truy xuất dữ liệu (**D-Code Bus** / **System Bus**), cho phép nạp lệnh từ Flash đồng thời với đọc/ghi dữ liệu trên SRAM trong nhiều tình huống. Tuy nhiên, do các tuyến bus này cùng hội tụ qua **Ma trận Bus (AHB Bus Matrix)** và có thể dùng chung một không gian địa chỉ 4 GB thống nhất, sự tranh chấp vẫn có thể xảy ra nếu hai Master (ví dụ CPU và DMA) cùng truy cập vào **cùng một Slave** tại một thời điểm.

<div align="center">

![So sánh kiến trúc Harvard và Von-Neumann](images/ch01/fig_1_3_diagram.png)

*Hình 1.3 – Đối chiếu mô hình Von-Neumann và Harvard.*

</div>

#### Cơ chế đường ống Pipeline 3 giai đoạn
Chu kỳ xử lý một lệnh gồm 3 công đoạn: **Fetch** (nạp lệnh) → **Decode** (giải mã) → **Execute** (thực thi). Nếu chạy tuần tự không có đường ống, mỗi lệnh cần nhiều chu kỳ riêng rẽ và các khối phần cứng phải chờ nhau.

<div align="center">

![Chu trình thực thi tuần tự không có Pipeline](images/ch01/fig_1_4_diagram.png)

*Hình 1.4 – Thực thi tuần tự không có Pipeline.*

</div>

Với **Pipeline 3 giai đoạn**, lõi Cortex-M4 cho phép 3 công đoạn của 3 lệnh kế tiếp gối đầu đồng thời:

<div align="center">

![Cơ chế thực thi song song theo đường ống Pipeline](images/ch01/fig_1_5_diagram.png)

*Hình 1.5 – Cơ chế gối đầu lệnh trên đường ống Pipeline 3 giai đoạn.*

</div>

Khi đối chiếu **Hình 1.4** và **Hình 1.5**, có thể nhận ra cơ chế cốt lõi của đường ống: Pipeline không làm cho một lệnh đơn lẻ hoàn thành nhanh hơn về mặt số giai đoạn, mà giữ cho cả ba khối phần cứng (nạp lệnh, giải mã, thực thi) luôn bận rộn ở mỗi nhịp xung clock. Trong điều kiện thuận lợi (lệnh đơn giản không truy cập bộ nhớ ngoài chậm, bộ đệm Flash/ART Accelerator trúng cache, không rẽ nhánh), cơ chế gối đầu này giúp đạt thông lượng tiệm cận `1` lệnh mỗi chu kỳ. Tuy nhiên, **không phải mọi lệnh Cortex-M4 đều thực hiện trong `1` chu kỳ**: các lệnh truy cập bộ nhớ (`LDR`/`STR` nhiều từ), lệnh chia (`SDIV`/`UDIV`), hoặc tình huống Flash wait-state khi cache miss sẽ kéo dài số chu kỳ thực thi. Tương tự, khi gặp lệnh rẽ nhánh (`if/else`, vòng lặp, gọi hàm, ngắt), thanh ghi `PC` nhảy sang địa chỉ mới khiến các lệnh đã nạp dở trong Pipeline bị hủy (*Pipeline Flush*) và CPU phải nạp lại đường ống.

#### Tập lệnh Thumb / Thumb-2
Khác với các dòng ARM7/ARM9 cũ phải chuyển đổi qua lại giữa *ARM State (32-bit)* và *Thumb State (16-bit)*, lõi **ARM Cortex-M4 chỉ thực thi ở trạng thái Thumb** sử dụng **tập lệnh lai Thumb-2**. Bộ giải mã tự động xử lý xen kẽ cả lệnh 16-bit (tiết kiệm Flash) và lệnh 32-bit (đủ sức mạnh xử lý bit, dịch chuyển, điều khiển) trên cùng một luồng lệnh mà không cần chuyển trạng thái.

---

### 1.1.3 Khối FPU và tập lệnh DSP ở mức tổng quan

Trong lõi **Cortex-M4F**, khối **FPU (`FPv4-SP`)** đảm nhiệm các phép toán số thực dấu phẩy động độ chính xác đơn (`float` 32-bit theo chuẩn IEEE 754) thông qua tập 32 thanh ghi `S0–S31`. Nhờ thực hiện các phép toán này bằng phần cứng, CPU giảm đáng kể khối lượng xử lý so với phương pháp mô phỏng bằng chuỗi lệnh số nguyên. Đặc điểm này có ý nghĩa rõ rệt trong những ứng dụng cần tính toán liên tục như điều khiển PID, lọc tín hiệu cảm biến hoặc quy đổi đơn vị đo. Tuy nhiên, thời gian thực hiện không giống nhau đối với mọi phép toán: các phép chia (`VDIV.F32`) và căn bậc hai (`VSQRT.F32`) thường có độ trễ lớn hơn đáng kể so với phép cộng hoặc nhân, đồng thời chịu ảnh hưởng bởi phụ thuộc dữ liệu giữa các lệnh liên tiếp. Ngoài ra, mã khởi động (`SystemInit()`) bắt buộc phải bật quyền truy cập `CP10`/`CP11` trong thanh ghi `SCB->CPACR` trước khi chương trình thực thi lệnh FPU, nếu không CPU sẽ phát sinh ngoại lệ lỗi (`UsageFault`/`HardFault`).

Song song với FPU, tập lệnh **DSP phần cứng** mở rộng khả năng xử lý trên dữ liệu số nguyên thông qua các phép nhân-cộng tích lũy (`MAC`), phép toán đóng gói `SIMD` (xử lý đồng thời nhiều phần tử 8-bit hoặc 16-bit trong một từ 32-bit) và phép toán bão hòa (*Saturating Arithmetic* giúp kết quả không bị tràn vòng). Nhờ kết hợp giữa phần cứng FPU cho số thực và tập lệnh DSP cho số nguyên, STM32F407 đáp ứng hiệu quả các bài toán lọc số (`FIR`/`IIR`), biến đổi tần số (`FFT`) và điều khiển động cơ.

---

## 1.2 Cấu trúc lõi xử lý và cơ chế thực thi

> [!NOTE] **Phạm vi và mục tiêu sư phạm của Mục 1.2:**
> Mục này trang bị mô hình vận hành của lõi Cortex-M4 khi chuyển từ luồng chạy bình thường sang xử lý ngắt/ngoại lệ. Chi tiết lập trình thanh ghi NVIC (`ISER`, `IPR`, `PRIGROUP`) và ngắt ngoài `EXTI` sẽ được học chuyên sâu ở **Chương 05**.

### 1.2.1 Tập thanh ghi lõi và vai trò `SP`, `LR`, `PC`

Bên trong lõi ARM Cortex-M4 có tập thanh ghi nội tại (Core Registers) chạy ở tốc độ CPU (`168 MHz`):

| Thanh ghi | Tên gọi & Chức năng chính | Lưu ý thực hành trên STM32F407 |
| :---: | :--- | :--- |
| **`R0 – R12`** | 13 thanh ghi đa dụng 32-bit | Chứa toán hạng, biến cục bộ tạm, đối số (`R0–R3`) và giá trị trả về của hàm (`R0`). |
| **`R13 (SP)`** | **Stack Pointer** (Con trỏ ngăn xếp) | Trỏ tới đỉnh vùng Stack đang dùng. Thực chất ánh xạ vào một trong hai thanh ghi vật lý: **`MSP`** (*Main Stack Pointer*) hoặc **`PSP`** (*Process Stack Pointer*). |
| **`R14 (LR)`** | **Link Register** (Thanh ghi liên kết) | Lưu địa chỉ quay về khi gọi hàm (`BL`). Khi CPU vào **Exception**, phần cứng nạp vào `LR` giá trị đặc biệt **`EXC_RETURN`** thay cho địa chỉ hàm thông thường. |
| **`R15 (PC)`** | **Program Counter** (Bộ đếm chương trình) | Chứa địa chỉ của lệnh tiếp theo sẽ được nạp/thực thi. |
| **`xPSR`** | **Program Status Register** | Gộp `APSR` (cờ kết quả `N, Z, C, V`), `IPSR` (số hiệu Exception đang chạy) và `EPSR` (trạng thái Thumb). |

Khi chương trình gọi một hàm con, đối số và kết quả trả về được trao đổi nhanh qua `R0–R3`, trong khi địa chỉ câu lệnh kế tiếp sau lời gọi được lưu vào `LR` để CPU quay về đúng vị trí cũ khi hàm kết thúc. Khi có ngắt hoặc ngoại lệ xảy ra, tập thanh ghi này phối hợp với cơ chế phần cứng để bảo toàn trạng thái đang chạy của chương trình chính trước khi chuyển `PC` sang trình phục vụ ngắt.

Cortex-M4 cung cấp hai con trỏ ngăn xếp là **`MSP`** (*Main Stack Pointer*) và **`PSP`** (*Process Stack Pointer*) nhằm hỗ trợ quản lý ngăn xếp trong các ngữ cảnh thực thi khác nhau. `MSP` được sử dụng mặc định sau khi Reset và luôn được sử dụng trong `Handler Mode` để phục vụ quá trình xử lý ngắt và ngoại lệ. Trong khi đó, `PSP` có thể được lựa chọn trong `Thread Mode` (thông qua bit `SPSEL` của thanh ghi `CONTROL`), thường dùng trong các hệ thống RTOS để quản lý ngăn xếp riêng cho từng tác vụ. Việc phân tách hai vùng ngăn xếp giúp hệ điều hành hạn chế sự phụ thuộc giữa ngăn xếp của tác vụ ứng dụng và ngăn xếp phục vụ xử lý ngắt; còn trong các chương trình Bare-metal đơn giản, ứng dụng thường chỉ sử dụng `MSP`.

---

### 1.2.2 Chế độ hoạt động: `Thread Mode` và `Handler Mode`

Lõi ARM Cortex-M4 vận hành theo hai chế độ thực thi phần cứng rõ rệt:

1. **`Thread Mode`:** Chế độ thực thi chương trình ứng dụng thông thường (`main()` và các hàm con do `main()` gọi). Mặc định sau Reset, CPU chạy ở `Thread Mode` với quyền đặc quyền (*Privileged*) và dùng `MSP`.
2. **`Handler Mode`:** Chế độ chuyên dụng để thực thi các **Exception Handler** (trình phục vụ ngắt ngoại vi IRQ, `SysTick_Handler`, `NMI_Handler`, `HardFault_Handler`,...). Ở `Handler Mode`, CPU **luôn luôn** chạy ở mức đặc quyền và **luôn luôn** sử dụng `MSP`.

> [!IMPORTANT] **Bản chất chuyển chế độ:**
> Khi một ngắt hoặc ngoại lệ được chấp nhận, Cortex-M4 chuyển từ `Thread Mode` sang `Handler Mode` hoàn toàn **bằng phần cứng** (tự động cất ngữ cảnh, đổi `SP` nếu đang dùng `PSP`, nạp `PC` tới ISR). Đây là cơ chế chuyển ngữ cảnh thực thi trong cùng một ảnh chương trình, không phải chuyển sang một tiến trình/chương trình độc lập khác.

---

### 1.2.3 Cơ chế Exception, `Stack Frame`, `EXC_RETURN` và NVIC tổng quan

Trong kiến trúc ARM Cortex-M4, mọi sự kiện làm gián đoạn luồng lệnh tuần tự đều gọi chung là **Exception**, gồm hai nhóm chính: các ngoại lệ hệ thống nội tại (*System Exceptions*, số `1–15` như `Reset`, `NMI`, `HardFault`, `SVCall`, `PendSV`, `SysTick`) và các ngắt ngoại vi (*Interrupts / IRQ*, số `≥ 16` như `EXTI0`, `TIM3`, `USART1`) đi qua bộ điều khiển **NVIC** (*Nested Vectored Interrupt Controller*).

Khi một sự kiện Exception/IRQ hợp lệ được NVIC chấp nhận, chu trình vào và thoát ngắt diễn ra tuần tự qua năm bước phần cứng:
1. **Lưu ngữ cảnh (`Stacking`):** Phần cứng tự động đẩy `Stack Frame` gồm 8 từ 32-bit (`32 byte`: `xPSR`, `PC`, `LR`, `R12`, `R3`, `R2`, `R1`, `R0`) lên ngăn xếp mà `Thread Mode` đang sử dụng — tức là đẩy lên **`PSP`** nếu `Thread Mode` đang dùng `PSP`, hoặc lên **`MSP`** nếu đang dùng `MSP` *(nếu FPU đang kích hoạt, vùng khung có thể mở rộng thêm `S0–S15` và `FPSCR` theo cơ chế Lazy Stacking)*.
2. **Chuyển sang `Handler Mode`:** CPU chuyển sang dùng **`MSP`**, cập nhật số hiệu Exception vào `IPSR`, nạp mã đặc biệt **`EXC_RETURN`** (ví dụ `0xFFFFFFF9` hoặc `0xFFFFFFFD`) vào `LR`, đồng thời tra bảng vector ngắt để nạp địa chỉ trình phục vụ ngắt vào `PC`.
3. **Thực thi ISR:** Bộ xử lý chạy hàm phục vụ ngắt (ví dụ `EXTI0_IRQHandler`) ở mức đặc quyền.
4. **Khôi phục ngữ cảnh (`Unstacking`):** Khi ISR kết thúc bằng lệnh trả về đưa giá trị `EXC_RETURN` vào `PC` (như `BX LR` hoặc `POP {..., PC}`), phần cứng nhận diện mã `EXC_RETURN` để rút lại `Stack Frame` từ đúng con trỏ ngăn xếp đã cất trước đó, chuyển về `Thread Mode` và tiếp tục lệnh bị tạm dừng trong `main()`.

<div align="center">

![Chu trình phần cứng Exception Entry và Exception Return trên Cortex-M4](images/ch01/fig_1_6_exception_entry_return.svg)

*Hình 1.6 – Chu trình phần cứng Exception Entry & Return (`Stack Frame`, `EXC_RETURN`, `MSP`/`PSP`) và cơ chế tối ưu `Tail-Chaining` / `Late Arrival` của NVIC.*

</div>

Để giảm độ trễ khi nhiều ngắt xuất hiện liên tiếp, phần cứng NVIC hỗ trợ hai cơ chế tối ưu:
- **Tail-Chaining:** Khi một ISR vừa kết thúc mà đã có sẵn một ngắt khác đang chờ xử lý, thay vì thực hiện đầy đủ quá trình khôi phục `Stack Frame` để quay lại `Thread Mode` rồi lại đẩy một `Stack Frame` mới, lõi giữ nguyên `Stack Frame` hiện tại trên ngăn xếp và chuyển thẳng sang phục vụ Handler kế tiếp.
- **Late Arrival:** Trong lúc phần cứng đang cất `Stack Frame` cho một ngắt ưu tiên thấp, nếu có một ngắt ưu tiên cao hơn xuất hiện kịp thời, CPU vẫn tiếp tục hoàn tất quá trình cất khung đó rồi nạp địa chỉ của ngắt ưu tiên cao hơn vào `PC` để phục vụ trước.

---

## 1.3 Hệ thống Bus và Memory Map

### 1.3.1 Các tuyến bus nội tại của lõi Cortex-M4 và Ma trận Bus đa tầng

Lõi Cortex-M4 kết nối ra bên ngoài qua ba tuyến bus 32-bit chuẩn AMBA:

<div align="center">

![Sơ đồ tích hợp lõi Cortex-M4 và hệ thống bus](images/ch01/fig_1_7_diagram.png)

*Hình 1.7 – Tích hợp lõi Cortex-M4 với hệ thống bus AHB, APB và DMA.*

</div>

<div align="center">

![Sơ đồ khối cấu trúc phần cứng tổng thể STM32F40x](images/ch01/fig_1_8_diagram.jpg)

*Hình 1.8 – Sơ đồ khối kiến trúc tổng thể STM32F40x (Trích RM0090).*

</div>

1. **`I-Code Bus`:** Nạp mã lệnh từ vùng Code (`0x0000 0000 – 0x1FFF FFFF`).
2. **`D-Code Bus`:** Đọc hằng số/bảng tra cứu từ vùng Code và kết nối trực tiếp tới `CCM RAM`.
3. **`S-Bus` (System Bus):** Truy xuất `SRAM1`, `SRAM2`, toàn bộ thanh ghi ngoại vi (`AHB1`, `AHB2`, `APB1`, `APB2`) và bộ nhớ ngoài.

Để tránh nghẽn cổ chai khi CPU và DMA cùng hoạt động, STM32F407 sử dụng **Multi-layer AHB Bus Matrix** gồm **8 Masters** và **7 Slaves**:

<div align="center">

![Ma trận Bus Matrix 8 Master và 7 Slave trên STM32F407](images/ch01/fig_1_9_diagram.png)

*Hình 1.9 – Ma trận Bus đa tầng 8 Masters / 7 Slaves trên STM32F407 (RM0090).*

</div>

- **8 Bus Masters:** CPU `I-Code`, CPU `D-Code`, CPU `S-Bus`, `DMA1 Memory`, `DMA2 Memory`, `DMA2 Peripheral`, `Ethernet DMA`, `USB OTG HS DMA`.
- **7 Bus Slaves:** `Flash I-Code`, `Flash D-Code`, `SRAM1 (112 KB)`, `SRAM2 (16 KB)`, `AHB1 Peripherals` (kèm cầu AHB-to-APB), `AHB2 Peripherals`, `FSMC`.
- **Nguyên tắc vận hành:** Nếu 2 Master truy cập 2 Slave khác nhau, hai giao dịch chạy **song song**; nếu cùng truy cập 1 Slave, mạch phân xử trọng tài (Bus Arbitration) phân chia lượt truy cập theo ưu tiên vòng tròn.

#### Các trục bus hệ thống (`AHB1`, `AHB2`, `APB1`, `APB2`)

<div align="center">

![Phân phối xung nhịp từ RCC đến các trục Bus](images/ch01/fig_1_10_diagram.png)

*Hình 1.10 – Phân phối xung nhịp từ khối RCC tới các trục bus hệ thống và ngoại vi.*

</div>

- **Trục `AHB1` (`0x4002 0000`, `HCLK = 168 MHz`):** Kết nối `GPIOA–GPIOI`, `RCC`, `CRC`, `Flash Interface`, `DMA1`, `DMA2`.
- **Trục `AHB2` (`0x5000 0000`, `HCLK = 168 MHz`):** Kết nối `USB OTG FS`, `DCMI`, `RNG`.
- **Bus `APB1` (`0x4000 0000`, giới hạn `PCLK1 ≤ 42 MHz`):** Gắn qua cầu AHB-to-APB1; chứa `TIM2–TIM7`, `TIM12–TIM14`, `USART2/3`, `UART4/5`, `I2C1–3`, `SPI2/3`, `CAN1/2`, `DAC`, `PWR`, `WWDG`.
- **Bus `APB2` (`0x4001 0000`, giới hạn `PCLK2 ≤ 84 MHz`):** Gắn qua cầu AHB-to-APB2; chứa `TIM1`, `TIM8–TIM11`, `USART1/6`, `SPI1`, `ADC1–3`, `SYSCFG`, `SDIO`.

---

### 1.3.2 Bản đồ bộ nhớ 4 GB (`Memory-Mapped I/O`) *(Tổng quan bắt buộc; chi tiết tự học)*

Lõi 32-bit quản lý một **không gian địa chỉ tuyến tính `4 GB`** (`0x0000 0000` – `0xFFFF FFFF`), trong đó mọi vùng nhớ và thanh ghi ngoại vi đều dùng chung cơ chế đọc/ghi qua địa chỉ (**Memory-Mapped I/O**). Cần phân biệt rõ hai khái niệm có liên quan nhưng không đồng nhất: **không gian địa chỉ logic của CPU** là thống nhất (`0x0000 0000`–`0xFFFF FFFF`), còn **đường truyền dữ liệu vật lý** lại đi qua các tuyến bus khác nhau (`I-Code`, `D-Code`, `S-Bus`) và được định tuyến qua **Bus Matrix** tới từng Slave tương ứng. Vì vậy, việc dùng chung không gian địa chỉ không đồng nghĩa với việc mọi giao dịch đều đi trên một bus vật lý duy nhất.

Trong không gian địa chỉ đó, **`Flash` (`0x0800 0000`)** đảm nhận vai trò lưu trữ ổn định mã lệnh chương trình, dữ liệu hằng số và bảng vector ngắt khi mất điện; **`SRAM1`/`SRAM2` (`0x2000 0000`)** chứa dữ liệu thay đổi trong quá trình chạy như biến toàn cục, biến cục bộ trên `Stack` và vùng cấp phát `Heap`; còn các vùng **`0x4000 0000`–`0x5003 FFFF`** ánh xạ trực tiếp tới thanh ghi điều khiển và dữ liệu của từng ngoại vi.

| Phân vùng bộ nhớ | Dải địa chỉ vật lý | Kích thước | Chức năng trên `STM32F407VET6` |
|---|:---:|:---:|---|
| **Cortex-M4 Internal** | `0xE000 0000` – `0xE00F FFFF` | 1 MB | Ngoại vi lõi: `NVIC`, `SysTick`, `SCB`, `MPU`, `FPU`, `DBG` |
| **External Device / RAM** | `0x6000 0000` – `0xDFFF FFFF` | 2 GB | Không gian bộ nhớ/thiết bị ngoài qua `FSMC` |
| **Peripherals `AHB2`** | `0x5000 0000` – `0x5003 FFFF` | 256 KB | `USB OTG FS`, `DCMI`, `RNG` |
| **Peripherals `AHB1`** | `0x4002 0000` – `0x4007 FFFF` | 384 KB | `GPIOA..I`, `RCC`, `Flash Interface`, `DMA1`, `DMA2` |
| **Peripherals `APB2`** | `0x4001 0000` – `0x4001 4FFF` | 20 KB | `TIM1/8..11`, `ADC1..3`, `USART1/6`, `SPI1`, `SYSCFG` |
| **Peripherals `APB1`** | `0x4000 0000` – `0x4000 7FFF` | 32 KB | `TIM2..7/12..14`, `USART2..5`, `I2C1..3`, `SPI2..3`, `PWR`, `DAC` |
| **Internal `SRAM2`** | `0x2001 C000` – `0x2001 FFFF` | 16 KB | RAM phụ nối qua Bus Matrix (DMA truy cập được) |
| **Internal `SRAM1`** | `0x2000 0000` – `0x2001 BFFF` | 112 KB | RAM chính (`.data`, `.bss`, Heap, Stack; DMA truy cập được) |
| **`CCM Data RAM`** | `0x1000 0000` – `0x1000 FFFF` | 64 KB | RAM nối thẳng CPU `D-Bus` (0-wait, **DMA không truy cập được**) |
| **System Memory** | `0x1FFF 0000` – `0x1FFF 77FF` | 30 KB | ROM chứa Bootloader gốc của ST |
| **Main Flash** | `0x0800 0000` – `0x0807 FFFF` | 512 KB | Flash nội vi (Sector 0–7) chứa mã chương trình & `.rodata` |
| **Boot Aliased Area** | `0x0000 0000` – `0x0007 FFFF` | 512 KB | Vùng ánh xạ phản chiếu từ `Flash`, `System Memory` hoặc `SRAM` |

<div align="center">

![Bảng phân bổ các Sector của bộ nhớ Flash STM32F40x](images/ch01/fig_1_11_diagram.png)

*Hình 1.11 – Tổ chức Sector của bộ nhớ Flash STM32F40x (RM0090).*

</div>

- **`Flash` và `ART Accelerator™`:** Ở `168 MHz`, bộ nhớ Flash vật lý cần `5 Wait States` (`LATENCY = 5`) trong dải nguồn `2.7 V – 3.6 V`. Khối `ART Accelerator` (bộ nạp trước 128-bit + Instruction/Data Cache) giúp giảm suy hao chu kỳ chờ khi chạy vòng lặp/mã tuần tự.
- **`SRAM1/2` vs `CCM RAM`:**

<div align="center">

![Bản đồ phân vùng không gian bộ nhớ SRAM và CCM RAM](images/ch01/fig_1_12_diagram.png) &nbsp;&nbsp;&nbsp; ![Đường kết nối trực tiếp giữa CCM RAM và CPU D-Bus](images/ch01/fig_1_12_ccm_ram_dbus.png)

*Hình 1.12 – Phân vùng `SRAM1`/`SRAM2` (nối Bus Matrix) và `CCM RAM` (nối thẳng `D-Bus`, không qua Bus Matrix).*

</div>

> [!CAUTION] **Giới hạn phần cứng của `CCM RAM`:**
> Do `CCM RAM` (`0x1000 0000`) nối thẳng vào `D-Bus` của CPU và không nối vào `Bus Matrix`, các bộ điều khiển `DMA1`/`DMA2` **không thể** đọc/ghi vào vùng nhớ này. Mọi bộ đệm phục vụ DMA bắt buộc phải đặt trong `SRAM1` hoặc `SRAM2`.

#### Ví dụ tổng hợp: Đường đi khi CPU bật LED1 (`PA6`, Active-Low) trên Kit F4VE
Giả sử `GPIOA` đã được cấp clock và `PA6` đã cấu hình Output:
1. Lõi Cortex-M4 thực thi lệnh ghi 32-bit (`STR`) giá trị `0x0040 0000` (bit `BR6`) vào địa chỉ **`0x4002 0018`** (`GPIOA_BASE = 0x4002 0000` + offset `BSRR = 0x18`).
2. Giao dịch đi qua **System Bus (`S-Bus`)** vào **AHB Bus Matrix**, được định tuyến sang trục **AHB1 (`168 MHz`)** tới khối **GPIOA**.
3. Mạch phần cứng `GPIOA` xóa bit 6 trong `ODR` về `0` → kéo chân `PA6` xuống `0 V` → LED1 sáng.

> [!NOTE] **Ranh giới phạm vi học phần:** Các ví dụ đề cập `DMA1`/`DMA2` trong mục này nhằm làm rõ kiến trúc Bus Matrix và giới hạn phần cứng của `CCM RAM`. Kỹ thuật lập trình và cấu hình DMA thuộc học phần *Ghép nối ngoại vi và Ứng dụng hệ thống nhúng*, không nằm trong phạm vi thực hành của học phần Cơ sở này.

---

## 1.4 Quá trình khởi động và môi trường thực thi

Khởi động (**Boot**) là toàn bộ chuỗi thao tác đưa vi điều khiển từ thời điểm thoát Reset đến khi bắt đầu chạy `main()`, chia thành hai giai đoạn phần cứng và phần mềm.

### 1.4.1 Giai đoạn phần cứng (`Hardware Boot`)

<div align="center">

![Sơ đồ mạch Reset gốc từ Figure 20 RM0090](images/ch01/fig_1_13_reset_circuit.png)

*Hình 1.13 – Sơ đồ gốc mạch tạo tín hiệu Reset hệ thống trên STM32F405xx/07xx (RM0090 Rev 21, Figure 20).*

</div>

<div align="center">

![Sơ đồ mạch nguyên lý cấu hình chân BOOT](images/ch01/fig_1_14_boot_and_startup.png) &nbsp;&nbsp;&nbsp; ![Sơ đồ khối 5 giai đoạn khởi động Boot Sequence STM32F407](images/ch02_v2/fig_02_6_boot_sequence.png)

*Hình 1.14 – Mạch chọn chân `BOOT0`/`BOOT1` và 5 khối của chuỗi khởi động (`Hardware Boot` → `Software Startup`).*

</div>

1. **Ổn định nguồn & nhả Reset:** Khi `V_DD` đạt ngưỡng hoạt động và `NRST` lên mức cao, mạch Reset bên trong giải phóng lõi Cortex-M4.
2. **Lấy mẫu chân `BOOT0` và `BOOT1` (`PB2`):** Phần cứng chốt mức logic hai chân để quyết định vùng nhớ ánh xạ về địa chỉ gốc `0x0000 0000` (**Boot Aliasing**):

| `BOOT0` | `BOOT1` (`PB2`) | Vùng nhớ ánh xạ về `0x0000 0000` | Chế độ khởi động |
| :---: | :---: | :--- | :--- |
| `0` | `X` | **Main Flash** (`0x0800 0000`) | Chạy chương trình người dùng *(mặc định trên Kit F4VE)*. |
| `1` | `0` | **System Memory** (`0x1FFF 0000`) | Chạy Bootloader gốc của ST (nạp qua USART1/USB DFU). |
| `1` | `1` | **Embedded SRAM** (`0x2000 0000`) | Chạy chương trình nạp trực tiếp trong SRAM. |

3. **Đọc 2 từ đầu tiên của Vector Table tại `0x0000 0000`:**
   - Word `0x0000 0000` → Nạp giá trị khởi tạo vào **`MSP`**.
   - Word `0x0000 0004` → Nạp địa chỉ **`Reset_Handler`** vào **`PC`**.

---

### 1.4.2 Giai đoạn phần mềm (`Software Startup` & Môi trường C Runtime) *(Chi tiết Startup & Linker Script: Tự học)*

Ngay khi `PC` nhận địa chỉ `Reset_Handler` từ Vector Table, phần mềm khởi động (nằm trong tệp startup như `startup_stm32f407xx.s` và tệp `system_stm32f4xx.c`) thực hiện tuần tự:

```text
[1. Nguồn ổn định, nhả NRST] ──► [2. Chốt BOOT0/BOOT1 → Ánh xạ 0x0000 0000]
                                                │
                                                ▼
[4. Nạp MSP (0x0000 0000)]   ◄── [3. Đọc Vector Table]
            │
            ▼
[5. Nạp PC (0x0000 0004)]    ──► [6. Thực thi Reset_Handler (startup_stm32f407xx.s)]
                                                │
                                                ▼
[8. Gọi SystemClock_Config() trong main()] ◄── [7. SystemInit() → Copy .data, Xóa .bss, C Runtime (__main)]
```

- **Vai trò của Linker Script (`.sct` trong Keil / `.ld` trong GCC):** Quy định vị trí đặt từng phân vùng bộ nhớ. Mã lệnh (`.text`) và hằng số (`.rodata`) được đặt cố định trong **Flash** (`0x0800 0000+`). Với các biến toàn cục hoặc `static` có giá trị khởi tạo khác `0` (`.data`), giá trị ban đầu được lưu trong Flash để không bị mất khi tắt nguồn, nhưng khi khởi động đoạn mã Startup phải sao chép sang **SRAM1** (`0x2000 0000+`) để chương trình có thể đọc và ghi đè trong quá trình thực thi. Ngược lại, vùng `.bss` (chứa biến toàn cục/static chưa khởi tạo hoặc khởi tạo bằng `0`) chỉ cần được Startup xóa toàn bộ về `0` trong **SRAM1** theo đúng quy chuẩn ngôn ngữ C mà không cần lưu bản sao trong Flash.
- **Phân biệt `SystemInit()` và `SystemClock_Config()`:**
  - `SystemInit()` được gọi **trước** `main()` (trong `Reset_Handler`): thiết lập trạng thái nền tảng như bật quyền truy cập FPU (`SCB->CPACR`), đưa khối `RCC` về cấu hình mặc định (chạy tạm `HSI 16 MHz`) và thiết lập `SCB->VTOR` (tùy cấu hình dự án).
  - `SystemClock_Config()` được gọi **bên trong** `main()`: chủ động nâng xung nhịp từ `HSI 16 MHz` lên cấu hình mục tiêu (`HSE 8 MHz → PLL 168 MHz`).

*(Lưu ý: Thứ tự chính xác giữa `SystemInit()` và khâu khởi tạo `.data`/`.bss`/`__main` phụ thuộc vào tệp Startup của trình biên dịch Keil ARMCC hay GCC; sinh viên cần mở trực tiếp file `startup_stm32f407xx.s` trong dự án để đối chiếu.)*

---

### 1.4.3 Bài tập Debugger: Quan sát chuỗi khởi động trước `main()`

Mục tiêu: Chứng minh chương trình **không bắt đầu ngay tại `main()`**. Trên Keil MDK (tắt tùy chọn *Run to main()* trong tab *Debug* nếu muốn dừng ngay tại `Reset_Handler`):
1. Đặt Breakpoint tại: `Reset_Handler` (trong `.s`), `SystemInit()` (trong `system_stm32f4xx.c`), đầu `main()` và ngay sau `SystemClock_Config()`.
2. Nhấn **Reset** và chạy từng bước, ghi lại giá trị thanh ghi `MSP`, `PC`, `SCB->CPACR`, `SystemCoreClock` và `RCC->CFGR` tại từng mốc.
3. Quan sát sự thay đổi của một biến toàn cục có khởi tạo (`.data`, ví dụ `uint32_t g_test = 0x12345678;`) trong cửa sổ Watch trước và sau đoạn khởi tạo C Runtime (`__main`).

---

## 1.5 Hệ thống Reset và cơ chế khởi động lại

Cần phân biệt rõ hai khái niệm:
- **Reset:** Sự kiện phần cứng đưa thanh ghi và trạng thái lõi/ngoại vi về giá trị mặc định xác định, sau đó kích hoạt lại chuỗi Boot.
- **Khởi động lại ứng dụng (App Restart):** Phần mềm tự nhảy lại điểm đầu logic mà không làm mới trạng thái thanh ghi phần cứng (dễ sót cờ ngắt hoặc cấu hình cũ nếu không Reset thật).

### 1.5.1 Các nguồn Reset trên STM32F407

| Cơ chế Reset | Nguồn kích hoạt | Phạm vi tác động & Đặc điểm cần lưu ý |
|---|---|---|
| **Power-on Reset (POR) / PDR** | Cấp nguồn `V_DD` vượt ngưỡng | Reset toàn bộ hệ thống khi bật nguồn (trừ miền Backup Domain nếu có `VBAT`). |
| **Brown-out Reset (BOR)** | Sụt áp `V_DD` dưới ngưỡng giám sát | Giữ chip ở trạng thái Reset để bảo vệ bộ nhớ/logic khi nguồn không đảm bảo. |
| **Pin Reset** | Kéo thấp chân `NRST` (nút RESET) | Reset hệ thống từ bên ngoài; không xóa các cờ nguyên nhân Reset khác nếu không tự xóa. |
| **Software Reset** | Ghi `SYSRESETREQ` vào `SCB->AIRCR` | Chương trình chủ động yêu cầu reset toàn hệ thống (trong CMSIS gọi `NVIC_SystemReset()`). |
| **IWDG Reset** | Bộ giám sát độc lập không được nạp lại kịp | Cứu hệ thống khi phần mềm treo; chạy bằng nguồn RC độc lập `LSI (~32 kHz)`. |
| **WWDG Reset** | Window Watchdog vi phạm cửa sổ thời gian | Phát hiện lỗi sai nhịp thực thi (quá sớm hoặc quá muộn) trên bus `APB1`. |

*(Chi tiết cấu hình IWDG/WWDG không bắt buộc trong chương này; mục tiêu ở đây là hiểu các nguyên nhân có thể làm hệ thống khởi động lại bất ngờ.)*

### 1.5.2 Thanh ghi `RCC_CSR` và quy trình xác định nguyên nhân Reset

Thanh ghi **`RCC_CSR`** (Offset `0x74` tại `RCC_BASE = 0x4002 3800`) lưu các bit cờ chỉ thị nguyên nhân của lần Reset gần nhất:

| Bit | Tên cờ | Ý nghĩa khi bit = `1` |
| :---: | :--- | :--- |
| 31 | `LPWRRSTF` | Reset do lỗi chế độ công suất thấp |
| 30 | `WWDGRSTF` | Reset do Window Watchdog (`WWDG`) |
| 29 | `IWDGRSTF` | Reset do Independent Watchdog (`IWDG`) |
| 28 | `SFTRSTF` | Reset do phần mềm (`NVIC_SystemReset()`) |
| 27 | `PORRSTF` | Reset do cấp nguồn / sụt áp (`POR/PDR`) |
| 26 | `PINRSTF` | Reset từ chân vật lý `NRST` |
| 25 | `BORRSTF` | Reset do mạch Brown-out (`BOR`) |
| 24 | `RMVF` | Ghi `1` vào bit này để **xóa tất cả các cờ Reset** trên |

**Quy trình kiểm tra chuẩn khi khởi động:** Trong thực tế gỡ lỗi, việc biết hệ thống vừa khởi động lại do cấp nguồn mới, do nhấn `NRST`, do phần mềm tự reset hay do bộ giám sát Watchdog (`IWDG`/`WWDG`) giúp khoanh vùng nhanh nguyên nhân treo mạch hoặc sụt áp. Vì các cờ trong `RCC->CSR` tích lũy qua các lần Reset nếu không được xóa, phần mềm cần đọc và **lưu giá trị `RCC->CSR` vào biến trạng thái trước**, sau đó mới ghi `RCC->CSR |= RCC_CSR_RMVF;` (hoặc gọi `__HAL_RCC_CLEAR_RESET_FLAGS()`) để xóa sạch cờ cũ cho lần kiểm tra kế tiếp.

---

## 1.6 Hệ thống nguồn và chế độ tiết kiệm năng lượng *(Đọc thêm / Tự học)*

### 1.6.1 Khối `PWR` và 4 chế độ hoạt động

Trong các hệ thống nhúng dùng pin hoặc yêu cầu giảm nhiệt độ hoạt động, việc quản lý nguồn nhằm cân bằng giữa hiệu năng tính toán và công suất tiêu thụ bằng cách chủ động tắt bớt xung nhịp CPU, tắt các dao động chính hoặc ngắt nguồn miền lõi khi hệ thống ở trạng thái nhàn rỗi. Khối **PWR** (Power Controller, trên bus `APB1` tại `0x4000 7000`, cần bật `RCC_APB1ENR_PWREN` trước khi cấu hình) phối hợp với thanh ghi điều khiển lõi `SCB->SCR` để đưa STM32F407 vào các chế độ tiêu thụ năng lượng khác nhau:

| Chế độ | Trạng thái CPU | Xung nhịp hệ thống (`PLL/HSI/HSE`) | Duy trì `SRAM` & Thanh ghi | Đường thoát / Đánh thức (Wake-up) |
|---|---|---|---|---|
| **`Run`** | Hoạt động bình thường | Chạy bình thường | Bình thường | — |
| **`Sleep`** | **Dừng thực thi** | Vẫn chạy (ngoại vi tiếp tục hoạt động) | **Duy trì toàn bộ** | Bất kỳ ngắt/sự kiện nào được bật (`EXTI`, `SysTick`, `TIM`,...) |
| **`Stop`** | **Dừng** | **Dừng** `HSI`, `HSE`, `PLL` (`LSI`/`LSE` có thể chạy) | **Duy trì SRAM & thanh ghi** | Ngắt ngoài `EXTI` (kể cả `RTC Alarm/Wakeup` qua EXTI); thoát ra chạy lại từ **`HSI`** |
| **`Standby`** | **Tắt miền nguồn `1.2 V`** | **Tắt hết** (trừ `LSI`/`LSE` nếu bật cho Backup) | **Mất toàn bộ SRAM1/2 & thanh ghi** | Chân `WK_UP` (`PA0`), `NRST`, `IWDG`, `RTC`; thoát ra tương đương **khởi động lại từ đầu** |

Sự khác biệt lớn nhất giữa ba chế độ tiết kiệm năng lượng nằm ở mức độ bảo toàn ngữ cảnh và cách thức phục hồi khi thức dậy. Ở chế độ **`Sleep`**, chỉ riêng lõi CPU tạm dừng nạp lệnh trong khi cây xung nhịp và mọi ngoại vi vẫn chạy bình thường, nên CPU có thể tiếp tục ngay tại câu lệnh kế tiếp khi có bất kỳ ngắt nào xảy ra. Sang chế độ **`Stop`**, toàn bộ xung nhịp tốc độ cao (`HSI`, `HSE`, `PLL`) đều bị dừng để giảm sâu dòng tiêu thụ nhưng dữ liệu trên `SRAM` và thanh ghi vẫn được giữ nguyên; khi được đánh thức qua `EXTI`, CPU chạy tiếp nhưng đang tạm dùng `HSI (16 MHz)`. Ngược lại, ở chế độ **`Standby`**, miền nguồn `1.2 V` của lõi và SRAM bị tắt hoàn toàn (ngoại trừ Backup Domain nếu được cấp nguồn), nên khi có tín hiệu đánh thức, vi điều khiển không thể tiếp tục tại lệnh đang thực hiện mà phải đi lại toàn bộ chuỗi khởi động từ đầu giống như vừa Reset.

### 1.6.2 Thanh ghi `SCB->SCR`, lệnh `WFI`/`WFE` và lưu ý đánh thức

- **`SCB->SCR` (System Control Register trong lõi Cortex-M4):**
  - `SLEEPDEEP` (bit 2): `0` → vào chế độ **`Sleep`**; `1` → kết hợp với bit `PDDS` trong `PWR->CR` để vào **`Stop`** (`PDDS = 0`) hoặc **`Standby`** (`PDDS = 1`).
  - `SLEEPONEXIT` (bit 1): Nếu đặt `= 1`, CPU tự động quay lại trạng thái ngủ ngay sau khi thoát khỏi một ISR (hữu ích cho hệ thống hoàn toàn hướng sự kiện).
- **Lệnh vào chế độ ngủ:** Khi phần mềm đã cấu hình xong `SLEEPDEEP`/`PDDS`, CPU thực thi lệnh **`__WFI()`** (*Wait For Interrupt*) trong trường hợp muốn tạm dừng cho tới khi có ngắt hợp lệ đánh thức, hoặc **`__WFE()`** (*Wait For Event*) khi hệ thống đồng bộ bằng tín hiệu sự kiện phần cứng (`Event line` / `SEV`) mà không cần nhảy vào ISR.
- **Lưu ý thực tế khi quay lại từ `Stop`:** Vì `HSE` và `PLL` bị tắt trong chế độ `Stop`, sau khi được đánh thức bởi `EXTI`, phần mềm cần gọi lại `SystemClock_Config()` nếu muốn khôi phục tốc độ `168 MHz`. Ngoài ra, khi gỡ lỗi qua SWD, chế độ `Sleep`/`Stop` có thể làm mất kết nối Debugger nếu chưa cấu hình các bit giữ Debug trong `DBGMCU->CR`.

---

## 1.7 Hệ thống nguồn xung nhịp RCC

### 1.7.1 Cơ chế `Clock Gating` và công suất tiêu thụ động CMOS

Trong mạch số CMOS, công suất tiêu thụ động tỷ lệ thuận với tần số chuyển mạch:

$$
P_{\text{dynamic}} = \alpha \cdot C \cdot V_{DD}^2 \cdot f
$$

Mặc định sau Reset, khối **RCC** (`0x4002 3800`) ngắt xung nhịp tới hầu hết ngoại vi thông qua cơ chế **Clock Gating** (Hình 1.15a–b) nhằm giảm công suất tiêu thụ động *(lưu ý: Clock Gating không triệt tiêu dòng rò tĩnh của transistor)*.

<div align="center">

![Vùng Clock Enable trích từ Figure 21 RM0090](images/ch01/fig_1_15_clock_gating.png) &nbsp;&nbsp;&nbsp; ![Sơ đồ khối phân rã cơ chế Clock Gating](images/ch02_v2/fig_02_1_clock_gating.png)

*Hình 1.15 – Cổng cho phép xung nhịp (RM0090 Figure 21) và mô hình 4 khối của cơ chế Clock Gating.*

</div>

> [!IMPORTANT] **Quy tắc bắt buộc:**
> Luôn bật bit Enable của ngoại vi trong `RCC->AHB1ENR` / `APB1ENR` / `APB2ENR` **và đọc lại thanh ghi RCC** (`(void)RCC->AHB1ENR;`) để đồng bộ trễ bus **trước khi** ghi bất kỳ thanh ghi cấu hình nào của ngoại vi đó.

---

### 1.7.2 Bốn nguồn xung nhịp gốc (`HSI`, `HSE`, `LSI`, `LSE`) và hệ thống `CSS`

<div align="center">

![Sơ đồ khối bốn nguồn xung nhịp gốc STM32F407VET6](images/ch01/fig_1_16_clock_sources.png) &nbsp;&nbsp;&nbsp; ![Cấu hình phần cứng HSE/LSE từ Figure 22 RM0090](images/ch02_v2/fig_02_2b_hse_lse_sources.png)

*Hình 1.16 – Bốn nguồn xung nhịp gốc (`HSI`, `HSE`, `LSI`, `LSE`) và cấu hình phần cứng `HSE`/`LSE` (RM0090 Figure 22).*

</div>

| Nguồn | Tần số danh định | Loại dao động | Đặc tính & Phạm vi sử dụng chuẩn |
| :---: | :---: | :--- | :--- |
| **`HSI`** | `16 MHz` | RC nội | Mặc định sau Reset (~1% ở 25 °C, trôi theo nhiệt độ/`V_DD`); nguồn dự phòng khi CSS kích hoạt. |
| **`HSE`** | **`8 MHz`** *(Kit F4VE)* | Thạch anh ngoài (`PH0`/`PH1`) hoặc Bypass | Độ ổn định cao; nguồn tham chiếu chuẩn cho `Main PLL` đạt `168 MHz`. |
| **`LSI`** | `~32 kHz` | RC nội công suất thấp | Sai số lớn; cấp cho bộ giám sát `IWDG` và `RTC` dự phòng. |
| **`LSE`** | `32.768 kHz` | Thạch anh ngoài (`PC14`/`PC15`) | $32\,768 = 2^{15}\text{ Hz}$ dễ chia xuống `1 Hz` cho đồng hồ thời gian thực `RTC`. |

#### Hệ thống giám sát xung nhịp `CSS` (Clock Security System) *(Đọc thêm)*

<div align="center">

![Sơ đồ khối hệ thống giám sát an toàn xung nhịp CSS](images/ch01/fig_1_17_css.png)

*Hình 1.17 – Cơ chế bảo vệ khi mất xung `HSE` của hệ thống `CSS`.*

</div>

Khi bật `RCC_CR_CSSON`: nếu `HSE` mất dao động, phần cứng tự động tắt `HSE`, chuyển `SYSCLK` về `HSI (16 MHz)` (nếu đang chạy từ `HSE`/`PLL`), dựng cờ `CSSF` trong `RCC->CIR`, phát ngắt **`NMI`** và kích hoạt ngõ **Break** của `TIM1`/`TIM8`. Trong `NMI_Handler()` cần xóa cờ `CSSC`, gọi `SystemCoreClockUpdate()` và đặt cờ báo cho vòng lặp chính xử lý an toàn.

---

### 1.7.3 Bộ nhân tần `Main PLL` và Cây phân phối xung nhịp (`Clock Tree`)

<div align="center">

![Sơ đồ khối Main PLL trên STM32F407 theo RM0090](images/ch01/fig_1_18_main_pll.png)

*Hình 1.18 – Cấu trúc 5 khối của `Main PLL` với bộ tham số chuẩn (`HSE = 8 MHz; M = 4, N = 168, P = 2, Q = 7`).*

</div>

Công thức và kiểm chứng ràng buộc theo **RM0090 Rev 21 (Mục 7.3.2)**:
- $f_{\text{VCO-IN}} = \frac{\text{HSE}}{M} = \frac{8\text{ MHz}}{4} = 2\text{ MHz}$ *(hợp lệ trong dải $1 \dots 2\text{ MHz}$, khuyến nghị $2\text{ MHz}$ giảm jitter)*.
- $f_{\text{VCO-OUT}} = f_{\text{VCO-IN}} \times N = 2\text{ MHz} \times 168 = 336\text{ MHz}$ *(hợp lệ trong dải $192 \dots 432\text{ MHz}$)*.
- $f_{\text{PLLCLK}} = \frac{f_{\text{VCO-OUT}}}{P} = \frac{336\text{ MHz}}{2} = 168\text{ MHz} \implies \text{SYSCLK} = 168\text{ MHz}$.
- $f_{\text{PLL48CK}} = \frac{f_{\text{VCO-OUT}}}{Q} = \frac{336\text{ MHz}}{7} = 48\text{ MHz}$ *(cấp cho `USB OTG FS`, `RNG`, `SDIO`)*.

<div align="center">

![Sơ đồ gốc toàn cảnh Figure 21 Clock tree từ RM0090](images/ch01/fig_1_19_clock_tree_full.png)

*Hình 1.19 – Sơ đồ gốc Cây phân phối xung nhịp STM32F405xx/07xx (RM0090 Rev 21, Figure 21).*

</div>

<div align="center">

![Sơ đồ khối phân rã Cây phân phối xung nhịp STM32F407](images/ch01/fig_1_20_clock_tree_blocks.png)

*Hình 1.20 – Phân rã 5 khối phân phối chính (`SW/SWS`, `HPRE`, `PPRE1`, `PPRE2`, `Timer ×2`) và ngõ xuất kiểm tra `MCO1`/`MCO2`.*

</div>

#### Bảng tổng hợp miền xung nhịp chuẩn (áp dụng toàn giáo trình)

| Miền xung nhịp | Bộ chia / Quy tắc | Tần số chuẩn | Ghi chú quan trọng |
|---|---| :---: |---|
| `SYSCLK` / `HCLK` | `SW = PLL`, `HPRE = /1` | **`168 MHz`** | CPU, Flash, SRAM, DMA, GPIO, SysTick (`/1`) |
| `PCLK1` (APB1) | `PPRE1 = /4` (`≤ 42 MHz`) | **`42 MHz`** | I2C, DAC, USART2/3, thanh ghi ngoại vi APB1 |
| **`TIM_APB1`** (`TIM2–7, 12–14`) | Do `PPRE1 = 4 > 1` → **`× 2`** | **`84 MHz`** | **Không lấy nhầm `42 MHz`** khi tính PSC/ARR |
| `PCLK2` (APB2) | `PPRE2 = /2` (`≤ 84 MHz`) | **`84 MHz`** | ADC, SPI1, USART1/6, SYSCFG |
| **`TIM_APB2`** (`TIM1, 8–11`) | Do `PPRE2 = 2 > 1` → **`× 2`** | **`168 MHz`** | **Không lấy nhầm `84 MHz`** khi tính PSC/ARR |

---

### 1.7.4 Các thanh ghi điều khiển khối RCC cốt lõi (`RCC_BASE = 0x4002 3800`)

| Thanh ghi | Offset | Trường bit trọng tâm cần tra cứu |
| :--- | :---: | :--- |
| `RCC_CR` | `0x00` | `HSION/HSIRDY` `[1:0]`, `HSEON/HSERDY` `[17:16]`, `HSEBYP` `[18]`, `CSSON` `[19]`, `PLLON/PLLRDY` `[25:24]` |
| `RCC_PLLCFGR` | `0x04` | `PLLM` `[5:0]`, `PLLN` `[14:6]`, `PLLP` `[17:16]`, `PLLSRC` `[22]`, `PLLQ` `[27:24]` → Chuẩn `168 MHz`: **`0x07402A04`** |
| `RCC_CFGR` | `0x08` | `SW` `[1:0]`, `SWS` `[3:2]`, `HPRE` `[7:4]`, `PPRE1` `[12:10]`, `PPRE2` `[15:13]`, `MCO1/2` |
| `RCC_CIR` | `0x0C` | Cờ và xóa cờ ngắt clock (`CSSF`, `CSSC`) |
| `RCC_AHB1ENR` | `0x30` | Bật/tắt Clock Gating cho `GPIOA..I`, `DMA1/2`, `CRC` |
| `RCC_APB1ENR` | `0x40` | Bật/tắt Clock Gating cho `TIM2..7`, `PWREN`, `I2C`, `USART2/3`, `DAC` |
| `RCC_APB2ENR` | `0x44` | Bật/tắt Clock Gating cho `TIM1/8..11`, `USART1/6`, `SPI1`, `ADC1..3`, `SYSCFGEN` |
| `RCC_CSR` | `0x74` | `LSION/LSIRDY` `[1:0]` và các cờ nguyên nhân Reset `[31:24]` |

---

## 1.8 Cấu hình và kiểm chứng Clock Tree chuẩn (`168 MHz`)

Thực hiện theo đúng quy trình chuẩn của giáo trình: **Điều kiện phần cứng → CubeMX/HAL → Keil Debugger → Đối chiếu thanh ghi CMSIS-Device**.

### 1.8.1 Điều kiện tiên quyết (`PWR Scale 1`, `Flash Latency 5WS`, `HSE_VALUE`)

Trước khi chuyển `SYSCLK` lên `168 MHz`, bắt buộc phải đáp ứng đủ 3 điều kiện:
1. **`HSE_VALUE = 8000000U`:** Khai báo đúng trong CubeMX / `stm32f4xx_hal_conf.h` / Preprocessor Symbols (tránh giá trị mặc định `25000000U` của thư viện ST làm sai toàn bộ thời gian hệ thống).
2. **`PWR->CR` chọn Voltage Scale 1 (`VOS = 1`):** Bắt buộc khi chạy `168 MHz` trên STM32F407 *(F407 không có chế độ Over-drive như F42x/43x)*.
3. **`FLASH->ACR` đặt `LATENCY = 5WS`:** Với dải nguồn `2.7 V – 3.6 V` và `168 MHz` (RM0090 Mục 3.5.1), phải cấu hình `5 Wait States` **trước** khi chuyển sang PLL; kết hợp bật `ICEN`, `DCEN`, `PRFTEN` (ART Accelerator).

### 1.8.2 Triển khai bằng CubeMX & HAL (Project mẫu `STM32F407VET6_F4VE_BASE`)

<div align="center">

![Cấu hình Cây xung nhịp chuẩn trên STM32CubeMX](images/ch01/fig_1_21_cubemx_clock_tree_168mhz.png)

*Hình 1.21 – Thiết lập Clock Tree chuẩn `168 MHz` trên STM32CubeMX từ `HSE = 8 MHz` (lưu ý đặt `/Q = /7` để `PLL48CK = 48 MHz`).*

</div>

Mã nguồn `SystemClock_Config()` chuẩn do STM32CubeMX sinh ra cho thư viện **STM32CubeF4 HAL**:

```c
void SystemClock_Config(void)
{
    RCC_OscInitTypeDef RCC_OscInitStruct = {0};
    RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

    /* 1. Bật clock PWR và chọn Voltage Scale 1 */
    __HAL_RCC_PWR_CLK_ENABLE();
    __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

    /* 2. Cấu hình nguồn dao động HSE (8 MHz) và Main PLL */
    RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
    RCC_OscInitStruct.HSEState       = RCC_HSE_ON;
    RCC_OscInitStruct.PLL.PLLState   = RCC_PLL_ON;
    RCC_OscInitStruct.PLL.PLLSource  = RCC_PLLSOURCE_HSE;
    RCC_OscInitStruct.PLL.PLLM       = 4;
    RCC_OscInitStruct.PLL.PLLN       = 168;
    RCC_OscInitStruct.PLL.PLLP       = RCC_PLLP_DIV2;
    RCC_OscInitStruct.PLL.PLLQ       = 7;
    if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK) {
        Error_Handler();
    }

    /* 3. Cấu hình SYSCLK, các bộ chia AHB/APB và Flash Latency 5WS */
    RCC_ClkInitStruct.ClockType      = RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_HCLK
                                     | RCC_CLOCKTYPE_PCLK1  | RCC_CLOCKTYPE_PCLK2;
    RCC_ClkInitStruct.SYSCLKSource   = RCC_SYSCLKSOURCE_PLLCLK;
    RCC_ClkInitStruct.AHBCLKDivider  = RCC_SYSCLK_DIV1;
    RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV4;
    RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV2;
    if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_5) != HAL_OK) {
        Error_Handler();
    }
}
```

### 1.8.3 Kiểm chứng trên Keil Debugger

Đặt 2 Breakpoint: **Mốc A** ngay trước `SystemClock_Config()` và **Mốc B** ngay sau `SystemClock_Config()`. Quan sát trong cửa sổ **System Viewer / SFRs (`RCC`, `FLASH`, `PWR`)** và **Watch (`SystemCoreClock`)**:

| Đối tượng quan sát | Giá trị kỳ vọng tại Mốc A (mới vào `main`) | Giá trị kỳ vọng tại Mốc B (sau cấu hình) |
|---|---|---|
| `SystemCoreClock` | `16000000` (`16 MHz` HSI) | **`168000000`** (`168 MHz`) |
| `RCC->CR` | `HSION = 1, HSIRDY = 1, HSEON = 0, PLLON = 0` | `HSEON = HSERDY = PLLON = PLLRDY = 1` |
| `RCC->PLLCFGR` | Giá trị mặc định sau Reset (`0x24003010`) | **`0x07402A04`** (`M=4, N=168, P=2, Q=7, HSE`) |
| `RCC->CFGR` | `SWS = 00` (`HSI`), `HPRE = PPRE1 = PPRE2 = 0` | `SWS = 10` (`PLL`), `PPRE1 = 5` (`/4`), `PPRE2 = 4` (`/2`) |
| `FLASH->ACR` | `LATENCY = 0` | `LATENCY = 5`, `PRFTEN = ICEN = DCEN = 1` |
| `PWR->CR` (`VOS`) | `1` (mặc định Reset ở F407) | `1` (`Voltage Scale 1`) |

### 1.8.4 Đối chiếu cấu hình bằng CMSIS-Device (thanh ghi trực tiếp)

> [!TIP] **Lưu ý sư phạm cho Buổi 1:** Ở thời điểm Buổi 1, sinh viên chưa học sâu về toán tử bit và con trỏ thanh ghi (sẽ học ở **Chương 02**). Đoạn mã dưới đây dùng để **đối chiếu trực quan** xem các hàm HAL ở Mục 1.8.2 đang tác động xuống những thanh ghi phần cứng nào; sinh viên sẽ quay lại phân tích chi tiết cú pháp mặt nạ bit sau khi hoàn thành Chương 02.

Sau khi đã chạy và thấy kết quả HAL trên Debugger, đoạn mã dưới đây giúp đối chiếu từng thao tác HAL xuống thanh ghi phần cứng thông qua các định nghĩa chuẩn của **CMSIS-Device** (`stm32f407xx.h`):

```c
#include "stm32f4xx.h"

#define CLK_TIMEOUT 500000UL

uint32_t SystemClock_Config_CMSIS(void)
{
    uint32_t timeout;

    /* 1. Bật clock PWR và chọn Voltage Scale 1 */
    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    (void)RCC->APB1ENR;
    PWR->CR |= PWR_CR_VOS;

    /* 2. Bật HSE và chờ HSERDY */
    RCC->CR |= RCC_CR_HSEON;
    timeout = CLK_TIMEOUT;
    while (((RCC->CR & RCC_CR_HSERDY) == 0U) && (timeout > 0U)) { timeout--; }
    if ((RCC->CR & RCC_CR_HSERDY) == 0U) { RCC->CR &= ~RCC_CR_HSEON; return 1U; }

    /* 3. Cấu hình Flash Latency 5WS + ART Accelerator TRƯỚC khi tăng SYSCLK */
    FLASH->ACR = FLASH_ACR_ICEN | FLASH_ACR_DCEN | FLASH_ACR_PRFTEN | FLASH_ACR_LATENCY_5WS;
    if ((FLASH->ACR & FLASH_ACR_LATENCY) != FLASH_ACR_LATENCY_5WS) { return 2U; }

    /* 4. Thiết lập bộ chia bus: AHB /1, APB1 /4, APB2 /2 */
    RCC->CFGR &= ~(RCC_CFGR_HPRE | RCC_CFGR_PPRE1 | RCC_CFGR_PPRE2);
    RCC->CFGR |= (RCC_CFGR_HPRE_DIV1 | RCC_CFGR_PPRE1_DIV4 | RCC_CFGR_PPRE2_DIV2);

    /* 5. Cấu hình Main PLL (M=4, N=168, P=2 [00], Q=7, nguồn HSE) */
    RCC->PLLCFGR = (4U << RCC_PLLCFGR_PLLM_Pos)
                 | (168U << RCC_PLLCFGR_PLLN_Pos)
                 | (0U << RCC_PLLCFGR_PLLP_Pos)
                 | RCC_PLLCFGR_PLLSRC_HSE
                 | (7U << RCC_PLLCFGR_PLLQ_Pos);

    /* 6. Bật Main PLL và chờ PLLRDY */
    RCC->CR |= RCC_CR_PLLON;
    timeout = CLK_TIMEOUT;
    while (((RCC->CR & RCC_CR_PLLRDY) == 0U) && (timeout > 0U)) { timeout--; }
    if ((RCC->CR & RCC_CR_PLLRDY) == 0U) { RCC->CR &= ~RCC_CR_PLLON; return 3U; }

    /* 7. Chuyển SYSCLK sang PLLCLK và chờ SWS xác nhận */
    RCC->CFGR &= ~RCC_CFGR_SW;
    RCC->CFGR |= RCC_CFGR_SW_PLL;
    timeout = CLK_TIMEOUT;
    while (((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) && (timeout > 0U)) { timeout--; }
    if ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) { return 4U; }

    /* 8. Cập nhật biến SystemCoreClock theo thanh ghi thực tế */
    SystemCoreClockUpdate();
    return 0U;
}
```

---

## 1.9 Tổng kết, câu hỏi ôn tập và bài tập

### 1.9.1 Tóm tắt chương
1. **Lõi Cortex-M4 & Thực thi:** Kiến trúc Harvard cải tiến, Pipeline 3 tầng, tập lệnh Thumb/Thumb-2, có FPU/DSP; vận hành ở **`Thread Mode`** (chương trình chính) và **`Handler Mode`** (Exception/ISR) với cơ chế tự động cất/rút **Stack Frame** 8 thanh ghi và `EXC_RETURN` trong `LR`.
2. **Bus Matrix & Memory Map:** 8 Masters / 7 Slaves cho phép CPU và DMA chạy song song trên các Slave khác nhau; nhớ giới hạn **`CCM RAM` (`0x1000 0000`) không truy cập được bởi DMA**.
3. **Khởi động, Reset & Nguồn:** Phân biệt **Reset** (kiểm tra nguyên nhân qua `RCC->CSR` và xóa bằng `RMVF`), **Boot** (`BOOT0/1` ánh xạ `0x0000 0000` → `MSP` & `PC` → `Reset_Handler` → `SystemInit()` → `.data/.bss` → `main()`), và 4 chế độ nguồn (`Run`, `Sleep`, `Stop`, `Standby`).
4. **Clock Tree chuẩn `168 MHz`:** Luôn bật `Clock Gating` trước khi cấu hình ngoại vi; dùng `HSE = 8 MHz` (`HSE_VALUE = 8000000U`), `M=4, N=168, P=2, Q=7`, `PWR Scale 1`, `FLASH 5WS`, cho `PCLK1 = 42 MHz` (`TIM_APB1 = 84 MHz`) và `PCLK2 = 84 MHz` (`TIM_APB2 = 168 MHz`).

### 1.9.2 Câu hỏi ôn tập
1. Giải thích vì sao kiến trúc Harvard cải tiến trên STM32F407 vẫn có thể xảy ra tranh chấp bus khi CPU và DMA hoạt động đồng thời.
2. Phân biệt `Thread Mode` và `Handler Mode`, `MSP` và `PSP`. Phần cứng Cortex-M4 tự động làm những gì khi vào và thoát một Exception?
3. Vì sao không được đặt bộ đệm DMA trong vùng nhớ `CCM Data RAM` (`0x1000 0000`)?
4. Phân biệt **Reset** và **Boot**. Trình bày vai trò của `Reset_Handler`, `SystemInit()`, `.data`, `.bss` và `SystemClock_Config()`.
5. So sánh 4 chế độ `Run`, `Sleep`, `Stop`, `Standby` về trạng thái CPU, xung nhịp, SRAM và cách đánh thức.
6. Giải thích quy tắc nhân đôi xung nhịp Timer trên `APB1` (`84 MHz`) và `APB2` (`168 MHz`) trong cấu hình chuẩn `168 MHz`.

### 1.9.3 Bài tập áp dụng và khảo sát Debugger

1. **Bài tập 1 (Phân tích khởi động & Startup trên Debugger):** Trên dự án `STM32F407VET6_F4VE_BASE`, đặt Breakpoint tại `Reset_Handler`, `SystemInit()`, `main()` và sau `SystemClock_Config()`. Ghi lại giá trị `MSP`, `PC`, `SCB->CPACR`, `RCC->CFGR` và `SystemCoreClock` ở từng mốc.
2. **Bài tập 2 (Tính toán PLL & Thanh ghi):** Một bo mạch dùng thạch anh `HSE = 12 MHz`. Tính `M, N, P, Q` để đạt `SYSCLK = 168 MHz`, `PLL48CK = 48 MHz` với `f_VCO_IN = 2 MHz`, và tính giá trị thập lục phân của `RCC_PLLCFGR` *(Đáp số tham chiếu: `M=6, N=168, P=2, Q=7`, `RCC_PLLCFGR = 0x07402A06`)*.
3. **Bài tập 3 (Tính toán Timer Clock):** Với `TIM_APB1 = 84 MHz` và `TIM_APB2 = 168 MHz`:
   - Tính `TIM6->PSC` và `TIM6->ARR` để tạo chu kỳ tràn `T = 0,5 s` với `f_CNT = 10 kHz` *(Đáp số: `PSC = 8399, ARR = 4999`)*.
   - Đặt `TIM1->PSC = 0`, tính `TIM1->ARR` để tạo chu kỳ tràn `T = 50 µs` (`f_UEV = 20 kHz`) *(Đáp số: `ARR = 8399`)*.
4. **Bài tập 4 (Quan sát Exception & Stack):** Mở dự án mẫu `STM32F407VET6_F4VE_BASE` (đã kích hoạt sẵn ngắt `SysTick 1 ms` trong `HAL_Init()`), đặt Breakpoint bên trong hàm `SysTick_Handler()` tại tệp `stm32f4xx_it.c`. Khi CPU dừng trong ISR, quan sát cửa sổ **Registers** (`xPSR.IPSR`, `LR = EXC_RETURN`, `SP = MSP`) và xem 8 từ `Stack Frame` tại địa chỉ `MSP` trong cửa sổ **Memory**.
5. **Bài tập 5 (Phân tích nguyên nhân Reset qua `RCC_CSR`):** Viết đoạn mã đọc `RCC->CSR` ngay đầu `main()` lưu vào biến toàn cục `g_reset_flags` rồi xóa cờ bằng `RCC->CSR |= RCC_CSR_RMVF;`. Thực hiện 3 tình huống: (a) Rút/cắm nguồn USB, (b) Nhấn nút `RESET` (`NRST`), (c) Gọi `NVIC_SystemReset()`. Quan sát cờ tương ứng trên Watch.

### 1.9.4 Tài liệu tham khảo
1. STMicroelectronics, *RM0090 Reference Manual (Rev 21) – STM32F405/415, STM32F407/417...*, Chapters 2, 3, 5, 6, 7.
2. STMicroelectronics, *PM0214 – STM32 Cortex-M4 MCUs and MPUs Programming Manual*.
3. ARM, *DUI 0553A – Cortex-M4 Devices Generic User Guide*.
4. STMicroelectronics, *STM32F407xx Datasheet* & *UM1725 – Description of STM32F4 HAL and Low-Layer Drivers*.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 00: Lời nói đầu & Khung đề cương](Chương%2000%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 02: Cơ sở ngôn ngữ C trong lập trình Bare-Metal →](Chương%2002%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_01 #thread_mode #handler_mode #exception #bus_matrix #memory_map #boot_sequence #reset #pwr #sleep_stop_standby #clock_tree #rcc #168mhz #hal #cmsis #debugger
