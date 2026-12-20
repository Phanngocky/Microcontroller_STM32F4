> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 00: Lời nói đầu & Khung đề cương](Chương%2000%20(Mới)%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 02: Cơ sở ngôn ngữ C trong lập trình Bare-Metal →](Chương%2002%20(Mới)%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md)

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

> [!NOTE] **Phân định phạm vi Buổi 1 và Liên kết thực hành (`Lab00`):**
> - **Kiến thức bắt buộc trên lớp (Buổi 1):** Vai trò lõi ARM Cortex-M4, Ma trận Bus (`AHB`/`APB`), Memory Map tổng quan, luồng khởi động từ Reset đến `main()`, nguồn xung `HSI`/`HSE`, `Main PLL (168 MHz)`, `Clock Gating` và quy tắc nhân đôi `Timer Clock` (`84 MHz` / `168 MHz`).
> - **Nội dung đọc thêm / Tự học:** Chi tiết phân vùng bộ nhớ (Mục 1.3.2), phân tích sâu Startup Code, Linker Script và Vector Table (Mục 1.4.2), hệ thống `CSS` (Mục 1.7.2) và các chế độ tiết kiệm năng lượng `Sleep`/`Stop`/`Standby` (Mục 1.6).
> - **Liên kết thực hành Buổi 1 (`Lab00` – `B1-01` đến `B1-09`):** Cài đặt Keil MDK, STM32CubeMX và ST-Link Driver; mở, biên dịch và nạp project mẫu `STM32F407VET6_F4VE_BASE` điều khiển LED `PA6` bằng HAL; làm quen Debugger (đặt Breakpoint, quan sát biến và các thanh ghi `RCC`/`GPIO`).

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

#### Kiến trúc Harvard cải tiến (*Modified Harvard Architecture*)
Trong kiến trúc **Von-Neumann** cổ điển, bộ nhớ mã lệnh và bộ nhớ dữ liệu dùng chung một không gian địa chỉ và một trục bus duy nhất, khiến CPU không thể vừa nạp lệnh vừa đọc hoặc ghi dữ liệu trong cùng một chu kỳ (*điểm nghẽn Von-Neumann*). Để khắc phục hạn chế này, lõi **Cortex-M4** áp dụng kiến trúc **Harvard cải tiến**, tách biệt đường nạp lệnh (**`I-Code Bus`**) với các đường truy xuất dữ liệu (**`D-Code Bus`** và **`System Bus`**). Nhờ đó, bộ xử lý có thể nạp lệnh từ Flash đồng thời với việc đọc hoặc ghi dữ liệu trên SRAM trong đa số tình huống. Tuy nhiên, vì các tuyến bus này cùng hội tụ về **Ma trận Bus (`AHB Bus Matrix`)** và dùng chung một không gian địa chỉ `4 GB` thống nhất, sự tranh chấp truy cập vẫn có thể xảy ra nếu hai bộ chủ (*Master*, chẳng hạn CPU và DMA) cùng hướng tới **cùng một bộ tớ (*Slave*)** tại một thời điểm.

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

Mục này trang bị mô hình vận hành của lõi Cortex-M4 khi chuyển từ luồng chạy bình thường sang xử lý ngắt và ngoại lệ; chi tiết lập trình thanh ghi NVIC (`ISER`, `IPR`, `PRIGROUP`) cùng ngắt ngoài `EXTI` sẽ được trình bày chuyên sâu ở **Chương 05**.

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

Lõi ARM Cortex-M4 quản lý quá trình xử lý chương trình thông qua hai chế độ thực thi phần cứng riêng biệt là **`Thread Mode`** và **`Handler Mode`**. Việc phân tách này giúp hệ thống vừa bảo đảm tính ổn định cho các tác vụ nền, vừa phản hồi nhanh chóng và an toàn khi có sự kiện ngắt hoặc lỗi phần cứng xảy ra.

**`Thread Mode`** là chế độ thực thi mặc định của chương trình ứng dụng thông thường, bắt đầu từ hàm `main()` và các hàm con do nó gọi. Ngay sau khi khởi động lại (Reset), CPU vận hành ở `Thread Mode` với mức đặc quyền (*Privileged*) và sử dụng con trỏ ngăn xếp chính **`MSP`** (*Main Stack Pointer*). Trong các hệ thống có sử dụng hệ điều hành thời gian thực (RTOS), phần mềm có thể cấu hình thanh ghi **`CONTROL`** để chuyển các tác vụ người dùng (*task*) sang chạy ở mức không đặc quyền (*Unprivileged*) và dùng con trỏ ngăn xếp tiến trình **`PSP`** (*Process Stack Pointer*), nhằm cách ly vùng nhớ ngăn xếp của ứng dụng với nhân hệ điều hành.

**`Handler Mode`** là chế độ chuyên dụng dành riêng cho việc thực thi các trình phục vụ ngoại lệ và ngắt (*Exception Handler*), bao gồm ngắt ngoại vi (`IRQ`), ngắt định thời hệ thống (`SysTick_Handler`) và các ngoại lệ lỗi lõi (`NMI_Handler`, `HardFault_Handler`). Khác với `Thread Mode`, khi hoạt động ở `Handler Mode`, bộ xử lý luôn chạy ở mức đặc quyền cao nhất và sử dụng con trỏ ngăn xếp chính `MSP` để bảo đảm toàn quyền truy cập tài nguyên hệ thống khi xử lý sự cố.

Về bản chất, quá trình chuyển đổi từ `Thread Mode` sang `Handler Mode` khi có ngắt xảy ra được thực hiện hoàn toàn tự động bằng phần cứng. Lõi Cortex-M4 sẽ tự động cất các thanh ghi ngữ cảnh (`R0–R3`, `R12`, `LR`, `PC`, `xPSR`) vào ngăn xếp, tự động chuyển con trỏ ngăn xếp về `MSP` (nếu trước đó đang dùng `PSP`), đồng thời nạp địa chỉ của trình phục vụ ngắt tương ứng từ bảng vector ngắt vào bộ đếm chương trình (`PC`). Toàn bộ quá trình này là sự chuyển đổi luồng thực thi ngay bên trong cùng một ảnh chương trình duy nhất (*firmware image*) với độ trễ cực thấp, hoàn toàn khác với cơ chế chuyển đổi tiến trình trong các hệ điều hành đa nhiệm có không gian địa chỉ tách biệt.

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

Lõi `Cortex-M4` sử dụng ba tuyến bus độc lập có độ rộng dữ liệu `32-bit` để kết nối với hệ thống bộ nhớ và ngoại vi bên ngoài lõi. Các tuyến bus này gồm **`I-Code Bus`** (*Instruction Code Bus* – Bus truy cập mã lệnh), **`D-Code Bus`** (*Data Code Bus* – Bus truy cập dữ liệu trong vùng mã) và **`S-Bus`** (*System Bus* – Bus hệ thống). Việc tách riêng đường truy cập lệnh và đường truy cập dữ liệu giúp lõi xử lý có thể thực hiện các hoạt động truy cập khác nhau mà không phải sử dụng chung một tuyến bus trong mọi trường hợp.

1. **`I-Code Bus` (*Instruction Code Bus*):** Được sử dụng chủ yếu để nạp lệnh từ vùng nhớ chứa chương trình. Tuyến bus này kết nối với giao diện truy cập lệnh của `Flash` và có thể phục vụ việc lấy lệnh từ các vùng nhớ mã khác được hỗ trợ trong hệ thống. Dải địa chỉ `0x0000 0000 – 0x1FFF FFFF` thuộc *Code region* trong bản đồ địa chỉ của Cortex-M4; đây là vùng địa chỉ kiến trúc, không có nghĩa toàn bộ dải địa chỉ này đều tương ứng với bộ nhớ Flash vật lý của `STM32F407`.
2. **`D-Code Bus` (*Data Code Bus*):** Được sử dụng để CPU đọc dữ liệu nằm trong vùng nhớ chứa mã lệnh, chẳng hạn các hằng số hoặc bảng tra cứu được lưu trong `Flash`. Ngoài đường truy cập qua hệ thống bus, `D-Code` còn có kết nối riêng tới **`CCM RAM`** (*Core Coupled Memory* – Bộ nhớ ghép nối trực tiếp với lõi). Nhờ kết nối này, CPU có thể truy cập `CCM RAM` với độ trễ thấp. `CCM RAM` không phải là một Slave của `Bus Matrix` và không thể được các bộ điều khiển `DMA` truy cập trực tiếp.
3. **`S-Bus` (*System Bus*):** Đảm nhiệm các giao dịch truy cập dữ liệu trong `SRAM`, các thanh ghi ngoại vi và bộ nhớ ngoài. Thông qua tuyến bus này, CPU có thể truy cập `SRAM1`, `SRAM2`, các ngoại vi thuộc `AHB1`, `AHB2`, `APB1`, `APB2` và bộ nhớ ngoài được kết nối thông qua `FSMC` (*Flexible Static Memory Controller* – Bộ điều khiển bộ nhớ tĩnh linh hoạt). Ngoài việc truy cập dữ liệu, `S-Bus` cũng có thể được sử dụng để lấy lệnh trong một số trường hợp, nhưng đây không phải là tuyến chuyên dụng tối ưu cho việc nạp lệnh như `I-Code Bus`.

