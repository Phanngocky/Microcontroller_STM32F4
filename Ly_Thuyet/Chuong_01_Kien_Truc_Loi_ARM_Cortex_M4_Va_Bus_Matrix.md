> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [Chương 00: Lời nói đầu & Khung đề cương](00_Phan_Mo_Dau.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 02: Quản lý xung nhịp hệ thống Clock Tree và Khởi động →](Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md)

---

# Chương 1: Kiến trúc lõi ARM Cortex-M4 và Hệ thống Bus Matrix

> [!NOTE]
> **Tóm tắt nội dung chương:**
> Bản chất vi kiến trúc vi xử lý 32-bit ARM Cortex-M4; so sánh kiến trúc Harvard và Von-Neumann; cơ chế nạp - giải mã - thực thi qua đường ống Pipeline 3 giai đoạn; tập lệnh lai Thumb-2; đơn vị tính toán số thực phần cứng FPU và tập lệnh xử lý tín hiệu số DSP; phân loại hệ sinh thái STM32 và đặc tả chip STM32F407VET6; hệ thống Ma trận Bus đa tầng (8 Masters / 7 Slaves Multi-layer AHB Bus Matrix); bản đồ bộ nhớ 4GB tuyến tính (Memory Map); vai trò của bộ đệm ART Accelerator; đặc tính của bộ nhớ liên kết trực tiếp lõi CCM RAM; phân tầng kiến trúc phần mềm từ Bare-metal CMSIS đến HAL/LL; và quy trình biên dịch Toolchain.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, sinh viên có thể:
> 1. Phân tích được ưu thế của kiến trúc Harvard tách biệt bus lệnh/dữ liệu đối chiếu với kiến trúc Von-Neumann cổ điển.
> 2. Giải thích cơ chế gối đầu song song của đường ống Pipeline 3 giai đoạn (Fetch - Decode - Execute) và hiện tượng xả ống (Pipeline Flush) khi có rẽ nhánh.
> 3. Nêu rõ tính ưu việt của tập lệnh Thumb-2 trong việc dung hòa mật độ mã nguồn 16-bit và năng lực tính toán 32-bit.
> 4. Trình bày vai trò của khối tính toán số thực phần cứng (FPU) và tập lệnh DSP (lệnh nhân-tích lũy MAC một chu kỳ) trong các thuật toán điều khiển số.
> 5. Phân tích nguyên lý phân xử trọng tài (Arbitration) trên Ma trận Bus đa tầng (Bus Matrix) giữa CPU và các bộ điều khiển DMA.
> 6. Vẽ và giải thích được bản đồ phân bổ bộ nhớ 4GB của STM32F407VET6 (Flash, SRAM1, SRAM2, Peripheral, CCM RAM).
> 7. Giải thích tại sao bộ nhớ CCM RAM có thể truy xuất 0 wait-state ở 168 MHz nhưng bộ điều khiển DMA hoàn toàn không thể chạm tới.
> 8. Phân biệt rõ các mức độ trừu tượng hóa phần mềm: Bare-metal CMSIS, thư viện LL, thư viện HAL; hiểu luồng biên dịch của Toolchain và vai trò của Linker Script.

> [!NOTE] **Kiến thức cần có**
> - Kiến trúc máy tính và nguyên lý hệ điều hành: Khái niệm thanh ghi, bộ nhớ RAM/ROM, bus dữ liệu/địa chỉ, chu kỳ xung nhịp.
> - Cơ sở lập trình C: Con trỏ ô nhớ, toán tử logic bit, định dạng dữ liệu số nguyên và số thực.

---

## 1.1 Bản chất kiến trúc lõi xử lý nhúng ARM Cortex-M4

### 1.1.1 Giới thiệu chung và hệ sinh thái ARM Cortex-M
Vi điều khiển STM32 là dòng vi điều khiển 32-bit do tập đoàn bán dẫn **STMicroelectronics** (thành lập năm 1987 trên cơ sở hợp nhất giữa SGS Microelettronica của Ý và Thomson Semiconducteurs của Pháp) thiết kế và chế tạo. Với sự cân bằng vượt trội giữa hiệu năng xử lý, tính đa dạng ngoại vi, chi phí cạnh tranh và hệ sinh thái công cụ toàn diện, STM32 hiện là nền tảng dẫn đầu toàn cầu trong thị trường công nghiệp nhúng, tự động hóa và IoT.

Lõi xử lý bên trong chip STM32 không do STMicroelectronics tự thiết kế từ đầu mà được mua bản quyền kiến trúc từ **ARM Holdings** (Vương quốc Anh). ARM hoạt động theo mô hình sở hữu trí tuệ (IP Core): họ chuyên tâm nghiên cứu, tối ưu hóa các kiến trúc vi xử lý và tập lệnh, sau đó cấp quyền thương mại (License) cho các nhà sản xuất bán dẫn lớn trên thế giới (STMicroelectronics, NXP, Texas Instruments, Renesas). Các hãng bán dẫn tích hợp lõi xử lý ARM vào thỏi silicon của mình, bổ sung thêm hệ thống bộ nhớ (Flash, SRAM) và các khối ngoại vi độc quyền (GPIO, Timer, ADC, DAC, USART, CAN, Ethernet) để tạo ra các dòng vi điều khiển hoàn chỉnh. 

Nhờ tính chuẩn hóa này, các kỹ sư nhúng khi đã làm chủ cấu trúc lõi ARM Cortex-M4 có thể nhanh chóng làm chủ hàng ngàn dòng vi điều khiển khác nhau trên thị trường mà không cần phải học lại kiến trúc tập lệnh từ đầu.

---

### 1.1.2 Đặc thù của lõi ARM Cortex-M trong hệ thống nhúng
Dòng lõi **ARM Cortex-M** được ARM thiết kế chuyên biệt cho các ứng dụng vi điều khiển nhúng với các yêu cầu khắt khe: **chi phí thấp**, **tiết kiệm năng lượng**, **đáp ứng thời gian thực tất định (Deterministic Real-time)** và **dễ lập trình hoàn toàn bằng ngôn ngữ C**.

So với các kiến trúc vi xử lý truyền thống, lõi Cortex-M4 sở hữu những đặc tính kỹ thuật vượt trội:
1. **Kiến trúc RISC (Reduced Instruction Set Computer):** Tập lệnh được tinh giản và tối ưu hóa cao độ, hầu hết các lệnh cơ bản đều được thực thi chỉ trong đúng 1 chu kỳ xung nhịp máy. Ví dụ: phép nhân hai số nguyên 32-bit trên Cortex-M4 chỉ tốn duy nhất 1 chu kỳ, trong khi các vi điều khiển 8-bit cũ phải tốn hàng chục chu kỳ máy.
2. **Kiến trúc Harvard cải tiến và Bus Matrix:** Tách biệt đường nạp lệnh và đường truy xuất dữ liệu, cho phép nạp lệnh và đọc ghi dữ liệu diễn ra đồng thời trong cùng một thời điểm.
3. **Chuẩn hóa các ngoại vi lõi (Core Peripherals):** Mọi vi điều khiển dùng nhân Cortex-M4 đều có chung 5 khối ngoại vi phần cứng nằm ngay trong nhân CPU do ARM quy định:
   - Bộ quản lý ngắt lồng nhau **NVIC** (Nested Vectored Interrupt Controller).
   - Bộ định thời hệ thống **SysTick Timer** 24-bit.
   - Khối điều khiển hệ thống **SCB** (System Control Block).
   - Đơn vị tính toán số thực **FPU** (Floating Point Unit).
   - Đơn vị bảo vệ bộ nhớ **MPU** (Memory Protection Unit).
4. **Hệ sinh thái phần mềm chuẩn hóa CMSIS:** Chuẩn giao tiếp phần mềm độc lập phần cứng giúp mã nguồn viết cho ngoại vi lõi có thể tái sử dụng 100% giữa các vi điều khiển khác nhau.

---

### 1.1.3 Mô hình kiến trúc Harvard đối chiếu với Von-Neumann

Một trong những khác biệt kiến trúc mang tính nền tảng giữa vi điều khiển hiện đại và máy tính cổ điển là cách thức tổ chức các đường truyền tín hiệu (Bus) kết nối giữa CPU và bộ nhớ:

<div align="center">

![So sánh kiến trúc Harvard và Von-Neumann](assets/ch01/fig_005.png)

*Hình 1.1 – So sánh mô hình kiến trúc máy tính Von-Neumann và Harvard.*

</div>

