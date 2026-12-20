> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 02: Cơ sở ngôn ngữ C trong lập trình Bare-Metal](Chương%2002%20(Mới)%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 04: Bộ định thời System Tick Timer (SysTick) →](Chương%2004%20(Mới)%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md)

---

# Chương 3: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này vận dụng nền tảng ngôn ngữ C, con trỏ, cấu trúc và thao tác trường bit ở Chương 2 để xây dựng năng lực điều khiển **Cổng vào ra đa năng (GPIO)** trên **Kit STM32F407VET6 (F4VE)** từ project mẫu `STM32F407VET6_F4VE_BASE`:
> - **Kiến trúc phần cứng và thanh ghi (Mục 3.1):** Sơ đồ chân I/O (RM0090 Rev 21, Figure 25) phân rã thành 4 khối (`① Chọn chế độ`, `② Ngõ ra`, `③ Ngõ vào`, `④ Kéo nội`), luồng tín hiệu vào/ra, Push-Pull/Open-Drain, Floating, Pull-up/Pull-down, giới hạn dòng theo Datasheet DS8626, dội phím cơ học và hệ thống thanh ghi CMSIS.
> - **Triển khai 3 phương thức (Mục 3.2 – 3.3):** Cấu hình bằng **STM32CubeMX / HAL** (phương thức triển khai chính trên lớp), kiểm chứng thanh ghi trên **Keil Debugger**, đối chiếu thao tác thanh ghi **CMSIS-Device** (kèm ví dụ đóng gói `my_gpio.h/.c`), và phân tích địa chỉ/offset Bare-metal.
> - **Ứng dụng không chặn & Chẩn đoán lỗi (Mục 3.4 – 3.5):** Chống dội phím hai cạnh phi khóa, quy trình khởi tạo an toàn 4 bước tránh lóe LED Active-Low, chẩn đoán các lỗi điển hình và xây dựng ứng dụng điều khiển nhiều LED/nút nhấn theo **Máy trạng thái hữu hạn (FSM)**.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, người học có khả năng:
> 1. Phân tích cấu trúc phần cứng một chân GPIO trên STM32F407 (RM0090 Rev 21, Figure 25), giải thích rõ luồng xuất (`ODR/BSRR → Output Driver → chân`), luồng nhập (`chân → Input Driver → IDR`) và vai trò 4 khối (`①–④`).
> 2. Phân biệt Push-Pull với Open-Drain (kèm điều kiện nguồn cấp khi kéo lên `5 V` trên chân `FT`); giải thích Floating, Pull-up/Pull-down, Active-High/Active-Low, `OSPEEDR`, giới hạn dòng Datasheet DS8626 và hiện tượng dội phím.
> 3. Tra cứu trạng thái sau Reset và chức năng của các thanh ghi GPIO (`MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `IDR`, `ODR`, `BSRR`, `AFR`); giải thích vì sao `BSRR` tránh Read-Modify-Write cho thao tác SET/RESET độc lập.
> 4. Cấu hình chân GPIO trên **STM32CubeMX**, lập trình điều khiển LED (`PA6`, `PA7`) và đọc nút nhấn (`PA0`, `PE3`, `PE4`) bằng **HAL**; đối chiếu và tự viết lại bằng **CMSIS-Device** và phân tích địa chỉ Bare-metal.
> 5. Áp dụng quy trình khởi tạo an toàn 4 bước cho tải Active-Low, chống dội phím hai cạnh phi khóa và xây dựng ứng dụng FSM đơn giản không chặn CPU, kiểm chứng trực tiếp trên **Debugger**.

> [!NOTE] **Phân định phạm vi 2 buổi học (Buổi 04–05) và Liên kết thực hành (`Lab3a`, `Lab3b`):**
> - **Kiến thức bắt buộc trên lớp (2 buổi):** Kiến trúc 4 khối GPIO, Push-Pull/Open-Drain, giới hạn dòng DS8626, thanh ghi `MODER`/`OTYPER`/`PUPDR`/`IDR`/`ODR`/`BSRR`, ví dụ `PA6` & `PA0`/`PE3`/`PE4`, quy trình CubeMX/HAL → Debugger → CMSIS → Bare-metal, khởi tạo an toàn 4 bước, chống dội hai cạnh, bộ đếm `00–99` và quét LED 7 đoạn trực tiếp bằng GPIO.
> - **Nội dung đọc thêm / Tự học:** Bảng đầy đủ `AF0–AF15` (tra Datasheet DS8626 khi cần), thanh ghi khóa `LCKR` và `HAL_GPIO_LockPin()`, driver tổng quát `my_gpio.h/.c` (Mục 3.2.2), các bài khảo sát nâng cao (`Q3.6–Q3.13`).
> - **Phạm vi hiển thị & ngoài phạm vi chương:** LCD 16×2 trong `Lab3b` chỉ dừng ở điều khiển hiển thị song song cơ bản bằng GPIO; các giao thức giao tiếp ngoại vi (I2C, SPI, UART) thuộc học phần *Ghép nối ngoại vi*.
> - **Liên kết thực hành:** Kế thừa project mẫu `STM32F407VET6_F4VE_BASE` (đã chốt `HSE 8 MHz`, `SYSCLK 168 MHz`, `SWD` ở Chương 1); kiểm chứng qua **Lab3a** (Buổi 04: GPIO Output LED `PA6` HAL/CMSIS/Bare-metal) và **Lab3b** (Buổi 05: đọc nút `PA0`/`PE3`/`PE4`, đo dội phím bằng Oscilloscope, bộ đếm `00–99`, quét 2 LED 7 đoạn & LCD cơ bản).

---

## 3.1 Kiến trúc phần cứng và hệ thống thanh ghi GPIO

### 3.1.1 Kiến trúc phần cứng của chân GPIO trên STM32F407

Khác với một công tắc đơn giản nối trực tiếp CPU ra vỏ chip, mỗi chân GPIO của STM32F407 là một nút giao tiếp đa cấu hình:

- **Phân biệt 4 lớp khái niệm của một chân I/O:** Tách bạch **chân vật lý trên vỏ IC** (gói LQFP100), **chân logic trong cổng GPIO** (ví dụ `PA6`), **thanh ghi điều khiển** (`GPIOA->ODR` lưu trạng thái logic yêu cầu ở tầng lái) và **tín hiệu điện thực tế trên mạch** (phụ thuộc kiểu mạch, trở kéo và tải ngoài).
- **Hướng tín hiệu và khả năng đọc lại:** Từng chân cấu hình độc lập làm **Input** hoặc **Output**. Ngay cả khi cấu hình Output, đường đệm đầu vào vẫn nối tới chân vật lý nên `IDR` phản ánh mức điện áp thực tế tại chân (rất hữu ích để kiểm tra chạm tải hoặc giao tiếp Open-Drain), tuy nhiên điều này không đồng nghĩa mọi chân Output đều là giao tiếp hai chiều tự động.
- **Đa cấu trúc điện học và bảo vệ:** Tầng ngõ ra chuyển đổi giữa **Push-Pull** và **Open-Drain** (`OSPEEDR` chỉnh độ dốc sườn); phía ngõ vào có **Schmitt Trigger** và **điện trở kéo nội (`PUPDR`)**. Ngoài GPIO số, chân hỗ trợ **Alternate Function (`AF0–AF15`)** hoặc **Analog**. Chỉ các chân đạt chuẩn **`FT`** (*Five-volt tolerant*, tra bảng Pinout của Datasheet DS8626) mới chịu được `5 V` theo đúng điều kiện nguồn cấp.

<div align="center">

![Sơ đồ cấu trúc tổng quát một chân I/O chịu điện áp 5 V trên STM32F407](images/ch03/fig_3_1_gpio_5v_tolerant.png)

*Hình 3.1 – Cấu trúc phần cứng tổng quát một chân I/O chịu điện áp `5 V` trên STM32F407 (Phỏng theo RM0090 Rev 21, Figure 25 – "Basic structure of a five-volt tolerant I/O port bit").*

</div>

### 3.1.2 Sơ đồ khối và chức năng các khối

Để tập trung vào phần điều khiển GPIO cốt lõi mà không bị quá tải bởi các nhánh chuyên sâu (diode ESD, đường Analog tới ADC/DAC, bộ ghép kênh AF tới Timer/UART/SPI), ta gom sơ đồ Hình 3.1 thành **4 khối chức năng ①–④** trên **Hình 3.2**:

<div align="center">

![Sơ đồ phân rã 4 khối chức năng cốt lõi của một chân GPIO](images/ch03/fig_3_2_gpio_4blocks.png)

*Hình 3.2 – Sơ đồ phân rã 4 khối chức năng cốt lõi của một chân GPIO: Khối ① Chọn chế độ, Khối ② Tầng lái ngõ ra, Khối ③ Tầng đệm ngõ vào và Khối ④ Điện trở kéo nội (Phỏng theo RM0090 Rev 21, Figure 25).*

</div>

**Hai luồng tín hiệu chính qua chân I/O trên Hình 3.2:**
1. **Luồng xuất (Output Path):** `ODR` / `BSRR` → **Khối ② (Output Driver)** → **chân vật lý**. Đường lái đầu ra chỉ được phép điều khiển chân khi **Khối ①** cấu hình chân ở chế độ Output (hoặc AF); khi ở chế độ Input hoặc Analog, Khối ② ngắt (trở kháng cao).
2. **Luồng nhập (Input Path):** **chân vật lý** → **Khối ③ (Input Driver – Schmitt Trigger)** → **`IDR`**. Đường đệm đầu vào vẫn phản ánh mức điện áp thực tế tại chân ngay cả khi chân đang cấu hình Output (cho phép CPU đọc lại `IDR` để kiểm chứng điện áp thật trên chân, khác với việc chân được cấu hình ở chế độ Input để nhận tín hiệu từ ngoài).
3. **Ổn định mức áp nền:** **Khối ④ (Pull-up / Pull-down)** đóng hoặc ngắt điện trở kéo nội trực tiếp lên nút chân vật lý để cố định mức điện áp nền (tự động ngắt khi chuyển sang Analog).

| Khối | Tên trong RM0090 Rev 21 | Thanh ghi / bit liên quan | Trường / Hàm HAL tương ứng |
| :-: | :--- | :--- | :--- |
| **① Chọn chế độ** | *I/O configuration, alternate function selection* | `MODER`, `AFRL`, `AFRH` | `GPIO_InitTypeDef.Mode`, `.Alternate` |
| **② Ngõ ra** | *Output driver, output control* | `ODR`, `BSRR`, `OTYPER`, `OSPEEDR` | `HAL_GPIO_WritePin()`, `.Mode` (`PP`/`OD`), `.Speed` |
| **③ Ngõ vào** | *Input driver (Schmitt trigger)* | `IDR` | `HAL_GPIO_ReadPin()` |
| **④ Kéo nội** | *Pull-up / pull-down* | `PUPDR` | `GPIO_InitTypeDef.Pull` |

*Bảng 3.1 – Đối chiếu 4 khối chức năng GPIO giữa RM0090, thanh ghi CMSIS và thư viện HAL.*

| Bước | Câu hỏi thiết kế cần giải quyết | Khối (`①–④`) | Thanh ghi đích |
| :-: | :--- | :-: | :--- |
| **1** | Chân làm Input, Output, chức năng thay thế (AF) hay Analog? | **①** | `MODER` |
| **2** | Nếu là Output (hoặc AF), dùng Push-Pull hay Open-Drain? | **②** | `OTYPER` |
| **3** | Độ dốc sườn chuyển mạch cần mức nào? | **②** | `OSPEEDR` |
| **4** | Trạng thái áp nghỉ mặc định của chân khi hở mạch là gì? | **④** | `PUPDR` |
| **5** | Đọc mức điện áp thực tế tại chân qua đâu? | **③** | `IDR` |
| **6** | Xuất hoặc đặt/xóa mức logic đầu ra bằng thanh ghi nào? | **②** | `ODR` / `BSRR` |
| **7** | Nếu chọn chế độ AF, ngoại vi nội ánh xạ mã `AF0–AF15` nào? | **①** | `AFR[0]` / `AFR[1]` |

*Bảng 3.2 – Trình tự 7 bước chọn thanh ghi GPIO theo 4 khối chức năng.*

### 3.1.3 Nguyên lý hoạt động chi tiết của các khối chức năng

#### 1. Khối ② – Tầng lái ngõ ra (Push-Pull, Open-Drain, tốc độ sườn và giới hạn dòng)

Tầng lái ngõ ra dùng cặp transistor P-MOS (kéo lên $V_{DD}$) và N-MOS (kéo xuống $V_{SS}$) theo hai chế độ (**Hình 3.3** và **Hình 3.4**):

<div align="center">

![Cấu trúc mạch ngõ ra cực máng hở Open-Drain với Transistor N-MOS](images/ch03/fig_3_3_open_drain_circuit.png)

*Hình 3.3 – Cấu trúc mạch ngõ ra cực máng hở (Open-Drain Output) thuộc Khối ② với Transistor N-MOS (Nguồn: Giáo trình STM32F4, minh họa theo RM0090).*

</div>

<div align="center">

![Cấu trúc mạch ngõ ra đẩy kéo Push-Pull với cặp Transistor P-MOS và N-MOS](images/ch03/fig_3_4_push_pull_circuit.png)

*Hình 3.4 – Cấu trúc mạch ngõ ra đẩy-kéo (Push-Pull Output) thuộc Khối ② với cặp Transistor P-MOS và N-MOS (Nguồn: Giáo trình STM32F4, minh họa theo RM0090).*

</div>

- **Push-Pull (`OTYPER = 0`):** P-MOS và N-MOS hoạt động luân phiên; mức `1` chủ động cấp dòng lên $V_{DD}$ (`3,3 V`), mức `0` chủ động rút dòng xuống $V_{SS}$ (`0 V`). Dùng cho LED, tín hiệu điều khiển logic thông thường.
- **Open-Drain (`OTYPER = 1`):** P-MOS ngắt hoàn toàn; mức `0` kéo xuống `0 V` qua N-MOS, mức `1` đưa chân vào trở kháng cao (**High-Z**), cần điện trở kéo lên ngoài để có mức HIGH (ứng dụng nối dây chung Wired-AND như I2C, 1-Wire).
  - **Cảnh báo an toàn khi kéo lên `5 V`:** Không được mặc nhiên kéo chân Open-Drain lên `5 V` trong mọi trạng thái nguồn. Việc kéo lên `5 V` chỉ hợp lệ khi chân đạt chuẩn **`FT`** (tra Datasheet DS8626), **tắt trở kéo nội**, điện áp chân không vượt giới hạn theo $V_{DD}$ ($V_{DD} + 4\text{ V}$ trong dải cho phép), dòng nằm trong giới hạn và **đặc biệt khi MCU đã được cấp nguồn $V_{DD}$ hợp lệ** (nếu MCU chưa cấp nguồn $V_{DD} = 0\text{ V}$, áp `5 V` bên ngoài có thể vượt ngưỡng chịu đựng chân hoặc rò dòng ngược qua mạch bảo vệ làm hỏng chip).

| Tiêu chí so sánh | Push-Pull (`OTYPER = 0`) | Open-Drain (`OTYPER = 1`) |
|:---|:---|:---|
| **Cấu tạo tầng lái** | Cặp P-MOS (kéo lên) và N-MOS (kéo xuống) | Chỉ dùng N-MOS kéo xuống (P-MOS ngắt) |
| **Xuất mức logic `0`** | Chủ động kéo xuống GND (`0 V`) | Chủ động kéo xuống GND (`0 V`) |
| **Xuất mức logic `1`** | Chủ động kéo lên `VDD` (`3,3 V`) | Ngắt transistor (High-Z); cần trở kéo lên ngoài |
| **Ứng dụng tiêu biểu** | Lái LED, tín hiệu điều khiển logic | Bus dây chung (Wired-AND), phối hợp mức áp chân `FT` |

*Bảng 3.3 – So sánh hai chế độ tầng lái ngõ ra Push-Pull và Open-Drain.*

> [!WARNING] **Giới hạn dòng GPIO theo Datasheet STM32F407xx (DS8626 Rev 10, Section 5):**
> - **Giới hạn tuyệt đối (Absolute Maximum Ratings):** Dòng tối đa trên mỗi chân I/O là **`25 mA`**; tổng dòng qua các chân nguồn **`I_VDD = 240 mA`** và **`I_VSS = 240 mA`**. Đây là **ngưỡng chịu đựng phá hủy tối đa của đường nguồn**, tuyệt đối **không** lấy `25 mA/chân` làm dòng thiết kế liên tục hay lấy `240 mA` làm ngân sách dòng GPIO dùng tùy ý.
> - **Dòng vận hành đảm bảo mức logic:** Mức điện áp ngõ ra `V_OL` / `V_OH` chuẩn được đảm bảo ở dòng khoảng **`±8 mA`** (có thể lên tới **`±20 mA`** khi nới lỏng ngưỡng điện áp `V_OL` / `V_OH` theo Datasheet). Với tải lớn (rơ-le, động cơ, nhiều LED), bắt buộc dùng transistor hoặc IC đệm.

- **Tốc độ sườn (`OSPEEDR`):** Chỉnh độ dốc sườn chuyển mạch của tầng lái (không phải thanh ghi chỉnh baud rate UART hay tần số SPI). Chọn `Low speed` cho LED và nút nhấn để giảm dòng đỉnh và nhiễu EMI.

#### 2. Khối ③ và Khối ④ – Tầng đệm ngõ vào, điện trở kéo nội và hiện tượng dội phím

- **Schmitt Trigger (Khối ③):** Có trễ ngưỡng (Hysteresis) giúp lọc nhiễu chuyển tiếp rồi chốt mức logic vào `IDR`.
- **Floating vs Điện trở kéo nội (Khối ④):** Chân Input để `No pull` (`PUPDR = 00`) khi hở mạch sẽ bị thả nổi, dễ bắt nhiễu. Điện trở kéo nội (`~40 kΩ`, dải `30–50 kΩ` theo DS8626) cố định mức áp nghỉ khi nút hở.
- **Hiện tượng dội phím cơ học:** Khi nhấn hoặc nhả nút cơ khí, tiếp điểm nảy nhiều lần tạo chuỗi xung dội. Khoảng **`5 ms – 20 ms`** nêu trong giáo trình là khoảng tham khảo phổ biến; **thời gian chống dội thực tế là một tham số thiết kế phụ thuộc loại nút nhấn** (không xem `20 ms` là hằng số cứng cho mọi linh kiện, cần đo kiểm trên Oscilloscope ở **Lab3b**).

<div align="center">

![Mạch nút nhấn Pull-down PA0, Pull-up PE3/PE4 trên Kit F4VE và dạng sóng dội phím hai cạnh](images/ch03/fig_3_5_pullup_pulldown_debounce.png)

*Hình 3.5 – Mạch tương đương ba nút nhấn trên Kit F4VE (Pull-down cho `WK_UP`, Pull-up cho `K0`/`K1`) và dạng sóng dội tiếp điểm trước/sau lọc chống dội hai cạnh.*

</div>

| Nút nhấn trên Kit F4VE | Chân MCU | Mạch đấu nối khi nhấn | Trạng thái nhấn | Cấu hình trở kéo nội (`PUPDR`) |
|:---:|:---:|:---|:---:|:---:|
| **`WK_UP`** | `PA0` | Nối lên `3,3 V` | **Active-High (`1`)** | `Pull-down` (`10`) |
| **`K0`** | `PE4` | Nối xuống `GND` | **Active-Low (`0`)** | `Pull-up` (`01`) |
| **`K1`** | `PE3` | Nối xuống `GND` | **Active-Low (`0`)** | `Pull-up` (`01`) |

*Bảng 3.4 – Đặc tính điện và cấu hình trở kéo cho ba nút nhấn onboard trên Kit F4VE.*

#### 3. Khối ① – Chọn chế độ và trạng thái GPIO sau Reset

Bảng 3.5 cho biết giá trị thanh ghi **tại thời điểm ngay sau Reset**, trước khi chương trình người dùng cấu hình GPIO và trước khi có tác động của mã khởi tạo hoặc Debugger [RM0090 Rev 21, Mục 8.4.1–8.4.4]:

| Cổng GPIO | `MODER` sau Reset | `OSPEEDR` sau Reset | `PUPDR` sau Reset | Giải thích các bit khác `0` |
| :-: | :-: | :-: | :-: | :--- |
| **`GPIOA`** | `0xA800 0000` | `0x0C00 0000` | `0x6400 0000` | `PA15/14/13` = `AF0` (`JTDI`, `SWCLK`, `SWDIO`); `PA13` Very High Speed; `PA15/13` Pull-up, `PA14` Pull-down |
| **`GPIOB`** | `0x0000 0280` | `0x0000 00C0` | `0x0000 0100` | `PB4/PB3` = `AF0` (`NJTRST`, `JTDO`); `PB3` Very High Speed; `PB4` Pull-up |
| **`GPIOC`..`E`** | `0x0000 0000` | `0x0000 0000` | `0x0000 0000` | Toàn bộ 16 chân ở trạng thái Input Floating, Low Speed |

*Bảng 3.5 – Trạng thái mặc định ngay sau Reset của các thanh ghi cấu hình GPIO trên STM32F407 (Phỏng theo RM0090 Rev 21, Mục 8.4.1–8.4.4).*

### 3.1.4 Ví dụ cấu hình ngõ ra Push-Pull (`PA6` – Tải Active-Low)

Xét bài toán điều khiển **LED1 (`D1 – PA6`, Active-Low)** trên Kit F4VE (**Hình 3.6**): chỉ kích hoạt **Khối ①** và **Khối ②**. Vì LED1 là **tải Active-Low** (mức `0` sáng, mức `1` tắt) và `ODR` sau Reset bằng `0`, ta nạp trước mức nghỉ `HIGH` qua `BSRR` trước khi chuyển sang Output *(lưu ý: đây là trình tự khởi tạo an toàn cho tải Active-Low, không phải quy tắc cứng cho mọi loại tải — ví dụ tải Active-High lại cần mức nghỉ `0`)*.

<div align="center">

![Đường tín hiệu khi cấu hình PA6 làm ngõ ra Push-Pull kích hoạt Khối 1 và Khối 2](images/ch03/fig_3_6_pa6_minimal_path.png)

*Hình 3.6 – Đường tín hiệu khi cấu hình `PA6` làm ngõ ra Push-Pull điều khiển LED1: kích hoạt Khối ① (`MODER6 = 01`) và Khối ② (`OTYPER6 = 0`, `BSRR`), Khối ③ và ④ giữ nghỉ (Phỏng theo RM0090 Rev 21, Figure 25).*

</div>

```c
/* ===== PHẦN A: CẤU HÌNH AN TOÀN CHÂN PA6 (TẢI ACTIVE-LOW) ===== */
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;                       /* 1. Bật clock GPIOA trước khi truy cập */
(void)RCC->AHB1ENR;                                        /* Đồng bộ bus khi cần bảo đảm hoàn tất ghi */

GPIOA->BSRR   = (1UL << 6);                                /* 2. Nạp trước mức nghỉ HIGH (LED1 tắt) */
GPIOA->MODER  = (GPIOA->MODER & ~(3UL << 12)) | (1UL << 12); /* 3. Khối ①: MODER6 [13:12] = 01 (Output) */
GPIOA->OTYPER &= ~(1UL << 6);                              /* 4. Khối ②: OTYPER6 = 0 (Push-Pull) */

/* ===== PHẦN B: ĐIỀU KHIỂN BẬT / TẮT LED1 (Active-Low) BẰNG BSRR ===== */
GPIOA->BSRR = (1UL << (6U + 16U));                         /* BR6 = 1 -> PA6 = 0 V   -> LED1 SÁNG */
GPIOA->BSRR = (1UL << 6);                                  /* BS6 = 1 -> PA6 = 3,3 V -> LED1 TẮT  */
```

### 3.1.5 Hệ thống 10 thanh ghi GPIO chuẩn CMSIS

Mỗi cổng GPIO trên bus AHB1 gồm **10 thanh ghi 32-bit** liên tiếp theo cấu trúc `GPIO_TypeDef` [RM0090 Rev 21, Mục 8.4.11 – Table 40]:

| Offset | Thanh ghi (CMSIS) | Khối (`①–④`) | Tên đầy đủ | Chức năng chính |
| :-: | :--- | :-: | :--- | :--- |
| `+0x00` | `GPIOx->MODER` | **①** | Port mode register | Chế độ chân (`00` In, `01` Out, `10` AF, `11` Analog) – 2 bit/chân |
| `+0x04` | `GPIOx->OTYPER` | **②** | Port output type register | Kiểu ngõ ra (`0` Push-Pull, `1` Open-Drain) – 1 bit/chân |
| `+0x08` | `GPIOx->OSPEEDR` | **②** | Port output speed register | Độ dốc sườn (`00` Low … `11` Very High) – 2 bit/chân |
| `+0x0C` | `GPIOx->PUPDR` | **④** | Port pull-up/pull-down register | Trở kéo nội (`00` No pull, `01` Pull-up, `10` Pull-down) – 2 bit/chân |
| `+0x10` | `GPIOx->IDR` | **③** | Port input data register | Đọc mức logic thực tế tại 16 chân (Read-only) |
| `+0x14` | `GPIOx->ODR` | **②** | Port output data register | Đọc/Ghi thanh ghi chốt dữ liệu ngõ ra |
| `+0x18` | `GPIOx->BSRR` | **②** | Port bit set/reset register | Đặt/Xóa từng bit đơn lẻ (Write-only) |
| `+0x1C` | `GPIOx->LCKR` | **①–④** | Port configuration lock register | *(Đọc thêm)* Khóa thanh ghi cấu hình tới lần Reset kế tiếp |
| `+0x20` | `GPIOx->AFR[0]` | **①** | Alternate function low (`AFRL`) | Chọn mã `AF0–AF15` cho chân 0–7 (4 bit/chân) |
| `+0x24` | `GPIOx->AFR[1]` | **①** | Alternate function high (`AFRH`) | Chọn mã `AF0–AF15` cho chân 8–15 (4 bit/chân) |

*Bảng 3.6 – Bản đồ 10 thanh ghi 32-bit của mỗi cổng GPIO (Phỏng theo RM0090 Rev 21, Table 40).*

> [!WARNING] **Quy tắc bật Clock GPIO (`RCC->AHB1ENR`):**
> Phải bật clock cho cổng GPIO trong `RCC->AHB1ENR` trước khi đọc/ghi các thanh ghi của cổng đó. Việc đọc lại thanh ghi `RCC->AHB1ENR` (`(void)RCC->AHB1ENR;`) là biện pháp đồng bộ bus được dùng trong các tình huống cần bảo đảm thao tác cấp clock hoàn tất trước lệnh ghi ngoại vi kế tiếp (không đồng nghĩa mọi trường hợp đều bắt buộc phải đọc lại nếu giữa hai thao tác đã có độ trễ tự nhiên).

> [!NOTE] **Phân bổ chân Kit STM32F407VET6 (LQFP100, 82 I/O):**
> - Cổng `GPIOA–GPIOE` có đủ 16 chân/cổng; `GPIOH` chỉ có `PH0/PH1` (thạch anh `8 MHz`); không có `GPIOF/G/I` trên vỏ LQFP100.
> - **Chân chuẩn cố định:** `PA6` (`LED1`, Active-Low), `PA7` (`LED2`, Active-Low), `PA0` (`WK_UP`, Active-High), `PE4` (`K0`, Active-Low), `PE3` (`K1`, Active-Low), `PA13/14` (`SWD`), `PA9/10` (`USART1` — không dùng trong bài GPIO/Timer).

#### Bản đồ bit các thanh ghi trọng tâm

1. **`GPIOx->MODER` (`+0x00`, Khối ①):** `00` = Input, `01` = Output, `10` = AF, `11` = Analog (Hình 3.7).
2. **`GPIOx->OTYPER` (`+0x04`, Khối ②):** `0` = Push-Pull, `1` = Open-Drain (Hình 3.8).
3. **`GPIOx->OSPEEDR` (`+0x08`, Khối ②):** `00` Low, `01` Medium, `10` High, `11` Very High (Hình 3.9).
4. **`GPIOx->PUPDR` (`+0x0C`, Khối ④):** `00` No pull, `01` Pull-up, `10` Pull-down (Hình 3.10).
5. **`GPIOx->IDR` (`+0x10`, Khối ③):** Đọc mức áp thực tế tại chân vật lý (Hình 3.11).
6. **`GPIOx->ODR` (`+0x14`) & `GPIOx->BSRR` (`+0x18`, Khối ② – Hình 3.12 & Hình 3.13):**
   - Dùng `ODR |=` / `ODR &= ~` thực hiện chu trình 3 bước **Read-Modify-Write (`LDR → ORR/BIC → STR`)**, có nguy cơ mất cập nhật nếu ngắt ISR ghi cùng cổng chen ngang.
   - Một lần ghi **`BSRR`** (`BS[15:0]` đặt `1`, `BR[31:16]` xóa `0`) tránh được Read-Modify-Write khi SET/RESET các chân độc lập trên cùng cổng. Tuy nhiên, **`BSRR` không làm cho một chuỗi thao tác phần mềm nhiều bước trở thành nguyên tử** (ví dụ đọc `ODR` rồi ghi `BSRR` để Toggle vẫn có khoảng hở giữa hai lệnh).

<div align="center">

![Bản đồ bit thanh ghi GPIOx_MODER theo RM0090 Rev 21](images/ch03/fig_3_7_3_8_gpio_moder.png) &nbsp;&nbsp; ![Bản đồ bit thanh ghi GPIOx_OTYPER theo RM0090 Rev 21](images/ch04/fig_04_7_gpio_otyper.png)

*Hình 3.7 & Hình 3.8 – Bản đồ bit `GPIOx_MODER` và `GPIOx_OTYPER` (Phỏng theo RM0090 Rev 21, Mục 8.4.1–8.4.2).*

</div>

<div align="center">

![Bản đồ bit thanh ghi GPIOx_OSPEEDR theo RM0090 Rev 21](images/ch03/fig_3_9_3_10_gpio_ospeedr.png) &nbsp;&nbsp; ![Bản đồ bit và bảng cấu hình thanh ghi GPIOx_PUPDR trên STM32F407](images/ch04/fig_04_9_gpio_pupdr.png)

*Hình 3.9 & Hình 3.10 – Bản đồ bit `GPIOx_OSPEEDR` và `GPIOx_PUPDR` (Phỏng theo RM0090 Rev 21, Mục 8.4.3–8.4.4).*

</div>

<div align="center">

![Bản đồ bit thanh ghi ngõ vào GPIOx_IDR theo RM0090 Rev 21](images/ch03/fig_3_11_3_12_gpio_idr.png) &nbsp;&nbsp; ![Bản đồ bit thanh ghi dữ liệu ngõ ra GPIOx_ODR theo RM0090 Rev 21](images/ch04/fig_04_11_gpio_odr.png)

*Hình 3.11 & Hình 3.12 – Bản đồ bit `GPIOx_IDR` và `GPIOx_ODR` (Phỏng theo RM0090 Rev 21, Mục 8.4.5–8.4.6).*

</div>

<div align="center">

![Bản đồ bit thanh ghi đặt xóa đơn lẻ GPIOx_BSRR theo RM0090 Rev 21](images/ch03/fig_3_13_gpio_bsrr.png)

*Hình 3.13 – Bản đồ bit thanh ghi `GPIOx_BSRR` (Phỏng theo RM0090 Rev 21, Mục 8.4.7).*

</div>

7. **`GPIOx->AFR[0]` (`AFRL`, `+0x20`) & `GPIOx->AFR[1]` (`AFRH`, `+0x24`, Khối ①):** Khi cấu hình chế độ Alternate Function (`MODER = 10`), mỗi chân dùng 4 bit trong `AFR[0]` (chân `0–7`) hoặc `AFR[1]` (chân `8–15`) để chọn mã `AF0–AF15` theo Datasheet DS8626 *(không cần học thuộc toàn bộ bảng 16 nhóm; tra cứu đúng chân khi học Timer/UART ở các chương sau)*. Ví dụ minh họa:
   - `AF0`: Hệ thống (`SWD/JTAG`, `MCO1/2`)
   - `AF1` / `AF2`: `TIM1/TIM2` (`AF1`), `TIM3/TIM4/TIM5` (`AF2` — dùng ở Chương 7–8)
   - `AF7`: `USART1/2/3` (ví dụ `PA9` làm `USART1_TX` ghi `0x7` vào `AFR[1][7:4]`)
8. **`GPIOx->LCKR` (`+0x1C`) *(Đọc thêm)*:** Khóa các thanh ghi cấu hình (`MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFR`) tới khi Reset; không khóa đọc/ghi `IDR`/`ODR`/`BSRR`.

---

## 3.2 Cấu hình CubeMX và lập trình GPIO bằng STM32Cube HAL

> [!NOTE] **Quy trình học tập chuẩn trên lớp (2 buổi GPIO):**
> Sinh viên kế thừa project mẫu **`STM32F407VET6_F4VE_BASE`** (đã cấu hình sẵn `HSE 8 MHz`, `SYSCLK 168 MHz` và `SWD` từ Chương 1), dùng **CubeMX/HAL** để triển khai chạy thực tế trên Kit F4VE trước, quan sát thanh ghi trên **Keil Debugger**, sau đó viết lại và đối chiếu bằng **CMSIS-Device** và phân tích địa chỉ **Bare-metal** ở Mục 3.3.

### 3.2.1 Cấu hình chân GPIO trên STM32CubeMX (từ project mẫu)

Từ project mẫu `STM32F407VET6_F4VE_BASE` (đã chọn đúng `STM32F407VETx`, bật `SYS → Debug = Serial Wire` và cấu hình `Clock Tree = 168 MHz` theo Chương 1 — xem **Hình 3.14 – Hình 3.16** để kiểm tra lại khi cần), ta chỉ tập trung cấu hình các chân GPIO:

1. **Gán chân LED (`PA6`, `PA7`):** Chọn `GPIO_Output`, đặt **GPIO Output Level = High** (tắt sẵn tải Active-Low), **Mode = Output Push Pull**, **Pull = No pull-up/down**, **Speed = Low** (**Hình 3.17 – Hình 3.18**).
2. **Gán chân nút nhấn (`PA0`, `PE3`, `PE4`):** Chọn `GPIO_Input`; đặt `Pull-down` cho `PA0` (`WK_UP`), `Pull-up` cho `PE3`/`PE4` (`K1`, `K0`).
3. **Sinh mã & Kiểm tra trong Keil MDK (**Hình 3.19 – Hình 3.21**):** Chọn `MDK-ARM`, sinh cặp `.c/.h` riêng cho từng ngoại vi (`gpio.c`, `main.c`), chỉ viết mã ứng dụng trong các khối `/* USER CODE BEGIN ... */` – `/* USER CODE END ... */`.

<div align="center">

![Chọn vi điều khiển STM32F407VET6 trên STM32CubeMX](images/ch03/fig_3_14_3_15_cubemx_01_mcu_selector.png) &nbsp;&nbsp; ![Cấu hình giao diện nạp gỡ lỗi Serial Wire trên STM32CubeMX](images/ch04/cubemx_02_sys_swd.png)

*Hình 3.14 & Hình 3.15 – Kiểm tra chọn MCU `STM32F407VETx` và `Debug = Serial Wire` (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Kích hoạt thạch anh ngoài HSE trong mục RCC của STM32CubeMX](images/ch03/fig_3_16_3_17_cubemx_03_rcc_hse.png) &nbsp;&nbsp; ![Cấu hình chân PA6 làm GPIO_Output trên STM32CubeMX](images/ch04/cubemx_04_pa6_pinout.png)

*Hình 3.16 & Hình 3.17 – Kiểm tra nguồn `HSE` và gán `PA6` làm `GPIO_Output` (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Tinh chỉnh thông số ngõ ra GPIO cho chân PA6 trên STM32CubeMX](images/ch03/fig_3_18_3_19_cubemx_05_pa6_config.png) &nbsp;&nbsp; ![Cấu hình cây xung nhịp HCLK 168 MHz trên STM32CubeMX](images/ch04/cubemx_06_clock_168mhz.png)

*Hình 3.18 & Hình 3.19 – Thông số `PA6` (`High`, `Push-Pull`, `Low`) và cây xung nhịp `168 MHz` dẫn chiếu từ Chương 1 (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Thiết lập dự án và Toolchain trong Project Manager của STM32CubeMX](images/ch03/fig_3_20_3_21_cubemx_07_project_manager.png) &nbsp;&nbsp; ![Cây thư mục dự án STM32F407 sinh tự động trên Keil MDK-ARM](images/ch04/keil_08_project_tree.png)

*Hình 3.20 & Hình 3.21 – Thiết lập `Project Manager` và cấu trúc dự án trong Keil MDK-ARM (Nguồn: Chụp giao diện STM32CubeMX / Keil MDK).*

</div>

### 3.2.2 Ánh xạ `GPIO_InitTypeDef`, các hàm HAL GPIO và chống dội phím

Luồng ánh xạ từ `GPIO_InitTypeDef` và các hàm HAL GPIO xuống thanh ghi của 4 khối phần cứng được tổng hợp trên **Hình 3.22**:

<div align="center">

![Ánh xạ cấu trúc GPIO_InitTypeDef và các hàm HAL GPIO xuống thanh ghi phần cứng](images/ch03/fig_3_22_hal_gpio_register_map.png)

*Hình 3.22 – Mối liên hệ giữa `GPIO_InitTypeDef`, các hàm HAL GPIO và tập thanh ghi phần cứng GPIO/RCC (Phỏng theo RM0090 Rev 21 và mã nguồn STM32CubeF4 HAL).*

</div>

**Đặc điểm thực thi và kiểu trả về của từng API HAL GPIO:**
- **`HAL_GPIO_Init(GPIOx, &init)` (`void`):** Kiểm tra tham số qua `assert_param()` (khi bật `USE_FULL_ASSERT`), sau đó ghi vào `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFR`.
- **`HAL_GPIO_WritePin(GPIOx, GPIO_Pin, PinState)` (`void`):** Ghi đơn lẻ vào `GPIOx->BSRR` (`GPIO_Pin` khi `SET`, `(uint32_t)GPIO_Pin << 16U` khi `RESET`).
- **`HAL_GPIO_ReadPin(GPIOx, GPIO_Pin)` (`GPIO_PinState`):** Đọc `(GPIOx->IDR & GPIO_Pin) != 0` trả về `GPIO_PIN_SET` hoặc `GPIO_PIN_RESET` (chỉ đọc **một** chân mỗi lần gọi).
- **`HAL_GPIO_TogglePin(GPIOx, GPIO_Pin)` (`void`):** Đọc `odr = GPIOx->ODR` rồi ghi `GPIOx->BSRR = ((odr & pin) << 16U) | (~odr & pin)` (không nguyên tử nếu nhiều ngữ cảnh cùng đảo chung 1 chân).
- **`HAL_GPIO_LockPin(GPIOx, GPIO_Pin)` (`HAL_StatusTypeDef`):** *(Mở rộng)* Thực hiện chuỗi khóa 4 bước trên `LCKR`, trả về `HAL_OK` hoặc `HAL_ERROR`.

> [!NOTE] **Nguyên tắc kiểm tra `HAL_StatusTypeDef`:**
> Không phải mọi hàm HAL đều có cơ chế khóa tài nguyên hay `Timeout` — các hàm GPIO cơ bản (`Init`, `WritePin`, `TogglePin`) trả về `void`, chỉ `HAL_GPIO_LockPin()` trả về `HAL_StatusTypeDef`. Tuy nhiên, với mọi API HAL có trả về `HAL_StatusTypeDef` (như `HAL_Init()`, `HAL_RCC_ClockConfig()`, `HAL_GPIO_LockPin()`), luôn kiểm tra kết quả `!= HAL_OK` để dừng tại breakpoint hoặc `Error_Handler()`:
> ```c
> volatile HAL_StatusTypeDef lock_status = HAL_GPIO_LockPin(GPIOA, GPIO_PIN_6);
> if (lock_status != HAL_OK) {
>     Error_Handler(); /* Đặt Breakpoint tại đây trên Debugger để kiểm tra */
> }
> ```

**Chống dội phím hai cạnh phi khóa (Two-Edge Non-blocking Debounce):**
Thuật toán xác nhận ổn định ở **cả hai cạnh nhấn và nhả** (**Hình 3.23**) dùng mốc thời gian `HAL_GetTick()` (do `HAL_Init()` kích hoạt ngắt SysTick `1 ms` chạy nền — chi tiết xem Chương 4; bản thân khối GPIO **không** tự tạo mốc `1 ms`).

<div align="center">

![Lưu đồ thuật toán chống dội phím hai cạnh phi khóa và phân biệt mức, cạnh, sự kiện](images/ch03/fig_3_23_two_edge_debounce_fsm.png)

*Hình 3.23 – Lưu đồ thuật toán chống dội phím hai cạnh phi khóa và phân biệt mức, cạnh với sự kiện sau chống dội.*

</div>

```c
#include <stdbool.h>

typedef enum { BTN_EVT_NONE = 0, BTN_EVT_PRESSED, BTN_EVT_RELEASED } ButtonEvent_t;

typedef struct {
    GPIO_TypeDef *port;
    uint16_t      pin;
    GPIO_PinState active_level;   /* GPIO_PIN_SET cho WK_UP; GPIO_PIN_RESET cho K0/K1 */
    bool          last_raw;       /* Mức đọc ở lần quét ngay trước đó */
    bool          stable_state;   /* Trạng thái đã xác nhận ổn định */
    uint32_t      last_change_ms; /* Mốc thời gian thay đổi gần nhất */
} ButtonDeb_t;

/* Khởi tạo trạng thái ban đầu theo mức thực tế lúc mở máy:
 * tránh phát sinh sự kiện nhấn giả nếu người dùng đang giữ nút khi cấp nguồn */
void Button_InitState(ButtonDeb_t *btn) {
    if (btn == NULL) { return; }
    bool now_raw        = (HAL_GPIO_ReadPin(btn->port, btn->pin) == btn->active_level);
    btn->last_raw       = now_raw;
    btn->stable_state   = now_raw;
    btn->last_change_ms = HAL_GetTick();
}

ButtonEvent_t Button_Update(ButtonDeb_t *btn, uint32_t debounce_ms) {
    if (btn == NULL) { return BTN_EVT_NONE; }
    uint32_t now = HAL_GetTick(); /* Yêu cầu HAL_Init() / SysTick 1 ms đang hoạt động */
    bool raw     = (HAL_GPIO_ReadPin(btn->port, btn->pin) == btn->active_level);

    if (raw != btn->last_raw) {
        btn->last_raw       = raw;
        btn->last_change_ms = now;
    }
    if (((now - btn->last_change_ms) >= debounce_ms) && (raw != btn->stable_state)) {
        btn->stable_state = raw;
        return btn->stable_state ? BTN_EVT_PRESSED : BTN_EVT_RELEASED;
    }
    return BTN_EVT_NONE;
}
```

### 3.2.3 Quy trình khởi tạo an toàn 4 bước và đối chiếu Debugger

Để triệt tiêu xung lóe sáng giả lúc cấp nguồn cho tải **Active-Low** (`PA6`, `PA7`), thực hiện đúng **4 bước** trên **Hình 3.24** cùng quy ước mặt nạ bit `GPIO_PIN_x` trên **Hình 3.25**:

<div align="center">

![Trình tự 4 bước khởi tạo an toàn bằng HAL GPIO tránh nháy LED giả lúc cấp nguồn](images/ch03/fig_3_24_safe_init_4steps.png)

*Hình 3.24 – Trình tự 4 bước khởi tạo an toàn bằng HAL GPIO cho tải Active-Low (Phỏng theo STM32CubeF4 HAL).*

</div>

<div align="center">

![Quy ước mức tích cực của LED, nút nhấn trên Kit F4VE và quy tắc mặt nạ bit GPIO_PIN_x](images/ch03/fig_3_25_f4ve_active_logic_pinmask.png)

*Hình 3.25 – Quy ước mức tích cực của LED, nút nhấn trên Kit F4VE và quy tắc mặt nạ bit `GPIO_PIN_x` (Phỏng theo sơ đồ nguyên lý Kit F4VE và STM32CubeF4 HAL).*

</div>

```c
/* Macro ngữ nghĩa theo sơ đồ nguyên lý Kit F4VE */
#define LED1_ON()       HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET) /* D1 (PA6): Active-Low */
#define LED1_OFF()      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET)
#define LED2_ON()       HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET) /* D3 (PA7): Active-Low */
#define LED2_OFF()      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET)

static void LED_Button_Init(void) {
    GPIO_InitTypeDef gpio = {0};

    /* Bước 1: Cấp xung nhịp cho cả GPIOA (PA0, PA6, PA7) và GPIOE (PE3, PE4) */
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOE_CLK_ENABLE();

    /* Bước 2: Nạp sẵn mức nghỉ HIGH (TẮT LED Active-Low) trước khi chuyển sang Output */
    LED1_OFF();
    LED2_OFF();

    /* Bước 3: Cấu hình chế độ chân (Output cho PA6/PA7; Input cho PA0, PE3, PE4) */
    gpio.Pin   = GPIO_PIN_6 | GPIO_PIN_7;
    gpio.Mode  = GPIO_MODE_OUTPUT_PP;
    gpio.Pull  = GPIO_NOPULL;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &gpio);

    gpio.Pin   = GPIO_PIN_0;                 /* WK_UP (PA0): Active-High -> Pull-down */
    gpio.Mode  = GPIO_MODE_INPUT;
    gpio.Pull  = GPIO_PULLDOWN;
    HAL_GPIO_Init(GPIOA, &gpio);

    gpio.Pin   = GPIO_PIN_3 | GPIO_PIN_4;    /* K1 (PE3), K0 (PE4): Active-Low -> Pull-up */
    gpio.Mode  = GPIO_MODE_INPUT;
    gpio.Pull  = GPIO_PULLUP;
    HAL_GPIO_Init(GPIOE, &gpio);

    /* Bước 4: Đặt Breakpoint ngay sau dòng này trên Debugger để kiểm tra thanh ghi:
     * RCC->AHB1ENR[0] = 1, RCC->AHB1ENR[4] = 1, GPIOA->ODR[7:6] = 11,
     * GPIOA->MODER[15:12] = 0101, GPIOA->PUPDR[1:0] = 10, GPIOE->PUPDR[9:6] = 0101 */
}
```

---

## 3.3 Lập trình GPIO bằng CMSIS-Device và phân tích Bare-metal

### 3.3.1 Triển khai điều khiển LED và đọc nút nhấn bằng CMSIS-Device

Sau khi đã kiểm chứng cấu hình HAL trên Debugger, đoạn mã dưới đây viết lại trực tiếp thao tác thanh ghi bằng **CMSIS-Device** (`stm32f407xx.h`) để đọc `WK_UP (PA0)` và điều khiển `LED1 (PA6)` *(đây là bài thực hành CMSIS cốt lõi giúp đối chiếu từng bit với HAL)*:

```c
#include "stm32f4xx.h"

