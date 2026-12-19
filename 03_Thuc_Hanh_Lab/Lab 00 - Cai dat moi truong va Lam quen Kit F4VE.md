> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 00 - Lời nói đầu và Khung đề cương chi tiết|📖 Khung đề cương]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Lab 04A - Dieu khien nhap nhay LED PA6 Bare-metal va HAL|Bài tiếp: Lab 04A (LED Bare-metal & HAL) →]]

---

# Bài Thực hành Lab 00: Cài đặt Môi trường Phát triển và Làm quen Kit STM32F407VET6

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Thời lượng thực hành:** 2 tiết (90 phút).
> - **Hình thức thực hiện:** Thực hành trực tiếp trên máy tính phòng lab và Kit học tập STM32F407VET6 (F4VE Black Board LQFP100).
> - **Điều kiện tiên quyết:**
>   - Đã đọc [Chương 00: Lời nói đầu và Khung đề cương chi tiết](Chương%2000%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md).
>   - Đã chuẩn bị Kit F4VE, mạch nạp ST-Link V2 và cáp nạp USB.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Bài thực hành nhập môn giúp sinh viên thiết lập hoàn chỉnh môi trường phát triển phần mềm nhúng cho dòng vi điều khiển 32-bit ARM Cortex-M4 (STM32F407VET6), bao gồm: Cài đặt bộ công cụ biên dịch Keil MDK-ARM v5 / STM32CubeIDE, bộ phát sinh mã cấu hình đồ họa STM32CubeMX và driver nạp gỡ lỗi ST-Link USB. Sinh viên trực tiếp nhận diện sơ đồ linh kiện trên bo mạch F4VE Black Board, thực hiện đấu nối chuẩn 4 dây SWD, tạo một dự án kiểm thử nạp xuống vi điều khiển để nhấp nháy đèn LED Onboard PA6 và làm chủ các kỹ năng xử lý sự cố kết nối nạp mạch cơ bản.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có khả năng:
> 1. Cài đặt thành công chuỗi công cụ phát triển phần mềm nhúng: Keil MDK-ARM (kèm gói STM32F4xx DFP), STM32CubeMX và STM32CubeIDE.
> 2. Cài đặt driver ST-Link USB và cập nhật firmware mới nhất cho mạch nạp ST-Link V2 qua tiện ích ST-Link Upgrade.
> 3. Phân biệt được các khu vực chức năng trên Kit STM32F407VET6 (F4VE): Vị trí chip vi điều khiển, thạch anh 8 MHz, thạch anh 32.768 kHz, cổng nạp SWD, cổng Serial J6, các phím bấm Onboard (WK_UP, K0, K1, RESET) và các LED Onboard (D1, D3).
> 4. Đấu nối chính xác 4 dây chuẩn SWD giữa mạch nạp ST-Link V2 và Kit F4VE (`SWDIO`, `SWCLK`, `GND`, `3.3V`).
> 5. Biên dịch và nạp thành công chương trình kiểm tra đầu tiên xuống chip, kích hoạt tính năng Reset and Run để chip tự động chạy sau khi nạp.
> 6. Nhận biết và tự khắc phục được 5 lỗi nạp mạch phổ biến: `No target connected`, `RDDI-DAP Error`, `Flash Download Failed`, xung đột nguồn điện và kẹt chân SWD do cấu hình nhầm GPIO.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Quy cách / Thông số kỹ thuật | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Tích hợp sẵn LED D1 (PA6), D3 (PA7), nút WK_UP (PA0) |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (chuẩn USB vỏ nhôm) | 01 | Hỗ trợ giao tiếp SWD tốc độ cao |
| 3 | Cáp nạp và kết nối | Cáp Micro-USB và chùm dây bus cái - cái 4 sợi | 01 bộ | Dây cắm chắc chắn, không bị lỏng tiếp xúc |
| 4 | Máy tính thực hành | Hệ điều hành Windows 10/11 64-bit | 01 | Có tối thiểu 2 cổng USB 2.0/3.0 hoạt động tốt |

### 1.2 Đặc tả giao tiếp nạp SWD trên Kit F4VE

Giao tiếp gỡ lỗi tuần tự **Serial Wire Debug (SWD)** là chuẩn kết nối 2 dây tín hiệu tốc độ cao của hãng ARM, thay thế chuẩn JTAG 20 chân cồng kềnh truyền thống:

```
    MẠCH NẠP ST-LINK V2                  KIT STM32F407VET6 (HEADER P1)
  ┌──────────────────────┐                ┌───────────────────────────┐
  │         3.3V (Pin 2) ├────────────────┤ 3.3V (Chân cấp nguồn MCU) │
  │        SWDIO (Pin 4) ├────────────────┤ SWDIO (PA13 - Dữ liệu SWD)│
  │        SWCLK (Pin 6) ├────────────────┤ SWCLK (PA14 - Xung nhịp)  │
  │          GND (Pin 8) ├────────────────┤ GND (Nối đất chung)       │
  └──────────────────────┘                └───────────────────────────┘
```

> [!WARNING] **CẢNH BÁO AN TOÀN NGUỒN ĐIỆN KHI NẠP MẠCH:**
> - Nếu Kit F4VE đã được cắm cáp Micro-USB cấp nguồn từ máy tính, **chỉ cần nối 3 dây: `SWDIO`, `SWCLK` và `GND`**. Tuyệt đối không cắm thêm dây `3.3V` từ ST-Link vào Kit để tránh xung đột hai nguồn cấp song song.
> - Nếu không dùng cáp Micro-USB, có thể cấp nguồn cho bo mạch thông qua chân `3.3V` của mạch nạp ST-Link V2.

---

## 2. QUY TRÌNH CÀI ĐẶT CÔNG CỤ PHẦN MỀM

### 2.1 Cài đặt Keil MDK-ARM và Device Family Pack (DFP)
1. Tải và cài đặt phần mềm **Keil MDK-ARM v5.x** từ trang chủ Keil/ARM.
2. Mở trình quản lý gói **Pack Installer** (biểu tượng hộp màu xanh lá cây trên thanh công cụ Keil).
3. Trong tab *Devices*, tìm kiếm dòng chip `STM32F407VE`.
4. Tại khung bên phải, tìm gói **Keil::STM32F4xx_DFP** và nhấn **Install** (hoặc **Update**) để tải thư viện CMSIS và file định nghĩa thanh ghi của dòng STM32F4.

### 2.2 Cài đặt STM32CubeMX và STM32CubeIDE
1. Tải bộ cài đặt **STM32CubeMX** và **STM32CubeIDE** từ trang chủ st.com.
2. Chạy file cài đặt với quyền Administrator. Trình cài đặt sẽ tự động tích hợp Java Runtime Environment và đăng ký các biến môi trường cần thiết.
3. Trong STM32CubeMX, vào menu *Help $\rightarrow$ Manage embedded software packages*, tích chọn và tải về gói firmware **STM32Cube MCU Package for STM32F4 Series** (phiên bản v1.28.0 trở lên).

### 2.3 Cài đặt Driver ST-Link và Cập nhật Firmware
1. Tải và giải nén gói driver **STSW-LINK009** (ST-Link USB driver signed for Windows).
2. Chạy file `dpinst_amd64.exe` để cài đặt driver. Khi cắm ST-Link V2 vào máy tính, Device Manager sẽ nhận diện thiết bị dưới mục: `Universal Serial Bus devices -> ST-Link Debug` hoặc `Ports (COM & LPT)`.
3. Mở phần mềm **STM32CubeProgrammer** hoặc tiện ích *ST-Link Upgrade*, nhấn *Device Connect* rồi chọn *Upgrade* để nâng cấp firmware của ST-Link V2 lên bản mới nhất.

---

## 3. TẠO DỰ ÁN KIỂM THỬ ĐẦU TIÊN (BLINK LED PA6)

### 3.1 Cấu hình nhanh bằng STM32CubeMX
1. Khởi động STM32CubeMX $\rightarrow$ Nhấn **Access to MCU Selector**.
2. Nhập `STM32F407VE` vào ô tìm kiếm $\rightarrow$ Chọn dòng chip `STM32F407VETx` (LQFP100) $\rightarrow$ Nhấn **Start Project**.
3. **Cấu hình Pinout:**
   * Tại sơ đồ chân vi điều khiển, nhấp chuột trái vào chân **`PA6`** $\rightarrow$ Chọn **`GPIO_Output`** (LED D1 Onboard).
   * Tại tab *System Core $\rightarrow$ SYS*, mục *Debug* chọn **Serial Wire** (Bắt buộc phải bật để giữ lại chân PA13/PA14 cho mạch nạp).
   * Tại tab *System Core $\rightarrow$ RCC*, mục *HSE* chọn **Crystal/Ceramic Resonator** (Thạch anh ngoài 8 MHz).