- **Kiến trúc Von-Neumann:** Bộ nhớ chương trình (chứa mã lệnh) và bộ nhớ dữ liệu (chứa biến số) dùng chung một không gian vật lý và chung một trục bus duy nhất. Khi CPU muốn thực thi một lệnh có thao tác đọc hoặc ghi dữ liệu từ bộ nhớ, nó phải thực hiện tuần tự hai bước: nạp mã lệnh trước, sau đó mới giải phóng bus để đọc/ghi dữ liệu. Hiện tượng tranh chấp đường truyền này được gọi là **Điểm nghẽn Von-Neumann (Von-Neumann Bottleneck)**, làm giới hạn nghiêm trọng tốc độ tối đa của hệ thống.
- **Kiến trúc Harvard trên ARM Cortex-M4:** Hệ thống tách biệt hoàn toàn đường dẫn nạp mã lệnh (**Instruction Bus**) và đường dẫn truy xuất dữ liệu (**Data Bus**). CPU có thể đọc mã lệnh kế tiếp từ bộ nhớ Flash thông qua bus I-Code trong khi đồng thời đọc/ghi biến số tại bộ nhớ SRAM thông qua bus D-Code. Nhờ giải phóng hoàn toàn sự tranh chấp bus, băng thông dữ liệu của vi điều khiển được nhân đôi, đáp ứng hoàn hảo các yêu cầu khắt khe của hệ thống nhúng thời gian thực.

---

### 1.1.4 Cơ chế thực thi đường ống (Pipeline 3 giai đoạn)

Để tối ưu hóa hiệu suất xung nhịp mà không cần phải đẩy tần số thạch anh lên mức tiêu tốn quá nhiều năng lượng, lõi ARM Cortex-M4 trang bị kỹ thuật đường ống phần cứng **Pipeline 3 giai đoạn**.

Về bản chất, chu kỳ sống của một lệnh vi xử lý luôn trải qua ba công đoạn cơ bản:
1. **Fetch (Nạp lệnh):** Đọc mã máy của lệnh từ bộ nhớ Flash vào thanh ghi đệm lệnh trong CPU.
2. **Decode (Giải mã):** Mạch logic phần cứng giải mã các trường bit của lệnh để xác định thao tác cần làm (cộng, trừ, nhảy, đọc bộ nhớ) và chuẩn bị các toán hạng.
3. **Execute (Thực thi):** Kích hoạt khối tính toán logic ALU, ghi dữ liệu vào thanh ghi hoặc xuất ra ngoại vi.

<div align="center">

![Chu trình thực thi tuần tự không có Pipeline](assets/ch01/fig_006.png)

*Hình 1.2 – Chu trình thực thi lệnh tuần tự cổ điển (mất 3 chu kỳ cho mỗi lệnh).*

</div>

Nếu không có đường ống, mỗi lệnh sẽ ngốn mất 3 chu kỳ xung nhịp để hoàn thành, và các khối phần cứng (khối nạp, khối giải mã, khối ALU) phải luân phiên đứng chờ nhau gây lãng phí nghiêm trọng tài nguyên silicon.

Cơ chế **Pipeline** giải quyết triệt để điểm nghẽn này bằng cách cho phép ba giai đoạn của ba lệnh liên tiếp được **gối đầu và xử lý đồng thời** trong cùng một chu kỳ xung nhịp:

<div align="center">

![Cơ chế thực thi song song theo đường ống Pipeline](assets/ch01/fig_007.png)

*Hình 1.3 – Cơ chế thực thi lệnh song song gối đầu trên đường ống Pipeline 3 giai đoạn của Cortex-M4.*

</div>

- Tại chu kỳ $N$: Lệnh 1 đang ở giai đoạn **Execute**, Lệnh 2 đang được **Decode**, và Lệnh 3 đang được **Fetch**.
- Kết quả: Ngoại trừ 2 chu kỳ đầu tiên để "lấp đầy đường ống" (Pipeline Fill), kể từ chu kỳ thứ 3 trở đi, trung bình **cứ mỗi chu kỳ xung nhịp sẽ có đúng 1 lệnh hoàn thành** ($CPI \approx 1$).

> [!WARNING] **Hiện tượng xả đường ống (Pipeline Flush / Branch Penalty):**
> Khi chương trình gặp một lệnh rẽ nhánh (lệnh `if-else`, vòng lặp `for`/`while`, gọi hàm `call`, hoặc nhảy vào ngắt `ISR`), con trỏ chương trình (PC - Program Counter) bị thay đổi đột ngột sang một địa chỉ mới. Các lệnh đã được nạp và giải mã trước đó trong pipeline sẽ trở nên vô giá trị và bị hủy bỏ (xả ống). CPU sẽ mất từ 2 đến 3 chu kỳ xung nhịp để nạp lại pipeline từ địa chỉ mới, gây ra độ trễ thời gian thực. Vì vậy, trong các đoạn mã cần phản hồi cực nhanh, lập trình viên nhúng thường áp dụng kỹ thuật mở vòng lặp (Loop Unrolling) để giảm thiểu tối đa các lệnh rẽ nhánh.

---

### 1.1.5 Tập lệnh lai Thumb-2

Trên các thế hệ vi xử lý ARM truyền thống (như ARM7TDMI), CPU tồn tại hai chế độ thực thi phần cứng hoàn toàn tách biệt:
- **ARM State:** Tất cả các lệnh dài cố định 32-bit. Ưu điểm là khả năng tính toán mạnh mẽ, dải địa chỉ lớn, nhưng nhược điểm là tốn gấp đôi dung lượng bộ nhớ Flash (Code Density thấp).
- **Thumb State:** Mỗi lệnh được nén lại còn 16-bit. Ưu điểm là tiết kiệm bộ nhớ Flash tới 35%, nhưng nhược điểm là tập lệnh bị cắt giảm, không thực hiện được các phép toán phức tạp.
- Khi muốn chuyển đổi giữa hai chế độ, CPU phải thực thi các lệnh đặc biệt (lệnh `BX`) làm tiêu tốn 2–3 chu kỳ máy để đổi trạng thái bộ giải mã.

Lõi **ARM Cortex-M4** đã xóa bỏ sự phân tách này bằng cách tích hợp trực tiếp **Tập lệnh lai Thumb-2**:

```c
// Ví dụ minh họa sự kết hợp lệnh 16-bit và 32-bit trong cùng một hàm C:
GPIOA->ODR ^= (1UL << 6);               // Lệnh đảo bit cơ bản -> Mã hóa thành lệnh Thumb-2 16-bit
uint32_t addr = base + (index << 4);    // Phép tính dịch bit & cộng dồn -> Mã hóa thành lệnh Thumb-2 32-bit
```

Mạch giải mã lệnh của Cortex-M4 có khả năng tự động nhận diện và thực thi xen kẽ cả lệnh 16-bit và 32-bit trong cùng một luồng chương trình liên tục mà **không cần bất kỳ chu kỳ chuyển đổi chế độ nào**. Nhờ đó, chương trình nhúng vừa đạt được **mật độ mã nguồn cao (tiết kiệm bộ nhớ Flash)** như tập lệnh 16-bit, vừa giữ nguyên **sức mạnh tính toán 32-bit đỉnh cao**.

---

### 1.1.6 Bộ xử lý số thực dấu phẩy động phần cứng (FPU)

Ký hiệu chữ **F** trong tên vi kiến trúc **ARM Cortex-M4F** (được tích hợp trên chip STM32F407VET6) biểu thị cho khối phần cứng **FPU (Floating Point Unit)** theo chuẩn IEEE 754 đơn vị chính xác đơn (Single Precision - 32-bit).

```c
// Phép toán số thực thường gặp trong bộ điều khiển PID hoặc xử lý tín hiệu:
float error = setpoint - feedback;
float output = Kp * error + Ki * integral;
```

- **Khi không có FPU (Mô phỏng phần mềm - Software Emulation):** Trình biên dịch phải chèn hàng chục hàm mô phỏng số nguyên trong thư viện toán học để thực hiện một phép nhân hay chia số thực. Một phép toán nhân số thực có thể ngốn từ **30 đến 80 chu kỳ máy**, và phép chia số thực có thể ngốn tới **200 chu kỳ máy**. Điều này làm hệ thống bị quá tải nghiêm trọng khi tính toán các thuật toán PID, lọc Kalman hoặc biến đổi Fourier.
- **Khi có FPU phần cứng trên Cortex-M4:** CPU có một tập thanh ghi số thực riêng biệt gồm 32 thanh ghi 32-bit (`s0` đến `s31`). Các phép toán cộng, trừ, nhân số thực (`VADD.F32`, `VSUB.F32`, `VMUL.F32`) được thực hiện trực tiếp bằng phần cứng chỉ trong **đúng 1 chu kỳ máy**; phép chia số thực và khai căn bậc hai (`VDIV.F32`, `VSQRT.F32`) được giải quyết chỉ trong **14 chu kỳ máy**.