Ba tuyến bus có nhiệm vụ khác nhau nhưng phối hợp trong quá trình thực thi chương trình. Chẳng hạn, CPU có thể sử dụng `I-Code Bus` để nạp lệnh từ `Flash`, đồng thời sử dụng `D-Code Bus` để đọc một hằng số trong `Flash` hoặc `CCM RAM`. Trong khi đó, `S-Bus` đảm nhiệm việc truy cập dữ liệu trong `SRAM` hoặc đọc, ghi các thanh ghi ngoại vi. Cách tổ chức này giúp giảm sự phụ thuộc vào một đường truy cập duy nhất và nâng cao hiệu quả trao đổi dữ liệu giữa lõi xử lý với hệ thống bên ngoài. Để tránh nghẽn cổ chai khi CPU và các bộ truyền dữ liệu trực tiếp (`DMA`) cùng hoạt động, `STM32F407` sử dụng **Multi-layer AHB Bus Matrix** gồm **8 Masters** và **7 Slaves** (**Hình 1.9**):

<div align="center">

![Ma trận Bus Matrix 8 Master và 7 Slave trên STM32F407](images/ch01/fig_1_9_diagram.png)

*Hình 1.9 – Ma trận Bus đa tầng 8 Masters / 7 Slaves trên STM32F407 (RM0090).*

</div>

- **8 Bus Masters:** CPU `I-Code`, CPU `D-Code`, CPU `S-Bus`, `DMA1 Memory`, `DMA2 Memory`, `DMA2 Peripheral`, `Ethernet DMA`, `USB OTG HS DMA`.
- **7 Bus Slaves:** `Flash I-Code`, `Flash D-Code`, `SRAM1 (112 KB)`, `SRAM2 (16 KB)`, `AHB1 Peripherals` (kèm cầu AHB-to-APB), `AHB2 Peripherals`, `FSMC`.

**`Bus Matrix`** (Ma trận liên kết bus) đóng vai trò điều phối các giao dịch giữa những `Bus Master` và `Bus Slave`. Khi một Master khởi tạo yêu cầu đọc hoặc ghi, `Bus Matrix` xác định Slave tương ứng dựa trên địa chỉ đích, sau đó thiết lập đường kết nối để thực hiện giao dịch. Do kiến trúc có nhiều lớp kết nối độc lập, các giao dịch hướng đến những Slave khác nhau có thể diễn ra đồng thời, miễn là không có xung đột trên đường truyền hoặc tài nguyên dùng chung.

Ví dụ, trong khi CPU truy cập `SRAM1` để xử lý dữ liệu, một bộ điều khiển `DMA` có thể đồng thời truy cập `SRAM2` để thực hiện truyền dữ liệu. Vì hai giao dịch hướng đến hai Slave khác nhau nên chúng có thể được thực hiện song song. Ngược lại, nếu CPU và `DMA` cùng yêu cầu truy cập `SRAM1` tại một thời điểm, hệ thống phải phân xử quyền sử dụng Slave này. Theo `RM0090`, `Bus Matrix` sử dụng thuật toán *Round-robin* để luân phiên cấp quyền truy cập giữa các Master đang có yêu cầu; Master chưa được cấp quyền sẽ phải chờ cho đến khi có thể thực hiện giao dịch.

Khả năng truy cập song song của `Bus Matrix` đặc biệt quan trọng trong các hệ thống sử dụng `DMA`. Khi `DMA` thực hiện truyền dữ liệu giữa bộ nhớ và ngoại vi, CPU vẫn có thể tiếp tục thực hiện chương trình hoặc truy cập những vùng tài nguyên khác. Tuy nhiên, mức độ song song thực tế phụ thuộc vào đích truy cập của từng giao dịch: nếu nhiều Master cùng sử dụng một Slave, hoặc cùng cần một tài nguyên dùng chung, hệ thống vẫn có thể phát sinh thời gian chờ do tranh chấp bus.

Cần lưu ý rằng `CCM RAM` không nằm trong bảy Slave của `Bus Matrix`. Đây là vùng bộ nhớ riêng được kết nối trực tiếp với `D-Code Bus` của CPU. Vì vậy, dữ liệu được lưu trong `CCM RAM` không thể được `DMA1` hoặc `DMA2` truy cập trực tiếp. Khi thiết kế chương trình sử dụng `DMA`, vùng đệm dữ liệu cần được bố trí trong `SRAM1` hoặc `SRAM2` thay vì `CCM RAM`.

#### Các trục bus hệ thống (`AHB1`, `AHB2`, `APB1`, `APB2`)

<div align="center">

![Phân phối xung nhịp từ RCC đến các trục Bus](images/ch01/fig_1_10_diagram.png)

*Hình 1.10 – Phân phối xung nhịp từ khối RCC tới các trục bus hệ thống và ngoại vi.*

</div>

Trong `STM32F407`, các ngoại vi được kết nối với hệ thống bus thông qua những miền bus khác nhau, chủ yếu gồm **`AHB1`** (*Advanced High-performance Bus 1* – Bus hiệu năng cao 1), **`AHB2`** (*Advanced High-performance Bus 2* – Bus hiệu năng cao 2), **`APB1`** (*Advanced Peripheral Bus 1* – Bus ngoại vi 1) và **`APB2`** (*Advanced Peripheral Bus 2* – Bus ngoại vi 2). Việc phân chia này nhằm tổ chức đường truy cập giữa lõi xử lý, bộ nhớ và các ngoại vi, đồng thời cho phép từng nhóm ngoại vi hoạt động với miền clock phù hợp. Các địa chỉ cơ sở của từng miền bus cũng được sử dụng để xác định vùng địa chỉ ánh xạ thanh ghi của các ngoại vi trực thuộc.

**`AHB1`** hoạt động trong miền clock `HCLK`, với tần số tối đa `168 MHz`. Miền bus này kết nối các ngoại vi và khối chức năng quan trọng như `GPIOA–GPIOI`, `RCC`, `CRC`, `Flash Interface`, `DMA1` và `DMA2`. Đây là nhóm có vai trò đáng kể trong việc truy cập bộ nhớ, điều khiển các cổng vào ra và quản lý hoạt động của hệ thống. Vùng địa chỉ ngoại vi `AHB1` bắt đầu tại `0x4002 0000`.

**`AHB2`** cũng thuộc miền clock `HCLK` và có tần số tối đa `168 MHz`. Bus này kết nối một số ngoại vi có chức năng chuyên biệt như `USB OTG FS`, `DCMI` và `RNG`. Việc bố trí các ngoại vi này trên một miền bus riêng giúp tổ chức truy cập và trao đổi dữ liệu với các khối chức năng tương ứng. Vùng địa chỉ ngoại vi `AHB2` bắt đầu tại `0x5000 0000`.

**`APB1`** được kết nối với hệ thống AHB thông qua cầu `AHB-to-APB1`. Đây là miền bus dành cho nhiều ngoại vi điều khiển và giao tiếp thông dụng, bao gồm `TIM2–TIM7`, `TIM12–TIM14`, `USART2/3`, `UART4/5`, `I2C1–I2C3`, `SPI2/SPI3`, `CAN1/CAN2`, `DAC`, `PWR` và `WWDG`. Tần số `PCLK1` tối đa là `42 MHz`. Vùng địa chỉ ngoại vi `APB1` bắt đầu tại `0x4000 0000`.

**`APB2`** được kết nối với hệ thống AHB thông qua cầu `AHB-to-APB2`, có giới hạn tần số `PCLK2` tối đa là `84 MHz`. Miền bus này kết nối các ngoại vi như `TIM1`, `TIM8–TIM11`, `USART1/USART6`, `SPI1`, `ADC1–ADC3`, `SYSCFG` và `SDIO`. Đây là nhóm bao gồm các ngoại vi có yêu cầu về tốc độ hoạt động tương đối cao, chẳng hạn bộ chuyển đổi `ADC` và các bộ định thời nâng cao. Vùng địa chỉ ngoại vi `APB2` bắt đầu tại `0x4001 0000`.

Cần phân biệt tần số của bus `APB` với tần số clock thực tế cấp cho bộ định thời. Trong `STM32F407`, khi bộ chia trước (`prescaler`) của `APB` bằng `1`, clock của Timer bằng `PCLK` tương ứng; khi `prescaler` lớn hơn `1`, clock của Timer được nhân đôi so với `PCLK`. Vì vậy, với cấu hình `HCLK = 168 MHz`, `APB1 prescaler = 4` và `APB2 prescaler = 2`, ta có `PCLK1 = 42 MHz`, `PCLK2 = 84 MHz`, trong khi clock cấp cho các Timer `APB1` và `APB2` lần lượt là `84 MHz` và `168 MHz`. Quy tắc này cần được tính đến khi cấu hình `Prescaler` và `ARR` để tạo khoảng thời gian hoặc tần số tín hiệu mong muốn.

