> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 11 - Bộ chuyển đổi tương tự - số ADC và DAC|📖 Lý thuyết Chương 11]] | [[Lab 10A - DMA chep bo nho va Timer kich hoat DMA|← Lab 10A (DMA chép bộ nhớ & Timer DMA)]] | [[Lab 12A - Giao tiep UART truyen nhan du lieu va Bo dem Ring Buffer|Bài tiếp: Lab 12A (UART & Ring Buffer) →]]

---

# Bài Thực hành Lab 11A: Chuyển đổi ADC Đa kênh DMA và Phát sóng DAC

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Thời lượng thực hành:** 2 tiết (90 phút).
> - **Hình thức thực hiện:** Thực hành trên Kit vi điều khiển STM32F407VET6 (F4VE Black Board LQFP100).
> - **Điều kiện tiên quyết:**
>   - Đã học Chương 11: Bộ chuyển đổi tương tự - số (ADC) và DAC (Mục 11.3, 11.7 & 11.9).
>   - Đã hoàn thành Lab 07A (Ngắt định thời Timer) và Lab 08A (Điều chế độ rộng xung PWM).

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Khảo sát và làm chủ hai khối ngoại vi xử lý tín hiệu tương tự cốt lõi trên vi điều khiển STM32F407VET6: **Bộ chuyển đổi Tương tự - Số (ADC1 12-bit)** và **Bộ chuyển đổi Số - Tương tự (DAC 12-bit)**. Nội dung thực hành gồm thiết kế và lập trình 3 ứng dụng xử lý tín hiệu analog tiêu chuẩn:
> 1. **Thu thập dữ liệu cảm biến đa kênh tự động bằng ADC Scan Mode kết hợp DMA:** Đọc đồng thời 2 kênh analog (Kênh 1: Biến trở núm xoay **PA1 — ADC1_IN1**; Kênh 2: Cảm biến quang trở LDR **PA2 — ADC1_IN2**). Dữ liệu tự động cập nhật tuần hoàn vào mảng RAM thông qua bộ điều khiển **DMA2 Stream 0 (Channel 0)** chạy ngầm $100\%$ không tiêu tốn chu kỳ xử lý của CPU.
> 2. **Hệ thống giám sát an toàn điện áp bằng Analog Watchdog (AWD):** Thiết lập cửa sổ giám sát phần cứng trên kênh PA1 với ngưỡng cao $2.5\text{ V}$ và ngưỡng thấp $1.0\text{ V}$. Kích hoạt ngắt khẩn cấp phần cứng bật đèn **LED D3 trên kit (D3 — PA7, Active-Low)** ngay khi điện áp vượt ngưỡng cho phép mà không cần CPU thăm dò liên tục bằng phần mềm.
> 3. **Máy phát tín hiệu sóng hình Sin (Sine Wave Generator) $1\text{ kHz}$ qua DAC1 (PA4):** Xây dựng bảng Look-up Table 32 điểm, sử dụng bộ định thời TIM2 phát xung nhịp TRGO $32\text{ kHz}$ kết hợp **DMA1 Stream 5 (Channel 7)** đẩy dữ liệu tuần hoàn ra chân **PA4**, tái tạo dạng sóng Sin chuẩn quan sát trên máy hiện sóng Oscilloscope. Đèn **LED D1 trên kit (D1 — PA6, Active-Low)** nhấp nháy báo nhịp tim hoạt động của hệ thống.
> 
> Triển khai bài toán bằng hai phương pháp song song: **Bare-metal CMSIS** (can thiệp trực tiếp các thanh ghi `RCC`, `GPIOx_MODER`, `ADC_CCR`, `ADC1_CR1`, `ADC1_CR2`, `ADC1_SMPR2`, `ADC1_SQR3`, `ADC1_HTR`, `ADC1_LTR`, `DAC_CR`, `DAC_DHR12R1`) và **Thư viện chuẩn HAL** kết hợp STM32CubeMX.

