> **HỆ THỐNG PHỤ LỤC GIÁO TRÌNH STM32F407**
> [← Phụ lục B: Ngân hàng Đáp án & Giải bài tập](Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 00: Lời nói đầu →](00_Phan_Mo_Dau.md)

---

# Phụ lục C: Sổ tay Tra cứu Lỗi, Chẩn đoán và Gỡ rối Phần cứng STM32F407

> [!NOTE]
> **Tóm tắt nội dung Phụ lục C:**
> Cuốn sổ tay tra cứu cung cấp bảng tổng hợp chẩn đoán lỗi, cơ chế gốc rễ (Root Cause) và giải pháp khắc phục triệt để cho toàn bộ các sự cố kinh điển phát sinh trong quá trình thiết kế, lập trình và thực hành trên kit vi điều khiển STM32F407VET6:
> - **Nhóm 1 (Khởi động, Lõi và Bộ nhớ):** Sự cố mạch nạp ST-Link "No target connected", cấu hình chân BOOT0/BOOT1, chẩn đoán nguyên nhân sập hệ thống `HardFault_Handler` và phân tích Stack Trace.
> - **Nhóm 2 (Xung nhịp, GPIO và Ngắt):** Treo vòng lặp chờ thạch anh ngoài HSE, cấp nhầm clock, xung đột ngõ ra Push-Pull gây sụt áp nguồn, hiện tượng hàm `HAL_Delay()` bị treo vĩnh viễn trong ngắt ISR và bão hòa ngắt ngoại vi EXTI.
> - **Nhóm 3 (Định thời, PWM và DMA):** Lỗi tần số Timer do hiểu sai bộ nhân xung APB Prescaler, lỗi kênh bổ sung không phát PWM do thiếu cờ `MOE`, lỗi căn lề dữ liệu DMA và tràn bộ đệm FIFO.
> - **Nhóm 4 (Chuyển đổi Tương tự và Giao tiếp Nối tiếp):** Sai số ADC do nội trở nguồn đo quá lớn, lỗi Baudrate và cờ tràn `ORE` trên UART, hiện tượng khóa cứng bus I2C (Bus Lock-up) và cờ `BUSY` kẹt do lỗi phần cứng Errata, xung đột chân SPI1 với LED onboard và sai lệch thời gian khe bit 1-Wire.

---

## C.1 Quy trình chẩn đoán sự cố 5 bước chuẩn công nghiệp

Khi một hệ thống nhúng STM32F407 không hoạt động như mong muốn, kỹ sư cần tuân thủ quy trình chẩn đoán tuần tự 5 bước thay vì nạp code thử sai ngẫu nhiên:

```
  [ Bước 1: Đo kiểm Điện áp Nguồn ]
           |  (VCC = 3.25V - 3.35V, VDD_A ổn định, không sụt áp)
           v
  [ Bước 2: Kiểm tra Xung nhịp và Trạng thái Chân Reset ]
           |  (Chân NRST = 3.3V, Dao động thạch anh HSE 8 MHz trên OSC_IN/OUT)
           v
  [ Bước 3: Kiểm tra Kết nối Gỡ rối SWD (ST-Link / J-Link) ]
           |  (SWDIO/SWCLK thông suốt, nhận diện đúng Device ID: 0x10016413)
           v
  [ Bước 4: Chẩn đoán Trạng thái Lõi CPU (Run / Halt / HardFault) ]
           |  (CPU có chạy vào main() hay rơi vào vòng lặp vô tận Default_Handler)
           v
  [ Bước 5: Kiểm tra Thanh ghi Ngoại vi qua Trình giám sát Peripheral Registers ]
              (Xung clock ngoại vi đã bật chưa? Cờ ngắt đã xóa chưa? Chân AF đúng chưa?)
```

---

## C.2 Bảng tra cứu sự cố Khởi động, Mạch nạp và Lõi Cortex-M4

