# GIÁO TRÌNH & BÀI TẬP THỰC HÀNH: LẬP TRÌNH NHÚNG CƠ BẢN VỚI VI ĐIỀU KHIỂN ARM CORTEX-M4 (STM32F407)

Kho học liệu học phần **Vi điều khiển và Lập trình Nhúng (STM32F407VET6)** dành cho sinh viên khối ngành Kỹ thuật Điện – Điện tử, Điện tử – Viễn thông và Kỹ thuật Máy tính — gồm **16 Chương lý thuyết** (kèm Phần mở đầu & 3 Phụ lục tra cứu) và **18 Bài thực hành (17 bài Lab + Bài thực hành tại lớp)** triển khai song song cả **Bare-metal (CMSIS)** và **STM32Cube HAL**.

> **Chuẩn phần cứng & công cụ xuyên suốt học phần:**
> - **Bo mạch thực hành:** Kit **STM32F407VET6 (F4VE)** — thạch anh ngoài `HSE = 8 MHz`, xung hệ thống `SYSCLK = HCLK = 168 MHz` (`APB1 = 42 MHz`, `APB2 = 84 MHz`); 2 LED `D1 (PA6)`, `D2 (PA7)` tích cực mức thấp (`Active-Low`); 3 nút nhấn `K0 (PE4)`, `K1 (PE3)` tích cực thấp (`Pull-up`) và `WK_UP (PA0)` tích cực cao (`Pull-down`).
> - **Tài liệu kỹ thuật đối chiếu:** `RM0090 Rev 21` (*STM32F405/407 Reference Manual*), `PM0214` (*Cortex-M4 Programming Manual*), `DS8626` (*STM32F407xx Datasheet*), `UM1725` (*STM32F4 HAL Drivers*).
> - **Môi trường phát triển:** **Keil MDK-ARM / STM32CubeIDE**, **STM32CubeMX**, mạch nạp/gỡ lỗi **ST-Link V2 (SWD)**.

## 1. [`Ly_Thuyet/`](Ly_Thuyet/) — Giáo trình lý thuyết (16 Chương + Mở đầu & 3 Phụ lục)

- [Phần mở đầu – Lời nói đầu và Khung đề cương chi tiết](Ly_Thuyet/00_Phan_Mo_Dau.md)
- **Phần I. Kiến trúc hệ thống & Nền tảng Bare-Metal:**
  - [Chương 1 – Kiến trúc lõi ARM Cortex-M4 và Bus Matrix](Ly_Thuyet/Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md)
  - [Chương 2 – Quản lý xung nhịp hệ thống Clock Tree và Khởi động](Ly_Thuyet/Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md)
  - [Chương 3 – Cơ sở ngôn ngữ C trong lập trình Bare-Metal](Ly_Thuyet/Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md)
- **Phần II. Ngoại vi cơ bản, Ngắt & Hệ thống định thời:**
  - [Chương 4 – Cổng vào ra đa năng GPIO và Điều khiển cơ bản](Ly_Thuyet/Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md)
  - [Chương 5 – Bộ định thời System Tick Timer (SysTick)](Ly_Thuyet/Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md)
  - [Chương 6 – Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI](Ly_Thuyet/Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md)
  - [Chương 7 – Bộ định thời Timers cơ bản và đa năng](Ly_Thuyet/Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md)
  - [Chương 8 – Điều chế độ rộng xung PWM và Ứng dụng](Ly_Thuyet/Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md)
  - [Chương 9 – Khối Input Capture và Output Compare](Ly_Thuyet/Chuong_09_Khoi_Input_Capture_Va_Output_Compare.md)
- **Phần III. Truy cập bộ nhớ, Chuyển đổi tín hiệu & Lưu trữ:**
  - [Chương 10 – Bộ điều khiển DMA](Ly_Thuyet/Chuong_10_Bo_Dieu_Khien_DMA.md)
  - [Chương 11 – Bộ chuyển đổi tương tự – số ADC và DAC](Ly_Thuyet/Chuong_11_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md)
  - [Chương 13 – Đọc/Ghi bộ nhớ FLASH nội vi STM32F4](Ly_Thuyet/Chuong_13_Doc_Ghi_Bo_Nho_FLASH_Noi_Vi_STM32F4.md)
- **Phần IV. Các chuẩn giao tiếp truyền thông công nghiệp:**
  - [Chương 12 – Truyền thông nối tiếp UART và USART](Ly_Thuyet/Chuong_12_Truyen_Thong_Noi_Tiep_UART_Va_USART.md)
  - [Chương 14 – Giao tiếp I2C](Ly_Thuyet/Chuong_14_Giao_Tiep_I2C.md)
  - [Chương 15 – Giao tiếp SPI](Ly_Thuyet/Chuong_15_Giao_Tiep_SPI.md)
  - [Chương 16 – Giao tiếp 1-Wire](Ly_Thuyet/Chuong_16_Giao_Tiep_1_Wire.md)
- **Phụ lục tra cứu:**
  - [Phụ lục A – Ghép nối ngoại vi cơ bản bằng GPIO (Keypad, LED 7 thanh, LCD 16x2)](Ly_Thuyet/Phu_Luc_A_Ghep_Noi_Ngoai_Vi_Co_Ban_Bang_GPIO.md)
  - [Phụ lục B – Ngân hàng Đáp án và Hướng dẫn Giải bài tập](Ly_Thuyet/Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md)
  - [Phụ lục C – Sổ tay Tra cứu Lỗi và Gỡ rối Phần cứng STM32F4](Ly_Thuyet/Phu_Luc_C_So_Tay_Tra_Cuu_Loi_Va_Go_Roi_Phan_Cung_STM32F4.md)