int main(void) {
    /* 1. Bật clock GPIOA */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;

    /* 2. Nạp sẵn mức nghỉ HIGH cho PA6 (LED1 tắt) -> PA6 Output Push-Pull */
    GPIOA->BSRR    = (1UL << 6);
    GPIOA->MODER   = (GPIOA->MODER & ~(3UL << 12)) | (1UL << 12);
    GPIOA->OTYPER &= ~(1UL << 6);

    /* 3. Cấu hình PA0 (WK_UP) Input Pull-Down */
    GPIOA->MODER  &= ~(3UL << 0);
    GPIOA->PUPDR   = (GPIOA->PUPDR & ~(3UL << 0)) | (2UL << 0);

    while (1) {
        if ((GPIOA->IDR & (1UL << 0)) != 0U) {
            GPIOA->BSRR = (1UL << (6U + 16U)); /* Nhấn WK_UP -> PA6 = 0 V -> LED1 SÁNG */
        } else {
            GPIOA->BSRR = (1UL << 6);          /* Nhả WK_UP  -> PA6 = 3,3 V -> LED1 TẮT */
        }
    }
}
```

### 3.3.2 Đóng gói thư viện minh họa `my_gpio.h/.c` *(Tự học / Nâng cao)*

> [!NOTE] **Định hướng sử dụng:** Thư viện `my_gpio.h/.c` dưới đây là **ví dụ học tập** giúp hiểu cách đóng gói thao tác thanh ghi CMSIS-Device thành hàm `.h/.c` có kiểm tra tham số, **không** phải driver tổng quát thay thế HAL và **không** bắt buộc triển khai toàn bộ trong 2 buổi học trên lớp.

```c
/* ==================== FILE: my_gpio.h ==================== */
#ifndef MY_GPIO_H
#define MY_GPIO_H