Trong kiến trúc `STM32F407`, hệ thống `AHB` và `APB` không chỉ đảm nhiệm việc truyền dữ liệu mà còn được tổ chức thành các miền clock riêng. Clock từ khối **`RCC`** (*Reset and Clock Control* – Khối điều khiển reset và xung nhịp) được phân phối đến các miền bus thông qua hệ thống bộ chia tần số. `HCLK` là clock của miền `AHB`, trong khi `PCLK1` và `PCLK2` lần lượt là clock của hai miền `APB`. Việc sử dụng các bộ chia khác nhau cho phép lựa chọn tần số phù hợp với đặc tính hoạt động của từng nhóm ngoại vi.

Các cầu `AHB-to-APB1` và `AHB-to-APB2` đảm nhiệm việc kết nối các giao dịch giữa miền `AHB` và hai miền `APB`. Nhờ đó, CPU có thể truy cập các thanh ghi ngoại vi `APB` thông qua không gian địa chỉ được ánh xạ, mặc dù các ngoại vi này hoạt động trên những miền bus có tần số thấp hơn `HCLK`. Trước khi sử dụng một ngoại vi, chương trình còn phải bật clock tương ứng thông qua các thanh ghi `RCC`. Đây là cơ sở để hiểu tại sao việc xác định đúng bus và bật đúng bit clock là bước cần thiết trong quá trình cấu hình ngoại vi.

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

Về mặt phần cứng, do `CCM RAM` (`0x1000 0000`) nối thẳng vào `D-Bus` của CPU mà không đi qua `Bus Matrix`, các bộ điều khiển `DMA1`/`DMA2` không thể đọc hoặc ghi vào vùng nhớ này. Vì vậy, mọi bộ đệm dữ liệu phục vụ truyền dẫn DMA bắt buộc phải đặt trong `SRAM1` hoặc `SRAM2`.

#### Ví dụ tổng hợp: Đường đi khi CPU bật LED1 (`PA6`, Active-Low) trên Kit F4VE
Giả sử `GPIOA` đã được cấp clock và `PA6` đã cấu hình Output:
1. Lõi Cortex-M4 thực thi lệnh ghi 32-bit (`STR`) giá trị `0x0040 0000` (bit `BR6`) vào địa chỉ **`0x4002 0018`** (`GPIOA_BASE = 0x4002 0000` + offset `BSRR = 0x18`).
2. Giao dịch đi qua **System Bus (`S-Bus`)** vào **AHB Bus Matrix**, được định tuyến sang trục **AHB1 (`168 MHz`)** tới khối **GPIOA**.
3. Mạch phần cứng `GPIOA` xóa bit 6 trong `ODR` về `0` → kéo chân `PA6` xuống `0 V` → LED1 sáng.

Lưu ý rằng các ví dụ đề cập `DMA1`/`DMA2` trong mục này nhằm làm rõ kiến trúc Bus Matrix và giới hạn phần cứng của `CCM RAM`; kỹ thuật lập trình và cấu hình DMA thuộc học phần *Ghép nối ngoại vi và Ứng dụng hệ thống nhúng*, không nằm trong phạm vi thực hành của học phần Cơ sở này.

---

## 1.4 Quá trình khởi động và môi trường thực thi

Trong phạm vi giáo trình này, quá trình khởi động (**Boot**) được xét là chuỗi thao tác đưa vi điều khiển từ thời điểm thoát trạng thái Reset cho đến khi bắt đầu thực thi hàm `main()`, bao gồm hai giai đoạn liên tiếp là khởi động phần cứng (*Hardware Boot*) và khởi động phần mềm (*Software Startup*). Trên thực tế, giữa lúc cấp nguồn và lúc mã người dùng chạy ổn định còn có thể tồn tại các bước trung gian ở mức mạch ổn áp, mạch giám sát nguồn hoặc trình nạp hệ thống tùy theo cấu hình khởi động. Việc nắm rõ ranh giới giữa phần việc do phần cứng tự động đảm nhiệm và phần việc do mã khởi động phần mềm thực hiện giúp lập trình viên hiểu đúng vì sao CPU có thể định vị chương trình đầu tiên và chuẩn bị đầy đủ dữ liệu trước khi vào `main()`.

### 1.4.1 Giai đoạn phần cứng (`Hardware Boot`)

<div align="center">

![Sơ đồ mạch Reset gốc từ Figure 20 RM0090](images/ch01/fig_1_13_reset_circuit.png)

*Hình 1.13 – Sơ đồ gốc mạch tạo tín hiệu Reset hệ thống trên STM32F405xx/07xx (RM0090 Rev 21, Figure 20).*

</div>

<div align="center">

![Sơ đồ mạch nguyên lý cấu hình chân BOOT](images/ch01/fig_1_14_boot_and_startup.png) &nbsp;&nbsp;&nbsp; ![Sơ đồ khối 5 giai đoạn khởi động Boot Sequence STM32F407](images/ch02_v2/fig_02_6_boot_sequence.png)

*Hình 1.14 – Mạch chọn chân `BOOT0`/`BOOT1` và 5 khối của chuỗi khởi động (`Hardware Boot` → `Software Startup`).*

</div>

Quan sát **Hình 1.13** và **Hình 1.14**, giai đoạn khởi động phần cứng bắt đầu khi điện áp nguồn `V_DD` vượt qua ngưỡng hoạt động cho phép và mạch tạo Reset nội tại phối hợp với chân vật lý `NRST` nhả tín hiệu Reset cho lõi Cortex-M4. Theo tài liệu tham chiếu RM0090, vi điều khiển không chốt cấu hình khởi động tại đúng khoảnh khắc `NRST` chuyển mức, mà thực hiện lấy mẫu mức logic trên hai chân `BOOT0` và `BOOT1` (`PB2`) tại **cạnh lên thứ tư của xung nhịp `SYSCLK` sau khi thoát Reset**. Cơ chế trễ bốn chu kỳ xung nhịp này bảo đảm tín hiệu trên hai chân cấu hình đã ổn định trước khi phần cứng quyết định vùng nhớ khởi động.

Sau khi lấy mẫu, bộ điều khiển bộ nhớ sử dụng cơ chế ánh xạ địa chỉ phần cứng (**Memory Aliasing**) để ánh xạ vùng nhớ được chọn vào vùng địa chỉ boot alias bắt đầu tại `0x0000 0000`. Cần phân biệt rõ đây là thao tác ánh xạ địa chỉ của bộ giải mã bus chứ không phải sao chép dữ liệu vật lý: mỗi vùng nhớ vẫn giữ nguyên địa chỉ thực của mình trong không gian địa chỉ 4 GB (`0x0800 0000` đối với Main Flash, `0x1FFF 0000` đối với System Memory và `0x2000 0000` đối với Embedded SRAM), đồng thời xuất hiện tương ứng tại cửa sổ `0x0000 0000` khi được chọn làm nguồn khởi động.

| `BOOT0` | `BOOT1` (`PB2`) | Vùng nhớ vật lý (địa chỉ thực) | Vùng ánh xạ tại `0x0000 0000` | Chế độ khởi động |
| :---: | :---: | :--- | :--- | :--- |
| `0` | `X` | **Main Flash** (`0x0800 0000`) | Boot alias trỏ về Main Flash | Chạy chương trình người dùng *(mặc định trên Kit F4VE)*. |
| `1` | `0` | **System Memory** (`0x1FFF 0000`) | Boot alias trỏ về System Memory | Chạy Bootloader gốc của ST (hỗ trợ `USART1`, `USART3`, `CAN2`, `USB OTG FS DFU` tùy phiên bản chip theo AN2606). |
| `1` | `1` | **Embedded SRAM** (`0x2000 0000`) | Boot alias trỏ về Embedded SRAM | Chạy chương trình nạp trực tiếp trong SRAM *(phục vụ gỡ lỗi nhanh hoặc kiểm thử không ghi Flash)*. |

Khi vùng nhớ khởi động đã được ánh xạ về `0x0000 0000`, lõi Cortex-M4 tự động đọc hai từ dữ liệu 32-bit đầu tiên của bảng vector ngắt (**Vector Table**) thông qua vùng boot alias này. Cụ thể, từ thứ nhất tại `0x0000 0000` chứa giá trị khởi tạo ban đầu cho con trỏ ngăn xếp chính **`MSP`**, còn từ thứ hai tại `0x0000 0004` chứa địa chỉ của trình phục vụ **`Reset_Handler`** để nạp vào thanh ghi đếm chương trình **`PC`**. Hai giá trị này là các dữ liệu khởi tạo hệ thống (địa chỉ ngăn xếp và địa chỉ điểm vào chương trình), không phải mã lệnh thực thi trực tiếp; ngay sau khi nạp xong `MSP` và `PC`, CPU bắt đầu giải mã và thực thi các lệnh đầu tiên tại địa chỉ của `Reset_Handler`.

---

### 1.4.2 Giai đoạn phần mềm (`Software Startup` & Môi trường C Runtime) *(Chi tiết Startup & Linker Script: Tự học)*

