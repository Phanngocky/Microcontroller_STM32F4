> [!NAV] **HỆ THỐNG PHỤ LỤC GIÁO TRÌNH STM32F407**
> [[Chương 10 - Tích hợp Kiến thức và Kỹ thuật Debugger trong Lập trình STM32F4|← Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Phụ lục C - Sổ tay Tra cứu Lỗi và Gỡ rối Phần cứng STM32F4|Phụ lục C: Sổ tay Gỡ rối Phần cứng →]]

---

# Phụ lục B: Ngân hàng Đáp án và Hướng dẫn Giải Bài tập Giáo trình STM32F407

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung Phụ lục B:**
> Đáp án và hướng dẫn giải cho các câu hỏi, bài tập tính toán và bài tập lập trình của **Chương 01 đến Chương 10** thuộc học phần Cơ sở vi điều khiển STM32F4:
> - **B.1 – B.3:** Kiến trúc, Bus Matrix, Clock Tree (PLL 168 MHz) và C Bare-metal (con trỏ, `volatile`, mặt nạ bit).
> - **B.4 – B.6:** GPIO trên Kit F4VE, SysTick (`LOAD`), nhóm ưu tiên NVIC.
> - **B.7 – B.9:** Time-Base (`PSC`/`ARR`), PWM Servo SG90, Input Capture (tần số, Duty, xử lý tràn).
> - **B.10:** Tiêu chí chấm bài phân tích lỗi Debugger của Chương 10.
>
> Đáp án các nội dung ghép nối ngoại vi (ADC/DAC, UART, Flash, I2C, SPI, 1-Wire, DMA) đã chuyển sang bộ tài liệu học phần Ghép nối ngoại vi.

---

## B.1 Đáp án Chương 01: Kiến trúc ARM Cortex-M4 và Bus Matrix

### B.1.1 Câu hỏi lý thuyết
1. **Lõi Cortex-M4 và Khối FPU:**
   Lõi ARM Cortex-M4 kiến trúc ARMv7E-M trang bị pipeline 3 tầng (Fetch, Decode, Execute) và tập lệnh Thumb-2. Khối tính toán dấu phẩy động đơn FPU (FPv4-SP) tăng tốc các phép toán số thực `float` bằng phần cứng qua các lệnh chuyên dụng (như `VDIV.F32`, `VMUL.F32`), giảm thời gian thực thi đáng kể so với thư viện số thực phần mềm (lệnh `VMUL.F32`, `VADD.F32` khoảng 1 chu kỳ; `VDIV.F32`, `VSQRT.F32` khoảng 14 chu kỳ theo ARM DDI 0439).
2. **Kiến trúc Bus Matrix đa tầng (Multi-AHB Matrix):**
   Bus Matrix cho phép nhiều Master (lõi Cortex-M4 qua bus I, D, S; bộ điều khiển DMA1; DMA2; USB OTG) truy cập đồng thời vào các Slave khác nhau (Flash, SRAM1, SRAM2, AHB1, AHB2, APB1, APB2) mà không bị xung đột, nâng cao băng thông xử lý song song tối đa.

### B.1.2 Bài tập tính toán
3. **Bài toán địa chỉ vùng nhớ bit-band:**
   Công thức chuyển đổi địa chỉ Bit-band SRAM ($0\text{x2000 0000} \dots 0\text{x200F FFFF}$):
$$\text{Bit-Word-Addr} = \text{Var-Base} + (\text{Byte-Offset} \times 32) + (\text{Bit-Number} \times 4)$$
   Với byte tại địa chỉ `0x20000100`, bit số 5:
   - $\text{Var-Base} = 0\text{x2200 0000}$ (Vùng Bit-band alias của SRAM)
   - $\text{Byte-Offset} = 0\text{x20000100} - 0\text{x20000000} = 0\text{x100}$ ($256$ thập phân)
   - $\text{Bit-Word-Addr} = 0\text{x22000000} + (0\text{x100} \times 32) + (5 \times 4) = 0\text{x22000000} + 0\text{x2000} + 0\text{x14} = 0\text{x22002014}$.

---

## B.2 Đáp án Chương 02: Quản lý Xung nhịp Hệ thống và Khởi động