> [!TIP] **Hiểu nhanh cơ chế DMA (Direct Memory Access) trong 10 dòng:**
> - **Vấn đề của CPU:** Bình thường, mỗi khi ADC hoàn thành việc chuyển đổi một mẫu, CPU phải can thiệp đọc thanh ghi dữ liệu `ADC_DR` rồi ghi vào RAM. Với chuỗi quét nhiều kênh lặp lại ở tốc độ cao, CPU sẽ bị chiếm dụng toàn bộ thời gian chỉ để làm nhiệm vụ sao chép dữ liệu cơ học.
> - **Giải pháp DMA:** DMA là khối phần cứng độc lập đóng vai trò "cầu nối vận chuyển" trực tiếp giữa Ngoại vi và Bộ nhớ SRAM qua ma trận Bus Matrix mà không cần CPU can thiệp.
> - **Chế độ Circular (Vòng tròn):** Khi ADC chuyển đổi xong Kênh 1, DMA tự động chuyển vào ô nhớ `buffer[0]`; chuyển đổi xong Kênh 2, DMA chuyển vào `buffer[1]` rồi tự động quay lại đầu mảng. CPU chỉ việc đọc mảng RAM này bất cứ lúc nào cần mà không mất một chu kỳ xung nhịp nào cho việc chờ đợi!
> 
> ```text
> [ADC1 Channels] ──(Dữ liệu 12-bit)──► [Thanh ghi ADC1_DR]
>                                               │ (Tự động kích hoạt)
>                                               ▼
> [DMA2 Stream 0 Channel 0] ──────────► [RAM: adc_buffer[0], adc_buffer[1]]
> (Chạy ngầm hoàn toàn, CPU tự do xử lý tác vụ khác!)
> ```

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. **Hiểu rõ nguyên lý hoạt động của khối SAR ADC 12-bit (RM0090):** Giải thích quy trình lấy mẫu, lượng tử hóa và tính toán điện áp thực tế $V_{\text{in}} = \frac{\text{ADC-RAW} \times V_{\text{REF+}}}{4095.0}$ dựa trên điện áp tham chiếu đo được tại chân VR+.
> 2. **Khắc phục lỗi ghi đè dữ liệu (Register Overwrite):** Giải thích tại sao nhóm Regular chỉ có duy nhất một thanh ghi `ADC_DR` và làm chủ kỹ thuật phối hợp **Scan Mode + DMA Circular Buffer** để lưu trữ đa kênh an toàn.
> 3. **Cấu hình bộ chia xung nhịp ADC an toàn:** Nắm vững giới hạn tần số $f_{\text{ADC}} \le 30\text{ MHz}$, tính toán bộ chia `ADCPRE = /4` trên bus APB2 ($84\text{ MHz}$) để đạt $f_{\text{ADC}} = 21\text{ MHz}$.
> 4. **Vận hành khối giám sát điện áp phần cứng Analog Watchdog:** Cấu hình thanh ghi `HTR` và `LTR`, kích hoạt ngắt khẩn cấp điều khiển đèn LED D3 trên kit cảnh báo vượt ngưỡng.
> 5. **Nắm vững khối DAC và Kỹ thuật tạo sóng tương tự:** Cấu hình ngõ ra DAC1 (PA4), bật mạch đệm `OutputBuffer`, tính toán tần số kích hoạt Timer TRGO để phát sóng hình Sin mượt mà.
> 6. **Lập trình Bare-metal CMSIS chuyên sâu:** Thao tác bitmask trực tiếp trên hệ thống thanh ghi ADC, DAC và DMA không phụ thuộc thư viện ngoài.
> 7. **Đo đạc và kiểm thử thực nghiệm:** Đo điện áp tham chiếu $V_{\text{REF+}}$ trên chân VR+ bằng đồng hồ VOM; sử dụng máy hiện sóng Oscilloscope kiểm tra dạng sóng và biên độ của tín hiệu Sin từ DAC.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có sẵn nút WK_UP (PA0), LED D1 (PA6), LED D3 (PA7) |
| 2 | Biến trở xoay (tùy chọn, kit không kèm) | Biến trở chiết áp $10\text{ k}\Omega$ (chân đơn hoặc cắm test board) | 01 | Tạo điện áp biến thiên $0\text{ V} - 3.3\text{ V}$ vào PA1. Nếu không có, dùng các cách ở mục 1.3 |
| 3 | Cảm biến quang trở (tùy chọn) | Quang trở LDR $\Phi 5\text{ mm}$ kèm điện trở $10\text{ k}\Omega$ | 01 bộ | Mắc cầu phân áp vào chân PA2 đo ánh sáng. Nếu không có, nối PA2 xuống GND hoặc lên 3V3 để thử |
| 4 | Đồng hồ vạn năng (VOM) | Đồng hồ đo số (DMM) đo điện áp DC chính xác tới $1\text{ mV}$ | 01 | Đo điện áp chân VR+ và kiểm tra điện áp biến trở |
| 5 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số 2 kênh (băng thông $\ge 20\text{ MHz}$) | 01 | Đo kiểm dạng sóng Sin từ chân DAC1 (PA4) |
| 6 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB) | 01 | Kết nối qua header SWD P1 |
| 7 | Breadboard & Dây nối | Bo mạch cắm thử nghiệm, dây bus đực - cái, đực - đực | 01 bộ | Kết nối biến trở và quang trở |
| 8 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x, STM32CubeMX | 01 | Đã cài đặt driver ST-Link USB |

### 1.2 Sơ đồ kết nối phần cứng và phân định chân

| Ngoại vi kết nối | Chân STM32 | Chức năng phần cứng | Cấu hình GPIO | Ghi chú an toàn mạch điện |
|:---|:---|:---|:---|:---|
| **Nguồn analog (biến trở hoặc DAC nối ngược)** | **PA1 (Pin 24)** | `ADC1_IN1` | `GPIO_MODE_ANALOG` | Điện áp ngõ vào biến thiên $0\text{ V} \rightarrow 3.3\text{ V}$ |
| **Quang trở LDR** | **PA2 (Pin 25)** | `ADC1_IN2` | `GPIO_MODE_ANALOG` | Mắc cầu phân áp với trở $10\text{ k}\Omega$ lên nguồn $3.3\text{ V}$ |
| **Ngõ ra tương tự DAC1** | **PA4 (Pin 29)** | `DAC_OUT1` | `GPIO_MODE_ANALOG` | Nối que đo máy hiện sóng Oscilloscope |
| **Đèn LED D1 trên kit** | **PA6 (Pin 31)** | GPIO Output | Output Push-Pull | Active-Low, nhấp nháy báo nhịp tim hệ thống (Heartbeat) |
| **Đèn LED D3 trên kit** | **PA7 (Pin 32)** | GPIO Output | Output Push-Pull | Active-Low, bật sáng khi điện áp PA1 vượt ngưỡng AWD |
| **LED mở rộng (tùy chọn)** | **PD12, PD14** | GPIO Output | Output Push-Pull | LED rời cắm hàng rào header mở rộng (không phải LED trên kit) |
| **Điện áp tham chiếu VR+** | **Chân VR+** | `VREF+` Analog | Ngõ vào tham chiếu | Đo bằng VOM trước khi thực hành để lấy giá trị chuẩn |

```text
                       KIT STM32F407VET6 (F4VE)
     ┌─────────────────────────────────────────────────────────────┐
     │ [Nguồn analog ]  ──► PA1 (Pin 24 - ADC1_IN1)  ──► Đo điện áp analog 0 - 3.3V
     │ [Quang trở LDR]  ──► PA2 (Pin 25 - ADC1_IN2)  ──► Đo cường độ ánh sáng
     │                                                             │
     │ [Oscilloscope]   ◄── PA4 (Pin 29 - DAC_OUT1)  ──► Xuất sóng Sin 1 kHz (Vpp = 3.3V)
     │                                                             │
     │ [LED D1 trên kit]◄── PA6 (Pin 31 - LED D1)    ──► [Active-Low] Nhịp tim hệ thống
     │ [LED D3 trên kit]◄── PA7 (Pin 32 - LED D3)    ──► [Active-Low] Bật sáng khi AWD vượt ngưỡng
     │                                                             │
     │ [Đo VOM chuẩn]   ◄── VR+ (Chân VREF+ Header)  ──► Đo điện áp chuẩn VREF+ trước khi đo ADC!
     └─────────────────────────────────────────────────────────────┘
```