#include <stddef.h>
#include "stm32f4xx.h"

typedef enum { MY_GPIO_OK = 0, MY_GPIO_ERROR = 1 }                          MyGPIO_Status_t;
typedef enum { MY_GPIO_IN = 0, MY_GPIO_OUT = 1, MY_GPIO_ANALOG = 3 }        MyGpioMode_t;
typedef enum { MY_GPIO_NOPULL = 0, MY_GPIO_PULLUP = 1, MY_GPIO_PULLDOWN = 2 } MyGpioPull_t;

/* Điều kiện tiên quyết: gọi MyGPIO_EnableClock(port) trước khi gọi MyGPIO_ConfigPin() */
MyGPIO_Status_t MyGPIO_EnableClock(GPIO_TypeDef *port);
MyGPIO_Status_t MyGPIO_ConfigPin(GPIO_TypeDef *port, uint8_t pin, MyGpioMode_t mode,
                                 uint8_t open_drain, MyGpioPull_t pull);
MyGPIO_Status_t MyGPIO_WritePin(GPIO_TypeDef *port, uint8_t pin, uint8_t level);
MyGPIO_Status_t MyGPIO_TogglePin(GPIO_TypeDef *port, uint8_t pin);
MyGPIO_Status_t MyGPIO_ReadPin(GPIO_TypeDef *port, uint8_t pin, uint8_t *out_level);