###### Bảng C.1: Bảng tra cứu lỗi Khởi động, Mạch nạp ST-Link và Lỗi sập hệ thống lõi
| STT | Triệu chứng lỗi | Cơ chế gốc rễ (Root Cause) | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | Mạch nạp báo "No target connected" hoặc "ST-Link error" | Chân nạp SWDIO (PA13) hoặc SWCLK (PA14) bị code cũ cấu hình lại thành GPIO thường; hoặc chân NRST bị kéo thấp; hoặc dây nạp quá dài/lỏng mass. | Chọn chế độ nạp **"Connect under Reset"** trong STM32CubeProgrammer/Keil MDK; giữ nút RESET trên bo mạch, bấm nạp code rồi nhả tay ra. Tuyệt đối không tái định nghĩa PA13/PA14 làm GPIO trong mã nguồn. |
| **2** | Nạp code thành công nhưng rút cáp cắm lại thì chip không chạy | Chân **BOOT0** đang nối lên mức 1 ($3.3\text{V}$) khiến chip luôn khởi động vào bộ nhớ nạp hệ thống System Memory (chờ nạp qua UART) thay vì chạy code trong User Flash. | Cắm lại jumper trên kit: **Nối chân BOOT0 xuống Mass GND** (mức 0) để chip tự động khởi động từ bộ nhớ User Flash (`0x08000000`). |
| **3** | Chương trình lập tức nhảy vào hàm `HardFault_Handler` và treo cứng | Truy xuất con trỏ rỗng (`NULL`), truy cập ô nhớ không tồn tại, hoặc truy xuất dữ liệu 32-bit tại địa chỉ không chia hết cho 4 (Unaligned memory access). | Bật cửa sổ **Call Stack + Registers** trong Debugger: Đọc thanh ghi `CFSR` (Configurable Fault Status Register) và `BFAR` (BusFault Address Register) để xác định chính xác địa chỉ dòng lệnh gây lỗi. |
| **4** | Hệ thống chạy một lúc thì sập HardFault bất ngờ | Tràn ngăn xếp (Stack Overflow) do khai báo mảng dữ liệu cục bộ quá lớn trong hàm (như `uint8_t buf[4096];`), hoặc hàm đệ quy sâu vô tận. | Tăng dung lượng `Stack_Size` trong tệp `startup_stm32f407xx.s` (mặc định 1KB lên 2KB/4KB), hoặc chuyển các mảng dung lượng lớn sang biến toàn cục (Static/Global) nằm trong vùng nhớ `.bss`. |
| **5** | Code biên dịch không lỗi nhưng không thực thi được các lệnh tính số thực FPU | Chưa kích hoạt khối đồng xử lý toán học FPU (CP10 và CP11) trong thanh ghi `SCB->CPACR` trước khi gọi lệnh FPU. | Bổ sung đoạn mã kích hoạt FPU ở đầu hàm khởi tạo: `SCB->CPACR \|= ((3UL << 10*2) \| (3UL << 11*2)); __DSB(); __ISB();` (Hàm `SystemInit()` chuẩn của CMSIS luôn có sẵn đoạn này). |

---

## C.3 Bảng tra cứu sự cố Cây Xung nhịp RCC và Quản lý Nguồn

###### Bảng C.2: Bảng tra cứu lỗi Khối quản lý xung nhịp hệ thống (RCC)
| STT | Triệu chứng lỗi | Cơ chế gốc rễ (Root Cause) | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | Chương trình bị treo ở vòng lặp `while (!(RCC->CR & RCC_CR_HSERDY))` | Mạch dao động thạch anh ngoài $8\text{ MHz}$ bị hỏng, mất 2 tụ gốm lọc mass ($22\text{ pF}$), hoặc chip bị cấu hình nhầm sang chế độ Bypass Clock. | Kiểm tra bằng máy hiện sóng tại 2 chân OSC_IN/OUT. Nếu thạch anh không dao động, kiểm tra hàn lại tụ gốm hoặc tạm thời cấu hình chạy bằng nguồn dao động nội HSI ($16\text{ MHz}$) để kiểm tra chip. |
| **2** | Cấu hình SYSCLK 168 MHz nhưng CPU chạy chậm hơn thực tế 3-4 lần | Định nghĩa sai tần số `HSE_VALUE` trong cấu hình biên dịch (mặc định trong một số thư viện ST là $25\text{ MHz}$ thay vì $8\text{ MHz}$ của kit F4VE). | Vào mục C/C++ Preprocessor Symbols của IDE: Khai báo lại giá trị chuẩn xác `HSE_VALUE=8000000`. |
| **3** | Chip bị treo sập nguồn khi tăng tốc độ từ 16 MHz lên 168 MHz | Chưa tăng số chu kỳ chờ đọc Flash (Flash Latency) và chưa kích hoạt bộ ổn áp nội ở chế độ Over-drive tương ứng với điện áp $3.3\text{V}$. | Trước khi chuyển đổi nguồn xung nhịp sang PLL, bắt buộc cài đặt số chu kỳ chờ trong thanh ghi `FLASH->ACR`: `FLASH_ACR_LATENCY_5WS` (5 chu kỳ chờ cho dải $150-168\text{ MHz}$). |