> [!NOTE] **Ưu điểm chọn chân PA1 và PA2 cho ADC:**
> Chân `PA0` trên kit STM32F407VET6 được đấu cố định với nút nhấn Onboard **WK_UP** (có kèm trở kéo xuống $10\text{ k}\Omega$ phần cứng). Việc sử dụng chân `PA1` và `PA2` giúp đường tín hiệu analog hoàn toàn sạch sẽ, không bị méo dạng hay sụt áp bởi mạch nút nhấn trên bo mạch.

> [!IMPORTANT] **ĐO ĐIỆN ÁP THAM CHIẾU VREF+ TRÊN CHÂN VR+:**
> Trên kit F4VE, chân `VREF+` của vi điều khiển được đưa ra hàng rào header với ký hiệu **VR+** (mặc định được nối với đường nguồn 3.3V qua cuộn cảm lọc nhiễu). Do nguồn cấp từ cổng USB máy tính có thể dao động, điện áp thực tế tại chân VR+ thường nằm trong khoảng $3.25\text{ V} - 3.32\text{ V}$.
> 
> **Thao tác bắt buộc:** Trước khi nạp code và đo đạc, sử dụng đồng hồ VOM đo điện áp chính xác giữa chân **VR+** và **GND**, sau đó ghi lại giá trị này (ký hiệu $V_{\text{REF+}}$) để đưa vào công thức quy đổi điện áp:
> $$V_{\text{in}} = \frac{\text{ADC-RAW} \times V_{\text{REF+}}}{4095.0}$$

### 1.3 Nguồn tín hiệu analog khi kit không có biến trở

Kit F4VE không có biến trở tích hợp sẵn. Người học có thể áp dụng các phương án sau cho chân PA1 (và PA2 nếu không có quang trở):

| Phương án | Cách thực hiện chi tiết | Dải điện áp tạo ra |
|:---|:---|:---|
| **Dây nối trực tiếp** | Nối PA1 xuống GND, rồi chuyển nối PA1 lên chân nguồn 3V3 | Khoảng $0\text{ V}$ và khoảng $3.3\text{ V}$ |
| **Cầu phân áp điện trở** | Hai điện trở bằng nhau ($10\text{ k}\Omega$) nối tiếp giữa 3V3 và GND, điểm giữa nối PA1 | Khoảng $1.65\text{ V}$ |
| **DAC nối ngược** | Nối dây từ PA4 sang PA1 (DAC đang phát sóng Sin $1\text{ kHz}$, ADC đo lại sóng Sin) | Sóng Sin $0\text{ V}$ đến $3.3\text{ V}$ |
| **Biến trở ngoài** | Biến trở chiết áp xoay $10\text{ k}\Omega$ (nếu có cắm breadboard thử nghiệm) | $0\text{ V}$ đến $3.3\text{ V}$ |

Với ba điểm đo $0\text{ V}$, khoảng $1.65\text{ V}$ và $3.3\text{ V}$, người học hoàn toàn có thể kiểm tra chức năng chuyển đổi ADC và mạch giám sát Analog Watchdog mà không bắt buộc phải có biến trở rời (xem chi tiết mục 5.1).

---

## 2. CƠ SỞ LÝ THUYẾT VÀ BẢN ĐỒ THANH GHI (RM0090)

### 2.1 Xung nhịp và Phân bổ Bus ngoại vi

- Khối `ADC1` nằm trên trục bus APB2 ($F_{\text{PCLK2}} = 84\text{ MHz}$).
- Khối `DAC` nằm trên trục bus APB1 ($F_{\text{PCLK1}} = 42\text{ MHz}$). Các Timer trên APB1 (như TIM2) chạy ở tần số nhân đôi: $F_{\text{TIMCLK}} = 84\text{ MHz}$.

### 2.2 Sơ đồ khối cấu trúc ADC đơn (RM0090 Figure 44)

![Sơ đồ khối cấu trúc ADC đơn RM0090](../images/lab11a/fig_44_single_adc_block_diagram.png)

*Hình 11A.1: Sơ đồ khối chức năng chi tiết của một bộ ADC STM32F4 gồm bộ dồn kênh ngõ vào, khối lấy mẫu SAR 12-bit, thanh ghi dữ liệu Regular/Injected và bộ giám sát Analog Watchdog (Trích xuất từ RM0090 Figure 44).*

### 2.3 Sơ đồ nguyên lý khối giám sát điện áp Analog Watchdog (RM0090 Figure 46)

![Sơ đồ nguyên lý khối giám sát điện áp Analog Watchdog RM0090](../images/lab11a/fig_46_analog_watchdog.png)

*Hình 11A.2: Khối giám sát ngưỡng điện áp Analog Watchdog (AWD) tự động so sánh mã chuyển đổi ADC với hai thanh ghi ngưỡng HTR và LTR để kích hoạt cờ ngắt AWD (Trích xuất từ RM0090 Figure 46).*

### 2.4 Sơ đồ khối kênh DAC (RM0090 Figure 64)

![Sơ đồ khối chức năng một kênh DAC RM0090](../images/lab11a/fig_64_dac_channel_block_diagram.png)

*Hình 11A.3: Sơ đồ khối kiến trúc một kênh chuyển đổi DAC gồm thanh ghi dữ liệu DHRx, thanh ghi giữ DORx và bộ khuếch đại đệm ngõ ra Output Buffer (Trích xuất từ RM0090 Figure 64).*

### 2.5 Ánh xạ kênh DMA cho ADC1 và DAC1 (RM0090 Table 43 & 44)

Theo Reference Manual RM0090:
- **ADC1 nằm trên bộ điều khiển DMA2:**
  - Chọn **DMA2 Stream 0, Channel 0** (hoặc DMA2 Stream 4, Channel 0). Hướng truyền: *Peripheral-to-Memory*, chế độ *Circular*, kích thước dữ liệu *Half-Word (16-bit)*.
- **DAC1 Channel 1 nằm trên bộ điều khiển DMA1:**
  - Chọn **DMA1 Stream 5, Channel 7** (hoặc DMA1 Stream 4, Channel 7). Hướng truyền: *Memory-to-Peripheral*, chế độ *Circular*, kích thước dữ liệu *Half-Word (16-bit)*.

