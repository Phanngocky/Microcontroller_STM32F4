> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 9: Input Capture và Đo lường Tín hiệu](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 11: Truyền thông nối tiếp UART và USART →](Chuong_11_Truyen_Thong_Noi_Tiep_UART_Va_USART.md)

---

# Chương 10: Bộ chuyển đổi tương tự - số (ADC) và DAC


> [!NOTE]
> > **Tóm tắt nội dung chương:**
> - Quá trình số hóa tín hiệu tương tự gồm ba bước: lấy mẫu (Sampling), lượng tử hóa (Quantization) và mã hóa (Encoding).
> - Khối SAR ADC 12-bit trên STM32F407: ba bộ ADC độc lập (`ADC1`, `ADC2`, `ADC3`), 16 kênh ngoài và 3 kênh nội, mạch Sample & Hold và lõi xấp xỉ liên tiếp (SAR).
> - Hai nhóm kênh đo: nhóm Regular và nhóm Injected; cách tránh mất dữ liệu do chỉ có một thanh ghi `ADC_DR`.
> - Xung nhịp ADC: $0.6\text{ MHz} \le f_{\text{ADC}} \le 30\text{ MHz}$ (tối đa $21\text{ MHz}$ khi $PCLK2 = 84\text{ MHz}$), thanh ghi `ADC_CCR`, bộ chia `ADCPRE`, thời gian lấy mẫu `SMPR` và thời gian chuyển đổi $T_{\text{conv}}$.
> - Bốn chế độ vận hành: đơn kênh một lần, đơn kênh liên tục, quét đa kênh một lần, quét đa kênh liên tục kết hợp DMA (Circular Buffer).
> - Kích hoạt ADC bằng tín hiệu Timer để lấy mẫu đều; khối giám sát ngưỡng Analog Watchdog (AWD).
> - Các kênh đo nội bộ: cảm biến nhiệt độ chip, điện áp tham chiếu nội $V_{\text{REFINT}} \approx 1.21 \text{ V}$ và điện áp pin nuôi $V_{\text{BAT}}/2$.
> - DAC 12-bit: hai kênh `DAC_OUT1` (PA4) và `DAC_OUT2` (PA5), mạch đệm ngõ ra Output Buffer, phát sóng sin bằng Timer Trigger và DMA.
> - Lập trình bằng thanh ghi CMSIS và bằng HAL: bảng hàm API, cấu trúc cấu hình, macro (quy đổi Volt và mã số, cờ, ngắt) và các lỗi thường gặp.
> - Bốn bài ứng dụng trên kit F4VE: Analog Watchdog, nhiệt độ nội chip, cảm biến LM35, phát sóng sin 1 kHz; kèm cách kiểm tra bằng DAC nối ngược vào ADC (loopback) khi chưa có cảm biến ngoài.

> [!NOTE] Mục tiêu học tập
> Sau khi học xong chương này, người học có thể:
> 1. Giải thích ADC biến điện áp thành số qua ba bước: lấy mẫu, lượng tử hóa, mã hóa.
> 2. Đổi qua lại giữa giá trị ADC và điện áp: $V = \text{ADC} \times 3.3 / 4095$.
> 3. Chọn tần số ADC và thời gian lấy mẫu phù hợp, tính được thời gian một lần đo.
> 4. Dùng các hàm API và macro HAL cho ADC và DAC; nhận biết các lỗi thường gặp.
> 5. Dùng được bốn chế độ chạy: một kênh một lần, một kênh liên tục, quét nhiều kênh, quét nhiều kênh liên tục bằng DMA.
> 6. Đọc nhiệt độ trong chip, đo nguồn pin và dùng Analog Watchdog để báo khi điện áp ra khỏi ngưỡng an toàn.
> 7. Dùng DAC xuất điện áp và phát sóng sin.

> [!NOTE] **Kiến thức cần có và lộ trình tiếp cận 6 bước (tích hợp DMA)**
> - **Kiến thức nền tảng:** Cây xung nhịp `HSE 8 MHz → APB2 84 MHz` (Chương 2); cấu hình chân GPIO ở chế độ Analog (Chương 4); kiến trúc ngắt NVIC (Chương 6); Timer và tín hiệu kích hoạt `TRGO` (Chương 7).
> - **Trình tự học ngoại vi tích hợp DMA:** Thay vì học DMA tách rời, chương này triển khai ADC/DAC theo 6 bước liên hoàn: *(1) Nguyên lý hoạt động → (2) Thanh ghi & thông số → (3) Thăm dò Polling → (4) Ngắt EOC → (5) Tích hợp DMA khi quét đa kênh liên tục và phát sóng DAC → (6) So sánh ưu, nhược điểm từng phương pháp*. Khi cần tra cứu chuyên sâu về ma trận Stream/Channel, FIFO hay truyền bộ nhớ–bộ nhớ (M2M), xem [Phụ lục D: Tham chiếu kiến trúc DMA](Phu_Luc_D_Tham_Chieu_Kien_Truc_Bo_Dieu_Khien_DMA_STM32F4.md).

---

## 10.1 Tổng quan về tín hiệu tương tự và tín hiệu số

Trong thế giới vật lý, các đại lượng tự nhiên như nhiệt độ, cường độ ánh sáng, áp suất hay điện áp pin đều biến thiên liên tục theo thời gian (tín hiệu tương tự - Analog). Trong khi đó, bộ vi điều khiển chỉ có thể xử lý các giá trị nhị phân rời rạc (tín hiệu số - Digital). Do đó, hệ thống nhúng cần các ngoại vi cầu nối chuyển đổi: khối ADC chuyển đổi mức điện áp tương tự thành dữ liệu số, và khối DAC thực hiện chuyển đổi ngược lại từ dữ liệu số thành mức điện áp tương tự tương ứng. Chương này trình bày chi tiết nguyên lý, cấu trúc phần cứng và kỹ thuật lập trình cho hai khối ADC và DAC trên vi điều khiển STM32F407.

```
 TÍN HIỆU TƯƠNG TỰ (ANALOG)                    TÍN HIỆU SỐ (DIGITAL)
        Điện áp (V)                                  Dữ liệu nhị phân
          ▲                                             ▲
      3.3 ┼    .---.                                12-bit  ┼ 111111111111 (4095)
          │   /     \     /                         (3.3V)  │    ┌─┐
          │  /       \   /                                  │  ┌─┘ └─┐   ┌─
          │ /         '-'                                   │ ┌┘     └─┐┌┘
      0.0 ┴─┴─────────────► Thời gian               0 (0V)  ┴─┴────────┴─┴────► Thời gian
         (Liên tục vô hạn)                                 (Rời rạc hóa 4096 mức)
```

Để kết nối hai thế giới này, vi điều khiển STM32F407 được trang bị hai khối ngoại vi chuyển đổi chuyên dụng:
- **Bộ chuyển đổi Tương tự - Số (Analog-to-Digital Converter - ADC):** Cảm nhận điện áp từ thế giới bên ngoài và dịch sang mã số nhị phân để vi điều khiển xử lý.
- **Bộ chuyển đổi Số - Tương tự (Digital-to-Analog Converter - DAC):** Nhận mã số từ vi điều khiển và tái tạo ngược lại thành mức điện áp tương tự liên tục để điều khiển tải ngoại vi (loa âm thanh, nguồn điện áp lập trình, biến tần).

### 10.1.1 Chu trình 3 bước số hóa tín hiệu của khối ADC

ADC làm việc theo ba bước: lấy mẫu, lượng tử hóa và mã hóa:

```
 Tín hiệu ngõ vào               LẤY MẪU                 LƯỢNG TỬ HÓA               MÃ HÓA
 V_IN (0 - 3.3V)            (SAMPLING)              (QUANTIZATION)             (ENCODING)
       ───►       ┌────────────────────────┐  ┌────────────────────────┐  ┌────────────────┐ ──► Dữ liệu số
                  │ Đóng công tắc nạp mẫu  │  │ So sánh với các bậc    │  │ Gán mã nhị phân│      12-bit
                  │ vào tụ điện giữ mẫu    │──► thang điện áp chuẩn    │──► (0 - 4095) vào │    vào ADC_DR
                  │ (Sample & Hold)        │  │ của mạch SAR           │  │ thanh ghi đệm  │
                  └────────────────────────┘  └────────────────────────┘  └────────────────┘
```

1. **Lấy mẫu (Sampling):** Mạch công tắc tương tự đóng lại trong một khoảng thời gian xác định ($T_{\text{sample}}$) để nạp dòng điện vào tụ điện giữ mẫu nội bộ ($C_{\text{ADC}}$). Khi công tắc ngắt, mức điện áp tại thời điểm đó được giữ ổn định trên tụ (chốt tĩnh).
2. **Lượng tử hóa (Quantization):** Mức điện áp tĩnh trên tụ được đưa vào mạch so sánh để làm tròn vào bậc thang điện áp rời rạc gần nhất do thang đo của chip quy định.
3. **Mã hóa (Encoding):** Giá trị bậc thang lượng tử hóa được mạch logic chuyển đổi thành từ mã nhị phân $N$-bit và ghi vào thanh ghi dữ liệu đầu ra.

### 10.1.2 Các thông số đặc trưng của bộ ADC

#### 10.1.2.1 Độ phân giải (Resolution - $N$ bit)
Độ phân giải quy định số lượng bậc thang rời rạc mà bộ ADC có thể chia nhỏ trong toàn bộ dải đo từ $V_{\text{REF-}}$ đến $V_{\text{REF+}}$. Số mức lượng tử hóa của bộ ADC $N$-bit:

$$\mathrm{Levels} = 2^N$$
Khối ADC của STM32F407 hỗ trợ độ phân giải tối đa 12-bit ($2^{12} = 4096$ mức, từ $0$ đến $4095$). Ngoài ra, phần cứng cho phép cấu hình hạ độ phân giải xuống 10-bit ($1024$ mức), 8-bit ($256$ mức) hoặc 6-bit ($64$ mức) để rút ngắn thời gian chuyển đổi khi cần tốc độ cao.

#### 10.1.2.2 Bước nhảy lượng tử nhỏ nhất (1 LSB - Least Significant Bit)
Giá trị điện áp nhỏ nhất tạo ra sự thay đổi $1$ đơn vị trong thanh ghi dữ liệu số:
$$1\text{ LSB} = \frac{V_{\text{REF+}} - V_{\text{REF-}}}{2^N}$$
Với hệ thống STM32F407 chuẩn có $V_{\text{REF+}} = 3.3\text{ V}$ và $V_{\text{REF-}} = 0\text{ V}$ ở độ phân giải 12-bit:
$$1\text{ LSB} = \frac{3.3\text{ V}}{4096} \approx 0.00080566\text{ V} \approx 0.8057\text{ mV}$$

> **Ghi chú (Ý nghĩa vật lý):** Cứ mỗi khi điện áp của cảm biến ngoài thay đổi một lượng khoảng $0.806\text{ mV}$, giá trị số trong thanh ghi `ADC_DR` sẽ tăng hoặc giảm đúng $1$ đơn vị.

#### 10.1.2.3 Công thức toán học chuyển đổi hai chiều

- **Quy đổi từ điện áp thực tế $V_{\text{IN}}$ sang giá trị số nhị phân $\mathrm{ADC\_RAW}$:**

$$\mathrm{ADC\_RAW} = \text{round}\left( \frac{V_{\text{IN}}}{V_{\text{REF+}}} \times (2^N - 1) \right) = \text{round}\left( \frac{V_{\text{IN}}}{3.3\text{ V}} \times 4095 \right)$$

- **Quy đổi từ giá trị số $\mathrm{ADC\_RAW}$ trong thanh ghi ra điện áp thực tế $V_{\text{IN}}$:**

$$V_{\text{IN}} = \frac{\mathrm{ADC\_RAW}}{4095.0} \times V_{\text{REF+}} = \frac{\mathrm{ADC\_RAW} \times 3.3\text{ V}}{4095.0}$$

> [!NOTE]
> **Quy ước tính trong giáo trình:** Bước lượng tử là $1\text{ LSB} = V_{\text{REF+}} / 2^N$, còn công thức quy đổi dùng hệ số $4095$ ($2^{12} - 1$) vì mã lớn nhất là $4095$. Hai cách chênh nhau không quá $1\text{ LSB}$ nên các ví dụ trong chương dùng $4095$ như mã nguồn HAL thông dụng.

---

## 10.2 Cấu tạo của ADC SAR trên STM32F407

Trên vi điều khiển STM32F407VET6, nhà sản xuất STMicroelectronics tích hợp tới 3 bộ chuyển đổi ADC độc lập (`ADC1`, `ADC2`, `ADC3`) hoạt động với kiến trúc xấp xỉ liên tiếp (**Successive Approximation Register - SAR ADC**).

```
                      SƠ ĐỒ KHỐI PHẦN CỨNG ADC TRÊN STM32F407
 ┌────────────────────────────────────────────────────────────────────────┐
 │ Chân I/O ngoài:                                                        │
 │ PA0..PA7  ──► CH0..CH7   ──┐                                           │
 │ PB0..PB1  ──► CH8..CH9   ──┼──►┌──────────────────┐                    │
 │ PC0..PC5  ──► CH10..CH15 ──┘   │ Channel          │                    │
 │ Kênh nội vi:                   │ Multiplexer      │                    │
 │ TempSensor──► CH16 (ADC1) ──┐  │ (Bộ dồn kênh ma  │                    │
 │ V_REFINT  ──► CH17 (ADC1) ──┼─►│  trận 19 kênh)   │                    │
 │ V_BAT     ──► CH18 (ADC1) ──┘  └────────┬─────────┘                    │
 └─────────────────────────────────────────┼──────────────────────────────┘
                                           │ Tín hiệu tương tự chọn lọc
                                           ▼
                               ┌─────────────────────────┐
                               │ Sample & Hold Circuit   │
                               │ (R_AIN + R_ADC, C_ADC)  │
                               └───────────┬─────────────┘
                                           │ Điện áp giữ trên tụ
                                           ▼
 ┌────────────────────────────────────────────────────────────────────────┐
 │                     LÕI XẤP XỈ LIÊN TIẾP (SAR CORE)                    │
 │                                                                        │
 │   Điện áp tụ ──►┌──────────┐                                           │
 │                 │ So sánh  │◄── DAC nội suy 12-bit                     │
 │                 │ Comparator│         ▲                                │
 │                 └────┬─────┘         │                                │
 │                      ▼               │                                │
 │                 ┌─────────────────────────┐                            │
 │                 │ SAR Logic (Dò nhị phân) │                            │
 │                 └────────────┬────────────┘                            │
 └──────────────────────────────┼─────────────────────────────────────────┘
                                │ Kết quả số 12-bit
                                ▼
 ┌────────────────────────────────────────────────────────────────────────┐
 │                    HỆ THỐNG THANH GHI CHỨA DỮ LIỆU                     │
 │   • REGULAR GROUP (16 kênh):  Ghi chung vào thanh ghi ADC_DR (16-bit)  │
 │   • INJECTED GROUP (4 kênh):  Ghi riêng vào ADC_JDR1 .. ADC_JDR4       │
 └────────────────────────────────────────────────────────────────────────┘
```