Ngay sau khi `PC` nhận địa chỉ của `Reset_Handler` từ bảng vector ngắt, quá trình điều khiển chuyển sang giai đoạn khởi động phần mềm do tệp startup (chẳng hạn `startup_stm32f407xx.s`), tệp cấu hình hệ thống (`system_stm32f4xx.c`) và thư viện C Runtime đảm nhiệm. Trình tự thực thi cụ thể giữa các bước khởi tạo dữ liệu, gọi `SystemInit()` và nạp thư viện chuẩn không cố định duy nhất mà phụ thuộc vào tệp startup, kịch bản liên kết (Linker Script) và bộ trình dịch sử dụng (Keil ARMCC/ARMCLANG hay GCC). Chẳng hạn, trong tệp startup chuẩn của ST cho GCC, `Reset_Handler` lần lượt sao chép vùng `.data`, xóa vùng `.bss`, gọi `SystemInit()`, gọi `__libc_init_array()` rồi mới nhảy vào `main()`; trong khi ở Keil MDK, `Reset_Handler` thường gọi `SystemInit()` trước rồi mới chuyển sang hàm `__main` của thư viện C Runtime để khởi tạo `.data`/`.bss` và gọi hàm `main()` của người dùng.

```text
[1. Nguồn ổn định, nhả NRST]
        │
        ▼
[2. Lấy mẫu BOOT0/BOOT1 tại cạnh lên thứ 4 của SYSCLK → Memory Aliasing về 0x0000 0000]
        │
        ▼
[3. Đọc 2 từ đầu của Vector Table qua boot alias: MSP ← [0x0000 0000], PC ← [0x0000 0004]]
        │
        ▼
[4. Thực thi Reset_Handler (startup_stm32f407xx.s)]
        │   (Thứ tự các bước dưới đây phụ thuộc Startup & Toolchain)
        ├── Khởi tạo vùng nhớ C: Copy .data từ Flash sang RAM, xóa .bss về 0
        ├── Gọi SystemInit() (FPU, VTOR, thiết lập hệ thống tùy phiên bản)
        └── Khởi tạo thư viện C Runtime (__main / __libc_init_array)
        │
        ▼
[5. Vào hàm main() → Cấu hình hệ thống/ngoại vi (ví dụ gọi SystemClock_Config() trên dự án mẫu)]
```

Để chương trình C vận hành đúng, **Linker Script** (tệp `.sct` trong Keil hoặc `.ld` trong GCC) đóng vai trò phân bổ các phân vùng logic của mã chương trình vào bộ nhớ vật lý. Phân vùng mã lệnh (`.text`) và hằng số chỉ đọc (`.rodata`) thường được đặt trong bộ nhớ không bay hơi **Flash** (bắt đầu từ `0x0800 0000`) để tồn tại lâu dài ngay cả khi mất nguồn. Đối với các biến toàn cục hoặc biến `static` có giá trị khởi tạo khác `0` (phân vùng `.data`), giá trị khởi tạo ban đầu được lưu giữ trong Flash, nhưng trước khi vào `main()`, mã startup phải sao chép chúng sang vùng RAM được chỉ định (có thể là `SRAM1`, `SRAM2` hoặc `CCM RAM` tùy cấu hình trong `.sct`/`.ld`) để CPU có thể đọc và ghi đè trong quá trình chạy. Ngược lại, các biến toàn cục hoặc `static` chưa khởi tạo tường minh hoặc khởi tạo bằng `0` (phân vùng `.bss`) không cần lưu bản sao trong Flash mà chỉ cần được mã startup ghi giá trị `0` vào vùng RAM tương ứng theo đúng quy chuẩn ngôn ngữ C.

Trong quá trình này, cần phân biệt rõ vai trò của hai hàm `SystemInit()` và `SystemClock_Config()`. Về mặt phần cứng, ngay khi thoát Reset, bộ điều khiển xung nhịp `RCC` đã tự động mặc định dùng nguồn dao động nội `HSI 16 MHz`. Hàm `SystemInit()` được gọi từ bên trong `Reset_Handler` (trước `main()`) để thực hiện các thiết lập hệ thống nền tảng tùy theo từng phiên bản thư viện CMSIS và cấu hình dự án, chẳng hạn như cấp quyền truy cập cho khối tính toán dấu chấm động `FPU` thông qua thanh ghi `SCB->CPACR`, cấu hình địa chỉ bảng vector ngắt `SCB->VTOR` hoặc thiết lập trạng thái khởi đầu cho khối `RCC`. Trong khi đó, `SystemClock_Config()` là hàm mức ứng dụng thường được gọi ở đầu hàm `main()` (do STM32CubeMX sinh ra hoặc lập trình viên tự viết) nhằm chuyển đổi xung nhịp hệ thống từ trạng thái mặc định sau Reset sang cấu hình mục tiêu của bài toán — ví dụ trên dự án mẫu của Kit F4VE là kích hoạt thạch anh ngoài `HSE 8 MHz` và bộ nhân tần `Main PLL` để đạt `168 MHz`, chứ không phải cấu hình mặc định bắt buộc cho mọi ứng dụng STM32F407. Sinh viên có thể mở trực tiếp tệp `startup_stm32f407xx.s` và `system_stm32f4xx.c` trong dự án Keil hoặc CubeIDE để đối chiếu thứ tự thực thi thực tế của toolchain đang sử dụng.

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

Mặc định sau Reset, khối **RCC** (`0x4002 3800`) ngắt xung nhịp tới hầu hết ngoại vi thông qua cơ chế **Clock Gating** (Hình 1.15) nhằm giảm công suất tiêu thụ động *(lưu ý: Clock Gating không triệt tiêu dòng rò tĩnh của transistor)*.

<div align="center">

![Vùng Clock Enable trích từ Figure 21 RM0090](images/ch01/fig_1_15_clock_gating.png) &nbsp;&nbsp;&nbsp; ![Sơ đồ khối phân rã cơ chế Clock Gating](images/ch02_v2/fig_02_1_clock_gating.png)

*Hình 1.15 – Cổng cho phép xung nhịp (RM0090 Figure 21) và mô hình 4 khối của cơ chế Clock Gating.*

</div>

Về mặt mô hình logic (**Hình 1.15**), cơ chế `Clock Gating` có thể được biểu diễn bằng một cổng cho phép xung nhịp: khi bit Enable tương ứng trong thanh ghi `RCC` được đặt bằng `1`, clock được phân phối đến ngoại vi; khi bit này bằng `0`, clock của ngoại vi bị dừng. Trong phần cứng thực tế, mạch cho phép clock được thiết kế chuyên biệt để bảo đảm quá trình đóng/ngắt không tạo ra các xung clock giả hoặc xung không hợp lệ. Khi clock bị dừng, các mạch tuần tự đồng bộ bên trong ngoại vi không tiếp tục cập nhật trạng thái theo cạnh xung nhịp, giúp giảm công suất tiêu thụ động trên toàn chip (dù không loại bỏ hoàn toàn dòng rò tĩnh của transistor), đồng thời khiến ngoại vi không thể hoạt động hoặc chốt giá trị cấu hình cho đến khi clock được cấp trở lại.

Khi bật clock cho một ngoại vi qua `RCC->AHB1ENR` / `APB1ENR` / `APB2ENR`, phần mềm cần phân biệt giữa thời điểm ghi thành công bit Enable vào thanh ghi `RCC` và thời điểm xung nhịp thực sự có hiệu lực tại ngoại vi. Hai thời điểm này không trùng nhau do tồn tại độ trễ truyền và đồng bộ tín hiệu clock trong hệ thống bus. Theo **Errata Sheet ES0182** dành cho STM32F405/407, độ trễ sau khi bật clock có thể tương ứng với `2` chu kỳ `AHB` đối với ngoại vi ánh xạ trên `AHB`, hoặc `(1 + AHB/APB prescaler)` chu kỳ đối với ngoại vi ánh xạ trên `APB`. Tài liệu kỹ thuật này khuyến nghị các biện pháp xử lý như sử dụng lệnh `__DSB()` để chờ các thao tác truy cập trước đó hoàn tất, hoặc chèn số lệnh `NOP` thích hợp trước khi truy cập vào thanh ghi ngoại vi. Chẳng hạn, khi bật clock cho `GPIOA`, đoạn mã có thể viết như sau:

```c
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
__DSB(); // Đồng bộ các thao tác truy cập bộ nhớ và ngoại vi
GPIOA->MODER &= ~(3U << (6U * 2U));
```

Lệnh `__DSB()` giúp xử lý thứ tự và bảo đảm các thao tác ghi trước đó hoàn tất theo cơ chế của bộ xử lý. Khi thiết kế chương trình thực tế, người lập trình cần đối chiếu Errata Sheet và tài liệu của ngoại vi để lựa chọn biện pháp phù hợp, không nên mặc định rằng chỉ cần đọc lại thanh ghi `RCC` (ví dụ `(void)RCC->AHB1ENR;`) là đã loại bỏ được mọi độ trễ sau khi bật clock.

---

### 1.7.2 Bốn nguồn xung nhịp gốc (`HSI`, `HSE`, `LSI`, `LSE`) và hệ thống `CSS`

<div align="center">