### B.2.1 Bài toán tính toán thông số PLL cấu hình SYSCLK = 168 MHz
1. **Dữ liệu đầu vào:** Thạch anh ngoài $\text{HSE} = 8\text{ MHz}$. Mục tiêu: $\text{SYSCLK} = 168\text{ MHz}$, $\text{USB/SDIO} = 48\text{ MHz}$.
2. **Tính toán các hệ số chia/nhân PLL:**
   - Bước 1: Chọn tần số ngõ vào VCO trong dải $1 \dots 2\text{ MHz}$ (RM0090 khuyến nghị $2\text{ MHz}$ để giảm jitter). Cấu hình chuẩn của giáo trình:
$$\text{PLLM} = 4 \implies f_{\text{VCO-IN}} = \frac{8\text{ MHz}}{4} = 2\text{ MHz}$$
   - Bước 2: Nhân tần số $f_{\text{VCO-OUT}}$ trong dải cho phép $192\text{ MHz} \dots 432\text{ MHz}$:
$$f_{\text{VCO-OUT}} = f_{\text{VCO-IN}} \times \text{PLLN} = 2\text{ MHz} \times 168 = 336\text{ MHz} \quad (\text{Thỏa mãn } 192 \dots 432\text{ MHz})$$
   *(Phương án `PLLM = 8`, `PLLN = 336` cho cùng kết quả và cũng hợp lệ.)*
   - Bước 3: Chia cho $\text{PLLP}$ để lấy $\text{SYSCLK} = 168\text{ MHz}$:
$$\text{PLLP} = \frac{336\text{ MHz}}{168\text{ MHz}} = 2 \quad (\text{Mã cấu hình bit } 00\text{b})$$
   - Bước 4: Chia cho $\text{PLLQ}$ để lấy xung $48\text{ MHz}$ cho USB OTG FS:
$$\text{PLLQ} = \frac{336\text{ MHz}}{48\text{ MHz}} = 7$$
3. **Các bộ chia bus ngoại vi:**
   - $\text{AHB PRESC} = /1 \implies \text{HCLK} = 168\text{ MHz}$.
   - $\text{APB1 PRESC} = /4 \implies f_{\text{PCLK1}} = 42\text{ MHz}$ (Tối đa $42\text{ MHz}$).
   - $\text{APB2 PRESC} = /2 \implies f_{\text{PCLK2}} = 84\text{ MHz}$ (Tối đa $84\text{ MHz}$).

---

## B.3 Đáp án Chương 03: Cơ sở C trong Lập trình Bare-Metal

### B.3.1 Câu hỏi con trỏ và từ khóa `volatile`
1. **Tại sao thanh ghi phần cứng bắt buộc phải khai báo `volatile`?**
   Từ khóa `volatile` báo cho trình biên dịch C (như Arm Compiler / GCC) biết giá trị của biến tại địa chỉ ô nhớ này có thể bị thay đổi bất ngờ bởi phần cứng ngoại vi mà không phụ thuộc vào các dòng lệnh mã nguồn. Trình biên dịch sẽ bị cấm tối ưu hóa (không lưu biến tạm vào thanh ghi lõi R0-R12), bắt buộc mỗi lần đọc/ghi phải truy xuất trực tiếp vào ô nhớ bộ nhớ bus.
2. **Kỹ thuật thao tác bitmask an toàn:**
   - Bật bit thứ $n$: `REG |= (1U << n);`
   - Xóa bit thứ $n$: `REG &= ~(1U << n);`
   - Đảo trạng thái bit thứ $n$: `REG ^= (1U << n);`
   - Kiểm tra bit thứ $n$: `if (REG & (1U << n)) { ... }`

---

## B.4 Đáp án Chương 04: Cổng Vào Ra Đa Năng GPIO

### B.4.1 Bảng phân tích trạng thái nút nhấn và LED trên Kit F4VE
###### Bảng B.1: Tóm tắt logic điều khiển ngoại vi Onboard Kit STM32F407VET6
| Ngoại vi Onboard | Chân MCU | Kiểu mạch phần cứng | Mức logic tác động | Cấu hình thanh ghi PUPDR |
| :--- | :---: | :--- | :---: | :--- |
| **LED D1** | `PA6` | Cực âm nối PA6, cực dương qua trở lên $3.3\text{V}$ (Current Sink) | **Mức 0 (Active-LOW)** | Không cần kéo trở nội (`PUPDR = 00b`) |
| **LED D3** | `PA7` | Cực âm nối PA7, cực dương qua trở lên $3.3\text{V}$ (Current Sink) | **Mức 0 (Active-LOW)** | Không cần kéo trở nội (`PUPDR = 00b`) |
| **Nút WK_UP** | `PA0` | Nút bấm nối lên $3.3\text{V}$, nhả nút thả nổi | **Mức 1 (Active-HIGH)** | Bắt buộc kéo trở xuống đất (`PUPDR = 10b` Pull-down) |
| **Nút K0** | `PE4` | Nút bấm nối xuống Mass GND, nhả nút thả nổi | **Mức 0 (Active-LOW)** | Bắt buộc kéo trở lên nguồn (`PUPDR = 01b` Pull-up) |
| **Nút K1** | `PE3` | Nút bấm nối xuống Mass GND, nhả nút thả nổi | **Mức 0 (Active-LOW)** | Bắt buộc kéo trở lên nguồn (`PUPDR = 01b` Pull-up) |