![Hình 10.1: Sơ đồ khối tổng quát bộ chuyển đổi ADC đơn trên STM32F4 (Trích từ RM0090 Figure 44)](assets/ch11/fig_44_single_adc_block_diagram.png)

#### Nguyên lý hoạt động và chức năng các khối bên trong bộ chuyển đổi ADC:
Dựa trên sơ đồ khối trong RM0090 (Hình 10.1), bộ ADC đơn trên STM32F4 gồm 6 khối chức năng:
1. **Khối chuyển mạch và ghép kênh tương tự (Analog Multiplexer):** Quản lý việc định tuyến 19 kênh tín hiệu tương tự (16 kênh ngoài CH0–CH15 từ chân GPIO và 3 kênh nội vi: Cảm biến nhiệt độ CH16, Điện áp tham chiếu nội $V_{\text{REFINT}}$ CH17, Điện áp pin $V_{\text{BAT}}$ CH18). Mạch công tắc bán dẫn lựa chọn chính xác kênh cần đo kết nối tới khối Sample & Hold theo thứ tự lập trình sẵn.
2. **Khối lấy mẫu và giữ mẫu (Sample & Hold Unit):** Gồm điện trở dẫn nội $R_{\text{ADC}}$, điện trở nguồn ngoài $R_{\text{AIN}}$ và tụ điện giữ mẫu $C_{\text{ADC}}$ (điện dung khoảng $4\text{ pF}$). Trong giai đoạn lấy mẫu ($T_{\text{sample}}$ từ 3 đến 480 chu kỳ $f_{\text{ADC}}$), công tắc đóng để nạp đầy điện áp vào tụ. Khi chuyển sang giai đoạn chuyển đổi, công tắc ngắt ra để cô lập và giữ điện áp không đổi trên tụ điện.
3. **Khối lõi xấp xỉ liên tiếp (12-bit SAR Core):** Thành phần trung tâm gồm: một bộ so sánh điện áp tương tự (Analog Comparator), thanh ghi logic xấp xỉ liên tiếp (SAR Logic) và bộ DAC nội suy 12-bit. Quá trình chuyển đổi thực thi theo thuật toán tìm kiếm nhị phân lần lượt 12 bit từ MSB (Bit 11) đến LSB (Bit 0) trong đúng 12 chu kỳ xung nhịp $f_{\text{ADC}}$.
4. **Khối điều khiển kích hoạt chuyển đổi (Trigger Controller):** Cho phép khởi động chuyển đổi bằng phần mềm (ghi bit `SWSTART = 1` hoặc `JSWSTART = 1`) hoặc kích hoạt tự động bằng phần cứng thông qua sự kiện của các Timer (Capture/Compare hoặc TRGO của TIM1, TIM2, TIM3, TIM4, TIM5, TIM8) và sườn ngắt ngoài EXTI11 (Regular), EXTI15 (Injected).
5. **Khối thanh ghi dữ liệu và quản lý nhóm kênh (Sequencer & Data Registers):**
   - *Nhóm Regular:* Tối đa 16 kênh đo tuần tự theo cấu hình trong `ADC_SQR1..3`. Mọi kênh của nhóm Regular lưu chung vào một thanh ghi dữ liệu `ADC_DR` (16-bit), vì vậy khi quét nhiều kênh nên dùng DMA để chuyển dữ liệu sang RAM sau mỗi kênh.
   - *Nhóm Injected:* Tối đa 4 kênh theo cấu hình trong `ADC_JSQR`. Mỗi kênh có thanh ghi dữ liệu riêng (`ADC_JDR1` đến `ADC_JDR4`) và có thể ngắt chuỗi Regular để đo ngay các tín hiệu sự cố.
6. **Khối giám sát ngưỡng điện áp tương tự (Analog Watchdog - AWD):** Mạch so sánh phần cứng đối chiếu giá trị đo với ngưỡng trên `ADC_HTR` và ngưỡng dưới `ADC_LTR`. Nếu điện áp ra ngoài dải an toàn, phần cứng đặt cờ `AWD` và gửi ngắt tới NVIC.

### 10.2.1 Nguyên lý dò nhị phân của Lõi SAR ADC (Successive Approximation)

Lõi SAR ADC hoạt động tương tự như thuật toán Tìm kiếm nhị phân (Binary Search). Trong quá trình chuyển đổi, một bộ DAC nội bộ 12-bit lần lượt thử từng bit từ bit có trọng số lớn nhất (MSB - Bit 11) xuống bit có trọng số nhỏ nhất (LSB - Bit 0):

```
       QUÁ TRÌNH DÒ NHỊ PHÂN CỦA MẠCH SAR ADC 12-BIT (V_REF = 3.3V)
 Bước 1: Thử bit 11 = 1 (V_DAC = 1.65V). Nếu V_IN > 1.65V -> Giữ bit 11 = 1.
                                         Nếu V_IN < 1.65V -> Đặt lại bit 11 = 0.
 Bước 2: Thử bit 10 = 1 (Cộng thêm 0.825V). Tiếp tục so sánh...
 ...
 Bước 12: Thử bit 0 = 1 (Mức 1 LSB cuối cùng). Kết thúc phép đo sau đúng 12 chu kỳ!
```

- **Ưu điểm của SAR ADC:** Thời gian chuyển đổi cố định và tỷ lệ với số bit: độ phân giải $N$ bit cần đúng $N$ chu kỳ xung nhịp để dò xong kết quả.
- **Tiêu thụ điện thấp:** Kiến trúc Flash ADC cần $2^N - 1 = 4095$ bộ so sánh chạy song song, còn SAR ADC chỉ cần một bộ so sánh nên tiết kiệm diện tích và dòng tiêu thụ.

### 10.2.2 Mạch ghép kênh (Channel Multiplexer) và Phân bổ kênh

STM32F407 hỗ trợ tổng cộng tới 19 kênh đo:
- **16 kênh ngoài (External Channels CH0 đến CH15):** Định tuyến ra các chân I/O vật lý thuộc các Port A, Port B và Port C được cấu hình ở chế độ `GPIO_MODE_ANALOG`.
- **3 kênh nội bộ (Internal Channels CH16, CH17, CH18 trên ADC1):**
  - **CH16:** Cảm biến nhiệt độ tích hợp trong chip (Internal Temperature Sensor).
  - **CH17:** Điện áp tham chiếu nội chuẩn $V_{\text{REFINT}}$ ($1.21\text{ V}$).
  - **CH18:** Đo điện áp nguồn pin nuôi hệ thống $V_{\text{BAT}}$ qua mạch chia đôi ($V_{\text{BAT}}/2$).

### 10.2.3 Chân analog trên kit F4VE

Nhiều chân ADC trên kit đã nối thiết bị khác. Bảng 10.1 liệt kê các chân nên dùng và các chân nên tránh.

| Chân MCU | Kênh ADC1 | Kênh ADC2 | Kênh ADC3 | Kết nối trên kit F4VE V2.0 | Khuyến nghị cho bài học |
|:---|:---|:---|:---|:---|:---|
| **PA0** | ADC1_IN0 | ADC2_IN0 | ADC3_IN0 | Nút WK_UP | Tránh nếu vẫn sử dụng nút |
| **PA1** | ADC1_IN1 | ADC2_IN1 | ADC3_IN1 | Không nối thiết bị theo sơ đồ kit | Nên dùng cho bài ADC một kênh |
| **PA2** | ADC1_IN2 | ADC2_IN2 | ADC3_IN2 | Không nối thiết bị theo sơ đồ kit | Có thể dùng cho kênh ADC thứ hai |
| **PA3** | ADC1_IN3 | ADC2_IN3 | ADC3_IN3 | Không nối thiết bị theo sơ đồ kit | Có thể dùng thêm |
| **PA4** | ADC1_IN4 | ADC2_IN4 | Không hỗ trợ | Có chức năng DAC_OUT1 | Có thể dùng ADC hoặc DAC tùy cấu hình |
| **PA5** | ADC1_IN5 | ADC2_IN5 | Không hỗ trợ | Có chức năng DAC_OUT2 | Có thể dùng ADC hoặc DAC tùy cấu hình |
| **PA6** | ADC1_IN6 | ADC2_IN6 | Không hỗ trợ | LED D1 | Tránh nếu cần dùng LED |
| **PA7** | ADC1_IN7 | ADC2_IN7 | Không hỗ trợ | LED D3 | Tránh nếu cần dùng LED |
| **PB0** | ADC1_IN8 | ADC2_IN8 | Không hỗ trợ | Chân CS của Flash W25Q16 | Tránh nếu sử dụng Flash |
| **PB1** | ADC1_IN9 | ADC2_IN9 | Không hỗ trợ | Đèn nền TFT | Tránh nếu sử dụng TFT |
| **PC0** | ADC1_IN10 | ADC2_IN10 | ADC3_IN10 | Không nối thiết bị theo sơ đồ kit | Nên dùng cho cảm biến analog |
| **PC1** | ADC1_IN11 | ADC2_IN11 | ADC3_IN11 | Không nối thiết bị theo sơ đồ kit | Có thể dùng cho cảm biến analog |
| **PC2** | ADC1_IN12 | ADC2_IN12 | ADC3_IN12 | Không nối thiết bị theo sơ đồ kit | Có thể dùng thêm |
| **PC3** | ADC1_IN13 | ADC2_IN13 | ADC3_IN13 | Không nối thiết bị theo sơ đồ kit | Có thể dùng thêm |
| **PC4** | ADC1_IN14 | ADC2_IN14 | Không hỗ trợ | Không nối thiết bị theo sơ đồ kit | Có thể dùng thêm |
| **PC5** | ADC1_IN15 | ADC2_IN15 | Không hỗ trợ | Chân PEN của cảm ứng TFT | Tránh nếu sử dụng cảm ứng |

*Bảng 10.1 – Ánh xạ kênh ADC1, ADC2, ADC3 sang chân MCU và kết nối phần cứng trên kit F4VE V2.0.*

> [!NOTE]
> Các chân ADC nội bộ như cảm biến nhiệt độ, điện áp tham chiếu nội và kênh VBAT không được liệt kê trong bảng chân GPIO bên ngoài này.

#### Nguồn tín hiệu analog khi kit không có biến trở
Kit F4VE không có biến trở hay cảm biến analog. Có bốn cách tạo điện áp đã biết để thực hành ADC, xếp từ không cần linh kiện đến cần linh kiện:

| Cách | Cách làm | Điện áp tạo ra | Cần linh kiện |
|:---|:---|:---|:---|
| **Dây nối** | Nối PA1 xuống GND, rồi nối PA1 lên 3V3 | Khoảng $0\text{ V}$ và khoảng $3.3\text{ V}$ (hai đầu thang đo) | Không |
| **DAC nối ngược** | Nối dây từ PA4 (DAC_OUT1) sang PA1. DAC xuất mã đã đặt, ADC đo lại | Từ $0\text{ V}$ đến $3.3\text{ V}$, đổi bằng nút K1, K0 (bài L1) | Không |
| **Cầu phân áp** | Hai điện trở bằng nhau (ví dụ $10\text{ k}\Omega$) nối tiếp giữa 3V3 và GND, lấy điểm giữa nối vào PA1 | Khoảng $1.65\text{ V}$ | Hai điện trở |
| **Biến trở** | Biến trở $10\text{ k}\Omega$: hai đầu nối 3V3 và GND, chân giữa nối PA1 | Từ $0\text{ V}$ đến $3.3\text{ V}$ | Biến trở (không kèm kit) |

*Bảng 10.1a – Nguồn tín hiệu analog cho bài thực hành ADC.*

> [!WARNING]
> Chỉ cấp tín hiệu trong dải $0\text{ V}$ đến $3.3\text{ V}$ vào chân ADC. Không nối chân ADC trực tiếp vào $5\text{ V}$.

> [!TIP] **Kiểm tra không cần cảm biến ngoài:**
> Nối một dây từ PA4 (`DAC_OUT1`) sang PA1 (`ADC1_IN1`). DAC tạo điện áp đã biết, ADC đo lại để so sánh (xem các bài lập trình ở mục 10.14).

### 10.2.4 Điện áp tham chiếu và nguồn cấp cho khối ADC

Khối ADC cần điện áp tham chiếu để chuyển đổi tín hiệu tương tự (analog) thành mã số nhị phân. Trên vi điều khiển STM32F407VET6 đóng gói LQFP100, chân $V_{\text{REF+}}$ là chân số 21, $V_{\text{SSA}}$ là chân số 20 và $V_{\text{DDA}}$ là chân số 22 của IC.

Cần phân biệt rõ các tín hiệu nguồn và tham chiếu sau:
- **$V_{\text{DDA}}$ (Analog Supply):** Nguồn cấp dương riêng cho toàn bộ khối tương tự, bao gồm các bộ ADC, DAC và mạch dao động nội RC.
- **$V_{\text{SSA}}$ (Analog Ground):** Điểm nối đất (mass) riêng biệt của khối tương tự để hạn chế nhiễu từ khối số.
- **$V_{\text{REF+}}$ (Positive Reference):** Điện áp tham chiếu phía trên (ngưỡng đỉnh trên) của bộ chuyển đổi ADC.
- **$V_{\text{REF-}}$ (Negative Reference):** Điện áp tham chiếu phía dưới (ngưỡng đáy dưới) của bộ chuyển đổi ADC. Với đóng gói LQFP100 và thiết kế thông thường, $V_{\text{REF-}}$ được nối nội bộ trực tiếp với $V_{\text{SSA}}$.
- **$V_{\text{REFINT}}$ (Internal Reference):** Điện áp tham chiếu nội chuẩn của vi điều khiển ($1.21\text{ V}$ danh định), được khối ADC đo thông qua kênh nội vi CH17 (`ADC_CHANNEL_VREFINT`) theo cấu hình phần mềm phù hợp.

Trên board thực hành, chân $V_{\text{REF+}}$ thường được nối trực tiếp với $V_{\text{DDA}}$ (hoặc qua cuộn cảm lọc/hạt ferrite từ nguồn $3.3\text{ V}$) hoặc một nguồn tham chiếu riêng biệt theo thiết kế phần cứng. Vì vậy, người lập trình cần kiểm tra kỹ sơ đồ nguyên lý (schematic) của kit phát triển để xác định chính xác điện áp tham chiếu thực tế trước khi tính toán kết quả đo của ADC.

Khi thiết kế mạch phần cứng riêng và sử dụng nguồn điện áp $V_{\text{REF+}}$ độc lập bên ngoài, cần bảo đảm nghiêm ngặt các điều kiện giới hạn điện áp theo datasheet của STM32F407:

$$1.8\text{ V} \le V_{\text{REF+}} \le V_{\text{DDA}} \le 3.6\text{ V}$$

