> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> **Chương 00: Lời nói đầu & Khung đề cương** | [🏠 Mục lục Giáo trình](README.md) | [Chương 1: Kiến trúc lõi ARM Cortex-M4 và Bus Matrix →](Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md)

---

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
> Giới thiệu mục đích biên soạn, lộ trình đào tạo 3 giai đoạn (Cơ sở vi điều khiển – Thực hành kiểm chứng – Ghép nối ngoại vi) và triết lý sư phạm đi từ phần cứng lên phần mềm (**Bare-metal / CMSIS-Core & CMSIS-Device → HAL / STM32CubeMX** kết hợp **Debugger**); chuẩn đầu ra học phần theo định hướng CDIO kèm ma trận liên kết CLO; đặc tả kỹ thuật phần cứng toàn diện của **Kit học tập STM32F407VET6 (F4VE, LQFP100)** (bảng chân Onboard, bảng xung đột chân, cây xung nhịp chuẩn `HSE 8 MHz / SYSCLK 168 MHz`, phân vùng Flash 512 KB); và khung đề cương chi tiết gồm **16 chương** (01 chương mở đầu `Chương 00` và 15 chương nội dung chuyên môn `Chương 01`–`Chương 15`, tích hợp DMA trực tiếp vào các bài ghép nối thay vì tách thành chương độc lập) cùng khung phân bổ 14 buổi học cơ sở, 4 phụ lục (`A–D`) và danh mục bài Lab tiêu chuẩn.

---

## 1. LỜI NÓI ĐẦU

Trong kỷ nguyên của cuộc Cách mạng Công nghiệp lần thứ tư, các hệ thống nhúng (Embedded Systems), thiết bị biên thông minh (Edge Devices) và Internet vạn vật (IoT) đã trở thành trụ cột công nghệ then chốt trong mọi lĩnh vực đời sống, từ tự động hóa công nghiệp, điện tử y sinh, robot tự hành đến các hệ thống điện tử trên ô tô hiện đại. Đứng trước sự phát triển vượt bậc đó, kiến trúc vi điều khiển 8-bit và 16-bit truyền thống dần bộc lộ những giới hạn nghiêm ngặt về băng thông xử lý, dung lượng bộ nhớ cũng như độ chính xác tính toán thời gian thực. 

Sự ra đời của dòng lõi xử lý 32-bit **ARM® Cortex®-M**, đặc biệt là dòng vi kiến trúc hiệu năng cao **Cortex-M4** tích hợp phần cứng tính toán số thực (FPU - Floating Point Unit) và tập lệnh xử lý tín hiệu số (DSP - Digital Signal Processing), đã thiết lập một tiêu chuẩn công nghiệp mới. Trong số các nhà sản xuất bán dẫn thương mại hóa nền tảng này, tập đoàn **STMicroelectronics** với họ vi điều khiển **STM32F4**, tiêu biểu là dòng chip **STM32F407VET6**, đã chiếm lĩnh vị trí hàng đầu nhờ sự cân bằng xuất sắc giữa sức mạnh tính toán (xung nhịp 168 MHz, 210 DMIPS), tập ngoại vi phong phú và hệ sinh thái công cụ hỗ trợ hoàn thiện.