### 2.6 Cấu hình Clock Tree và Bài tập tính thời gian chuyển đổi ADC

Khối `ADC1` nhận xung nhịp từ bus APB2 ($F_{\text{PCLK2}} = 84\text{ MHz}$):
- **Prescaler:** $\text{ADCPRE} = /4 \Longrightarrow f_{\text{ADC}} = \frac{84\text{ MHz}}{4} = 21\text{ MHz}$ (Nằm trong dải danh định an toàn $0.6\text{ MHz} \le f_{\text{ADC}} \le 30\text{ MHz}$).
- **Chu kỳ xung nhịp ADC:** $t_{\text{ADC}} = \frac{1}{21\text{ MHz}} \approx 47.6\text{ ns}$.
- **Thời gian lấy mẫu ($T_{\text{sample}}$):** Cấu hình `SMP1 = SMP2 = 56 chu kỳ` (đảm bảo nạp đầy tụ lấy mẫu $C_{\text{ADC}}$ với trở kháng biến trở $10\text{ k}\Omega$).

> [!TIP] **Bài tập tính toán thời gian lấy mẫu (Có đáp án):**
> 1. **Thời gian chuyển đổi 1 kênh đơn:**
> 
> $$T_{\text{conv}} = T_{\text{sample}} + 12\text{ chu kỳ SAR} = 56 + 12 = 68\text{ chu kỳ xung } f_{\text{ADC}}$$
> 
> $$T_{\text{conv}} = \frac{68}{21\text{ MHz}} \approx 3.238\text{ }\mu\text{s} \approx 3.24\text{ }\mu\text{s}$$
> 
> 2. **Thời gian hoàn thành một chu kỳ quét 2 kênh liên tiếp (PA1 và PA2):**
> 
> $$T_{\text{scan}} = 2 \times T_{\text{conv}} = 2 \times 3.238\text{ }\mu\text{s} \approx 6.476\text{ }\mu\text{s} \approx 6.5\text{ }\mu\text{s}$$
> 
> Tần số cập nhật dữ liệu quét tương ứng: $f_{\text{scan}} = \frac{1}{6.476\text{ }\mu\text{s}} \approx 154.4\text{ kHz}$.

### 2.7 Tính toán phát sóng hình Sin $1\text{ kHz}$ qua DAC1 (PA4)

Để phát ra tín hiệu sóng hình Sin có tần số $f_{\text{out}} = 1\text{ kHz}$ ($1000\text{ Hz}$):
- **Số điểm mẫu trên một chu kỳ sóng ($N_{\text{samples}}$):** Chọn $N = 32$ điểm (đủ mịn và tiết kiệm dung lượng RAM).
- **Tần số kích hoạt yêu cầu ($f_{\text{trigger}}$):**
  $$f_{\text{trigger}} = f_{\text{out}} \times N_{\text{samples}} = 1000\text{ Hz} \times 32 = 32.000\text{ Hz} = 32\text{ kHz}$$
- **Thiết kế Timer 2 (Nằm trên APB1 có $F_{\text{TIMCLK}} = 84\text{ MHz}$):**
  $$f_{\text{trigger}} = \frac{F_{\text{TIMCLK}}}{(PSC + 1) \times (ARR + 1)} \Longrightarrow 32.000 = \frac{84.000.000}{(PSC + 1) \times (ARR + 1)}$$
  - Chọn $PSC = 0 \Longrightarrow PSC + 1 = 1$.
  - Tính $ARR$:
  $$ARR + 1 = \frac{84.000.000}{32.000} = 2625 \Longrightarrow ARR = 2625 - 1 = 2624$$
  - Cấu hình `TIM2_CR2` bit `MMS = 010b` (Update Event làm tín hiệu TRGO kích hoạt DAC nạp giá trị mới).

---

## 3. THỰC HÀNH PHẦN 1: LẬP TRÌNH BARE-METAL CMSIS

Trong chương trình Bare-metal:
- Cấu hình chân PA1 và PA4 sang chế độ Analog (`MODER = 11b`).
- Cấu hình chân LED D1 (PA6) và LED D3 (PA7) sang chế độ Output Push-pull (Active-Low).
- Khởi tạo ADC1 đọc kênh 1 (PA1) và DAC1 phát điện áp analog trực tiếp tương ứng ra PA4.

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB 11A – PHẦN 1: BARE-METAL CMSIS
 * Ngoại vi: ADC1 (PA1), DAC1 (PA4), LED D1 (PA6), LED D3 (PA7)
 * Kit: STM32F407VET6 (F4VE Black Board LQFP100)
 * ============================================================================== */

#include "stm32f4xx.h"

/* Bảng 32 giá trị sóng hình Sin 12-bit (Tâm 2048, biên độ 2047) */
const uint16_t Sine12bit_LUT[32] = {
    2048, 2447, 2831, 3185, 3495, 3750, 3939, 4056,
    4095, 4056, 3939, 3750, 3495, 3185, 2831, 2447,
    2048, 1648, 1264,  910,  600,  345,  156,   39,
       0,   39,  156,  345,  600,  910, 1264, 1648
};

/**
 * @brief Cấu hình Clock hệ thống 168 MHz từ HSE 8 MHz
 */
void SystemClock_Config_168MHz(void) {
    RCC->CR |= RCC_CR_HSEON;
    while (!(RCC->CR & RCC_CR_HSERDY));

    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    PWR->CR |= PWR_CR_VOS;

    FLASH->ACR = FLASH_ACR_ICEN | FLASH_ACR_DCEN | FLASH_ACR_LATENCY_5WS;

    /* HCLK = 168 MHz, PCLK1 = 42 MHz, PCLK2 = 84 MHz */
    RCC->CFGR |= RCC_CFGR_HPRE_DIV1 | RCC_CFGR_PPRE1_DIV4 | RCC_CFGR_PPRE2_DIV2;

    /* PLL: M=4, N=168, P=2 (168 MHz) */
    RCC->PLLCFGR = (4U << RCC_PLLCFGR_PLLM_Pos) |
                   (168U << RCC_PLLCFGR_PLLN_Pos) |
                   (0U << RCC_PLLCFGR_PLLP_Pos) |
                   RCC_PLLCFGR_PLLSRC_HSE;

    RCC->CR |= RCC_CR_PLLON;
    while (!(RCC->CR & RCC_CR_PLLRDY));

    RCC->CFGR &= ~RCC_CFGR_SW;
    RCC->CFGR |= RCC_CFGR_SW_PLL;
    while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL);
}