#endif /* MY_GPIO_H */
```

```c
/* ==================== FILE: my_gpio.c ==================== */
#include "my_gpio.h"

static uint8_t MyGPIO_IsValidPort(const GPIO_TypeDef *port) {
    return ((port == GPIOA) || (port == GPIOB) || (port == GPIOC) ||
            (port == GPIOD) || (port == GPIOE) || (port == GPIOH)) ? 1U : 0U;
}

MyGPIO_Status_t MyGPIO_EnableClock(GPIO_TypeDef *port) {
    if (port == GPIOA)      { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN; }
    else if (port == GPIOB) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN; }
    else if (port == GPIOC) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN; }
    else if (port == GPIOD) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIODEN; }
    else if (port == GPIOE) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOEEN; }
    else if (port == GPIOH) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOHEN; }
    else                    { return MY_GPIO_ERROR; }
    (void)RCC->AHB1ENR;
    return MY_GPIO_OK;
}

MyGPIO_Status_t MyGPIO_ConfigPin(GPIO_TypeDef *port, uint8_t pin, MyGpioMode_t mode,
                                 uint8_t open_drain, MyGpioPull_t pull) {
    if (!MyGPIO_IsValidPort(port) || (pin > 15U) || (open_drain > 1U)) {
        return MY_GPIO_ERROR;
    }
    if ((mode != MY_GPIO_IN) && (mode != MY_GPIO_OUT) && (mode != MY_GPIO_ANALOG)) {
        return MY_GPIO_ERROR; /* AF cấu hình riêng theo AFR khi học Timer/UART */
    }
    if ((pull != MY_GPIO_NOPULL) && (pull != MY_GPIO_PULLUP) && (pull != MY_GPIO_PULLDOWN)) {
        return MY_GPIO_ERROR;
    }
    uint32_t shift2 = (uint32_t)pin * 2U;
    port->MODER   = (port->MODER   & ~(0x3UL << shift2)) | ((uint32_t)mode << shift2);
    port->OTYPER  = (port->OTYPER  & ~(1UL << pin))      | ((uint32_t)open_drain << pin);
    port->OSPEEDR &= ~(0x3UL << shift2);
    port->PUPDR   = (port->PUPDR   & ~(0x3UL << shift2)) | ((uint32_t)pull << shift2);
    return MY_GPIO_OK;
}