$$V_{\text{DDA}} - V_{\text{REF+}} < 1.2\text{ V}$$

*Ví dụ:* Khi $V_{\text{DDA}} = 3.3\text{ V}$, điện áp $V_{\text{REF+}}$ cấp vào chân 21 bắt buộc phải lớn hơn $2.1\text{ V}$ để thỏa mãn điều kiện chênh lệch $V_{\text{DDA}} - V_{\text{REF+}} < 1.2\text{ V}$. Nếu muốn thay đổi $V_{\text{REF+}}$ để thu hẹp dải đo, bắt buộc phải có phương án thiết kế phần cứng phù hợp, đồng thời bảo đảm các yêu cầu khắt khe về độ ổn định nguồn, hệ số suy giảm trôi nhiệt và lọc sạch sóng hài nhiễu. **Không thể thay đổi giá trị điện áp tham chiếu thực tế chỉ bằng cấu hình STM32CubeMX hoặc câu lệnh phần mềm.**

Với độ phân giải ADC 12-bit, khi $V_{\text{REF-}} = 0\text{ V}$, độ lớn của một bước lượng tử lý tưởng (1 LSB) là:

$$\text{LSB} = \frac{V_{\text{REF+}}}{4096}$$

Do đó, việc thay đổi $V_{\text{REF+}}$ sẽ trực tiếp làm thay đổi dải điện áp chuyển đổi ngõ vào và độ lớn của từng bước lượng tử. Tuy nhiên, điều này không đồng nghĩa với việc độ chính xác thực tế (Accuracy) của phép đo tự động được cải thiện, bởi độ chính xác tổng còn phụ thuộc vào sai số dịch (Offset Error), sai số khuếch đại (Gain Error), sai số phi tuyến tích phân/vi phân (INL/DNL) và mức độ khử nhiễu trên đường mạch PCB.

> [!TIP] **Khuyến nghị cho các bài thực hành:**
> Trong toàn bộ các bài thực hành của học phần, luôn sử dụng điện áp tham chiếu theo thiết kế mặc định sẵn có của board (trên kit STM32F407VET6, chân $V_{\text{REF+}}$ được nối vào nguồn $V_{\text{DDA}} = 3.3\text{ V}$). Chỉ thay đổi $V_{\text{REF+}}$ khi kit phát triển có hỗ trợ jumper tháo rời hoặc khi tự thiết kế mạch ứng dụng riêng đáp ứng đầy đủ các chỉ tiêu kỹ thuật của datasheet.

---

## 10.3 Nhóm kênh Regular và Injected

Kiến trúc ADC trên STM32 phân chia các kênh đo thành hai nhóm có cơ chế điều khiển và mức độ ưu tiên khác nhau:

```
                      HAI NHÓM KÊNH ĐO TRÊN STM32F4
 ┌────────────────────────────────────────────────────────────────────────┐
 │ 1. REGULAR GROUP (NHÓM THÔNG THƯỜNG - TỐI ĐA 16 KÊNH)                  │
 │    Chuỗi quét: CH0 ──► CH1 ──► CH2 ──► ... ──► CH15                    │
 │                 │       │       │                                      │
 │                 └───────┼───────┴──► Chỉ có DUY NHẤT 1 thanh ghi:      │
 │                         ▼            ┌───────────────────────────┐     │
 │                    BỊ GHI ĐÈ ! ────► │     ADC_DR (Data Reg)     │     │
 │                                      └───────────────────────────┘     │
 │    ==> GIẢI PHÁP: Dùng DMA chuyển dữ liệu ra RAM ngay!                 │
 ├────────────────────────────────────────────────────────────────────────┤
 │ 2. INJECTED GROUP (NHÓM ĐẶC QUYỀN XEN NGANG - TỐI ĐA 4 KÊNH)           │
 │    Khi có Trigger Injected ──► TẠM DỪNG TIẾN TRÌNH REGULAR ĐANG CHẠY   │
 │    Ưu tiên đo ngay 4 kênh Injected:                                    │
 │    • JCH1 ──► ADC_JDR1 (Thanh ghi riêng biệt 1)                        │
 │    • JCH2 ──► ADC_JDR2 (Thanh ghi riêng biệt 2)                        │
 │    • JCH3 ──► ADC_JDR3 (Thanh ghi riêng biệt 3)                        │
 │    • JCH4 ──► ADC_JDR4 (Thanh ghi riêng biệt 4)                        │
 │    ==> Không bị ghi đè, mỗi kênh lưu vào một thanh ghi riêng!          │
 │    Đo xong Injected ──► chuỗi Regular tiếp tục (kênh bị ngắt đo lại)   │
 └────────────────────────────────────────────────────────────────────────┘
```

### 10.3.1 Bảng so sánh chi tiết Regular Group vs Injected Group

| Tiêu chí kỹ thuật | Nhóm Regular (Regular Group) | Nhóm Injected (Injected Group) |
|:---|:---|:---|
| **Số kênh tối đa trong chuỗi** | Lên đến 16 kênh | Tối đa 4 kênh |
| **Thanh ghi cấu hình thứ tự** | `ADC_SQR1`, `ADC_SQR2`, `ADC_SQR3` | `ADC_JSQR` |
| **Thanh ghi lưu trữ kết quả** | Duy nhất 1 thanh ghi `ADC_DR` (Dữ liệu bị ghi đè sau mỗi kênh) | 4 thanh ghi độc lập `ADC_JDR1` đến `ADC_JDR4` (Không bị đè) |
| **Độ ưu tiên thực thi** | Bình thường (nền) | Cao (xen ngang nhóm Regular) |
| **Cơ chế dịch chuyển dữ liệu** | Nên dùng DMA khi quét đa kênh để tránh bị ghi đè | Đọc trực tiếp bằng phần mềm hoặc ngắt |
| **Ứng dụng tiêu biểu** | Thu thập tham số biến thiên chậm: Nhiệt độ, biến trở, độ ẩm, quang trở | Cảm biến an toàn dòng điện động cơ, bảo vệ quá áp/ngắn mạch khẩn cấp |

---

## 10.4 Thời gian lấy mẫu và thời gian chuyển đổi

### 10.4.1 Tần số xung nhịp ADC Clock ($f_{\text{ADC}}$) và Bộ chia Prescaler

Khối ADC trên STM32F407 được cấp nguồn xung nhịp từ bus ngoại vi tốc độ cao APB2 ($F_{\text{PCLK2}}$ tối đa $84\text{ MHz}$). Tuy nhiên, mạch analog của lõi SAR ADC bị giới hạn bởi đặc tính vật lý của linh kiện:
$$0.6\text{ MHz} \le f_{\text{ADC}} \le 30\text{ MHz} \quad (2.4\text{ V} \le V_{\text{DDA}} \le 3.6\text{ V})$$

Để hạ tần số từ $84\text{ MHz}$ xuống dưới ngưỡng an toàn $30\text{ MHz}$, thanh ghi điều khiển chung `ADC_CCR` cung cấp 2 bit chia tần ADCPRE[1:0] (ADC Prescaler):

```
 APB2 Clock (84 MHz) ──► Bộ chia ADCPRE (/2, /4, /6, /8) ──► f_ADC (SAR Clock)
```

| Giá trị bit ADCPRE[1:0] | Hệ số chia | Tần số $f_ {\text{ADC}}$ khi APB2 = 84 MHz | Đánh giá |
|:---:|:---:|:---:|:---|
| `00` | Chia 2 | $84\text{ MHz} / 2 = 42\text{ MHz}$ | Vượt quá $30\text{ MHz}$, không dùng (kết quả sai) |
| `01` | Chia 4 | $84\text{ MHz} / 4 = 21\text{ MHz}$ | Hợp lệ, tốc độ cao nhất cho phép |
| `10` | Chia 6 | $84\text{ MHz} / 6 = 14\text{ MHz}$ | Hợp lệ |
| `11` | Chia 8 | $84\text{ MHz} / 8 = 10.5\text{ MHz}$ | Hợp lệ (tiêu thụ ít hơn) |

### 10.4.2 Thời gian lấy mẫu ($T_{\text{sample}}$) và Tổng thời gian chuyển đổi ($T_{\text{conv}}$)

Tổng thời gian để bộ ADC hoàn tất việc đo một mẫu tín hiệu ($T_{\text{conv}}$) bao gồm hai giai đoạn:
$$T_{\text{conv}} = T_{\text{sample}} + T_{\text{SAR}}$$

- **Thời gian lấy mẫu ($T_{\text{sample}}$):** Thời gian đóng công tắc để nạp điện thế vào tụ giữ mẫu $C_{\text{ADC}}$. Cấu hình độc lập cho từng kênh qua các bit SMPx[2:0] trong thanh ghi `ADC_SMPR1` (Kênh 10-18) và `ADC_SMPR2` (Kênh 0-9):
  - Các mức lựa chọn: 3, 15, 28, 56, 84, 112, 144, hoặc 480 chu kỳ xung $f_{\text{ADC}}$.
  - Nếu trở kháng nguồn tín hiệu ngoài ($R_{\text{AIN}}$) lớn, tụ nạp lâu đầy nên cần tăng $T_{\text{sample}}$ (ví dụ $84$ hoặc $480$ chu kỳ) để tránh sụt áp gây sai số đo.
- **Thời gian so sánh nhị phân của lõi SAR ($T_{\text{SAR}}$):**
  - Với độ phân giải 12-bit: Cố định đúng 12 chu kỳ xung $f_{\text{ADC}}$.
  - Với độ phân giải 10-bit: 10 chu kỳ; 8-bit: 8 chu kỳ; 6-bit: 6 chu kỳ.

**Ví dụ tính toán tốc độ lấy mẫu cực đại (Maximum Throughput):**
- Cấu hình bộ chia $\text{ADCPRE} = /4 \rightarrow f_{\text{ADC}} = 21\text{ MHz}$ (Chu kỳ $t_{\text{ADC}} = \frac{1}{21\text{ MHz}} \approx 47.6\text{ ns}$).
- Chọn thời gian lấy mẫu tối thiểu $T_{\text{sample}} = 3\text{ cycles}$.
- Tổng thời gian chuyển đổi 1 mẫu 12-bit:

$$T_{\text{conv}} = 3 + 12 = 15\ \text{chu kỳ } f_{\text{ADC}}$$

$$T_{\text{conv}} = 15 \times 47.6\text{ ns} \approx 0.714\ \mu\text{s}$$

- Tốc độ lấy mẫu đạt được (Sampling Rate):

$$\mathrm{Sampling\ Rate} = \frac{f_{\text{ADC}}}{15} = \frac{21\text{ MHz}}{15} = 1.4\text{ MSPS} \quad (1.400.000\text{ mẫu/s})$$
  *(Giới hạn tối đa của chip là 30 MHz (2.0 MSPS), nhưng với xung nhịp bus APB2 = 84 MHz của kit, các bộ chia chỉ cho ra 42, 21, 14, 10.5 MHz, trong đó 42 MHz bị cấm vì vượt quá 30 MHz. Do đó trên kit thực tế chỉ thiết lập được tối đa 21 MHz, tương ứng 1.4 MSPS).*

---

## 10.5 Bốn chế độ vận hành chính của khối ADC

Sự phối hợp giữa bit `CONT` (Continuous) trong `ADC_CR2` và bit `SCAN` (Scan Mode) trong `ADC_CR1` tạo ra 4 chế độ vận hành tiêu chuẩn:

```
                     MA TRẬN 4 CHẾ ĐỘ VẬN HÀNH ADC
 ┌───────────────────┬───────────────────────┬───────────────────────┐
 │                   │       CONT = 0        │       CONT = 1        │
 │                   │ (Chuyển đổi một lần)  │ (Chuyển đổi liên tục) │
 ├───────────────────┼───────────────────────┼───────────────────────┤
 │     SCAN = 0      │       CHẾ ĐỘ 1:       │       CHẾ ĐỘ 2:       │
 │   (Kênh đơn lẻ)   │    Single Channel,    │    Single Channel,    │
 │                   │   Single Conversion   │    Continuous Mode    │
 ├───────────────────┼───────────────────────┼───────────────────────┤
 │     SCAN = 1      │       CHẾ ĐỘ 3:       │       CHẾ ĐỘ 4:       │
 │   (Quét đa kênh)  │  Multichannel Scan,   │  Multichannel Scan,   │
 │                   │   Single Conversion   │  Continuous with DMA  │
 └───────────────────┴───────────────────────┴───────────────────────┘
```

### 10.5.1 Chế độ 1: Đơn kênh - Đơn lần (Single Channel, Single Conversion)
- **Cấu hình:** `CONT = 0`, `SCAN = 0`.
- **Hành vi:** Sau khi nhận lệnh kích hoạt (Software hoặc Hardware Trigger), ADC thực hiện đo duy nhất 1 kênh đơn, nạp kết quả vào `ADC_DR`, bật cờ `EOC = 1` và tự động dừng lại.
- **Ứng dụng:** Đo điện áp pin định kỳ, kiểm tra cảm biến không cần tốc độ cao, tiết kiệm tối đa năng lượng.

### 10.5.2 Chế độ 2: Đơn kênh - Liên tục (Single Channel, Continuous Conversion)
- **Cấu hình:** `CONT = 1`, `SCAN = 0`.
- **Hành vi:** Sau khi kích hoạt lần đầu, ADC đo xong kênh đó, nạp dữ liệu vào `ADC_DR`, bật cờ `EOC = 1`. Ngay lập tức, mạch phần cứng tự động khởi chạy chu kỳ đo tiếp theo của chính kênh đó mà không cần CPU ra lệnh lại.
- **Ứng dụng:** Giám sát liên tục một núm vặn biến trở, đo điện áp xoay chiều, bám sát tín hiệu thay đổi nhanh.

### 10.5.3 Chế độ 3: Quét đa kênh - Đơn lần (Multichannel Scan, Single Conversion)
- **Cấu hình:** `CONT = 0`, `SCAN = 1`.
- **Hành vi:** Mạch Multiplexer tự động chuyển mạch tuần tự qua toàn bộ danh sách các kênh khai báo trong `ADC_SQRx` (ví dụ: CH0 $\rightarrow$ CH1 $\rightarrow$ CH2). Khi chuyển đổi xong, cờ báo EOC được kéo lên. *(Lưu ý: STM32F4 không có cờ EOSEQ; cờ báo kết thúc là EOC. Tùy theo cấu hình bit EOCS trong ADC_CR2, cờ EOC sẽ bật lên sau mỗi kênh đơn lẻ hoặc chỉ bật sau khi chuyển đổi xong toàn bộ chuỗi).*
- **Lưu ý:** Chỉ có một thanh ghi dữ liệu chung `ADC_DR`, nên cần chuyển dữ liệu của từng kênh đi trước khi kênh kế tiếp ghi đè. Hai cách thường dùng: DMA chuyển sang mảng RAM, hoặc ngắt EOC sau mỗi kênh. Nếu dữ liệu chưa được đọc mà ADC đã có kết quả mới, phần cứng đặt cờ `OVR` (Overrun) và dữ liệu cũ bị mất.

