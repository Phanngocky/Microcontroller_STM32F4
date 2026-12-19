> [!NAV] **TRUNG TÂM ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [Chương 00: Lời nói đầu & Khung đề cương →](Chương%2000%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [📚 Danh mục Thực hành Lab →](../03_Thuc_Hanh_Lab/)

---

# BẢNG ĐIỀU KHIỂN TRUNG TÂM (DASHBOARD)
## GIÁO TRÌNH: LẬP TRÌNH VI ĐIỀU KHIỂN VÀ GHÉP NỐI NGOẠI VI
### NỀN TẢNG ARM CORTEX-M4 — DÒNG VI ĐIỀU KHIỂN STM32F407VET6

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Trung tâm điều phối học tập:**
> Dashboard là trang chỉ mục trung tâm cung cấp cái nhìn toàn cảnh về bộ giáo trình STM32F407, bao gồm: Lộ trình đào tạo **3 giai đoạn** (Giai đoạn 1 Cơ sở 14 buổi `Chương 01–09`, Giai đoạn 2 Thực hành Lab, Giai đoạn 3 Ghép nối ngoại vi `Chương 10–15` tích hợp DMA trực tiếp vào bài ghép nối), Ma trận liên kết Lý thuyết $\leftrightarrow$ Thực hành Lab, Bản đồ phân bổ chân chuẩn Kit STM32F407VET6 (F4VE) và liên kết nhanh tới toàn bộ **16 chương** (`Chương 00` – `Chương 15`) cùng 4 phụ lục tra cứu (`A–D`).

---

## 1. TIẾN TRÌNH HỌC TẬP TỔNG THỂ (LEARNING ROADMAP)

Bộ giáo trình học phần **Cơ sở Vi điều khiển STM32F4** được tổ chức gọn thành **10 chương cốt lõi (`Chương 01` đến `Chương 10`)** kết hợp thực hành Lab và kiểm chứng Debugger trên Kit F4VE *(các chương ghép nối ngoại vi ADC/DAC, UART, Flash, I2C, SPI, 1-Wire và DMA được tách sang học phần Ghép nối ngoại vi)*:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ HỌC PHẦN CƠ SỞ VI ĐIỀU KHIỂN STM32F4 (14 buổi — Chương 01 đến Chương 10)               │
│ [Chương 00] Đề cương ──► [Chương 01] ARM M4 ──► [Chương 02] Clock ──► [Chương 03] C    │
│ [Chương 04] GPIO ──────► [Chương 05] SysTick ─► [Chương 06] NVIC/EXTI                  │
│ [Chương 07] Timers ────► [Chương 08] OC & PWM ─► [Chương 09] Input Capture             │
│ [Chương 10] Tích hợp Hệ thống (FSM) & Kỹ thuật Debugger 3 cấp độ (DBG-01–DBG-08)       │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ THỰC HÀNH KIỂM CHỨNG & GỠ LỖI TRÊN KIT F4VE (Lab 00, 04A–09A & Bài tổng hợp Ch. 10)    │
│ Cài công cụ, nạp ST-Link (SWD), Watch/SFRs/Memory Browser, đo Oscilloscope             │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. MA TRẬN ĐỒNG BỘ: LÝ THUYẾT $\leftrightarrow$ THỰC HÀNH LAB

Mỗi chương lý thuyết đi kèm các bài thực hành được quy chuẩn hóa chặt chẽ trên cùng phần cứng:

| STT | Chương Lý thuyết | Bài Lab tương ứng | Ngoại vi kiểm chứng trên Kit F4VE | Chuẩn đầu ra |
| :---: | :---|:---|:---|:---:|
| 00 | [Chương 00: Lời nói đầu & Khung đề cương](Chương%2000%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [Lab 00: Cài đặt công cụ & Kit F4VE](../03_Thuc_Hanh_Lab/Lab%2000%20-%20Cai%20dat%20moi%20truong%20va%20Lam%20quen%20Kit%20F4VE.md) | Keil MDK, STM32CubeIDE, ST-Link V2 | CLO 1 |
| 01 | [Chương 01: Kiến trúc ARM Cortex-M4 & Bus Matrix](Chương%2001%20-%20Kiến%20trúc%20lõi%20ARM%20Cortex-M4%20và%20Bus%20Matrix.md) | Kiểm chứng qua Debugger | D-Bus, S-Bus, CCM RAM 64KB | CLO 1 |
| 02 | [Chương 02: Quản lý xung nhịp Clock Tree](Chương%2002%20-%20Quản%20lý%20xung%20nhịp%20hệ%20thống%20Clock%20Tree%20và%20Khởi%20động.md) | Kiểm chứng tần số xung nhịp | HSE 8 MHz, PLL 168 MHz, APB1/APB2 | CLO 2 |
| 03 | [Chương 03: Cơ sở C trong Bare-Metal](Chương%2003%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md) | Thao tác con trỏ thanh ghi | Struct CMSIS, `volatile`, Bit-mask | CLO 2 |
| 04 | [Chương 04: Cổng vào ra đa năng GPIO](Chương%2004%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | • [Lab 04A: LED Bare-metal & HAL](../03_Thuc_Hanh_Lab/Lab%2004A%20-%20Dieu%20khien%20nhap%20nhay%20LED%20PA6%20Bare-metal%20va%20HAL.md)<br>• [Lab 04B: Đọc nút nhấn PA0](../03_Thuc_Hanh_Lab/Lab%2004B%20-%20Doc%20nut%20nhan%20PA0%20va%20dieu%20khien%20LED%20PA6.md) | LED D1 (PA6), LED D3 (PA7), Nút WK_UP (PA0) | CLO 3 |
| 05 | [Chương 05: Bộ định thời SysTick Timer](Chương%2005%20-%20Bộ%20định%20thời%20System%20Tick%20Timer%20SysTick.md) | • [Lab 05A: Delay chính xác SysTick](../03_Thuc_Hanh_Lab/Lab%2005A%20-%20Delay%20chinh%20xac%20dung%20SysTick%20Bare-metal%20va%20HAL.md)<br>• [Lab 05B: Soft Timer & Đa nhiệm](../03_Thuc_Hanh_Lab/Lab%2005B%20-%20Non-blocking%20Soft%20Timer%20va%20Da%20nhiem.md) | SysTick 24-bit đếm lùi, đo bằng Oscilloscope | CLO 3 |
| 06 | [Chương 06: Quản lý ngắt NVIC & EXTI](Chương%2006%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) | [Lab 06A: Ngắt ngoài EXTI & NVIC](../03_Thuc_Hanh_Lab/Lab%2006A%20-%20Ngat%20ngoai%20EXTI%20va%20NVIC%20Bare-metal%20va%20HAL.md) | WK_UP (PA0 - EXTI0), K0 (PE4 - EXTI4), K1 (PE3) | CLO 3 |
| 07 | [Chương 07: Timers cơ bản & đa năng](Chương%2007%20-%20Bộ%20định%20thời%20Timers%20cơ%20bản%20và%20đa%20năng.md) | • [Lab 07A: Định thời 1s Bare-metal & HAL](../03_Thuc_Hanh_Lab/Lab%2007A%20-%20Dinh%20thoi%20Timer%20tao%20ngat%20chu%20ky%201s%20Bare-metal%20va%20HAL.md)<br>• [Lab 07B: Đếm sự kiện ngoài Counter](../03_Thuc_Hanh_Lab/Lab%2007B%20-%20Dem%20su%20kien%20ngoai%20Counter%20Event%20dung%20Timer.md) | TIM6 (chu kỳ 1s chuẩn), TIM2 (Ext Clock Mode 1) | CLO 4 |
| 08 | [Chương 08: Output Compare & PWM](Chương%2008%20-%20Điều%20chế%20độ%20rộng%20xung%20PWM%20và%20Ứng%20dụng.md) | [Lab 08A: OC Toggle, PWM LED & Servo SG90](../03_Thuc_Hanh_Lab/Lab%2008A%20-%20Phat%20xung%20PWM%20dieu%20khien%20LED%20va%20Servo%20SG90.md) | `TIM3_CH1/2` (`PA6/PA7` OC Toggle & PWM), Servo `50 Hz` (`PC7`) | CLO 4 |
| 09 | [Chương 09: Input Capture & Đo lường tín hiệu](Chương%2009%20-%20Khối%20Input%20Capture%20và%20Output%20Compare.md) | [Lab 09A: Input Capture & Bài tích hợp 2 Timer](../03_Thuc_Hanh_Lab/Lab%2009A%20-%20Input%20Capture%20do%20tan%20so%20va%20do%20rong%20xung%20HC-SR04.md) | `TIM3_CH1` (`PC6`) đo PWM từ `TIM4_CH1` (`PD12`), `D9.1–D9.6` | CLO 4 |
| 10 | [Chương 10: Tích hợp Hệ thống & Kỹ thuật Debugger](Chương%2010%20-%20Tích%20hợp%20Kiến%20thức%20và%20Kỹ%20thuật%20Debugger%20trong%20Lập%20trình%20STM32F4.md) | Bài thực hành tổng hợp 10.1–10.4 & `DBG-01–DBG-08` | Tích hợp `K0/K1/TIM6/TIM3 PWM` (FSM), SWD Debugger 3 cấp độ | CLO 5, 6 |

---

## 3. BẢN ĐỒ PHẦN CỨNG KIT STM32F407VET6 (F4VE QUICK REFERENCE)

```
                            SƠ ĐỒ BỐ TRÍ TÀI NGUYÊN ONBOARD KIT F4VE
     ┌──────────────────────────────────────────────────────────────────────────────────┐
     │ [RESET]                                    [Nút WK_UP: PA0] (Active HIGH, Pull-down)
     │                                            [Nút K0:    PE4] (Active LOW, Pull-up)
     │                                            [Nút K1:    PE3] (Active LOW, Pull-up)
     │   ┌──────────────┐         ┌────────────────────────┐                            │
     │   │ Thạch anh    │         │                        │   [Header VR+] (Đo VREF+)  │
     │   │ HSE: 8.0 MHz │         │     STM32F407VET6      │                            │
     │   └──────────────┘         │       (LQFP100)        │   [Analog Chân PA1, PA2]   │
     │                            │                        │   [DAC Out  Chân PA4]      │
     │                            └────────────────────────┘                            │
     │                                                                                  │
     │   [LED D1: PA6] (Active LOW, Sink 3.3V)                                          │
     │   [LED D3: PA7] (Active LOW, Sink 3.3V)                                          │
     │                                                                                  │
     │  [Header nạp SWD]           [Cổng Serial J6 USART1]         [Cổng cấp nguồn USB] │
     │  (SWDIO, SWCLK, 3V3, GND)   (TX=PA9, RX=PA10, GND)          (Nguồn 5V cấp qua IC)│
     └──────────────────────────────────────────────────────────────────────────────────┘
```

### Bảng tóm tắt gán chân và cảnh báo an toàn:
* **LED D1 / D3 (PA6, PA7):** Mức 0V là SÁNG, 3.3V là TẮT (Active-Low).
* **Nút WK_UP (PA0):** Tích cực mức HIGH, cấu hình `PULLDOWN`.
* **Nút K0, K1 (PE4, PE3):** Tích cực mức LOW, cấu hình `PULLUP`.
* **Cổng Serial J6 (USART1):** Đấu chéo TX (PA9) $\rightarrow$ RXD USB-TTL, RX (PA10) $\leftarrow$ TXD USB-TTL, **tuyệt đối không nối chân 5V**.
* **Chân Analog PA1, PA2:** Dải an toàn $0.0\text{ V} - 3.3\text{ V}$, không nối vượt quá $3.3\text{ V}$.
* **Tránh xung đột chân:** Khi dùng giao tiếp SPI ngoài, quy chuẩn dùng **`SPI2` (`PB12–PB15`)** để giải phóng `PA6/PA7` cho LED hiển thị.

---

## 4. HỆ THỐNG PHỤ LỤC TRA CỨU HỌC PHẦN

* **[[Phụ lục B - Ngân hàng Đáp án và Hướng dẫn Giải bài tập|Phụ lục B: Ngân hàng Đáp án & Hướng dẫn Giải bài tập Học phần Cơ sở STM32F4]]**
* **[[Phụ lục C - Sổ tay Tra cứu Lỗi và Gỡ rối Phần cứng STM32F4|Phụ lục C: Sổ tay Tra cứu Lỗi và Xử lý sự cố phần cứng STM32F4]]**

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #dashboard #de_cuong #roadmap #pinout #kit_f4ve #he_thong_lab