---

## C.4 Bảng tra cứu sự cố Cổng GPIO và Ngoại vi Cơ bản

###### Bảng C.3: Bảng tra cứu lỗi GPIO và Nút bấm trên Kit F4VE
| STT | Triệu chứng lỗi | Cơ chế gốc rễ (Root Cause) | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | Xuất mức 1 ra chân PA6/PA7 nhưng đèn LED D1/D3 không sáng | Mạch đèn LED onboard trên Kit F4VE được thiết kế theo kiểu **Active-LOW** (Cực âm nối chân chip, cực dương nối lên nguồn qua điện trở). | Xuất mức logic 0 (`RESET`) để bật sáng đèn LED; xuất mức logic 1 (`SET`) để tắt đèn LED. |
| **2** | Nút bấm K0 (PE4) / K1 (PE3) đọc trạng thái bị chập chờn, tự nhảy số | Chân nút bấm bị thả nổi (Floating), không có điện trở kéo mức logic khi nhả nút. | Cấu hình thanh ghi `PUPDR` ở chế độ **Pull-up** (kéo trở lên nguồn) cho PE4/PE3 vì nút bấm khi nhấn sẽ nối chân xuống Mass GND. |
| **3** | Đọc nút bấm bị nhảy hàng chục lần chỉ sau 1 lần nhấn | Hiện tượng dội phím cơ khí (Mechanical Contact Bounce) phát sinh chuỗi xung răng cưa kéo dài $5 - 20\text{ ms}$. | Áp dụng thuật toán chống dội phím phần mềm (Software Debouncing): Sau khi phát hiện nút đổi mức logic, chờ trễ $20\text{ ms}$ rồi đọc lại xác nhận lần hai trước khi kích hoạt tác vụ. |
| **4** | Module ngoại vi không nhận tín hiệu từ chân Alternate Function | Quên cấu hình mã chức năng thay thế vào thanh ghi `AFRL` hoặc `AFRH`, hoặc quên cấp xung nhịp cho ngoại vi đích. | Tra cứu Table 9 trong Datasheet để lấy đúng mã AF (ví dụ AF7 cho USART1, AF4 cho I2C1, AF5 cho SPI2) và ghi chính xác vào trường 4-bit tương ứng trong `AFR[0]` hoặc `AFR[1]`. |

---

## C.5 Bảng tra cứu sự cố Ngắt NVIC, SysTick và Định thời Timer