### 10.5.4 Chế độ 4: Quét đa kênh liên tục kết hợp DMA *(Tích hợp DMA giải quyết bài toán mất mẫu)*
- **Vì sao cần DMA ở bài toán này:** Khi quét nhiều kênh liên tục ở tốc độ cao, mọi kênh đều ghi chung vào duy nhất một thanh ghi `ADC_DR`. Nếu dùng Polling hoặc ngắt `EOC` từng kênh, CPU phải liên tục dừng công việc để đọc `ADC_DR`; chỉ cần một ngắt khác chen ngang là xảy ra lỗi tràn `OVR` và mất mẫu.
- **Nguyên lý phần cứng DMA cho ADC1:** **DMA** (*Direct Memory Access*) là bộ điều khiển phần cứng vận chuyển dữ liệu trực tiếp qua AHB Bus Matrix từ thanh ghi ngoại vi (`ADC1->DR`) vào mảng SRAM (`Peripheral-to-Memory`) mà **không cần CPU chép từng mẫu**. Trên STM32F407 [RM0090 Rev 21, Table 43], `ADC1` nối cứng tới **`DMA2 Stream 0` (hoặc `Stream 4`), `Channel 0`**:
  - Địa chỉ nguồn cố định (`PeriphInc = DISABLE`): luôn đọc tại `&ADC1->DR` (kích thước `Half-Word` 16-bit).
  - Địa chỉ đích tự tăng (`MemInc = ENABLE`): lần lượt ghi vào `adc_buffer[0]`, `adc_buffer[1]`,... (kích thước `Half-Word` 16-bit).
  - Chế độ vòng tròn (**Circular Mode**, kết hợp `ADC_CR2.DMA = 1` và `DDS = 1`): sau khi ghi xong phần tử cuối của mảng, DMA tự quay về chỉ số `0` và tiếp tục vòng quét mới liên tục.
  - **Cảnh báo bộ nhớ CCM RAM:** Trên STM32F407, DMA **không** truy cập được vùng `CCM RAM` (`0x1000 0000`, xem Chương 1); mảng đích `adc_buffer[]` bắt buộc phải đặt trên `SRAM1`/`SRAM2` (`0x2000 0000` trở đi). *(Tra cứu chi tiết kiến trúc DMA1/DMA2, FIFO và chế độ M2M tại [Phụ lục D](Phu_Luc_D_Tham_Chieu_Kien_Truc_Bo_Dieu_Khien_DMA_STM32F4.md).)*
- **Ứng dụng:** Hệ thống thu thập dữ liệu đồng thời nhiều cảm biến (biến trở, quang trở, cảm biến nhiệt độ, dòng điện) hoặc phát sóng liên tục qua DAC (`Memory-to-Peripheral`, Mục 10.11.4).

---

## 10.6 Kích hoạt bằng phần cứng và Analog Watchdog

### 10.6.1 Kích hoạt đồng bộ bằng Timer (Hardware Timer Trigger TRGO)

Khi cần lấy mẫu đều (xử lý tín hiệu số, phân tích phổ FFT), việc kích hoạt bằng lệnh phần mềm (`SWSTART`) gây sai số thời điểm lấy mẫu (jitter) do độ trễ ngắt và các tác vụ khác của CPU.

Để các khoảng thời gian lấy mẫu đều đặn theo xung nhịp của Timer và không phụ thuộc vào độ trễ ngắt hay tác vụ của CPU, STM32F407 cho phép khối ADC được kích hoạt trực tiếp từ tín hiệu ngõ ra phần cứng TRGO (Trigger Output) của các bộ Timer:

```
 TIM2/TIM3 Time-Base ──► Sinh sự kiện Update (UEV) ──► Phát xung TRGO
                                                              │
                                                              ▼
 CPU chỉ đọc RAM! ◄── Ghi vào RAM ◄── DMA ◄── Lõi ADC bắt đầu đo
```

- **Cấu hình Timer:** Chọn Master Mode Selection (MMS) là Update Event (`TIM_TRGO_UPDATE`).
- **Cấu hình ADC:** Chọn External Trigger Conversion Source là Timer Trigger (ví dụ: `ADC_EXTERNALTRIGCONV_T3_TRGO`), chọn kích hoạt sườn lên `EXTEN = 01`.

> [!NOTE]
> **Lưu ý:** Nguồn kích ngoài của ADC gồm một số sự kiện của TIM1, TIM2, TIM3, TIM4, TIM5, TIM8 và EXTI. TIM6 và TIM7 không kích hoạt được ADC. Hai Timer này chỉ phát TRGO cho DAC (Chương 7).

### 10.6.2 Khối giám sát ngưỡng điện áp Analog Watchdog (AWD)

Khối Analog Watchdog (AWD) là một bộ so sánh cửa sổ phần cứng độc lập tích hợp sẵn trong ADC. Nó liên tục giám sát giá trị điện áp được chuyển đổi mà không tiêu tốn chu kỳ lệnh CPU:

```
 Điện áp quy đổi
   ▲
   │   VÙNG BÁO ĐỘNG (VƯỢT NGƯỠNG TRÊN) ──► Tự động bật cờ AWD và sinh Ngắt khẩn cấp!
HTR ──┼────────────────────────────────────────
   │   VÙNG HOẠT ĐỘNG AN TOÀN (BÌNH THƯỜNG)
LTR ──┼────────────────────────────────────────
   │   VÙNG BÁO ĐỘNG (SỤT NGƯỠNG DƯỚI)  ──► Tự động bật cờ AWD và sinh Ngắt khẩn cấp!
 0 ┴────────────────────────────────────────► Thời gian
```

![Hình 10.2: Vùng bảo vệ và ngưỡng kích hoạt của khối Analog Watchdog (Trích từ RM0090 Figure 46)](assets/ch11/fig_46_analog_watchdog.png)

- **Thanh ghi ngưỡng:**
  - `ADC_HTR` (High Threshold Register): Quy định ngưỡng điện áp trên ($12$-bit).
  - `ADC_LTR` (Low Threshold Register): Quy định ngưỡng điện áp dưới ($12$-bit).
- **Cơ chế:** Khi giá trị đo nằm ngoài khoảng an toàn ($V < LTR$ hoặc $V > HTR$), phần cứng đặt cờ `AWD = 1` trong `ADC_SR` và gửi ngắt tới NVIC nếu bit `AWDIE = 1`.
- **Ứng dụng:** Bảo vệ quá nhiệt cho biến tần, ngắt tải khi pin quá xả hoặc quá áp mà phần mềm không phải liên tục kiểm tra `if (adc > threshold)`.

---

## 10.7 Các kênh đo nội bộ

Khối ADC1 của STM32F407 nối với ba nguồn đo nội bộ:

![Hình 10.3: Sơ đồ khối kết nối cảm biến nhiệt độ nội chip và điện áp chuẩn VREFINT (Trích từ RM0090 Figure 63)](assets/ch11/fig_63_temp_sensor_vrefint.png)

### 10.7.1 Cảm biến nhiệt độ nội chip (Internal Temperature Sensor - ADC1_IN16)

Cảm biến nhiệt độ bán dẫn đo trực tiếp nhiệt độ của đế silicon vi điều khiển.
- **Kích hoạt:** Đặt bit `TSVREFE = 1` trong thanh ghi chung `ADC_CCR`. Thời gian lấy mẫu phải từ $10\ \mu\text{s}$ trở lên (ví dụ $480$ chu kỳ ở $21\text{ MHz}$ là khoảng $22.9\ \mu\text{s}$).
- **Công thức tính nhiệt độ theo Datasheet (RM0090):**

$$T\ (^\circ\text{C}) = \frac{V_{\text{sense}} - V_{25}}{\mathrm{Avg\_Slope}} + 25$$

Trong đó:
- $V_{\text{sense}}$: Điện áp đo được trên kênh 16 (tính bằng Volt hoặc mV).
- $V_{25}$: Điện áp cảm biến tại $25^\circ\text{C}$, điển hình trên STM32F4 là $0.76\text{ V}$ ($760\text{ mV}$).
- $\mathrm{Avg\_Slope}$: Hệ số dốc nhiệt độ, điển hình là $2.5\text{ mV}/^\circ\text{C}$ ($0.0025\text{ V}/^\circ\text{C}$).

> [!NOTE]
> **Độ chính xác:** Cảm biến nhiệt độ nội chip cho biết nhiệt độ của đế silicon, thường cao hơn môi trường vài độ. Sai số tuyệt đối giữa các chip khá lớn, nên phù hợp để theo dõi thay đổi tương đối. Muốn đo nhiệt độ môi trường cần hiệu chỉnh bằng nhiệt kế chuẩn.

### 10.7.2 Điện áp tham chiếu nội $V_{\text{REFINT}}$ (ADC1_IN17)

$V_{\text{REFINT}}$ là điện áp chuẩn bên trong chip, khoảng $1.21\text{ V}$, ổn định hơn nhiều so với nguồn $V_{\text{DD}}$. Có thể dùng $V_{\text{REFINT}}$ làm mốc để tính ngược điện áp nguồn $V_{\text{DDA}}$ khi nguồn sụt áp. Thời gian lấy mẫu cũng phải từ $10\ \mu\text{s}$ trở lên.

- **Ứng dụng tự hiệu chuẩn nguồn $V_{\text{DDA}}$:** Khi nguồn sụt áp, $V_{\text{REF+}}$ thay đổi làm các phép đo bị sai. Đo kênh $V_{\text{REFINT}}$ cho phép tính điện áp nguồn thực tế:

$$V_{\text{DDA}} = 1.21\text{ V} \times \frac{4095}{\mathrm{ADC\_RAW}_{V_{\text{REFINT}}}}$$

### 10.7.3 Kênh đo điện áp pin nuôi $V_{\text{BAT}}$ (ADC1_IN18)

Do chân cấp nguồn pin backup $V_{\text{BAT}}$ có thể lên tới $3.6\text{ V}$ trong khi ngõ vào ADC chỉ nhận tối đa $V_{\text{DDA}}$, STM32 tích hợp một cầu phân áp chia đôi ($V_{\text{BAT}}/2$).
- Kích hoạt bằng bit `VBATE = 1` trong `ADC_CCR`.
- Điện áp pin thực tế:

$$V_{\text{BAT}} = 2 \times V_{\text{measure}}$$

---

## 10.8 DAC 12 bit trên STM32F407

Vi điều khiển STM32F407 tích hợp khối Digital-to-Analog Converter (DAC) chất lượng cao với 2 kênh chuyển đổi 12-bit độc lập:
- **Kênh 1 (`DAC_OUT1`):** Kết nối cố định ra chân **PA4**.
- **Kênh 2 (`DAC_OUT2`):** Kết nối cố định ra chân **PA5**.

```
                         SƠ ĐỒ PHẦN CỨNG BỘ DAC STM32F407
 ┌────────────────────────────────────────────────────────────────────────┐
 │ LÕI ĐIỀU KHIỂN DAC                                                     │
 │                                                                        │
 │ CPU / DMA ──► Thanh ghi dữ liệu ──► Thanh ghi Shadow ──► Lõi DAC       │
 │               DAC_DHR12Rx           DAC_DORx             12-bit        │
 │                                                              │         │
 │ Nguồn Trigger ───────────────────────────────────────────────┘         │
 │ (Timer TRGO / Phần mềm)                                      │         │
 │                                                              ▼         │
 │                                                   ┌──────────────────┐ │
 │                                                   │ Mạch đệm Op-Amp  │ │
 │                                                   │ Output Buffer    │ │
 │                                                   └─────────┬────────┘ │
 └─────────────────────────────────────────────────────────────┼──────────┘
                                                               │
                                                               ▼
                                                      Chân PA4 (DAC_OUT1)
                                                      Chân PA5 (DAC_OUT2)
```

![Hình 10.4: Sơ đồ khối phần cứng một kênh chuyển đổi DAC (Trích từ RM0090 Figure 64)](assets/ch11/fig_64_dac_channel_block_diagram.png)

![Hình 10.5: Bộ phát sóng tam giác tích hợp trong kênh DAC (Trích từ RM0090 Figure 70)](assets/ch11/fig_70_dac_triangle_wave.png)

#### Nguyên lý hoạt động và chức năng các khối bên trong kênh chuyển đổi DAC:
Theo sơ đồ phần cứng trong Reference Manual RM0090 (Hình 10.4 và Hình 10.5), mỗi kênh chuyển đổi DAC tích hợp 5 khối logic chức năng:
1. **Thanh ghi dữ liệu đầu vào (DAC_DHRx) và thanh ghi Shadow (DAC_DORx):** Thanh ghi `DAC_DHRx` (Data Holding Register) nhận dữ liệu từ CPU hoặc DMA dưới các định dạng 8-bit, 12-bit căn phải hoặc 12-bit căn trái. Dữ liệu từ `DAC_DHRx` chuyển sang `DAC_DORx` (Data Output Register, thanh ghi Shadow, tức thanh ghi đệm bóng giữ giá trị đang xuất ra chân) sau 1 chu kỳ xung nhịp APB1 khi không dùng trigger, hoặc khi có sự kiện kích hoạt phần cứng.
2. **Khối điều khiển kích hoạt phần cứng (DAC Trigger Selection - TSELx[2:0]):** Cho phép xuất điện áp tương tự đồng bộ theo nhịp phát xung của các Timer (TIM2, TIM4, TIM5, TIM6, TIM7, TIM8 TRGO) hoặc ngắt ngoài EXTI9, giúp xuất dạng sóng tuần hoàn chính xác mà không gây tải CPU.
3. **Khối mạch tạo sóng giả lập phần cứng (Wave Generation Unit):** Tích hợp sẵn bộ tạo nhiễu ngẫu nhiên giả lập (LFSR Noise generator) và bộ phát sóng tam giác (Triangle Wave generator) vận hành tự động theo chu kỳ trigger mà không cần CPU/DMA can thiệp.
4. **Lõi chuyển đổi điện trở số - tương tự (12-bit Resistor String DAC Core):** Mạng chuỗi điện trở vi sai nội bộ phân chia điện áp tham chiếu $V_{\text{REF+}}$ thành 4096 mức rời rạc tương ứng với giá trị nhị phân trong thanh ghi `DAC_DORx`.
5. **Mạch đệm ngõ ra tích hợp (Output Buffer - Op-Amp Voltage Follower):** Mạch khuếch đại thuật toán dùng làm bộ đệm, giảm trở kháng ngõ ra để lái tải trực tiếp. Bật hoặc tắt bằng bit `BOFFx` trong `DAC_CR`.

### 10.8.1 Định dạng thanh ghi nạp dữ liệu DAC