MyGPIO_Status_t MyGPIO_WritePin(GPIO_TypeDef *port, uint8_t pin, uint8_t level) {
    if (!MyGPIO_IsValidPort(port) || (pin > 15U)) { return MY_GPIO_ERROR; }
    port->BSRR = level ? (1UL << pin) : (1UL << (pin + 16U));
    return MY_GPIO_OK;
}

/* Cảnh báo: đọc ODR rồi ghi BSRR không phải thao tác nguyên tử nếu main() và ISR cùng đảo 1 chân */
MyGPIO_Status_t MyGPIO_TogglePin(GPIO_TypeDef *port, uint8_t pin) {
    if (!MyGPIO_IsValidPort(port) || (pin > 15U)) { return MY_GPIO_ERROR; }
    uint32_t mask = (1UL << pin);
    uint32_t odr  = port->ODR;
    port->BSRR    = ((odr & mask) << 16U) | (~odr & mask);
    return MY_GPIO_OK;
}

MyGPIO_Status_t MyGPIO_ReadPin(GPIO_TypeDef *port, uint8_t pin, uint8_t *out_level) {
    if (!MyGPIO_IsValidPort(port) || (pin > 15U) || (out_level == NULL)) {
        return MY_GPIO_ERROR;
    }
    *out_level = ((port->IDR & (1UL << pin)) != 0U) ? 1U : 0U;
    return MY_GPIO_OK;
}
```

### 3.3.3 Đối chiếu 3 cấp độ lập trình (Bare-metal địa chỉ thô – CMSIS-Device – HAL)

| Cấp độ tiếp cận | Mã nguồn tiêu biểu (bật sáng LED1 `PA6` = `0 V`) | Đặc điểm & Vai trò sư phạm |
|:---|:---|:---|
| **1. HAL (STM32Cube)** | `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);` | Triển khai chính trên lớp; dễ đọc, khả chuyển, bên trong ghi `GPIOx->BSRR`. |
| **2. CMSIS-Device** | `GPIOA->BSRR = (1UL << 22);` | Vẫn là truy cập thanh ghi trực tiếp (`1` lệnh `STR`), nhưng tên thanh ghi/địa chỉ được chuẩn hóa qua `stm32f407xx.h`. |
| **3. Bare-metal (địa chỉ thô)** | `*(volatile uint32_t *)0x40020018UL = (1UL << 22);` | Dùng để phân tích địa chỉ cơ sở (`0x4002 0000`), offset (`+0x18`) và vị trí bit (`BR6 = bit 22`). |

*Bảng 3.7 – Đối chiếu 3 phương thức lập trình cùng một thao tác điều khiển LED1 (`PA6`) trên Kit F4VE.*

---

## 3.4 Tra cứu nhanh API và Chẩn đoán lỗi GPIO

### 3.4.1 Tra cứu cấu trúc `GPIO_InitTypeDef` và Macro HAL

| Trường `GPIO_InitTypeDef` | Khối (`①–④`) | Thanh ghi đích | Giá trị chuẩn hay dùng |
| :--- | :-: | :--- | :--- |
| `.Pin` | **①–④** | Mặt nạ bit | `GPIO_PIN_0` … `GPIO_PIN_15`, `GPIO_PIN_All` (`GPIO_PIN_6 = 0x0040`, **không phải số `6`**) |
| `.Mode` | **①, ②** | `MODER`, `OTYPER` | `GPIO_MODE_INPUT`, `_OUTPUT_PP`, `_OUTPUT_OD`, `_AF_PP/OD`, `_ANALOG` |
| `.Pull` | **④** | `PUPDR` | `GPIO_NOPULL`, `GPIO_PULLUP` (`K0`/`K1`), `GPIO_PULLDOWN` (`WK_UP`) |
| `.Speed` | **②** | `OSPEEDR` | `GPIO_SPEED_FREQ_LOW` (LED/nút), `_MEDIUM`, `_HIGH`, `_VERY_HIGH` |
| `.Alternate` | **①** | `AFR[0]` / `AFR[1]` | `GPIO_AF2_TIM3`, `GPIO_AF7_USART1`, … (chỉ dùng với `AF_*`) |

*Bảng 3.8 – Năm trường cấu hình của `GPIO_InitTypeDef` gắn với 4 khối chức năng.*

### 3.4.2 Chẩn đoán 8 lỗi điển hình khi lập trình GPIO

| STT | Hiện tượng quan sát | Nguyên nhân gốc | Cách kiểm tra trên Debugger & Khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | Chân không đổi mức dù lệnh chạy | Chưa bật clock cổng GPIO | Xem `RCC->AHB1ENR`; gọi `__HAL_RCC_GPIOx_CLK_ENABLE()` trước `HAL_GPIO_Init()`. |
| 2 | LED lóe sáng một nhịp lúc cấp nguồn | `ODR` sau Reset = `0` (mức sáng tải Active-Low) | Nạp `GPIO_PIN_SET` (tắt LED) **trước** `HAL_GPIO_Init()` (Mục 3.2.3). |
| 3 | LED bật/tắt hoặc nút đọc ngược ý đồ | Nhầm cực tính Active-Low (`PA6/PA7/PE3/PE4`) với Active-High (`PA0`) | Dùng macro ngữ nghĩa `LED1_ON()` / `LED1_OFF()` theo sơ đồ Kit F4VE. |
| 4 | Không tác dụng đúng chân, ảnh hưởng chân khác | Truyền số chân (`6`) thay cho mặt nạ `GPIO_PIN_6` (`0x0040`) | Xem `MODER` thấy `PA1`/`PA2` bị đổi; luôn dùng hằng `GPIO_PIN_x`. |
| 5 | Nút nhấn đọc nhảy loạn khi không nhấn | Để Input Floating (`No pull`) hoặc chọn nhầm trở kéo | Kiểm tra `PUPDR`/`IDR`; chọn `PULLDOWN` cho `PA0`, `PULLUP` cho `PE3`/`PE4`. |
| 6 | Nhấn hoặc nhả 1 lần nhưng đếm nhiều lần | Dội tiếp điểm cơ khí | Áp dụng chống dội **hai cạnh** phi khóa (Mục 3.2.2). |
| 7 | ST-Link mất kết nối nạp sau khi nạp code | Cấu hình nhầm `PA13` (`SWDIO`) hoặc `PA14` (`SWCLK`) | Bật `SYS → Debug = Serial Wire`; nạp lại bằng chế độ *Connect under Reset*. |
| 8 | Chọn `GPIO_MODE_IT_*` nhưng không vào ngắt | Chưa bật kênh ngắt tương ứng trong NVIC | Bổ sung `HAL_NVIC_SetPriority()` và `HAL_NVIC_EnableIRQ()` (Chương 5). |

*Bảng 3.9 – Tám lỗi điển hình khi lập trình GPIO trên Kit F4VE.*

---

## 3.5 Ứng dụng tổng hợp điều khiển GPIO không chặn

### 3.5.1 Kiến trúc đa mô-đun và Máy trạng thái 4 chế độ (FSM)

Hệ thống điều phối phi khóa trên Kit F4VE gồm 3 nút nhấn chống dội hai cạnh (`WK_UP`, `K0`, `K1`) và 2 LED (`D1 – PA6`, `D3 – PA7`) theo **Hình 3.26** và **Bảng 3.10**:

<div align="center">

![Kiến trúc phần mềm đa mô-đun không chặn và máy trạng thái 4 chế độ điều khiển LED và bộ đếm](images/ch03/fig_3_26_app_fsm_architecture.png)

*Hình 3.26 – Kiến trúc phần mềm đa mô-đun không chặn và Máy trạng thái 4 chế độ (`MODE_0` đến `MODE_3`) trên Kit F4VE.*

</div>

| Trạng thái FSM | Chức năng điều khiển | Tác động của nút nhấn (`WK_UP`, `K0`, `K1`) |
|:---:|:---|:---|
| **`MODE_0`** | **LED tuần tự 4 bước:** `D1 sáng` → `D3 sáng` → `Cả 2 sáng` → `Cả 2 tắt` (`400 ms`/bước) | Nhấn `WK_UP` chuyển sang `MODE_1` |
| **`MODE_1`** | **Nhấp nháy xen kẽ** `D1` và `D3` mỗi `400 ms` | Nhấn `WK_UP` chuyển sang `MODE_2` |
| **`MODE_2`** | **Nhấp nháy đồng thời** cả `D1` và `D3` mỗi `400 ms` | Nhấn `WK_UP` chuyển sang `MODE_3` |
| **`MODE_3`** | **Bộ đếm tăng/giảm (`0..99`):** hiển thị **2 bit thấp** lên `D1`/`D3`; giá trị `0..99` đầy đủ theo dõi trên *Watch / Live Expressions* | `K0` (`PE4`): `+1`; `K1` (`PE3`): `-1`; `WK_UP` quay về `MODE_0` |

*Bảng 3.10 – Bảng chuyển trạng thái của máy trạng thái 4 chế độ.*

### 3.5.2 Triển khai chương trình điều khiển không chặn trên Kit F4VE

Trình tự khởi tạo tổng thể trong `main()`: `HAL_Init()` → `SystemClock_Config()` → `LED_Button_Init()` (Mục 3.2.3) → `Button_InitState()` → `App_Init()` → vòng lặp `while (1)`:

```c
typedef enum { MODE_0_SEQ = 0, MODE_1_ALT, MODE_2_SYNC, MODE_3_COUNTER } AppMode_t;