Tại Khoa Điện – Điện tử, Trường Đại học Sư phạm Kỹ thuật – Đại học Đà Nẵng, bộ giáo trình này phục vụ lộ trình đào tạo vi điều khiển gồm **3 giai đoạn liên kết**:
- **Giai đoạn 1 – Cơ sở vi điều khiển STM32F4 (`Chương 01` – `Chương 09`, 14 buổi lên lớp):** Xây dựng năng lực nền tảng về kiến trúc phần cứng Cortex-M4, ngôn ngữ C thao tác thanh ghi (`Chương 03`), GPIO, SysTick, NVIC/EXTI, Timer/Counter, PWM, Input Capture và Output Compare kết hợp kiểm chứng bằng **Debugger**.
- **Giai đoạn 2 – Thực hành vi điều khiển STM32F407 (Hệ thống Lab tương ứng):** Triển khai trên kit thực tế, nạp chương trình, sử dụng Debugger, đo kiểm bằng Oscilloscope / Logic Analyzer, phát hiện và phân tích lỗi.
- **Giai đoạn 3 – Ghép nối ngoại vi và Ứng dụng hệ thống nhúng (`Chương 10` – `Chương 15` cùng Phụ lục A & D):** Mở rộng sang ADC/DAC, UART/USART, Flash nội vi, I2C, SPI, 1-Wire và ghép nối GPIO cơ bản. Trong giai đoạn này, **DMA không được bố trí thành một chương độc lập** mà được tích hợp trực tiếp vào từng bài ghép nối phù hợp (ADC thu thập chuỗi mẫu liên tục ở Chương 10, UART truyền nhận kèm ngắt `IDLE` ở Chương 11, truyền dữ liệu khối ở I2C/SPI) theo đúng **trình tự 6 bước**: *(1) Nguyên lý ngoại vi → (2) Thanh ghi & thông số → (3) Polling → (4) Ngắt → (5) Tích hợp DMA khi bài toán cần → (6) So sánh ưu, nhược điểm từng phương pháp*. Tài liệu tra cứu chuyên sâu về kiến trúc DMA được bố trí tại **Phụ lục D**.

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
| **CLO 4** | **Thiết kế và cấu hình các khối định thời và xử lý xung**: Thiết kế hệ thống tạo cơ sở thời gian định kỳ (Timer cơ bản TIM6/TIM7), đếm sự kiện ngoài (TIM2..5), điều chế độ rộng xung (PWM Mode 1/2 trên TIM3), Output Compare và đo tham số thời gian/tần số tín hiệu xung (Input Capture với cảm biến siêu âm HC-SR04). | Mức 4, 5 (Phân tích, Đánh giá) |
| **CLO 5** | **Thiết kế ghép nối ngoại vi tương tự và truyền thông số** *(Giai đoạn 3)*: Lập trình DMA, ADC 12-bit, DAC phát tín hiệu analog; thiết kế giao tiếp truyền thông nối tiếp USART1 tốc độ 115200 bps kết hợp ngắt và hàng đợi vòng (Ring Buffer); thao tác đọc/ghi vùng nhớ Flash nội vi (Sector 7) và ghép nối I2C, SPI, 1-Wire an toàn. | Mức 5 (Thiết kế, Tích hợp) |
| **CLO 6** | **Năng lực đo kiểm, gỡ lỗi và giải quyết bài toán kỹ thuật thực tế**: Sử dụng Debugger (Breakpoint, Watch/Live Expressions, System Viewer/SFRs) để đối chiếu thanh ghi và luồng thực thi; vận hành Oscilloscope, Logic Analyzer để đo kiểm dạng sóng, phát hiện và xử lý lỗi; tuân thủ quy tắc an toàn điện. | Mức 4, 5 (Kỹ năng thực nghiệm) |

### 2.1 Ma trận liên kết Chuẩn đầu ra (CLO) – Chương – Hình thức đánh giá

| Mã CLO | Chương lý thuyết đóng góp | Giai đoạn đào tạo | Minh chứng và hình thức đánh giá |
|:---:|:---:|:---|:---|
| **CLO 1** | Chương 01, 02 | Giai đoạn 1 (Cơ sở) | Bài tập phân tích kiến trúc, Memory Map, bài kiểm tra lý thuyết |
| **CLO 2** | Chương 02, 03 | Giai đoạn 1 (Cơ sở) | Bài tập tính PLL, bài tập thao tác bit và ánh xạ thanh ghi CMSIS |
| **CLO 3** | Chương 04, 05, 06 | Giai đoạn 1 & 2 | Bài khảo sát Debugger (`Q4.1–Q6.5`), Lab 04A/B, Lab 05A/B, Lab 06A |
| **CLO 4** | Chương 07, 08, 09 | Giai đoạn 1 & 2 | Bài tập tính PSC/ARR/CCR, đo dạng sóng PWM/IC, Lab 07A/B, Lab 08A, Lab 09A |
| **CLO 5** | Chương 10–15, Phụ lục A & D | Giai đoạn 3 (Ghép nối) | Lab 10A–16A, bài tập lớn / đồ án tích hợp hệ thống nhúng (tích hợp DMA) |
| **CLO 6** | Toàn bộ (`Chương 01`–`15`) | Cả 3 giai đoạn | Chấm trực tiếp trên kit bằng Debugger, ảnh chụp đo kiểm và báo cáo thực hành |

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
| **LED1 (D1)** | **`PA6`** | Nối Anode lên `3,3 V` qua trở `1 kΩ`, Cathode vào `PA6`.<br>**Mức tích cực: LOW (Mức 0: Sáng, Mức 1: Tắt)** | Đèn báo trạng thái GPIO, chớp tắt nhịp hệ thống, kênh phát xung PWM 1 (`TIM3_CH1`), ngõ vào Input Capture (`TIM3_CH1`). |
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
| **`PC6`, `PC7`** | Header mở rộng (kiểm tra jumper kit) | `TIM3_CH1/CH2`, `TIM8_CH1/CH2`, `USART6` | Phù hợp làm kênh PWM/Input Capture thay thế `PA6/PA7` khi muốn tách khỏi tải LED onboard. |
| **`PA13`, `PA14`** | Header nạp SWD (`SWDIO`, `SWCLK`) | GPIO thường (mặc định AF0 sau Reset) | **Không** cấu hình đè sang GPIO thường để tránh mất kết nối nạp và gỡ lỗi ST-Link. |
| **`PD4`** | Bus màn hình TFT (`FSMC_NOE`) | GPIO thường | Không dùng làm chân điều khiển ngoài (ví dụ `DE/RE` của RS-485) nếu có gắn màn hình LCD TFT trên kit. |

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