Phần cứng hỗ trợ 3 định dạng căn lề linh hoạt:
- **12-bit căn phải (`DAC_DHR12Rx`):** Dữ liệu nằm ở bits 11:0 (phổ biến nhất, giá trị $0 - 4095$).
- **12-bit căn trái (`DAC_DHR12Lx`):** Dữ liệu nằm ở bits 15:4 (thuận tiện khi dữ liệu mẫu âm thanh 16-bit).
- **8-bit căn phải (`DAC_DHR8Rx`):** Dữ liệu nằm ở bits 7:0 (dải giá trị $0 - 255$).

### 10.8.2 Mạch đệm ngõ ra (Output Buffer - BOFF1/2)

Mỗi kênh DAC có một mạch khuếch đại thuật toán đệm. Khi bật mạch đệm (`BOFFx = 0`), chân DAC lái được tải có trở kháng thấp mà ít sụt áp, không cần Op-Amp ngoài. Đổi lại, khi bật mạch đệm ngõ ra không đạt hẳn $0\text{ V}$ và $V_{\text{DDA}}$ (khoảng từ $0.2\text{ V}$ đến $V_{\text{DDA}} - 0.2\text{ V}$, xem Datasheet). Khi tắt mạch đệm, ngõ ra có thể đạt gần $0\text{ V}$ và $V_{\text{DDA}}$ nhưng trở kháng ngõ ra lớn nên chỉ dùng với tải trở kháng cao (ví dụ đầu đo oscilloscope).

### 10.8.3 Công thức điện áp ngõ ra DAC

$$V_{\text{OUT}} = V_{\text{REF+}} \times \frac{\mathrm{DAC\_DOR}}{4096}$$

- Khi nạp `DOR = 0`: $V_{\text{OUT}} = 0\text{ V}$ (khi tắt mạch đệm).
- Khi nạp `DOR = 2048`: $V_{\text{OUT}} = \frac{3.3\text{ V}}{2} = 1.65\text{ V}$.
- Khi nạp `DOR = 4095`: $V_{\text{OUT}} \approx 3.3\text{ V} \times \frac{4095}{4096} \approx 3.299\text{ V}$.

---

## 10.9 Các thanh ghi của ADC và DAC

```
                   BẢN ĐỒ THANH GHI NGOẠI VI ADC VÀ DAC (RM0090)
 ┌─────────────────┬──────────────────────────────────────────────────────────────────┐
 │ Tên thanh ghi   │ Chức năng điều khiển chính                                       │
 ├─────────────────┼──────────────────────────────────────────────────────────────────┤
 │ ADC_SR          │ Chứa các cờ trạng thái: EOC (xong kênh), AWD (Watchdog), OVR     │
 │ ADC_CR1         │ Độ phân giải RES[1:0], chế độ quét SCAN, bật ngắt EOCIE, AWDCH   │
 │ ADC_CR2         │ Bật nguồn ADON, chế độ liên tục CONT, chọn Trigger EXTSEL/EXTEN  │
 │ ADC_SMPR1/2     │ Cấu hình thời gian lấy mẫu cho từng kênh (3 đến 480 chu kỳ)       │
 │ ADC_SQR1/2/3    │ Định nghĩa độ dài chuỗi (L[3:0]) và thứ tự 16 kênh Regular       │
 │ ADC_DR          │ Chứa dữ liệu kết quả chuyển đổi của nhóm Regular                 │
 │ ADC_CCR         │ Thanh ghi chung: ADCPRE, bật TSVREFE (nhiệt độ), VBATE (pin)     │
 ├─────────────────┼──────────────────────────────────────────────────────────────────┤
 │ DAC_CR          │ Bật kênh EN1/EN2, tắt đệm BOFF1/2, chọn Trigger TSEL, bật DMA    │
 │ DAC_SWTRIGR     │ Kích hoạt chuyển đổi DAC bằng phần mềm SWTRIG1/2                 │
 │ DAC_DHR12R1/2   │ Nạp dữ liệu 12-bit căn phải cho Kênh 1 / Kênh 2                  │
 │ DAC_DOR1/2      │ Thanh ghi xuất dữ liệu thực tế đang đặt lên chân analog          │
 └─────────────────┴──────────────────────────────────────────────────────────────────┘
```

---

## 10.10 Lập trình bằng thanh ghi và bằng HAL

Mục này trình bày cấu hình ADC và DAC bằng thanh ghi CMSIS và bằng thư viện HAL. Các ví dụ dùng PA1, PA2 (ADC) và PA4 (DAC) vì các chân này không nối thiết bị nào trên kit F4VE.

### 10.10.1 Đọc ADC đơn kênh Polling bằng Bare-Metal CMSIS

```c
#include "stm32f4xx.h"

/**
 * @brief Khởi tạo ADC1 đọc kênh 1 (PA1) bằng thanh ghi
 */
void ADC1_CH1_BareMetal_Init(void) {
    /* 1. Cấp xung nhịp cho GPIOA (AHB1) và ADC1 (APB2) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB2ENR |= RCC_APB2ENR_ADC1EN;

    /* 2. PA1 ở Analog Mode (MODER = 11, PUPDR = 00) */
    GPIOA->MODER |= (3U << GPIO_MODER_MODER1_Pos);
    GPIOA->PUPDR &= ~(3U << GPIO_PUPDR_PUPD1_Pos);

    /* 3. Bộ chia ADC Prescaler = /4 trong thanh ghi chung ADC->CCR */
    // f_ADC = 84 MHz / 4 = 21 MHz (nhỏ hơn 30 MHz)
    ADC->CCR &= ~ADC_CCR_ADCPRE;
    ADC->CCR |= (1U << ADC_CCR_ADCPRE_Pos);

    /* 4. Độ phân giải 12-bit (RES = 00), không quét (SCAN = 0) */
    ADC1->CR1 &= ~(ADC_CR1_RES | ADC_CR1_SCAN);

    /* 5. Thời gian lấy mẫu kênh 1: 84 chu kỳ (SMP1 = 100) */
    ADC1->SMPR2 &= ~(7U << ADC_SMPR2_SMP1_Pos);
    ADC1->SMPR2 |= (4U << ADC_SMPR2_SMP1_Pos);

    /* 6. Chuỗi Regular: độ dài 1 kênh (L = 0), kênh đầu tiên SQ1 = CH1 */
    ADC1->SQR1 &= ~ADC_SQR1_L;
    ADC1->SQR3 &= ~ADC_SQR3_SQ1;
    ADC1->SQR3 |= (1U << ADC_SQR3_SQ1_Pos);

    /* 7. Trigger phần mềm (EXTEN = 00), chuyển đổi một lần (CONT = 0), bật ADC (ADON = 1) */
    ADC1->CR2 &= ~(ADC_CR2_EXTEN | ADC_CR2_CONT);
    ADC1->CR2 |= ADC_CR2_ADON;

    /* 8. Chờ ADC ổn định sau khi bật (khoảng 3 us theo Datasheet) */
    for (volatile int i = 0; i < 1000; i++) { }
}

/**
 * @brief Đọc ADC1 kênh 1 bằng Polling cờ EOC
 * @return Giá trị 12-bit (0 đến 4095)
 */
uint16_t ADC1_Read_Channel1(void) {
    ADC1->CR2 |= ADC_CR2_SWSTART; // Bắt đầu chuyển đổi bằng phần mềm
    while (!(ADC1->SR & ADC_SR_EOC)) { } // Chờ cờ EOC
    return (uint16_t)ADC1->DR; // Đọc DR tự xóa cờ EOC
}
```

### 10.10.1b Đọc ADC bằng Ngắt EOC (Interrupt) trên HAL

Trước khi dùng DMA, phương pháp **Ngắt (`HAL_ADC_Start_IT`)** giải phóng CPU khỏi vòng lặp chờ Polling cho các ứng dụng lấy mẫu đơn kênh hoặc tốc độ thấp đến trung bình:

```c
volatile uint16_t g_adc_val   = 0U;
volatile uint8_t  g_adc_ready = 0U;

/* Bắt đầu 1 chu kỳ chuyển đổi không chặn; bật sẵn ADC_IRQn trong NVIC */
void ADC_Start_Interrupt_Demo(void) {
    HAL_ADC_Start_IT(&hadc1);
}

/* Callback tự động gọi khi cờ EOC bật trong ADC_IRQHandler -> HAL_ADC_IRQHandler */
void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *hadc) {
    if (hadc->Instance == ADC1) {
        g_adc_val   = (uint16_t)HAL_ADC_GetValue(hadc);
        g_adc_ready = 1U;
    }
}
```

### 10.10.2 Quét đa kênh ADC Scan Mode kết hợp DMA Circular Buffer bằng Thư viện HAL

```c
#include "stm32f4xx_hal.h"

ADC_HandleTypeDef hadc1;
DMA_HandleTypeDef hdma_adc1;

/* Bộ đệm kết quả: [0] = PA1 (nguồn analog: DAC nối ngược, cầu phân áp hoặc biến trở), [1] = PA2 (quang trở LDR hoặc dây nối) */
volatile uint16_t adc_buffer[2];

void MX_ADC1_Init(void) {
    ADC_ChannelConfTypeDef sConfig = {0};

    hadc1.Instance = ADC1;
    hadc1.Init.ClockPrescaler = ADC_CLOCK_SYNC_PCLK_DIV4; // 21 MHz
    hadc1.Init.Resolution = ADC_RESOLUTION_12B;
    hadc1.Init.ScanConvMode = ENABLE;                      // Quét đa kênh
    hadc1.Init.ContinuousConvMode = ENABLE;                // Quét liên tục
    hadc1.Init.DiscontinuousConvMode = DISABLE;
    hadc1.Init.ExternalTrigConvEdge = ADC_EXTERNALTRIGCONVEDGE_NONE; // Trigger phần mềm
    hadc1.Init.ExternalTrigConv = ADC_SOFTWARE_START;
    hadc1.Init.DataAlign = ADC_DATAALIGN_RIGHT;
    hadc1.Init.NbrOfConversion = 2;                        // Chuỗi 2 kênh
    hadc1.Init.DMAContinuousRequests = ENABLE;             // DMA nhận liên tục
    hadc1.Init.EOCSelection = ADC_EOC_SINGLE_CONV;
    HAL_ADC_Init(&hadc1); // Gọi HAL_ADC_MspInit()

    /* Rank 1: kênh 1 (PA1), lấy mẫu 56 chu kỳ. PA0 không dùng vì nối nút WK_UP */
    sConfig.Channel = ADC_CHANNEL_1;
    sConfig.Rank = 1;
    sConfig.SamplingTime = ADC_SAMPLETIME_56CYCLES;
    HAL_ADC_ConfigChannel(&hadc1, &sConfig);

    /* Rank 2: kênh 2 (PA2), lấy mẫu 56 chu kỳ */
    sConfig.Channel = ADC_CHANNEL_2;
    sConfig.Rank = 2;
    sConfig.SamplingTime = ADC_SAMPLETIME_56CYCLES;
    HAL_ADC_ConfigChannel(&hadc1, &sConfig);
}

/**
 * @brief Cấp xung nhịp, cấu hình chân Analog và luồng DMA cho ADC1
 */
void HAL_ADC_MspInit(ADC_HandleTypeDef *hadc) {
    if (hadc->Instance == ADC1) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};

        __HAL_RCC_ADC1_CLK_ENABLE();
        __HAL_RCC_GPIOA_CLK_ENABLE();
        __HAL_RCC_DMA2_CLK_ENABLE();

        GPIO_InitStruct.Pin = GPIO_PIN_1 | GPIO_PIN_2;
        GPIO_InitStruct.Mode = GPIO_MODE_ANALOG;
        GPIO_InitStruct.Pull = GPIO_NOPULL;
        HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

        /* ADC1 dùng DMA2 Stream 0, Channel 0; chế độ Circular, dữ liệu 16-bit */
        hdma_adc1.Instance = DMA2_Stream0;
        hdma_adc1.Init.Channel = DMA_CHANNEL_0;
        hdma_adc1.Init.Direction = DMA_PERIPH_TO_MEMORY;
        hdma_adc1.Init.PeriphInc = DMA_PINC_DISABLE;
        hdma_adc1.Init.MemInc = DMA_MINC_ENABLE;
        hdma_adc1.Init.PeriphDataAlignment = DMA_PDATAALIGN_HALFWORD;
        hdma_adc1.Init.MemDataAlignment = DMA_MDATAALIGN_HALFWORD;
        hdma_adc1.Init.Mode = DMA_CIRCULAR;
        hdma_adc1.Init.Priority = DMA_PRIORITY_LOW;
        hdma_adc1.Init.FIFOMode = DMA_FIFOMODE_DISABLE;
        HAL_DMA_Init(&hdma_adc1);

        __HAL_LINKDMA(hadc, DMA_Handle, hdma_adc1);
    }
}

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_ADC1_Init();

    /* Chạy ADC liên tục, DMA tự ghi kết quả vào adc_buffer */
    HAL_ADC_Start_DMA(&hadc1, (uint32_t *)adc_buffer, 2);

    while (1) {
        uint16_t pot_raw = adc_buffer[0];
        uint16_t ldr_raw = adc_buffer[1];

        float pot_volt = (pot_raw * 3.3f) / 4095.0f;
        float ldr_volt = (ldr_raw * 3.3f) / 4095.0f;
        (void)pot_volt;
        (void)ldr_volt; // Xem bằng Live Expressions

        HAL_Delay(100);
    }
}
```

#### So sánh ba phương pháp thu thập dữ liệu ADC (Polling – Ngắt – DMA)

| Tiêu chí so sánh | 1. Thăm dò (Polling) | 2. Ngắt (`EOC` Interrupt) | 3. Tích hợp DMA (`Circular`) |
|:---|:---|:---|:---|
| **Mức chiếm dụng CPU** | Cao (CPU dừng chờ cờ `EOC` suốt thời gian chuyển đổi) | Trung bình (CPU nhảy vào ISR mỗi khi xong 1 mẫu) | Rất thấp (DMA tự chuyển `ADC_DR → SRAM`, CPU chỉ đọc mảng hoặc xử lý khi đủ nửa/cả khối) |
| **Quét đa kênh tốc độ cao** | Dễ tràn `OVR` và mất thứ tự kênh | Chịu tải ngắt nặng nếu tần số lấy mẫu lớn (hàng chục–trăm kHz) | **Phù hợp nhất:** giữ đúng thứ tự kênh `Rank 1..N` vào mảng đích |
| **Độ phức tạp cấu hình** | Đơn giản nhất (không cần NVIC/DMA) | Trung bình (cần bật `ADC_IRQn` và viết Callback) | Cao hơn (cần chọn đúng `DMA2 Stream/Channel`, `Half-Word`, tránh `CCM RAM`) |
| **Trường hợp nên dùng** | Đọc 1 kênh định kỳ chậm (pin, nhiệt độ môi trường) | Lấy mẫu đơn kênh trung bình, kết hợp Analog Watchdog | Quét đa kênh liên tục, lọc số/FFT, hoặc lấy mẫu tốc độ cao kích bằng Timer `TRGO` |

