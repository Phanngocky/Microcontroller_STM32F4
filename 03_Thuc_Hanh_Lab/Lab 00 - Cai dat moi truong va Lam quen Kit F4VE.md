> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407**
> [📖 Khung đề cương Chương 00](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2000%20(Mới)%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [📖 Lý thuyết Chương 01](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2001%20(Mới)%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md) | [[Lab 04A - Dieu khien nhap nhay LED PA6 Bare-metal va HAL|Bài tiếp: Lab 04A (GPIO Output) →]]

---

# Bài Thực hành Lab 00: Cài đặt Môi trường Phát triển và Làm quen Kit STM32F407VET6

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 1** (`Chương 01` – Làm quen hệ thống STM32F407, công cụ và Debugger).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã đọc **Chương 00 (Mới)** và **Chương 01 (Mới)**; chuẩn bị Kit F4VE, ST-Link V2 và cáp USB.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Bài thực hành nhập môn giúp sinh viên thiết lập bộ công cụ chính **Keil MDK-ARM v5** và **STM32CubeMX** *(STM32CubeIDE chỉ giới thiệu là tùy chọn thay thế)*, cài đặt driver ST-Link USB, nhận diện phần cứng Kit F4VE, đấu nối SWD an toàn, nạp thử dự án kiểm tra `Lab00_Blink_Test` (`PA6`), và bước đầu dùng **Keil Debugger** quan sát quá trình khởi động (`SP`, `PC`, Breakpoint, `Step Over`, thanh ghi `RCC`).

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có khả năng:
> 1. Cài đặt bộ công cụ chính **Keil MDK-ARM** (kèm gói `STM32F4xx_DFP`), **STM32CubeMX** và driver **ST-Link USB** *(STM32CubeIDE là tùy chọn tham khảo)*.
> 2. Nhận diện các khối chức năng trên Kit F4VE (MCU, thạch anh `HSE 8 MHz`, `LSE 32.768 kHz`, cổng `SWD`, phím `WK_UP`/`K0`/`K1`/`RESET`, LED `D1`/`D3`).
> 3. Đấu nối chuẩn SWD an toàn theo nhãn chân thực tế trên mạch nạp và hiểu rõ quy tắc cấp nguồn (`VTref` vs `3.3V`).
> 4. Biên dịch, nạp chương trình kiểm thử đầu tiên xuống chip (*Reset and Run*) và xử lý 5 lỗi kết nối SWD phổ biến.
> 5. Thực hành **Keil Debugger** cơ bản: đặt Breakpoint, `Run`, `Step Over`, xem biến trong *Watch* và quan sát `PC`, `SP` sau Reset để liên hệ với cơ chế khởi động ở `Chương 01`.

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
  │    VTref / 3.3V (*)  ├ - - - - - - - -┤ 3.3V (Xem lưu ý cấp nguồn)│
  │               SWDIO  ├────────────────┤ SWDIO (PA13 - Dữ liệu SWD)│
  │               SWCLK  ├────────────────┤ SWCLK (PA14 - Xung nhịp)  │
  │                 GND  ├────────────────┤ GND (Nối đất chung)       │
  └──────────────────────┘                └───────────────────────────┘
```
*(Lưu ý về sơ đồ chân: Số thứ tự chân trên đầu nối 10-pin hoặc 20-pin của ST-Link V2 phụ thuộc loại mạch nạp cụ thể; sinh viên **phải đối chiếu đúng nhãn chữ `SWDIO`, `SWCLK`, `GND`, `3.3V/VTref` in trên vỏ mạch nạp** trước khi cắm dây.)*

> [!WARNING] **CẢNH BÁO AN TOÀN NGUỒN ĐIỆN KHI NẠP MẠCH:**
> - **Phân biệt `VTref` và chân cấp nguồn `3.3V`:** Trên mạch nạp chuẩn, `VTref` chỉ dùng để nhận biết điện áp mục tiêu, không phải ngõ cấp nguồn. Chỉ dùng chân `3.3V` trên ST-Link để cấp nguồn cho Kit nếu đúng phiên bản mạch nạp hỗ trợ cấp nguồn và đủ dòng.
> - **Phương án chuẩn tại phòng thực hành:** Cấp nguồn cho Kit F4VE qua **cáp Micro-USB** riêng, và **chỉ nối 3 dây `SWDIO`, `SWCLK`, `GND`** từ ST-Link vào Kit. Tuyệt đối không cắm song song hai nguồn cấp.

---

## 2. QUY TRÌNH CÀI ĐẶT CÔNG CỤ PHẦN MỀM

### 2.1 Cài đặt Keil MDK-ARM và Device Family Pack (DFP)
1. Tải và cài đặt phần mềm **Keil MDK-ARM v5.x** từ trang chủ Keil/ARM.
2. Mở trình quản lý gói **Pack Installer** (biểu tượng hộp màu xanh lá cây trên thanh công cụ Keil).
3. Trong tab *Devices*, tìm kiếm dòng chip `STM32F407VE`.
4. Tại khung bên phải, tìm gói **Keil::STM32F4xx_DFP** và nhấn **Install** (hoặc **Update**) để tải thư viện CMSIS và file định nghĩa thanh ghi của dòng STM32F4.

### 2.2 Cài đặt STM32CubeMX *(và tùy chọn STM32CubeIDE)*
1. Tải và cài đặt **STM32CubeMX** từ trang chủ st.com *(công cụ cấu hình đồ họa và sinh mã chính đi kèm Keil MDK; STM32CubeIDE chỉ cài khi có nhu cầu dùng thay thế)*.
2. Trong STM32CubeMX, vào *Help $\rightarrow$ Manage embedded software packages*, tải gói **STM32Cube MCU Package for STM32F4 Series** (v1.27+ / v1.28+).

### 2.3 Cài đặt Driver ST-Link và lưu ý Firmware
1. Tải và cài đặt gói driver **STSW-LINK009** (ST-Link USB driver for Windows).
2. Khi cắm ST-Link V2, kiểm tra Device Manager hiển thị `ST-Link Debug`.
3. **Lưu ý về nâng cấp Firmware:** Chỉ cập nhật firmware qua *ST-Link Upgrade* khi mạch nạp gặp lỗi kết nối hoặc phiên bản quá cũ. Phân biệt ST-Link chính hãng với các mạch nạp tương thích/clone (một số mạch clone không hỗ trợ quy trình nâng cấp firmware giống thiết bị chính hãng).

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
3. **Bài tập 3 (Gỡ lỗi & Quan sát khởi động trên Keil Debugger):** Nhấn *Debug* (`Ctrl + F5`) trong Keil C. Khi dừng ngay sau Reset, quan sát thanh ghi **`SP` (`R13`)** và **`PC` (`R15`)** trong cửa sổ *Registers* (liên hệ với quá trình nạp MSP và Reset Vector ở `Chương 01`); sau đó đặt Breakpoint tại `HAL_GPIO_TogglePin()`, nhấn *Run* (`F5`), dùng *Step Over* (`F10`) và quan sát `GPIOA->ODR` / `RCC->CFGR` trên *System Viewer*.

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
> [📖 Khung đề cương Chương 00](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2000%20(Mới)%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [📖 Lý thuyết Chương 01](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2001%20(Mới)%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md) | [[Lab 04A - Dieu khien nhap nhay LED PA6 Bare-metal va HAL|Bài tiếp: Lab 04A (GPIO Output) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_00 #environment #keil_c #cubemx #cubeide #stlink_v2 #swd #troubleshooting #f4ve