###### Bảng C.4: Bảng tra cứu lỗi Ngắt, SysTick và Bộ định thời Timers
| STT | Triệu chứng lỗi | Cơ chế gốc rễ (Root Cause) | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | Gọi hàm `HAL_Delay()` bên trong hàm xử lý ngắt ISR khiến hệ thống bị treo cứng | Mức ưu tiên ngắt của SysTick mặc định là mức thấp nhất ($15$), trong khi ngắt ISR hiện tại có độ ưu tiên cao hơn ($0 \dots 14$). Hàm `HAL_Delay()` chờ biến `uwTick` tăng trong ngắt SysTick, nhưng SysTick không thể chen ngang ISR hiện tại. | **Quy tắc vàng:** Tuyệt đối không gọi `HAL_Delay()` bên trong ISR. Nếu bắt buộc phải dùng, phải nâng mức ưu tiên của SysTick lên mức 0 bằng hàm `HAL_NVIC_SetPriority(SysTick_IRQn, 0, 0)`. |
| **2** | Ngắt ngoài EXTI chỉ kích hoạt đúng 1 lần đầu tiên rồi im bặt | Hàm phục vụ ngắt `EXTI0_IRQHandler()` quên xóa cờ báo ngắt trong thanh ghi `EXTI->PR`. | Bắt buộc ghi bit 1 vào thanh ghi `EXTI->PR` để xóa cờ trước khi thoát ngắt: `EXTI->PR = (1U << line);` (Lưu ý: cơ chế rc_w1 - ghi 1 để xóa). |
| **3** | Timer chạy nhanh gấp đôi hoặc chậm một nửa so với công thức lý thuyết | Hiểu sai quy tắc nhân xung Timer trên bus APB: Khi bộ chia APB Prescaler khác $/1$, xung cấp cho Timer bằng tần số bus nhân đôi ($f_ {\text{PCLK}} \times 2$). | Với hệ thống 168 MHz: Tần số Timer trên APB1 luôn là $84\text{ MHz}$ (dù bus APB1 là 42 MHz); Tần số Timer trên APB2 luôn là $168\text{ MHz}$ (dù bus APB2 là 84 MHz). |
| **4** | Timer 1 / Timer 8 không xuất xung PWM ra chân dù đã cấu hình đầy đủ `CCR` | TIM1 và TIM8 là Advanced Control Timers, yêu cầu phải bật bit cho phép ngõ ra chính (Main Output Enable - `MOE`) trong thanh ghi `BDTR`. | Bổ sung lệnh kích hoạt ngõ ra: `TIM1->BDTR \|= TIM_BDTR_MOE;` hoặc gọi hàm thư viện `HAL_TIM_PWM_Start()`. |

---

## C.6 Bảng tra cứu sự cố Bộ điều khiển DMA và Bộ chuyển đổi ADC/DAC

###### Bảng C.5: Bảng tra cứu lỗi Ngoại vi DMA, ADC và DAC
| STT | Triệu chứng lỗi | Cơ chế gốc rễ (Root Cause) | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | DMA không truyền dữ liệu và xuất hiện cờ lỗi truyền `TEIF` | Xung đột kích thước dữ liệu (MSize khác PSize khi không bật chế độ FIFO), hoặc địa chỉ ô nhớ vi phạm vùng bảo vệ bộ nhớ. | Cấu hình kích thước dữ liệu bộ nhớ `MSIZE` và ngoại vi `PSIZE` đồng nhất (cùng 8-bit, 16-bit hoặc 32-bit); bảo đảm con trỏ bộ nhớ nằm trong không gian RAM hợp lệ (`0x20000000`). |
| **2** | ADC đọc giá trị bị sai lệch lớn khi đo nguồn có nội trở cao ($> 10\text{ k}\Omega$) | Thời gian lấy mẫu (Sampling Time) quá ngắn, tụ điện lấy mẫu nội vi của ADC ($C_ {\text{ADC}} \approx 4\text{ pF}$) không kịp nạp đầy điện áp tín hiệu trước khi chuyển đổi. | Tăng thời gian lấy mẫu trong thanh ghi `ADC_SMPR` lên mức cao nhất: **480 chu kỳ ADC** (`SMP[2:0] = 111b`), hoặc lắp thêm tầng đệm khuếch đại thuật toán (Op-Amp Buffer) trước chân vào ADC. |
| **3** | Điện áp ngõ ra DAC bị sụt giảm nghiêm trọng khi nối tải | Tầng đệm ngõ ra của DAC (Output Buffer) bị tắt, trở kháng ngõ ra của DAC rất lớn khiến dòng tải làm sụt áp. | Kích hoạt bit `BOFF1 = 0` (Buffer ON) trong thanh ghi `DAC_CR` để bật tầng đệm công suất nội vi của chip. |

---

## C.7 Bảng tra cứu sự cố Giao tiếp Nối tiếp (UART, I2C, SPI, 1-Wire)