*Bảng 10.3b – So sánh ưu, nhược điểm của ba phương pháp đọc ADC (Polling, Ngắt và DMA).*

### 10.10.3 Xuất điện áp tương tự qua DAC và Phát sóng Sin bằng HAL

```c
#include "stm32f4xx_hal.h"

DAC_HandleTypeDef hdac;

/**
 * @brief Khởi tạo kênh DAC1 trên chân PA4
 */
void MX_DAC_Init(void) {
    DAC_ChannelConfTypeDef sConfig = {0};

    hdac.Instance = DAC;
    HAL_DAC_Init(&hdac); // Gọi HAL_DAC_MspInit()

    sConfig.DAC_Trigger = DAC_TRIGGER_NONE; // Xuất điện áp bằng phần mềm
    sConfig.DAC_OutputBuffer = DAC_OUTPUTBUFFER_ENABLE; // Bật mạch đệm để lái tải
    HAL_DAC_ConfigChannel(&hdac, &sConfig, DAC_CHANNEL_1);

    HAL_DAC_Start(&hdac, DAC_CHANNEL_1);
}

/**
 * @brief Cấp xung nhịp DAC và đặt PA4 ở Analog Mode
 */
void HAL_DAC_MspInit(DAC_HandleTypeDef *hdac) {
    if (hdac->Instance == DAC) {
        GPIO_InitTypeDef GPIO_InitStruct = {0};

        __HAL_RCC_DAC_CLK_ENABLE();
        __HAL_RCC_GPIOA_CLK_ENABLE();

        GPIO_InitStruct.Pin = GPIO_PIN_4;
        GPIO_InitStruct.Mode = GPIO_MODE_ANALOG;
        GPIO_InitStruct.Pull = GPIO_NOPULL;
        HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
    }
}

/**
 * @brief Xuất mức điện áp (Volt) ra chân PA4
 * @param voltage: Điện áp mong muốn (0.0 V đến 3.3 V)
 */
void DAC_SetVoltage(float voltage) {
    if (voltage > 3.3f) voltage = 3.3f;
    if (voltage < 0.0f) voltage = 0.0f;

    uint32_t dac_val = (uint32_t)((voltage / 3.3f) * 4095.0f);
    HAL_DAC_SetValue(&hdac, DAC_CHANNEL_1, DAC_ALIGN_12B_R, dac_val);
}
```

### 10.10.4 Các cấu trúc dữ liệu cấu hình ADC và DAC trong HAL

Thư viện HAL quản lý khối ADC và DAC qua các cấu trúc tham số sau (đã rút gọn một số trường ít dùng):

1. **`ADC_InitTypeDef` (Cấu hình tổng thể ADC):**
```c
typedef struct {
    uint32_t ClockPrescaler;        // Bộ chia xung ADC: DIV2, DIV4, DIV6, DIV8
    uint32_t Resolution;            // Độ phân giải: 12B, 10B, 8B, 6B
    uint32_t DataAlign;             // Căn lề dữ liệu: ADC_DATAALIGN_RIGHT / LEFT
    uint32_t ScanConvMode;          // Bật/tắt chế độ quét đa kênh (ENABLE/DISABLE)
    uint32_t EOCSelection;          // Cờ EOC: sinh cờ sau mỗi kênh hay sau toàn bộ chuỗi
    uint32_t ContinuousConvMode;    // Chế độ chuyển đổi liên tục (ENABLE/DISABLE)
    uint32_t NbrOfConversion;       // Số kênh chuyển đổi trong nhóm Regular (1 đến 16)
    uint32_t DiscontinuousConvMode; // Chế độ gián đoạn (chia chuỗi thành nhóm nhỏ)
    uint32_t ExternalTrigConv;      // Nguồn kích hoạt ngoài (Timer TRGO hoặc EXTI)
    uint32_t ExternalTrigConvEdge;  // Sườn kích hoạt: RISING, FALLING, RISINGFALLING
    uint32_t DMAContinuousRequests; // Tự động yêu cầu DMA liên tục (vòng tròn Circular)
} ADC_InitTypeDef;
```

2. **`ADC_ChannelConfTypeDef` (Cấu hình từng kênh đo):**
   - `Channel`: Kênh đo mong muốn (`ADC_CHANNEL_0` đến `ADC_CHANNEL_18`).
   - `Rank`: Thứ tự lấy mẫu của kênh trong chuỗi quét (`1` đến `16`).
   - `SamplingTime`: Thời gian lấy mẫu (`ADC_SAMPLETIME_3CYCLES` đến `ADC_SAMPLETIME_480CYCLES`).
   - `Offset`: Bù trừ mức điện áp nền nếu cần.

3. **`DAC_ChannelConfTypeDef` (Cấu hình kênh DAC):**
   - `DAC_Trigger`: Nguồn kích hoạt chuyển đổi (`DAC_TRIGGER_NONE`, `DAC_TRIGGER_T6_TRGO`...).
   - `DAC_OutputBuffer`: Bật/tắt tầng đệm Op-Amp (`DAC_OUTPUTBUFFER_ENABLE` / `DISABLE`).

### 10.10.5 Bảng tra cứu tổng hợp các hàm HAL cho ADC và DAC

Bảng 10.2 hệ thống hóa các hàm API điều khiển ADC và DAC trong HAL:

| Hàm API | Việc làm / Chức năng | Tham số chính | Kiểu trả về | Tương đương Bare-metal | Lưu ý / Lỗi thường gặp |
|:---|:---|:---|:---:|:---|:---|
| `HAL_ADC_Init` | Khởi tạo khối ADC theo cấu hình phân giải, bộ chia và chế độ quét. | `hadc`: Con trỏ `ADC_HandleTypeDef`. | `HAL_StatusTypeDef` | Ghi `ADC_CR1`, `ADC_CR2`, `ADC_CCR` và gọi `HAL_ADC_MspInit()`. | Phải bật clock ADC trong MspInit trước khi cấu hình thanh ghi. |
| `HAL_ADC_ConfigChannel` | Cấu hình kênh đo, thứ tự Rank trong chuỗi quét và thời gian lấy mẫu. | `hadc`: Con trỏ handle ADC.<br>`sConfig`: Con trỏ `ADC_ChannelConfTypeDef`. | `HAL_StatusTypeDef` | Ghi trường `SMPx` trong `ADC_SMPR` và `SQx` trong `ADC_SQR`. | Trong chế độ Scan Mode, mỗi kênh phải được cấu hình một Rank duy nhất (1..N). |
| `HAL_ADC_Start` | Kích hoạt bộ ADC bắt đầu chuyển đổi ở chế độ Polling. | `hadc`: Con trỏ handle ADC. | `HAL_StatusTypeDef` | Bật bit `ADON = 1` và kích hoạt bit `SWSTART = 1` trong `ADC_CR2`. | Cần gọi trước khi thực hiện vòng lặp thăm dò `PollForConversion`. |
| `HAL_ADC_PollForConversion` | Chờ đợi quá trình chuyển đổi ADC hoàn tất với thời gian Timeout chỉ định. | `hadc`: Con trỏ handle.<br>`Timeout`: Thời gian chờ (ms). | `HAL_StatusTypeDef` | Vòng lặp `while (!(ADCx->SR & ADC_SR_EOC))` chờ cờ EOC bật lên 1. | Là hàm chặn; không nên đặt timeout quá lớn trong các ứng dụng thời gian thực. |
| `HAL_ADC_GetValue` | Đọc và trả về giá trị số chuyển đổi 12-bit từ thanh ghi dữ liệu. | `hadc`: Con trỏ handle. | `uint32_t` | Đọc trực tiếp thanh ghi `ADCx->DR` (tự động xóa cờ `EOC` trong `SR`). | Đọc `DR` sẽ tự động xóa cờ `EOC`, sẵn sàng cho lần chuyển đổi kế tiếp. |
| `HAL_ADC_Start_IT` | Bắt đầu chuyển đổi ADC và cho phép ngắt khi hoàn tất chuyển đổi (EOC Interrupt). | `hadc`: Con trỏ handle. | `HAL_StatusTypeDef` | Bật bit `EOCIE` trong `CR1`, bật `ADON` và `SWSTART` trong `CR2`. | Giải phóng CPU hoàn toàn trong suốt thời gian lấy mẫu và chuyển đổi. |
| `HAL_ADC_ConvCpltCallback` | Hàm Callback người dùng dạng `__weak`, được gọi khi hoàn tất chuyển đổi ADC. | `hadc`: Con trỏ tới ADC gây ngắt. | `void` | Khối thuật toán đặt bên trong ISR ngắt ADC. | Đọc giá trị ngay trong Callback qua `HAL_ADC_GetValue(hadc)`. |
| `HAL_ADC_Start_DMA` | Kích hoạt ADC chuyển đổi đa kênh kết hợp DMA tự động lưu dữ liệu vào SRAM. | `hadc`: Con trỏ handle.<br>`pData`: Mảng bộ đệm SRAM.<br>`Length`: Số phần tử mảng. | `HAL_StatusTypeDef` | Bật bit `DMA` và `DDS` trong `CR2`, kích hoạt kênh DMA Stream liên kết. | **Bắt buộc** dùng khi quét từ 2 kênh trở lên để chống ghi đè thanh ghi `DR`. |
| `HAL_ADC_AnalogWDGConfig` | Cấu hình bộ giám sát ngưỡng điện áp Analog Watchdog cho kênh chỉ định. | `hadc`: Con trỏ handle.<br>`pConfig`: Con trỏ `ADC_AnalogWDGConfTypeDef`. | `HAL_StatusTypeDef` | Ghi ngưỡng cao/thấp vào `HTR`/`LTR`, bật bit `AWDEN`, `AWDSGL`, `AWDIE`. | Sinh ngắt tức thời khi điện áp đo được vượt quá biên giới hạn an toàn. |
| `HAL_ADC_LevelOutOfWindowCallback` | Hàm Callback dạng `__weak`, thực thi khi điện áp vượt ngưỡng Analog Watchdog. | `hadc`: Con trỏ handle ADC. | `void` | Đoạn mã ngắt khẩn cấp xử lý sự cố quá áp / sụt áp. | Vị trí lý tưởng để đóng ngắt rơ-le hoặc cảnh báo còi báo động. |
| `HAL_DAC_Init` | Khởi tạo ngoại vi chuyển đổi số - tương tự DAC. | `hdac`: Con trỏ `DAC_HandleTypeDef`. | `HAL_StatusTypeDef` | Bật clock DAC, cấu hình `DAC_CR` và gọi `HAL_DAC_MspInit()`. | Kênh 1 gắn chân PA4, Kênh 2 gắn chân PA5 (cấu hình GPIO Analog). |
| `HAL_DAC_ConfigChannel` | Cấu hình nguồn kích hoạt (Trigger) và bộ đệm ngõ ra (Output Buffer) cho kênh DAC. | `hdac`: Con trỏ handle.<br>`sConfig`: Con trỏ `DAC_ChannelConfTypeDef`.<br>`Channel`: `DAC_CHANNEL_1..2`. | `HAL_StatusTypeDef` | Ghi trường `TSELx`, `TENx`, `BOFFx` trong thanh ghi `DAC_CR`. | Bật Output Buffer giúp DAC có thể lái trực tiếp tải có trở kháng nhỏ. |
| `HAL_DAC_Start` | Kích hoạt kênh DAC bắt đầu xuất điện áp tương tự ra chân vật lý. | `hdac`: Con trỏ handle.<br>`Channel`: Kênh DAC. | `HAL_StatusTypeDef` | Bật bit `EN1` hoặc `EN2` trong thanh ghi `DAC_CR`. | Chân PA4/PA5 sẽ lập tức xuất điện áp tương ứng với giá trị trong `DHR`. |
| `HAL_DAC_SetValue` | Ghi giá trị số (0 đến 4095) vào thanh ghi giữ dữ liệu DAC (DHRx). | `hdac`: Con trỏ handle.<br>`Channel`: Kênh DAC.<br>`Alignment`: `DAC_ALIGN_12B_R`.<br>`Data`: Giá trị số. | `HAL_StatusTypeDef` | Ghi trực tiếp giá trị vào `DAC->DHR12R1` (hoặc `DHR12R2`). | Điện áp xuất ra: $V_ {\text{OUT}} = V_ {\text{REF+}} \times \frac{\text{Data}}{4095}$. |
| `HAL_DAC_Start_DMA` | Kích hoạt phát sóng DAC liên tục kết hợp DMA và Timer Trigger. | `hdac`: Con trỏ handle.<br>`Channel`: Kênh DAC.<br>`pData`: Mảng mẫu sóng.<br>`Length`: Số mẫu.<br>`Alignment`: Căn lề. | `HAL_StatusTypeDef` | Bật bit `DMAENx` trong `CR`, kích hoạt DMA Stream chế độ Circular. | Phát dạng sóng phức tạp (Sin, Tam giác, Âm thanh) hoàn toàn tự động. |

*Bảng 10.2 – Bảng tra cứu các hàm HAL điều khiển khối ADC và DAC.*

### 10.10.6 Các macro thông dụng cho ADC và DAC

Bảng 10.3 tổng hợp các macro thường dùng khi lập trình ADC và DAC:

| Tên Macro HAL | Thao tác thanh ghi | Ý nghĩa kỹ thuật | Ví dụ ứng dụng thực tế |
|:---|:---|:---|:---|
| `__HAL_RCC_ADC1_CLK_ENABLE()` | Ghi bit trong `RCC->APB2ENR` | Cấp xung nhịp cho khối ADC1. Phải gọi trước khi cấu hình bất kỳ thanh ghi ADC nào. | `__HAL_RCC_ADC1_CLK_ENABLE();` |
| `__HAL_RCC_DAC_CLK_ENABLE()` | Ghi bit trong `RCC->APB1ENR` | Cấp xung nhịp cho khối DAC trên bus APB1. | `__HAL_RCC_DAC_CLK_ENABLE();` |
| `__HAL_ADC_ENABLE(__HANDLE__)` | Bật bit `ADON` trong `ADCx->CR2` | Đánh thức bộ ADC thoát khỏi chế độ Power-down. | `__HAL_ADC_ENABLE(&hadc1);` |
| `__HAL_ADC_DISABLE(__HANDLE__)` | Xóa bit `ADON` trong `ADCx->CR2` | Đưa bộ ADC vào chế độ ngủ để tiết kiệm công suất tiêu thụ. | `__HAL_ADC_DISABLE(&hadc1);` |
| `__HAL_ADC_GET_FLAG(__HANDLE__, __FLAG__)` | Kiểm tra bit trong `ADCx->SR` | Kiểm tra cờ trạng thái: cờ chuyển đổi xong (`ADC_FLAG_EOC`), cờ quá áp (`ADC_FLAG_AWD`). | `if (__HAL_ADC_GET_FLAG(&hadc1, ADC_FLAG_EOC)) { ... }` |
| `__HAL_ADC_CLEAR_FLAG(__HANDLE__, __FLAG__)` | Ghi `ADCx->SR = ~(__FLAG__)` | Xóa cờ trạng thái trong thanh ghi `SR`. | `__HAL_ADC_CLEAR_FLAG(&hadc1, ADC_FLAG_AWD);` |
| `__HAL_DAC_ENABLE(__HANDLE__, __CHANNEL__)` | Bật bit `ENx` trong `DAC->CR` | Kích hoạt kênh DAC xuất tín hiệu tương tự. | `__HAL_DAC_ENABLE(&hdac, DAC_CHANNEL_1);` |