4. **Cấu hình Xung nhịp (Clock Configuration):**
   * Đặt *Input frequency* = `8 MHz`.
   * Chọn đường dẫn qua bộ nhân tần Main PLL, chọn `HCLK` = **`168 MHz`**. Nhấn Enter để CubeMX tự động tính toán các hệ số chia $M=4, N=168, P=2, APB1=/4, APB2=/2$.
5. **Cấu hình Xuất dự án (Project Manager):**
   * Đặt tên dự án: `Lab00_Blink_Test`.
   * Mục *Toolchain / IDE*: Chọn **MDK-ARM** (Keil C) hoặc **STM32CubeIDE**.
   * Nhấn **Generate Code** để sinh mã nguồn tự động.

### 3.2 Mã nguồn chớp tắt LED kiểm thử trong hàm `main()`

Trong file `Core/Src/main.c`, chèn đoạn mã điều khiển nhấp nháy LED D1 Onboard tại vòng lặp chính:

```c
/* USER CODE BEGIN WHILE */
while (1)
{
    /* Đảo trạng thái đèn LED D1 Onboard tại chân PA6 (Active-Low) */
    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);
    
    /* Trễ 500ms dùng bộ định thời SysTick chuẩn */
    HAL_Delay(500);
    
/* USER CODE END WHILE */

/* USER CODE BEGIN 3 */
}
/* USER CODE END 3 */
```

### 3.3 Cấu hình nạp mạch trong Keil MDK
1. Nhấn chuột phải vào tên Project $\rightarrow$ Chọn **Options for Target** (phím tắt `Alt + F7`).
2. Mở tab **Debug**:
   * Tại góc trên bên phải, chọn **ST-Link Debugger**.
   * Nhấn nút **Settings** bên cạnh $\rightarrow$ Trong khung *SW Device*, phải nhìn thấy mã ID code của chip (ví dụ: `0x2BA01477 ARM CoreSight SW-DP`). Nếu khung này báo *No Target Connected*, kiểm tra lại dây nối SWD.
3. Mở tab con **Flash Download**:
   * Tích chọn ô **Reset and Run** (tự động khởi chạy vi điều khiển sau khi nạp Flash hoàn tất).
   * Khung *Programming Algorithm* phải có mục `STM32F4xx 512kB Flash`.
4. Nhấn **OK** $\rightarrow$ Nhấn phím `F7` để biên dịch (Build Target) $\rightarrow$ Nhấn phím `F8` (hoặc nút **LOAD**) để nạp chương trình vào chip.
5. Quan sát trên bo mạch Kit F4VE: Đèn LED D1 (màu đỏ cạnh chân PA6) bắt đầu chớp tắt với chu kỳ đúng 1 giây (500ms sáng, 500ms tắt).

---

## 4. BẢNG XỬ LÝ SỰ CỐ NẠP MẠCH THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng lỗi | Nguyên nhân cốt lõi | Cách xử lý triệt để |
|---|---|---|
| **No target connected** | Dây `SWDIO` hoặc `SWCLK` bị lỏng; cắm nhầm chân; chip chưa được cấp nguồn $3.3\text{V}$. | • Cắm chặt lại 4 dây SWD theo đúng bảng phân định.<br>• Đo kiểm tra chân VDD/3V3 trên kit có đủ $3.3\text{V}$ không.<br>• Giữ phím RESET trên kit, nhấn nút nạp trên Keil, nhả nút RESET ngay khi thanh tiến trình xuất hiện (*Connect under Reset*). |
| **RDDI-DAP Error** | Driver ST-Link bị lỗi hoặc firmware của mạch nạp ST-Link đã quá cũ. | • Dùng STM32CubeProgrammer chạy *ST-Link Upgrade* để cập nhật firmware.<br>• Đổi cổng cắm USB khác trên máy tính. |
| **Flash Download Failed** | Chưa nạp thuật toán lập trình Flash (Programming Algorithm) hoặc chọn sai dung lượng chip (512KB thay vì 1MB). | Mở Options for Target $\rightarrow$ Tab *Utilities / Debug Settings* $\rightarrow$ Tab *Flash Download* $\rightarrow$ Nhấn *Add* $\rightarrow$ Chọn đúng dòng `STM32F4xx 512kB Flash`. |
| **Sau khi nạp xong LED không chạy, phải nhấn nút RESET tay mới chạy** | Trong cài đặt nạp Flash của Keil chưa tích chọn tự động khởi chạy vi điều khiển. | Mở Options for Target $\rightarrow$ Tab *Debug* $\rightarrow$ *Settings* $\rightarrow$ Tab *Flash Download* $\rightarrow$ Tích chọn ô **Reset and Run**. |
| **Nạp được 1 lần, lần sau báo lỗi không nhận chip** | Trong CubeMX mục *SYS Debug* để mặc định là `No Debug`, khiến chân PA13/PA14 bị vô hiệu hóa chức năng SWD sau khi nạp code. | Giữ nút RESET cứng trên kit $\rightarrow$ Nhấn nạp code $\rightarrow$ Nhả nút RESET. Trong CubeMX, bắt buộc luôn đặt **SYS $\rightarrow$ Debug = Serial Wire**. |