![Sơ đồ khối bốn nguồn xung nhịp gốc STM32F407VET6](images/ch01/fig_1_16_clock_sources.png) &nbsp;&nbsp;&nbsp; ![Cấu hình phần cứng HSE/LSE từ Figure 22 RM0090](images/ch02_v2/fig_02_2b_hse_lse_sources.png)

*Hình 1.16 – Bốn nguồn xung nhịp gốc (`HSI`, `HSE`, `LSI`, `LSE`) và cấu hình phần cứng `HSE`/`LSE` (RM0090 Figure 22).*

</div>

Bốn nguồn xung nhịp `HSI`, `HSE`, `LSI` và `LSE` cung cấp các tín hiệu clock phục vụ những mục đích khác nhau trong STM32F407. Hai nguồn tốc độ cao **`HSI`** và **`HSE`** chủ yếu dùng cho hệ thống clock chính: `HSI` (`16 MHz`) là bộ dao động RC tích hợp sẵn bên trong chip để khởi động nhanh sau Reset, còn `HSE` sử dụng thạch anh ngoài (`8 MHz` trên Kit F4VE) nhằm đạt độ ổn định tần số cao làm nguồn tham chiếu cho `Main PLL`. Đối với các chức năng tần số thấp và duy trì khi tiết kiệm năng lượng, **`LSI`** là bộ dao động RC nội có công suất tiêu thụ thấp (`~32 kHz`), thường được sử dụng làm nguồn clock cho bộ giám sát độc lập `IWDG`, đồng thời cũng có thể được chọn làm nguồn clock cho `RTC` trong những ứng dụng không yêu cầu độ chính xác thời gian cao. Trong khi đó, **`LSE`** sử dụng thạch anh ngoài có tần số danh định `32,768 kHz`, thường được ưu tiên cho đồng hồ thời gian thực `RTC` nhờ độ ổn định tần số tốt và thuận tiện khi chia nhị phân xuống tần số `1 Hz`. Việc lựa chọn nguồn clock phụ thuộc vào yêu cầu độ chính xác, công suất tiêu thụ và chức năng của từng ngoại vi.

| Nguồn | Tần số danh định | Loại dao động | Đặc tính & Phạm vi sử dụng chuẩn |
| :---: | :---: | :--- | :--- |
| **`HSI`** | `16 MHz` | RC nội | Mặc định sau Reset (sai số danh định khoảng `±1%` tại $T_A = 25\,^\circ\mathrm{C}$ theo thông số hiệu chuẩn; tần số có thể thay đổi theo điện áp nguồn và nhiệt độ); nguồn dự phòng khi CSS kích hoạt. |
| **`HSE`** | **`8 MHz`** *(Kit F4VE)* | Thạch anh ngoài (`PH0`/`PH1`) hoặc Bypass | Độ ổn định cao; nguồn tham chiếu chuẩn cho `Main PLL` đạt `168 MHz`. |
| **`LSI`** | `~32 kHz` | RC nội công suất thấp | Sai số lớn; cấp cho bộ giám sát `IWDG` và có thể dùng cho `RTC` khi không yêu cầu độ chính xác cao. |
| **`LSE`** | `32.768 kHz` | Thạch anh ngoài (`PC14`/`PC15`) | $32\,768 = 2^{15}\text{ Hz}$ dễ chia xuống `1 Hz` cho đồng hồ thời gian thực `RTC`. |

#### Hệ thống giám sát xung nhịp `CSS` (Clock Security System) *(Đọc thêm)*

<div align="center">

![Sơ đồ khối hệ thống giám sát an toàn xung nhịp CSS](images/ch01/fig_1_17_css.png)

*Hình 1.17 – Cơ chế bảo vệ khi mất xung `HSE` của hệ thống `CSS`.*

</div>

Khi bật `RCC_CR_CSSON`, phần cứng kích hoạt hệ thống giám sát an toàn xung nhịp `CSS` để theo dõi nguồn `HSE`. Nếu phát hiện `HSE` bị mất hoặc không còn dao động hợp lệ (ví dụ hỏng thạch anh hoặc chập chân dao động), phần cứng tự động vô hiệu hóa `HSE`. Trường hợp `HSE` đang được sử dụng trực tiếp làm `SYSCLK`, hoặc được dùng làm nguồn đầu vào cho `PLL` đang cấp clock hệ thống, phần cứng chuyển `SYSCLK` về `HSI (16 MHz)` và **vô hiệu hóa `PLL` có liên quan**.

Đồng thời, phần cứng đặt cờ `CSSF` trong `RCC->CIR`, phát sinh sự kiện ngắt **`NMI`** và đưa tín hiệu lỗi tới ngõ vào **Break** của các bộ định thời điều khiển nâng cao `TIM1` và `TIM8`. Tuy nhiên, việc đầu ra PWM có chuyển về trạng thái an toàn hay không còn phụ thuộc vào cấu hình chức năng Break, các bit điều khiển đầu ra trong thanh ghi `TIMx_BDTR` và cấu hình trạng thái an toàn của từng kênh *(các bit `LOCK` chủ yếu kiểm soát khả năng thay đổi một số cấu hình sau khi khóa, không phải điều kiện bắt buộc để chức năng Break hoạt động)*. Trong `NMI_Handler()`, chương trình cần kiểm tra nguyên nhân ngắt, xóa cờ `CSSF` bằng cách ghi `1` vào bit `CSSC` trong `RCC->CIR`, cập nhật biến `SystemCoreClock` bằng `SystemCoreClockUpdate()` khi cần thiết và đặt cờ báo lỗi để vòng lặp chính xử lý an toàn, giữ cho phần xử lý bên trong `NMI` thật ngắn gọn.

---

### 1.7.3 Bộ nhân tần `Main PLL` và Cây phân phối xung nhịp (`Clock Tree`)

<div align="center">

![Sơ đồ khối Main PLL trên STM32F407 theo RM0090](images/ch01/fig_1_18_main_pll.png)

*Hình 1.18 – Cấu trúc 5 khối của `Main PLL` với bộ tham số chuẩn (`HSE = 8 MHz; M = 4, N = 168, P = 2, Q = 7`).*

</div>

Với nguồn `HSE = 8 MHz` đã chọn làm đầu vào tham chiếu, khối **`Main PLL`** (**Hình 1.18**) thực hiện ba công đoạn liên tiếp: chia trước bởi hệ số `M = 4` để đưa tần số vào bộ dao động điều khiển bằng điện áp (`VCO`) đạt `2 MHz` (đáp ứng dải `1–2 MHz` và giảm nhiễu pha jitter), nhân tần số lên `N = 168` để thu được `f_VCO-OUT = 336 MHz` (trong dải `192–432 MHz`), rồi tách ra hai ngõ ra độc lập là **`PLLCLK`** (chia `P = 2` tạo `168 MHz` cấp cho `SYSCLK`) và **`PLL48CK`** (chia `Q = 7` tạo `48 MHz`). Như vậy, `PLLCLK` và `PLL48CK` là hai nhánh đầu ra khác nhau của cùng một `VCO`, còn `SYSCLK` là tín hiệu sau bộ chọn nguồn `SW` của hệ thống. Riêng đối với nhánh `PLL48CK`, dù dùng chung ngõ ra `PLLQ` nhưng yêu cầu tần số của từng ngoại vi không hoàn toàn giống nhau: `USB OTG FS` bắt buộc yêu cầu đúng `48 MHz` để hoạt động chính xác, trong khi `RNG` và `SDIO` có thể sử dụng xung nhịp với tần số không vượt quá `48 MHz`. Do đó, việc lựa chọn các hệ số `PLL` cần đồng thời đáp ứng yêu cầu của toàn hệ thống và yêu cầu riêng của từng ngoại vi.

Công thức và kiểm chứng ràng buộc theo **RM0090 Rev 21 (Mục 7.3.2)**:
- $f_{\text{VCO-IN}} = \frac{\text{HSE}}{M} = \frac{8\text{ MHz}}{4} = 2\text{ MHz}$ *(hợp lệ trong dải $1 \dots 2\text{ MHz}$)*.
- $f_{\text{VCO-OUT}} = f_{\text{VCO-IN}} \times N = 2\text{ MHz} \times 168 = 336\text{ MHz}$ *(hợp lệ trong dải $192 \dots 432\text{ MHz}$)*.
- $f_{\text{PLLCLK}} = \frac{f_{\text{VCO-OUT}}}{P} = \frac{336\text{ MHz}}{2} = 168\text{ MHz} \implies \text{SYSCLK} = 168\text{ MHz}$.
- $f_{\text{PLL48CK}} = \frac{f_{\text{VCO-OUT}}}{Q} = \frac{336\text{ MHz}}{7} = 48\text{ MHz}$ *(`USB OTG FS` yêu cầu `48 MHz`; `RNG`, `SDIO` yêu cầu `≤ 48 MHz`)*.

<div align="center">

![Sơ đồ gốc toàn cảnh Figure 21 Clock tree từ RM0090](images/ch01/fig_1_19_clock_tree_full.png)

*Hình 1.19 – Sơ đồ gốc Cây phân phối xung nhịp STM32F405xx/07xx (RM0090 Rev 21, Figure 21).*