## 2. [`Thuc_Hanh/`](Thuc_Hanh/) — Hệ thống bài thực hành Lab trên Kit STM32F407VET6 (F4VE)

- [LAB 00: Cài đặt môi trường và Làm quen Kit F4VE](Thuc_Hanh/Lab_00_Cai_Dat_Moi_Truong_Va_Lam_Quen_Kit_F4VE.md)
- [LAB 04A: Điều khiển nhấp nháy LED PA6 (Bare-metal và HAL)](Thuc_Hanh/Lab_04A_Dieu_Khien_Nhap_Nhay_LED_PA6_Bare_Metal_Va_HAL.md)
- [LAB 04B: Đọc nút nhấn PA0 và điều khiển LED PA6](Thuc_Hanh/Lab_04B_Doc_Nut_Nhan_PA0_Va_Dieu_Khien_LED_PA6.md)
- [LAB 05A: Delay chính xác dùng SysTick (Bare-metal và HAL)](Thuc_Hanh/Lab_05A_Delay_Chinh_Xac_Dung_SysTick_Bare_Metal_Va_HAL.md)
- [LAB 05B: Non-blocking Soft Timer và Đa nhiệm hợp tác](Thuc_Hanh/Lab_05B_Non_Blocking_Soft_Timer_Va_Da_Nhiem.md)
- [LAB 06A: Ngắt ngoài EXTI và NVIC (Bare-metal và HAL)](Thuc_Hanh/Lab_06A_Ngat_Ngoai_EXTI_Va_NVIC_Bare_Metal_Va_HAL.md)
- [LAB 07A: Định thời Timer tạo ngắt chu kỳ 1 s (Bare-metal và HAL)](Thuc_Hanh/Lab_07A_Dinh_Thoi_Timer_Tao_Ngat_Chu_Ky_1s_Bare_Metal_Va_HAL.md)
- [LAB 07B: Đếm sự kiện ngoài (Counter Event) dùng Timer](Thuc_Hanh/Lab_07B_Dem_Su_Kien_Ngoai_Counter_Event_Dung_Timer.md)
- [LAB 08A: Phát xung PWM điều khiển độ sáng LED và Servo SG90](Thuc_Hanh/Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md)
- [LAB 09A: Input Capture đo tần số và độ rộng xung cảm biến HC-SR04](Thuc_Hanh/Lab_09A_Input_Capture_Do_Tan_So_Va_Do_Rong_Xung_HC_SR04.md)
- [LAB 10A: DMA sao chép bộ nhớ và Timer kích hoạt DMA](Thuc_Hanh/Lab_10A_DMA_Chep_Bo_Nho_Va_Timer_Kich_Hoat_DMA.md)
- [LAB 11A: Chuyển đổi ADC đa kênh dùng DMA và Phát sóng DAC](Thuc_Hanh/Lab_11A_Chuyen_Doi_ADC_Da_Kenh_Dung_DMA_Va_Phat_Song_DAC.md)
- [TH 11 (Tại lớp): Bộ chuyển đổi tương tự – số ADC](Thuc_Hanh/TH_11_Bo_Chuyen_Doi_Tuong_Tu_So_ADC.md)
- [LAB 12A: Giao tiếp UART truyền nhận dữ liệu và Bộ đệm Ring Buffer](Thuc_Hanh/Lab_12A_Giao_Tiep_UART_Truyen_Nhan_Du_Lieu_Va_Ring_Buffer.md)
- [LAB 13A: Lưu trữ cấu hình thiết bị vào bộ nhớ Flash nội vi STM32F4](Thuc_Hanh/Lab_13A_Luu_Tru_Cau_Hinh_Thiet_Bi_Vao_Flash_Noi_Vi_STM32F4.md)
- [LAB 14A: Giao tiếp I2C đọc RTC DS3231 và Khôi phục Bus](Thuc_Hanh/Lab_14A_Giao_Tiep_I2C_Doc_RTC_DS3231_Va_Khoi_Phuc_Bus.md)
- [LAB 15A: Giao tiếp SPI đọc Flash W25Qxx và Quét LED MAX7219](Thuc_Hanh/Lab_15A_Giao_Tiep_SPI_Doc_Flash_W25Qxx_Va_Quet_LED_MAX7219.md)
- [LAB 16A: Giao tiếp 1-Wire đọc cảm biến nhiệt độ DS18B20](Thuc_Hanh/Lab_16A_Giao_Tiep_1_Wire_Doc_Cam_Bien_Nhiet_Do_DS18B20.md)

## 3. [`skills/`](skills/) — Bộ Skill chuẩn hóa biên soạn giáo trình & vẽ sơ đồ kỹ thuật

Chứa bản đóng gói hoàn chỉnh 2 skill chuẩn (`engineering-curriculum-author` và `technical-diagram-drawer`) dùng để duy trì thống nhất văn phong sách giáo khoa, chuẩn kiểm định kỹ thuật 4 vòng và chuẩn sơ đồ minh họa 300 DPI.