/**
 * @brief Khởi tạo các chân GPIO cho hệ thống
 */
void GPIO_Init_BareMetal(void) {
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* 1. PA1 (ADC1_IN1) và PA4 (DAC_OUT1): Chuyển sang Analog Mode (MODER = 11b) */
    GPIOA->MODER |= (3U << (1 * 2)) | (3U << (4 * 2));
    GPIOA->PUPDR &= ~((3U << (1 * 2)) | (3U << (4 * 2))); // Không kéo trở nội

    /* 2. PA6 (LED D1) và PA7 (LED D3): Output Push-pull (Active-Low) */
    GPIOA->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOA->MODER |=  ((1U << (6 * 2)) | (1U << (7 * 2)));
    GPIOA->OTYPER &= ~((1U << 6) | (1U << 7));

    /* Ban đầu tắt cả hai LED Onboard (Ghi mức High = 3.3V) */
    GPIOA->BSRR = (1U << 6) | (1U << 7);
}

/**
 * @brief Khởi tạo ADC1 đọc kênh 1 (PA1) chế độ Polling
 */
void ADC1_Single_BareMetal_Init(void) {
    RCC->APB2ENR |= RCC_APB2ENR_ADC1EN;

    /* Bộ chia clock ADCPRE = /4 (21 MHz) */
    ADC->CCR &= ~ADC_CCR_ADCPRE;
    ADC->CCR |=  (1U << ADC_CCR_ADCPRE_Pos);

    /* Độ phân giải 12-bit, đơn kênh Regular */
    ADC1->CR1 &= ~(ADC_CR1_RES | ADC_CR1_SCAN);

    /* Thời gian lấy mẫu CH1: 56 chu kỳ (SMP1 = 011b) */
    ADC1->SMPR2 &= ~(7U << ADC_SMPR2_SMP1_Pos);
    ADC1->SMPR2 |=  (3U << ADC_SMPR2_SMP1_Pos);

    /* Chuỗi Regular: 1 chuyển đổi, chọn kênh CH1 */
    ADC1->SQR1 &= ~ADC_SQR1_L;
    ADC1->SQR3 &= ~ADC_SQR3_SQ1;
    ADC1->SQR3 |=  (1U << ADC_SQR3_SQ1_Pos); // CH1

    /* Bật nguồn ADC1 */
    ADC1->CR2 |= ADC_CR2_ADON;
}

/**
 * @brief Đọc giá trị ADC1 tại chân PA1
 */
uint16_t ADC1_Read_PA1(void) {
    ADC1->CR2 |= ADC_CR2_SWSTART;
    while (!(ADC1->SR & ADC_SR_EOC));
    return (uint16_t)ADC1->DR;
}

/**
 * @brief Khởi tạo DAC1 trên chân PA4
 */
void DAC1_Init_BareMetal(void) {
    RCC->APB1ENR |= RCC_APB1ENR_DACEN;

    /* Bật kênh 1 DAC và bật bộ đệm ngõ ra Output Buffer */
    DAC->CR &= ~DAC_CR_BOFF1; // Bật đệm Output Buffer
    DAC->CR |=  DAC_CR_EN1;   // Kích hoạt Channel 1
}

/**
 * @brief Xuất điện áp tương tự ra chân PA4
 */
void DAC1_SetVoltage(float volt, float vref) {
    if (volt > vref) volt = vref;
    if (volt < 0.0f) volt = 0.0f;

    uint32_t val = (uint32_t)((volt / vref) * 4095.0f);
    DAC->DHR12R1 = val; // Nạp vào thanh ghi dữ liệu 12-bit căn phải
}

