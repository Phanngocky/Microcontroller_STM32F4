# GIÁO TRÌNH & BÀI TẬP THỰC HÀNH: CƠ SỞ VI ĐIỀU KHIỂN ARM CORTEX-M4 (STM32F407)

Kho học liệu học phần **Cơ sở Vi điều khiển STM32F4 (STM32F407VET6)** dành cho sinh viên khối ngành Kỹ thuật Điện – Điện tử, Điện tử – Viễn thông và Kỹ thuật Máy tính — gồm **10 Chương cốt lõi** (kèm Phần mở đầu & **2 Phụ lục tra cứu B–C**) và **10 Bài thực hành Lab (Lab 00 – Lab 09A)** cùng bộ bài tập tích hợp & phân tích lỗi **Debugger (Chương 10)**, triển khai xuyên suốt lộ trình **Bare-metal → CMSIS → STM32Cube HAL**.

> **Chuẩn phần cứng & nguyên tắc tổ chức học liệu:**
> - **Bo mạch thực hành:** Kit **STM32F407VET6 (F4VE, LQFP100, 82 chân I/O)** — thạch anh ngoài HSE = 8 MHz (HSE_VALUE = 8000000U), xung hệ thống SYSCLK = HCLK = 168 MHz (APB1 = 42 MHz, APB2 = 84 MHz); 2 LED **D1 (PA6)**, **D3 (PA7)** tích cực mức thấp (Active-Low); 3 nút nhấn K0 (PE4), K1 (PE3) tích cực thấp (Pull-up) và WK_UP (PA0) tích cực cao (Pull-down).
> - **Phạm vi học phần (14 buổi):** Tập trung nền tảng kiến trúc Cortex-M4, Clock Tree, C nhúng Bare-metal (Chương 3), GPIO, SysTick, NVIC/EXTI, cụm mô-đun Timer (Chương 7–9: Time-Base → Output Compare & PWM → Input Capture) và **Chương 10 (Tích hợp hệ thống FSM & Kỹ thuật Debugger 3 cấp độ)**. Các chuyên đề ghép nối ngoại vi chuyên sâu (ADC/DAC, UART, Flash, I2C, SPI, 1-Wire, DMA) được tách riêng cho học phần *Ghép nối ngoại vi và Ứng dụng hệ thống nhúng*.
> - **Tài liệu kỹ thuật đối chiếu:** RM0090 Rev 21, ST PM0214, ARM DUI 0553A, DS8626, STM32CubeF4 HAL v1.27+ / v1.28.
> - **Môi trường phát triển:** **STM32CubeIDE / Keil MDK-ARM**, **STM32CubeMX**, mạch nạp/gỡ lỗi **ST-Link V2 (SWD)**.

## 1. [Ly_Thuyet/](Ly_Thuyet/) — Giáo trình lý thuyết (10 Chương cốt lõi + Mở đầu & 2 Phụ lục)

- [Phần mở đầu – Lời nói đầu, chuẩn Kit F4VE & Khung đề cương chi tiết](Ly_Thuyet/00_Phan_Mo_Dau.md)
- [Chương 1 – Kiến trúc lõi ARM Cortex-M4 và Bus Matrix](Ly_Thuyet/Chuong_01_Kien_Truc_Loi_ARM_Cortex_M4_Va_Bus_Matrix.md)
- [Chương 2 – Quản lý xung nhịp hệ thống Clock Tree và Khởi động](Ly_Thuyet/Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md)
- [Chương 3 – Cơ sở ngôn ngữ C trong lập trình Bare-Metal](Ly_Thuyet/Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md)
- [Chương 4 – Cổng vào ra đa năng GPIO và Điều khiển cơ bản](Ly_Thuyet/Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md)
- [Chương 5 – Bộ định thời System Tick Timer (SysTick)](Ly_Thuyet/Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md)
- [Chương 6 – Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI](Ly_Thuyet/Chuong_06_Bo_Quan_Ly_Ngat_NVIC_Va_Ngat_Ngoai_Vi_EXTI.md)
- [Chương 7 – Bộ định thời Timers cơ bản và đa năng](Ly_Thuyet/Chuong_07_Bo_Dinh_Thoi_Timers_Co_Ban_Va_Da_Nang.md)
- [Chương 8 – Output Compare và Điều chế độ rộng xung (PWM)](Ly_Thuyet/Chuong_08_Dieu_Che_Do_Rong_Xung_PWM_Va_Ung_Dung.md)
- [Chương 9 – Input Capture và Đo lường Tín hiệu](Ly_Thuyet/Chuong_09_Input_Capture_Va_Do_Luong_Tin_Hieu.md)
- [Chương 10 – Tích hợp Kiến thức và Kỹ thuật Debugger trong Lập trình STM32F4](Ly_Thuyet/Chuong_10_Tich_Hop_Kien_Thuc_Va_Ky_Thuat_Debugger.md)
- **Phụ lục tra cứu:**
  - [Phụ lục B – Ngân hàng Đáp án và Hướng dẫn Giải bài tập](Ly_Thuyet/Phu_Luc_B_Ngan_Hang_Dap_An_Va_Huong_Dan_Giai_Bai_Tap.md)
  - [Phụ lục C – Sổ tay Tra cứu Lỗi và Gỡ rối Phần cứng STM32F4](Ly_Thuyet/Phu_Luc_C_So_Tay_Tra_Cuu_Loi_Va_Go_Roi_Phan_Cung_STM32F4.md)