###### Bảng C.6: Bảng tra cứu lỗi các chuẩn truyền thông nối tiếp công nghiệp
| Chuẩn giao tiếp | Triệu chứng lỗi điển hình | Nguyên nhân cốt lõi | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **UART** | Nhận chuỗi ký tự rác, hình quả trám hoặc lỗi dấu hỏi (?) | Sai lệch tốc độ Baudrate do chọn sai nguồn clock (APB1 42 MHz vs APB2 84 MHz), hoặc sai cấu hình Parity/Stop bit, hoặc chưa nối chung Mass GND. | Tính toán lại `BRR` theo đúng bus ngoại vi (USART1/6 thuộc APB2, USART2/3 thuộc APB1); bắt buộc nối dây GND giữa kit và mạch chuyển đổi USB-TTL. |
| **UART** | Bị mất ký tự khi nhận chùm dữ liệu dài tốc độ cao | Xuất hiện cờ lỗi tràn `ORE` (Overrun Error) do CPU xử lý ngắt nhận chậm hơn tốc độ dữ liệu đổ về từ thanh ghi `DR`. | Đọc thanh ghi `SR` rồi đọc `DR` để xóa cờ `ORE`; chuyển sang sử dụng mô hình **Ngắt UART kết hợp Bộ đệm vòng Ring Buffer** hoặc dùng **DMA Circular Mode**. |
| **I2C** | Bus bị khóa cứng vĩnh viễn, chân SDA luôn ở mức $0\text{V}$ | Slave bị ngắt nguồn giữa chừng khi đang kéo SDA xuống 0 để gửi dữ liệu; Master khởi động lại không thể phát cờ START. | Áp dụng thuật toán **Bus Recovery 9-Clock**: Tạm chuyển SCL sang GPIO xuất 9 xung để Slave đẩy hết dữ liệu nhả SDA, sau đó phát STOP và tái khởi tạo ngoại vi. |
| **I2C** | Hàm HAL luôn trả về lỗi `HAL_BUSY` sau khi Reset mềm | Lỗi phần cứng Errata ES0182: Khối logic I2C bị kẹt trạng thái bận khi Reset vi điều khiển mà các chân chưa ổn định. | Thực hiện Software Reset khối I2C qua bit `SWRST` trong thanh ghi `I2C_CR1` trước khi cấu hình các thanh ghi ngoại vi. |
| **SPI** | Chân LED D1 (PA6) bị nhấp nháy loạn xạ khi truyền dữ liệu SPI | Lập trình viên vô tình kích hoạt SPI1 trên chân mặc định PA5/PA6/PA7 dẫn tới tranh chấp tài nguyên với LED onboard. | **Quy chuẩn giáo trình:** Chuyển toàn bộ ứng dụng sang ngoại vi **SPI2 trên các chân PB12 (CS), PB13 (SCK), PB14 (MISO), PB15 (MOSI)**. |
| **SPI** | Đọc dữ liệu từ Slave luôn nhận được giá trị rác hoặc giá trị của byte trước đó | Master không phát Dummy Byte (`0xFF`) khi đọc, hoặc chưa chờ cờ bận `BSY = 0` trước khi kéo chân CS lên mức Cao. | Trong giao tiếp SPI Full-Duplex, muốn đọc dữ liệu bắt buộc phải ghi 1 byte giả vào `DR`; chỉ được nâng chân CS lên mức 1 khi cờ `BSY` đã về 0. |
| **1-Wire** | Cảm biến DS18B20 luôn trả về giá trị cố định đúng bằng $85.0^\circ\text{C}$ | Giá trị $85^\circ\text{C}$ là dữ liệu khởi tạo mặc định của chip. Master đọc dữ liệu ngay lập tức mà không chờ đủ $750\text{ ms}$ sau lệnh đo `0x44`. | Chèn thời gian chờ chuyển đổi ADC tối thiểu $750\text{ ms}$ (ở độ phân giải 12-bit) giữa lệnh `Convert T (0x44)` và lệnh `Read Scratchpad (0xBE)`. |
| **1-Wire** | Dữ liệu nhiệt độ thỉnh thoảng bị nhảy vọt bất thường hoặc sai CRC | Các khe thời gian micro-giây bị kéo dài do ngắt hệ thống (SysTick, UART) xen ngang giữa chừng. | Đặt đoạn mã thao tác khe bit trong khối khóa ngắt nguyên tử: `uint32_t p = __get_PRIMASK(); __disable_irq(); ... __set_PRIMASK(p);`. |

---

> **HỆ THỐNG PHỤ LỤC GIÁO TRÌNH STM32F407**
> [← Phụ lục B: Ngân hàng Đáp án & Giải bài tập](Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 00: Lời nói đầu →](00_Phan_Mo_Dau.md)