---

### 1.1.7 Khối tăng tốc xử lý tín hiệu số (DSP Instructions)

Lõi Cortex-M4 được trang bị tập lệnh xử lý tín hiệu số **DSP** phần cứng, đưa năng lực của một vi điều khiển thông thường tiệm cận với một chip DSP chuyên dụng:
- **Lệnh nhân tích lũy trong một chu kỳ (Single-Cycle MAC - Multiply and Accumulate):** Thực hiện phép toán $acc = acc + (a \times b)$ chỉ trong đúng 1 chu kỳ máy thông qua lệnh phần cứng `MLA` hoặc `SMLAL`. Đây là phép toán hạt nhân của mọi bộ lọc số FIR, IIR, biến đổi Fourier nhanh (FFT) và điều khiển vector không gian (FOC) cho động cơ BLDC.
- **Tập lệnh SIMD (Single Instruction Multiple Data):** Cho phép một lệnh duy nhất thực hiện tính toán đồng thời trên hai số 16-bit hoặc bốn số 8-bit được đóng gói bên trong một thanh ghi 32-bit.
- **Phép toán bão hòa phần cứng (Saturating Arithmetic):** Tự động ghim giá trị ở mức cực đại/cực tiểu khi xảy ra tràn số (Overflow/Underflow), ngăn chặn hiện tượng đảo dấu tai hại trong các hệ thống âm thanh và điều khiển công suất.

---

## 1.2 Họ vi điều khiển STM32 và phân khúc STM32F4

### 1.2.1 Sơ lược hệ sinh thái vi điều khiển STM32

Hệ sinh thái vi điều khiển STM32 của STMicroelectronics được phân thành 4 phân khúc sản phẩm chiến lược phục vụ các nhóm ứng dụng công nghiệp chuyên biệt:

<div align="center">

![Bốn phân khúc vi điều khiển trong hệ sinh thái STM32](assets/ch01/fig_008.png)

*Hình 1.4 – Bốn phân khúc vi điều khiển chiến lược trong hệ sinh thái STM32.*

</div>

1. **Nhóm Hiệu năng cao (High-Performance):** Gồm dòng STM32F4, STM32F7, STM32H7. Hoạt động ở tần số xung nhịp từ 168 MHz đến 550 MHz, tích hợp FPU, DSP, bộ tăng tốc đồ họa Chrom-ART và bộ tăng tốc bộ nhớ ART Accelerator, phục vụ điều khiển chuyển động công nghiệp, xử lý ảnh và thiết bị y tế.
2. **Nhóm Phổ thông (Mainstream):** Gồm dòng STM32F0, STM32F1, STM32G0, STM32G4. Tối ưu chi phí và tính năng, được sử dụng rộng rãi trong các thiết bị gia dụng và mạch điều khiển thông dụng.
3. **Nhóm Siêu tiết kiệm năng lượng (Ultra-Low-Power):** Gồm dòng STM32L0, STM32L4, STM32U5. Tối ưu hóa dòng tiêu thụ ở chế độ ngủ sâu xuống mức $\mu\text{A}$ và nA, chuyên dụng cho các thiết bị đo lường chạy pin và thiết bị y tế cầm tay.
4. **Nhóm Kết nối không dây (Wireless):** Gồm STM32WB (Bluetooth Low Energy / Zigbee) và STM32WL (LoRaWAN đa băng tần tích hợp trên một thỏi silicon).

---

### 1.2.2 Quy tắc đặt tên linh kiện STM32 (Naming Scheme)

Mã hiệu linh kiện của STMicroelectronics tuân thủ cấu trúc định danh chuẩn mực, cho phép người học tra cứu chính xác đặc tả phần cứng của con chip trên tay:

<div align="center">

![Quy tắc giải mã mã định danh STM32](assets/ch01/fig_009.png)

*Hình 1.5 – Quy tắc giải mã mã định danh linh kiện (Naming Scheme) của vi điều khiển STM32.*

</div>

Áp dụng giải mã cho mã chip học tập **STM32F407VET6**:
- **STM32**: Họ vi điều khiển 32-bit của STMicroelectronics.
- **F**: Nhóm vi điều khiển nền tảng Flash (Foundation / High Performance).
- **407**: Dòng sản phẩm (Cortex-M4 với FPU/DSP, tích hợp Ethernet MAC, USB OTG, Camera Interface).
- **V**: Số lượng chân đóng gói: Chữ **V** tương ứng với chuẩn **100 chân (LQFP100)**. *(Các ký tự khác: T = 36 chân, C = 48 chân, R = 64 chân, Z = 144 chân).*
- **E**: Dung lượng bộ nhớ Flash: Chữ **E** tương ứng với **512 Kbytes Flash**. *(Các ký tự khác: C = 256 KB, G = 1024 KB / 1 MB).*
- **T**: Kiểu vỏ đóng gói: Chữ **T** tương ứng với chuẩn chân dán phẳng hình vuông **LQFP** (Low-profile Quad Flat Package).
- **6**: Dải nhiệt độ hoạt động công nghiệp: Mức **6** tương ứng từ **$-40^\circ\text{C}$ đến $+85^\circ\text{C}$**.

---

## 1.3 Hệ thống Bus và Ma trận Bus đa tầng (Multi-layer AHB Bus Matrix)

### 1.3.1 Các tuyến bus nội tại của lõi Cortex-M4

Để kết nối giữa lõi CPU Cortex-M4 với thế giới bên ngoài, vi kiến trúc ARM trang bị ba tuyến bus nội tại độc lập theo chuẩn **AMBA (Advanced Microcontroller Bus Architecture)**:

<div align="center">

![Sơ đồ tích hợp lõi Cortex-M4 và hệ thống bus](assets/ch01/fig_010.png)

*Hình 1.6 – Sơ đồ tích hợp lõi Cortex-M4 với hệ thống bus AHB, APB và bộ điều khiển DMA.*

</div>

<div align="center">

![Sơ đồ khối cấu trúc phần cứng tổng thể STM32F40x](assets/ch01/fig_011.jpg)

*Hình 1.7 – Sơ đồ khối cấu trúc phần cứng tổng thể dòng vi điều khiển STM32F40x (Trích RM0090).*

</div>

1. **Tuyến bus I-Code (Instruction Bus):** Tuyến bus 32-bit chuyên dụng kết nối lõi CPU với không gian bộ nhớ Code (từ `0x00000000` đến `0x1FFFFFFF`). Nhiệm vụ duy nhất của nó là liên tục nạp mã lệnh của chương trình với tốc độ tối đa từ bộ nhớ Flash hoặc System Memory.
2. **Tuyến bus D-Code (Data Bus):** Tuyến bus 32-bit chạy song song với bus I-Code, được CPU sử dụng để đọc dữ liệu hằng số (Literal), mảng tra cứu (Lookup table) nằm trong vùng Code, hoặc thực hiện các thao tác gỡ lỗi.
3. **Tuyến bus S-Bus (System Bus):** Tuyến bus 32-bit đa nhiệm kết nối CPU với toàn bộ không gian còn lại của hệ sinh thái vi điều khiển: bộ nhớ tĩnh SRAM1, SRAM2, toàn bộ các thanh ghi ngoại vi trên bus AHB1, AHB2 và các ngoại vi trên hai nhánh APB1, APB2.

---

### 1.3.2 Kiến trúc Ma trận Bus đa tầng (8 Masters / 7 Slaves AHB Bus Matrix)

Nếu một vi điều khiển chỉ sử dụng một trục bus chung duy nhất, khi CPU đang đọc lệnh hoặc tính toán thì các ngoại vi như DMA, Ethernet hay USB buộc phải dừng lại chờ đợi, tạo thành hiện tượng nghẽn cổ chai (Bus Bottleneck). 

Để triệt tiêu hiện tượng này, STM32F407 tích hợp **Ma trận Bus đa tầng (Multi-layer AHB Bus Matrix)** gồm **8 cấu phần chủ động (Masters)** và **7 cấu phần bị động (Slaves)** liên kết chéo 32-bit:

<div align="center">