*Bảng 10.3 – Danh mục các macro thông dụng cho khối ADC và DAC.*

**Macro quy đổi giữa Volt và mã số:**
```c
/* Macro đổi từ mã số 12-bit ADC sang điện áp thực (Volt) */
#define ADC_TO_VOLTAGE(adc_val, vref)   ((float)(adc_val) * (vref) / 4095.0f)

/* Macro đổi từ điện áp mong muốn (Volt) sang mã số nạp vào DAC 12-bit */
#define VOLTAGE_TO_DAC(volt, vref)      ((uint32_t)((volt) * 4095.0f / (vref)))

/* Ví dụ ứng dụng: */
float v_in = ADC_TO_VOLTAGE(HAL_ADC_GetValue(&hadc1), 3.3f);
uint32_t dac_code = VOLTAGE_TO_DAC(2.5f, 3.3f); // Nạp 2.5V ra DAC
```

### 10.10.7 Các lỗi thường gặp khi lập trình ADC và DAC với HAL

Các lỗi hay gặp được tóm tắt ở mục 10.13.2. Bảng gỡ rối đầy đủ nằm ở Phụ lục C (mục C.6).

---

## 10.11 Các bài ứng dụng

Các bài dưới đây dùng thư viện HAL trên kit F4VE. Chân sử dụng theo Bảng 10.1.

### 10.11.1 Ứng dụng 1: Giám sát điện áp với Analog Watchdog cảnh báo ngưỡng

Cấu hình Analog Watchdog trên kênh 1 (PA1) với cửa sổ an toàn từ $1.0\text{ V}$ đến $2.5\text{ V}$. Khi điện áp ra ngoài cửa sổ, LED D1 (PA6) sáng báo động. PA0 không dùng vì nối nút WK_UP. Kit F4VE không có biến trở, nên nối dây từ PA4 (`DAC_OUT1`) sang PA1 và thay đổi điện áp bằng DAC (bài lập trình L2).

```c
void Configure_Analog_Watchdog(void) {
    ADC_AnalogWDGConfTypeDef AnalogWDGConfig = {0};

    // Ngưỡng cao: 2.5 V -> 4095 x (2.5 / 3.3) = 3102
    AnalogWDGConfig.HighThreshold = 3102;
    // Ngưỡng thấp: 1.0 V -> 4095 x (1.0 / 3.3) = 1241
    AnalogWDGConfig.LowThreshold = 1241;
    AnalogWDGConfig.WatchdogMode = ADC_ANALOGWATCHDOG_SINGLE_REG;
    AnalogWDGConfig.Channel = ADC_CHANNEL_1;
    AnalogWDGConfig.ITMode = ENABLE; // Bật ngắt Watchdog

    HAL_ADC_AnalogWDGConfig(&hadc1, &AnalogWDGConfig);
}

/* ADC1 cấu hình đơn kênh (CH1), liên tục, không DMA; gọi trong main() */
void Start_Watchdog_Monitoring(void) {
    Configure_Analog_Watchdog();
    HAL_NVIC_SetPriority(ADC_IRQn, 1, 0);
    HAL_NVIC_EnableIRQ(ADC_IRQn);
    HAL_ADC_Start_IT(&hadc1); // Chuyển đổi liên tục, có ngắt
}

void ADC_IRQHandler(void) {
    // Trong stm32f4xx_it.c
    HAL_ADC_IRQHandler(&hadc1);
}

/* Callback khi điện áp ra khỏi vùng an toàn */
void HAL_ADC_LevelOutOfWindowCallback(ADC_HandleTypeDef *hadc) {
    if (hadc->Instance == ADC1) {
        // LED D1 (PA6) sáng khi chân ở mức thấp
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);
    }
}
```

> [!TIP] **Kết quả quan sát và kiểm tra**
> - Nối dây từ PA4 sang PA1 và cho DAC xuất các mức điện áp (hoặc dùng biến trở nếu có). Giữ điện áp trong dải $1.0\text{ V}$ đến $2.5\text{ V}$ thì LED D1 (PA6) giữ trạng thái tắt (mức cao).
> - Khi điện áp vượt $2.5\text{ V}$ hoặc xuống dưới $1.0\text{ V}$, hàm `HAL_ADC_LevelOutOfWindowCallback()` chạy và LED D1 sáng báo động.

### 10.11.2 Ứng dụng 2: Đọc cảm biến nhiệt độ nội chip vi điều khiển

Khai thác kênh `ADC_CHANNEL_TEMPSENSOR` (ADC1_IN16) để đo nhiệt độ vận hành của chip STM32F4:

> [!NOTE]
> **Lưu ý:** Hàm này giả sử `hadc1` đang cấu hình đơn kênh, chuyển đổi một lần (`ScanConvMode = DISABLE`, `ContinuousConvMode = DISABLE`, không DMA). HAL tự bật `TSVREFE` khi cấu hình kênh `ADC_CHANNEL_TEMPSENSOR`.

```c
float Read_Internal_Temperature(void) {
    ADC_ChannelConfTypeDef sConfig = {0};

    sConfig.Channel = ADC_CHANNEL_TEMPSENSOR;
    sConfig.Rank = 1;
    sConfig.SamplingTime = ADC_SAMPLETIME_480CYCLES; // Cần lấy mẫu từ 10 us trở lên
    HAL_ADC_ConfigChannel(&hadc1, &sConfig);

    HAL_ADC_Start(&hadc1);
    HAL_ADC_PollForConversion(&hadc1, 10);
    uint32_t raw_val = HAL_ADC_GetValue(&hadc1);
    HAL_ADC_Stop(&hadc1);

    // Chuyển đổi ra Volt
    float vsense = (raw_val * 3.3f) / 4095.0f;

    // Công thức: T = ((Vsense - 0.76V) / 0.0025V/C) + 25C
    float temperature_c = ((vsense - 0.76f) / 0.0025f) + 25.0f;
    return temperature_c;
}
```

> [!TIP] **Kết quả quan sát và kiểm tra**
> - Theo dõi biến `temperature_c` trong cửa sổ Live Expressions của STM32CubeIDE.
> - Ở điều kiện phòng bình thường, giá trị đo khoảng $30^\circ\text{C}$ đến $45^\circ\text{C}$ (nhiệt độ của đế chip khi đang chạy, thường cao hơn môi trường vài độ). Sai số tuyệt đối còn phụ thuộc từng chip.

### 10.11.3 Ứng dụng 3: Đọc cảm biến nhiệt độ công nghiệp LM35

Cảm biến LM35 có đặc tính ngõ ra tuyến tính chuẩn: Điện áp tăng $10\text{ mV}$ trên mỗi $1^\circ\text{C}$ ($10\text{ mV}/^\circ\text{C}$):
$$V_{\text{out}} = 10\text{ mV} \times T \Longrightarrow T\ (^\circ\text{C}) = \frac{V_{\text{out}}\ (\text{mV})}{10\text{ mV}} = \frac{V_{\text{out}}\ (\text{V}) \times 1000}{10} = V_{\text{out}} \times 100$$

> [!NOTE]
> **Linh kiện ngoài:** Kit không kèm LM35. Nếu chưa có cảm biến này, dùng cảm biến nhiệt độ nội chip ở mục 10.11.2.

> [!NOTE]
> **Nối chân trên kit F4VE:** LM35 (loại cấp nguồn từ 4 V) cấp bằng chân 5V của kit, chân GND nối chung, chân ngõ ra nối PC0 (ADC1_IN10). Ở $25^\circ\text{C}$ ngõ ra khoảng $0.25\text{ V}$ nên an toàn cho ADC $3.3\text{ V}$. Chân 5V của kit nối trực tiếp với 5 V của cổng USB và không có mạch bảo vệ.

```c
float LM35_Read_Temperature(void) {
    ADC_ChannelConfTypeDef sConfig = {0};

    sConfig.Channel = ADC_CHANNEL_10; // PC0
    sConfig.Rank = 1;
    sConfig.SamplingTime = ADC_SAMPLETIME_144CYCLES;
    HAL_ADC_ConfigChannel(&hadc1, &sConfig);

    HAL_ADC_Start(&hadc1);
    HAL_ADC_PollForConversion(&hadc1, 10);
    uint32_t raw = HAL_ADC_GetValue(&hadc1);
    HAL_ADC_Stop(&hadc1);

    // Quy đổi ra Volt
    float voltage = (raw * 3.3f) / 4095.0f;

    // Tính độ C: 1V tương ứng 100 độ C
    float temp_c = voltage * 100.0f;
    return temp_c;
}
```

> [!TIP] **Kết quả quan sát và kiểm tra**
> - Nối chân ngõ ra $V_{\text{out}}$ của cảm biến LM35 vào chân ADC.
> - Ở nhiệt độ phòng $25^\circ\text{C}$, điện áp ngõ ra của cảm biến khoảng $250\text{ mV}$, giá trị biến `temp_c` đọc được hiển thị xấp xỉ $25.0^\circ\text{C}$.
> - Áp nhẹ ngón tay vào thân cảm biến, nhiệt độ tăng dần lên khoảng $30^\circ\text{C} - 35^\circ\text{C}$ tương ứng với sự gia tăng điện áp ngõ vào.

### 10.11.4 Ứng dụng 4: Phát sóng hình Sin $1\text{ kHz}$ qua DAC và DMA

Tạo bảng tra (Look-up Table) gồm 32 điểm cho một chu kỳ sóng sin từ $0\text{ V}$ đến $3.3\text{ V}$. Timer TIM2 phát xung TRGO tần số $f_{\text{TRGO}} = 1\text{ kHz} \times 32 = 32\text{ kHz}$ để kích hoạt DAC mỗi lần xuất một mẫu, DMA chạy ở chế độ Circular tự nạp mẫu kế tiếp. Xuất trên PA4 (`DAC_OUT1`). Tắt mạch đệm ngõ ra (`DAC_OUTPUTBUFFER_DISABLE`) để biên độ gần $0\text{ V}$ đến $3.3\text{ V}$ (khi bật mạch đệm biên độ bị cắt ở hai đầu).

```c
#define SINE_SAMPLES 32

/* Bảng 32 giá trị số hình Sin 12-bit (0 - 4095, tâm đối xứng tại 2048) */
const uint16_t Sine12bit[SINE_SAMPLES] = {
    2048, 2447, 2831, 3185, 3495, 3750, 3939, 4056,
    4095, 4056, 3939, 3750, 3495, 3185, 2831, 2447,
    2048, 1648, 1264,  910,  600,  345,  156,   39,
       0,   39,  156,  345,  600,  910, 1264, 1648
};

TIM_HandleTypeDef htim2;
extern DAC_HandleTypeDef hdac; // Khai báo ở mục 10.10.3

void SineWave_Generator_Start(void) {
    /* 1. TIM2: PSC = 0, ARR = 2624 (32 kHz), TRGO = Update Event */
    htim2.Instance = TIM2;
    htim2.Init.Prescaler = 0;
    htim2.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim2.Init.Period = 2624;
    htim2.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    HAL_TIM_Base_Init(&htim2);

    TIM_MasterConfigTypeDef sMasterConfig = {0};
    sMasterConfig.MasterOutputTrigger = TIM_TRGO_UPDATE;
    sMasterConfig.MasterSlaveMode = TIM_MASTERSLAVEMODE_DISABLE;
    HAL_TIMEx_MasterConfigSynchronization(&htim2, &sMasterConfig);

    /* 2. DAC kênh 1: kích hoạt bởi TIM2 TRGO, tắt mạch đệm */
    DAC_ChannelConfTypeDef sConfig = {0};
    sConfig.DAC_Trigger = DAC_TRIGGER_T2_TRGO;
    sConfig.DAC_OutputBuffer = DAC_OUTPUTBUFFER_DISABLE;
    HAL_DAC_ConfigChannel(&hdac, &sConfig, DAC_CHANNEL_1);

    /* 3. Bắt đầu phát bằng DMA (luồng DMA1 Stream 5, Channel 7, chế độ Circular, được cấu hình trong HAL_DAC_MspInit) */
    HAL_DAC_Start_DMA(&hdac, DAC_CHANNEL_1, (uint32_t *)Sine12bit, SINE_SAMPLES, DAC_ALIGN_12B_R);

    /* 4. Chạy Timer */
    HAL_TIM_Base_Start(&htim2);
}
```

> [!TIP] **Kết quả quan sát và kiểm tra**
> - Nối que đo máy hiện sóng (Oscilloscope) vào chân PA4 (`DAC_OUT1`) và kẹp mass vào chân GND.
> - Trên màn hình có dạng sóng sin, biên độ từ khoảng $0\text{ V}$ đến $3.3\text{ V}$ (đối xứng quanh $1.65\text{ V}$).
> - Tần số sóng đo được $1000\text{ Hz}$ (chu kỳ $1\text{ ms}$), CPU không phải xử lý từng mẫu.

---

## 10.12 Bài thực hành

> [!NOTE]
> Xem [Lab 11A: Chuyển đổi ADC đa kênh dùng DMA và phát sóng DAC](../Thuc_Hanh/Lab_11A_Chuyen_Doi_ADC_Da_Kenh_Dung_DMA_Va_Phat_Song_DAC.md) để thực hành đọc tín hiệu analog (PA1, PA2) bằng DMA và phát sóng sin qua DAC (PA4).

---

## 10.13 Tổng kết và lỗi thường gặp

### 10.13.1 Tóm tắt chương

- **Nguyên lý đo:** ADC biến điện áp thành số qua ba bước (lấy mẫu, lượng tử hóa, mã hóa). $V = \text{ADC} \times V_{\text{REF+}} / 4095$.
- **Xung nhịp ADC:** Với $PCLK2 = 84\text{ MHz}$, chọn $\text{ADCPRE} = /4$ cho $f_{\text{ADC}} = 21\text{ MHz}$ (tối đa cho phép). $T_{\text{conv}} = (T_{\text{sample}} + 12) / f_{\text{ADC}}$.
- **Quét đa kênh:** Nhóm Regular chỉ có một thanh ghi `ADC_DR`. Dùng DMA Circular (hoặc ngắt EOC) để chuyển kết quả đi kịp.
- **Lấy mẫu đều:** Kích hoạt ADC bằng Timer (TIM1 đến TIM5, TIM8; không dùng TIM6, TIM7) để giảm jitter so với SWSTART.
- **Kênh nội:** Nhiệt độ chip (kênh 16), $V_{\text{REFINT}}$ (kênh 17), $V_{\text{BAT}}$ (kênh 18); lấy mẫu từ $10\ \mu\text{s}$ trở lên.
- **DAC:** Xuất điện áp trên PA4, PA5. Mạch đệm giúp lái tải nhưng làm ngõ ra không chạm hẳn $0\text{ V}$ và $V_{\text{DDA}}$.
- **Chân trên kit F4VE:** Dùng PA1, PA2, PA3, PC0 đến PC4 cho ADC, PA4, PA5 cho DAC; tránh PA0 (WK_UP), PA6, PA7 (LED), PB0, PB1, PC5.