int main(void) {
    SystemClock_Config_168MHz();
    GPIO_Init_BareMetal();
    ADC1_Single_BareMetal_Init();
    DAC1_Init_BareMetal();

    /* Giả sử điện áp đo thực tế tại chân VR+ là 3.30V (cập nhật theo số đo VOM) */
    const float VREF_MEASURED = 3.30f;

    while (1) {
        /* 1. Đọc giá trị điện áp trên chân PA1 (Biến trở) */
        uint16_t adc_val = ADC1_Read_PA1();

        /* 2. Quy đổi ra giá trị điện áp Volt */
        float voltage = ((float)adc_val * VREF_MEASURED) / 4095.0f;

        /* 3. Cảnh báo Analog Watchdog: Vượt ngoài vùng an toàn 1.0V - 2.5V */
        // LED D3 trên PA7 (Active-Low): Mức 0V để bật, 3.3V để tắt
        if (voltage > 2.5f || voltage < 1.0f) {
            GPIOA->BSRR = (1U << (7 + 16)); // BẬT LED D3 (0V)
        } else {
            GPIOA->BSRR = (1U << 7);        // TẮT LED D3 (3.3V)
        }

        /* 4. Xuất điện áp tương ứng ra chân DAC1 (PA4) */
        DAC1_SetVoltage(voltage, VREF_MEASURED);

        /* 5. Nhấp nháy LED D1 PA6 báo nhịp tim */
        GPIOA->ODR ^= (1U << 6);

        for (volatile int i = 0; i < 100000; i++);
    }
}
```

---

## 4. THỰC HÀNH PHẦN 2: LẬP TRÌNH VỚI STM32CUBEMX VÀ HAL

### 4.1 Các bước cấu hình trên STM32CubeMX

1. **Cấu hình xung nhịp Clock hệ thống:**
   - Thạch anh ngoài HSE $8\text{ MHz}$, PLL nạp $M=4, N=168, P=2 \rightarrow \text{SYSCLK} = 168\text{ MHz}$, $\text{APB1} = 42\text{ MHz}$, $\text{APB2} = 84\text{ MHz}$.
2. **Cấu hình ADC1 (Scan Mode + DMA Circular):**
   - Tích chọn `IN1` (PA1) và `IN2` (PA2).
   - `Clock Prescaler`: `PCLK2 divided by 4` ($21\text{ MHz}$).
   - `Resolution`: `12 bits`.
   - `Scan Conversion Mode`: `Enabled`.
   - `Continuous Conversion Mode`: `Enabled`.
   - `DMA Continuous Requests`: `Enabled`.
   - `Number of Conversion`: `2`.
   - `Rank 1`: Channel 1 (PA1), Sampling Time `56 Cycles`.
   - `Rank 2`: Channel 2 (PA2), Sampling Time `56 Cycles`.
   - **Analog Watchdog 1:**
     - `Enable Analog WatchDog`: `Enabled`
     - `Watchdog Mode`: `Single regular channel` $\rightarrow$ `Channel 1`
     - `High Threshold`: `3102` ($2.5\text{ V} \approx \frac{2.5}{3.3} \times 4095$)
     - `Low Threshold`: `1241` ($1.0\text{ V} \approx \frac{1.0}{3.3} \times 4095$)
     - `Interrupt`: `Enabled` (Tích chọn ngắt trong NVIC)
   - Tab **DMA Settings**:
     - Thêm `ADC1`: Tự động gán **DMA2 Stream 0 (Channel 0)**.
     - `Direction`: *Peripheral to Memory*, `Mode`: **Circular**, `Data Width`: *Half Word*.
3. **Cấu hình DAC (Sóng Sin DMA):**
   - Tích chọn `OUT1 Configuration`: `Connected to external pin only` (PA4).
   - `Trigger`: `Timer 2 Trigger Out event`.
   - `Output Buffer`: `Enable`.
   - Tab **DMA Settings**:
     - Thêm `DAC1`: Tự động gán **DMA1 Stream 5 (Channel 7)**.
     - `Direction`: *Memory to Peripheral*, `Mode`: **Circular**, `Data Width`: *Half Word*.
4. **Cấu hình TIM2 (Kích hoạt DAC TRGO $32\text{ kHz}$):**
   - `Prescaler`: `0`.
   - `Counter Period`: `2624` ($84\text{ MHz} / 2625 = 32\text{ kHz}$).
   - `Trigger Output (TRGO)`: **Update Event**.
5. **Cấu hình GPIO LED trên kit:**
   - `PA6 (LED D1)`, `PA7 (LED D3)`: `GPIO_Output` (Mặc định mức High — Tắt).

### 4.2 Mã nguồn hoàn chỉnh trong Keil C (Thư viện chuẩn HAL)

Trong file `main.c`:

```c
/* USER CODE BEGIN Includes */
#include "main.h"
#include <stdio.h>
/* USER CODE END Includes */

/* USER CODE BEGIN PV */
#define SINE_POINTS 32

/* Bảng 32 giá trị sóng hình Sin */
const uint16_t Sine12bit[SINE_POINTS] = {
    2048, 2447, 2831, 3185, 3495, 3750, 3939, 4056,
    4095, 4056, 3939, 3750, 3495, 3185, 2831, 2447,
    2048, 1648, 1264,  910,  600,  345,  156,   39,
       0,   39,  156,  345,  600,  910, 1264, 1648
};

/* Mảng lưu trữ kết quả ADC 2 kênh nhận từ DMA2 Stream 0 */
volatile uint16_t adc_dma_buffer[2];
volatile float pot_voltage = 0.0f;
volatile float ldr_voltage = 0.0f;

/* Điện áp tham chiếu thực tế đo tại chân VR+ bằng VOM */
float g_vref_measured = 3.30f;
/* USER CODE END PV */

/* USER CODE BEGIN 0 */
/**
 * @brief Callback cảnh báo ngưỡng điện áp Analog Watchdog
 */
