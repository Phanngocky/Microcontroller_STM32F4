> [!NAV] **HỆ THỐNG PHỤ LỤC GIÁO TRÌNH STM32F407**
> [[Phụ lục B - Ngân hàng Đáp án và Hướng dẫn Giải bài tập|← Phụ lục B: Ngân hàng Đáp án & Giải bài tập]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 00 - Lời nói đầu và Khung đề cương chi tiết|Chương 00: Lời nói đầu →]]

---

# Phụ lục C: Sổ tay Tra cứu Lỗi, Chẩn đoán và Gỡ rối Phần cứng STM32F407

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung Phụ lục C:**
> Sổ tay tra cứu triệu chứng – nguyên nhân gốc – cách xử lý cho các sự cố thuộc phạm vi học phần Cơ sở vi điều khiển STM32F4 trên Kit F4VE:
> - **C.1 – C.3:** Quy trình chẩn đoán 5 bước; khởi động, mạch nạp ST-Link, HardFault; Clock Tree và RCC.
> - **C.4 – C.5:** GPIO, nút nhấn; NVIC/EXTI, SysTick và Timer.
> - **C.6 – C.7:** Output Compare/PWM/Input Capture; lỗi khi sử dụng Debugger.
>
> Các sự cố DMA, ADC/DAC, UART, I2C, SPI, 1-Wire đã chuyển sang bộ tài liệu học phần Ghép nối ngoại vi.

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
| **2** | Cấu hình SYSCLK 168 MHz nhưng `HAL_Delay()`/SysTick và mọi phép tính thời gian sai khoảng 3 lần | Định nghĩa sai tần số `HSE_VALUE` trong cấu hình biên dịch (mặc định trong một số thư viện ST là $25\text{ MHz}$ thay vì $8\text{ MHz}$ của kit F4VE). | Vào mục C/C++ Preprocessor Symbols của IDE: Khai báo lại giá trị chuẩn xác `HSE_VALUE=8000000`. |
| **3** | Chip bị treo sập nguồn khi tăng tốc độ từ 16 MHz lên 168 MHz | Chưa tăng số chu kỳ chờ đọc Flash (Flash Latency) và chưa đặt bộ ổn áp nội ở `Scale 1` (`PWR_CR.VOS = 1`, bắt buộc với tần số trên 144 MHz ở STM32F407; dòng F407 không có chế độ Over-drive như F42x/F43x). | Trước khi chuyển đổi nguồn xung nhịp sang PLL, bắt buộc cài đặt số chu kỳ chờ trong thanh ghi `FLASH->ACR`: `FLASH_ACR_LATENCY_5WS` (5 chu kỳ chờ cho dải $150-168\text{ MHz}$). |

---

## C.4 Bảng tra cứu sự cố Cổng GPIO và Ngoại vi Cơ bản

###### Bảng C.3: Bảng tra cứu lỗi GPIO và Nút bấm trên Kit F4VE
| STT | Triệu chứng lỗi | Cơ chế gốc rễ (Root Cause) | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | Xuất mức 1 ra chân PA6/PA7 nhưng đèn LED D1/D3 không sáng | Mạch đèn LED onboard trên Kit F4VE được thiết kế theo kiểu **Active-LOW** (Cực âm nối chân chip, cực dương nối lên nguồn qua điện trở). | Xuất mức logic 0 (`RESET`) để bật sáng đèn LED; xuất mức logic 1 (`SET`) để tắt đèn LED. |
| **2** | Nút bấm K0 (PE4) / K1 (PE3) đọc trạng thái bị chập chờn, tự nhảy số | Chân nút bấm bị thả nổi (Floating), không có điện trở kéo mức logic khi nhả nút. | Cấu hình thanh ghi `PUPDR` ở chế độ **Pull-up** (kéo trở lên nguồn) cho PE4/PE3 vì nút bấm khi nhấn sẽ nối chân xuống Mass GND. |
| **3** | Đọc nút bấm bị nhảy hàng chục lần chỉ sau 1 lần nhấn | Hiện tượng dội phím cơ khí (Mechanical Contact Bounce) phát sinh chuỗi xung răng cưa kéo dài $5 - 20\text{ ms}$. | Áp dụng thuật toán chống dội phím phần mềm (Software Debouncing): Sau khi phát hiện nút đổi mức logic, chờ trễ $20\text{ ms}$ rồi đọc lại xác nhận lần hai trước khi kích hoạt tác vụ. |
| **4** | Module ngoại vi không nhận tín hiệu từ chân Alternate Function | Quên cấu hình mã chức năng thay thế vào thanh ghi `AFRL` hoặc `AFRH`, hoặc quên cấp xung nhịp cho ngoại vi đích. | Tra cứu bảng Alternate Function trong Datasheet STM32F407xx để lấy đúng mã AF (ví dụ `AF1` cho `TIM2`, `AF2` cho `TIM3/TIM4`, `AF3` cho `TIM8`) và ghi chính xác vào trường 4-bit tương ứng trong `AFR[0]` hoặc `AFR[1]`. |

