> [!NAV] **TRUNG TÂM ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [Chương 00: Lời nói đầu & Khung đề cương →](Chương%2000%20%28Mới%29%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [📚 Danh mục Thực hành Lab →](../03_Thuc_Hanh_Lab/)

---

# BẢNG ĐIỀU KHIỂN TRUNG TÂM (DASHBOARD)
## GIÁO TRÌNH: CƠ SỞ VI ĐIỀU KHIỂN STM32F4
### NỀN TẢNG ARM CORTEX-M4 — DÒNG VI ĐIỀU KHIỂN STM32F407VET6

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Trung tâm điều phối học tập:**
> Dashboard là trang chỉ mục trung tâm của học phần **Cơ sở Vi điều khiển STM32F4**, bao gồm: Lộ trình **09 chương nội dung (`Chương 01`–`Chương 09`)** song hành cùng **14 buổi thực hành Lab (`Lab00`, `Lab2a`–`Lab9`, `14 × 90 phút = 21 giờ`)**, Ma trận đồng bộ Lý thuyết $\leftrightarrow$ Thực hành Lab, Bản đồ phân bổ chân chuẩn Kit **STM32F407VET6 (F4VE)** và liên kết tới `Phụ lục B`, `Phụ lục C`. *(Các nội dung UART, ADC/DAC, DMA, Flash, I2C, SPI, 1-Wire và cảm biến thuộc học phần Ghép nối ngoại vi riêng.)*

---

## 1. TIẾN TRÌNH HỌC TẬP TỔNG THỂ (LEARNING ROADMAP)

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ HỌC PHẦN CƠ SỞ VI ĐIỀU KHIỂN STM32F4 (9 Chương — 14 Buổi × 90 phút)                     │
│ [Ch. 00] Đề cương ──► [Ch. 01] Kiến trúc, Khởi động & Clock Tree (Buổi 01)             │
│ [Ch. 02] C nhúng & CMSIS-Device (Buổi 02–03) ──► [Ch. 03] GPIO & Hiển thị (Buổi 04–05) │
│ [Ch. 04] SysTick & Soft Timer (Buổi 06) ───────► [Ch. 05] NVIC & EXTI (Buổi 07)        │
│ [Ch. 06] Timers & Counter (Buổi 08–09) ────────► [Ch. 07] OC & PWM (Buổi 10–11)        │
│ [Ch. 08] Input Capture (Buổi 12) ──────────────► [Ch. 09] FSM & Debugger (Buổi 13–14)  │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ THỰC HÀNH KIỂM CHỨNG & GỠ LỖI TRÊN KIT F4VE (14 tệp Lab: Lab00, Lab2a–Lab9)            │
│ Keil MDK-ARM, STM32CubeMX, ST-Link V2 (SWD), Watch/SFRs/Memory, Oscilloscope           │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. MA TRẬN ĐỒNG BỘ: LÝ THUYẾT $\leftrightarrow$ THỰC HÀNH LAB (14 BUỔI)

| Chương | Chương Lý thuyết | Bài Lab tương ứng (Buổi) | Ngoại vi & Nội dung kiểm chứng trên Kit F4VE | CLO |
| :---: | :--- | :--- | :--- | :---: |
| **00** | [Chương 00: Lời nói đầu & Khung đề cương](Chương%2000%20%28Mới%29%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | — | Đặc tả Kit F4VE, Clock Tree `168 MHz`, Lịch trình 14 buổi | — |
| **01** | [Chương 01: Kiến trúc hệ thống, Khởi động & Clock Tree](Chương%2001%20%28Mới%29%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md) | • **Buổi 01:** [Lab00: Cài đặt công cụ & Kit F4VE](../03_Thuc_Hanh_Lab/Lab00%20-%20Cai%20dat%20moi%20truong%20va%20lam%20quen%20Kit%20STM32F407.md) | Keil MDK, CubeMX, ST-Link V2 (SWD), `HSE 8 MHz → 168 MHz` | CLO 1 |
| **02** | [Chương 02: Cơ sở C trong Bare-Metal](Chương%2002%20%28Mới%29%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md) | • **Buổi 02:** [Lab2a: C nhúng, Con trỏ & `volatile`](../03_Thuc_Hanh_Lab/Lab2a%20-%20Co%20so%20C%20nhung%20con%20tro%20va%20volatile.md)<br>• **Buổi 03:** [Lab2b: Ánh xạ thanh ghi & CMSIS-Device](../03_Thuc_Hanh_Lab/Lab2b%20-%20Anh%20xa%20thanh%20ghi%20va%20CMSIS-Device.md) | Little-Endian, `-O0` vs `-O2`, `offsetof`, `GPIOA` qua `stm32f4xx.h` | CLO 2 |
| **03** | [Chương 03: Cổng vào ra đa năng GPIO](Chương%2003%20%28Mới%29%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | • **Buổi 04:** [Lab3a: GPIO Output điều khiển LED](../03_Thuc_Hanh_Lab/Lab3a%20-%20Dieu%20khien%20LED%20bang%20GPIO%20Output.md)<br>• **Buổi 05:** [Lab3b: GPIO Input, Bộ đếm, 7 đoạn & LCD](../03_Thuc_Hanh_Lab/Lab3b%20-%20Doc%20nut%20nhan%20va%20dieu%20khien%20LED%20bang%20GPIO%20Input.md) | `PA6/PA7` (LED D1/D3), `PA0/PE4/PE3`, bộ đếm `00–99`, quét 7 đoạn & LCD 4-bit | CLO 3 |
| **04** | [Chương 04: Bộ định thời hệ thống SysTick](Chương%2004%20%28Mới%29%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md) | • **Buổi 06 (Phần A):** [Lab4a: Định thời bằng SysTick](../03_Thuc_Hanh_Lab/Lab4a%20-%20Tao%20tre%20va%20dinh%20thoi%20bang%20SysTick.md)<br>• **Buổi 06 (Phần B):** [Lab4b: Soft Timer & Đa nhiệm](../03_Thuc_Hanh_Lab/Lab4b%20-%20Xay%20dung%20Soft%20Timer%20va%20xu%20ly%20da%20nhiem%20khong%20chan.md) | SysTick Polling/Interrupt, `HAL_GetTick()`, Soft Timer 2 LED | CLO 3 |
| **05** | [Chương 05: Quản lý ngắt NVIC & EXTI](Chương%2005%20%28Mới%29%20-%20Bộ%20quản%20lý%20ngắt%20NVIC%20và%20ngắt%20ngoại%20vi%20EXTI.md) | • **Buổi 07:** [Lab5: Ngắt ngoài EXTI & NVIC](../03_Thuc_Hanh_Lab/Lab5%20-%20Ngat%20ngoai%20EXTI%20va%20quan%20ly%20ngat%20NVIC.md) | `EXTI0` (`PA0`), `EXTI->PR` (`W1C`), ưu tiên NVIC, `ISR → main()` | CLO 3 |
| **06** | [Chương 06: Timers cơ bản & đa năng](Chương%2006%20%28Mới%29%20-%20Bộ%20định%20thời%20Timer%20cơ%20bản%20và%20đa%20năng.md) | • **Buổi 08:** [Lab6a: Timer Polling & Interrupt](../03_Thuc_Hanh_Lab/Lab6a%20-%20Su%20dung%20Timer%20tao%20dinh%20thoi%20va%20ngat%20chu%20ky.md)<br>• **Buổi 09:** [Lab6b: Timer External Counter](../03_Thuc_Hanh_Lab/Lab6b%20-%20Dem%20su%20kien%20ben%20ngoai%20bang%20Timer%20Counter.md) | `TIM6` (`84 MHz`, `1 s`), `TIM2` External Clock Mode 1 + `IC1F` | CLO 4 |
| **07** | [Chương 07: Output Compare & PWM](Chương%2007%20%28Mới%29%20-%20Output%20Compare%20và%20Điều%20chế%20độ%20rộng%20xung%20PWM.md) | • **Buổi 10:** [Lab7a: Output Compare Toggle](../03_Thuc_Hanh_Lab/Lab7a%20-%20Su%20dung%20Output%20Compare%20tao%20tin%20hieu.md)<br>• **Buổi 11:** [Lab7b: PWM LED & Servo SG90](../03_Thuc_Hanh_Lab/Lab7b%20-%20Dieu%20che%20PWM%20dieu%20khien%20LED%20va%20Servo.md) | `TIM3_CH1` (`PA6`, `1 kHz` / `OC Toggle`), `TIM4_CH1` (`PD12`, Servo `50 Hz`) | CLO 4 |
| **08** | [Chương 08: Input Capture & Đo lường tín hiệu](Chương%2008%20%28Mới%29%20-%20Input%20Capture%20và%20Đo%20lường%20Tín%20hiệu.md) | • **Buổi 12:** [Lab8: Input Capture đo `T, f, Duty`](../03_Thuc_Hanh_Lab/Lab8%20-%20Su%20dung%20Input%20Capture%20do%20tan%20so%20chu%20ky%20va%20Duty%20Cycle.md) | `TIM3_CH1` (`PC6`) đo PWM từ `TIM4_CH1` (`PD12`), `CC1OF`, tràn `ARR` | CLO 4 |
| **09** | [Chương 09: Tích hợp Hệ thống & Kỹ thuật Debugger](Chương%2009%20%28Mới%29%20-%20Tích%20hợp%20kiến%20thức%20và%20Kỹ%20thuật%20Debugger%20trong%20Lập%20trình%20STM32F4.md) | • **Buổi 13–14:** [Lab9: FSM & Debugger (`DBG-01–08`)](../03_Thuc_Hanh_Lab/Lab9%20-%20Tich%20hop%20he%20thong%20FSM%20va%20ky%20thuat%20Debugger.md) | Tích hợp `K0/K1/TIM6/TIM3 PWM` (FSM), `PRIMASK`, quy trình Debugger 7 bước | CLO 5, 6 |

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