static ButtonDeb_t g_btn_wkup = { GPIOA, GPIO_PIN_0, GPIO_PIN_SET,   false, false, 0U };
static ButtonDeb_t g_btn_k0   = { GPIOE, GPIO_PIN_4, GPIO_PIN_RESET, false, false, 0U };
static ButtonDeb_t g_btn_k1   = { GPIOE, GPIO_PIN_3, GPIO_PIN_RESET, false, false, 0U };

static AppMode_t   g_mode     = MODE_0_SEQ;
static uint8_t     g_seq_step = 0U;
static uint32_t    g_led_tick = 0U;
static uint8_t     g_counter  = 0U;         /* Bộ đếm 0..99 (quan sát đầy đủ trên Watch/Live Expressions) */

void App_Init(void) {
    LED1_OFF();
    LED2_OFF();
    Button_InitState(&g_btn_wkup);
    Button_InitState(&g_btn_k0);
    Button_InitState(&g_btn_k1);
    g_mode     = MODE_0_SEQ;
    g_seq_step = 0U;
    g_counter  = 0U;
    g_led_tick = HAL_GetTick();
}

void App_ProcessButton(void) {
    if (Button_Update(&g_btn_wkup, 20U) == BTN_EVT_PRESSED) {
        g_mode     = (AppMode_t)((g_mode + 1U) % 4U);
        g_seq_step = 0U;
        g_led_tick = HAL_GetTick();
    }
    if (g_mode == MODE_3_COUNTER) {
        if ((Button_Update(&g_btn_k0, 20U) == BTN_EVT_PRESSED) && (g_counter < 99U)) {
            g_counter++;
        }
        if ((Button_Update(&g_btn_k1, 20U) == BTN_EVT_PRESSED) && (g_counter > 0U)) {
            g_counter--;
        }
    } else {
        (void)Button_Update(&g_btn_k0, 20U);
        (void)Button_Update(&g_btn_k1, 20U);
    }
}