---

## B.5 Đáp án Chương 05: Bộ Định thời SysTick

### B.5.1 Tính toán thanh ghi `LOAD`
Tần số hệ thống $\text{HCLK} = 168\text{ MHz}$. Nguồn clock SysTick chọn lõi CPU (`CLKSOURCE = 1`).
1. **Chu kỳ ngắt $1\text{ ms}$ ($1000\text{ Hz}$):**
$$\text{LOAD} = (168\text{ MHz} \times 0.001\text{ s}) - 1 = 168000 - 1 = 167999 \quad (\text{0x2903F})$$
2. **Chu kỳ ngắt $1\ \mu\text{s}$ ($1\text{ MHz}$):**
$$\text{LOAD} = (168\text{ MHz} \times 10^{-6}\text{ s}) - 1 = 168 - 1 = 167 \quad (\text{0xA7})$$

---

## B.6 Đáp án Chương 06: Bộ Quản lý Ngắt NVIC và EXTI

### B.6.1 Cơ chế chia nhóm độ ưu tiên `NVIC_PriorityGroup_4`
Trong nhóm `NVIC_PriorityGroup_4` (quy chuẩn khuyến nghị cho hệ thống Cortex-M4 và FreeRTOS):
- Toàn bộ 4 bit trong thanh ghi `IPR` được dùng làm **Preemption Priority** ($0 \dots 15$).
- Số bit dành cho Sub-priority là **0 bit**.
- Số giá trị ưu tiên càng nhỏ thì mức độ ưu tiên càng cao (mức 0 là ưu tiên cao nhất, mức 15 là thấp nhất).
- Ngắt có **giá trị số** Preemption Priority nhỏ hơn (mức ưu tiên cao hơn) mới chen ngang được ngắt đang thực thi; hai ngắt cùng giá trị Preemption không lồng nhau.

---

## B.7 Đáp án Chương 07: Bộ Định thời Timers Cơ bản và Đa năng

### B.7.1 Tính toán thông số định thời chu kỳ 1 giây ($1\text{ Hz}$)
- Tần số Timer clock trên APB1: $f_{\text{TIM-CLK}} = 42\text{ MHz} \times 2 = 84\text{ MHz}$.
- Công thức chu kỳ ngắt tràn Update Event:
$$T_{\text{UEV}} = \frac{(\text{PSC} + 1) \times (\text{ARR} + 1)}{f_{\text{TIM-CLK}}}$$
- Chọn $\text{PSC} = 8399 \implies \text{PSC} + 1 = 8400$:
  Tần số đếm của bộ đếm là:
$$f_{\text{CNT}} = \frac{84\text{ MHz}}{8400} = 10\text{ kHz} \quad (T_{\text{tick}} = 100\ \mu\text{s})$$
- Để đạt chu kỳ $1.0\text{ giây}$:
$$\text{ARR} + 1 = 1.0\text{ s} \times 10\text{ kHz} = 10000 \implies \text{ARR} = 9999$$

---

## B.8 Đáp án Chương 08: Điều Chế Độ Rộng Xung PWM

### B.8.1 Điều khiển động cơ Servo SG90 ($50\text{ Hz}$, $T = 20\text{ ms}$)
1. **Tính `PSC` và `ARR` cho Timer chạy ở tần số $84\text{ MHz}$:**
   - Chọn tần số đếm bộ đếm $f_{\text{CNT}} = 1\text{ MHz}$ ($1\ \mu\text{s}/\text{tick}$):
$$\text{PSC} = \frac{84\text{ MHz}}{1\text{ MHz}} - 1 = 84 - 1 = 83$$
   - Chu kỳ PWM $T = 20\text{ ms} = 20000\ \mu\text{s}$:
$$\text{ARR} = 20000 - 1 = 19999$$
2. **Tính toán giá trị thanh ghi `CCR` điều khiển góc quay:**
   - Góc $0^\circ$ (Độ rộng xung $1.0\text{ ms} = 1000\ \mu\text{s}$): $\text{CCR} = 1000$.
   - Góc $90^\circ$ (Độ rộng xung $1.5\text{ ms} = 1500\ \mu\text{s}$): $\text{CCR} = 1500$.
   - Góc $180^\circ$ (Độ rộng xung $2.0\text{ ms} = 2000\ \mu\text{s}$): $\text{CCR} = 2000$.

---

## B.9 Đáp án Chương 09: Input Capture và Đo lường Tín hiệu

### B.9.1 Tính tần số, chu kỳ và Duty Cycle từ giá trị chụp
`TIM3` chạy với $f_{\text{CNT}} = \frac{84\text{ MHz}}{83 + 1} = 1\text{ MHz}$ ($1\ \mu\text{s}/\text{tick}$), `ARR = 0xFFFF`. Ba lần chụp liên tiếp: sườn lên $C_1 = 1200$, sườn xuống $C_2 = 1450$, sườn lên kế tiếp $C_3 = 2200$.
- Chu kỳ: $\Delta N = C_3 - C_1 = 1000 \text{ tick} \Rightarrow T = 1000\ \mu\text{s}$, $f = 1\text{ kHz}$.
- Độ rộng mức cao: $C_2 - C_1 = 250\ \mu\text{s} \Rightarrow \text{Duty} = 250/1000 = 25\%$.

### B.9.2 Xử lý khi bộ đếm tràn giữa hai lần chụp
Nếu $C_1 = 65000$ và $C_3 = 464$ (bộ đếm đã quay vòng qua `0xFFFF`), dùng phép trừ không dấu 16-bit:
$$\Delta N = (uint16\_t)(C_3 - C_1) = (464 - 65000) \bmod 65536 = 1000$$
Cách này chỉ đúng khi chu kỳ tín hiệu nhỏ hơn $65\,536$ tick ($\approx 65{,}5\text{ ms}$ ở $1\text{ MHz}$); tín hiệu chậm hơn phải tăng `PSC` hoặc đếm thêm số lần tràn bằng ngắt Update.

---

## B.10 Đáp án Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger

Đáp án trắc nghiệm nhanh của Chương 10 nằm tại Mục 10.9.1 của chương. Phần dưới đây hướng dẫn cách chấm các bài cài lỗi `DBG-01–DBG-08` theo mẫu báo cáo 7 mục (Mục 10.7.6).

### B.10.1 Tiêu chí chấm một bài phân tích lỗi Debugger
1. **Mô tả triệu chứng** đúng hiện tượng quan sát được trên kit (LED, PWM, phản hồi nút nhấn), không suy đoán nguyên nhân ngay ở bước này.
2. **Giả thuyết** gắn với một khối phần cứng hoặc một thanh ghi cụ thể (ví dụ: chưa bật `RCC_APB1ENR.TIM3EN`, `CCER.CC1E = 0`, `EXTI->PR` không được xóa).
3. **Bằng chứng Debugger**: ảnh chụp SFRs/Watch/Call Stack chứng minh hoặc bác bỏ giả thuyết.
4. **Sửa lỗi tối thiểu** và **kiểm chứng lại** trên kit; chỉ ra vì sao lỗi không tái diễn.

### B.10.2 Ví dụ: PWM không xuất ra chân `PA6`
- Kiểm tra theo thứ tự đường tín hiệu: `RCC` (clock `GPIOA`, `TIM3`) → `GPIOA->MODER` (`10b` = AF) và `AFR[0]` (`AF2`) → `TIM3->CCMR1.OC1M` (`110b`) → `TIM3->CCER.CC1E = 1` → `TIM3->CR1.CEN = 1` → `CCR1` nằm trong khoảng `0 < CCR1 <= ARR`.
- Thanh ghi đầu tiên trong chuỗi có giá trị sai là nguyên nhân gốc; các thanh ghi phía sau không cần sửa.

---

> [!NAV] **HỆ THỐNG PHỤ LỤC GIÁO TRÌNH STM32F407**
> [[Chương 10 - Tích hợp Kiến thức và Kỹ thuật Debugger trong Lập trình STM32F4|← Chương 10: Tích hợp Kiến thức và Kỹ thuật Debugger]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Phụ lục C - Sổ tay Tra cứu Lỗi và Gỡ rối Phần cứng STM32F4|Phụ lục C: Sổ tay Gỡ rối Phần cứng →]]