</div>

<div align="center">

![Sơ đồ khối phân rã Cây phân phối xung nhịp STM32F407](images/ch01/fig_1_20_clock_tree_blocks.png)

*Hình 1.20 – Phân rã 5 khối phân phối chính (`SW/SWS`, `HPRE`, `PPRE1`, `PPRE2`, `Timer ×2`) và ngõ xuất kiểm tra `MCO1`/`MCO2`.*

</div>

Hai sơ đồ trên đảm nhận hai góc nhìn bổ trợ cho nhau: **Hình 1.19** trình bày toàn cảnh tất cả các nguồn clock và các nhánh phân phối của STM32F407 theo tài liệu gốc, trong khi **Hình 1.20** tách riêng đường đi trọng tâm từ `SYSCLK` qua các bộ chia đến `HCLK`, `PCLK1`, `PCLK2`, xung nhịp `Timer` và các ngõ xuất kiểm tra `MCO1`/`MCO2`. Trên đường truyền này, bộ chọn kênh (**MUX**) quyết định nguồn cấp cho `SYSCLK` (từ `HSI`, `HSE` hoặc `PLLCLK`). Cần phân biệt rõ hai trường bit `SW` và `SWS` trong `RCC_CFGR`: phần mềm ghi các bit `SW` để yêu cầu lựa chọn nguồn clock hệ thống, còn phần cứng cập nhật `SWS` để phản ánh nguồn clock đang thực sự được sử dụng; vì vậy khi chuyển nguồn, chương trình không được mặc định thao tác ghi `SW` có hiệu lực ngay mà phải kiểm tra trạng thái `SWS` trước khi tiếp tục các bước phụ thuộc vào tần số mới. Từ `SYSCLK`, xung nhịp đi qua bộ chia `HPRE` tạo ra `HCLK` cho lõi và trục `AHB`, sau đó tiếp tục qua các bộ chia `PPRE1` và `PPRE2` để hạ tần số xuống đúng giới hạn của hai bus ngoại vi `APB1` và `APB2`, kèm nhánh nhân đôi tự động cho các bộ định thời (`Timer ×2`) khi hệ số chia lớn hơn `1`.

#### Bảng tổng hợp miền xung nhịp chuẩn trên Kit F4VE (áp dụng toàn giáo trình)

| Miền xung nhịp | Bộ chia / Quy tắc | Tần số chuẩn | Ghi chú quan trọng |
|---|---| :---: |---|
| `SYSCLK` / `HCLK` | `SW = PLL`, `HPRE = /1` | **`168 MHz`** | CPU, Flash, SRAM, DMA và bus AHB. `SysTick` chọn `HCLK` hoặc `HCLK/8` tùy cấu hình `CLKSOURCE` trong `SysTick->CTRL`. |
| `PCLK1` (APB1) | `PPRE1 = /4` (`≤ 42 MHz`) | **`42 MHz`** | I2C, DAC, USART2/3, thanh ghi ngoại vi APB1 |
| **`TIM_APB1`** (`TIM2–7, 12–14`) | Do `PPRE1 = 4 > 1` → **`× 2`** | **`84 MHz`** | **Không lấy nhầm `42 MHz`** khi tính PSC/ARR |
| `PCLK2` (APB2) | `PPRE2 = /2` (`≤ 84 MHz`) | **`84 MHz`** | ADC, SPI1, USART1/6, SYSCFG |
| **`TIM_APB2`** (`TIM1, 8–11`) | Do `PPRE2 = 2 > 1` → **`× 2`** | **`168 MHz`** | **Không lấy nhầm `84 MHz`** khi tính PSC/ARR |

*(Lưu ý: Đây là cấu hình chuẩn của Kit F4VE được sử dụng làm cơ sở tính toán xuyên suốt trong các chương Timer tiếp theo, không phải cấu hình mặc định cố định cho mọi ứng dụng STM32F407.)*

---

### 1.7.4 Các thanh ghi điều khiển khối RCC cốt lõi (`RCC_BASE = 0x4002 3800`)

| Thanh ghi | Offset | Trường bit trọng tâm cần tra cứu |
| :--- | :---: | :--- |
| `RCC_CR` | `0x00` | `HSION/HSIRDY` `[1:0]`, `HSEON/HSERDY` `[17:16]`, `HSEBYP` `[18]`, `CSSON` `[19]`, `PLLON/PLLRDY` `[25:24]` |
| `RCC_PLLCFGR` | `0x04` | `PLLM` `[5:0]`, `PLLN` `[14:6]`, `PLLP` `[17:16]`, `PLLSRC` `[22]`, `PLLQ` `[27:24]` → Chuẩn `168 MHz`: **`0x07402A04`** |
| `RCC_CFGR` | `0x08` | `SW` `[1:0]`, `SWS` `[3:2]`, `HPRE` `[7:4]`, `PPRE1` `[12:10]`, `PPRE2` `[15:13]`, `MCO1/2` |
| `RCC_CIR` | `0x0C` | Cờ và điều khiển ngắt liên quan đến trạng thái nguồn clock; `CSSF` được phần cứng đặt khi phát hiện lỗi `HSE`, phần mềm ghi `1` vào `CSSC` để xóa cờ |
| `RCC_AHB1ENR` | `0x30` | Bật/tắt Clock Gating cho `GPIOA..I`, `DMA1/2`, `CRC` |
| `RCC_AHB2ENR` | `0x34` | Các bit Enable cho `USB OTG FS`, `RNG` |
| `RCC_AHB3ENR` | `0x38` | `FSMCEN` – cho phép clock bộ điều khiển bộ nhớ ngoài `FSMC` |
| `RCC_APB1ENR` | `0x40` | Bật/tắt Clock Gating cho `TIM2..7`, `PWREN`, `I2C`, `USART2/3`, `DAC` |
| `RCC_APB2ENR` | `0x44` | Bật/tắt Clock Gating cho `TIM1/8..11`, `USART1/6`, `SPI1`, `ADC1..3`, `SYSCFGEN` |
| `RCC_BDCR` | `0x70` | `LSEON`, `LSERDY`, `LSEBYP`, `RTCSEL`, `RTCEN`, `BDRST` (điều khiển `LSE` và `RTC` thuộc Backup Domain) |
| `RCC_CSR` | `0x74` | `LSION/LSIRDY` `[1:0]` và các cờ nguyên nhân Reset `[31:24]` |

*Lưu ý: Bảng trên chỉ liệt kê các trường bit trọng tâm thường sử dụng trong phạm vi giáo trình, không thể hiện toàn bộ các bit Enable của từng thanh ghi. Khi cấu hình ngoại vi khác, cần tra cứu đầy đủ sơ đồ bit và mô tả thanh ghi tương ứng trong Reference Manual RM0090.*

Khi cấu hình hệ thống xung nhịp ở mức thanh ghi, các thanh ghi trên phối hợp với nhau theo một trình tự chặt chẽ: trước tiên phần mềm dùng `RCC_CR` để bật nguồn dao động gốc (như `HSEON`) và chờ cờ sẵn sàng (`HSERDY`), sau đó cấu hình các hệ số `M, N, P, Q` và nguồn đầu vào trong `RCC_PLLCFGR` *(chỉ được phép ghi khi `PLLON = 0`)*, tiếp tục bật `PLLON` trong `RCC_CR` và chờ `PLLRDY`, rồi mới chuyển nguồn `SYSCLK` thông qua `SW` và kiểm tra xác nhận `SWS` trong `RCC_CFGR` (kèm thiết lập `HPRE`, `PPRE1`, `PPRE2`). Sau khi xung nhịp hệ thống đã ổn định, phần mềm mới cấp clock cho từng ngoại vi thông qua các thanh ghi `AHB1ENR`/`AHB2ENR`/`AHB3ENR`/`APB1ENR`/`APB2ENR` (và sử dụng `RCC_BDCR` hoặc `RCC_CSR` khi làm việc với các nguồn tần số thấp `LSE`/`LSI` và `RTC`). Trình tự khái quát này là cơ sở để sinh viên đối chiếu với mã nguồn cấu hình của CubeMX/HAL và tự triển khai ở các bài thực hành sau.

---

## 1.8 Cấu hình và kiểm chứng Clock Tree chuẩn (`168 MHz`)

Thực hiện theo đúng quy trình chuẩn của giáo trình: **Điều kiện phần cứng → CubeMX/HAL → Keil Debugger → Đối chiếu thanh ghi CMSIS-Device**.

### 1.8.1 Điều kiện tiên quyết (`PWR Scale 1`, `Flash Latency 5WS`, `HSE_VALUE`)

Trước khi chuyển `SYSCLK` lên `168 MHz` trên Kit F4VE, bắt buộc phải đáp ứng đủ ba điều kiện sau:

1. **`HSE_VALUE = 8000000U`:** Khai báo đúng tần số danh định của thạch anh ngoài trên Kit F4VE. Hằng số phần mềm này được các hàm thư viện sử dụng để tính toán tần số clock hệ thống, chẳng hạn `SystemCoreClockUpdate()` và `HAL_RCC_GetSysClockFreq()`. Cần bảo đảm định nghĩa `HSE_VALUE` thống nhất giữa các thành phần chương trình có sử dụng hằng số này, đặc biệt là `stm32f4xx_hal_conf.h` và `system_stm32f4xx.c` *(tệp `system_stm32f4xx.c` mặc định dùng `25000000U` nếu chưa được định nghĩa lại qua cấu hình tiền xử lý của project hoặc trong tệp cấu hình)*. Nếu giữ giá trị mặc định `25000000U` trong khi phần cứng thực tế dùng thạch anh `8 MHz`, tần số `PLL` do phần cứng tạo ra không tự thay đổi, nhưng các phép tính tần số trong phần mềm (`SystemCoreClock`, `SysTick`, `HAL_Delay()`) sẽ sai lệch.
2. **`PWR->CR` chọn Voltage Scale 1 (`VOS = 1`):** Đối với STM32F407, phải chọn `Voltage Scale 1` (`VOS = 1`) khi cấu hình `HCLK` lên đến `168 MHz`. Ở `Voltage Scale 2` (`VOS = 0`), tần số `HCLK` tối đa chỉ đạt `144 MHz`. Lưu ý rằng STM32F407 không sử dụng chế độ *Over-drive* như một số dòng STM32F42x/F43x.
3. **`FLASH->ACR` đặt `LATENCY = 5WS`:** Với dải nguồn `2.7 V – 3.6 V` và tần số `HCLK` trong khoảng trên `150 MHz` đến `168 MHz` (RM0090 Bảng 11), phải cấu hình `5 Wait States` (`LATENCY = 5`) **trước** khi chuyển sang `PLL`. Đồng thời bật *Prefetch*, *Instruction Cache* và *Data Cache* thông qua các bit `PRFTEN`, `ICEN`, `DCEN` trong `FLASH_ACR`, hỗ trợ cơ chế tăng tốc truy cập Flash của `ART Accelerator`.

### 1.8.2 Triển khai bằng CubeMX & HAL (Project mẫu `STM32F407VET6_F4VE_BASE`)

<div align="center">

![Cấu hình Cây xung nhịp chuẩn trên STM32CubeMX](images/ch01/fig_1_21_cubemx_clock_tree_168mhz.png)

*Hình 1.21 – Thiết lập Clock Tree chuẩn `168 MHz` trên STM32CubeMX từ `HSE = 8 MHz` (lưu ý đặt `/Q = /7` để `PLL48CK = 48 MHz`).*

</div>

Trong một project HAL điển hình, hàm `HAL_Init()` được gọi trước `SystemClock_Config()`. Ở giai đoạn này, hệ thống thường vẫn đang sử dụng `HSI 16 MHz` làm nguồn clock và `SysTick` được cấu hình làm cơ sở thời gian cho HAL. Khi `SystemClock_Config()` thay đổi tần số `HCLK`, thư viện HAL sẽ cập nhật lại cấu hình `SysTick` để duy trì chu kỳ thời gian theo cấu hình mới *(trạng thái cụ thể trước `SystemClock_Config()` phụ thuộc vào mã khởi tạo thực tế của project mẫu)*. Dưới đây là mã nguồn `SystemClock_Config()` chuẩn do STM32CubeMX sinh ra cho thư viện **STM32CubeF4 HAL**:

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

Trình tự thực thi trong `SystemClock_Config()` tuân thủ các giới hạn hoạt động của phần cứng. Trước hết, chương trình bật clock cho khối `PWR` và chọn `Voltage Scale 1` để bảo đảm điều kiện cấp nguồn cho hệ thống khi `HCLK` đạt `168 MHz`. Tiếp theo, `HAL_RCC_OscConfig()` bật bộ dao động thạch anh ngoài `HSE`, chờ cờ **`HSERDY`** xác nhận nguồn clock đã sẵn sàng, sau đó cấu hình các hệ số của `Main PLL`, bật `PLL` và chờ cờ **`PLLRDY`**. Cuối cùng, `HAL_RCC_ClockConfig()` thiết lập số *Wait States* phù hợp cho Flash, cấu hình các bộ chia clock và chuyển nguồn `SYSCLK` sang `PLLCLK` sau khi kiểm tra `PLL` đã sẵn sàng; phần mềm chờ trạng thái **`SWS`** xác nhận nguồn clock mới đã được lựa chọn, sau đó cập nhật các bộ chia `APB` và cấu hình lại `SysTick` theo tần số `HCLK` mới *(trình tự chi tiết bên trong có thể thay đổi nhẹ theo phiên bản HAL)*. Như vậy, thư viện HAL đảm nhiệm các bước kiểm tra và phối hợp thao tác thanh ghi theo trình tự phù hợp với phần cứng, còn người lập trình chủ yếu khai báo các tham số cấu hình và kiểm tra giá trị trả về của từng hàm.

### 1.8.3 Kiểm chứng trên Keil Debugger

Đặt 2 Breakpoint trong `main()`: **Mốc A** sau khi thực hiện `HAL_Init()`, ngay trước khi gọi `SystemClock_Config()`, và **Mốc B** ngay sau khi `SystemClock_Config()` trả về thành công (`HAL_OK`). Quan sát trong cửa sổ **System Viewer / SFRs (`RCC`, `FLASH`, `PWR`)** và **Watch (`SystemCoreClock`)**:

| Đối tượng quan sát | Mốc A – sau `HAL_Init()`, trước cấu hình clock | Mốc B – sau cấu hình clock thành công |
|---|---|---|
| `SystemCoreClock` *(tần số `HCLK` do CMSIS tính toán)* | `16000000` nếu hệ thống đang dùng `HSI` và `HCLK = 16 MHz` | **`168000000`** (`168 MHz`) |
| `RCC->CR` | `HSI` bật và sẵn sàng; `HSE`, `PLL` thường chưa bật trong project khởi tạo chuẩn | `HSEON = HSERDY = PLLON = PLLRDY = 1` |
| `RCC->PLLCFGR` | Thường là giá trị mặc định `0x24003010` nếu startup code đã đưa `RCC` về trạng thái chuẩn | **`0x07402A04`** (`M=4, N=168, P=2, Q=7, HSE`) |
| `RCC->CFGR` | `SWS = 00` nếu `SYSCLK` đang dùng `HSI`; các prescaler thường ở trạng thái `/1` | `SWS = 10` (`PLL`), `PPRE1 = 5` (`/4`), `PPRE2 = 4` (`/2`), `HPRE = /1` |
| `FLASH->ACR` | Thường `LATENCY = 0` sau Reset | `LATENCY = 5`, `PRFTEN = ICEN = DCEN = 1` |
| `PWR->CR` (`VOS`) | Đọc giá trị thực tế; không dùng làm điều kiện xác nhận clock tại Mốc A | `VOS = 1` (`Voltage Scale 1`) |

Tại **Mốc A**, nếu project sử dụng trình tự khởi tạo chuẩn của STM32CubeF4 và chưa thực hiện thay đổi clock trong `main()`, hệ thống thường đang sử dụng `HSI 16 MHz`; khi đó `SystemCoreClock` có giá trị `16000000` và `SWS` phản ánh `HSI` là nguồn clock hệ thống. Các giá trị còn lại cần được đối chiếu trực tiếp với mã nguồn `SystemInit()`, `HAL_Init()` và cấu hình startup thực tế của project đang dùng, thay vì giả định mọi project đều có trạng thái giống hệt nhau.