## 2. [Thuc_Hanh/](Thuc_Hanh/) — Bài thực hành Lab (10 bài Lab cốt lõi)

- [Lab 00 – Cài đặt môi trường và Làm quen Kit F4VE](Thuc_Hanh/Lab_00_Cai_Dat_Moi_Truong_Va_Lam_Quen_Kit_F4VE.md)
- [Lab 04A – Điều khiển nhấp nháy LED PA6 Bare-metal và HAL](Thuc_Hanh/Lab_04A_Dieu_Khien_Nhap_Nhay_LED_PA6_Bare_Metal_Va_HAL.md)
- [Lab 04B – Đọc nút nhấn PA0 và điều khiển LED PA6](Thuc_Hanh/Lab_04B_Doc_Nut_Nhan_PA0_Va_Dieu_Khien_LED_PA6.md)
- [Lab 05A – Delay chính xác dùng SysTick Bare-metal và HAL](Thuc_Hanh/Lab_05A_Delay_Chinh_Xac_Dung_SysTick_Bare_Metal_Va_HAL.md)
- [Lab 05B – Non-blocking Soft Timer và Đa nhiệm](Thuc_Hanh/Lab_05B_Non_Blocking_Soft_Timer_Va_Da_Nhiem.md)
- [Lab 06A – Ngắt ngoài EXTI và NVIC Bare-metal và HAL](Thuc_Hanh/Lab_06A_Ngat_Ngoai_EXTI_Va_NVIC_Bare_Metal_Va_HAL.md)
- [Lab 07A – Định thời Timer tạo ngắt chu kỳ 1s Bare-metal và HAL](Thuc_Hanh/Lab_07A_Dinh_Thoi_Timer_Tao_Ngat_Chu_Ky_1s_Bare_Metal_Va_HAL.md)
- [Lab 07B – Đếm sự kiện ngoài Counter Event dùng Timer](Thuc_Hanh/Lab_07B_Dem_Su_Kien_Ngoai_Counter_Event_Dung_Timer.md)
- [Lab 08A – Phát xung PWM điều khiển LED và Servo SG90](Thuc_Hanh/Lab_08A_Phat_Xung_PWM_Dieu_Khien_LED_Va_Servo_SG90.md)
- [Lab 09A – Input Capture đo tần số, chu kỳ và Duty Cycle](Thuc_Hanh/Lab_09A_Input_Capture_Do_Tan_So_Chu_Ky_Va_Duty_Cycle.md)

## 3. [skills/](skills/) — Bộ Skill chuẩn hóa biên soạn giáo trình & vẽ sơ đồ kỹ thuật

Chứa bản đóng gói hoàn chỉnh 2 skill chuẩn (engineering-curriculum-author và 	echnical-diagram-drawer) dùng để duy trì thống nhất văn phong sách giáo khoa, chuẩn kiểm định kỹ thuật 4 vòng và chuẩn sơ đồ minh họa 200 DPI.
