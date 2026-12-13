# GIÁO TRÌNH CƠ SỞ VI ĐIỀU KHIỂN STM32F4 – BẢN HIỆU CHỈNH 1

> Bản ghép để đọc liên tục. Các file chương riêng vẫn là nguồn chỉnh sửa chính thức. Hình ảnh và tài liệu tham chiếu giữ đường dẫn tương đối trong thư mục `assets/`.



---

<!-- Nguồn: 00_Phan_Mo_Dau.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> **Chương 00: Lời nói đầu & Khung đề cương** | [🏠 Mục lục Giáo trình](README.md) | [Chương 1: Kiến trúc lõi ARM Cortex-M4 và Bus Matrix →](Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md)

---


## Phạm vi chính thức của học phần và cấu trúc 10 chương

Tài liệu này phục vụ học phần nền tảng lập trình vi điều khiển STM32F4, tập trung vào kiến trúc, lập trình C/Bare-metal, clock, GPIO, SysTick, ngắt ngoài, Timer, Output Compare, PWM, Input Capture và kỹ thuật Debugger. **Chương 10 là chương tích hợp kiến thức và Debugger**, không phải chương ADC/DAC.

Các nội dung lập trình ghép nối ngoại vi chuyên sâu như UART/USART, ADC/DAC, DMA, I²C, SPI, 1-Wire, truy cập Flash và các module LCD chuyên dụng được chuyển sang học phần Ghép nối ngoại vi. Có thể nhắc tên các khối này khi mô tả kiến trúc hệ thống, nhưng không đặt thành chuẩn đầu ra, bài thực hành bắt buộc hoặc bài đánh giá của học phần hiện tại.

| Chương | Nội dung | Buổi |
|---|---|---:|
| 1–2 | Kiến trúc Cortex-M4/STM32F4; Clock Tree và khởi động | 1 |
| 3 | C cho lập trình Bare-metal | 2–3 |
| 4 | GPIO và điều khiển cơ bản | 4–6 |
| 5 | SysTick và định thời phần mềm | 7 |
| 6 | NVIC và EXTI | 8 |
| 7 | Timer cơ bản/đa năng và External Counter | 9–10 |
| 8 | Output Compare và PWM | 11–12 |
| 9 | Input Capture và đo tín hiệu | 13 |
| 10 | Tích hợp hệ thống và Debugger | 14 |

Kế hoạch trên gồm 14 buổi, mỗi buổi 3 giờ (42 giờ đồng hồ = 56 tiết 45 phút). Nếu đề cương học phần chính thức đang quy định 60 tiết, cần cơ quan/bộ môn có thẩm quyền thống nhất lại số tiết hoặc thời lượng buổi trước khi phát hành; không tự quy đổi 14 × 3 giờ thành 60 tiết.


# LỜI NÓI ĐẦU VÀ KHUNG ĐỀ CƯƠNG CHI TIẾT
## GIÁO TRÌNH: LẬP TRÌNH VI ĐIỀU KHIỂN VÀ GHÉP NỐI NGOẠI VI
### NỀN TẢNG ARM CORTEX-M4 — HỌ VI ĐIỀU KHIỂN STM32F407VET6


<div align="center">

**TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT – ĐẠI HỌC ĐÀ NẴNG**  
**KHOA ĐIỆN – ĐIỆN TỬ**  
*Bộ môn Kỹ thuật Điện tử & Kỹ thuật Máy tính*

---

### **TÀI LIỆU PHỤC VỤ GIẢNG DẠY VÀ THỰC HÀNH CHUYÊN NGÀNH**

# LẬP TRÌNH VI ĐIỀU KHIỂN VÀ GHÉP NỐI NGOẠI VI
## VI ĐIỀU KHIỂN 32-BIT ARM CORTEX-M4 (STM32F407VET6)

**Giảng viên biên soạn: PHAN NGỌC KỲ**

![Ảnh bìa giáo trình](assets/ch00/fig_001.jpg)

**LƯU HÀNH NỘI BỘ — UTE-2026**

</div>

---

> [!NOTE]
> **Tóm tắt nội dung chương:**
> Giới thiệu mục đích biên soạn, lộ trình đào tạo 3 giai đoạn (Cơ sở vi điều khiển – Thực hành kiểm chứng – Ghép nối ngoại vi) và triết lý sư phạm đi từ phần cứng lên phần mềm (**Bare-metal / CMSIS-Core & CMSIS-Device → HAL / STM32CubeMX** kết hợp **Debugger**); chuẩn đầu ra học phần theo định hướng CDIO kèm ma trận liên kết CLO; đặc tả kỹ thuật phần cứng toàn diện của **Kit học tập STM32F407VET6 (F4VE, LQFP100)** (bảng chân Onboard, bảng xung đột chân, cây xung nhịp chuẩn `HSE 8 MHz / SYSCLK 168 MHz`, phân vùng Flash 512 KB); và khung học liệu tổng thể gồm **16 chương** (01 chương mở đầu `Chương 00`, 10 chương nền tảng `Chương 01`–`Chương 10` và 05 chương ghép nối ngoại vi dự kiến `Chương 11`–`Chương 15`; phần sau thuộc học phần tiếp nối, không nằm trong phạm vi đánh giá của học phần nền tảng này) cùng khung phân bổ 14 buổi học cơ sở, 4 phụ lục (`A–D`) và danh mục bài Lab tiêu chuẩn.

---

## 1. LỜI NÓI ĐẦU

Trong kỷ nguyên của cuộc Cách mạng Công nghiệp lần thứ tư, các hệ thống nhúng (Embedded Systems), thiết bị biên thông minh (Edge Devices) và Internet vạn vật (IoT) đã trở thành trụ cột công nghệ then chốt trong mọi lĩnh vực đời sống, từ tự động hóa công nghiệp, điện tử y sinh, robot tự hành đến các hệ thống điện tử trên ô tô hiện đại. Đứng trước sự phát triển vượt bậc đó, kiến trúc vi điều khiển 8-bit và 16-bit truyền thống dần bộc lộ những giới hạn nghiêm ngặt về băng thông xử lý, dung lượng bộ nhớ cũng như độ chính xác tính toán thời gian thực. 

Sự ra đời của dòng lõi xử lý 32-bit **ARM® Cortex®-M**, đặc biệt là dòng vi kiến trúc hiệu năng cao **Cortex-M4** tích hợp phần cứng tính toán số thực (FPU - Floating Point Unit) và tập lệnh xử lý tín hiệu số (DSP - Digital Signal Processing), đã thiết lập một tiêu chuẩn công nghiệp mới. Trong số các nhà sản xuất bán dẫn thương mại hóa nền tảng này, tập đoàn **STMicroelectronics** với họ vi điều khiển **STM32F4**, tiêu biểu là dòng chip **STM32F407VET6**, đã chiếm lĩnh vị trí hàng đầu nhờ sự cân bằng xuất sắc giữa sức mạnh tính toán (xung nhịp 168 MHz, 210 DMIPS), tập ngoại vi phong phú và hệ sinh thái công cụ hỗ trợ hoàn thiện.

Tại Khoa Điện – Điện tử, Trường Đại học Sư phạm Kỹ thuật – Đại học Đà Nẵng, bộ giáo trình này phục vụ lộ trình đào tạo vi điều khiển gồm **3 giai đoạn liên kết**:
- **Giai đoạn 1 – Cơ sở vi điều khiển STM32F4 (`Chương 01` – `Chương 10`, 14 buổi lên lớp):** Xây dựng năng lực nền tảng về kiến trúc phần cứng Cortex-M4, ngôn ngữ C thao tác thanh ghi (`Chương 03`), GPIO, SysTick, NVIC/EXTI, Timer/Counter, PWM, Input Capture và Output Compare kết hợp kiểm chứng bằng **Debugger**.
- **Giai đoạn 2 – Thực hành vi điều khiển STM32F407 (Hệ thống Lab tương ứng):** Triển khai trên kit thực tế, nạp chương trình, sử dụng Debugger, đo kiểm bằng Oscilloscope / Logic Analyzer, phát hiện và phân tích lỗi.
- **Giai đoạn 3 – Ghép nối ngoại vi và Ứng dụng hệ thống nhúng (dự kiến `Chương 11` – `Chương 15` cùng các phụ lục chuyên đề):** Mở rộng sang ADC/DAC, UART/USART, Flash nội vi, I2C, SPI, 1-Wire và ghép nối GPIO cơ bản. Trong giai đoạn này, **DMA không được bố trí thành một chương độc lập** mà được tích hợp trực tiếp vào từng bài ghép nối phù hợp (ADC thu thập chuỗi mẫu liên tục, UART truyền nhận kèm ngắt `IDLE`, truyền dữ liệu khối ở I²C/SPI) theo đúng **trình tự 6 bước**: *(1) Nguyên lý ngoại vi → (2) Thanh ghi & thông số → (3) Polling → (4) Ngắt → (5) Tích hợp DMA khi bài toán cần → (6) So sánh ưu, nhược điểm từng phương pháp*. Tài liệu tra cứu chuyên sâu về kiến trúc DMA được bố trí tại **Phụ lục D**.

Giáo trình được biên soạn theo ba nguyên tắc cốt lõi:

1. **Chuẩn hóa kiến thức học thuật theo tài liệu gốc của hãng sản xuất:** Toàn bộ cấu trúc thanh ghi, cơ chế truy xuất bộ nhớ, chu trình xung nhịp và hoạt động của từng khối ngoại vi đều được đối chiếu trực tiếp với **STMicroelectronics RM0090 Rev 21** (*Reference Manual STM32F405/407/415/417*), **ST PM0214** (*STM32 Cortex-M4 MCUs and MPUs Programming Manual*), **ARM DUI 0553A** (*Cortex-M4 Devices Generic User Guide*) và thư viện **STM32CubeF4 HAL** (phiên bản v1.27+ / v1.28).
2. **Triết lý sư phạm đi từ phần cứng lên phần mềm (Bare-Metal → CMSIS → HAL) và lấy Debugger làm công cụ giảng dạy cốt lõi:** Thay vì gọi hàm thư viện một cách máy móc, sinh viên tiếp cận từng ngoại vi theo đúng ba cấp độ:
   - *Cấp độ 1 – Bare-metal (truy cập thanh ghi trực tiếp):* Hiểu sơ đồ khối, địa chỉ thanh ghi, ý nghĩa từng bit và tác động trực tiếp lên phần cứng.
   - *Cấp độ 2 – CMSIS:* Cần phân biệt rõ Bare-metal và CMSIS không phải hai tầng phần cứng tách biệt, và CMSIS không phải thư viện điều khiển ngoại vi ngang hàng với HAL. **CMSIS-Core** (`core_cm4.h`) chuẩn hóa truy cập thanh ghi lõi Cortex-M4 (SysTick, NVIC, SCB), còn **CMSIS-Device** (`stm32f407xx.h`) chuẩn hóa tên cấu trúc và mặt nạ bit thanh ghi ngoại vi (khi dùng CMSIS-Device, người học vẫn đang lập trình trực tiếp trên thanh ghi).
   - *Cấp độ 3 – HAL (Hardware Abstraction Layer) & STM32CubeMX:* Dùng cấu trúc khởi tạo và API chuẩn để phát triển hệ thống có cấu trúc, đồng thời truy ngược được từng thao tác HAL xuống thanh ghi và kiểm chứng trực tiếp bằng **Debugger**.
3. **Thống nhất tuyệt đối giữa Lý thuyết và Thực hành trên Kit phần cứng chuẩn:** Giáo trình và toàn bộ hệ thống bài thực hành (Lab) được quy chuẩn hóa trên **Kit phát triển STM32F407VET6 (F4VE Black Board, gói LQFP100, 82 chân I/O khả dụng)**. Các ví dụ nền tảng ưu tiên tối đa tài nguyên có sẵn trên bo mạch (đèn LED1 `D1 – PA6`, LED2 `D3 – PA7`, các nút nhấn `WK_UP – PA0`, `K0 – PE4`, `K1 – PE3`, thạch anh ngoài `HSE 8 MHz`), giúp sinh viên kiểm chứng kết quả ngay trên kit và Debugger trước khi mở rộng ghép nối ngoại vi ngoài.

Tác giả xin chân thành cảm ơn các đồng nghiệp tại Khoa Điện – Điện tử, Trường Đại học Sư phạm Kỹ thuật – Đại học Đà Nẵng đã đóng góp nhiều ý kiến chuyên môn quý báu trong quá trình xây dựng đề cương và thử nghiệm bài giảng. Rất mong nhận được sự góp ý của quý thầy cô và các thế hệ sinh viên để giáo trình ngày càng hoàn thiện hơn trong các lần tái bản tiếp theo.

---

## 2. MỤC TIÊU VÀ CHUẨN ĐẦU RA HỌC PHẦN (COURSE LEARNING OUTCOMES - CLO)

Theo chuẩn kiểm định chất lượng giáo dục đại học và khung định hướng tiếp cận CDIO, sau khi hoàn thành học phần này, người học đạt được các chuẩn đầu ra cụ thể sau:

| Mã Chuẩn Đầu Ra | Nội dung Chuẩn Đầu Ra (Sau khi hoàn tất môn học, người học có khả năng:) | Thang đo Bloom |
|:---:|---|:---:|
| **CLO 1** | **Hiểu và giải thích được bản chất vi kiến trúc lõi ARM Cortex-M4**: Trình bày được kiến trúc Harvard, pipeline 3 giai đoạn, cấu trúc Bus Matrix đa tầng, bản đồ bộ nhớ 4GB, cơ chế phân bổ vùng nhớ linker script, và cơ chế bảo vệ truy xuất bộ nhớ. | Mức 2, 3 (Hiểu, Áp dụng) |
| **CLO 2** | **Thiết lập hệ thống xung nhịp và lập trình Bare-metal/CMSIS**: Tính toán và cấu hình cây xung nhịp (Clock Tree) với bộ nhân tần PLL từ thạch anh ngoài HSE 8 MHz đạt 168 MHz; vận dụng thành thạo con trỏ cấu trúc CMSIS-Device, dịch bit, mặt nạ bit và từ khóa `volatile` để thao tác trực tiếp thanh ghi vi điều khiển. | Mức 3, 4 (Áp dụng, Phân tích) |
| **CLO 3** | **Phân tích và lập trình các ngoại vi cơ sở**: Cấu hình và điều khiển khối vào/ra GPIO (Push-Pull, Open-Drain, BSRR nguyên tử), bộ định thời hệ thống SysTick (delay chính xác, Soft Timer không chặn), bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI; phân tích được thứ tự ưu tiên ngắt và xử lý chống rung phím. | Mức 4 (Phân tích, Thiết kế) |
| **CLO 4** | **Thiết kế và cấu hình các khối định thời và xử lý xung**: Thiết kế hệ thống tạo cơ sở thời gian định kỳ (Timer cơ bản TIM6/TIM7), đếm sự kiện ngoài (TIM2..5), điều chế độ rộng xung (PWM Mode 1/2 trên TIM3), Output Compare và đo tham số thời gian/tần số tín hiệu xung (Input Capture đo chu kỳ, tần số và độ rộng xung). | Mức 4, 5 (Phân tích, Đánh giá) |
| **CLO 5** | **Kiểm thử, gỡ lỗi và tích hợp hệ thống STM32F4**: Sử dụng Debugger và công cụ đo để kiểm tra trạng thái lõi/ngoại vi; phân tích nguyên nhân lỗi, hiệu chỉnh chương trình; tích hợp GPIO, EXTI/NVIC, Timer và PWM theo mô hình trạng thái, bảo đảm chương trình chính không chặn và phối hợp ISR đúng nguyên tắc. | Mức 5 (Thiết kế, Tích hợp) |

### 2.1 Ma trận liên kết Chuẩn đầu ra (CLO) – Chương – Hình thức đánh giá

| Mã CLO | Chương lý thuyết đóng góp | Giai đoạn đào tạo | Minh chứng và hình thức đánh giá |
|:---:|:---:|:---|:---|
| **CLO 1** | Chương 01, 02 | Giai đoạn 1 (Cơ sở) | Bài tập phân tích kiến trúc, Memory Map, bài kiểm tra lý thuyết |
| **CLO 2** | Chương 02, 03 | Giai đoạn 1 (Cơ sở) | Bài tập tính PLL, bài tập thao tác bit và ánh xạ thanh ghi CMSIS |
| **CLO 3** | Chương 04, 05, 06 | Giai đoạn 1 & 2 | Bài khảo sát Debugger (`Q4.1–Q6.5`), Lab 04A/B, Lab 05A/B, Lab 06A |
| **CLO 4** | Chương 07, 08, 09 | Giai đoạn 1 & 2 | Bài tập tính PSC/ARR/CCR, đo dạng sóng PWM/IC, Lab 07A/B, Lab 08A, Lab 09A |
| **CLO 5** | Chương 10 | Giai đoạn 1 (Tích hợp & Debugger) | Bài thực hành tổng hợp Chương 10, bộ bài cài lỗi DBG-01–DBG-08 và báo cáo Debugger |

---

## 3. ĐẶC TẢ PHẦN CỨNG CHUẨN — KIT HỌC TẬP STM32F407VET6

Để đảm bảo tính nhất quán cao nhất từ bài giảng lý thuyết đến từng bước thực hành Lab, giáo trình quy chuẩn toàn bộ ví dụ trên vi điều khiển **STM32F407VET6** đóng gói dạng chân **LQFP100**.

### 3.1 Thông số kỹ thuật cốt lõi của vi điều khiển
- **Lõi xử lý:** ARM® 32-bit Cortex®-M4 với FPU (Đơn vị số thực dấu phẩy động độ chính xác đơn) và tập lệnh DSP.
- **Tần số hoạt động cực đại:** 168 MHz (đạt hiệu năng 210 DMIPS / 1.25 DMIPS/MHz).
- **Bộ nhớ Flash nội vi:** 512 Kbytes tổ chức thành 8 sector (Sector 0–3: 16 KB, Sector 4: 64 KB, Sector 5–7: 128 KB).
- **Bộ nhớ SRAM nội vi:** Tổng cộng 192 Kbytes (bao gồm 112 KB SRAM1, 16 KB SRAM2 và 64 KB CCM Data RAM kết nối trực tiếp với CPU qua D-bus).
- **Số chân I/O khả dụng:** Gói LQFP100 cung cấp **82 chân GPIO khả dụng** (trên tổng tối đa 140 chân I/O ở gói LQFP176 của họ STM32F407).
- **Điện áp hoạt động:** `1,8 V` – `3,6 V` (bo mạch học tập tích hợp IC hạ áp nguồn `5 V` → `3,3 V`).
- **Khả năng chịu áp 5 V (5V-Tolerant):** Hầu hết các chân I/O số đạt chuẩn FT (*Five-volt tolerant*), an toàn khi nhận tín hiệu logic `5 V` ở chế độ Digital (không áp dụng cho chế độ Analog).

---

### 3.2 Bảng phân bổ chân linh kiện có sẵn trên bo mạch (Onboard Peripherals)

Tất cả các bài ví dụ cơ bản và bài Lab ban đầu **bắt buộc phải sử dụng tối đa các chân có sẵn trên bo mạch** dưới đây:

| Linh kiện Onboard | Chân MCU | Sơ đồ nguyên lý & Mức tích cực | Chức năng quy chuẩn trong Giáo trình & Lab |
|---|:---:|---|---|
| **LED1 (D1)** | **`PA6`** | Nối Anode lên `3,3 V` qua trở `1 kΩ`, Cathode vào `PA6`.<br>**Mức tích cực: LOW (Mức 0: Sáng, Mức 1: Tắt)** | Đèn báo trạng thái GPIO, chớp tắt nhịp hệ thống, kênh phát xung OC Toggle và PWM 1 (`TIM3_CH1`, `AF2`). |
| **LED2 (D3)** | **`PA7`** | Nối Anode lên `3,3 V` qua trở `1 kΩ`, Cathode vào `PA7`.<br>**Mức tích cực: LOW (Mức 0: Sáng, Mức 1: Tắt)** | Đèn báo sự kiện phụ, chỉ thị cờ ngắt, kênh phát xung PWM 2 (`TIM3_CH2`). *(Ký hiệu silkscreen trên bo mạch F4VE là `D3`, còn `D2` là LED báo nguồn).* |
| **Nút nhấn WK_UP** | **`PA0`** | Chân nút bấm nối `3,3 V`, có trở kéo xuống `10 kΩ` về GND.<br>**Mức tích cực: HIGH (Nhấn: 1, Nhả: 0)** | Đọc nút bấm cơ bản, chân đánh thức (Wakeup pin), kích hoạt ngắt ngoài `EXTI0`. |
| **Nút nhấn K0** | **`PE4`** | Chân nút bấm nối GND, có trở kéo lên nội/ngoại `10 kΩ` lên `3,3 V`.<br>**Mức tích cực: LOW (Nhấn: 0, Nhả: 1)** | Phím bấm chức năng 1, kích hoạt ngắt ngoài `EXTI4`. |
| **Nút nhấn K1** | **`PE3`** | Chân nút bấm nối GND, có trở kéo lên nội/ngoại `10 kΩ` lên `3,3 V`.<br>**Mức tích cực: LOW (Nhấn: 0, Nhả: 1)** | Phím bấm chức năng 2, kích hoạt ngắt ngoài `EXTI3`. |
| **Nút nhấn RESET**| **`NRST`**| Nối vào chân NRST của MCU, kéo xuống đất khi nhấn. | Thiết lập lại toàn bộ phần cứng vi điều khiển về trạng thái khởi tạo. |
| **Thạch anh ngoài HSE**| `PH0/PH1` (`OSC_IN/OUT`) | Thạch anh kim loại có tần số cố định **8.000 MHz**. | Nguồn cấp xung gốc cho bộ Main PLL nhân tần lên 168 MHz. |
| **Thạch anh ngoài LSE**| `PC14/PC15` (`OSC32_IN/OUT`) | Thạch anh dao động tần số **32.768 kHz**. | Cấp xung nhịp cho khối đồng hồ thời gian thực RTC. |
| **Giao tiếp Debug SWD**| `PA13` (SWDIO)<br>`PA14` (SWCLK) | Kết nối ra hàng rào Header nạp ST-Link (GND, 3V3, SWDIO, SWCLK). | Nạp chương trình tốc độ cao và gỡ lỗi thời gian thực (Run, Step, Breakpoint, Live Watch). |
| **Cổng truyền thông UART1**| `PA9` (TX)<br>`PA10` (RX) | Nối ra chân cắm Header UART (kết nối Module USB-TTL). | Xuất dữ liệu `printf` lên máy tính, truyền nhận chuỗi lệnh cấu hình. |
| **Khối Tương tự ADC/DAC**| `PA1` (ADC1_IN1)<br>`PA4` (DAC_OUT1) | Chân vào/ra Analog chuyên dụng. | Lấy mẫu tín hiệu biến trở/cảm biến và phát dạng sóng điện áp tương tự. |

```
                       SƠ ĐỒ BỐ TRÍ LINH KIỆN TRÊN KIT STM32F407VET6
     ┌───────────────────────────────────────────────────────────────────┐
     │ [RESET]                           [WK_UP: PA0] (Active HIGH)     │
     │                                   [K0:    PE4] (Active LOW)      │
     │                                   [K1:    PE3] (Active LOW)      │
     │                                                                   │
     │   ┌──────────────┐         ┌────────────────────────┐             │
     │   │ Thạch anh    │         │                        │             │
     │   │ HSE: 8.0 MHz │         │     STM32F407VET6      │             │
     │   └──────────────┘         │       (LQFP100)        │             │
     │                            │                        │             │
     │                            └────────────────────────┘             │
     │                                                                   │
     │   [LED1 (D1): PA6] (Active LOW)                                   │
     │   [LED2 (D3): PA7] (Active LOW)                                   │
     │                                                                   │
     │  [Cổng nạp SWD]             [Cổng USART1: PA9/PA10]   [Nguồn 5V/3V3]│
     └───────────────────────────────────────────────────────────────────┘
```

#### Bảng kiểm tra tính tương thích và xung đột chức năng chân trên Kit F4VE

Một chân vi điều khiển có thể đảm nhiệm nhiều chức năng thay thế (*Alternate Function*), nhưng **không thể dùng đồng thời hai chức năng tại cùng một thời điểm**. Trước khi đấu nối ngoại vi ngoài, cần đối chiếu bảng sau để tránh xung đột phần cứng:

| Chân MCU | Linh kiện Onboard trên Kit F4VE | Chức năng thay thế thường dùng | Lưu ý tránh xung đột khi mở rộng |
|:---:|---|---|---|
| **`PA6`** | LED1 (`D1`, Active-Low qua `1 kΩ`) | `TIM3_CH1`, `SPI1_MISO`, `ADC1_IN6` | Dùng làm PWM hoặc Input Capture sẽ làm LED1 nhấp nháy theo tín hiệu; khi cần SPI độc lập chuyển sang `SPI2` (`PB12–PB15`). |
| **`PA7`** | LED2 (`D3`, Active-Low qua `1 kΩ`) | `TIM3_CH2`, `SPI1_MOSI`, `ADC1_IN7` | Tương tự `PA6`; tránh dùng chung `SPI1` khi đang tận dụng LED onboard hoặc đo tải nhạy dòng kéo lên. |
| **`PA9`, `PA10`** | Header Serial J6 (`USART1_TX/RX`) | `TIM1_CH2/CH3`, GPIO thường | Không cấu hình sang GPIO/Timer khi đang nối mạch USB-TTL xuất `printf()`. |
| **`PC6`, `PC7`** | Header mở rộng (chân trống trên kit) | `TIM3_CH1/CH2` (`AF2`), `TIM8_CH1/CH2` | Quy chuẩn cho **Input Capture (`PC6`)** và **Servo SG90 (`PC7`)** để tách khỏi tải LED onboard `PA6/PA7`. |
| **`PD12`** | Bus mở rộng Port D (tránh khi cắm màn hình TFT) | `TIM4_CH1` (`AF2`) | Dùng phát PWM loopback sang `PC6` trong bài tích hợp 2 Timer Chương 9 (khi không cắm TFT). |
| **`PB0`, `PB1`, `PB3–PB8`** | Flash W25Q16 (`PB0` `/CS`, `PB3–PB5`), đèn nền TFT (`PB1`), header nRF24L01 (`PB6–PB8`) | `TIM3_CH3/4`, `TIM4_CH1–3`, `SPI1` | Không xem là chân trống mặc định; kiểm tra sơ đồ bo mạch thực tế trước khi đấu nối ngoại vi ngoài. |
| **`PA13`, `PA14`** | Header nạp SWD (`SWDIO`, `SWCLK`) | GPIO thường (mặc định AF0 sau Reset) | **Tuyệt đối không** cấu hình đè sang GPIO thường để tránh mất kết nối nạp và gỡ lỗi ST-Link. |

---

### 3.3 Quy chuẩn Cây xung nhịp hệ thống (Clock Configuration Tree)

Toàn bộ các ví dụ và bài thực hành trong toàn bộ giáo trình được thiết lập **thống nhất theo một cấu hình Clock duy nhất** dựa trên thạch anh ngoài HSE 8 MHz:

```
[HSE = 8 MHz] ──> [/M = 4] ──> [VCO In = 2 MHz] ──> [*N = 168] ──> [VCO Out = 336 MHz]
                                                                        │
                   ┌────────────────────────────────────────────────────┴─── [/P = 2]
                   ▼
         [SYSCLK = 168 MHz] (Bật Enable CSS - Clock Security System)
                   │
                   ├──> AHB Prescaler /1 ──> HCLK = 168 MHz (CPU Core, Memory, DMA, GPIO)
                   │                            └──> SysTick Timer (/1) = 168 MHz
                   │
                   ├──> APB1 Prescaler /4 ──> PCLK1 = 42 MHz (Ngoại vi APB1: I2C, DAC, UART2/3)
                   │                            └──> APB1 Timers (*2)  = 84 MHz (TIM2..7, TIM12..14)
                   │
                   └──> APB2 Prescaler /2 ──> PCLK2 = 84 MHz (Ngoại vi APB2: ADC, SPI1, USART1/6)
                                                └──> APB2 Timers (*2)  = 168 MHz (TIM1, TIM8..11)
```

#### Bảng thông số tính toán thời gian chuẩn hóa áp dụng toàn giáo trình:

| Thông số / Ngoại vi | Tần số Bus | Công thức tính toán | Giá trị nạp thanh ghi chuẩn |
|---|:---:|---|---|
| **Lõi CPU (SYSCLK / HCLK)** | **168 MHz** | $T_ {\text{cycle}} = \frac{1}{168\text{ MHz}} \approx 5.952\text{ ns}$ | 1 chu kỳ lệnh xấp xỉ 5.95 ns |
| **SysTick tạo trễ $1\text{ ms}$** | **168 MHz** | $\text{LOAD} = \frac{168\text{ MHz}}{1000\text{ Hz}} - 1$ | `SysTick->LOAD = 167999UL` |
| **SysTick tạo trễ $1\ \mu\text{s}$** | **168 MHz** | $\text{LOAD} = \frac{168\text{ MHz}}{1{,}000{,}000\text{ Hz}} - 1$ | `SysTick->LOAD = 167UL` |
| **Timer APB1 (TIM2..7) chu kỳ 1s** | **84 MHz** | $f_ {\text{CNT}} = \frac{84\text{ MHz}}{8399 + 1} = 10\text{ kHz}$<br>$T = \frac{9999 + 1}{10\text{ kHz}} = 1.0\text{ s}$ | `TIMx->PSC = 8399UL`<br>`TIMx->ARR = 9999UL` |
| **Timer APB1 phát PWM 1 kHz** | **84 MHz** | $f_ {\text{CNT}} = \frac{84\text{ MHz}}{83 + 1} = 1\text{ MHz}$<br>$f_ {\text{PWM}} = \frac{1\text{ MHz}}{999 + 1} = 1\text{ kHz}$ | `TIM3->PSC = 83UL`<br>`TIM3->ARR = 999UL`<br>`Duty 50%: CCR1 = 500UL` |
| **Timer APB2 phát PWM Servo 50Hz** | **168 MHz** | $f_ {\text{CNT}} = \frac{168\text{ MHz}}{167 + 1} = 1\text{ MHz}$ ($1\ \mu\text{s}$)<br>$T = \frac{19999 + 1}{1\text{ MHz}} = 20\text{ ms}$ ($50\text{ Hz}$) | `TIM1->PSC = 167UL`<br>`TIM1->ARR = 19999UL`<br>`Góc 0° (1ms): CCR = 1000UL` |
| **USART1 Baudrate 115200 bps** | **84 MHz** | $\text{USARTDIV} = \frac{84\times 10^6}{16 \times 115200} \approx 45.5729$<br>$\text{Mantissa} = 45\ (\text{0x2D})$, $\text{Fraction} = 0.5729 \times 16 \approx 9$ | `USART1->BRR = 0x02D9UL` |

> [!WARNING] **Kiểm tra hằng số `HSE_VALUE` trong mã nguồn dự án:**
> Bộ thư viện CMSIS/HAL gốc của ST thường khai báo mặc định `#define HSE_VALUE 25000000U` (cho bo mạch có thạch anh 25 MHz). Trên Kit F4VE dùng thạch anh **8 MHz**, bắt buộc phải cấu hình `HSE_VALUE = 8000000U` trong STM32CubeMX hoặc `stm32f4xx_hal_conf.h` (và `system_stm32f4xx.c` khi chạy Bare-metal). Nếu quên đổi giá trị này, `SystemCoreClock`, SysTick `1 ms` và Baudrate UART sẽ bị tính sai hoàn toàn.

---

### 3.4 Quy hoạch bộ nhớ Flash nội vi (512 Kbytes)

Chip STM32F407VET6 được tích hợp bộ nhớ Flash dung lượng **512 Kbytes**, phân bố thành 8 sector vật lý và quy hoạch ranh giới rõ ràng trong Linker Script:

```
           BẢN ĐỒ PHÂN BỐ SECTOR FLASH TRÊN STM32F407VET6 (512 KB)
┌───────────┬────────────┬───────────────────────────┬─────────────────────────────┐
│  Sector   │ Dung lượng │ Địa chỉ bắt đầu - kết thúc│ Quy hoạch & Giới hạn Linker │
├───────────┼────────────┼───────────────────────────┼─────────────────────────────┤
│ Sector 0  │   16 KB    │ 0x0800 0000 - 0x0800 3FFF │ Vector Table & Mã khởi động │
│ Sector 1  │   16 KB    │ 0x0800 4000 - 0x0800 7FFF │ Mã chương trình (.text)     │
│ Sector 2  │   16 KB    │ 0x0800 8000 - 0x0800 BFFF │ Mã chương trình (.text)     │
│ Sector 3  │   16 KB    │ 0x0800 C000 - 0x0800 FFFF │ Mã chương trình (.text)     │
│ Sector 4  │   64 KB    │ 0x0801 0000 - 0x0801 FFFF │ Hằng số bộ nhớ (.rodata)    │
│ Sector 5  │  128 KB    │ 0x0802 0000 - 0x0803 FFFF │ Mã chương trình mở rộng     │
│ Sector 6  │  128 KB    │ 0x0804 0000 - 0x0805 FFFF │ Mã chương trình / Dự phòng  │
├═══════════╪════════════╪═══════════════════════════╪═════════════════════════════┤
│           │            │  Ranh giới Linker: 384 KB │ FLASH LENGTH = 384K         │
├═══════════╪════════════╪═══════════════════════════╪═════════════════════════════┤
│ Sector 7  │  128 KB    │ 0x0806 0000 - 0x0807 FFFF │ VÙNG DỮ LIỆU NGƯỜI DÙNG     │
│           │            │                           │ (Lưu cấu hình + Magic/CRC)  │
└───────────┴────────────┴───────────────────────────┴─────────────────────────────┘
```

> [!IMPORTANT] **Ba điều kiện an toàn bắt buộc khi dùng Sector 7 lưu dữ liệu (Chương 12 & Lab 13A):**
> 1. **Giới hạn vùng chương trình trong Linker Script:** Giảm kích thước vùng `FLASH` dùng cho mã lệnh từ `512K` xuống `384K` (`0x0800 0000` – `0x0805 FFFF`) để trình liên kết tự báo lỗi nếu firmware có nguy cơ tràn sang Sector 7.
> 2. **Kiểm tra kích thước ảnh biên dịch:** Trước khi chạy lệnh xóa/ghi Sector 7 (`0x0806 0000`), kiểm tra tệp `.map` hoặc báo cáo dung lượng build để bảo đảm tổng `.text + .rodata + .data` nằm gọn trong Sector 0–6; tuyệt đối không xóa/ghi Sector 0–4.
> 3. **Kiểm tra toàn vẹn sau mất nguồn hoặc Reset:** Cấu trúc dữ liệu lưu ở Sector 7 phải kèm mã nhận diện (`Magic Number`) và mã kiểm tra (`Checksum`/`CRC32`) để phát hiện dữ liệu ghi dở dang khi mất nguồn đột ngột và khôi phục về giá trị mặc định an toàn.

---

## 4. KHUNG ĐỀ CƯƠNG CHI TIẾT VÀ MỤC LỤC GIÁO TRÌNH

Bộ giáo trình học phần **Cơ sở Vi điều khiển STM32F4** gồm tổng cộng **11 chương**: **01 chương mở đầu (`Chương 00`)** và **10 chương nội dung chuyên môn (`Chương 01` đến `Chương 10`)**, kèm **02 Phụ lục tra cứu (`Phụ lục B` và `Phụ lục C`)** và hệ thống bài thực hành **Lab (`Lab 00` đến `Lab 09A` + bài tập tổng hợp Chương 10)** (giữ nguyên **Chương 03** ôn tập C nhúng; các chuyên đề ghép nối ngoại vi như ADC/DAC, UART, Flash, I2C, SPI, 1-Wire và DMA được tách riêng sang học phần *Ghép nối ngoại vi và Ứng dụng hệ thống nhúng*):

### 4.1 Danh mục các Chương Lý thuyết và Phụ lục

| Thứ tự | Tên Chương | Phân giai đoạn | Nội dung tóm tắt & Khối kiến thức cốt lõi | Liên kết tệp tin |
|:---:|---|:---:|---|:---:|
| **Chương 00** | **Lời nói đầu và Khung đề cương chi tiết** | Mở đầu | Mục tiêu, chuẩn đầu ra CDIO, ma trận CLO, đặc tả Kit F4VE, Cây xung nhịp 168 MHz, quy hoạch Flash và lịch trình 14 buổi. | [Chương 00](00_Phan_Mo_Dau.md) |
| **Chương 01** | **Kiến trúc lõi ARM Cortex-M4 và Bus Matrix** | Giai đoạn 1 | Kiến trúc Harvard cải tiến, Pipeline 3 giai đoạn, Thumb-2, FPU, DSP; Multi-layer AHB Bus Matrix, Memory Map 4 GB, CCM RAM; phân tầng Bare-metal, CMSIS-Core/Device, HAL. | [Chương 01](Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md) |
| **Chương 02** | **Quản lý xung nhịp hệ thống (Clock Tree) và Khởi động** | Giai đoạn 1 | Clock Gating; nguồn xung HSI, HSE, LSI, LSE; Main PLL; phân phối HCLK, PCLK1, PCLK2 và nhân đôi xung Timer; khởi động MCU (BOOT0/BOOT1, MSP, Reset Vector). | [Chương 02](Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md) |
| **Chương 03** | **Cơ sở ngôn ngữ C trong lập trình Bare-Metal** | Giai đoạn 1 | Ôn tập C nhúng: `<stdint.h>`, bản chất `volatile`, con trỏ, ánh xạ cấu trúc thanh ghi CMSIS-Device, kiểm tra căn chỉnh `offsetof`, kỹ thuật mặt nạ bit SET/CLEAR/TOGGLE. | [Chương 03](Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md) |
| **Chương 04** | **Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản** | Giai đoạn 1 | Sơ đồ khối 4 phần tử chân I/O (RM0090 Fig. 25); Push-Pull, Open-Drain, Floating, Pull-up/Pull-down, chống dội phím; 10 thanh ghi GPIO và cơ chế ghi nguyên tử `BSRR`; Bare-metal, CMSIS, HAL và `HAL_StatusTypeDef`; bài khảo sát Debugger `Q4.1–Q4.5`. | [Chương 04](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md) |
| **Chương 05** | **Bộ định thời System Tick Timer (SysTick)** | Giai đoạn 1 | Kiến trúc 5 khối bộ đếm lùi 24-bit trong lõi Cortex-M4; 4 thanh ghi SysTick; Polling, Exception #15, HAL time-base (`HAL_Delay`, `HAL_GetTick`); Soft Timer *(bắt buộc)* và Cooperative Scheduler *(mở rộng)*; bài khảo sát `Q5.1–Q5.4`. | [Chương 05](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md) |
| **Chương 06** | **Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI** | Giai đoạn 1 | Từ một nguồn ngắt đến phân cấp ưu tiên (Preemption/Sub-priority, PRIGROUP) và lồng ngắt NVIC; sơ đồ 6 khối EXTI (RM0090 Fig. 41), ánh xạ SYSCFG, cơ chế W1C của `EXTI->PR`; xử lý nút nhấn PA0, PE3, PE4 và bài khảo sát `Q6.1–Q6.5`. | [Chương 06](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md) |
| **Chương 07** | **Bộ định thời Timers cơ bản và đa năng** | Giai đoạn 1 | Khối Time-Base (`TIMCLK`, `PSC`, `CNT`, `ARR`, `UEV`, `UIF`, `ARPE`); Timer cơ bản (`TIM6/TIM7`) và đa năng (`TIM2–TIM5`); ví dụ xương sống `TIM3` tạo mốc `1 ms`, ngắt định kỳ và đếm sự kiện ngoài. | [Chương 07](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md) |
| **Chương 08** | **Output Compare và Điều chế độ rộng xung (PWM)** | Giai đoạn 1 | Nhánh đầu ra CCU: `Compare Match`, 8 chế độ `OCxM` (gồm **OC Toggle** Duty `50%` và đa tần số), **PWM Mode 1/2**, cực tính `CCxP`, phân biệt `Active`/`HIGH`/`LED ON time`, `One-Pulse Mode` & `Center-aligned` *(mở rộng)*; Fade LED, PWM nhiều kênh, Servo SG90. | [Chương 08](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md) |
| **Chương 09** | **Input Capture và Đo lường Tín hiệu** | Giai đoạn 1 | Nhánh đầu vào CCU: 4 tầng `ICxF`, `CCxP/CCxNP`, `ICxPSC`, chốt `CCRx` (`CCxIF`/`CCxOF`); đo chu kỳ, tần số, độ rộng xung, Duty Cycle; xử lý tràn (`ARR=65 535` vs tùy chỉnh), sai số đo; **PWM Input Mode** *(mở rộng)*; bài tích hợp `TIM4` phát PWM → `TIM3` đo lại. | [Chương 09](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md) |
| **Chương 10** | **Tích hợp Kiến thức và Kỹ thuật Debugger trong Lập trình STM32F4** | Tổng hợp | Hai trục song song: (1) thiết kế ứng dụng tích hợp đa ngoại vi (FSM, GPIO, EXTI/NVIC, Timer, PWM không chặn); (2) kỹ thuật Debugger 3 cấp độ (SWD, Breakpoint, Watch, SFRs, Memory, Call Stack), quy trình gỡ lỗi 6 bước, bộ 8 bài cài lỗi `DBG-01–DBG-08` và mẫu báo cáo. | [Chương 10](Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md) |
| **Phụ lục B & C** | **Ngân hàng đáp án & Sổ tay gỡ rối** | Toàn khóa | Đáp án chi tiết các câu hỏi/bài tập và sổ tay tra cứu xử lý lỗi phần cứng/phần mềm STM32F4. | [Phụ lục B](Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md) / [Phụ lục C](Phu_Luc_C_So_Tay_Tra_Cuu_Loi_Va_Go_Roi_Phan_Cung_STM32F4.md) |

---

### 4.2 Danh mục các Bài Thực hành Lab Tương ứng (Thư mục `03_Thuc_Hanh_Lab/`)

Mỗi bài Lab được thiết kế với đầy đủ: Mục tiêu, Thiết bị & Kết nối phần cứng Kit VET6, Cơ sở thanh ghi RM0090, Phần thực hành Bare-metal, Phần thực hành HAL/CubeMX, Đo kiểm thực nghiệm và Thang điểm Rubric:

| Mã Bài Lab | Tên Bài Thực hành | Mục tiêu kỹ thuật & Ngoại vi kiểm chứng | Liên kết tệp tin |
|:---:|---|---|:---:|
| **Lab 00** | **Cài đặt môi trường phát triển và Làm quen Kit F4VE** | Cài đặt Keil MDK, STM32CubeIDE, cấu hình driver ST-Link V2, nạp thử chương trình đầu tiên và kiểm tra các chân Onboard. | [Lab 00](../Thuc_Hanh/Lab_00_Cai_Dat_Moi_Truong_Va_Lam_Quen_Kit_F4VE.md) |
| **Lab 04A** | **Điều khiển nhấp nháy LED Bare-metal và HAL** | So sánh trực quan giữa Bare-metal thanh ghi và hàm thư viện HAL (`HAL_GPIO_TogglePin`) qua cấu hình STM32CubeMX. | [Lab 04A](../Thuc_Hanh/Lab_04A_Dieu_Khien_Nhap_Nhay_LED_PA6_Bare_Metal_Va_HAL.md) |
| **Lab 04B** | **Đọc nút nhấn PA0 và điều khiển LED PA6** | Đọc trạng thái nút nhấn WK_UP (PA0), xử lý chống rung phần mềm, điều khiển chuyển đổi trạng thái LED. | [Lab 04B](../Thuc_Hanh/Lab_04B_Doc_Nut_Nhan_PA0_Va_Dieu_Khien_LED_PA6.md) |
| **Lab 05A** | **Delay chính xác dùng SysTick Bare-metal và HAL** | Xây dựng hàm delay chính xác miligiây và microgiây dùng bộ đếm lùi SysTick không chặn, kiểm chứng bằng máy hiện sóng. | [Lab 05A](../Thuc_Hanh/Lab_05A_Delay_Chinh_Xac_Dung_SysTick_Bare_Metal_Va_HAL.md) |
| **Lab 05B** | **Non-blocking Soft Timer và Đa nhiệm** | Lập trình bộ quản lý tác vụ Soft Timer, vận hành đồng thời 3 tác vụ nhấp nháy đèn LED và quét nút bấm độc lập không dùng trễ chặn. | [Lab 05B](../Thuc_Hanh/Lab_05B_Non_Blocking_Soft_Timer_Va_Da_Nhiem.md) |
| **Lab 06A** | **Ngắt ngoài EXTI và NVIC Bare-metal và HAL** | Cấu hình ngắt ngoài trên chân PA0 (WK_UP) và PE4 (K0), thiết lập mức ưu tiên lồng ngắt, đo thời gian đáp ứng ngắt (Latency). | [Lab 06A](../Thuc_Hanh/Lab_06A_Ngat_Ngoai_EXTI_Va_NVIC_Bare_Metal_Va_HAL.md) |
| **Lab 07A** | **Định thời Timer tạo ngắt chu kỳ 1s** | Cấu hình bộ định thời TIM6 (APB1 - 84 MHz) tạo sự kiện ngắt tràn chu kỳ đúng 1.0 giây điều khiển nhấp nháy LED Onboard. | [Lab 07A](../Thuc_Hanh/Lab_07A_Dinh_Thoi_Timer_Tao_Ngat_Chu_Ky_1s_Bare_Metal_Va_HAL.md) |
| **Lab 07B** | **Đếm sự kiện ngoài Counter Event dùng Timer** | Cấu hình TIM2 chế độ External Clock Mode 1 đếm xung nút bấm hoặc cảm biến, hiển thị mã nhị phân trên LED. | [Lab 07B](../Thuc_Hanh/Lab_07B_Dem_Su_Kien_Ngoai_Counter_Event_Dung_Timer.md) |
| **Lab 08A** | **Phát xung PWM điều khiển LED và Servo SG90** | Tạo xung PWM trên PA6 (`TIM3_CH1`) thay đổi độ sáng LED và tạo xung $50\text{ Hz}$ trên chân mở rộng điều khiển Servo SG90 quay góc $0^\circ - 180^\circ$. | [Lab 08A](../Thuc_Hanh/Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md) |
| **Lab 09A** | **Input Capture đo tần số, độ rộng xung và bài tích hợp 2 Timer** | Dùng `TIM3_CH1` (`PC6`) chế độ Input Capture đo tần số và Duty tín hiệu loopback từ `TIM4_CH1` (`PD12`) *(không bao gồm cảm biến HC-SR04 thuộc học phần Ghép nối ngoại vi)*. | [Lab 09A](../Thuc_Hanh/Lab_09A_Input_Capture_Do_Tan_So_Va_Do_Rong_Xung.md) |
| **TH 10** | **Tích hợp hệ thống & Phân tích lỗi Debugger (`DBG-01–DBG-08`)** | Triển khai ứng dụng FSM điều khiển LED PWM (`K0/K1/TIM6/TIM3`) và lập báo cáo phân tích lỗi Debugger theo mẫu 7 mục (Mục 10.7). | [Chương 10](Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md) |

---

## 5. HƯỚNG DẪN PHƯƠNG PHÁP GIẢNG DẠY VÀ HỌC TẬP

### 5.1 Dành cho Giảng viên: Phân bổ thời lượng thống nhất và Tổ chức buổi học

Bộ giáo trình hỗ trợ đồng thời hai phương án giảng dạy tùy theo chương trình đào tạo của từng khóa:

- **Phương án 1 – Học phần Cơ sở vi điều khiển STM32F4 (14 buổi × 3 giờ trên lớp = 42 giờ đồng hồ = 56 tiết 45 phút; khối lượng tự học bố trí riêng theo đề cương chính thức. Nếu chương trình quy định 60 tiết, phải điều chỉnh lịch hoặc thời lượng theo phê duyệt, không tự cộng thêm một buổi ngoài kế hoạch 14 buổi):** Tập trung vào **Chương 01 đến Chương 10** theo kế hoạch 14 buổi; Chương 10 là tích hợp và Debugger. Các chuyên đề ghép nối ngoại vi thuộc học phần tiếp nối, dự kiến đánh số `Chương 11`–`Chương 15`.

| Buổi | Chương / Nội dung trọng tâm | Kiến thức bắt buộc | Nội dung mở rộng / Tự học | Lab & Kiểm chứng Debugger |
|:---:|---|---|---|---|
| **01** | **Chương 1 + Chương 2** | Cortex-M4, Bus Matrix, Memory Map; Clock Gating, HSI/HSE, PLL, SYSCLK/HCLK/PCLK và TIMCLK | Toolchain, Linker Script; CSS và Boot Sequence | Lab 00; khảo sát `RCC->CR`, `PLLCFGR`, `CFGR` và Memory Map |
| **02** | Chương 3 (Phần 1) | C cơ bản, kiểu dữ liệu, biểu diễn số, toán tử, cấu trúc điều khiển, hàm và mảng | Kiểu số nguyên kích thước cố định, Little-Endian | Lab 03A – phần C và kiểm thử chương trình |
| **03** | Chương 3 (Phần 2) | Con trỏ, địa chỉ, `volatile`, bit mask, ánh xạ `struct`, CMSIS-Device | `offsetof`, căn chỉnh và kiểm tra layout | Lab 03A – mô hình thanh ghi và liên hệ GPIOA |
| **04** | Chương 4 (Phần 1) | Kiến trúc GPIO, `MODER/OTYPER/OSPEEDR/PUPDR`, clock enable | Điện áp logic, giới hạn dòng, an toàn tải | Lab 04A – LED Bare-metal/CMSIS |
| **05** | Chương 4 (Phần 2) | `IDR/ODR/BSRR`, Pull-up/Pull-down, active-high/active-low | Đọc sơ đồ mạch và xác minh pin map | Lab 04B – nút nhấn và LED |
| **06** | Chương 4 (Phần 3) | FSM, tổ chức mã mô-đun, đối chiếu CMSIS và HAL | Thiết kế bài toán điều khiển nhiều trạng thái | Hoàn thiện Lab 04B; kiểm tra bằng Debugger |
| **07** | Chương 5 | SysTick `CTRL/LOAD/VAL`, Polling/Interrupt, HAL Time-Base, `HAL_GetTick()` và tác vụ không chặn | Soft Timer và Cooperative Scheduler | Lab 05A, Lab 05B |
| **08** | Chương 6 | NVIC, vector table, priority, EXTI, SYSCFG, ISR và xử lý sự kiện | Tail-Chaining, Late Arrival, debounce ổn định | Lab 06A; quan sát pending/active/enable trên Debugger |
| **09** | Chương 7 (Phần 1) | Timer Time-Base, `TIMCLK`, `PSC`, `CNT`, `ARR`, `UEV/UIF/UIE` | Timer 16-bit/32-bit và thiết kế ngược | Bài tính `PSC/ARR`; kiểm tra `CNT`, `PSC`, `ARR` |
| **10** | Chương 7 (Phần 2) | Polling/Interrupt, CMSIS/HAL, External Counter và lọc đầu vào | Giới hạn bộ lọc số và khác biệt Counter/Input Capture | Lab 07A, Lab 07B |
| **11** | Chương 8 (Phần 1) | Output Compare, Compare Match, các chế độ `OCxM`, OC Toggle | One-Pulse Mode ở mức đọc thêm | Bài thực hành OC; quan sát `CCRx`, `SR` |
| **12** | Chương 8 (Phần 2) | PWM Mode 1/2, `PSC/ARR/CCR`, cực tính, Preload, Fade LED, nhiều kênh và Servo | Center-aligned, RGB/động cơ/buzzer là mở rộng | Lab 08A; đo PWM bằng Oscilloscope/Logic Analyzer |
| **13** | Chương 9 | Input Capture, `ICxF`, `CCxP`, `ICxPSC`, `CCRx`, đo T/f/duty, xử lý tràn và `CCxOF` | PWM Input Mode là mở rộng | Lab 09A – đo tín hiệu; bài tích hợp TIM phát PWM → TIM capture |
| **14** | **Chương 10 – Tích hợp & Debugger** | Ứng dụng FSM tích hợp GPIO/EXTI/NVIC/Timer/PWM; Breakpoint, Watch, SFRs, Memory, Call Stack và quy trình gỡ lỗi | Phân tích lỗi phối hợp hệ thống; khác biệt Debug/Release | Bộ bài cài lỗi `DBG-01–DBG-08`, báo cáo Debugger và đánh giá thực hành |

- **Phương án 2 – Học phần Ghép nối ngoại vi và Ứng dụng hệ thống nhúng (Giai đoạn 3):** Triển khai các chuyên đề dự kiến `Chương 11` đến `Chương 15` (ADC/DAC tích hợp DMA, UART/USART tích hợp DMA + IDLE, Flash nội vi, I2C, SPI, 1-Wire) cùng `Phụ lục A`, `Phụ lục D (DMA)` và `Lab 10A`–`Lab 16A`. Mỗi ngoại vi trong giai đoạn này tuân thủ trình tự 6 bước *(Nguyên lý → Thanh ghi → Polling → Ngắt → Tích hợp DMA khi cần → So sánh ưu, nhược điểm)*, kế thừa trực tiếp năng lực thao tác thanh ghi và Debugger đã hình thành ở Giai đoạn 1.

- **Khung tham khảo tổ chức một buổi học 3 giờ trên lớp:**
  1. *Ôn kiến thức và đặt vấn đề (15 phút):* Kết nối bài trước, nêu rõ bài toán phần cứng.
  2. *Giảng giải cấu trúc phần cứng và nguyên lý (60 phút):* Phân tích sơ đồ khối RM0090, đường đi tín hiệu và trạng thái thanh ghi.
  3. *Phân tích thanh ghi và mã nguồn Bare-metal / CMSIS (45 phút):* Giải thích từng mặt nạ bit, không cung cấp mã sẵn để chạy thụ động.
  4. *Triển khai và đối chiếu thư viện HAL (30 phút):* Cấu hình STM32CubeMX và truy ngược các lệnh HAL về thanh ghi tương ứng.
  5. *Debugger và phân tích kết quả (30 phút):* Dự đoán giá trị thanh ghi trước khi chạy, đặt Breakpoint, kiểm chứng trên Watch/SFRs và phân tích nguyên nhân khi sai khác.

### 5.2 Dành cho Sinh viên
1. **Chuẩn bị trước bài học:** Đọc kỹ mục *Mục tiêu học tập* và *Cơ sở thanh ghi* trong từng chương lý thuyết trước khi đến lớp; đối chiếu các địa chỉ thanh ghi với tài liệu RM0090.
2. **Kỷ luật thực hành:**
   - Tuyệt đối tuân thủ sơ đồ chân của **Kit STM32F407VET6** đã quy chuẩn trong giáo trình.
   - Khi nối linh kiện mở rộng bên ngoài (màn hình, cảm biến), phải **ngắt nguồn điện của kit trước khi cắm dây**. Kiểm tra kỹ chân cấp nguồn $3.3\text{V}$, $5\text{V}$ và $\text{GND}$ trước khi cấp điện trở lại để tránh gây chập cháy chip vi điều khiển.
   - Tập thói quen sử dụng công cụ gỡ lỗi (Debug, Live Watch) và đo kiểm thực tế (Oscilloscope / Logic Analyzer) để đo dạng sóng thay vì chỉ phán đoán cảm tính.

---

## 6. DANH MỤC THUẬT NGỮ VÀ TỪ VIẾT TẮT

| Thuật ngữ | Tiếng Anh đầy đủ | Ý nghĩa kỹ thuật |
|---|---|---|
| **AHB** | Advanced High-performance Bus | Trục bus hệ thống tốc độ cao kết nối CPU, Flash, SRAM và DMA (HCLK). |
| **APB** | Advanced Peripheral Bus | Trục bus ngoại vi tốc độ thấp (APB1 - 42 MHz) và tốc độ cao (APB2 - 84 MHz). |
| **Bare-metal**| Bare-metal Programming | Phương pháp lập trình trực tiếp trên thanh ghi phần cứng không qua thư viện trừu tượng. |
| **BSRR** | Bit Set/Reset Register | Thanh ghi đặt/xóa bit ngõ ra GPIO bằng một lệnh ghi đơn nguyên tử (không cần đọc–sửa–ghi). |
| **CMSIS** | Cortex Microcontroller Software Interface Standard | Chuẩn giao tiếp phần mềm cho vi điều khiển Cortex do ARM ban hành (gồm CMSIS-Core và CMSIS-Device). |
| **CSS** | Clock Security System | Hệ thống giám sát an toàn xung nhịp, tự động chuyển về HSI khi HSE bị lỗi. |
| **DMA** | Direct Memory Access | Bộ truy xuất bộ nhớ trực tiếp, truyền dữ liệu ngoại vi - bộ nhớ không qua CPU. |
| **EXTI** | Extended Interrupt and Event Controller | Bộ điều khiển ngắt và sự kiện ngoại vi mở rộng. |
| **FPU** | Floating Point Unit | Đơn vị tính toán số thực dấu phẩy động phần cứng trên lõi Cortex-M4. |
| **HAL** | Hardware Abstraction Layer | Lớp thư viện trừu tượng hóa phần cứng do STMicroelectronics cung cấp. |
| **HSE / HSI**| High-Speed External / Internal | Nguồn xung nhịp tốc độ cao thạch anh ngoài (8 MHz) / mạch dao động RC nội (16 MHz). |
| **NVIC** | Nested Vectored Interrupt Controller | Bộ điều khiển ngắt lồng nhau tích hợp sâu bên trong lõi ARM Cortex-M. |
| **PLL** | Phase-Locked Loop | Mạch khóa pha phần cứng nhân tần số xung nhịp lên tần số cao (168 MHz). |
| **PWM** | Pulse Width Modulation | Phương pháp điều chế độ rộng xung để điều khiển công suất tải hoặc cơ cấu chấp hành. |
| **RM0090** | Reference Manual 0090 | Tài liệu tra cứu thanh ghi kỹ thuật chính thức của dòng STM32F405/407/415/417. |
| **SysTick** | System Tick Timer | Bộ định thời hệ thống 24-bit đếm lùi tích hợp trong lõi phục vụ RTOS và hàm delay. |

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_00 #de_cuong #kit_vet6 #pinout #clock_tree #rm0090


---

<!-- Nguồn: Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [Chương 00: Lời nói đầu & Khung đề cương](00_Phan_Mo_Dau.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 02: Quản lý xung nhịp hệ thống Clock Tree và Khởi động →](Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md)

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
- **Lệnh nhân–tích lũy (Multiply-Accumulate):** Các lệnh như `MLA`, `SMLAL` và nhóm lệnh DSP chuyên dụng hỗ trợ thực hiện phép nhân–tích lũy hiệu quả. Độ trễ và thông lượng thực tế phụ thuộc loại lệnh, toán hạng, truy cập bộ nhớ, pipeline và trạng thái bus; không nên khái quát mọi phép MAC đều hoàn tất trong đúng một chu kỳ. Đây là phép toán hạt nhân của mọi bộ lọc số FIR, IIR, biến đổi Fourier nhanh (FFT) và điều khiển vector không gian (FOC) cho động cơ BLDC.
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
- **Truy cập song song không xung đột:** Nếu hai Master khác nhau truy xuất vào hai Slave khác nhau, ma trận bus cho phép cả hai giao dịch diễn ra **có thể chồng lấp/diễn ra đồng thời nếu các đường bus và Slave không tranh chấp**. Ví dụ: Trong khi CPU đang nạp lệnh từ bộ nhớ Flash thông qua bus I-Code, thì bộ điều khiển DMA1 hoàn toàn có thể tự động đọc dữ liệu từ thanh ghi UART rồi ghi thẳng vào mảng nhớ trên SRAM1 mà không làm chậm CPU dù chỉ một chu kỳ máy.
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

- **Ưu thế vượt trội:** Thông thường, khi CPU truy xuất vào SRAM1/2, tín hiệu phải đi qua Bus Matrix và chịu sự phân xử trọng tài nếu có tranh chấp với DMA. Ngược lại, khối CCM RAM được STMicroelectronics nối dây phần cứng trực tiếp vào bus dữ liệu **D-Bus** của lõi Cortex-M4 mà **hoàn toàn không đi qua Bus Matrix**. Nhờ đường kết nối riêng biệt này, CPU có thể đọc và ghi vào CCM RAM với đường truy cập có độ trễ thấp và không phải đi qua Bus Matrix; không nên diễn đạt thành “độ trễ tuyệt đối bằng 0” cho mọi tình huống vì còn phụ thuộc loại truy cập và đặc tính triển khai. Đây là nơi lý tưởng nhất để bố trí ngăn xếp Stack, các biến tính toán của giải thuật lọc số FFT, hoặc các biến trạng thái trong bộ điều khiển PID thời gian thực.
- **Hạn chế phần cứng cốt lõi:** Vì CCM RAM không kết nối vào Bus Matrix, **bộ điều khiển DMA1 và DMA2 hoàn toàn không có đường truyền vật lý tới vùng nhớ này**. 

> [!CAUTION] **Lỗi nghiêm trọng khi sử dụng DMA với CCM RAM:**
> Nếu một bộ điều khiển DMA được cấu hình truy cập vùng CCM RAM (`0x10000000`), giao dịch không được hỗ trợ vì DMA1/DMA2 không truy cập được vùng nhớ này; biểu hiện lỗi cụ thể phụ thuộc cấu hình và cách phát hiện lỗi của hệ thống. Ví dụ DMA trong đoạn này chỉ nhằm minh họa giới hạn kiến trúc bus, không phải nội dung lập trình DMA của học phần. Khi sử dụng DMA, bắt buộc phải đặt bộ đệm trong vùng SRAM1 (`0x20000000`) hoặc SRAM2 (`0x2001C000`)!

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

### 1.4.7 Từ Memory Map đến thao tác thanh ghi ngoại vi

Memory-Mapped I/O là cầu nối trực tiếp giữa kiến trúc bộ nhớ và lập trình thanh ghi. Mỗi ngoại vi có một vùng địa chỉ cơ sở (*base address*); từng thanh ghi nằm tại độ lệch (*offset*) xác định trong tài liệu tham chiếu. Địa chỉ thanh ghi được tính theo:

\[
A_{register}=A_{base}+Offset
\]

Ví dụ, với GPIOA trên STM32F407, địa chỉ cơ sở là `0x40020000`; thanh ghi `GPIOA_MODER` có offset `0x00`, `GPIOA_IDR` có offset `0x10`, `GPIOA_ODR` có offset `0x14`. Vì vậy, `GPIOA_ODR` ở địa chỉ `0x40020014`. Các địa chỉ này phải được đối chiếu với RM0090 và header CMSIS-Device đúng dòng chip trước khi sử dụng.

```c
#define GPIOA_ODR_ADDR  (0x40020014UL)
#define GPIOA_ODR_REG   (*(volatile uint32_t *)GPIOA_ODR_ADDR)
```

`volatile` ở đây yêu cầu trình biên dịch thực hiện các lần đọc/ghi bộ nhớ theo ngữ nghĩa cần thiết đối với thanh ghi; nó không tự bảo đảm thao tác đọc–sửa–ghi là nguyên tử và cũng không thay thế việc kiểm tra quyền truy cập, clock ngoại vi hay cấu hình chân GPIO.

**Bài tập chuyển tiếp:** Từ bảng thanh ghi GPIO trong RM0090, hãy tính địa chỉ `GPIOA_BSRR` (offset `0x18`), giải thích vì sao thao tác ghi `BSRR` thường phù hợp hơn thao tác `ODR ^= mask` khi cần set/reset một chân độc lập.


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


---

<!-- Nguồn: Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 01: Kiến trúc lõi ARM Cortex-M4 và Bus Matrix](Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 03: Cơ sở ngôn ngữ C trong lập trình Bare-Metal →](Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md)

---

# Chương 2: Quản lý xung nhịp hệ thống (Clock Tree) và Khởi động


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Chương này trình bày nguyên lý quản lý và phân phối xung nhịp hệ thống (RCC) cùng quá trình khởi động (Boot) trên vi điều khiển **STM32F407VET6**: cơ chế khóa cổng xung nhịp Clock Gating và công suất tiêu thụ động CMOS; đặc tính 4 nguồn xung nhịp gốc (HSI, HSE, LSI, LSE); phân tích sơ đồ khối Main PLL theo tài liệu RM0090 để thiết lập cấu hình chuẩn (`SYSCLK = 168 MHz`, `HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `PCLK2 = 84 MHz`, `PLL48CK = 48 MHz` từ `HSE = 8 MHz` với `M = 4, N = 168, P = 2, Q = 7`); hệ thống giám sát an toàn xung nhịp CSS; cây phân phối xung nhịp Clock Tree và quy tắc xung nhịp Timer trên APB1/APB2; hệ thống thanh ghi khối RCC; quá trình khởi động phần cứng và mã startup; cấu hình xung nhịp 168 MHz bằng CMSIS thanh ghi và thư viện HAL; cùng kịch bản khảo sát và kiểm chứng thanh ghi xung nhịp trực tiếp trên Debugger.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, sinh viên có khả năng:
> 1. Giải thích được thành phần công suất tiêu thụ động của mạch số CMOS và vai trò thực chất của cơ chế khóa cổng xung nhịp Clock Gating.
> 2. So sánh được đặc tính kỹ thuật, điều kiện sử dụng và phạm vi ứng dụng của bốn nguồn xung nhịp gốc (HSI, HSE, LSI, LSE) trên STM32F407.
> 3. Phân rã và phân tích được sơ đồ khối bộ nhân tần Main PLL theo RM0090; tính toán chính xác các hệ số `M, N, P, Q` để đạt `SYSCLK = 168 MHz` và `PLL48CK = 48 MHz`.
> 4. Giải thích được luồng phân phối xung nhịp trên Clock Tree (`SYSCLK`, `HCLK`, `PCLK1`, `PCLK2`) và quy tắc nhân đôi xung nhịp cho các bộ định thời Timer trên bus APB1, APB2.
> 5. Trình bày được cơ chế phát hiện lỗi và phản ứng phần cứng của hệ thống giám sát xung nhịp CSS (Clock Security System), bao gồm chuyển về HSI, báo NMI và kết nối ngõ Break của TIM1/TIM8.
> 6. Tra cứu và xác định được vai trò, ý nghĩa bit của các thanh ghi khối RCC (`RCC_CR`, `RCC_PLLCFGR`, `RCC_CFGR`, `RCC_CIR`, `RCC_AHB1ENR`, `RCC_APB1ENR`, `RCC_APB2ENR`, `RCC_CSR`).
> 7. Phân biệt được giai đoạn phần cứng và giai đoạn phần mềm trong tiến trình khởi động (Boot Sequence), bao gồm 3 chế độ Boot (`BOOT0`/`BOOT1`), ánh xạ bộ nhớ, nạp MSP/PC, `Reset_Handler`, `SystemInit()` và `SystemClock_Config()`.
> 8. Triển khai được trình tự cấu hình xung nhịp 168 MHz (kèm cấu hình nguồn PWR và Flash Latency) bằng cả phương pháp truy cập thanh ghi CMSIS và thư viện HAL; khảo sát, kiểm chứng trực tiếp trạng thái thanh ghi trên Debugger.

> [!NOTE] **Thông số và cơ sở kỹ thuật thống nhất trong chương**
> - **Vi điều khiển:** STM32F407VET6 (thuộc phân họ STM32F405/407 trong tài liệu **RM0090** — cần đối chiếu đúng mục dành cho STM32F405/407, không lấy nhầm thông số của STM32F42x/43x).
> - **Cấu hình xung nhịp chuẩn trên kit thực hành:** `HSE = 8 MHz` *(cần xác nhận đúng thạch anh thực tế trên phiên bản bo mạch đang dùng)*; `M = 4, N = 168, P = 2, Q = 7`; `SYSCLK = 168 MHz`; `HCLK = 168 MHz`; `PCLK1 = 42 MHz`; `PCLK2 = 84 MHz`; `PLL48CK = 48 MHz`.
> - **Kiến thức cần có:** Chương 1 (Kiến trúc lõi Cortex-M4, Bus Matrix AHB/APB, bản đồ bộ nhớ 4 GB và vùng Boot alias) và kiến thức điện tử số cơ bản.

---

## 2.1 Tổng quan hệ thống RCC và cơ chế Clock Gating

Trong kiến trúc vi điều khiển 8-bit cổ điển, toàn bộ hệ thống phần cứng thường vận hành chung trên một nguồn xung nhịp duy nhất từ thạch anh; ngay khi cấp nguồn, xung nhịp lập tức đi vào tất cả các module cùng lúc. Cách tiếp cận này tuy đơn giản nhưng bộc lộ nhược điểm lớn trên các dòng vi điều khiển 32-bit hiệu năng cao nhiều ngoại vi: gây tiêu hao **công suất động** rất lớn và làm chip nóng lên nhanh chóng.

Trong mạch tích hợp số công nghệ CMOS (như STM32F407), phần lớn công suất tiêu thụ động phát sinh tại thời điểm các nút mạch **chuyển đổi trạng thái logic** (từ mức 0 lên mức 1 hoặc ngược lại) dưới tác động của sườn xung nhịp. Công suất tiêu thụ động được biểu diễn gần đúng theo biểu thức:

$$
P_{\text{dynamic}} = \alpha \cdot C \cdot V_{DD}^2 \cdot f
$$

Trong đó:
- `α` (0 ≤ α ≤ 1): Hệ số hoạt động chuyển mạch (Switching Activity Factor), biểu thị tỷ lệ các nút logic thực sự đổi trạng thái trên mỗi chu kỳ xung (không phải mọi cổng logic đều chuyển mạch ở mọi sườn clock).
- `C`: Điện dung tải tương đương của các cổng bán dẫn.
- `V_DD`: Điện áp nguồn cấp của vi điều khiển (thường là 3.3 V trên kit học tập).
- `f`: Tần số xung nhịp kích hoạt mạch logic.

Nếu một khối ngoại vi (như GPIO, USART, Timer hay ADC) liên tục nhận xung nhịp mà chương trình không sử dụng tới, các mạch logic đồng bộ bên trong vẫn tiếp tục chuyển mạch ngầm (α > 0) và gây tiêu hao năng lượng vô ích. Để giải quyết bài toán này, STM32F407 trang bị khối **RCC (Reset and Clock Control)** quản lý phân phối xung nhịp toàn chip kết hợp cơ chế **Khóa cổng xung nhịp (Clock Gating)** giúp chặn xung nhịp vào các ngoại vi chưa dùng.

> [!NOTE] **Lưu ý về bản chất vật lý:**
> Clock Gating làm giảm **công suất tiêu thụ động** nhờ ngăn chuyển mạch bên trong ngoại vi, **không triệt tiêu dòng điện rò tĩnh** của transistor bán dẫn. Dòng rò tĩnh vẫn tồn tại chừng nào miền nguồn của ngoại vi còn được cấp điện.

### 2.1.1 Phân tích cơ chế Clock Gating từ sơ đồ RM0090

Trên sơ đồ gốc **Figure 21 – Clock tree** của tài liệu **RM0090 Rev 21 (trang 218)**, ở ngõ ra mỗi miền bus đều đặt một cổng cho phép xung nhịp mang nhãn **`Clock enable`** hoặc **`Peripheral clock enable`** (Hình 2.1a):

<div align="center">

![Vùng Clock Enable trích từ Figure 21 RM0090](assets/ch02_v2/fig_02_1a_clock_gating.png)

*Hình 2.1a – Các cổng cho phép xung nhịp (Clock enable / Peripheral clock enable) phỏng theo sơ đồ gốc RM0090 Rev 21 (Figure 21 – Clock tree, trang 218).*

</div>

Để làm rõ bản chất hoạt động từ sơ đồ gốc Hình 2.1a, ta tách riêng một nhánh cấp xung ngoại vi và chia thành **4 khối chức năng** đánh số 1–4 trên Hình 2.1b:

<div align="center">

![Sơ đồ khối phân rã cơ chế Clock Gating](assets/ch02_v2/fig_02_1_clock_gating.png)

*Hình 2.1b – Sơ đồ khối chia nhỏ 4 khối chức năng của cơ chế khóa cổng xung nhịp (Clock Gating).*

</div>

#### Nguyên lý từng khối (đối chiếu Hình 2.1a và 2.1b)

- **Khối 1 – Nguồn xung nhịp bus:** Nhận xung từ các bộ chia của RCC và đưa ra trục xung đồng bộ của miền bus tương ứng (`HCLK` cho AHB1/2/3, `PCLK1` cho APB1, `PCLK2` cho APB2).
- **Khối 2 – Thanh ghi điều khiển Clock Enable:** Các thanh ghi `RCC_AHB1ENR`, `RCC_APB1ENR`, `RCC_APB2ENR` lưu bit cho phép (`EN`) riêng cho từng ngoại vi (ví dụ `GPIOAEN` trên AHB1, `TIM2EN` trên APB1, `USART1EN` trên APB2). Sau Reset, mặc định các bit này bằng **0** để tắt xung nhịp ngoại vi.
- **Khối 3 – Mạch cho phép xung nhịp (Clock Gate):** Nhận hai đầu vào là xung bus (Khối 1) và bit `EN` (Khối 2). Khi `EN = 0`, xung nhịp bị chặn; khi `EN = 1`, xung nhịp được dẫn sang ngoại vi. *(Lưu ý: ký hiệu cổng AND trên hình RM0090 mang tính mô hình khái niệm; trong vi mạch thực tế, ST sử dụng phần tử khóa xung tích hợp ICG có chốt đồng bộ để tránh phát sinh xung gai glitch khi bật/tắt.)*
- **Khối 4 – Khối ngoại vi:** Sử dụng xung nhịp sau Khối 3 để vận hành giao diện thanh ghi và mạch logic chức năng bên trong (GPIO, Timer, USART,...).

#### Mối liên hệ giữa các khối và nguyên lý hoạt động tổng thể

Bốn khối phối hợp theo một luồng phụ thuộc chặt chẽ: **Khối 1** luôn sẵn sàng xung nhịp trên trục bus, nhưng **Khối 4** vẫn ngừng hoạt động cho tới khi phần mềm ghi `1` vào bit tương ứng ở **Khối 2** để mở **Khối 3**. Quay lại sơ đồ gốc Hình 2.1a, cơ chế này được nhân bản cho từng nhóm ngoại vi (`HCLK`, `APBx peripheral clocks`, `APBx timer clocks`, `Ethernet PTP`...), cho phép hệ thống chỉ cấp xung đúng cho những ngoại vi đang tham gia ứng dụng.

### 2.1.2 Vận dụng bật xung nhịp ngoại vi và lưu ý kỹ thuật

Ví dụ, để cấu hình chân `PA6` của `GPIOA` (thuộc bus AHB1) làm ngõ ra số, chương trình phải bật bit `GPIOAEN` trong `RCC_AHB1ENR` trước khi ghi `GPIOA->MODER`:

```c
/* Bước 1: Mở Clock Gate cho ngoại vi GPIOA trên bus AHB1 */
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
(void)RCC->AHB1ENR; /* Đọc lại thanh ghi để đồng bộ trễ bus trước khi truy cập GPIOA */

/* Bước 2: Cấu hình chân PA6 làm ngõ ra (MODER6 = 01) */
GPIOA->MODER &= ~(3U << (2U * 6U));
GPIOA->MODER |=  (1U << (2U * 6U));
```

> [!IMPORTANT] **Hai lưu ý lập trình bắt buộc với Clock Gating:**
> 1. **Luôn bật clock trước khi cấu hình ngoại vi:** Khi clock ngoại vi chưa được bật, hành vi đọc/ghi thanh ghi phụ thuộc vào cấu trúc cầu nối bus và từng ngoại vi (thao tác ghi có thể không có hiệu lực hoặc sinh trạng thái sai lệch) chứ không mặc định luôn gây ngoại lệ `BusFault` trong mọi trường hợp.
> 2. **Trễ đồng bộ bus (RCC Delay):** Lệnh ghi vào thanh ghi RCC cần một khoảng trễ ngắn trên đường ống bus để xung nhịp tới được ngoại vi; lệnh đọc giả `(void)RCC->AHB1ENR;` đảm bảo bước bật clock đã hoàn tất trước lệnh ghi cấu hình ngoại vi kế tiếp.

---

## 2.2 Các nguồn xung nhịp gốc (Clock Sources)

### 2.2.1 Giới thiệu chung

Khối RCC của STM32F407 quản lý bốn nguồn dao động gốc độc lập, phân chia theo hai tiêu chí: **vị trí mạch dao động** (Nội tích hợp trong chip / Ngoại gắn ngoài bo mạch) và **dải tần số làm việc** (Tốc độ cao / Tốc độ thấp):
- **HSI** (*High-Speed Internal*): Bộ dao động RC nội tốc độ cao.
- **HSE** (*High-Speed External*): Bộ dao động thạch anh hoặc xung nhịp ngoài tốc độ cao.
- **LSI** (*Low-Speed Internal*): Bộ dao động RC nội tốc độ thấp.
- **LSE** (*Low-Speed External*): Bộ dao động thạch anh ngoài tốc độ thấp.

### 2.2.2 Phân tích sơ đồ các nguồn xung nhịp

Bốn nguồn dao động gốc của STM32F407 nằm ở phía bên trái sơ đồ gốc **Figure 21 – Clock tree** (Hình 2.2a), trong đó sơ đồ đấu nối phần cứng của hai chế độ nguồn ngoài `HSE` / `LSE` (External clock và Crystal/ceramic resonators) được quy định cụ thể tại **Figure 22** của tài liệu RM0090 (Hình 2.2b):

<div align="center">

![Vùng 4 nguồn xung nhịp gốc trích từ Figure 21 RM0090](assets/ch02_v2/fig_02_2a_clock_sources.png)

*Hình 2.2a – Vị trí bốn nguồn xung nhịp gốc (LSI, LSE, HSI, HSE) phỏng theo sơ đồ gốc RM0090 Rev 21 (Figure 21, trang 218). Lưu ý: khối trên cùng trong bản in RM0090 Rev 21 có lỗi in nhỏ ghi "LSE RC 32 kHz" nhưng nhánh ngõ ra là tín hiệu `LSI` cấp cho `IWDGCLK` và `RTCSEL`.*

</div>

<div align="center">

![Cấu hình phần cứng HSE/LSE từ Figure 22 RM0090](assets/ch02_v2/fig_02_2b_hse_lse_sources.png)

*Hình 2.2b – Sơ đồ cấu hình phần cứng hai chế độ nguồn ngoài HSE/LSE (External clock/Bypass và Crystal/ceramic resonators với tụ tải C_L1, C_L2) trích từ RM0090 Rev 21 (Figure 22, trang 220).*

</div>

Từ hai sơ đồ gốc của RM0090 (Hình 2.2a và 2.2b), ta đơn giản hóa thành **4 khối dao động độc lập** chia theo hai miền tốc độ trên Hình 2.2c để phân tích nguyên lý từng khối:

<div align="center">

![Sơ đồ khối bốn nguồn xung nhịp gốc STM32F407VET6](assets/ch02_v2/fig_02_2_clock_sources.png)

*Hình 2.2c – Sơ đồ khối chia nhỏ bốn nguồn xung nhịp gốc (Khối 1–4) trên STM32F407VET6.*

</div>

Đối chiếu trực tiếp theo số thứ tự Khối 1–4 trên Hình 2.2c:

##### Khối 1 – Bộ dao động nội tốc độ cao HSI
- **Chức năng:** Cung cấp nguồn xung nhịp tốc độ cao độc lập với linh kiện bên ngoài.
- **Cấu tạo & Nguyên lý:** Mạch dao động RC tích hợp trực tiếp trên đế bán dẫn của chip, tần số danh định **16 MHz**. Theo tài liệu RM0090, HSI được hiệu chuẩn tại nhà máy với độ chính xác khoảng 1% ở nhiệt độ môi trường 25 °C, nhưng tần số thực tế vẫn biến thiên theo nhiệt độ và điện áp nguồn `V_DD`.
- **Đầu ra & Thanh ghi:** Cấp xung mặc định cho `SYSCLK` ngay sau khi Reset, có thể làm đầu vào cho Main PLL hoặc nguồn dự phòng khi CSS kích hoạt. Điều khiển bởi bit `HSION` và theo dõi trạng thái qua cờ `HSIRDY` trong `RCC_CR`.

##### Khối 2 – Bộ dao động ngoại tốc độ cao HSE
- **Chức năng:** Cung cấp nguồn xung nhịp tốc độ cao có độ ổn định tốt làm tham chiếu cho hệ thống và Main PLL.
- **Cấu tạo & Nguyên lý:** Làm việc với thạch anh ngoài nối vào hai chân `PH0` (`OSC_IN`) và `PH1` (`OSC_OUT`) ở chế độ dao động thạch anh (dải hỗ trợ 4 MHz – 26 MHz trên STM32F407), hoặc nhận trực tiếp tín hiệu xung vuông ngoài qua chân `OSC_IN` ở chế độ Bypass (`HSEBYP = 1`). Trên đa số kit học tập STM32F407VET6 (F4VE), bo mạch gắn sẵn thạch anh **8 MHz**. Độ chính xác và độ trôi tần số thực tế phụ thuộc vào chất lượng linh kiện thạch anh, tụ tải, thiết kế mạch in và nhiệt độ môi trường.
- **Đầu ra & Thanh ghi:** Cấp tín hiệu cho bộ chọn `SYSCLK`, đầu vào `Main PLL` và bộ giám sát `CSS`. Điều khiển qua bit `HSEON`, `HSEBYP` và theo dõi qua `HSERDY` trong `RCC_CR`.

##### Khối 3 – Bộ dao động nội tốc độ thấp LSI
- **Chức năng:** Tạo xung nhịp tần số thấp tiêu thụ năng lượng nhỏ, hoạt động độc lập với nguồn xung chính.
- **Cấu tạo & Nguyên lý:** Mạch dao động RC nội có tần số danh định khoảng **32 kHz**. Do đặc tính mạch RC nội không hiệu chuẩn chính xác cao, tần số LSI có sai lệch đáng kể (dải rộng theo nhiệt độ và điện áp, cần tra Datasheet STM32F407xx để biết giới hạn min/max).
- **Đầu ra & Thanh ghi:** Cấp xung cho bộ định thời giám sát độc lập **IWDG (Independent Watchdog)** và có thể chọn làm nguồn cho **RTC** trong các cấu hình không đòi hỏi độ chính xác lịch cao. Điều khiển bởi `LSION` và theo dõi qua `LSIRDY` trong `RCC_CSR`.

##### Khối 4 – Bộ dao động ngoại tốc độ thấp LSE
- **Chức năng:** Cung cấp cơ sở thời gian có độ chính xác cao và công suất tiêu thụ rất thấp cho đồng hồ thời gian thực.
- **Cấu tạo & Nguyên lý:** Sử dụng thạch anh ngoài **32.768 kHz** gắn vào hai chân `PC14` (`OSC32_IN`) và `PC15` (`OSC32_OUT`). Giá trị tần số này được chọn vì là lũy thừa bậc 15 của 2:

$$
32\,768\text{ Hz} = 2^{15}\text{ Hz}
$$

Nhờ đó, chỉ cần đi qua 15 tầng chia đôi nhị phân, mạch phần cứng tạo ra đúng xung nhịp 1 Hz (chu kỳ đúng 1 giây) để đếm giờ, phút, giây và lịch trên khối RTC.
- **Đầu ra & Thanh ghi:** Cấp xung chính xác cho khối RTC (và có thể xuất ra chân `MCO1`). Điều khiển qua `LSEON`, `LSERDY` trong thanh ghi `RCC_BDCR` (thuộc miền Backup Domain).

#### Mối liên hệ và hoạt động tổng thể của hệ thống nguồn xung

Bốn nguồn dao động này chia thành hai miền độc lập. Nhóm tốc độ cao (**HSI / HSE**) phục vụ lõi CPU, hệ thống bus và ngoại vi thông qua bộ chọn `SYSCLK` và khối nhân tần `Main PLL` (phân tích chi tiết tại mục 2.3 và 2.4). Nhóm tốc độ thấp (**LSI / LSE**) phục vụ các chức năng giám sát an toàn (`IWDG`) và duy trì thời gian thực (`RTC`), vẫn có thể vận hành khi hệ thống chính đang ở chế độ tiết kiệm năng lượng.

### 2.2.3 Bảng so sánh các nguồn xung nhịp gốc

| Nguồn | Tần số danh định | Loại dao động | Đặc điểm kỹ thuật | Ứng dụng điển hình |
| :---: | :---: | :---: | :--- | :--- |
| **HSI** | 16 MHz | RC nội | Không cần linh kiện ngoài; hiệu chuẩn nhà máy khoảng 1% ở 25 °C, nhưng vẫn thay đổi theo nhiệt độ và điện áp | Xung nhịp mặc định sau Reset; nguồn dự phòng khi bật CSS |
| **HSE** | Theo thạch anh/nguồn ngoài (ví dụ: 8 MHz trên kit F4VE) | Thạch anh ngoài hoặc xung clock ngoài (Bypass) | Độ ổn định và độ chính xác phụ thuộc linh kiện thạch anh và mạch thiết kế, thường tốt hơn HSI | Nguồn tham chiếu cho Main PLL; hệ thống có truyền thông (UART, CAN, USB) |
| **LSI** | Khoảng 32 kHz | RC nội công suất thấp | Sai số lớn hơn nhiều so với LSE do phụ thuộc nhiệt độ và điện áp | Bộ giám sát IWDG; nguồn RTC dự phòng |
| **LSE** | 32.768 kHz | Thạch anh ngoài | Độ ổn định cao, dễ chia nhị phân xuống 1 Hz, tiêu thụ năng lượng rất thấp | Đồng hồ và lịch thời gian thực RTC |

### 2.2.4 Lựa chọn nguồn xung nhịp trong hệ thống

Việc chọn nguồn xung nhịp phụ thuộc trực tiếp vào yêu cầu kỹ thuật của bài toán:
- Chọn **HSI** khi cần khởi động đơn giản, tối giản linh kiện ngoài và ứng dụng không yêu cầu độ chính xác thời gian khắt khe.
- Chọn **HSE** khi hệ thống cần tần số ổn định cao cho Main PLL, đo đạc thời gian chính xác hoặc vận hành các giao tiếp nối tiếp tốc độ cao (USART, CAN, USB).
- Chọn **LSI** cho các khối yêu cầu nguồn độc lập, tiết kiệm năng lượng như IWDG.
- Chọn **LSE** cho ứng dụng RTC cần duy trì đồng hồ chính xác lâu dài.

> [!NOTE] **Quy ước phần cứng của giáo trình:**
> Trong toàn bộ ví dụ cấu hình hệ thống 168 MHz của giáo trình này, ta thống nhất sử dụng nguồn **HSE = 8 MHz** (phù hợp với thạch anh gắn sẵn trên kit STM32F407VET6 phổ biến). Nếu bo mạch thực tế sử dụng thạch anh có tần số khác (ví dụ 12 MHz hoặc 25 MHz), ta bắt buộc phải tính lại bộ hệ số PLL và khai báo lại macro `HSE_VALUE` tương ứng trong dự án.

---

## 2.3 Bộ nhân tần Main PLL và hệ thống giám sát CSS

### 2.3.1 Vai trò của Main PLL

Thạch anh ngoài HSE trên bo mạch học tập có tần số 8 MHz, trong khi vi điều khiển STM32F407 hỗ trợ tần số hệ thống lên tới 168 MHz. Việc dùng trực tiếp thạch anh tần số quá cao ở bên ngoài bo mạch gây khó khăn trong thiết kế mạch in và phát sinh nhiễu điện từ (EMI).

Để tạo ra xung nhịp tần số cao từ nguồn tham chiếu tần số thấp, STM32F407 tích hợp bộ vòng khóa pha **Main PLL (Phase-Locked Loop)**. Main PLL đảm nhiệm hai vai trò song song:
1. Tạo ngõ ra chính **`PLLCLK`** dùng làm nguồn cho xung nhịp hệ thống `SYSCLK` (đạt tới 168 MHz).
2. Tạo ngõ ra phụ **`PLL48CK`** cung cấp miền xung nhịp 48 MHz cho các ngoại vi chuyên dụng như **USB OTG FS**, bộ sinh số ngẫu nhiên **RNG** và giao diện thẻ nhớ **SDIO** *(cần lưu ý giới hạn tần số cụ thể của từng ngoại vi theo RM0090 và Datasheet)*.

### 2.3.2 Phân tích sơ đồ khối Main PLL

Trên sơ đồ gốc **Figure 21 – Clock tree** của RM0090 (trang 218), vùng cấu trúc phần cứng của khối **Main PLL** bao gồm bộ chọn nguồn đầu vào, bộ tiền chia `/M`, lõi `VCO` kết hợp bộ nhân `×N`, và các bộ chia ngõ ra `/P`, `/Q` (Hình 2.3a):

<div align="center">

![Vùng Main PLL trích từ Figure 21 RM0090](assets/ch02_v2/fig_02_3a_main_pll.png)

*Hình 2.3a – Cấu trúc phần cứng khối Main PLL (`/M`, `VCO`, `×N`, `/P`, `/Q`, `PLL48CK`) phỏng theo sơ đồ gốc RM0090 Rev 21 (Figure 21, trang 218).*

</div>

Từ sơ đồ gốc Hình 2.3a, ta chia nhỏ và gán thông số chuẩn của giáo trình (`HSE = 8 MHz`; `M = 4, N = 168, P = 2, Q = 7`) thành **5 khối chức năng** đánh số 1–5 trên Hình 2.3b:

<div align="center">

![Sơ đồ khối Main PLL trên STM32F407 theo RM0090](assets/ch02_v2/fig_02_3_main_pll.png)

*Hình 2.3b – Sơ đồ khối chia nhỏ 5 khối chức năng của Main PLL trên STM32F407 (HSE = 8 MHz; M = 4, N = 168, P = 2, Q = 7).*

</div>

Bám sát đúng cấu trúc trên Hình 2.3a và số thứ tự Khối 1–5 trên Hình 2.3b, ta phân tích nguyên lý từng khối:

##### Khối 1 – Bộ chọn nguồn đầu vào PLL (PLL Source Mux)
- **Chức năng:** Lựa chọn một trong hai nguồn dao động tốc độ cao làm xung nhịp tham chiếu đầu vào cho Main PLL.
- **Đầu vào / Đầu ra:** Nhận hai nguồn `HSI` (16 MHz) và `HSE` (8 MHz); đưa ra một tín hiệu đầu vào `f_PLL_IN` duy nhất.
- **Thanh ghi điều khiển:** Bit `PLLSRC` (bit 22) trong thanh ghi `RCC_PLLCFGR`:
  - `PLLSRC = 0`: Chọn `HSI`.
  - `PLLSRC = 1`: Chọn `HSE` (lựa chọn chuẩn trong giáo trình).

##### Khối 2 – Bộ chia đầu vào M (`PLLM`)
- **Chức năng:** Chia tần số xung nhịp đầu vào `f_PLL_IN` xuống dải tần số hợp lệ của ngõ vào VCO (`f_VCO_IN`).
- **Thanh ghi điều khiển:** Trường bit `PLLM[5:0]` trong `RCC_PLLCFGR` (giá trị hợp lệ từ 2 đến 63).
- **Quan hệ tần số:**

$$
f_{\text{VCO-IN}} = \frac{f_{\text{PLL-IN}}}{M}
$$

- **Tính toán ví dụ:** Với `HSE = 8 MHz` và chọn `M = 4`, ta có `f_VCO_IN = 8 MHz / 4 = 2 MHz`.

##### Khối 3 – Bộ dao động điều khiển VCO và hệ số nhân N (`PLLN`)
- **Chức năng:** Tạo tín hiệu dao động nội bộ tần số cao `f_VCO_OUT` theo bội số nguyên `N` của tần số đầu vào `f_VCO_IN`.
- **Thanh ghi điều khiển:** Trường bit `PLLN[8:0]` (bits `[14:6]`) trong `RCC_PLLCFGR` (dải hợp lệ từ 50 đến 432 theo RM0090 cho STM32F405/407).
- **Quan hệ tần số:**

$$
f_{\text{VCO-OUT}} = f_{\text{VCO-IN}} \times N
$$

- **Tính toán ví dụ:** Với `f_VCO_IN = 2 MHz` và chọn `N = 168`, ta có `f_VCO_OUT = 2 MHz × 168 = 336 MHz`.

##### Khối 4 – Bộ chia ngõ ra chính P (`PLLP`)
- **Chức năng:** Hạ tần số cao `f_VCO_OUT` xuống tần số xung nhịp hệ thống `PLLCLK` để đưa đến bộ chuyển mạch `SYSCLK`.
- **Thanh ghi điều khiển:** Trường bit `PLLP[1:0]` (bits `[17:16]`) trong `RCC_PLLCFGR` hỗ trợ 4 mức chia: `00` (chia 2), `01` (chia 4), `10` (chia 6), `11` (chia 8).
- **Quan hệ tần số:**

$$
f_{\text{PLLCLK}} = \frac{f_{\text{VCO-OUT}}}{P}
$$

- **Tính toán ví dụ:** Với `P = 2`, ta đạt `f_PLLCLK = 336 MHz / 2 = 168 MHz`.

##### Khối 5 – Bộ chia ngõ ra phụ Q (`PLLQ`)
- **Chức năng:** Trích xuất một nhánh độc lập từ `f_VCO_OUT` để tạo miền xung nhịp 48 MHz (`PLL48CK`) cấp cho USB OTG FS, RNG và SDIO.
- **Thanh ghi điều khiển:** Trường bit `PLLQ[3:0]` (bits `[27:24]`) trong `RCC_PLLCFGR` (giá trị hợp lệ từ 2 đến 15).
- **Quan hệ tần số:**

$$
f_{\text{PLL48CK}} = \frac{f_{\text{VCO-OUT}}}{Q}
$$

- **Tính toán ví dụ:** Với `Q = 7`, ta đạt `f_PLL48CK = 336 MHz / 7 = 48 MHz`.

### 2.3.3 Mối liên hệ giữa các khối và nguyên lý hoạt động tổng thể

Năm khối chức năng trên liên kết thành một chuỗi xử lý tần số nối tiếp rồi phân nhánh ở tầng ngõ ra:

```text
[HSE = 8 MHz]
     │
     ▼
[Khối 1: Mux (PLLSRC = 1)]
     │
     ▼
[Khối 2: Chia M = 4]   ──► f_VCO_IN  = 2 MHz
     │
     ▼
[Khối 3: VCO × N = 168]──► f_VCO_OUT = 336 MHz
     │
     ├──► [Khối 4: Chia P = 2] ──► PLLCLK  = 168 MHz (cấp cho SYSCLK)
     │
     └──► [Khối 5: Chia Q = 7] ──► PLL48CK = 48 MHz  (USB OTG FS / RNG / SDIO)
```

Theo trình tự thực tế:
1. Thạch anh ngoài HSE tạo tín hiệu tham chiếu 8 MHz.
2. Bộ chọn nguồn (`PLLSRC = 1`) đưa tín hiệu HSE vào đầu vào Main PLL.
3. Bộ chia `M = 4` hạ 8 MHz xuống 2 MHz trước khi đưa vào VCO.
4. Khối VCO nhân tần theo hệ số `N = 168` để tạo tần số trung gian 336 MHz.
5. Tín hiệu 336 MHz được phân làm hai nhánh độc lập: nhánh `P = 2` tạo 168 MHz cấp cho hệ thống (`PLLCLK`), còn nhánh `Q = 7` tạo đúng 48 MHz cấp cho miền `PLL48CK`.

### 2.3.4 Điều kiện ràng buộc cấu hình Main PLL theo RM0090

Khi thiết kế bộ tham số PLL trên STM32F407, ngoài việc đạt đúng tần số mong muốn ở ngõ ra, ta **bắt buộc** phải kiểm tra toàn bộ các ràng buộc phần cứng theo tài liệu **RM0090 Rev 21 (Chương 7, Mục 7.3.2 – `RCC_PLLCFGR`)**:

| Tham số / Đại lượng | Giới hạn cho phép (STM32F407) | Giá trị chọn (HSE = 8 MHz) | Kết quả kiểm chứng |
| :---: | :---: | :---: | :--- |
| **Hệ số `M`** (`PLLM`) | `2 ≤ M ≤ 63` | `4` | Hợp lệ |
| **Tần số `f_VCO_IN`** | `1 MHz ≤ f_VCO_IN ≤ 2 MHz` | — | `8 / 4 = 2 MHz` *(nằm trong giới hạn kỹ thuật)* |
| **Hệ số `N`** (`PLLN`) | `50 ≤ N ≤ 432` | `168` | Hợp lệ |
| **Tần số `f_VCO_OUT`** | `192 MHz ≤ f_VCO_OUT ≤ 432 MHz` | — | `2 × 168 = 336 MHz` *(nằm trong dải hợp lệ)* |
| **Hệ số `P`** (`PLLP`) | `2, 4, 6, 8` | `2` (`00`) | `f_PLLCLK = 336 / 2 = 168 MHz ≤ 168 MHz` |
| **Hệ số `Q`** (`PLLQ`) | `2 ≤ Q ≤ 15` | `7` | `f_PLL48CK = 336 / 7 = 48 MHz` |

Giá trị `f_VCO_IN = 2 MHz` được lựa chọn trong ví dụ cấu hình chuẩn này và thỏa mãn giới hạn tần số đầu vào VCO theo tài liệu kỹ thuật RM0090. Như vậy, bộ tham số **`M = 4, N = 168, P = 2, Q = 7`** hoàn toàn phù hợp cho cấu hình `HSE = 8 MHz` để đạt đồng thời `SYSCLK = 168 MHz` và `PLL48CK = 48 MHz`.

### 2.3.5 Hệ thống giám sát an toàn xung nhịp (Clock Security System – CSS)

Trong môi trường công nghiệp hoặc hệ thống điều khiển quan trọng, bộ dao động thạch anh ngoài HSE có thể gặp sự cố phần cứng (đứt mạch, hỏng thạch anh, mất dao động). STM32F407 tích hợp cơ chế phần cứng **Clock Security System (CSS)** nhằm phát hiện sự cố mất xung HSE và hỗ trợ chuyển hệ thống về nguồn xung dự phòng.

#### Phân rã các khối chức năng và nguyên lý từng khối

<div align="center">

![Sơ đồ khối hệ thống giám sát an toàn xung nhịp CSS](assets/ch02_v2/fig_02_4_css.png)

*Hình 2.4 – Sơ đồ khối nguyên lý hoạt động của hệ thống giám sát an toàn xung nhịp (CSS) trên STM32F407.*

</div>

Đối chiếu với các khối đánh số 1–4 trên Hình 2.4:

##### Khối 1 – Nguồn dao động HSE
Cung cấp xung nhịp ngoài cho hệ thống trực tiếp hoặc qua đầu vào Main PLL.

##### Khối 2 – Mạch giám sát CSS
Được kích hoạt bằng bit `CSSON` (bit 19) trong `RCC_CR`. Mạch chỉ bắt đầu theo dõi hoạt động của HSE sau khi nguồn HSE đã vượt qua giai đoạn khởi động ổn định.

##### Khối 3 – Khối chuyển đổi nguồn clock tự động
Khi phát hiện sự cố HSE, phần cứng tự động vô hiệu hóa HSE. Nếu HSE đang được sử dụng trực tiếp làm `SYSCLK` hoặc làm nguồn đầu vào cho Main PLL đang cấp `SYSCLK`, phần cứng lập tức chuyển `SYSCLK` về nguồn nội **HSI (16 MHz)** để lõi CPU không bị treo cứng.

##### Khối 4 – Khối báo sự kiện và bảo vệ công suất
- Dựng cờ ngắt `CSSF` trong thanh ghi `RCC_CIR` và phát yêu cầu ngắt không thể che chắn **NMI (Non-Maskable Interrupt, Exception #2)** tới lõi Cortex-M4 để CPU thực thi `NMI_Handler()`.
- Đồng thời, theo tài liệu **RM0090**, sự kiện lỗi clock của CSS còn được nối tới **ngõ vào Break của hai Timer điều khiển nâng cao TIM1 và TIM8**, giúp phần cứng lập tức đưa các ngõ ra PWM điều khiển động cơ/bộ biến đổi công suất về trạng thái an toàn.

#### Nguyên lý hoạt động tổng thể và xử lý phần mềm

Khi kích hoạt CSS (`RCC->CR |= RCC_CR_CSSON;`), nếu sự cố HSE xảy ra, phần cứng tự động chuyển hệ thống về chạy ở HSI 16 MHz, dựng cờ `CSSF` và gọi `NMI_Handler()`. Phần mềm kiểm tra nguyên nhân, xóa cờ `CSSF` (qua bit `CSSC` trong `RCC_CIR`, hoặc qua hàm HAL) và thực hiện thao tác cảnh báo/an toàn:

```c
void NMI_Handler(void)
{
    if (__HAL_RCC_GET_IT(RCC_IT_CSS) != RESET) {
        HAL_RCC_NMI_IRQHandler(); /* Xóa cờ CSSF và gọi HAL_RCC_CSSCallback() */
    }
}
```

> [!WARNING] **Lưu ý kỹ thuật khi xử lý trong ngữ cảnh NMI:**
> - Cần kiểm tra chính xác tên macro/API theo phiên bản thư viện STM32CubeF4 HAL đang dùng trong dự án.
> - Do **NMI** có mức ưu tiên cố định cao hơn mọi ngắt ngoại vi thông thường, mã nguồn bên trong `NMI_Handler()` và `HAL_RCC_CSSCallback()` phải thật **ngắn gọn và an toàn** (ví dụ: đặt cờ trạng thái lỗi, kích hoạt đèn/còi cảnh báo qua thanh ghi GPIO hoặc đưa các chân chấp hành về mức an toàn). **Không nên** thực hiện các thao tác tốn thời gian hoặc phức tạp như xóa/ghi Flash hay gọi các hàm HAL phụ thuộc SysTick ngay bên trong NMI. Sau khi hệ thống chuyển về HSI 16 MHz, phần mềm ứng dụng cần cập nhật lại thông tin tần số (`SystemCoreClockUpdate()`) và điều chỉnh lại các ngoại vi phụ thuộc clock (UART, Timer) nếu muốn tiếp tục vận hành ở chế độ dự phòng.

---

## 2.4 Cây phân phối xung nhịp (Clock Tree)

### 2.4.1 Vai trò của cây phân phối xung nhịp

Mặc dù Main PLL tạo ra nguồn xung nhịp 168 MHz, không phải mọi khối trong STM32F407 đều hoạt động ở cùng một tần số. Mỗi bus và nhóm ngoại vi có giới hạn tần số vật lý riêng (bus APB1 tối đa 42 MHz, bus APB2 tối đa 84 MHz). Do đó, khối RCC sử dụng hệ thống bộ chuyển mạch và bộ chia tần số phân tầng gọi là **Clock Tree** để phân phối xung nhịp đúng miền và đúng giới hạn cho từng khối chức năng.

### 2.4.2 Phân tích sơ đồ Clock Tree

Trước hết, ta quan sát **sơ đồ gốc toàn cảnh Cây phân phối xung nhịp** dành riêng cho phân họ **STM32F405xx/07xx và STM32F415xx/17xx** trong tài liệu chính hãng **RM0090 Rev 21 (Figure 21, trang 218)** trên Hình 2.5a:

<div align="center">

![Sơ đồ gốc toàn cảnh Figure 21 Clock tree từ RM0090](assets/ch02_v2/fig_02_5a_clock_tree_full.png)

*Hình 2.5a – Sơ đồ gốc toàn cảnh Cây phân phối xung nhịp (Clock tree) cho STM32F405xx/07xx (SYSCLK tối đa 168 MHz) trích từ RM0090 Rev 21 (Figure 21, trang 218).*

</div>

Vì sơ đồ gốc Hình 2.5a tích hợp đồng thời nhiều nhánh ngoại vi chuyên biệt (PLLI2S, Ethernet MAC, USB HS ULPI...), để nắm chắc trục phân phối chính của hệ thống, ta **chia nhỏ và đơn giản hóa** nhánh trung tâm thành **5 khối phân phối chính** cùng khối phụ trợ MCO1/MCO2 trên Hình 2.5b:

<div align="center">

![Sơ đồ khối phân rã Cây phân phối xung nhịp STM32F407](assets/ch02_v2/fig_02_5_clock_tree_blocks.png)

*Hình 2.5b – Sơ đồ khối chia nhỏ 5 khối phân phối chính (Khối 1–5) và khối phụ trợ MCO1/MCO2 từ sơ đồ gốc Hình 2.5a.*

</div>

#### Bước 1 & 2: Phân rã sơ đồ thành các khối chức năng và nguyên lý từng khối

Đối chiếu trực tiếp theo số thứ tự Khối 1–5 trên Hình 2.5b với từng bộ chuyển mạch và bộ chia trên sơ đồ gốc Hình 2.5a:

##### Khối 1 – Bộ chuyển mạch chọn nguồn hệ thống (System Clock Switch – `SW`/`SWS`)
- **Chức năng:** Lựa chọn nguồn tạo xung nhịp chính `SYSCLK` cho toàn hệ thống.
- **Đầu vào / Đầu ra:** Nhận 3 nguồn tốc độ cao (`HSI`, `HSE`, `PLLCLK`); xuất ra đường xung nhịp `SYSCLK`.
- **Thanh ghi điều khiển:** Trường bit `SW[1:0]` (yêu cầu chuyển mạch) và `SWS[1:0]` (trạng thái phần cứng xác nhận) trong thanh ghi `RCC_CFGR`:

| Mã bit `SW[1:0]` / `SWS[1:0]` | Nguồn `SYSCLK` được chọn |
| :---: | :--- |
| `00` | `HSI` (16 MHz) |
| `01` | `HSE` (8 MHz trên kit) |
| `10` | `PLLCLK` (168 MHz — lựa chọn chuẩn) |
| `11` | Không sử dụng (Reserved) |

##### Khối 2 – Bộ chia AHB (`AHB Prescaler` – `HPRE`)
- **Chức năng:** Chia tần số `SYSCLK` để tạo xung nhịp trục chính `HCLK`.
- **Đầu ra & Miền cấp xung:** `HCLK` cấp cho miền AHB (lõi xử lý Cortex-M4, hệ thống bộ nhớ Flash/SRAM, các bộ DMA1/DMA2, các cổng GPIO trên AHB1 và đầu vào bộ định thời SysTick qua nhánh `/1` hoặc `/8`).
- **Thanh ghi điều khiển:** Trường bit `HPRE[3:0]` trong `RCC_CFGR`.
- **Quan hệ tần số:**

$$
HCLK = \frac{SYSCLK}{\text{AHB Prescaler}}
$$

Với hệ số chia bằng 1, ta có `HCLK = 168 MHz / 1 = 168 MHz`.

##### Khối 3 – Bộ chia APB1 (`APB1 Prescaler` – `PPRE1`)
- **Chức năng:** Hạ tần số `HCLK` xuống mức không vượt quá giới hạn tối đa **42 MHz** của bus ngoại vi tốc độ thấp APB1.
- **Đầu ra & Ngoại vi:** `PCLK1` cấp xung cho các ngoại vi thuộc APB1 như TIM2–TIM7, TIM12–TIM14, USART2–USART3, UART4–UART5, SPI2–SPI3, I2C1–I2C3, CAN1–CAN2, DAC, PWR, WWDG.
- **Thanh ghi điều khiển:** Trường bit `PPRE1[2:0]` trong `RCC_CFGR`.
- **Quan hệ tần số:**

$$
PCLK1 = \frac{HCLK}{\text{APB1 Prescaler}}
$$

Khi `HCLK = 168 MHz`, ta chọn hệ số chia **4** (`101`) để đạt `PCLK1 = 168 MHz / 4 = 42 MHz`.

##### Khối 4 – Bộ chia APB2 (`APB2 Prescaler` – `PPRE2`)
- **Chức năng:** Hạ tần số `HCLK` xuống mức không vượt quá giới hạn tối đa **84 MHz** của bus ngoại vi tốc độ cao APB2.
- **Đầu ra & Ngoại vi:** `PCLK2` cấp xung cho các ngoại vi thuộc APB2 như TIM1, TIM8–TIM11, USART1, USART6, SPI1, ADC1–ADC3, SYSCFG, SDIO.
- **Thanh ghi điều khiển:** Trường bit `PPRE2[2:0]` trong `RCC_CFGR`.
- **Quan hệ tần số:**

$$
PCLK2 = \frac{HCLK}{\text{APB2 Prescaler}}
$$

Khi `HCLK = 168 MHz`, ta chọn hệ số chia **2** (`100`) để đạt `PCLK2 = 168 MHz / 2 = 84 MHz`.

##### Khối 5 – Mạch tạo xung nhịp cho Timer (`Timer Clock Multiplier`)
- **Chức năng:** Cấp xung nhịp đếm (`TIMxCLK`) riêng cho các bộ định thời nằm trên hai bus APB1 và APB2.
- **Nguyên lý phần cứng (theo RM0090):** Tần số cấp cho Timer phụ thuộc vào giá trị của bộ chia APB tương ứng:
  - Nếu `APB Prescaler = 1`: `TIMxCLK = PCLKx`.
  - Nếu `APB Prescaler > 1`: `TIMxCLK = 2 × PCLKx`.
- **Ý nghĩa kỹ thuật:** Cơ chế này giúp các Timer vẫn đạt độ phân giải thời gian cao ngay cả khi bus APB đã phải chia tần số xuống mức thấp hơn. Do đó, trong lập trình tính toán Timer, **không được mặc định lấy trực tiếp `PCLK1` hay `PCLK2` làm tần số clock Timer** mà phải kiểm tra hệ số chia APB.

##### Khối phụ trợ – Ngõ xuất xung kiểm tra (`MCO1` và `MCO2`)
- `MCO1` (chân `PA8`) cho phép đưa xung `HSI`, `LSE`, `HSE` hoặc `PLL` qua bộ chia `MCO1PRE` (chia 1–5) ra chân vật lý.
- `MCO2` (chân `PC9`) cho phép đưa xung `SYSCLK`, `PLLI2S`, `HSE` hoặc `PLL` qua bộ chia `MCO2PRE` (chia 1–5) ra chân vật lý. Hai chân này là công cụ trực tiếp để đo kiểm tần số xung nhịp thực tế bằng Oscilloscope hoặc Logic Analyzer.

#### Bước 3 & 4: Mối liên hệ giữa các tầng và luồng xung nhịp tổng thể

Khi ghép lại 5 khối đã phân tích ở trên lên sơ đồ gốc RM0090 (Hình 2.5a) và đối chiếu trực tiếp trên công cụ cấu hình đồ họa **STM32CubeMX** (Hình 2.5c), ta thu được luồng phân phối xung nhịp hoàn chỉnh từ nguồn thạch anh ngoài `HSE = 8 MHz`:

<div align="center">

![Cấu hình Cây xung nhịp chuẩn trên STM32CubeMX](assets/ch02/fig_029.png)

*Hình 2.5c – Đối chiếu cấu hình Cây phân phối xung nhịp 168 MHz thực tế trên giao diện STM32CubeMX (lưu ý: nhánh `/Q` cần đặt bằng `/7` để đạt đúng `48 MHz` khi bật USB/RNG/SDIO).*

</div>

```text
HSE (8 MHz) ──► Main PLL (M=4, N=168, P=2, Q=7)
                    ├──► PLL48CK = 48 MHz (USB OTG FS, RNG, SDIO)
                    └──► PLLCLK  = 168 MHz ──► SW[1:0]=10 ──► SYSCLK = 168 MHz
                                                                  │
                                                           [AHB Prescaler /1]
                                                                  ▼
                                                            HCLK = 168 MHz
                                                    (CPU, Flash, SRAM, DMA, GPIO)
                                                                  │
                                 ┌────────────────────────────────┴────────────────┐
                          [APB1 Prescaler /4]                              [APB2 Prescaler /2]
                                 ▼                                                 ▼
                          PCLK1 = 42 MHz                                    PCLK2 = 84 MHz
                     (I2C, USART2/3, DAC...)                        (USART1/6, SPI1, ADC, SYSCFG)
                                 │ (PPRE1 = 4 > 1 → ×2)                            │ (PPRE2 = 2 > 1 → ×2)
                                 ▼                                                 ▼
                        TIM_APB1 = 84 MHz                                 TIM_APB2 = 168 MHz
                        (TIM2–TIM7, TIM12–14)                             (TIM1, TIM8–TIM11)
```

#### Bảng tổng hợp các miền xung nhịp chuẩn của giáo trình

| Miền xung nhịp | Ký hiệu | Công thức / Điều kiện | Tần số chuẩn |
| :--- | :---: | :--- | :---: |
| Thạch anh ngoài | `HSE` | Linh kiện gắn sẵn trên kit F4VE | **8 MHz** |
| Ngõ vào VCO | `f_VCO_IN` | `HSE / M = 8 / 4` | **2 MHz** |
| Ngõ ra VCO | `f_VCO_OUT` | `f_VCO_IN × N = 2 × 168` | **336 MHz** |
| Xung nhịp hệ thống chính | `SYSCLK` | `f_VCO_OUT / P = 336 / 2` | **168 MHz** |
| Xung nhịp bus AHB | `HCLK` | `SYSCLK / 1` | **168 MHz** |
| Xung nhịp bus APB1 | `PCLK1` | `HCLK / 4` (giới hạn ≤ 42 MHz) | **42 MHz** |
| Xung nhịp Timer thuộc APB1 | `TIM_APB1` | `2 × PCLK1` (do `PPRE1 = 4 > 1`) | **84 MHz** |
| Xung nhịp bus APB2 | `PCLK2` | `HCLK / 2` (giới hạn ≤ 84 MHz) | **84 MHz** |
| Xung nhịp Timer thuộc APB2 | `TIM_APB2` | `2 × PCLK2` (do `PPRE2 = 2 > 1`) | **168 MHz** |
| Xung nhịp nhánh phụ 48 MHz | `PLL48CK` | `f_VCO_OUT / Q = 336 / 7` | **48 MHz** |

---

## 2.5 Các thanh ghi điều khiển khối RCC

Theo bản đồ bộ nhớ của STM32F407 (RM0090), toàn bộ thanh ghi của khối RCC nằm trên miền AHB1 tại địa chỉ cơ sở **`RCC_BASE = 0x40023800UL`**. Mỗi thanh ghi gắn liền với một khối chức năng cụ thể trong sơ đồ Clock Tree đã phân tích ở các mục trước.

### 2.5.1 Bảng tổng hợp các thanh ghi RCC cốt lõi

| Tên thanh ghi | Offset | Địa chỉ tuyệt đối | Chức năng điều khiển |
| :--- | :---: | :---: | :--- |
| `RCC_CR` | `0x00` | `0x40023800` | Bật/tắt HSI, HSE, PLL, CSS và đọc cờ trạng thái sẵn sàng (`RDY`) |
| `RCC_PLLCFGR` | `0x04` | `0x40023804` | Cấu hình nguồn đầu vào `PLLSRC` và các hệ số `PLLM`, `PLLN`, `PLLP`, `PLLQ` |
| `RCC_CFGR` | `0x08` | `0x40023808` | Chọn nguồn `SYSCLK` (`SW`/`SWS`), thiết lập bộ chia AHB/APB và cấu hình MCO1/MCO2 |
| `RCC_CIR` | `0x0C` | `0x4002380C` | Điều khiển ngắt, đọc và xóa các cờ sự kiện clock (kể cả cờ `CSSF`/`CSSC`) |
| `RCC_AHB1ENR` | `0x30` | `0x40023830` | Cho phép xung nhịp (Clock Gating) cho các ngoại vi miền AHB1 |
| `RCC_APB1ENR` | `0x40` | `0x40023840` | Cho phép xung nhịp cho các ngoại vi miền APB1 |
| `RCC_APB2ENR` | `0x44` | `0x40023844` | Cho phép xung nhịp cho các ngoại vi miền APB2 |
| `RCC_CSR` | `0x74` | `0x40023874` | Điều khiển LSI (`LSION`/`LSIRDY`) và chứa các cờ nguyên nhân Reset |

### 2.5.2 Thanh ghi `RCC_CR` (Offset `0x00`)

Thanh ghi `RCC_CR` điều khiển bật/tắt các nguồn dao động tốc độ cao, khối Main PLL và hệ thống CSS:

| Vị trí bit | Tên bit | Kiểu truy cập | Chức năng |
| :---: | :---: | :---: | :--- |
| 0 | `HSION` | R/W | Bật/tắt dao động nội HSI 16 MHz (`1` = bật; mặc định `1` sau Reset) |
| 1 | `HSIRDY` | R | Cờ phần cứng báo HSI đã ổn định (`1` = sẵn sàng) |
| 16 | `HSEON` | R/W | Bật/tắt dao động ngoài HSE (`1` = bật) |
| 17 | `HSERDY` | R | Cờ phần cứng báo HSE đã dao động ổn định (`1` = sẵn sàng) |
| 18 | `HSEBYP` | R/W | Chọn chế độ Bypass cho HSE (`0` = dùng thạch anh; `1` = cấp xung clock ngoài vào `OSC_IN`) |
| 19 | `CSSON` | R/W | Kích hoạt hệ thống giám sát an toàn xung nhịp CSS (`1` = bật) |
| 24 | `PLLON` | R/W | Bật/tắt bộ nhân tần Main PLL (`1` = bật) |
| 25 | `PLLRDY` | R | Cờ phần cứng báo Main PLL đã khóa pha ổn định (`1` = sẵn sàng) |

> [!NOTE] **Phân biệt bit điều khiển (`ON`) và bit trạng thái (`RDY`):**
> Ghi `1` vào bit `HSEON` hoặc `PLLON` chỉ mới là **yêu cầu khởi động** mạch dao động/khóa pha. Do mạch vật lý cần thời gian ổn định, phần mềm bắt buộc phải kiểm tra cờ phần cứng `HSERDY` hoặc `PLLRDY` lên mức `1` trước khi chuyển sang bước cấu hình tiếp theo.

### 2.5.3 Thanh ghi `RCC_PLLCFGR` (Offset `0x04`)

Thanh ghi `RCC_PLLCFGR` định nghĩa toàn bộ cấu trúc tham số của Main PLL (chỉ được phép thay đổi khi Main PLL đang tắt, tức `PLLON = 0`):

| Trường bit | Tên trường | Giá trị hợp lệ | Vai trò trong sơ đồ Main PLL |
| :---: | :---: | :---: | :--- |
| `[5:0]` | `PLLM` | 2 – 63 | Hệ số chia đầu vào `M` |
| `[14:6]` | `PLLN` | 50 – 432 | Hệ số nhân VCO `N` |
| `[17:16]` | `PLLP` | `00`(/2), `01`(/4), `10`(/6), `11`(/8) | Hệ số chia ngõ ra chính `P` |
| `[22]` | `PLLSRC` | `0` (HSI), `1` (HSE) | Chọn nguồn đầu vào cho Main PLL |
| `[27:24]` | `PLLQ` | 2 – 15 | Hệ số chia ngõ ra phụ 48 MHz `Q` |

Với cấu hình chuẩn của giáo trình (`HSE = 8 MHz`, `M = 4`, `N = 168`, `P = 2` ứng với mã `00`, `PLLSRC = 1`, `Q = 7`), lệnh gán thanh ghi là:

```c
RCC->PLLCFGR = (4U << 0)      /* PLLM[5:0]   = 4   (0x00000004) */
             | (168U << 6)    /* PLLN[8:0]   = 168 (0x00002A00) */
             | (0U << 16)     /* PLLP[1:0]   = 00  -> chia P = 2 */
             | (1U << 22)     /* PLLSRC      = 1   -> chọn HSE (0x00400000) */
             | (7U << 24);    /* PLLQ[3:0]   = 7   (0x07000000) */
```

Cộng từng trường bit lại, giá trị thập lục phân chính xác của thanh ghi đối với cấu hình **`M = 4`** là **`RCC_PLLCFGR = 0x07402A04`**.

*(Lưu ý: Nếu đổi thạch anh sang 12 MHz và dùng `M = 6` như trong Bài tập 1 mục 2.10, giá trị thanh ghi sẽ là `0x07402A06`; không được nhầm lẫn giữa hai trường hợp `M = 4` và `M = 6`.)*

### 2.5.4 Thanh ghi `RCC_CFGR` (Offset `0x08`)

Thanh ghi `RCC_CFGR` điều khiển bộ chuyển mạch `SYSCLK`, ba bộ chia bus và hai ngõ xuất xung `MCO1/MCO2`:

| Trường bit | Tên trường | Chức năng |
| :---: | :---: | :--- |
| `[1:0]` | `SW` | Yêu cầu lựa chọn nguồn `SYSCLK` (`00`: HSI, `01`: HSE, `10`: PLLCLK) |
| `[3:2]` | `SWS` | Trạng thái phản hồi phần cứng cho biết nguồn `SYSCLK` đang thực sự hoạt động |
| `[7:4]` | `HPRE` | Thiết lập hệ số chia bus AHB (`0xxx`: chia 1; `1000`: chia 2; ...) |
| `[12:10]` | `PPRE1` | Thiết lập hệ số chia bus APB1 (`101`: chia 4) |
| `[15:13]` | `PPRE2` | Thiết lập hệ số chia bus APB2 (`100`: chia 2) |
| `[26:24]` | `MCO1PRE` | Bộ chia tần số cho ngõ ra kiểm tra `MCO1` (`PA8`) |
| `[29:27]` | `MCO2PRE` | Bộ chia tần số cho ngõ ra kiểm tra `MCO2` (`PC9`) |

Do `SW` là trường điều khiển còn `SWS` là trường trạng thái phản hồi, sau khi yêu cầu chuyển `SYSCLK` sang `PLLCLK`, phần mềm cần chờ `SWS` xác nhận:

```c
RCC->CFGR &= ~RCC_CFGR_SW;
RCC->CFGR |= RCC_CFGR_SW_PLL;
while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {
    /* Chờ phần cứng xác nhận SYSCLK đã chuyển sang PLLCLK */
}
```

### 2.5.5 Các thanh ghi cấp xung nhịp ngoại vi (`AHB1ENR`, `APB1ENR`, `APB2ENR`)

Ba thanh ghi này trực tiếp điều khiển các cổng Clock Gating cho từng ngoại vi. Ví dụ cấp xung nhịp để sử dụng cổng `GPIOA` và bộ truyền thông `USART1`:

```c
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;   /* Bật xung cho GPIOA trên AHB1 */
RCC->APB2ENR |= RCC_APB2ENR_USART1EN;  /* Bật xung cho USART1 trên APB2 */
```

> [!NOTE] **Phân biệt cấp clock ngoại vi và cấu hình chân GPIO:**
> Việc bật clock cho một ngoại vi (ví dụ `USART1`) **không tự động** cấu hình các chân vật lý tương ứng (`PA9`, `PA10`) sang chế độ chức năng thay thế. Ta vẫn phải bật clock cho cổng GPIO chứa chân đó (`GPIOAEN`), thiết lập chế độ `Alternate Function` và chọn đúng mã ánh xạ (ví dụ `AF7` cho `USART1`).

---

## 2.6 Quá trình khởi động của STM32F407 (Boot Sequence)

### 2.6.1 Giới thiệu

Khởi động (Boot) là chuỗi thao tác phần cứng và phần mềm đưa vi điều khiển từ trạng thái Reset cho tới khi thực thi lệnh đầu tiên trong hàm `main()`. Quá trình này gồm hai giai đoạn tách biệt:
- **Giai đoạn phần cứng (Hardware Boot):** Do mạch điện tử tích hợp trong STM32F407 và lõi Cortex-M4 tự động thực hiện ngay khi thoát Reset (lấy mẫu chân BOOT, ánh xạ bộ nhớ, nạp thanh ghi `MSP` và `PC`).
- **Giai đoạn phần mềm (Software Startup):** Do mã hợp ngữ và mã C khởi tạo (`Reset_Handler`, `SystemInit()`, khởi tạo vùng nhớ C runtime) thực hiện trước khi nhảy vào `main()`.

### 2.6.2 Phân tích sơ đồ khởi động

Theo tài liệu **RM0090 Rev 21**, mạch phần cứng tạo tín hiệu Reset hệ thống (tổng hợp từ chân `NRST`, `WWDG`, `IWDG`, `Power reset`, `Software reset`...) được mô tả tại **Figure 20** (Hình 2.6a), kết hợp với mạch chọn mức logic trên hai chân `BOOT0` và `BOOT1` (`PB2`) bên ngoài (Hình 2.6b):

<div align="center">

![Sơ đồ mạch Reset gốc từ Figure 20 RM0090](assets/ch02_v2/fig_02_6a_reset_circuit.png)

*Hình 2.6a – Sơ đồ gốc mạch tạo tín hiệu Reset hệ thống trên STM32F405xx/07xx trích từ RM0090 Rev 21 (Figure 20, trang 216).*

</div>

<div align="center">

![Sơ đồ mạch nguyên lý cấu hình chân BOOT](assets/ch02/fig_028.png)

*Hình 2.6b – Sơ đồ mạch nguyên lý cấu hình các chân lựa chọn chế độ khởi động BOOT0 và BOOT1 trên STM32.*

</div>

Để theo dõi trọn vẹn trình tự từ lúc mạch Reset (Hình 2.6a) giải phóng lõi xử lý và chốt chân BOOT (Hình 2.6b) cho đến khi thực thi lệnh đầu tiên trong `main()`, ta chia nhỏ toàn bộ tiến trình thành **5 khối chức năng liên tiếp** trên Hình 2.6c:

<div align="center">

![Sơ đồ khối 5 giai đoạn khởi động Boot Sequence STM32F407](assets/ch02_v2/fig_02_6_boot_sequence.png)

*Hình 2.6c – Sơ đồ khối chia nhỏ 5 giai đoạn khởi động phần cứng (Hardware Boot) và phần mềm (Startup) trên STM32F407.*

</div>

Đối chiếu trực tiếp theo số thứ tự Khối 1–5 trên Hình 2.6c:

##### Khối 1 – Mạch Reset và chốt trạng thái chân BOOT
- **Chức năng:** Giữ hệ thống ổn định trong lúc cấp nguồn và xác định nguồn bộ nhớ dùng để khởi động.
- **Nguyên lý:** Khi nguồn `V_DD` ổn định và tín hiệu `NRST` thoát khỏi trạng thái Reset, phần cứng lấy mẫu mức điện áp trên hai chân **`BOOT0`** và **`BOOT1`** (chân `PB2` trên STM32F407).

##### Khối 2 – Bộ ánh xạ vùng nhớ (Memory Remap / Boot Aliasing)
- **Chức năng:** Ánh xạ vùng nhớ khởi động đã chọn vào dải địa chỉ gốc `0x00000000` mà lõi Cortex-M4 mặc định truy xuất sau Reset.
- **Lưu ý:** Cần phân biệt rõ **địa chỉ Boot alias `0x00000000`** với **địa chỉ vật lý thực của Main Flash là `0x08000000`**. Khi khởi động từ Main Flash, hai địa chỉ này cùng trỏ về đầu bộ nhớ Flash.

##### Khối 3 – Bảng Vector khởi động (Vector Table)
- **Chức năng:** Cung cấp hai thông số phần cứng tối thiểu để lõi ARM Cortex-M4 bắt đầu chạy lệnh:
  - Word 32-bit đầu tiên (`0x00000000`): Giá trị khởi tạo cho con trỏ ngăn xếp chính **MSP (Main Stack Pointer)**.
  - Word 32-bit thứ hai (`0x00000004`): Địa chỉ của trình xử lý **`Reset_Handler`** nạp vào thanh ghi con trỏ lệnh **PC (Program Counter)**.

##### Khối 4 – Trình xử lý `Reset_Handler` (File Startup)
- **Chức năng:** Điểm vào phần mềm đầu tiên nằm trong tệp startup (ví dụ `startup_stm32f407xx.s`), chịu trách nhiệm điều phối các bước chuẩn bị phần cứng cơ bản và môi trường ngôn ngữ C.

##### Khối 5 – Khởi tạo hệ thống và môi trường thực thi C
- **Chức năng:** Gọi hàm `SystemInit()`, sao chép biến toàn cục có giá trị khởi tạo (`.data`) từ Flash sang SRAM, xóa vùng biến chưa khởi tạo (`.bss`) về 0, khởi tạo thư viện C runtime và chuyển quyền điều khiển vào `main()`.

### 2.6.3 Trình tự hoạt động tổng thể của quá trình khởi động

```text
[1. Nguồn ổn định, nhả NRST] ──► [2. Lấy mẫu BOOT0 & BOOT1 (PB2)]
                                                │
                                                ▼
[4. Nạp MSP từ 0x00000000] ◄── [3. Ánh xạ vùng nhớ về 0x00000000]
            │
            ▼
[5. Nạp PC từ 0x00000004]  ──► [6. Thực thi Reset_Handler]
                                                │
                                                ▼
[8. Nhảy vào hàm main()]   ◄── [7. Gọi SystemInit() & Khởi tạo .data/.bss]
```

**Phân biệt rạch ròi vai trò của `SystemInit()` và `SystemClock_Config()`:**
- **`SystemInit()`:** Được gọi từ `Reset_Handler` trong giai đoạn startup (trước khi vào `main()`). Công việc cụ thể bên trong `SystemInit()` phụ thuộc vào phiên bản tệp `system_stm32f4xx.c` và cấu hình dự án (thông thường cấu hình bật FPU qua `SCB->CPACR`, đưa cấu hình RCC về trạng thái mặc định ban đầu và thiết lập thanh ghi `SCB->VTOR` nếu được định nghĩa). Do đó, không nên khẳng định cứng rằng `SystemInit()` trong mọi dự án luôn chỉ làm một tập thao tác cố định; cần đối chiếu trực tiếp file `system_stm32f4xx.c` của dự án đang biên dịch.
- **`SystemClock_Config()`:** Là hàm do chương trình ứng dụng gọi ngay đầu hàm `main()` để chủ động thiết lập cây xung nhịp mục tiêu (ví dụ HSE 8 MHz → PLL 168 MHz) và cấu hình Flash Latency.
- Tương tự, thứ tự chi tiết giữa lời gọi `SystemInit()`, thao tác sao chép `.data`, xóa `.bss` và gọi `__main` / `__libc_init_array` phụ thuộc vào trình biên dịch (ARMCC/Keil MDK hay GCC/STM32CubeIDE) và tệp startup sử dụng. Trong cấu trúc startup phổ biến của STM32CubeF4, `SystemInit()` được gọi trước khi khởi tạo `.data`/`.bss` và gọi vào `main()`.

### 2.6.4 Bảng 3 chế độ khởi động trên STM32F407

| Chân `BOOT0` | Chân `BOOT1` (`PB2`) | Vùng nhớ khởi động được ánh xạ vào `0x00000000` | Mục đích sử dụng |
| :---: | :---: | :--- | :--- |
| `0` | `X` *(bất kỳ)* | **Main Flash memory** (`0x08000000`) | Chế độ vận hành bình thường: chạy chương trình người dùng lưu trong Flash |
| `1` | `0` | **System Memory** (`0x1FFF0000`) | Chạy Bootloader gốc của STMicroelectronics (nạp firmware qua UART/USB DFU/CAN) |
| `1` | `1` | **Embedded SRAM** (`0x20000000`) | Khởi động trực tiếp từ SRAM nội (phục vụ gỡ lỗi đặc biệt) |

*(Trên bo mạch thực hành, cần kiểm tra đúng vị trí jumper hoặc mạch kéo trở `BOOT0`/`BOOT1` theo sơ đồ nguyên lý của phiên bản kit đang dùng.)*

---

## 2.7 Cấu hình xung nhịp hệ thống 168 MHz

### 2.7.1 Cấu hình độ trễ truy xuất bộ nhớ Flash (`Flash Latency`)

Khi tăng tần số hoạt động của lõi CPU lên cao, thời gian truy cập vật lý của bộ nhớ Flash nội vi cần được đồng bộ với chu kỳ xung nhịp CPU bằng cách chèn thêm các chu kỳ chờ (**Wait States** – `LATENCY`). Số chu kỳ chờ tối thiểu phụ thuộc đồng thời vào **tần số CPU (`HCLK`)** và **dải điện áp nguồn cấp `V_DD`**, phải tra cứu trực tiếp theo **Bảng quan hệ Flash Wait States trong tài liệu RM0090 (Mục 3.5.1)** thay vì giả định một ngưỡng tần số cố định cho mọi điều kiện nguồn.

Đối với STM32F407 vận hành ở tần số **168 MHz** trong dải điện áp chuẩn **2.7 V – 3.6 V**, tài liệu RM0090 yêu cầu cấu hình tối thiểu **5 Wait States (`LATENCY = 5`)** *trước khi* chuyển `SYSCLK` lên 168 MHz.

Các trường bit chính của thanh ghi `FLASH_ACR` (Flash Access Control Register):

| Vị trí bit | Tên bit | Chức năng |
| :---: | :---: | :--- |
| `[3:0]` | `LATENCY` | Thiết lập số chu kỳ chờ đọc Flash (`0000` = 0WS đến `0101` = 5WS,...) |
| `8` | `PRFTEN` | Cho phép bộ đệm nạp lệnh trước (Prefetch Buffer) |
| `9` | `ICEN` | Cho phép bộ nhớ đệm lệnh (Instruction Cache) |
| `10` | `DCEN` | Cho phép bộ nhớ đệm dữ liệu (Data Cache) |

```c
FLASH->ACR = FLASH_ACR_ICEN
           | FLASH_ACR_DCEN
           | FLASH_ACR_PRFTEN
           | FLASH_ACR_LATENCY_5WS;
```

> [!IMPORTANT] **Phân biệt `LATENCY` và cơ chế tăng tốc (Prefetch / Cache):**
> - `LATENCY` là yêu cầu bắt buộc về mặt thời gian truy cập vật lý để đảm bảo CPU đọc đúng mã lệnh từ Flash ở tần số cao.
> - `PRFTEN`, `ICEN`, `DCEN` (khối ART Accelerator) là các cơ chế tối ưu hóa hiệu năng nhằm giảm suy hao tốc độ do chu kỳ chờ gây ra; chúng **không thay thế** được yêu cầu cấu hình `LATENCY`.

### 2.7.2 Cấu hình bằng CMSIS truy cập thanh ghi (Bare-Metal)

> [!TIP] **Gợi ý trình tự đọc cùng Chương 03:**
> Đoạn mã dưới đây sử dụng toán tử con trỏ cấu trúc (`RCC->CR`), phép toán bit (`|=`, `&= ~`) và mặt nạ bit của **CMSIS-Device** (`stm32f407xx.h`). Sinh viên mới tiếp cận C nhúng nên đọc phần nguyên lý Clock Tree (Mục 2.1–2.6) ở chương này, sau đó ôn tập **Chương 03** (Mục 3.5–3.10) rồi quay lại phân tích chi tiết từng dòng mã của Mục 2.7.2 và kiểm chứng trên Debugger.

Đoạn mã dưới đây minh họa trình tự cấu hình cây xung nhịp chuẩn **168 MHz** từ **HSE 8 MHz** thông qua các định nghĩa thanh ghi chuẩn CMSIS-Device (`stm32f4xx.h`):

```c
#include "stm32f4xx.h"

#define CLK_TIMEOUT 500000UL /* Số vòng lặp chờ tối đa cho các cờ trạng thái */

/**
 * @brief  Cấu hình xung nhịp 168 MHz từ HSE 8 MHz bằng thanh ghi CMSIS
 *         SYSCLK = 168 MHz, HCLK = 168 MHz, PCLK1 = 42 MHz, PCLK2 = 84 MHz, PLL48CK = 48 MHz
 * @retval 0: thành công
 *         1: lỗi khởi động HSE
 *         2: lỗi xác nhận Flash Latency
 *         3: lỗi khóa pha Main PLL
 *         4: lỗi chuyển mạch SYSCLK sang PLL
 */
uint32_t SystemClock_Config_BareMetal(void)
{
    uint32_t timeout;

    /* Bước 1: Bật xung nhịp cho khối điều khiển nguồn PWR */
    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    (void)RCC->APB1ENR; /* Đồng bộ trễ bus sau khi bật clock */

    /* Bước 2: Chọn Voltage Scale 1 (đáp ứng điều kiện nguồn cho 168 MHz) */
    PWR->CR |= PWR_CR_VOS;

    /* Bước 3: Bật HSE và chờ cờ HSERDY xác nhận ổn định */
    RCC->CR |= RCC_CR_HSEON;
    timeout = CLK_TIMEOUT;
    while (((RCC->CR & RCC_CR_HSERDY) == 0U) && (timeout > 0U)) {
        timeout--;
    }
    if ((RCC->CR & RCC_CR_HSERDY) == 0U) {
        RCC->CR &= ~RCC_CR_HSEON;
        return 1U;
    }

    /* Bước 4: Cấu hình Flash Latency (5WS) và ART Accelerator TRƯỚC khi tăng SYSCLK */
    FLASH->ACR = FLASH_ACR_ICEN
               | FLASH_ACR_DCEN
               | FLASH_ACR_PRFTEN
               | FLASH_ACR_LATENCY_5WS;
    if ((FLASH->ACR & FLASH_ACR_LATENCY) != FLASH_ACR_LATENCY_5WS) {
        return 2U;
    }

    /* Bước 5: Cấu hình bộ chia các trục bus AHB (/1), APB1 (/4), APB2 (/2) */
    RCC->CFGR &= ~(RCC_CFGR_HPRE | RCC_CFGR_PPRE1 | RCC_CFGR_PPRE2);
    RCC->CFGR |= RCC_CFGR_HPRE_DIV1;
    RCC->CFGR |= RCC_CFGR_PPRE1_DIV4;
    RCC->CFGR |= RCC_CFGR_PPRE2_DIV2;

    /* Bước 6: Cấu hình Main PLL (HSE = 8 MHz; M=4, N=168, P=2 [00], Q=7) -> 0x07402A04 */
    RCC->PLLCFGR = (4U << RCC_PLLCFGR_PLLM_Pos)
                 | (168U << RCC_PLLCFGR_PLLN_Pos)
                 | (0U << RCC_PLLCFGR_PLLP_Pos)
                 | RCC_PLLCFGR_PLLSRC_HSE
                 | (7U << RCC_PLLCFGR_PLLQ_Pos);

    /* Bước 7: Bật Main PLL và chờ cờ PLLRDY xác nhận khóa pha */
    RCC->CR |= RCC_CR_PLLON;
    timeout = CLK_TIMEOUT;
    while (((RCC->CR & RCC_CR_PLLRDY) == 0U) && (timeout > 0U)) {
        timeout--;
    }
    if ((RCC->CR & RCC_CR_PLLRDY) == 0U) {
        RCC->CR &= ~RCC_CR_PLLON;
        return 3U;
    }

    /* Bước 8: Bật hệ thống giám sát xung nhịp CSS (cần đi kèm NMI_Handler phù hợp) */
    RCC->CR |= RCC_CR_CSSON;

    /* Bước 9: Chuyển nguồn SYSCLK sang PLLCLK và chờ cờ SWS xác nhận */
    RCC->CFGR &= ~RCC_CFGR_SW;
    RCC->CFGR |= RCC_CFGR_SW_PLL;
    timeout = CLK_TIMEOUT;
    while (((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) && (timeout > 0U)) {
        timeout--;
    }
    if ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {
        return 4U;
    }

    /* Bước 10: Cập nhật biến SystemCoreClock của CMSIS theo thanh ghi phần cứng thực tế */
    SystemCoreClockUpdate();
    return 0U;
}
```

#### Giải thích trình tự cấu hình 10 bước

| Bước | Công việc thực hiện | Mối liên hệ phần cứng & Ý nghĩa kỹ thuật |
| :---: | :--- | :--- |
| **1** | Cấp clock khối PWR (`PWREN`) | Mở Clock Gating trên APB1 để cho phép ghi thanh ghi `PWR->CR` |
| **2** | Chọn Voltage Scale 1 (`PWR_CR_VOS`) | Đáp ứng điều kiện mức điện áp điều áp nội cho phép chạy 168 MHz |
| **3** | Bật `HSEON`, chờ `HSERDY` | Đảm bảo xung nhịp tham chiếu 8 MHz đã ổn định trước khi dùng |
| **4** | Cấu hình `FLASH->ACR` (5WS) | Thiết lập độ trễ truy xuất Flash **trước** khi tăng tần số CPU |
| **5** | Đặt `HPRE`, `PPRE1`, `PPRE2` | Bảo đảm tần số APB1 (≤ 42 MHz) và APB2 (≤ 84 MHz) không bị vượt ngưỡng khi chuyển sang 168 MHz |
| **6** | Ghi `RCC->PLLCFGR` | Nạp bộ tham số `M=4, N=168, P=2, Q=7` và nguồn `HSE` khi PLL đang tắt |
| **7** | Bật `PLLON`, chờ `PLLRDY` | Khởi động VCO và chờ vòng khóa pha ổn định ở 336 MHz / 168 MHz |
| **8** | Bật `CSSON` | Kích hoạt cơ chế phần cứng giám sát lỗi mất xung HSE |
| **9** | Ghi `SW = PLL`, chờ `SWS = PLL` | Đưa hệ thống chuyển sang vận hành ở `SYSCLK = 168 MHz` |
| **10** | Gọi `SystemCoreClockUpdate()` | Đọc ngược thanh ghi RCC thực tế để đồng bộ biến toàn cục `SystemCoreClock` của CMSIS |

> [!NOTE] **Các lưu ý kỹ thuật quan trọng đối với đoạn mã mẫu:**
> - **Ghi toàn bộ thanh ghi so với Đọc–Sửa–Ghi:** Tại Bước 4 (`FLASH->ACR = ...`), phép gán ghi đè toàn bộ thanh ghi phù hợp trong ngữ cảnh khởi tạo mới ngay sau Reset. Trong các hàm driver tổng quát chỉ muốn thay đổi một phần cấu hình, cần dùng thao tác xóa mặt nạ rồi đặt bit (`MODIFY_REG` hoặc `&= ~mask; |= val;`) để bảo toàn các bit khác.
> - **Xử lý mã lỗi trả về:** Hàm mẫu trả về mã `1..4` khi HSE không khởi động, Flash Latency chưa xác nhận, PLL không khóa pha hoặc chuyển mạch `SYSCLK` thất bại. Trong ứng dụng thực tế, `main()` cần kiểm tra giá trị trả về (ví dụ giữ hệ thống chạy tạm bằng HSI `16 MHz` và bật đèn cảnh báo thay vì bỏ qua lỗi).
> - **Bản chất `CLK_TIMEOUT`:** Hằng số này là **số vòng lặp đếm của CPU**, không phải thời gian tuyệt đối tính theo microgiây hay miligiây.
> - **Đồng bộ `SystemCoreClockUpdate()`:** Đọc ngược thanh ghi RCC thực tế để cập nhật `SystemCoreClock` an toàn hơn so với gán cứng `168000000U`, giúp phát hiện ngay sai lệch nếu PLL không khóa.

Khi bật giám sát xung nhịp `CSSON` (Bước 8), nếu thạch anh ngoài HSE bị hỏng hoặc mất dao động, phần cứng tự động chuyển `SYSCLK` về **HSI (`16 MHz`)** và phát ngắt không thể che chắn **NMI**. Chương trình cần triển khai `NMI_Handler()` để xóa cờ `CSSF`, cập nhật lại tần số hệ thống và thông báo cấu hình lại các ngoại vi phụ thuộc clock (SysTick, UART, Timer):

```c
volatile uint8_t g_hse_clock_fault = 0U;

void NMI_Handler(void) {
    if ((RCC->CIR & RCC_CIR_CSSF) != 0U) {
        RCC->CIR |= RCC_CIR_CSSC;        /* Xóa cờ ngắt lỗi xung nhịp CSS */
        SystemCoreClockUpdate();         /* Cập nhật SystemCoreClock về 16 MHz (HSI) */
        g_hse_clock_fault = 1U;          /* Báo vòng lặp chính cấu hình lại SysTick/UART/Timer */
    }
}
```

### 2.7.3 Cấu hình bằng thư viện HAL (STM32CubeMX)

Trong thư viện STM32Cube HAL, quá trình cấu hình xung nhịp được phân tách rõ ràng thành hai bước chính:
1. **`HAL_RCC_OscConfig()`:** Cấu hình các bộ dao động gốc (HSI, HSE, LSI, LSE) và khối Main PLL.
2. **`HAL_RCC_ClockConfig()`:** Cấu hình chuyển mạch `SYSCLK`, các bộ chia bus (`AHB`, `APB1`, `APB2`), đồng thời thiết lập `Flash Latency` theo đúng trình tự an toàn và cập nhật lại SysTick time-base.

```c
#include "stm32f4xx_hal.h"

void SystemClock_Config(void)
{
    RCC_OscInitTypeDef RCC_OscInitStruct = {0};
    RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

    /* 1. Bật clock PWR và chọn Voltage Scale 1 */
    __HAL_RCC_PWR_CLK_ENABLE();
    __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

    /* 2. Cấu hình nguồn dao động HSE và bộ nhân tần Main PLL */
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

    /* 3. Cấu hình nguồn SYSCLK, các bộ chia bus và Flash Latency 5WS */
    RCC_ClkInitStruct.ClockType      = RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_HCLK
                                     | RCC_CLOCKTYPE_PCLK1  | RCC_CLOCKTYPE_PCLK2;
    RCC_ClkInitStruct.SYSCLKSource   = RCC_SYSCLKSOURCE_PLLCLK;
    RCC_ClkInitStruct.AHBCLKDivider  = RCC_SYSCLK_DIV1;
    RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV4;
    RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV2;
    if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_5) != HAL_OK) {
        Error_Handler();
    }

    /* 4. Bật hệ thống giám sát CSS (phải đi kèm NMI_Handler và callback an toàn) */
    HAL_RCC_EnableCSS();
}
```

*(Lưu ý: Lời gọi `HAL_RCC_EnableCSS()` chỉ kích hoạt mạch phát hiện phần cứng; để tạo thành cơ chế bảo vệ hoàn chỉnh, ứng dụng phải hiện thực đúng `NMI_Handler()` gọi `HAL_RCC_NMI_IRQHandler()` và viết hàm `HAL_RCC_CSSCallback()` ngắn gọn, an toàn.)*

### 2.7.4 Hai cấu trúc cấu hình RCC trong thư viện HAL

Điểm cốt lõi cần nắm khi đọc mã HAL là hai cấu trúc này giải quyết **hai nhiệm vụ tách biệt**: một cấu trúc quản lý việc *tạo nguồn dao động*, cấu trúc còn lại quản lý việc *phân phối xung nhịp tới các miền bus*.

#### Cấu trúc `RCC_OscInitTypeDef` (và cấu trúc con `RCC_PLLInitTypeDef`)

| Thành phần (`RCC_OscInitTypeDef`) | Chức năng |
| :--- | :--- |
| `OscillatorType` | Chọn các nguồn dao động cần cấu hình (`HSE`, `HSI`, `LSE`, `LSI`) |
| `HSEState` / `HSIState` / `LSEState` / `LSIState` | Thiết lập trạng thái bật, tắt hoặc chế độ Bypass cho từng nguồn |
| `HSICalibrationValue` | Giá trị hiệu chuẩn tinh cho HSI (`RCC_HSICALIBRATION_DEFAULT`) |
| `PLL` (`RCC_PLLInitTypeDef`) | Chứa 6 tham số cấu hình Main PLL: `PLLState`, `PLLSource`, `PLLM`, `PLLN`, `PLLP`, `PLLQ` |

#### Cấu trúc `RCC_ClkInitTypeDef`

| Thành phần (`RCC_ClkInitTypeDef`) | Chức năng |
| :--- | :--- |
| `ClockType` | Chỉ định những miền xung nhịp sẽ được cập nhật (`SYSCLK`, `HCLK`, `PCLK1`, `PCLK2`) |
| `SYSCLKSource` | Chọn nguồn cho `SYSCLK` (`HSI`, `HSE` hoặc `PLLCLK`) |
| `AHBCLKDivider` | Chọn hệ số chia cho bus AHB (`HPRE`) |
| `APB1CLKDivider` | Chọn hệ số chia cho bus APB1 (`PPRE1`) |
| `APB2CLKDivider` | Chọn hệ số chia cho bus APB2 (`PPRE2`) |

### 2.7.5 Các hàm HAL RCC thường dùng trong giáo trình

Bảng 2.1 tổng hợp các hàm API phổ biến nhất của phân hệ `HAL_RCC` được sử dụng xuyên suốt học phần:

| Hàm API HAL | Chức năng chính | Tương đương mức thanh ghi | Lưu ý kỹ thuật |
| :--- | :--- | :--- | :--- |
| `HAL_RCC_OscConfig()` | Cấu hình các nguồn dao động gốc và Main PLL | Ghi `RCC_CR`, `RCC_PLLCFGR`, chờ các cờ `RDY` | Luôn kiểm tra giá trị trả về `HAL_StatusTypeDef` |
| `HAL_RCC_ClockConfig()` | Cấu hình `SYSCLK`, bộ chia AHB/APB và Flash Latency | Ghi `FLASH_ACR`, `RCC_CFGR`, chờ `SWS` | Thực hiện đúng trình tự tăng/giảm Latency và cập nhật lại SysTick |
| `HAL_RCC_DeInit()` | Đưa cấu hình xung nhịp chính về trạng thái mặc định HSI | Bật HSI, chuyển `SW` về HSI, tắt HSE/PLL | Chỉ khôi phục cấu hình clock chính, không Reset toàn bộ ngoại vi |
| `HAL_RCC_GetSysClockFreq()` | Tính và trả về tần số `SYSCLK` hiện tại (Hz) | Đọc `SWS` và `RCC_PLLCFGR` | Phụ thuộc độ chính xác của macro `HSE_VALUE`, `HSI_VALUE` |
| `HAL_RCC_GetHCLKFreq()` | Trả về tần số bus AHB (`HCLK`, Hz) | Tính từ `SYSCLK` và `HPRE` | Kiểm tra tần số miền AHB |
| `HAL_RCC_GetPCLK1Freq()` | Trả về tần số bus APB1 (`PCLK1`, Hz) | Tính từ `HCLK` và `PPRE1` | **Không** phải tần số Timer APB1 trong mọi trường hợp (cần xét quy tắc × 2) |
| `HAL_RCC_GetPCLK2Freq()` | Trả về tần số bus APB2 (`PCLK2`, Hz) | Tính từ `HCLK` và `PPRE2` | **Không** phải tần số Timer APB2 trong mọi trường hợp (cần xét quy tắc × 2) |
| `HAL_RCC_MCOConfig()` | Xuất tín hiệu xung nhịp ra chân `MCO1` (`PA8`) / `MCO2` (`PC9`) | Ghi trường `MCO1/2` và `MCO1/2PRE` trong `RCC_CFGR` | Công cụ trực tiếp để đo kiểm xung nhịp bằng Oscilloscope |
| `HAL_RCC_EnableCSS()` | Kích hoạt giám sát an toàn CSS | Đặt bit `CSSON` trong `RCC_CR` | Phải đi kèm trình xử lý `NMI_Handler()` |
| `HAL_RCC_DisableCSS()` | Tắt giám sát CSS | Xóa bit `CSSON` trong `RCC_CR` | Chỉ thay đổi theo điều kiện phần cứng cho phép |
| `HAL_RCC_NMI_IRQHandler()` | Xử lý cờ sự kiện CSS trong ngắt NMI | Kiểm tra `CSSF`, xóa qua `CSSC`, gọi callback | Đặt bên trong `NMI_Handler()` |
| `HAL_RCC_CSSCallback()` | Hàm callback khi phát hiện sự cố HSE | Gọi từ `HAL_RCC_NMI_IRQHandler()` | Chỉ viết xử lý ngắn gọn, an toàn trong ngữ cảnh NMI |

### 2.7.6 Các macro RCC thông dụng

| Nhóm chức năng | Macro tiêu biểu | Tác động phần cứng |
| :--- | :--- | :--- |
| **Clock GPIO (AHB1)** | `__HAL_RCC_GPIOA_CLK_ENABLE()` | Bật bit `GPIOAEN` trong `RCC_AHB1ENR` (kèm đọc đồng bộ bus) |
| **Clock DMA (AHB1)** | `__HAL_RCC_DMA1_CLK_ENABLE()`, `__HAL_RCC_DMA2_CLK_ENABLE()` | Bật xung nhịp cho DMA1 / DMA2 trong `RCC_AHB1ENR` |
| **Clock Timer APB1** | `__HAL_RCC_TIM2_CLK_ENABLE()` ... `__HAL_RCC_TIM7_CLK_ENABLE()` | Bật xung nhịp cho Timer trên bus APB1 (`RCC_APB1ENR`) |
| **Clock Timer APB2** | `__HAL_RCC_TIM1_CLK_ENABLE()`, `__HAL_RCC_TIM8_CLK_ENABLE()` | Bật xung nhịp cho Timer trên bus APB2 (`RCC_APB2ENR`) |
| **Clock USART / I2C / ADC** | `__HAL_RCC_USART1_CLK_ENABLE()`, `__HAL_RCC_I2C1_CLK_ENABLE()`, `__HAL_RCC_ADC1_CLK_ENABLE()` | Bật xung nhịp ngoại vi tương ứng trên APB1 hoặc APB2 |
| **Clock SYSCFG (APB2)** | `__HAL_RCC_SYSCFG_CLK_ENABLE()` | Bật xung nhịp khối SYSCFG để định tuyến ngắt ngoài EXTI |
| **Reset ngoại vi** | `__HAL_RCC_USART1_FORCE_RESET()`, `__HAL_RCC_USART1_RELEASE_RESET()` | Đưa thanh ghi ngoại vi về trạng thái mặc định rồi nhả Reset |
| **Cờ trạng thái & Reset** | `__HAL_RCC_GET_FLAG()`, `__HAL_RCC_CLEAR_RESET_FLAGS()` | Đọc cờ `RDY` / nguyên nhân Reset trong `RCC_CSR` và xóa cờ |

*Ví dụ áp dụng thực tế:*

```c
__HAL_RCC_GPIOA_CLK_ENABLE();
__HAL_RCC_USART1_CLK_ENABLE();
```

Mỗi macro `*_CLK_ENABLE()` của HAL thực chất thực hiện hai thao tác liên tiếp: ghi mức `1` vào bit tương ứng trong thanh ghi `RCC->*ENR`, sau đó đọc ngược lại thanh ghi đó để tránh trễ đường ống bus nội bộ.

### 2.7.7 Khảo sát và kiểm chứng Clock Tree trên Debugger

Trong học phần Lý thuyết Vi điều khiển, việc kiểm chứng hoạt động của khối RCC trên **Debugger** (Keil MDK hoặc STM32CubeIDE kết nối mạch nạp ST-Link) giúp sinh viên quan sát trực tiếp mối quan hệ giữa câu lệnh C và trạng thái bit thanh ghi phần cứng.

**Kịch bản khảo sát chuẩn (4 bước thực hiện trên Debugger):**

1. **Bước 1 – Đặt Breakpoint tại hai mốc:**
   - **Mốc A:** Ngay trước lệnh gọi `SystemClock_Config()` (hoặc `SystemClock_Config_BareMetal()`) trong `main()`.
   - **Mốc B:** Ngay sau lệnh gọi hàm cấu hình clock.
2. **Bước 2 – Quan sát trạng thái sau Reset (tại Mốc A):**
   - Mở cửa sổ **System Viewer / SFRs → `RCC`**, **`FLASH`**, **`PWR`** và cửa sổ **Watch** (thêm biến `SystemCoreClock`).
   - Ghi nhận: `RCC->CR` có `HSION = 1`, `HSIRDY = 1`, `HSEON = 0`, `PLLON = 0`; `RCC->CFGR` có `SWS = 00` (đang chạy bằng HSI 16 MHz); `FLASH->ACR` có `LATENCY = 0`; `SystemCoreClock = 16000000`.
3. **Bước 3 – Chạy từng bước (`Step Over`) qua từng bước cấu hình:**
   - Quan sát bit `HSERDY` chuyển từ `0 → 1` sau khi bật `HSEON`.
   - Quan sát `FLASH->ACR` cập nhật `LATENCY = 5` cùng `ICEN = DCEN = PRFTEN = 1`.
   - Quan sát thanh ghi `RCC->PLLCFGR` hiển thị chính xác giá trị `0x07402A04` và cờ `PLLRDY` lên `1`.
   - Quan sát `RCC->CFGR` cập nhật `HPRE = 0`, `PPRE1 = 5` (chia 4), `PPRE2 = 4` (chia 2) và `SWS` chuyển sang `10` (`PLLCLK`).
4. **Bước 4 – Xác nhận trạng thái ổn định (tại Mốc B):**
   - Kiểm tra biến `SystemCoreClock` đạt đúng **`168000000`**.
   - *(Mở rộng kiểm chứng phần cứng):* Nếu cấu hình thêm `HAL_RCC_MCOConfig(RCC_MCO1, RCC_MCO1SOURCE_PLLCLK, RCC_MCODIV_4)` để xuất `PLLCLK / 4` ra chân `PA8`, dùng máy hiện sóng đo tại `PA8` sẽ thu được sóng xung nhịp tần số 42 MHz.

### 2.7.8 Các lỗi thường gặp khi cấu hình Clock Tree

| STT | Lỗi thường gặp | Biểu hiện / Hậu quả | Nguyên nhân kỹ thuật | Hướng kiểm tra & Khắc phục |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Quên bật clock ngoại vi** | Ghi cấu hình thanh ghi ngoại vi nhưng không có tác dụng, ngoại vi không hoạt động | Chưa thiết lập bit Enable tương ứng trong `RCC_AHB1ENR` / `APB1ENR` / `APB2ENR` | Kiểm tra thanh ghi `*ENR` trên Debugger; luôn bật clock ngoại vi trước khi cấu hình |
| **2** | **Flash Latency không phù hợp** | Chương trình treo hoặc phát sinh lỗi ngoại lệ ngay khi chuyển `SYSCLK` lên 168 MHz | Số Wait States thiết lập thấp hơn yêu cầu ứng với tần số và dải điện áp cấp | Đối chiếu bảng Flash Wait States trong RM0090; cấu hình `LATENCY = 5WS` trước khi tăng clock |
| **3** | **Khai báo sai `HSE_VALUE`** | Thời gian `HAL_Delay()` sai tỷ lệ, tốc độ baud UART bị lệch sinh ký tự rác | Macro `HSE_VALUE` trong dự án (mặc định thường là 25 MHz) không khớp thạch anh thật trên kit (8 MHz) | Kiểm tra thạch anh thực tế trên bo mạch và khai báo lại `HSE_VALUE = 8000000U` trong cấu hình dự án |
| **4** | **HSE không khởi động** | Hàm cấu hình trả về `HAL_TIMEOUT` hoặc mã lỗi chờ `HSERDY` | Sai chế độ `HSE` / `HSEBYP`, hỏng thạch anh, sai tụ tải hoặc lỗi hàn mạch dao động | Kiểm tra cờ `HSERDY` trên Debugger và đo kiểm mạch dao động phần cứng |
| **5** | **Main PLL không khóa pha** | Cờ `PLLRDY` không lên `1`, hệ thống không chuyển được sang PLL | Tham số `PLLM`, `PLLN`, `PLLP`, `PLLQ` vi phạm dải `f_VCO_IN` hoặc `f_VCO_OUT`, hoặc thay đổi `PLLCFGR` khi PLL đang bật | Kiểm tra điều kiện ràng buộc trong RM0090; luôn tắt PLL trước khi ghi `RCC_PLLCFGR` |
| **6** | **Vượt tần số giới hạn bus APB** | Ngoại vi trên APB1/APB2 hoạt động không ổn định | Chọn `PPRE1` hoặc `PPRE2` quá nhỏ khiến `PCLK1 > 42 MHz` hoặc `PCLK2 > 84 MHz` | Thiết lập `PPRE1 ≥ /4` và `PPRE2 ≥ /2` khi `HCLK = 168 MHz` |
| **7** | **Sai lệch miền clock `PLL48CK`** | USB OTG FS không nhận diện được thiết bị trên máy tính hoặc SDIO/RNG hoạt động sai | Tính sai hệ số `PLLQ` hoặc khai báo sai tần số đầu vào HSE khiến `f_PLL48CK ≠ 48 MHz` | Kiểm tra phương trình `f_VCO_OUT / Q = 48 MHz` (với 336 MHz, chọn `Q = 7`) và dung sai clock theo yêu cầu chuẩn USB |
| **8** | **Nhầm `PCLK` với `TIMxCLK`** | Chu kỳ ngắt Timer hoặc tần số PWM sai lệch gấp 2 lần so với tính toán | Lấy trực tiếp `PCLK1` (42 MHz) hoặc `PCLK2` (84 MHz) thay vì áp dụng quy tắc nhân đôi khi `APB Prescaler > 1` | Luôn xác định `TIM_APB1 = 84 MHz` và `TIM_APB2 = 168 MHz` với cấu hình chuẩn |

---

### 2.7.9 Ảnh hưởng của Clock Tree đến các ngoại vi đã học

Clock Tree không chỉ quyết định tốc độ CPU. Nó còn là đầu vào của mọi phép tính thời gian ở các chương sau. Với cấu hình minh họa `SYSCLK = HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `PCLK2 = 84 MHz` và prescaler APB khác 1:

| Khối | Nguồn/tần số cần dùng | Ảnh hưởng khi cấu hình sai |
|---|---|---|
| GPIO | Clock enable trên AHB1; không dùng `PCLK` để tính tần số chuyển mức GPIO | Đọc/ghi ngoại vi không hoạt động nếu chưa cấp clock |
| SysTick | Thường lấy từ HCLK hoặc HCLK/8 tùy `CLKSOURCE` | Chu kỳ tick và `HAL_Delay()` sai nếu giả định sai clock |
| Timer APB1 | `TIMCLK = 2 × PCLK1 = 84 MHz` khi APB1 prescaler khác 1 | Sai `PSC`, `ARR`, chu kỳ ngắt, PWM và phép đo |
| Timer APB2 | `TIMCLK = 2 × PCLK2 = 168 MHz` khi APB2 prescaler khác 1 | Sai tần số PWM/OC/IC |

Quy tắc nhân đôi Timer chỉ áp dụng khi prescaler APB tương ứng khác 1. Nếu prescaler APB bằng 1 thì `TIMCLK = PCLK`. Không được lấy `PCLK1` hoặc `PCLK2` thay trực tiếp cho `TIMCLK` mà chưa kiểm tra prescaler.

`SystemCoreClock` là biến phần mềm do CMSIS duy trì, không phải thanh ghi phần cứng. Sau khi thay đổi cấu hình clock, cần gọi `SystemCoreClockUpdate()` hoặc cập nhật theo cơ chế của dự án; đồng thời kiểm tra cấu hình `HSE_VALUE` và cấu hình HAL time base. Khi Debugger dừng CPU, các ngoại vi có thể tiếp tục hoặc bị đóng băng tùy bit `DBGMCU` tương ứng, vì vậy phép đo thời gian khi dừng tại breakpoint không đại diện cho vận hành liên tục.


## 2.8 Tóm tắt chương

1. **Khối RCC và Clock Gating:** RCC quản lý việc chọn nguồn, nhân/chia và phân phối xung nhịp. Clock Gating ngăn xung nhịp đi vào các ngoại vi không sử dụng nhằm giảm công suất tiêu thụ động (`P_dynamic = α · C · V_DD² · f`). Quy tắc an toàn là luôn bật clock ngoại vi trước khi cấu hình.
2. **Bốn nguồn xung nhịp gốc:** HSI (16 MHz, RC nội), HSE (thạch anh/xung ngoài, ví dụ 8 MHz trên kit), LSI (~32 kHz, RC nội cho IWDG) và LSE (32.768 kHz, thạch anh ngoài cho RTC).
3. **Main PLL:** Gồm 5 khối theo RM0090 (`PLLSRC`, `M`, `VCO/N`, `P`, `Q`). Với `HSE = 8 MHz`, bộ tham số `M = 4, N = 168, P = 2, Q = 7` tạo `f_VCO_IN = 2 MHz`, `f_VCO_OUT = 336 MHz`, `PLLCLK = 168 MHz` và `PLL48CK = 48 MHz` (`RCC_PLLCFGR = 0x07402A04`).
4. **Hệ thống CSS:** Giám sát HSE; khi xảy ra sự cố, tự động vô hiệu hóa HSE, chuyển `SYSCLK` về HSI (nếu HSE đang cấp clock hệ thống), dựng cờ `CSSF`, gửi ngắt `NMI` và có thể kích hoạt ngõ Break của `TIM1`/`TIM8`.
5. **Cây xung nhịp chuẩn:** `SYSCLK = 168 MHz`, `HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `PCLK2 = 84 MHz`. Do bộ chia APB đều lớn hơn 1, xung nhịp cấp cho Timer đạt **84 MHz** (APB1) và **168 MHz** (APB2).
6. **Quá trình Boot:** Gồm giai đoạn phần cứng (lấy mẫu `BOOT0`/`BOOT1` cho 3 chế độ Flash/System Memory/SRAM, ánh xạ `0x00000000`, nạp `MSP` và `PC`) và giai đoạn phần mềm (`Reset_Handler`, `SystemInit()`, khởi tạo môi trường C rồi vào `main()`).
7. **Trình tự cấu hình 168 MHz:** Phải tuân thủ đúng thứ tự bật `PWR` và chọn Voltage Scale 1 → bật `HSE` → thiết lập `Flash Latency = 5WS` → thiết lập bộ chia bus → cấu hình và bật `PLL` → chuyển `SW` và chờ `SWS` → gọi `SystemCoreClockUpdate()`.

> [!NOTE] **Liên thông với Học phần Thực hành:**
> Chương này tập trung làm chủ kiến trúc, thanh ghi và khảo sát kiểm chứng trên Debugger. Hoạt động xuất xung ra chân `MCO1` (`PA8`) và đo dạng sóng thực tế bằng Oscilloscope sẽ được kiểm chứng trực tiếp trong học phần Thực hành Vi điều khiển.

---

## 2.9 Câu hỏi ôn tập

1. Trình bày vai trò của khối RCC trên STM32F407. Giải thích nguyên lý Clock Gating dựa trên biểu thức công suất tiêu thụ động của mạch CMOS và làm rõ vì sao không nên nói Clock Gating triệt tiêu hoàn toàn dòng điện rò tĩnh.
2. So sánh bốn nguồn dao động HSI, HSE, LSI và LSE về cấu tạo, đặc tính ổn định và mục đích sử dụng. Vì sao tần số thạch anh LSE thường là 32.768 kHz?
3. Phân rã sơ đồ khối Main PLL theo RM0090 thành 5 khối chức năng và giải thích vai trò của từng hệ số `M, N, P, Q`.
4. Với nguồn `HSE = 8 MHz`, hãy giải thích cách lựa chọn bộ tham số `M, N, P, Q` để tạo đồng thời `SYSCLK = 168 MHz` và `PLL48CK = 48 MHz`, đồng thời kiểm chứng các điều kiện ràng buộc của VCO.
5. Phân tích mối quan hệ giữa `SYSCLK`, `HCLK`, `PCLK1`, `PCLK2` và xung nhịp cấp cho Timer (`TIMxCLK`). Vì sao trong cấu hình 168 MHz, bus APB1 chạy ở 42 MHz nhưng TIM6 lại nhận xung nhịp 84 MHz?
6. Trình bày nguyên lý làm việc của hệ thống CSS khi xảy ra sự cố mất dao động HSE. Nêu các nguyên tắc cần tuân thủ khi viết mã xử lý bên trong `NMI_Handler()` và `HAL_RCC_CSSCallback()`.
7. Phân biệt giai đoạn phần cứng và giai đoạn phần mềm trong tiến trình khởi động (Boot Sequence) của STM32F407. Trình bày 3 chế độ khởi động theo trạng thái chân `BOOT0` và `BOOT1` (`PB2`).
8. Giải thích vai trò của `Flash Latency` khi tăng tần số CPU lên 168 MHz; phân biệt tác dụng của trường `LATENCY` với các bit `PRFTEN`, `ICEN`, `DCEN` trong thanh ghi `FLASH_ACR`.

---

## 2.10 Bài tập áp dụng, tính toán và khảo sát Debugger

### Bài 1. Tính toán tham số Main PLL và giá trị thanh ghi `RCC_PLLCFGR`

Một bo mạch thiết kế sử dụng thạch anh ngoài `HSE = 12 MHz`. Hãy xác định các hệ số `M, N, P, Q` để tạo `SYSCLK = 168 MHz` và `PLL48CK = 48 MHz` với điều kiện `f_VCO_IN = 2 MHz`, sau đó tính giá trị thập lục phân cần ghi vào thanh ghi `RCC_PLLCFGR`.

**Lời giải hướng dẫn:**
- Chọn `M = 12 MHz / 2 MHz = 6` (thỏa mãn `2 ≤ M ≤ 63`).
- Chọn `N = 168` → `f_VCO_OUT = 2 MHz × 168 = 336 MHz` (thỏa mãn 192 – 432 MHz).
- Chọn `P = 2` (mã bit `00`) → `SYSCLK = 336 MHz / 2 = 168 MHz`.
- Chọn `Q = 7` → `PLL48CK = 336 MHz / 7 = 48 MHz`.

Ghép các trường bit vào thanh ghi `RCC_PLLCFGR` (`PLLM = 6` tại `[5:0]`, `PLLN = 168` tại `[14:6]`, `PLLP = 00` tại `[17:16]`, `PLLSRC = 1` tại `[22]`, `PLLQ = 7` tại `[27:24]`):

```text
RCC_PLLCFGR = (6 << 0) | (168 << 6) | (0 << 16) | (1 << 22) | (7 << 24)
            = 0x00000006 | 0x00002A00 | 0x00000000 | 0x00400000 | 0x07000000
            = 0x07402A06
```

*(So sánh: Với `HSE = 8 MHz` và `M = 4`, giá trị tương ứng là `0x07402A04`.)*

### Bài 2. Tính toán cơ sở thời gian Timer trên APB1

Dựa trên Clock Tree chuẩn của chương (`TIM6CLK = 84 MHz`), hãy tính giá trị thanh ghi `TIM6->PSC` và `TIM6->ARR` để tạo sự kiện tràn chu kỳ `T = 0,5 s` với tần số đếm mong muốn `f_CNT = 10 kHz`.

**Lời giải hướng dẫn:**

Tính hệ số chia trước `PSC` từ tần số đếm mong muốn:

$$
f_{\text{CNT}} = \frac{TIM6CLK}{\text{PSC} + 1} \implies \text{PSC} = \frac{84\,000\,000}{10\,000} - 1 = 8399
$$

Tính giá trị nạp lại `ARR` từ chu kỳ tràn `T = 0,5 s`:

$$
T = \frac{(\text{PSC} + 1)(\text{ARR} + 1)}{TIM6CLK} \implies \text{ARR} = f_{\text{CNT}} \times T - 1 = 10\,000 \times 0{,}5 - 1 = 4999
$$

Kết quả: `TIM6->PSC = 8399`, `TIM6->ARR = 4999`.

### Bài 3. Tính toán chu kỳ PWM của TIM1 trên APB2

Bộ định thời `TIM1` (thuộc APB2) nhận xung nhịp `TIM1CLK = 168 MHz`. Đặt `TIM1->PSC = 0`, hãy tính giá trị `TIM1->ARR` để tạo tần số sóng mang PWM `f_PWM = 20 kHz`.

**Lời giải hướng dẫn:**

$$
f_{\text{PWM}} = \frac{TIM1CLK}{(\text{PSC} + 1)(\text{ARR} + 1)} \implies \text{ARR} = \frac{168\,000\,000}{20\,000} - 1 = 8399
$$

Kết quả: `TIM1->ARR = 8399`.

### Bài 4. Bài tập khảo sát thực hành trên Debugger

Thực hiện trên dự án STM32F407VET6 (Keil MDK hoặc STM32CubeIDE) ở chế độ Debug với hàm `SystemClock_Config_BareMetal()` (mục 2.7.2):
1. Đặt Breakpoint ngay đầu hàm `main()` (trước khi cấu hình clock) và ngay sau khi hàm cấu hình clock kết thúc. Lập bảng so sánh giá trị đọc được từ cửa sổ Peripheral/SFR của các thanh ghi: `RCC->CR`, `RCC->PLLCFGR`, `RCC->CFGR`, `FLASH->ACR`, `PWR->CR` và biến `SystemCoreClock` tại hai thời điểm.
2. Thử cấu hình thêm chế độ không bật `RCC_AHB1ENR_GPIOAEN` trước lệnh ghi `GPIOA->MODER`, đặt Breakpoint sau lệnh ghi và quan sát giá trị thực tế trong thanh ghi `GPIOA->MODER` trên Debugger; sau đó bật lại `GPIOAEN` và so sánh kết quả.
3. Gọi các hàm `HAL_RCC_GetSysClockFreq()`, `HAL_RCC_GetHCLKFreq()`, `HAL_RCC_GetPCLK1Freq()`, `HAL_RCC_GetPCLK2Freq()` lưu vào 4 biến toàn cục và kiểm chứng giá trị trong cửa sổ Live Watch.

---

## 2.11 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21) – STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 3 (Embedded Flash memory interface) & Chapter 7 (Reset and clock control for STM32F405xx/07xx – RCC).
2. STMicroelectronics, *STM32F407xx Datasheet – Arm Cortex-M4 32-bit MCU+FPU*.
3. STMicroelectronics, *AN2867 – Oscillator Design Guide for STM8AF/AL/S and STM32 Microcontrollers*.
4. STMicroelectronics, *AN4013 – STM32 Cross-Series Timer Overview*.
5. STMicroelectronics, *PM0214 – STM32 Cortex-M4 MCUs and MPUs Programming Manual*.
6. STMicroelectronics, *UM1725 – Description of STM32F4 HAL and Low-Layer Drivers*.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 01: Kiến trúc lõi ARM Cortex-M4 và Bus Matrix](Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 03: Cơ sở ngôn ngữ C trong lập trình Bare-Metal →](Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_02 #clock_tree #rcc #hse #pll #168mhz #clock_gating #css #boot_sequence #reset_handler #system_init #flash_latency #rm0090 #bare_metal #hal #debugger


---

<!-- Nguồn: Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 2: Quản lý xung nhịp hệ thống Clock Tree và Khởi động](Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản →](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md)

---

# Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal (Thanh ghi)


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Chương này xây dựng nền tảng ngôn ngữ C, tổ chức bộ nhớ và phương pháp truy cập thanh ghi trên STM32F407 theo tuyến kiến thức tích lũy từ cơ bản đến điều khiển phần cứng: bản chất lập trình Bare-metal và phân biệt với CMSIS-Device/HAL; hệ thống hóa cú pháp C cơ bản phục vụ lập trình nhúng; kiểu dữ liệu kích thước cố định (`<stdint.h>`, `<stdbool.h>`) và bố trí Little-Endian trên Cortex-M4; phạm vi (`Scope`), thời gian tồn tại (`Storage duration`) và mô hình phân vùng bộ nhớ (Flash, SRAM, Peripheral); nguyên lý con trỏ và truyền địa chỉ vào hàm; bản chất từ khóa `volatile`, `const` và kiểm chứng trên cửa sổ Disassembly; truy cập thanh ghi qua địa chỉ tuyệt đối, ánh xạ cấu trúc `struct` kèm kiểm chứng `offsetof`/`_Static_assert`; tính địa chỉ từ Base Address và Offset; phép toán bit và cập nhật trường nhiều bit (`Bit Field`); tổ chức dự án đa mô-đun `.h`/`.c`; ví dụ điều khiển nút nhấn `PA0` và LED `PA6` chia theo 4 cấp độ cùng hệ thống 24 bài tập phân tầng (`C3-01` đến `C3-24`) gắn với Debugger.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, người học có khả năng:
> 1. Phân biệt rõ các khái niệm **Bare-metal**, lập trình mức thanh ghi (*Register-level*), **CMSIS-Core**, **CMSIS-Device** và thư viện **HAL**; giải thích sự khác nhau giữa kiến trúc I/O của 8051 và không gian địa chỉ phẳng của STM32F407.
> 2. Vận dụng các thành phần cơ bản của ngôn ngữ C (biến, hằng, toán tử, điều kiện, vòng lặp, hàm, mảng), thư viện `<stdint.h>`, `<stdbool.h>` và giải thích cách lưu trữ số nguyên 32-bit theo chuẩn Little-Endian trên Cortex-M4.
> 3. Phân biệt phạm vi truy cập (`Scope`) và thời gian tồn tại (`Storage duration`) của biến toàn cục, cục bộ, `static`, `const` gắn với các vùng nhớ `.text`, `.rodata`, `.data`, `.bss`, Heap và Stack.
> 4. Sử dụng con trỏ để đọc/ghi dữ liệu, chuyển hướng con trỏ và truyền địa chỉ vào hàm; phân biệt được các dạng kết hợp `const`, `volatile` với con trỏ.
> 5. Giải thích đúng bản chất từ khóa `volatile` đối với trình biên dịch, kiểm chứng bằng cửa sổ Disassembly ở các mức tối ưu `-O0`/`-O2`, và nêu rõ giới hạn của `volatile` về tính nguyên tử.
> 6. Tính địa chỉ thanh ghi từ bảng *Register Map* của RM0090, xây dựng và kiểm chứng cấu trúc ánh xạ thanh ghi bằng `sizeof`, `offsetof`, `_Static_assert`.
> 7. Thực hiện chính xác các phép toán bit (`SET`, `CLEAR`, `TOGGLE`, `CHECK`) và cập nhật trường nhiều bit (như `GPIOA->MODER &= ~(3U << (6U * 2U));`).
> 8. Tổ chức chương trình thành các mô-đun `.h`/`.c` đúng quy chuẩn Header Guard, `extern`, và dùng Debugger quan sát biến, bộ nhớ, thanh ghi.

> [!NOTE] **Kiến thức cần có**
> - Chương 1: Kiến trúc lõi Cortex-M4, Bus Matrix (AHB1/APB1/APB2) và bản đồ bộ nhớ 4 GB.
> - Chương 2: Quản lý xung nhịp RCC và nguyên tắc cấp xung qua cơ chế Clock Gating trước khi truy cập ngoại vi.

---

## 3.1 Tổng quan lập trình C trong hệ thống nhúng và Bare-metal

### 3.1.1 Khái niệm Bare-metal, CMSIS và HAL

Trong lập trình hệ thống nhúng, cần phân biệt rạch ròi bốn thuật ngữ thường hay bị đánh đồng:
- **Bare-metal:** Chương trình chạy trực tiếp trên phần cứng vi điều khiển mà **không có hệ điều hành (OS)** quản lý ứng dụng. Bare-metal **không** đồng nghĩa với việc cấm dùng mọi thư viện hỗ trợ.
- **Lập trình mức thanh ghi (*Register-level programming*):** Phương pháp cấu hình và điều khiển ngoại vi bằng cách đọc/ghi trực tiếp vào các thanh ghi chức năng của chip.
- **CMSIS-Core và CMSIS-Device:** Chuẩn do ARM và STMicroelectronics cung cấp. **CMSIS-Core** (`core_cm4.h`) định nghĩa thanh ghi lõi Cortex-M4 (`SysTick`, `NVIC`, `SCB`); **CMSIS-Device** (`stm32f407xx.h`) định nghĩa sẵn địa chỉ cơ sở, cấu trúc `struct` và mặt nạ bit của từng thanh ghi ngoại vi. Khi dùng CMSIS-Device, người học vẫn đang lập trình trực tiếp trên thanh ghi.
- **HAL (*Hardware Abstraction Layer*):** Lớp thư viện trừu tượng hóa mức cao hơn (`stm32f4xx_hal.h`), đóng gói chuỗi thao tác thanh ghi thành các hàm API và cấu trúc khởi tạo thuận tiện cho phát triển ứng dụng lớn.

<div align="center">

![So sánh kiến trúc chương trình có hệ điều hành và kiến trúc Bare-metal](assets/ch03/fig_03_1_baremetal_vs_os.png)

*Hình 3.1 – So sánh khái quát kiến trúc chương trình có hệ điều hành (OS/Driver) và kiến trúc Bare-metal trên STM32F407.*

</div>

So với chương trình chạy qua nhiều lớp trừu tượng, lập trình mức thanh ghi trên nền Bare-metal giúp kiểm soát rõ ràng từng thao tác phần cứng, giảm độ phức tạp của các lớp gọi hàm trung gian và thuận tiện đối chiếu trực tiếp với tài liệu RM0090. Tuy nhiên, cần lưu ý rằng lập trình trực tiếp **không mặc nhiên bảo đảm** thời gian đáp ứng cố định ở mức 1 chu kỳ máy hay luôn nhanh hơn HAL trong mọi tình huống: một câu lệnh C có thể dịch thành nhiều lệnh máy, còn thời gian thực thi thực tế phụ thuộc vào tốc độ bus, số chu kỳ chờ của bộ nhớ Flash (*Wait States*), cơ chế phân xử Bus Matrix và đặc tính ngoại vi.

### 3.1.2 Khác biệt giữa vi điều khiển 8-bit (8051) và 32-bit (STM32F407)

Khi chuyển từ dòng vi điều khiển 8-bit (như 8051) sang STM32F407, sự khác biệt nằm ở chính kiến trúc phần cứng:

| Tiêu chí so sánh | Vi điều khiển 8-bit (8051) | Vi điều khiển 32-bit ARM Cortex-M4 (STM32F407) |
|:---|:---|:---|
| **Không gian địa chỉ** | Tách biệt giữa RAM nội, ROM và vùng thanh ghi SFR (`0x80`–`0xFF`). | **Không gian địa chỉ phẳng 4 GB (Memory-Mapped I/O):** Bộ nhớ và toàn bộ thanh ghi ngoại vi dùng chung một không gian địa chỉ 32-bit. |
| **Cách quản lý Port I/O** | Một thanh ghi 8-bit đại diện trực tiếp cho Port (ví dụ `P0 = 0xFF;`). | Mỗi cổng GPIO gồm **10 thanh ghi 32-bit** (`MODER`, `OTYPER`, `IDR`, `ODR`, `BSRR`...) truy cập qua con trỏ cấu trúc (`GPIOA->ODR`). |
| **Kiến trúc truy cập Bus** | Kiến trúc bus nội đơn giản theo mô hình 8051 cổ điển, ít tầng phân chia ngoại vi. | **Ma trận Bus đa tầng (Bus Matrix)** tách các nhánh tốc độ khác nhau AHB1, APB1, APB2. |
| **Cấp xung ngoại vi** | Ngoại vi sẵn sàng hoạt động ngay khi cấp nguồn. | **Cơ chế Clock Gating:** Sau Reset, hầu hết ngoại vi bị tắt xung nhịp; bắt buộc bật bit tương ứng trong `RCC` trước khi ghi thanh ghi. |

*Bảng 3.1 – Đối chiếu đặc điểm kiến trúc truy cập phần cứng giữa mô hình 8051 cổ điển và STM32F407 (không khái quát cho mọi biến thể 8051 mở rộng).*

---

## 3.2 Cơ sở ngôn ngữ C phục vụ lập trình nhúng

Mục này hệ thống hóa nhanh các thành phần cốt lõi của ngôn ngữ C được sử dụng xuyên suốt các chương điều khiển ngoại vi, giúp người học kết nối trực tiếp cú pháp C với thao tác phần cứng.

### 3.2.1 Cấu trúc chương trình C, biến, hằng và tiền xử lý

Một chương trình C nhúng tối thiểu gồm các chỉ thị tiền xử lý (`#include`, `#define`), khai báo hằng/biến, nguyên mẫu hàm và hàm điểm vào `main()`:

```c
#include <stdint.h>                 /* Nạp định nghĩa kiểu nguyên kích thước cố định */
#include <stdbool.h>                /* Nạp kiểu logic bool, true, false */

#define LED1_PIN       6U           /* Thay thế văn bản ở giai đoạn tiền xử lý, không có kiểu riêng */
const uint32_t MAX_BLINK = 10U;     /* Biến hằng chỉ đọc, có kiểm tra kiểu (vị trí lưu tùy scope/linker) */

uint32_t Sum_Two(uint32_t a, uint32_t b);  /* Nguyên mẫu hàm (Function Prototype) */

int main(void) {
    uint32_t count = Sum_Two(2U, 3U);
    while (1) {                     /* Vòng lặp vô hạn giữ chương trình nhúng chạy liên tục */
        (void)count;
    }
}

uint32_t Sum_Two(uint32_t a, uint32_t b) {
    return a + b;
}
```

### 3.2.2 Các nhóm toán tử và thứ tự ưu tiên thường dùng

Để đọc và viết đúng biểu thức cấu hình thanh ghi, cần phân biệt rành mạch giữa **toán tử logic** (`&&`, `||`, `!` — cho kết quả đúng/sai) và **toán tử thao tác từng bit** (`&`, `|`, `^`, `~` — tác động lên từng bit nhị phân):

| Nhóm toán tử | Ký hiệu | Ý nghĩa & Ứng dụng trong lập trình thanh ghi |
|:---|:---:|:---|
| **Số học** | `+`, `-`, `*`, `/`, `%` | Tính vị trí bit (`pin * 2U`), tính hệ số chia `PSC`/`ARR`. |
| **So sánh** | `==`, `!=`, `>`, `<`, `>=`, `<=` | Kiểm tra cờ trạng thái hoặc ngưỡng đo cảm biến. |
| **Logic** | `&&`, `\|\|`, `!` | Ghép điều kiện rẽ nhánh (`if (btn_ok && led_en)`). |
| **Thao tác bit** | `&`, `\|`, `^`, `~` | Lọc bit (`&`), đặt bit (`\|`), đảo bit (`^`), đảo mặt nạ (`~`). |
| **Dịch bit** | `<<`, `>>` | Dịch bit `1U` hoặc mặt nạ đến đúng vị trí trường bit (`3U << 12`). |
| **Gán kết hợp** | `+=`, `-=`, `\|=`, `&=`, `^=` | Cập nhật giá trị biến hoặc thanh ghi ngắn gọn (`reg \|= mask;`). |

*Bảng 3.2 – Các nhóm toán tử cốt lõi trong ngôn ngữ C nhúng.*

> [!WARNING] **Hai lỗi rất phổ biến với toán tử trong C nhúng:**
> - **Nhầm phép gán `=` với phép so sánh `==`:** Câu lệnh `if (button = 1U)` thực hiện **gán** `1U` vào `button` và luôn đánh giá là đúng (khác `0`), thay vì so sánh `if (button == 1U)`.
> - **Nhầm `&&` với `&`, hoặc quên ngoặc khi so sánh bit:** `if (a && b)` là AND logic (đúng/sai), còn `reg = a & b;` là AND từng bit. Vì `!=` và `==` có độ ưu tiên cao hơn `&`, bắt buộc viết `if ((reg & mask) != 0U)`.

### 3.2.3 Cấu trúc điều khiển, vòng lặp, hàm và mảng

Các cấu trúc điều khiển (`if / else`, `switch`), vòng lặp (`for`, `while`, `do-while`), hàm và mảng được dùng trực tiếp để kiểm tra nút nhấn, tạo mẫu LED và quản lý danh sách chân:

```c
/* Ví dụ kết hợp mảng, vòng lặp, điều kiện và hàm trong điều khiển LED giả lập */
static uint8_t g_led_pattern[4] = {0U, 1U, 1U, 0U};

bool Is_Led_Active(uint8_t index) {
    if (index >= 4U) {
        return false;
    }
    return (g_led_pattern[index] != 0U);
}

uint32_t Count_Active_Leds(void) {
    uint32_t total = 0U;
    for (uint8_t i = 0U; i < 4U; i++) {
        if (Is_Led_Active(i)) {
            total++;
        }
    }
    return total;
}
```

---

## 3.3 Kiểu dữ liệu và biểu diễn dữ liệu

### 3.3.1 Kiểu số nguyên kích thước cố định (`<stdint.h>`) và kiểu logic (`<stdbool.h>`)

Trong chuẩn C truyền thống, độ rộng của `int`, `short`, `long` phụ thuộc vào kiến trúc và ABI của trình biên dịch (với toolchain ARM EABI thông dụng cho STM32F407, `int` thường rộng 32 bit, nhưng không phải quy tắc chung cho mọi nền tảng). Khi làm việc với thanh ghi phần cứng 32-bit, khung truyền UART 8-bit hay bộ đếm Timer 16-bit, việc kiểm soát chính xác số byte là yêu cầu bắt buộc. Thư viện `<stdint.h>` (chuẩn C99), `<stddef.h>` và `<stdbool.h>` cung cấp các kiểu tường minh (`size_t` biểu diễn kích thước đối tượng; `uintptr_t` là kiểu nguyên không dấu tùy chọn của chuẩn C dùng biểu diễn địa chỉ con trỏ khi được triển khai):

| Kiểu dữ liệu chuẩn | Kích thước | Dấu | Miền giá trị | Ứng dụng tiêu biểu trên STM32F407 |
|:---:|:---:|:---:|:---:|:---|
| `bool` (`<stdbool.h>`) | 1 byte | Logic | `false` (`0`), `true` (`1`) | Trạng thái nút nhấn, cờ báo sự kiện đúng/sai. |
| `uint8_t` | 8 bit (1 byte) | Không dấu | $0$ đến $255$ | Bộ đệm byte UART, mã ASCII, chỉ số chân `0..15`. |
| `int8_t` | 8 bit (1 byte) | Có dấu | $-128$ đến $+127$ | Độ lệch nhiệt độ hoặc sai số dải hẹp. |
| `uint16_t` | 16 bit (2 byte) | Không dấu | $0$ đến $65\,535$ | Thanh ghi Timer 16-bit (`PSC`, `ARR`), mặt nạ 16 chân `GPIO_PIN_x`. |
| `int16_t` | 16 bit (2 byte) | Có dấu | $-32\,768$ đến $+32\,767$ | Dữ liệu thô cảm biến quán tính, mã nhiệt độ bù hai DS18B20. |
| `uint32_t` | 32 bit (4 byte) | Không dấu | $0$ đến $4\,294\,967\,295$ | Thanh ghi ngoại vi 32-bit của STM32, địa chỉ bộ nhớ, mốc `uwTick`. |
| `int32_t` | 32 bit (4 byte) | Có dấu | $-2\,147\,483\,648$ đến $+2\,147\,483\,647$ | Tích phân bộ điều khiển PID, kết quả xử lý tín hiệu số. |
| `uint64_t` | 64 bit (8 byte) | Không dấu | $0$ đến $\approx 1{,}84 \times 10^{19}$ | Bộ đếm thời gian dài hoặc mã ROM 64-bit 1-Wire. |

*Bảng 3.3 – Các kiểu dữ liệu chuẩn `<stdint.h>` và `<stdbool.h>` dùng trong lập trình STM32F407.*

> [!TIP] **Quy ước chọn kiểu dữ liệu thực tế:**
> - **Ưu tiên** các kiểu có độ rộng cố định trong `<stdint.h>` cho thanh ghi phần cứng, khung truyền thông và cấu trúc dữ liệu cần kiểm soát chặt kích thước; không nhất thiết biến nào cũng phải dùng `uint32_t` nếu dải giá trị nhỏ. Các kiểu chuẩn như `int`, `unsigned int`, `size_t`, `bool` vẫn có vai trò hợp lý (ví dụ `size_t` cho kích thước mảng, `int` cho hàm `main(void)`).
> - **Phân biệt có dấu và không dấu:** Luôn dùng kiểu **không dấu** (`uint32_t`, hậu tố `U`/`UL`) khi thực hiện phép dịch bit và mặt nạ bit. Dịch trái làm tràn vào bit dấu trên số có dấu (`int32_t`) là hành vi không xác định (*Undefined Behavior*) trong chuẩn C; đồng thời tránh so sánh trực tiếp số có dấu âm với số không dấu.

### 3.3.2 Biểu diễn nhị phân, thập lục phân và thứ tự byte Little-Endian

Mỗi chữ số thập lục phân (Hex) tương ứng đúng **4 bit nhị phân** (1 nibble), nên một giá trị 32-bit gồm đúng 8 chữ số Hex (4 byte). Lõi ARM Cortex-M4 trên STM32F407 mặc định vận hành theo chuẩn **Little-Endian**: **byte có trọng số thấp nhất (LSB) được lưu tại ô nhớ có địa chỉ nhỏ nhất**.

Xét khai báo biến 32-bit sau:

```c
uint32_t value = 0x12345678U;
```

Cách phân tách 4 byte và bố trí của `value` trong bộ nhớ SRAM cùng hiển thị tương ứng trên cửa sổ *Memory* của Debugger được minh họa trên **Hình 3.2**:

<div align="center">

![Biểu diễn biến uint32_t trong bộ nhớ Little-Endian trên Cortex-M4 và cửa sổ Memory Debugger](assets/ch03/fig_03_2_little_endian_uint32.png)

*Hình 3.2 – Biểu diễn biến `uint32_t value = 0x12345678U;` trên 4 byte liên tiếp theo chuẩn Little-Endian của lõi Cortex-M4 và góc nhìn tương ứng trên cửa sổ Memory của Debugger.*

</div>

Từ **Hình 3.2**, người học đối chiếu trực tiếp 4 điểm khi thực hành Debugger:
1. Biến `value` chiếm kích thước **4 byte** (`sizeof(value) == 4`).
2. Giá trị `0x12345678` tách thành 4 byte: `0x12` (MSB), `0x34`, `0x56`, `0x78` (LSB).
3. Trên Cortex-M4 Little-Endian, byte đặt tại địa chỉ thấp nhất (`&value`) là **`0x78`**.
4. Trên cửa sổ *Memory* của Keil MDK hoặc STM32CubeIDE, nếu chọn chế độ xem 8-bit (*Byte*) ta thấy chuỗi `78 56 34 12`, còn khi chọn chế độ xem 32-bit (*Word*) IDE tự ghép lại thành `0x12345678`.

---

## 3.4 Biến và phân vùng bộ nhớ

Khi phân tích biến trong ngôn ngữ C nhúng, cần tách bạch rõ hai thuộc tính độc lập thay vì gộp chung thành "loại vùng nhớ":
- **Phạm vi truy cập (*Scope*):** Vùng mã nguồn được phép nhìn thấy và sử dụng tên biến (trong một khối lệnh `{ }`, trong một tệp `.c`, hay trên toàn dự án).
- **Thời gian tồn tại (*Storage duration*):** Khoảng thời gian ô nhớ của biến tồn tại khi chương trình chạy (chỉ trong lần gọi khối lệnh đó hay tồn tại suốt thời gian hoạt động của MCU).

Từ khóa `static` không phải một vùng nhớ riêng mà là bộ chỉ định làm thay đổi phạm vi liên kết (khi đặt ngoài hàm) hoặc kéo dài thời gian tồn tại sang toàn thời gian chạy (khi đặt trong hàm):

| Cách khai báo biến | Phạm vi truy cập (*Scope*) | Thời gian tồn tại (*Storage duration*) | Vị trí lưu trữ thường gặp |
|:---|:---|:---|:---|
| **Biến toàn cục (`global`)** | Từ vị trí khai báo trở đi; có thể chia sẻ sang tệp khác qua `extern` | Toàn thời gian chạy | SRAM: `.data` (khởi tạo ≠ 0) hoặc `.bss` (= 0) |
| **Biến cục bộ thông thường (`local`)** | Chỉ bên trong hàm hoặc khối `{ }` khai báo | Trong suốt lần thực thi khối đó | Thường trên **Stack** hoặc trực tiếp trong **thanh ghi CPU** (`R0–R3`) |
| **Biến cục bộ `static`** | Chỉ bên trong hàm hoặc khối `{ }` khai báo | Toàn thời gian chạy (giữ giá trị giữa các lần gọi hàm) | SRAM: `.data` hoặc `.bss` |
| **Biến toàn cục `static`** | Giới hạn trong **duy nhất tệp `.c`** chứa nó (không `extern` được) | Toàn thời gian chạy | SRAM: `.data` hoặc `.bss` |
| **Biến hằng `const`** | Tùy vị trí khai báo (toàn cục hoặc cục bộ) | Tùy cách khai báo | Thường đặt trong **Flash (`.rodata`)** nếu là hằng toàn cục/static |

*Bảng 3.4 – Phân biệt phạm vi truy cập, thời gian tồn tại và vị trí lưu trữ thường gặp của các loại biến trong C nhúng.*

> [!NOTE] **Tránh ngộ nhận về biến cục bộ và Stack:**
> Biến cục bộ không phải lúc nào cũng nằm trên Stack. Trình biên dịch có quyền giữ biến cục bộ ngay trong thanh ghi lõi CPU (`R0–R12`) để tăng tốc, hoặc thậm chí tối ưu hóa bỏ hẳn biến nếu không cần cấp phát địa chỉ. Stack là cách bố trí thường gặp khi biến cần có địa chỉ trên bộ nhớ (ví dụ khi lấy `&x`) hoặc khi số lượng biến vượt quá số thanh ghi rảnh.

Bản đồ phân vùng bộ nhớ điển hình của một chương trình nhúng biên dịch cho STM32F407 được tổng hợp trên **Hình 3.3**:

<div align="center">

![Mô hình bố trí các phân vùng bộ nhớ Flash, SRAM và Ngoại vi trên STM32F407](assets/ch03/fig_03_3_memory_layout_stm32f4.png)

*Hình 3.3 – Mô hình bố trí điển hình các phân vùng bộ nhớ chương trình trên STM32F407: Flash (`.text`, `.rodata`), SRAM (`.data`, `.bss`, Heap, Stack) và không gian thanh ghi ngoại vi (Peripheral).*

</div>

> [!NOTE] **Cơ chế khởi tạo `.data` và `.bss` lúc Reset & Ví dụ kiểm chứng:**
> Giá trị khởi tạo của vùng `.data` được lưu trong ảnh firmware trên **Flash**; sau Reset, *Startup Code* sao chép chúng sang **SRAM**, đồng thời xóa sạch vùng `.bss` về `0` trước khi gọi `main()`. Với đoạn mã minh họa dưới đây, sinh viên cần phân loại `global_a`, `global_b`, `global_c`, `local_a`, `local_b`, dự đoán giá trị `local_b` sau 3 lần gọi (`= 3U`), rồi đối chiếu địa chỉ thực trên Debugger và tệp `.map`:
> ```c
> uint32_t global_a = 10U;         /* Global, .data */
> uint32_t global_b;               /* Global, .bss (= 0 sau Startup) */
> static uint32_t global_c = 20U;  /* File-scope static, .data */
> void Demo_Lifetime(void) {
>     uint32_t local_a = 5U;       /* Local automatic (Stack hoặc thanh ghi CPU) */
>     static uint32_t local_b = 0U;/* Local static (.bss, giữ giá trị giữa các lần gọi) */
>     local_b++;
>     (void)local_a;
> }
> ```

---

## 3.5 Con trỏ và địa chỉ bộ nhớ

Con trỏ (*Pointer*) là nền tảng trực tiếp của toàn bộ cơ chế truy cập thanh ghi trên STM32. Trước khi áp dụng cho địa chỉ thanh ghi phần cứng, ta xây dựng khái niệm con trỏ theo 5 bước cơ bản trên biến thông thường.

### 3.5.1 Biến, địa chỉ và khai báo con trỏ

**Bước 1 – Biến và toán tử lấy địa chỉ `&`:** Khi khai báo `uint32_t x = 10U;`, `x` là một đối tượng kiểu `uint32_t` chiếm 4 byte tại một địa chỉ trong bộ nhớ. Toán tử `&x` trả về địa chỉ bắt đầu của đối tượng đó.

**Bước 2 – Khai báo con trỏ:** Câu lệnh `uint32_t *ptr = &x;` gồm bốn thành phần rõ ràng:
- `uint32_t`: kiểu dữ liệu của đối tượng đích mà con trỏ sẽ đọc/ghi (quy định kích thước truy xuất là 4 byte).
- `*` (trong khai báo): xác nhận `ptr` là biến con trỏ.
- `ptr`: bản thân biến con trỏ (trên ARM Cortex-M4 32-bit, mọi con trỏ đều chiếm **4 byte** để lưu đủ địa chỉ 32-bit).
- `&x`: giá trị địa chỉ gán ban đầu cho `ptr`.

**Bước 3 – Phân biệt ba biểu thức `ptr`, `&ptr` và `*ptr`:**

| Biểu thức | Ý nghĩa chính xác | Ví dụ minh họa (theo Hình 3.4) |
|:---:|:---|:---|
| **`ptr`** | Giá trị **địa chỉ đích** đang lưu bên trong biến con trỏ | `0x2000 0004` (địa chỉ của `x`) |
| **`&ptr`** | Địa chỉ của **chính biến con trỏ `ptr`** trong bộ nhớ | `0x2000 000C` |
| **`*ptr`** | **Nội dung đối tượng** tại địa chỉ mà `ptr` đang trỏ tới (giải tham chiếu) | `10` (chính là giá trị của `x`) |

*Bảng 3.5 – Phân biệt ba biểu thức cơ bản khi thao tác với con trỏ.*

### 3.5.2 Thay đổi dữ liệu, chuyển hướng con trỏ và truyền con trỏ vào hàm

**Bước 4 – Phân biệt thay đổi dữ liệu (`*ptr = ...`) và chuyển hướng trỏ (`ptr = ...`):** Quan sát **Hình 3.4** (lưu ý các địa chỉ `0x2000 0004`, `0x2000 0008`, `0x2000 000C` là **địa chỉ minh họa** để dễ hình dung; thực tế vị trí biến cục bộ do trình biên dịch và Stack quyết định).

<div align="center">

![Nguyên lý biến con trỏ trong bộ nhớ SRAM, phép gán và truyền con trỏ vào hàm](assets/ch03/fig_03_3_pointer_memory_basics.png)

*Hình 3.4 – Nguyên lý biến con trỏ trên bộ nhớ SRAM minh họa (A), phân biệt phép thay đổi dữ liệu `*ptr = 25` với phép chuyển hướng `ptr = &y` (B), và cơ chế truyền con trỏ vào hàm để tác động trực tiếp lên ô nhớ gốc (C).*

</div>

Phép gán `*ptr = 25U;` giữ nguyên hướng trỏ của `ptr` nhưng ghi đè `25` vào ô nhớ của `x`. Ngược lại, phép gán `ptr = &y;` chỉ đổi địa chỉ lưu bên trong `ptr` sang `y` mà không làm thay đổi giá trị của `x`.

**Bước 5 – Truyền tham trị so với truyền con trỏ vào hàm:** Trong lập trình driver nhúng, hàm cấu hình cần ghi thay đổi vào biến gốc hoặc thanh ghi gốc của người gọi. Xét đối chiếu hai hàm dưới đây:

```c
/* Truyền tham trị (Pass-by-Value): chỉ sửa bản sao cục bộ, KHÔNG đổi biến gốc */
void Set_Value(uint32_t value) {
    value = 100U;
}

/* Truyền địa chỉ qua con trỏ (Pass-by-Pointer): ghi trực tiếp vào ô nhớ gốc */
void Set_Value_By_Pointer(uint32_t *pValue) {
    *pValue = 100U;
}

void Pointer_Basic_Demo(void) {
    uint32_t x = 10U;
    uint32_t y = 20U;
    uint32_t *ptr = &x;

    *ptr = 15U;               /* Đổi dữ liệu tại đích -> x trở thành 15 */
    ptr  = &y;                /* Chuyển hướng con trỏ sang y -> x vẫn là 15 */

    Set_Value(x);             /* Sau dòng này, x VẪN là 15 */
    Set_Value_By_Pointer(&x); /* Sau dòng này, x đổi thành 100 */
}
```

Khi đã hiểu cơ chế truyền con trỏ để sửa trực tiếp ô nhớ đích, ta có đủ nền tảng để tiếp cận từ khóa `volatile` và kỹ thuật ép kiểu địa chỉ thanh ghi phần cứng.

---

## 3.6 Từ khóa `volatile`, `const` và truy cập bộ nhớ

### 3.6.1 Bản chất chuẩn xác của từ khóa `volatile`

Trong ngôn ngữ C, **`volatile`** là một bộ chỉ định kiểu (*type qualifier*) gửi yêu cầu trực tiếp tới trình biên dịch: **phải bảo toàn đầy đủ các lần truy cập đọc/ghi quan sát được đến đối tượng `volatile` theo đúng thứ tự trong chương trình C, không được tùy tiện loại bỏ, gộp hoặc giữ lại giá trị cũ trong thanh ghi CPU như đối với biến thông thường**.

> [!IMPORTANT] **Hiểu đúng về `volatile` và giới hạn của nó:**
> - `volatile` điều khiển **hành vi tối ưu hóa của trình biên dịch**, không phải cơ chế tắt bộ nhớ đệm phần cứng (CPU Cache).
> - `volatile` **không bảo đảm tính nguyên tử (Atomicity)**: biểu thức như `flag++` hay `reg |= mask` vẫn gồm chuỗi nhiều lệnh *đọc – sửa – ghi* và vẫn có thể bị ngắt xen ngang làm hỏng dữ liệu.
> - `volatile` **không tạo cơ chế đồng bộ đa luồng** và không thay thế được đoạn găng khóa ngắt (`__disable_irq()`), thanh ghi ghi nguyên tử (`BSRR`) hay Mutex/Semaphore trong RTOS.

Ba tình huống cần dùng `volatile` trong lập trình STM32:
1. **Thanh ghi ngoại vi (Memory-Mapped I/O):** Giá trị trong `GPIOA->IDR`, `USART1->SR`, `TIM6->CNT` thay đổi bởi mạch phần cứng ngoài tầm quan sát của trình biên dịch.
2. **Biến chia sẻ giữa trình phục vụ ngắt (ISR) và luồng `main()`:** Hàm ngắt kích hoạt bất đồng bộ, nằm ngoài luồng gọi tuần tự của `main()`.
3. **Biến cờ trạng thái chia sẻ giữa các tác vụ:** Vẫn cần kết hợp thêm cơ chế đồng bộ thích hợp (Mutex, Atomic, Critical Section) khi có thao tác đọc–sửa–ghi hoặc cấu trúc nhiều trường.

### 3.6.2 Ví dụ phân tích tối ưu hóa và kiểm chứng bằng Disassembly

Xét hai phiên bản hàm chờ cờ sự kiện được cập nhật bởi một hàm ngắt nút nhấn:

```c
/* Phiên bản A: KHÔNG có volatile */
uint8_t flag_normal = 0U;
void Wait_Normal(void) {
    while (flag_normal == 0U) { }
}

/* Phiên bản B: CÓ từ khóa volatile */
volatile uint8_t flag_vol = 0U;
void Wait_Volatile(void) {
    while (flag_vol == 0U) { }
}
```

Khi biên dịch ở mức tối ưu hóa cao (như `-O2`), vì thân vòng lặp `Wait_Normal()` không có câu lệnh nào ghi vào `flag_normal`, trình biên dịch có thể sinh mã máy chỉ đọc `flag_normal` **một lần duy nhất** trước vòng lặp rồi nhảy quẩn vô hạn ngay cả khi ISR đã ghi `flag_normal = 1U`. Một dạng mã hợp ngữ **có thể sinh ra** *(mã cụ thể phụ thuộc trình biên dịch GCC/ArmClang, phiên bản và cờ tối ưu)* minh họa sự khác biệt này:

```assembly
; Dạng mã có thể sinh ra với Wait_Normal ở mức -O2 (chỉ đọc 1 lần):
LDRB  R0, [R1]          ; Đọc flag_normal một lần duy nhất
CMP   R0, #0
LOOP_A:
BEQ   LOOP_A            ; Kẹt vô hạn nếu R0 == 0, không bao giờ đọc lại bộ nhớ!

; Dạng mã có thể sinh ra với Wait_Volatile ở mức -O2 (bảo toàn lệnh đọc mỗi vòng):
LOOP_B:
LDRB  R0, [R1]          ; Bảo toàn lệnh đọc lại đối tượng volatile mỗi chu kỳ lặp
CMP   R0, #0
BEQ   LOOP_B            ; Thoát ngay khi ISR cập nhật flag_vol = 1
```

> [!TIP] **Thí nghiệm Debugger bắt buộc (C3-11 & C3-12):**
> Sinh viên biên dịch hai hàm `Wait_Normal()` và `Wait_Volatile()` ở hai mức tối ưu **`-O0`** và **`-O2`**, mở cửa sổ **Disassembly** trên Keil MDK hoặc STM32CubeIDE, đối chiếu lệnh `LDRB` trong vòng lặp và giải thích vì sao `volatile` ngăn được lỗi vòng lặp vô hạn nhưng vẫn không làm `flag_vol++` trở thành thao tác nguyên tử.

### 3.6.3 Kết hợp `const`, `volatile` và con trỏ

Khi đọc tệp tiêu đề chuẩn CMSIS (`core_cm4.h`, `stm32f407xx.h`), người học sẽ gặp thường xuyên các macro `__I` (`volatile const`), `__O` (`volatile`) và `__IO` (`volatile`) kết hợp với con trỏ. Quy tắc đọc nhanh là đọc **từ tên biến sang trái**:

| Cách khai báo | Ý nghĩa chính xác | Trường hợp áp dụng trong CMSIS / Driver |
|:---|:---|:---|
| `uint32_t *p` | Con trỏ thông thường trỏ tới dữ liệu `uint32_t` thay đổi được | Con trỏ làm việc với biến/mảng RAM bình thường. |
| `const uint32_t *p` | Không được ghi sửa dữ liệu đích thông qua con trỏ `p` | Truyền mảng hằng hoặc bảng tra cứu vào hàm chỉ đọc. |
| `volatile uint32_t *p` | Đối tượng đích là `volatile`; bản thân `p` có thể đổi địa chỉ trỏ | Con trỏ duyệt qua nhiều thanh ghi ngoại vi liên tiếp. |
| `uint32_t * const p` | Địa chỉ lưu trong `p` cố định; dữ liệu tại đích thay đổi được | Con trỏ cố định gắn với một bộ đệm RAM duy nhất. |
| `volatile uint32_t * const p` | **Địa chỉ `p` cố định** và **đối tượng tại đích là `volatile`** | Gắn cố định một con trỏ vào đúng địa chỉ một thanh ghi phần cứng. |

*Bảng 3.6 – Phân biệt năm dạng khai báo kết hợp `const`, `volatile` và con trỏ.*

Ví dụ:

```c
volatile uint32_t * const pGPIOA_ODR = (volatile uint32_t *)0x40020014UL;
```

Ở khai báo trên, `pGPIOA_ODR` luôn cố định trỏ tới địa chỉ `0x4002 0014` (trình biên dịch báo lỗi nếu ta vô tình viết `pGPIOA_ODR = ...`), nhưng nội dung thanh ghi tại địa chỉ đó (`*pGPIOA_ODR`) vẫn đọc/ghi được và được bảo vệ bằng `volatile`.

---

### 3.6.4 Những điều `volatile` KHÔNG bảo đảm

Cần phân biệt rõ ba vấn đề thường bị nhầm lẫn:

1. **Tính khả kiến đối với trình biên dịch:** `volatile` yêu cầu trình biên dịch không loại bỏ hoặc tùy tiện gộp các lần truy cập volatile theo cách làm thay đổi ngữ nghĩa quan sát phần cứng.
2. **Tính nguyên tử (*atomicity*):** `volatile` không bảo đảm một chuỗi thao tác đọc–sửa–ghi là không thể bị ngắt giữa chừng. Ngay cả khi đọc/ghi một biến 8-bit hoặc 32-bit được căn chỉnh thường là một lệnh đơn trên Cortex-M4, chuỗi `if (flag) flag = 0;` vẫn gồm nhiều thao tác và có thể làm mất sự kiện mới.
3. **Đồng bộ và thứ tự giữa nhiều luồng thực thi:** `volatile` không thay thế cơ chế bảo vệ vùng găng, hàng rào bộ nhớ hoặc cấu trúc đồng bộ phù hợp. Trong phạm vi học phần, với biến sự kiện dùng chung giữa ISR và `main()`, phải xác định rõ sự kiện có được phép gộp hay không; nếu cần đọc–xóa nguyên tử, dùng vùng găng ngắn có lưu/khôi phục trạng thái ngắt.

Ví dụ cờ nhị phân chỉ biểu diễn “ít nhất một sự kiện đã xảy ra”; nhiều sự kiện đến trước khi `main()` xử lý có thể bị gộp thành một. Nếu cần đếm số lần, dùng bộ đếm có kích thước phù hợp và bảo vệ thao tác đọc–xóa; nếu cần giữ dữ liệu từng sự kiện, dùng hàng đợi vòng có kiểm tra đầy/rỗng.

> **Quy tắc thực hành:** Không thêm `volatile` một cách máy móc cho mọi biến. Chỉ dùng khi đối tượng có thể thay đổi ngoài luồng điều khiển mà trình biên dịch đang phân tích, chẳng hạn thanh ghi ngoại vi hoặc biến chia sẻ ISR–main; sau đó vẫn phải thiết kế đồng bộ riêng.


## 3.7 Truy cập thanh ghi bằng con trỏ địa chỉ tuyệt đối

Khác với biến trên SRAM phải lấy địa chỉ bằng `&x`, mỗi thanh ghi ngoại vi của STM32F407 có địa chỉ vật lý cố định theo bảng *Memory Map* của RM0090 — ví dụ thanh ghi xuất dữ liệu `GPIOA_ODR` nằm tại `0x4002 0014` (`Base 0x4002 0000 + Offset 0x14`).

<div align="center">

![Từ hằng số địa chỉ đến điều khiển chân phần cứng bằng con trỏ ép kiểu](assets/ch03/fig_03_4_pointer_to_hardware_reg.png)

*Hình 3.5 – Quy trình 4 bước chuyển hằng địa chỉ hợp lệ `0x4002 0014` thành con trỏ `volatile uint32_t *` để thao tác thanh ghi `GPIOA_ODR` điều khiển chân `PA6`.*

</div>

Vì `0x40020014UL` ban đầu chỉ là một hằng nguyên 32-bit, ta ép kiểu thành con trỏ `volatile uint32_t *` rồi giải tham chiếu bằng `*`:

```c
#define GPIOA_ODR_ADDR   (0x40020014UL)   /* Địa chỉ xác minh theo RM0090 Rev 21 */

/* Cách 1: Con trỏ hằng trỏ tới thanh ghi volatile */
volatile uint32_t * const pGPIOA_ODR = (volatile uint32_t *)GPIOA_ODR_ADDR;
*pGPIOA_ODR |=  (1UL << 6);               /* Đặt bit 6 = 1 -> mức HIGH (3,3 V) trên PA6 */
*pGPIOA_ODR &= ~(1UL << 6);               /* Xóa bit 6 = 0 -> mức LOW  (0 V)   trên PA6 */

/* Cách 2: Đóng gói bằng macro giải tham chiếu */
#define MY_GPIOA_ODR     (*((volatile uint32_t *)GPIOA_ODR_ADDR))
MY_GPIOA_ODR |= (1UL << 6);
```

> [!WARNING] **Hai nguyên tắc an toàn khi thao tác qua địa chỉ tuyệt đối:**
> 1. **Chỉ truy cập địa chỉ đã xác minh trong RM0090:** Tuyệt đối không đọc/ghi thử vào địa chỉ tùy ý hoặc vùng Reserved vì có thể gây ngoại lệ `BusFault`/`HardFault` hoặc làm treo ngoại vi.
> 2. **Hiểu rõ bản chất đọc–sửa–ghi (Read-Modify-Write):** Câu lệnh `*pGPIOA_ODR |= (1UL << 6);` không phải một lệnh ghi đơn lẻ mà gồm 3 bước (đọc thanh ghi, sửa bit, ghi lại). Thao tác ghi vào `ODR` làm thay đổi mức logic ngõ ra theo đặc tính điện và thời gian đáp ứng của chân I/O. Với một số thanh ghi cờ có tác dụng phụ khi đọc/ghi, không dùng `|=`; riêng với GPIO, khi chỉ cần đặt hoặc xóa một chân độc lập, ta ưu tiên thanh ghi `BSRR` (học chi tiết ở Chương 4) để tránh Read-Modify-Write trên `ODR`.

---

## 3.8 Ánh xạ thanh ghi bằng cấu trúc `struct` và CMSIS-Device

Khai báo rời rạc hàng trăm macro địa chỉ tuyệt đối rất dễ nhầm lẫn và khó bảo trì. Chuẩn **CMSIS-Device** (`stm32f407xx.h`) đóng gói toàn bộ nhóm thanh ghi của mỗi ngoại vi vào một `struct` trong ngôn ngữ C rồi ánh xạ lên địa chỉ cơ sở phần cứng. Cần phân biệt rõ bốn thành phần trong biểu thức `GPIOA->ODR`:
- `struct`: từ khóa định nghĩa kiểu dữ liệu bản ghi của ngôn ngữ C (bản thân ngôn ngữ C không tự biết địa chỉ thanh ghi STM32).
- `GPIO_TypeDef`: tên kiểu cấu trúc do tệp `stm32f407xx.h` của **CMSIS-Device** định nghĩa mô tả bố trí 10 thanh ghi GPIO.
- `GPIOA`: macro con trỏ ép kiểu `((GPIO_TypeDef *)GPIOA_BASE)` trỏ tới địa chỉ cơ sở `0x4002 0000`.
- `->`: toán tử truy cập thành viên của `struct` thông qua con trỏ.

### 3.8.1 Cấu trúc thanh ghi liền kề và kiểm chứng bằng `offsetof`

Theo RM0090 Rev 21 (Chương 8, Bảng 40), 10 thanh ghi của cổng GPIO đều rộng 32 bit và nằm liên tiếp nhau cách đều đúng `+0x04` byte (`0x00` đến `0x24`), như minh họa trên **Hình 3.6**.

<div align="center">

![Ánh xạ cấu trúc GPIO_TypeDef lên không gian địa chỉ thanh ghi GPIOA](assets/ch03/fig_03_5_gpio_struct_memory_map.png)

*Hình 3.6 – Ánh xạ từng thành viên của cấu trúc thanh ghi GPIO (4 byte/thành viên) lên không gian địa chỉ phần cứng của `GPIOA` (`0x4002 0000` – `0x4002 0024`) theo RM0090.*

</div>

Khi tự viết cấu trúc mô phỏng để học cơ chế ánh xạ, ta dùng tiền tố **`MY_`** (`MY_GPIO_TypeDef`, `MY_GPIOA`) để **không xung đột tên** với `GPIO_TypeDef`/`GPIOA` đã có sẵn trong `stm32f4xx.h`. Đồng thời, mọi cấu trúc ánh xạ thanh ghi đều nên được **kiểm chứng tĩnh ngay lúc biên dịch** bằng `sizeof`, `offsetof` (`<stddef.h>`) và `_Static_assert` (chuẩn C11):

```c
#include <stddef.h>
#include <stdint.h>

/* Cấu trúc tự định nghĩa minh họa cơ chế ánh xạ (dùng tiền tố MY_ tránh trùng stm32f4xx.h) */
typedef struct {
    volatile uint32_t MODER;    /* Offset: 0x00 */
    volatile uint32_t OTYPER;   /* Offset: 0x04 */
    volatile uint32_t OSPEEDR;  /* Offset: 0x08 */
    volatile uint32_t PUPDR;    /* Offset: 0x0C */
    volatile uint32_t IDR;      /* Offset: 0x10 */
    volatile uint32_t ODR;      /* Offset: 0x14 */
    volatile uint32_t BSRR;     /* Offset: 0x18 */
    volatile uint32_t LCKR;     /* Offset: 0x1C */
    volatile uint32_t AFR[2];   /* Offset: 0x20 - 0x24 (AFRL và AFRH) */
} MY_GPIO_TypeDef;

/* Kiểm chứng độ lệch và kích thước ngay lúc biên dịch */
_Static_assert(offsetof(MY_GPIO_TypeDef, ODR) == 0x14U, "Sai offset thanh ghi ODR!");
_Static_assert(offsetof(MY_GPIO_TypeDef, AFR) == 0x20U, "Sai offset thanh ghi AFR!");
_Static_assert(sizeof(MY_GPIO_TypeDef) == 0x28U,        "Sai tong kich thuoc struct GPIO!");

#define MY_GPIOA  ((MY_GPIO_TypeDef *)0x40020000UL)

/* Trong dự án thật khi đã #include "stm32f4xx.h", dùng trực tiếp định nghĩa chuẩn CMSIS-Device:
 * GPIOA->BSRR = (1UL << 6);
 * uint32_t state = GPIOA->IDR;
 */
```

### 3.8.2 Trường `Reserved` giữ đúng độ lệch và phân biệt với Padding của Compiler

Trên nhiều ngoại vi (như khối `RCC` bắt đầu tại `0x4002 3800`), giữa các thanh ghi chức năng có các khoảng trống không sử dụng trong bản đồ địa chỉ RM0090 (**Hình 3.7**). Cần phân biệt rõ hai khái niệm khác nhau:
- **Padding của trình biên dịch (*Compiler padding*):** Các byte đệm ẩn mà trình biên dịch có thể tự chèn giữa các thành viên có kích thước khác nhau (ví dụ `uint8_t` đứng trước `uint32_t`) để bảo đảm căn chỉnh bộ nhớ (*alignment*).
- **Trường `Reserved` khai báo tường minh:** Các thành viên giả như `uint32_t RESERVED0;` hoặc `uint32_t RESERVED1[2];` do người thiết kế cấu trúc **chủ động khai báo** nhằm lấp đúng vùng địa chỉ trống của phần cứng để thanh ghi đứng sau rơi khớp đúng Offset.

<div align="center">

![Vai trò trường Reserved trong cấu trúc ánh xạ thanh ghi RCC](assets/ch03/fig_03_6_rcc_padding_memory_map.png)

*Hình 3.7 – Bản đồ thanh ghi khối RCC (`0x4002 3800` – `0x4002 3830`) minh họa vai trò trường khai báo tường minh `RESERVED0` và `RESERVED1[2]` để căn chỉnh đúng độ lệch `+0x30` của `RCC_AHB1ENR`.*

</div>

```c
typedef struct {
    volatile uint32_t CR;            /* Offset: 0x00 */
    volatile uint32_t PLLCFGR;       /* Offset: 0x04 */
    volatile uint32_t CFGR;          /* Offset: 0x08 */
    volatile uint32_t CIR;           /* Offset: 0x0C */
    volatile uint32_t AHB1RSTR;      /* Offset: 0x10 */
    volatile uint32_t AHB2RSTR;      /* Offset: 0x14 */
    volatile uint32_t AHB3RSTR;      /* Offset: 0x18 */
    uint32_t RESERVED0;              /* Offset: 0x1C (Trường Reserved 4 byte) */
    volatile uint32_t APB1RSTR;      /* Offset: 0x20 */
    volatile uint32_t APB2RSTR;      /* Offset: 0x24 */
    uint32_t RESERVED1[2];           /* Offset: 0x28 - 0x2C (Trường Reserved 8 byte) */
    volatile uint32_t AHB1ENR;       /* Offset: 0x30 (Khớp chính xác 0x4002 3830) */
} MY_RCC_TypeDef;

_Static_assert(offsetof(MY_RCC_TypeDef, AHB1ENR) == 0x30U, "Sai offset RCC_AHB1ENR!");
#define MY_RCC  ((MY_RCC_TypeDef *)0x40023800UL)
```

### 3.8.3 Cơ chế giải mã toán tử mũi tên `->`

Khi viết `GPIOA->ODR` (hoặc `MY_GPIOA->ODR`), trình biên dịch không tìm chuỗi tên `"ODR"` lúc chạy mà cộng tĩnh địa chỉ cơ sở với độ lệch thành viên ngay lúc biên dịch (`0x4002 0000 + 0x14 = 0x4002 0014`), rồi sinh lệnh truy xuất bộ nhớ tương ứng qua bus AHB1 (**Hình 3.8**). Cách tổ chức này vừa tường minh theo tên thanh ghi của RM0090, vừa không tốn thêm RAM cho biến con trỏ trung gian.

<div align="center">

![Cơ chế giải mã địa chỉ của toán tử mũi tên trong CMSIS](assets/ch03/fig_03_7_pointer_arrow_decode.png)

*Hình 3.8 – Cơ chế giải mã địa chỉ của toán tử mũi tên (`->`) từ mã nguồn C chuẩn CMSIS-Device xuống lệnh đọc/ghi thanh ghi phần cứng trên bus AHB1.*

</div>

---

## 3.9 Tính toán địa chỉ thanh ghi từ Base Address và Offset

Khi tra cứu tài liệu **RM0090 Rev 21**, ta áp dụng trực tiếp công thức gọn dùng xuyên suốt giáo trình:

$$\text{Register Address} = \text{Peripheral Base Address} + \text{Register Offset}$$

Ví dụ, với `GPIOA_BASE = 0x4002 0000` (bảng *Memory Map*, Chương 2 RM0090) và độ lệch `ODR = 0x14` (bảng *GPIO Register Map*, Chương 8 RM0090):

$$\text{Địa chỉ GPIOA ODR} = \text{0x4002 0000} + \text{0x14} = \text{0x4002 0014}$$

Để hiểu nguồn gốc của chính giá trị `Peripheral Base Address` bên trong tệp `stm32f407xx.h`, **Hình 3.9** phân rã theo mô hình phân cấp 4 tầng từ không gian 4 GB → vùng `Peripherals` (`0x4000 0000`) → trục bus (`AHB1`/`APB1`/`APB2`) → khối ngoại vi → từng thanh ghi cụ thể. Khi đã tra được `Peripheral Base Address` từ **Bảng 3.7**, ta chỉ cần cộng trực tiếp `Register Offset` mà không phải cộng lại cả 4 tầng.

<div align="center">

![Phóng to 4 cấp bản đồ địa chỉ ngoại vi STM32F407 từ không gian nhớ 4 GB đến RCC và GPIOA](assets/ch03/fig_03_8_periph_address_hierarchy.png)

*Hình 3.9 – Phóng to 4 tầng bản đồ bộ nhớ STM32F407 (RM0090): Không gian 4 GB → vùng `Peripherals` (`PERIPH_BASE`) → trục bus `AHB1` → bảng thanh ghi chi tiết của `RCC` (`0x4002 3800`) và `GPIOA` (`0x4002 0000`).*

</div>

| Trục Bus | Base Address của Bus | Ngoại vi | Offset so với Bus | Base Address của ngoại vi |
|:---:|:---:|:---:|:---:|:---:|
| **AHB1** | `0x4002 0000` | **GPIOA** | `+ 0x0000` | **`0x4002 0000`** |
| **AHB1** | `0x4002 0000` | **GPIOB** | `+ 0x0400` | **`0x4002 0400`** |
| **AHB1** | `0x4002 0000` | **GPIOC** | `+ 0x0800` | **`0x4002 0800`** |
| **AHB1** | `0x4002 0000` | **GPIOD** | `+ 0x0C00` | **`0x4002 0C00`** |
| **AHB1** | `0x4002 0000` | **GPIOE** | `+ 0x1000` | **`0x4002 1000`** |
| **AHB1** | `0x4002 0000` | **RCC**   | `+ 0x3800` | **`0x4002 3800`** |
| **APB1** | `0x4000 0000` | **TIM2**  | `+ 0x0000` | **`0x4000 0000`** |
| **APB1** | `0x4000 0000` | **USART2**| `+ 0x4400` | **`0x4000 4400`** |
| **APB2** | `0x4001 0000` | **TIM1**  | `+ 0x0000` | **`0x4001 0000`** |
| **APB2** | `0x4001 0000` | **USART1**| `+ 0x1000` | **`0x4001 1000`** |
| **APB2** | `0x4001 0000` | **ADC1**  | `+ 0x2000` | **`0x4001 2000`** |

*Bảng 3.7 – Tra cứu nhanh Base Address các khối ngoại vi tiêu biểu trên STM32F407 theo RM0090 Rev 21 *(các dòng `USART1/2`, `ADC1` chỉ dùng để minh họa cách tra bảng Memory Map; nội dung lập trình ngoại vi này thuộc Giai đoạn 3).*

---

## 3.10 Các phép toán bit và thao tác trường bit (Bit Field)

Một thanh ghi 32-bit của STM32F407 chứa nhiều bit hoặc nhóm bit điều khiển các chân/tính năng khác nhau. Nếu dùng phép gán trực tiếp `GPIOA->MODER = (1U << 12);`, toàn bộ 30 bit còn lại (bao gồm cả cấu hình chân SWD `PA13/PA14`) sẽ bị xóa về `0`. Vì vậy ta phải dùng kỹ thuật **mặt nạ bit (*Bit-masking*)** để chỉ tác động đúng bit mục tiêu.

### 3.10.1 Sáu phép thao tác bit và trường bit chuẩn

| STT | Phép thao tác | Cú pháp chuẩn C (kiểu không dấu) | Mục đích & Ví dụ áp dụng |
|:-:|:---|:---|:---|
| **a** | **Đặt 1 bit (SET)** | `reg \|= (1U << bit);` | Bật xung `GPIOA`: `RCC->AHB1ENR \|= (1U << 0);` |
| **b** | **Xóa 1 bit (CLEAR)** | `reg &= ~(1U << bit);` | Chọn Push-Pull cho `PA6`: `GPIOA->OTYPER &= ~(1U << 6);` |
| **c** | **Đảo 1 bit (TOGGLE)** | `reg ^= (1U << bit);` | Đảo nhanh mức logic trong ví dụ đơn giản: `GPIOA->ODR ^= (1U << 6);` *(lưu ý là phép đọc–sửa–ghi)* |
| **d** | **Kiểm tra 1 bit (CHECK)** | `if ((reg & (1U << bit)) != 0U)` | Đọc nút `WK_UP` (`PA0`): `if ((GPIOA->IDR & (1U << 0)) != 0U)` |
| **e** | **Xóa trường nhiều bit** | `reg &= ~(mask << pos);` | Xóa trường 2-bit `PA6` trong `MODER`: `GPIOA->MODER &= ~(3U << 12);` |
| **f** | **Cập nhật trường bit** | `reg = (reg & ~(mask << pos)) \| ((val & mask) << pos);` | Xóa trường cũ rồi nạp giá trị mới trong cùng biểu thức chuẩn (giống macro `MODIFY_REG` của HAL) |

*Bảng 3.8 – Sáu phép toán bit và trường bit nền tảng dùng xuyên suốt các chương ngoại vi STM32.*

### 3.10.2 Cấu hình trường nhiều bit (`Bit Field`): Giải mã `GPIOA->MODER` cho chân `PA6`

Các thanh ghi như `MODER`, `OSPEEDR`, `PUPDR` sử dụng **2 bit liên tiếp** cho mỗi chân `Pin` (`0..15`). Bốn mã nhị phân của trường 2-bit trong `MODER` quy định chế độ chân: `00` (Input), `01` (General-purpose Output), `10` (Alternate Function), `11` (Analog).

Vị trí bắt đầu trường bit của chân thứ `Pin` được tính theo công thức:

$$\text{Position} = \text{Pin} \times 2$$

Với chân **`PA6`** ($\text{Pin} = 6$):
- Vị trí trường bit: $\text{Position} = 6 \times 2 = 12$ → trường 2-bit nằm tại **`MODER[13:12]`**.
- Mặt nạ 2 bit: `3U` (`0b11`) dịch trái 12 bit → `3U << 12` (`0x0000 3000`).
- Quy trình hai bước bắt buộc (**Hình 3.10**): xóa sạch trường `[13:12]` về `00` trước, rồi mới nạp mã `01` (`Output`) để tránh tình huống trường cũ đang là `10` (`AF`) bị OR thành `11` (`Analog`)!

```c
GPIOA->MODER &= ~(3U << (6U * 2U));   /* Bước 1: Xóa sạch bit [13:12] về 00, giữ nguyên 30 bit khác */
GPIOA->MODER |=  (1U << (6U * 2U));   /* Bước 2: Ghi mã 01 (Output) vào bit [13:12] */
```

<div align="center">

![Minh họa 4 bước xóa và nạp trường 2-bit MODER[13:12] của chân PA6 trên thanh ghi 32-bit](assets/ch03/fig_03_10_bit_field_moder_pa6.png)

*Hình 3.10 – Quá trình xóa và cập nhật trường 2-bit `MODER[13:12]` của chân `PA6` trên thanh ghi 32-bit `GPIOA->MODER` mà vẫn bảo toàn nguyên vẹn 30 bit còn lại.*

</div>

> [!CAUTION] **Không phải mọi thanh ghi đều dùng `|=` hoặc `&= ~` an toàn:**
> - **Thanh ghi xóa cờ bằng cách ghi 1 (`W1C` / `rc_w1`):** Ví dụ `EXTI->PR` ở Chương 6. Nếu viết `EXTI->PR |= (1U << 3);`, CPU sẽ đọc mọi cờ khác đang bằng `1` rồi ghi trả `1` khiến các ngắt đang chờ khác bị xóa oan. Với thanh ghi `W1C`, bắt buộc gán trực tiếp `EXTI->PR = (1U << 3);`.
> - **Thanh ghi SET/RESET độc lập (`BSRR`):** Trong Chương 4, ghi trực tiếp `GPIOA->BSRR = (1U << 6);` hoặc `GPIOA->BSRR = (1U << 22);` thực hiện bằng một lệnh ghi đơn không cần đọc–sửa–ghi `ODR`.

---

## 3.11 Tổ chức chương trình nhiều mô-đun (`.h` và `.c`)

Khi dự án tăng lên nhiều ngoại vi (LED, nút nhấn, Timer, UART), viết dồn toàn bộ mã vào `main.c` khiến chương trình khó đọc, khó gỡ lỗi và không thể tái sử dụng. Một dự án C nhúng chuẩn được tổ chức theo các nguyên tắc sau:

1. **Phân biệt khai báo (*Declaration*) và định nghĩa (*Definition*):** Khai báo nguyên mẫu hàm `void LED_Init(void);` chỉ báo cho trình biên dịch biết tên, tham số và kiểu trả về; còn định nghĩa hàm chứa phần thân mã thực thi và chỉ được xuất hiện **một lần duy nhất** trong dự án.
2. **Vai trò cặp tệp `.h` và `.c`:** Tệp tiêu đề (`.h` – *Header*) công bố giao diện của mô-đun (nguyên mẫu hàm, kiểu `struct`, hằng `#define`); tệp nguồn (`.c` – *Source*) chứa phần cài đặt chi tiết và các biến nội bộ (`static`).
3. **Cơ chế tiền xử lý `#include` và Header Guard:** Khi biên dịch một tệp `.c`, bộ tiền xử lý sao chép nguyên văn nội dung tệp `.h` vào tệp `.c` đó tạo thành một **đơn vị biên dịch (*Translation Unit*)** độc lập. **Header Guard** (`#ifndef / #define / #endif`) có tác dụng **ngăn nội dung cùng một tệp `.h` bị chèn lặp lại nhiều lần trong cùng một đơn vị biên dịch** (chẳng hạn khi `main.c` nạp cả `app.h` và `led.h`, mà `app.h` lại nạp `led.h`), giúp tránh lỗi biên dịch định nghĩa trùng kiểu dữ liệu — chứ không phải để ngăn nhiều tệp `.c` khác nhau cùng dùng một tệp `.h`.
4. **Phân biệt biến `global`, `static` cấp file và `extern`:**
   - Định nghĩa biến toàn cục (cấp phát RAM duy nhất 1 lần trong tệp `.c`): `uint32_t g_counter = 0U;`
   - Khai báo tham chiếu trong tệp `.h` để tệp `.c` khác truy cập: `extern uint32_t g_counter;`
   - Biến nội bộ chỉ dùng riêng trong một tệp `.c`: `static uint32_t s_private_state = 0U;`
   - *Khuyến nghị thiết kế:* Hạn chế chia sẻ biến toàn cục tràn lan qua `extern`; nên giữ biến là `static` trong tệp `.c` và cung cấp hàm giao tiếp (`Get`/`Set`) trong tệp `.h`.
5. **Quá trình biên dịch (*Compile*) và liên kết (*Link*):** Trình biên dịch dịch độc lập từng tệp `.c` thành tệp đối tượng `.o`; sau đó bộ liên kết (*Linker*) ghép toàn bộ các tệp `.o`, mã khởi động `startup_stm32f407xx.s` và phân bổ địa chỉ bộ nhớ theo *Linker Script* để tạo tệp firmware `.elf`/`.hex` (**Hình 3.11**).

<div align="center">

![Sơ đồ tổ chức dự án đa mô-đun gồm main.c, led.c/h, button.c/h qua quá trình Compile và Link](assets/ch03/fig_03_11_modular_compile_link.png)

*Hình 3.11 – Sơ đồ tổ chức dự án nhúng đa mô-đun (`main.c`, `led.h/.c`, `button.h/.c`), cơ chế tiền xử lý `#include` và quy trình biên dịch độc lập – liên kết tạo tệp firmware.*

</div>

---

## 3.12 Ví dụ tổng hợp Bare-metal trên STM32F407 (4 cấp độ tăng tiến)

Các ví dụ dưới đây sử dụng trực tiếp tệp tiêu đề chuẩn **CMSIS-Device** (`#include "stm32f4xx.h"`) trên **Kit F4VE** (`LED1 = PA6`, `LED2 = PA7` tích cực mức thấp Active-Low; `WK_UP = PA0` tích cực mức cao Active-High). Để tránh bước nhảy quá lớn, bài toán được tách dần thành 4 cấp độ.

### 3.12.1 Cấp độ 1 – Điều khiển một LED (`PA6`) bằng thao tác bit và `BSRR`

Tập trung vào 3 thao tác tối thiểu: cấp xung clock (kèm lệnh đọc lại `(void)RCC->AHB1ENR;` bảo đảm đồng bộ trễ bus theo RM0090), nạp sẵn mức tắt `HIGH` qua `BSRR` trước khi đổi chế độ để tránh nháy LED giả, rồi cấu hình trường 2-bit `MODER[13:12] = 01`:

```c
#include "stm32f4xx.h"

int main(void) {
    /* 1. Bật clock cho GPIOA (Bit 0 của RCC_AHB1ENR) và đọc lại để đồng bộ bus */
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    /* 2. Nạp sẵn mức HIGH (tắt LED1 Active-Low) qua BSRR bit 6 (BS6) trước khi đổi sang Output */
    GPIOA->BSRR = (1UL << 6);

    /* 3. Cấu hình PA6 làm General-Purpose Output (MODER[13:12] = 01) và Push-Pull (OTYPER6 = 0) */
    GPIOA->MODER  &= ~(3UL << (6U * 2U));
    GPIOA->MODER  |=  (1UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6);

    /* 4. Bật sáng LED1 bằng cách kéo PA6 xuống LOW qua BSRR bit 22 (BR6 = 6 + 16) */
    GPIOA->BSRR = (1UL << (6U + 16U));

    while (1) { }
}
```

### 3.12.2 Cấp độ 2 – Đọc trạng thái nút nhấn `WK_UP` (`PA0`) từ thanh ghi `IDR`

Đọc mức logic trên chân `PA0` bằng phép AND với mặt nạ `(1UL << 0)` và lưu vào biến `volatile bool` để quan sát trực tiếp trên cửa sổ *Watch / Live Expressions* của Debugger:

```c
#include <stdbool.h>
#include "stm32f4xx.h"

volatile bool g_btn_pressed = false;

int main(void) {
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    /* Cấu hình PA0 làm Input (MODER[1:0] = 00) và bật Pull-down nội (PUPDR[1:0] = 10) */
    GPIOA->MODER &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR |=  (2UL << (0U * 2U));

    while (1) {
        g_btn_pressed = ((GPIOA->IDR & (1UL << 0)) != 0UL);
    }
}
```

### 3.12.3 Cấp độ 3 – Kết hợp nút nhấn `PA0` điều khiển LED `PA6`

Ghép Cấp độ 1 và Cấp độ 2: khi nhấn `WK_UP` (`IDR[0] == 1`) thì kéo `PA6` xuống mức thấp (`BSRR` bit `22`) để bật sáng LED1; khi nhả nút thì kéo `PA6` lên mức cao (`BSRR` bit `6`) để tắt LED1:

```c
#include "stm32f4xx.h"

int main(void) {
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    /* PA0: Input + Pull-down (Active-High) */
    GPIOA->MODER &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR |=  (2UL << (0U * 2U));

    /* PA6: Tắt sẵn -> Output Push-Pull (Active-Low) */
    GPIOA->BSRR   =  (1UL << 6);
    GPIOA->MODER &= ~(3UL << (6U * 2U));
    GPIOA->MODER |=  (1UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6);

    while (1) {
        if ((GPIOA->IDR & (1UL << 0)) != 0UL) {
            GPIOA->BSRR = (1UL << (6U + 16U));   /* Nhấn WK_UP -> Bật sáng LED1 */
        } else {
            GPIOA->BSRR = (1UL << 6);            /* Nhả WK_UP  -> Tắt LED1 */
        }
    }
}
```

| Trạng thái nút `WK_UP` (`PA0`) | Bit `GPIOA->IDR[0]` | Lệnh ghi `GPIOA->BSRR` | Bit `GPIOA->ODR[6]` | Trạng thái LED1 (`D1`, Active-Low) |
|:---:|:---:|:---:|:---:|:---:|
| Không nhấn | `0` | `1UL << 6` (Set `PA6` = `3,3 V`) | `1` | **Tắt** |
| Đang nhấn | `1` | `1UL << 22` (Reset `PA6` = `0 V`) | `0` | **Sáng** |

*Bảng 3.9 – Bảng đối chiếu trạng thái tín hiệu vào/ra của ví dụ `PA0 → PA6` (chương trình này đọc mức logic tức thời, chưa có lọc dội phím; kỹ thuật chống dội phím phi khóa học ở Chương 4).*

### 3.12.4 Cấp độ 4 – Tách chương trình thành các mô-đun `.h` / `.c`

Tách mã điều khiển phần cứng thành hai mô-đun độc lập `led` và `button` để `main.c` chỉ gọi các hàm giao diện ở mức ngữ nghĩa cao:

```c
/* ==================== FILE: led.h ==================== */
#ifndef LED_H
#define LED_H

void LED_Init(void);
void LED1_On(void);
void LED1_Off(void);
void LED2_Toggle(void);

#endif /* LED_H */
```

```c
/* ==================== FILE: led.c ==================== */
#include "led.h"
#include "stm32f4xx.h"

#define LED1_PIN  6U
#define LED2_PIN  7U

void LED_Init(void) {
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    GPIOA->BSRR    = (1UL << LED1_PIN) | (1UL << LED2_PIN);              /* Tắt sẵn cả 2 LED */
    GPIOA->MODER  &= ~((3UL << (LED1_PIN * 2U)) | (3UL << (LED2_PIN * 2U)));
    GPIOA->MODER  |=  ((1UL << (LED1_PIN * 2U)) | (1UL << (LED2_PIN * 2U)));
    GPIOA->OTYPER &= ~((1UL << LED1_PIN) | (1UL << LED2_PIN));
}

void LED1_On(void)     { GPIOA->BSRR = (1UL << (LED1_PIN + 16U)); }      /* Mức 0: Sáng */
void LED1_Off(void)    { GPIOA->BSRR = (1UL << LED1_PIN); }              /* Mức 1: Tắt */
void LED2_Toggle(void) { GPIOA->ODR ^= (1UL << LED2_PIN); }              /* Minh họa RMW đơn giản */
```

```c
/* ==================== FILE: button.h ==================== */
#ifndef BUTTON_H
#define BUTTON_H

#include <stdbool.h>

void Button_Init(void);
bool Button_WKUP_IsPressed(void);

#endif /* BUTTON_H */
```

```c
/* ==================== FILE: button.c ==================== */
#include "button.h"
#include "stm32f4xx.h"

void Button_Init(void) {
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    GPIOA->MODER &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR |=  (2UL << (0U * 2U));
}

bool Button_WKUP_IsPressed(void) {
    return ((GPIOA->IDR & (1UL << 0)) != 0UL);
}
```

```c
/* ==================== FILE: main.c ==================== */
#include "led.h"
#include "button.h"

int main(void) {
    LED_Init();
    Button_Init();

    while (1) {
        if (Button_WKUP_IsPressed()) {
            LED1_On();
        } else {
            LED1_Off();
        }
    }
}
```

---

## 3.13 Tóm tắt chương, Tiêu chí năng lực và Câu hỏi ôn tập

### 3.13.1 Tóm tắt kiến thức trọng tâm và tiêu chí hoàn thành

Sau khi kết thúc Chương 3, người học phải giải mã trọn vẹn ý nghĩa từng thành phần của một câu lệnh cấu hình thanh ghi chuẩn như `GPIOA->MODER &= ~(3U << (6U * 2U));` và đáp ứng đầy đủ 10 tiêu chí năng lực cốt lõi sau:

| Năng lực | Yêu cầu đầu ra cần chứng minh |
|:---|:---|
| **C cơ bản** | Đọc và viết chương trình C có hàm, điều kiện, vòng lặp, mảng và phân biệt toán tử logic/bit. |
| **Kiểu dữ liệu** | Chọn đúng kiểu `<stdint.h>`, `<stdbool.h>` và giải thích lưu trữ Little-Endian 4 byte. |
| **Bộ nhớ** | Phân biệt `Scope` và `Storage duration`; giải thích `.text`, `.rodata`, `.data`, `.bss`, Heap, Stack. |
| **Con trỏ** | Phân biệt `ptr`, `&ptr`, `*ptr`; đọc/ghi qua con trỏ và truyền địa chỉ vào hàm. |
| **`volatile` & `const`** | Giải thích đúng vai trò `volatile` với compiler, giới hạn không atomic, và các dạng con trỏ `const`/`volatile`. |
| **Địa chỉ thanh ghi** | Tính địa chỉ thanh ghi từ `Peripheral Base Address + Register Offset` theo RM0090. |
| **Ánh xạ `struct`** | Xây dựng `MY_GPIO_TypeDef`/`MY_RCC_TypeDef`, phân biệt `Reserved` với padding và kiểm chứng bằng `offsetof`/`_Static_assert`. |
| **Thao tác trường bit** | Thực hiện thành thạo `SET`, `CLEAR`, `TOGGLE`, `CHECK` và cập nhật trường nhiều bit (`Bit Field`). |
| **Debugger** | Quan sát địa chỉ/nội dung biến trên cửa sổ *Memory*, *Watch* và đối chiếu *Disassembly* ở `-O0`/`-O2`. |
| **Tổ chức mã nguồn** | Tách chương trình thành các mô-đun `.h`/`.c` đúng cơ chế Header Guard và `extern`. |

*Bảng 3.10 – Tiêu chí đánh giá năng lực hoàn thành Chương 3 trước khi bước sang Chương 4 (GPIO).*

### 3.13.2 Câu hỏi ôn tập và phân tích

1. Phân biệt bốn khái niệm: **Bare-metal**, lập trình mức thanh ghi, **CMSIS-Device** và **HAL**. Vì sao không nên khẳng định mã Bare-metal luôn thực thi trong 1 chu kỳ xung nhịp?
2. Cho `uint32_t value = 0x12345678U;` lưu từ địa chỉ minh họa `0x2000 0010` trên Cortex-M4 Little-Endian. Liệt kê giá trị tại từng địa chỉ `0x2000 0010` đến `0x2000 0013`.
3. Phân biệt `Scope` và `Storage duration` của 3 biến: `uint32_t a;`, `static uint32_t b;` (ngoài hàm) và `static uint32_t c;` (trong hàm). Biến cục bộ thông thường có bắt buộc luôn nằm trên Stack không?
4. Giải thích vì sao thiếu `volatile` có thể làm vòng lặp chờ cờ ngắt bị treo khi biên dịch ở `-O2`, và giải thích vì sao `volatile uint32_t cnt;` vẫn không làm phép `cnt++` trở thành thao tác nguyên tử.
5. Phân biệt sự khác nhau giữa `const uint32_t *p`, `uint32_t * const p` và `volatile uint32_t * const p`.
6. Giải mã đầy đủ từng thành phần của hai câu lệnh sau (gồm `GPIOA`, `->`, `MODER`, `6U * 2U`, `3U`, `~`, `&=`, `|=` và tác động lên phần cứng):
   ```c
   GPIOA->MODER &= ~(3U << (6U * 2U));
   GPIOA->MODER |=  (1U << (6U * 2U));
   ```
7. Phân biệt *Compiler padding* với trường `Reserved` khai báo tường minh trong `MY_RCC_TypeDef`. Vai trò của `_Static_assert(offsetof(...))` là gì?
8. Giải thích đúng bản chất của **Header Guard** theo khái niệm đơn vị biên dịch (*Translation Unit*) và phân biệt `extern uint32_t g_x;` với `uint32_t g_x = 0U;`.

---

## 3.14 Bài tập vận dụng và thực hành Debugger (`C3-01` đến `C3-24`)

Các bài từ **`C3-01` đến `C3-19`** thực hiện trên biến thông thường hoặc cấu trúc thanh ghi giả lập (trên SRAM) để kiểm chứng tư duy ngôn ngữ C độc lập trước; từ **`C3-20` đến `C3-24`** mới kết nối và kiểm chứng trực tiếp trên phần cứng Kit STM32F407VET6 (F4VE).

### Nhóm 1 – Bài tập C cơ bản (`C3-01` đến `C3-05`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-01** | Chuyển đổi hệ cơ số | Cho các số thập phân `12`, `45`, `168`, `4095`; biểu diễn sang dạng nhị phân và hệ thập lục phân (Hex). |
| **C3-02** | Kiểu dữ liệu & miền giá trị | Dùng toán tử `sizeof()` kiểm tra kích thước của `bool`, `uint8_t`, `int16_t`, `uint32_t`, `uint64_t`, `uint32_t *` trên STM32F407. |
| **C3-03** | Rẽ nhánh điều kiện | Viết hàm kiểm tra mã chế độ `mode` (`0..3`) bằng `switch-case` trả về mức ưu tiên tương ứng. |
| **C3-04** | Vòng lặp & mảng | Viết hàm dùng vòng lặp `for` duyệt mảng 8 phần tử `uint16_t`, tìm giá trị lớn nhất và tính trung bình cộng. |
| **C3-05** | Hàm thao tác bit cơ bản | Viết 3 hàm `SetBit(uint32_t val, uint8_t bit)`, `ClearBit(...)`, `CheckBit(...)` (trả về `bool`); thử với `val = 0x0000 00A5U` và giải thích kết quả bằng nhị phân. |

### Nhóm 2 – Bài tập biểu diễn bộ nhớ và con trỏ (`C3-06` đến `C3-10`)

| Mã | Chủ đề | Yêu cầu thực hiện & Minh chứng Debugger |
|:-:|:---|:---|
| **C3-06** | Địa chỉ biến & Little-Endian | Khai báo `volatile uint32_t val = 0x12345678U;` và lưu địa chỉ vào `uintptr_t addr = (uintptr_t)&val;`. |
| **C3-07** | Đọc/ghi qua con trỏ | Khai báo `uint32_t x = 10U; uint32_t *ptr = &x;`, đổi `x` thành `55U` thông qua `*ptr`. |
| **C3-08** | Chuyển hướng con trỏ | Tạo thêm `y = 20U;`, chuyển `ptr = &y;` rồi ghi `*ptr = 99U;`; kiểm chứng `x` không đổi. |
| **C3-09** | Truyền địa chỉ vào hàm | Viết hàm `void Swap_U32(uint32_t *a, uint32_t *b)` hoán đổi hai biến gốc và đối chiếu với bản truyền tham trị. |
| **C3-10** | Quan sát bộ nhớ Debugger | Mở cửa sổ **Memory** và **Watch** (*Keil MDK*) hoặc **Memory Browser** và **Expressions** (*STM32CubeIDE*) cho `C3-06..C3-09`; nộp ảnh chụp chú thích rõ: địa chỉ biến, 4 byte Little-Endian, giá trị `ptr` và `&ptr`. |

### Nhóm 3 – Bài tập `volatile` và tối ưu hóa trình biên dịch (`C3-11` đến `C3-14`)

| Mã | Chủ đề | Yêu cầu thực hiện & Phân tích |
|:-:|:---|:---|
| **C3-11** | So sánh `-O0` và `-O2` | Biên dịch hai hàm `Wait_Normal()` và `Wait_Volatile()` (Mục 3.6.2) ở hai cấu hình tối ưu `-O0` và `-O2`. |
| **C3-12** | Quan sát Disassembly | Mở cửa sổ **Disassembly**, chụp và đối chiếu lệnh đọc bộ nhớ (`LDRB`) trong vòng lặp của cả hai phiên bản. |
| **C3-13** | Biến chia sẻ ISR | Giải thích kịch bản vì sao chương trình chạy đúng ở `-O0` nhưng lại treo cứng khi chuyển sang `-O2` nếu quên `volatile`. |
| **C3-14** | Giới hạn tính nguyên tử | Phân tích mã Assembly của `g_vol_counter++;` để chứng minh `volatile` vẫn sinh chuỗi `LDR → ADD → STR` (không nguyên tử). |

### Nhóm 4 – Bài tập thanh ghi giả lập và thao tác trường bit (`C3-15` đến `C3-19`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-15** | SET / CLEAR / TOGGLE | Trên biến giả lập `uint32_t sim_reg = 0x0000 0000U;`, lần lượt bật bit `0`, `6`, `7`, đảo bit `6`, xóa bit `7` và kiểm chứng giá trị Hex từng bước. |
| **C3-16** | Tạo mặt nạ trường 2-bit | Viết macro `PIN_MASK_2BIT(pin)` và `PIN_VAL_2BIT(pin, mode)` tạo đúng mặt nạ 2-bit cho bất kỳ chân `0..15`. |
| **C3-17** | Cập nhật trường bit an toàn | Cho thanh ghi giả lập `sim_moder = 0xA800 2004U;` (trong đó `PA6` đang ở `10b`). Cập nhật `PA6` sang `01b` và `PA7` sang `01b`; chứng minh 28 bit còn lại (gồm cả `0xA800...` của chân SWD và `PA1`) không hề bị thay đổi. |
| **C3-18** | Tra RM0090 tính địa chỉ | Từ Bảng 3.7 và RM0090 Rev 21: (a) Tìm địa chỉ `GPIOA_MODER`, `IDR`, `ODR`, `BSRR`; (b) Tìm địa chỉ `GPIOD_ODR` (`GPIOD_BASE = 0x4002 0C00`, Offset `0x14` → `0x4002 0C14`); (c) Cho `0x4002 3830` và `RCC_BASE = 0x4002 3800`, tìm Offset và tên thanh ghi. |
| **C3-19** | Ánh xạ `struct` & `offsetof` | Khai báo `MY_GPIO_TypeDef` và `MY_RCC_TypeDef`, viết các câu lệnh `_Static_assert(offsetof(...))` cho `IDR`, `ODR`, `BSRR`, `AFR`, `AHB1ENR` và biên dịch kiểm chứng. |

### Nhóm 5 – Bài tập tổng hợp trên phần cứng STM32F407 và Debugger (`C3-20` đến `C3-24`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-20** | Truy cập địa chỉ thanh ghi | Dùng con trỏ địa chỉ tuyệt đối (đã xác minh từ `C3-18`) cấp xung `GPIOA`, cấu hình `PA6` Output và bật/tắt LED1 bằng `BSRR` (giải thích vì sao không ghi đè toàn bộ `ODR`). |
| **C3-21** | Xây dựng mô-đun LED | Tổ chức cặp tệp `led.h` / `led.c` điều khiển cả hai LED onboard `D1 (PA6)` và `D3 (PA7)` (Active-Low, khởi tạo tắt sẵn tránh lóe sáng). |
| **C3-22** | Xây dựng mô-đun Button | Tổ chức cặp tệp `button.h` / `button.c` đọc `WK_UP (PA0)` (Active-High, Pull-down) trả về `bool`. |
| **C3-23** | Tích hợp LED & Button | Ghép trong `main.c`: giữ `WK_UP` bật sáng `D1` tắt `D3`; nhả `WK_UP` bật sáng `D3` tắt `D1`. |
| **C3-24** | Kiểm chứng toàn diện Debugger | Đặt Breakpoint trong `main()`, mở *System Viewer / SFRs* kiểm chứng `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->PUPDR`, `GPIOA->IDR`, `GPIOA->ODR` trước và sau từng dòng lệnh cấu hình. |

> [!NOTE] **Định hướng bài kiểm tra đánh giá đầu ra Chương 3 (không cần kit phần cứng):**
> Sinh viên nhận một biến cấu trúc thanh ghi giả lập `MY_GPIO_TypeDef sim_gpioa = { .MODER = 0xA8000000U };` trên SRAM, viết các hàm cấu hình trường 2-bit `MODER`/`PUPDR` và hàm thao tác bit thông qua con trỏ `MY_GPIO_TypeDef *`, sau đó chạy trên Debugger và chứng minh trên cửa sổ *Watch/Memory* rằng đúng các bit đích thay đổi còn các bit chân SWD (`0xA800 0000`) được bảo toàn tuyệt đối.

---

## 3.15 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 2 (Memory and bus architecture), Chapter 7 (RCC for STM32F405xx/07xx) & Chapter 8 (General-purpose I/Os – Table 40).
2. STMicroelectronics, *PM0214 Programming Manual: STM32 Cortex-M4 MCUs and MPUs programming manual*, Section 2.2 (Memory model – Little-endian format).
3. ARM Limited, *Cortex Microcontroller Software Interface Standard (CMSIS)* — CMSIS-Core & CMSIS-Device Documentation.
4. ISO/IEC, *ISO/IEC 9899:1999 / ISO/IEC 9899:2011 (C99 / C11 Standard)* — `<stdint.h>`, `<stdbool.h>`, `volatile`, `offsetof`, `_Static_assert`.
5. STMicroelectronics, *STM32F407xx Datasheet (DS8626)*, Section 4 (Memory mapping).
6. Michael Barr, *Embedded C Coding Standard*, Barr Group, 2018.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 2: Quản lý xung nhịp hệ thống Clock Tree và Khởi động](Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản →](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_03 #bare_metal #stdint #stdbool #little_endian #volatile #const #con_tro #struct_mapping #offsetof #cmsis #bit_field #header_guard #debugger #kit_f4ve #rm0090


---

<!-- Nguồn: Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal](Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 5: Bộ định thời System Tick Timer (SysTick) →](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md)

---

# Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Chương này vận dụng trực tiếp nền tảng ngôn ngữ C, con trỏ, cấu trúc và thao tác trường bit ở Chương 3 để xây dựng năng lực điều khiển **Cổng vào ra đa năng (GPIO)** trên STM32F407: kiến trúc phần cứng chân I/O (RM0090 Rev 21) và sơ đồ phân rã 4 khối (`① Chọn chế độ`, `② Ngõ ra`, `③ Ngõ vào`, `④ Kéo nội`); nguyên lý Push-Pull, Open-Drain, Floating, Pull-up/Pull-down, dội phím cơ học và chống dội hai cạnh phi khóa; ví dụ cấu hình `PA6` và hệ thống 10 thanh ghi CMSIS; đóng gói thư viện `my_gpio.h/.c` có kiểm tra tham số; cấu hình STM32CubeMX, truy ngược HAL về thanh ghi và quy trình khởi tạo an toàn; phát triển ứng dụng điều khiển tuần tự nhiều LED theo **Máy trạng thái hữu hạn (FSM)**, bộ đếm tăng/giảm, định hướng hiển thị và hệ thống bài khảo sát Debugger (`Q4.1–Q4.14`) trên Kit STM32F407VET6 (F4VE).

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, người học có khả năng:
> 1. Phân tích cấu trúc phần cứng một chân GPIO trên STM32F407 (RM0090 Rev 21, Figure 25), giải thích đường tín hiệu vào/ra và vai trò 4 khối chức năng (`①–④`).
> 2. Phân biệt Push-Pull với Open-Drain; giải thích trạng thái Floating, Pull-up/Pull-down, Active-High/Active-Low, đặc tính sườn `OSPEEDR`, giới hạn dòng điện theo Datasheet và hiện tượng dội phím cơ học.
> 3. Trình bày trạng thái sau Reset và chức năng, địa chỉ, offset, trường bit của 10 thanh ghi GPIO [RM0090 Rev 21, Mục 8.4.11 – Table 40].
> 4. Tính toán và cấu hình đúng các trường bit `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFR`; phân biệt đọc `IDR`, ghi `ODR` và đặt/xóa đơn lẻ qua `BSRR`.
> 5. Thực hiện đọc tín hiệu đầu vào (`PA0`, `PE3`, `PE4`) và điều khiển đầu ra (`PA6`, `PA7`) xuyên suốt 3 cấp độ: thanh ghi trực tiếp, CMSIS-Device (đóng gói `my_gpio.h/.c`) và STM32Cube HAL.
> 6. Áp dụng quy trình khởi tạo an toàn tránh lóe sáng tải Active-Low, phân biệt phát hiện mức với sự kiện nhấn đã chống dội hai cạnh phi khóa.
> 7. Sử dụng Debugger (Keil MDK / STM32CubeIDE) quan sát, đối chiếu giá trị thanh ghi và mã Disassembly với trạng thái vật lý trên Kit F4VE.
> 8. Xây dựng chương trình điều khiển số đa mô-đun có đọc nút nhấn, máy trạng thái (FSM), điều khiển tuần tự nhiều LED, bộ đếm tăng/giảm và mở rộng hiển thị cơ bản.

> [!NOTE] **Kiến thức cần có và liên kết trực tiếp từ Chương 3**
> - Chương 1 & Chương 2: Bus AHB1, bản đồ bộ nhớ 4 GB và cơ chế cấp xung Clock Gating (`RCC->AHB1ENR`).
> - Chương 3 (Mục 3.5 – 3.11): Kiểu `uint32_t`, biểu diễn nhị phân/hexa, con trỏ `volatile`, cấu trúc `GPIO_TypeDef`, tính `Base + Offset`, cập nhật trường 2-bit (`Bit Field`) và tổ chức mô-đun `.h/.c` được vận dụng trực tiếp trên bài toán xuyên suốt **`WK_UP (PA0) → LED1 (PA6)`** ở chương này.

---

## 4.1 Kiến trúc phần cứng và hệ thống thanh ghi GPIO

### 4.1.1 Kiến trúc phần cứng của chân GPIO trên STM32F407

Khác với một công tắc điện tử đơn giản nối trực tiếp CPU ra vỏ chip, mỗi chân GPIO của STM32F407 là một nút giao tiếp đa cấu hình có thể lập trình độc lập bằng phần mềm:

- **Phân biệt 4 lớp khái niệm của một chân I/O:** Cần tách bạch **chân vật lý trên vỏ IC** (*physical pin* của gói LQFP100), **chân logic trong cổng GPIO** (ví dụ `PA6`), **thanh ghi điều khiển** (`GPIOA->ODR` chỉ chốt trạng thái logic yêu cầu ở tầng lái) và **tín hiệu điện thực tế trên mạch** (điện áp đo được phụ thuộc kiểu mạch, trở kéo và tải ngoài).
- **Linh hoạt hướng tín hiệu:** Từng chân trong cổng 16-bit có thể cấu hình độc lập làm **ngõ vào (Input)** hoặc **ngõ ra (Output)**. Ngay cả khi cấu hình ngõ ra (đặc biệt ở chế độ Open-Drain), đường đệm ngõ vào vẫn nối song song tới chân vật lý nên CPU đọc lại được mức điện áp thực tế trên đường dây — tuy nhiên điều này không đồng nghĩa mọi chế độ GPIO đều là giao tiếp hai chiều tự động.
- **Đa cấu trúc điện học và bảo vệ:** Tầng ngõ ra chuyển đổi được giữa **Push-Pull** và **Open-Drain** kèm 4 mức độ dốc sườn (`OSPEEDR`); phía ngõ vào tích hợp **mạch Schmitt Trigger** và **điện trở kéo nội (`PUPDR`)**. Ngoài GPIO số, chân có thể chuyển sang **chức năng thay thế (`AF0–AF15`)** hoặc **Analog**. Chỉ **một số chân đạt chuẩn `FT`** (*Five-volt tolerant*, cần tra bảng Pinout của Datasheet DS8626) mới chịu được điện áp `5 V` theo đúng điều kiện nguồn cấp; thanh ghi `LCKR` cho phép khóa cấu hình chống ghi nhầm.

Để đáp ứng đồng thời các đặc thù trên trong cùng một chân vật lý, nhà sản xuất thiết kế mạch phần cứng bên trong mỗi chân I/O như sơ đồ tổng quát ở **Hình 4.1**:

<div align="center">

![Sơ đồ cấu trúc tổng quát một chân I/O chịu điện áp 5 V trên STM32F407](assets/ch04/fig_04_1_gpio_5v_tolerant.png)

*Hình 4.1 – Cấu trúc phần cứng tổng quát một chân I/O chịu điện áp `5 V` trên STM32F407 (Phỏng theo RM0090 Rev 21, Figure 25 – "Basic structure of a five-volt tolerant I/O port bit").*

</div>

### 4.1.2 Sơ đồ khối và chức năng các khối

Sơ đồ phần cứng gốc ở Hình 4.1 thể hiện đầy đủ mọi đường mạch từ mức transistor (cặp P-MOS/N-MOS, diode bảo vệ ESD, nhánh Analog, bộ ghép kênh AF, Schmitt Trigger và điện trở kéo nội). Tuy nhiên, khi mới tiếp cận GPIO cơ bản, việc đọc trực tiếp toàn bộ sơ đồ này dễ gây quá tải vì chứa nhiều nhánh thuộc các chương sau.

Vì vậy, ta lược bớt các nhánh chuyên sâu trên Hình 4.1 và gom phần điều khiển GPIO cốt lõi thành **4 khối chức năng ①–④** trên **Hình 4.2**. Bốn khối này ánh xạ trực tiếp với các thanh ghi và hàm HAL trong chương này:

<div align="center">

![Sơ đồ phân rã 4 khối chức năng cốt lõi của một chân GPIO](assets/ch04/fig_04_1b_gpio_4blocks.png)

*Hình 4.2 – Sơ đồ phân rã 4 khối chức năng cốt lõi của một chân GPIO: Khối ① Chọn chế độ, Khối ② Tầng lái ngõ ra, Khối ③ Tầng đệm ngõ vào và Khối ④ Điện trở kéo nội (Phỏng theo RM0090 Rev 21, Figure 25).*

</div>

Bốn khối chức năng trên Hình 4.2 không hoạt động tách rời mà phối hợp quanh cùng một nút chân I/O vật lý:

- **Khối ① – Chọn chế độ (*I/O configuration*):** Dùng `MODER` (và `AFRL`/`AFRH`) điều phối toàn bộ đường tín hiệu tới chân vật lý. Khối này quyết định kích hoạt **Khối ②** (Output), ngắt Khối ② để nhận tín hiệu qua **Khối ③** (Input), chuyển quyền cho ngoại vi (AF) hoặc ngắt mạch số và **Khối ④** cho chế độ Analog.
- **Khối ② – Tầng lái ngõ ra (*Output driver*):** Nhận dữ liệu từ `ODR`/`BSRR` để điều khiển cặp P-MOS/N-MOS theo chế độ Push-Pull hoặc Open-Drain (`OTYPER`) cùng độ dốc sườn (`OSPEEDR`). Khối này đấu song song với **Khối ③** tại chân vật lý; khi chuyển sang chế độ Input, Khối ② ngắt (trở kháng cao) để không cản trở tín hiệu vào.
- **Khối ③ – Tầng đệm ngõ vào (*Input driver – Schmitt trigger*):** Chuyển điện áp tại chân thành mức logic `0`/`1` qua mạch Schmitt Trigger chống nhiễu ngưỡng rồi chốt vào `IDR`. Nhờ đấu song song với **Khối ②**, ngay cả khi chân ở chế độ Output (đặc biệt Open-Drain), Khối ③ vẫn đọc ngược được mức điện áp thực tế tại chân.
- **Khối ④ – Điện trở kéo nội (*Pull-up / Pull-down*):** Đóng/ngắt điện trở kéo lên $V_{DD}$ hoặc kéo xuống $V_{SS}$ qua `PUPDR` để cố định mức áp nền trên chân. Khối này phối hợp trực tiếp với **Khối ③** nhằm chống thả nổi (*Floating*) khi làm Input, và có thể hỗ trợ kéo lên nhẹ cho chế độ Open-Drain của **Khối ②** (tự ngắt khi chọn Analog).

*(Các nhánh ngoài phạm vi Chương 4 trên Hình 4.1: **diode bảo vệ ESD** xem Datasheet STM32F407xx. **Bộ ghép kênh AF** cho Timer/UART xem Chương 7–11; **đường Analog** nối ADC/DAC xem Chương 10.)*

| Khối | Tên trong RM0090 Rev 21 | Thanh ghi / bit liên quan | Trường / Hàm HAL tương ứng |
| :-: | :--- | :--- | :--- |
| **① Chọn chế độ** | *I/O configuration, alternate function selection* | `MODER`, `AFRL`, `AFRH` | `GPIO_InitTypeDef.Mode`, `.Alternate` |
| **② Ngõ ra** | *Output driver, output control* | `ODR`, `BSRR`, `OTYPER`, `OSPEEDR` | `HAL_GPIO_WritePin()`, `.Mode` (`PP`/`OD`), `.Speed` |
| **③ Ngõ vào** | *Input driver (Schmitt trigger)* | `IDR` | `HAL_GPIO_ReadPin()` |
| **④ Kéo nội** | *Pull-up / pull-down* | `PUPDR` | `GPIO_InitTypeDef.Pull` |

*Bảng 4.1 – Bảng đối chiếu 4 khối chức năng GPIO giữa sơ đồ RM0090, thanh ghi CMSIS và thư viện HAL.*

Khi cấu hình một chân GPIO thực tế, ta lần lượt trả lời 7 câu hỏi sau để chọn đúng khối phần cứng và thanh ghi tương ứng ở Mục 4.1.5:

| Bước | Câu hỏi thiết kế cần giải quyết | Khối (`①–④`) | Thanh ghi đích |
| :-: | :--- | :-: | :--- |
| **1** | Chân làm Input, Output, chức năng thay thế (AF) hay Analog? | **①** | `MODER` |
| **2** | Nếu là Output (hoặc AF), dùng tầng lái Push-Pull hay Open-Drain? | **②** | `OTYPER` |
| **3** | Đặc tính độ dốc sườn chuyển mạch cần mức nào? | **②** | `OSPEEDR` |
| **4** | Trạng thái áp nghỉ mặc định của chân khi hở mạch là gì? | **④** | `PUPDR` |
| **5** | Đọc trạng thái điện áp thực tế tại chân qua đâu? | **③** | `IDR` |
| **6** | Xuất hoặc đặt/xóa mức logic đầu ra bằng thanh ghi nào? | **②** | `ODR` / `BSRR` |
| **7** | Nếu chọn chế độ AF, ngoại vi nội ánh xạ mã `AF0–AF15` nào? | **①** | `AFR[0]` / `AFR[1]` |

*Bảng 4.2 – Trình tự 7 bước chọn thanh ghi GPIO theo 4 khối chức năng.*

### 4.1.3 Nguyên lý hoạt động chi tiết của các khối chức năng

Từ sơ đồ 4 khối ở Hình 4.2, ta phân tích cụ thể cơ chế điện học của từng nhóm khối trước khi áp dụng vào ví dụ cấu hình đầu tiên.

#### 1. Khối ② – Tầng lái ngõ ra (Push-Pull, Open-Drain, tốc độ sườn và giới hạn dòng)

Tầng lái ngõ ra dùng cặp transistor P-MOS (phía trên) và N-MOS (phía dưới) để áp đặt trạng thái lên chân vật lý theo hai chế độ (Hình 4.3 và Hình 4.4):

<div align="center">

![Cấu trúc mạch ngõ ra cực máng hở Open-Drain với Transistor N-MOS](assets/ch04/fig_04_3_open_drain_circuit.png)

*Hình 4.3 – Cấu trúc mạch ngõ ra cực máng hở (Open-Drain Output) thuộc Khối ② với Transistor N-MOS (Nguồn: Giáo trình STM32F4, minh họa theo RM0090).*

</div>

<div align="center">

![Cấu trúc mạch ngõ ra đẩy kéo Push-Pull với cặp Transistor P-MOS và N-MOS](assets/ch04/fig_04_4_push_pull_circuit.png)

*Hình 4.4 – Cấu trúc mạch ngõ ra đẩy-kéo (Push-Pull Output) thuộc Khối ② với cặp Transistor P-MOS và N-MOS (Nguồn: Giáo trình STM32F4, minh họa theo RM0090).*

</div>

- **Chế độ Push-Pull (Đẩy-Kéo):** P-MOS và N-MOS hoạt động luân phiên. Khi xuất mức `1`, P-MOS dẫn nối chân lên $V_{DD}$ (**cấp dòng – Source**). Khi xuất mức `0`, N-MOS dẫn kéo chân xuống $V_{SS}$ (**rút dòng – Sink**). Chế độ này phù hợp để lái LED, mạch đệm Relay và tín hiệu số thông thường.
- **Chế độ Open-Drain (Cực máng hở):** P-MOS bị ngắt hoàn toàn; chỉ N-MOS kéo chân xuống `0 V` khi xuất mức `0`. Khi xuất mức `1`, N-MOS ngắt và chân vào trạng thái trở kháng cao (**High-Z**) — bản thân chân Open-Drain **không tự tạo được mức HIGH**, mà phụ thuộc điện trở kéo lên ngoài và nguồn kéo lên:
  1. **Phối hợp mức điện áp (Level Shifting):** Có thể nối trở kéo lên nguồn `5 V` ngoài, nhưng **chỉ áp dụng cho chân chịu 5 V (ký hiệu `FT` trong Datasheet DS8626)**. Mạch phải đáp ứng đúng giới hạn *Absolute Maximum Ratings* (nguồn $V_{DD}$ đã cấp hợp lệ, không vượt $V_{DD} + 4\text{ V}$, tắt trở kéo nội) và không áp dụng cho chân `TTa` hoặc chân thường `3,3 V`.
  2. **Nối dây dạng AND (Wired-AND):** Cho phép nhiều thiết bị dùng chung đường tín hiệu có trở kéo lên ngoài như bus I2C hoặc 1-Wire *(chỉ dùng minh họa nguyên lý tại đây; thực hành giao thức ở Giai đoạn 3)*.

| Tiêu chí so sánh | Push-Pull (`OTYPER = 0`) | Open-Drain (`OTYPER = 1`) |
|:---|:---|:---|
| **Cấu tạo tầng lái** | Cặp P-MOS (kéo lên) và N-MOS (kéo xuống) | Chỉ dùng N-MOS kéo xuống (P-MOS ngắt) |
| **Xuất mức logic `0`** | Chủ động kéo xuống GND (`0 V`) | Chủ động kéo xuống GND (`0 V`) |
| **Xuất mức logic `1`** | Chủ động kéo lên `VDD` (`3,3 V`) | Ngắt transistor (High-Z); cần trở kéo lên ngoài để đạt mức HIGH |
| **Ứng dụng tiêu biểu** | Lái LED, tín hiệu điều khiển logic thông thường | Bus dây chung (Wired-AND), phối hợp mức áp trên chân `FT` |

*Bảng 4.3 – So sánh trực tiếp hai chế độ tầng lái ngõ ra Push-Pull và Open-Drain.*

> [!WARNING] **Giới hạn dòng chân GPIO (Datasheet STM32F407xx DS8626, Section 5):**
> Giá trị **25 mA** mỗi chân là **giới hạn chịu đựng tuyệt đối (Absolute Maximum Rating)**, không phải dòng làm việc liên tục khuyến nghị. Trong điều kiện thử nghiệm tiêu chuẩn, mức điện áp `V_OL` / `V_OH` được đảm bảo ở dòng cỡ `±8 mA` (tới `±20 mA` sẽ gây sụt áp lớn hơn). Ngoài ra, **tổng dòng qua các chân nguồn $V_{DD}$ / $V_{SS}$ toàn chip bị giới hạn ở 120 mA**. Với tải lớn (rơ-le, động cơ, cụm LED), bắt buộc dùng transistor hoặc IC đệm.

- **Tốc độ sườn chuyển mạch (`OSPEEDR`):** `OSPEEDR` điều khiển **đặc tính độ dốc sườn chuyển mạch** của tầng lái GPIO, **không phải** thanh ghi thiết lập trực tiếp tốc độ Baud của UART hay tần số xung nhịp SPI. Tăng mức tốc độ làm sườn dốc hơn nhưng cũng tăng dòng đỉnh và nhiễu điện từ (EMI), nên không phải cứ chọn `Very High` là tốt hơn.

#### 2. Khối ③ và Khối ④ – Tầng đệm ngõ vào, điện trở kéo nội và hiện tượng dội phím

Khi cấu hình chân làm ngõ vào (`Input`), tầng lái ngõ ra (Khối ②) bị ngắt; tín hiệu đi qua **Khối ③** và được cố định mức nghỉ bởi **Khối ④**:
- **Mạch Schmitt Trigger (Khối ③):** Có đặc tính trễ ngưỡng (Hysteresis) giữa ngưỡng chuyển lên và ngưỡng chuyển xuống, giúp giảm nhiễu khi tín hiệu biến đổi chậm rồi chốt vào thanh ghi `IDR`.
- **Trạng thái thả nổi (Floating):** Nếu chân Input chọn `No pull` (`PUPDR = 00`) và không có nguồn áp ngoài xác định, ngõ vào CMOS trở kháng cao dễ bắt nhiễu khiến `IDR` nhảy bất định giữa `0` và `1`.
- **Điện trở kéo nội (Khối ④ – `PUPDR`):** Giá trị điển hình khoảng `40 kΩ` (dải tham khảo `30 kΩ – 50 kΩ` theo Datasheet DS8626). Cần phân biệt rành mạch: **Active-High / Active-Low** mô tả cực tính tác động của linh kiện, còn **Pull-up / Pull-down** cố định mức điện áp nghỉ khi nút hở (không đồng nhất Active-Low với Open-Drain).
- **Hiện tượng dội phím cơ học (Key Bouncing):** Khi nhấn hoặc nhả nút cơ khí, tiếp điểm kim loại đóng/mở nhiều lần trong một khoảng ngắn (dải **`5 ms – 20 ms`** chỉ là **khoảng tham khảo** trên nút xúc giác phổ thông; độ dài thực phụ thuộc cấu tạo linh kiện và có thể đo trực tiếp bằng Oscilloscope ở **Lab 04B**). Sơ đồ mạch 3 nút nhấn trên Kit F4VE cùng dạng sóng dội hai cạnh được minh họa trên **Hình 4.5**:

<div align="center">

![Mạch nút nhấn Pull-down PA0, Pull-up PE3/PE4 trên Kit F4VE và dạng sóng dội phím hai cạnh](assets/ch04/fig_04_pullup_pulldown_debounce.png)

*Hình 4.5 – Sơ đồ mạch tương đương ba nút nhấn trên Kit F4VE (Pull-down cho `WK_UP`, Pull-up cho `K0`/`K1`) và dạng sóng dội tiếp điểm cơ học trước/sau khi lọc chống dội hai cạnh.*

</div>

| Nút nhấn trên Kit F4VE | Chân MCU | Mạch đấu nối khi nhấn | Trạng thái nhấn | Cấu hình trở kéo nội (`PUPDR`) |
|:---:|:---:|:---|:---:|:---:|
| **`WK_UP`** | `PA0` | Nối lên `3,3 V` | **Active-High (`1`)** | `Pull-down` (`10`) |
| **`K0`** | `PE4` | Nối xuống `GND` | **Active-Low (`0`)** | `Pull-up` (`01`) |
| **`K1`** | `PE3` | Nối xuống `GND` | **Active-Low (`0`)** | `Pull-up` (`01`) |

*Bảng 4.4 – Tổng hợp đặc tính điện và cấu hình trở kéo cho ba nút nhấn trên Kit F4VE.*

#### 3. Khối ① – Chọn chế độ và trạng thái GPIO sau Reset

Ngay sau khi vi điều khiển Reset, hầu hết các chân GPIO đều ở chế độ **Input Floating (`MODER = 00`, `PUPDR = 00`)**. Riêng 5 chân mặc định dành cho giao diện nạp và gỡ lỗi **JTAG/SWD** (`PA13`, `PA14`, `PA15`, `PB3`, `PB4`) được phần cứng gán sẵn sang chế độ **Alternate Function (`AF0`)** với tốc độ và trở kéo riêng như tổng hợp trong Bảng 4.5 [RM0090 Rev 21, Mục 8.4.1–8.4.4]:

| Cổng GPIO | `MODER` sau Reset | `OSPEEDR` sau Reset | `PUPDR` sau Reset | Giải thích các bit khác `0` |
| :-: | :-: | :-: | :-: | :--- |
| **`GPIOA`** | `0xA800 0000` | `0x0C00 0000` | `0x6400 0000` | `PA15/14/13` = AF0 (`JTDI`, `SWCLK`, `SWDIO`); `PA13` Very High Speed; `PA15/13` Pull-up, `PA14` Pull-down |
| **`GPIOB`** | `0x0000 0280` | `0x0000 00C0` | `0x0000 0100` | `PB4/PB3` = AF0 (`NJTRST`, `JTDO`); `PB3` Very High Speed; `PB4` Pull-up |
| **`GPIOC`..`I`** | `0x0000 0000` | `0x0000 0000` | `0x0000 0000` | Toàn bộ 16 chân ở trạng thái Input Floating, Low Speed |

*Bảng 4.5 – Trạng thái mặc định sau Reset của các thanh ghi cấu hình GPIO trên STM32F407 (Phỏng theo RM0090 Rev 21, Mục 8.4.1–8.4.4, trang 284–285).*

*(Các thanh ghi `OTYPER`, `ODR`, `BSRR`, `LCKR`, `AFRL`, `AFRH` đều có giá trị Reset bằng `0x0000 0000`; riêng `IDR` phụ thuộc mức điện áp thực tế tại chân.)*

### 4.1.4 Ví dụ cấu hình ngõ ra Push-Pull

Sau khi nắm nguyên lý 4 khối chức năng, ta xét ngay bài toán điều khiển **LED1 (`D1 – PA6`, Active-Low)** trên Kit F4VE (**Hình 4.6**) trước khi đi vào toàn bộ 10 thanh ghi. Đây là ví dụ đơn giản nhất khi cấu hình một chân GPIO làm ngõ ra, vì chỉ cần kích hoạt **Khối ①** và **Khối ②**; Khối ③ và Khối ④ giữ ở trạng thái nghỉ.

<div align="center">

![Đường tín hiệu khi cấu hình PA6 làm ngõ ra Push-Pull kích hoạt Khối 1 và Khối 2](assets/ch04/fig_04_pa6_minimal_path.png)

*Hình 4.6 – Đường tín hiệu thực tế khi cấu hình `PA6` làm ngõ ra Push-Pull điều khiển LED1: chỉ kích hoạt Khối ① (`MODER6 = 01`) và Khối ② (`OTYPER6 = 0`, `BSRR`), Khối ③ và ④ giữ trạng thái nghỉ (Phỏng theo RM0090 Rev 21, Figure 25).*

</div>

Trình tự cấu hình và điều khiển an toàn tách rõ thành hai phần (luôn nạp mức nghỉ `HIGH` trước khi chuyển sang Output để tránh lóe LED lúc khởi tạo):

```c
/* ===== PHẦN A: CẤU HÌNH AN TOÀN CHÂN PA6 LÀM NGÕ RA PUSH-PULL ===== */
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;                       /* 1. Cấp clock GPIOA */
(void)RCC->AHB1ENR;                                        /* Đồng bộ trễ bus AHB1 */

GPIOA->BSRR   = (1UL << 6);                                /* 2. Nạp trước mức nghỉ HIGH (LED1 tắt) */
GPIOA->MODER  = (GPIOA->MODER & ~(3UL << 12)) | (1UL << 12); /* 3. Khối ①: MODER6 [13:12] = 01 (Output) */
GPIOA->OTYPER &= ~(1UL << 6);                              /* 4. Khối ②: OTYPER6 = 0 (Push-Pull) */

/* ===== PHẦN B: ĐIỀU KHIỂN BẬT / TẮT LED1 (Active-Low) BẰNG BSRR ===== */
GPIOA->BSRR = (1UL << (6U + 16U));                         /* BR6 = 1 -> PA6 = 0 V   -> LED1 SÁNG */
GPIOA->BSRR = (1UL << 6);                                  /* BS6 = 1 -> PA6 = 3,3 V -> LED1 TẮT  */
```

> [!TIP] **Quan sát nhanh trên Debugger:**
> Chạy từng bước (Step Over) hai dòng ghi `BSRR` ở trên và mở cửa sổ thanh ghi `GPIOA` (*System Viewer* trên Keil MDK hoặc *SFRs* trên STM32CubeIDE). Ta sẽ thấy `ODR[6]` đổi `1 → 0 → 1` cùng lúc LED D1 sáng rồi tắt, còn `BSRR` luôn đọc ra `0` vì là thanh ghi chỉ ghi (thực hành chi tiết ở bài **Q4.2**, Mục 4.6.3).

### 4.1.5 Hệ thống 10 thanh ghi GPIO chuẩn CMSIS

Mỗi cổng GPIO trên bus AHB1 gồm **10 thanh ghi 32-bit** liên tiếp theo cấu trúc `GPIO_TypeDef` [RM0090 Rev 21, Mục 8.4.11 – Table 40, trang 290–291], gắn trực tiếp với 4 khối chức năng ở Hình 4.2:

| Offset | Thanh ghi (CMSIS) | Khối (`①–④`) | Tên đầy đủ | Chức năng chính |
| :-: | :--- | :-: | :--- | :--- |
| `+0x00` | `GPIOx->MODER` | **①** | Port mode register | Chế độ chân (`Input`, `Output`, `AF`, `Analog`) – 2 bit/chân |
| `+0x04` | `GPIOx->OTYPER` | **②** | Port output type register | Kiểu ngõ ra (`Push-Pull` / `Open-Drain`) – 1 bit/chân |
| `+0x08` | `GPIOx->OSPEEDR` | **②** | Port output speed register | Độ dốc sườn chuyển mạch (4 mức) – 2 bit/chân |
| `+0x0C` | `GPIOx->PUPDR` | **④** | Port pull-up/pull-down register | Trở kéo nội (`No pull`, `Pull-up`, `Pull-down`) – 2 bit/chân |
| `+0x10` | `GPIOx->IDR` | **③** | Port input data register | Đọc mức logic thực tế tại 16 chân (Read-only) |
| `+0x14` | `GPIOx->ODR` | **②** | Port output data register | Đọc/Ghi thanh ghi chốt dữ liệu ngõ ra |
| `+0x18` | `GPIOx->BSRR` | **②** | Port bit set/reset register | Đặt/Xóa từng bit đơn lẻ (Write-only, tránh RMW) |
| `+0x1C` | `GPIOx->LCKR` | **①–④** | Port configuration lock register | Khóa các thanh ghi cấu hình cho tới lần Reset kế tiếp |
| `+0x20` | `GPIOx->AFR[0]` | **①** | Alternate function low (`AFRL`) | Chọn chức năng thay thế `AF0–AF15` cho chân 0–7 (4 bit/chân) |
| `+0x24` | `GPIOx->AFR[1]` | **①** | Alternate function high (`AFRH`) | Chọn chức năng thay thế `AF0–AF15` cho chân 8–15 (4 bit/chân) |

*Bảng 4.6 – Bản đồ 10 thanh ghi 32-bit của mỗi cổng GPIO gắn với 4 khối chức năng (Phỏng theo RM0090 Rev 21, Mục 8.4.11 – Table 40).*

> [!WARNING] **Điều kiện tiên quyết – Cấp xung nhịp ngoại vi (`RCC->AHB1ENR`):**
> Theo [RM0090 Rev 21, Chương 7, Mục 7.3.10, trang 244], xung nhịp đến mọi cổng GPIO trên bus AHB1 mặc định bị ngắt sau Reset (Clock Gating). Trước khi truy cập bất kỳ cổng nào, ta bắt buộc bật bit tương ứng trong `RCC->AHB1ENR` (`0x4002 3830`): `GPIOAEN` (Bit 0) đến `GPIOEEN` (Bit 4), `GPIOHEN` (Bit 7), kèm lệnh đọc giả `(void)RCC->AHB1ENR;` để đồng bộ bus. Nếu chưa bật clock, thao tác đọc/ghi thanh ghi GPIO sẽ không có hiệu lực.

> [!NOTE] **Đối chiếu phần cứng với Kit STM32F407VET6 (Gói vỏ LQFP100):**
> - **Gói vỏ LQFP100 (82 chân I/O khả dụng):** Năm cổng `GPIOA–GPIOE` đưa ra đủ 16 chân/cổng (`80` chân); `GPIOH` chỉ đưa ra 2 chân (`PH0`, `PH1` nối thạch anh 8 MHz); các cổng `GPIOF`, `GPIOG`, `GPIOI` không có chân vật lý trên package LQFP100.
> - **Linh kiện gắn sẵn trên Kit F4VE:** `PA13`/`PA14` nối mạch nạp **SWD** (`SWDIO`/`SWCLK`); **LED1 (`D1 – PA6`)** và **LED2 (`D3 – PA7`)** là **Active-Low**; nút **`WK_UP` (`PA0`)** là **Active-High**; nút **`K0` (`PE4`)** và **`K1` (`PE3`)** là **Active-Low**.

#### Chi tiết bản đồ bit các thanh ghi chính

1. **`GPIOx->MODER` (Khối ①, `+0x00`):** `00` = Input, `01` = Output, `10` = Alternate Function, `11` = Analog (Hình 4.7).

<div align="center">

![Bản đồ bit thanh ghi GPIOx_MODER theo RM0090 Rev 21](assets/ch04/fig_04_6_gpio_moder.png)

*Hình 4.7 – Bản đồ thanh ghi `GPIOx_MODER` (thuộc Khối ①; Phỏng theo RM0090 Rev 21, Mục 8.4.1).*

</div>

2. **`GPIOx->OTYPER` (Khối ②, `+0x04`):** `0` = Push-Pull (mặc định), `1` = Open-Drain (Hình 4.8).

<div align="center">

![Bản đồ bit thanh ghi GPIOx_OTYPER theo RM0090 Rev 21](assets/ch04/fig_04_7_gpio_otyper.png)

*Hình 4.8 – Bản đồ thanh ghi `GPIOx_OTYPER` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.2).*

</div>

3. **`GPIOx->OSPEEDR` (Khối ②, `+0x08`):** Chọn 4 mức đặc tính sườn chuyển mạch theo Hình 4.9 và Bảng 4.7.

<div align="center">

![Bản đồ bit thanh ghi GPIOx_OSPEEDR theo RM0090 Rev 21](assets/ch04/fig_04_8_gpio_ospeedr.png)

*Hình 4.9 – Bản đồ thanh ghi `GPIOx_OSPEEDR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.3).*

</div>

| Mã 2-bit | Mức tốc độ (RM0090 / HAL) | Đặc tính sườn chuyển mạch | Hướng lựa chọn theo đặc tính tải |
| :-: | :--- | :--- | :--- |
| `00` | `Low speed` (`GPIO_SPEED_FREQ_LOW`) | Sườn chậm và êm nhất, dòng đỉnh và nhiễu EMI thấp nhất | LED đơn, nút nhấn, tín hiệu điều khiển chậm |
| `01` | `Medium speed` (`GPIO_SPEED_FREQ_MEDIUM`) | Độ dốc sườn trung bình | Tín hiệu số có yêu cầu chuyển mạch vừa |
| `10` | `High speed` (`GPIO_SPEED_FREQ_HIGH`) | Sườn chuyển mạch nhanh hơn | Đường tín hiệu cần cạnh xung dốc (PWM tần số cao, xung đo) |
| `11` | `Very high speed` (`GPIO_SPEED_FREQ_VERY_HIGH`) | Sườn dốc nhất theo giới hạn GPIO (dễ gây dội sóng/EMI) | Đường tín hiệu tốc độ cao có thiết kế PCB và kiểm soát tải điện dung `C_L` chặt chẽ |

*Bảng 4.7 – Bốn mức đặc tính sườn chuyển mạch trong thanh ghi `GPIOx_OSPEEDR` (lưu ý: `OSPEEDR` không thiết lập trực tiếp baud rate hay tần số truyền của giao tiếp).*

4. **`GPIOx->PUPDR` (Khối ④, `+0x0C`):** `00` = No pull, `01` = Pull-up, `10` = Pull-down, `11` = Reserved (Hình 4.10). Ví dụ trên Kit F4VE:
   - Bật **Pull-down (`10`)** cho `WK_UP` (`PA0`): `GPIOA->PUPDR = (GPIOA->PUPDR & ~(3UL << 0)) | (2UL << 0);`
   - Bật **Pull-up (`01`)** cho `K1` (`PE3`, vị trí `3 × 2 = 6`): `GPIOE->PUPDR = (GPIOE->PUPDR & ~(3UL << 6)) | (1UL << 6);`

<div align="center">

![Bản đồ bit và bảng cấu hình thanh ghi GPIOx_PUPDR trên STM32F407](assets/ch04/fig_04_9_gpio_pupdr.png)

*Hình 4.10 – Bản đồ thanh ghi và bảng cấu hình `GPIOx_PUPDR` (thuộc Khối ④; Phỏng theo RM0090 Rev 21, Mục 8.4.4).*

</div>

5. **`GPIOx->IDR` (Khối ③, `+0x10`):** Thanh ghi chỉ đọc phản ánh **mức logic đo được thực tế tại 16 chân vật lý** (Hình 4.11). Cần phân biệt rõ: `ODR` lưu giá trị chốt đầu ra do CPU yêu cầu, còn `IDR` phản ánh điện áp thật tại chân (ngay cả khi chân đang là Output, nếu mạch ngoài kéo ghì chân Open-Drain hoặc chập tải, `IDR` có thể khác `ODR` — `IDR` không phải bản sao đơn thuần của `ODR`).

<div align="center">

![Bản đồ bit thanh ghi ngõ vào GPIOx_IDR theo RM0090 Rev 21](assets/ch04/fig_04_10_gpio_idr.png)

*Hình 4.11 – Bản đồ thanh ghi `GPIOx_IDR` (thuộc Khối ③; Phỏng theo RM0090 Rev 21, Mục 8.4.5).*

</div>

6. **`GPIOx->ODR` (`+0x14`) và `GPIOx->BSRR` (`+0x18`, đều thuộc Khối ② – Hình 4.12 và Hình 4.13):**
   - Sửa bit trên `ODR` bằng `|=` hoặc `&= ~` thực hiện chu trình 3 bước **Read-Modify-Write (`LDR → ORR/BIC → STR`)**. Nếu `main()` vừa đọc `ODR`, một ngắt ISR xen ngang cập nhật bit của chân khác trên cùng cổng, rồi `main()` ghi đè giá trị cũ đã sửa xuống lại thì cập nhật của ISR bị mất (lỗi tranh chấp **Race Condition**).
   - Thanh ghi chỉ ghi **`BSRR`** tách thành 16 bit thấp `BS[15:0]` (ghi `1` để SET lên `3,3 V`) và 16 bit cao `BR[15:0]` (ghi `1` để RESET về `0 V`; nếu ghi `1` cả hai, `BS` được ưu tiên theo RM0090). Một lần ghi **`BSRR`** cho phép đặt/xóa các bit đầu ra được chỉ định mà không cần chu trình đọc–sửa–ghi trên `ODR`, giúp tránh kiểu tranh chấp mất cập nhật giữa các thao tác độc lập trên các chân khác nhau cùng cổng. Tuy nhiên, không nên hiểu nhầm rằng `BSRR` tự bảo đảm tính nguyên tử cho mọi chuỗi thao tác phần mềm phức tạp hay hỗ trợ Toggle trực tiếp.

<div align="center">

![Bản đồ bit thanh ghi dữ liệu ngõ ra GPIOx_ODR theo RM0090 Rev 21](assets/ch04/fig_04_11_gpio_odr.png)

*Hình 4.12 – Bản đồ thanh ghi `GPIOx_ODR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.6).*

</div>

<div align="center">

![Bản đồ bit thanh ghi đặt xóa đơn lẻ GPIOx_BSRR theo RM0090 Rev 21](assets/ch04/fig_04_12_gpio_bsrr.png)

*Hình 4.13 – Bản đồ thanh ghi `GPIOx_BSRR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.7).*

</div>

7. **`GPIOx->LCKR` (`+0x1C`):** Khóa các thanh ghi **cấu hình** (`MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFRL`, `AFRH`) tới lần Reset kế tiếp qua chuỗi khóa bit `LCKK`; không khóa dữ liệu `IDR`/`ODR`/`BSRR`.
8. **`GPIOx->AFR[0]` (`AFRL`, `+0x20`) & `GPIOx->AFR[1]` (`AFRH`, `+0x24`, thuộc Khối ①):** Chọn 1 trong 16 chức năng thay thế `AF0–AF15` cho STM32F405xx/07xx theo Bảng 4.8 (ví dụ `PA9` làm `USART1_TX` ghi `0x7` vào `AFR[1]` bit `[7:4]`):

| Mã 4-bit | Ký hiệu | Ngoại vi ánh xạ trên STM32F405xx/07xx (RM0090 Rev 21, Figure 26) |
| :-: | :-: | :--- |
| `0000` | `AF0` | Hệ thống (`SWD`/`JTAG`, `RTC_50Hz`, `MCO1`/`MCO2`) |
| `0001` | `AF1` | `TIM1`, `TIM2` |
| `0010` | `AF2` | `TIM3`, `TIM4`, `TIM5` |
| `0011` | `AF3` | `TIM8`, `TIM9`, `TIM10`, `TIM11` |
| `0100` | `AF4` | `I2C1`, `I2C2`, `I2C3` |
| `0101` | `AF5` | `SPI1`, `SPI2` / `I2S2` |
| `0110` | `AF6` | `SPI3` / `I2S3` |
| `0111` | `AF7` | `USART1`, `USART2`, `USART3` |
| `1000` | `AF8` | `UART4`, `UART5`, `USART6` |
| `1001` | `AF9` | `CAN1`, `CAN2`, `TIM12`, `TIM13`, `TIM14` |
| `1010` | `AF10` | `USB OTG_FS`, `USB OTG_HS` |
| `1011` | `AF11` | `ETH` (Ethernet MII / RMII) |
| `1100` | `AF12` | `FSMC`, `SDIO`, `OTG_HS` (chế độ FS) |
| `1101` | `AF13` | `DCMI` (Camera interface) |
| `1110` | `AF14` | Không sử dụng trên STM32F407 |
| `1111` | `AF15` | `EVENTOUT` |

*Bảng 4.8 – Bảng đầy đủ 16 nhóm chức năng thay thế `AF0–AF15` trên STM32F405xx/07xx (Phỏng theo RM0090 Rev 21, Figure 26, trang 275). Lưu ý: không phải mọi chân đều hỗ trợ mọi mã AF; luôn tra bảng Alternate Function Mapping theo đúng chân và gói vỏ LQFP100 trong Datasheet DS8626.*

---

### 4.1.7 Giới hạn điện và nguyên tắc bảo vệ chân GPIO

GPIO là chân tín hiệu logic, không phải ngõ cấp công suất cho tải tùy ý. Khi thiết kế mạch thực hành, phải đối chiếu datasheet của đúng mã STM32F407 và sơ đồ bo mạch để xác định giới hạn điện áp, dòng sink/source trên mỗi chân, tổng dòng theo nhóm chân và tổng dòng qua các chân nguồn. Không dùng một giá trị dòng tối đa tuyệt đối trong datasheet như dòng vận hành khuyến nghị.

- Không nối trực tiếp LED trần vào GPIO; phải dùng điện trở hạn dòng phù hợp.
- Không điều khiển trực tiếp động cơ, cuộn relay, loa công suất hoặc tải có dòng lớn từ GPIO; dùng tầng transistor/MOSFET/driver phù hợp và mạch bảo vệ tải cảm.
- Khi dùng nguồn ngoài, phải kiểm tra tương thích mức logic và nối chung GND khi cần tham chiếu tín hiệu.
- Không giả định mọi chân STM32F407 đều chịu được 5 V. Khả năng 5V-tolerant phụ thuộc chân, chế độ cấu hình và điều kiện datasheet; chân analog và một số cấu hình đặc biệt có giới hạn khác.
- Trạng thái LED trên kit có thể active-low hoặc active-high. Phải xác nhận bằng sơ đồ mạch/đo kiểm, không suy luận từ tên LED.

Trong các bài Lab dùng LED onboard F4VE, tài liệu sẽ ghi rõ mức tích cực theo phiên bản bo mạch được xác nhận. Nếu chưa xác minh được sơ đồ/revision, xem pin map là giả định thực hành và kiểm tra trước khi cấp nguồn.


## 4.2 Lập trình GPIO bằng thanh ghi và đóng gói thư viện CMSIS

### 4.2.1 Điều khiển chân GPIO

Vận dụng lập trình Bare-metal hoàn chỉnh để điều khiển nhấp nháy **LED1 ở chân `PA6`** trên Kit F4VE (mở rộng từ Mục 4.1.4). Chương trình tuân thủ quy tắc **nạp sẵn mức tắt `HIGH` (`3,3 V`) qua `BSRR` trước khi chuyển `PA6` sang Output** để tránh lóe sáng LED giả lúc cấp nguồn:

```c
/* ==============================================================================
 * BÀI MẪU BARE-METAL: NHẤP NHÁY LED1 (PA6 - Active-Low) BẰNG THANH GHI CMSIS
 * Kit mục tiêu: STM32F407VET6 (F4VE) | Tham chiếu: RM0090 Rev 21 (Ch.7 & Ch.8)
 * ============================================================================== */
#include "stm32f4xx.h"

/* Hàm trễ minh họa bằng vòng lặp phần mềm (không chính xác thời gian; chỉ dùng ở Ch.4,
 * từ Chương 5 thay bằng SysTick và Chương 7 thay bằng Timer phần cứng) */
static void delay_approx(volatile uint32_t count) {
    while (count--) {
        for (volatile uint32_t i = 0; i < 3000U; i++) {
            __asm("NOP");
        }
    }
}

int main(void) {
    /* Bước 1: Cấp xung nhịp GPIOA trên bus AHB1 [RM0090 Rev 21, Mục 7.3.10] */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;                      /* Đọc đồng bộ tín hiệu cấp clock trên bus */

    /* Bước 2: Nạp sẵn mức HIGH (TẮT LED1 Active-Low) trước khi bật Output */
    GPIOA->BSRR = (1UL << 6);

    /* Bước 3: Khối ①②④ — PA6 = Output (01), Push-Pull (0), Low Speed (00), No Pull (00) */
    GPIOA->MODER   &= ~(0x3UL << 12);
    GPIOA->MODER   |=  (0x1UL << 12);
    GPIOA->OTYPER  &= ~(1UL << 6);
    GPIOA->OSPEEDR &= ~(0x3UL << 12);
    GPIOA->PUPDR   &= ~(0x3UL << 12);

    /* Bước 4: Vòng lặp điều khiển bằng BSRR (ghi đơn lẻ, tránh Read-Modify-Write) */
    while (1) {
        GPIOA->BSRR = (1UL << (6 + 16));     /* BR6 = 1 -> PA6 = 0 V -> LED1 SÁNG */
        delay_approx(500);

        GPIOA->BSRR = (1UL << 6);            /* BS6 = 1 -> PA6 = 3,3 V -> LED1 TẮT */
        delay_approx(500);
    }
}
```

> [!NOTE] **Giới hạn của `delay_approx()` và kiểm chứng 5 điểm dừng trên Debugger:**
> Vòng lặp `delay_approx()` chỉ dùng minh họa ban đầu vì thời gian trễ phụ thuộc tần số CPU, mức tối ưu hóa compiler (`-O0`/`-O2`) và mã máy sinh ra, đồng thời khóa cứng CPU khiến chương trình không thể vừa nhấp nháy LED vừa đọc nút nhấn nhạy bén (từ Chương 5 thay bằng SysTick và Chương 7 bằng Timer). Đặt 5 Breakpoint tương ứng trong `main()` để kiểm chứng:
>
> | Điểm dừng Breakpoint | Thanh ghi quan sát (*System Viewer / SFRs*) | Giá trị mong đợi |
> | :--- | :--- | :--- |
> | Sau Bước 1 (bật clock) | `RCC->AHB1ENR` | Bit `0` (`GPIOAEN`) = `1` |
> | Sau Bước 2 (nạp mức nghỉ) | `GPIOA->ODR` | `ODR[6]` = `1` (LED1 sẵn sàng ở trạng thái Tắt) |
> | Sau Bước 3 (cấu hình PA6) | `GPIOA->MODER`, `OTYPER` | `MODER[13:12]` = `01`, `OTYPER[6]` = `0` |
> | Sau lệnh bật LED (`BSRR` bit 22) | `GPIOA->ODR` và LED D1 | `ODR[6]` = `0`, đèn LED D1 sáng |
> | Sau lệnh tắt LED (`BSRR` bit 6) | `GPIOA->ODR` và LED D1 | `ODR[6]` = `1`, đèn LED D1 tắt |

### 4.2.2 Đóng gói thư viện GPIO mức CMSIS

Khi xây dựng thư viện mức thấp không phụ thuộc HAL (dùng trong bài tập phân loại Mức 3), bên cạnh việc gom thao tác thanh ghi của 4 khối vào cặp tệp `.h/.c`, một driver có cấu trúc tốt cần **kiểm tra tính hợp lệ của tham số đầu vào** (`port != NULL`, `pin <= 15`, `mode`/`pull` nằm trong phạm vi hợp lệ) trước khi dịch bit và trả về mã trạng thái rõ ràng (`MyGPIO_Status_t`):

```c
/* ==================== FILE: my_gpio.h ==================== */
#ifndef MY_GPIO_H
#define MY_GPIO_H

#include <stddef.h>
#include "stm32f4xx.h"

typedef enum { MY_GPIO_OK = 0, MY_GPIO_ERROR = 1 }                                  MyGPIO_Status_t;
typedef enum { MY_GPIO_IN = 0, MY_GPIO_OUT = 1, MY_GPIO_AF = 2, MY_GPIO_ANALOG = 3 } MyGpioMode_t;
typedef enum { MY_GPIO_NOPULL = 0, MY_GPIO_PULLUP = 1, MY_GPIO_PULLDOWN = 2 }       MyGpioPull_t;

MyGPIO_Status_t MyGPIO_EnableClock(GPIO_TypeDef *port);
MyGPIO_Status_t MyGPIO_ConfigPin(GPIO_TypeDef *port, uint8_t pin, MyGpioMode_t mode,
                                 uint8_t open_drain, MyGpioPull_t pull);
MyGPIO_Status_t MyGPIO_WritePin(GPIO_TypeDef *port, uint8_t pin, uint8_t level);
MyGPIO_Status_t MyGPIO_TogglePin(GPIO_TypeDef *port, uint8_t pin);
uint8_t         MyGPIO_ReadPin(GPIO_TypeDef *port, uint8_t pin);

#endif /* MY_GPIO_H */
```

```c
/* ==================== FILE: my_gpio.c ==================== */
#include "my_gpio.h"

MyGPIO_Status_t MyGPIO_EnableClock(GPIO_TypeDef *port) {
    if (port == GPIOA)      { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN; }
    else if (port == GPIOB) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN; }
    else if (port == GPIOC) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN; }
    else if (port == GPIOD) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIODEN; }
    else if (port == GPIOE) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOEEN; }
    else if (port == GPIOH) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOHEN; }
    else                    { return MY_GPIO_ERROR; }
    (void)RCC->AHB1ENR;
    return MY_GPIO_OK;
}

MyGPIO_Status_t MyGPIO_ConfigPin(GPIO_TypeDef *port, uint8_t pin, MyGpioMode_t mode,
                                 uint8_t open_drain, MyGpioPull_t pull) {
    if ((port == NULL) || (pin > 15U) || (mode > MY_GPIO_ANALOG) || (pull > MY_GPIO_PULLDOWN)) {
        return MY_GPIO_ERROR;
    }
    uint32_t shift2 = (uint32_t)pin * 2U;
    port->MODER   = (port->MODER   & ~(0x3UL << shift2)) | ((uint32_t)mode << shift2);
    port->OTYPER  = (port->OTYPER  & ~(1UL << pin))      | ((uint32_t)(open_drain ? 1U : 0U) << pin);
    port->OSPEEDR &= ~(0x3UL << shift2);                 /* Low speed mặc định */
    port->PUPDR   = (port->PUPDR   & ~(0x3UL << shift2)) | ((uint32_t)pull << shift2);
    return MY_GPIO_OK;
}

MyGPIO_Status_t MyGPIO_WritePin(GPIO_TypeDef *port, uint8_t pin, uint8_t level) {
    if ((port == NULL) || (pin > 15U)) { return MY_GPIO_ERROR; }
    port->BSRR = level ? (1UL << pin) : (1UL << (pin + 16U));
    return MY_GPIO_OK;
}

/* Lưu ý: đọc ODR rồi ghi BSRR có khoảng hở giữa hai lệnh -> KHÔNG phải toggle phần cứng nguyên tử
 * nếu nhiều ngữ cảnh (main & ISR) cùng đảo chung một chân */
MyGPIO_Status_t MyGPIO_TogglePin(GPIO_TypeDef *port, uint8_t pin) {
    if ((port == NULL) || (pin > 15U)) { return MY_GPIO_ERROR; }
    uint32_t mask = (1UL << pin);
    uint32_t odr  = port->ODR;
    port->BSRR    = ((odr & mask) << 16U) | (~odr & mask);
    return MY_GPIO_OK;
}

uint8_t MyGPIO_ReadPin(GPIO_TypeDef *port, uint8_t pin) {
    if ((port == NULL) || (pin > 15U)) { return 0U; }
    return (port->IDR & (1UL << pin)) ? 1U : 0U;
}
```

---

## 4.3 Cấu hình CubeMX và lập trình GPIO bằng STM32Cube HAL

### 4.3.1 Khởi tạo dự án và cấu hình chân GPIO trên STM32CubeMX

1. **Chọn vi điều khiển (`MCU Selector`):** Tìm và chọn mã chip **`STM32F407VETx`** của Kit F4VE (Hình 4.14).

<div align="center">

![Chọn vi điều khiển STM32F407VET6 trên STM32CubeMX](assets/ch04/cubemx_01_mcu_selector.png)

*Hình 4.14 – Lựa chọn vi điều khiển STM32F407VET6 trên STM32CubeMX (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

2. **Bật mạch nạp SWD (`System Core → SYS → Debug = Serial Wire`):** Bảo vệ `PA13`/`PA14` khỏi bị cấu hình nhầm thành GPIO thường (Hình 4.15).

<div align="center">

![Cấu hình giao diện nạp gỡ lỗi Serial Wire trên STM32CubeMX](assets/ch04/cubemx_02_sys_swd.png)

*Hình 4.15 – Cấu hình mạch nạp gỡ lỗi Serial Wire (SWD) trong mục System Core/SYS (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

3. **Bật thạch anh ngoài 8 MHz (`System Core → RCC → HSE = Crystal/Ceramic Resonator`):** Kích hoạt hai chân `PH0`/`PH1` cho thạch anh 8 MHz trên Kit F4VE (Hình 4.16).

<div align="center">

![Kích hoạt thạch anh ngoài HSE trong mục RCC của STM32CubeMX](assets/ch04/cubemx_03_rcc_hse.png)

*Hình 4.16 – Kích hoạt thạch anh ngoài HSE trong mục RCC (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

4. **Gán và tinh chỉnh chân `PA6` (`GPIO_Output`):** Chọn **GPIO Output Level = High** (tắt sẵn LED1 Active-Low lúc khởi động), **Mode = Output Push Pull**, **Pull = No pull-up/down**, **Speed = Low** (Hình 4.17 và Hình 4.18).

<div align="center">

![Cấu hình chân PA6 làm GPIO_Output trên STM32CubeMX](assets/ch04/cubemx_04_pa6_pinout.png)

*Hình 4.17 – Thiết lập chân `PA6` làm `GPIO_Output` trên sơ đồ chân Pinout (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Tinh chỉnh thông số ngõ ra GPIO cho chân PA6 trên STM32CubeMX](assets/ch04/cubemx_05_pa6_config.png)

*Hình 4.18 – Tinh chỉnh thông số ngõ ra cho chân `PA6` (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

5. **Thiết lập Clock Tree `168 MHz` và sinh mã (`Project Manager`):** Cấu hình nhanh `HSE = 8 MHz → PLLCLK → HCLK = 168 MHz` theo quy chuẩn đã phân tích chi tiết ở **Chương 2** (Hình 4.19). Trong `Project Manager`, chọn Toolchain (`MDK-ARM` hoặc `STM32CubeIDE`), bật tùy chọn tách riêng cặp `.c/.h` cho từng ngoại vi rồi nhấn **GENERATE CODE** (Hình 4.20 và Hình 4.21).
   - **Kiểm tra cấu trúc mã do CubeMX sinh ra (truy ngược về thanh ghi):** Sau khi mở dự án, sinh viên cần định vị chính xác: hàm `main()` (gọi `HAL_Init()`, `SystemClock_Config()`, `MX_GPIO_Init()`), cấu trúc `GPIO_InitTypeDef` và lệnh `HAL_GPIO_Init()` trong `gpio.c`, và các khối đánh dấu `/* USER CODE BEGIN ... */` – `/* USER CODE END ... */` (chỉ viết mã người dùng trong các khối này để không bị xóa khi sinh lại mã).

<div align="center">

![Cấu hình cây xung nhịp HCLK 168 MHz trên STM32CubeMX](assets/ch04/cubemx_06_clock_168mhz.png)

*Hình 4.19 – Cấu hình cây xung nhịp đạt tần số `HCLK = 168 MHz` (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Thiết lập dự án và Toolchain trong Project Manager của STM32CubeMX](assets/ch04/cubemx_07_project_manager.png)

*Hình 4.20 – Thiết lập dự án và chọn Toolchain/IDE trong Project Manager (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Cây thư mục dự án STM32F407 sinh tự động trên Keil MDK-ARM](assets/ch04/keil_08_project_tree.png)

*Hình 4.21 – Cấu trúc cây thư mục dự án sinh tự động trên Keil MDK-ARM (Nguồn: Chụp giao diện Keil MDK).*

</div>

### 4.3.2 Ánh xạ `GPIO_InitTypeDef`, các hàm HAL lõi và chống dội phím

Luồng ánh xạ từ lớp thư viện HAL xuống đúng các thanh ghi của 4 khối GPIO được tổng hợp trên Hình 4.22:

<div align="center">

![Ánh xạ cấu trúc GPIO_InitTypeDef và các hàm HAL GPIO xuống thanh ghi phần cứng](assets/ch04/fig_04_19_hal_gpio_register_map.png)

*Hình 4.22 – Mối liên hệ trực tiếp giữa cấu trúc `GPIO_InitTypeDef`, các hàm vận hành STM32Cube HAL và tập thanh ghi phần cứng GPIO/RCC (Phỏng theo RM0090 Rev 21 và mã nguồn STM32CubeF4 HAL).*

</div>

Bản chất phần cứng bên dưới ba hàm vận hành lõi của HAL khớp hoàn toàn với `my_gpio.c` ở Mục 4.2.2:
- **`HAL_GPIO_WritePin(GPIOx, GPIO_Pin, PinState)`:** Ghi đơn lẻ vào `GPIOx->BSRR` (`GPIO_Pin` khi `SET`, `(uint32_t)GPIO_Pin << 16U` khi `RESET`).
- **`HAL_GPIO_TogglePin(GPIOx, GPIO_Pin)`:** Trên STM32CubeF4 hiện hành, hàm đọc `odr = GPIOx->ODR` rồi ghi `GPIOx->BSRR = ((odr & pin) << 16U) | (~odr & pin)`. Do vẫn có bước đọc `ODR` trước khi ghi `BSRR`, thao tác này không bảo đảm nguyên tử nếu nhiều ngữ cảnh cùng đảo **một** chân.
- **`HAL_GPIO_ReadPin(GPIOx, GPIO_Pin)`:** Kiểm tra `(GPIOx->IDR & GPIO_Pin) != 0` để trả về `GPIO_PIN_SET` hoặc `GPIO_PIN_RESET` (chỉ đọc **một** chân mỗi lần gọi).

**Hai cơ chế đặc trưng dùng xuyên suốt thư viện STM32Cube HAL (từ Chương 4 đến Chương 15):**

1. **Nhóm Macro thao tác mặt nạ bit (Bitmask Macros trong `stm32f4xx.h`):** Bên dưới mọi hàm HAL là bộ macro chuẩn hóa truy cập thanh ghi: `SET_BIT(REG, BIT)` (đặt bit), `CLEAR_BIT(REG, BIT)` (xóa bit), `READ_BIT(REG, BIT)` (đọc bit) và **`MODIFY_REG(REG, CLEARMASK, SETMASK)`**. Macro `MODIFY_REG` xóa các bit cũ theo `CLEARMASK` rồi nạp giá trị mới `SETMASK` trong một biểu thức, kết hợp hằng mặt nạ CMSIS (`_Pos`, `_Msk` và `GPIO_PIN_x = 1U << x`).
2. **Cơ chế trả về trạng thái `HAL_StatusTypeDef` (`HAL_OK`) và kiểm tra tham số `assert_param()`:**
   - **Phân biệt kiểu trả về thực tế của các hàm HAL GPIO:** Không phải mọi hàm HAL đều trả về `HAL_StatusTypeDef`. Cụ thể trong nhóm GPIO: `HAL_GPIO_Init()`, `HAL_GPIO_WritePin()` và `HAL_GPIO_TogglePin()` có kiểu trả về **`void`**; `HAL_GPIO_ReadPin()` trả về **`GPIO_PinState`** (`GPIO_PIN_SET`/`GPIO_PIN_RESET`); chỉ **`HAL_GPIO_LockPin()`** (cùng phần lớn hàm khởi tạo/truyền nhận ngoại vi khác như `HAL_Init()`, `HAL_RCC_ClockConfig()`, `HAL_TIM_Base_Init()`, `HAL_UART_Transmit()`) trả về **`HAL_StatusTypeDef`** gồm 4 mã (`stm32f4xx_hal_def.h`):
     - `HAL_OK` (`0x00U`): hàm HAL hoàn tất thành công theo logic kiểm tra nội bộ của hàm đó *(không mặc nhiên hiểu là toàn bộ mạch ngoài đều hoạt động đúng)*.
     - `HAL_ERROR` (`0x01U`): lỗi tham số, sai trình tự hoặc không xác nhận được trạng thái mong đợi.
     - `HAL_BUSY` (`0x02U`): ngoại vi đang bị khóa (`__HAL_LOCK`) bởi một phiên làm việc khác chưa kết thúc.
     - `HAL_TIMEOUT` (`0x03U`): quá hạn chờ `Timeout` (đếm theo `HAL_GetTick()`) mà cờ phần cứng chưa đáp ứng.
   - **Cách vận hành bên trong hàm HAL (đối chiếu theo gói STM32CubeF4 v1.27+ / v1.28):** Khi phân tích bất kỳ hàm HAL nào, sinh viên truy ngược theo 3 lớp: *Mã ứng dụng gọi API HAL → Mã nguồn HAL đọc/ghi thanh ghi → Thanh ghi tác động mạch phần cứng*. Các hàm HAL thường đi qua kiểm tra tham số `assert_param()` (`IS_GPIO_PIN()`, `IS_GPIO_MODE()`; kích hoạt khi bật `USE_FULL_ASSERT`), kiểm tra khóa tài nguyên, thao tác thanh ghi có `Timeout` và trả mã trạng thái.
   - **Phân tích trực tiếp trên `HAL_GPIO_LockPin()` tại Chương 4:** Hàm thực thi đúng chuỗi ghi 4 bước lên `LCKR` (`LCKK=1|pin` → `pin` → `LCKK=1|pin` → đọc `LCKR`) rồi kiểm tra bit `LCKK` (bit 16): nếu bằng `1` thì trả `HAL_OK`, ngược lại trả `HAL_ERROR`. Ngay từ `main.c`, ta luôn kiểm tra kết quả `!= HAL_OK` để chuyển vào `Error_Handler()`:

```c
/* Ví dụ thực tế tại Chương 4: dùng MODIFY_REG, khóa cấu hình PA6 và kiểm tra HAL_OK */
MODIFY_REG(GPIOA->MODER, GPIO_MODER_MODER6_Msk, (0x1UL << GPIO_MODER_MODER6_Pos));

/* Khóa cứng cấu hình PA6 (LED1) sau khi khởi tạo xong để tránh bị ghi đè nhầm tới khi Reset */
HAL_StatusTypeDef st = HAL_GPIO_LockPin(GPIOA, GPIO_PIN_6);
if (st != HAL_OK) {
    /* Xử lý lỗi thực tế trên Kit F4VE: bật sáng LED2 (PA7) báo lỗi và dừng kiểm tra trên Debugger */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET);
    Error_Handler();
}
```

> [!TIP] **Nguyên tắc lập trình xuyên suốt với `HAL_StatusTypeDef`:**
> Mọi hàm HAL trả về `HAL_StatusTypeDef` (từ `HAL_RCC_*`, `HAL_GPIO_LockPin` ở Chương 4 đến `HAL_TIM_*`, `HAL_ADC_*`, `HAL_UART_*` ở các chương sau) đều cần kiểm tra `!= HAL_OK`. Với các hàm truyền thông, ta có thể phân nhánh riêng `HAL_BUSY` và `HAL_TIMEOUT` để phát hiện sớm lỗi phần cứng trên Debugger.

**Chống dội phím hai cạnh phi khóa (Two-Edge Non-blocking Debounce):**
Các hàm tạo trễ `HAL_Delay()` và đọc mốc thời gian `HAL_GetTick()` dựa trên bộ định thời lõi **SysTick** *(xem chi tiết ở Chương 5)*. Nếu chỉ chống dội lúc nhấn mà bỏ qua lúc nhả, xung dội khi thả nút có thể tạo ra sự kiện nhấn giả. Thuật toán xác nhận ổn định ở **cả hai cạnh nhấn và nhả** (minh họa trên **Hình 4.23**) phân biệt rạch ròi ba khái niệm: **phát hiện mức** (*level detection*), **phát hiện cạnh** (*edge detection*) và **sự kiện nhấn hợp lệ sau chống dội** (*debounced press event*):

<div align="center">

![Lưu đồ thuật toán chống dội phím hai cạnh phi khóa và phân biệt mức, cạnh, sự kiện](assets/ch04/fig_04_two_edge_debounce_fsm.png)

*Hình 4.23 – Lưu đồ thuật toán chống dội phím hai cạnh phi khóa (`20 ms` cho cả nhấn và nhả) và phân biệt phát hiện mức, phát hiện cạnh với sự kiện sau chống dội.*

</div>

```c
#include <stdbool.h>

typedef enum { BTN_EVT_NONE = 0, BTN_EVT_PRESSED, BTN_EVT_RELEASED } ButtonEvent_t;

typedef struct {
    GPIO_TypeDef *port;
    uint16_t      pin;
    GPIO_PinState active_level;   /* GPIO_PIN_SET cho WK_UP; GPIO_PIN_RESET cho K0/K1 */
    bool          last_raw;       /* Mức đọc ở vòng quét ngay trước đó */
    bool          stable_state;   /* Trạng thái logic đã xác nhận ổn định */
    uint32_t      last_change_ms; /* Thời điểm phát hiện thay đổi mức gần nhất */
} ButtonDeb_t;

ButtonEvent_t Button_Update(ButtonDeb_t *btn, uint32_t debounce_ms) {
    uint32_t now = HAL_GetTick();                         /* Đọc mốc ms từ SysTick (Chương 5) */
    bool raw = (HAL_GPIO_ReadPin(btn->port, btn->pin) == btn->active_level);

    if (raw != btn->last_raw) {
        btn->last_raw       = raw;
        btn->last_change_ms = now;                        /* Đặt lại bộ đếm ổn định cho cả nhấn & nhả */
    }
    if (((now - btn->last_change_ms) >= debounce_ms) && (raw != btn->stable_state)) {
        btn->stable_state = raw;
        return btn->stable_state ? BTN_EVT_PRESSED : BTN_EVT_RELEASED;
    }
    return BTN_EVT_NONE;
}
```

### 4.3.3 Quy trình khởi tạo an toàn và đối chiếu Debugger

Trên các mạch có tải **tích cực thấp (Active-Low)** như LED1 (`D1 – PA6`) và LED2 (`D3 – PA7`) của Kit F4VE, người mới lập trình thường gặp hiện tượng **lóe sáng LED lúc cấp nguồn** (*startup glitch*): ngay khi bật nguồn hoặc Reset, LED tự chớp sáng một nhịp ngắn dù chương trình có chủ ý tắt đèn từ đầu.

- **Nguyên nhân phần cứng:** Ngay sau Reset, toàn bộ thanh ghi chốt ngõ ra `GPIOA->ODR` có giá trị mặc định bằng `0`. Nếu gọi `HAL_GPIO_Init()` chuyển `PA6` sang `Output Push-Pull` **trước**, tầng lái lập tức kéo chân xuống `0 V` làm LED sáng lên ngay. Phải đến câu lệnh tắt LED kế tiếp chân mới lên `3,3 V`, tạo ra một xung sáng giả ngắn giữa hai lệnh.
- **Tác hại thực tế:** Với LED chỉ gây nháy mất thẩm mỹ, nhưng nếu chân GPIO tích cực thấp điều khiển **rơ-le, còi báo, van điện từ, chân kích công suất** hoặc **chân Reset/Chip-Select của IC ngoại vi**, xung giả ngắn này có thể gây đóng cắt nhầm, giật cơ cấu chấp hành hoặc làm treo thiết bị lúc khởi động.
- **Hướng khắc phục:** Ghi sẵn mức nghỉ an toàn (`GPIO_PIN_SET = 3,3 V` cho tải Active-Low) vào `BSRR`/`ODR` **trước** khi gọi `HAL_GPIO_Init()` chuyển chân sang Output. Nhờ đó, ngay thời điểm chuyển sang ngõ ra, chân xuất thẳng mức `3,3 V` mà không đi qua `0 V`.

Trình tự 4 bước khởi tạo an toàn bằng thư viện HAL nhằm triệt tiêu hiện tượng này được minh họa trên Hình 4.24:

<div align="center">

![Trình tự 4 bước khởi tạo an toàn bằng HAL GPIO tránh nháy LED giả lúc cấp nguồn](assets/ch04/fig_04_22_safe_init_4steps.png)

*Hình 4.24 – Trình tự 4 bước khởi tạo an toàn bằng HAL GPIO nhằm triệt tiêu xung nháy LED giả lúc cấp nguồn (Phỏng theo STM32CubeF4 HAL).*

</div>

Bên cạnh trình tự khởi tạo 4 bước ở Hình 4.24, để viết mã sạch và tránh lỗi cấu hình sai chân khi lập trình trên Kit F4VE, người học cần tuân thủ hai quy ước phần cứng và phần mềm then chốt. Thứ nhất, các linh kiện trên board có cực tính khác nhau: hai LED (`D1 – PA6`, `D3 – PA7`) và hai nút nhấn (`K0 – PE4`, `K1 – PE3`) hoạt động theo mức **Active-Low**, còn nút `WK_UP` (`PA0`) theo mức **Active-High**. Thứ hai, trường `.Pin` của HAL nhận **mặt nạ bit `(1U << n)`** (ví dụ `GPIO_PIN_6 = 0x0040`), tuyệt đối không truyền số thứ tự chân (`6`). Hai quy ước này được tổng hợp trực quan trên Hình 4.25:

<div align="center">

![Quy ước mức tích cực của LED, nút nhấn trên Kit F4VE và quy tắc mặt nạ bit GPIO_PIN_x](assets/ch04/fig_04_23_f4ve_active_logic_pinmask.png)

*Hình 4.25 – Quy ước mức tích cực của LED, nút nhấn trên Kit F4VE và quy tắc mặt nạ bit `GPIO_PIN_x` trong HAL GPIO (Phỏng theo sơ đồ nguyên lý Kit F4VE và STM32CubeF4 HAL).*

</div>

Đóng gói mức tích cực phần cứng thành các macro gợi nhớ ngữ nghĩa và khởi tạo theo đúng 4 bước:

```c
/* Macro gợi nhớ mức tích cực theo sơ đồ nguyên lý Kit F4VE */
#define LED1_ON()       HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET) /* D1 (PA6): Active-Low */
#define LED1_OFF()      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET)
#define LED2_ON()       HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET) /* D3 (PA7): Active-Low */
#define LED2_OFF()      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET)

#define WKUP_PRESSED()  (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET)   /* PA0: Active-High */
#define K0_PRESSED()    (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) /* PE4: Active-Low  */
#define K1_PRESSED()    (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) /* PE3: Active-Low  */

static void LED_Button_Init(void) {
    /* Bước 3a: Khởi tạo mọi thành viên struct về 0 theo quy tắc aggregate initialization của C,
     * tránh các trường chưa gán mang giá trị bất định (không mặc nhiên đặt 0 cho byte padding) */
    GPIO_InitTypeDef gpio = {0};

    __HAL_RCC_GPIOA_CLK_ENABLE();             /* Bước 1: Cấp xung nhịp GPIOA */
    LED1_OFF();                               /* Bước 2: Nạp sẵn ODR6 = 1 trước khi sang Output */

    gpio.Pin   = GPIO_PIN_6;                  /* Bước 3b: Cấu hình PA6 Output Push-Pull, Low speed */
    gpio.Mode  = GPIO_MODE_OUTPUT_PP;
    gpio.Pull  = GPIO_NOPULL;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &gpio);

    /* Khi tái sử dụng cùng biến gpio cho chân khác chế độ, phải gán lại đầy đủ .Pin/.Mode/.Pull */
    gpio.Pin   = GPIO_PIN_0;                  /* Cấu hình PA0 (WK_UP) Input Pull-Down */
    gpio.Mode  = GPIO_MODE_INPUT;
    gpio.Pull  = GPIO_PULLDOWN;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &gpio);
}
```

Đặt điểm dừng sau `LED_Button_Init();` trên **Keil MDK (*System Viewer / Watch*)** hoặc **STM32CubeIDE (*SFRs / Live Expressions*)** để xác minh: `RCC->AHB1ENR[0] = 1`, `GPIOA->MODER[13:12] = 01`, `MODER[1:0] = 00`, `PUPDR[1:0] = 10` và `ODR[6] = 1`.

---

## 4.4 Tra cứu nhanh API, Macro và Chẩn đoán lỗi HAL GPIO

### 4.4.1 Tra cứu cấu trúc `GPIO_InitTypeDef`, hàm API và Macro HAL GPIO

| Trường `GPIO_InitTypeDef` | Khối (`①–④`) | Thanh ghi đích | Giá trị thường dùng | Lưu ý kỹ thuật |
| :--- | :-: | :--- | :--- | :--- |
| `.Pin` | **①–④** | Mặt nạ vị trí bit | `GPIO_PIN_0` … `GPIO_PIN_15`, `GPIO_PIN_All` | `GPIO_PIN_6 = (1U << 6) = 0x0040`, **không phải số 6** |
| `.Mode` | **①, ②** | `MODER`, `OTYPER` (+ `EXTI`) | `INPUT`, `OUTPUT_PP`, `OUTPUT_OD`, `AF_PP/OD`, `ANALOG`, `IT_*` | `IT_*` cần bật thêm NVIC (Ch. 6); Open-Drain cần trở kéo lên |
| `.Pull` | **④** | `PUPDR` | `GPIO_NOPULL`, `GPIO_PULLUP`, `GPIO_PULLDOWN` | F4VE: `WK_UP` = `PULLDOWN`; `K0`/`K1` = `PULLUP`; LED = `NOPULL` |
| `.Speed` | **②** | `OSPEEDR` | `GPIO_SPEED_FREQ_LOW`, `_MEDIUM`, `_HIGH`, `_VERY_HIGH` | LED/nút nhấn chọn `LOW` để giảm EMI và dòng đỉnh |
| `.Alternate` | **①** | `AFR[0]` / `AFR[1]` | `GPIO_AF7_USART1`, `GPIO_AF2_TIM3`, … | Chỉ có hiệu lực với `AF_PP`/`AF_OD`; tra Bảng 4.8 |

*Bảng 4.9 – Năm trường cấu hình của cấu trúc `GPIO_InitTypeDef` gắn với 4 khối chức năng.*

| Hàm API HAL GPIO | Khối (`①–④`) | Chức năng chính | Thanh ghi tương đương | Lưu ý / Sai sót dễ gặp |
| :--- | :-: | :--- | :--- | :--- |
| `HAL_GPIO_Init(GPIOx, &init)` | **①–④** | Cấu hình 1 hoặc nhiều chân | `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFR` | Bật clock trước; luôn khai báo `init = {0};` |
| `HAL_GPIO_DeInit(GPIOx, pin)` | **①–④** | Đưa chân về mặc định Reset | Xóa bit cấu hình về Input Floating | Không tự tắt clock trên `RCC->AHB1ENR` |
| `HAL_GPIO_WritePin(GPIOx, pin, st)` | **②** | Xuất mức `SET` / `RESET` | Ghi đơn lẻ `GPIOx->BSRR` | LED Kit F4VE là Active-Low (`RESET` = sáng) |
| `HAL_GPIO_ReadPin(GPIOx, pin)` | **③** | Đọc mức logic tại chân | `(GPIOx->IDR & pin) != 0` | Chỉ truyền **một** chân mỗi lần đọc |
| `HAL_GPIO_TogglePin(GPIOx, pin)` | **②** | Đảo trạng thái ngõ ra | Đọc `ODR` rồi ghi `BSRR` | Không mặc định nguyên tử nếu nhiều ngữ cảnh đảo cùng 1 chân |
| `HAL_GPIO_LockPin(GPIOx, pin)` | **①–④** | Khóa cấu hình tới Reset | Chuỗi khóa `LCKK` trên `LCKR` | Không khóa đọc/ghi dữ liệu `IDR`/`ODR`/`BSRR` |
| `HAL_GPIO_EXTI_IRQHandler(pin)` | — | Xóa cờ EXTI & gọi Callback | Ghi `1` xóa `EXTI->PR` | Đặt trong `EXTIx_IRQHandler()` (xem Chương 6) |
| `HAL_GPIO_EXTI_Callback(pin)` | — | Hàm `__weak` xử lý ngắt | Mã người dùng trong ISR | Không gọi `HAL_Delay()` bên trong Callback |

*Bảng 4.10 – Bảng tra cứu gọn các hàm API HAL GPIO gắn với 4 khối chức năng.*

| Macro / Kiểu chuẩn HAL & CMSIS | Vai trò | Ví dụ sử dụng |
| :--- | :--- | :--- |
| `SET_BIT` / `CLEAR_BIT` / `READ_BIT(REG, MASK)` | Đặt, xóa hoặc đọc bit thanh ghi theo mặt nạ | `SET_BIT(RCC->AHB1ENR, RCC_AHB1ENR_GPIOAEN);` |
| `MODIFY_REG(REG, CLEAR_MSK, SET_MSK)` | Xóa trường bit cũ rồi ghi giá trị mới theo mặt nạ | `MODIFY_REG(GPIOA->MODER, 3UL << 12, 1UL << 12);` |
| `HAL_StatusTypeDef` (`OK`, `ERROR`, `BUSY`, `TIMEOUT`) | Kiểu trả về chuẩn kiểm tra kết quả thực thi của hàm HAL | `if (HAL_GPIO_LockPin(GPIOA, GPIO_PIN_6) != HAL_OK) { ... }` |
| `assert_param(expr)` (`IS_GPIO_PIN`, `IS_GPIO_MODE`) | Kiểm tra hợp lệ tham số đầu vào khi bật `USE_FULL_ASSERT` | `assert_param(IS_GPIO_PIN(GPIO_Pin));` |
| `__HAL_RCC_GPIOx_CLK_ENABLE()` / `_DISABLE()` | Bật (kèm đồng bộ bus) hoặc tắt clock cổng AHB1 (`x = A..E`) | `__HAL_RCC_GPIOA_CLK_ENABLE();` |
| `__HAL_RCC_GPIOx_IS_CLK_ENABLED()` | Kiểm tra bit cấp xung nhịp trong `RCC->AHB1ENR` | `if (!__HAL_RCC_GPIOA_IS_CLK_ENABLED()) { ... }` |
| `GPIO_PIN_0` … `GPIO_PIN_15`, `GPIO_PIN_All` | Mặt nạ bit 16-bit chọn từng chân hoặc cả cổng | `GPIO_PIN_6 \| GPIO_PIN_7` |
| `GPIO_PIN_SET`, `GPIO_PIN_RESET` | Hai hằng kiểu `GPIO_PinState` (mức `3,3 V` và `0 V`) | `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);` |

*Bảng 4.11 – Hệ thống Macro mặt nạ bit, kiểu kiểm tra trả về và Macro HAL GPIO dùng xuyên suốt giáo trình.*

### 4.4.2 Chẩn đoán 12 lỗi thường gặp khi lập trình GPIO

| STT | Hiện tượng quan sát | Phân loại & Nguyên nhân khả dĩ | Cách kiểm tra trên Debugger và khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | Chân không đổi mức dù lệnh chạy | *Cấu hình:* Chưa bật clock cho cổng GPIO | Xem `RCC->AHB1ENR`; gọi `__HAL_RCC_GPIOx_CLK_ENABLE()` trước `HAL_GPIO_Init()` |
| 2 | LED lóe sáng một nhịp lúc cấp nguồn | *Phần mềm:* `ODR` sau Reset = `0` (mức sáng LED Active-Low) khi chuyển sang Output | Gọi `HAL_GPIO_WritePin(..., GPIO_PIN_SET)` **trước** `HAL_GPIO_Init()` |
| 3 | Chế độ chân hoạt động thất thường | *Phần mềm:* Các thành viên chưa gán của `GPIO_InitTypeDef` mang giá trị bất định | Luôn khai báo `GPIO_InitTypeDef gpio = {0};` và gán lại đầy đủ khi tái sử dụng |
| 4 | LED bật/tắt ngược ý đồ | *Phần cứng/Logic:* Nhầm cực tính Active-Low của LED `D1`/`D3` | Dùng macro ngữ nghĩa `LED1_ON()` / `LED1_OFF()` theo sơ đồ Kit F4VE |
| 5 | Nút nhấn đọc ngược hoặc nhảy loạn | *Cấu hình:* Nhầm cực tính `WK_UP` với `K0`/`K1`, hoặc để Input Floating | Kiểm tra `PUPDR` và `IDR`; chọn `PULLDOWN` cho `PA0`, `PULLUP` cho `PE3`/`PE4` |
| 6 | Không tác dụng đúng chân, lại ảnh hưởng chân khác | *Phần mềm:* Truyền số chân (`6`) thay cho mặt nạ `GPIO_PIN_6` (`0x0040`) | Xem `MODER` thấy `MODER1`/`MODER2` đổi thay vì `MODER6`; luôn dùng `GPIO_PIN_x` |
| 7 | ST-Link mất kết nối nạp sau khi nạp code | *Cấu hình:* Cấu hình nhầm chân `PA13` (`SWDIO`) hoặc `PA14` (`SWCLK`) | Chọn *SYS → Debug = Serial Wire*; giữ nút Reset khi bấm Connect/Erase |
| 8 | Chọn `GPIO_MODE_IT_FALLING` nhưng không vào ngắt | *Cấu hình:* Chưa bật kênh ngắt tương ứng trong NVIC | Bổ sung `HAL_NVIC_SetPriority()` và `HAL_NVIC_EnableIRQ()` (Chương 6) |
| 9 | Nhấn hoặc nhả 1 lần nhưng bộ đếm tăng nhiều lần | *Phần cứng/Phần mềm:* Dội tiếp điểm cơ khí (`5–20 ms`, đo bằng Oscilloscope ở Lab 04B) | Áp dụng thuật toán chống dội **hai cạnh** phi khóa (Mục 4.3.2) |
| 10 | Chân cấu hình Output nhưng không ra tín hiệu | *Xung đột phần cứng:* Chân đang bị ngoại vi khác (AF) hoặc linh kiện onboard chiếm quyền | Kiểm tra `MODER`/`AFR` và Bảng xung đột chân Kit F4VE ở Chương 00 |
| 11 | Không đo thấy tín hiệu trên header mở rộng | *Phần cứng/Đo kiểm:* Dùng nhầm chân không có trên gói LQFP100 (`PF`, `PG`, `PI`) hoặc sai cổng | Đối chiếu sơ đồ chân Kit F4VE (chỉ có 82 chân I/O trên `PA–PE`, `PH0/PH1`) |
| 12 | Gọi `HAL_GPIO_ReadPin()` cho nhiều nút cùng lúc trả sai | *Phần mềm:* Truyền mặt nạ nhiều chân (`GPIO_PIN_3 \| GPIO_PIN_4`) vào `HAL_GPIO_ReadPin()` | `HAL_GPIO_ReadPin()` chỉ đọc **một** chân mỗi lần; đọc từng chân hoặc đọc trực tiếp `GPIOE->IDR` |

*Bảng 4.12 – Danh mục chẩn đoán 12 lỗi phổ biến (phân rõ lỗi phần mềm, cấu hình, phần cứng và đo kiểm) khi lập trình GPIO.*

---

## 4.5 Ứng dụng tổng hợp điều khiển GPIO

Để chuyển từ mức biết cấu hình một chân riêng lẻ sang **xây dựng một chương trình điều khiển số hoàn chỉnh**, ta thiết kế hệ thống đa mô-đun chạy phi khóa trên Kit F4VE gồm: đọc 3 nút nhấn chống dội hai cạnh (`WK_UP` trên `PA0`, `K0` trên `PE4`, `K1` trên `PE3`), **Máy trạng thái hữu hạn 4 chế độ (`MODE_0` đến `MODE_3`)**, điều khiển tuần tự 2 LED (`D1 – PA6`, `D3 – PA7`), bộ đếm tăng/giảm và giao diện mở rộng hiển thị.

### 4.5.1 Kiến trúc đa mô-đun và Máy trạng thái 4 chế độ (FSM)

Thay vì viết dồn toàn bộ logic vào một hàm, chương trình được tổ chức tách lớp rõ ràng thành các mô-đun `button.h/.c`, `led.h/.c`, `counter.h/.c`, `display.h/.c` và điều phối trong `main.c` như minh họa trên **Hình 4.26**:

<div align="center">

![Kiến trúc phần mềm đa mô-đun không chặn và máy trạng thái 4 chế độ điều khiển LED và bộ đếm](assets/ch04/fig_04_app_fsm_architecture.png)

*Hình 4.26 – Kiến trúc phần mềm đa mô-đun không chặn và sơ đồ Máy trạng thái 4 chế độ (`MODE_0` đến `MODE_3`) điều khiển tuần tự LED và bộ đếm tăng/giảm trên Kit F4VE.*

</div>

| Trạng thái FSM | Chức năng điều khiển | Tác động của nút nhấn (`WK_UP`, `K0`, `K1`) |
|:---:|:---|:---|
| **`MODE_0`** | **Điều khiển LED tuần tự 4 bước:** `D1 sáng` → `D3 sáng` → `Cả 2 sáng` → `Cả 2 tắt` (chu kỳ `400 ms`/bước) | Nhấn `WK_UP` chuyển sang `MODE_1` |
| **`MODE_1`** | **Nhấp nháy xen kẽ** `D1` và `D3` mỗi `400 ms` | Nhấn `WK_UP` chuyển sang `MODE_2` |
| **`MODE_2`** | **Nhấp nháy đồng thời** cả `D1` và `D3` mỗi `400 ms` | Nhấn `WK_UP` chuyển sang `MODE_3` |
| **`MODE_3`** | **Bộ đếm tăng/giảm (`0..99`):** hiển thị 2 bit thấp lên `D1`/`D3` (và qua `App_UpdateDisplay()`) | `K0` (`PE4`): tăng `+1`; `K1` (`PE3`): giảm `-1`; `WK_UP` quay về `MODE_0` |

*Bảng 4.13 – Bảng chuyển trạng thái của máy trạng thái 4 chế độ trong ứng dụng điều khiển GPIO tổng hợp.*

### 4.5.2 Triển khai chương trình điều khiển không chặn trên Kit F4VE

Khung triển khai hoàn chỉnh dưới đây sử dụng hàm `Button_Update()` chống dội hai cạnh ở Mục 4.3.2, bảo đảm không hàm nào chứa vòng lặp chờ chặn CPU:

```c
typedef enum { MODE_0_SEQ = 0, MODE_1_ALT, MODE_2_SYNC, MODE_3_COUNTER } AppMode_t;

static ButtonDeb_t g_btn_wkup = { GPIOA, GPIO_PIN_0, GPIO_PIN_SET,   false, false, 0U };
static ButtonDeb_t g_btn_k0   = { GPIOE, GPIO_PIN_4, GPIO_PIN_RESET, false, false, 0U };
static ButtonDeb_t g_btn_k1   = { GPIOE, GPIO_PIN_3, GPIO_PIN_RESET, false, false, 0U };

static AppMode_t   g_mode     = MODE_0_SEQ;
static uint8_t     g_seq_step = 0U;
static uint32_t    g_led_tick = 0U;
static uint8_t     g_counter  = 0U;         /* Giá trị bộ đếm 0..99 (quan sát trên Watch/Display) */
static bool        g_disp_dirty = true;     /* Chỉ cập nhật hiển thị khi trạng thái/đếm thay đổi */

void App_Init(void) {
    LED1_OFF();
    LED2_OFF();
    g_mode       = MODE_0_SEQ;
    g_seq_step   = 0U;
    g_counter    = 0U;
    g_led_tick   = HAL_GetTick();
    g_disp_dirty = true;
}

void App_ProcessButton(void) {
    /* 1. WK_UP (PA0): Chuyển vòng tròn 4 chế độ khi có sự kiện nhấn sau chống dội hai cạnh */
    if (Button_Update(&g_btn_wkup, 20U) == BTN_EVT_PRESSED) {
        g_mode       = (AppMode_t)((g_mode + 1U) % 4U);
        g_seq_step   = 0U;
        g_led_tick   = HAL_GetTick();
        g_disp_dirty = true;
    }
    /* 2. K0 (PE4) & K1 (PE3): Tăng / giảm bộ đếm khi đang ở MODE_3 */
    if (g_mode == MODE_3_COUNTER) {
        if ((Button_Update(&g_btn_k0, 20U) == BTN_EVT_PRESSED) && (g_counter < 99U)) {
            g_counter++;
            g_disp_dirty = true;
        }
        if ((Button_Update(&g_btn_k1, 20U) == BTN_EVT_PRESSED) && (g_counter > 0U)) {
            g_counter--;
            g_disp_dirty = true;
        }
    } else {
        (void)Button_Update(&g_btn_k0, 20U);
        (void)Button_Update(&g_btn_k1, 20U);
    }
}

void App_UpdateLed(void) {
    uint32_t now = HAL_GetTick();
    if (g_mode == MODE_3_COUNTER) {
        /* Hiển thị 2 bit thấp của bộ đếm ngay trên LED1 (bit 0) và LED2 (bit 1) của Kit F4VE */
        (g_counter & 0x01U) ? LED1_ON() : LED1_OFF();
        (g_counter & 0x02U) ? LED2_ON() : LED2_OFF();
        return;
    }
    if ((now - g_led_tick) < 400U) { return; }
    g_led_tick = now;

    if (g_mode == MODE_0_SEQ) {
        g_seq_step = (uint8_t)((g_seq_step + 1U) % 4U);
        switch (g_seq_step) {
            case 0U: LED1_ON();  LED2_OFF(); break;
            case 1U: LED1_OFF(); LED2_ON();  break;
            case 2U: LED1_ON();  LED2_ON();  break;
            default: LED1_OFF(); LED2_OFF(); break;
        }
    } else if (g_mode == MODE_1_ALT) {
        g_seq_step ^= 1U;
        if (g_seq_step) { LED1_ON();  LED2_OFF(); }
        else            { LED1_OFF(); LED2_ON();  }
    } else { /* MODE_2_SYNC */
        g_seq_step ^= 1U;
        if (g_seq_step) { LED1_ON();  LED2_ON();  }
        else            { LED1_OFF(); LED2_OFF(); }
    }
}

void App_UpdateDisplay(void) {
    if (!g_disp_dirty) { return; }
    g_disp_dirty = false;
    /* Mức cốt lõi: quan sát g_mode và g_counter trên Live Expressions / Watch của Debugger.
     * Mức mở rộng: gọi Display_ShowNumber(g_counter) khi có gắn module LED 7 đoạn hoặc LCD 16x2. */
}

/* Luồng vòng lặp chính trong main.c:
 *   App_Init();
 *   while (1) {
 *       App_ProcessButton();
 *       App_UpdateLed();
 *       App_UpdateDisplay();
 *   }
 */
```

### 4.5.3 Mở rộng hiển thị bộ đếm lên LED 7 đoạn hoặc LCD 16×2

Ứng dụng bộ đếm ở Mục 4.5.2 có hai mức triển khai rõ ràng:
- **Mức cốt lõi (chỉ cần Kit F4VE):** Lưu bộ đếm `g_counter` trên RAM, hiển thị nhị phân 2 bit thấp lên LED `D1`/`D3` và kiểm chứng trực tiếp trên cửa sổ *Watch / Live Expressions* của Debugger.
- **Mức ứng dụng mở rộng (khi có phần cứng ngoài):** Đưa `g_counter` ra **LED 7 đoạn** hoặc **màn hình LCD 16×2 (HD44780 4-bit)** như một bài tập điều khiển song song nhiều chân GPIO. Vì Kit F4VE không hàn sẵn hai linh kiện này, trước khi đấu dây và viết mã trong `display.c`, sinh viên **bắt buộc lập bảng đặc tả chân thực tế** (không tự suy đoán chân cố định) và đối chiếu tránh xung đột với Bảng xung đột chân ở Chương 00:

| Thiết bị hiển thị mở rộng | Các thông số phần cứng bắt buộc xác định trước khi lập trình | Tài liệu triển khai chi tiết |
|:---|:---|:---|
| **LED 7 đoạn đa chữ số** | Loại LED (Anode chung hay Cathode chung), 7 chân đoạn `a–g`, các chân chọn `digit`, giá trị điện trở hạn dòng, số chữ số và tần số quét làm tươi (tránh nhấp nháy). | Mục quét đa LED 7 thanh (Phụ lục A) |
| **Màn hình LCD 16×2 (4-bit)** | IC điều khiển tương thích HD44780, chân `RS`, `E`, `D4–D7`, nối `RW` xuống `GND` (chỉ ghi), nguồn cấp `5 V`, biến trở chỉnh tương phản `VO` và kiểm tra ngưỡng nhận mức logic `3,3 V`. | Mục LCD HD44780 4-bit (Phụ lục A) |

*Bảng 4.14 – Bảng yêu cầu xác định thông số phần cứng khi mở rộng hiển thị bộ đếm GPIO (xem mã nguồn và sơ đồ ghép nối chi tiết tại *Phụ lục A: Ghép nối ngoại vi cơ bản bằng GPIO (học ở học phần Ghép nối ngoại vi)*).*

### 4.5.4 Đối chiếu ba cấp độ lập trình điều khiển LED (`PA6`)

Để tổng kết xuyên suốt triết lý đi từ phần cứng lên phần mềm, bảng dưới đây đối chiếu cùng thao tác bật/tắt LED1 (`PA6`, Active-Low) theo 3 cấp độ: truy cập địa chỉ tuyệt đối, dùng cấu trúc chuẩn **CMSIS-Device** (`stm32f407xx.h`), và dùng thư viện **STM32Cube HAL**:

| Cấp độ lập trình | Mã nguồn tiêu biểu (bật sáng LED1 `PA6` = mức `0`) | Đặc điểm & Mối liên hệ phần cứng |
|:---|:---|:---|
| **1. Bare-metal (địa chỉ thô)** | `*(volatile uint32_t *)0x40020018UL = (1UL << 22);` | Ghi trực tiếp xuống địa chỉ `GPIOA_BSRR` (`0x4002 0018`); dễ sai địa chỉ nếu viết tay nhiều thanh ghi. |
| **2. Bare-metal dùng CMSIS-Device** | `GPIOA->BSRR = (1UL << 22);` | Vẫn là lập trình trực tiếp trên thanh ghi (1 lệnh `STR`), nhưng tên thanh ghi và địa chỉ được chuẩn hóa bởi `stm32f407xx.h`. |
| **3. Thư viện STM32Cube HAL** | `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);` | Gọi hàm bọc kiểm tra `assert_param()` rồi bên trong vẫn thực thi đúng `GPIOx->BSRR = (uint32_t)GPIO_Pin << 16U;`. |

*Bảng 4.15 – So sánh ba cấp độ lập trình cùng một thao tác điều khiển LED1 (`PA6`) trên Kit F4VE.*

---

## 4.6 Tổng kết chương, Câu hỏi vấn đáp và Bài tập phân tầng

### 4.6.1 Tóm tắt kiến thức cốt lõi và kết nối sang Chương 5

1. **4 khối chức năng cốt lõi (Hình 4.2):** Khối ① Chọn chế độ (`MODER`, `AFR`), Khối ② Ngõ ra (`ODR`, `BSRR`, `OTYPER`, `OSPEEDR`), Khối ③ Ngõ vào (Schmitt Trigger, `IDR`) và Khối ④ Kéo nội (`PUPDR`).
2. **Phân biệt mức điện áp – mức logic – cực tính tác động:** `3,3 V / 0 V` là điện áp vật lý; `1 / 0` trong `ODR`/`IDR` là mức logic; `Active-High / Active-Low` là quy ước tác động của tải hoặc nút nhấn (không đồng nhất Active-Low với Open-Drain).
3. **Tầng lái ngõ ra & giới hạn dòng:** Push-Pull chủ động cấp/rút dòng; Open-Drain chỉ kéo `0 V`, cần trở kéo lên ngoài (chỉ kéo `5 V` trên chân `FT` đúng điều kiện Datasheet). Dòng `25 mA`/chân là giới hạn tuyệt đối; dòng tiêu chuẩn cỡ `±8 mA`, tổng dòng chip `120 mA`. `OSPEEDR` chỉnh độ dốc sườn chứ không chỉnh tốc độ baud hay tần số dữ liệu.
4. **Trạng thái sau Reset & 10 thanh ghi CMSIS:** 5 chân gỡ lỗi (`PA13/14/15`, `PB3/4`) mang giá trị khác `0` sau Reset; các chân còn lại mặc định Input Floating. Luôn bật `RCC->AHB1ENR` [RM0090 Rev 21, Mục 7.3.10] trước khi truy cập thanh ghi GPIO.
5. **Thao tác `BSRR` & khởi tạo an toàn:** Ghi `BSRR` tránh chu trình Read-Modify-Write của `ODR` giữa các chân độc lập (không hỗ trợ Toggle trực tiếp). Luôn nạp sẵn mức tắt trước khi chuyển `PA6`/`PA7` sang Output và khởi tạo `GPIO_InitTypeDef = {0}`.
6. **Phát hiện sự kiện & Điều khiển tuần tự phi khóa:** Phân biệt đọc mức với phát hiện sự kiện sau chống dội hai cạnh; tổ chức ứng dụng đa mô-đun theo máy trạng thái (FSM) tránh dùng vòng lặp `delay` chặn CPU.

> [!TIP] **Câu hỏi dẫn nhập sang Chương 5 (Bộ định thời SysTick):**
> Ở Chương 4, ta đã thấy vòng lặp `delay_approx()` làm khóa cứng CPU và không chính xác thời gian; các ví dụ phi khóa phải mượn tạm `HAL_GetTick()`. Vậy **làm thế nào vi điều khiển tự tạo được mốc thời gian chính xác `1 ms` chạy nền để vừa chớp LED theo chu kỳ, vừa liên tục đọc nút nhấn, cập nhật bộ đếm và xử lý nhiều tác vụ cùng lúc mà không chặn CPU?** Chương 5 (*Bộ định thời System Tick Timer – SysTick*) sẽ giải quyết trọn vẹn bài toán này từ cấp thanh ghi lõi Cortex-M4 đến thư viện HAL.

### 4.6.2 Câu hỏi ôn tập và vấn đáp chấm bài

1. **Câu 1 (Khối ②):** Phân biệt Push-Pull và Open-Drain về cấu tạo transistor. Khi nào một chân Open-Drain trên STM32F407 mới được nối điện trở kéo lên nguồn `5 V`?
2. **Câu 2 (Khối ③ & ④):** Trạng thái thả nổi (Floating) là gì? Trên Kit F4VE, vì sao nút `WK_UP` (`PA0`) cần `Pull-down` còn nút `K0`/`K1` (`PE4`/`PE3`) cần `Pull-up`?
3. **Câu 3 (Khởi tạo an toàn & `BSRR`):** Vì sao khi cấu hình `PA6` làm Output điều khiển LED Active-Low cần nạp sẵn mức `HIGH` trước khi ghi `MODER`? Vì sao `GPIOA->BSRR = (1UL << 6)` tránh được lỗi mất cập nhật so với `GPIOA->ODR |= (1UL << 6)`?
4. **Câu 4 (`IDR` vs `ODR` & `OSPEEDR`):** Phân biệt `IDR` và `ODR`; trong trường hợp chân Output, vì sao giá trị đọc từ `IDR` vẫn có thể khác `ODR`? Vì sao `OSPEEDR` không phải là thanh ghi thiết lập tốc độ Baud của UART hay tần số SPI?
5. **Câu 5 (Khối ① – `AFR`):** Để cấu hình chân `PB10` làm `I2C2_SCL` (mã `AF4`), ta ghi vào thanh ghi nào (`AFR[0]` hay `AFR[1]`), dải bit nào và giá trị bao nhiêu?
6. **Câu 6 (Trạng thái sau Reset):** Tại sao ngay sau Reset chưa chạy dòng lệnh nào, `GPIOA->MODER` đã có giá trị `0xA800 0000` và `GPIOB->MODER` có giá trị `0x0000 0280`?
7. **Câu 7 (HAL ↔ Debugger):** Nếu truyền nhầm `gpio.Pin = 6;` thay vì `GPIO_PIN_6`, giá trị `GPIOA->MODER` trên Debugger sẽ đổi ở những chân nào?
8. **Câu 8 (Tính toán thanh ghi dạng Hex):** Giả sử sau Reset (`GPIOA->MODER = 0xA800 0000`, `PUPDR = 0x6400 0000`, `OTYPER = 0x0000 0000`), ta cấu hình đồng thời **`PA6`** làm ngõ ra Push-Pull không kéo và **`PA0`** làm ngõ vào có trở kéo xuống (`Pull-down`), giữ nguyên các chân còn lại. Tính chính xác giá trị Hex của `GPIOA->MODER`, `GPIOA->OTYPER` và `GPIOA->PUPDR`.
9. **Câu 9 (Chống dội & sự kiện):** Phân biệt phát hiện mức nhấn (*level*), phát hiện cạnh (*edge*) và phát hiện một sự kiện nhấn đã chống dội hai cạnh (*debounced event*).
10. **Câu 10 (Thiết kế ứng dụng FSM):** Vì sao một chương trình vừa điều khiển chuỗi LED vừa đọc 3 nút nhấn không nên dùng vòng lặp `delay` dài? Trình bày kiến trúc máy trạng thái đa mô-đun ở Mục 4.5.

> [!TIP] **Gợi ý trả lời nhanh (đối chiếu khi tự học và vấn đáp):**
> 1. Push-Pull có cả P-MOS và N-MOS; Open-Drain chỉ dùng N-MOS kéo `0 V`. Chỉ kéo lên `5 V` trên chân **FT** đáp ứng đúng *Absolute Maximum Ratings* của Datasheet DS8626 và tắt trở kéo nội.
> 2. Floating là ngõ vào hở không có mức áp xác định nên dễ bắt nhiễu. `WK_UP` nhấn nối `3,3 V` (Active-High) nên cần `Pull-down`; `K0`/`K1` nhấn nối GND (Active-Low) nên cần `Pull-up`.
> 3. Vì `ODR` sau Reset bằng `0` nên chuyển sang Output trước sẽ làm LED Active-Low lóe sáng giả. `ODR |=` thực hiện 3 bước Read-Modify-Write có nguy cơ ghi đè cập nhật của ISR xen giữa; `BSRR` ghi đơn lẻ `STR` độc lập từng chân.
> 4. `ODR` lưu giá trị chốt CPU ghi ra, còn `IDR` đo mức điện áp thực tại chân (có thể khác `ODR` nếu chân bị chạm tải hoặc mạch ngoài kéo ghì ở Open-Drain). `OSPEEDR` chỉ chỉnh độ dốc sườn chuyển mạch điện học, không chỉnh tần số clock ngoại vi.
> 5. Chân `10 ≥ 8` nằm ở `GPIOB->AFR[1]` (`AFRH`), dải bit `[11:8]`, nạp `0x4` (`0100b`).
> 6. Vì 5 chân `PA13/14/15` và `PB3/4` mặc định gán chế độ `AF0` cho mạch nạp và gỡ lỗi JTAG/SWD (Bảng 4.5).
> 7. `6 = 0b0110` bật bit 1 và bit 2 nên `MODER1 [3:2]` (`PA1`) và `MODER2 [5:4]` (`PA2`) bị đổi, trong khi `MODER6 [13:12]` (`PA6`) giữ nguyên `00`.
> 8. `GPIOA->MODER = 0xA800 1000`; `GPIOA->OTYPER = 0x0000 0000`; `GPIOA->PUPDR = 0x6400 0002`.
> 9. Phát hiện mức giữ `1` suốt lúc đè nút; phát hiện cạnh bắt mọi lần đổi mức kể cả xung dội; sự kiện sau chống dội hai cạnh chỉ phát đúng 1 lần khi trạng thái ổn định trọn `20 ms`.
> 10. Delay dài khóa CPU làm bỏ sót thao tác nhấn nút; tách thành các mô-đun (`button`, `led`, `counter`, `display`) điều phối phi khóa bằng FSM và `HAL_GetTick()`.

### 4.6.3 Bài tập khảo sát Debugger và Lập trình phân tầng (`Q4.1–Q4.14`)

#### Phần A – Năm bài khảo sát thanh ghi cốt lõi trên Debugger (Keil MDK: *Watch, System Viewer* | STM32CubeIDE: *Live Expressions, SFRs*)

| Bài | Khối quan sát | Thiết lập & Thao tác thực hiện | Giá trị mong đợi (RM0090 Rev 21) & Câu hỏi giải thích |
| :-: | :-: | :--- | :--- |
| **Q4.1** | **①, ②, ④** | Đặt breakpoint ngay dòng đầu `main()` trước khi khởi tạo GPIO; mở *System Viewer / SFRs* đọc `GPIOA->MODER`, `GPIOA->PUPDR`, `GPIOA->OSPEEDR`, `GPIOB->MODER`, `GPIOC->MODER`. | `GPIOA->MODER = 0xA800 0000`, `PUPDR = 0x6400 0000`, `OSPEEDR = 0x0C00 0000`; `GPIOB->MODER = 0x0000 0280`; `GPIOC->MODER = 0x0000 0000` *(đối chiếu theo đúng điều kiện Reset của chip và toolchain đang dùng)*. *Giải thích:* Vì sao `PA13–PA15`, `PB3–PB4` có giá trị khác `0`? |
| **Q4.2** | **②** | Trên ví dụ Mục 4.1.4, chạy từng bước (Step Over) lệnh `GPIOA->BSRR = (1UL << 22);` rồi `GPIOA->BSRR = (1UL << 6);`; quan sát `ODR[6]`, `IDR[6]`, `BSRR` và LED D1. | `ODR[6]` và `IDR[6]` đổi `1 → 0 → 1`; LED D1 sáng rồi tắt (Active-Low). Ô `BSRR` luôn đọc ra `0` vì là thanh ghi chỉ ghi. |
| **Q4.3** | **②** | Mở cửa sổ **Disassembly** so sánh mã máy sinh ra cho `GPIOA->ODR \|= (1UL << 6);` và `GPIOA->BSRR = (1UL << 6);`. | `ODR \|=` sinh 3 lệnh (`LDR`, `ORR`, `STR`); `BSRR =` chỉ sinh 1 lệnh ghi (`STR`). *Giải thích:* Điều này ảnh hưởng thế nào khi có ngắt xen ngang? |
| **Q4.4** | **③, ④** | Cấu hình `PA0` (`WK_UP`, Active-High) làm Input; đọc `GPIOA->IDR[0]` khi thả và khi nhấn, rồi đổi `PUPDR0` giữa `10` (Pull-down) và `00` (No pull). | Có Pull-down: thả = `0`, nhấn = `1`. Không kéo (`00`): khi thả, bit `IDR[0]` có thể trôi bất định (Floating). |
| **Q4.5** | **①–④** | Đặt breakpoint tại `HAL_GPIO_Init(GPIOA, &gpio)` cho `PA6` (`OUTPUT_PP`, `NOPULL`, `LOW`), dùng **Step Into** ghi lại `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR` trước và sau khi hàm chạy. | `MODER[13:12]` chuyển sang `01`; `OTYPER[6] = 0`; `OSPEEDR[13:12] = 00`; `PUPDR[13:12] = 00`. Đối chiếu trực tiếp với đoạn mã Bare-metal ở Mục 4.2.1. |

*Bảng 4.16 – Năm bài thực hành khảo sát thanh ghi GPIO cốt lõi trên Debugger (`Q4.1–Q4.5`).*

#### Phần B – Chín bài thực hành đo kiểm tín hiệu và ứng dụng GPIO mở rộng (`Q4.6–Q4.14`)

| Bài | Nội dung thực hành & Kiểm chứng | Kỹ năng rèn luyện |
| :-: | :--- | :--- |
| **Q4.6** | Cấu hình đồng thời `PA6` Push-Pull (`OTYPER6 = 0`) và `PA7` Open-Drain (`OTYPER7 = 1`); so sánh mức áp ra khi ghi `0` và `1` (lưu ý LED D3 nối lên `3,3 V` qua trở `1 kΩ`). | `MODER`, `OTYPER` |
| **Q4.7** | Đảo chân `PA6` ở tần số cao và thay đổi `OSPEEDR` giữa `Low` và `Very High`; đo so sánh thời gian sườn lên/xuống bằng **Oscilloscope** *(nếu chỉ có Logic Analyzer, chỉ dùng để xem dạng xung logic, không đo độ dốc analog)*. | Đặc tính sườn `OSPEEDR` |
| **Q4.8** | Cấu hình đồng thời `PA0` (Pull-down), `PE3` và `PE4` (Pull-up); kiểm chứng bảng trạng thái `GPIOA->IDR[0]` và `GPIOE->IDR[4:3]` trên SFRs khi nhấn/nhả từng nút. | `IDR`, `PUPDR`, cực tính |
| **Q4.9** | Viết thí nghiệm mô phỏng lỗi Read-Modify-Write của `ODR \|=` so với `BSRR =` khi hai hàm cùng thao tác `PA6` và `PA7`. | Tránh Race Condition |
| **Q4.10** | Thử gán nhầm `gpio.Pin = 6;` trước `HAL_GPIO_Init()`, dự đoán rồi kiểm chứng bằng Debugger các bit `MODER` bị thay đổi (`PA1`, `PA2` thay vì `PA6`). | Mặt nạ bit `GPIO_PIN_x` |
| **Q4.11** | Cài đặt thuật toán chống dội **hai cạnh** phi khóa (Mục 4.3.2) cho `WK_UP`, đo kiểm dạng sóng nút nhấn và chứng minh không phát sự kiện giả khi nhả nút. | Chống dội hai cạnh |
| **Q4.12** | Lập trình điều khiển tuần tự 4 bước trên 2 LED `D1`/`D3` (bảng trạng thái + lưu đồ) không dùng vòng lặp `delay` chặn CPU. | Điều khiển tuần tự |
| **Q4.13** | Triển khai đầy đủ ứng dụng FSM 4 chế độ + bộ đếm tăng/giảm (`0..99`) bằng `WK_UP`, `K0`, `K1` (Mục 4.5.2) tổ chức theo đa mô-đun `.h/.c`. | FSM, bộ đếm, mô-đun |
| **Q4.14** | *(Mở rộng có phần cứng ngoài)* Lập bảng gán chân theo Mục 4.5.3 và ghép hiển thị `g_counter` lên **LED 7 đoạn** hoặc **LCD 16×2 chế độ 4-bit** (tham khảo Phụ lục A). | Hiển thị GPIO mở rộng |

*Bảng 4.17 – Chín bài thực hành mở rộng kỹ năng đo kiểm, phân tích lỗi và xây dựng ứng dụng GPIO (`Q4.6–Q4.14`).*

#### Phần C – Bài tập lập trình phân tầng 3 mức trên Kit F4VE

1. **Mức 1 – Triển khai chuẩn bằng HAL (Cơ bản):**
   - Hoàn thiện ứng dụng FSM 4 chế độ và bộ đếm tăng/giảm (`Q4.12`, `Q4.13`) dùng 3 nút nhấn (`WK_UP`, `K0`, `K1`) và 2 LED (`D1`, `D3`) trên Kit F4VE, tuân thủ quy trình khởi tạo an toàn tránh lóe LED và chống dội hai cạnh.
2. **Mức 2 – Đối chiếu HAL và Thanh ghi trên Debugger (Kiểm chứng vấn đáp):**
   - Hoàn thành đầy đủ `Q4.1–Q4.5` (Bảng 4.16) và `Q4.10` (phân tích lỗi `6` so với `GPIO_PIN_6`), nộp ảnh chụp *System Viewer / SFRs* giải thích ánh xạ với 4 khối ①–④.
3. **Mức 3 – Tự phát triển thư viện mức CMSIS (Nâng cao – Phân loại):**
   - Không dùng `HAL_GPIO_*`, mở rộng thư viện `my_gpio.h/.c` (Mục 4.2.2) bổ sung hàm chọn tốc độ `OSPEEDR`, hàm ghi cụm chân theo mặt nạ 16-bit và xây dựng lại ứng dụng điều khiển `D1`/`D3` từ `WK_UP`/`K0`/`K1` kèm kiểm chứng Debugger.

### 4.6.4 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 7 (RCC for STM32F405xx/07xx – Mục 7.3.10) & Chapter 8 (General-purpose I/Os – Figure 25, Figure 26, Mục 8.4 và Table 40).
2. STMicroelectronics, *STM32F407xx Datasheet (DS8626)*, Section 3 (Pinouts and pin description) & Section 5 (Electrical characteristics — Absolute Maximum Ratings, I/O static & AC characteristics).
3. ARM Limited, *Cortex-M4 Technical Reference Manual*.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[Lab 00: Cài đặt môi trường & Làm quen Kit F4VE](../Thuc_Hanh/Lab_00_Cai_Dat_Moi_Truong_Va_Lam_Quen_Kit_F4VE.md)** để thiết lập công cụ biên dịch, mạch nạp ST-Link và kiểm tra phần cứng Kit F4VE.
> - Xem **[Lab 04A: Điều khiển nhấp nháy LED PA6 Bare-metal và HAL](../Thuc_Hanh/Lab_04A_Dieu_Khien_Nhap_Nhay_LED_PA6_Bare_Metal_Va_HAL.md)** để so sánh trực tiếp thao tác thanh ghi `BSRR`/`ODR` với thư viện HAL.
> - Xem **[Lab 04B: Đọc nút nhấn PA0 và điều khiển LED PA6](../Thuc_Hanh/Lab_04B_Doc_Nut_Nhan_PA0_Va_Dieu_Khien_LED_PA6.md)** để khảo sát hiện tượng dội phím trên Oscilloscope và cài đặt chống dội phím phi khóa.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal](Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 5: Bộ định thời System Tick Timer (SysTick) →](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_04 #gpio #cmsis #hal_driver #cubemx #debugger


---

<!-- Nguồn: Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI →](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md)

---

# Chương 5: Bộ định thời System Tick Timer (SysTick)


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Chương này trình bày cách xây dựng và quản lý một trục thời gian chuẩn cho hệ thống nhúng dựa trên bộ định thời lõi 24-bit **SysTick** của ARM Cortex-M4. Nội dung được tổ chức theo ba tầng kiến thức rõ ràng: **Tầng 1 (Bắt buộc)** gồm kiến trúc 5 khối **①–⑤**, 4 thanh ghi CMSIS (`CTRL`, `LOAD`, `VAL`, `CALIB`), công thức tính `LOAD` kèm kiểm tra giới hạn 24-bit, phân biệt SysTick với Timer ngoại vi và lập trình Polling/Interrupt mức CMSIS; **Tầng 2 (Vận dụng)** gồm cơ chế **HAL Time-Base**, `HAL_GetTick()`, `HAL_Delay()`, khảo sát Debugger (`Q5.1–Q5.9`), an toàn tràn 32-bit và định thời không chặn (**Non-Blocking**); **Tầng 3 (Mở rộng)** gồm module **Soft Timer** (`One-Shot` và `Auto-Reload`) cùng **Cooperative Scheduler** trên Kit F4VE.

> [!NOTE] **Mục tiêu học tập và phân tầng kiến thức**
> Sau khi hoàn thành chương này, sinh viên có thể:
> - **Tầng 1 – Kiến thức bắt buộc *(Hiểu phần cứng và lập trình CMSIS)*:**
>   1. Phân biệt rõ **SysTick** (bộ định thời tích hợp trong lõi Cortex-M4) với **Timer ngoại vi** (`TIMx`), giải thích kiến trúc 5 khối **①–⑤** và phân biệt 3 sự kiện: dựng cờ `COUNTFLAG`, phát yêu cầu ngoại lệ và CPU thực thi `SysTick_Handler()`.
>   2. Giải thích chức năng và quyền truy cập từng bit của 4 thanh ghi `CTRL`, `LOAD`, `VAL`, `CALIB` tại vùng địa chỉ SCS (`0xE000 E010` – `0xE000 E01C`), đặc biệt hiệu ứng tự xóa `COUNTFLAG` khi đọc `CTRL`.
>   3. Tính giá trị `LOAD` theo `T = (LOAD + 1) / F_SysTick`, kiểm tra điều kiện nguyên và giới hạn 24-bit (`1 ≤ N ≤ 2²⁴`), đồng thời viết được chương trình SysTick Polling, Interrupt và thư viện `my_systick.h/.c` ở mức CMSIS.
> - **Tầng 2 – Kiến thức vận dụng *(HAL Time-Base, Debugger và Non-Blocking)*:**
>   4. Giải thích luồng khởi tạo và vận hành của **HAL Time-Base**, sử dụng đúng `HAL_GetTick()` / `HAL_Delay()`, nhận diện và xử lý các lỗi thường gặp (Deadlock do ưu tiên ngắt, tràn biến `uint32_t`, mất `HAL_IncTick()`).
>   5. Sử dụng Debugger (*System Viewer / SFRs*, *Watch / Live Expressions*) kiểm chứng giá trị thanh ghi, biến `g_msTick` / `uwTick` và giải thích được ảnh hưởng của Breakpoint hay thao tác đọc thanh ghi lên trạng thái phần cứng.
>   6. Phân biệt **Blocking** và **Non-Blocking**, thiết kế chương trình điều khiển đồng thời ít nhất hai tác vụ độc lập bằng máy trạng thái `switch-case` và phép trừ không dấu an toàn qua điểm tràn 32-bit.
> - **Tầng 3 – Kiến thức mở rộng *(Định thời nhiều tác vụ chưa cần RTOS)*:**
>   7. Đóng gói và vận dụng module **Soft Timer** hỗ trợ hai chế độ `One-Shot` và `Auto-Reload` (có kiểm tra tham số và chống trôi chu kỳ), đồng thời hiểu nguyên lý hoạt động và giới hạn của **Cooperative Scheduler**.

> [!NOTE] **Kiến thức cần có**
> - Chương 2: Hệ thống xung nhịp RCC, PLL, `HCLK = 168 MHz` và nhánh cấp xung tới lõi Cortex-M4.
> - Chương 3: Con trỏ, ánh xạ cấu trúc thanh ghi CMSIS, từ khóa `volatile`, phạm vi biến `static` và tổ chức module `.h/.c`.
> - Chương 4: Cấu hình GPIO ngõ ra Push-Pull, quy ước Active-Low cho LED1 (`PA6` – D1), LED2 (`PA7` – D3), nút `K1` (`PE3`), `K0` (`PE4`) và Active-High cho `WK_UP` (`PA0`) trên Kit F4VE.
> - Chương 6 sẽ phân tích chuyên sâu về NVIC và quản lý ưu tiên ngắt; Chương 7 sẽ đi sâu vào Timer ngoại vi (`TIMx`).

---

## 5.1 Kiến trúc phần cứng và hệ thống thanh ghi SysTick

### 5.1.1 Tổng quan và nguyên lý hoạt động của SysTick

Mọi lõi vi xử lý ARM Cortex-M đều tích hợp sẵn bộ định thời hệ thống **System Tick Timer (SysTick)**. Khối này nằm trực tiếp bên trong lõi xử lý và kết nối thẳng vào bộ quản lý ngắt **NVIC** để phát sinh ngoại lệ hệ thống **Exception #15** (`SysTick_IRQn = -1`). Điểm quan trọng cần nắm ngay từ đầu là **SysTick không phải là một Timer ngoại vi của STM32F407**. Khác với các Timer ngoại vi (`TIM1`, `TIM2`,...) nằm trên bus APB và thay đổi theo từng dòng vi điều khiển, SysTick có bản đồ thanh ghi đồng nhất trên mọi vi điều khiển Cortex-M, nhờ đó rất thích hợp để tạo trục thời gian (tick) cho thư viện nền như STM32Cube HAL hoặc nhân RTOS.

<div align="center">

![Vị trí bộ định thời SysTick tích hợp trong lõi ARM Cortex-M4 kết nối trực tiếp NVIC](assets/ch05/fig_05_1_systick_in_cortex_m4.png)

*Hình 5.1 – Vị trí của bộ định thời SysTick tích hợp trực tiếp bên trong lõi ARM Cortex-M4 và kết nối tới NVIC (Phỏng theo kiến trúc ARM Cortex-M4 / ST PM0214).*

</div>

Về bản chất phần cứng, SysTick là một **bộ đếm lùi 24-bit có khả năng tự động nạp lại (24-bit Auto-Reload Down Counter)**, hoạt động với nguồn xung `HCLK` hoặc `HCLK/8` trên STM32F407. Để thuận tiện đối chiếu giữa phần cứng, thanh ghi và mã nguồn xuyên suốt cả chương, cấu trúc của SysTick được phân tách thành 5 khối chức năng **①–⑤** như trên Hình 5.2:

<div align="center">

![Sơ đồ khối kiến trúc và luồng tín hiệu của bộ định thời SysTick với 5 khối đánh số 1 đến 5](assets/ch05/fig_05_2_systick_block_diagram.png)

*Hình 5.2 – Sơ đồ phân khối chức năng **①–⑤** và luồng tín hiệu của bộ định thời SysTick trên STM32F407 (Phỏng theo ST PM0214, Mục 4.5 và ARM DUI 0553A, Mục 4.4).*

</div>

> [!NOTE] **Lưu ý về cách phân chia 5 khối trên Hình 5.2:**
> Các khối **③** (`SysTick->LOAD`) và **④** (`SysTick->VAL`) là các thanh ghi cấu hình và trạng thái gắn trực tiếp với hoạt động của bộ đếm **②**; cách phân chia 5 khối nhằm phục vụ việc đối chiếu chức năng với thanh ghi và API, không có nghĩa là năm mạch phần cứng độc lập hoàn toàn. Ngoài 5 khối trên, thanh ghi chỉ đọc `SysTick->CALIB` (Hình 5.4) cung cấp thông số hiệu chuẩn tham chiếu `10 ms`.

#### 1. Vai trò của 5 khối chức năng trên Hình 5.2

1. **Khối ① – Khối lựa chọn nguồn clock (`MUX`):** Chọn nguồn xung nhịp cấp cho bộ đếm thông qua bit `CTRL.CLKSOURCE` (Bit 2). Khi `CLKSOURCE = 1`, khối chọn xung lõi **Processor Clock (`HCLK`, tối đa `168 MHz`)**. Khi `CLKSOURCE = 0`, khối chọn xung tham chiếu **Reference Clock (`HCLK/8`, tối đa `21 MHz`)**.
2. **Khối ② – Bộ đếm lùi 24-bit:** Thực hiện phép đếm lùi `1` đơn vị sau mỗi xung clock hợp lệ khi `CTRL.ENABLE = 1` và tự động nạp lại giá trị đầu chu kỳ khi hoàn tất chu kỳ đếm.
3. **Khối ③ – Thanh ghi giá trị nạp lại (`SysTick->LOAD`, 24-bit):** Lưu giá trị `RELOAD [23:0]` trong dải `0` đến `16 777 215` (`0x00FF FFFF`) để bộ đếm **②** nạp lại ở mỗi chu kỳ mới.
4. **Khối ④ – Thanh ghi giá trị đếm hiện tại (`SysTick->VAL`, 24-bit):** Cho phép quan sát giá trị đếm tức thời `CURRENT [23:0]` hoặc xóa trạng thái bộ đếm (ghi bất kỳ giá trị nào đều xóa `VAL` về `0` và xóa `COUNTFLAG`).
5. **Khối ⑤ – Khối điều khiển, trạng thái và yêu cầu ngắt (`SysTick->CTRL`):** Chứa các bit điều khiển (`ENABLE`, `TICKINT`, `CLKSOURCE`), cờ trạng thái (`COUNTFLAG`) và đường kết nối gửi yêu cầu ngoại lệ **Exception #15** tới **NVIC**.

#### 2. Trình tự vận hành và phân biệt 3 sự kiện cuối chu kỳ

Khi khởi tạo và vận hành SysTick, cần hiểu chặt chẽ trình tự thao tác phần mềm và phản ứng phần cứng (không giả định rằng vừa bật `ENABLE` là phần mềm lập tức đọc thấy `VAL == LOAD`):

1. Phần mềm tắt hoặc bảo đảm cấu hình an toàn, sau đó ghi giá trị mốc chu kỳ vào thanh ghi `SysTick->LOAD` (Khối ③).
2. Phần mềm ghi một giá trị bất kỳ (thường ghi `0U`) vào `SysTick->VAL` (Khối ④) để xóa giá trị đếm hiện tại về `0` và xóa cờ `COUNTFLAG`.
3. Phần mềm chọn nguồn xung (`CLKSOURCE`), bật hoặc tắt ngắt (`TICKINT`) và đặt `ENABLE = 1` (Khối ①, ②, ⑤). Khi được cho phép hoạt động, bộ đếm vận hành theo cơ chế tự nạp lại và đếm lùi tuần hoàn của phần cứng.
4. Khi bộ đếm đạt điều kiện kết thúc chu kỳ (chuyển `1 → 0`), phần cứng dựng cờ `COUNTFLAG = 1` (Khối ⑤).
5. Nếu `TICKINT = 1`, phần cứng đồng thời phát sinh **yêu cầu ngoại lệ SysTick (`Exception #15`)** tới NVIC. Ở xung nhịp kế tiếp, bộ đếm tự nạp lại giá trị `LOAD` để bắt đầu chu kỳ mới (vì vậy một chu kỳ hoàn chỉnh gồm đúng `LOAD + 1` xung nhịp).

> [!IMPORTANT] **Phân biệt rõ 3 sự kiện có liên quan nhưng không đồng nhất:**
> 1. **Thời điểm dựng cờ `COUNTFLAG`:** Xảy ra ngay tại phần cứng khi bộ đếm kết thúc chu kỳ (`1 → 0`).
> 2. **Thời điểm phát sinh yêu cầu ngoại lệ:** Xảy ra đồng thời với việc kết thúc chu kỳ nếu `TICKINT = 1`.
> 3. **Thời điểm CPU thực thi `SysTick_Handler()`:** Xảy ra **sau một độ trễ `Δt`**, phụ thuộc vào trạng thái hiện tại của CPU (lệnh đang thực thi, trạng thái cấm ngắt `PRIMASK`), mức ưu tiên của SysTick và các ngắt có ưu tiên cao hơn đang được phục vụ.

Mối quan hệ thời gian giữa giá trị đếm `SysTick->VAL`, cờ `COUNTFLAG` và thời điểm CPU vào thực thi `SysTick_Handler()` được minh họa trên Hình 5.3:

<div align="center">

![Giản đồ thời gian 3 đường tín hiệu SysTick VAL, cờ COUNTFLAG và thời điểm CPU chạy SysTick Handler](assets/ch05/fig_05_5_systick_counting_timing.png)

*Hình 5.3 – Giản đồ thời gian minh họa quan hệ giữa bộ đếm `SysTick->VAL`, cờ `COUNTFLAG`, yêu cầu ngoại lệ và thời điểm CPU thực thi `SysTick_Handler()` sau độ trễ `Δt` (Phỏng theo ST PM0214, Mục 4.5).*

</div>

### 5.1.2 Bản đồ bộ nhớ và các thanh ghi SysTick

Do thuộc lõi Cortex-M4, bốn thanh ghi của SysTick nằm trong vùng **System Control Space (SCS)**, bắt đầu từ địa chỉ cơ sở `SysTick_BASE = 0xE000 E010`. Tham chiếu chính thức nằm trong **ST PM0214 (Mục 4.5)** và **ARM DUI 0553A (Mục 4.4)**. Bản đồ 32-bit được trình bày trên Hình 5.4 và Bảng 5.1:

<div align="center">

![Bản đồ 4 thanh ghi 32-bit CTRL, LOAD, VAL, CALIB của bộ định thời SysTick](assets/ch05/fig_05_3_systick_register_map.png)

*Hình 5.4 – Bản đồ 4 thanh ghi 32-bit (`CTRL`, `LOAD`, `VAL`, `CALIB`) của SysTick tại vùng địa chỉ SCS (Phỏng theo ST PM0214, Mục 4.5.6).*

</div>

| Offset | Địa chỉ vật lý | Thành viên CMSIS-Core | Tên trong ST PM0214 / ARM DUI 0553A | Khối (Hình 5.2) | Chức năng chính |
| :-: | :-: | :-: | :--- | :-: | :--- |
| `+0x00` | `0xE000 E010` | `SysTick->CTRL` | `STK_CTRL` / `SYST_CSR` | **①, ②, ⑤** | Điều khiển hoạt động, chọn clock, bật ngắt và cờ trạng thái `COUNTFLAG` |
| `+0x04` | `0xE000 E014` | `SysTick->LOAD` | `STK_LOAD` / `SYST_RVR` | **③** | Giá trị nạp lại 24-bit `[23:0]` |
| `+0x08` | `0xE000 E018` | `SysTick->VAL` | `STK_VAL` / `SYST_CVR` | **④** | Giá trị đếm tức thời `[23:0]` (ghi bất kỳ xóa về `0`) |
| `+0x0C` | `0xE000 E01C` | `SysTick->CALIB` | `STK_CALIB` / `SYST_CALIB` | *Ngoài ①–⑤* | Thông tin hiệu chuẩn `10 ms` (chỉ đọc) |

*Bảng 5.1 – Bản đồ 4 thanh ghi SysTick trong vùng địa chỉ SCS (`0xE000 E010` – `0xE000 E01C`).*

> [!NOTE] **Thống nhất cách gọi tên thanh ghi giữa CMSIS, ST và ARM:**
> Các ký hiệu `CTRL`, `LOAD`, `VAL`, `CALIB` là **tên thành viên cấu trúc `SysTick_Type` của chuẩn CMSIS-Core** (`core_cm4.h`). Các ký hiệu `STK_CTRL`, `STK_LOAD`, `STK_VAL`, `STK_CALIB` (trong ST PM0214) và `SYST_CSR`, `SYST_RVR`, `SYST_CVR`, `SYST_CALIB` (trong ARM DUI 0553A) chỉ là tên gọi khác nhau trong tài liệu kiến trúc cho **cùng bốn thanh ghi vật lý** tại địa chỉ `0xE000 E010` – `0xE000 E01C`, không phải các thanh ghi tách biệt.

Bảng 5.2 đối chiếu trực tiếp 5 khối **①–⑤** trên Hình 5.2 với bit thanh ghi, thao tác CMSIS và hàm STM32Cube HAL tương ứng:

| Khối (Hình 5.2) | Tên theo kiến trúc (PM0214 / DUI 0553A) | Thanh ghi và bit điều khiển | Thao tác / Hàm CMSIS | Hàm STM32Cube HAL tương ứng |
| :---: | :--- | :--- | :--- | :--- |
| **① Chọn nguồn clock** | Clock source (`HCLK` / `HCLK/8`) | `CTRL.CLKSOURCE` (Bit 2): `1` = `HCLK`, `0` = `HCLK/8` | `SysTick->CTRL \|= SysTick_CTRL_CLKSOURCE_Msk` | `HAL_SYSTICK_CLKSourceConfig()` |
| **② Bộ đếm lùi 24-bit** | 24-bit down counter | `CTRL.ENABLE` (Bit 0) | `SysTick->CTRL \|= SysTick_CTRL_ENABLE_Msk` | `HAL_SYSTICK_Config()` (tự bật `ENABLE`) |
| **③ Giá trị nạp lại** | Reload value (`STK_LOAD` / `SYST_RVR`) | `LOAD[23:0]` (`0` đến `0xFFFFFF`) | `SysTick->LOAD = ticks - 1U` | `HAL_SYSTICK_Config(ticks)` |
| **④ Giá trị đếm hiện tại** | Current value (`STK_VAL` / `SYST_CVR`) | `VAL[23:0]` (ghi bất kỳ xóa về `0` và xóa cờ) | `SysTick->VAL = 0U` / đọc `SysTick->VAL` | Không có hàm bọc riêng; đọc trực tiếp `SysTick->VAL` |
| **⑤ Điều khiển & yêu cầu ngắt** | Control, status & SysTick exception | `CTRL.TICKINT` (Bit 1), `CTRL.COUNTFLAG` (Bit 16) | `SysTick_Config()`, `SysTick_Handler()`, `SysTick_IRQn` | `HAL_InitTick()`, `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()` |

*Bảng 5.2 – Đối chiếu 5 khối chức năng SysTick (**①–⑤**) với thanh ghi phần cứng, CMSIS và STM32Cube HAL.*

Theo nguyên lý ánh xạ `struct` ở Chương 3, tệp `core_cm4.h` của CMSIS-Core định nghĩa sẵn cấu trúc `SysTick_Type` và con trỏ `SysTick`:

```c
#define SCS_BASE     (0xE000E000UL)                  /* Địa chỉ gốc System Control Space */
#define SysTick_BASE (SCS_BASE + 0x0010UL)           /* 0xE000 E010: Địa chỉ cơ sở SysTick */
#define SysTick      ((SysTick_Type *) SysTick_BASE) /* Con trỏ cấu trúc chuẩn CMSIS */

typedef struct {
    __IOM uint32_t CTRL;   /* Offset: 0x00 (R/W) Control and Status Register */
    __IOM uint32_t LOAD;   /* Offset: 0x04 (R/W) Reload Value Register       */
    __IOM uint32_t VAL;    /* Offset: 0x08 (R/W) Current Value Register      */
    __IM  uint32_t CALIB;  /* Offset: 0x0C (R/ ) Calibration Register        */
} SysTick_Type;
```

#### 1. Thanh ghi điều khiển và trạng thái `SysTick->CTRL` (`0xE000 E010`, Khối ①, ②, ⑤)

Cấu trúc 32-bit, trạng thái sau Reset và mặt nạ bit CMSIS của `SysTick->CTRL` được minh họa trên Hình 5.5:

<div align="center">

![Cấu trúc 32-bit thanh ghi điều khiển và trạng thái SysTick CTRL](assets/ch05/fig_05_4_systick_ctrl_register.png)

*Hình 5.5 – Cấu trúc 32-bit, giá trị sau Reset và mặt nạ bit CMSIS của thanh ghi `SysTick->CTRL` (thuộc Khối ①, ②, ⑤; Phỏng theo ST PM0214, Mục 4.5.1).*

</div>

Quyền truy cập và ý nghĩa từng trường bit của 4 thanh ghi SysTick:
- **`CTRL.ENABLE` (Bit 0 – Đọc/Ghi – `SysTick_CTRL_ENABLE_Msk`):** Ghi `1` để cho phép bộ đếm chạy tuần hoàn; ghi `0` để dừng bộ đếm.
- **`CTRL.TICKINT` (Bit 1 – Đọc/Ghi – `SysTick_CTRL_TICKINT_Msk`):** Ghi `0` nếu chỉ thăm dò cờ `COUNTFLAG` (Polling); ghi `1` để phát sinh yêu cầu ngoại lệ `Exception #15` khi bộ đếm kết thúc chu kỳ.
- **`CTRL.CLKSOURCE` (Bit 2 – Đọc/Ghi – `SysTick_CTRL_CLKSOURCE_Msk`):** Ghi `0` chọn `HCLK/8` (tối đa `21 MHz` trên STM32F407); ghi `1` chọn trực tiếp `HCLK` (tối đa `168 MHz`).
- **`CTRL.COUNTFLAG` (Bit 16 – Chỉ đọc – `SysTick_CTRL_COUNTFLAG_Msk`):** Phần cứng đặt lên `1` khi bộ đếm đếm tới `0`. Bit này có cơ chế **tự xóa về `0` khi đọc `SysTick->CTRL`** hoặc khi ghi bất kỳ giá trị nào vào `SysTick->VAL`.
- **`LOAD[23:0]` (`0xE000 E014` – Đọc/Ghi – Khối ③):** Chỉ 24 bit thấp có ý nghĩa (dải `0` đến `0x00FF FFFF = 16 777 215`); các bit `[31:24]` là Reserved.
- **`VAL[23:0]` (`0xE000 E018` – Đọc/Ghi – Khối ④):** Đọc trả về giá trị đếm tức thời `[23:0]`. **Ghi bất kỳ giá trị nào vào `VAL` sẽ xóa bộ đếm về `0` và xóa cờ `COUNTFLAG`** (không nạp giá trị vừa ghi vào bộ đếm).
- **`CALIB` (`0xE000 E01C` – Chỉ đọc):** Chứa thông số hiệu chuẩn mốc `10 ms` gồm `TENMS[23:0]`, `SKEW[30]` và `NOREF[31]`. Trên STM32F407, chương trình thực tế luôn tính `LOAD` trực tiếp từ `SystemCoreClock` (`HCLK`) để khớp đúng cấu hình PLL của dự án.

> [!WARNING] **Hiệu ứng phụ khi quan sát `COUNTFLAG` trên Debugger (Bài học thực hành cốt lõi):**
> Không phải mọi thao tác đọc thanh ghi phần cứng đều vô hại. Do `COUNTFLAG` tự xóa về `0` mỗi khi `SysTick->CTRL` bị đọc, việc mở cửa sổ **System Viewer / SFRs** của IDE để xem thanh ghi SysTick có thể khiến Debugger tự gửi lệnh đọc `CTRL` qua cổng SWD và **vô tình xóa mất cờ `COUNTFLAG`** trước khi mã nguồn kịp kiểm tra (tùy phiên bản IDE và cách Debugger làm mới thanh ghi).
> - **Thí nghiệm kiểm chứng bắt buộc (gắn với Q5.1):** Trong bài Polling, sinh viên chạy hai lượt: (a) đọc `uint32_t ctrl_val = SysTick->CTRL;` lưu vào biến cục bộ rồi quan sát `ctrl_val` trong *Watch* (đóng cửa sổ SFRs); (b) mở đồng thời cửa sổ *System Viewer / SFRs* khi chạy từng bước rồi so sánh giá trị `COUNTFLAG` thu được và giải thích nguyên nhân khác biệt.

### 5.1.3 Cơ sở toán học và tính giá trị `LOAD`

Do bộ đếm đi qua cả giá trị `LOAD` lẫn giá trị `0`, một chu kỳ hoàn chỉnh gồm đúng `N = LOAD + 1` xung nhịp. Gọi `T` là chu kỳ định thời mong muốn (giây) và `F_SysTick` là tần số xung cấp cho SysTick (Hz):

$$
N = T \cdot F_{\text{SysTick}}, \qquad T = \frac{\text{LOAD} + 1}{F_{\text{SysTick}}} \quad \Longleftrightarrow \quad \text{LOAD} = N - 1 = T \cdot F_{\text{SysTick}} - 1
$$

**Điều kiện hợp lệ bắt buộc của thanh ghi 24-bit:**

$$
1 \leq N \leq 2^{24} \quad \Longleftrightarrow \quad 0 \leq \text{LOAD} \leq 2^{24} - 1 = 16\,777\,215\ (\text{0x00FF\,FFFF})
$$

Giá trị `LOAD = N - 1` chỉ hợp lệ khi thỏa mãn đồng thời hai điều kiện: **(1) số xung cần đếm `N` là số nguyên dương** và **(2) `N` không vượt quá `2²⁴ = 16 777 216`**. Nếu chu kỳ mong muốn `T` không tạo ra số xung nguyên `N`, SysTick không thể tạo ra chu kỳ chính xác tuyệt đối chỉ bằng một giá trị `LOAD` cố định (khi đó phải chọn chu kỳ gần nhất hoặc dùng kỹ thuật phân phối sai số; ở mức học phần cơ sở, sinh viên cần nhận biết rõ giới hạn này).

Nguồn tần số `F_SysTick` được lấy từ nhánh *to Cortex System timer* của cây xung nhịp STM32F407 (Hình 5.6): `F_SysTick = HCLK` khi `CLKSOURCE = 1`, hoặc `F_SysTick = HCLK / 8` khi `CLKSOURCE = 0`.

<div align="center">

![Trích sơ đồ cây xung nhịp RM0090 Rev 21 Figure 21 nhánh AHB Prescaler và bộ chia 8 tới Cortex System timer](assets/ch05/fig_05_6_systick_clock_branch.png)

*Hình 5.6 – Nhánh cấp xung nhịp từ `HCLK` và bộ chia `/8` (*to Cortex System timer*) tới SysTick trên STM32F407 (Phỏng theo RM0090 Rev 21, Figure 21 – "Clock tree", trang 218).*

</div>

Bảng 5.3 tổng hợp giá trị `LOAD` cho nhịp chuẩn `1 ms` và chu kỳ cực đại 24-bit ở ba cấu hình phổ biến trên Kit F4VE:

| Nguồn clock của SysTick (Khối ①) | Tần số `F_SysTick` | `LOAD` cho chu kỳ `1 ms` | Chu kỳ tối đa (`2²⁴ / F_SysTick`) |
| :--- | :---: | :---: | :---: |
| HSI mặc định sau Reset (`HCLK = 16 MHz`, `CLKSOURCE = 1`) | `16 MHz` | `15 999` (`0x003E7F`) | ≈ `1,0486 s` |
| PLL chuẩn Kit F4VE (`HCLK = 168 MHz`, `CLKSOURCE = 1`) | `168 MHz` | `167 999` (`0x02903F`) | ≈ `99,86 ms` |
| PLL chia 8 (`HCLK = 168 MHz`, `CLKSOURCE = 0` → `HCLK/8`) | `21 MHz` | `20 999` (`0x005207`) | ≈ `798,92 ms` |

*Bảng 5.3 – Giá trị `LOAD` cho nhịp `1 ms` và chu kỳ cực đại 24-bit trên STM32F407.*

Khi tính toán thiết kế, sinh viên không chỉ thay số vào công thức mà **bắt buộc kiểm tra điều kiện giới hạn 24-bit**, như minh họa qua 5 trường hợp (gồm cả hợp lệ và vượt giới hạn) tại Bảng 5.4:

| STT | Cấu hình nguồn xung | Yêu cầu định thời `T` | Số xung `N = T × F_SysTick` | Đánh giá điều kiện `1 ≤ N ≤ 16 777 216` & Kết quả `LOAD` |
| :-: | :--- | :-: | :-: | :--- |
| 1 | `HCLK = 168 MHz`, `CLKSOURCE = 1` | `1 ms` | `168 000` | **Hợp lệ** → `LOAD = 167 999` (`0x02903F`) |
| 2 | `HCLK = 168 MHz`, `CLKSOURCE = 0` (`HCLK/8 = 21 MHz`) | `10 ms` | `210 000` | **Hợp lệ** → `LOAD = 209 999` (`0x03344F`) |
| 3 | `HCLK = 16 MHz`, `CLKSOURCE = 1` | `100 ms` | `1 600 000` | **Hợp lệ** → `LOAD = 1 599 999` (`0x1869FF`) |
| 4 | `HCLK = 168 MHz`, `CLKSOURCE = 1` | Chu kỳ tối đa | `16 777 216` | **Cực đại** → `LOAD = 16 777 215` (`0xFFFFFF`), `T_max ≈ 99,86 ms` |
| 5 | `HCLK = 168 MHz`, dùng `HCLK` hoặc `HCLK/8` | `1 s` | `168 000 000` (hoặc `21 000 000`) | **Không hợp lệ** (đều vượt `16 777 216`) → Không tạo trực tiếp `1 s` bằng 1 chu kỳ SysTick; phải đếm `1 000` nhịp `1 ms` bằng biến phần mềm |

*Bảng 5.4 – Năm bài toán tính `LOAD` minh họa quy trình kiểm tra giới hạn 24-bit của SysTick.*

### 5.1.4 Phân biệt SysTick với Timer ngoại vi

Ở bước định hướng học phần, sinh viên cần phân biệt rạch ròi vai trò của SysTick với các Timer đa năng (`TIMx` học ở Chương 7) để chọn đúng công cụ phần cứng cho từng bài toán (Bảng 5.5):

| Tiêu chí | SysTick | General-purpose Timer (`TIMx`) |
| :--- | :--- | :--- |
| **Vị trí kiến trúc** | Tích hợp bên trong lõi ARM Cortex-M4 | Ngoại vi nằm ngoài lõi, gắn trên bus APB1/APB2 của STM32F407 |
| **Độ rộng bộ đếm** | Cố định `24-bit` (chỉ đếm lùi) | Tùy bộ Timer, thường `16-bit` hoặc `32-bit` (đếm lên, lùi, tâm) |
| **Nguồn clock** | `HCLK` hoặc `HCLK/8` (không có Prescaler lập trình tùy ý) | Clock từ bus APB kèm mạch nhân clock Timer và bộ chia `PSC` 16-bit |
| **Mục đích điển hình** | Tạo nhịp hệ thống (`1 ms`), trục thời gian `uwTick`, tick RTOS | Định thời chính xác (µs/s), đếm xung ngoài, PWM, Input Capture, Output Compare |
| **Vùng thanh ghi** | Vùng lõi SCS (`0xE000 E010` – `0xE000 E01C`) | Vùng ngoại vi STM32 (`0x4000 0000` trở đi) |
| **Quản lý ngắt** | System Exception (`Exception #15`, `SysTick_IRQn = -1`) | External Interrupt (`IRQn ≥ 0`) quản lý qua NVIC |

*Bảng 5.5 – Phân biệt bộ định thời lõi SysTick và Timer ngoại vi đa năng (`TIMx`).*

SysTick rất gọn và hiệu quả để xây dựng trục thời gian hệ thống ở mức mili-giây, nhưng **không thay thế được các Timer ngoại vi** trong các bài toán tạo xung PWM, đo chu kỳ/tần số hay định thời micro-giây chính xác.

---

## 5.2 Lập trình SysTick bằng CMSIS

Để chuyển từ việc hiểu bản đồ thanh ghi sang viết chương trình điều khiển phần cứng thực tế, ta triển khai bài toán tạo nhịp chuẩn `1 ms` theo thứ tự: Polling → Interrupt → đóng gói thư viện `my_systick.h/.c` → kiểm chứng trên Debugger → so sánh hai phương pháp qua cùng một bài toán LED.

### 5.2.1 Cấu hình và sử dụng Polling

Ở chế độ Polling, chương trình đặt `TICKINT = 0` và để CPU liên tục đọc bit `COUNTFLAG` trong `SysTick->CTRL`. Khi bộ đếm kết thúc một chu kỳ `1 ms`, cờ `COUNTFLAG` lên `1` giúp vòng lặp thoát ra đồng thời chính thao tác đọc `SysTick->CTRL` tự xóa cờ về `0` cho vòng lặp kế tiếp:

```c
/* Hàm tạo trễ chặn theo cơ chế Polling dùng trực tiếp thanh ghi CMSIS */
void Delay_ms_Polling(uint32_t ms) {
    SysTick->CTRL = 0U;                              /* Bước 1: Dừng SysTick trước khi cấu hình */
    SysTick->LOAD = (SystemCoreClock / 1000U) - 1U;  /* Bước 2: Nạp mốc 1 ms (167 999 @ 168 MHz) */
    SysTick->VAL  = 0U;                              /* Bước 3: Xóa bộ đếm hiện tại và COUNTFLAG */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_ENABLE_Msk;         /* Bước 4: Chọn HCLK và cho phép đếm (0x05) */

    while (ms > 0U) {                                /* Bước 6: Lặp đủ số mili-giây yêu cầu */
        while ((SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk) == 0U) {
            /* Bước 5: CPU chờ trực tiếp cho tới khi COUNTFLAG = 1 */
        }
        ms--;
    }

    SysTick->CTRL = 0U;                              /* Bước 7: Dừng SysTick sau khi chờ xong */
}
```

Trình tự tác động xuống phần cứng của 7 bước trong hàm `Delay_ms_Polling()` được tổng hợp tại Bảng 5.6:

| Bước | Câu lệnh C (CMSIS) | Khối tác động | Ý nghĩa phần cứng |
| :-: | :--- | :-: | :--- |
| 1 | `SysTick->CTRL = 0U;` | **②, ⑤** | Tắt SysTick để tránh xung đột khi đang thay đổi giá trị nạp |
| 2 | `SysTick->LOAD = (SystemCoreClock / 1000U) - 1U;` | **③** | Nạp số xung cho chu kỳ `1 ms` (`15 999` ở `16 MHz`; `167 999` ở `168 MHz`) |
| 3 | `SysTick->VAL = 0U;` | **④, ⑤** | Xóa bộ đếm tức thời về `0` và xóa sạch cờ `COUNTFLAG` cũ |
| 4 | `SysTick->CTRL = CLKSOURCE \| ENABLE;` | **①, ②, ⑤** | Chọn nguồn `HCLK`, không bật ngắt (`TICKINT = 0`), bắt đầu đếm lùi |
| 5 | `while ((SysTick->CTRL & COUNTFLAG_Msk) == 0U)` | **⑤** | CPU đọc lặp `CTRL` chờ `COUNTFLAG = 1`; thao tác đọc tự xóa cờ |
| 6 | `while (ms > 0U) { ... ms--; }` | *CPU* | Đếm đủ số chu kỳ `1 ms` theo tham số đầu vào |
| 7 | `SysTick->CTRL = 0U;` | **②, ⑤** | Dừng hẳn bộ đếm SysTick khi hoàn tất |

*Bảng 5.6 – Phân tích 7 bước cấu hình và chờ cờ `COUNTFLAG` trong chế độ Polling.*

> [!NOTE] **Bản chất Busy-Wait của chế độ Polling:**
> Cần tránh hiểu nhầm rằng Polling là phương pháp không chiếm CPU. Dù bộ đếm phần cứng SysTick tự giảm độc lập, trong suốt vòng `while` ở Bước 5, **CPU liên tục thực hiện lệnh đọc thanh ghi** và bị giữ kín (cơ chế **Busy-Wait**), không thể giải phóng để thực hiện công việc khác. So sánh cách CPU sử dụng thời gian giữa hai cơ chế:

```c
/* Cách 1: Polling (Busy-Wait) – CPU bị giữ kín trong vòng đọc cờ COUNTFLAG */
while ((SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk) == 0U) {
    /* Không thể xử lý nút nhấn hay truyền dữ liệu tại đây */
}

/* Cách 2: Interrupt – CPU tiếp tục xử lý ứng dụng chính, ISR chỉ cập nhật tick */
while (1) {
    App_Process();   /* Kiểm tra nút nhấn, LED, truyền thông theo mốc thời gian */
}
```

> [!WARNING] **Bốn nguyên tắc giới hạn khi dùng `Delay_ms_Polling()`:**
> 1. **Chỉ sử dụng khi chương trình độc quyền SysTick**, không có module nào khác dùng chung bộ đếm này.
> 2. **Tuyệt đối không gọi trong dự án đang dùng HAL Time-Base dựa trên SysTick** (lệnh `SysTick->CTRL = 0U` sẽ tắt hẳn nguồn nhịp của `HAL_GetTick()`).
> 3. **Không gọi lồng nhau** hoặc gọi từ nhiều thành phần cùng can thiệp `LOAD`, `VAL`, `CTRL`.
> 4. **Không dùng làm cơ chế chờ chính** trong các ứng dụng có nhiều tác vụ cần phản hồi thời gian thực. Ngoài ra, luôn bảo đảm `SystemCoreClock` khớp với tần số thực tế (nếu nạp `167 999` khi chip còn chạy `HSI = 16 MHz`, thời gian chờ sẽ chậm hơn khoảng `10,5` lần).

### 5.2.2 Cấu hình và sử dụng Interrupt

Để giải phóng CPU khỏi vòng lặp chờ cờ, chế độ Interrupt bật bit `TICKINT = 1` (Khối ⑤). Mỗi khi bộ đếm kết thúc chu kỳ (`1 → 0`), phần cứng phát sinh ngoại lệ hệ thống **Exception #15** (`SysTick_IRQn = -1`). Cần nhấn mạnh rằng **SysTick là một System Exception của lõi Cortex-M4**, không phải ngắt ngoại vi GPIO hay Timer thông thường (Chương 6 sẽ phân tích sâu hơn về bảng vector và quản lý ưu tiên NVIC). Chuỗi luồng sự kiện từ phần cứng tới hàm xử lý ngắt và liên kết xuống ngoại vi được minh họa trên Hình 5.7:

<div align="center">

![Luồng phát sinh ngoại lệ SysTick qua NVIC tới SysTick Handler và liên kết thư viện my_systick tới GPIOA BSRR](assets/ch05/fig_05_interrupt_flow_cmsis.png)

*Hình 5.7 – Luồng xử lý sự kiện ngắt SysTick (Phần cứng → `TICKINT` → NVIC → `SysTick_Handler()`) và sự tách biệt vai trò giữa tạo nhịp thời gian (`g_msTick`) với điều khiển LED (`GPIOA->BSRR`).*

</div>

#### 1. Vai trò và quy tắc viết hàm `SysTick_Handler()`

```c
void SysTick_Handler(void) {
    g_msTick++;   /* Chỉ thực hiện tác vụ cực ngắn: tăng trục thời gian 1 ms */
}
```

Khi lập trình hàm phục vụ ngắt này, sinh viên phải ghi nhớ bốn điểm cốt lõi:
- **`SysTick_Handler` là tên hàm cố định theo quy ước của tệp Startup và bảng Vector ngắt** (`startup_stm32f407xx.s`).
- Khi ngoại lệ SysTick được phát sinh và CPU chấp nhận theo quy tắc ưu tiên, phần cứng tự động chuyển điều khiển tới hàm này.
- **Không bao giờ gọi trực tiếp `SysTick_Handler()`** bên trong vòng lặp `main()`.
- **Không đặt xử lý nặng, vòng chờ dài hay lệnh chờ chặn** bên trong `SysTick_Handler()`.

> [!TIP] **Câu hỏi suy luận kỹ thuật:**
> *Nếu chu kỳ ngắt SysTick là `1 ms`, nhưng thân hàm `SysTick_Handler()` thực hiện một công việc kéo dài `5 ms` thì điều gì sẽ xảy ra?*
> - **Phân tích:** Trong suốt `5 ms` đó, CPU bị giữ trong ngữ cảnh ngắt SysTick, các sự kiện ngắt kế tiếp của SysTick bị bỏ lỡ (cờ chờ không tích lũy số lần lỡ), trục thời gian `g_msTick` chạy chậm sai lệch nghiêm trọng, các tác vụ trong `main()` và các ngắt có ưu tiên thấp hơn bị đình trệ, làm mất tính đáp ứng của toàn hệ thống.

#### 2. Hàm khởi tạo chuẩn `SysTick_Config(uint32_t ticks)` của CMSIS

Tệp `core_cm4.h` cung cấp sẵn hàm nội tuyến **`SysTick_Config(uint32_t ticks)`**. Điểm dễ nhầm cần lưu ý là **tham số `ticks` là số xung cần đếm trong một chu kỳ, không phải giá trị ghi trực tiếp vào `LOAD`**; bên trong hàm tự tính `LOAD = ticks - 1U`. Hàm thực hiện trọn gói: kiểm tra giới hạn 24-bit (`(ticks - 1UL) > SysTick_LOAD_RELOAD_Msk`), nạp `LOAD`, gọi `NVIC_SetPriority(SysTick_IRQn, (1UL << __NVIC_PRIO_BITS) - 1UL)` để đặt mức ưu tiên thấp nhất theo số bit ưu tiên được triển khai trên vi điều khiển, xóa `VAL = 0U` và bật `CTRL = 0x07` (`HCLK + TICKINT + ENABLE`). Hàm trả về `0U` nếu thành công và `1U` nếu `ticks` vượt giới hạn 24-bit:

```c
/* Khởi tạo ngắt SysTick chu kỳ 1 ms bằng hàm chuẩn CMSIS-Core */
if (SysTick_Config(SystemCoreClock / 1000U) != 0U) {
    while (1) { }   /* Bẫy lỗi nếu số xung vượt quá giới hạn 24-bit (16 777 216) */
}
```

> [!NOTE] **Về mức ưu tiên do `SysTick_Config()` thiết lập:**
> Hàm luôn đặt ưu tiên SysTick ở **mức thấp nhất theo số bit ưu tiên phần cứng được triển khai (`__NVIC_PRIO_BITS`)**, không phải lúc nào cũng mang cùng một con số cố định trên mọi chip Cortex-M. Trên STM32F407 (`__NVIC_PRIO_BITS = 4`), mức thấp nhất là `15` (`0x0F`, ghi ở 4 bit cao của byte ưu tiên thành `0xF0`).

### 5.2.3 Xây dựng thư viện `my_systick.h/.c`

Kế thừa kỹ năng tổ chức module `.h/.c` từ Chương 3, khi triển khai các bài tập thuần CMSIS (không dùng HAL), ta đóng gói logic điều khiển SysTick thành cặp tệp `my_systick.h` và `my_systick.c`.

Hai yêu cầu kỹ thuật bắt buộc trong thiết kế thư viện này gồm:
1. **Quy tắc độc quyền SysTick:** `MySysTick_Init()` độc quyền quản lý thanh ghi SysTick và định nghĩa `SysTick_Handler()`. **Không dùng chung thư viện này với HAL Time-Base hay tệp `stm32f4xx_it.c` của CubeMX** để tránh xung đột cấu hình và lỗi trùng định nghĩa khi liên kết (*multiple definition of SysTick_Handler*).
2. **Kiểm tra tham số đầu vào và đặt tên chuẩn:** Tham số tần số đổi thành `systick_clk_hz` (phản ánh đúng tần số thực tế cấp vào bộ đếm) và hàm trả về `uint8_t` (`1U`: thành công, `0U`: tham số không hợp lệ hoặc vượt giới hạn 24-bit) thay vì `void`:

```c
/* ==================== FILE: my_systick.h ==================== */
#ifndef MY_SYSTICK_H
#define MY_SYSTICK_H

#include "stm32f4xx.h"

/* Khởi tạo nhịp chuẩn 1 ms (độc quyền SysTick); trả về 1 nếu OK, 0 nếu tham số vượt 24-bit */
uint8_t  MySysTick_Init(uint32_t systick_clk_hz);

/* Đọc số mili-giây đã trôi qua kể từ lúc khởi tạo */
uint32_t MySysTick_GetTick(void);

/* Tạo trễ chặn (Blocking) dựa trên biến g_msTick do ISR cập nhật */
void     MySysTick_DelayMs(uint32_t ms);

#endif /* MY_SYSTICK_H */
```

```c
/* ==================== FILE: my_systick.c ==================== */
#include "my_systick.h"

/* Biến cục bộ phạm vi file (static), chia sẻ giữa ISR và main() nên bắt buộc dùng volatile */
static volatile uint32_t g_msTick = 0U;

uint8_t MySysTick_Init(uint32_t systick_clk_hz) {
    uint32_t ticks = systick_clk_hz / 1000U;

    /* Kiểm tra điều kiện hợp lệ của thanh ghi 24-bit: 1 <= ticks <= 2^24 (0x01000000) */
    if ((ticks == 0U) || (ticks > 0x01000000U)) {
        return 0U;   /* Khởi tạo thất bại */
    }

    SysTick->CTRL = 0U;                   /* Tắt SysTick trước khi cấu hình lại */
    SysTick->LOAD = ticks - 1U;           /* Nạp mốc chu kỳ 1 ms */
    SysTick->VAL  = 0U;                   /* Xóa bộ đếm hiện tại và cờ COUNTFLAG */
    g_msTick      = 0U;                   /* Đặt lại trục thời gian về 0 */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk; /* 0x07: HCLK + Interrupt + Enable */
    return 1U;
}

uint32_t MySysTick_GetTick(void) {
    return g_msTick;
}

void MySysTick_DelayMs(uint32_t ms) {
    uint32_t start = g_msTick;
    /* Phép trừ không dấu uint32_t vẫn chính xác khi g_msTick quay vòng sau 49,7 ngày */
    while ((uint32_t)(g_msTick - start) < ms) {
        /* Chờ chặn CPU cho đến khi đủ khoảng thời gian ms */
    }
}

void SysTick_Handler(void) {
    g_msTick++;                           /* Tăng trục thời gian mỗi 1 ms */
}
```

#### 1. Phân tích `static volatile uint32_t g_msTick` (kết nối Chương 3)

- **`static` ở phạm vi file:** Đóng gói biến bên trong `my_systick.c`, ngăn các module khác sửa trực tiếp `g_msTick` mà phải đọc thông qua hàm giao diện `MySysTick_GetTick()`.
- **`volatile`:** Do `g_msTick` được thay đổi trong `SysTick_Handler()` (ngữ cảnh ngắt) và đọc trong vòng `while` ở `main()`, từ khóa `volatile` yêu cầu trình biên dịch không loại bỏ hoặc lưu giữ bản sao cũ trong thanh ghi CPU mà phải thực hiện phép đọc thực sự từ bộ nhớ ở mỗi vòng lặp.
- **Giới hạn của `volatile`:** `volatile` không tự bảo đảm tính nguyên tử (atomic) cho mọi phép toán đồng thời trong chuẩn ngôn ngữ C. Trên Cortex-M4, một phép đọc/ghi đơn trên `uint32_t` căn chỉnh 4 byte thường thực hiện bằng một lệnh CPU đơn (`LDR`/`STR`), nhưng không nên khái quát hóa điều đó cho mọi nền tảng hoặc cho các phép toán đọc–sửa–ghi nhiều bước (như biến 64-bit hay cấu trúc nhiều trường).

> [!TIP] **Câu hỏi tự kiểm tra:**
> *Tại sao `g_msTick` bắt buộc khai báo `volatile`, nhưng không nên khai báo `volatile` cho mọi biến trong chương trình?*
> (Gợi ý: Các biến cục bộ hoặc biến chỉ thay đổi theo luồng tuần tự trong `main()` nếu gán `volatile` sẽ cản trở trình biên dịch tối ưu thanh ghi, làm tăng kích thước mã máy và giảm tốc độ thực thi không cần thiết.)

#### 2. Lưu ý về hàm `MySysTick_DelayMs()` và ví dụ điều khiển LED1/LED2

Dù dùng cơ chế ngắt để cập nhật `g_msTick` và phép trừ không dấu để chống tràn 32-bit, **`MySysTick_DelayMs()` vẫn là hàm chờ chặn CPU** có cùng bản chất với `HAL_Delay()` (Mục 5.3.2). Cần tuân thủ 4 cảnh báo:
1. Không gọi bên trong bất kỳ ISR nào.
2. Không gọi khi ngắt SysTick (`TICKINT`) hoặc ngắt toàn cục đang bị vô hiệu hóa.
3. Không gọi khi SysTick đã được giao cho HAL hoặc RTOS quản lý.
4. Không sử dụng trong các tác vụ đòi hỏi độ đáp ứng thời gian thực cao.

Đoạn mã sau kết nối Chương 4 (GPIO) và Chương 5 (SysTick) để chớp tuần tự LED1 (`PA6` – D1) và LED2 (`PA7` – D3, đều **Active-Low**) trên Kit F4VE. Quan sát rõ chuỗi tách biệt vai trò trên Hình 5.7: **Phần cứng SysTick → `SysTick_Handler()` → `g_msTick` → `MySysTick_DelayMs()` → `GPIOA->BSRR`** — SysTick chỉ tạo nhịp thời gian, còn chính thanh ghi `GPIOA->BSRR` mới trực tiếp điều khiển mức điện áp chân LED:

```c
/* ==================== FILE: main.c (Thuần CMSIS trên Kit F4VE) ==================== */
#include "stm32f4xx.h"
#include "my_systick.h"

int main(void) {
    /* Giả định đã cấu hình PLL HCLK = 168 MHz (truyền 16000000U nếu chạy HSI mặc định) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;

    /* Nạp sẵn mức HIGH (TẮT cả 2 LED Active-Low) trước khi chuyển PA6, PA7 sang Output */
    GPIOA->BSRR    = (1U << 6) | (1U << 7);
    GPIOA->MODER  &= ~(0xFU << 12);       /* Xóa MODER6[13:12] và MODER7[15:14] */
    GPIOA->MODER  |=  (0x5U << 12);       /* 0101b: PA6 = Output, PA7 = Output */
    GPIOA->OTYPER &= ~(0x3U << 6);        /* Push-Pull */
    GPIOA->OSPEEDR &= ~(0xFU << 12);      /* Low speed */
    GPIOA->PUPDR  &= ~(0xFU << 12);       /* No pull */

    if (MySysTick_Init(168000000U) == 0U) {
        while (1) { }                     /* Dừng an toàn nếu tần số cấu hình không hợp lệ */
    }

    while (1) {
        GPIOA->BSRR = (1U << (6 + 16));      MySysTick_DelayMs(500U);  /* Bật LED1 (PA6 = 0) */
        GPIOA->BSRR = (1U << 6) | (1U << (7 + 16));                    /* Tắt LED1, bật LED2 */
        MySysTick_DelayMs(500U);
        GPIOA->BSRR = (1U << 6) | (1U << 7); MySysTick_DelayMs(1000U); /* Tắt cả hai LED */
    }
}
```

### 5.2.4 Thực hành Debugger `Q5.1–Q5.4`

Trước khi chuyển sang HAL, sinh viên thực hiện 4 bài khảo sát ở Bảng 5.7 trên **Keil MDK** (*Watch, System Viewer → Core Peripherals → SysTick*) hoặc **STM32CubeIDE** (*Live Expressions, SFRs → SysTick / SCB*). Lưu ý phân biệt trạng thái phần cứng thực tế với ảnh hưởng do thao tác dừng/đọc của Debugger:

| Bài | Khối quan sát | Thiết lập & Các bước thực hiện trên Debugger | Giá trị mong đợi, Lưu ý kỹ thuật & Yêu cầu giải thích |
| :-: | :-: | :--- | :--- |
| **Q5.1** | **①–⑤** | Chạy `Delay_ms_Polling()` (Mục 5.2.1); đặt breakpoint trước và sau khi bật `ENABLE`; đọc `CTRL`, `LOAD`, `VAL`. Thử nghiệm hai lượt với `COUNTFLAG`: (a) đóng cửa sổ SFRs, đọc `ctrl_val = SysTick->CTRL;` vào biến cục bộ; (b) mở cửa sổ SFRs khi bước từng lệnh. | Ở `168 MHz`: `CTRL = 0x0000 0005`, `LOAD = 0x0002 903F` (`167 999`). **`VAL` thay đổi liên tục** nên ghi lại *khoảng giá trị* quan sát được (`0` đến `167 999`) thay vì kỳ vọng một con số cố định. So sánh giá trị `COUNTFLAG` giữa lượt (a) và (b) để chứng minh hiệu ứng tự xóa khi đọc `CTRL`. |
| **Q5.2** | **②, ⑤** | Chạy `MySysTick_Init(SystemCoreClock)`; đưa `g_msTick` vào *Watch / Live Expressions*; đặt breakpoint trong `SysTick_Handler()` và nhấn *Run (F5)* nhiều lần. | `CTRL = 0x0000 0007`; `g_msTick` tăng `1` sau mỗi lần chạy qua ISR. *Lưu ý quan trọng:* Khoảng thời gian thực (wall-clock) giữa hai lần nhấn *Run* **không bằng `1 ms`** vì CPU bị dừng bởi breakpoint. Giải thích sự khác biệt giữa thời gian chạy tự do của phần cứng với thời gian quan sát khi dừng Debugger, và vai trò của `volatile`. |
| **Q5.3** | **③, ⑤** | Gọi `SysTick_Config(SystemCoreClock / 1000U)` ở `168 MHz`; đặt breakpoint ngay sau hàm và đọc `SysTick->LOAD`, `SysTick->CTRL` cùng `SCB->SHPR[11]` (byte `[31:24]` của `SHPR3` tại `0xE000 ED23`). | `LOAD = 0x0002 903F`, `CTRL = 0x0000 0007`, `SCB->SHPR[11] = 0xF0`. *Giải thích cấu trúc thanh ghi:* `SysTick_IRQn = -1` là số hiệu CMSIS cho System Exception #15; STM32F407 triển khai `4` bit ưu tiên nằm ở nửa cao `[7:4]` của byte ưu tiên, nên mức ưu tiên thấp nhất `15` (`0b1111`) dịch trái 4 bit hiển thị là `0xF0`. |
| **Q5.4** | **①, ②** | Đảm bảo không có module nào khác cấu hình lại SysTick. Thực hiện 5 bước: (1) giữ nguyên `LOAD`; (2) đo chu kỳ đảo LED1 (`PA6`) khi `CLKSOURCE = 1` (`HCLK`); (3) đổi sang `CLKSOURCE = 0` (`HCLK/8`); (4) đo lại chu kỳ; (5) tính tỷ lệ hai phép đo. | Chu kỳ đo được khi dùng `HCLK/8` dài gấp `8` lần so với `HCLK`. *Giải thích:* Vì sao chọn `HCLK/8` kéo dài chu kỳ tối đa 24-bit từ ≈ `99,86 ms` lên ≈ `798,92 ms` nhưng giảm độ phân giải bước đếm 8 lần? |

*Bảng 5.7 – Bốn bài khảo sát thanh ghi SysTick mức CMSIS trên Debugger (`Q5.1–Q5.4`).*

### 5.2.5 So sánh Polling và Interrupt qua ứng dụng LED

Bảng 5.8 tổng hợp sự khác biệt cốt lõi giữa hai cơ chế lập trình SysTick:

| Tiêu chí | Chế độ Polling (`TICKINT = 0`) | Chế độ Interrupt (`TICKINT = 1`) |
| :--- | :--- | :--- |
| **Phụ thuộc NVIC** | Độc lập hoàn toàn, không cần viết ISR | Phụ thuộc NVIC, trạng thái cấm ngắt và mức ưu tiên |
| **Hiệu suất sử dụng CPU** | Chiếm 100% CPU trong vòng chờ (Busy-Wait) | CPU rảnh giữa các ngắt để xử lý nhiều công việc khác |
| **Khả năng mở rộng đa tác vụ** | Rất khó mở rộng, dễ bỏ sót sự kiện nút nhấn | Nền tảng xây dựng HAL Time-Base, Non-Blocking, Soft Timer, RTOS |
| **Phạm vi áp dụng phù hợp** | Trễ ngắn lúc khởi tạo phần cứng đơn lẻ | Trục thời gian dùng chung cho toàn bộ chương trình |

*Bảng 5.8 – So sánh chế độ Polling và Interrupt của SysTick.*

> [!TIP] **Bài tập phân tích so sánh (Áp dụng cùng một bài toán):**
> Xét yêu cầu **đảo trạng thái LED1 (`PA6`) mỗi `500 ms`** triển khai theo hai cách: **Cách A** dùng Polling (`Delay_ms_Polling(500)`), **Cách B** dùng ngắt SysTick cập nhật `g_msTick` để `main()` kiểm tra mốc `500 ms` và đảo LED1. Sinh viên hãy trả lời 4 câu hỏi:
> 1. Cách nào chiếm thời gian CPU nhiều hơn trong suốt `500 ms`?
> 2. Cách nào dễ mở rộng để đọc thêm nút nhấn `K1` (`PE3`) mà không bị chậm phản hồi?
> 3. Nếu trong lúc chờ đảo LED cần nhận dữ liệu UART hoặc kiểm tra cảm biến, phương pháp nào phù hợp hơn?
> 4. Cách nào dễ gây xung đột nhất khi nhiều module phần mềm cùng cần sử dụng bộ định thời SysTick?

---

## 5.3 Cơ chế HAL Time-Base

Khi chuyển sang sử dụng STM32CubeMX và thư viện HAL, phần cứng SysTick vẫn hoạt động theo đúng nguyên lý ở Mục 5.1; thư viện HAL chỉ xây dựng sẵn một lớp quản lý trục thời gian (**HAL Time-Base**, mặc định `1 ms`, lưu trong biến `uwTick`) dựa trên SysTick để phục vụ `HAL_Delay()`, cơ chế timeout của các ngoại vi và các ứng dụng định thời không chặn.

### 5.3.1 Khởi tạo SysTick trong HAL

Trên giao diện **Clock Configuration** của STM32CubeMX, sau khi cấu hình thạch anh HSE `8 MHz` qua PLL đạt `HCLK = 168 MHz`, nhánh **To Cortex System timer** cấp trực tiếp `168 MHz` cho SysTick (Hình 5.8). Nguồn mặc định tại *System Core → SYS → Timebase Source* là `SysTick`.

<div align="center">

![Cấu hình nhánh xung nhịp To Cortex System timer đạt 168 MHz trên giao diện Clock Configuration của STM32CubeMX](assets/ch05/cubemx_systick_168mhz.png)

*Hình 5.8 – Nhánh cấp xung nhịp `168 MHz` (`To Cortex System timer`) cho SysTick trên giao diện Clock Configuration (Nguồn: Chụp giao diện STM32CubeMX v6.x).*

</div>

Luồng ánh xạ từ tầng HAL xuống CMSIS và các thanh ghi phần cứng (`LOAD`, `VAL`, `CTRL`, `SHPR3`), cùng pha vận hành ngắt `1 ms` cập nhật `uwTick`, được minh họa trên Hình 5.9:

<div align="center">

![Luồng ánh xạ 3 lớp HAL Time-Base, CMSIS và thanh ghi SysTick](assets/ch05/fig_05_8_hal_systick_timebase_flow.png)

*Hình 5.9 – Luồng ánh xạ 3 lớp của cơ chế HAL Time-Base trên STM32F407 trong cấu hình minh họa chuẩn của CubeMX (Tự vẽ theo mã nguồn STM32CubeF4 HAL).*

</div>

> [!NOTE] **Phạm vi áp dụng của trình tự khởi tạo 2 lần:**
> Không nên khẳng định mọi dự án STM32F4 đều luôn cấu hình SysTick đúng hai lần. Với **cấu hình minh họa phổ biến do STM32CubeMX sinh ra** (trong đó `HAL_Init()` chạy trước `SystemClock_Config()` và HAL Time-Base dùng SysTick với tần số `1 kHz`), trình tự diễn ra như sau (sinh viên cần mở mã nguồn dự án thực tế để xác nhận):
> 1. **Lần 1 trong `HAL_Init()`:** Khởi tạo Flash Prefetch/Cache, đặt `NVIC_PRIORITYGROUP_4` và gọi `HAL_InitTick(TICK_INT_PRIORITY)`. Lúc này `SystemClock_Config()` chưa chạy nên hệ thống đang dùng `HSI = 16 MHz`; hàm nạp tạm `SysTick->LOAD = 15 999` (`0x3E7F`).
> 2. **Lần 2 trong `SystemClock_Config()` → `HAL_RCC_ClockConfig()`:** Sau khi PLL nâng xung hệ thống lên `168 MHz`, HAL cập nhật `SystemCoreClock = 168 000 000` và gọi lại `HAL_InitTick(uwTickPrio)`. Lần này, `SysTick->LOAD` được cập nhật thành `167 999` (`0x2903F`), `VAL = 0`, `CTRL = 0x07` và byte ưu tiên `SHPR3[31:24] = 0xF0` (mức `15`).

Mã tham chiếu hàm `__weak HAL_InitTick()` trong `stm32f4xx_hal.c`:

```c
__weak HAL_StatusTypeDef HAL_InitTick(uint32_t TickPriority) {
    /* 1. Cấu hình SysTick theo uwTickFreq (mặc định HAL_TICK_FREQ_1KHZ = 1U -> 1 ms) */
    if (HAL_SYSTICK_Config(SystemCoreClock / (1000U / uwTickFreq)) > 0U) {
        return HAL_ERROR;
    }

    /* 2. Thiết lập mức ưu tiên NVIC cho SysTick và lưu vào uwTickPrio */
    if (TickPriority < (1UL << __NVIC_PRIO_BITS)) {
        HAL_NVIC_SetPriority(SysTick_IRQn, TickPriority, 0U);
        uwTickPrio = TickPriority;
    } else {
        return HAL_ERROR;
    }
    return HAL_OK;
}
```

> [!NOTE] **Ý nghĩa của từ khóa `__weak` trên `HAL_InitTick()` khi dùng RTOS:**
> Trong cấu hình phổ biến, nhân **FreeRTOS** thường sử dụng SysTick làm nguồn tick của kernel. Khi dự án cần hai nguồn tick tách biệt cho RTOS và HAL, ta đổi *SYS → Timebase Source* trên STM32CubeMX sang một Timer ngoại vi (ví dụ `TIM6` hoặc `TIM7`); CubeMX sẽ sinh hàm `HAL_InitTick()` mới ghi đè bản `__weak` trên để nhường SysTick cho RTOS.

### 5.3.2 `HAL_IncTick()`, `HAL_GetTick()`, `HAL_Delay()`

Bốn hàm cốt lõi quản lý thời gian trong HAL được phân mức yêu cầu học tập tại Bảng 5.9:

| Hàm HAL | Chức năng chính | Mức độ yêu cầu |
| :--- | :--- | :---: |
| `HAL_IncTick()` | Cập nhật biến trục thời gian `uwTick` thêm `uwTickFreq` | Bắt buộc hiểu |
| `HAL_GetTick()` | Đọc giá trị mốc thời gian hiện tại (ms) | Bắt buộc sử dụng |
| `HAL_Delay()` | Tạo trễ chặn (Blocking) dựa trên `HAL_GetTick()` | Bắt buộc hiểu bản chất và hạn chế |
| `HAL_SYSTICK_Callback()` | Hàm phản hồi người dùng khi có gọi `HAL_SYSTICK_IRQHandler()` | Biết cách kiểm tra và sử dụng |

*Bảng 5.9 – Bốn hàm trọng tâm quản lý thời gian của HAL Time-Base.*

Triển khai chuẩn (khai báo `__weak`) trong `stm32f4xx_hal.c`:

```c
__weak void HAL_IncTick(void) {
    uwTick += (uint32_t)uwTickFreq;       /* Mặc định uwTickFreq = 1U (bước tăng 1 ms) */
}

__weak uint32_t HAL_GetTick(void) {
    return uwTick;                        /* Trả về giá trị trục thời gian hiện tại */
}

__weak void HAL_Delay(uint32_t Delay) {
    uint32_t tickstart = HAL_GetTick();
    uint32_t wait = Delay;

    /* Cộng thêm 1 bước tick để bảo đảm thời gian trễ thực tế không ngắn hơn Delay */
    if (wait < HAL_MAX_DELAY) {
        wait += (uint32_t)(uwTickFreq);
    }
    while ((HAL_GetTick() - tickstart) < wait) {
        /* Vòng lặp chặn CPU (Blocking), không chuyển tác vụ như RTOS */
    }
}
```

> [!IMPORTANT] **Bản chất của `HAL_Delay()`:**
> `HAL_Delay()` đơn thuần là một **vòng lặp chờ chặn CPU** dựa trên `HAL_GetTick()`, có cùng bản chất với `MySysTick_DelayMs()` ở Mục 5.2.3. Việc dùng thư viện HAL **không** tự động mang lại cơ chế đa nhiệm hay chuyển tác vụ như RTOS.

### 5.3.3 Callback, ưu tiên ngắt và các lưu ý

#### 1. Kiểm tra `SysTick_Handler()` và quan hệ `HAL_SYSTICK_IRQHandler()` → `HAL_SYSTICK_Callback()`

Mã nguồn hàm `SysTick_Handler()` trong tệp `stm32f4xx_it.c` do CubeMX sinh ra **có thể khác nhau tùy phiên bản STM32CubeF4 và cấu hình dự án**: có phiên bản chỉ gọi `HAL_IncTick()`, có phiên bản gọi thêm `HAL_SYSTICK_IRQHandler()`. Do đó, sinh viên luôn cần mở trực tiếp tệp `stm32f4xx_it.c` trong dự án của mình để kiểm tra:

```c
/* Ví dụ trong stm32f4xx_it.c (kiểm tra thực tế theo phiên bản CubeMX/HAL của dự án) */
void SysTick_Handler(void) {
    HAL_IncTick();
    /* Nếu dự án cần dùng HAL_SYSTICK_Callback() mà CubeMX chưa gọi sẵn,
     * có thể bổ sung HAL_SYSTICK_IRQHandler() vào vùng USER CODE: */
    /* HAL_SYSTICK_IRQHandler(); */
}
```

Cơ chế vận hành: `HAL_SYSTICK_IRQHandler()` là hàm xử lý mức HAL có nhiệm vụ gọi hàm phản hồi `__weak HAL_SYSTICK_Callback()` để người dùng ghi đè bổ sung tác vụ định kỳ rất ngắn (ví dụ cập nhật bộ đếm cờ phần mềm). Tuyệt đối không đặt tác vụ nặng, truyền thông chậm hoặc vòng chờ thời gian trong `HAL_SYSTICK_Callback()`.

#### 2. Ưu tiên ngắt và lỗi treo hệ thống (Deadlock) khi gọi `HAL_Delay()` trong ISR

Trên ARM Cortex-M4, **giá trị số ưu tiên càng nhỏ thì mức độ khẩn cấp càng cao** (Bảng 5.10 với cấu hình 4 bit ưu tiên `NVIC_PRIORITYGROUP_4` mặc định của HAL):

| Giá trị số ưu tiên (Preemption Priority) | Mức độ khẩn cấp thực tế |
| :-: | :--- |
| `0` | **Cao nhất** (có thể chen ngang các ngắt số lớn hơn) |
| `1` | Thấp hơn `0` |
| `...` | Giảm dần khi giá trị số tăng |
| `15` (`TICK_INT_PRIORITY` mặc định) | **Thấp nhất** (trong cấu hình 4 bit ưu tiên) |

*Bảng 5.10 – Quy ước giá trị số và mức ưu tiên thực tế trên STM32F407 (cấu hình 4 bit Preemption Priority).*

Xét ví dụ cụ thể gây **Deadlock**:
- Ngắt **SysTick** có ưu tiên mặc định là **`15`** (thấp nhất).
- Ngắt nút nhấn **EXTI** có ưu tiên là **`5`** (cao hơn `15`).
- Khi CPU đang thực thi bên trong `EXTI_IRQHandler()`, ngắt SysTick **không thể chen ngang (preempt)** để gọi `HAL_IncTick()`. Nếu bên trong ISR EXTI gọi `HAL_Delay(100)`, biến `uwTick` đứng yên và vòng `while` trong `HAL_Delay()` **treo vĩnh viễn**.
- Ngay cả khi hai ngắt có **cùng mức ưu tiên tiền nhiệm (Preemption Priority)**, chúng cũng không chen ngang nhau theo cơ chế preemption thông thường (chi tiết ở Chương 6). Vì vậy cần xét mức ưu tiên tiền nhiệm thực tế, không chỉ nhìn một con số đơn lẻ.

> [!WARNING] **Quy tắc thiết kế ISR an toàn:**
> Trong mọi hàm ngắt (ISR) và `HAL_SYSTICK_Callback()`, chỉ ghi nhận sự kiện bằng **biến cờ (`volatile`)** hoặc dữ liệu ngắn gọn rồi thoát ngay; mọi xử lý cần chờ thời gian phải thực hiện trong `main()` hoặc tầng ứng dụng.

### 5.3.4 Kiểm chứng HAL trên Debugger

Để đối chiếu mã nguồn HAL với thanh ghi phần cứng, sinh viên đặt breakpoint tại ba thời điểm như Bảng 5.11 trên **Keil MDK** (*System Viewer → SysTick / SCB*, *Watch*) hoặc **STM32CubeIDE** (*SFRs → SysTick / SCB*, *Live Expressions*):

| Thời điểm dừng Debugger | `SystemCoreClock` | `SysTick->LOAD` dự kiến | `CTRL` / `SHPR[11]` & Nội dung cần giải thích |
| :--- | :-: | :-: | :--- |
| **1. Ngay sau `HAL_Init()`** | `16 MHz` | `15 999` (`0x003E7F`) | `CTRL = 0x07`, `SHPR[11] = 0xF0`. Giải thích: HAL khởi tạo Time-Base tạm theo nguồn `HSI` mặc định sau Reset. |
| **2. Ngay sau `SystemClock_Config()`** | `168 MHz` | `167 999` (`0x02903F`) | `CTRL = 0x07`, `SHPR[11] = 0xF0`. Giải thích: `HAL_RCC_ClockConfig()` đã gọi lại `HAL_InitTick()` để nạp `LOAD` mới khớp tần số `168 MHz`. |
| **3. Khi chương trình đang chạy** | `168 MHz` | Không đổi (`167 999`) | `SysTick->VAL` thay đổi liên tục trong `[0 .. 167 999]`; biến `uwTick` tăng đều khoảng `1 000` đơn vị mỗi giây. |

*Bảng 5.11 – Ba mốc quan sát thanh ghi SysTick của HAL trên Debugger (áp dụng cho cấu hình minh họa dùng SysTick làm HAL Time-Base `1 kHz` với nguồn `HCLK`; nếu cấu hình khác, sinh viên phải tự tính lại `LOAD`).*

> [!TIP] **Bài tập đọc mã nguồn thư viện HAL (Bắt buộc trước giờ Lab):**
> Mở dự án CubeMX trên IDE và dùng chức năng *Go to Definition (F12 / F3)* lần theo đầy đủ chuỗi định nghĩa:
> `stm32f4xx_it.c` → `SysTick_Handler()` → `HAL_IncTick()` (trong `stm32f4xx_hal.c`) → khai báo biến `__IO uint32_t uwTick;` và kiểu `uwTickFreq`. Ghi lại tên tệp và số dòng tìm thấy vào báo cáo thực hành.

---

## 5.4 API và chẩn đoán lỗi

### 5.4.1 Bảng tra cứu API và Macro

Bảng 5.12 chuẩn hóa chữ ký các hàm lõi của HAL Time-Base theo đúng tệp tiêu đề `stm32f4xx_hal.h` của **STM32CubeF4** (tách biệt với các hàm Cortex/CMSIS như `HAL_SYSTICK_Config()`, `HAL_SYSTICK_CLKSourceConfig()` trong `stm32f4xx_hal_cortex.h`):

| Hàm API HAL (`stm32f4xx_hal.h`) | Tham số | Kiểu trả về | Khối (①–⑤) | Vai trò chính |
| :--- | :--- | :--- | :-: | :--- |
| `HAL_Init()` | `void` | `HAL_StatusTypeDef` | **①–⑤** | Khởi tạo Flash, NVIC Priority Group 4 và gọi `HAL_InitTick()` |
| `HAL_InitTick()` | `uint32_t TickPriority` | `HAL_StatusTypeDef` | **①–⑤** | Cấu hình HAL Time-Base (`LOAD`, `VAL`, `CTRL` và ưu tiên ngắt) |
| `HAL_IncTick()` | `void` | `void` | **⑤** | Tăng biến `uwTick` thêm `uwTickFreq` (gọi trong `SysTick_Handler`) |
| `HAL_GetTick()` | `void` | `uint32_t` | **⑤** | Đọc giá trị trục thời gian `uwTick` hiện tại (đơn vị ms) |
| `HAL_Delay()` | `uint32_t Delay` | `void` | **⑤** | Tạo trễ chặn CPU theo `uwTick` (không gọi trong ISR) |
| `HAL_SuspendTick()` | `void` | `void` | **⑤** | Tạm vô hiệu hóa yêu cầu ngắt tick của HAL (xóa `TICKINT`) |
| `HAL_ResumeTick()` | `void` | `void` | **⑤** | Khôi phục yêu cầu ngắt tick của HAL (đặt lại `TICKINT`) |
| `HAL_SetTickFreq()` | `HAL_TickFreqTypeDef Freq` | `HAL_StatusTypeDef` | **③, ⑤** | Thay đổi tần số HAL Time-Base (`1 kHz`, `100 Hz`, `10 Hz`) |
| `HAL_GetTickFreq()` | `void` | `HAL_TickFreqTypeDef` | **⑤** | Đọc cấu hình tần số tick hiện tại (`uwTickFreq`) |

*Bảng 5.12 – Bảng tra cứu chuẩn chữ ký API HAL Time-Base trong `stm32f4xx_hal.h` (STM32CubeF4).*

Ngoài bảng trên, tệp `stm32f4xx_hal_cortex.h` cung cấp ba hàm bọc trực tiếp xuống lớp CMSIS: `HAL_SYSTICK_Config(uint32_t TicksNumb)` (trả về `uint32_t`: `0` thành công, `1` lỗi), `HAL_SYSTICK_CLKSourceConfig(uint32_t CLKSource)` (Khối ①, nhận `SYSTICK_CLKSOURCE_HCLK` hoặc `SYSTICK_CLKSOURCE_HCLK_DIV8`) và `HAL_SYSTICK_IRQHandler(void)` gọi `HAL_SYSTICK_Callback(void)`.

> [!IMPORTANT] **Phân biệt `HAL_SuspendTick()` với việc dừng hoàn toàn SysTick:**
> Không nên mô tả `HAL_SuspendTick()` là "tắt hoàn toàn bộ định thời SysTick". Trên STM32CubeF4, hàm này chỉ **xóa bit `CTRL.TICKINT`** để tạm ngừng yêu cầu ngắt SysTick của HAL:
> - Bộ đếm phần cứng SysTick **vẫn có thể tiếp tục đếm** (do `ENABLE` không bị xóa).
> - Cờ `COUNTFLAG` vẫn có thể được dựng lên khi đếm hết chu kỳ.
> - CPU không nhận ngắt SysTick định kỳ, do đó **`uwTick` ngừng cập nhật** trong thời gian tạm dừng.

> [!NOTE] **Ghi chú mở rộng về chế độ ngủ (Sleep Mode):**
> Trong các hệ thống tiết kiệm năng lượng dùng lệnh `WFI`, người ta thường gọi `HAL_SuspendTick()` trước `HAL_PWR_EnterSLEEPMode(...)` để tránh bị ngắt SysTick đánh thức mỗi `1 ms`, rồi gọi `HAL_ResumeTick()` sau khi thức giấc bởi ngắt ngoài EXTI. Tuy nhiên, cần lưu ý trong thời gian `uwTick` tạm dừng, biến thời gian của HAL **không phản ánh khoảng thời gian thực đã ngủ**, nên các cơ chế timeout dựa trên `HAL_GetTick()` sẽ bị lệch thời gian thực nếu không có nguồn RTC bù trừ. Nội dung quản lý năng lượng chuyên sâu sẽ được khảo sát ở học phần hệ thống nhúng nâng cao.

#### Hệ thống hằng số HAL và Macro bitmask CMSIS

- **Hằng số HAL (`stm32f4xx_hal.h`, `stm32f4xx_hal_conf.h`):** `HAL_MAX_DELAY` (`0xFFFFFFFFU`), `TICK_INT_PRIORITY` (`0x0FU` = `15`), `HAL_TICK_FREQ_1KHZ` (`1U`), `HAL_TICK_FREQ_100HZ` (`10U`), `HAL_TICK_FREQ_10HZ` (`100U`), `SYSTICK_CLKSOURCE_HCLK` (`0x00000004U`), `SYSTICK_CLKSOURCE_HCLK_DIV8` (`0x00000000U`).
- **Macro bitmask CMSIS (`core_cm4.h`):** Quy ước `_Pos` là vị trí dịch bit, `_Msk` là mặt nạ bit đã dịch sẵn (Bảng 5.13):

| Thanh ghi | Khối (①–⑤) | Macro CMSIS (`_Pos` / `_Msk`) | Giá trị mặt nạ | Ví dụ thao tác chuẩn |
| :--- | :-: | :--- | :---: | :--- |
| `SysTick->CTRL` | **②** | `SysTick_CTRL_ENABLE_Pos` / `_Msk` | `1UL << 0` (`0x01`) | `SysTick->CTRL \|= SysTick_CTRL_ENABLE_Msk;` |
| `SysTick->CTRL` | **⑤** | `SysTick_CTRL_TICKINT_Pos` / `_Msk` | `1UL << 1` (`0x02`) | `SysTick->CTRL &= ~SysTick_CTRL_TICKINT_Msk;` |
| `SysTick->CTRL` | **①** | `SysTick_CTRL_CLKSOURCE_Pos` / `_Msk` | `1UL << 2` (`0x04`) | `SysTick->CTRL \|= SysTick_CTRL_CLKSOURCE_Msk;` |
| `SysTick->CTRL` | **⑤** | `SysTick_CTRL_COUNTFLAG_Pos` / `_Msk` | `1UL << 16` (`0x10000`) | `while (!(SysTick->CTRL & SysTick_CTRL_COUNTFLAG_Msk));` |
| `SysTick->LOAD` | **③** | `SysTick_LOAD_RELOAD_Msk` | `0x00FFFFFFUL` | `SysTick->LOAD = val & SysTick_LOAD_RELOAD_Msk;` |
| `SysTick->VAL` | **④** | `SysTick_VAL_CURRENT_Msk` | `0x00FFFFFFUL` | `uint32_t cur = SysTick->VAL & SysTick_VAL_CURRENT_Msk;` |

*Bảng 5.13 – Hệ thống macro bitmask chuẩn CMSIS cho thanh ghi SysTick theo Khối **①–⑤**.*

### 5.4.2 Các lỗi thường gặp và cách Debug

Bảng 5.14 tổng hợp 10 lỗi thực tế hay gặp nhất khi lập trình SysTick (mức CMSIS và HAL) cùng quy trình khoanh vùng trên Debugger:

| STT | Hiện tượng quan sát | Nguyên nhân khả dĩ | Cách kiểm tra trên Debugger và khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | **`HAL_Delay()` treo đứng chương trình** | Gọi `HAL_Delay()` trong ISR có ưu tiên cao hơn/bằng SysTick (Deadlock), hoặc thiếu `HAL_IncTick()` trong `SysTick_Handler()` | Xem *Watch* thấy `uwTick` không tăng; chuyển logic chờ ra `main()` và giữ đúng `HAL_IncTick()` |
| 2 | **Tick không tăng dù `CTRL.ENABLE = 1`** | Bit `TICKINT = 0`, ngắt toàn cục bị tắt (`PRIMASK = 1`), hoặc tên hàm vector `SysTick_Handler` chưa khớp | Kiểm tra `SysTick->CTRL` (phải có bit `TICKINT = 1`), thanh ghi `PRIMASK` và đặt breakpoint trong `SysTick_Handler()` |
| 3 | **Chu kỳ tick sai sau khi thay đổi clock** | Chuyển nguồn xung/PLL nhưng không tính và nạp lại `SysTick->LOAD` theo tần số mới | Đối chiếu `SystemCoreClock` với `SysTick->LOAD`; gọi lại `HAL_InitTick()` hoặc `MySysTick_Init()` sau khi đổi clock |
| 4 | **Thời gian trễ chậm hơn khoảng `10,5` lần** | Chip còn chạy `HSI = 16 MHz` nhưng nạp cứng `LOAD = 167 999` của `168 MHz` | Kiểm tra `SystemCoreClock` và gọi `SystemClock_Config()` trước khi tính `LOAD` |
| 5 | **`SysTick_Config()` trả về `1` (hoặc `MySysTick_Init()` trả về `0`)** | Số xung cần đếm vượt giới hạn 24-bit (`> 16 777 216`) hoặc bằng `0` | Giảm chu kỳ mỗi nhịp (ví dụ dùng `1 ms` rồi đếm mềm) hoặc chọn `HCLK/8` |
| 6 | **`HAL_SYSTICK_Callback()` không chạy** | `SysTick_Handler()` trong `stm32f4xx_it.c` chưa gọi `HAL_SYSTICK_IRQHandler()` | Mở `stm32f4xx_it.c` kiểm tra và bổ sung `HAL_SYSTICK_IRQHandler();` nếu cần dùng Callback |
| 7 | **Lỗi liên kết *multiple definition of SysTick_Handler*** | Dùng đồng thời thư viện tự viết (`my_systick.c`) và `stm32f4xx_it.c` của CubeMX | Tuân thủ quy tắc độc quyền SysTick: chỉ giữ một định nghĩa duy nhất |
| 8 | **Cờ `COUNTFLAG` luôn đọc bằng `0` khi Debug** | Cửa sổ *System Viewer / SFRs* tự đọc `SysTick->CTRL` nên đã xóa cờ trước lệnh C | Lưu `SysTick->CTRL` vào biến cục bộ để xem trong *Watch* và đóng cửa sổ SFRs khi bước lệnh |
| 9 | **Xung đột nguồn tick khi tích hợp FreeRTOS** | Trong cấu hình mặc định, FreeRTOS thường dùng SysTick làm tick kernel trùng với HAL Time-Base | Khi cần hai nguồn tick tách biệt, đổi *SYS → Timebase Source* của HAL sang `TIM6` hoặc `TIM7` |
| 10 | **Sai chu kỳ sau `49,7` ngày chạy liên tục** | Dùng phép so sánh `HAL_GetTick() >= next_tick` bị lỗi khi `uwTick` quay vòng `0xFFFFFFFF → 0` | Luôn dùng phép trừ không dấu `(uint32_t)(HAL_GetTick() - start) >= period` |

*Bảng 5.14 – Chẩn đoán 10 lỗi thường gặp khi lập trình SysTick và hướng kiểm tra trên Debugger.*

---

## 5.5 Ứng dụng định thời không chặn

Phần này là trọng tâm ứng dụng của Chương 5, giúp sinh viên chuyển từ tư duy viết các lệnh `HAL_Delay()` tuần tự sang tư duy thiết kế chương trình quản lý đồng thời nhiều tác vụ độc lập dựa trên trục thời gian SysTick mà chưa cần đến RTOS.

### 5.5.1 Blocking và Non-Blocking

Xét bài toán quen thuộc nối tiếp từ Chương 4 trên **Kit F4VE**:
- **LED1 (`PA6`)** nhấp nháy theo mốc `500 ms`.
- **LED2 (`PA7`)** nhấp nháy theo mốc `700 ms`.
- **Nút nhấn `K1` (`PE3`)** cho phép tạm dừng hoặc chạy tiếp LED2 bất cứ lúc nào.
- Chương trình phải kiểm tra nút nhấn thường xuyên để phản hồi tức thời.

So sánh hai cách tiếp cận lập trình:

```c
/* Cách 1 – Blocking (cố ý đơn giản hóa để thấy nhược điểm khóa CPU) */
while (1) {
    LED1_Toggle();
    HAL_Delay(500U);     /* CPU bị khóa cứng 500 ms */

    LED2_Toggle();
    HAL_Delay(700U);     /* CPU bị khóa cứng thêm 700 ms */

    Button_Process();    /* Nhấn K1 trong lúc Delay bị trễ tới 1 200 ms hoặc bỏ sót! */
}

/* Cách 2 – Non-Blocking (mỗi tác vụ tự kiểm tra mốc thời gian và thoát ngay nếu chưa đến hạn) */
while (1) {
    Button_Process();    /* Luôn được quét liên tục, chống dội mượt */
    LED1_Process();      /* Kiểm tra mốc 500 ms của LED1 */
    LED2_Process();      /* Kiểm tra mốc 700 ms của LED2 */
}
```

Sự khác biệt về luồng thực thi giữa hai phương pháp được trực quan hóa trên Hình 5.10 và so sánh tại Bảng 5.15:

<div align="center">

![So sánh khái niệm Cách A Blocking khóa CPU trong Delay với Cách B Non-Blocking luân phiên kiểm tra tác vụ](assets/ch05/fig_05_blocking_vs_nonblocking.png)

*Hình 5.10 – So sánh khái niệm luồng thực thi giữa phương pháp Blocking (Cách A) và Non-Blocking (Cách B) trong vòng lặp chính `while (1)`.*

</div>

> [!IMPORTANT] **Hiểu đúng bản chất Non-Blocking:**
> Non-Blocking **không** có nghĩa là CPU đứng yên không làm gì. Nó có nghĩa là **không một tác vụ nào được phép giữ khóa CPU trong một khoảng chờ dài** chỉ để đợi thời gian trôi qua; nếu chưa đến hạn, tác vụ trả quyền ngay để vòng lặp chính phục vụ các công việc khác.

| Tiêu chí | Blocking (`HAL_Delay`) | Non-Blocking (`HAL_GetTick`) |
| :--- | :--- | :--- |
| **Cấu trúc mã nguồn** | Ngắn gọn, tuyến tính | Cần biến lưu mốc thời gian (`prev_tick`) và biến trạng thái |
| **Mức chiếm giữ CPU** | Khóa kín CPU suốt khoảng chờ | Mỗi lần kiểm tra chỉ mất vài micro-giây rồi nhường CPU ngay |
| **Độ đáp ứng sự kiện** | Dễ bỏ sót nút nhấn, gói tin UART | Giữ phản hồi tức thời cho nhiều tác vụ khác chu kỳ nhau |
| **Trường hợp nên dùng** | Khởi tạo nguồn/reset phần cứng một lần lúc bật máy | Toàn bộ vòng lặp ứng dụng nhiều tác vụ (LED + phím + truyền thông) |

*Bảng 5.15 – So sánh phương pháp định thời Blocking và Non-Blocking.*

#### An toàn khi biến thời gian `uint32_t` bị tràn sau `49,7` ngày

Với nhịp `1 ms`, biến `uint32_t uwTick` tăng từ `0` đến `4 294 967 295` (`0xFFFFFFFF`, khoảng `49,71` ngày) rồi quay vòng về `0`. Nếu viết sai `if (HAL_GetTick() >= next_tick)` thì khi `next_tick` vượt quá `0xFFFFFFFF` và tràn về số nhỏ, điều kiện sẽ sai lệch nghiêm trọng. Ngược lại, khi viết theo **phép trừ không dấu Modulo 2³²**:

```c
if ((uint32_t)(HAL_GetTick() - prev_tick) >= period) {
    /* Luôn chính xác qua điểm tràn, với điều kiện period < 2^31 ms (≈ 24,8 ngày) */
}
```

Ví dụ: khi `prev_tick = 0xFFFFFFFAU` và `HAL_GetTick() = 0x00000004U`, phép trừ không dấu 32-bit cho `(uint32_t)(0x00000004U - 0xFFFFFFFAU) = 0x0000000AU = 10U` (`10 ms`), hoàn toàn chính xác.

### 5.5.2 Xây dựng ứng dụng nhiều tác vụ bằng `HAL_GetTick()`

Để minh họa cách tổ chức chuỗi sự kiện không chặn dễ đọc, dễ bảo trì và tránh lỗi quên tắt LED trước khi chuyển bước, ta viết lại bài toán **chớp tuần tự LED1 (`PA6`, sáng `500 ms`) → LED2 (`PA7`, sáng `500 ms`) → Tắt cả hai (`1 000 ms`)** trên Kit F4VE bằng **máy trạng thái `switch-case`** tường minh (kết nối với driver GPIO ở Chương 4, có thể gọi song song với tác vụ quét nút nhấn trong `while (1)`):

```c
/* Macro điều khiển LED Active-Low trên Kit F4VE (PA6 = LED1, PA7 = LED2) */
#define LED1_ON()   HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET)
#define LED1_OFF()  HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET)
#define LED2_ON()   HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET)
#define LED2_OFF()  HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET)

typedef enum {
    LED_STEP_1 = 0,   /* LED1 sáng, LED2 tắt (500 ms) */
    LED_STEP_2,       /* LED1 tắt, LED2 sáng (500 ms) */
    LED_STEP_OFF      /* Cả 2 LED cùng tắt (1 000 ms) */
} LED_Step_t;

static LED_Step_t s_led_step      = LED_STEP_1;
static uint32_t   s_led_prev_tick = 0U;

void LED_Sequence_Init(void) {
    LED1_ON();
    LED2_OFF();
    s_led_step      = LED_STEP_1;
    s_led_prev_tick = HAL_GetTick();
}

void LED_Sequence_Process(void) {
    uint32_t now = HAL_GetTick();

    switch (s_led_step) {
        case LED_STEP_1:
            if ((uint32_t)(now - s_led_prev_tick) >= 500U) {
                LED1_OFF();                 /* Tắt rõ ràng LED1 trước khi bật LED2 */
                LED2_ON();
                s_led_prev_tick = now;
                s_led_step      = LED_STEP_2;
            }
            break;

        case LED_STEP_2:
            if ((uint32_t)(now - s_led_prev_tick) >= 500U) {
                LED2_OFF();
                s_led_prev_tick = now;
                s_led_step      = LED_STEP_OFF;
            }
            break;

        case LED_STEP_OFF:
            if ((uint32_t)(now - s_led_prev_tick) >= 1000U) {
                LED1_ON();
                s_led_prev_tick = now;
                s_led_step      = LED_STEP_1;
            }
            break;

        default:
            LED_Sequence_Init();
            break;
    }
}
```

Cách viết theo `enum` và `switch-case` giúp nhìn thấy ngay điều kiện chuyển trạng thái và trạng thái chính xác của từng chân LED ở mọi thời điểm (Hình 5.11 – bên trái). Sau khi nắm vững tư duy máy trạng thái này, sinh viên có thể rút gọn thêm bằng bảng trạng thái (mảng cấu trúc) khi số bước tăng lên nhiều.

<div align="center">

![Sơ đồ máy trạng thái LED tuần tự và vòng đời Soft Timer hai chế độ One-Shot và Auto-Reload](assets/ch05/fig_05_led_fsm_softtimer.png)

*Hình 5.11 – Máy trạng thái điều khiển LED tuần tự (`LED_Step_t`, trái) và vòng đời bộ định thời mềm `Soft Timer` hỗ trợ hai chế độ `One-Shot` và `Auto-Reload` (phải).*

</div>

> [!NOTE] **Kiến thức mở rộng: Tạo trễ micro-giây bằng đọc `SysTick->VAL` và 5 giới hạn thực tế**
> Do HAL mặc định chỉ cung cấp độ phân giải `1 ms`, một số tài liệu minh họa cách đọc trực tiếp thanh ghi `SysTick->VAL` (Khối ④) để ước lượng trễ cỡ chục micro-giây mà không làm sai lệch `uwTick`:
> ```c
> void Delay_us_Ext(uint32_t us) {
>     uint32_t ticks_per_us  = SystemCoreClock / 1000000U; /* Chỉ đúng khi CLKSOURCE = HCLK */
>     uint32_t total_ticks   = us * ticks_per_us;
>     uint32_t start_tick    = SysTick->VAL;
>     uint32_t elapsed_ticks = 0U;
>
>     while (elapsed_ticks < total_ticks) {
>         uint32_t current_tick = SysTick->VAL;
>         if (current_tick > start_tick) {
>             elapsed_ticks += (SysTick->LOAD - current_tick) + start_tick + 1U;
>         } else {
>             elapsed_ticks += (start_tick - current_tick);
>         }
>         start_tick = current_tick;
>     }
> }
> ```
> **Tuy nhiên, đây chỉ là ví dụ minh họa sự thay đổi của `VAL`, không phải kỹ thuật định thời chính để ứng dụng**, vì 5 lý do: (1) không thể tùy tiện cấu hình lại SysTick đang phục vụ HAL; (2) phải tự bù tràn qua `LOAD` và phụ thuộc `CLKSOURCE` (`HCLK` hay `HCLK/8`); (3) nếu vòng đọc bị chậm có thể bỏ lỡ nhiều chu kỳ nạp lại gây tính sai thời gian; (4) bất kỳ ngắt nào xen vào đều làm kéo dài thời gian trễ; (5) sai số còn phụ thuộc mã máy và mức tối ưu trình biên dịch. Khi cần định thời hoặc tạo xung micro-giây ổn định, **luôn dùng Timer ngoại vi (`TIMx`, Chương 7)**.

### 5.5.3 Xây dựng module Soft Timer

Khi chương trình có nhiều công việc định kỳ độc lập (nhiều LED, quét phím, timeout giao tiếp), việc quản lý hàng loạt biến `prev_tick` rời rạc sẽ khiến mã nguồn khó kiểm soát. Ta đóng gói cơ chế so sánh mốc thời gian thành module **Soft Timer** (`soft_timer.h` / `soft_timer.c`) theo 3 quy tắc tổ chức:
1. **Tách rời nguồn tick qua macro `SOFT_TIMER_GET_TICK()`:** Mặc định dùng `HAL_GetTick()`; khi làm bài tập Mức 3 thuần CMSIS chỉ cần đổi 2 dòng sang `my_systick.h` và `MySysTick_GetTick()`.
2. **Kiểm tra tham số hợp lệ (`NULL` và `period == 0U`):** Nếu `period == 0U`, bộ định thời sẽ hết hạn ngay ở mỗi vòng lặp; do đó `SoftTimer_Start()` kiểm tra tham số và trả về trạng thái `1U` (hợp lệ) hoặc `0U` (lỗi).
3. **Tách rõ trường trạng thái và chế độ:** Gồm `start_tick` (mốc bắt đầu chu kỳ hiện tại), `period` (chu kỳ ms), `mode` (`One-Shot` hoặc `Auto-Reload`), `enable` (`1`: đang chạy, `0`: dừng) và `expired` (`1`: đã đến hạn).

```c
/* ==================== FILE: soft_timer.h ==================== */
#ifndef SOFT_TIMER_H
#define SOFT_TIMER_H

#include <stdint.h>
#include <stddef.h>

/* Mặc định dùng HAL. Với bài tập Mức 3 thuần CMSIS, đổi 2 dòng dưới thành:
 * #include "my_systick.h"
 * #define SOFT_TIMER_GET_TICK()  MySysTick_GetTick()
 */
#include "stm32f4xx_hal.h"
#define SOFT_TIMER_GET_TICK()     HAL_GetTick()

typedef enum {
    SOFT_TIMER_ONESHOT = 0,       /* Hết hạn 1 lần rồi tự dừng (enable = 0) */
    SOFT_TIMER_AUTORELOAD         /* Hết hạn sẽ nạp mốc mới để lặp chu kỳ kế tiếp */
} SoftTimerMode_t;

typedef struct {
    uint32_t        start_tick;   /* Mốc thời gian bắt đầu chu kỳ hiện tại (ms) */
    uint32_t        period;       /* Chu kỳ cần đợi (ms, bắt buộc > 0) */
    SoftTimerMode_t mode;         /* Chế độ One-Shot hoặc Auto-Reload */
    uint8_t         enable;       /* 1: Đang chạy, 0: Đang dừng */
    uint8_t         expired;      /* 1: Đã hết hạn, 0: Chưa hết hạn */
} SoftTimer_Type;

uint8_t SoftTimer_Start(SoftTimer_Type *timer, uint32_t period, SoftTimerMode_t mode);
void    SoftTimer_Check(SoftTimer_Type *timer);
uint8_t SoftTimer_IsExpired(SoftTimer_Type *timer);
void    SoftTimer_Restart(SoftTimer_Type *timer);
void    SoftTimer_Stop(SoftTimer_Type *timer);

#endif /* SOFT_TIMER_H */
```

```c
/* ==================== FILE: soft_timer.c ==================== */
#include "soft_timer.h"

uint8_t SoftTimer_Start(SoftTimer_Type *timer, uint32_t period, SoftTimerMode_t mode) {
    if ((timer == NULL) || (period == 0U)) {
        return 0U;   /* Từ chối con trỏ NULL hoặc chu kỳ bằng 0 */
    }
    timer->period     = period;
    timer->mode       = mode;
    timer->start_tick = SOFT_TIMER_GET_TICK();
    timer->enable     = 1U;
    timer->expired    = 0U;
    return 1U;
}

void SoftTimer_Check(SoftTimer_Type *timer) {
    if ((timer == NULL) || (timer->enable == 0U) || (timer->expired == 1U)) {
        return;
    }
    if ((uint32_t)(SOFT_TIMER_GET_TICK() - timer->start_tick) >= timer->period) {
        timer->expired = 1U;
        if (timer->mode == SOFT_TIMER_ONESHOT) {
            timer->enable = 0U;   /* Tự dừng ngay sau lần hết hạn duy nhất */
        }
    }
}

uint8_t SoftTimer_IsExpired(SoftTimer_Type *timer) {
    if (timer == NULL) {
        return 0U;
    }
    return timer->expired;
}

void SoftTimer_Restart(SoftTimer_Type *timer) {
    if ((timer == NULL) || (timer->period == 0U)) {
        return;
    }
    uint32_t now = SOFT_TIMER_GET_TICK();

    if (timer->mode == SOFT_TIMER_AUTORELOAD) {
        timer->start_tick += timer->period;   /* Cộng dồn mốc chuẩn để chống trôi chu kỳ */
        if ((uint32_t)(now - timer->start_tick) >= timer->period) {
            timer->start_tick = now;          /* Chính sách bỏ chu kỳ lỡ: đồng bộ lại theo now */
        }
        timer->enable = 1U;
    } else {
        timer->start_tick = now;              /* One-Shot: chỉ xóa cờ, muốn chạy lại gọi Start */
    }
    timer->expired = 0U;
}

void SoftTimer_Stop(SoftTimer_Type *timer) {
    if (timer == NULL) {
        return;
    }
    timer->enable  = 0U;
    timer->expired = 0U;
}
```

### 5.5.4 `One-Shot` và `Auto-Reload`

Trước khi đưa Soft Timer vào bộ điều phối tác vụ, cần phân biệt hai chế độ vận hành cơ bản của bộ định thời mềm (Hình 5.11 – bên phải và Bảng 5.16):

| Chế độ | Nguyên lý vận hành | Ví dụ ứng dụng điển hình trên Kit F4VE |
| :--- | :--- | :--- |
| **`SOFT_TIMER_ONESHOT`** | Đếm đủ `period` một lần duy nhất, dựng `expired = 1` rồi tự đặt `enable = 0` để dừng | Nhấn `WK_UP` (`PA0`) bật LED1 (`PA6`) sáng đúng `3 s` rồi tự tắt; hoặc giới hạn timeout chờ khung tin |
| **`SOFT_TIMER_AUTORELOAD`** | Sau mỗi lần hết hạn, gọi `SoftTimer_Restart()` để nạp mốc mới và lặp lại chu kỳ kế tiếp | Đảo trạng thái LED2 (`PA7`) đều đặn mỗi `500 ms`; quét chống dội nút `K1` (`PE3`) mỗi `20 ms` |

*Bảng 5.16 – Phân biệt chế độ `One-Shot` và `Auto-Reload` trong module Soft Timer.*

#### Cơ chế chống trôi chu kỳ và chính sách khi trễ nhiều chu kỳ

Trong `SoftTimer_Restart()` ở chế độ `Auto-Reload`, lệnh `timer->start_tick += timer->period;` cộng dồn theo mốc lý tưởng để tránh trễ phát hiện của vòng `while (1)` tích lũy dần làm trôi chu kỳ trung bình. Tuy nhiên, nếu một sự cố nào đó khiến chương trình xử lý quá chậm vượt quá nhiều chu kỳ `period`, hệ thống phải chọn rõ một trong hai chính sách:
1. **Chạy bù từng chu kỳ bị bỏ lỡ:** Giữ nguyên `start_tick += period`, khiến tác vụ bị gọi dồn dập nhiều lần liên tiếp.
2. **Bỏ qua các chu kỳ đã trễ và đồng bộ lại theo `now`:** Kiểm tra `if ((uint32_t)(now - timer->start_tick) >= timer->period) { timer->start_tick = now; }`.

Với các ứng dụng cơ bản (điều khiển LED, quét phím, gửi trạng thái), **chính sách thứ hai** (đã cài đặt trong `soft_timer.c`) đơn giản, an toàn và tránh hiện tượng tác vụ chạy bù dồn bất thường.

Ví dụ kết hợp cả hai chế độ `One-Shot` và `Auto-Reload` trên Kit F4VE:

```c
static SoftTimer_Type s_led1_oneshot;     /* Tắt LED1 sau 3 000 ms kể từ lúc nhấn WK_UP */
static SoftTimer_Type s_led2_periodic;    /* Đảo LED2 định kỳ mỗi 500 ms */

void App_SoftTimer_DemoInit(void) {
    LED1_OFF();
    LED2_OFF();
    SoftTimer_Start(&s_led2_periodic, 500U, SOFT_TIMER_AUTORELOAD);
}

void App_SoftTimer_DemoLoop(void) {
    /* Nhấn WK_UP (PA0, Active-High): bật LED1 và kích hoạt bộ đếm One-Shot 3 giây */
    if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
        LED1_ON();
        SoftTimer_Start(&s_led1_oneshot, 3000U, SOFT_TIMER_ONESHOT);
    }

    SoftTimer_Check(&s_led1_oneshot);
    if (SoftTimer_IsExpired(&s_led1_oneshot)) {
        LED1_OFF();
        s_led1_oneshot.expired = 0U;      /* Đã xử lý xong sự kiện One-Shot */
    }

    SoftTimer_Check(&s_led2_periodic);
    if (SoftTimer_IsExpired(&s_led2_periodic)) {
        SoftTimer_Restart(&s_led2_periodic);
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7); /* Đảo PA7 mỗi 500 ms -> chu kỳ chớp 1 s */
    }
}
```

### 5.5.5 Cooperative Scheduler *(Nội dung mở rộng – Tầng 3)*

Phần này thuộc **Tầng 3 (Mở rộng)** nhằm giới thiệu cách kết hợp mảng `SoftTimer_Type` với **con trỏ hàm (`void (*Task_Handler)(void)`)** để quản lý gọn nhiều tác vụ định kỳ trong một vòng lặp chính duy nhất (Hình 5.12). Sinh viên cần hoàn thành vững chắc Mục 5.1 – 5.5.4 trước khi mở rộng sang phần này.

<div align="center">

![Kiến trúc Bộ điều phối tác vụ hợp tác Cooperative Scheduler chạy tuần tự trên một Stack duy nhất](assets/ch05/fig_05_cooperative_scheduler.png)

*Hình 5.12 – Mô hình Bộ điều phối tác vụ hợp tác (**Cooperative Scheduler**) duyệt mảng `SoftTimer_Type` và gọi các `Task_Handler()` tuần tự trên một Stack duy nhất.*

</div>

```c
#include <stddef.h>
#include "soft_timer.h"

typedef struct {
    SoftTimer_Type timer;                 /* Bộ định thời mềm gắn với từng tác vụ */
    void (*Task_Handler)(void);           /* Con trỏ hàm tới hàm xử lý tác vụ */
} Task_Multi_Type;

/* Lưu ý chu kỳ LED: đảo trạng thái mỗi 500 ms tạo chu kỳ sáng-tắt hoàn chỉnh là 1 000 ms (1 s) */
static void Task_BlinkLED1(void)  { HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); }
/* Đảo trạng thái mỗi 700 ms tạo chu kỳ sáng-tắt hoàn chỉnh là 1 400 ms (1,4 s) */
static void Task_BlinkLED2(void)  { HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_7); }
static void Task_ScanButton(void) { /* Quét và chống dội nút K1 (PE3) mỗi 20 ms */ }

#define TOTAL_TASKS 3U
static Task_Multi_Type s_tasks[TOTAL_TASKS];

void Task_System_Init(void) {
    SoftTimer_Start(&s_tasks[0].timer, 500U, SOFT_TIMER_AUTORELOAD);
    s_tasks[0].Task_Handler = Task_BlinkLED1;

    SoftTimer_Start(&s_tasks[1].timer, 700U, SOFT_TIMER_AUTORELOAD);
    s_tasks[1].Task_Handler = Task_BlinkLED2;

    SoftTimer_Start(&s_tasks[2].timer, 20U,  SOFT_TIMER_AUTORELOAD);
    s_tasks[2].Task_Handler = Task_ScanButton;
}

void Task_Scheduler_Run(void) {
    for (size_t i = 0U; i < TOTAL_TASKS; i++) {
        SoftTimer_Check(&s_tasks[i].timer);
        if (SoftTimer_IsExpired(&s_tasks[i].timer)) {
            SoftTimer_Restart(&s_tasks[i].timer);
            if (s_tasks[i].Task_Handler != NULL) {
                s_tasks[i].Task_Handler();
            }
        }
    }
}
```

> [!IMPORTANT] **Phân biệt chu kỳ đảo trạng thái và chu kỳ chớp hoàn chỉnh của LED:**
> Hàm `HAL_GPIO_TogglePin()` chỉ **đảo trạng thái chân** mỗi lần được gọi (`Sáng → Tắt` hoặc `Tắt → Sáng`). Do đó, nếu `Task_BlinkLED1()` được gọi mỗi `500 ms`, LED1 sáng `500 ms` rồi tắt `500 ms` — **chu kỳ sáng–tắt hoàn chỉnh là `1 000 ms` (`1 s`)**, không phải `500 ms`.

> [!WARNING] **Sáu đặc trưng phân biệt Cooperative Scheduler với RTOS và bốn tình huống biên:**
> - **Bản chất Cooperative Scheduler (không phải RTOS):** (1) Không có chuyển ngữ cảnh bằng phần cứng; (2) mọi tác vụ chạy tuần tự trong `while (1)` trên **một Stack duy nhất**; (3) tác vụ tự trả quyền CPU khi hàm kết thúc; (4) một tác vụ chạy quá lâu sẽ làm trễ toàn bộ các tác vụ đứng sau; (5) **không được đặt `HAL_Delay()` dài** bên trong `Task_Handler()`; (6) **không dùng vòng lặp chờ vô hạn** trong bất kỳ tác vụ nào.
> - **Bốn tình huống biên cần kiểm soát:** (a) *Hai tác vụ hết hạn cùng một mốc tick* sẽ chạy tuần tự theo chỉ số `i = 0, 1, 2...`; (b) *một tác vụ chiếm thời gian dài* kéo lệch thời điểm chạy của các tác vụ sau; (c) *trễ vượt nhiều chu kỳ* được xử lý bằng chính sách đồng bộ `start_tick = now` trong `SoftTimer_Restart()`; (d) *tràn `uint32_t` sau `49,7` ngày* được đảm bảo nhờ phép trừ không dấu với `period < 2³¹ ms`.

---

### 5.5.4 So sánh tác vụ chặn và không chặn trong cùng một bài toán

`HAL_Delay()` phù hợp cho ví dụ tuần tự đơn giản và khởi tạo, nhưng làm CPU chờ theo tick hệ thống. Trong thời gian chờ, ngắt vẫn có thể được phục vụ nếu cấu hình ưu tiên cho phép; tuy nhiên vòng lặp `main()` không xử lý được các tác vụ khác. Cách không chặn dùng `HAL_GetTick()` hoặc bộ đếm thời gian tương đương để kiểm tra thời điểm đến hạn.

```c
static uint32_t last_tick = 0U;

void App_Task(void)
{
    uint32_t now = HAL_GetTick();
    if ((uint32_t)(now - last_tick) >= 500U) {
        last_tick = now;
        LED_Toggle();
    }
    /* Các tác vụ khác vẫn được thực hiện trong mỗi vòng lặp. */
}
```

Phép trừ số nguyên không dấu giúp xử lý trường hợp tick tràn theo modulo của kiểu dữ liệu, miễn khoảng thời gian cần so sánh nhỏ hơn chu kỳ tràn và chương trình gọi kiểm tra đủ thường xuyên. Không đặt `HAL_Delay()` trong ISR. Nếu thay đổi nguồn clock hoặc SysTick time base, phải bảo đảm HAL tick vẫn chạy đúng.


## 5.6 Tổng kết, câu hỏi và bài tập

### 5.6.1 Kiến thức cốt lõi và định hướng chuyển tiếp

Chương 5 không chỉ trình bày cách tạo trễ, mà trang bị phương pháp **xây dựng và quản lý trục thời gian** cho toàn bộ chương trình nhúng:
1. **Phần cứng và thanh ghi (Tầng 1):** SysTick là bộ đếm lùi 24-bit trong lõi Cortex-M4 (khác với Timer ngoại vi `TIMx`), gồm 4 thanh ghi tại SCS (`0xE000 E010` – `0xE000 E01C`). Công thức `LOAD = T · F_SysTick - 1` chỉ hợp lệ khi `1 ≤ N ≤ 2²⁴`. Cần phân biệt 3 sự kiện: dựng `COUNTFLAG`, phát yêu cầu ngoại lệ và CPU thực thi `SysTick_Handler()`, đồng thời lưu ý hiệu ứng đọc `CTRL` xóa `COUNTFLAG` khi Debug.
2. **CMSIS, HAL Time-Base và Debugger (Tầng 1–2):** Nắm vững cả Polling (Busy-Wait, độc quyền SysTick) lẫn Interrupt (`SysTick_Config()`, `my_systick.h/.c` có kiểm tra giới hạn 24-bit), đối chiếu trực tiếp sang HAL (`HAL_InitTick`, `HAL_IncTick`, `HAL_GetTick`, `HAL_Delay`), tránh Deadlock ưu tiên ngắt và kiểm chứng đầy đủ bằng Debugger.
3. **Tư duy Non-Blocking và Soft Timer (Tầng 2–3):** Dùng mốc thời gian với phép trừ không dấu `(uint32_t)(now - start) >= period`, máy trạng thái `switch-case`, module Soft Timer (`One-Shot` và `Auto-Reload`) và hiểu giới hạn của Cooperative Scheduler.

> [!NOTE] **Tiêu chí hoàn thành Chương 5 và mạch chuyển tiếp sang Chương 6 – Chương 7:**
> - **Tiêu chí đạt chuẩn:** Sinh viên tự cấu hình được SysTick, tính đúng chu kỳ có kiểm tra giới hạn 24-bit, giải thích được hoạt động các thanh ghi, kiểm chứng được bằng Debugger và viết được chương trình điều khiển ít nhất **hai tác vụ độc lập không dùng `HAL_Delay()` trong `while (1)`**.
> - **Mạch kiến thức tiếp theo:** Chương 3 (*C và Bare-Metal*) → Chương 4 (*GPIO*) → Chương 5 (*SysTick và trục thời gian*) → **Chương 6 (*NVIC và EXTI*: quản lý nhiều nguồn ngắt, thứ tự ưu tiên và xử lý sự kiện ngoại vi)** → **Chương 7 (*Timer ngoại vi*: định thời chính xác µs/s, đếm sự kiện, PWM, Input Capture, Output Compare)**.

### 5.6.2 Câu hỏi lý thuyết và tính toán

#### Nhóm A – Bài tập kiến thức và tính toán cơ sở (`BT5.1–BT5.5`)

| Mã bài | Yêu cầu | Năng lực đánh giá |
| :-: | :--- | :--- |
| **BT5.1** | Xác định địa chỉ vật lý, offset và tên gọi tương ứng (CMSIS / PM0214 / DUI 0553A) của bốn thanh ghi SysTick. | Hiểu Memory Map vùng SCS |
| **BT5.2** | Trình bày chức năng và quyền truy cập (R/W, chỉ đọc, tự xóa khi đọc) của 4 bit chức năng trong `SysTick->CTRL`. | Hiểu cấu trúc thanh ghi |
| **BT5.3** | Tính giá trị `LOAD` (hệ thập phân và thập lục phân) cho: (a) `1 ms` tại `168 MHz`; (b) `10 ms` tại `HCLK/8 = 21 MHz`; (c) `100 ms` tại `16 MHz`; (d) kiểm tra khả năng tạo trực tiếp `1 s` tại `168 MHz` và `21 MHz`. | Vận dụng công thức & kiểm tra điều kiện `1 ≤ N ≤ 2²⁴` |
| **BT5.4** | Xác định chu kỳ tối đa của SysTick với `HCLK = 168 MHz` (`CLKSOURCE = 1` và `CLKSOURCE = 0`) và giải thích vì sao cần đếm mềm để tạo khoảng `1 s`. | Hiểu giới hạn 24-bit |
| **BT5.5** | Phân tích ưu/nhược điểm của Polling và Interrupt trong bài toán đảo LED1 `500 ms` kết hợp đọc nút `K1` (`PE3`). | Hiểu phương pháp lập trình |

*Bảng 5.17 – Nhóm bài tập kiến thức và tính toán nền tảng (`BT5.1–BT5.5`).*

#### Câu hỏi vấn đáp kiểm tra độ hiểu sâu

1. **Câu 1 (Ba sự kiện cuối chu kỳ):** Phân biệt thời điểm dựng cờ `COUNTFLAG`, thời điểm phát sinh yêu cầu ngoại lệ SysTick và thời điểm CPU bắt đầu thực thi `SysTick_Handler()`. Vì sao không nên vẽ `SysTick_Handler()` trùng khít với sườn `1 → 0` của `VAL`?
2. **Câu 2 (Hiệu ứng phụ của `COUNTFLAG`):** Cờ `COUNTFLAG` tự xóa trong những trường hợp nào? Vì sao khi mở cửa sổ *System Viewer / SFRs* lúc chạy từng bước ở chế độ Polling, ta có thể không quan sát thấy `COUNTFLAG = 1`?
3. **Câu 3 (Khởi tạo HAL):** Trong cấu hình CubeMX phổ biến có `HAL_Init()` chạy trước `SystemClock_Config()`, vì sao đặt breakpoint tại `HAL_InitTick()` lại thấy hàm chạy 2 lần với hai giá trị `SysTick->LOAD` khác nhau (`15 999` và `167 999`)?
4. **Câu 4 (Chẩn đoán Deadlock):** Giả sử `EXTI3` có ưu tiên `5`, còn SysTick có ưu tiên mặc định `15` (cấu hình 4 bit ưu tiên). Giải thích vì sao gọi `HAL_Delay(100)` trong `EXTI3_IRQHandler()` làm treo hệ thống, và nêu cách thiết kế ISR đúng.
5. **Câu 5 (Tràn `uint32_t`):** Biến `uwTick` kiểu `uint32_t` tràn sau bao lâu (nhịp `1 ms`)? Tính giá trị biểu thức `(uint32_t)(0x00000004U - 0xFFFFFFFAU)` và nêu điều kiện của `period` để phép so sánh không dấu luôn đúng.
6. **Câu 6 (Tách chu kỳ LED và chế độ Soft Timer):** Nếu `HAL_GPIO_TogglePin()` được gọi mỗi `500 ms` thì chu kỳ sáng–tắt hoàn chỉnh của LED là bao nhiêu? Phân biệt chế độ `One-Shot` và `Auto-Reload` của `SoftTimer_Type`.

> [!TIP] **Gợi ý đối chiếu nhanh (tự kiểm tra trước khi vấn đáp):**
> 1. `COUNTFLAG` dựng và yêu cầu ngoại lệ phát sinh ngay tại phần cứng ở sườn `1 → 0`; còn thời điểm CPU vào `SysTick_Handler()` trễ một khoảng `Δt` tùy lệnh đang chạy, trạng thái cấm ngắt và các ISR ưu tiên cao hơn đang thực thi.
> 2. `COUNTFLAG` tự xóa khi đọc `SysTick->CTRL` hoặc ghi bất kỳ giá trị nào vào `SysTick->VAL`. Cửa sổ SFRs đọc `CTRL` qua cổng Debug nên có thể vô tình xóa mất cờ trước khi mã nguồn kiểm tra.
> 3. Lần 1 trong `HAL_Init()`, chip đang chạy `HSI = 16 MHz` (`LOAD = 15 999`); lần 2 trong `HAL_RCC_ClockConfig()` sau khi PLL lên `168 MHz`, HAL cập nhật `SystemCoreClock` và gọi lại `HAL_InitTick()` (`LOAD = 167 999`).
> 4. Số nhỏ là ưu tiên cao hơn nên SysTick (`15`) không thể chen ngang `EXTI3` (`5`) để tăng `uwTick`, làm vòng chờ trong `HAL_Delay()` chạy vô hạn. Cách đúng: chỉ đặt cờ `volatile` trong ISR và xử lý trễ ở `main()`.
> 5. Tràn sau `2³² ms ≈ 49,71` ngày. `0x00000004U - 0xFFFFFFFAU = 10U` (`10 ms`). Điều kiện: `period < 2³¹ ms` (≈ `24,8` ngày).
> 6. Chu kỳ sáng–tắt hoàn chỉnh là `1 000 ms` (`1 s`). `One-Shot` chạy 1 lần rồi tự đặt `enable = 0`; `Auto-Reload` nạp mốc chu kỳ kế tiếp để lặp liên tục.

### 5.6.3 Bài tập Debugger (`Q5.1–Q5.9`)

Sinh viên hoàn thành 4 bài khảo sát cơ bản **`Q5.1–Q5.4`** (Bảng 5.7, Mục 5.2.4) cùng 5 bài khảo sát mở rộng **`Q5.5–Q5.9`** tại Bảng 5.18. **Yêu cầu nộp bài:** Nộp đầy đủ **bảng ghi giá trị đo/quan sát kèm lời giải thích kỹ thuật**, không chỉ nộp ảnh chụp màn hình rời rạc.

| Bài | Đối tượng khảo sát | Thao tác thực hiện trên Keil MDK / STM32CubeIDE | Yêu cầu ghi nhận & Giải thích |
| :-: | :--- | :--- | :--- |
| **Q5.5** | `g_msTick` (CMSIS) | Theo dõi `g_msTick` tại hai vị trí: trong `SysTick_Handler()` và trong `main()` qua *Watch / Live Expressions*. | Ghi giá trị ở 5 lần dừng liên tiếp; chứng minh dữ liệu được truyền từ ngữ cảnh ngắt ra `main()`. |
| **Q5.6** | Ảnh hưởng của Breakpoint | Đặt breakpoint trong `SysTick_Handler()`, đo thời gian thực (bằng đồng hồ ngoài) giữa 5 lần nhấn *Run (F5)* so với mốc `g_msTick`. | Giải thích vì sao dừng CPU bằng breakpoint làm sai lệch thời gian thực tế so với thời gian phần cứng đếm khi chạy tự do. |
| **Q5.7** | Thay đổi `LOAD` | Đổi `LOAD` của `my_systick` lần lượt tương ứng `1 ms`, `2 ms` và `5 ms`; đo chu kỳ đảo LED1 (`PA6`). | Lập bảng so sánh giá trị `LOAD` lý thuyết và chu kỳ LED đo thực tế (chú ý phân biệt thời gian đảo và chu kỳ sáng–tắt). |
| **Q5.8** | `uwTick` và thay đổi clock (HAL) | Đặt breakpoint sau `HAL_Init()`, sau `SystemClock_Config()` và trong `while (1)`; ghi bảng 3 thời điểm theo mẫu Bảng 5.11. | So sánh `SystemCoreClock`, `LOAD` và tốc độ tăng `uwTick`; chứng minh sự thay đổi `LOAD` khi PLL được kích hoạt. |
| **Q5.9** | Đối chiếu CMSIS ↔ HAL | Chạy lần lượt bài `my_systick` (CMSIS) và bài HAL Time-Base ở cùng `168 MHz`; ghi giá trị `CTRL`, `LOAD`, `VAL`, `SHPR[11]`. | Lập bảng đối chiếu 2 cột và giải thích vì sao cấu hình thanh ghi phần cứng cuối cùng giữa hai cách lập trình là tương đồng. |

*Bảng 5.18 – Năm bài tập khảo sát Debugger mở rộng (`Q5.5–Q5.9`), tiếp nối `Q5.1–Q5.4` ở Bảng 5.7.*

### 5.6.4 Bài tập lập trình phân tầng

Các bài tập ứng dụng trên **Kit F4VE** (`LED1 = PA6`, `LED2 = PA7` Active-Low; `K1 = PE3` Active-Low; `WK_UP = PA0` Active-High) được phân làm 4 mức tương ứng với 3 tầng kiến thức:

1. **Mức 1 – Cơ bản *(Tầng 1: Tạo nhịp thời gian và điều khiển LED mức CMSIS)*:**
   - Viết hai phiên bản điều khiển LED1 (`PA6`) và LED2 (`PA7`): (a) dùng `Delay_ms_Polling()` theo cơ chế Polling; (b) dùng ngắt SysTick `1 ms` với thư viện `my_systick.h/.c` (có kiểm tra giới hạn 24-bit trong `MySysTick_Init()`).
   - Kiểm chứng giá trị `CTRL`, `LOAD`, `VAL`, `g_msTick` trên Debugger theo `Q5.1–Q5.5`.

2. **Mức 2 – Vận dụng *(Tầng 2: Điều khiển nhiều tác vụ không chặn bằng `HAL_GetTick()`)*:**
   - Cấu hình hệ thống `168 MHz` bằng STM32CubeMX + HAL, **không sử dụng `HAL_Delay()` trong `while (1)`**.
   - Điều khiển đồng thời: LED1 (`PA6`) đảo trạng thái mỗi `300 ms` (chu kỳ sáng–tắt `600 ms`), LED2 (`PA7`) đảo trạng thái mỗi `700 ms` (chu kỳ sáng–tắt `1 400 ms`), nút `K1` (`PE3`, chống dội `20 ms`) tạm dừng hoặc chạy tiếp LED2.
   - *Tiêu chí kiểm chứng:* Nhấn `K1` phản hồi tức thời bất kể thời điểm sáng/tắt của hai LED; hoàn thành `Q5.8–Q5.9` trên Debugger.

3. **Mức 3 – Nâng cao *(Tầng 3: Xây dựng và kiểm chứng module Soft Timer)*:**
   - Tự hoàn thiện cặp tệp `soft_timer.h` / `soft_timer.c` hỗ trợ đủ `SOFT_TIMER_ONESHOT` và `SOFT_TIMER_AUTORELOAD`, có kiểm tra `NULL` và `period == 0U`, cấu hình `SOFT_TIMER_GET_TICK()` dùng `MySysTick_GetTick()` (không gọi `HAL_GetTick()` hay `HAL_Delay()`).
   - Viết bài kiểm tra mô phỏng tình huống tràn biến 32-bit (khởi tạo giá trị thử nghiệm gần `0xFFFFFFF0U`) và ứng dụng trên Kit F4VE: nhấn `WK_UP` (`PA0`) bật LED1 sáng đúng `3 s` rồi tự tắt (`One-Shot`), trong khi LED2 đảo trạng thái liên tục mỗi `500 ms` (`Auto-Reload`).

4. **Thử thách mở rộng *(Tầng 3: Cooperative Scheduler)*:**
   - Xây dựng `Cooperative Scheduler` quản lý mảng tác vụ bằng con trỏ hàm (`size_t`, có kiểm tra `Task_Handler != NULL`) chạy song song 4 tác vụ không chặn: quét chống dội nút `K1` (`20 ms`), điều khiển LED1 (`500 ms`), điều khiển LED2 (`700 ms`) và một tác vụ gửi chuỗi trạng thái đơn giản qua UART ở mức không chặn mỗi `1 000 ms` (không tích hợp ADC hay DMA ở chương này).
   - *Tiêu chí kiểm chứng:* Chứng minh hệ thống hoạt động ổn định, không có `HAL_Delay()` trong mọi `Task_Handler()` và phân tích độ trễ khi hai tác vụ cùng đến hạn.

### 5.6.5 Tài liệu tham khảo

1. STMicroelectronics, *PM0214 Programming Manual: STM32 Cortex-M4 MCUs and MPUs programming manual*, Section 4.5 (SysTick timer, STK).
2. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 7 (RCC for STM32F405xx/07xx – Figure 21: Clock tree, trang 218).
3. ARM Limited, *Cortex-M4 Devices Generic User Guide (ARM DUI 0553A)*, Section 4.4 (System timer, SysTick).
4. STMicroelectronics, *STM32CubeF4 MCU Package (v1.27.x / v1.28.x)* — `Drivers/STM32F4xx_HAL_Driver` (`stm32f4xx_hal.c`, `stm32f4xx_hal.h`, `stm32f4xx_hal_cortex.h`) và `Drivers/CMSIS/Include/core_cm4.h`.
5. Sơ đồ nguyên lý phần cứng Kit STM32F407VET6 (F4VE): LED1 (`D1 – PA6`), LED2 (`D3 – PA7`) Active-Low; nút `WK_UP` (`PA0`) Active-High; nút `K0` (`PE4`), `K1` (`PE3`) Active-Low.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[Lab 05A: Delay chính xác dùng SysTick Bare-metal và HAL](../Thuc_Hanh/Lab_05A_Delay_Chinh_Xac_Dung_SysTick_Bare_Metal_Va_HAL.md)** để so sánh cấu hình thanh ghi CMSIS với HAL và đo chu kỳ trên Logic Analyzer.
> - Xem **[Lab 05B: Non-blocking Soft Timer và Đa nhiệm](../Thuc_Hanh/Lab_05B_Non_Blocking_Soft_Timer_Va_Da_Nhiem.md)** để thực hành xây dựng bộ định thời mềm không chặn và điều phối nhiều tác vụ song song trên Kit F4VE.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI →](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_05 #systick #cmsis #hal_tick #non_blocking #soft_timer #debugger


---

<!-- Nguồn: Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 5: Bộ định thời System Tick Timer (SysTick)](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter) →](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md)

---

# Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI


> [!NOTE]
> **Tóm tắt nội dung chương:**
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

## 6.1 Kiến trúc hệ thống ngắt NVIC và khối ngắt ngoài EXTI

### 6.1.1 Khái niệm Polling, Interrupt, Exception và ISR

Xét một tình huống thực tế trên **Kit F4VE**: chương trình chính đang điều khiển LED trong vòng lặp `while (1)`, đồng thời cần phát hiện khi người dùng nhấn nút **`K1` (`PE3`)**:
- Với **thăm dò (Polling)**, CPU chủ động đọc trạng thái chân `PE3` trong vòng lặp chính. Phương pháp này có thể bỏ lỡ sự kiện ngắn nếu thời điểm kiểm tra không trùng với lúc tín hiệu tồn tại — mức độ bỏ lỡ phụ thuộc vào chu kỳ kiểm tra, thời gian xử lý các công việc khác và việc ngoại vi có chốt trạng thái hay không (không nên khẳng định tuyệt đối rằng Polling luôn bỏ lỡ mọi xung ngắn).
- Với **ngắt (Interrupt)**, phần cứng chuyên dụng phát hiện cạnh tín hiệu và phát sinh yêu cầu ngắt. Nếu yêu cầu được chấp nhận, CPU tạm dừng luồng chính để chạy **hàm phục vụ ngắt (ISR – Interrupt Service Routine)** rồi quay lại tiếp tục đúng câu lệnh đã bị gián đoạn (Hình 6.1 và Hình 6.2).

<div align="center">

![Luồng chuyển hướng thực thi từ chương trình chính sang hàm phục vụ ngắt ISR](assets/ch06/fig_06_1_interrupt_flow.png)

*Hình 6.1 – Luồng chuyển hướng thực thi từ chương trình chính sang hàm phục vụ ngắt (ISR) và quay trở lại (Minh họa giáo trình STM32F4).*

</div>

<div align="center">

![So sánh phương pháp thăm dò Polling và phương pháp sử dụng ngắt Interrupt](assets/ch06/fig_06_2_polling_vs_interrupt.png)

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
| **External Interrupt** | `USART1_IRQHandler` | Exception #53 (`IRQn = 37`) | Ngắt từ khối truyền thông USART1 (Chương 11) |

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
| `44, 53` | `28, 37` | `0x00B0, 0x00D4` | `TIM2_IRQHandler`, `USART1_IRQHandler` | Timer ngoại vi (Chương 7) và UART (Chương 11) |
| `47, 51` | `31, 35` | `0x00BC, 0x00CC` | `I2C1_EV_IRQHandler`, `SPI1_IRQHandler` | Ví dụ bus truyền thông *(học ở học phần ghép nối)* |

*Bảng 6.3 – Các mục tiêu biểu trong Bảng Vector của STM32F407 (Phỏng theo RM0090 Rev 21, Chapter 12, Table 62).*

#### Cơ chế chuyển chế độ CPU, Hardware Stacking và Unstacking

Khi một yêu cầu ngắt được chấp nhận, lõi Cortex-M4 tự động chuyển từ **Thread Mode** (chạy `main()`) sang **Handler Mode** (chạy ISR) và thực hiện **Hardware Stacking** lưu 8 thanh ghi cơ bản vào Stack trước khi nhảy tới địa chỉ đọc từ Vector Table (Hình 6.3).

<div align="center">

![Quá trình chuyển chế độ CPU Exception Entry Return và cấu trúc Exception Stack Frame 8 từ 32-bit](assets/ch06/fig_06_exception_stack_frame.png)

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

![Sơ đồ phân rã 5 khối chức năng của bộ quản lý ngắt NVIC trên Cortex-M4](assets/ch06/fig_06_nvic_5blocks.png)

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

![Phân biệt cờ EXTI PR với NVIC ISPR và NVIC IABR qua hai khối phần cứng và bốn thời điểm thực thi](assets/ch06/fig_06_pending_exti_vs_nvic.png)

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

![Cơ chế lồng ngắt Nested Interrupt giữa các mức ưu tiên trong NVIC](assets/ch06/fig_06_4_nested_interrupt.png)

*Hình 6.6 – Cơ chế lồng ngắt (Nested Interrupt) khi có hai nguồn ngắt khác mức Preemption Priority (Minh họa giáo trình STM32F4).*

</div>

<div align="center">

![Cấu trúc byte ưu tiên NVIC IP dùng 4 bit cao và phân nhóm PRIGROUP](assets/ch06/fig_06_5_nvic_ip_prigroup.png)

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

![Sơ đồ khối phần cứng bộ điều khiển ngắt và sự kiện ngoài EXTI phỏng theo RM0090 Rev 21 Figure 41](assets/ch06/fig_06_6_exti_block_diagram.png)

*Hình 6.8 – Sơ đồ khối phần cứng bộ điều khiển ngắt và sự kiện ngoài EXTI (Phỏng theo RM0090 Rev 21, Chapter 12, Figure 41 – "External interrupt/event controller block diagram").*

</div>

<div align="center">

![Sơ đồ phân rã 6 khối EXTI và đường đi một ngắt từ chân PE3 qua EXTI3 tới NVIC và LED PA6](assets/ch06/fig_06_exti_6blocks.png)

*Hình 6.9 – Sơ đồ phân rã 6 khối **①–⑥** và đường đi trọn vẹn của một yêu cầu ngắt trên Kit F4VE (`PE3 → SYSCFG → EXTI3 → NVIC → PA6`) (Phỏng theo RM0090 Rev 21, Figure 41 & 42).*

</div>

#### Khối ① – Bộ ghép kênh SYSCFG (`SYSCFG->EXTICR[0..3]`)

Mỗi đường `EXTI0` đến `EXTI15` tương ứng với **số thứ tự chân GPIO** (không gắn cố định một cổng nào). Bộ ghép kênh trong `SYSCFG` quyết định cổng nào (`PA`..`PI`) được nối vào đường `EXTIx` tương ứng (Hình 6.10). Do đó, **một đường `EXTIx` chỉ chọn được duy nhất một chân `Px` từ một cổng tại một thời điểm** — ví dụ không thể dùng đồng thời `PA3` và `PE3` làm hai ngắt độc lập trên `EXTI3`.

<div align="center">

![Bản đồ bit thanh ghi ghép kênh SYSCFG_EXTICR1 ánh xạ cổng GPIO vào EXTI0 đến EXTI3](assets/ch06/fig_06_8_syscfg_exticr1.png)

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

![Bản đồ bit thanh ghi cờ chờ ngắt EXTI PR cơ chế Write-1-to-Clear rc_w1](assets/ch06/fig_06_9_exti_pr.png)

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

![Quy trình chuẩn 8 bước cấu hình ngắt ngoài từ GPIO, SYSCFG, EXTI tới NVIC](assets/ch06/fig_06_exti_init_8steps.png)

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

![Cấu hình chân PE3 chế độ GPIO_EXTI3 bắt sườn xuống và trở kéo lên trên STM32CubeMX](assets/ch06/cubemx_exti3_pin.png)

*Hình 6.13 – Cấu hình chân `PE3` (`GPIO_EXTI3`, Falling Edge, Pull-up) trên STM32CubeMX (Nguồn: Chụp giao diện STM32CubeMX v6.x).*

</div>

<div align="center">

![Kích hoạt kênh ngắt EXTI line3 interrupt và đặt mức ưu tiên trong bảng NVIC trên STM32CubeMX](assets/ch06/cubemx_exti3_nvic.png)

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

![Luồng ánh xạ 3 lớp HAL EXTI và NVIC trên STM32F407](assets/ch06/fig_06_hal_exti_callback_flow.png)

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

![Minh họa dòng thời gian xảy ra Deadlock khi gọi HAL_Delay bên trong EXTI3_IRQHandler](assets/ch06/fig_06_13_deadlock_timeline.png)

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

![So sánh xử lý trực tiếp trong ISR với kiến trúc ISR Event main và sơ đồ ứng dụng bộ đếm sự kiện 3 nút nhấn trên Kit F4VE](assets/ch06/fig_06_isr_event_architecture.png)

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

### 6.5.4 Luồng xử lý sự kiện và lựa chọn cấu trúc dữ liệu

Luồng xử lý điển hình của một nút nhấn dùng EXTI là: **GPIO input → SYSCFG chọn port → EXTI phát hiện cạnh → NVIC phân xử ưu tiên → CPU vào ISR → ISR xác nhận/xóa pending và ghi nhận sự kiện → `main()` xử lý nghiệp vụ**.

| Cách ghi nhận | Ý nghĩa | Giới hạn cần nói rõ |
|---|---|---|
| Event Flag (cờ 0/1) | Có ít nhất một sự kiện đang chờ | Nhiều lần kích hoạt có thể gộp thành một |
| Event Counter | Đếm số sự kiện đã ghi nhận | Có thể tràn; cần chọn độ rộng và bảo vệ truy cập |
| Event Queue | Lưu từng sự kiện kèm dữ liệu/thời điểm | Cần xử lý đầy hàng đợi và đồng bộ producer/consumer |

Với nút nhấn cơ khí, một lần nhấn có thể tạo nhiều cạnh do dội tiếp điểm. Bộ lọc số Timer thường loại gai nhiễu ngắn ở thang micro-giây, không thay thế thuật toán debounce nút nhấn có thời gian ổn định ở thang mili-giây. Bài thực hành chính nên dùng xác nhận trạng thái ổn định theo thời gian; kỹ thuật khóa đầu vào (*lockout*) có thể giới thiệu như lựa chọn đơn giản nhưng có đặc tính khác.

Không gọi `HAL_Delay()` trong ISR. Nếu ISR có ưu tiên cao hơn hoặc bằng SysTick, hàm chờ dựa trên HAL tick có thể không kết thúc vì tick không được phục vụ trong lúc ISR đang chạy.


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
> - Xem **[Lab 06A: Ngắt ngoài EXTI và NVIC (Bare-metal và HAL)](../Thuc_Hanh/Lab_06A_Ngat_Ngoai_EXTI_Va_NVIC_Bare_Metal_Va_HAL.md)** để thực hành cấu hình `GPIO → SYSCFG → EXTI → NVIC`, khảo sát `Q6.1–Q6.5` và xây dựng hệ thống xử lý sự kiện nút nhấn trên Kit F4VE.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 5: Bộ định thời System Tick Timer (SysTick)](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter) →](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_06 #nvic #exti #syscfg #event_driven #cmsis #hal_driver #debugger


---

<!-- Nguồn: Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 8: Output Compare và Điều chế độ rộng xung (PWM) →](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md)

---

# Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)


> [!NOTE]
> **Tóm tắt nội dung chương:**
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

![Bản đồ tổng thể hệ thống Timer đa năng chia 4 vùng A, B, C, D](assets/ch07/fig_07_0_timer_roadmap.png)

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

![Sơ đồ đường đi xung nhịp và quy tắc cấp TIMCLK cho hệ thống Timers STM32F407](assets/ch07/fig_07_1_clock_doubler_tree.png)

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

![Sơ đồ khối phần cứng Basic Timer TIM6 và TIM7 phỏng theo RM0090 Rev 21 Figure 203](assets/ch07/fig_07_2a_basic_timer_block.png)

*Hình 7.3 – Sơ đồ khối phần cứng của bộ định thời cơ bản Basic Timer `TIM6`/`TIM7` (Phỏng theo RM0090 Rev 21, Chapter 20, Figure 203 – Basic timer block diagram).*

</div>

Để làm trục liên hệ xuyên suốt từ phần cứng sang thanh ghi và thư viện HAL, sơ đồ Basic Timer được phân rã thành **5 khối cốt lõi ①–⑤** theo đúng dòng tín hiệu trên Hình 7.4:

<div align="center">

![Sơ đồ phân rã Basic Timer TIM6/TIM7 thành 5 khối cốt lõi 1 đến 5](assets/ch07/fig_07_2b_basic_timer_5blocks.png)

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

![Giản đồ thời gian quan hệ CK_PSC, CK_CNT, TIMx_CNT, ARR, UEV, SR.UIF và đường ngắt NVIC](assets/ch07/fig_07_psc_cnt_arr_uev_timing.png)

*Hình 7.5 – Giản đồ thời gian cốt lõi của khối Time-Base (minh họa `PSC = 1` chia 2, `ARR = 3` đếm lên): phân biệt rõ `CK_PSC` với `CK_CNT`, mốc tràn `CNT = ARR`, sự kiện `UEV`, cờ `UIF` và điều kiện phát yêu cầu ngắt sang NVIC.*

</div>

Cấu trúc tầng đệm Preload và Shadow của `TIMx_PSC` và `TIMx_ARR` cùng so sánh hai chế độ `ARPE = 0` / `ARPE = 1` được tổng hợp trên Hình 7.6:

<div align="center">

![Khối cơ sở thời gian Time-Base Unit và cơ chế tầng đệm Preload sang Shadow của PSC và ARR](assets/ch07/fig_07_3_timebase_shadow.png)

*Hình 7.6 – Sơ đồ khối cơ sở thời gian (Time-Base Unit), tầng đệm Preload → Shadow của `TIMx_PSC`, `TIMx_ARR` và so sánh chế độ `ARPE = 0` với `ARPE = 1` (Phỏng theo RM0090 Rev 21, Figure 134 và Mục 20.3.1).*

</div>

### 7.3.2 Bộ chia tần số Prescaler (`TIMx_PSC`) và tầng đệm Shadow
*(Khối ② trên Hình 7.4)*

Thanh ghi `TIMx_PSC` rộng 16-bit (nhận giá trị `0` đến `65 535`, Hình 7.7), chia tần số `CK_PSC` theo hệ số `(PSC + 1)` vì bộ đếm chia tần bắt đầu từ `0`:

$$
f_{\text{CNT}} = \frac{\text{TIMCLK}}{\text{PSC} + 1}, \qquad T_{\text{tick}} = \frac{1}{f_{\text{CNT}}} = \frac{\text{PSC} + 1}{\text{TIMCLK}}
$$

<div align="center">

![Cấu trúc thanh ghi bộ chia tần TIMx_PSC trên TIM6/TIM7 theo RM0090 Rev 21 Mục 20.4.7](assets/ch07/fig_07_6_tim_psc.png)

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

![Cấu trúc thanh ghi điều khiển TIMx_CR1 với bit ARPE và CEN theo RM0090 Rev 21 Mục 20.4.1](assets/ch07/fig_07_7_tim_cr1.png)

*Hình 7.8 – Cấu trúc thanh ghi điều khiển `TIMx_CR1` gồm bit `ARPE` và bit kích hoạt bộ đếm `CEN` trên `TIM6`/`TIM7` (Phỏng theo RM0090 Rev 21, Mục 20.4.1).*

</div>

Ba chế độ đếm trên STM32F407 (riêng `TIM6`/`TIM7` chỉ đếm lên; `TIM2–TIM5`, `TIM1`, `TIM8` hỗ trợ cả ba chế độ qua `CMS[1:0]` và `DIR` — Hình 7.9):
1. **Đếm lên (`Up-counting`):** `CNT` tăng từ `0` đến `ARR`, đạt đỉnh thì quay về `0` và tạo sự kiện tràn trên (Overflow).
2. **Đếm xuống (`Down-counting`):** `CNT` giảm từ `ARR` về `0`, chạm `0` thì nạp lại `ARR` và tạo sự kiện tràn dưới (Underflow).
3. **Đếm đối xứng tâm (`Center-aligned`) *(Giới thiệu nguyên lý — phân tích dạng sóng chi tiết ở Chương 8 PWM)*:** `CNT` tăng từ `0` lên gần `ARR` rồi quay đầu giảm về `0` tạo chu kỳ đối xứng. Thời điểm phát sinh sự kiện cập nhật `UEV` có thể xảy ra tại mốc tràn trên, tràn dưới hoặc cả hai tùy cấu hình chế độ và loại Timer (không khái quát mọi trường hợp thành một dạng sóng `UEV` duy nhất).

<div align="center">

![Giản đồ dạng sóng 3 chế độ đếm Up-counting, Down-counting và Center-aligned của TIMx_CNT](assets/ch07/fig_07_5b_counting_modes_timing.png)

*Hình 7.9 – Minh họa dạng sóng của `TIMx_CNT` ở ba chế độ đếm lên, đếm xuống và đối xứng tâm (Phỏng theo RM0090 Rev 21, Mục 18.3.2; dạng sóng `UEV` chi tiết của Center-aligned xem Chương 8).*

</div>

### 7.3.4 Thanh ghi tự nạp lại (`TIMx_ARR`), bộ đệm Preload và bit `ARPE`
*(Khối ④ trên Hình 7.4)*

Mạch so sánh liên tục đối chiếu `TIMx_CNT` với giá trị đang hoạt động của `TIMx_ARR` (Hình 7.10). Khác với `PSC` luôn có đệm, thanh ghi `TIMx_ARR` được điều khiển tầng đệm bởi bit **`ARPE`** (Bit 7 của `TIMx_CR1`):
- **`ARPE = 0` (Tắt đệm Preload):** Giá trị mới ghi vào `TIMx_ARR` tác động ngay vào tầng hoạt động.
- **`ARPE = 1` (Bật đệm Preload):** Giá trị mới tạm giữ ở Preload và chỉ chuyển sang tầng hoạt động khi có sự kiện cập nhật `UEV` thích hợp (do kết thúc chu kỳ đếm hoặc do phần mềm chủ động phát `EGR.UG`).

**Ví dụ minh họa trực quan:** Giả sử `TIM6` đang chạy đếm lên với `ARR = 999`, `ARPE = 1`, tại lúc `CNT = 400` CPU ghi `TIM6->ARR = 1999;`. Nhờ `ARPE = 1`, chu kỳ hiện tại vẫn tiếp tục kết thúc gọn tại `999` mà không làm biến dạng chu kỳ đang chạy; từ chu kỳ sau khi xảy ra `UEV`, giới hạn mới `1999` mới được áp dụng (nếu CPU muốn ép áp dụng ngay thì chủ động ghi `TIM6->EGR = TIM_EGR_UG;`).

<div align="center">

![Cấu trúc thanh ghi tự nạp lại TIMx_ARR kèm ghi chú khóa bộ đếm khi ARR bằng 0 theo RM0090 Rev 21 Mục 20.4.8](assets/ch07/fig_07_9_tim_arr.png)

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
> Trên `TIMx_SR`, các bit cờ mang thuộc tính `rc_w0`: **ghi `0` để xóa bit đó, còn ghi `1` không có tác dụng**. Trong mã CMSIS cho `TIM6` (chỉ có duy nhất bit `UIF` tại vị trí 0), thao tác `TIM6->SR = ~TIM_SR_UIF;` (hoặc `TIM6->SR = 0U;`) ghi trực tiếp không qua đọc–sửa–ghi; còn trên các Timer đa năng có nhiều cờ (`UIF`, `CC1IF`..`CC4IF`), phép đọc–sửa–ghi `TIMx->SR = ~TIM_SR_UIF;` có thể xóa một lần cập nhật mới của chính `UIF` nếu cờ được set lại giữa chu kỳ đọc và ghi. Với thanh ghi `rc_w0`, nên ghi trực tiếp mặt nạ bù của bit cần xóa, ví dụ `TIMx->SR = ~TIM_SR_UIF;`, để tránh thao tác đọc–sửa–ghi không cần thiết. Khi dùng HAL, luôn gọi macro `__HAL_TIM_CLEAR_FLAG(&htimx, TIM_FLAG_UPDATE)` (thực thi `TIMx->SR = ~flag;`).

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

![Sơ đồ khối phần cứng General-Purpose Timer TIM2 đến TIM5 trích từ RM0090 Rev 21 Figure 134](assets/ch07/fig_07_10_general_timer_block.png)

*Hình 7.11 – Sơ đồ khối phần cứng của bộ định thời đa năng `TIM2–TIM5` (Phỏng theo RM0090 Rev 21, Figure 134 – General-purpose timer block diagram).*

</div>

<div align="center">

![Mở rộng từ lõi Basic Timer 5 khối lên General-Purpose Timer với 3 phân hệ mở rộng](assets/ch07/fig_07_9b_general_timer_extension.png)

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

![So sánh Polling cờ UIF với Ngắt định kỳ TIM6 và kiểm chứng dạng sóng GPIO 2 ms ở bài Q7.7](assets/ch07/fig_07_polling_vs_interrupt_tim.png)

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

![Luồng ánh xạ 3 lớp khởi tạo an toàn và xử lý ngắt chu kỳ Timer trong thư viện STM32Cube HAL](assets/ch07/fig_07_hal_timer_irq_flow.png)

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

![Ánh xạ cấu trúc TIM_Base_InitTypeDef cùng các hàm và macro HAL Timer xuống thanh ghi phần cứng](assets/ch07/fig_07_hal_tim_register_map.png)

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

![Đường đi tín hiệu từ chân TIx đến xung nhịp bộ đếm CK_PSC theo RM0090 Rev 21 Figure 155](assets/ch07/fig_07_14_ti2_external_clock.png)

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

![Khối ngõ vào kích ngoài ETR trích từ RM0090 Rev 21 Figure 157](assets/ch07/fig_07_15_etr_input_block.png)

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

![Giản đồ nguyên lý lấy mẫu bộ lọc số ICxF và ETF loại bỏ gai nhiễu hẹp cùng giới hạn chống dội nút nhấn](assets/ch07/fig_07_digital_filter_waveform.png)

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

    /* CKD = /4 để f_DTS = TIMCLK/4 theo giả thiết tính bộ lọc IC1F */
    TIM2->CR1 = (TIM2->CR1 & ~TIM_CR1_CKD) | (2UL << TIM_CR1_CKD_Pos);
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

![Sơ đồ khối phần cứng Advanced-Control Timer TIM1 và TIM8 trích từ RM0090 Rev 21 Figure 86](assets/ch07/fig_07_17_advanced_timer_block.png)

*Hình 7.19 – Sơ đồ khối phần cứng của Advanced-Control Timer `TIM1`/`TIM8` (Đọc thêm; Phỏng theo RM0090 Rev 21, Chapter 17, Figure 86).*

</div>

---

## 7.10 Tổng kết và lỗi thường gặp

### 7.10.1 Tóm tắt kiến thức và liên kết Chương 7 → Chương 8 → Chương 9

Chương 7 đã hoàn thiện trọn vẹn **Vùng A và Vùng B** trên Bản đồ Timer (Hình 7.20):

<div align="center">

![Bản đồ Timer tổng kết Chương 7 tô vùng A và B đã hoàn thành](assets/ch07/fig_07_summary_roadmap.png)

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
| **Chương 7** *(Buổi 7–8)* | **Timer cơ bản & đa năng:** `TIMCLK`, `PSC`, `CNT`, `ARR`, `UEV/UIF`, `ARPE` & External Counter | Vùng A & Vùng B (tạo thước đo thời gian / đếm sự kiện) |
| **Chương 8** *(Buổi 9–10)* | **Output Compare & PWM:** `Compare Match`, các chế độ `OCxM` (`Toggle`, `PWM1/2`), `CCxP`, `CCR Preload` | Vùng C — nhánh đầu ra (`CPU → CCRx` so sánh với `CNT`) |
| **Chương 9** *(Buổi 11)* | **Input Capture & Đo lường tín hiệu:** `ICxF`, `CCxP/CCxNP`, `ICxPSC`, `CCxIF/CCxOF`, đo `T`/`f`/Duty & xử lý tràn | Vùng D — nhánh đầu vào (sự kiện ngoài chốt `CNT → CCRx`) |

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
> - Xem **[Lab 07A: Định thời Timer tạo ngắt chu kỳ 1s Bare-metal và HAL](../Thuc_Hanh/Lab_07A_Dinh_Thoi_Timer_Tao_Ngat_Chu_Ky_1s_Bare_Metal_Va_HAL.md)** để thực hành tính `PSC`/`ARR`, tạo ngắt chu kỳ `1 s` và kiểm chứng sóng GPIO trên thiết bị đo.
> - Xem **[Lab 07B: Đếm sự kiện ngoài Counter Event dùng Timer](../Thuc_Hanh/Lab_07B_Dem_Su_Kien_Ngoai_Counter_Event_Dung_Timer.md)** để cấu hình `TIM2` ở chế độ External Clock đếm xung ngoài và khảo sát `Q7.5–Q7.6`.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 6: Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI](Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 8: Output Compare và Điều chế độ rộng xung (PWM) →](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_07 #timer #counter #time_base #hal #bare_metal #debugger


---

<!-- Nguồn: Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 9: Input Capture và Đo lường Tín hiệu →](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md)

---

# Chương 8: Output Compare và Điều chế độ rộng xung (PWM)


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Kế thừa trực tiếp khối **Time-Base Unit** của Chương 7, chương này trình bày trọn vẹn nhánh **điều khiển tín hiệu đầu ra (Vùng C – Output Compare & PWM)** của khối Capture/Compare Unit (**CCU**) trên STM32F407VET6 theo tuyến: **Nhắc lại Time-Base → Compare Match & các chế độ Output Compare (`Frozen`, `Active`, `Inactive`, `Toggle`, mở rộng `One-Pulse Mode`) → Điều chế độ rộng xung PWM (`PWM Mode 1/2`, `CCxP`, phân biệt `Active time`/`HIGH time`/`LED ON time`, mở rộng `Center-aligned`) → Bare-metal CMSIS & HAL → Kiểm chứng Oscilloscope → Ứng dụng phân tầng trên Kit F4VE**.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có thể thực hiện trọn vẹn một bài toán PWM từ yêu cầu ứng dụng đến đo kiểm thực tế:
> 1. Giải thích cấu trúc kênh **Capture/Compare Unit (CCU)** nhìn từ đầu ra, hiểu sự kiện phần cứng **Compare Match (`CNT = CCRx`)**, cấu hình các chế độ **Output Compare** (như **OC Toggle** tạo xung vuông `50%` và đa tần số độc lập) và phân biệt rõ **One-Pulse Mode (`OPM`)** là chế độ cấp Timer.
> 2. Tính đúng `PSC`, `ARR`, `CCR` theo tần số, độ phân giải và hệ số đầy (`Duty Cycle`) cho PWM căn cạnh (`Edge-aligned`) và căn giữa (`Center-aligned`), kèm điều kiện giới hạn phần cứng cho `0%` và `100%`.
> 3. Tách bạch hoàn toàn hai tầng **PWM Mode 1/2 (`OCxM`)** và **cực tính (`CCxP`)**, phân biệt mức tích cực (`Active Level`) với mức điện áp `HIGH`/`LOW` để cấu hình đúng LED đấu kiểu Sink (`PA6`, `PA7`) trên Kit F4VE.
> 4. Tự cấu hình xuất xung PWM bằng thanh ghi **CMSIS** (`GPIO AF`, `PSC`, `ARR`, `CCMRx`, `CCER`, `CCRx`, `EGR`, `SR`, `CR1`) và đối chiếu trực tiếp với thư viện **STM32Cube HAL** (nhận biết vai trò `MOE` trên `TIM1`/`TIM8`).
> 5. Triển khai các ứng dụng thực hành trọng tâm (Fade LED, PWM nhiều kênh dùng chung Timer, Servo SG90 có hiệu chỉnh xung) cùng các ứng dụng mở rộng (LED RGB, động cơ DC qua cầu H, Passive Buzzer) và **đo kiểm đối chiếu dạng sóng trên Oscilloscope / Logic Analyzer**.

> [!NOTE] **Kiến thức kế thừa và liên kết Chương 7 – Chương 8 – Chương 9**
> - **Chương 3 & 4:** Truy cập thanh ghi CMSIS và cấu hình chân GPIO ở chế độ **Alternate Function (`MODER`, `AFR`, `OTYPER`, `OSPEEDR`, `PUPDR`)**.
> - **Chương 7 (Nền tảng Time-Base):** `TIMCLK → PSC → CNT → ARR → UEV`.
> - **Nhắc lại kiến thức nền (Chương 7 – không giảng lại):** Với cấu hình chuẩn `TIM3` (`TIMCLK = 84 MHz`), đặt `PSC = 83` và `ARR = 999` → tần số đếm `f_CNT = 1 MHz` (`1 tick = 1 µs`), chu kỳ Timer `T_UEV = 1 ms` (`1 kHz`). Xem chi tiết công thức `TIMCLK`, `PSC`, `ARR`, `UEV` ở Chương 7 (Mục 7.1.2 & 7.3.6).
> - **Chương 8 (Điều khiển đầu ra – Output Compare & PWM, Vùng C):** Phần mềm ghi `CCRx`, phần cứng so sánh `CNT = CCRx` → tạo sự kiện/đảo mức **Output Compare** hoặc xung **PWM** ra chân `GPIO AF`.
> - **Chương 9 (Đo tín hiệu Input Capture – Vùng D):** Cạnh tín hiệu ngoài → chốt `CNT` vào `CCR` → đo chu kỳ, tần số, độ rộng xung.
> - **Điểm thống nhất:** **PWM và Input Capture không phải hai ngoại vi độc lập** mà là hai hướng khai thác (xuất và thu) của **cùng một khối Capture/Compare Unit**.

---

## 8.1 Cấu tạo của khối Capture/Compare Unit (CCU)

Ở chế độ Time-Base (Chương 7), `TIMx_CNT` chỉ đếm nội bộ để tạo mốc thời gian hoặc ngắt `UEV`. Để trực tiếp tương tác tín hiệu với chân vật lý của vi điều khiển, các Timer đa năng (`TIM2–TIM5`, `TIM9–TIM14`) và Timer nâng cao (`TIM1`, `TIM8`) tích hợp từ 1 đến 4 kênh **Capture/Compare Unit (CCU)** (mỗi kênh gắn với thanh ghi `TIMx_CCRx`).

### 8.1.1 Ba chức năng chính của một kênh Capture/Compare

Về mặt kiến trúc phần cứng, một kênh Capture/Compare đảm nhiệm **ba chức năng chính** tùy theo hướng tín hiệu và cấu hình thanh ghi:
1. **Bắt giữ tín hiệu ngõ vào (`Input Capture – IC`, Chương 9):** Kênh cấu hình làm ngõ vào (`CCxS ≠ 00b`). Khi có cạnh tín hiệu hợp lệ trên chân Timer Input, phần cứng chốt giá trị tức thời của `TIMx_CNT` vào `TIMx_CCRx` để đo chu kỳ, tần số, độ rộng xung hoặc khoảng thời gian giữa hai sự kiện.
2. **So sánh ngõ ra (`Output Compare – OC`, Trọng tâm Chương 8 – Mục 8.2):** Kênh cấu hình làm ngõ ra (`CCxS = 00b`). Bộ so sánh liên tục đối chiếu `TIMx_CNT` với `TIMx_CCRx`; khi khớp giá trị, phần cứng tạo sự kiện hoặc đổi trạng thái ngõ ra (Set, Clear, Toggle) tại mốc thời gian xác định.
3. **Điều chế độ rộng xung (`PWM Generation`, Trọng tâm Chương 8 – Mục 8.3–8.7):** **PWM là một chế độ hoạt động chuyên biệt của Output Compare.** Thay vì chỉ đổi trạng thái một lần tại mốc khớp, phần cứng dùng kết quả so sánh `CNT` với `CCR` xuyên suốt mỗi chu kỳ đếm để tạo chuỗi xung vuông tuần hoàn có chu kỳ cố định (`ARR`) và thời gian tích cực điều chỉnh được (`CCR`).

> [!NOTE] **Phân biệt với chế độ Một xung (`One-Pulse Mode – OPM`):**
> **One-Pulse Mode (`OPM`) không phải là chế độ thứ tư ngang hàng với Input Capture, Output Compare và PWM của riêng một kênh CCU.** `OPM` là chế độ hoạt động ở cấp **toàn bộ bộ định thời**, được bật bằng bit `OPM` trong `TIMx_CR1` (thường phối hợp với Trigger/Slave Mode) để Timer phát một xung đơn rồi tự dừng bộ đếm.

### 8.1.2 Cấu trúc phần cứng của kênh Capture/Compare và cơ chế Preload

Sơ đồ phần cứng kênh Capture/Compare số 1 trích từ RM0090 được trình bày trên Hình 8.1:

<div align="center">

![Mạch chính của kênh Capture/Compare số 1 theo RM0090 Figure 160](assets/ch08/fig_160_capture_compare_channel1_main_circuit.png)

*Hình 8.1 – Mạch chính của kênh Capture/Compare số 1 trên General-Purpose Timer, tô sáng nhánh Output Compare / PWM (Phỏng theo RM0090 Rev 21, Figure 160).*

</div>

Cần hiểu chính xác vai trò hai tầng Preload/Shadow của `TIMx_CCRx` — **không phải mọi chế độ hay cấu hình đều dùng Preload giống nhau** (Bảng 8.1):

| Chế độ / Cấu hình kênh | Vai trò thực tế của thanh ghi `TIMx_CCRx` |
| :--- | :--- |
| **Input Capture (`CCxS ≠ 00b`)** | Chốt và lưu giá trị `CNT` tại thời điểm có cạnh tín hiệu đầu vào *(không dùng cơ chế Preload kiểu PWM)* |
| **Output Compare (`CCxS = 00b`)** | Lưu mốc so sánh đối chiếu với `CNT` để tạo sự kiện / đổi mức ngõ ra |
| **PWM với `OCxPE = 1`** *(Khuyến nghị)* | Bật đệm Preload: giá trị mới ghi vào `CCRx` tạm giữ ở Preload và chỉ chuyển sang tầng hoạt động khi có `UEV`, tránh méo xung giữa chu kỳ |
| **PWM với `OCxPE = 0`** | Giá trị ghi vào `CCRx` tác động trực tiếp vào mạch so sánh ngay trong chu kỳ đang chạy (dễ gây xung méo nếu `CNT` đã vượt `CCR` mới) |

*Bảng 8.1 – Vai trò và hành vi Preload của `TIMx_CCRx` theo từng chế độ hoạt động.*

#### Bản chất tạo xung bằng phần cứng của PWM

Sau khi cấu hình xong Timer và kênh PWM, **việc tạo các cạnh chuyển mức trong từng chu kỳ do mạch phần cứng Timer đảm nhiệm**. CPU không cần chạy lệnh để đảo chân ở từng chu kỳ, nên thời điểm chuyển mức không chịu ảnh hưởng trực tiếp từ tốc độ vòng lặp chính hay độ trễ của ISR (khác hẳn tạo xung bằng vòng lặp phần mềm). Tuy nhiên, CPU vẫn tham gia khi khởi tạo, khi thay đổi Duty Cycle hoặc tần số PWM; còn độ chính xác thực tế của tín hiệu vẫn phụ thuộc nguồn clock, cấu hình Timer, đặc tính chân I/O và mạch tải ngoài.

Chuỗi tạo tín hiệu xuyên suốt từ bộ đếm đến chân vật lý (`CNT ↔ CCR → OCxM → CCxP → CCxE → GPIO AF`) cùng ví dụ số minh họa được thể hiện trên Hình 8.2:

<div align="center">

![Chuỗi tạo tín hiệu PWM từ TIMx_CNT qua CCR, OCxM, CCxP, CCxE tới GPIO AF và minh họa số ARR bằng 9, CCR bằng 4](assets/ch08/fig_08_pwm_signal_pipeline_and_cnt.png)

*Hình 8.2 – Chuỗi tạo tín hiệu PWM xuyên suốt từ `TIMx_CNT` đến chân `GPIO AF` (trên) và minh họa số PWM Mode 1 đếm lên với `ARR = 9`, `CCR = 4` cho thấy tổng số bước là `ARR + 1 = 10` và `D = 40%` (dưới).*

</div>

---

## 8.2 Chế độ So sánh ngõ ra (Output Compare – OC)

Trước khi đi vào điều chế độ rộng xung (PWM), sinh viên cần nắm bản chất **So sánh ngõ ra (Output Compare – OC)** — đây là nguyên lý tổng quát của nhánh đầu ra Timer, còn PWM là một chế độ ứng dụng cụ thể của nguyên lý này.

### 8.2.1 Nguyên lý Compare Match (`TIMx_CNT = TIMx_CCRx`)

Khi kênh cấu hình làm ngõ ra (`CCxS = 00b`), phần mềm ghi một mốc thời gian mục tiêu vào thanh ghi `TIMx_CCRx`. Trong lúc bộ đếm `TIMx_CNT` tăng đều theo nhịp `f_CNT` đã thiết lập ở Chương 7, bộ so sánh số học phần cứng liên tục kiểm tra điều kiện so khớp (**Compare Match**):

$$
\mathrm{TIMx\_CNT} = \mathrm{TIMx\_CCRx}
$$

Tại đúng nhịp đồng hồ thỏa điều kiện so khớp:
1. Tín hiệu tham chiếu nội bộ **`OCxREF`** thay đổi trạng thái theo chế độ đã chọn trong trường `OCxM[2:0]`.
2. Tín hiệu `OCxREF` đi qua tầng cực tính (`CCxP`) và công tắc cho phép (`CCxE`) để lái chân vật lý `TIMx_CHx`.
3. Cờ trạng thái **`CCxIF`** trong `TIMx_SR` tự động dựng lên `1` (và gửi yêu cầu ngắt tới NVIC nếu bit `CCxIE` trong `TIMx_DIER` đang bật).

> [!IMPORTANT] **Compare Match là sự kiện phần cứng:**
> Mạch so sánh của Timer kiểm tra `CNT == CCRx` ở mọi nhịp đồng hồ mà **không cần CPU chạy vòng lặp đọc `CNT`**. Nhờ vậy, thời điểm phát cạnh xung ra chân không phụ thuộc độ trễ vòng lặp phần mềm.

### 8.2.2 Tám chế độ cấu hình ngõ ra (`OCxM[2:0]`)

Ba bit `OCxM[2:0]` trong `TIMx_CCMR1` (Kênh 1, 2) hoặc `TIMx_CCMR2` (Kênh 3, 4) quy định hành vi của `OCxREF` khi xảy ra Compare Match (Bảng 8.2 và Hình 8.3):

| Mã `OCxM[2:0]` | Tên chế độ (RM0090) | Hành vi của `OCxREF` khi `CNT = CCRx` | Vai trò / Ứng dụng tiêu biểu |
| :-: | :--- | :--- | :--- |
| `000b` | **Frozen** *(Timing)* | Giữ nguyên trạng thái ngõ ra, chỉ dựng cờ `CCxIF` (sinh ngắt nếu `CCxIE = 1`) | Tạo nhiều mốc định thời độc lập không cần xuất chân GPIO |
| `001b` | **Set Active** | Đưa `OCxREF` lên mức tích cực (`Active`) | Tạo sườn kích sau khoảng trễ phần cứng xác định |
| `010b` | **Set Inactive** | Đưa `OCxREF` về mức không tích cực (`Inactive`) | Kết thúc xung / ngắt mạch đúng thời điểm |
| `011b` | **Toggle** | Đảo trạng thái `OCxREF` (`LOW ↔ HIGH`) mỗi lần khớp | **Tạo xung vuông Duty `50%`**, phát đa tần số độc lập |
| `100b` | **Forced Inactive** | Ép ngay `OCxREF` về mức không tích cực (bỏ qua so sánh) | Tắt khẩn cấp ngõ ra bằng phần mềm |
| `101b` | **Forced Active** | Ép ngay `OCxREF` lên mức tích cực (bỏ qua so sánh) | Đặt mức khởi đầu hoặc kiểm tra mạch tải |
| `110b` / `111b` | **PWM Mode 1 / Mode 2** | So sánh liên tục theo vùng đếm (`CNT < CCRx` so với `CNT ≥ CCRx`) | **Điều chế độ rộng xung PWM** (trình bày từ Mục 8.3) |

*Bảng 8.2 – Tám chế độ ngõ ra `OCxM[2:0]` của kênh Capture/Compare theo RM0090 Rev 21.*

<div align="center">

![Nguyên lý Compare Match, chế độ OC Toggle tạo sóng vuông 50 phần trăm và mở rộng One-Pulse Mode](assets/ch08/fig_08_oc_compare_match_and_toggle.png)

*Hình 8.3 – Cơ chế Compare Match và chế độ **OC Toggle** tạo xung vuông Duty `50%` (trên), cùng giản đồ thời gian chế độ mở rộng **One-Pulse Mode (`OPM`)** cấp toàn Timer (dưới).*

</div>

### 8.2.3 Ví dụ Output Compare không tạo PWM: Chế độ OC Toggle tạo sóng vuông `50%` và hai tần số độc lập

Ví dụ này cho thấy rõ **Output Compare là cơ chế tổng quát**, khác với PWM: với chế độ **OC Toggle (`OCxM = 011b`)**, ngõ ra tự đảo mức mỗi khi `CNT == CCRx`, nên cần **2 lần so khớp** để hoàn thành 1 chu kỳ sóng vuông (Duty luôn đúng **`50%`**):

- **Trường hợp 1 – Reset theo `ARR` cố định:** Một chu kỳ `T_UEV` có đúng 1 lần khớp →

$$
f_{\text{Toggle}} = \frac{\text{TIMCLK}}{2 \times (\text{PSC} + 1) \times (\text{ARR} + 1)}
$$

- **Trường hợp 2 – Phát đa tần số độc lập trên cùng một Timer (`ARR = 0xFFFF` chạy tự do):** Trong ISR của từng kênh, ta cộng dồn `TIMx->CCRx += Δ_ticks` (phép cộng 16-bit không dấu tự quay vòng khi vượt `65 535`). Khi đó mỗi kênh tạo một tần số riêng biệt mà không ảnh hưởng kênh khác:

$$
f_{\text{Toggle}} = \frac{\text{TIMCLK}}{2 \times (\text{PSC} + 1) \times \Delta_{\text{ticks}}}
$$

**Ví dụ CMSIS trên Kit F4VE (`TIM3`, `TIMCLK = 84 MHz`, `PSC = 8399` → `f_CNT = 10 kHz`, `1 tick = 0,1 ms`):** Kênh 1 (`PA6` – LED D1) đặt `Δ₁ = 5 000` (`0,5 s` đảo một lần → nháy **`1 Hz`**) và Kênh 2 (`PA7` – LED D3) đặt `Δ₂ = 2 500` (`0,25 s` đảo một lần → nháy **`2 Hz`**) trên cùng một `TIM3`:

```c
#include "stm32f4xx.h"

static volatile uint16_t s_delta_ch1 = 5000U;      /* Đảo mỗi 0,5 s -> LED D1 nháy 1 Hz */
static volatile uint16_t s_delta_ch2 = 2500U;      /* Đảo mỗi 0,25 s -> LED D3 nháy 2 Hz */

void TIM3_OC_Toggle_Init(void) {
    /* 1. Bật clock GPIOA và TIM3 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    /* 2. PA6 (TIM3_CH1) và PA7 (TIM3_CH2): Alternate Function AF2 */
    GPIOA->MODER  = (GPIOA->MODER  & ~((3UL << 12U) | (3UL << 14U))) | ((2UL << 12U) | (2UL << 14U));
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~((0xFUL << 24U) | (0xFUL << 28U))) | ((2UL << 24U) | (2UL << 28U));

    /* 3. Time-Base: 84 MHz / 8400 = 10 kHz, ARR = 0xFFFF chạy tự do */
    TIM3->CR1 = 0U;
    TIM3->PSC = 8399U;
    TIM3->ARR = 0xFFFFU;

    /* 4. Kênh 1 & Kênh 2: Output (CCxS=00), OCxM = 011b (Toggle), không dùng Preload */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_OC1M | TIM_CCMR1_OC1PE |
                     TIM_CCMR1_CC2S | TIM_CCMR1_OC2M | TIM_CCMR1_OC2PE);
    TIM3->CCMR1 |=  (3UL << TIM_CCMR1_OC1M_Pos) | (3UL << TIM_CCMR1_OC2M_Pos);
    TIM3->CCER  |=  TIM_CCER_CC1E | TIM_CCER_CC2E;
    TIM3->CCR1   =  s_delta_ch1;
    TIM3->CCR2   =  s_delta_ch2;

    /* 5. Nạp PSC qua UG, xóa cờ thừa, bật ngắt so sánh CC1IE & CC2IE */
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = 0U;
    TIM3->CNT   = 0U;
    TIM3->DIER |= TIM_DIER_CC1IE | TIM_DIER_CC2IE;
    NVIC_SetPriority(TIM3_IRQn, 2U);
    NVIC_EnableIRQ(TIM3_IRQn);

    TIM3->CR1  |= TIM_CR1_CEN;
}

void TIM3_IRQHandler(void) {
    if ((TIM3->SR & TIM_SR_CC1IF) != 0U) {
        TIM3->SR   = ~TIM_SR_CC1IF;                /* Xóa cờ CC1IF (ghi 0) */
        TIM3->CCR1 = (uint16_t)(TIM3->CCR1 + s_delta_ch1);
    }
    if ((TIM3->SR & TIM_SR_CC2IF) != 0U) {
        TIM3->SR   = ~TIM_SR_CC2IF;                /* Xóa cờ CC2IF (ghi 0) */
        TIM3->CCR2 = (uint16_t)(TIM3->CCR2 + s_delta_ch2);
    }
}
```

*(Lưu ý kỹ thuật: Với `PSC = 83` và `Δ₁ = 500`, `Δ₂ = 250`, hai kênh phát ngay `1 kHz` và `2 kHz` đo được trên Oscilloscope; cần bảo đảm ISR hoàn tất cập nhật `CCRx` trước khi `CNT` đi hết `Δ_ticks` bước. Trong thư viện HAL, nhóm hàm tương ứng là `HAL_TIM_OC_Init()`, `HAL_TIM_OC_ConfigChannel()` với `TIM_OCMODE_TOGGLE`, `HAL_TIM_OC_Start_IT()` và Callback `HAL_TIM_OC_DelayElapsedCallback()`.)*

### 8.2.4 Mở rộng *(Đọc thêm)*: Chế độ phát một xung (`One-Pulse Mode – OPM`)

Như đã lưu ý ở Mục 8.1.1, **One-Pulse Mode (`OPM`)** là chế độ hoạt động ở cấp **toàn bộ Timer** (bật bằng bit `TIMx_CR1.OPM = 1`), không phải một chế độ trong `OCxM[2:0]`. Khi phối hợp **Slave Trigger Mode (`SMS = 110b`)** với kênh ở **PWM Mode 2 (`OCxM = 111b`)** (Hình 8.3 – dưới):
1. Ban đầu bộ đếm dừng (`CEN = 0`); khi nhận sườn kích tại ngõ vào Trigger (`TI2` hoặc `ETR`), phần cứng tự đặt `CEN = 1`.
2. Trong khoảng `0 ≤ CNT < CCR`: ngõ ra giữ mức không tích cực tạo thời gian trễ **`t_delay = CCR × T_tick`**.
3. Trong khoảng `CCR ≤ CNT ≤ ARR`: ngõ ra lên mức tích cực tạo độ rộng xung **`t_pulse = (ARR − CCR + 1) × T_tick`**.
4. Khi xảy ra sự kiện cập nhật `UEV` tại `ARR`, phần cứng **tự xóa `CEN = 0`** để dừng hẳn bộ đếm sau đúng một xung duy nhất.

---

## 8.3 Nguyên lý Điều chế độ rộng xung (PWM)

**Điều chế độ rộng xung (PWM – Pulse Width Modulation)** điều khiển công suất trung bình cấp cho tải bằng cách đóng/ngắt nguồn điện áp ở tần số cao, giữ nguyên biên độ nhưng thay đổi tỷ lệ thời gian mức tích cực trong mỗi chu kỳ (**Duty Cycle**).

### 8.3.1 Cơ chế so sánh `CNT`, `ARR`, `CCR` và phân biệt mức tích cực với mức điện áp

Trong chế độ **PWM Mode 1, đếm lên (Up-counting)**:
- `TIMx_CNT` tăng lần lượt từ `0` đến `ARR` (tổng cộng `ARR + 1` bước đếm), sau đó quay về `0` và tạo sự kiện cập nhật `UEV`.
- Khi `CNT < CCR`: ngõ ra ở **mức tích cực (`Active Level`)**.
- Khi `CNT ≥ CCR`: ngõ ra ở **mức không tích cực (`Inactive Level`)**.

**Ví dụ số minh họa (Hình 8.2 – dưới):** Với `ARR = 9` và `CCR = 4`, bộ đếm đi qua đúng `10` trạng thái `0, 1, 2, 3, 4, 5, 6, 7, 8, 9`. Có `4` tick thỏa `CNT < 4` (`0, 1, 2, 3` → mức tích cực) và `6` tick thỏa `CNT ≥ 4` (`4..9` → mức không tích cực). Vì vậy tổng chu kỳ là `ARR + 1 = 10` tick và hệ số đầy là `D = 4 / 10 × 100% = 40%`. Hình 8.4 và Hình 8.5 trình bày dạng sóng chuẩn và tầng ngõ ra trích từ RM0090:

<div align="center">

![Dạng sóng PWM căn cạnh Edge-aligned theo RM0090 Figure 164](assets/ch08/fig_164_edge_aligned_pwm_waveforms.png)

*Hình 8.4 – Dạng sóng PWM căn cạnh (Edge-aligned), `ARR = 8`, với đầy đủ bốn trường hợp `CCR = 4`, `8`, `> 8` và `0` (Phỏng theo RM0090 Rev 21, Figure 164).*

</div>

<div align="center">

![Khối tầng ngõ ra của kênh Capture/Compare theo RM0090 Figure 161](assets/ch08/fig_161_output_stage_capture_compare.png)

*Hình 8.5 – Sơ đồ tầng ngõ ra kênh Capture/Compare điều khiển bởi `OCxM`, `CCxP` và `CCxE` (Phỏng theo RM0090 Rev 21, Figure 161).*

</div>

> [!IMPORTANT] **Không đồng nhất `Active Level` với mức `HIGH` (`3,3 V`)!**
> Mức điện áp thực tế trên chân GPIO phụ thuộc vào bit cực tính **`CCxP`** trong thanh ghi `TIMx_CCER` (Bảng 8.3):
> - Công thức **Duty Cycle** luôn tính theo tỷ lệ thời gian ở **mức tích cực (`T_active`)**.
> - Khi đo bằng **Oscilloscope** và đọc tỷ lệ thời gian mức `HIGH`, kết quả hiển thị có thể là **`Duty`** (nếu `CCxP = 0`) hoặc **`100% − Duty`** (nếu `CCxP = 1`, như khi điều khiển LED D1/D3 đấu kiểu Sink trên Kit F4VE).

| Cấu hình cực tính (`TIMx_CCER`) | Mức tích cực (`Active Level`) | Mức không tích cực (`Inactive Level`) | Khi `CNT < CCR` (PWM Mode 1) |
| :-: | :-: | :-: | :-: |
| `CCxP = 0` (`Active High`) | `HIGH` (`3,3 V`) | `LOW` (`0 V`) | Chân ra **`HIGH`** |
| `CCxP = 1` (`Active Low`) | `LOW` (`0 V`) | `HIGH` (`3,3 V`) | Chân ra **`LOW`** |

*Bảng 8.3 – Phân biệt mức tích cực (`Active Level`) và mức điện áp thực tế theo cực tính `CCxP`.*

> [!TIP] **Phân biệt ba khoảng thời gian không phải lúc nào cũng trùng nhau (Kit F4VE):**
> 1. **`Active time` (`T_active`):** Khoảng thời gian ngõ ra nội bộ ở trạng thái tích cực theo `OCxM` (`D = CCR / (ARR + 1)`).
> 2. **`HIGH time` (`T_HIGH`):** Khoảng thời gian điện áp chân vật lý ở mức `3,3 V` (đo trực tiếp trên Oscilloscope).
> 3. **`LED ON time` (`T_LED_ON`):** Khoảng thời gian LED D1/D3 thực sự sáng (đấu Sink nên sáng khi chân ở mức `0 V`).
> Với LED D1 cấu hình `PWM Mode 1` + `CC1P = 1` (`Active Low`), ta có `T_LED_ON = T_active = T_LOW`, còn `T_HIGH = T_PWM − T_active`!

### 8.3.2 Các thông số đặc trưng và điều kiện áp dụng công thức

> [!NOTE] **Điều kiện áp dụng bộ công thức dưới đây:**
> Các công thức sau áp dụng cho **PWM căn cạnh (`Edge-aligned`), đếm lên (`Up-counting`), dùng xung nhịp nội `TIMCLK`** và không dùng các chế độ làm đổi chu kỳ như Center-aligned hay Repetition Counter (`RCR`):

$$
T_{\text{PWM}} = \frac{(\text{PSC} + 1)(\text{ARR} + 1)}{\text{TIMCLK}}, \qquad f_{\text{PWM}} = \frac{\text{TIMCLK}}{(\text{PSC} + 1)(\text{ARR} + 1)}
$$

$$
T_{\text{active}} = \frac{\text{CCR}}{\text{TIMCLK} / (\text{PSC} + 1)} = \text{CCR} \times T_{\text{tick}}, \qquad D\ (\%) = \frac{T_{\text{active}}}{T_{\text{PWM}}} \times 100\% = \frac{\text{CCR}}{\text{ARR} + 1} \times 100\%
$$

Trong đó `0 ≤ CCR ≤ ARR + 1` (khi độ rộng thanh ghi `CCR` cho phép biểu diễn `ARR + 1`), và `T_active` là **thời gian ở mức tích cực** (không mặc nhiên là thời gian mức `HIGH`).

**Ví dụ tính toán (`TIM3`, `TIMCLK = 84 MHz` ở cấu hình chuẩn, `f_PWM = 1 kHz`, `D = 25%`):**
- Chọn `PSC = 83` → `f_CNT = 84 MHz / 84 = 1 MHz` (`T_tick = 1 µs`).
- `ARR = (1 000 000 / 1 000) - 1 = 999` (tổng `1 000` bước).
- `CCR1 = 1 000 × 25% = 250` (`T_active = 250 µs`).

### 8.3.3 Quan hệ tương hỗ giữa `PSC`, `ARR` và `CCR`

Bảng 8.4 tóm tắt vai trò ba thanh ghi và Bảng 8.5 minh họa tác động khi thay đổi từng thông số từ cấu hình gốc `TIMCLK = 84 MHz`, `PSC = 83`, `ARR = 999`, `CCR1 = 250` (`f_PWM = 1 kHz`, `D_1 = 25%`):

| Thanh ghi | Vai trò trong PWM | Phạm vi ảnh hưởng |
| :--- | :--- | :--- |
| `TIMx_PSC` | Quy định tần số đếm `f_CNT` và bước `T_tick` | Toàn bộ các kênh dùng chung Timer |
| `TIMx_ARR` | Quy định tổng số bước `ARR + 1` → chu kỳ/tần số `f_PWM` | Toàn bộ các kênh dùng chung Timer |
| `TIMx_CCRx` | Quy định số bước mức tích cực → Duty Cycle kênh `x` | **Chỉ ảnh hưởng riêng kênh `x`**, không đổi tần số chung |

*Bảng 8.4 – Quan hệ vai trò của `PSC`, `ARR` và `CCRx` trong PWM.*

| Thao tác thay đổi từ cấu hình gốc (`PSC=83, ARR=999, CCR1=250`) | Kết quả đầu ra |
| :--- | :--- |
| Đổi `PSC = 167` (giữ `ARR = 999`, `CCR1 = 250`) | `f_CNT` giảm còn `500 kHz` → `f_PWM` giảm còn **`500 Hz`**, `D_1` vẫn `25%` |
| Đổi `ARR = 1999` (giữ `PSC = 83`, `CCR1 = 250`) | `f_PWM` giảm còn **`500 Hz`**, đồng thời `D_1 = 250 / 2000 = 12,5%` |
| Đổi `CCR1 = 500` (giữ `PSC = 83`, `ARR = 999`) | `f_PWM` giữ nguyên `1 kHz`, riêng `D_1` tăng lên **`50%`** |
| Đặt thêm `CCR2 = 750` trên Kênh 2 cùng Timer | Kênh 2 chạy cùng tần số **`1 kHz`** nhưng có `D_2 = 75%` độc lập với Kênh 1 |

*Bảng 8.5 – Minh họa định lượng tác động khi thay đổi từng thanh ghi `PSC`, `ARR`, `CCRx`.*

> [!IMPORTANT] **Nguyên tắc dùng chung Timer:**
> Mọi kênh PWM trên cùng một Timer dùng chung `PSC` và `ARR`, vì vậy **luôn có cùng tần số PWM** nhưng có thể đặt **Duty Cycle hoàn toàn độc lập** qua các thanh ghi `CCR1..CCR4`. Nếu muốn hai tải chạy ở hai tần số PWM khác nhau, phải dùng **hai Timer riêng biệt**.

### 8.3.4 Lựa chọn tần số PWM theo ứng dụng thực tế

| Ứng dụng | Dải tần số thường chọn | Lưu ý kỹ thuật thực tế |
| :--- | :--- | :--- |
| **LED đơn / LED RGB** | Từ vài trăm Hz đến vài kHz *(giáo trình chọn `1 kHz`)* | Cảm nhận nhấp nháy phụ thuộc độ sâu điều chế, cường độ sáng, chuyển động mắt và tốc độ màn trập camera (*rolling shutter*). Độ sáng cảm nhận **không tuyến tính** theo Duty (cần Gamma Correction nếu muốn chuyển mượt). |
| **Servo hobby (`SG90`)** | Khoảng **`50 Hz`** (`T = 20 ms`), xung tham chiếu quanh `1–2 ms` | Dải xung và giới hạn góc thực tế thay đổi theo từng lô sản phẩm; cần kiểm tra datasheet hoặc hiệu chỉnh trực tiếp, không ép quá giới hạn cơ khí. |
| **Động cơ DC (qua cầu H)** | Vài kHz đến vài chục kHz | Tần số cao giảm tiếng rít nghe được nhưng tăng tổn hao chuyển mạch; chọn cụ thể theo **datasheet mạch cầu H** và đặc tính động cơ (không mặc định mọi driver đều chạy `≥ 20 kHz`). |
| **Passive Buzzer** | Bằng tần số âm thanh (`100 Hz – 5 kHz`) | Tần số PWM tạo cao độ nốt nhạc; cần kiểm tra loại module, dòng tải và mạch khuếch đại/transistor trước khi nối vào chân GPIO. |

*Bảng 8.6 – Định hướng chọn tần số PWM theo đặc tính tải và linh kiện thực tế.*

### 8.3.5 Độ phân giải PWM và điều kiện giới hạn cho `0%` / `100%`

Tổng số bước điều chỉnh Duty bằng `N = ARR + 1`, tương ứng độ phân giải lý thuyết `Resolution = log₂(N)` bit (là số bit tương đương theo số bước, không phải lúc nào cũng là số nguyên). Vì `ARR + 1 = TIMCLK / ((PSC + 1) · f_PWM)`, luôn tồn tại sự **đánh đổi giữa tần số PWM và độ phân giải** (Bảng 8.7):

| Tần số `f_PWM` (`TIMCLK = 84 MHz`, `PSC = 0`) | Số bước `ARR + 1` lý thuyết | Đánh giá trên Timer 16-bit (`ARR ≤ 65 535`) |
| :-: | :-: | :--- |
| `1 kHz` | `84 000` | **Vượt giới hạn 16-bit** → tăng `PSC = 1` (`f_CNT = 42 MHz`) → `ARR = 41 999` (`42 000` bước ≈ `15,36` bit) |
| `20 kHz` | `4 200` | Hợp lệ → `ARR = 4 199` (≈ `12,04` bit) |
| `100 kHz` | `840` | Hợp lệ → `ARR = 839` (≈ `9,71` bit) |

*Bảng 8.7 – Sự đánh đổi giữa tần số PWM, `PSC` và độ phân giải trên Timer 16-bit tại `TIMCLK = 84 MHz`.*

#### Các giá trị `CCR` đặc biệt và giới hạn thanh ghi 16-bit (PWM Mode 1, đếm lên)

| Giá trị `CCR` | Trạng thái ngõ ra | Duty Cycle tích cực |
| :-: | :--- | :-: |
| `0` | Luôn ở mức không tích cực | `0%` |
| `1 .. ARR` | Tích cực trong `CCR` bước đếm | `CCR / (ARR + 1)` |
| `≥ ARR + 1` *(nếu biểu diễn được)* | Luôn ở mức tích cực | **`100%`** |

*Bảng 8.8 – Các mốc giá trị `CCR` đặc biệt trong PWM Mode 1 đếm lên.*

> [!WARNING] **Giới hạn biểu diễn Duty `100%` trên Timer 16-bit:**
> Nếu cấu hình `ARR = 65 535` (cực đại 16-bit), thì giá trị `ARR + 1 = 65 536` **không thể biểu diễn được trong thanh ghi `CCR` 16-bit** (bị cắt tràn về `0`!). Do đó, khi muốn đạt trọn dải `0%` đến `100%` bằng cách ghi `CCR = 0` và `CCR = ARR + 1`, phải chọn `ARR < 65 535` (ví dụ `ARR = 999` → `CCR = 1000` hợp lệ; hoặc dùng Timer 32-bit `TIM2`/`TIM5`).

---

## 8.4 PWM Mode 1, PWM Mode 2, Cực tính và PWM căn giữa

### 8.4.1 Phân tách logic `OCxM` (PWM Mode 1 và Mode 2)

Không nên đơn giản hóa PWM Mode 2 thành *"PWM ngược pha"*. Hãy tách bạch **hai tầng độc lập**: **(1) `OCxM[2:0]`** quyết định khi nào logic nội bộ ở trạng thái `Active` hay `Inactive` (Bảng 8.9); **(2) `CCxP`** mới quyết định trạng thái `Active` xuất ra điện áp `3,3 V` hay `0 V`.

| Chế độ (`OCxM[2:0]` trong `TIMx_CCMRx`) | Khi `CNT < CCR` | Khi `CNT ≥ CCR` |
| :--- | :-: | :-: |
| **PWM Mode 1 (`110b`)** | **Active** | **Inactive** |
| **PWM Mode 2 (`111b`)** | **Inactive** | **Active** |

*Bảng 8.9 – Logic nội bộ tầng 1 (`OCxM`) của PWM Mode 1 và PWM Mode 2 trong chế độ đếm lên.*

### 8.4.3 Tác động của cực tính `CCxP` (Ví dụ thực tế với LED D1 trên Kit F4VE)

Xét LED D1 (`PA6`, `TIM3_CH1`, đấu kiểu Sink — **sáng khi `PA6 = 0 V`**) với `PWM Mode 1`, `ARR = 999`, `CCR1 = 250`:
- Nếu `CC1P = 0` (`Active High`): `CNT < 250` → `PA6 = 3,3 V` (LED tắt `25%`), `CNT ≥ 250` → `PA6 = 0 V` (LED sáng `75%`). Khi tăng `CCR1` lên `500`, LED lại tối đi!
- Nếu `CC1P = 1` (`Active Low`): `CNT < 250` → `PA6 = 0 V` (LED sáng `25%`), `CNT ≥ 250` → `PA6 = 3,3 V` (LED tắt `75%`). Khi tăng `CCR1` lên `500`, thời gian `PA6 = 0 V` tăng lên `50%` → **LED sáng hơn thuận theo `CCR1`**.

Do đó, đối với LED sink trên Kit F4VE, ta chọn **`PWM Mode 1` kết hợp `CCxP = 1` (`TIM_OCPOLARITY_LOW`)** (hoặc một tổ hợp Mode + cực tính khác tạo cùng mức điện áp vật lý; luôn xác định điện áp thực tế tại chân GPIO thay vì chỉ dựa vào tên Mode).

### 8.4.4 Dạng sóng và bảng trạng thái 4 tổ hợp (Up-counting)

Hình 8.6 và Bảng 8.10 đối chiếu đầy đủ cả 4 tổ hợp giữa `OCxM` và `CCxP` trên cùng trục thời gian `TIMx_CNT` *(chỉ áp dụng cho chế độ đếm lên chuẩn, chưa xét trạng thái Idle/Break trên Advanced Timer)*:

<div align="center">

![Dạng sóng 4 tổ hợp của PWM Mode 1, PWM Mode 2 và cực tính CCxP trên cùng trục TIMx_CNT](assets/ch08/fig_08_pwm_modes_polarity.png)

*Hình 8.6 – So sánh trực quan 4 tổ hợp giữa `PWM Mode 1/2` (`OCxM`) và cực tính `CCxP = 0 / 1` trên cùng trục bộ đếm `TIMx_CNT` (đếm lên).*

</div>

| Chế độ (`OCxM`) | Cực tính (`CCxP`) | Mức chân khi `CNT < CCR` | Mức chân khi `CNT ≥ CCR` | Ứng dụng điển hình |
| :--- | :-: | :-: | :-: | :--- |
| **PWM Mode 1** | `0` (`Active High`) | **`HIGH` (`3,3 V`)** | `LOW` (`0 V`) | Tải tích cực mức cao (Servo, cầu H ENA, LED Common Cathode) |
| **PWM Mode 1** | `1` (`Active Low`) | **`LOW` (`0 V`)** | `HIGH` (`3,3 V`) | **LED D1/D3 (Active-Low) trên Kit F4VE**, LED Common Anode |
| **PWM Mode 2** | `0` (`Active High`) | `LOW` (`0 V`) | **`HIGH` (`3,3 V`)** | Tín hiệu đảo pha so với PWM Mode 1 Active High |
| **PWM Mode 2** | `1` (`Active Low`) | `HIGH` (`3,3 V`) | **`LOW` (`0 V`)** | Tín hiệu đảo pha so với PWM Mode 1 Active Low |

*Bảng 8.10 – Bảng trạng thái điện áp vật lý của 4 tổ hợp Mode và Cực tính trong chế độ đếm lên.*

### 8.4.5 Mở rộng: PWM căn giữa (`Center-aligned`) *(Nguyên lý và công thức)*

Trong chế độ **Center-aligned** (hỗ trợ trên **`TIM1`, `TIM8`, `TIM2–TIM5`** — **không** có trên `TIM9–TIM14`), bộ đếm tăng từ `0` lên `ARR` rồi giảm ngược từ `ARR` về `0` (Hình 8.7). Do tín hiệu tạo ra từ cùng ngưỡng so sánh `CCR` ở cả hai chiều đếm, dạng sóng có **tính đối xứng theo chu kỳ** (vị trí vùng tích cực nằm quanh đáy `0` hay quanh đỉnh `ARR` tùy thuộc PWM Mode và cực tính `CCxP`).

<div align="center">

![Dạng sóng PWM căn giữa Center-aligned ARR bằng 8 theo RM0090 Figure 165](assets/ch08/fig_165_center_aligned_pwm_waveforms.png)

*Hình 8.7 – Dạng sóng PWM căn giữa (`Center-aligned`), `ARR = 8` (Phỏng theo RM0090 Rev 21, Figure 165).*

</div>

Với điều kiện **`ARR > 0`** và không xét các yếu tố đặc biệt như `RCR`:

$$
T_{\text{PWM}} = \frac{2 \times \text{ARR} \times (\text{PSC} + 1)}{\text{TIMCLK}}, \qquad f_{\text{PWM}} = \frac{\text{TIMCLK}}{2 \times \text{ARR} \times (\text{PSC} + 1)}, \qquad D_{\text{cơ bản}} = \frac{\text{CCR}}{\text{ARR}} \times 100\%
$$

| Tiêu chí | Căn cạnh (`Edge-aligned`, `CMS = 00b`) | Căn giữa (`Center-aligned`, `CMS = 01b/10b/11b`) |
| :--- | :--- | :--- |
| **Hướng đếm** | Chỉ đếm lên (`DIR = 0`) hoặc xuống (`DIR = 1`) | Đếm lên `0 → ARR` rồi đếm xuống `ARR → 0` |
| **Số bước 1 chu kỳ** | `ARR + 1` | `2 × ARR` (với `ARR > 0`) |
| **Tần số `f_PWM`** | `TIMCLK / ((PSC + 1)(ARR + 1))` | `TIMCLK / (2 · ARR · (PSC + 1))` |
| **Duty Cycle cơ bản** | `CCR / (ARR + 1)` | `CCR / ARR` |
| **Ứng dụng chính** | LED, Servo, động cơ DC thông thường | Biến tần, điều khiển động cơ 3 pha giảm sóng hài |

*Bảng 8.11 – Đối chiếu PWM căn cạnh (`Edge-aligned`) và PWM căn giữa (`Center-aligned`).*

Ba giá trị `CMS[1:0]` trong `TIMx_CR1` tạo **cùng tần số và dạng sóng PWM**, chỉ khác nhau ở thời điểm dựng cờ ngắt so sánh `CCxIF` (Bảng 8.12):

| `CMS[1:0]` | Ý nghĩa thời điểm dựng cờ `CCxIF` |
| :-: | :--- |
| `01b` (`CENTERALIGNED1`) | Dựng cờ Capture/Compare khi bộ đếm đang **đếm xuống** |
| `10b` (`CENTERALIGNED2`) | Dựng cờ Capture/Compare khi bộ đếm đang **đếm lên** |
| `11b` (`CENTERALIGNED3`) | Dựng cờ Capture/Compare khi **đếm lên hoặc đếm xuống** |

*Bảng 8.12 – Sự khác biệt giữa 3 chế độ `CMS[1:0]` của PWM căn giữa.*

**Ví dụ tính toán Center-aligned (`TIM1`, `TIMCLK = 168 MHz`, `PSC = 0`, `f_PWM = 20 kHz`, `D = 25%`):** `ARR = 168 000 000 / (2 × 20 000) = 4 200`; `CCR = 4 200 × 25% = 1 050`. *(Ở học phần cơ sở, Center-aligned học ở mức nguyên lý và tính toán; phần ứng dụng công suất chuyên sâu sẽ mở rộng ở học phần sau.)*

---

## 8.5 Lập trình PWM bằng thanh ghi/CMSIS

Kế thừa cách truy cập thanh ghi CMSIS (Chương 3) và cấu hình Alternate Function (Chương 4), để xuất PWM bằng thanh ghi ta cấu hình lần lượt 4 nhóm thanh ghi sau khối Time-Base.

### 8.5.1 Thanh ghi chế độ kênh `TIMx_CCMR1` và `TIMx_CCMR2`

`TIMx_CCMR1` quản lý Kênh 1 và Kênh 2; `TIMx_CCMR2` quản lý Kênh 3 và Kênh 4 (Hình 8.8 và Bảng 8.13). Lưu ý: đặt `CCxS = 00b` để chọn chế độ **Output** (cấu trúc trường bit của `CCMR1`/`CCMR2` sẽ mang nghĩa khác khi chuyển sang Input Capture ở Chương 9, nên luôn tra đúng bảng thanh ghi tương ứng).

<div align="center">

![Bản đồ bit thanh ghi TIMx_CCMR1 chế độ Output Compare theo RM0090 Mục 18.4.7](assets/ch08/fig_124.png)

*Hình 8.8 – Bản đồ 16-bit thanh ghi `TIMx_CCMR1` trong hai ngữ cảnh Output Compare / PWM và Input Capture (Phỏng theo RM0090 Rev 21, Mục 18.4.7).*

</div>

| Thanh ghi | Kênh | Trường chọn hướng (`00b` = Output) | Bit bật Preload | Trường chọn Mode (`110b` = PWM1, `111b` = PWM2) |
| :-: | :-: | :-: | :-: | :-: |
| `TIMx_CCMR1` | **CH1** | `CC1S[1:0]` | `OC1PE` | `OC1M[2:0]` |
| `TIMx_CCMR1` | **CH2** | `CC2S[1:0]` | `OC2PE` | `OC2M[2:0]` |
| `TIMx_CCMR2` | **CH3** | `CC3S[1:0]` | `OC3PE` | `OC3M[2:0]` |
| `TIMx_CCMR2` | **CH4** | `CC4S[1:0]` | `OC4PE` | `OC4M[2:0]` |

*Bảng 8.13 – Ánh xạ các trường bit cấu hình PWM cho cả 4 kênh trong `TIMx_CCMR1` và `TIMx_CCMR2`.*

### 8.5.2 Thanh ghi cho phép và cực tính `TIMx_CCER`

- **`CCxE`:** Cho phép đưa tín hiệu của kênh `x` ra chân vật lý.
- **`CCxP`:** Chọn cực tính mức tích cực (`0` = Active High, `1` = Active Low).
- *(Trên Advanced Timer `TIM1`/`TIM8` có thêm `CCxNE` và `CCxNP` cho ngõ ra bù đối xứng).*

**Tránh nhầm `CCxE` với `CEN`:** `CCxE` bật đường xuất tín hiệu của riêng kênh `x`, còn `TIMx_CR1.CEN` bật bộ đếm Timer. Muốn có xung PWM trên chân chip, phải bật **cả hai** (cùng cấu hình chân `GPIO AF`, và `MOE` nếu dùng `TIM1`/`TIM8`).

### 8.5.3 Thanh ghi so sánh `TIMx_CCRx`

Thanh ghi 16-bit (hoặc 32-bit trên `TIM2`/`TIM5`) quy định trực tiếp số bước mức tích cực của riêng kênh đó. Với `ARR = 999` (`1 kHz`, PWM Mode 1): `CCR1 = 0` (`0%`), `250` (`25%`), `500` (`50%`), `750` (`75%`), `1000` (`100%`) — thay đổi `CCR1` **không làm thay đổi tần số chung** của Timer.

### 8.5.4 Thanh ghi `TIMx_BDTR`, bit `MOE` và bảo vệ Break *(Giới thiệu / Đọc thêm)*

Trên hai Advanced-Control Timer (`TIM1`, `TIM8`), đường xuất tín hiệu đi qua khối bảo vệ công suất (`TIMx_BDTR`). Bit **`MOE` (Main Output Enable)** cho phép tầng ngõ ra chính hoạt động. Khi `MOE = 0` hoặc khi tín hiệu sự cố `Break (BKIN)` được kích hoạt, ngõ ra chính bị vô hiệu hóa theo cấu hình bảo vệ của Timer (trạng thái điện áp cụ thể của chân phụ thuộc vào các bit `MOE`, `OSSI`, `OSSR`, `OISx` và mạch ngoài — không mặc định mọi trường hợp đều ở `Hi-Z`). Khi lập trình Bare-metal `TIM1`/`TIM8`, ngoài `CCxE` và `CEN` cần đặt `TIM1->BDTR |= TIM_BDTR_MOE;`, đồng thời không bỏ qua chức năng bảo vệ Break trong các mạch công suất thực tế.

### 8.5.5 Ví dụ chuẩn Bare-metal: Xuất PWM `1 kHz` trên `PA6` (`TIM3_CH1`, LED D1)

Chương trình dưới đây cấu hình đầy đủ `GPIOA` (`Push-Pull`, `No-pull`, **tốc độ vừa phải `Medium`** phù hợp tần số `1 kHz` để hạn chế nhiễu EMI), `TIM3` (`PSC = 83`, `ARR = 999`), phát `EGR.UG` nạp Shadow, **xóa sạch cờ `UIF` thừa và đặt `CNT = 0`** trước khi chạy. Do phần cứng tự phát xung nên **không cần viết ISR**:

```c
#include "stm32f4xx.h"

void TIM3_PWM_BareMetal_Init(void) {
    /* 1. Bật clock GPIOA (AHB1) và TIM3 (APB1) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    /* 2. Cấu hình PA6: Alternate Function (10b), Push-Pull, No-pull, Medium Speed, AF2 */
    GPIOA->MODER   = (GPIOA->MODER   & ~(3UL << (6U * 2U))) | (2UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6U);
    GPIOA->PUPDR  &= ~(3UL << (6U * 2U));
    GPIOA->OSPEEDR = (GPIOA->OSPEEDR & ~(3UL << (6U * 2U))) | (1UL << (6U * 2U));
    GPIOA->AFR[0]  = (GPIOA->AFR[0]  & ~(0xFUL << (6U * 4U))) | (2UL << (6U * 4U));

    /* 3. Cấu hình Time-Base (TIMCLK = 84 MHz chuẩn -> f_CNT = 1 MHz, f_PWM = 1 kHz) */
    TIM3->CR1  = 0U;
    TIM3->PSC  = 83U;
    TIM3->ARR  = 999U;

    /* 4. Cấu hình Kênh 1: Output (CC1S=00), PWM Mode 1 (OC1M=110b), bật Preload (OC1PE=1) */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_OC1M);
    TIM3->CCMR1 |=  (6UL << TIM_CCMR1_OC1M_Pos) | TIM_CCMR1_OC1PE;

    /* 5. Cực tính Active-Low (CC1P=1 cho LED D1 Sink) và cho phép ngõ ra (CC1E=1) */
    TIM3->CCER |= TIM_CCER_CC1P | TIM_CCER_CC1E;

    /* 6. Nạp Duty ban đầu 50% (CCR1 = 500) và bật ARR Preload */
    TIM3->CCR1  = 500U;
    TIM3->CR1  |= TIM_CR1_ARPE;

    /* 7. Phát UEV nạp Shadow, xóa cờ UIF thừa (ghi 0) và đưa CNT về 0 */
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = ~TIM_SR_UIF;
    TIM3->CNT   = 0U;

    /* 8. Khởi động bộ đếm Timer */
    TIM3->CR1  |= TIM_CR1_CEN;
}

/* Hàm cập nhật Duty Cycle lúc đang chạy mà không cần dừng Timer */
void TIM3_PWM_SetDuty(uint16_t ccr_value) {
    if (ccr_value > 1000U) { ccr_value = 1000U; }  /* 0: Tắt -> 1000 (ARR+1): Sáng 100% */
    TIM3->CCR1 = ccr_value;
}
```

---

## 8.6 Lập trình Output Compare và PWM bằng HAL

### 8.6.1 Hai cấu trúc dữ liệu `TIM_HandleTypeDef` và `TIM_OC_InitTypeDef`

Thư viện HAL tách rõ cấu hình chung của Timer (`TIM_HandleTypeDef`, đã học ở Chương 7) với cấu hình riêng của từng kênh PWM (`TIM_OC_InitTypeDef`) (Bảng 8.14). Lưu ý: **`TIM_OC_InitTypeDef` không tự cấu hình chân GPIO Alternate Function** — phần chân vật lý phải được cấu hình riêng trong `HAL_TIM_MspPostInit()` hoặc mã khởi tạo GPIO.

| Cấu trúc dữ liệu HAL | Phạm vi quản lý | Các trường chính |
| :--- | :--- | :--- |
| `TIM_HandleTypeDef` | Toàn bộ Timer | `Instance` (`TIM3`), `Init.Prescaler` (`PSC`), `Init.Period` (`ARR`), `CounterMode`, `AutoReloadPreload` |
| `TIM_OC_InitTypeDef` | Một kênh CCU cụ thể | `OCMode` (`TIM_OCMODE_PWM1`/`2`), `Pulse` (`CCR`), `OCPolarity` (`HIGH`/`LOW`), `OCFastMode` |

*Bảng 8.14 – Phân định vai trò hai cấu trúc cấu hình PWM trong STM32CubeF4 HAL.*

```c
TIM_HandleTypeDef  htim3     = {0};
TIM_OC_InitTypeDef sConfigOC = {0};

htim3.Instance               = TIM3;
htim3.Init.Prescaler         = 83U;                /* PSC = 83 -> 1 MHz */
htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
htim3.Init.Period            = 999U;               /* ARR = 999 -> 1 kHz */
htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_ENABLE;
HAL_TIM_PWM_Init(&htim3);

sConfigOC.OCMode     = TIM_OCMODE_PWM1;            /* Chọn chế độ PWM Mode 1 */
sConfigOC.Pulse      = 500U;                       /* CCR1 ban đầu = 500 (50%) */
sConfigOC.OCPolarity = TIM_OCPOLARITY_LOW;         /* Cực tính Active-Low (không phải tên Mode!) */
sConfigOC.OCFastMode = TIM_OCFAST_DISABLE;
HAL_TIM_PWM_ConfigChannel(&htim3, &sConfigOC, TIM_CHANNEL_1);
```

### 8.6.2 Các hàm HAL cho PWM (phân 3 nhóm)

Bảng 8.15 chuẩn hóa nhóm hàm API PWM trong phạm vi học phần cơ sở *(hai hàm `HAL_TIM_PWM_Start_DMA()` và `HAL_TIM_PWM_Stop_DMA()` dùng cho ứng dụng DMA cập nhật chuỗi `CCR` thuộc học phần ứng dụng ngoại vi nên không đưa vào kiến thức bắt buộc)*:

| Nhóm | Hàm API HAL | Chức năng & Lưu ý kỹ thuật chính xác |
| :---: | :--- | :--- |
| **A – Khởi tạo** | `HAL_TIM_PWM_Init(&htim)` | Khởi tạo khối Time-Base và gọi `HAL_TIM_PWM_MspInit()` |
| **A – Khởi tạo** | `HAL_TIM_PWM_ConfigChannel(&htim, &sCfg, ch)` | Ghi `OCxM`, bật `OCxPE = 1`, chọn `CCxP` và nạp `Pulse` vào `CCRx` |
| **A – Khởi tạo** | `HAL_TIM_PWM_DeInit(&htim)` | Hủy khởi tạo Timer và giải phóng tài nguyên ở `MspDeInit` |
| **B – Chạy/Dừng** | `HAL_TIM_PWM_Start(&htim, ch)` | Bật `CCxE` và `CEN`; trên `TIM1`/`TIM8` tự bật `MOE` nếu không bị Break chặn |
| **B – Chạy/Dừng** | `HAL_TIM_PWM_Stop(&htim, ch)` | Tắt kênh `CCxE`; trạng thái chân sau khi dừng phụ thuộc cấu hình ngõ ra Timer, trạng thái Idle và mạch ngoài *(không mặc định chân lấy mức từ `ODR`)* |
| **B – Chạy/Dừng** | `HAL_TIM_PWM_Start_IT(&htim, ch)` / `_Stop_IT()` | Bật/tắt thêm ngắt so sánh `CCxIE`; **không làm PWM chính xác hơn** và không bắt buộc để phát PWM |
| **C – Callback** | `HAL_TIM_PWM_PulseFinishedCallback(&htim)` | *(Giới thiệu)* Hàm `__weak` chạy khi xảy ra sự kiện ngắt PWM `CNT == CCRx` |
| **D – Output Compare** | `HAL_TIM_OC_Init()` / `_ConfigChannel()` / `_Start_IT()` & `HAL_TIM_OC_DelayElapsedCallback()` | Nhóm API cho chế độ Output Compare (`TIM_OCMODE_TOGGLE`, `TIMING`, `ACTIVE`, `INACTIVE`); Callback dùng để nạp mốc `CCRx += Δ_ticks` |

*Bảng 8.15 – Ba nhóm hàm API HAL cốt lõi cho PWM trong STM32CubeF4 (UM1725).*

### 8.6.3 Macro điều khiển PWM và hàm quy đổi Duty an toàn

| Macro HAL (`stm32f4xx_hal_tim.h`) | Thao tác thanh ghi | Công dụng thực tế |
| :--- | :--- | :--- |
| `__HAL_TIM_SET_COMPARE(&htim, ch, val)` | Ghi `TIMx->CCRx = val` | Cập nhật Duty Cycle lúc đang chạy mà không dừng Timer |
| `__HAL_TIM_GET_COMPARE(&htim, ch)` | Đọc `TIMx->CCRx` | Đọc mốc so sánh hiện thời |
| `__HAL_TIM_SET_AUTORELOAD(&htim, val)` / `_GET_AUTORELOAD()` | Ghi/Đọc `TIMx->ARR` | Thay đổi hoặc tra cứu chu kỳ/tần số PWM lúc chạy |
| `__HAL_TIM_SET_PRESCALER(&htim, val)` | Ghi `TIMx->PSC` | Đổi bộ chia tần (có hiệu lực sau `UEV`) |
| `__HAL_TIM_ENABLE_OCxPRELOAD()` / `_DISABLE_OCxPRELOAD()` | Bật/tắt `OCxPE` | Bật/tắt đệm Shadow cho `CCRx` |

*Bảng 8.16 – Các macro HAL thông dụng khi điều khiển PWM lúc runtime.*

Thay vì dùng macro tính trực tiếp dễ tràn 32-bit hoặc thiếu kiểm tra biên, nên đóng gói hai hàm quy đổi an toàn (lưu ý giá trị trả về phải biểu diễn được trong thanh ghi `CCR` của Timer; kiểm tra riêng nếu dùng Timer 16-bit với `ARR = 65 535`):

```c
/* Quy đổi Duty (%) -> CCR an toàn (dùng trung gian uint64_t chống tràn phép nhân) */
uint32_t PWM_DutyToCCR(uint32_t arr, uint32_t duty_percent) {
    if (duty_percent > 100U) { duty_percent = 100U; }
    return (uint32_t)(((uint64_t)(arr + 1U) * duty_percent) / 100U);
}

/* Quy đổi ngược CCR -> Duty (%) gần đúng nguyên */
uint32_t PWM_CCRToDuty(uint32_t arr, uint32_t ccr) {
    if (ccr >= (arr + 1U)) { return 100U; }
    return (uint32_t)(((uint64_t)ccr * 100U) / (arr + 1U));
}
```

### 8.6.4 Tra cứu nhanh 10 lỗi thường gặp khi lập trình PWM

| STT | Hiện tượng quan sát | Nguyên nhân cần kiểm tra |
| :-: | :--- | :--- |
| 1 | **PWM không ra chân** | Sai `MODER`/`AFR`, chưa bật `CCxE`, `CEN` hoặc thiếu `MOE` (`TIM1`/`TIM8`) |
| 2 | **Có PWM nhưng không đổi Duty** | Ghi nhầm kênh `TIM_CHANNEL_x` hoặc chưa bật `OCxPE` / chưa nạp `UG` |
| 3 | **Đúng tần số nhưng sai Duty** | Quên chia cho `(ARR + 1)`, sai cực tính `CCxP` hoặc nhầm Active với `HIGH` |
| 4 | **Đổi `ARR` gây xung bất thường** | Chưa bật `ARPE` hoặc không đồng bộ thời điểm cập nhật `ARR`/`CCR`/`CNT` |
| 5 | **Các kênh không độc lập tần số** | Dùng chung một Timer (chung `PSC` và `ARR`) |
| 6 | **LED D1/D3 sáng ngược với Duty** | Dùng `TIM_OCPOLARITY_HIGH` thay vì `TIM_OCPOLARITY_LOW` cho LED Sink |
| 7 | **PWM không đạt trọn `100%`** | Chặn `CCR <= ARR` (tối đa `99,9%`) hoặc `ARR = 65 535` trên Timer 16-bit |
| 8 | **`TIM1`/`TIM8` không xuất xung** | `MOE = 0`, chân `Break` đang kích hoạt, hoặc sai mã `AF1` |
| 9 | **Buzzer sai cao độ nốt nhạc** | `ARR` sai hoặc không đồng bộ `ARR`, `CCR`, `CNT` khi chuyển nốt |
| 10 | **Servo rung hoặc giật** | Nguồn 5 V yếu/sụt áp, thiếu GND chung, hoặc độ rộng xung vượt giới hạn cơ khí |

*Bảng 8.17 – Tra cứu nhanh 10 lỗi thực hành phổ biến với PWM (chi tiết khắc phục xem Mục 8.9.2 và Phụ lục C).*

---

## 8.7 Các ứng dụng PWM trên Kit F4VE

Bảng 8.18 tổng hợp phân bổ chân cho 6 bài ứng dụng trên **Kit F4VE (STM32F407VET6)**; lưu ý kiểm tra đúng sơ đồ mạch của phiên bản kit đang dùng (đặc biệt `PB1` nối mạch đèn nền TFT trên header J1 — không xem là chân trống; `PB0` nối `/CS` của Flash W25Q16; `PB8` nối `IRQ` của header nRF24L01):

| Bài ứng dụng | Mức độ | Chân trên Kit F4VE | Timer, kênh & AF | Ghi chú phần cứng cần kiểm chứng |
| :--- | :-: | :--- | :--- | :--- |
| **8.7.1 Fade LED** | Bắt buộc | `PA6` | `TIM3_CH1` (`AF2`) | LED D1 onboard (Active-Low) |
| **8.7.2 PWM nhiều kênh** | Bắt buộc | `PA6`, `PA7`, `PB1` | `TIM3_CH1`, `CH2`, `CH4` (`AF2`) | `PB1` nối đèn nền TFT; không bật `CH3` (`PB0` = Flash `/CS`) |
| **8.7.3 LED RGB** | Bắt buộc / Mở rộng | `PA1`, `PA2`, `PA3` | `TIM2_CH2`, `CH3`, `CH4` (`AF1`) | Module RGB ngoài có trở hạn dòng; tránh `PA0` (`WK_UP`) |
| **8.7.4 Servo SG90** | Bắt buộc | **`PC7`** *(chính)* / `PA8` | `TIM3_CH2` (`AF2`) / `TIM1_CH1` (`AF1`) | Chọn **`PC7` (`TIM3_CH2`)** làm phương án chính cho Lab 08A |
| **8.7.5 Động cơ DC cầu H** | Mở rộng | `PA8` (ENA), `PC0`, `PC1` | `TIM1_CH1` (`AF1`) + GPIO | Nguồn công suất riêng + GND chung; tránh chân FSMC TFT |
| **8.7.6 Passive Buzzer** | Mở rộng | `PB9` | `TIM4_CH4` (`AF2`) | Tránh `PB8` (`IRQ` nRF24L01); kiểm tra dòng tải module |

*Bảng 8.18 – Phân bổ chân và phân tầng mức độ cho 6 bài ứng dụng PWM trên Kit F4VE.*

### 8.7.1 Fade LED D1 trên `PA6` *(Bắt buộc)*

Cấu hình `TIM3_CH1` (`PA6`, `AF2`) ở tần số `1 kHz` (`PSC = 83`, `ARR = 999`), cực tính **`TIM_OCPOLARITY_LOW`** (`CC1P = 1`) phù hợp LED D1 Active-Low. Hình 8.9 minh họa 5 mức Duty tiêu biểu (`0%`, `25%`, `50%`, `75%`, `100%`) kèm hướng dẫn kiểm chứng trên Oscilloscope (Lab 08E):

<div align="center">

![Dạng sóng PWM 1 kHz ở 5 mức Duty từ 0 đến 100 phần trăm và hướng dẫn đo Oscilloscope](assets/ch08/fig_08_pwm_duty_levels_0_100.png)

*Hình 8.9 – Dạng sóng PWM `1 kHz` (`ARR = 999`) ở 5 mức Duty `0%–100%` (Active High) và hướng dẫn kiểm chứng cực tính trên Oscilloscope / Logic Analyzer (Lab 08E).*

</div>

```c
/* Ví dụ 8.1 (Cơ bản – dùng HAL_Delay dễ quan sát): Fade LED D1 trên PA6 */
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);

while (1) {
    for (uint16_t pulse = 0U; pulse <= 1000U; pulse += 20U) {
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, pulse);
        HAL_Delay(15U);                            /* Lưu ý: vòng lặp đang Blocking CPU */
    }
    for (int16_t pulse = 1000; pulse >= 0; pulse -= 20) {
        __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, (uint32_t)pulse);
        HAL_Delay(15U);
    }
}
```

> [!NOTE] **Hai điểm nâng cao cho bài Fade LED:**
> 1. **Cảm nhận độ sáng phi tuyến *(Đọc thêm)*:** Mắt người cảm nhận độ sáng theo quy luật phi tuyến nên tăng `CCR` đều từng bước thường trông gắt ở vùng sáng thấp. Trong kỹ thuật chiếu sáng, người ta dùng **Gamma Correction** (`D_corrected = D_input^γ`, với `γ` thường quanh `2,2`, tra bằng bảng mẫu đã tính sẵn) để hiệu ứng mịn hơn.
> 2. **Phiên bản Non-Blocking (kết nối Chương 5 & 7):** Thay vòng `for` + `HAL_Delay(15)` bằng kiểm tra `(HAL_GetTick() - prev_tick) >= 15U` kết hợp biến trạng thái tăng/giảm `pulse` để CPU đồng thời quét nút nhấn và chạy các tác vụ khác.

### 8.7.2 Phát PWM nhiều kênh độc lập Duty trên `TIM3` *(Bắt buộc)*

Với cùng một bộ đếm `TIM3` (`PSC = 83`, `ARR = 999` → chung tần số `1 kHz`), ta đặt Duty độc lập cho 3 kênh: `CH1` (`PA6`, LED D1 = `25%`), `CH2` (`PA7`, LED D3 = `50%`) và `CH4` (`PB1`, mạch đèn nền TFT nếu có cắm màn hình = `90%`). **Lưu ý cực tính:** mỗi kênh phải đặt `OCPolarity` theo đúng mạch điện tải của nó (không mặc nhiên dùng chung `TIM_OCPOLARITY_LOW` của LED D1/D3 cho tải ngoài trên `PB1`).

```c
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_2);
HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_4);

__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, 250U);  /* 25% @ 1 kHz */
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, 500U);  /* 50% @ 1 kHz */
__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_4, 900U);  /* 90% @ 1 kHz */
```

*(Câu hỏi kiểm tra nhanh: Nếu muốn `CH1` chạy `1 kHz` nhưng `CH2` chạy `2 kHz`, có làm được trên duy nhất `TIM3` bằng cách chỉ đổi `CCR` không? — **Không**, vì mọi kênh trên `TIM3` dùng chung `ARR`; phải tách sang một Timer thứ hai.)*

### 8.7.3 Phối màu LED RGB trên `TIM2` *(Bắt buộc / Mở rộng)*

Dùng `TIM2` (`PSC = 83`, `ARR = 999`, `1 kHz`) với `CH2–CH4` trên `PA1`, `PA2`, `PA3` (`AF1`) điều khiển ba nhánh Red, Green, Blue. **Kiểm tra an toàn mạch trước khi nối:** xác định module là **Common Cathode** (`TIM_OCPOLARITY_HIGH`) hay **Common Anode** (`TIM_OCPOLARITY_LOW`), bảo đảm mỗi nhánh màu có điện trở hạn dòng phù hợp (`220–330 Ω`) và **không nối LED RGB công suất trực tiếp vào chân GPIO** nếu dòng vượt khả năng chịu tải của chân (phải qua transistor/driver). Quy đổi tuyến tính từ thang màu `0..255` sang `0..1000`: `CCR = (Color × 1000) / 255` (ví dụ `255 → 1000`, `128 → 502`, `0 → 0`; thực hành tạo 6 màu cơ bản Đỏ, Xanh lá, Xanh dương, Vàng, Tím, Trắng và hiệu ứng chuyển vòng Đỏ → Xanh lá → Xanh dương).

```c
void Set_RGB_Color(uint8_t red, uint8_t green, uint8_t blue) {
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_2, ((uint32_t)red   * 1000U) / 255U);
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_3, ((uint32_t)green * 1000U) / 255U);
    __HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_4, ((uint32_t)blue  * 1000U) / 255U);
}
```

### 8.7.4 Điều khiển góc quay Servo SG90 *(Bắt buộc)*

Trong **Lab 08A**, ta chọn **`PC7` (`TIM3_CH2`, `AF2`)** làm phương án chính (`PSC = 83`, `ARR = 19 999` → `f_CNT = 1 MHz`, `T_PWM = 20 ms / 50 Hz`, nên `1 đơn vị CCR = 1 µs`). Hình 8.10 (trái) minh họa 3 độ rộng xung tham chiếu (`1,0 ms`, `1,5 ms`, `2,0 ms`). Vì dải xung thực tế có thể thay đổi giữa các servo (một số SG90 chạy `500–2 500 µs`), nên thiết kế hàm cấp thấp **`Servo_SetPulseUs()`** có chốt giới hạn để dễ hiệu chỉnh trước khi ánh xạ tuyến tính sang góc:

<div align="center">

![Xung điều khiển Servo SG90 chu kỳ 20 ms và sơ đồ tách nguồn công suất điều khiển động cơ DC qua cầu H](assets/ch08/fig_08_servo_and_hbridge_apps.png)

*Hình 8.10 – Tín hiệu điều khiển Servo SG90 chu kỳ `20 ms` (`50 Hz`, trái) và sơ đồ điều khiển động cơ DC qua mạch cầu H tách biệt tầng logic `3,3 V` với nguồn công suất ngoài nhưng nối chung GND (phải).*

</div>

```c
#define SERVO_MIN_US  1000U   /* Hiệu chỉnh theo từng servo thực tế (không ép quá giới hạn cơ khí) */
#define SERVO_MAX_US  2000U

void Servo_SetPulseUs(uint16_t pulse_us) {
    if (pulse_us < SERVO_MIN_US) { pulse_us = SERVO_MIN_US; }
    if (pulse_us > SERVO_MAX_US) { pulse_us = SERVO_MAX_US; }
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, pulse_us);
}

/* Ánh xạ tuyến tính giả định 0..180 độ -> SERVO_MIN_US..SERVO_MAX_US */
void Servo_SetAngle(uint8_t angle) {
    if (angle > 180U) { angle = 180U; }
    uint16_t pulse_us = (uint16_t)(SERVO_MIN_US +
                        ((uint32_t)angle * (SERVO_MAX_US - SERVO_MIN_US)) / 180U);
    Servo_SetPulseUs(pulse_us);
}
```

> [!WARNING] **An toàn nguồn điện cho Servo:**
> Cấp nguồn `5 V` ngoài có khả năng đáp ứng dòng đỉnh khởi động riêng cho Servo (không lấy từ chân `3,3 V` của STM32) và **bắt buộc nối chung GND** với Kit F4VE (kiểm tra đúng sơ đồ mạch cấp `5 V` của phiên bản Kit F4VE đang dùng trước khi đấu nối song song nguồn ngoài với cổng USB).

### 8.7.5 Điều tốc và đảo chiều động cơ DC qua cầu H *(Mở rộng)*

Trong mô hình lý tưởng, điện áp trung bình đặt lên động cơ có thể xấp xỉ bằng `V_tb ≈ V_nguồn × Duty Cycle`. Tuy nhiên, **tốc độ quay thực tế không tỷ lệ tuyến tính tuyệt đối với Duty** vì còn phụ thuộc sụt áp trên mạch cầu H, điện trở cuộn dây, sức điện động phản kháng (Back-EMF), tải cơ học, chế độ phanh/thả trôi và tần số PWM.

Sơ đồ nối tách nguồn logic (`3,3 V`: `PA8 / TIM1_CH1` điều tốc `ENA`, `PC0 / PC1` chọn chiều `IN1 / IN2`) với nguồn công suất ngoài được trình bày trên Hình 8.10 (phải). **Lưu ý bắt buộc:** bảng trạng thái `IN1`/`IN2`/`ENA` (Quay thuận, Quay nghịch, Phanh hãm, Thả trôi) và dòng chịu tải phụ thuộc vào **datasheet của từng IC cầu H cụ thể** (như `L298N` hay `L9110S`) và từng loại động cơ. Quy trình đổi chiều an toàn gồm 4 bước: **(1) giảm Duty về `0` → (2) chờ động cơ giảm tốc theo quán tính tải → (3) đổi chân chiều theo datasheet → (4) tăng Duty trở lại**.

```c
typedef enum { MOTOR_DIR_FWD = 0, MOTOR_DIR_REV } MotorDir_t;

void Motor_SetDuty(uint8_t duty_percent) {
    uint32_t arr = __HAL_TIM_GET_AUTORELOAD(&htim1);
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, PWM_DutyToCCR(arr, duty_percent));
}

void Motor_StopCoast(void) {                       /* Dừng thả trôi (theo bảng trạng thái L298N) */
    Motor_SetDuty(0U);
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0 | GPIO_PIN_1, GPIO_PIN_RESET);
}

void Motor_SetDirection(MotorDir_t dir) {          /* Chỉ gọi khi đã dừng hoặc giảm tốc an toàn */
    if (dir == MOTOR_DIR_FWD) {
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0, GPIO_PIN_SET);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_1, GPIO_PIN_RESET);
    } else {
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_0, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_1, GPIO_PIN_SET);
    }
}
```

### 8.7.6 Điều khiển Passive Buzzer phát nốt nhạc *(Mở rộng)*

Khác với Active Buzzer (tự dao động cố định khi cấp DC), **Passive Buzzer** cần sóng vuông PWM (`Duty = 50%`) trong đó **tần số PWM quyết định cao độ nốt nhạc** (`A4 = 440 Hz`, `C5 = 523 Hz`, `D5 = 587 Hz`, `E5 = 659 Hz`). Dùng `TIM4_CH4` trên `PB9` (`AF2`, `PSC = 83` → `f_CNT = 1 MHz`). Phiên bản dưới đây làm tròn số bước, **kiểm tra giới hạn 16-bit tránh tràn số** khi `freq_hz` quá cao hoặc quá thấp:

```c
#define TIM4_COUNTER_HZ  1000000U
#define TIM4_MAX_ARR     65535U

/* Giả định TIM4 đã khởi tạo PWM Mode 1, Active High, f_CNT = 1 MHz */
void Buzzer_PlayTone(uint32_t freq_hz) {
    if (freq_hz == 0U) {
        __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_4, 0U);  /* Tắt mức tích cực */
        return;
    }

    uint32_t period_ticks = (TIM4_COUNTER_HZ + (freq_hz / 2U)) / freq_hz;
    if ((period_ticks < 2U) || (period_ticks > (TIM4_MAX_ARR + 1U))) {
        return;                                            /* Bỏ qua tần số ngoài dải 16-bit */
    }

    uint32_t arr_value = period_ticks - 1U;
    uint32_t ccr_value = period_ticks / 2U;                /* Duty ≈ 50% */

    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_4, ccr_value);
    __HAL_TIM_SET_AUTORELOAD(&htim4, arr_value);
    __HAL_TIM_SET_COUNTER(&htim4, 0U);
}
```

**Tính sai số cao độ (ví dụ nốt `E5 = 659 Hz` ở `f_CNT = 1 MHz`):** `period_ticks = round(1 000 000 / 659) = 1 517` → `ARR = 1 516` → tần số thực `f_actual = 1 000 000 / 1 517 ≈ 659,19 Hz` → sai số `|659,19 − 659| / 659 × 100% ≈ 0,03%`. *(Lưu ý: Khi bật Preload cho `ARR`/`CCR`, cần đồng bộ cập nhật theo `UEV` và kiểm chứng chuyển nốt không sinh xung méo bằng Oscilloscope.)*

---

## 8.8 Hệ thống bài thực hành Output Compare & PWM (`Lab 08A – 08E` & Chuỗi `T8.1–T8.5`)

Để đánh giá trọn vẹn từ hiểu thanh ghi đến đo kiểm sóng thực tế, nội dung thực hành được phân cấp theo 5 mô-đun cốt lõi (Bảng 8.19; có thể gộp `08A–08C` trong phòng máy và triển khai chi tiết tại **Lab 08A**):

| Mô-đun Lab | Nội dung thực hành | Phương pháp | Sản phẩm kiểm chứng bắt buộc |
| :-: | :--- | :-: | :--- |
| **Lab 08A** *(T8.1–T8.3)* | **(1)** Chạy **OC Toggle** (`T8.1`) trên `PA6/PA7`; **(2)** PWM `1 kHz` LED D1 (`PA6`) với `CCR = 0, 250, 500, 750, 1000` (`T8.2–T8.3`) | CMSIS + HAL | Bảng tính `PSC/ARR/CCR`, quan sát đồng thời `CCR1`, `CNT`, dạng sóng `PA6` và độ sáng LED |
| **Lab 08B** | Tự viết cấu hình PWM `TIM3_CH1` (`PA6`) bằng thanh ghi (lập Bảng 8.20 trước khi viết mã) | **Bare-metal / CMSIS** | Mã thanh ghi không sao chép mù, đổi Duty lúc chạy không dừng Timer |
| **Lab 08C** *(T8.4–T8.5)* | Fade LED (`T8.4`) và PWM nhiều kênh trên `TIM3` (`D1 = 25%`, `D3 = 75%`, `T8.5`) | HAL | Bắt buộc rút ra kết luận: các kênh cùng Timer dùng chung `PSC`/`ARR` (cùng tần số) nhưng `CCR` độc lập (khác Duty) |
| **Lab 08D** | Điều khiển Servo SG90 (`PC7`, `50 Hz`) bằng 3 nút nhấn trên Kit F4VE | HAL | Nguồn 5 V riêng + GND chung, hiệu chỉnh dải xung an toàn thực tế |
| **Lab 08E** | Đo kiểm PWM trên **Oscilloscope / Logic Analyzer** (`PSC=83, ARR=999, CCR=250`) | Debugger + Thiết bị đo | Đo `T`, `f`, `T_active`, `HIGH`/`LOW` và phân biệt `CCxP = 0` vs `CCxP = 1` (Hình 8.9) |

*Bảng 8.19 – Hệ thống 5 mô-đun thực hành cốt lõi Chương 8 (`Lab 08A–08E`; động cơ DC & Buzzer là mô-đun mở rộng).*

**Bảng chuẩn bị thanh ghi bắt buộc trước khi lập trình Lab 08B (Bare-metal `TIM3_CH1`, `PA6`):**

| Thanh ghi | Bit / Giá trị cấu hình | Mục đích |
| :--- | :--- | :--- |
| `RCC->AHB1ENR` / `APB1ENR` | `GPIOAEN = 1`, `TIM3EN = 1` | Cấp xung nhịp cho `GPIOA` và `TIM3` |
| `GPIOA->MODER` / `AFR[0]` | `PA6 = 10b`, `AF2` (`0010b`) | Kết nối `PA6` sang `TIM3_CH1` |
| `TIM3->PSC` / `TIM3->ARR` | `83` / `999` | Tạo nhịp `1 MHz`, chu kỳ PWM `1 ms` (`1 kHz`) |
| `TIM3->CCMR1` | `CC1S = 00b`, `OC1M = 110b`, `OC1PE = 1` | Output, PWM Mode 1, bật đệm Preload `CCR1` |
| `TIM3->CCER` | `CC1E = 1`, `CC1P = 1` | Bật ngõ ra Kênh 1, cực tính Active-Low cho LED D1 |
| `TIM3->CCR1` / `TIM3->CR1` | `500` / `ARPE = 1`, `CEN = 1` | Duty `50%`, bật Preload `ARR`, phát `UG` → xóa `UIF` → chạy |

*Bảng 8.20 – Bảng lập kế hoạch thanh ghi trước khi viết mã Bare-metal trong Lab 08B.*

> [!NOTE] **Tài liệu Lab tiêu chuẩn:**
> Xem **[Lab 08A: Phát xung PWM điều khiển LED và Servo SG90](../Thuc_Hanh/Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md)** để thực hành trọn bộ quy trình thiết kế PWM `1 kHz` và `50 Hz` trên Kit F4VE và đo kiểm trên Oscilloscope.

---

## 8.9 Tổng kết và lỗi thường gặp

### 8.9.1 Tóm tắt kiến thức cốt lõi

1. **Khối CCU có 3 chức năng** (Input Capture, Output Compare, PWM Generation); `One-Pulse Mode` là chế độ cấp Timer (`CR1.OPM`), không phải chế độ thứ tư của CCU.
2. **Công thức PWM căn cạnh (đếm lên):** `f_PWM = TIMCLK / ((PSC + 1)(ARR + 1))`, `D = CCR / (ARR + 1) × 100%`. Muốn đạt `100%` bằng `CCR = ARR + 1`, giá trị `ARR + 1` phải biểu diễn được trong độ rộng thanh ghi `CCR` (tránh `ARR = 65 535` trên Timer 16-bit).
3. **Xung nhịp `TIMCLK`:** Ở cấu hình chuẩn của giáo trình (`HCLK = 168 MHz`), APB1 Timers nhận `84 MHz` và APB2 Timers nhận `168 MHz` — luôn kiểm tra `RCC->CFGR` theo cấu hình thực tế của dự án.
4. **Tách bạch Mode và Cực tính:** `OCxM` chọn khi nào ở mức tích cực (`PWM1`: `CNT < CCR`), `CCxP` chọn mức tích cực là `3,3 V` (`0`) hay `0 V` (`1`). Với LED Sink (`PA6`, `PA7`), chọn `PWM1 + CCxP = 1` để `CCR` lớn thì LED sáng hơn.
5. **Preload chống xung méo:** Bật `OCxPE` và `ARPE`; ở Bare-metal luôn phát `EGR.UG`, xóa `SR.UIF` rồi đặt `CNT = 0` trước khi bật `CEN`.
6. **PWM căn giữa:** Hỗ trợ trên `TIM1`, `TIM8`, `TIM2–TIM5`; với `ARR > 0`, `f_PWM = TIMCLK / (2 · ARR · (PSC + 1))`, `D_cơ bản = CCR / ARR`.
7. **Advanced Timer (`TIM1`, `TIM8`):** Cần kiểm tra `MOE` trong `TIMx_BDTR` và trạng thái bảo vệ `Break`.
8. **Dùng chung Timer:** Các kênh trên cùng một Timer dùng chung `PSC` và `ARR` nên luôn **cùng tần số**, chỉ khác **Duty Cycle**.
9. **Ưu thế PWM phần cứng:** Timer tự tạo từng cạnh xung bằng phần cứng, giảm jitter so với tạo xung bằng vòng lặp phần mềm; CPU chỉ tham gia khi khởi tạo hoặc cập nhật `CCR`/`ARR`.

### 8.9.2 Bảng tổng hợp 10 lỗi thường gặp và cách khắc phục

| Hiện tượng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| **Không có xung PWM trên chân** | Chưa bật clock, sai `MODER`/`AFR`, chưa bật `CCxE`/`CEN`, hoặc `TIM1`/`TIM8` chưa bật `MOE` / bị Break | Kiểm tra `MODER`, `AFR`, `CCER`, `CR1`, `BDTR` trên Debugger |
| **Có xung nhưng LED sáng ngược hoặc không sáng** | Sai cực tính `CCxP` hoặc đấu sai chân LED Sink | Đặt `TIM_OCPOLARITY_LOW` (`CCxP = 1`) cho LED D1/D3 |
| **Duty đo trên Oscilloscope ngược với tính toán** | Nhầm tỷ lệ mức `HIGH` với tỷ lệ mức `Active` khi dùng `CCxP = 1` | Đo thời gian mức `LOW` khi `CCxP = 1` (hoặc tính `100% − %HIGH`) |
| **Tần số đo sai lệch gấp đôi** | Lấy `PCLK` thay vì `TIMCLK = 2 × PCLK` | Kiểm tra `RCC->CFGR` và tính lại `PSC`/`ARR` |
| **Xung bị méo khi đổi Duty lúc chạy** | Chưa bật `OCxPE` nên `CCR` mới tác động ngay giữa chu kỳ | Bật `OCxPE = 1` (và `ARPE = 1` khi đổi `ARR`) |
| **Đổi tần số kênh này làm kênh kia đổi theo** | Hai kênh cùng thuộc một Timer dùng chung `ARR` | Tách hai tải khác tần số sang hai Timer độc lập |
| **Duty không đạt trọn `100%`** | Chặn `CCR <= ARR` hoặc chọn `ARR = 65 535` trên Timer 16-bit | Chọn `ARR < 65 535` và cho phép nạp `CCR = ARR + 1` |
| **Servo rung, giật hoặc nóng** | Nguồn 5 V sụt áp, thiếu GND chung, tần số sai `50 Hz`, vượt giới hạn cơ khí | Cấp nguồn 5 V riêng, nối chung GND, hiệu chỉnh `SERVO_MIN/MAX_US` |
| **Buzzer sai cao độ hoặc im tiếng** | Sai `ARR`/`TIMCLK`, tràn phép chia hoặc chưa đồng bộ `ARR`/`CCR`/`CNT` | Dùng hàm `Buzzer_PlayTone()` có kiểm tra biên và đo lại tần số |
| **Động cơ DC không đảo chiều đúng** | Không khớp bảng trạng thái (Truth Table) của IC cầu H đang dùng | Tra đúng datasheet `L298N`/`L9110S` và giảm Duty về `0` trước khi đổi chiều |

*Bảng 8.21 – Tổng hợp 10 lỗi kỹ thuật thường gặp khi thiết kế, lập trình và đo kiểm PWM.*

---

## 8.10 Câu hỏi ôn tập và bài tập

### A. Câu hỏi trắc nghiệm

**Câu 1.** Trong PWM Mode 1, `CCxP = 0`, `ARR = 999`, `CCR = 250`. Tại thời điểm `CNT = 600`, chân vật lý ở mức:  
A. `HIGH` | B. `LOW` | C. `Hi-Z` | D. Không xác định

**Câu 2.** Với `ARR = 999` (PWM Mode 1, đếm lên), giá trị `CCR` nhỏ nhất để Duty đạt đúng `100%` là:  
A. `999` | B. `1000` | C. `500` | D. `0`

**Câu 3.** `TIM3` (`TIMCLK = 84 MHz`), `PSC = 83`, `ARR = 19 999`. Tần số xung PWM là:  
A. `1 kHz` | B. `50 Hz` | C. `100 Hz` | D. `20 Hz`

**Câu 4.** Chân `PA6` kết nối với `TIM3_CH1` theo mã Alternate Function nào?  
A. `AF1` | B. `AF2` | C. `AF3` | D. `AF7`

**Câu 5.** Bit `OCxPE = 1` trong `TIMx_CCMRx` có tác dụng gì?  
A. `CCR` mới tác động ngay lập tức | B. `CCR` mới giữ ở Preload và chỉ chuyển sang tầng hoạt động khi có `UEV` | C. Bật ngắt CC | D. Đảo cực tính

**Câu 6.** Để LED D1 (Active-Low trên `PA6`) sáng hơn khi `CCR1` tăng (PWM Mode 1), cần đặt:  
A. `TIM_OCPOLARITY_HIGH` | B. `TIM_OCPOLARITY_LOW` | C. `CC1E = 0` | D. `MOE = 0`

**Câu 7.** Khi gọi `HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1)` trên `TIM1` (không bị Break chặn):  
A. Phải tự bật `MOE` bằng tay | B. Thư viện HAL tự động bật `MOE` cho `TIM1` | C. Chỉ bật `MOE` khi Active-Low | D. Chỉ bật `MOE` khi dùng ngắt

**Câu 8.** PWM căn giữa (`Center-aligned`), `ARR = 1 000`, `f_CNT = 1 MHz`. Tần số xung PWM là:  
A. `1 kHz` | B. `500 Hz` | C. `2 kHz` | D. `250 Hz`

**Câu 9.** Khi tăng giá trị `CCR1` nhưng giữ nguyên `PSC` và `ARR`, đại lượng nào thay đổi?  
A. Tần số PWM | B. Chu kỳ PWM | C. Duty Cycle của riêng Kênh 1 | D. Tần số `TIMCLK`

**Câu 10.** Hai kênh PWM trên cùng một Timer có thể phát hai tần số khác nhau chỉ bằng cách thay đổi hai giá trị `CCR` không?  
A. Có | B. Không, vì hai kênh dùng chung `PSC` và `ARR` | C. Có nếu bật `OCxPE` | D. Có nếu chọn PWM Mode 2

**Câu 11.** Khi cấu hình `PWM Mode 1` và `CCxP = 1`, trong khoảng `CNT < CCR` chân vật lý ở mức điện áp nào?  
A. `HIGH` (`3,3 V`) | B. `LOW` (`0 V`) | C. Trôi nổi | D. Phụ thuộc `ARR`

**Câu 12.** Trong chương trình phát PWM chuẩn, CPU có phải chạy lệnh đảo GPIO ở từng chu kỳ để tạo cạnh xung không?  
A. Có, trong vòng `while (1)` | B. Có, trong `TIMx_IRQHandler()` | C. Không, mạch phần cứng Timer tự tạo cạnh xung | D. Chỉ khi dùng `TIM1`

**Câu 13 (OC Toggle).** Ở chế độ **OC Toggle (`OCxM = 011b`)**, `TIMCLK = 84 MHz`, `PSC = 83`, `ARR = 999` (đếm lên, mỗi chu kỳ khớp 1 lần). Tần số sóng vuông tại chân ngõ ra là:  
A. `1 kHz` | B. `500 Hz` | C. `250 Hz` | D. `2 kHz`

### B. Câu hỏi lý thuyết

1. **Câu 14:** Phân biệt bản chất **Output Compare** và **PWM Generation**; giải thích vì sao PWM là một chế độ của Output Compare và vì sao `One-Pulse Mode` không phải chế độ thứ tư của CCU.
2. **Câu 15:** Giải thích sự khác biệt giữa **PWM Mode 1/2 (`OCxM`)** và **cực tính (`CCxP`)**. Tại `CNT = 100`, `CCR = 200`, xác định mức điện áp chân cho: (a) `PWM Mode 1, CCxP = 0`; (b) `PWM Mode 2, CCxP = 1`.
3. **Câu 16:** Giải thích tác dụng của Preload cho `ARR` (`ARPE`) và `CCR` (`OCxPE`); điều gì xảy ra nếu đổi `CCR` giữa chu kỳ khi `OCxPE = 0`?
4. **Câu 17:** Giải thích vì sao các kênh trên cùng một Timer luôn có cùng tần số PWM và vì sao PWM phần cứng ít jitter hơn tạo xung bằng vòng lặp phần mềm.
5. **Câu 18:** Trình bày quy trình kiểm tra từng thanh ghi khi `TIM3` hoặc `TIM1` đã bật `CEN = 1` nhưng chân GPIO vẫn không xuất hiện xung PWM.

### C. Bài tập tính toán

1. **Bài 1 (Thiết kế cơ bản):** Tính `PSC` và `ARR` để `TIM3` (`84 MHz`) xuất PWM `1 kHz` với độ phân giải đúng `1 000` bước (`0,1%`/bước).
2. **Bài 2 (Đánh đổi tần số – độ phân giải):** Cho `TIM3` (`84 MHz`), yêu cầu tạo PWM **`20 kHz`** với độ phân giải **ít nhất `1 000` bước**. Tìm một cặp `PSC`, `ARR` phù hợp và tính số bước đạt được.
3. **Bài 3 (Phân biệt thời gian `HIGH`/`LOW` theo cực tính):** Cho `TIM3` (`84 MHz`), `PSC = 83`, `ARR = 999`, `CCR = 300`, `PWM Mode 1`. Tính: `f_PWM`, `T_PWM`, `T_active`, `T_inactive`, thời gian mức `HIGH`/`LOW` khi `CCxP = 0` và khi `CCxP = 1`.
4. **Bài 4 (LED Sink Kit F4VE):** Để LED D1 (`PA6`) sáng `80%` trong `PWM Mode 1` (`ARR = 999`), chọn `CC1P` và giá trị `CCR1` bằng bao nhiêu?
5. **Bài 5 (Servo SG90):** Với `TIM3` (`84 MHz`), tính `PSC`, `ARR` (`50 Hz`) và `CCR` cho góc `45°` (giả định dải tuyến tính `1 000–2 000 µs` cho `0°–180°`).
6. **Bài 6 (Buzzer & sai số tần số):** Với `f_CNT = 1 MHz`, tính `ARR`, tần số thực tế và phần trăm sai số khi phát nốt `E5 = 659 Hz`.
7. **Bài 7 (LED RGB):** Tính `CCR` 3 kênh (`ARR = 999`) để tạo màu cam `(R, G, B) = (255, 128, 0)`.
8. **Bài 8 (OC Toggle đa tần số):** Cho `TIM3` (`84 MHz`), `PSC = 8399`, `ARR = 0xFFFF` ở chế độ OC Toggle. Tính `Δ_ticks` cần cộng dồn sau mỗi lần khớp để kênh xuất xung vuông tần số **`4 Hz`**.
9. **Bài 9 (Center-aligned – Mở rộng):** Với `TIM1` (`168 MHz`), PWM căn giữa `20 kHz`, `PSC = 0`, tính `ARR` và `CCR` cho Duty `25%`.

### D. Bài tập lập trình

1. **Bài TK1 (Hai LED sáng chéo trên `TIM3`):** Điều khiển `LED D1` (`PA6`, `TIM3_CH1`) và `LED D3` (`PA7`, `TIM3_CH2`, cùng cấu hình `TIM_OCPOLARITY_LOW`) sáng chéo ngược nhau (`D1` tăng `0 → 1000`, `D3` giảm `1000 → 0`). Trả lời: khi D1 sáng cực đại thì D3 ở trạng thái nào? Hai kênh có cùng tần số không? Khi đổi `CCR1`/`CCR2`, `ARR` có đổi không?
2. **Bài TK2 (Chỉnh độ sáng bằng 3 nút nhấn):** Nút `K1` (`PE3`) tăng Duty `10%`, `K0` (`PE4`) giảm `10%`, `WK_UP` (`PA0`) đặt `50%`. *(Mức cơ bản: đọc nút Polling + debounce `20 ms`; Mức nâng cao: dùng chống dội Non-Blocking bằng `HAL_GetTick()` và máy trạng thái nhấn/nhả không chặn CPU).*
3. **Bài TK3 (Điều khiển Servo SG90 bằng nút nhấn):** Dùng `K1` (`+10°`), `K0` (`-10°`), `WK_UP` (`90°`) điều khiển Servo trên `PC7` (`TIM3_CH2`), áp dụng hàm `Servo_SetPulseUs()` có hiệu chỉnh giới hạn an toàn trên servo thực tế và kiểm chứng xung bằng Oscilloscope.
4. **Bài TK4 *(Mở rộng / Tự chọn)* – Phát gam Đô trưởng trên Passive Buzzer (`PB9`):** Dùng hàm `Buzzer_PlayTone()` an toàn ở Mục 8.7.6 phát 8 nốt `C5..C6` (`300 ms`/nốt) khi nhấn `K1`, đồng thời đo lại tần số thực tế phát ra trên Oscilloscope.

*(Bài toán đọc chiết áp qua ADC điều khiển độ sáng LED / góc Servo sẽ triển khai ở Chương 10 sau khi học ADC.)*

### 8.10.1 Đáp án và hướng dẫn giải ngắn gọn

- **Phần A (Trắc nghiệm):** `1-B`, `2-B`, `3-B`, `4-B`, `5-B`, `6-B`, `7-B`, `8-B`, `9-C`, `10-B`, `11-B`, `12-C`, `13-B`.
- **Phần B (Lý thuyết — ý chính):**
  - *Câu 14:* OC tạo sự kiện/đổi mức tại mốc khớp `CNT == CCR`; PWM là chế độ của OC tạo sóng vuông tuần hoàn mỗi chu kỳ `ARR`. `OPM` là chế độ dừng sau 1 xung của toàn Timer (`CR1.OPM`).
  - *Câu 15:* Tại `CNT = 100 < CCR = 200`: (a) `PWM1` → Active → `CCxP = 0` → **`HIGH`**; (b) `PWM2` → Inactive → `CCxP = 1` → **`HIGH`**.
  - *Câu 16:* `OCxPE = 1` và `ARPE = 1` giúp cập nhật đồng bộ tại `UEV`; nếu `OCxPE = 0` và `CNT` đã vượt `CCR` mới, điểm chuyển mức bị bỏ lỡ tạo xung kéo dài bất thường.
  - *Câu 17:* Cùng Timer dùng chung `PSC` và `ARR`. Mạch phần cứng Timer tạo cạnh xung theo clock thạch anh nên không bị lệch pha bởi tải vòng lặp hay độ trễ ISR.
  - *Câu 18:* Kiểm tra tuần tự: `RCC->AHB1ENR/APBxENR`, `GPIO->MODER/AFR`, `TIMx->PSC/ARR`, `CCMRx` (`CCxS=00`, `OCxM=110/111`), `CCER` (`CCxE=1`), `CR1` (`CEN=1`), và với `TIM1/8` kiểm tra `BDTR.MOE = 1` cùng trạng thái chân `Break`.
- **Phần C (Tính toán — kết quả chuẩn):**
  - *Bài 1:* `ARR = 999`, `PSC = 83`.
  - *Bài 2:* `(PSC + 1)(ARR + 1) = 84 000 000 / 20 000 = 4 200`. Chọn `PSC = 3` (`÷ 4`) → `ARR + 1 = 1 050` → **`ARR = 1 049`** (đạt `1 050` bước `≥ 1 000`).
  - *Bài 3:* `f_PWM = 1 kHz`, `T_PWM = 1 ms`, `T_active = 300 µs`, `T_inactive = 700 µs`. Với `CCxP = 0`: `HIGH = 300 µs`, `LOW = 700 µs`; với `CCxP = 1`: **`LOW = 300 µs`, `HIGH = 700 µs`**.
  - *Bài 4:* `CC1P = 1` (`TIM_OCPOLARITY_LOW`), `CCR1 = 800`.
  - *Bài 5:* `PSC = 83`, `ARR = 19 999`, `CCR = 1 250` (`1 250 µs`).
  - *Bài 6:* `ARR = 1 516`, `f_actual = 1 000 000 / 1 517 ≈ 659,19 Hz`, sai số `≈ 0,03%`.
  - *Bài 7:* `CCR2 = 1 000` (Red), `CCR3 = 502` (Green), `CCR4 = 0` (Blue).
  - *Bài 8:* `f_CNT = 10 kHz`; `Δ_ticks = f_CNT / (2 × f_Toggle) = 10 000 / (2 × 4) = 1 250` ticks.
  - *Bài 9:* `ARR = 168 000 000 / (2 × 20 000) = 4 200`; `CCR = 4 200 × 0,25 = 1 050`.

---

## 8.11 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual Rev 21 (June 2024)*: Section 17.3.10 & 17.4.18 (Advanced-control timers `TIM1`/`TIM8` – PWM mode, `TIMx_BDTR`, `MOE`), Section 18.3.10 & 18.4.7–18.4.9 (General-purpose timers `TIM2–TIM5` – PWM mode, `TIMx_CCMR1/2`, `TIMx_CCER`, `TIMx_CCRx`, Figure 160, 161, 164, 165).
2. STMicroelectronics, *STM32F407xx Datasheet (STM32F407VET6, LQFP100)*: Table 9 – *Alternate function mapping*.
3. STMicroelectronics, *UM1725 User Manual* & *STM32CubeF4 MCU Package (`v1.27.x / v1.28.x`)* — `stm32f4xx_hal_tim.c/.h`.
4. Sơ đồ nguyên lý Kit STM32F407VET6 (F4VE): `LED D1` (`PA6`), `LED D3` (`PA7`) Active-Low; `WK_UP` (`PA0`), `K0` (`PE4`), `K1` (`PE3`); chân ngoại vi onboard (`PB0` Flash `/CS`, `PB1` nền TFT, `PB8` nRF24L01 `IRQ`, bus FSMC TFT).

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> Xem **[Lab 08A: Phát xung PWM điều khiển LED và Servo SG90](../Thuc_Hanh/Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md)** để thực hành toàn bộ quy trình thiết kế xung PWM `1 kHz` và `50 Hz`, hiệu chỉnh Servo thực tế và đo kiểm dạng sóng trên Oscilloscope.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 7: Bộ định thời Timers (Cơ bản, Đa năng, Bộ đếm Counter)](Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 9: Input Capture và Đo lường Tín hiệu →](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_08 #pwm #timer #capture_compare #fade_led #servo #motor_control


---

<!-- Nguồn: Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 8: Output Compare và Điều chế độ rộng xung (PWM)](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger →](Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md)

---

# Chương 9: Input Capture và Đo lường Tín hiệu


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Hoàn thiện mảnh ghép cuối cùng của cụm mô-đun **Timer (Chương 7 – Chương 8 – Chương 9)**, chương này tập trung trọn vẹn vào nhánh đầu vào **Vùng D (Input Capture)** của khối Capture/Compare trên STM32F407VET6. Nội dung trả lời một câu hỏi xuyên suốt: *vi điều khiển xác định chính xác thời điểm xuất hiện cạnh tín hiệu bên ngoài như thế nào và sử dụng các giá trị bộ đếm chốt được để đo chu kỳ, tần số, độ rộng xung và hệ số đầy (`Duty Cycle`) ra sao?* Chương bao gồm cấu trúc 4 tầng xử lý ngõ vào (`ICxF`, `CCxP/CCxNP`, `ICxPSC`, chốt `CCRx` và cờ `CCxIF`/`CCxOF`), thuật toán đo và xử lý tràn bộ đếm (phân biệt `ARR = 65 535` với `ARR` tùy chỉnh), đánh giá sai số lượng tử hóa và giới hạn đo thực tế, chế độ mở rộng **PWM Input Mode**, lập trình thống nhất bằng **CMSIS** và **HAL** trên cùng bài toán đo `TIM3_CH1` (`PC6`), quy trình kiểm chứng **Debugger (`D9.1–D9.6`)** và **bài tập tích hợp cuối cụm Timer (`TIM4` phát PWM → `TIM3` đo lại)**.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, sinh viên có thể:
> 1. Giải thích bản chất **Input Capture** (ghi nhận thời điểm cạnh tín hiệu bằng phần cứng) và phân biệt rõ chiều dòng dữ liệu của `TIMx_CCRx` giữa **Output Compare** (Chương 8) và **Input Capture** (Chương 9).
> 2. Trình bày vai trò 4 tầng xử lý ngõ vào (`ICxF`, `CCxP/CCxNP`, `ICxPSC`, chốt `CCRx`), phân biệt rõ **`PSC` – `ICxPSC` – `ICxF`** và phân biệt **Timer Overflow (`UIF`)** với **Input Overcapture (`CCxOF`)**.
> 3. Tính đúng chu kỳ, tần số, độ rộng xung (`T_HIGH`) và `Duty Cycle` từ các mốc chụp `CCRx`, xử lý đúng tràn bộ đếm cho cả trường hợp `ARR = 65 535`, `ARR` tùy chỉnh và tràn nhiều lần; đánh giá được độ phân giải, độ chính xác và phạm vi đo.
> 4. Tự cấu hình Input Capture bằng thanh ghi **CMSIS** và thư viện **STM32Cube HAL** (cả Polling và Interrupt), kiểm chứng `CNT`, `CCR1`, `SR` (`CC1IF`, `CC1OF`) trên **Debugger**.
> 5. Thực hiện bài tích hợp **hai Timer (`TIM4` phát PWM → `TIM3` đo bằng Input Capture)** trên Kit F4VE và hiểu nguyên lý **PWM Input Mode** ở mức mở rộng.

> [!NOTE] **Nhắc lại kiến thức nền (Chương 7 & Chương 8 – không giảng lại)**
> - **Chương 7 (Thước đo thời gian – Time-Base):** Với cấu hình chuẩn `TIM3` trên bus APB1 (`TIMCLK = 84 MHz`), đặt `PSC = 83` tạo nhịp đếm `f_CNT = 1 MHz` (`1 tick = 1 µs`); sự kiện tràn tạo `Update Event (UEV)` và cờ `UIF`. Xem chi tiết quy tắc `TIMCLK`, `PSC`, `ARR` tại Chương 7 (Mục 7.1.2 & 7.3.6).
> - **Chương 8 (Tạo tín hiệu đầu ra – Output Compare & PWM):** Phần mềm nạp mốc vào `CCRx`, bộ so sánh đối chiếu `CNT` với `CCRx` để phát xung ra chân GPIO. Trong Chương 9, ta không dạy lại lý thuyết tạo PWM mà sử dụng trực tiếp tín hiệu PWM từ Chương 8 làm nguồn chuẩn để kiểm chứng phép đo.
> - **Chương 4 & 6:** Cấu hình chân GPIO ở chế độ **Alternate Function (`AF`)** và quy trình xử lý ngắt NVIC (giữ ISR ngắn gọn, đẩy tính toán/hiển thị về `main()`).

---

## 9.1 Tổng quan về Input Capture

### 9.1.1 Nguyên lý Input Capture

Trong nhiều bài toán kỹ thuật điện tử — như đo tốc độ quay, đo tần số nguồn xung, giải mã độ rộng xung điều khiển hay kiểm tra dạng sóng PWM — vi điều khiển cần biết **khoảng thời gian giữa các lần chuyển trạng thái của một tín hiệu số đưa vào từ bên ngoài**.

Nếu dùng CPU chạy vòng lặp phần mềm liên tục đọc chân GPIO để ghi nhận thời điểm tín hiệu đổi mức, kết quả đo sẽ chịu sai lệch lớn do thời gian thực thi lệnh, mức tối ưu trình biên dịch và các ngắt khác chen ngang. **Input Capture** giải quyết triệt để vấn đề này bằng phần cứng: bộ đếm `TIMx_CNT` chạy đều như một đồng hồ bấm giờ chuẩn, và ngay khi xuất hiện cạnh tín hiệu hợp lệ trên chân ngõ vào `TIx`, mạch phần cứng tự động chốt giá trị tức thời của `TIMx_CNT` vào thanh ghi `TIMx_CCRx`.

> [!IMPORTANT] **Input Capture đo thời gian sự kiện, không đo điện áp:**
> Input Capture chỉ tiếp nhận **tín hiệu số logic (`0 V` / `3,3 V`)** qua bộ đệm Schmitt Trigger của chân GPIO để ghi nhận **thời điểm xuất hiện cạnh chuyển mức**. Khối này không đo trực tiếp biên độ điện áp tương tự (việc đo điện áp thuộc về bộ chuyển đổi ADC ở Chương 10).

### 9.1.2 Vai trò của `TIMx_CNT` và `TIMx_CCRx`

Trên General-Purpose Timer (`TIM2–TIM5`), mỗi kênh đều có duy nhất một thanh ghi vật lý `TIMx_CCRx`, nhưng chiều chuyển giao dữ liệu đảo ngược hoàn toàn tùy theo cấu hình 2 bit `CCxS[1:0]` trong `TIMx_CCMRx`:
- Khi kênh cấu hình làm ngõ ra (`CCxS = 00b`, **Chương 8**): CPU ghi mốc so sánh vào `CCRx`; mạch so sánh liên tục đối chiếu `CNT` với `CCRx` để điều khiển chân I/O.
- Khi kênh cấu hình làm ngõ vào (`CCxS ≠ 00b`, **Chương 9**): phần cứng **tự động chốt giá trị `TIMx_CNT` vào `TIMx_CCRx`** khi sự kiện Capture hợp lệ được nhận diện sau chuỗi đồng bộ, lọc số và phát hiện cạnh. Lưu ý hai điểm kỹ thuật quan trọng:
  1. **Không khẳng định độ trễ vật lý luôn đúng 1 chu kỳ clock:** Do tín hiệu từ chân vật lý phải đi qua tầng đồng bộ hóa với xung clock Timer, bộ lọc số `ICxF` và mạch phát hiện cạnh trước khi kích hoạt chốt dữ liệu, độ trễ từ cạnh vật lý tới thời điểm chốt phụ thuộc vào cấu hình lọc và tần số lấy mẫu.
  2. **Không gọi `CCRx` là thanh ghi chỉ đọc một cách tuyệt đối:** Ở chế độ Input Capture, phần mềm thông thường chỉ đọc giá trị phần cứng đã chốt ra RAM; ý nghĩa và quyền thao tác trên `TIMx_CCRx` phụ thuộc hoàn toàn vào cấu hình hướng kênh (`CCxS`).

### 9.1.3 So sánh Input Capture và Output Compare

Chương 8 và Chương 9 cùng khai thác `TIMx_CNT` và `TIMx_CCRx`, nhưng là **hai hướng hoạt động ngược nhau** của khối Capture/Compare (Bảng 9.1 và Hình 9.1 – phần 1):

| Thành phần / Tiêu chí | Output Compare – Chương 8 (`CCxS = 00b`) | Input Capture – Chương 9 (`CCxS ≠ 00b`) |
| :--- | :--- | :--- |
| **Nguồn gây sự kiện** | Bộ đếm `TIMx_CNT` tăng đạt mốc so khớp `CCRx` | Cạnh chuyển mức hợp lệ của tín hiệu đầu vào `TIx` |
| **Vai trò của `CCRx`** | Chứa ngưỡng so sánh thời gian (do phần mềm đặt) | Chứa dấu thời gian (*timestamp*) thời điểm bắt giữ cạnh |
| **Thao tác chính lên `CCRx`** | Phần mềm (CPU) **ghi** vào `CCRx` | Phần cứng **ghi** `CNT → CCRx`; CPU **đọc** ra để tính |
| **Hướng dòng tín hiệu** | Nội bộ MCU → chân vật lý I/O | Chân vật lý I/O → thanh ghi `CCRx` → CPU |
| **Mục đích ứng dụng** | Phát tín hiệu (OC Toggle, tạo xung trễ, PWM) | Đo tín hiệu (chu kỳ, tần số, độ rộng xung, Duty Cycle) |

*Bảng 9.1 – Đối chiếu hai hướng hoạt động của kênh Capture/Compare giữa Chương 8 và Chương 9.*

---

## 9.2 Cấu trúc và nguyên lý hoạt động của Input Capture

### 9.2.1 Sơ đồ khối Input Capture

Tín hiệu số từ chân vật lý `TIx` (cấu hình GPIO ở chế độ Alternate Function) không kích hoạt chốt bộ đếm ngay lập tức mà đi qua **4 tầng xử lý phần cứng tuần tự** (Hình 9.1 – phần 2):

<div align="center">

![Đối chiếu hai hướng thanh ghi CCRx và chuỗi 4 tầng xử lý phần cứng của Input Capture](assets/ch09/fig_09_ic_4stage_pipeline.png)

*Hình 9.1 – Hai hướng hoạt động ngược nhau của thanh ghi `TIMx_CCRx` giữa Chương 8 và Chương 9 (trên) và chuỗi 4 tầng tiền xử lý phần cứng của nhánh Input Capture từ chân `TIx` đến `TIMx_CCRx` (dưới).*

</div>

Để đối chiếu chính xác với tài liệu phần cứng gốc **RM0090 Rev 21**, Hình 9.2 và Hình 9.3 trình bày tầng ngõ vào và mạch chính của Kênh 1. Khi đọc hai sơ đồ phức tạp này, sinh viên **chỉ cần lần theo đúng nhánh Input Capture**:
- Trên **Hình 9.2**: đi từ trái sang phải `TI1` → *Input Filter & Edge Detector* (`IC1F`, `CC1P/CC1NP`) → `TI1FP1` / `TI1FP2` → *Input Mux* (`CC1S`) → *Prescaler* (`IC1PSC`) → tín hiệu kích chốt `IC1PS`.
- Trên **Hình 9.3**: theo nhánh tín hiệu `IC1PS` đi vào khối *Capture/Compare 1 Register* để chép giá trị từ bus `Counter` (`TIMx_CNT`) vào `CCR1`, đồng thời dựng cờ `CC1IF` (hoặc `CC1OF` nếu xảy ra mất mẫu) và bỏ qua nhánh *Output Control* (đã học ở Chương 8).

<div align="center">

![Tầng tiền xử lý ngõ vào Kênh 1 khối Capture/Compare theo RM0090 Figure 159](assets/ch09/fig_159_cc_input_stage.png)

*Hình 9.2 – Sơ đồ tầng tiền xử lý ngõ vào Kênh 1 (`TI1 → IC1F → Edge Detector → CC1S → IC1PSC → IC1PS`) (Phỏng theo RM0090 Rev 21, Figure 159).*

</div>

<div align="center">

![Mạch chính Kênh 1 khối Capture/Compare theo RM0090 Figure 160](assets/ch09/fig_160_cc_main_circuit.png)

*Hình 9.3 – Sơ đồ mạch chính Kênh 1, tô sáng nhánh Input Capture chốt `CNT → CCR1` khi có xung `IC1PS` và quản lý cờ `CC1IF`/`CC1OF` (Phỏng theo RM0090 Rev 21, Figure 160).*

</div>

### 9.2.2 Tầng 1 – Bộ lọc số ngõ vào (`ICxF[3:0]`)

Tín hiệu từ dây dẫn hoặc cảm biến ngoài thường lẫn các gai nhiễu điện rất hẹp. Bộ lọc số lấy mẫu chân đầu vào theo tần số `f_sampling` (dẫn xuất từ xung nhịp nội `f_CK_INT` hoặc từ xung `f_DTS = f_CK_INT / CKD` trong `TIMx_CR1`) và chỉ công nhận sự chuyển trạng thái khi mức logic mới **duy trì ổn định liên tục qua `N` lần lấy mẫu**:

$$
T_{\text{filter}} \approx \frac{N}{f_{\text{sampling}}}
$$

Trong đó `N` là số mẫu liên tiếp yêu cầu và `f_sampling` là tần số lấy mẫu do mã 4 bit `ICxF[3:0]` (trong `TIMx_CCMRx`) cùng `CKD[1:0]` (trong `TIMx_CR1`) quy định theo bảng trong **RM0090 Rev 21 (Mục 18.4.7)** (xem bảng tra cứu ở Chương 7, Mục 7.8.3). Không đưa ra một con số thời gian lọc tối đa cố định khi chưa nêu rõ đồng thời `f_TIMCLK`, `CKD` và mã `ICxF`; sinh viên không cần học thuộc toàn bộ 16 tổ hợp `ICxF` mà cần biết tra bảng để chọn cấu hình phù hợp (ví dụ: `IC1F = 0011b` ứng với `f_sampling = f_CK_INT`, `N = 8` mẫu liên tiếp; tại `84 MHz` khoảng `8 / 84 MHz ≈ 95 ns`).

Cần phân biệt rạch ròi giữa **bộ lọc số Input Capture** và **chống dội phím cơ khí** (Bảng 9.2):

| Đặc điểm | Bộ lọc số Input Capture (`ICxF`) | Chống dội phím (*Debounce*) |
| :--- | :--- | :--- |
| **Mục đích** | Loại bỏ các biến động / gai nhiễu điện ngắn trên đường tín hiệu | Xác nhận trạng thái ổn định của tiếp điểm cơ khí |
| **Cách thực hiện** | Phần cứng lấy mẫu số và kiểm tra chuỗi `N` mẫu liên tiếp | Thường dùng phần mềm (trì hoãn/máy trạng thái) hoặc mạch RC ngoài |
| **Khoảng thời gian** | Rất ngắn, phụ thuộc `ICxF`, `CKD` và `TIMCLK` (thường từ chục ns đến vài chục µs) | Dài hơn nhiều (thường `10–50 ms` tùy thiết kế nút nhấn) |
| **Ứng dụng phù hợp** | Tín hiệu xung số, cảm biến, đường truyền dây dẫn | Nút nhấn cơ khí (`WK_UP`, `K0`, `K1`) |

*Bảng 9.2 – Phân biệt bộ lọc số Input Capture (`ICxF`) và kỹ thuật chống dội nút nhấn cơ khí.*

### 9.2.3 Tầng 2 – Mạch chọn sườn kích hoạt (`CCxP`, `CCxNP`) và Ánh xạ ngõ vào (`CCxS`)

Sau bộ lọc số, tín hiệu đi vào mạch chọn cực tính cạnh và bộ ghép kênh ánh xạ ngõ vào:
- **Ánh xạ ngõ vào (`CCxS[1:0]` trong `TIMx_CCMRx`):**
  - `01b` (**Direct**): Kênh 1 nhận trực tiếp từ chân `TI1` (`TI1FP1`), Kênh 2 nhận từ `TI2` (`TI2FP2`).
  - `10b` (**Indirect**): Kênh 1 nhận chéo từ chân `TI2` (`TI2FP1`), Kênh 2 nhận chéo từ chân `TI1` (`TI1FP2`) — đây là cơ sở phần cứng cho **PWM Input Mode** (Mục 9.4).
- **Chọn sườn kích hoạt (`CCxP`, `CCxNP` trong `TIMx_CCER`):** Bảng 9.3 áp dụng cho nhóm General-Purpose Timer `TIM2–TIM5` theo **RM0090 Rev 21 (Mục 18.4.9)** *(cần tra lại đúng bảng thanh ghi `CCER` nếu chuyển sang dòng Timer khác như `TIM9–TIM14`)*:

| `CCxNP` | `CCxP` | Sườn tín hiệu được chọn | Ý nghĩa chuyển mức điện áp |
| :-: | :-: | :--- | :--- |
| `0` | `0` | **Rising Edge** (Sườn lên) | Chuyển từ `LOW` (`0 V`) → `HIGH` (`3,3 V`) |
| `0` | `1` | **Falling Edge** (Sườn xuống) | Chuyển từ `HIGH` (`3,3 V`) → `LOW` (`0 V`) |
| `1` | `1` | **Both Edges** (Cả hai sườn) | Kích hoạt tại cả sườn lên và sườn xuống |

*Bảng 9.3 – Cấu hình chọn sườn Input Capture trên `TIM2–TIM5` (Nguồn: RM0090 Rev 21, Mục 18.4.9).*

> [!NOTE] **Liên hệ Chương 8 – Phân biệt cực tính điện áp và trạng thái thiết bị:**
> Sườn lên luôn là chuyển mức điện áp `LOW → HIGH` và sườn xuống luôn là `HIGH → LOW`. Tuy nhiên, cực tính điện áp này **không đồng nghĩa với trạng thái bật/tắt của thiết bị**. Ví dụ với LED D1 Active-Low trên Kit F4VE (Chương 8): thời gian LED sáng tương ứng khoảng điện áp ở mức **`LOW`** (từ sườn xuống tới sườn lên kế tiếp), không phải mức `HIGH`.

### 9.2.4 Tầng 3 – Bộ chia sự kiện đầu vào (`ICxPSC[1:0]`)

Trường `ICxPSC[1:0]` trong `TIMx_CCMRx` cho phép bỏ qua một số cạnh tín hiệu hợp lệ trước khi chốt `CNT` vào `CCRx`:
- `00b` (`DIV1`): Bắt giữ ở **mỗi** sườn hợp lệ (mặc định).
- `01b` (`DIV2`): Bắt giữ `1` lần sau mỗi **`2`** sườn hợp lệ.
- `10b` (`DIV4`): Bắt giữ `1` lần sau mỗi **`4`** sườn hợp lệ.
- `11b` (`DIV8`): Bắt giữ `1` lần sau mỗi **`8`** sườn hợp lệ.

Tuyệt đối không đánh đồng ba bộ phận dễ nhầm lẫn là **`PSC`**, **`ICxPSC`** và **`ICxF`** (Bảng 9.4):

| Thông số | Thanh ghi | Tác động thực tế trong phần cứng | Ví dụ minh họa (`TIMCLK = 84 MHz`, `f_in = 10 kHz`) |
| :-: | :-: | :--- | :--- |
| **`PSC`** | `TIMx_PSC` | Chia xung nhịp cấp cho **bộ đếm `TIMx_CNT`** (đổi độ phân giải `Δt`) | `PSC = 83` → `f_CNT = 1 MHz` (`1 tick = 1 µs`) |
| **`ICxPSC`** | `TIMx_CCMRx` | Chỉ định **số sự kiện đầu vào cần bỏ qua** trước mỗi lần Capture | `ICxPSC = DIV4` → chỉ chốt sau mỗi `4` chu kỳ vào (`ΔN` gấp `4` lần) |
| **`ICxF`** | `TIMx_CCMRx` | **Lọc nhiễu** các biến động ngắn để quyết định cạnh hợp lệ | `ICxF = 0011b` → cạnh phải ổn định qua `8` lần lấy mẫu mới hợp lệ |

*Bảng 9.4 – Phân biệt ba thông số `PSC`, `ICxPSC` và `ICxF` trong Input Capture.*

> [!WARNING] **Quy đổi chu kỳ khi dùng `ICxPSC > DIV1`:**
> Việc chọn `ICxPSC` (`DIV2`/`DIV4`/`DIV8`) phụ thuộc vào mục đích đo và năng lực xử lý ISR của hệ thống (không áp đặt cứng một ngưỡng tần số cố định nào). Khi dùng hệ số chia đầu vào `K ∈ {1, 2, 4, 8}`, hiệu số đếm `ΔN` giữa hai lần Capture liên tiếp tương ứng với **`K` chu kỳ** của tín hiệu vào, do đó tần số thực là `f_x = (K · f_CNT) / ΔN`.

### 9.2.5 Tầng 4 – Thanh ghi Capture (`TIMx_CCRx`) và các cờ trạng thái (`CCxIF`, `CCxOF`)

Khi có sườn kích hoạt hợp lệ sau `ICxPSC` (và bit cho phép kênh `CCxE = 1`):
1. Phần cứng tự động chép giá trị hiện tại của `TIMx_CNT` sang `TIMx_CCRx`.
2. Cờ **`CCxIF`** trong `TIMx_SR` được kéo lên `1` (và yêu cầu ngắt gửi tới NVIC nếu `CCxIE = 1`). Khi CPU **đọc thanh ghi `TIMx_CCRx`**, phần cứng tự động xóa cờ `CCxIF` về `0` (hoặc phần mềm xóa bằng cách ghi `0` vào bit `CCxIF`).
3. Nếu cờ **`CCxIF` vẫn đang bằng `1`** (CPU chưa kịp đọc dữ liệu mẫu trước) mà lại xuất hiện một sự kiện Capture mới, phần cứng ghi đè giá trị mới vào `TIMx_CCRx` và đồng thời dựng cờ báo mất mẫu **`CCxOF` (Capture/Compare Overcapture Flag)** trong `TIMx_SR` (`CCxOF` chỉ được xóa bằng phần mềm ghi `0` vào bit tương ứng).

> [!CAUTION] **Phân biệt hai hiện tượng hoàn toàn khác nhau: Timer Overflow (`UIF`) và Input Overcapture (`CCxOF`):**
> - **Timer Overflow (`TIMx_SR.UIF = 1`):** Bộ đếm `TIMx_CNT` đếm chạm giới hạn `ARR` rồi quay về `0` (thường xảy ra khi chu kỳ tín hiệu đo dài hơn một chu kỳ tràn của Timer).
> - **Input Overcapture (`TIMx_SR.CCxOF = 1`):** Phần mềm xử lý chậm hơn tốc độ xuất hiện cạnh tín hiệu đầu vào khiến mẫu `CCRx` cũ chưa kịp đọc đã bị sự kiện Capture mới ghi đè.

---

## 9.3 Phương pháp đo lường tín hiệu

Timer không trực tiếp đo "giây" hay "Hz" mà chỉ đếm **số bước xung nhịp (`ticks`)** của `TIMx_CNT`. Để chuyển các con số chốt được từ `TIMx_CCRx` thành thông số vật lý chính xác, ta đi theo 6 bước từ độ phân giải đến phân tích sai số.

### 9.3.1 Độ phân giải thời gian

Từ công thức Time-Base (Chương 7), tần số đếm và khoảng thời gian ứng với `1` bước đếm (`Δt`) là:

$$
f_{\text{CNT}} = \frac{F_{\text{TIMCLK}}}{\text{PSC} + 1}, \qquad \Delta t = \frac{1}{f_{\text{CNT}}} = \frac{\text{PSC} + 1}{F_{\text{TIMCLK}}}
$$

Với bộ thông số chuẩn xuyên suốt cụm Timer (`TIM3` trên APB1, `F_TIMCLK = 84 MHz`, `PSC = 83`):
- `f_CNT = 84 MHz / 84 = 1 MHz` → độ phân giải thời gian **`Δt = 1 µs`**.
- Với bộ đếm 16-bit chạy tự do (`ARR = 65 535 = 0xFFFF`), một chu kỳ tràn của Timer dài `T_overflow = 65 536 × 1 µs = 65,536 ms` (tần số thấp nhất đo trực tiếp trong tối đa 1 lần tràn vào khoảng `15,26 Hz`).

### 9.3.2 Đo chu kỳ và tần số

Cấu hình kênh bắt **sườn lên** (`Rising Edge`). Gọi `t₁` và `t₂` là hai giá trị đọc được từ `TIMx_CCRx` ở hai sườn lên liên tiếp (khi `ICxPSC = DIV1`). Số bước đếm `ΔN` giữa hai mốc chụp trong điều kiện bộ đếm tràn tối đa 1 lần là:

$$
\Delta N = (t_2 - t_1) \bmod (\text{ARR} + 1) = \begin{cases} t_2 - t_1, & t_2 \ge t_1 \\ (\text{ARR} + 1 - t_1) + t_2, & t_2 < t_1 \end{cases}
$$

Từ `ΔN`, tính trực tiếp chu kỳ `T_x` và tần số `f_x` của tín hiệu vào:

$$
T_x = \Delta N \times \Delta t = \frac{\Delta N \times (\text{PSC} + 1)}{F_{\text{TIMCLK}}}, \qquad f_x = \frac{1}{T_x} = \frac{F_{\text{TIMCLK}}}{\Delta N \times (\text{PSC} + 1)}
$$

### 9.3.3 Xử lý tràn bộ đếm (Phân biệt `ARR = 65 535` với `ARR` tùy chỉnh)

Đây là điểm rất hay nhầm lẫn khi viết mã C (Hình 9.4):

<div align="center">

![Đo chu kỳ, độ rộng xung, phân biệt tràn ARR 65535 với ARR tùy chỉnh và phân biệt Timer Overflow với Input Overcapture](assets/ch09/fig_09_ic_overflow_vs_overcapture.png)

*Hình 9.4 – Đo chu kỳ, độ rộng xung và quy tắc tính hiệu `ΔN` khi tràn `CNT` theo `ARR = 65 535` hay `ARR` tùy chỉnh (trên); phân biệt **Timer Overflow (`UIF`)** và **Input Overcapture (`CCxOF`)** (dưới).*

</div>

1. **Trường hợp 1 – Timer 16-bit chạy tự do hết tầm (`ARR = 65 535 = 0xFFFF`) và tràn tối đa 1 lần:** Vì `ARR + 1 = 65 536 = 2¹⁶`, phép trừ số nguyên không dấu 16-bit trong C **tự động thực hiện phép chia lấy dư modulo `65 536`**:
   ```c
   uint16_t delta = (uint16_t)(capture2 - capture1);
   ```
   *Ví dụ:* `capture1 = 65 000`, `capture2 = 100` → `(uint16_t)(100U - 65000U) = 636` ticks (đúng bằng `(65 536 − 65 000) + 100`).
2. **Trường hợp 2 – `ARR` tùy chỉnh (ví dụ `ARR = 9 999`, tràn tối đa 1 lần):** Phép trừ `uint16_t` **KHÔNG còn tự modulo `10 000`** — dùng ép kiểu `(uint16_t)(capture2 - capture1)` sẽ ra kết quả sai hoàn toàn! Bắt buộc viết rõ theo giá trị `ARR`:
   ```c
   uint32_t delta;
   if (capture2 >= capture1) {
       delta = capture2 - capture1;
   } else {
       delta = (arr_value + 1U - capture1) + capture2;
   }
   ```
3. **Trường hợp 3 – Khoảng đo dài hơn một chu kỳ tràn (tràn `≥ 2` lần):** Công thức modulo ở trên không còn đủ vì không biết bộ đếm đã quay vòng bao nhiêu lần. Khi đó phải bật thêm ngắt cập nhật (`UIE`) để tích lũy biến đếm số lần tràn `N_ovf` giữa hai cạnh (`ΔN_total = N_ovf × (ARR + 1) + t₂ − t₁`, cần xử lý cẩn thận trường hợp cạnh trùng gần thời điểm tràn) — hoặc đơn giản hơn là **tăng `PSC`** (hay chuyển sang Timer 32-bit `TIM2`/`TIM5`) để chu kỳ đo nằm gọn trong một chu kỳ tràn.

### 9.3.4 Đo độ rộng xung (`T_HIGH`)

Để đo thời gian mức cao của một xung bằng một kênh Capture duy nhất (kỹ thuật đổi cực tính trong phần mềm):
1. Khởi đầu kênh bắt **sườn lên**: khi bắt được sườn lên, lưu `t_rise = CCRx` rồi đổi ngay cực tính kênh sang bắt **sườn xuống** (`CCxP = 1`).
2. Khi bắt được **sườn xuống**, lưu `t_fall = CCRx`, tính `ΔN_HIGH` (áp dụng đúng quy tắc tràn Mục 9.3.3) rồi đổi lại bắt **sườn lên** (`CCxP = 0`) cho chu kỳ kế tiếp:

$$
T_{\text{HIGH}} = \Delta N_{\text{HIGH}} \times \Delta t
$$

*(Tương tự, nếu muốn đo thời gian mức thấp `T_LOW` — ví dụ đo thời gian sáng của LED Active-Low — ta bắt sườn xuống trước rồi đổi sang bắt sườn lên.)*

### 9.3.5 Tính Duty Cycle (Liên kết trực tiếp Chương 8 → Chương 9)

Cần phân biệt rõ ba đại lượng khi đo xung vuông:
- **Chu kỳ tín hiệu (`T_period`):** Khoảng thời gian giữa hai sườn lên liên tiếp.
- **Độ rộng xung mức cao (`T_HIGH`):** Khoảng thời gian từ sườn lên đến sườn xuống kế tiếp.
- **Hệ số đầy mức cao (`Duty Cycle`):** Tỷ lệ thời gian mức cao trên tổng chu kỳ:

$$
D\ (\%) = \frac{T_{\text{HIGH}}}{T_{\text{period}}} \times 100\% = \frac{\Delta N_{\text{HIGH}}}{\Delta N_{\text{period}}} \times 100\%
$$

**Ví dụ nối mạch từ Chương 8:** Dùng `TIM4` (Chương 8) phát xung PWM `1 kHz`, Duty `25%` (`Active High`), tức `T_period = 1 ms`, `T_HIGH = 250 µs`, `T_LOW = 750 µs`. Dùng `TIM3` đếm `1 MHz` (`1 µs/tick`) đo lại tín hiệu đó:
- `ΔN_period = 1 000` ticks, `ΔN_HIGH = 250` ticks → `f = 1 000 000 / 1 000 = 1 000 Hz`, `D = (250 / 1 000) × 100% = 25%`.

### 9.3.6 Sai số và phạm vi đo

Vì bộ đếm rời rạc theo từng nhịp `Δt`, hai mốc chốt liên tiếp có thể sai lệch lượng tử hóa cỡ `±1` tick, dẫn đến mô hình **ước lượng sai số lượng tử hóa tương đối**:

$$
\varepsilon_{\text{quantization}} \approx \frac{1}{\Delta N}
$$

| Tần số tín hiệu vào (`f_CNT = 1 MHz`, `PSC = 83`) | Số bước đếm `ΔN` | Ước lượng sai số lượng tử hóa `≈ 1 / ΔN` | Nhận xét thiết kế |
| :-: | :-: | :-: | :--- |
| `100 Hz` | `10 000` | `≈ 0,01%` | Rất mịn, nằm gọn trong 16-bit (`< 65 536`) |
| `1 kHz` | `1 000` | `≈ 0,1%` | Tốt cho hầu hết bài thí nghiệm PWM |
| `10 kHz` | `100` | `≈ 1%` | Giảm `PSC` (tăng `f_CNT`) nếu cần mịn hơn |
| `100 kHz` | `10` | `≈ 10%` | Quá thô với `1 MHz` → cần giảm `PSC` (ví dụ `PSC = 0` → `84 MHz`) hoặc đo bằng phương pháp đếm xung trong cửa sổ thời gian (Chương 7) |

*Bảng 9.5 – Ước lượng sai số lượng tử hóa khi đo tần số ở nhịp đếm `f_CNT = 1 MHz`.*

> [!WARNING] **Độ phân giải `1 µs` KHÔNG đồng nghĩa độ chính xác tuyệt đối `1 µs`!**
> Công thức `1 / ΔN` chỉ mô tả **riêng sai số lượng tử hóa**, không phải giới hạn sai số tổng thể của phép đo. Sinh viên cần phân biệt **độ phân giải** (bước đếm nhỏ nhất `Δt`), **phạm vi đo** (dải chu kỳ đo được từ `PSC` và độ rộng `ARR`) và **độ chính xác thực tế**, vốn còn phụ thuộc 7 yếu tố:
> 1. Độ chính xác tần số thạch anh **HSE** (`±20–50 ppm`) và bộ tạo xung **PLL**.
> 2. Độ phân giải bước đếm `Δt` của Timer.
> 3. Độ trễ tầng đồng bộ và **bộ lọc số `ICxF`** ở ngõ vào.
> 4. Tần số và độ sạch (nhiễu, độ dốc sườn) của tín hiệu đầu vào.
> 5. Hiện tượng **Overcapture (`CCxOF`)** khi tốc độ cạnh vượt khả năng đáp ứng ISR.
> 6. Số lần tràn bộ đếm `CNT` trong khoảng đo.
> 7. Cách phần mềm thu thập, chia nguyên (làm tròn) và xử lý dữ liệu đo.

---

### 9.3.7 Giới hạn đo và cách diễn giải kết quả

Kết quả Input Capture là số đếm tại thời điểm cạnh đã qua đồng bộ hóa và bộ lọc đầu vào, không phải thời điểm analog tuyệt đối của cạnh tại đầu nối. Độ phân giải danh định phụ thuộc `f_CNT`; sai số còn chịu ảnh hưởng lượng tử hóa, sai số clock, bộ đồng bộ, cấu hình `ICxF`, jitter của nguồn tín hiệu và thời gian xử lý phần mềm.

- Nếu chỉ dùng hiệu modulo `(CCR2 - CCR1) mod (ARR + 1)`, thuật toán chỉ đủ khi biết chắc khoảng đo không chứa quá một lần tràn (hoặc đã có cách xác định số lần tràn).
- Nếu có thể xảy ra nhiều lần tràn, phải mở rộng bộ đếm bằng cách theo dõi Update Event và xử lý thứ tự cạnh–tràn một cách nhất quán; không cộng số lần tràn một cách ngây thơ khi cạnh capture nằm sát thời điểm overflow.
- `CCxOF` báo dữ liệu capture trước chưa được phần mềm tiêu thụ thì sự kiện mới đã đến; mẫu cũ có thể đã bị ghi đè. Khi thấy cờ này, phải đánh dấu phép đo không hợp lệ hoặc xử lý theo chiến lược thu thập phù hợp.
- Bộ lọc `ICxF` làm tăng độ trễ phát hiện cạnh và có thể loại bỏ xung hẹp. Chọn cấu hình lọc theo tần số, độ rộng xung tối thiểu và nhiễu dự kiến; không chọn giá trị lọc lớn nhất theo thói quen.

Khi kiểm chứng bằng Debugger, tránh dừng tại breakpoint trong lúc tín hiệu đang chạy nhanh: Timer có thể tiếp tục đếm và phát sinh overcapture. Ưu tiên quan sát buffer/biến sau khi hoàn tất một cửa sổ đo hoặc dùng logic analyzer/oscilloscope để đối chiếu độc lập.


## 9.4 Chế độ PWM Input Mode *(Nội dung mở rộng — Tầng nâng cao)*

Phương pháp đổi cực tính `CCxP` trong ngắt (Mục 9.3.4) rất dễ hiểu ở mức nền tảng, nhưng nếu xung quá hẹp hoặc tần số cao, CPU có thể vào ISR trễ hơn độ rộng xung và bỏ lỡ cạnh xuống. **PWM Input Mode** là một cấu hình đặc biệt của Input Capture dùng **đúng 1 chân vật lý** nhưng kết hợp **2 kênh Capture nội bộ** và **Slave Reset Mode** để phần cứng tự động đo đồng thời cả chu kỳ lẫn độ rộng xung.

### 9.4.1 Nguyên lý Direct và Indirect Input

Trên cặp kênh `CH1`/`CH2` (ví dụ chân vật lý `PC6` = `TIM3_CH1` = `TI1`, Hình 9.5):
- **Kênh IC1 (`CC1S = 01b` – `DIRECTTI`):** Nhận trực tiếp `TI1FP1`, cấu hình bắt **sườn lên** (`Rising Edge`).
- **Kênh IC2 (`CC2S = 10b` – `INDIRECTTI`):** Nhận chéo cùng tín hiệu từ chân `TI1` qua nhánh `TI1FP2`, cấu hình bắt **sườn xuống** (`Falling Edge`).

<div align="center">

![Sơ đồ khối ánh xạ kép trên 1 chân vật lý trong chế độ PWM Input Mode](assets/ch09/fig_09_pwm_input_mode_block.png)

*Hình 9.5 – Sơ đồ khối ánh xạ kép trên một chân vật lý `PC6` (`TIM3_CH1`) trong chế độ **PWM Input Mode** (`IC1 Direct` chốt chu kỳ, `IC2 Indirect` chốt độ rộng `T_HIGH`, `Slave Reset` tự xóa `CNT`).*

</div>

### 9.4.2 Cấu hình Slave Reset Mode

Đồng thời, nhánh sườn lên `TI1FP1` được nối tới **Slave Mode Controller** (`TIMx_SMCR`):
- Chọn nguồn kích **`TS[2:0] = 101b`** (`TI1FP1`).
- Chọn chế độ **`SMS[2:0] = 100b`** (**Reset Mode**).

Tại mỗi sườn lên mới của tín hiệu vào, phần cứng **chốt `CNT → CCR1`** (chu kỳ `T`) ngay trước khi tự động đưa **`TIMx_CNT = 0`**; đến sườn xuống tiếp theo, kênh 2 **chốt `CNT → CCR2`** (độ rộng mức cao `T_HIGH`) (Hình 9.6).

<div align="center">

![Giản đồ thời gian chế độ PWM Input Mode theo RM0090 Figure 162](assets/ch09/fig_162_pwm_input_timing.png)

*Hình 9.6 – Giản đồ thời gian đo đồng thời chu kỳ (`CCR1`) và độ rộng xung (`CCR2`) trong chế độ PWM Input Mode (Phỏng theo RM0090 Rev 21, Figure 162).*

</div>

### 9.4.3 Đo chu kỳ và độ rộng xung cùng 4 điều kiện an toàn

Nhờ `CNT` tự reset về `0` ở đầu mỗi chu kỳ, CPU không cần lưu mốc trước và không cần phép trừ modulo:

$$
T = \frac{\text{CCR1} \times (\text{PSC} + 1)}{F_{\text{TIMCLK}}}, \qquad f = \frac{F_{\text{TIMCLK}}}{\text{CCR1} \times (\text{PSC} + 1)}, \qquad D\ (\%) = \frac{\text{CCR2}}{\text{CCR1}} \times 100\%
$$

**Bốn điều kiện an toàn bắt buộc khi triển khai PWM Input Mode:**
1. **Chỉ dùng cặp `CH1`/`CH2` (`TI1` hoặc `TI2`):** `TIMx_SMCR` chỉ hỗ trợ `TI1FP1` và `TI2FP2` làm nguồn Trigger Reset, không áp dụng được cho `CH3`/`CH4`.
2. **Chỉ sử dụng kết quả sau khi hoàn thành tối thiểu một chu kỳ đầy đủ:** Giá trị `CCR1`/`CCR2` ở cạnh lên đầu tiên chưa phản ánh chu kỳ thực.
3. **Luôn kiểm tra `CCR1 > 0` trước khi thực hiện phép chia** để tránh lỗi chia cho `0`.
4. **Cần cơ chế Timeout khi tín hiệu vào bị mất (đứng yên ở mức `0` hoặc `1`):** Khi không còn cạnh lên, ngắt `CC1` sẽ ngừng xảy ra và các biến đo cũ bị giữ nguyên; cần kiểm tra quá thời gian chờ (`HAL_GetTick()`) để đặt lại `f = 0`, `Duty = 0%` hoặc `100%`.

### 9.4.4 So sánh với phương pháp đổi sườn bằng phần mềm

| Tiêu chí | Đổi cực tính `CCxP` trong ISR (Mục 9.3.4) | PWM Input Mode (Mục 9.4) |
| :--- | :--- | :--- |
| **Số kênh Timer tiêu thụ** | `1` kênh (bất kỳ `CH1–CH4`) | **`2` kênh** (`CH1` và `CH2`, nhưng chỉ dùng `1` chân vật lý) |
| **Can thiệp của CPU** | Phải vào ISR ở **cả hai sườn** và đảo bit `CCxP` | Chỉ cần đọc `CCR1`, `CCR2` một lần mỗi chu kỳ (tại sườn lên) |
| **Khả năng đo xung hẹp** | Dễ bỏ lỡ sườn xuống nếu độ rộng xung ngắn hơn độ trễ ISR | **Tốt hơn nhiều** vì hai kênh chốt độc lập bằng phần cứng |
| **Phạm vi học phần** | **Kiến thức bắt buộc** (Buổi 11) | **Kiến thức mở rộng** (tự đọc / Bài 9C) |

*Bảng 9.6 – So sánh phương pháp đo PWM bằng đổi cực tính phần mềm và chế độ PWM Input Mode.*

---

## 9.5 Các thanh ghi điều khiển Input Capture

Các thanh ghi khối Time-Base (`TIMx_CR1`, `TIMx_PSC`, `TIMx_ARR`, `TIMx_CNT`, `TIMx_EGR`) đã được phân tích chi tiết ở Chương 7; các bit nhánh Output (`OCxM`, `OCxPE`, `OCxFE`) đã học ở Chương 8. Bảng 9.7 tổng hợp gọn **đúng các thanh ghi và trường bit phục vụ Input Capture** theo **RM0090 Rev 21 (Chapter 18)**:

| Thanh ghi | Các bit / trường cốt lõi cho Input Capture | Chức năng phần cứng |
| :--- | :--- | :--- |
| **`TIMx_CR1`** | `CEN`, `CKD[1:0]` | Bật bộ đếm (`CEN`); đặt hệ số chia `CKD` tạo xung `f_DTS` cho bộ lọc số |
| **`TIMx_PSC` / `ARR` / `CNT`** | `PSC[15:0]`, `ARR`, `CNT` | Đặt bước thời gian `Δt` (`PSC = 83 → 1 µs`), giới hạn tràn (`0xFFFF`) và bộ đếm |
| **`TIMx_CCMR1`** *(CH1–CH2)* | `CC1S[1:0]`, `IC1PSC[1:0]`, `IC1F[3:0]` | Chọn hướng ngõ vào (`01` Direct, `10` Indirect), bộ chia sự kiện và bộ lọc số |
| **`TIMx_CCER`** | `CC1E`, `CC1P`, `CC1NP` | Bật mạch chốt kênh (`CC1E = 1`) và chọn sườn kích hoạt (`↑`, `↓`, `↑↓`) |
| **`TIMx_CCR1`** *(..`CCR4`)* | `CCR1` (`16-bit` hoặc `32-bit`) | Lưu giá trị `TIMx_CNT` phần cứng chốt tại sườn hợp lệ; đọc để tự xóa `CC1IF` |
| **`TIMx_SR`** | `CC1IF`, `CC1OF`, `UIF` | Cờ sự kiện Capture (`CC1IF`), cờ mất mẫu Overcapture (`CC1OF`), cờ tràn (`UIF`) |
| **`TIMx_DIER`** | `CC1IE`, `UIE` | Cho phép gửi yêu cầu ngắt Capture (`CC1IE`) và ngắt tràn (`UIE`) tới NVIC |
| **`TIMx_SMCR`** *(Mở rộng)* | `TS[2:0]`, `SMS[2:0]` | Chỉ dùng khi cấu hình **PWM Input Mode** (`TS = 101b`, `SMS = 100b`) |

*Bảng 9.7 – Hệ thống thanh ghi cốt lõi điều khiển chế độ Input Capture trên General-Purpose Timer (`TIM2–TIM5`).*

### 9.5.1 `TIMx_CCMR1` (Chế độ Input Capture)
Khi cấu hình Kênh 1 làm ngõ vào (`CC1S[1:0] ≠ 00b`), 8 bit thấp `[7:0]` của `TIMx_CCMR1` mang ý nghĩa Input Capture:
- `Bits [1:0] – CC1S`: `01b` chọn `TI1` (**Direct**); `10b` chọn `TI2` (**Indirect**); `11b` chọn `TRC`.
- `Bits [3:2] – IC1PSC`: `00b` (`÷1`), `01b` (`÷2`), `10b` (`÷4`), `11b` (`÷8`).
- `Bits [7:4] – IC1F`: Chọn tần số lấy mẫu và số mẫu `N` của bộ lọc số (theo bảng RM0090 Mục 18.4.7). *(8 bit `[15:8]` tương ứng Kênh 2; `TIMx_CCMR2` tương ứng Kênh 3 và Kênh 4).*

### 9.5.2 `TIMx_CCER`
- `Bit 0 – CC1E`: `1` cho phép chốt giá trị `CNT → CCR1` khi có sự kiện; `0` khóa kênh.
- `Bit 1 – CC1P` và `Bit 3 – CC1NP`: chọn sườn bắt theo Bảng 9.3 (`00` = Rising, `01` = Falling, `11` = Both Edges trên `TIM2–TIM5`; kiểm tra đúng mục thanh ghi `CCER` trong RM0090 khi dùng nhóm Timer khác).

### 9.5.3 `TIMx_CCRx`
Thanh ghi nhận bản sao của `TIMx_CNT` tại mỗi sự kiện Capture hợp lệ. Trong lập trình Input Capture, phần mềm đọc `TIMx->CCR1` để lấy mốc thời gian và đồng thời xóa cờ `CC1IF`.

### 9.5.4 `TIMx_SR` và `TIMx_DIER`
- Trong `TIMx_SR`: kiểm tra `CC1OF` trước hoặc đồng thời với `CC1IF`; xóa `CC1OF` và `UIF` theo cơ chế `rc_w0` (ghi `0` vào bit cần xóa, ghi `1` vào các bit còn lại: `TIM3->SR = ~TIM_SR_CC1OF;`, **không dùng `|=`**).
- Trong `TIMx_DIER`: đặt `CC1IE = 1` để bật ngắt Capture Kênh 1; đặt thêm `UIE = 1` nếu cần đếm nhiều lần tràn bộ đếm.

### 9.5.5 Cấu hình liên quan `TIMx_SMCR` *(chỉ dùng cho PWM Input Mode)*
Đặt `TS[2:0] = 101b` (`TI1FP1`) và `SMS[2:0] = 100b` (`Reset Mode`) để mỗi sườn lên trên `TI1` tự động đưa `TIMx_CNT = 0`.

---

## 9.6 Lập trình Input Capture

Để sinh viên so sánh trực tiếp thao tác thanh ghi và thư viện HAL mà không phải đổi bài toán, cả hai mục `9.6.1` và `9.6.2` cùng giải **một bài toán chuẩn duy nhất**:
- **Bài toán:** Cấu hình **`TIM3_CH1` trên chân `PC6` (`AF2`)** đo tần số một tín hiệu vuông đầu vào bắt sườn lên.
- **Lý do chọn `PC6` trên Kit F4VE:** Không dùng `PA6` vì `PA6` đã nối sẵn LED D1 trên bo mạch; chân `PC6` trống trên header và hỗ trợ `TIM3_CH1` (`AF2`).
- **Điều kiện xung nhịp:** Hệ thống đã cấu hình `SystemClock_Config()` chuẩn (`HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `TIM3 TIMCLK = 84 MHz`). Đặt `PSC = 83` (`1 MHz`, `1 µs/tick`) và `ARR = 65 535` (`0xFFFF`).

### 9.6.1 Cấu hình bằng CMSIS (Thanh ghi trực tiếp)

Đoạn mã dưới đây tách sạch phần ghi nhận mẫu trong `TIM3_IRQHandler()` khỏi phần tính tần số/hiển thị trong `main()`, xử lý rõ trạng thái **Overcapture (`CC1OF`)** bằng cờ lỗi (không xóa im lặng như chưa có lỗi) và đặt cờ `g_ic_data_ready` khi có mẫu hợp lệ mới:

```c
#include "stm32f4xx.h"
#include <stdint.h>

/* Biến trao đổi giữa ISR và main() */
static volatile uint16_t g_last_capture   = 0U;
static volatile uint16_t g_period_ticks   = 0U;
static volatile uint8_t  g_has_first_edge = 0U;
static volatile uint8_t  g_ic_data_ready  = 0U;
static volatile uint8_t  g_overcap_error  = 0U;

/* Giả định SystemClock_Config() đã chạy xong -> TIM3 nhận TIMCLK = 84 MHz */
void TIM3_IC_CMSIS_Init(void) {
    /* 1. Bật clock GPIOC (AHB1) và TIM3 (APB1) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;
    (void)RCC->APB1ENR;

    /* 2. Cấu hình PC6: Alternate Function (10b), No-pull, AF2 (TIM3_CH1) */
    GPIOC->MODER  = (GPIOC->MODER  & ~(3UL << (6U * 2U))) | (2UL << (6U * 2U));
    GPIOC->PUPDR &= ~(3UL << (6U * 2U));
    GPIOC->AFR[0] = (GPIOC->AFR[0] & ~(0xFUL << (6U * 4U))) | (2UL << (6U * 4U));

    /* 3. Khối Time-Base: 84 MHz / (83 + 1) = 1 MHz (1 us/tick), ARR = 0xFFFF */
    TIM3->CR1 = 0U;                                /* CKD = 00 -> f_DTS = f_CK_INT */
    TIM3->PSC = 83U;
    TIM3->ARR = 0xFFFFU;

    /* 4. Kênh 1 Input: CC1S = 01b (Direct TI1), IC1PSC = 00b (/1),
     *    IC1F = 0011b (RM0090: f_sampling = f_CK_INT, N = 8 mẫu liên tiếp) */
    TIM3->CCMR1 &= ~(TIM_CCMR1_CC1S | TIM_CCMR1_IC1PSC | TIM_CCMR1_IC1F);
    TIM3->CCMR1 |=  (1UL << TIM_CCMR1_CC1S_Pos) | (3UL << TIM_CCMR1_IC1F_Pos);

    /* 5. Chọn sườn lên (CC1NP=0, CC1P=0) và bật mạch chốt Kênh 1 (CC1E=1) */
    TIM3->CCER &= ~(TIM_CCER_CC1P | TIM_CCER_CC1NP);
    TIM3->CCER |=  TIM_CCER_CC1E;

    /* 6. Phát UG để nạp PSC xuống tầng Shadow (nếu bỏ qua, chu kỳ đầu dùng PSC=0!),
     *    xóa sạch cờ trạng thái thừa và đặt CNT = 0 */
    TIM3->EGR   = TIM_EGR_UG;
    TIM3->SR    = 0U;
    TIM3->CNT   = 0U;

    /* 7. Bật ngắt Capture Kênh 1 và NVIC */
    TIM3->DIER |= TIM_DIER_CC1IE;
    NVIC_SetPriority(TIM3_IRQn, 2U);
    NVIC_EnableIRQ(TIM3_IRQn);

    /* 8. Dừng Timer khi dừng breakpoint Debug và khởi động bộ đếm */
    DBGMCU->APB1FZ |= DBGMCU_APB1_FZ_DBG_TIM3_STOP;
    TIM3->CR1      |= TIM_CR1_CEN;
}

void TIM3_IRQHandler(void) {
    /* Kiểm tra mất mẫu Overcapture trước */
    if ((TIM3->SR & TIM_SR_CC1OF) != 0U) {
        TIM3->SR         = ~TIM_SR_CC1OF;          /* Xóa cờ CC1OF (rc_w0) */
        (void)TIM3->CCR1;                          /* Đọc bỏ mẫu cũ không tin cậy */
        g_overcap_error  = 1U;                     /* Đánh dấu lỗi để main() biết */
        g_has_first_edge = 0U;                     /* Bắt đầu lại cặp đo sạch mới */
        return;
    }

    if ((TIM3->SR & TIM_SR_CC1IF) != 0U) {
        uint16_t cur = (uint16_t)TIM3->CCR1;       /* Đọc CCR1 tự động xóa CC1IF */
        if (g_has_first_edge == 0U) {
            g_last_capture   = cur;
            g_has_first_edge = 1U;
        } else {
            /* Hợp lệ vì ARR = 0xFFFF và chu kỳ đo < 65,536 ms (tràn tối đa 1 lần) */
            g_period_ticks  = (uint16_t)(cur - g_last_capture);
            g_last_capture  = cur;
            g_ic_data_ready = 1U;
        }
    }
}

/* Trong vòng lặp main(): đọc mẫu mới và tính tần số ngoài ISR */
void App_ProcessMeasurement(uint32_t *out_freq_hz) {
    if (g_ic_data_ready != 0U) {
        uint16_t ticks;
        __disable_irq();
        ticks           = g_period_ticks;
        g_ic_data_ready = 0U;
        __enable_irq();

        if (ticks > 0U) {
            *out_freq_hz = 1000000UL / (uint32_t)ticks;
        }
    }
}
```

### 9.6.2 Cấu hình bằng HAL và đối chiếu với CMSIS

Trong STM32CubeF4 HAL, hàm `TIM3_IRQHandler()` chỉ gọi bộ điều phối ngắt dùng chung `HAL_TIM_IRQHandler(&htim3)`. Bộ điều phối này kiểm tra cờ trong `TIM3->SR`, xóa cờ tương ứng và gọi hàm Callback `HAL_TIM_IC_CaptureCallback(&htim3)` của người dùng. Luôn kiểm tra mã trả về `HAL_StatusTypeDef` (đã học ở Chương 4), theo dõi cờ Overcapture và **tuyệt đối không gọi `HAL_Delay()` hay tính toán dài bên trong Callback**:

```c
#include "stm32f4xx_hal.h"

TIM_HandleTypeDef htim3;

static volatile uint16_t s_ic_last     = 0U;
static volatile uint16_t s_ic_delta    = 0U;
static volatile uint8_t  s_ic_started  = 0U;
static volatile uint8_t  s_ic_ready    = 0U;
static volatile uint8_t  s_ic_overcap  = 0U;

void Error_Handler(void);

HAL_StatusTypeDef MX_TIM3_IC_Init(void) {
    TIM_IC_InitTypeDef sConfigIC = {0};

    htim3.Instance               = TIM3;
    htim3.Init.Prescaler         = 83U;            /* 84 MHz / 84 = 1 MHz (1 us/tick) */
    htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim3.Init.Period            = 0xFFFFU;
    htim3.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_IC_Init(&htim3) != HAL_OK) {
        return HAL_ERROR;
    }

    sConfigIC.ICPolarity  = TIM_INPUTCHANNELPOLARITY_RISING;
    sConfigIC.ICSelection = TIM_ICSELECTION_DIRECTTI;
    sConfigIC.ICPrescaler = TIM_ICPSC_DIV1;
    sConfigIC.ICFilter    = 0x03U;                 /* f_sampling = f_CK_INT, N = 8 */
    if (HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_1) != HAL_OK) {
        return HAL_ERROR;
    }
    return HAL_OK;
}

void HAL_TIM_IC_MspInit(TIM_HandleTypeDef *htim) {
    if (htim->Instance == TIM3) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};

        __HAL_RCC_TIM3_CLK_ENABLE();
        __HAL_RCC_GPIOC_CLK_ENABLE();

        GPIO_InitStruct.Pin       = GPIO_PIN_6;
        GPIO_InitStruct.Mode      = GPIO_MODE_AF_PP;
        GPIO_InitStruct.Pull      = GPIO_NOPULL;
        GPIO_InitStruct.Speed     = GPIO_SPEED_FREQ_LOW;
        GPIO_InitStruct.Alternate = GPIO_AF2_TIM3;
        HAL_GPIO_Init(GPIOC, &GPIO_InitStruct);

        HAL_NVIC_SetPriority(TIM3_IRQn, 2U, 0U);
        HAL_NVIC_EnableIRQ(TIM3_IRQn);
    }
}

void TIM3_IRQHandler(void) {
    /* Kiểm tra và ghi nhận cờ Overcapture trước khi HAL xử lý CC1IF */
    if (__HAL_TIM_GET_FLAG(&htim3, TIM_FLAG_CC1OF) != RESET) {
        __HAL_TIM_CLEAR_FLAG(&htim3, TIM_FLAG_CC1OF);
        s_ic_overcap = 1U;
        s_ic_started = 0U;
    }
    HAL_TIM_IRQHandler(&htim3);
}

void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim) {
    if ((htim->Instance == TIM3) && (htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1)) {
        uint16_t cur = (uint16_t)HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
        if (s_ic_started == 0U) {
            s_ic_last    = cur;
            s_ic_started = 1U;
        } else {
            s_ic_delta = (uint16_t)(cur - s_ic_last);
            s_ic_last  = cur;
            s_ic_ready = 1U;
        }
    }
}
```

Bảng 9.8 đối chiếu trực tiếp từng bước cấu hình giữa hai phương pháp, và Bảng 9.9 tổng hợp **chỉ các hàm API / Macro Input Capture** thuộc phạm vi học phần cơ sở *(không đưa các API DMA, Output Compare hay Encoder vào bảng này)*:

| Bước cấu hình | Lập trình CMSIS (Mục 9.6.1) | Thư viện HAL (Mục 9.6.2) | Ý nghĩa phần cứng |
| :--- | :--- | :--- | :--- |
| **1. Cấp clock** | `RCC->AHB1ENR`, `RCC->APB1ENR` | `__HAL_RCC_GPIOC/TIM3_CLK_ENABLE()` | Cấp xung nhịp cho `GPIOC` và `TIM3` |
| **2. Cấu hình chân AF** | `GPIOC->MODER`, `PUPDR`, `AFR[0]` | `HAL_GPIO_Init()` trong `MspInit()` | Nối chân `PC6` vào đường `TIM3_CH1` (`AF2`) |
| **3. Khối Time-Base** | `TIM3->PSC = 83`, `ARR = 0xFFFF`, `EGR = UG` | `HAL_TIM_IC_Init(&htim3)` | Tạo nhịp đếm `1 MHz` (`1 µs/tick`) |
| **4. Cấu hình kênh IC** | `TIM3->CCMR1` (`CC1S/IC1PSC/IC1F`), `CCER` | `HAL_TIM_IC_ConfigChannel()` | Chọn `DIRECTTI`, `DIV1`, lọc `0x3`, sườn lên |
| **5. Bắt đầu đo** | `DIER.CC1IE = 1`, `CCER.CC1E = 1`, `CR1.CEN = 1` | `HAL_TIM_IC_Start_IT(&htim3, CH1)` | Bật mạch chốt, ngắt và khởi chạy bộ đếm |
| **6. Xử lý dữ liệu** | `TIM3_IRQHandler()` → đặt cờ → `main()` | `HAL_TIM_IRQHandler()` → `CaptureCallback()` → `main()` | Đọc `CCR1`, tính `ΔN`, xử lý `CC1OF`, tính `f` ở `main()` |

*Bảng 9.8 – Bảng đối chiếu trực tiếp từng bước cấu hình Input Capture giữa CMSIS và HAL.*

| Hàm API / Macro HAL (`stm32f4xx_hal_tim.h`) | Chức năng & Lưu ý kỹ thuật |
| :--- | :--- |
| `HAL_TIM_IC_Init(&htim)` | Khởi tạo khối Time-Base ở chế độ Input Capture và gọi `HAL_TIM_IC_MspInit()` |
| `HAL_TIM_IC_ConfigChannel(&htim, &sCfg, ch)` | Cấu hình `ICPolarity`, `ICSelection` (`DIRECTTI`/`INDIRECTTI`), `ICPrescaler`, `ICFilter` |
| `HAL_TIM_IC_Start(&htim, ch)` / `_Stop()` | Bật/tắt đo Input Capture kiểu **Polling** (bật `CCxE` và `CEN`, không bật ngắt `CCxIE`) |
| `HAL_TIM_IC_Start_IT(&htim, ch)` / `_Stop_IT()` | Bật/tắt đo Input Capture có **ngắt phần cứng** (`CCxIE`, `CCxE`, `CEN`) |
| `HAL_TIM_ReadCapturedValue(&htim, ch)` | Đọc giá trị `TIMx->CCRx` vừa chốt (đồng thời tự xóa cờ `CCxIF`) |
| `HAL_TIM_IC_CaptureCallback(&htim)` | Hàm `__weak` được gọi từ `HAL_TIM_IRQHandler()`; phân biệt kênh qua `htim->Channel` |
| `__HAL_TIM_SET_CAPTUREPOLARITY(&htim, ch, pol)` | Đổi cực tính bắt sườn (`RISING` ↔ `FALLING`) lúc đang chạy để đo độ rộng xung |
| `__HAL_TIM_GET_FLAG()` / `__HAL_TIM_CLEAR_FLAG()` | Kiểm tra và xóa cờ `TIM_FLAG_CC1`, `TIM_FLAG_CC1OF`, `TIM_FLAG_UPDATE` |

*Bảng 9.9 – Các hàm API và macro HAL cốt lõi cho Input Capture trong phạm vi học phần cơ sở (UM1725).*

### 9.6.3 Xử lý sự kiện Capture bằng Polling

Với các bài thí nghiệm bước đầu (hoặc khi chưa muốn dùng ngắt), có thể dùng `HAL_TIM_IC_Start(&htim3, TIM_CHANNEL_1)` (hoặc bản CMSIS không bật `CC1IE`) rồi thăm dò trực tiếp cờ `CC1IF` trong vòng lặp:

```c
uint16_t TIM3_MeasurePeriod_Polling(void) {
    uint16_t t1, t2;
    /* Chờ sườn lên thứ nhất */
    while ((TIM3->SR & TIM_SR_CC1IF) == 0U) { }
    t1 = (uint16_t)TIM3->CCR1;                     /* Tự xóa CC1IF */

    /* Chờ sườn lên thứ hai */
    while ((TIM3->SR & TIM_SR_CC1IF) == 0U) { }
    t2 = (uint16_t)TIM3->CCR1;                     /* Tự xóa CC1IF */

    return (uint16_t)(t2 - t1);                    /* Hợp lệ khi ARR = 0xFFFF, tràn <= 1 lần */
}
```

**Đánh giá:** Polling rất dễ kiểm tra trên Debugger để hiểu cơ chế dựng/xóa `CC1IF` và chốt `CCR1`, nhưng **chặn CPU trong lúc chờ cạnh** (nếu tín hiệu bị mất, vòng `while` treo vĩnh viễn trừ khi thêm cơ chế timeout). Vì vậy trong ứng dụng thực tế luôn chuyển sang phương pháp **Interrupt**.

### 9.6.4 Xử lý sự kiện Capture bằng Interrupt

Khi dùng Interrupt (`TIM3_IRQHandler()` ở Mục 9.6.1 hoặc `HAL_TIM_IC_CaptureCallback()` ở Mục 9.6.2), CPU rảnh tay thực hiện các tác vụ khác ở `main()` và chỉ vào ISR đúng lúc có cạnh tín hiệu. Luồng xử lý an toàn kiểm tra `CC1OF` → đọc `CCR1` → tính `ΔN` → bật cờ `g_ready` để đẩy phần tính toán/hiển thị về `main()` được minh họa ở phần phải của **Hình 9.7**.

### 9.6.5 Kiểm tra và gỡ lỗi bằng Debugger (`D9.1–D9.6`)

Mở cửa sổ *System Viewer / SFRs → TIM3* (Keil MDK hoặc STM32CubeIDE) và *Live Expressions / Watch*, thực hiện đầy đủ 6 bước khảo sát ở Bảng 9.10 và ghi lại ảnh màn hình thanh ghi vào báo cáo thực hành:

| Bài Debug | Thao tác thực hiện trên Debugger | Hiện tượng & Giá trị mong đợi cần giải thích |
| :-: | :--- | :--- |
| **D9.1** | Cho `TIM3` chạy (`CEN = 1`), tạm dừng (*Pause*) vài lần và theo dõi `TIM3->CNT`, `TIM3->PSC`, `TIM3->ARR`. | `PSC = 83`, `ARR = 65 535`; `CNT` tăng đều trong dải `0..65 535` (khi bật `DBG_TIM3_STOP`, `CNT` đứng yên lúc tạm dừng). |
| **D9.2** | Đặt **Breakpoint** ở dòng đầu trong `TIM3_IRQHandler()` (hoặc `HAL_TIM_IC_CaptureCallback()`) khi cấp xung `1 kHz` vào `PC6`. | Chương trình dừng đúng khi xuất hiện sườn lên trên `PC6` (không dừng khi ngắt dây tín hiệu). |
| **D9.3** | Theo dõi `TIM3->CCR1` qua hai lần chạm Breakpoint liên tiếp (hoặc trên *Live Watch*). | `CCR1` thay đổi sau mỗi cạnh lên; với nguồn `1 kHz` chạy liên tục không bị dừng giữa chừng, hiệu `(uint16_t)(t2 - t1) ≈ 1 000` ticks. |
| **D9.4** | Bước từng lệnh (*Step Over*) qua dòng đọc `TIM3->CCR1` và quan sát bit `CC1IF` trong `TIM3->SR`. | Trước khi đọc `CCR1`: `SR.CC1IF = 1`; ngay sau lệnh đọc `TIM3->CCR1`, bit `CC1IF` **tự động về `0`** (không cần lệnh ghi xóa). |
| **D9.5** | Giữ CPU dừng tại Breakpoint (hoặc tăng dần tần số tín hiệu đầu vào trong mức kiểm soát) để có thêm sườn mới đến trước khi đọc `CCR1`, quan sát `TIM3->SR`. | Bit **`CC1OF` (Overcapture)** chuyển lên `1`, xác nhận có mất mẫu do CPU xử lý chậm hơn cạnh vào; sau khi xóa `~TIM_SR_CC1OF`, `CC1OF` về `0`. |
| **D9.6** | Thử đổi `IC1F` từ `0x0` (tắt lọc) sang `0x3` hoặc `0xF` khi cấp tín hiệu có nhiễu đường dây. | Khi bật `IC1F`, các gai nhiễu ngắn bị loại và kết quả đo tần số ổn định hơn; ghi nhận rõ cấu hình `CKD` và `IC1F` đã dùng. |

*Bảng 9.10 – Sáu bài khảo sát phần cứng Input Capture trên Debugger (`D9.1–D9.6`).*

---

## 9.7 Bài tập ứng dụng và Bài tập tích hợp cụm Chương 7–9

### 9.7.1 Bài 9A *(Bắt buộc)* – Đo tần số tín hiệu đầu vào bằng Input Capture

- **Mục tiêu:** Tự cấu hình hoàn chỉnh chuỗi đo tần số bằng phần cứng Timer trên chân `PC6` (`TIM3_CH1`, `AF2`).
- **Yêu cầu theo 5 mức tăng dần:**
  - *Mức 1:* Cấu hình `TIM3_CH1` Input Capture bằng **HAL** (`PSC = 83`, `ARR = 65 535`, bắt sườn lên).
  - *Mức 2:* Đọc `CCR1` ở hai cạnh lên liên tiếp và tính chu kỳ theo bước đếm `ΔN`.
  - *Mức 3:* Quy đổi sang tần số `f` (Hz) với nhiều mức nguồn phát khác nhau (ví dụ `100 Hz`, `500 Hz`, `1 kHz`, `5 kHz`), so sánh giá trị đo với giá trị nguồn phát.
  - *Mức 4:* Kiểm tra trường hợp `t₂ < t₁` (tràn bộ đếm 1 lần) trên Debugger và kiểm chứng khi đổi `ARR = 9 999` (bắt buộc dùng công thức nhánh theo `ARR`).
  - *Mức 5:* Viết lại toàn bộ cấu hình bằng thanh ghi **CMSIS** (Mục 9.6.1) và giải thích vì sao đo bằng Input Capture chính xác hơn đếm thời gian bằng vòng lặp phần mềm.

### 9.7.2 Bài 9B *(Bắt buộc – Bài tích hợp cuối cụm Chương 7–8–9)*: Tạo và đo kiểm tín hiệu PWM bằng hai Timer

Đây là **bài tập tổng hợp liên kết toàn bộ 3 chương Timer**: vận dụng **Chương 7** (Time-Base `1 µs/tick`), **Chương 8** (`TIM4` phát PWM `1 kHz`) và **Chương 9** (`TIM3` đo lại chu kỳ và Duty Cycle bằng Input Capture) ngay trên một bo mạch **Kit F4VE** mà không cần máy phát xung ngoài (Hình 9.7):

<div align="center">

![Sơ đồ đấu nối bài tích hợp TIM4 phát PWM trên PD12 sang TIM3 Input Capture trên PC6 và lưu đồ xử lý ngắt an toàn](assets/ch09/fig_09_loopback_tim4_pwm_to_tim3_ic.png)

*Hình 9.7 – Bài tập tích hợp cuối cụm Timer: nối dây loopback `PD12` (`TIM4_CH1` phát PWM `1 kHz`) sang `PC6` (`TIM3_CH1` đo Input Capture) trên Kit F4VE (trái) và lưu đồ xử lý ngắt `TIM3_IRQHandler()` an toàn có kiểm tra `CC1OF` (phải).*

</div>

> [!WARNING] **Kiểm tra phần cứng Kit F4VE trước khi đấu nối dây loopback:**
> Sơ đồ trên Hình 9.7 thể hiện nguyên lý kết nối giữa hai Timer độc lập (`TIM4_CH1` trên `PD12` → `TIM3_CH1` trên `PC6`, cả hai đều `AF2`, mức logic `3,3 V`). Trước khi cắm dây trên bo mạch thực tế, sinh viên cần kiểm tra: (1) không cắm màn hình TFT (bus FSMC dùng nhóm chân Port D); (2) đối chiếu đúng sơ đồ chân header của phiên bản kit đang dùng để tránh xung đột ngoại vi onboard; (3) tuyệt đối không dùng cùng một chân/kênh vừa phát vừa đo.

**Thông số thiết kế và 7 bước thực hiện bắt buộc:**
1. Cấu hình **`TIM4_CH1` (`PD12`, `AF2`)** phát PWM `1 kHz` (`TIMCLK = 84 MHz`, `PSC = 83`, `ARR = 999`, `PWM Mode 1`, `CC1P = 0` Active High).
2. Nối một dây nối ngắn từ `PD12` sang `PC6` (`TIM3_CH1`, `AF2`).
3. Cấu hình **`TIM3_CH1` (`PC6`)** ở chế độ Input Capture (`PSC = 83`, `ARR = 65 535`, `1 µs/tick`) sử dụng kỹ thuật đổi cực tính trong `HAL_TIM_IC_CaptureCallback()` (sườn lên → lưu `t_rise`, đổi sang sườn xuống → lưu `t_fall`, tính `ΔN_HIGH`, đổi lại sườn lên → lưu `t_rise_next`, tính `ΔN_period`).
4. Lần lượt đổi `TIM4->CCR1` qua các mức **`200` (`20%`) / `250` (`25%`)**, **`500` (`50%`)** và **`750` (`75%`) / `800` (`80%`)**.
5. Đọc `f_measured` và `duty_measured` trên *Live Expressions* (Debugger), lập bảng đối chiếu giữa **giá trị thiết lập trên `TIM4`** và **giá trị đo được trên `TIM3`**.
6. Nếu có sai lệch nhỏ (ví dụ `±1` tick → `±0,1%`), giải thích rõ nguyên nhân từ sai số lượng tử hóa (Mục 9.3.6).
7. Rút ra điểm khác biệt cốt lõi giữa việc dùng `TIM4` để **tạo PWM** (Output Compare) và dùng `TIM3` để **đo PWM** (Input Capture).

### 9.7.3 Bài 9C *(Mở rộng)* – Đo PWM bằng chế độ PWM Input Mode

Giữ nguyên nguồn phát `TIM4_CH1` (`PD12`) ở Bài 9B, thay cấu hình `TIM3` sang **PWM Input Mode** (`CH1` Direct bắt sườn lên + `CH2` Indirect bắt sườn xuống + `Slave Reset Mode` theo `TI1FP1`), có kiểm tra `CCR1 > 0` và ghi nhận mốc thời gian cho cơ chế timeout mất tín hiệu:

```c
extern TIM_HandleTypeDef htim3;

static volatile uint32_t g_pwm_period_ticks = 0U;
static volatile uint32_t g_pwm_high_ticks   = 0U;
static volatile uint32_t g_last_edge_ms     = 0U;
static volatile uint8_t  g_pwm_valid_cycle  = 0U;

HAL_StatusTypeDef TIM3_PWM_Input_Init(void) {
    TIM_SlaveConfigTypeDef sSlaveConfig = {0};
    TIM_IC_InitTypeDef     sConfigIC    = {0};

    htim3.Instance               = TIM3;
    htim3.Init.Prescaler         = 83U;            /* 1 MHz (1 us/tick) */
    htim3.Init.CounterMode       = TIM_COUNTERMODE_UP;
    htim3.Init.Period            = 0xFFFFU;
    htim3.Init.ClockDivision     = TIM_CLOCKDIVISION_DIV1;
    htim3.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_IC_Init(&htim3) != HAL_OK) { return HAL_ERROR; }

    /* Kênh 1 (Direct TI1): bắt sườn lên -> chốt chu kỳ vào CCR1 */
    sConfigIC.ICPolarity  = TIM_INPUTCHANNELPOLARITY_RISING;
    sConfigIC.ICSelection = TIM_ICSELECTION_DIRECTTI;
    sConfigIC.ICPrescaler = TIM_ICPSC_DIV1;
    sConfigIC.ICFilter    = 0x02U;
    if (HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_1) != HAL_OK) { return HAL_ERROR; }

    /* Kênh 2 (Indirect TI1): bắt sườn xuống -> chốt T_HIGH vào CCR2 */
    sConfigIC.ICPolarity  = TIM_INPUTCHANNELPOLARITY_FALLING;
    sConfigIC.ICSelection = TIM_ICSELECTION_INDIRECTTI;
    if (HAL_TIM_IC_ConfigChannel(&htim3, &sConfigIC, TIM_CHANNEL_2) != HAL_OK) { return HAL_ERROR; }

    /* Slave Mode Controller: Reset CNT về 0 tại mỗi sườn lên TI1FP1 */
    sSlaveConfig.SlaveMode       = TIM_SLAVEMODE_RESET;
    sSlaveConfig.InputTrigger    = TIM_TS_TI1FP1;
    sSlaveConfig.TriggerPolarity = TIM_TRIGGERPOLARITY_RISING;
    sSlaveConfig.TriggerFilter   = 0x02U;
    if (HAL_TIM_SlaveConfigSynchro(&htim3, &sSlaveConfig) != HAL_OK) { return HAL_ERROR; }

    /* Khởi động CH1 (có ngắt) và CH2 (chạy nền) */
    if (HAL_TIM_IC_Start_IT(&htim3, TIM_CHANNEL_1) != HAL_OK) { return HAL_ERROR; }
    return HAL_TIM_IC_Start(&htim3, TIM_CHANNEL_2);
}

void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim) {
    if ((htim->Instance == TIM3) && (htim->Channel == HAL_TIM_ACTIVE_CHANNEL_1)) {
        g_pwm_period_ticks = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_1);
        g_pwm_high_ticks   = HAL_TIM_ReadCapturedValue(htim, TIM_CHANNEL_2);
        g_last_edge_ms     = HAL_GetTick();
        g_pwm_valid_cycle  = 1U;
    }
}

/* Gọi trong main(): kiểm tra CCR1 > 0 và xử lý timeout khi mất tín hiệu (> 100 ms) */
void App_ReadPWMInput(uint32_t *freq_hz, float *duty_pct) {
    if ((HAL_GetTick() - g_last_edge_ms) > 100U) {
        *freq_hz  = 0U;
        *duty_pct = 0.0f;
        return;
    }
    if ((g_pwm_valid_cycle != 0U) && (g_pwm_period_ticks > 0U)) {
        uint32_t period = g_pwm_period_ticks;
        uint32_t high   = g_pwm_high_ticks;
        *freq_hz  = 1000000UL / period;
        *duty_pct = ((float)high * 100.0f) / (float)period;
    }
}
```

> [!NOTE] **Hướng mở rộng (Chuyển sang Giai đoạn 3 – Học phần Ghép nối ngoại vi và Ứng dụng):**
> Ngoài chế độ Input Capture nền tảng học trong Chương 9, hệ thống Timer STM32F4 còn hỗ trợ các chuyên đề ứng dụng chuyên sâu sẽ được nghiên cứu ở học phần sau:
> - **Encoder Interface Mode:** Một số Timer (`TIM1–TIM5`, `TIM8`) cho phép giải mã trực tiếp tín hiệu hai pha lệch `90°` (`A`/`B`), tự động xác định chiều quay và tăng/giảm `TIMx_CNT` *(khi sử dụng sau này cần kiểm tra kỹ quy ước `PPR`/`CPR` trong datasheet cảm biến, không mặc nhiên nhân 4 nếu chưa xác định định nghĩa của nhà sản xuất)*.
> - **Ghép nối cảm biến siêu âm (`HC-SR04`)** là nội dung của học phần Ghép nối ngoại vi; không thuộc yêu cầu thực hành bắt buộc của học phần nền tảng này.

---

## 9.8 Tổng kết và lỗi thường gặp

### 9.8.1 Tóm tắt kiến thức cốt lõi và liên kết cụm Chương 7 – Chương 8 – Chương 9

1. **Input Capture (`CCxS ≠ 00b`)** dùng mạch phần cứng chốt giá trị tức thời của `TIMx_CNT` vào `TIMx_CCRx` khi phát hiện cạnh hợp lệ trên chân `TIx` — dùng để **đo thời gian**, không đo biên độ điện áp.
2. **Bốn tầng tiền xử lý ngõ vào:** Bộ lọc số (`ICxF`, `T_filter ≈ N / f_sampling`, khác chống dội nút nhấn) → Chọn sườn (`CCxP`/`CCxNP`) & ánh xạ (`Direct`/`Indirect`) → Bộ chia sự kiện (`ICxPSC`, khác `PSC`!) → Chốt `CNT → CCRx` và dựng cờ `CCxIF`/`CCxOF`.
3. **Phân biệt Overflow và Overcapture:** `UIF` báo bộ đếm `CNT` tràn `ARR`; `CCxOF` báo có cạnh Capture mới đến khi `CCxIF = 1` (CPU chưa kịp đọc `CCRx`, gây mất mẫu).
4. **Xử lý tràn chính xác:** Phép trừ không dấu `(uint16_t)(t2 - t1)` chỉ tự modulo khi **`ARR = 65 535`** trên Timer 16-bit và tràn tối đa 1 lần; với **`ARR` tùy chỉnh** bắt buộc tính nhánh `(ARR + 1 − t1) + t2`; tràn `≥ 2` lần cần đếm thêm `Update Event` hoặc tăng `PSC`.
5. **Độ phân giải ≠ Độ chính xác:** Công thức `ε ≈ 1 / ΔN` chỉ ước lượng sai số lượng tử hóa; độ chính xác tổng phụ thuộc clock HSE/PLL, lọc số `ICxF`, nhiễu tín hiệu, `CCxOF` và xử lý phần mềm.

Bảng 9.11 tổng kết mạch kiến thức thống nhất của toàn bộ cụm **Chương 7 – Chương 8 – Chương 9**:

| Chương | Câu hỏi trung tâm | Vai trò của `CNT` và `CCRx` | Bài toán xương sống (`TIM3`, `84 MHz`, `PSC = 83`) |
| :--- | :--- | :--- | :--- |
| **Chương 7** *(Buổi 7–8)* | Timer đếm thời gian như thế nào? | Tạo thước đo thời gian (`PSC`, `CNT`, `ARR`, `UEV`, `UIF`) | Tạo mốc định thời `1 ms` (`1 µs/tick`, `ARR = 999`) |
| **Chương 8** *(Buổi 9–10)* | Timer tạo sự kiện và tín hiệu đầu ra như thế nào? | Phần mềm ghi `CCRx` → phần cứng so sánh `CNT = CCRx` → xuất chân | Tạo xung OC Toggle và PWM `1 kHz` (`PA6`, Duty `25/50/75%`) |
| **Chương 9** *(Buổi 11)* | Timer ghi nhận thời điểm và đo tín hiệu đầu vào như thế nào? | Cạnh tín hiệu ngoài → phần cứng chốt `CNT → CCRx` → CPU đọc | Đo chu kỳ, tần số và Duty của chính xung PWM `1 kHz` (`PC6`) |

*Bảng 9.11 – Tổng kết liên kết xuyên suốt cụm Timer (Chương 7 – Chương 8 – Chương 9).*

### 9.8.2 Bảng tổng hợp lỗi thường gặp khi lập trình Input Capture

| STT | Hiện tượng quan sát | Nguyên nhân gốc | Cách khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | **Cấp tín hiệu vào `PC6` nhưng không vào ngắt Capture** | Chưa bật clock `GPIOC`/`TIM3`; sai `MODER`/`AFR` (`AF2`); chưa bật `CC1E`/`CC1IE`/`CEN`; thiếu `TIM3_IRQHandler()` hoặc chưa bật NVIC | Kiểm tra lần lượt thanh ghi trên Debugger theo Bảng 9.8 |
| 2 | **Tần số đo sai đúng 2 lần** | Quên quy tắc `TIMCLK = 2 × PCLK1 = 84 MHz` (lấy nhầm `42 MHz`) hoặc chưa kiểm tra `SystemClock_Config()` | Kiểm chứng `RCC->CFGR` và `TIMCLK` thực tế |
| 3 | **Chu kỳ đo đầu tiên bị sai hẳn** | Quên ghi `TIM3->EGR = TIM_EGR_UG` nên `PSC` chưa nạp xuống tầng Shadow ở chu kỳ đầu | Phát `UG`, xóa sạch `TIM3->SR = 0` và `CNT = 0` trước khi bật `CEN` |
| 4 | **Giá trị `ΔN` nhảy vọt hoặc ra số âm khi bộ đếm tràn** | Dùng biến có dấu (`int`) hoặc dùng ép kiểu `(uint16_t)(t2 - t1)` khi `ARR ≠ 65 535` | Dùng `uint16_t` khi `ARR = 0xFFFF`; dùng công thức nhánh theo `ARR` khi `ARR` tùy chỉnh |
| 5 | **Tần số đo chập chờn mạnh** | Gai nhiễu điện trên dây tín hiệu ngoài | Bật bộ lọc số `IC1F` phù hợp (ví dụ `0x3`); không dùng nút nhấn cơ khí chưa chống dội làm nguồn xung |
| 6 | **Cờ `CC1OF` liên tục bật lên `1`** | ISR quá dài (gọi `HAL_Delay()`, tính toán nặng) hoặc tần số tín hiệu vào quá cao | Giữ ISR cực ngắn (chỉ đọc `CCR1` và đặt cờ), đẩy tính toán về `main()`, cân nhắc `IC1PSC` |
| 7 | **PWM Input Mode không ra kết quả hoặc treo chia `0`** | Quên đặt CH2 là `INDIRECTTI`, sai `TS = TI1FP1`/`SMS = RESET`, hoặc chia khi `CCR1 == 0` | Kiểm tra cấu hình 2 kênh + `SMCR`, luôn kiểm tra `CCR1 > 0` và bổ sung timeout mất tín hiệu |
| 8 | **Đo tín hiệu ảnh hưởng LED hoặc thiết bị trên Kit F4VE** | Cắm nhầm chân đã nối LED (`PA6`, `PA7`), nền TFT (`PB1`), Flash (`PB0`, `PB3–PB5`) hoặc cắm đồng thời màn hình TFT khi dùng `PD12` | Dùng `PC6` cho `TIM3_CH1`, kiểm tra sơ đồ bo mạch thực tế trước khi đấu dây |

*Bảng 9.12 – Tổng hợp 8 lỗi kỹ thuật phổ biến nhất khi thiết kế và gỡ rối Input Capture (xem thêm Phụ lục C).*

---

## 9.9 Câu hỏi ôn tập và bài tập

### Nhóm A – Câu hỏi nhận biết, hiểu (`Q9.1–Q9.7`) và Trắc nghiệm nhanh

**1. Câu hỏi khái niệm cốt lõi (`Q9.1–Q9.7`):**
- **Q9.1:** Trình bày nguyên lý hoạt động của Input Capture; giải thích vì sao Input Capture đo thời gian sự kiện chứ không đo trực tiếp điện áp.
- **Q9.2:** Phân biệt Input Capture (Chương 9) và Output Compare (Chương 8) theo chiều truyền dữ liệu của thanh ghi `TIMx_CCRx`.
- **Q9.3:** Giải thích vai trò của thanh ghi `TIMx_CCRx` trong Input Capture; vì sao không nên gọi `CCRx` là thanh ghi chỉ đọc tuyệt đối?
- **Q9.4:** Giải thích chức năng của `ICxF`, `ICxPSC` và `CCxP`; phân biệt rõ ba đại lượng **`PSC`**, **`ICxPSC`** và **`ICxF`**.
- **Q9.5:** Phân biệt ý nghĩa và cơ chế xóa cờ **`CCxIF`** với cờ **`CCxOF`** trong thanh ghi `TIMx_SR`.
- **Q9.6:** Phân biệt **Timer Overflow (`UIF`)** và **Input Overcapture (`CCxOF`)**; nêu nguyên nhân và hướng xử lý từng trường hợp.
- **Q9.7:** Giải thích vì sao chân ngõ vào tín hiệu của Input Capture (`PC6`) bắt buộc cấu hình chế độ **Alternate Function (`AF2`)** thay vì GPIO Input thông thường.

**2. Câu hỏi trắc nghiệm nhanh:**

**Câu 1.** Ở chế độ Input Capture (`CCxS ≠ 00b`), thao tác chính lên `TIMx_CCRx` là:  
A. CPU ghi mốc so sánh vào `CCRx` | B. Phần cứng chốt `TIMx_CNT` vào `CCRx` khi có cạnh hợp lệ, CPU đọc ra để tính | C. Chỉ dùng để xuất PWM | D. Chỉ tồn tại trên `TIM6`/`TIM7`

**Câu 2.** Thao tác nào sau đây tự động xóa cờ `CC1IF` về `0` trong chế độ Input Capture?  
A. Đọc thanh ghi `TIMx->CNT` | B. Đọc thanh ghi `TIMx->CCR1` | C. Ghi `1` vào `TIMx->SR` | D. Đọc `TIMx->PSC`

**Câu 3.** Cờ **`CC1OF`** (Overcapture) được phần cứng bật lên `1` khi nào?  
A. Khi bộ đếm `CNT` đếm chạm `ARR` và quay về `0` | B. Khi có sự kiện Capture mới trong lúc cờ `CC1IF` vẫn bằng `1` (CPU chưa kịp đọc `CCR1`) | C. Khi `IC1F = 0` | D. Khi tắt `CEN`

**Câu 4.** Phép tính `uint16_t d = (uint16_t)(t2 - t1)` tự xử lý đúng `1` lần tràn bộ đếm trong điều kiện nào?  
A. Với mọi giá trị `ARR` bất kỳ | B. Khi Timer 16-bit đặt **`ARR = 65 535` (`0xFFFF`)** và tràn tối đa `1` lần | C. Khi tràn `2` lần trở lên | D. Chỉ khi dùng kiểu `int16_t`

**Câu 5.** Bộ chia **`IC1PSC = DIV4`** tác động trực tiếp lên đại lượng nào?  
A. Chia tần số xung nhịp đưa vào bộ đếm `TIMx_CNT` | B. Chỉ chốt dữ liệu sau mỗi `4` sườn tín hiệu đầu vào hợp lệ | C. Chia xung `f_DTS` của bộ lọc số | D. Chia tần số bus APB1

**Câu 6.** Trong chế độ **PWM Input Mode** dùng chân `TI1`, hai kênh `IC1` và `IC2` được ánh xạ lần lượt là:  
A. Cả hai đều `DIRECTTI` | B. `IC1 = DIRECTTI` (bắt sườn lên, đo chu kỳ), `IC2 = INDIRECTTI` (bắt sườn xuống, đo `T_HIGH`) | C. Cả hai đều `INDIRECTTI` | D. Chỉ dùng một kênh `IC1`

**Câu 7.** Trong **PWM Input Mode**, bộ điều khiển tớ (`TIMx_SMCR`) đặt `SMS[2:0]` bằng:  
A. `001b` | B. `100b` (**Reset Mode**) | C. `110b` (Trigger Mode) | D. `111b` (External Clock Mode 1)

**Câu 8.** Nếu Timer đếm ở `1 MHz` (`1 µs/tick`), khẳng định nào sau đây là **đúng**?  
A. Độ chính xác tuyệt đối của toàn phép đo luôn bằng `1 µs` | B. `1 µs` là **độ phân giải thời gian**; sai số thực tế còn phụ thuộc clock HSE/PLL, bộ lọc `ICxF`, nhiễu tín hiệu và xử lý phần mềm | C. Không bao giờ xảy ra sai số lượng tử hóa | D. Không đo được tín hiệu dưới `1 kHz`

---

### Nhóm B – Bài tập tính toán (`Bài 1 – Bài 5`)

1. **Bài 1 – Tính chu kỳ và tần số:** `TIM3` có `F_TIMCLK = 84 MHz`, `PSC = 83`. Hai lần Capture sườn lên liên tiếp (không tràn) thu được `CCR1_1 = 1 200` và `CCR1_2 = 2 200`. Tính: (a) `f_CNT`; (b) thời gian mỗi tick `Δt`; (c) chu kỳ `T`; (d) tần số `f` của tín hiệu vào.
2. **Bài 2 – Xử lý tràn bộ đếm:** Timer 16-bit chạy tự do (`ARR = 65 535`). Hai mốc chụp liên tiếp là `CCR1_1 = 65 000` và `CCR1_2 = 100` (tràn 1 lần). Tính số tick `ΔN` giữa hai lần Capture, giải thích vì sao phép trừ số nguyên không dấu 16-bit xử lý đúng trường hợp này, và giải thích điều gì xảy ra nếu `ARR` được đổi thành `9 999`.
3. **Bài 3 – Tính Duty Cycle:** Timer đếm `1 MHz` (`1 µs/tick`), kết quả Capture đo được `N_period = 2 000` ticks và `N_HIGH = 500` ticks. Tính chu kỳ, tần số, thời gian mức cao `T_HIGH` và `Duty Cycle`.
4. **Bài 4 – Lựa chọn `PSC` theo phạm vi đo:** Timer 16-bit (`ARR = 65 535`) có `F_TIMCLK = 84 MHz`. Cần đo tín hiệu có tần số thấp nhất **`1 Hz`** sao cho chu kỳ tín hiệu không vượt quá một chu kỳ tràn của Timer (`T_overflow ≥ 1 s`). Tìm giá trị nguyên **`PSC` nhỏ nhất** phù hợp.
5. **Bài 5 – Phân tích sai số lượng tử hóa:** Đo tín hiệu `10 kHz` bằng Input Capture. (a) Với `f_CNT = 1 MHz`, tính `ΔN` và ước lượng sai số lượng tử hóa `1 / ΔN`. (b) Nếu tăng `f_CNT` lên `10 MHz`, tính lại `ΔN` và ước lượng sai số lượng tử hóa; giải thích vì sao đây mới chỉ là sai số lượng tử hóa gần đúng chứ chưa phải sai số tổng của phép đo.

---

### Nhóm C – Bài tập lập trình phân tầng (`L9.1–L9.5` / Chuỗi `T9.1–T9.6`)

| Mã bài | Nội dung lập trình trên Kit F4VE (`TIM3_CH1 / PC6`) | Mức độ |
| :-: | :--- | :-: |
| **L9.1** *(T9.1)* | Cấu hình `TIM3` Input Capture bằng **HAL** đo chu kỳ và tần số theo phương pháp **Polling** (`HAL_TIM_IC_Start()`) rồi chuyển sang **Interrupt** (`HAL_TIM_IC_Start_IT()`) | Cơ bản |
| **L9.2** *(T9.2)* | Viết lại hoàn chỉnh bài đo tần số bằng thanh ghi **CMSIS** (Mục 9.6.1), có cờ `g_overcap_error` và đẩy phép chia tính tần số về `main()` | Trung bình |
| **L9.3** *(T9.3)* | Thực hiện xử lý tràn cho cả hai cấu hình: `ARR = 65 535` (tràn 1 lần) và `ARR = 9 999` (kết hợp đếm số lần `Update Event` để đo tín hiệu chậm `5 Hz`) | Trung bình |
| **L9.4** *(T9.4–T9.5)* | **Bài tích hợp 2 Timer (Bài 9B):** Dùng `TIM4_CH1` (`PD12`) phát PWM `1 kHz` ở Duty `20% / 50% / 80%`, nối dây sang `PC6` để `TIM3_CH1` đo tần số và Duty bằng đổi cực tính; lập bảng đối chiếu sai lệch | Khá |
| **L9.5** *(T9.6)* | **Mở rộng (Bài 9C):** Làm lại bài L9.4 bằng **PWM Input Mode** (`CH1` Direct + `CH2` Indirect + `Slave Reset`), bổ sung kiểm tra `CCR1 > 0` và timeout mất tín hiệu; so sánh tải ISR với L9.4 | Nâng cao |

*Bảng 9.13 – Chuỗi 5 bài tập lập trình phân tầng Chương 9 (`L9.1–L9.5`) liên kết với bài tích hợp cuối cụm Chương 7–9.*

---

### Nhóm D – Bài tập kiểm chứng Debugger (`D9.1–D9.6`)

Sinh viên thực hiện trọn vẹn 6 bài kiểm chứng phần cứng **`D9.1` đến `D9.6`** quy định tại **Bảng 9.10 (Mục 9.6.5)** và đính kèm ảnh chụp cửa sổ *SFRs / Watch* cho các thanh ghi `TIM3->CNT`, `TIM3->CCR1`, `TIM3->SR` (`CC1IF`, `CC1OF`) và `TIM3->CCMR1` (`IC1F`) trong báo cáo thí nghiệm.

---

### 9.9.1 Đáp án và hướng dẫn giải ngắn gọn

- **Trắc nghiệm nhanh:** `1-B`, `2-B`, `3-B`, `4-B`, `5-B`, `6-B`, `7-B`, `8-B`.
- **Nhóm B – Bài tập tính toán:**
  - *Bài 1:* `f_CNT = 84 MHz / 84 = 1 MHz`; `Δt = 1 µs`; `ΔN = 2 200 − 1 200 = 1 000` ticks → **`T = 1 ms`**, **`f = 1 kHz`**.
  - *Bài 2:* **`ΔN = (65 536 − 65 000) + 100 = 636` ticks** (`(uint16_t)(100U - 65000U) = 636`). Vì `uint16_t` thực hiện số học modulo `2¹⁶ = 65 536`, khớp đúng `ARR + 1` khi `ARR = 65 535`. Nếu `ARR = 9 999`, bộ đếm quay vòng ở `10 000` chứ không phải `65 536`, nên bắt buộc tính `(9 999 + 1 − t1) + t2`.
  - *Bài 3:* `T = 2 000 µs = 2 ms`; **`f = 500 Hz`**; **`T_HIGH = 500 µs`**; **`Duty = (500 / 2 000) × 100% = 25%`**.
  - *Bài 4:* Điều kiện `T_overflow = (PSC + 1) × 65 536 / 84 000 000 ≥ 1 s` → `PSC + 1 ≥ 84 000 000 / 65 536 ≈ 1 281,74` → chọn `PSC + 1 = 1 282` → **`PSC = 1 281`** (`T_overflow ≈ 1,0002 s`, `f_min ≈ 0,9998 Hz`).
  - *Bài 5:* (a) Với `1 MHz`: `ΔN = 1 000 000 / 10 000 = 100` ticks → `ε_quantization ≈ 1 / 100 = 1%`. (b) Với `10 MHz`: `ΔN = 1 000` ticks → `ε_quantization ≈ 1 / 1 000 = 0,1%`. Đây chỉ là ước lượng sai số lượng tử hóa; sai số tổng còn chịu ảnh hưởng của thạch anh HSE/PLL, bộ lọc `ICxF`, nhiễu tín hiệu và độ trễ xử lý.

---

## 9.10 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual Rev 21 (June 2024)*: Chapter 18 (*General-purpose timers TIM2 to TIM5*) — Section 18.3.5 (*Input capture mode*), Section 18.3.6 (*PWM input mode*), Section 18.4.3 (`TIMx_SMCR`), 18.4.7 (`TIMx_CCMR1`), 18.4.9 (`TIMx_CCER`), Figure 159, Figure 160, Figure 162.
2. STMicroelectronics, *STM32F407xx Datasheet (STM32F407VET6, LQFP100)*: Table 9 – *Alternate function mapping* (`PC6 = TIM3_CH1 AF2`, `PD12 = TIM4_CH1 AF2`).
3. STMicroelectronics, *UM1725: Description of STM32F4 HAL and Low-layer drivers* & *STM32CubeF4 MCU Package (`v1.27.x / v1.28.x`)* — nhóm hàm `HAL_TIM_IC_*` trong `stm32f4xx_hal_tim.c/.h`.
4. Sơ đồ nguyên lý Kit STM32F407VET6 (F4VE V2.0): chân trống `PC6` (`TIM3_CH1`, `AF2`), `PD12` (`TIM4_CH1`, `AF2` khi không cắm TFT); các chân gắn ngoại vi onboard cần tránh xung đột (`PA6/PA7` LED D1/D3, `PB1` nền TFT, `PB0/PB3–PB5` Flash W25Q16, `PB6–PB8` header nRF24L01, `PA0` nút `WK_UP`).

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> Xem **[Lab 09A: Thực hành Input Capture đo tần số và độ rộng xung](../Thuc_Hanh/Lab_09A_Input_Capture_Do_Tan_So_Va_Do_Rong_Xung.md)** để triển khai đo kiểm tín hiệu loopback trên Kit F4VE .

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 8: Output Compare và Điều chế độ rộng xung (PWM)](Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger →](Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_09 #input_capture #pwm_input #timer #do_tan_so #bare_metal #hal #debugger


---

<!-- Nguồn: Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md -->

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 9: Input Capture và Đo lường Tín hiệu](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md) | [🏠 Mục lục Giáo trình](README.md) | [Phụ lục B: Ngân hàng Đáp án →](Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md)

---

# Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger trong Lập trình STM32F4


> [!NOTE]
> **Tóm tắt nội dung chương:**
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

![Sơ đồ khối ba lớp của ứng dụng tích hợp GPIO, EXTI, NVIC, Timer và PWM trên Kit F4VE](assets/ch10_dbg/fig_10_1_integrated_system_architecture.png)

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

![Sơ đồ máy trạng thái hữu hạn FSM của ứng dụng điều khiển LED theo nút nhấn K0, K1 và nhịp TIM6](assets/ch10_dbg/fig_10_2_led_fsm_and_events.png)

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
> 1. **`volatile` không giải quyết toàn bộ vấn đề đồng bộ:** `volatile` chỉ báo cho trình biên dịch biết giá trị biến có thể thay đổi ngoài luồng lệnh hiện tại (không giữ cố định trong thanh ghi CPU hay tối ưu hóa bỏ qua lần đọc); **`volatile` KHÔNG bảo đảm thao tác đọc–sửa–ghi là nguyên tử (*atomic*)**. Khi `main()` cần đọc và xóa một biến đa byte hoặc bộ đếm dùng chung với ISR, nếu cần thao tác đọc–xóa nguyên tử, phải bảo vệ đoạn găng thật ngắn và lưu/khôi phục trạng thái ngắt trước đó (ví dụ `__get_PRIMASK()`, `__disable_irq()`, `__set_PRIMASK(old_primask)`) thay vì luôn gọi `__enable_irq()` một cách vô điều kiện.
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
uint8_t evt_k0_snapshot;
uint8_t evt_k1_snapshot;
uint8_t evt_tim_snapshot;

while (1) {
    /* Chụp và xóa đồng bộ cả ba cờ; vùng khóa ngắt phải thật ngắn. */
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    evt_k0_snapshot = g_evt_k0;
    evt_k1_snapshot = g_evt_k1;
    evt_tim_snapshot = g_evt_tim;
    g_evt_k0 = 0U;
    g_evt_k1 = 0U;
    g_evt_tim = 0U;
    __set_PRIMASK(primask);                         /* Khôi phục đúng trạng thái ngắt trước đó */

    if (evt_k0_snapshot != 0U) {
        Handle_K0_ToggleRunStop();
    }
    if (evt_k1_snapshot != 0U) {
        Handle_K1_SwitchMode();
    }
    if (evt_tim_snapshot != 0U) {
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

### 10.4.3 Kiểm tra cập nhật Preload `OC1PE`

### 10.4.4 Hai phương pháp kiểm chứng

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

![Cấu trúc hệ thống Debug SWD qua ST-LINK và Mô hình 3 cấp độ kỹ thuật Debugger trên STM32F4](assets/ch10_dbg/fig_10_3_debug_system_swd_3levels.png)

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

![Lưu đồ quy trình gỡ lỗi 6 bước theo giả thuyết và ví dụ kiểm chứng lỗi không có xung PWM trên PA6](assets/ch10_dbg/fig_10_4_debug_6step_hypothesis_flow.png)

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

### 10.7.7 Cấu trúc tham chiếu để tổ chức dự án tích hợp

Để tránh việc sinh viên phải ghép các đoạn mã rời rạc mà không hiểu quan hệ phụ thuộc, dự án tích hợp nên được tổ chức tối thiểu theo cấu trúc sau. Đây là cấu trúc mô-đun tham chiếu; tên file có thể điều chỉnh theo IDE nhưng trách nhiệm từng mô-đun cần giữ rõ ràng.

```text
STM32F407_Integrated_Debugger/
├── Core/
│   ├── Inc/main.h
│   └── Src/main.c
├── App/
│   ├── Inc/app.h
│   └── Src/app.c
├── BSP/
│   ├── Inc/board_config.h
│   ├── Inc/board_gpio.h
│   ├── Src/board_gpio.c
│   ├── Inc/board_exti.h
│   ├── Src/board_exti.c
│   ├── Inc/board_timer.h
│   └── Src/board_timer.c
└── README.md
```

| Mô-đun | Trách nhiệm | Không nên đặt trong mô-đun |
|---|---|---|
| `board_config` | Pin map, mức tích cực LED/nút, hằng số clock và cấu hình bo mạch | Logic nghiệp vụ FSM |
| `board_gpio` | Khởi tạo GPIO, đọc nút, cập nhật LED | Delay dài hoặc xử lý sự kiện ứng dụng |
| `board_exti` | Cấu hình EXTI/NVIC; ISR chỉ xác nhận và ghi nhận sự kiện | Debounce kéo dài, `HAL_Delay()` |
| `board_timer` | Cấu hình Timer tạo tick/chu kỳ và PWM | Điều phối trạng thái ứng dụng |
| `app` | FSM, xử lý sự kiện, cập nhật duty và logic điều khiển | Truy cập thanh ghi tùy tiện ở nhiều nơi |
| `main` | Khởi tạo hệ thống, gọi init theo thứ tự, vòng lặp chính | Toàn bộ mã điều khiển dồn vào một hàm |

**Tiêu chí nghiệm thu dự án:** (1) build sạch với đúng MCU và phiên bản thư viện; (2) nạp và chạy được trên đúng revision kit; (3) có sơ đồ pin map/clock; (4) ISR ngắn, không gọi delay chặn; (5) thao tác chia sẻ ISR–main không làm mất sự kiện ngoài chủ ý; (6) có kịch bản Debugger tối thiểu gồm một lỗi cấu hình GPIO, một lỗi clock/Timer và một lỗi logic FSM; (7) README ghi rõ cách build, nạp, chạy và các giới hạn phần cứng.

Các đoạn mã trong mục 10.2–10.7 là mẫu minh họa theo từng chức năng; chỉ được gọi là “project build hoàn chỉnh” khi đã ghép đủ các mô-đun, file startup, linker script, cấu hình HAL/CMSIS và được biên dịch/nạp thử trên bo mạch mục tiêu.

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

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 9: Input Capture và Đo lường Tín hiệu](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md) | [🏠 Mục lục Giáo trình](README.md) | [Phụ lục B: Ngân hàng Đáp án →](Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_10 #tich_hop_he_thong #debugger #swd #fsm #gpio #exti #timer #pwm #bare_metal #hal