void App_UpdateLed(void) {
    uint32_t now = HAL_GetTick();
    if (g_mode == MODE_3_COUNTER) {
        /* Hai LED chỉ hiển thị 2 bit thấp của g_counter; giá trị 0..99 xem trên Debugger */
        (g_counter & 0x01U) ? LED1_ON() : LED1_OFF();
        (g_counter & 0x02U) ? LED2_ON() : LED2_OFF();
        return;
    }
    if ((now - g_led_tick) < 400U) { return; }
    g_led_tick = now;

    if (g_mode == MODE_0_SEQ) {
        /* Thực thi bước hiện tại trước, rồi mới tăng g_seq_step -> đúng thứ tự D1 -> D3 -> Cả 2 -> Tắt */
        switch (g_seq_step) {
            case 0U: LED1_ON();  LED2_OFF(); break;
            case 1U: LED1_OFF(); LED2_ON();  break;
            case 2U: LED1_ON();  LED2_ON();  break;
            default: LED1_OFF(); LED2_OFF(); break;
        }
        g_seq_step = (uint8_t)((g_seq_step + 1U) % 4U);
    } else if (g_mode == MODE_1_ALT) {
        g_seq_step ^= 1U;
        if (g_seq_step) { LED1_ON();  LED2_OFF(); }
        else            { LED1_OFF(); LED2_ON();  }
    } else { /* MODE_2_SYNC */
        g_seq_step ^= 1U;
        if (g_seq_step) { LED1_ON();  LED2_ON();  }
        else            { LED1_OFF(); LED2_OFF(); }
    }
}