![Ma trận Bus Matrix 8 Master và 7 Slave trên STM32F407](assets/ch01/fig_012.png)

*Hình 1.8 – Ma trận kết nối đa bus (Bus Matrix 8 Master / 7 Slave) trên vi điều khiển STM32F407 (RM0090 Bảng 1).*

</div>

#### Danh sách 8 Bus Masters (Bên chủ động khởi tạo giao dịch):
1. CPU core **I-Code bus**
2. CPU core **D-Code bus**
3. CPU core **System bus**
4. Bộ điều khiển **DMA1 Memory bus**
5. Bộ điều khiển **DMA2 Memory bus**
6. Bộ điều khiển **DMA2 Peripheral bus**
7. Bộ điều khiển truyền thông mạng **Ethernet DMA bus**
8. Bộ điều khiển **USB OTG HS DMA bus**

#### Danh sách 7 Bus Slaves (Bên tiếp nhận yêu cầu):
1. Giao diện bộ nhớ nội **Flash Memory I-Code**
2. Giao diện bộ nhớ nội **Flash Memory D-Code**
3. Bộ nhớ tĩnh chính **Main Internal SRAM1 (112 KB)**
4. Bộ nhớ tĩnh phụ **Auxiliary Internal SRAM2 (16 KB)**
5. Cầu nối trục ngoại vi cao cấp **AHB1 Peripherals** (bao gồm cầu nối AHB-to-APB)
6. Cầu nối trục ngoại vi **AHB2 Peripherals**
7. Bộ điều khiển bộ nhớ ngoài **Flexible Static Memory Controller (FSMC)**

#### Cơ chế hoạt động của Bus Matrix:
- **Truy cập song song không xung đột:** Nếu hai Master khác nhau truy xuất vào hai Slave khác nhau, ma trận bus cho phép cả hai giao dịch diễn ra **đồng thời 100% trong cùng một chu kỳ xung nhịp**. Ví dụ: Trong khi CPU đang nạp lệnh từ bộ nhớ Flash thông qua bus I-Code, thì bộ điều khiển DMA1 hoàn toàn có thể tự động đọc dữ liệu từ thanh ghi UART rồi ghi thẳng vào mảng nhớ trên SRAM1 mà không làm chậm CPU dù chỉ một chu kỳ máy.
- **Phân xử trọng tài (Bus Arbitration):** Nếu hai Master cùng tranh chấp một Slave tại cùng một thời điểm (ví dụ cả CPU và DMA2 cùng muốn đọc SRAM1), mạch phân xử trọng tài phần cứng theo cơ chế vòng tròn ưu tiên (Round-Robin with Priority) sẽ cấp quyền cho Master có độ ưu tiên cao hơn truy cập trước trong 1 chu kỳ, sau đó Master còn lại sẽ được phục vụ ngay ở chu kỳ kế tiếp.

---

### 1.3.3 Trục bus chính AHB (HCLK = 168 MHz)

Bus AHB (Advanced High-performance Bus) là trục truyền thông tốc độ cao nhất của hệ thống vi điều khiển, vận hành với độ rộng dữ liệu 32-bit theo cơ chế truyền gói (Burst transfer) dưới sự điều khiển của xung nhịp **HCLK**.

<div align="center">

![Phân phối xung nhịp từ RCC đến các trục Bus](assets/ch01/fig_013.png)

*Hình 1.9 – Sơ đồ phân phối các nguồn xung nhịp tới các khối ngoại vi và các trục bus.*

</div>

Khi hệ thống vận hành ở cấu hình đỉnh với thạch anh ngoài HSE 8 MHz qua bộ nhân tần PLL, tần số trục AHB đạt cực đại:
$$HCLK = \frac{SYSCLK}{\text{AHB Prescaler}} = \frac{168\text{ MHz}}{1} = 168\text{ MHz}$$

Trên STM32F407, trục AHB được phân thành hai phân hệ:
- **Trục AHB1 (Địa chỉ base: `0x40020000`):** Kết nối trực tiếp toàn bộ 9 cổng vào ra đa năng **GPIOA đến GPIOI**, khối quản lý nguồn và xung nhịp **RCC**, bộ tính toán mã kiểm tra dư thừa **CRC**, và hai bộ điều khiển truy xuất bộ nhớ trực tiếp **DMA1, DMA2**. Việc đưa toàn bộ các chân GPIO lên thẳng trục AHB1 giúp tốc độ lật trạng thái chân vi điều khiển đạt mức tối đa (lên tới 84 MHz đối với cổng I/O), đáp ứng xuất sắc các giao thức mô phỏng bằng phần mềm (Bit-banging).
- **Trục AHB2 (Địa chỉ base: `0x50000000`):** Dành riêng cho các ngoại vi chuyên dụng đòi hỏi băng thông cực lớn gồm cổng USB On-The-Go Full Speed (OTG FS), bộ sinh số ngẫu nhiên phần cứng (RNG), và giao tiếp camera số song song (DCMI).

---

### 1.3.4 Phân hệ bus ngoại vi APB1 (42 MHz) và APB2 (84 MHz)

Do các mạch lật silicon tiêu tốn dòng điện tỷ lệ thuận với tần số đóng ngắt, việc ép toàn bộ ngoại vi chạy ở 168 MHz sẽ gây lãng phí năng lượng nghiêm trọng. Chuẩn AMBA giải quyết bài toán này bằng cách tách các ngoại vi thông thường ra hai phân hệ bus tốc độ thấp hơn, kết nối với trục AHB qua các bộ cầu nối chuyển đổi (AHB-to-APB Bridges):

1. **Bus APB1 (Tốc độ thấp - Địa chỉ base: `0x40000000`):**
   - Giới hạn tần số vật lý tối đa: $PCLK1 \le 42\text{ MHz}$.
   - Tỷ số chia chuẩn trên STM32F407: $\text{APB1 Prescaler} = 4 \implies PCLK1 = \frac{168\text{ MHz}}{4} = 42\text{ MHz}$.
   - Chứa các ngoại vi: Các bộ định thời cơ bản và đa năng (TIM2, TIM3, TIM4, TIM5, TIM6, TIM7, TIM12, TIM13, TIM14), các cổng truyền thông USART2, USART3, UART4, UART5, I2C1, I2C2, I2C3, SPI2, SPI3, CAN1, CAN2, DAC, và bộ đếm năng lượng thấp RTC/WWDG.
   - *Lưu ý cơ chế nhân đôi xung Timer:* Khi Prescaler của APB1 khác 1 (ở đây bằng 4), phần cứng tự động kích hoạt bộ nhân tần $\times 2$, giúp xung nhịp cấp cho khối đếm của các Timer trên APB1 đạt **84 MHz**.

2. **Bus APB2 (Tốc độ cao - Địa chỉ base: `0x40010000`):**
   - Giới hạn tần số vật lý tối đa: $PCLK2 \le 84\text{ MHz}$.
   - Tỷ số chia chuẩn trên STM32F407: $\text{APB2 Prescaler} = 2 \implies PCLK2 = \frac{168\text{ MHz}}{2} = 84\text{ MHz}$.
   - Chứa các ngoại vi đòi hỏi đáp ứng tức thời và chu kỳ lấy mẫu nhanh: Các bộ chuyển đổi tương tự - số tốc độ cao ADC1, ADC2, ADC3; bộ định thời điều khiển động cơ cao cấp TIM1, TIM8; các timer TIM9, TIM10, TIM11; truyền thông tốc độ cao USART1, USART6, SPI1; khối ghép kênh ngắt ngoại vi SYSCFG và giao tiếp thẻ nhớ SDIO.
   - *Lưu ý cơ chế nhân đôi xung Timer:* Tương tự APB1, do Prescaler của APB2 bằng 2, bộ nhân tần $\times 2$ được kích hoạt, đưa xung nhịp cấp cho các Timer trên APB2 (TIM1, TIM8..11) lên thẳng mức đỉnh **168 MHz**.

---

## 1.4 Bản đồ bộ nhớ (Memory Map) STM32F407

### 1.4.1 Tổng quan không gian địa chỉ 4GB tuyến tính (Memory-Mapped I/O)

Lõi vi xử lý ARM Cortex-M4 sử dụng kiến trúc thanh ghi địa chỉ 32-bit, do đó nó có khả năng quản lý một không gian địa chỉ tuyến tính thống nhất có độ lớn $2^{32}\text{ bytes} = 4\text{ Gbytes}$ (từ địa chỉ `0x00000000` đến `0xFFFFFFFF`).