---

## C.5 Bảng tra cứu sự cố Ngắt NVIC, SysTick và Định thời Timer

###### Bảng C.4: Bảng tra cứu lỗi Ngắt, SysTick và Bộ định thời Timers
| STT | Triệu chứng lỗi | Cơ chế gốc rễ (Root Cause) | Biện pháp xử lý triệt để |
| :---: | :--- | :--- | :--- |
| **1** | Gọi hàm `HAL_Delay()` bên trong hàm xử lý ngắt ISR khiến hệ thống bị treo cứng | Mức ưu tiên ngắt của SysTick mặc định là mức thấp nhất ($15$), trong khi ngắt ISR hiện tại có độ ưu tiên cao hơn ($0 \dots 14$). Hàm `HAL_Delay()` chờ biến `uwTick` tăng trong ngắt SysTick, nhưng SysTick không thể chen ngang ISR hiện tại. | **Quy tắc vàng:** Tuyệt đối không gọi `HAL_Delay()` bên trong ISR. Ghi nhận sự kiện bằng cờ trong ISR và xử lý thời gian trong `main()` (Chương 6). Việc nâng ưu tiên SysTick chỉ là giải pháp tình thế, không khuyến khích. |
| **2** | Ngắt ngoài EXTI chỉ kích hoạt đúng 1 lần đầu tiên rồi im bặt | Hàm phục vụ ngắt `EXTI0_IRQHandler()` quên xóa cờ báo ngắt trong thanh ghi `EXTI->PR`. | Bắt buộc ghi bit 1 vào thanh ghi `EXTI->PR` để xóa cờ trước khi thoát ngắt: `EXTI->PR = (1U << line);` (Lưu ý: cơ chế rc_w1 - ghi 1 để xóa). |
| **3** | Timer chạy nhanh gấp đôi hoặc chậm một nửa so với công thức lý thuyết | Hiểu sai quy tắc nhân xung Timer trên bus APB: Khi bộ chia APB Prescaler khác $/1$, xung cấp cho Timer bằng tần số bus nhân đôi ($f_ {\text{PCLK}} \times 2$). | Với cấu hình chuẩn của giáo trình (APB1 /4, APB2 /2): Tần số Timer trên APB1 là $84\text{ MHz}$ (dù bus APB1 là 42 MHz); Tần số Timer trên APB2 là $168\text{ MHz}$ (dù bus APB2 là 84 MHz). |
| **4** | Timer 1 / Timer 8 không xuất xung PWM ra chân dù đã cấu hình đầy đủ `CCR` | TIM1 và TIM8 là Advanced Control Timers, yêu cầu phải bật bit cho phép ngõ ra chính (Main Output Enable - `MOE`) trong thanh ghi `BDTR`. | Bổ sung lệnh kích hoạt ngõ ra: `TIM1->BDTR \|= TIM_BDTR_MOE;` hoặc gọi hàm thư viện `HAL_TIM_PWM_Start()`. |

---

## C.6 Bảng tra cứu sự cố Output Compare, PWM và Input Capture