void HAL_ADC_LevelOutOfWindowCallback(ADC_HandleTypeDef* hadc) {
    if (hadc->Instance == ADC1) {
        /* Điện áp biến trở PA1 vượt ra ngoài ngưỡng an toàn 1.0V - 2.5V */
        /* BẬT LED D3 trên PA7 (Active-Low: Kéo xuống 0V) */
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET);
    }
}
/* USER CODE END 0 */

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_DMA_Init();
    MX_ADC1_Init();
    MX_DAC_Init();
    MX_TIM2_Init();

    /* USER CODE BEGIN 2 */
    /* Mặc định tắt hai LED trên kit (Active-Low: Mức High 3.3V) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET);

    /* 1. Khởi động Timer 2 phát xung nhịp TRGO 32 kHz */
    HAL_TIM_Base_Start(&htim2);

    /* 2. Khởi động DAC1 phát sóng Sin liên tục bằng DMA1 Stream 5 */
    HAL_DAC_Start_DMA(&hdac, DAC_CHANNEL_1, (uint32_t*)Sine12bit, SINE_POINTS, DAC_ALIGN_12B_R);

    /* 3. Khởi động ADC1 quét 2 kênh bằng DMA2 Stream 0 chế độ Circular */
    HAL_ADC_Start_DMA(&hadc1, (uint32_t*)adc_dma_buffer, 2);
    /* USER CODE END 2 */

    while (1) {
        /* USER CODE BEGIN 3 */
        /* Tính toán điện áp 2 kênh từ bộ đệm DMA theo VREF thực tế */
        pot_voltage = ((float)adc_dma_buffer[0] * g_vref_measured) / 4095.0f;
        ldr_voltage = ((float)adc_dma_buffer[1] * g_vref_measured) / 4095.0f;

        /* Tắt LED D3 cảnh báo nếu điện áp biến trở quay về vùng an toàn 1.0V - 2.5V */
        if (pot_voltage >= 1.0f && pot_voltage <= 2.5f) {
            HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET); // TẮT LED D3 (3.3V)
        }

        /* Nhấp nháy LED D1 PA6 báo nhịp tim hệ thống */
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
        HAL_Delay(200);
        /* USER CODE END 3 */
    }
}
```

---

## 5. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 5.1 Đo kiểm đối chiếu điện áp ADC với đồng hồ VOM

Đo điện áp chân **VR+** bằng VOM, ghi lại giá trị vào dòng đầu tiên, sau đó xoay biến trở tại các mốc và ghi nhận kết quả:

> [!NOTE] **Nếu không có biến trở, sử dụng các mốc thay thế:**
> PA1 nối GND ($0\text{ V}$), PA1 ở điểm giữa cầu phân áp (khoảng $1.65\text{ V}$) và PA1 nối 3V3 (khoảng $3.3\text{ V}$). Cột "Mốc xoay biến trở PA1" tương ứng ba mốc này. Đo từng mốc bằng VOM rồi so sánh với giá trị tính từ `adc_dma_buffer[0]`.

- **Điện áp chân VR+ đo bằng VOM:** $V_{\text{REF+}} = \dots\dots\dots\dots\text{ V}$

| Mốc xoay biến trở PA1 | Điện áp đo bằng VOM ($V_ {\text{VOM}}$) | Giá trị RAW (`adc_dma_buffer[0]`) | Điện áp tính toán ($V_ {\text{calc}}$) | Trạng thái LED D3 (AWD) | Sai số ($\lvert V_ {\text{calc}} - V_ {\text{VOM}} \rvert$) |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **Cực tiểu (0%)** | $0.000\text{ V}$ | $0$ | $0.000\text{ V}$ | **SÁNG (< 1.0V)** | $< 2\text{ mV}$ |
| **Góc 25%** | $\approx 0.82\text{ V}$ | $\approx 1018$ | `............` | **SÁNG (< 1.0V)** | $< 5\text{ mV}$ |
| **Chính giữa (50%)** | $\approx 1.65\text{ V}$ | $\approx 2048$ | `............` | **TẮT (An toàn)** | $< 5\text{ mV}$ |
| **Góc 75%** | $\approx 2.47\text{ V}$ | $\approx 3065$ | `............` | **TẮT (An toàn)** | $< 5\text{ mV}$ |
| **Cực đại (100%)** | $\approx V_ {\text{REF+}}$ | $4095$ | $V_ {\text{REF+}}$ | **SÁNG (> 2.5V)** | $< 2\text{ mV}$ |

### 5.2 Kiểm tra dạng sóng ngõ ra DAC trên máy hiện sóng Oscilloscope

1. Kẹp que đo CH1 của máy hiện sóng vào chân **PA4** (`DAC_OUT1`), đầu kẹp mass nối vào chân **GND** của kit.
2. Bấm phím `AutoSet` trên máy hiện sóng và kiểm tra các thông số kỹ thuật mong đợi:
   - **Biên dạng sóng:** Hình Sin chuẩn liên tục, mượt mà (32 bậc thang được làm phẳng bởi bộ đệm Output Buffer).
   - **Tần số sóng đo được:** $f = 1.000\text{ kHz} \pm 1\text{ Hz}$.
   - **Biên độ đỉnh - đỉnh:** $V_{\text{pp}} \approx V_{\text{REF+}}$ ($0\text{ V}$ đến $3.3\text{ V}$).

```text
               DẠNG SÓNG NGÕ RA DAC1 (PA4) TRÊN OSCILLOSCOPE
   VREF+ ──        .---.                   .---.
                  /     \                 /     \
   Vmid  ──------/-------\---------------/-------\---------------
                /         \             /         \
    0V   ──    '           '---'       '           '---'
               ◄──────── T = 1.0 ms (f = 1 kHz) ────────►
               ◄─ T_step = 31.25 us (Kích hoạt TRGO 32 kHz) ─►