/* Trong main.c:
 *   HAL_Init();
 *   SystemClock_Config();
 *   LED_Button_Init();
 *   App_Init();
 *   while (1) {
 *       App_ProcessButton();
 *       App_UpdateLed();
 *   }
 */
```

> [!NOTE] **Hướng mở rộng sang học phần Ghép nối ngoại vi:**
> Từ bài toán bộ đếm `0..99` trên, ở học phần *Ghép nối ngoại vi và Ứng dụng hệ thống nhúng*, sinh viên sẽ mở rộng hiển thị `g_counter` ra **LED 7 đoạn đa chữ số** hoặc **màn hình LCD 16×2 (4-bit)** (không thuộc nội dung bắt buộc hay đánh giá của chương GPIO này).

---

## 3.6 Tổng kết chương, Câu hỏi ôn tập và Bài tập trọng tâm

### 3.6.1 Tóm tắt kiến thức cốt lõi và kết nối sang Chương 4

1. **4 khối chức năng (Hình 3.2):** Khối ① Chọn chế độ (`MODER`, `AFR`), Khối ② Ngõ ra (`ODR`, `BSRR`, `OTYPER`, `OSPEEDR`), Khối ③ Ngõ vào (Schmitt Trigger, `IDR`) và Khối ④ Kéo nội (`PUPDR`).
2. **Giới hạn dòng & Open-Drain (DS8626 Rev 10):** `25 mA/chân` và `I_VDD = I_VSS = 240 mA` là giới hạn tuyệt đối (không phải dòng thiết kế liên tục); mức logic chuẩn đảm bảo quanh `±8 mA`. Kéo lên `5 V` trên chân Open-Drain phải kiểm tra chân `FT`, tắt trở kéo nội và đảm bảo MCU đang có nguồn $V_{DD}$ hợp lệ.
3. **Thanh ghi & Khởi tạo an toàn:** Luôn bật clock trong `RCC->AHB1ENR` trước khi cấu hình; nạp sẵn mức tắt cho tải Active-Low trước khi chuyển sang Output; `BSRR` tránh Read-Modify-Write khi SET/RESET các chân độc lập (nhưng không biến chuỗi nhiều lệnh như Toggle thành nguyên tử).

> [!TIP] **Câu hỏi dẫn nhập sang Chương 4 (SysTick):**
> Ở Chương 3, các hàm chống dội và FSM phi khóa đều dựa vào `HAL_GetTick()`. Vậy **bộ định thời SysTick bên trong lõi Cortex-M4 hoạt động như thế nào để tạo ra mốc `1 ms` chính xác chạy nền?** Chương 4 (*Bộ định thời System Tick Timer – SysTick*) sẽ giải quyết trọn vẹn bài toán này.

### 3.6.2 Câu hỏi ôn tập trọng tâm

1. Phân biệt luồng xuất (`ODR/BSRR → chân`) và luồng nhập (`chân → IDR`) trên sơ đồ 4 khối Hình 3.2; giải thích vì sao ở chế độ Output vẫn đọc được `IDR`.
2. Phân biệt Push-Pull và Open-Drain; nêu các điều kiện an toàn khi kéo chân Open-Drain lên `5 V` (đặc biệt khi MCU chưa cấp nguồn).
3. Nêu ý nghĩa các thông số dòng `±8 mA`, `25 mA/chân` và `I_VDD/I_VSS = 240 mA` trong Datasheet DS8626.
4. Vì sao `WK_UP (PA0)` cần `Pull-down` còn `K0/K1 (PE4/PE3)` cần `Pull-up`? Vì sao cần nạp sẵn mức `HIGH` cho `PA6` trước khi chuyển sang Output?
5. So sánh `ODR |=` và `BSRR =` khi thao tác nhiều chân trên cùng một cổng; vì sao Toggle qua `ODR` rồi ghi `BSRR` vẫn có thể bị Race Condition?
6. Giả sử sau Reset (`GPIOA->MODER = 0xA800 0000`, `PUPDR = 0x6400 0000`), cấu hình `PA6` Output Push-Pull và `PA0` Input Pull-down. Tính giá trị Hex của `GPIOA->MODER` và `GPIOA->PUPDR` *(Đáp số: `0xA800 1000` và `0x6400 0002`)*.

### 3.6.3 Bài tập thực hành và khảo sát Debugger (`Q3.1–Q3.13`)

#### Nhóm cốt lõi (Bắt buộc đánh giá trong 2 buổi)

| Bài | Nội dung trọng tâm | Mục tiêu kiểm chứng |
| :-: | :--- | :--- |
| **Q3.1** | Đặt breakpoint đầu `main()` trước khi cấu hình GPIO; đọc `GPIOA->MODER`, `PUPDR`, `GPIOB->MODER`, `GPIOC->MODER` trên *System Viewer / SFRs*. | Kiểm chứng trạng thái ngay sau Reset (Bảng 3.5). |
| **Q3.2** | Step Over lệnh `GPIOA->BSRR = (1UL << 22);` rồi `(1UL << 6);`; quan sát `ODR[6]`, `IDR[6]`, `BSRR` và LED D1. | Hiểu `BSRR` (write-only) và `PA6` Active-Low. |
| **Q3.3** | Mở cửa sổ **Disassembly** so sánh `GPIOA->ODR \|= (1UL << 6);` (3 lệnh `LDR/ORR/STR`) với `GPIOA->BSRR = (1UL << 6);` (1 lệnh `STR`). | Hiểu Read-Modify-Write vs ghi `BSRR`. |
| **Q3.4** | Cấu hình `PA0` (`WK_UP`), `PE3` (`K1`), `PE4` (`K0`) trên CubeMX/HAL; kiểm tra `IDR` và `PUPDR` trên SFRs khi nhấn/nhả từng nút. | Hiểu `IDR`, `PUPDR`, Active-High/Low. |
| **Q3.5** | Kế thừa `LED_Button_Init()`: cài đặt chống dội hai cạnh (Mục 3.2.2) và FSM 4 chế độ `MODE_0–MODE_3` (Mục 3.5.2), quan sát `g_counter` trên *Watch*. | Tổ chức chương trình không chặn + Debugger. |

#### Nhóm tự học & Nâng cao (Phân loại)

| Bài | Mức độ | Nội dung thực hành |
| :-: | :---: | :--- |
| **Q3.6** | Tự học | Gán nhầm `gpio.Pin = 6;` thay vì `GPIO_PIN_6`, dự đoán rồi kiểm chứng trên Debugger các bit `MODER` bị thay đổi (`PA1`, `PA2`). |
| **Q3.7** | Tự học | Cấu hình `PA6` Push-Pull và `PA7` Open-Drain; so sánh điện áp khi ghi `0` và `1`. |
| **Q3.8** | Nâng cao | Đo dạng sóng dội phím khi nhấn và nhả `WK_UP` bằng Oscilloscope; chứng minh chống dội hai cạnh không phát sự kiện giả. |
| **Q3.9** | Nâng cao | Viết thí nghiệm mô phỏng lỗi Race Condition giữa `main()` và ISR khi dùng `ODR \|=` so với `BSRR =`. |
| **Q3.10** | Nâng cao | Thay đổi `OSPEEDR` của `PA6` giữa `Low` và `Very High`, đo sườn lên/xuống bằng Oscilloscope. |
| **Q3.11** | Nâng cao | Tự viết lại ứng dụng `WK_UP/K0/K1 → LED1/LED2` hoàn toàn bằng **CMSIS-Device** (không gọi `HAL_GPIO_*`) và đối chiếu với `my_gpio.h/.c` (Mục 3.3.2). |
| **Q3.12** | Nâng cao | Phân tích địa chỉ cơ sở và offset Bare-metal cho `GPIOE->PUPDR` và `GPIOA->BSRR` trên Disassembly/Memory. |
| **Q3.13** | Nâng cao | Thử nghiệm `HAL_GPIO_LockPin(GPIOA, GPIO_PIN_6)` và kiểm chứng ghi lại `GPIOA->MODER[13:12]` không còn hiệu lực tới khi Reset. |

### 3.6.4 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024)*, Chapter 7 (RCC) & Chapter 8 (GPIO – Figure 25, Mục 8.4 và Table 40).
2. STMicroelectronics, *STM32F407xx Datasheet (DS8626 Rev 10)*, Section 3 (Pinouts) & Section 5 (Electrical characteristics — `I_VDD/I_VSS = 240 mA`, I/O current & `FT` specs).
3. ARM Limited, *Cortex-M4 Technical Reference Manual*.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab00 - Cai dat moi truong va Lam quen Kit F4VE|Lab00: Cài đặt môi trường & Làm quen Kit F4VE]]** để thiết lập công cụ và chạy project mẫu `STM32F407VET6_F4VE_BASE`.
> - Xem **[[Lab3a - Dieu khien nhap nhay LED PA6 Bare-metal va HAL|Lab3a: Điều khiển nhấp nháy LED PA6 Bare-metal và HAL]]**.
> - Xem **[[Lab3b - Doc nut nhan PA0 va dieu khien LED PA6|Lab3b: Đọc nút nhấn PA0 và điều khiển LED PA6]]**.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 02: Cơ sở ngôn ngữ C trong lập trình Bare-Metal](Chương%2002%20(Mới)%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 04: Bộ định thời System Tick Timer (SysTick) →](Chương%2004%20(Mới)%20-%20Bộ%20định%20thời%20hệ%20thống%20SysTick.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_03 #gpio #cmsis #hal_driver #cubemx #debugger