Trong kiến trúc này, toàn bộ các thành phần của hệ thống—bao gồm mã chương trình trong Flash, dữ liệu biến trong SRAM, thanh ghi trạng thái của mọi ngoại vi, và các module điều khiển bên trong lõi CPU—đều được ánh xạ vào cùng một không gian địa chỉ duy nhất. Cơ chế này được gọi là **Vào/Ra ánh xạ bộ nhớ (Memory-Mapped I/O)**: CPU thao tác điều khiển một chân vật lý của vi điều khiển bằng chính các lệnh đọc/ghi bộ nhớ thông thường (`LDR`, `STR`) mà không cần các lệnh vào/ra chuyên biệt như trên vi xử lý x86.

ARM đã chia sẵn không gian 4GB này thành 8 phân vùng cố định (mỗi phân vùng chiếm 512 Mbytes):

| Phân vùng bộ nhớ | Dải địa chỉ vật lý | Kích thước | Chức năng quy hoạch trên STM32F407VET6 |
|---|:---:|:---:|---|
| **CORTEX-M4 INTERNAL** | `0xE0000000` – `0xE00FFFFF` | 1 MB | Các ngoại vi nội tại của lõi: NVIC, SysTick, SCB, MPU, FPU. |
| **EXTERNAL DEVICE** | `0xA0000000` – `0xDFFFFFFF` | 1 GB | Vùng nhớ ngoài dành cho thiết bị ngoại vi ánh xạ qua FSMC. |
| **EXTERNAL RAM** | `0x60000000` – `0x9FFFFFFF` | 1 GB | Bộ nhớ ngoài: NOR Flash, NAND Flash, SRAM ngoài qua FSMC. |
| **PERIPHERALS AHB2** | `0x50000000` – `0x5003FFFF` | 256 KB | Ngoại vi AHB2: USB OTG FS, Camera DCMI, RNG. |
| **PERIPHERALS AHB1** | `0x40020000` – `0x4007FFFF` | 384 KB | Ngoại vi AHB1: GPIOA..I, RCC, Flash Interface, DMA1, DMA2. |
| **PERIPHERALS APB2** | `0x40010000` – `0x40014FFF` | 20 KB | Ngoại vi APB2: TIM1/8, ADC1..3, USART1/6, SPI1, SYSCFG. |
| **PERIPHERALS APB1** | `0x40000000` – `0x40007FFF` | 32 KB | Ngoại vi APB1: TIM2..7, USART2..5, I2C1..3, SPI2..3, DAC, CAN. |
| **INTERNAL SRAM2** | `0x2001C000` – `0x2001FFFF` | 16 KB | Bộ nhớ RAM phụ (16 KB) kết nối với Bus Matrix. |
| **INTERNAL SRAM1** | `0x20000000` – `0x2001BFFF` | 112 KB | Bộ nhớ RAM chính hệ thống (112 KB) kết nối với Bus Matrix. |
| **CCM DATA RAM** | `0x10000000` – `0x1000FFFF` | 64 KB | Core Coupled RAM (64 KB) nối thẳng vào CPU D-Bus (0-wait). |
| **SYSTEM MEMORY** | `0x1FFF0000` – `0x1FFF77FF` | 30 KB | Bộ nhớ ROM chứa trình nạp Bootloader gốc của nhà sản xuất ST. |
| **MAIN FLASH** | `0x08000000` – `0x0807FFFF` | 512 KB | 512 KB Flash nội vi chứa mã nguồn chương trình ứng dụng. |
| **BOOT ALIASED** | `0x00000000` – `0x0007FFFF` | 512 KB | Vùng nhớ ảo phản chiếu (Mirror) từ Flash, SRAM hoặc System Memory. |

---

### 1.4.2 Vùng ánh xạ khởi động (Boot Aliased Area) và các chế độ BOOT

Theo quy định kiến trúc ARM Cortex-M4, ngay khi thoát khỏi trạng thái Reset, lõi CPU sẽ luôn luôn tự động đọc nội dung tại địa chỉ khởi đầu `0x00000000` để lấy giá trị nạp vào con trỏ đỉnh ngăn xếp (Initial Main Stack Pointer - MSP), sau đó đọc tiếp ô nhớ `0x00000004` để lấy địa chỉ hàm thực thi đầu tiên (**Reset Vector**).

Để cho phép vi điều khiển có thể linh hoạt khởi động từ nhiều nguồn phần cứng khác nhau (từ Flash của người dùng, từ chương trình nạp Bootloader có sẵn của hãng ST, hay từ bộ nhớ RAM), STMicroelectronics đã thiết kế vùng nhớ `0x00000000` thành một **vùng nhớ ảo (Aliased Memory)**. Tùy thuộc vào mức logic vật lý của hai chân **BOOT0** và **BOOT1** tại thời điểm chân `NRST` nhả từ mức 0 lên mức 1, phần cứng sẽ tự động ánh xạ một trong ba vùng nhớ vật lý về tọa độ gốc `0x00000000`:

| Trạng thái chân BOOT0 | Trạng thái chân BOOT1 | Vùng nhớ được ánh xạ về `0x00000000` | Chế độ khởi động & Ứng dụng thực tế |
|:---:|:---:|:---:|---|
| **0** | **X (Tùy ý)** | **Main Flash Memory** (`0x08000000`) | **Chế độ chạy bình thường (Mặc định):** CPU nạp mã chương trình người dùng đã nạp vào Flash. *(Kit VET6 có trở kéo sẵn chân BOOT0 xuống GND).* |
| **1** | **0** | **System Memory** (`0x1FFF0000`) | **Chế độ nạp Bootloader hãng:** CPU thực thi mã nạp có sẵn của ST, cho phép nạp firmware qua cổng USART1 (PA9/PA10) hoặc USB DFU mà không cần mạch nạp ST-Link. Dùng để cứu hộ khi bị mất kết nối nạp SWD. |
| **1** | **1** | **Embedded SRAM** (`0x20000000`) | **Chế độ chạy trên RAM:** Toàn bộ chương trình được nạp và chạy trên SRAM. Dùng để kiểm thử nhanh thuật toán mà không làm tiêu hao số lần ghi/xóa của bộ nhớ Flash. |

---

### 1.4.3 Vùng mã chương trình Flash (Code Region) và công nghệ ART Accelerator

Bộ nhớ Flash nội vi trên vi điều khiển STM32F407VET6 có dung lượng **512 Kbytes**, bắt đầu từ địa chỉ `0x08000000` đến `0x0807FFFF`. Đây là bộ nhớ bất biến (Non-volatile), không bị mất dữ liệu khi mất nguồn điện.

<div align="center">

![Bảng phân bổ các Sector của bộ nhớ Flash STM32F40x](assets/ch01/fig_014.png)

*Hình 1.10 – Bảng phân bổ không gian địa chỉ các Sector của bộ nhớ Flash trên STM32F40x (RM0090 Bảng 5).*

</div>

Bộ nhớ Flash của STM32F407 được tổ chức thành các Sector vật lý có kích thước không đều nhau:
- **Sector 0 đến Sector 3 (Mỗi sector 16 KB):** Bắt đầu từ `0x08000000`. Sector 0 là vùng đặc biệt quan trọng, luôn chứa Bảng Vector ngắt (Vector Table) và mã khởi động (Startup Code).
- **Sector 4 (64 KB):** Từ `0x08010000` đến `0x0801FFFF`, thường chứa mã lệnh và dữ liệu hằng số hằng định (`const`).
- **Sector 5 đến Sector 7 (Mỗi sector 128 KB):** Từ `0x08020000` đến `0x0807FFFF`. Trong đó, **Sector 7 (`0x08060000` – `0x0807FFFF`)** được giáo trình quy hoạch làm vùng an toàn dành riêng cho người dùng lưu trữ các tham số cấu hình hệ thống mà không lo bị chương trình chính ghi đè.

#### Công nghệ tăng tốc bộ nhớ ART Accelerator™:
Về mặt vật lý bán dẫn, bộ nhớ Flash chỉ có thể đáp ứng tốc độ truy xuất khoảng $30\text{ MHz}$. Nếu CPU Cortex-M4 chạy ở tần số đỉnh $168\text{ MHz}$, cứ mỗi lần đọc lệnh CPU sẽ phải chèn từ 5 đến 6 chu kỳ chờ (Wait-states), làm giảm nghiêm trọng hiệu năng tính toán. 