Bộ giáo trình gồm tổng cộng **16 chương**: **01 chương mở đầu (`Chương 00`)** và **15 chương nội dung chuyên môn (`Chương 01` đến `Chương 15`)**, kèm **04 Phụ lục (`A–D`)** và hệ thống bài thực hành **Lab** chuẩn hóa (giữ nguyên **Chương 03** ôn tập C nhúng; **không tách DMA thành chương độc lập** mà tích hợp DMA vào các chương ghép nối ngoại vi và lưu tài liệu tra cứu tại **Phụ lục D**):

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
| **Chương 10** | **Bộ chuyển đổi tương tự - số ADC và DAC** | Giai đoạn 3 | SAR ADC 12-bit, thời gian lấy mẫu và trở kháng nguồn; trình tự 6 bước Polling → Ngắt → **tích hợp DMA Circular** thu thập chuỗi mẫu liên tục; DAC 12-bit phát sóng trên `PA4`. | [Chương 10](Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md) |
| **Chương 11** | **Truyền thông nối tiếp UART và USART** | Giai đoạn 3 | Khung truyền 8N1, tính `BRR` trên APB1/APB2; `USART_DR` (TDR/RDR), cờ `TXE/TC/RXNE/IDLE/ORE`; trình tự 6 bước Polling → Ngắt + Ring Buffer *(trọng tâm)* → **tích hợp DMA + IDLE** và RS-485 *(mở rộng)*. | [Chương 11](Chuong_11_Truyen_Thong_Noi_Tiep_UART_Va_USART.md) |
| **Chương 12** | **Đọc Ghi bộ nhớ FLASH nội vi STM32F4** | Giai đoạn 3 | Đặc tính NOR Flash (`1 → 0`), mở khóa `FLASH_KEYR`, xóa Sector và ghi dữ liệu; quy hoạch vùng cấu hình an toàn tại Sector 7 kèm giới hạn Linker 384 KB và Magic/CRC. | [Chương 12](Chuong_12_Doc_Ghi_Bo_Nho_FLASH_Noi_Vi_STM32F4.md) |
| **Chương 13** | **Giao tiếp I2C** | Giai đoạn 3 | Bus 2 dây Open-Drain (`SDA`, `SCL`), START/STOP, ACK/NACK; tính `CCR`, `TRISE` (100/400 kHz); tích hợp DMA đọc ghi khối EEPROM, đọc RTC DS3231 và khôi phục bus 9 xung nhịp. | [Chương 13](Chuong_13_Giao_Tiep_I2C.md) |
| **Chương 14** | **Giao tiếp SPI** | Giai đoạn 3 | Truyền song công 4 dây, 4 chế độ Mode 0–3 (`CPOL`/`CPHA`); tránh xung đột LED `PA6/PA7` dùng `SPI2` (`PB12–PB15`); đọc Flash W25Qxx và điều khiển MAX7219. | [Chương 14](Chuong_14_Giao_Tiep_SPI.md) |
| **Chương 15** | **Giao tiếp 1-Wire và Cảm biến DS18B20** | Giai đoạn 3 | Bus 1 dây Open-Drain, ROM 64-bit, CRC8, 4 khe thời gian bằng `TIM6` độ phân giải `1 µs`; đọc nhiệt độ DS18B20 trên `PB0`. | [Chương 15](Chuong_15_Giao_Tiep_1_Wire.md) |
| **Phụ lục A** | **Ghép nối ngoại vi cơ bản bằng GPIO** | Giai đoạn 3 | Tách riêng từ nội dung ghép nối: quét ma trận phím 4×4, quét LED 7 thanh đa chữ số (*Time-Multiplexing*), điều khiển màn hình LCD 16×2 (HD44780 chế độ 4-bit). | [Phụ lục GPIO](Phu_Luc_A_Ghep_Noi_Ngoai_Vi_Co_Ban_Bang_GPIO.md) |
| **Phụ lục B & C** | **Ngân hàng đáp án & Sổ tay gỡ rối** | Toàn khóa | Đáp án chi tiết các câu hỏi/bài tập 15 chương + Phụ lục D và sổ tay tra cứu xử lý lỗi phần cứng/phần mềm STM32F4. | [Phụ lục B](Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md) / [Phụ lục C](Phu_Luc_C_So_Tay_Tra_Cuu_Loi_Va_Go_Roi_Phan_Cung_STM32F4.md) |
| **Phụ lục D** | **Tham chiếu Kiến trúc Bộ điều khiển DMA** | Bổ trợ Giai đoạn 3 | Tài liệu tra cứu chuyên sâu bổ trợ Chương 10–14: DMA1/DMA2, bảng ánh xạ Stream/Channel, FIFO, Ping-Pong Buffer, truyền M2M và cảnh báo `CCM RAM`. | [Phụ lục D](Phu_Luc_D_Tham_Chieu_Kien_Truc_Bo_Dieu_Khien_DMA_STM32F4.md) |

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
| **Lab 09A** | **Input Capture đo tần số, độ rộng xung và bài tích hợp 2 Timer** | Dùng `TIM3_CH1` (`PC6`) chế độ Input Capture đo tần số và Duty tín hiệu loopback từ `TIM4_CH1` (`PD12`) *(phần HC-SR04 làm bài mở rộng chuyển tiếp Giai đoạn 3)*. | [Lab 09A](../Thuc_Hanh/Lab_09A_Input_Capture_Do_Tan_So_Va_Do_Rong_Xung_HC_SR04.md) |
| **Lab 10A** | **DMA chép bộ nhớ và Timer kích hoạt DMA *(bổ trợ Phụ lục D)*** | Bài thực hành bổ trợ cơ chế truyền M2M đo chu kỳ DWT và Timer TIM1 kích hoạt DMA2 (kết hợp khi học Chương 10–11). | [Lab 10A](../Thuc_Hanh/Lab_10A_DMA_Chep_Bo_Nho_Va_Timer_Kich_Hoat_DMA.md) |
| **Lab 11A** | **Chuyển đổi ADC đa kênh dùng DMA và DAC *(Chương 10)*** | Lấy mẫu tín hiệu biến trở analog qua ADC1_IN1 (`PA1`), đóng gói mảng SRAM bằng DMA; phát tín hiệu dạng sóng analog bằng DAC_OUT1 (`PA4`). | [Lab 11A](../Thuc_Hanh/Lab_11A_Chuyen_Doi_ADC_Da_Kenh_Dung_DMA_Va_Phat_Song_DAC.md) |
| **Lab 12A** | **Giao tiếp UART và Bộ đệm vòng Ring Buffer *(Chương 11)*** | Cấu hình USART1 (`PA9/PA10`, 115200 bps), truyền nhận dữ liệu chuỗi lệnh với máy tính, tích hợp Ring Buffer và IDLE + DMA. | [Lab 12A](../Thuc_Hanh/Lab_12A_Giao_Tiep_UART_Truyen_Nhan_Du_Lieu_Va_Ring_Buffer.md) |
| **Lab 13A** | **Lưu trữ tham số cấu hình vào Flash nội vi *(Chương 12)*** | Xây dựng trình điều khiển mở khóa, xóa và ghi cấu hình thiết bị (Baudrate, chu kỳ, ngưỡng cảm biến) vào Sector 7 an toàn. | [Lab 13A](../Thuc_Hanh/Lab_13A_Luu_Tru_Cau_Hinh_Thiet_Bi_Vao_Flash_Noi_Vi_STM32F4.md) |
| **Lab 14A** | **Giao tiếp I2C đọc RTC DS3231 và Cứu bus *(Chương 13)*** | Cấu hình ngoại vi I2C1 (`PB8/PB9`), đọc ghi thanh ghi thời gian thực RTC DS3231, quét bus tìm thiết bị và thuật toán 9-clock giải phóng bus kẹt. | [Lab 14A](../Thuc_Hanh/Lab_14A_Giao_Tiep_I2C_Doc_RTC_DS3231_Va_Khoi_Phuc_Bus.md) |
| **Lab 15A** | **Giao tiếp SPI đọc Flash W25Qxx & MAX7219 *(Chương 14)*** | Cấu hình ngoại vi SPI2 (`PB12–PB15` tránh xung đột LED `PA6/7`), đọc JEDEC ID chip nhớ Flash W25Q16 và điều khiển ma trận LED qua IC MAX7219. | [Lab 15A](../Thuc_Hanh/Lab_15A_Giao_Tiep_SPI_Doc_Flash_W25Qxx_Va_Quet_LED_MAX7219.md) |
| **Lab 16A** | **Giao tiếp 1-Wire đọc nhiệt độ DS18B20 *(Chương 15)*** | Thiết kế bus 1 dây trên chân `PB0` kết hợp TIM6 delay `1 µs`, đo nhiệt độ cảm biến số DS18B20 và kiểm tra tính toàn vẹn dữ liệu bằng mã CRC8. | [Lab 16A](../Thuc_Hanh/Lab_16A_Giao_Tiep_1_Wire_Doc_Cam_Bien_Nhiet_Do_DS18B20.md) |