```

---

## 6. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Giá trị ADC nhảy loạn xạ không ổn định** | • Chân PA1/PA2 bị hở mạch (Floating) không nối biến trở.<br>• Thời gian lấy mẫu quá ngắn đối với biến trở $10\text{ k}\Omega$.<br>• Nhiễu nguồn 5V từ cổng USB máy tính. | • Kiểm tra lại dây cắm biến trở vào chân PA1.<br>• Tăng thời gian lấy mẫu lên $56$ hoặc $144\text{ chu kỳ}$ (`SMPR`).<br>• Mắc thêm tụ gốm $100\text{ nF}$ từ chân PA1 xuống GND để lọc nhiễu tần số cao. |
| **2. Bộ đệm DMA không tự cập nhật giá trị mới** | • Quên bật bit `DMA Continuous Requests` trong cấu hình ADC1.<br>• Cấu hình sai Stream/Channel DMA (ADC1 phải dùng DMA2 Stream 0 Channel 0).<br>• Chưa gọi lệnh `HAL_ADC_Start_DMA()`. | • Kiểm tra lại cấu hình CubeMX: Chế độ DMA phải là **Circular**.<br>• Xác nhận hàm `HAL_ADC_Start_DMA(&hadc1, (uint32_t*)adc_dma_buffer, 2)` đã được gọi trong hàm `main()`. |
| **3. Ngõ ra DAC (PA4) không có sóng hoặc bị sụt áp** | • Tải ngoài quá nặng khiến ngõ ra bị sụt áp do chưa bật Output Buffer.<br>• Timer 2 chưa kích hoạt xung TRGO hoặc cấu hình sai Trigger của DAC. | • Bật bit `BOFF1 = 0` (Enable Output Buffer) để tăng khả năng lái tải.<br>• Kiểm tra `HAL_TIM_Base_Start(&htim2)` đã chạy và `TIM2_CR2` có cờ `MMS = Update`. |
| **4. Cảnh báo Analog Watchdog không hoạt động** | • Tính sai ngưỡng số nguyên nạp vào `HTR`/`LTR` (phải quy đổi từ Volt sang mã 12-bit $0 - 4095$).<br>• Quên bật ngắt AWD trong thanh ghi NVIC. | • Kiểm tra công thức nạp ngưỡng: $HTR = \frac{2.5}{3.3} \times 4095 \approx 3102$, $LTR = \frac{1.0}{3.3} \times 4095 \approx 1241$.<br>• Xác nhận đã bật `ADC_IRQn` trong NVIC. |

---

## 7. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Giải thích tại sao khi quét đa kênh ADC nhóm Regular, nếu không sử dụng DMA thì chỉ thu được giá trị của kênh cuối cùng trong chuỗi quét?
   - *Gợi ý trả lời:* Nhóm Regular của ADC STM32 chỉ có duy nhất một thanh ghi dữ liệu chung `ADC_DR` dung lượng 16-bit. Khi kích hoạt chế độ Scan Mode quét nhiều kênh (ví dụ CH1 rồi đến CH2), kết quả của CH2 sẽ tự động ghi đè lên kết quả của CH1 vừa chuyển đổi xong. Nếu không có DMA tự động đọc và cất dữ liệu của CH1 vào RAM ngay lập tức, CPU sau đó chỉ đọc được giá trị còn lại của kênh cuối cùng.
2. **Câu 2:** Tại sao tần số xung nhịp ADC ($f_{\text{ADC}}$) trên STM32F4 không được vượt quá $30\text{ MHz}$? Nếu cấu hình bộ chia Prescaler là $/2$ khi APB2 đang chạy ở $84\text{ MHz}$ thì hậu quả kỹ thuật là gì?
   - *Gợi ý trả lời:* Theo thông số nhà sản xuất trong datasheet STM32F407, khối SAR ADC yêu cầu $f_{\text{ADC}} \le 30\text{ MHz}$ để các mạch so sánh và tụ nội kịp ổn định điện tích trong từng bước lượng tử hóa 12-bit. Nếu chia $/2$, tần số đạt $42\text{ MHz}$ vượt ngưỡng thiết kế, dẫn đến lỗi sai số lượng tử hóa nghiêm trọng, xuất hiện mã lỗi thiếu (missing codes) hoặc làm nóng hỏng khối analog.
3. **Câu 3:** Trình bày vai trò của mạch đệm ngõ ra (Output Buffer) trong khối DAC. Khi nào cần bật và khi nào có thể tắt mạch đệm này?
   - *Gợi ý trả lời:* Mạch đệm ngõ ra là bộ khuếch đại thuật toán (Op-Amp) tích hợp sẵn bên trong vi điều khiển, giúp hạ nội trở ngõ ra của DAC từ hàng chục $k\Omega$ xuống gần $0\ \Omega$, cho phép lái trực tiếp tải điện trở hoặc cáp đo mà không bị sụt áp. Cần bật Output Buffer khi kết nối DAC với tải ngoài (máy hiện sóng, loa, mạch lọc); chỉ tắt mạch đệm khi cần ngõ ra có dải điện áp kịch sát đất (True rail-to-rail $0\text{ V}$) và tải ngõ ra có trở kháng cực lớn.
4. **Câu 4:** Tại sao trên kit STM32F407VET6 nên chọn chân PA1 và PA2 làm ngõ vào Analog thay vì chân PA0?
   - *Gợi ý trả lời:* Chân PA0 trên kit F4VE được nối phần cứng với nút nhấn Onboard WK_UP và điện trở kéo xuống $10\text{ k}\Omega$. Mạch nút nhấn này tạo thành một tải song song làm méo và sụt áp tín hiệu tương tự ngõ vào. Chân PA1 và PA2 nối thẳng ra hàng rào header mở rộng không gắn linh kiện tải nào, đảm bảo tín hiệu analog hoàn toàn sạch sẽ và độ chính xác chuyển đổi tối đa.

---

## 8. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Bộ lọc số trung bình cộng Moving Average cho ADC):**
   - Viết hàm lọc trung bình trượt 16 mẫu cho kênh biến trở PA1.
   - So sánh độ ổn định của giá trị điện áp hiển thị trước và sau khi lọc khi biến trở đứng yên.
2. **Thử thách 2 (Điều chế biên độ sóng Sin bằng biến trở):**
   - Sử dụng giá trị điện áp đọc được từ kênh biến trở PA1 ($0 - 3.3\text{ V}$) làm hệ số tỷ lệ điều chế biên độ đỉnh - đỉnh của sóng Sin phát ra tại chân PA4 ($V_{\text{pp}} = V_{\text{PA1}}$).
   - Quan sát sự thay đổi biên độ sóng Sin thời gian thực trên máy hiện sóng khi xoay biến trở.

---

## 9. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Cấu hình ADC Scan & DMA** | Thiết lập đúng $f_ {\text{ADC}} = 21\text{ MHz}$, quét 2 kênh PA1/PA2, cấu hình DMA2 Stream 0 Circular buffer hoạt động mượt mà | Đọc được ADC nhưng chưa kích hoạt được DMA hoặc cấu hình sai bộ chia Prescaler | ADC không chạy, mảng dữ liệu trong RAM bằng 0 |
| **Giám sát Analog Watchdog** | Thiết lập đúng ngưỡng $1.0\text{ V} - 2.5\text{ V}$, ngắt AWD kích hoạt bật LED D3 Onboard khi vượt ngưỡng | AWD hoạt động nhưng tính sai ngưỡng Volt sang mã 12-bit | Không cấu hình được Analog Watchdog |
| **Phát sóng Sin DAC qua DMA** | Tính đúng Timer TRGO $32\text{ kHz}$, phát sóng Sin $1\text{ kHz}$ mượt mà biên độ $3.3\text{ V}$ trên chân PA4 | Phát được sóng ra DAC nhưng tần số bị lệch hoặc dạng sóng bị méo bậc thang | DAC không xuất điện áp, máy hiện sóng không có tín hiệu |
| **Đo kiểm & Khớp kit F4VE** | Đo đối chiếu đúng với VOM dựa trên $V_ {\text{REF+}}$ thực tế tại chân VR+, điều khiển đúng cực tính Active-Low của LED D1/LED D3 | Bỏ qua bước đo VR+ hoặc điều khiển ngược pha LED Onboard | Không thực hiện đo kiểm thực nghiệm |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 11 - Bộ chuyển đổi tương tự - số ADC và DAC|📖 Lý thuyết Chương 11]] | [[Lab 10A - DMA chep bo nho va Timer kich hoat DMA|← Lab 10A (DMA chép bộ nhớ & Timer DMA)]] | [[Lab 12A - Giao tiep UART truyen nhan du lieu va Bo dem Ring Buffer|Bài tiếp: Lab 12A (UART & Ring Buffer) →]]

---

**Thẻ liên kết chủ đề:** `#stm32f4` `#lab` `#lab_11a` `#adc` `#dac` `#dma` `#analog_watchdog` `#sinewave` `#bare_metal` `#hal` `#stm32f407vet6` `#f4ve` `#oscilloscope`