### 10.13.2 Lỗi thường gặp

| Hiện tượng | Nguyên nhân | Cách khắc phục |
|:---|:---|:---|
| **Giá trị ADC luôn bằng 0 hoặc 4095, hoặc nhảy khi chạm tay vào chân** | Chân chưa ở `GPIO_MODE_ANALOG`; còn điện trở kéo trong. | `MODER = 11`, `PUPDR = 00`. |
| **Giá trị chập chờn, nhảy hàng chục đến hàng trăm LSB** | $f_ {\text{ADC}}$ vượt $30\text{ MHz}$; thời gian lấy mẫu ngắn so với trở kháng nguồn. | `ADCPRE = /4` hoặc `/6`; tăng SamplingTime lên 84 hoặc 480 chu kỳ. |
| **Quét đa kênh nhưng các kênh cho cùng một giá trị** | Chỉ có một thanh ghi `ADC_DR`, không dùng DMA hoặc đọc bằng `HAL_ADC_GetValue()`. | Dùng `HAL_ADC_Start_DMA()` ở chế độ Circular (hoặc ngắt EOC cho từng kênh). |
| **Đo điện áp sụt khi nguồn tín hiệu có trở kháng lớn ($> 10\text{ k}\Omega$)** | Thời gian lấy mẫu quá ngắn. | Tăng SamplingTime; hoặc dùng mạch đệm ngoài. |
| **Bộ đệm DMA chỉ nhận dữ liệu một lần** | DMA ở chế độ Normal hoặc `DMAContinuousRequests` bị tắt. | `DMA_CIRCULAR`, `DMAContinuousRequests = ENABLE`. |
| **Thứ tự kênh trong mảng sai** | Sai Rank. | Kênh có `Rank = 1` nằm ở `buffer[0]`. |
| **`HAL_ADC_PollForConversion()` bị treo** | Chọn nguồn kích ngoài nhưng Timer chưa chạy. | Dùng `ADC_SOFTWARE_START` hoặc kiểm tra `EXTEN`, `EXTSEL`. |
| **Nhiệt độ nội chip hoặc $V_ {\text{REFINT}}$ đọc ra 0** | Chưa bật `TSVREFE`, hoặc lấy mẫu quá ngắn. | Dùng `ADC_CHANNEL_TEMPSENSOR` (HAL tự bật) và `SamplingTime = 480` chu kỳ. |
| **Điện áp DAC sụt khi nối tải; hoặc sóng bị cắt ở hai đầu** | Chưa bật mạch đệm khi lái tải; hoặc bật mạch đệm khi cần biên độ sát $0\text{ V}$ và $3.3\text{ V}$. | Bật mạch đệm khi lái tải, tắt khi chỉ đo bằng oscilloscope. |

> *Bảng gỡ rối đầy đủ nằm ở Phụ lục C (mục C.6).*

### 10.13.3 Lưu ý khi thiết kế mạch cho tín hiệu analog

1. **Tách đất:** Tách mặt đất tương tự (AGND) và mặt đất số (DGND), nối với nhau tại một điểm (hoặc qua hạt Ferrite Bead).
2. **Lọc nguồn $V_{\text{DDA}}$, $V_{\text{REF+}}$:** Dùng hạt Ferrite Bead, tụ gốm $100\text{ nF}$ song song tụ $10\ \mu\text{F}$ đặt sát chân chip.
3. **Lọc RC ngõ vào:** Mỗi chân analog nên có bộ lọc thông thấp RC ($R = 100\ \Omega$, $C = 1\text{ nF}$ đến $10\text{ nF}$) để giảm nhiễu cao tần. Chọn $R$ không quá lớn để không làm tăng sai số lấy mẫu.

---

## 10.14 Câu hỏi ôn tập và bài tập

> *Đáp án và gợi ý nằm ở Phụ lục B (mục B.10).*

### A. Câu hỏi trắc nghiệm

**Câu 1.** ADC 12-bit, $V_{\text{REF+}} = 3.3\text{ V}$, thanh ghi `ADC_DR` đọc được $2048$. Điện áp tại chân xấp xỉ:
- A. 0.8 V
- B. 1.2 V
- C. 1.65 V
- D. 3.3 V

**Câu 2.** $PCLK2 = 84\text{ MHz}$, `ADCPRE = 10b` (chia 6). Tần số $f_{\text{ADC}}$ là:
- A. 42 MHz
- B. 21 MHz
- C. 14 MHz
- D. 10.5 MHz

**Câu 3.** $f_{\text{ADC}} = 21\text{ MHz}$, thời gian lấy mẫu 84 chu kỳ, độ phân giải 12-bit. Thời gian chuyển đổi một mẫu là:
- A. khoảng 0.71 µs
- B. khoảng 4.57 µs
- C. khoảng 3.24 µs
- D. khoảng 23.8 µs

**Câu 4.** Nhóm kênh nào có bốn thanh ghi dữ liệu độc lập?
- A. Regular
- B. Injected
- C. Cả hai
- D. Không nhóm nào

**Câu 5.** Timer nào sau đây **không** kích hoạt được ADC?
- A. TIM2
- B. TIM3
- C. TIM6
- D. TIM8

**Câu 6.** `DAC_DOR1 = 1024`, $V_{\text{REF+}} = 3.3\text{ V}$. Điện áp ngõ ra lý tưởng là:
- A. 0.41 V
- B. 0.825 V
- C. 1.65 V
- D. 2.475 V

**Câu 7.** Cảm biến nhiệt độ nội chip đo được $V_{\text{sense}} = 0.81\text{ V}$. Nhiệt độ là bao nhiêu (dùng $V_{25} = 0.76\text{ V}$, $\text{Avg-Slope} = 2.5\text{ mV/}^\circ\text{C}$)?
- A. 25 °C
- B. 35 °C
- C. 45 °C
- D. 55 °C

**Câu 8.** Bit `BOFFx = 0` trong `DAC_CR` có nghĩa là:
- A. Tắt kênh DAC
- B. Bật mạch đệm ngõ ra
- C. Tắt mạch đệm ngõ ra
- D. Bật chế độ sóng tam giác

---

### B. Câu hỏi lý thuyết

**Câu 9.** Trình bày ba bước số hóa của ADC: lấy mẫu, lượng tử hóa, mã hóa.

**Câu 10.** Vì sao $f_{\text{ADC}}$ của STM32F407 bị giới hạn tối đa $30\text{ MHz}$? Với $PCLK2 = 84\text{ MHz}$, vì sao tối đa chọn được $21\text{ MHz}$?

**Câu 11.** Phân biệt nhóm Regular và nhóm Injected về số kênh tối đa, thanh ghi lưu kết quả và mức ưu tiên.

**Câu 12.** Khi quét đa kênh nhóm Regular, nếu không dùng DMA thì dữ liệu của các kênh đo trước bị ảnh hưởng thế nào? Nêu hai cách tránh.

**Câu 13.** Kích hoạt ADC bằng Timer TRGO có ưu điểm gì so với SWSTART? Vì sao không dùng TIM6, TIM7 làm nguồn kích hoạt ADC?

**Câu 14.** Nêu ý nghĩa và ứng dụng của $V_{\text{REFINT}}$.

**Câu 15.** Mạch đệm ngõ ra của DAC có tác dụng gì? Khi nào bật, khi nào tắt?

**Câu 16.** Trên kit F4VE, vì sao tránh dùng PA0, PA6, PA7, PB0, PB1 làm ngõ vào analog? Nêu các chân nên dùng thay thế.

---

### C. Bài tập tính toán

**Bài 1 (Quy đổi giá trị ADC sang điện áp).** ADC 12-bit, $V_{\text{REF+}} = 3.3\text{ V}$.
- a) Tính điện áp ứng với $1\text{ LSB}$.
- b) Thanh ghi `ADC_DR` đọc được $1000$. Tính điện áp tại chân ngõ vào.

**Bài 2 (LM35).** LM35 có hệ số $10\text{ mV}/^\circ\text{C}$ nối vào kênh `ADC1_IN1` (PA1), $V_{\text{REF+}} = 3.3\text{ V}$.
- a) Tính điện áp ngõ ra ở $25^\circ\text{C}$.
- b) Giá trị `ADC_DR` xấp xỉ bao nhiêu?

**Bài 3 (Thời gian chuyển đổi).** $APB2 = 84\text{ MHz}$, $\text{ADCPRE} = /4$, $T_{\text{sample}} = 56\text{ chu kỳ}$, 12-bit.
- a) Tính $f_{\text{ADC}}$ và chu kỳ $t_{\text{ADC}}$.
- b) Tính $T_{\text{conv}}$ theo micro giây.
- c) Tính tốc độ lấy mẫu tối đa theo kSPS.

**Bài 4 (Timer TRGO cho DAC).** DAC kênh 1 phát sóng sin $1\text{ kHz}$ từ bảng $N = 32\text{ mẫu}$. TIM2 có $F_{\text{TIMCLK}} = 84\text{ MHz}$.
- a) Tính $f_{\text{TRGO}}$.
- b) Tìm PSC và ARR (chọn `PSC = 0`).

**Bài 5 (Điện áp nguồn từ $V_{\text{REFINT}}$).** Đọc kênh $V_{\text{REFINT}}$ ($1.21\text{ V}$ điển hình) được `ADC_RAW = 1500`. Tính $V_{\text{DDA}}$.

**Bài 6 (Ngưỡng Analog Watchdog).** Cần cảnh báo khi điện áp ngoài khoảng $0.5\text{ V}$ đến $2.0\text{ V}$ ($V_{\text{REF+}} = 3.3\text{ V}$, 12-bit). Tìm `LowThreshold` và `HighThreshold`.

**Bài 7 (Sóng sin 50 Hz).** Phát sóng sin $50\text{ Hz}$ bằng bảng $64\text{ mẫu}$, TIM2 $84\text{ MHz}$, `PSC = 0`. Tìm $f_{\text{TRGO}}$ và ARR.

---

### D. Bài tập lập trình

**Bài L1 (DAC nối ngược vào ADC).**
Nối dây PA4 (`DAC_OUT1`) sang PA1 (`ADC1_IN1`). Nút K1 (PE3) tăng mã DAC thêm $256$, nút K0 (PE4) giảm $256$ (giới hạn $0$ đến $4095$), nút WK_UP (PA0) đặt $2048$. Đọc ADC bằng Polling và so sánh với mã DAC. Nút K0, K1 tích cực mức thấp, WK_UP tích cực mức cao.

**Bài L2 (Analog Watchdog bằng DAC).**
Giữ nối PA4 sang PA1. Cho DAC tăng dần từ $0\text{ V}$ lên $3.3\text{ V}$, mỗi $0.1\text{ V}$ cách nhau $500\text{ ms}$. Dùng Analog Watchdog với cửa sổ $1.0\text{ V}$ đến $2.5\text{ V}$ (mục 10.11.1). LED D1 (PA6) sáng khi điện áp ngoài cửa sổ, tắt khi trong cửa sổ.

**Bài L3 (Nhiệt độ và điện áp nguồn).**
Đọc nhiệt độ nội chip (mục 10.11.2) và tính $V_{\text{DDA}}$ từ $V_{\text{REFINT}}$ (mục 10.7.2). Quan sát hai giá trị bằng Live Expressions. Dùng ngón tay áp lên chip và ghi lại độ tăng nhiệt độ.

**Bài L4 (Sóng sin và kiểm tra bằng ADC).**
Phát sóng sin $1\text{ kHz}$ trên PA4 bằng DAC, TIM2 và DMA (mục 10.11.4). Nối PA4 sang PA1 và dùng ADC quét liên tục để tìm giá trị lớn nhất và nhỏ nhất trong 1000 mẫu. So sánh với biên độ lý thuyết.

---

## 10.15 Tài liệu tham khảo

1. **STMicroelectronics RM0090 Reference Manual:**
   - *Section 13: Analog-to-digital converter (ADC)* — Kiến trúc SAR 12-bit, thanh ghi `ADC_SR`, `ADC_CR1`, `ADC_CR2`, `ADC_SMPRx`, `ADC_SQRx`, `ADC_CCR`.
   - *Section 14: Digital-to-analog converter (DAC)* — Hai kênh 12-bit, thanh ghi `DAC_CR`, `DAC_DHRx`, bit `BOFFx`, phát sóng tam giác và nhiễu.
2. **STMicroelectronics Datasheet STM32F407xx (DS8626):**
   - *Mục 12-bit ADC characteristics:* $V_{\text{DDA}}$, $R_{\text{AIN}}$, $C_{\text{ADC}}$, thời gian chuyển đổi, thời gian lấy mẫu tối thiểu của cảm biến nhiệt độ và $V_{\text{REFINT}}$.
   - *Mục DAC electrical characteristics:* Trở kháng tải, thời gian thiết lập, dải ngõ ra khi bật mạch đệm.
3. **STMicroelectronics UM1725:** Hướng dẫn sử dụng thư viện STM32F4xx HAL Driver (các hàm `HAL_ADC_*`, `HAL_DAC_*`).
4. **Tài liệu kit STM32 F4VE V2.0 (STM32F407VET6):**
   - LED D1 (PA6), LED D3 (PA7); nút WK_UP (PA0), K0 (PE4), K1 (PE3).
   - Chân đã nối thiết bị: Flash W25Q16 (PB0, PB3 đến PB5), đèn nền TFT (PB1), cảm ứng TFT (PC5 và PB12 đến PB15).
5. **ARM Cortex-M4 Generic User Guide.**

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[Lab 11A: Chuyển đổi ADC đa kênh dùng DMA và phát sóng DAC](../Thuc_Hanh/Lab_11A_Chuyen_Doi_ADC_Da_Kenh_Dung_DMA_Va_Phat_Song_DAC.md)** để thực hành toàn bộ quy trình cấu hình ADC Scan Mode + DMA Circular Buffer đọc đồng thời biến trở/nguồn analog (PA1) và quang trở (PA2), rồi xuất sóng sin qua DAC (PA4) kiểm tra bằng oscilloscope.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 9: Input Capture và Đo lường Tín hiệu](Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 11: Truyền thông nối tiếp UART và USART →](Chuong_11_Truyen_Thong_Noi_Tiep_UART_Va_USART.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_10 #adc #dac #dma #analog_watchdog #sar_adc #lm35 #sinewave