Để giải quyết vấn đề này, STMicroelectronics đã phát minh công nghệ độc quyền **ART Accelerator™ (Adaptive Real-Time Memory Accelerator)**:
- Hệ thống tích hợp một hàng đợi giải mã lệnh 128-bit và bộ nhớ đệm (Cache) gồm 64 dòng chứa lệnh và 8 dòng chứa dữ liệu hằng số.
- Khi CPU chạy mã lệnh tuần hoàn hoặc vòng lặp, ART Accelerator nạp trước toàn bộ các khối lệnh 128-bit vào bộ nhớ đệm tốc độ cao. Kết quả là CPU có thể thực thi chương trình tại tần số cực đại $168\text{ MHz}$ với **trạng thái chờ tương đương bằng 0 (0-wait state equivalent)**, đạt hiệu năng xử lý tuyệt đối 210 DMIPS.

---

### 1.4.4 Vùng bộ nhớ tĩnh SRAM hệ thống

Bộ nhớ SRAM (Static RAM) là bộ nhớ khả biến tốc độ cao dùng để lưu trữ dữ liệu thực thi của chương trình. Khi mất nguồn hoặc vi điều khiển bị Reset, toàn bộ dữ liệu trên SRAM sẽ bị xóa sạch.

<div align="center">

![Bản đồ phân vùng không gian bộ nhớ SRAM và CCM RAM](assets/ch01/fig_015.png)

*Hình 1.11 – Bản đồ phân vùng không gian bộ nhớ SRAM (SRAM1, SRAM2) và CCM Data RAM.*

</div>

Trên STM32F407, bộ nhớ SRAM hệ thống có tổng dung lượng **128 Kbytes** được chia làm hai khối vật lý riêng biệt:
1. **SRAM1 (112 KB - từ `0x20000000` đến `0x2001BFFF`):** Là vùng nhớ RAM chính của hệ thống. Đây là nơi file Linker Script bố trí các biến toàn cục chưa khởi tạo (vùng `.bss`), các biến toàn cục có khởi tạo (vùng `.data`), vùng nhớ cấp phát động Heap và vùng nhớ ngăn xếp Stack.
2. **SRAM2 (16 KB - từ `0x2001C000` đến `0x2001FFFF`):** Là vùng nhớ RAM phụ. Cả SRAM1 và SRAM2 đều kết nối trực tiếp vào Ma trận Bus Matrix. Do đó, cả CPU và các bộ điều khiển DMA1, DMA2 đều có thể đọc/ghi vào hai vùng nhớ này. Các bộ đệm truyền thông (UART Ring buffer, mảng lấy mẫu ADC DMA) bắt buộc phải được khai báo nằm trong vùng SRAM1 hoặc SRAM2.

---

### 1.4.5 Bản chất bộ nhớ ánh xạ trực tiếp lõi CCM Data RAM (64 KB)

Ngoài 128 KB SRAM hệ thống nêu trên, vi điều khiển STM32F407 còn được trang bị một phân vùng bộ nhớ tĩnh đặc biệt mang tên **CCM Data RAM (Core Coupled Memory)** với dung lượng **64 Kbytes**, nằm tại địa chỉ tuyệt đối từ `0x10000000` đến `0x1000FFFF`.

<div align="center">

![Đường kết nối trực tiếp giữa CCM RAM và CPU D-Bus](assets/ch01/fig_016.png)

*Hình 1.12 – Đường kết nối trực tiếp giữa bộ nhớ CCM RAM và bus dữ liệu D-Bus của CPU (0 Wait-State).*

</div>

- **Ưu thế vượt trội:** Thông thường, khi CPU truy xuất vào SRAM1/2, tín hiệu phải đi qua Bus Matrix và chịu sự phân xử trọng tài nếu có tranh chấp với DMA. Ngược lại, khối CCM RAM được STMicroelectronics nối dây phần cứng trực tiếp vào bus dữ liệu **D-Bus** của lõi Cortex-M4 mà **hoàn toàn không đi qua Bus Matrix**. Nhờ đường kết nối riêng biệt này, CPU có thể đọc và ghi vào CCM RAM với **độ trễ tuyệt đối bằng 0 (0 wait-state) ở mọi dải tần số lên tới 168 MHz**. Đây là nơi lý tưởng nhất để bố trí ngăn xếp Stack, các biến tính toán của giải thuật lọc số FFT, hoặc các biến trạng thái trong bộ điều khiển PID thời gian thực.
- **Hạn chế phần cứng cốt lõi:** Vì CCM RAM không kết nối vào Bus Matrix, **bộ điều khiển DMA1 và DMA2 hoàn toàn không có đường truyền vật lý tới vùng nhớ này**. 

> [!CAUTION] **Lỗi nghiêm trọng khi sử dụng DMA với CCM RAM:**
> Nếu lập trình viên cấu hình cho ngoại vi ADC hoặc UART sử dụng DMA để truyền dữ liệu tự động vào một mảng biến được đặt trong vùng nhớ CCM RAM (`0x10000000`), hệ thống sẽ lập tức sinh ra lỗi ngoại lệ phần cứng **BusFault** hoặc DMA sẽ bị treo vĩnh viễn do không thể truy cập ô nhớ. Khi sử dụng DMA, bắt buộc phải đặt bộ đệm trong vùng SRAM1 (`0x20000000`) hoặc SRAM2 (`0x2001C000`)!

---

### 1.4.6 Vùng thanh ghi ngoại vi (Peripheral Region)

Không gian địa chỉ từ `0x40000000` đến `0x5FFFFFFF` (kích thước 512 Mbytes) được dành riêng cho các thanh ghi điều khiển của tất cả các khối ngoại vi phần cứng:

```c
// Ví dụ minh họa ánh xạ địa chỉ thanh ghi ngoại vi theo chuẩn CMSIS:
#define PERIPH_BASE           0x40000000UL                          // Địa chỉ gốc ngoại vi
#define AHB1PERIPH_BASE       (PERIPH_BASE + 0x00020000UL)          // Địa chỉ gốc trục AHB1: 0x40020000
#define GPIOA_BASE            (AHB1PERIPH_BASE + 0x0000UL)          // Địa chỉ gốc GPIOA:     0x40020000
#define GPIOA                 ((GPIO_TypeDef *) GPIOA_BASE)         // Ép kiểu con trỏ cấu trúc
```

Mỗi địa chỉ trong vùng Peripheral đại diện cho một thanh ghi vật lý 32-bit gồm các bit điều khiển (Control bits), bit trạng thái (Status bits) hoặc thanh ghi dữ liệu (Data registers). Khi lập trình viên ghi giá trị vào một ô nhớ trong vùng này, thực chất là đang nạp điện áp vào các mạch lật phần cứng của vi điều khiển.

---

## 1.5 Công cụ và mô hình phân tầng phát triển phần mềm

### 1.5.1 Môi trường phát triển tích hợp (IDE)

Trong công nghiệp và giảng dạy đại học, hai môi trường phát triển tích hợp (IDE) phổ biến nhất cho dòng STM32 bao gồm:

<div align="center">

![Môi trường phát triển STM32CubeIDE và Keil uVision](assets/ch01/fig_017.jpg) &nbsp;&nbsp;&nbsp;&nbsp; ![Giao diện Keil MDK](assets/ch01/fig_018.jpg)

*Hình 1.13 – Các môi trường phát triển tích hợp phổ biến: STM32CubeIDE và Keil uVision.*

</div>

- **Keil MDK uVision (Arm Compiler):** Được phát triển bởi chính tập đoàn ARM, nổi tiếng với khả năng tối ưu hóa mã máy vượt bậc, trình gỡ lỗi cực mạnh (hỗ trợ tính năng Event Viewer, Logic Analyzer mô phỏng dạng sóng chân I/O trực quan). Đây là công cụ giảng dạy kinh điển giúp sinh viên quan sát rõ từng thanh ghi và chu kỳ thực thi.
- **STM32CubeIDE (GNU GCC Toolchain):** Môi trường mã nguồn mở miễn phí chính hãng do STMicroelectronics phát triển dựa trên nền tảng Eclipse. Tích hợp sẵn công cụ cấu hình đồ họa STM32CubeMX, hỗ trợ tính năng quan sát biến theo thời gian thực (Live Watch) mà không cần dừng CPU.

---

### 1.5.2 Chuỗi công cụ biên dịch (Toolchain) và Linker Script

Quá trình chuyển đổi từ mã nguồn C của kỹ sư nhúng thành chuỗi byte nhị phân chạy trên vi mạch tuân theo quy trình khép kín:

<div align="center">

![Quy trình biên dịch và liên kết của ARM Toolchain](assets/ch01/fig_020.png)

*Hình 1.14 – Quy trình biên dịch và liên kết mã nguồn của bộ công cụ ARM Compiler Toolchain.*

</div>

1. **Bộ tiền xử lý (Preprocessor):** Quét các chỉ thị tiền xử lý bắt đầu bằng dấu `#` (như `#include`, `#define`, `#ifdef`), chèn mã từ các file tiêu đề (`stm32f4xx.h`) và mở rộng các macro.
2. **Trình biên dịch (Compiler):** Dịch mã nguồn C sau tiền xử lý thành mã hợp ngữ (Assembly) tương ứng với kiến trúc tập lệnh Thumb-2 của Cortex-M4.
3. **Trình hợp ngữ (Assembler):** Dịch các file hợp ngữ (`.s`) thành các file mã máy nhị phân trung gian chưa liên kết (Object files - `.o`).
4. **Trình liên kết (Linker):** Nhận toàn bộ các file `.o` cùng các thư viện tĩnh, sử dụng một tệp tin quy tắc cấu hình mang tên **Linker Script** (`.ld` trên GCC hoặc `.sct` trên Keil) để quyết định vị trí ánh xạ cụ thể của từng đoạn mã vào bản đồ bộ nhớ vật lý của vi điều khiển:
   - Đoạn **`.text`**: Chứa toàn bộ mã lệnh máy của chương trình $\rightarrow$ Ánh xạ vào bộ nhớ Flash (`0x08000000`).
   - Đoạn **`.rodata`**: Chứa các hằng số không thay đổi (chuỗi ký tự, mảng `const`) $\rightarrow$ Ánh xạ vào Flash.
   - Đoạn **`.data`**: Chứa các biến toàn cục hoặc biến tĩnh có giá trị khởi tạo khác 0 $\rightarrow$ Giá trị khởi tạo lưu trong Flash, khi khởi động sẽ được mã startup copy vào SRAM (`0x20000000`).
   - Đoạn **`.bss`**: Chứa các biến toàn cục hoặc biến tĩnh chưa khởi tạo (hoặc khởi tạo bằng 0) $\rightarrow$ Mã startup tự động xóa toàn bộ vùng này về 0 trong SRAM.
5. **Đầu ra biên dịch:**
   - File `.elf` / `.axf`: Chứa toàn bộ mã thực thi kèm bảng ký hiệu gỡ lỗi (Debug symbols) dùng cho mạch nạp ST-Link.
   - File `.hex` (Intel HEX) hoặc `.bin` (Raw Binary): Chứa chuỗi byte thuần túy dùng để nạp thẳng vào Flash qua Bootloader.

---

### 1.5.3 Hệ sinh thái thư viện phần mềm (CMSIS, SPL, HAL, LL)

Cấu trúc phần mềm điều khiển STM32 được phân cấp thành các lớp thư viện với mức độ trừu tượng hóa khác nhau:

<div align="center">

![Cấu trúc gói phần mềm ARM CMSIS](assets/ch01/fig_021.png)

*Hình 1.15 – Cấu trúc kiến trúc gói phần mềm chuẩn hóa ARM CMSIS (CMSIS Software Pack).*

</div>

<div align="center">

![Mô hình phân tầng kiến trúc phần mềm nhúng](assets/ch01/fig_022.png)

*Hình 1.16 – Mô hình phân tầng kiến trúc phần mềm trong hệ thống nhúng STM32.*

</div>

1. **Chuẩn CMSIS (Cortex Microcontroller Software Interface Standard):**
   - Lớp phần mềm nền tảng thấp nhất do ARM ban hành. 
   - Định nghĩa tên gọi thống nhất của các thanh ghi nhân (`SysTick`, `NVIC`, `SCB`), định nghĩa các kiểu dữ liệu chuẩn (`uint32_t`, `int16_t` trong `<stdint.h>`) và cung cấp các cấu trúc ánh xạ thanh ghi ngoại vi (`GPIO_TypeDef`, `TIM_TypeDef`).
2. **Thư viện chuẩn cũ SPL (Standard Peripheral Library):**
   - Bộ driver thế hệ đầu của ST cho dòng STM32F1/F4. Hiện ST đã chính thức ngừng phát triển (Deprecated) để chuyển sang HAL/LL.
3. **Thư viện trừu tượng hóa mức cao HAL (Hardware Abstraction Layer):**
   - Đóng gói toàn bộ thao tác thanh ghi thành các hàm giao tiếp cấp cao tường minh (ví dụ: `HAL_GPIO_WritePin()`, `HAL_UART_Transmit()`).
   - Ưu điểm: Tốc độ phát triển dự án cực nhanh, tính khả chuyển mã nguồn cao giữa các dòng STM32 khác nhau, tích hợp hoàn hảo với công cụ cấu hình đồ họa STM32CubeMX.
   - Nhược điểm: Kích thước mã máy biên dịch lớn, tốc độ thực thi chậm hơn do phải qua nhiều bước kiểm tra an toàn và bao bọc hàm.
4. **Thư viện cấp thấp LL (Low-Layer):**
   - Cung cấp các hàm nội tuyến (`inline`) thao tác trực tiếp lên các thanh ghi (ví dụ: `LL_GPIO_SetOutputPin()`).
   - Kết hợp hoàn hảo giữa tính dễ đọc của ngôn ngữ C và tốc độ thực thi tối đa (gần như tương đương với viết thanh ghi thủ công), giúp tiết kiệm tối đa Flash và RAM.

---

### 1.5.4 So sánh phương pháp Bare-metal (Thanh ghi) và Thư viện trừu tượng

<div align="center">

![Các mức độ trừu tượng hóa phần mềm khi lập trình STM32](assets/ch01/fig_023.png)

*Hình 1.17 – Các mức độ trừu tượng hóa phần mềm khi lập trình vi điều khiển STM32.*

</div>

Để điều khiển bật đèn **LED1 Onboard (chân PA6)** trên Kit STM32F407VET6 (mức tích cực LOW: ghi 0 là sáng, ghi 1 là tắt), bảng dưới đây so sánh ba cách tiếp cận:

#### Phương pháp 1: Lập trình Bare-Metal thuần túy thanh ghi (CMSIS Register level)
```c
// 1. Cấp xung nhịp cho PORTA trên bus AHB1 (Bit 0 thanh ghi RCC_AHB1ENR)
RCC->AHB1ENR |= (1UL << 0);

// 2. Cấu hình chân PA6 làm ngõ ra General Purpose Output (Ghi 01 vào bit 13:12 thanh ghi MODER)
GPIOA->MODER &= ~(3UL << (6 * 2));      // Xóa 2 bit cấu hình của PA6
GPIOA->MODER |=  (1UL << (6 * 2));      // Ghi 01: Chế độ Output

// 3. Xuất mức logic 0 ra chân PA6 để BẬT SÁNG đèn LED1 Onboard (Active LOW)
GPIOA->ODR &= ~(1UL << 6);              // Cách 1: Thao tác trên thanh ghi ODR
// hoặc dùng thanh ghi BSRR nguyên tử (Atomic Reset Bit 6):
GPIOA->BSRR = (1UL << (6 + 16));        // Cách 2: Ghi bit BR6 để xóa PA6 về 0 an toàn
```
*Đánh giá:* Kiểm soát tuyệt đối phần cứng, tốc độ thực thi tối đa (1 chu kỳ xung nhịp), kích thước mã máy tối thiểu. Đòi hỏi sinh viên phải tra cứu chi tiết từng bit trong tài liệu RM0090.

#### Phương pháp 2: Sử dụng thư viện Low-Layer (LL)
```c
LL_AHB1_GRP1_EnableClock(LL_AHB1_GRP1_PERIPH_GPIOA);
LL_GPIO_SetPinMode(GPIOA, LL_GPIO_PIN_6, LL_GPIO_MODE_OUTPUT);
LL_GPIO_ResetOutputPin(GPIOA, LL_GPIO_PIN_6);   // Kéo PA6 xuống mức 0 -> Bật LED1
```
*Đánh giá:* Mã nguồn sáng sủa, hàm inline dịch trực tiếp thành các lệnh ghi thanh ghi nên tốc độ tương đương Bare-metal.