---

## 5. HƯỚNG DẪN PHƯƠNG PHÁP GIẢNG DẠY VÀ HỌC TẬP

### 5.1 Dành cho Giảng viên: Phân bổ thời lượng thống nhất và Tổ chức buổi học

Bộ giáo trình hỗ trợ đồng thời hai phương án giảng dạy tùy theo chương trình đào tạo của từng khóa:

- **Phương án 1 – Học phần Cơ sở vi điều khiển STM32F4 (14 buổi × 3 giờ trên lớp + ~6 giờ tự học/buổi; tương đương 56 tiết dạy trực tiếp — hoặc 3 tín chỉ gồm 30 tiết lý thuyết + 30 tiết thực hành/bài tập tổ chức trong 14 buổi học + 1 buổi tổng kết/đánh giá):** Tập trung sâu vào **Chương 01 đến Chương 09** để tạo nền tảng vững chắc trước khi sinh viên chuyển sang học phần Thực hành và học phần Ghép nối ngoại vi (`Chương 10`–`Chương 15`).

| Buổi | Chương / Nội dung trọng tâm | Kiến thức bắt buộc | Nội dung mở rộng / Tự học | Lab & Kiểm chứng Debugger |
|:---:|---|---|---|---|
| **01** | Chương 00 & Chương 01 | Kiến trúc Harvard cải tiến, Bus Matrix, Memory Map 4 GB, phân tầng Bare-metal / CMSIS / HAL | Toolchain, Linker Script (`.text/.data/.bss`), CCM RAM | Lab 00 (Cài IDE, ST-Link, nạp thử) |
| **02** | Chương 02 | Clock Gating, nguồn HSI/HSE, Main PLL (`8 → 168 MHz`), `FLASH->ACR` Latency, quy trình khởi động | CSS & `NMI_Handler()`, đọc trước Chương 03 cho mục `2.7.2` | Quan sát `RCC->CR`, `PLLCFGR`, `CFGR` trên SFRs |
| **03** | Chương 03 | Ôn tập C nhúng: `<stdint.h>`, phép toán bit, mặt nạ, `volatile`, con trỏ, ánh xạ `struct` CMSIS-Device | Kiểm tra căn chỉnh bộ nhớ `offsetof` / `_Static_assert` | Quan sát địa chỉ biến và thanh ghi trên Memory/Watch |
| **04** | Chương 04 (Phần 1) | Kiến trúc 4 khối GPIO, Push-Pull/Open-Drain, `MODER/OTYPER/OSPEEDR/PUPDR/ODR/BSRR` | Tính nguyên tử của `BSRR` qua Disassembly | `Q4.1–Q4.3`, Lab 04A (LED1/LED2 Bare-metal & HAL) |
| **05** | Chương 04 (Phần 2) | Ngõ vào `IDR`, Floating/Pull-up/Pull-down, chống dội phím, quy trình khởi tạo an toàn và `HAL_StatusTypeDef` | So sánh 3 cấp độ truy cập LED, Phụ lục ghép nối GPIO | `Q4.4–Q4.5`, Lab 04B (Nút nhấn `WK_UP`, `K0`, `K1`) |
| **06** | Chương 05 | Kiến trúc 5 khối SysTick, `CTRL/LOAD/VAL`, Polling, ngắt `1 ms`, HAL Time-Base, Delay không chặn & **Soft Timer** | **Cooperative Task Scheduler**, lỗi tràn 32-bit, `Delay_us()` | `Q5.1–Q5.4`, Lab 05A, Lab 05B |
| **07** | Chương 06 (Phần 1) | NVIC từ một nguồn ngắt → cùng mức → lồng ngắt, bảng vector, `PRIGROUP`, thanh ghi `ISER/ISPR/IABR/IPR` | Tail-Chaining, Late Arrival, độ trễ vào ngắt tối thiểu 12 chu kỳ | `Q6.1`, `Q6.2` trên System Viewer/SFRs |
| **08** | Chương 06 (Phần 2) | Sơ đồ 6 khối EXTI (RM0090 Fig. 41), `SYSCFG_EXTICR`, `EXTI->PR` (W1C), 3 mô hình kiến trúc ISR và lỗi Deadlock `HAL_Delay()` | So sánh 4 kỹ thuật chống dội phím bằng ngắt | `Q6.3–Q6.5`, Lab 06A (Nút `PE3/PE4/PA0`) |
| **09** | Chương 07 (Phần 1) | Kiến trúc Timer, `TIMCLK` (APB1 `84 MHz` / APB2 `168 MHz`), `PSC`, `CNT`, `ARR`, ví dụ xương sống `TIM3` tạo mốc `1 ms` | Công thức thiết kế ngược, Timer 16-bit vs 32-bit | `Q7.1–Q7.2`, chuỗi `T7.1–T7.3` |
| **10** | Chương 07 (Phần 2) | `Update Event`, `UIF`, `UIE`, `ARPE` (Shadow), Polling vs Interrupt (`CMSIS` & `HAL`), đếm sự kiện ngoài (*External Clock Mode 1*) | Giới thiệu định hướng `TIM1/TIM8` | `Q7.3–Q7.7`, chuỗi `T7.4–T7.6`, Lab 07A & 07B |
| **11** | Chương 08 (Phần 1) | Nhánh đầu ra CCU: **Output Compare**, `Compare Match`, 8 chế độ `OCxM` (`Frozen`, `Active`, `Inactive`, **OC Toggle** Duty `50%` & đa tần số) | **One-Pulse Mode (`OPM`)** cấp Timer | `T8.1` (OC Toggle trên `PA6/PA7`), Debugger `CCRx`/`SR` |
| **12** | Chương 08 (Phần 2) | **PWM Mode 1/2**, cực tính `CCxP`, phân biệt `Active`/`HIGH`/`LED ON time`, `CCR Preload`, Fade LED, PWM nhiều kênh & Servo SG90 | **Center-aligned PWM**, Động cơ DC cầu H, Passive Buzzer | `T8.2–T8.5`, Lab 08A (`Lab 08A–08E`), đo Oscilloscope |
| **13** | Chương 09 | **Input Capture**: 4 tầng (`ICxF`, `CCxP/CCxNP`, `ICxPSC`, chốt `CCRx` & `CCxIF`/`CCxOF`), đo `T`/`f`/Duty, xử lý tràn (`ARR=65 535` vs tùy chỉnh), sai số đo | **PWM Input Mode** *(mở rộng)*; Encoder & HC-SR04 chuyển Giai đoạn 3 | `D9.1–D9.6`, `T9.1–T9.6`, bài tích hợp `TIM4` PWM → `TIM3` IC, Lab 09A |
| **14** | Ôn tập & Đánh giá | Tổng hợp chuỗi Bare-metal → CMSIS → HAL; thực hành chẩn đoán lỗi bằng Debugger trên các kịch bản tổng hợp | Định hướng chuyển tiếp sang Giai đoạn 3 (`Chương 10`–`15`) | Kiểm tra đánh giá năng lực thực hành & vấn đáp |

- **Phương án 2 – Học phần Ghép nối ngoại vi và Ứng dụng hệ thống nhúng (Giai đoạn 3):** Triển khai `Chương 10` đến `Chương 15` (ADC/DAC tích hợp DMA, UART/USART tích hợp DMA + IDLE, Flash nội vi, I2C, SPI, 1-Wire) cùng `Phụ lục A`, `Phụ lục D (DMA)` và `Lab 10A`–`Lab 16A`. Mỗi ngoại vi trong giai đoạn này tuân thủ trình tự 6 bước *(Nguyên lý → Thanh ghi → Polling → Ngắt → Tích hợp DMA khi cần → So sánh ưu, nhược điểm)*, kế thừa trực tiếp năng lực thao tác thanh ghi và Debugger đã hình thành ở Giai đoạn 1.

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
