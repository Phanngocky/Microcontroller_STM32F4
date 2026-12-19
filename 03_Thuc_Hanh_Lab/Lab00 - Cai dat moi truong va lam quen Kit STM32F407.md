> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 1)**
> [📖 Lý thuyết Chương 01](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2001%20%28Mới%29%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md) | [🏠 Khung đề cương Chương 00](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2000%20%28Mới%29%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [Bài tiếp: Lab2 →](Lab2%20-%20Co%20so%20lap%20trinh%20C%20nhung%20va%20CMSIS-Device.md)

---

# Bài Thực hành Lab00: Cài đặt Môi trường Phát triển và Làm quen Kit STM32F407VET6

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 1** (`Chương 01` – Làm quen hệ thống STM32F407, công cụ và Debugger).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Chuẩn bị trước buổi học:** Sinh viên **cài đặt sẵn Keil MDK-ARM, STM32CubeMX và driver ST-Link** trên máy cá nhân trước khi vào phòng thực hành. Thời gian 90 phút trên lớp tập trung vào kiểm tra môi trường, tạo dự án, nạp chương trình và thực hành Debugger *(giảng viên chuẩn bị sẵn máy tính/bộ cài dự phòng để hỗ trợ các trường hợp lỗi cài đặt)*.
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
| Chân | Chức năng |
|---|---|
| **`SWDIO`** | Đường dữ liệu gỡ lỗi (Serial Wire Debug Input/Output) |
| **`SWCLK`** | Đường xung nhịp gỡ lỗi (Serial Wire Clock) |
| **`GND`** | Mass chung giữa mạch nạp và Kit |
| **`VTref`** | Chân nhận biết điện áp tham chiếu mục tiêu (*không phải* ngõ cấp nguồn ra) |

*(Lưu ý về sơ đồ chân: Số thứ tự chân trên đầu nối 10-pin hoặc 20-pin của ST-Link V2 phụ thuộc loại mạch nạp cụ thể; sinh viên **phải đối chiếu đúng nhãn chữ `SWDIO`, `SWCLK`, `GND`, `VTref` / `3.3V` in trên vỏ mạch nạp** trước khi cắm dây.)*

> [!WARNING] **NGUYÊN TẮC ĐẤU NỐI VÀ AN TOÀN NGUỒN ĐIỆN:**
> 1. **Cấp nguồn riêng cho Kit:** Cấp nguồn cho Kit F4VE qua **cáp Micro-USB**.
> 2. **Nối các dây tín hiệu SWD:** Nối `SWDIO`, `SWCLK` và `GND` từ ST-Link vào Kit.
> 3. **Dùng `VTref` khi mạch nạp yêu cầu:** Nếu mạch ST-Link sử dụng chân tham chiếu điện áp (`VTref`), nối `VTref` với nguồn `3.3V` của Kit để mạch nạp nhận biết mức logic mục tiêu.
> 4. **Không nhầm `VTref` với ngõ cấp nguồn `3.3V`:** Trên mạch nạp chuẩn, `VTref` là ngõ vào tham chiếu, không phải ngõ ra cấp nguồn cho Kit.
> 5. **Điều kiện dùng ngõ ra `3.3V` của ST-Link:** Chỉ sử dụng ngõ ra `3.3V` của ST-Link để cấp nguồn cho Kit khi đã xác nhận đúng phiên bản mạch nạp hỗ trợ cấp nguồn, đủ dòng và không cắm đồng thời nguồn Micro-USB.

---

## 2. QUY TRÌNH CÀI ĐẶT CÔNG CỤ PHẦN MỀM

### 2.1 Vai trò các công cụ và gói phần mềm
- **Keil MDK-ARM:** Môi trường lập trình chính dùng để biên dịch, liên kết, nạp chương trình và gỡ lỗi (Debugger).
- **STM32CubeMX:** Công cụ cấu hình ngoại vi, thiết lập cây xung nhịp (Clock Tree) và sinh mã khởi tạo ban đầu.
- **STM32F4xx_DFP:** Gói hỗ trợ thiết bị trong Keil, cung cấp thông tin vi điều khiển, thuật toán nạp Flash và tệp định nghĩa thanh ghi CMSIS-Device cho dòng STM32F4.
- **STM32CubeF4 MCU Package:** Gói thư viện của ST trong CubeMX, cung cấp HAL, LL và các thành phần phần mềm cho STM32F4.

### 2.2 Cài đặt Keil MDK-ARM và Device Family Pack (DFP)
1. Tải và cài đặt phần mềm **Keil MDK-ARM v5.x** từ trang chủ Keil/ARM.
2. Mở trình quản lý gói **Pack Installer** (biểu tượng hộp màu xanh lá cây trên thanh công cụ Keil).
3. Trong tab *Devices*, tìm kiếm dòng chip `STM32F407VE`.
4. Tại khung bên phải, tìm gói **Keil::STM32F4xx_DFP** và nhấn **Install** (hoặc **Update**) để tải thư viện CMSIS và file định nghĩa thanh ghi của dòng STM32F4 *(phiên bản DFP có thể thay đổi theo thời điểm cập nhật)*.

### 2.3 Cài đặt STM32CubeMX *(và tùy chọn STM32CubeIDE)*
1. Tải và cài đặt **STM32CubeMX** từ trang chủ st.com *(công cụ cấu hình đồ họa và sinh mã chính đi kèm Keil MDK; STM32CubeIDE chỉ cài khi có nhu cầu dùng thay thế)*.
2. Trong STM32CubeMX, vào *Help $\rightarrow$ Manage embedded software packages*, tải gói **STM32Cube MCU Package for STM32F4 Series** *(phiên bản gói có thể cập nhật theo phát hành của ST, không cố định một số hiệu duy nhất)*.

### 2.4 Cài đặt Driver ST-Link và lưu ý Firmware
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
   * Đối chiếu bảng thông số Clock chuẩn bên dưới để sử dụng thống nhất cho các bài thực hành sau:

| Thông số | Giá trị chuẩn |
|---|---|
| **HSE** | `8 MHz` |
| **SYSCLK** | `168 MHz` |
| **HCLK** | `168 MHz` |
| **PCLK1** (APB1 Peripheral) | `42 MHz` |
| **PCLK2** (APB2 Peripheral) | `84 MHz` |
| **APB1 Timer Clock** | `84 MHz` |
| **APB2 Timer Clock** | `168 MHz` |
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

> [!NOTE] **Giải thích trạng thái Active-Low của LED D1 (`PA6`):**
> Trên Kit F4VE, LED D1 được đấu cực Anode lên nguồn `3.3V` qua điện trở hạn dòng và cực Cathode nối vào chân `PA6`. Do đó:
> - Khi `PA6` ở mức **`LOW` (`0`)**: có dòng điện đi từ `3.3V` qua LED về chân vi điều khiển $\rightarrow$ **LED sáng**.
> - Khi `PA6` ở mức **`HIGH` (`1`)**: hai đầu LED đẳng thế $\rightarrow$ **LED tắt**.
> - Hàm `HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6)` đảo bit trạng thái của chân `PA6` giữa `0` và `1` sau mỗi khoảng trễ `HAL_Delay(500)`.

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
| **No target connected** | Dây `SWDIO` hoặc `SWCLK` bị lỏng; cắm nhầm chân; chip chưa được cấp nguồn $3.3\text{V}$. | • Cắm đúng các dây SWD theo sơ đồ kết nối, bao gồm `SWDIO`, `SWCLK`, `GND` và `VTref` nếu mạch nạp yêu cầu.<br>• Đo kiểm tra chân VDD/3V3 trên kit có đủ $3.3\text{V}$ không.<br>• Giữ phím RESET trên kit, nhấn nút nạp trên Keil, nhả nút RESET ngay khi thanh tiến trình xuất hiện (*Connect under Reset*). |
| **RDDI-DAP Error** *(kiểm tra thông báo lỗi cụ thể trên phiên bản Keil đang dùng)* | Có thể do driver ST-Link lỗi, cáp USB kém, thiếu nguồn mục tiêu, lỏng kết nối SWD hoặc firmware mạch nạp quá cũ. | • Kiểm tra lại driver trong *Device Manager*, thử đổi cáp/cổng USB khác và kiểm tra nguồn $3.3\text{V}$ trên Kit.<br>• Kiểm tra lại dây `SWDIO`, `SWCLK`, `GND`, `VTref`.<br>• Chỉ dùng STM32CubeProgrammer chạy *ST-Link Upgrade* khi xác nhận cần cập nhật firmware và mạch nạp hỗ trợ. |
| **Flash Download Failed** | Chưa nạp thuật toán lập trình Flash (Programming Algorithm) hoặc chọn sai dung lượng chip (512KB thay vì 1MB). | Mở Options for Target $\rightarrow$ Tab *Utilities / Debug Settings* $\rightarrow$ Tab *Flash Download* $\rightarrow$ Nhấn *Add* $\rightarrow$ Chọn đúng dòng `STM32F4xx 512kB Flash`. |
| **Sau khi nạp xong LED không chạy, phải nhấn nút RESET tay mới chạy** | Trong cài đặt nạp Flash của Keil chưa tích chọn tự động khởi chạy vi điều khiển. | Mở Options for Target $\rightarrow$ Tab *Debug* $\rightarrow$ *Settings* $\rightarrow$ Tab *Flash Download* $\rightarrow$ Tích chọn ô **Reset and Run**. |
| **Nạp được 1 lần, lần sau báo lỗi không nhận chip** | Trong CubeMX mục *SYS Debug* để mặc định là `No Debug`, khiến chân PA13/PA14 bị vô hiệu hóa chức năng SWD sau khi nạp code. | Giữ nút RESET cứng trên kit $\rightarrow$ Nhấn nạp code $\rightarrow$ Nhả nút RESET. Trong CubeMX, bắt buộc luôn đặt **SYS $\rightarrow$ Debug = Serial Wire**. |

---

## 5. BÀI TẬP THỰC HÀNH CỦNG CỐ

1. **Bài tập 1 (Đổi nhịp chớp LED D1 theo chuỗi SOS):** Sửa đổi thời gian sáng/tắt bằng `HAL_Delay()` để LED D1 phát tín hiệu SOS theo bảng quy ước sau:

| Giai đoạn | Thời gian sáng (`PA6 = LOW`) | Thời gian tắt (`PA6 = HIGH`) | Ghi chú |
|---|---|---|---|
| **3 chớp ngắn (`S`)** | `150 ms` mỗi lần | `150 ms` giữa các lần chớp; `300 ms` sau chữ `S` | Tách rõ từng xung và khoảng nghỉ giữa nhóm |
| **3 chớp dài (`O`)** | `500 ms` mỗi lần | `150 ms` giữa các lần chớp; `300 ms` sau chữ `O` | Tạo xung dài phân biệt với `S` |
| **3 chớp ngắn (`S`)** | `150 ms` mỗi lần | `150 ms` giữa các lần chớp; `1000 ms` sau cả chuỗi SOS | Nghỉ 1 giây trước khi lặp lại chu kỳ mới |

2. **Bài tập 2 (Làm chủ LED D3):** Thêm cấu hình chân `PA7` (LED D3 Onboard) ở chế độ Output Push-pull trong STM32CubeMX. Lập trình cho LED D1 và LED D3 nhấp nháy xen kẽ nhau (khi D1 sáng thì D3 tắt và ngược lại).
3. **Bài tập 3 (Gỡ lỗi & Quan sát khởi động trên Keil Debugger):** Thực hiện theo trình tự 7 bước sau và ghi nhận kết quả quan sát:
   1. **Nạp và vào Debug Mode:** Nhấn `Ctrl + F5` (*Start/Stop Debug Session*) trong Keil MDK.
   2. **Reset MCU:** Nhấn nút *Reset* trên thanh công cụ Debug để đưa CPU về trạng thái ngay sau Reset.
   3. **Quan sát `SP` (`R13`) và `PC` (`R15`):** Mở cửa sổ *Registers*, ghi lại giá trị khởi tạo của `SP` (nạp từ phần tử đầu tiên của Vector Table) và `PC` (địa chỉ của `Reset_Handler`).
   4. **Quan sát địa chỉ bộ nhớ Vector Table:** Mở cửa sổ *Memory 1* tại `0x08000000` (hoặc `0x00000000` khi alias Flash) để đối chiếu giá trị 32-bit đầu tiên với `SP` và từ tiếp theo với `PC`.
   5. **Đặt Breakpoint tại `HAL_GPIO_TogglePin()`:** Nhấp vào lề trái dòng `HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6);` trong `main.c` để đặt điểm dừng.
   6. **Run và Step Over:** Nhấn *Run* (`F5`) để dừng tại Breakpoint, sau đó nhấn *Step Over* (`F10`) qua từng lệnh và quan sát giá trị `PC` thay đổi theo từng lệnh đang dừng.
   7. **Quan sát `GPIOA->ODR`:** Mở *Peripherals $\rightarrow$ System Viewer $\rightarrow$ GPIOA*, kiểm tra bit `ODR6` đổi trạng thái sau khi bước qua `HAL_GPIO_TogglePin()` và đối chiếu với trạng thái sáng/tắt của LED D1 trên Kit.

---

## 6. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC)

| Tiêu chí | Mức Đạt (100%) | Cần Cải thiện (50%) | Chưa Đạt (0%) |
|---|---|---|---|
| **Cài đặt môi trường IDE** | Cài đặt đầy đủ **Keil MDK-ARM + gói DFP STM32F4**, **STM32CubeMX** và driver ST-Link USB hoạt động ổn định *(CubeIDE là tùy chọn tham khảo)* | Cài đặt được công cụ nhưng chưa cập nhật được DFP hoặc driver nhận chập chờn | Không cài đặt được công cụ lập trình |
| **Đấu nối phần cứng SWD** | Đấu nối đúng các dây SWD theo sơ đồ kết nối, hiểu rõ vai trò `VTref` và nguyên tắc an toàn nguồn điện, đo kiểm nguồn $3.3\text{V}$ chuẩn xác | Đấu nối được nhưng chưa giải thích được lý do an toàn khi cấp nguồn USB và nối `VTref`/ST-Link | Đấu sai chân nguồn hoặc làm ngắn mạch |
| **Biên dịch & Nạp thử nghiệm** | Tạo dự án CubeMX chuẩn, biên dịch 0 lỗi 0 cảnh báo, cấu hình *Reset and Run* nạp chương trình thành công | Nạp được chương trình nhưng phải ấn nút RESET thủ công mới chạy | Không nạp được chương trình xuống chip |
| **Xử lý sự cố nạp mạch** | Nhận diện và tự xử lý thành thạo các lỗi kết nối SWD phổ biến (*Connect under Reset*, kiểm tra driver/nguồn/dây nối) | Phải có sự hỗ trợ của giảng viên mới kết nối lại được chip | Không biết cách khắc phục lỗi kết nối |
| **Sử dụng Debugger** | Đặt được Breakpoint, sử dụng thành thạo *Run* (`F5`), *Step Over* (`F10`); quan sát và giải thích được `PC`, `SP` và `GPIOA->ODR` | Thực hiện được một số thao tác Debug nhưng chưa giải thích được ý nghĩa thanh ghi | Không sử dụng được Debugger hoặc không xác định được trạng thái chương trình |

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 1)**
> [📖 Lý thuyết Chương 01](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2001%20%28Mới%29%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md) | [🏠 Khung đề cương Chương 00](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2000%20%28Mới%29%20-%20Lời%20nói%20đầu%20và%20Khung%20đề%20cương%20chi%20tiết.md) | [Bài tiếp: Lab2 →](Lab2%20-%20Co%20so%20lap%20trinh%20C%20nhung%20va%20CMSIS-Device.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #lab #lab_00 #environment #keil_c #cubemx #cubeide #stlink_v2 #swd #troubleshooting #f4ve