#### Phương pháp 3: Sử dụng thư viện Hardware Abstraction Layer (HAL)
```c
__HAL_RCC_GPIOA_CLK_ENABLE();

GPIO_InitTypeDef GPIO_InitStruct = {0};
GPIO_InitStruct.Pin = GPIO_PIN_6;
GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
GPIO_InitStruct.Pull = GPIO_NOPULL;
GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET); // Kéo PA6 về 0 -> Bật LED1
```
*Đánh giá:* Rất dễ hiểu và khả chuyển, nhưng hàm `HAL_GPIO_Init` ngốn hàng chục chu kỳ máy và tốn dung lượng bộ nhớ Flash hơn.

---

## 1.6 Tóm tắt chương

1. **Kiến trúc lõi:** STM32F407VET6 sử dụng lõi 32-bit ARM Cortex-M4F hoạt động ở tần số đỉnh 168 MHz (210 DMIPS), tích hợp phần cứng FPU tính toán số thực, tập lệnh DSP/SIMD, và tập lệnh lai Thumb-2 kết hợp ưu điểm của mã 16-bit và 32-bit.
2. **Đường ống Pipeline:** Pipeline 3 giai đoạn (Fetch - Decode - Execute) giúp hệ thống đạt hiệu suất thực thi trung bình xấp xỉ 1 chu kỳ cho mỗi lệnh ($CPI \approx 1$). Cần lưu ý độ trễ xả ống (Pipeline Flush) khi xuất hiện các lệnh rẽ nhánh.
3. **Ma trận Bus đa tầng (Bus Matrix):** Cấu trúc liên kết chéo 8 Masters và 7 Slaves cho phép CPU và các bộ điều khiển DMA truy xuất song song đồng thời vào các phân vùng nhớ khác nhau (Flash, SRAM1, SRAM2, Peripherals) mà không gây tắc nghẽn hay xung đột đường truyền.
4. **Phân phối xung nhịp Bus:** Trục chính AHB chạy ở 168 MHz (HCLK). Trục ngoại vi APB1 chạy ở 42 MHz (PCLK1, các timer trên APB1 tự động nhân đôi lên 84 MHz). Trục ngoại vi APB2 chạy ở 84 MHz (PCLK2, các timer trên APB2 tự động nhân đôi lên 168 MHz).
5. **Bản đồ bộ nhớ 4GB:** Tổ chức theo mô hình Memory-Mapped I/O. Flash nội vi (512 KB) phân bổ từ `0x08000000` được tăng tốc bởi bộ đệm ART Accelerator (0 wait-state). Vùng `0x00000000` là vùng bóng gương (Aliased) phản chiếu từ Flash, SRAM hoặc System Memory tùy theo cấu hình chân BOOT0/BOOT1.
6. **Đặc tính của CCM RAM:** Vùng nhớ 64 KB CCM Data RAM (`0x10000000`) nối thẳng vào CPU D-Bus cho phép truy xuất 0-wait state ở 168 MHz, nhưng **hoàn toàn cách ly với DMA**.
7. **Phân tầng phần mềm:** Tùy yêu cầu bài toán mà lựa chọn Bare-metal CMSIS (tối ưu sâu, hiểu bản chất), LL (hiệu năng cao, gọn nhẹ), hoặc HAL kết hợp STM32CubeMX (phát triển nhanh, khả chuyển cao).

---

## 1.7 Câu hỏi ôn tập lý thuyết

1. Phân tích sự khác biệt bản chất giữa kiến trúc máy tính Von-Neumann và kiến trúc Harvard. Tại sao kiến trúc Harvard trên ARM Cortex-M4 lại giúp tăng gấp đôi băng thông xử lý của CPU?
2. Trình bày cơ chế hoạt động gối đầu của đường ống Pipeline 3 giai đoạn (Fetch - Decode - Execute). Giải thích tại sao một lệnh rẽ nhánh không dự đoán trước (Unpredicted Branch) lại gây ra hiện tượng sụt giảm hiệu năng (Branch Penalty)?
3. Tập lệnh Thumb-2 giải quyết bài toán đánh đổi giữa hiệu năng xử lý (32-bit) và dung lượng bộ nhớ Flash (16-bit) như thế nào?
4. Khối tính toán số thực phần cứng (FPU) và tập lệnh DSP (lệnh nhân-tích lũy MAC một chu kỳ) mang lại lợi ích gì trong bài toán thiết kế bộ điều khiển PID hoặc bộ lọc số số tín hiệu?
5. Trình bày cấu trúc và nguyên lý hoạt động của Ma trận Bus đa tầng (8 Masters / 7 Slaves AHB Bus Matrix). Lấy ví dụ về một kịch bản CPU và DMA hoạt động song song không xung đột.
6. Giải thích cơ chế ánh xạ vùng nhớ khởi động (Boot Aliased Area tại địa chỉ `0x00000000`). Trình bày trạng thái của hai chân `BOOT0` và `BOOT1` trong 3 kịch bản khởi động của STM32F4.
7. Tại sao bộ nhớ Flash vật lý chỉ đáp ứng tốc độ khoảng $30\text{ MHz}$ nhưng chip STM32F407 vẫn có thể chạy chương trình ở tần số đỉnh $168\text{ MHz}$ với trạng thái chờ tương đương bằng 0 (0-wait state)? Trình bày vai trò của bộ đệm ART Accelerator.
8. So sánh sự khác nhau giữa bộ nhớ SRAM1 (112 KB) và bộ nhớ CCM Data RAM (64 KB). Nếu cấu hình cho bộ điều khiển DMA chuyển dữ liệu tự động vào một mảng biến nằm trong CCM RAM thì điều gì sẽ xảy ra? Giải thích nguyên nhân từ cấu trúc phần cứng.

---

## 1.8 Bài tập áp dụng và Nghiên cứu Linker Script

### Bài tập 1: Tính toán thời gian thực thi lệnh
Giả sử vi điều khiển STM32F407VET6 đang vận hành ở tần số xung nhịp cực đại $SYSCLK = 168\text{ MHz}$. 
1. Tính chu kỳ thời gian của một chu kỳ xung nhịp máy ($T_{\text{cycle}}$).
2. Một đoạn mã giải thuật tính toán số học gồm 45 lệnh Thumb-2 cơ bản (mỗi lệnh tốn 1 chu kỳ máy) thực thi tuần tự tuyến tính không có rẽ nhánh. Tính tổng thời gian để CPU hoàn thành đoạn mã này (bỏ qua chu kỳ nạp ban đầu của pipeline).
3. Nếu trong đoạn mã trên có chứa 2 lệnh rẽ nhánh gọi hàm con, mỗi lệnh rẽ nhánh làm tiêu tốn thêm 3 chu kỳ xả ống (Pipeline Flush), thì thời gian thực thi tổng cộng thay đổi như thế nào?

### Bài tập 2: Phân tích phân bổ bộ nhớ từ Linker Script
Cho đoạn khai báo mã nguồn C sau trong một dự án STM32F407:
```c
const uint32_t FIR_COEFF[8] = {10, 25, 40, 60, 40, 25, 10, 5};
uint16_t adc_raw_val;
uint32_t system_tick_count = 1000;

void Process_Data(void) {
    uint8_t temp_buffer[16];
    // Xử lý dữ liệu...
}
```
Hãy cho biết khi biên dịch chương trình, trình liên kết (Linker) sẽ phân bổ từng biến trên vào đoạn bộ nhớ nào (`.text`, `.rodata`, `.data`, `.bss`, hay `Stack`) và vùng nhớ vật lý tương ứng (Flash hay SRAM)?

---

## 1.9 Tài liệu tham khảo chuyên ngành

1. STMicroelectronics, *RM0090 Reference Manual: STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 2 (System and memory overview), Chapter 3 (Embedded Flash memory).
2. STMicroelectronics, *STM32F407xx Datasheet - Production Data: Arm Cortex-M4 32-bit MCU+FPU, 512KB to 1MB Flash, 192KB RAM*, Section 3 (Functional overview) & Section 4 (Memory mapping).
3. ARM Limited, *Cortex™-M4 Technical Reference Manual (TRM)*, DDI 0439D.
4. STMicroelectronics, *PM0214 Programming Manual: STM32 Cortex®-M4 MCUs and MPUs programming manual*, Chapter 2 (Cortex-M4 processor).
5. Joseph Yiu, *The Definitive Guide to ARM® Cortex®-M3 and Cortex®-M4 Processors*, 3rd Edition, Newnes (Elsevier), 2013.

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_01 #harvard #pipeline #thumb_2 #fpu #dsp #bus_matrix #memory_map #art_accelerator #ccm_ram #bare_metal #cmsis #hal #toolchain