---

## 5. BÀI TẬP THỰC HÀNH CỦNG CỐ

1. **Bài tập 1 (Đổi nhịp chớp LED D1):** Sửa đổi thời gian trễ trong hàm `HAL_Delay()` để đèn LED D1 nhấp nháy theo tín hiệu cấp cứu SOS: 3 lần chớp nhanh (150ms), 3 lần chớp chậm (500ms), 3 lần chớp nhanh (150ms), nghỉ 1000ms.
2. **Bài tập 2 (Làm chủ LED D3):** Thêm cấu hình chân `PA7` (LED D3 Onboard) ở chế độ Output Push-pull trong STM32CubeMX. Lập trình cho LED D1 và LED D3 nhấp nháy xen kẽ nhau (khi D1 sáng thì D3 tắt và ngược lại).
3. **Bài tập 3 (Gỡ lỗi thời gian thực):** Nhấn biểu tượng *Debug* (phím tắt `Ctrl + F5`) trong Keil C. Đặt một điểm dừng (Breakpoint) tại dòng `HAL_GPIO_TogglePin`, nhấn nút *Run* (`F5`) và dùng tính năng *Step Over* (`F10`) để quan sát từng bước chuyển mạch logic của chân vi điều khiển.

---

## 6. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Mức Đạt (100%) | Cần Cải thiện (50%) | Chưa Đạt (0%) |
|---|---|---|---|
| **Cài đặt môi trường IDE** | Cài đặt đầy đủ Keil C / CubeIDE, gói DFP STM32F4, CubeMX và driver ST-Link USB hoạt động ổn định | Cài đặt được công cụ nhưng chưa cập nhật được DFP hoặc driver nhận chập chờn | Không cài đặt được công cụ lập trình |
| **Đấu nối phần cứng SWD** | Đấu nối đúng chuẩn 4 dây SWD, hiểu rõ nguyên tắc an toàn nguồn điện, đo kiểm nguồn $3.3\text{V}$ chuẩn xác | Đấu nối được nhưng chưa giải thích được lý do an toàn khi cắm đồng thời cáp USB và ST-Link | Đấu sai chân nguồn hoặc làm ngắn mạch |
| **Biên dịch & Nạp thử nghiệm** | Tạo dự án CubeMX chuẩn, biên dịch 0 lỗi 0 cảnh báo, cấu hình *Reset and Run* nạp chương trình thành công | Nạp được chương trình nhưng phải ấn nút RESET thủ công mới chạy | Không nạp được chương trình xuống chip |
| **Xử lý sự cố nạp mạch** | Nhận diện và tự xử lý thành thạo các lỗi kết nối SWD phổ biến (*Connect under Reset*, cập nhật firmware) | Phải có sự hỗ trợ của giảng viên mới kết nối lại được chip | Không biết cách khắc phục lỗi kết nối |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [[Chương 00 - Lời nói đầu và Khung đề cương chi tiết|📖 Khung đề cương]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Lab 04A - Dieu khien nhap nhay LED PA6 Bare-metal va HAL|Bài tiếp: Lab 04A (LED Bare-metal & HAL) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_00 #environment #keil_c #cubemx #cubeide #stlink_v2 #swd #troubleshooting #f4ve