Tại **Mốc B**, sau khi `SystemClock_Config()` trả về `HAL_OK`, hệ thống phải đạt cấu hình mục tiêu trên Kit F4VE: `HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `PCLK2 = 84 MHz`; `Main PLL` sử dụng `HSE 8 MHz` với các hệ số `M = 4`, `N = 168`, `P = 2`, `Q = 7`. Lưu ý rằng trong cấu hình này, `SystemCoreClock` bằng `168 MHz` là vì `HCLK` được đặt bằng `SYSCLK` thông qua bộ chia `AHB` bằng `1`; khi thay đổi bộ chia `AHB`, biến `SystemCoreClock` phản ánh tần số `HCLK` chứ không nhất thiết bằng `SYSCLK`. Để phân biệt lỗi cấu hình phần cứng với lỗi tính toán tần số trong phần mềm, sinh viên cần kiểm tra đồng thời các trường thanh ghi: `RCC->CFGR.SWS` (nguồn `SYSCLK` thực tế), `RCC->PLLCFGR` (hệ số PLL), `RCC->CFGR.HPRE`/`PPRE1`/`PPRE2` (bộ chia bus), `FLASH->ACR.LATENCY` (số *Wait States*) và `PWR->CR.VOS` (*Voltage Scale*).

**Kiểm chứng độc lập bằng ngõ xuất `MCO2` *(Mở rộng)*:** Ngoài việc quan sát các thanh ghi trong Keil Debugger, có thể kiểm chứng độc lập tần số `SYSCLK` trên phần cứng bằng cách xuất clock ra chân `MCO2` (`PC9` thông qua chức năng *Alternate Function*). Khi chọn `SYSCLK` làm nguồn cho `MCO2` với bộ chia `/4`, tần số tín hiệu đo được tại `PC9` bằng $f_{\text{MCO2}} = f_{\text{SYSCLK}} / 4 = 168 / 4 = 42\text{ MHz}$. Sử dụng máy hiện sóng hoặc thiết bị đo tần số phù hợp để quan sát xung tại `PC9` giúp xác nhận tín hiệu clock thực tế trên chip khớp với giá trị phần mềm tính toán.

### 1.8.4 Đối chiếu cấu hình bằng CMSIS-Device (thanh ghi trực tiếp)

Ở thời điểm Buổi 01, sinh viên chưa học sâu về toán tử bit và con trỏ thanh ghi (sẽ học ở **Chương 02**); vì vậy, đoạn mã dưới đây dùng để **đối chiếu trực quan** xem các hàm HAL ở Mục 1.8.2 đang tác động xuống những thanh ghi phần cứng nào thông qua các định nghĩa chuẩn của **CMSIS-Device** (`stm32f407xx.h`), sau khi đã chạy và quan sát kết quả HAL trên Debugger.

Đoạn chương trình CMSIS-Device này được xây dựng với giả thiết hệ thống vừa khởi động, đang sử dụng `HSI` làm `SYSCLK` và `Main PLL` chưa được bật (`PLLON = 0`). Đây là chương trình minh họa quá trình cấu hình clock ban đầu, không phải hàm thay đổi clock có thể gọi tùy ý trong mọi trạng thái hoạt động. Theo yêu cầu phần cứng, các hệ số trong `RCC->PLLCFGR` chỉ được thay đổi khi `PLL` đã tắt; nếu cần thay đổi cấu hình `PLL` khi hệ thống đang chạy, chương trình phải chuyển `SYSCLK` sang nguồn clock khác, tắt `PLL` và chờ `PLL` dừng (`PLLRDY = 0`) trước khi ghi cấu hình mới.

```c
#include "stm32f4xx.h"

#define CLK_TIMEOUT 500000UL // Giới hạn số vòng lặp, không phải thời gian ms

uint32_t SystemClock_Config_CMSIS(void)
{
    uint32_t timeout;

    /* 1. Bật clock PWR và chọn Voltage Scale 1 */
    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    __DSB();
    PWR->CR |= PWR_CR_VOS;

    /* 2. Bật HSE và chờ HSERDY */
    RCC->CR |= RCC_CR_HSEON;
    timeout = CLK_TIMEOUT;
    while (((RCC->CR & RCC_CR_HSERDY) == 0U) && (timeout > 0U)) { timeout--; }
    if ((RCC->CR & RCC_CR_HSERDY) == 0U) { RCC->CR &= ~RCC_CR_HSEON; return 1U; }

    /* 3. Cấu hình Flash Latency 5WS + ART Accelerator TRƯỚC khi tăng SYSCLK */
    /* Ghi toàn bộ cấu hình khởi tạo; khi sửa riêng LATENCY lúc đang chạy cần đọc-sửa-ghi */
    FLASH->ACR = FLASH_ACR_ICEN | FLASH_ACR_DCEN | FLASH_ACR_PRFTEN | FLASH_ACR_LATENCY_5WS;
    if ((FLASH->ACR & FLASH_ACR_LATENCY) != FLASH_ACR_LATENCY_5WS) { return 2U; }

    /* 4. Thiết lập bộ chia bus: AHB /1, APB1 /4, APB2 /2 */
    RCC->CFGR &= ~(RCC_CFGR_HPRE | RCC_CFGR_PPRE1 | RCC_CFGR_PPRE2);
    RCC->CFGR |= (RCC_CFGR_HPRE_DIV1 | RCC_CFGR_PPRE1_DIV4 | RCC_CFGR_PPRE2_DIV2);

    /* 5. Cấu hình Main PLL (M=4, N=168, P=2 [00], Q=7, nguồn HSE; chỉ ghi khi PLLON = 0) */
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

Các giá trị trả về `1U`, `2U`, `3U`, `4U` dùng để phân biệt các tình huống lỗi trong quá trình cấu hình clock, lần lượt tương ứng với `HSE` không sẵn sàng, `Flash Latency` không được thiết lập đúng, `PLL` không khóa và không chuyển được `SYSCLK` sang `PLL`. Đây là ví dụ minh họa cơ chế kiểm tra lỗi bằng giới hạn số vòng lặp (`CLK_TIMEOUT`, phụ thuộc tần số CPU và mức tối ưu trình biên dịch chứ không phải khoảng thời gian mili-giây cố định). Trong ứng dụng thực tế, không nên xem việc trả về mã lỗi là đã hoàn tất quá trình phục hồi hệ thống (ví dụ khi chuyển `SYSCLK` thất bại, `PLL` có thể vẫn đang bật); chương trình gọi hàm cần có phương án xử lý phù hợp như tiếp tục duy trì `HSI` nếu còn hoạt động, ghi nhận nguyên nhân lỗi và tránh thực hiện các tác vụ phụ thuộc vào tần số clock chưa được xác nhận.

Ở bước cuối cùng, `SystemCoreClockUpdate()` đọc lại các thanh ghi cấu hình clock hiện tại để tính lại biến phần mềm `SystemCoreClock`, hoàn toàn không làm thay đổi nguồn dao động hay bộ chia phần cứng. Việc cập nhật chính xác biến này rất quan trọng đối với `SysTick` và các thư viện sử dụng tần số `HCLK` làm tham số tính toán thời gian. Đồng thời, trong ví dụ khởi tạo từ trạng thái ban đầu này, chương trình gán trực tiếp toàn bộ cấu hình cho `FLASH->ACR`; khi chỉ cần thay đổi riêng trường `LATENCY` trong một chương trình đang hoạt động, cần dùng thao tác đọc–sửa–ghi để bảo toàn các bit điều khiển khác. Như vậy, dù triển khai bằng API của thư viện **HAL** (`SystemClock_Config()`) hay thanh ghi trực tiếp qua **CMSIS-Device**, đích tác động phần cứng cuối cùng đều trùng khớp trên các thanh ghi `PWR->CR`, `FLASH->ACR`, `RCC->CR`, `RCC->PLLCFGR` và `RCC->CFGR` như đã kiểm chứng tại **Mốc B** trên Debugger.

---

## 1.9 Tổng kết, câu hỏi ôn tập và bài tập

### 1.9.1 Tóm tắt chương

Chương 01 hệ thống hóa bốn trụ cột vận hành của vi điều khiển `STM32F407VET6` trước khi đi vào lập trình từng ngoại vi. Ở tầng lõi xử lý, kiến trúc Harvard cải tiến kết hợp đường ống Pipeline 3 tầng và tập lệnh Thumb-2 cho phép nạp lệnh và xử lý dữ liệu hiệu quả, trong khi hai chế độ `Thread Mode` / `Handler Mode` cùng cặp con trỏ `MSP`/`PSP` và cơ chế `Stacking` tự động giúp CPU chuyển đổi mượt mà và an toàn giữa chương trình chính và trình phục vụ ngắt.

Để kết nối lõi xử lý với bộ nhớ và ngoại vi, hệ thống bus `I-Code`, `D-Code`, `S-Bus` đi qua Ma trận Bus đa tầng (`8 Masters / 7 Slaves`) định tuyến vào không gian địa chỉ `4 GB` thống nhất (`Memory-Mapped I/O`). Trong bản đồ bộ nhớ đó, cần ghi nhớ sự phân tách vai trò giữa `Flash`, `SRAM1`/`SRAM2` và đặc biệt là giới hạn phần cứng của `CCM RAM` (`0x1000 0000`) không kết nối qua Bus Matrix nên không thể dùng cho DMA.

Khi cấp nguồn hoặc xuất hiện Reset (có thể nhận diện nguyên nhân qua `RCC->CSR` trước khi xóa bằng `RMVF`), phần cứng chốt mức `BOOT0`/`BOOT1` để ánh xạ bộ nhớ khởi động về `0x0000 0000`, nạp `MSP` và nhảy tới `Reset_Handler` thực thi `SystemInit()`, sao chép `.data`, xóa `.bss` rồi mới vào `main()`. Cuối cùng, khối `RCC` quản lý `Clock Gating` cho từng ngoại vi và nhân tần số từ thạch anh ngoài `HSE = 8 MHz` qua `Main PLL` (`M = 4, N = 168, P = 2, Q = 7`) để tạo cấu hình chuẩn `SYSCLK = HCLK = 168 MHz`, `PCLK1 = 42 MHz` (`TIM_APB1 = 84 MHz`) và `PCLK2 = 84 MHz` (`TIM_APB2 = 168 MHz`) làm nền tảng thống nhất cho toàn bộ các chương tiếp theo.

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
> [← Chương 00: Lời nói đầu & Khung đề cương](Chương%2000%20(Mới)%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 02: Cơ sở ngôn ngữ C trong lập trình Bare-Metal →](Chương%2002%20(Mới)%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_01 #thread_mode #handler_mode #exception #bus_matrix #memory_map #boot_sequence #reset #pwr #sleep_stop_standby #clock_tree #rcc #168mhz #hal #cmsis #debugger