###### Bảng C.5: Bảng tra cứu lỗi kênh Capture/Compare (Chương 8 – Chương 9)
| STT | Triệu chứng lỗi | Cơ chế gốc rễ (Root Cause) | Biện pháp xử lý |
| :---: | :--- | :--- | :--- |
| **1** | Đã gọi khởi tạo PWM nhưng chân `PA6` không có xung | Thiếu một mắt xích trên đường tín hiệu: clock `GPIOA`/`TIM3`, `MODER = 10b` (AF), `AFR[0] = AF2`, `CCER.CC1E`, `CR1.CEN`. | Kiểm tra lần lượt theo thứ tự trên trong SFRs; với HAL, phải gọi `HAL_TIM_PWM_Start()` sau `HAL_TIM_PWM_Init()`. |
| **2** | Thay `CCR1` trong chương trình nhưng độ sáng LED không đổi ngay hoặc nhảy bất thường | Bật Preload `OC1PE` nên `CCR1` chỉ cập nhật ở `UEV` kế tiếp (đúng thiết kế); hoặc `CCR1 > ARR` khiến ngõ ra luôn tích cực. | Hiểu Preload là cơ chế chống glitch; giới hạn `CCR1` trong `0 … ARR + 1`. |
| **3** | LED D1 sáng **ngược** với Duty tính toán | LED trên kit tích cực mức thấp (Active-Low); PWM Mode 1 với `CC1P = 0` cho mức cao trong khoảng `CNT < CCR1` nên thời gian LED tắt tỉ lệ với Duty. | Đổi sang PWM Mode 2 hoặc đặt `CC1P = 1`; hoặc tính `CCR1 = ARR + 1 − CCR_mong_muốn`. |
| **4** | Input Capture không bao giờ vào ngắt | Thiếu `CCER.CC1E` (cho phép chụp), `DIER.CC1IE`, hoặc chưa bật `TIM3_IRQn` trong NVIC; chân `PC6` chưa ở chế độ AF2. | Kiểm tra `CCMR1.CC1S = 01b`, `CCER.CC1E = 1`, `DIER.CC1IE = 1`, `NVIC->ISER`. |
| **5** | Giá trị tần số đo nhảy lớn ở tín hiệu chậm | Chu kỳ tín hiệu dài hơn một vòng đếm (`(ARR + 1)` tick), phép trừ hai giá trị chụp bị sai. | Tăng `PSC` để một vòng đếm dài hơn chu kỳ tín hiệu, hoặc đếm số lần tràn bằng ngắt Update. |
| **6** | Cờ `CC1OF` (Overcapture) bật liên tục | CPU đọc `CCR1` chậm hơn tốc độ chụp (tín hiệu quá nhanh, ISR quá dài). | Rút ngắn ISR, dùng Input Prescaler `IC1PSC`, hoặc giảm tần số tín hiệu đo. |

---

## C.7 Bảng tra cứu sự cố khi sử dụng Debugger

###### Bảng C.6: Bảng tra cứu lỗi thường gặp khi Debug (Chương 10)
| STT | Triệu chứng | Nguyên nhân | Cách xử lý |
| :---: | :--- | :--- | :--- |
| **1** | Biến trong Watch hiển thị `<optimized out>` hoặc không thay đổi | Biên dịch ở mức tối ưu cao (`-O2`, `-O3`); biến dùng chung với ISR không khai báo `volatile`. | Debug ở `-O0`/`-Og`; khai báo `volatile` cho biến dùng chung ISR – `main()`. |
| **2** | Breakpoint đặt trong ISR không bao giờ dừng | Ngắt chưa được cho phép ở ngoại vi hoặc NVIC; tên hàm ISR viết sai nên vector trỏ tới `Default_Handler`. | Kiểm tra tên hàm khớp bảng vector trong `startup_stm32f407xx.s`; kiểm tra `NVIC->ISER`. |
| **3** | Dừng tại Breakpoint thì Timer/PWM vẫn chạy làm sai quan sát | Ngoại vi tiếp tục đếm khi lõi bị dừng. | Bật bit đóng băng Timer khi Debug trong `DBGMCU->APB1FZ` (ví dụ `DBG_TIM3_STOP`). |
| **4** | Chương trình rơi vào `HardFault_Handler` | Truy cập con trỏ sai, stack tràn, gọi hàm FPU khi chưa bật FPU. | Xem Call Stack, đọc `SCB->CFSR`, `SCB->HFSR`, `SCB->BFAR` để xác định lệnh gây lỗi. |

---

> [!NAV] **HỆ THỐNG PHỤ LỤC GIÁO TRÌNH STM32F407**
> [[Phụ lục B - Ngân hàng Đáp án và Hướng dẫn Giải bài tập|← Phụ lục B: Ngân hàng Đáp án & Giải bài tập]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 00 - Lời nói đầu và Khung đề cương chi tiết|Chương 00: Lời nói đầu →]]
